# Text fields on the wire: encoding, limits and malformed input

This page records, for the text fields the client sends and receives, whether
the client converts the bytes, what byte limit the sender applies, and what the
receiver does with a missing NUL, a split multibyte sequence or invalid UTF-8.

The input is retail 1.23b `ffxivgame.exe`, 15996808 bytes, PE32 image base
`0x00400000`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Addresses are VAs. Observations come from Ghidra CLI and zword instruction
listings, decompilation used as a lead, and raw byte scans of the PE with
Python. No client was run. STATIC means read from instructions or data.
INFERRED means a join the bytes do not state. NOT TRACED means no evidence was
recovered.

Application offsets start after the 16-byte game message header. "Bytes" never
means characters. A "full field" is one with content in every byte and no NUL.

## Summary

- STATIC. None of the three `CP_ACP` decode sites `0x004011B0`, `0x00447880`
  and `0x00E12510` is on a path traced here for any wire field. The client
  handles wire text as narrow bytes in its own UTF-8 routines.
- STATIC. No wire field below is transcoded. Some are edited: chat and other
  free text passes a validator that can reject it and that replaces U+3000, the
  tell target is case folded, and received chat text can be rewritten by an
  optional filter.
- STATIC. Field limits are byte limits. They differ in what happens past the
  limit: chat truncates on a character boundary, recruitment and support text
  drop the whole field, friend and blacklist names and the setup string are
  not limited.
- STATIC. Some received support desk strings reach a character counter that
  never returns on a stray continuation byte, with no validator before it.

## Code page conversion sites

STATIC. `MultiByteToWideChar` is imported through `0x00F3E1F4` and
`WideCharToMultiByte` through `0x00F3E12C`. The non-CRT users are these.

| Function | Code page | Static route to it | Wire field |
|---|---|---|---|
| `0x004011B0` | `CP_ACP` to UTF-16, then the client UTF-8 encoder `0x004476E0` | One call, `0x004038E5` in the startup function `0x00403640`. It passes the empty string at `0x00F53EEE` | None |
| `0x00447880` | `CP_ACP`, same two steps | One call, from the `vsprintf_s` formatter `0x00448A10`. No direct call or stored pointer to `0x00448A10` was found | None found |
| `0x00E12510` | `CP_ACP` | Called by `0x00E12C00`, whose one reference is the table cell `0x0113C3A0`. Its assertion strings name `SQEX::CDev::Engine::Media::Player::Win::Player::Open` | None. The argument is a media path (INFERRED) |
| `0x00448C50` | `CP_ACP` with `MB_ERR_INVALID_CHARS` | No direct call or stored pointer was found | None found |
| `0x00449080` | UTF-16 to `CP_ACP` | Callers `0x0044CB80` (builds an `ffxivlogin.exe` launch), `0x0090A590`, `0x0090A750`, `0x0090B2A0` (directory and file operation log lines) | None |
| `0x00548630` | `CP_UTF8` (65001) to UTF-16 | Table cell `0x00FA2DDC`. Puts a cleaned copy of its argument on the clipboard | Not a wire path. Which strings reach it is NOT TRACED |

The scan covered `E8` and `E9` targets and absolute dwords. It cannot exclude a
computed call. The CRT routines that also import these two APIs use locale code
pages. Their game callers were not censused.

## Shared routines

### UTF-8 aware truncator, `0x00447BC0`

STATIC. Takes a string and a limit L. It copies up to L bytes and works back
from the last byte over `80..BF` bytes to a lead byte. It keeps the limit only
when the lead's declared length ends exactly there, and otherwise cuts before
the lead. The same test applies to a string shorter than L, so an incomplete
final sequence is dropped even without truncation, and a final character
followed by stray continuation bytes is dropped with them. It does not treat
`0x02 .. 0x03` control tokens as units, so a cut can fall inside one.

### Validator, `0x00445C70`

STATIC. Returns false for a lead byte in `80..BF`, `FE` or `FF`, and for a
declared sequence in which a following byte lacks bit 7 (which includes the
NUL). It accepts any byte `80..FF` as a continuation, and accepts overlong
forms, surrogates and five and six byte forms.

### Text cleaner, `0x00C99E40` and `0x00C99E80`

STATIC. Both reach `0x00C99B80`. It splits the string at `0x02` control tokens,
validates each text run with `0x00445C70` and replaces each U+3000
(`0x01108C6C`) with a space (`0x01108C68`) on the calls listed here. It fails
on a token type above `0x36`, a malformed token length or an invalid run. Token
payload bytes are not validated as text.

