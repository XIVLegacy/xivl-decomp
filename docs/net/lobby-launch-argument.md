# Launch argument contract

`ffxivgame.exe` starts only when its command line carries an encrypted `sqex`
argument whose decoded list holds a recent tick count. This page gives the
argument grammar, the key, the keys that `WinMain` reads, the failure results
and the path of the session id into the lobby.

## Binary and method

The executable is FINAL FANTASY XIV 1.23b `ffxivgame.exe`, 15996808 bytes,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
PE32 image base `0x00400000`. Addresses are VAs. Ghidra 12.1.4 disassembly,
decompiler output, cross references and mapped PE reads supplied the
observations. Statements are read from instructions or data unless marked
INFERRED or UNKNOWN. No client ran for this page.

## What the command line must hold

`WinMain` is `0x00403640`. The CRT startup calls it at `0x009D4B3C`, and it
passes its command line argument to the decoder `0x00450CC0`
(`0x004036F0..0x00403712`). `WinMain` passes its launch check when all of the
following hold.

1. The command line is longer than 8 bytes (`0x00450D3B..0x00450D41`).
2. It contains `sqex` (`0x00F676B8`). The first occurrence is used, so other
   text may precede it (`0x00450D47..0x00450D57`).
3. The decrypted list has a key made of a space and `T`, shown here as `" T"`.
4. The value of that key is a tick count that passes the
   [tick gate](#tick-gate).

No other list key is required. See [keys read](#keys-read).

## Envelope

```text
sqex MMMM PAYLOAD [C] ////
```

The spaces above separate the fields and are not part of the argument.

| Field | Rule |
| --- | --- |
| `MMMM` | the 4 characters after `sqex`, parsed as an unsigned decimal by `0x0044FAF0` (`0x00450D66..0x00450DA1`). A non-digit gives 0 |
| `PAYLOAD` | starts 8 bytes after `sqex` |
| `C` | one check character, taken only when the mode is 2 and `////` is present (`0x00450DCD..0x00450DF3`) |
| `////` | optional end marker (`0x00F67690`). It is searched from offset 0 of the command line, so it must not occur before the end of the payload (`0x00450DB7..0x00450DC2`) |

With `////` the payload ends before the marker, and in mode 2 before the
character that precedes the marker (`0x00450DE2`, `0x00450E47..0x00450E49`).
Without it the payload runs to the end of the string and there is no check
character.

### Modes

| `MMMM` | Key | Check character |
| --- | --- | --- |
| 1 | the 12 bytes `/a8h4mc9gf.x` (`0x00F67698`, stored by the constructor `0x00450210`) | not taken. A character before `////` is part of the payload |
| 2 | 8 bytes derived from the tick | taken when `////` is present |
| any other | 8 bytes derived from the tick | not taken |

Mode 1 takes its key length from the stored string (`0x00450E9E..0x00450EA7`).
The other modes use 8 (`0x00450DF9`). Both modes still need `" T"` and the
tick gate. The client's own [encoder](#the-clients-own-encoder) is set to
mode 2 by the constructor (`0x004502B1`). UNKNOWN: which program emits mode 1.

### Key derivation and check character

`0x0044FBC0` builds the derived key.

1. It reads `GetTickCount` and clears the low 16 bits
   (`0x0044FBDF..0x0044FBE8`).
2. It formats that value with `%08x`. The 8 ASCII characters are the key
   (`0x0044FBEB..0x0044FBFC`).
3. The check index is bits 16 through 19 of the value
   (`0x0044FC01..0x0044FC05`).

`0x0044FA30` maps index 0 through 15 to these characters, through 16 offsets
at stride 16 from `0x01266EF8` into the string at `0x01266EB8`:

```text
fX1pGtdS5CAP4_VL
```

If the argument carries a check character that differs from the client's, the
client subtracts `0x10000` once and formats the key again
(`0x0044FC0B..0x0044FC3D`). Any differing character causes this one step, and
there is no second step. The sender's block of 65536 ms must therefore equal
the client's block or the one before it. Without a check character only the
client's current block decrypts. `!` is the internal marker for no check
character, so a literal `!` in that position acts as none.

### Payload encoding and cipher

`0x0045A1D0` decodes base64. It accepts `A-Z`, `a-z`, `0-9`, and takes `-` or
`+` as 62 and `_` or `/` as 63. It stops at `=` or at any other byte. A final
group of 2 or 3 characters yields 1 or 2 bytes. Because `/` is in the alphabet,
a payload that uses it can collide with the `////` marker.

The cipher is Blowfish (`0x0045ABF0` key schedule, `0x0045ABB0` decrypt):

- The initial P array at `0x01267278` and S boxes at `0x012672C0` equal the
  standard tables derived from the digits of pi.
- The key cycles over the P words, packed big-endian. Key bytes are sign
  extended, which has no effect on ASCII keys.
- Each 8-byte block is loaded as two little-endian dwords, unlike the usual
  big-endian convention.
- ECB, with no IV. Only the whole blocks are decrypted. A trailing 1 to 7 bytes
  are copied unchanged.

The decrypted buffer is read as a C string (`0x00450F08..0x00450F31`). It is
allocated at the decoded length with no added terminator, so the plaintext
must contain a zero byte.

## List grammar

`0x00450340` splits the string. It starts in the key state. Separators are two
characters that begin with a space.

| Input | Effect |
| --- | --- |
| space, `=` | the value state begins |
| space, `/` | the pair is stored and a new key begins |
| space, `T` | `" T"` is appended to the key buffer, in either state |
| space, other byte, key state | both bytes are appended to the key |
| space, other byte, value state | only the second byte is appended, so two spaces give one literal space |
| space as the last byte | the pair is stored |
| any other byte | appended to the current buffer |

A bare `=` or `/` with no space before it is literal. At the end of the string
the last pair is stored when both its key and value are nonempty
(`0x004506B4..0x004506D0`). Storing an empty value removes the key, and a
repeated key keeps the last value (`0x004502D0`).

The form the client's own encoder produces for its keys is:

```text
 T =<ticks> /NAME =<value> /NAME =<value>
```

The first byte is a space, and the key of the first pair is `" T"`.

## Keys read

The parsed list is a local of `WinMain`. Its readers are two calls to
`0x00450060` and one to `0x0044FC60`, and cross references find no other
caller of either.

| Key | Reader | Use |
| --- | --- | --- |
| `" T"` | `0x0044FCC0` through `0x0044FC60` | [tick gate](#tick-gate) |
| `SESSION_ID` (pointer cell `0x012651A8`) | `0x0040378E..0x004037DC` | [session id](#session-id) |
| `SERVER_UTC` (pointer cell `0x012651AC`) | `0x004037F4..0x00403878` | unsigned decimal, see [SERVER_UTC](wire-protocol.md#server_utc-and-lobby-client-number-paths) |

Neither `SESSION_ID` nor `SERVER_UTC` is tested for presence. An absent
`SERVER_UTC`, or one with a non-digit, is stored as 0. The cells `0x012651A0`
(`REGION`) and `0x012651A4` (`LANG`) have no cross reference. `WinMain` reads
neither key from the argument. The only reference to the `GetCommandLineA`
import is the CRT startup (`0x009D4AD7`). Names are matched exactly and are
case sensitive.

## Tick gate

`0x0044FCC0` reads the `" T"` value, parses it with `0x0044FAF0` and calls
`GetTickCount` (import cell `0x00F3E1BC`). With `T` the parsed value and `now`
the call result, it passes only when all of these hold:

- the value is nonempty and all digits
- `T` is not 0 and fits in 32 bits (`0x0044FCF7..0x0044FD03`)
- `T <= now`, unsigned (`0x0044FD05..0x0044FD07`)
- `now - T <= 60000`, that is `0xEA60` (`0x0044FD14..0x0044FD23`)

A second arm runs when `now <= 60000` (`0x0044FD0D..0x0044FD12`,
`0x0044FD2D..0x0044FD56`). It adds `2^32` to `now`, and to `T` when
`T <= 60000`, then applies the same window. It never admits a `T` from before
the counter wrapped, because such a `T` exceeds `now` and fails at
`0x0044FD07` first. The arm therefore accepts nothing that the plain
comparison would reject. The key derivation does wrap, since a retreat from
block 0 gives `ffff0000`, but the gate still rejects the old tick.

INFERRED: a sender must take `T` from the same `GetTickCount` clock that the
client process sees, and no later than the client reads it. The parser does
not tie `T` to the block used for the key.

## Failures

Both failures return from `WinMain` before the game objects are built. No
dialog call lies on either path.

| Condition | Return value | Site |
| --- | ---: | --- |
| length 8 or less, or no `sqex` | 12 | `0x00403733..0x004039FA` |
| no `" T"`, a bad value, or a failed window | 11 | `0x00403744..0x00403784` |

The normal path returns 0 (`0x004039BF`). INFERRED: the CRT passes the return
value to the process exit status.
The CRT call site and the other paths that return 0 are on
[process startup order](../resource/process-startup-order.md).

The decoder reports success when rules 1 and 2 hold and at least 4 characters
follow `sqex`. A wrong key, a wrong mode or a block that is too old produces an
unreadable list, and the usual result is 11.

With fewer than 4 characters after `sqex`, the payload substring starts past
the end of the string (`0x00450E1A..0x00450E2E`), and the string assignment
`0x00404040` takes its range error call `0x009D046D`. INFERRED: this raises a
C++ exception instead of returning 12. No handler outcome was traced.

Both failure paths return without the calls that the normal path makes to
restore the `SystemParametersInfoA` screen saver setting (`0x0040396C`).

## Session id

`WinMain` hands the `SESSION_ID` value and the `SERVER_UTC` number to
`0x0044CB50` (`0x0040386E..0x00403878`). That routine copies 56 bytes from the
value to the global buffer at `0x0132CE84`. The copy does not write the byte
after them, `0x0132CEBC`, which is zero in the image.

- A value of 56 characters is held whole. A longer value is cut at 56.
- A shorter value ends at its own terminator.
- A missing value leaves an empty string. Startup continues.

The direct cross references to the buffer are `0x0044CB50`, the login result
callback `0x0044C910`, and readers at `0x0088646C`, `0x006B12C5`,
`0x006B1346`, `0x006B169B` and `0x006B1771`.

### To the lobby

The BootupManager command arms use the buffer as follows. The command table is
at `0x006B25EC`.

- Command 28 (`0x006B1346`): a nonempty buffer queues phase selector `0x12`
  and the [lobby dial](lobby-dial-refusal-and-error-text-suffix.md). An empty
  buffer launches the login program, see below.
- Command 37 (`0x006B1680`): an empty buffer ends the command. Otherwise it
  dials, then submits the session at `0x006B1771..0x006B17AC`.
- Command 27 (`0x006B1274`) submits the session at
  `0x006B12C5..0x006B1300`. It does not test the buffer for empty.

Both submissions copy the buffer into a string and pass it to `0x004E0690`.
That wraps it as `ScalarTypeLoginParam<Sqex::Misc::Utf8String,2>`
(`0x004E3B90`, type word 2 at `+4`). The sender `0x00DA9880` switches on that
type word through the table at `0x00DA9EAC`, and type 2 reaches `0x00DA98F0`,
which builds lobby `c2s 0x0005`. `strncpy` of 64 bytes places the string at
application payload offset `0x10` (`0x00DA9945..0x00DA996A`). The other text
fields and header values of that record are outside this page. A rejected
session arrives as a
[lobby reply error](lobby-reply-error-classification.md).

The launch argument is therefore not the only source of the id. On the login
result `0x53510001`, `0x0044C910` replaces the buffer with 56 lowercase hex
characters made from 28 bytes of the result, and writes a terminator.

## The client's own encoder

With an empty buffer, command 28 calls `0x0044CB80` (`0x006B1410`), which
starts `ffxivlogin.exe` with `CreateProcessA`. The application name is null.
The command line is the bare name `ffxivlogin.exe`, a space and an argument
built by `0x004507B0` (`0x0044D0A2..0x0044D16D`). The routine also joins the
client's module directory with that name, but it does not pass the joined path
to the call. The argument builder is the inverse of the decoder and confirms the
grammar:

- it adds `" T"` with the decimal `GetTickCount` (`0x00450740`)
- the caller adds `HWND`, `REGION`, `LANG`, and `SERVER` when nonempty
- `0x0044FD60` doubles each space in those names and values
- it encrypts the string with its terminator (`0x0045AB60`), whole blocks only
- it encodes with `-` and `_` and pads with `=` (`0x00459F00`)
- it writes `sqex%04d`, the payload, the check character when the mode is above
  1, then `////`

## Unknown

- What the retail launcher placed in the list beyond the keys above.
- Whether any retail program used mode 1 or an argument without `////`.
- How a server validates the `SESSION_ID` text.
- The behavior of `ffxivlogin.exe` on the argument it receives is not
  traced here. See [login-host-contract.md](login-host-contract.md).
