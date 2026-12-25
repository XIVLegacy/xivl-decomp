# Recruitment and search text transforms and key provenance

The four routines `0x00C99E40`, `0x00C99E80`, `0x00445BB0` and `0x00445C70`
that the recruitment pages left open are text routines. None of them produces
or changes a recruitment key. This page states each as an input to output
transform, records where the recruitment key words come from and where they
travel, names the one consumer found for row bytes `+0x08` and
`+0x10..+0x17`, and records which object the item search city selector reads.

It closes items of
[Recruitment requests and replies](recruitment-request-reply-contract.md#not-established)
and of
[Item search districts](item-search-market-districts.md#not-established).
Payload tables, send gates and script display rules stay on those pages.

## Binary and method

Retail 1.23b `ffxivgame.exe`, 15996808 bytes, PE32 image base `0x00400000`,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Addresses are VAs. Instruction observations come from LLVM objdump listings of
the file. Caller sets come from the zword call index, which reports itself
partial for indirect calls. Constants and tables are Python reads of the file
through the PE section table. The vtable class name comes from
`config/ffxivgame.rtti.json`. No client ran and no capture is cited.

STATIC means read from instructions or data. INFERRED means a join the bytes do
not state. UNPROVED means no evidence was recovered. A is the recruitment
operation object, T the packet dispatcher object, W the `ItemSearchListWidget`.

## Verdict

| Claim | Tier |
| --- | --- |
| `0x00C99E40` and `0x00C99E80` are wrappers of the token-aware text cleaner `0x00C99B80`. They compute no key | STATIC |
| The recruitment comment and name filter are cleaned with flags skip 0, filter 0, U+3000 1 on the cleaner at T `+0x7F8` | STATIC |
| That cleaner, as constructed, has handlers for control token types `0x1A` and `0x2E` only and copies an accepted token verbatim | STATIC |
| Cleaned output is never longer than its input on the outbound flags | STATIC |
| `0x00445C70` is a boolean UTF-8 shape test with no output | STATIC |
| `0x00445BB0` passes the string's own buffer to `0x00458680` and stores the return plus 1 as the string length | STATIC |
| The key words are stored and echoed without arithmetic at the traced sites | STATIC within the scanned range |
| No client code outside that range derives a key | UNPROVED |
| The `0x01C8` sender tests its two arguments with the unsigned 64-bit compare shape | STATIC |
| The key pair is one 64-bit identifier | INFERRED |
| Row `+0x08`, `+0x10` and `+0x14` have one consumer, the `0x01C6` request. They feed no widget field or text | STATIC within the scanned range |
| What row `+0x08`, `+0x10` and `+0x14` mean | UNPROVED |
| The city selector input is the current region of the MapLayoutElement, with the pending region as fallback | STATIC for the read, INFERRED for the receiver identity |

## The cleaner core, `0x00C99B80`

STATIC. The routine takes a receiver and five stack arguments (`RET 0x14`,
`0x00C99E17`): a source C string, an output string, a skip flag, a filter flag
and a U+3000 flag. The receiver's vtable is `0x01108C74`, which RTTI names
`Component::Text::TextCleaner`. It returns AL 1 on success and 0 on failure.
Output is appended as the walk proceeds, so a failed call can leave a partial
output string.

The walk reads the source one unit at a time until NUL (`0x00C99BDB`,
`0x00C99DC9..0x00C99DD1`).

### Text runs

A unit that does not start with `0x02` is a text run that ends before the next
`0x02` or NUL (`0x00C99CD9..0x00C99D09`).

1. The run is copied to a local string and tested with `0x00445C70`. A false
   result fails the call (`0x00C99D15..0x00C99D1C`).
2. When the filter flag is nonzero the run goes through `0x00445BB0`
   (`0x00C99D22..0x00C99D33`).
3. When the U+3000 flag is nonzero, `0x00447ED0` replaces each occurrence of
   the string at `0x01108C6C` with the string at `0x01108C68`
   (`0x00C99D38..0x00C99D8C`). The bytes at `0x01108C6C` are `E3 80 80 00` and
   at `0x01108C68` are `20 00`. The replacement erases by character index and
   count (`0x00447EF2..0x00447F04`, `0x004460A0`), so one three-byte character
   becomes one byte.
4. The run is appended to the output (`0x00C99DB3..0x00C99DC4`).

### Control tokens

A unit that starts with `0x02` is read as `0x02`, type byte, packed length,
payload, `0x03`.

- A type byte of `0x37` or above fails (`0x00C99C00..0x00C99C02`). The type
  indexes the handler vector at receiver `+0x08`, which the base constructor
  `0x00CB33A0` sizes to `0x37` zero entries (`0x00CB33EC..0x00CB33F4`).
- Length byte b below `0xF0`: b must be `0x01..0xD7`. The payload length is
  b - 1 and the length field is one byte (`0x00C99C70..0x00C99C8F`).
- Length byte `0xF0..0xFE`: decoded by `0x00CB2020`, described below. The
  payload length is the decoded value, not reduced by one
  (`0x00C99C3B..0x00C99C51`). `0xFF` fails (`0x00C99C33..0x00C99C35`).
- Null handler: the call fails when the skip flag is zero. Otherwise the walk
  steps over the length field and payload and then one more byte without
  testing it for `0x03`. Nothing is appended
  (`0x00C99C55..0x00C99C6B`, `0x00C99DC9..0x00C99DCC`).
- Nonnull handler: it is called with the payload pointer, the payload length,
  receiver `+0x2C` and the output string (`0x00C99C93..0x00C99CA0`). A zero
  return fails. The byte after the payload must be `0x03`
  (`0x00C99CAA..0x00C99CB1`). The whole token from `0x02` through `0x03` is
  then appended byte for byte (`0x00C99CB7..0x00C99CD2`).

### Packed integer, `0x00CB2020`

STATIC. The lead byte L in `0xF0..0xFE` selects a case through the 15-entry
table at `0x00CB21C8`. Read from the 15 case bodies, the mask (L + 1) & 0xF
names the value bytes present, most significant first: bit 3 is value bits
24..31, bit 2 bits 16..23, bit 1 bits 8..15 and bit 0 bits 0..7. Absent bytes
are zero. The return is the number of bytes consumed including L. Examples:
`F0 xx` is xx, `F1 xx` is xx << 8, `F2 xx yy` is xx << 8 | yy and
`FE aa bb cc dd` is the full big-endian dword. The default arm returns 0
(`0x00CB21C3`), never a negative value, so the sign test at `0x00C99C4B` does
not fire for any lead the caller admits.

### Handlers of the dispatcher's cleaner

STATIC. The constructor `0x00C99F40` builds a three-entry kind table at
receiver `+0x44` holding thunks to vtable cells `+0xA0`, `+0xA4` and `+0xA8`
(`0x00C99FBC`, `0x00C99FDE`, `0x00C9A007`, thunks `0x00C9A110`, `0x00C9A120`,
`0x00C9A130`). Its argument is a list of (type, kind) byte pairs ended by a
zero type. Each pair with kind below 3 copies that kind's thunk into the
handler vector at the type index (`0x00C9A010..0x00C9A06D`).

The dispatcher constructor builds the cleaner at T `+0x7F8` with the list at
`0x01269998` (`0x004DC08A..0x004DC095`). Its bytes are `2E 02 1A 01 00`.

| Token type | Kind | Vtable cell | Target | Accepts |
| --- | ---: | --- | --- | --- |
| `0x1A` | 1 | `0x01108C74 + 0xA4` | `0x00C99AA0` | a payload that is exactly one packed integer |
| `0x2E` | 2 | `0x01108C74 + 0xA8` | `0x00C99AF0` | a payload that is exactly two packed integers |
| any other below `0x37` | none | | | no handler |

Kind 0 (`0x00C99A90`) returns 0 and is not installed by this list. In both
handlers a packed integer is one byte `0x01..0xD7` or a `0xF0..0xFE` form.
Bytes `0x00`, `0xD8..0xEF` and `0xFF` are rejected. The handlers compare the
consumed size with the payload length and write nothing. What the two token
types denote is not established here. The text-command lookups use a second
cleaner with no handlers
([text cleaner](../input/text-command-parser.md#text-cleaner)).

## The two wrappers

STATIC.

| Routine | Stack arguments | Call into `0x00C99B80` | Result |
| --- | --- | --- | --- |
| `0x00C99E40`, `RET 0x14` | input string, output string, skip, filter, U+3000 | source is the input's buffer pointer (`0x00445210`). The four other arguments are forwarded unchanged (`0x00C99E49..0x00C99E63`) | AL. The input string is not modified |
| `0x00C99E80`, `RET 0x10` | string, skip, filter, one unread argument | output is a local string, U+3000 is the literal 1 (`0x00C99EC7..0x00C99EE2`) | On success the local replaces the caller's string (`0x00C99EEB..0x00C99EF2`). On failure the string is unchanged |

`0x00445210` returns the dword at string `+0x00`, the buffer pointer.
`0x004451F0` returns the dword at `+0x08` minus 1, the byte length without the
terminator.

### Recruitment calls

STATIC. Both recruitment senders call `0x00C99E40` on T `+0x7F8` (through
`0x004D75A0`) with skip 0, filter 0 and U+3000 1.

| Field | Call | Copy condition |
| --- | --- | --- |
| `0x01C3` comment, record `+0x3C` | `0x004BC348..0x004BC365` | success and length below `0x180` (`0x004BC36A..0x004BC37F`) |
| `0x01C7` name filter, record `+0x12` | `0x004BF376..0x004BF393` | success and length below `0x20` (`0x004BF398..0x004BF3AB`) |

The transform of these two fields is therefore:

- Text bytes are copied unchanged, except that each U+3000 becomes one
  `0x20`.
- A `0x1A` or `0x2E` token that its handler accepts and that ends in `0x03`
  is copied unchanged.
- Any other `0x02` token, a malformed token, or a text run that `0x00445C70`
  rejects fails the call, and the wire field stays zero.

No step adds bytes, so the output is never longer than the input. The cleaner
itself therefore cannot grow a 360-byte input past the `0x17F` copy bound. The
filter flag is zero on both calls, so `0x00445BB0` is not reached for outbound
recruitment text.

### `0x004D8560`

STATIC. This is the received chat line helper, not a recruitment routine. It
calls `0x00C99E80` on T `+0x7F8` with skip 1 and the filter flag taken from
`0x004B4ED0` on T `+0x17430` (`0x004D8565..0x004D8580`). `0x004B4ED0` returns
whether `0x00443E40(2, 7, 1)` is nonzero. The rest of the helper is recorded
under [chat, tell and say](wire-text-encoding.md#chat-tell-and-say) and
[what the four cases share](chat-clientbound-records.md#what-the-four-cases-share).

## `0x00445C70`, shape test

STATIC. Input is a string object in ECX. Output is AL only. It walks the
buffer to NUL (`0x00445C70..0x00445CE7`).

| Lead byte | Declared length |
| --- | ---: |
| `0x01..0x7F` | 1 |
| `0x80..0xBF` | reject |
| `0xC0..0xDF` | 2 |
| `0xE0..0xEF` | 3 |
| `0xF0..0xF7` | 4 |
| `0xF8..0xFB` | 5 |
| `0xFC..0xFD` | 6 |
| `0xFE..0xFF` | reject |

Each following byte of a sequence is tested with mask `0x80` only
(`0x00445CD0..0x00445CD3`). A clear bit 7, which includes NUL, rejects. An
empty string returns 1. Further consequences are on
[the validator](wire-text-encoding.md#validator-0x00445c70).

## `0x00445BB0`, in-place filter call

STATIC. Input is a string object S in ECX. The routine reads the TLS block of
the current thread through the index at `0x01363F38`, takes the dword C at
that block `+0x08`, and calls `0x00458680(C, S buffer, S length - 1)` with
caller cleanup (`0x00445BB0..0x00445BDB`). It stores the return plus 1 at S
`+0x08` (`0x00445BD8..0x00445BDE`). It passes no capacity and writes no other
S field. The string's cached character count at `+0x0C` and its valid byte at
`+0x10` (`0x00445EC7..0x00445ECB`) are left as they were.

The rules of `0x00458680`, the binding of C and the resource it reads are on
[Text word filter](../resource/text-word-filter.md). INFERRED: because the
callee receives the buffer pointer with no capacity argument, it rewrites in
place and the output length is at most the input length. `0x00458680` was not
read for this page.

Direct callers by the zword index, matched by a scan of the code section for
rel32 calls to the entry, are `0x00C99D33` (the cleaner), `0x004C9CA9` (the
`0x01C8` comment), `0x006912F0`, `0x00797F7B` and `0x008D9738`. The last
three were not traced.

## Recruitment key words

STATIC within the listing `0x004B4000..0x004D2000`. At the sites below a key
word is loaded, stored, compared with zero or passed on. None applies
arithmetic, a shift, a mask or a table to it. The only nonzero stores to the
key cells are copies from a server reply. Code outside that listing was not
scanned.

| Step | Locator | Operation |
| --- | --- | --- |
| `0x01C5` reply `+0x00`, `+0x04` | `0x004B5EFA..0x004B5F05` | stored at A `+0x88`, `+0x8C` when reply byte `+0x0D` is 1, else both zeroed |
| `0x01C7` reply row `+0x00`, `+0x04` | `0x004B5FA0..0x004B5FA9` | stored at A `+0x98 + 0x50*i`, `+0x9C + 0x50*i` |
| `0x01C8` request `+0x00`, `+0x04` | `0x004B7B85..0x004B7BAA` | first argument at `+0x00`, second at `+0x04` |
| `0x01C6` request `+0x00`, `+0x04` | `0x004C0A9C..0x004C0AC8`, `0x004B7CE5..0x004B7CF4` | row `+0x00`, `+0x04` of the row index saved at owner `+0x38` |

The `0x01C8` reply and the `0x01C6` reply carry no key
([reply layouts](recruitment-request-reply-contract.md#reply)). The `0x01C3`,
`0x01C4` and `0x01C5` requests carry no key either. The callers that pick the
`0x01C8` arguments are on
[Map 0x01C8 caller inputs](recruitment-1c8-caller-inputs.md).

The `0x01C8` sender tests its two arguments as one unsigned 64-bit quantity
against zero: the second argument is tested first with `JA`, then the first
with `JBE` (`0x004B7B85..0x004B7B91`). Nothing is sent when both are zero.
The same compare shape guards A `+0x8C` and `+0x88` at
`0x004C81F9..0x004C8207` and `0x004C8484..0x004C848C`.
INFERRED: the pair is one 64-bit identifier in the source, low dword at
`+0x00`, and zero is the client's "no recruitment" value.
[The semantic boundary](recruitment-1c8-caller-inputs.md#semantic-boundary)
of the caller page still applies: the geometry alone does not prove one
logical identifier. What the value names on the server is UNPROVED.

## Row bytes `+0x08` and `+0x10..+0x17`

STATIC. The `0x01C7` consumer copies row `+0x08` to cache row `+0x08` and row
`+0x10`, `+0x14` to cache row `+0x10`, `+0x14` (`0x004B5FAC..0x004B5FB9`).
Row `+0x0C` is not copied, and the cache was zero-filled
(`0x004B5F55..0x004B5F63`).

A linear listing of `0x004B4000..0x004D2000` holds one read site of those
cache cells. At `0x004C0A86..0x004C0ACC` the accept path loads, for the saved row
index I, the dwords at A `+0xA0 + 0x50*I` (row `+0x08`), A `+0xA8 + 0x50*I`
(row `+0x10`) and A `+0xAC + 0x50*I` (row `+0x14`), and passes them with the key pair to the `0x01C6` builder `0x004B7CC0`. The builder
places them at request `+0x08`, `+0x10` and `+0x14`
(`0x004B7CF1..0x004B7D19`). Request `+0x0C` is not written by either routine.

The list projection in `0x004BD170` reads row `+0x18` through `+0x29` by
indexed displacement (`0x004BD7E0`, `0x004BDAA9`, `0x004BDD71`, `0x004BE03A`,
`0x004BE2F3`, `0x004BE5BD`) and passes each to `0x004B6430`, which this page
treats as the boundary into widget property code and does not trace. It reads
the name through the base form A `+0x98`, row offset, `+0x2A`
(`0x004BD493..0x004BD4A6`). The listing holds no read of row `+0x08`, `+0x10`
or `+0x14` in that function. Within the scanned forms those bytes therefore
reach no widget field and no text, and the server gets them back in the accept
request. Their meaning is UNPROVED.

The scan is by indexed displacement, by the computed `0x50*I + 0xA0` form and
by uses of the cache base A `+0x98`. The two other base uses,
`0x004C424A` and `0x004C99A0`, are zero fills of `0x968` bytes. A reader that
walks the cache through a saved row pointer, or a block copy of the cache,
would not be found by it.

## Item search city selector source

STATIC. `0x0051A530` loads the object at `[[W+0x2C]+0x7C]`, calls
`0x004D7390` on it and reads the result's dword `+0x94`, or `+0xAC` when that
is zero (`0x0051A541..0x0051A55A`). `0x004D7390` returns the dword at
receiver `+0x4E0`. The raw value is stored at W `+0x1220` before any mapping
branch is taken (`0x0051A563`), so an unmapped value stays there as read.

The object at dispatcher `+0x4E0` is the current MapLayoutElement
([layout element](seam-layout-staging.md#layout-element)). Its `+0x94` is the
current region and `+0xAC` the pending region staged by a SetMap that has not
been consumed
([retained region](seam-layout-staging.md#static-retained-region-and-weather-publication)).
INFERRED: the receiver `[[W+0x2C]+0x7C]` is that dispatcher. The same
pointer chain is the receiver of the neighbouring getter `0x004D73B0`
(`0x0051A9A1..0x0051A9A9`), which reads receiver `+0x4F4`
([text search](item-search-market-districts.md#text-search)). On that
reading the selector is the current region, or the pending region while the
current one is zero.

## What a server must send

For a `0x01C7` reply to be accepted and listed (STATIC unless marked):

- The row count at `+0x960` is at most 30. The consumer has no bound
  ([count bound](recruitment-request-reply-contract.md#where-the-count-is-bounded)).
- Each listed row needs a nonzero key pair at `+0x00`, `+0x04`. A details
  request for a zero pair is never sent (`0x004B7B85..0x004B7B91`). INFERRED:
  such a row is still listed, since the scanned projection has no key read.
- The key is the only handle the client returns in `0x01C8`. Row `+0x08`,
  `+0x10` and `+0x14` come back only in `0x01C6`, unchanged.
- The name at row `+0x2A` is read as a C string with length -1 and handed to
  `0x00537DE0` with no call to the validator, cleaner or filter in between
  (`0x004BD493..0x004BD51D`). `0x00537DE0` is not traced here. The name
  layout and its terminator are on
  [the result list](recruitment-request-reply-contract.md#0x01c7-result-list).
- The consumer writes operation value 10 whatever the previous value was
  (`0x004B601D`). There is no sequence or key check that could reject a row.

For a `0x01C8` reply (STATIC unless marked):

- The status byte and the comment bounds are on
  [the reply layout](recruitment-request-reply-contract.md#reply).
- The comment at `+0x040` reaches no call to the cleaner or `0x00445C70`
  between its string construction and its length read
  (`0x004C9C75..0x004C9CB2`). When `0x00443E40(2, 7, 1)` returns nonzero it
  goes through `0x00445BB0` (`0x004C9C8C..0x004C9CA9`).
- The reply carries no key, so the client applies it to whatever details
  request is pending. INFERRED: replies must arrive in request order.

For text a server receives in `0x01C3` and `0x01C7`: each text run has passed
the shape test and holds no U+3000, and the field can hold intact `0x02 0x1A`
and `0x02 0x2E` tokens. Token payload bytes are not covered by either rule. A
field that failed cleaning is not copied, so it keeps the zero bytes of the
cleared record
([recruitment](wire-text-encoding.md#recruitment)), not a truncated string.

## Leads for a server implementation

- A details request for key pair 0 is never sent, so a server should not
  issue 0 as a key.
- An all-zero comment or name filter can mean rejected text, not an empty
  input. The request does not tell the two apart.
- Request `0x01C6 +0x0C..+0x0F` is not written by the builder `0x004B7CC0`,
  so it carries whatever its stack frame held and should be ignored.
- The details comment gets no shape test on receipt. Echoing stored bytes
  that did not come through a client cleaner can hand malformed UTF-8 to
  `0x00445BB0` and to the display code.

## Open

- The meaning of the 64-bit key and of row `+0x08`, `+0x10` and `+0x14` on
  the server. No client code interprets them.
- What token types `0x1A` and `0x2E` denote, and which editor action inserts
  them into a comment.
- The behavior of `0x00458680` when C is null, and whether a positive filter
  match can change the byte length.
- A reader of the row cache through a saved pointer or a block copy, outside
  the scanned displacement forms.
- Whether any code outside `0x004B4000..0x004D2000` reads or transforms a key
  word or the row cache.
- Whether the handler vector of the cleaner at T `+0x7F8` is written after
  construction.
- What `0x00537DE0` and `0x004B6430` do with the row values they receive.
- The three untraced callers of `0x00445BB0`.
- A direct instruction proof that `[[W+0x2C]+0x7C]` is the packet dispatcher.
- Live behavior. No recruitment or item search exchange was observed.

## Reproduction

1. Check the executable digest.
2. Disassemble `0x00C99B80..0x00C99F3E`, `0x00C99F40..0x00C9A087`,
   `0x00C99A90..0x00C99B79`, `0x00CB2020..0x00CB21C7`, `0x00445BB0`,
   `0x00445C70`, `0x00447ED0` and `0x004D8560`.
3. Read the bytes at `0x01108C68`, `0x01108C6C`, `0x01269998`, the case table
   at `0x00CB21C8` and the vtable cells `0x01108C74 + 0xA0..0xA8`.
4. Disassemble the calls at `0x004BC348`, `0x004BF376`, `0x004C9C8C`, the
   consumers `0x004B5EF0` and `0x004B5F50`, the senders `0x004B7B60` and
   `0x004B7CC0`, and the accept site `0x004C0A86`.
5. List `0x004B4000..0x004D2000` and search it for the displacements
   `0x88`, `0x8C`, `0x98`, `0x9C`, `0xA0`, `0xA8` and `0xAC` on a register or
   indexed base.
6. Disassemble `0x0051A530`, `0x0051A9A1..0x0051A9A9` and `0x004D7390`.