The outbound calls pass a zero skip flag, so a token without a handler also
fails. With a nonzero flag such a token is stepped over by its declared length
and left out of the output, without the `0x03` test (`0x00C99C59..0x00C99C6B`).
No path compares a token's declared length with the string's terminator, so a
partial token is parsed into whatever bytes follow. The chat receive call passes a nonzero skip flag and a setting from
`0x004B4ED0` that enables the rewrite `0x00445BB0`. The rewrite decodes and
rewrites characters. INFERRED: it is the word filter.

### Receive copy, `0x00447260`

STATIC. With an explicit length N it copies exactly N bytes, including bytes
after a NUL, and appends a NUL. With the length `-1` (the dword at
`0x00F67298`) it scans to the first NUL with no bound.

### Decoder and character counter

STATIC. `0x00449000` converts UTF-8 to UTF-16. It sizes the output with the
character counter `0x00445E50` and decodes with `0x00448EF0` and `0x00445850`.

- The counter adds zero to its position for a byte in `80..BF`, `FE` or `FF`
  found where a character should start (`0x00445E75..0x00445E7C`,
  `0x00445EB5..0x00445EBC`). It then loops on that byte forever.
- The decoder does not check continuation bytes and advances by the lead's
  declared length. A lead whose sequence is cut by the NUL is consumed past the
  terminator.
- The counter also advances by the declared length, so a lead cut by the NUL
  carries it past the terminator. It does not treat `0x02` tokens as units.
- The decoder inserts `*` for a decoded value of zero and skips `0x02` tokens.

The support desk reads under [replies](#support-desk-replies) reach
`0x00445E50` with no validator. Chat receive strings pass the validator first,
which checks text runs but not token bytes. A full census of the unvalidated
wire strings that reach `0x00449000` or `0x00445E50` was not made.

## Outbound fields

| Message | Field | Offset | Width | Sender limit | Past the limit | Full field has NUL |
|---|---|---:|---:|---:|---|---|
| Map `0x0003` say, shout, emote | text | `+0x1C` | 512 | 512 | truncated by `0x00447BC0` | No |
| Chat `0x00C8` tell | target | `+0x00` | 32 | 32 | truncated | No |
| Chat `0x00C8` tell | message | `+0x20` | 512 | 512 | truncated | No |
| Chat `0x00C9` group | message | `+0x04` | 512 | 512 | truncated | No |
| Map `0x01C3` recruitment | comment | `+0x3C` | 384 | 383 | field stays all zero | Yes |
| Map `0x01C7` search | name | `+0x12` | 32 | 31 | field stays all zero | Yes |
| Map `0x01C9`, `0x01CA`, `0x01CC`, `0x01CD` | name | `+0x00` | 32 | none | overruns the 32-byte stack buffer | No at exactly 32 |
| Map `0x01D5` GM ticket | title | `+0x08` | `0x80` | 127 | field stays all zero | Yes |
| Map `0x01D5` GM ticket | body | `+0x88` | `0x800` | 1867 | whole field stays all zero | Yes |
| Setup record (subevent type 1) | string | subevent `+0x14` | 36 | none | writes past the stack window | No at 36 or more |

Where a field is cleaned, its limit applies to the cleaned bytes. All copies are
byte copies, into zeroed buffers except for the setup record. STATIC.

### Chat, tell and group

STATIC. The senders `0x004E0320`, `0x004DF810` and `0x004DF6D0` run the
truncator, then copy that many bytes into a zeroed buffer. The routes and record
builders are in [Sent chat lines](chat-sent-line-local-log.md) and
[Map 0x0003 emitter](map-0003-emitter.md).

- The callers `0x004D8160`, `0x004D83E0` and `0x004D82E0` clean the message
  first. On failure nothing is sent and no local line is stored.
- The local log line stores the cleaned text before truncation, so it can show
  more than was sent.
- `0x004DF810` sends nothing when the target's character count is zero. The
  count (`0x004DF867`) runs on the uncleaned, untruncated target. No check for
  an empty message was found.
- A cut inside a control token puts a partial token on the wire. How a
  receiving cleaner treats it depends on the bytes after the terminator. A
  rejection is not established.

### Tell target case folding

STATIC. `0x004D83E0` edits its copy of the target before the send, unless the
dword returned through slot `+0x18` of the object at `+0x174F8` is 4 or 5
(`0x004D8484..0x004D84BF`). It runs `0x00445EE0` and then `0x00445220` with the
arguments `1, 1, 0, 0, 0`. The local log line takes its sender from a separate,
unedited argument
([sent tell](chat-sent-line-local-log.md#sl-04-sent-tell)).

- `0x00445EE0` lowercases ASCII `A..Z` and `C5 92` to `C5 93`. For `C3 80..96`
  and `C3 98..9E` it stores the literal byte `0xE3` as the second byte
  (`0x00445F35`). The result `C3 E3` is not valid UTF-8.
- `0x00445220` then uppercases the first letter of each space separated word:
  ASCII, `C3 A0..B6`, `C3 B8..BE` and `C5 93`. It leaves `C3 E3` unchanged.
- So a target containing an uppercase Latin-1 letter from those ranges is
  malformed UTF-8 after folding. When that letter ends the target, the
  truncator reads `E3` as an incomplete three byte lead and cuts before it, so
  the wire ends in a lone `C3`. Elsewhere in the target `C3 E3` is sent. The
  meaning of the values 4 and 5 is not established.
- `0x00445EE0` also advances by zero on a stray `80..BF`, `FE` or `FF` byte, so
  such a target would loop. When folding is skipped, the counter at
  `0x004DF867` loops on the same bytes. The target is not passed through the
  cleaner.

### Recruitment

STATIC. `0x004BBEA0` and `0x004BD170` clean the comment and name, then copy
only when the converted length is below `0x180` or `0x20`. The record was
zeroed, so an over-long value is sent empty and the request still goes out.
Editor limits are in
[Recruitment requests and replies](recruitment-request-reply-contract.md#comment-length).

### Friend and blacklist names

STATIC. The four requests copy the script string with no cleaner and no clamp.
See [friend and blacklist edits](friend-and-blacklist-edits.md#command-slot).

### GM ticket, `0x01D5`

STATIC. Handler `0x004C2A20` zeroes `0x888` bytes, stores two u32 values at
`+0x00` and `+0x04`, and sends through `0x004B82A0`.

- The title comes from the `Text` property of `TextBox_Header`. It is cleaned
  and copied only when below `0x80` (`0x004C34FE..0x004C3527`).
- The body comes from `TextBox_Content`. It is cleaned and used only when its
  length plus `0xB4` is below `0x800` (`0x004C3638..0x004C3642`).
- The client appends two strings to the body before copying, first one
  formatted `\n%u,` (at most 15 bytes) and then one formatted `%f,%f,%f` (at
  most 147 bytes), by the calls at `0x004C3703` and `0x004C3717`.
- The position string is formatted only when `0x004D9970` returns nonzero
  (`0x004C365D`) and the number only when `0x004D7390` returns nonzero
  (`0x004C36D1`). Both are appended either way. No initializing store to their
  stack buffers was found, so their content on a failed lookup is not
  established.

The `MaxLength` values of the support desk form were not read.

### Setup string

STATIC. `0x00DB2A90` copies the string length plus one into a 36-byte window
with no cap. A string of 36 bytes or more sends its first 36 bytes with no NUL
and writes past the window. The string is either `%u` digits or the bytes of the
network object string at `+0x12C`, with no conversion. The origin of that string
is NOT TRACED. See
[Chat connection lifecycle](chat-connection-lifecycle.md#setup-record-client-to-server).

## Inbound fields

| Message | Field | Offset | Copy | Width to the next field or end | Validated at receipt |
|---|---|---:|---|---:|---|
| Map `0x0003` | sender | `+0x00` | 32 bytes | 32 | Yes |
| Map `0x0003` | text | `+0x24` | 512 bytes | 512 | Yes |
| Chat `0x00C9` | sender | `+0x04` | 32 bytes | 32 | Yes |
| Chat `0x00C9` | text | `+0x24` | 512 bytes | 512 | Yes |
| Chat `0x00C8` | sender | `+0x00` | to NUL | 32 | Yes |
| Chat `0x00C8` | text | `+0x20` | to NUL | not bounded by the client | Yes |
| Chat `0x00CB` | two strings | `+0x04`, `+0x24` | to NUL | 32, not bounded | Yes |
| Map `0x013D` | actor name | `+0x04` | 32 bytes into 33 zeroed, then to NUL | 32 | No |
| Map `0x017C` | group name | `+0x44` | to NUL | 32 | No |
| Map `0x017F` to `0x0182` | member name | row `+0x0E` | to NUL | `0x22` | No |
| Map `0x0188`, `0x0189` | group name | record `+0x20` | to NUL | 32 | No |
| Map `0x01C8` | comment | `+0x40` | to NUL | 384 | No |
| Map `0x01C8` | recruiter name | `+0x1C0` | 32 bytes | 32 | No |

### Chat, tell and say

STATIC. The `0x0003` case of `0x004DC690` and the router `0x004D8D10` build the
strings and call `0x004D8560`. It runs these steps in order.

1. Clean the text with `0x00C99E80` (`0x004D8580`). A failure drops the line.
2. Validate the sender with `0x00445C70` (`0x004D858F`). A failure drops the
   line.
3. Drop the line when `0x004C3DD0` on the sender returns nonzero. INFERRED:
   this is the blacklist test.
4. Store the line.

So for the fixed-width reads:

- A full field is accepted. The copy appends its own NUL and reads no byte of
  the next field.
- A sender or text that ends inside a multibyte sequence, at a NUL or at the
  field width, drops the whole line. There is no partial display or repair.
- Stray continuation lead bytes, `FE` and `FF` drop the line. Overlong forms and
  surrogates pass this stage.

For the `0x00C8` reads a missing NUL lets each scan run into the following
bytes. A text with no NUL in the rest of the packet is read past its end. The
`0x00CB` reads are also unbounded.

### Actor name, `0x013D`

STATIC. The 32 bytes are always terminated, so a full field is safe at the
decoder. No validation or conversion happens there. The id rules and the path to
the name structure are in
[SetActorName display-name id 0](../resource/display-name-id-zero.md). A
sequence cut at byte 32 is stored as is. Its later rendering is NOT TRACED.

### Group, member and linkshell names

STATIC. The readers `0x006CC070`, `0x006C19D0` and `0x006CC390` copy to the
first NUL and assign the bytes to a name descriptor with no cleaner or
validator. A field with no NUL takes the following bytes: the rest of the header
for `0x017C`, the next row for member rows, the next record for `0x0189`. In the
eighth `0x0189` record the run reaches the count byte at `+0x200`. See
[group store transaction](group-store-transaction.md),
[named group record routes](named-group-record-routes.md) and
[member name getters](../event/group-member-name-getters.md). The getters hand
the stored bytes to Lua.

### Recruitment replies

STATIC. The comment and name behavior, including the effect of a missing NUL,
is in
[Recruitment requests and replies](recruitment-request-reply-contract.md#reply).

### Support desk replies

STATIC. The receivers copy fixed blocks without conversion
([record consumer sites](record-consumer-sites.md#0x01d0-and-0x01d2)). The
window handlers then read them with the unbounded length `-1`, so a block with
no NUL continues into the next storage. No validator or cleaner was found
between these reads and the counter.

| Block | Width | Read and count |
|---|---:|---|
| `0x01D0` topic slots, `A+0xCC0` | `0x80` | `0x004C163F`, `0x004C1652`; `0x004C242B`, `0x004C2442` |
| `0x01D2` category names, `A+0x1FC8` | `0x40` | `0x004C2D95`, `0x004C2DA8` |
| `0x01D4` header, `A+0x1748` | `0x80` | `0x004C0C2A`, `0x004C0C41` |

A topic slot, category name or header with a `80..BF`, `FE` or `FF` byte where
a character should start therefore loops the counter. INFERRED from the
listings. It was not run. The reads of the `0x01D4` body (`0x800`) and the
`0x01D1` body (`0x800`) were not checked for a counter.

## Retail observations

`xivl-captures:studies/world-party-chat-00c9-contract` reports NUL-terminated,
zero-padded, UTF-8 round-tripping message fields in every retained `0x00C9`
row. The retained `0x013D` samples hold an all-zero string
([census](../resource/display-name-id-zero.md#capture-census)). Neither shows a
full or malformed field, and no tell capture is retained.

## Not established

- How a retail server treats a full field, a partial token or malformed UTF-8.
- Which input path produces the textbox bytes, including IME composition.
- The behavior of `CP_UTF8` conversion on invalid input at `0x00548630`, which
  is an operating system behavior.
- Which code consumes the unvalidated inbound names next, and whether any of
  them can reach the looping counter or the over-reading decoder.
- Whether a counter or decoder runs on received text that still holds control
  token bytes.
- The rules of the optional rewrite `0x00445BB0`.

## Reproduction

Check the executable digest. Find the users of `0x00F3E1F4` and `0x00F3E12C`.
Disassemble `0x00447BC0`, `0x00445C70`, `0x00C99B80`, `0x00445E50`,
`0x00445EE0`, `0x00445220` and `0x004D8560`, then the senders and readers cited
above. For the support desk, list the direct callers of `0x00445E50` and read
the calls before each cited count.
