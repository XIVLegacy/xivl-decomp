# 1.23b lobby crypt engine

Retail 1.23b `ffxivgame.exe` has SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`. It is a
PE32 image with base `0x00400000`. Every address on this page is a VA.

The observations come from static analysis with the Ghidra 12.1.4 decompiler
and disassembly listing. The Ghidra listing holds no instructions for the part
of `0x00DA1670` after `0x00DA16E8`, for the switch targets of `0x00DA25D0`,
or for `0x00DA0EB0` and `0x00DA0EE0`. Those ranges were read from a direct
x86-32 decode of the same file bytes. Decompiler output was treated as a lead
and each statement below was read from the instructions or data. Nothing here
was checked in a running client or against a capture.

## What this page covers

The page records the nine virtual slots of `LobbyCryptEngine`, the state that
gates its cipher, the cipher call shape, and the exact byte ranges that the
lobby send and receive paths pass to it. It also records where the Zone and
Chat connection managers differ.

Related pages:

- [wire-protocol.md](wire-protocol.md) holds the vtable slot catalog, the
  embedded Blowfish data, and the key-derivation input.
- [lobby-acknowledgement-consumer.md](lobby-acknowledgement-consumer.md)
  follows the type-10 record after slot 4.
- [setup-record-builders.md](setup-record-builders.md) covers the type 1, 2, 9
  and 10 builders.
- [stream-record-parser-pair.md](stream-record-parser-pair.md) covers the two
  sibling parsers at `0x00DAF5B0` and `0x00DB35E0`.
- [lobby-launch-argument.md](lobby-launch-argument.md) identifies the routines
  at `0x0045ABF0` and `0x0045ABB0` as Blowfish from their tables.

## Static evidence

### Classes and construction

Vtable `0x01127698` is
`LobbyCryptEngine@ServiceConsumerConnectionManager@LobbyProtoChannel`. Its
base vtable `0x01127670` is `CryptEngineInterface` nested in
`ConnectionManagerTmpl<LobbyProtoUp,LobbyProtoDown>`. The base vtable has slot
0 at `0x00DA1C60` and slots 1 through 8 all at `0x009D364D`. The file holds
exactly two RTTI names that contain `CryptEngine`, and both are these Lobby
names.

The engine is embedded in the Lobby manager at manager `+0x80`
(`lea ebp,[esi+0x80]` at `0x00DA1997`). The constructor does this:

| VA | Effect |
|---|---|
| `0x00DA19AE` | writes vtable `0x01127698` to the engine |
| `0x00DA19B5` | writes zero to engine `+0x30` |
| `0x00DA19B8` | clears `0x2C` bytes at engine `+0x04` |
| `0x00DA19C0` | writes `0x12345678` to engine `+0x04` |
| `0x00DA19C6` | writes `0x3E8` to engine `+0x0C` |
| `0x00DA1A8C` | stores the engine address at manager `+0x78` |

Every transport call site below reaches the engine through manager `+0x78`
behind a null test.

### Slot roles

| Slot | VA | Observed behaviour |
|---:|---|---|
| 0 | `0x00DA1E40` | Deleting destructor. |
| 1 | `0x00DA1590` | Called by the type-9 builder `0x00DB2BD0` at `0x00DB2CC2`. Its body is covered in [wire-protocol.md](wire-protocol.md). |
| 2 | `0x00DA1640` | Writes the string at `0x01127514`, `***** InitializeSecureSession(SETUP)`. Reads neither `this` nor an argument. Returns `EAX = 0` (`0x00DA1665`) with `ret 0xc`. |
| 3 | `0x00DA0F10` | `xor al,al` then `ret 8`. |
| 4 | `0x00DA1670` | Key derivation and type-10 decipher. See below. |
| 5 | `0x00DA0F20` | `xor al,al` then `ret 8`. |
| 6 | `0x00DA18D0` | Encipher. Writes the string at `0x0112757C`, `***** EnctyptPackedPacket`, on every call. |
| 7 | `0x00DA0F30` | Decipher. No logging call. |
| 8 | `0x00DA1920` | Writes the string at `0x01127598`, `CloseSession`, and its one argument. Returns `AL = 1` (`0x00DA1951`) with `ret 4`. `ECX` is overwritten at `0x00DA1938` before any read of `this`, and no field is written. |

### Slot 4

In order:

1. It writes the string at `0x0112753C`.
2. It passes the old value of engine `+0x30` to `0x009D1B17` with no null
   test (`0x00DA16E4` to `0x00DA16E8`) and zeroes the field (`0x00DA16FA`).
3. It hashes `0x2C` bytes at engine `+0x04`. The calls are `0x00D39A50` on a
   stack context, `0x00D3A1D0` with the buffer and `0x2C` (`0x00DA1741` to
   `0x00DA1748`), and `0x00D3A280` into a 16-byte stack buffer (`0x00DA174D`
   to `0x00DA1756`). `0x00D39A50` writes `0x67452301`, `0xEFCDAB89`,
   `0x98BADCFE` and `0x10325476` and zeroes two count dwords. The final step
   appends an 8-byte little-endian bit count and emits 16 bytes.
4. It allocates `0x1048` bytes through `0x009D1B35` (`0x00DA17B3` to
   `0x00DA17C9`) and calls `0x0045ABF0` on the block with the digest and
   `0x10` (`0x00DA17E4` to `0x00DA17ED`).
5. It stores the result at engine `+0x30` (`0x00DA1801`). The stored value is
   zero when the allocation failed (`0x00DA17F4`).
6. It copies `0xA4` dwords of the input record to the stack (`0x00DA1838` to
   `0x00DA1844`).
7. With a non-null context it calls `0x0045ABB0` with source and destination
   both at copy `+0x10` and length `0x280` (`0x00DA1848` to `0x00DA185A`).
8. It fills the output with word `0x38`, word type `2`, three header dwords
   and 8 dwords from copy `+0x1C` (`0x00DA185F` to `0x00DA189B`) and returns
   `AL = 1`. A null context returns `AL = 0` (`0x00DA18A1`).

### Slots 6 and 7

Both take three stack arguments and end with `ret 0xc`. The first argument is
never read.

| Step | Slot 6 | Slot 7 |
|---|---|---|
| Load context from engine `+0x30` and test | `0x00DA18F8` to `0x00DA18FF` | `0x00DA0F30` to `0x00DA0F35` |
| `movzx eax, word [esp+0xc]` | `0x00DA1901` | `0x00DA0F37` |
| `and eax,0xFFFFFFE0` | `0x00DA1906` | `0x00DA0F3C` |
| Push length, buffer, buffer and call | `0x0045AB60` at `0x00DA1910` | `0x0045ABB0` at `0x00DA0F46` |
| `AL = 1` on both paths | `0x00DA1915` | `0x00DA0F4B` |

The length is the low word of the third argument, masked to a multiple of
`0x20`. Source and destination are the same pointer. When the context is zero
the cipher call is skipped, the buffer is left as it is, and `AL = 1` is still
returned.

### Cipher outer loops

`0x0045AB60` and `0x0045ABB0` take `ECX` as the context and stack arguments
source, destination and length. If source and destination differ they call
`0x009D4600` with destination, source and length (`0x0045AB73` to
`0x0045AB78`, `0x0045ABC3` to `0x0045ABC8`). The block count is
`sar edi,3` (`0x0045AB80`, `0x0045ABD0`). Each iteration calls the block
routine with a pointer and the pointer plus 4, then advances by 8. The block
routine is `0x0045AAC0` for encipher and `0x0045AA30` for decipher
(`0x0045AB87` to `0x0045AB9B`, `0x0045ABD5` to `0x0045ABE7`). No value is
carried from one iteration to the next. A tail of length mod 8 bytes is never
passed to the block routine.

The block routine loads and stores each half as a little-endian dword with no
byte swap (`0x0045AAC7`, `0x0045AAD0`, `0x0045AB41`, `0x0045AB47`), runs
`0x10` rounds, and uses subkeys at context `+0x00` through `+0x44` and four
tables at context `+0x48`, `+0x448`, `+0x848` and `+0xC48`.

### Receive path

`0x00DA25D0` pushes manager `+0x78` as the third argument of the parser
`0x00DA2330` (`0x00DA2654` to `0x00DA2664`).

The parser jump table at `0x00DA25A4` is indexed by type minus 1:

| Type | Target | Engine call |
|---|---|---|
| 1 | `0x00DA23DD` | none |
| 2 | `0x00DA2437` | none |
| 3 | `0x00DA24E6` | slot 7 |
| 4, 5, 6 | `0x00DA2586` | none, the record is skipped |
| 7, 8 | `0x00DA2491` | none |
| 9 | `0x00DA240A` | none |
| 10 | `0x00DA2464` | none |

Types 1 and 2 copy a record only when its size is `0x38`, types 7 and 8 when
it is `0x18`, type 9 when it is `0x278` and type 10 when it is `0x290`.

The type-3 branch does this:

1. It obtains a packet object from `0x00DA22C0` with `0x3C0` and `0`
   (`0x00DA24F1` to `0x00DA24FA`).
2. It writes record dword `+0x04` to packet `+0x14` and record dword `+0x08`
   to packet `+0x18` (`0x00DA2509` to `0x00DA2512`).
3. It copies record size minus `0x10` bytes from record `+0x10` into the
   buffer at packet `+0x24` through `0x009D4600` (`0x00DA2515` to
   `0x00DA252D`).
4. It stores record size minus `0x10` at packet `+0x20` (`0x00DA2542`).
5. If the third stack argument is non-null (`0x00DA2536`, tested at
   `0x00DA2540`) it calls vtable `+0x1C` at `0x00DA255D`. The arguments are
   record dword `+0x04`, the packet buffer, and the 16-bit value record size
   minus `0x10` (`0x00DA2547` to `0x00DA255C`). The return value is not
   tested.

The deciphered range is therefore the first
`(record_size - 0x10) & ~0x1F` bytes of the copy. That equals record offsets
`0x10` up to `0x10 + ((record_size - 0x10) & ~0x1F)`. Up to 31 trailing bytes
are left as received. The 16-byte record header and the stream buffer are not
modified by this path.

`0x00DA25D0` then dispatches through the table at `0x00DA27F0`:

| Type | Target | Observed |
|---|---|---|
| 1 | `0x00DA26A9` | continues to `0x00DAF430` |
| 2 | `0x00DA2730` | continues to `0x00DB34A0` |
| 3 to 6 | `0x00DA27D5` | |
| 7 | `0x00DA27B0` | |
| 8 | `0x00DA2678` | |
| 9 | `0x00DA26D4` | null-tests manager `+0x78`, calls vtable `+0x08` with three arguments (`0x00DA26DE` to `0x00DA26EF`), tests the result at `0x00DA26F3`. A zero result or a null engine takes the path at `0x00DA26F7`. |
| 10 | `0x00DA275A` | null-tests manager `+0x78`, calls vtable `+0x10` with three arguments (`0x00DA2767` to `0x00DA2775`). `AL = 0` or a null engine calls `0x00DA1C20` (`0x00DA2784`). |

Slot 2 returns zero in this client, so the type-9 case always takes the path
at `0x00DA26F7`.

### Send path

`0x004E4320` builds the type-3 record. `0x004E4840` supplies the engine from
manager `+0x78` at `0x004E4904`.

1. `EDI` is the word at packet `+0x20`, the unpadded payload length
   (`0x004E434F`).
2. The record size is `(len + 0x13) & 0xFFFC` (`0x004E4357` to
   `0x004E435A`).
3. An empty send buffer first receives a 16-byte zeroed frame header with
   byte `+0x00` set to 1 and word `+0x04` set to `0x10` (`0x004E439A` to
   `0x004E43C9`).
4. The record header is word size, word type `3`, dword `+0x04` from packet
   `+0x14`, dword `+0x08` from packet `+0x18`, and dword `+0x0C` from stack
   slot `[esp+0x24]` (`0x004E43CD` to `0x004E43FE`). The function writes
   `[esp+0x20]` and never writes `[esp+0x24]`.
5. The payload is copied from the buffer at packet `+0x24` for `len` bytes
   (`0x004E440B` to `0x004E441A`).
6. If the engine argument is non-null (`0x004E4425`) the function calls
   vtable `+0x18` at `0x004E443C`. The arguments are the packet `+0x14`
   value, a pointer to the payload inside the send buffer, and `EDI`.
7. Zero bytes up to the record size are appended after that call
   (`0x004E4466` to `0x004E448A`).

The enciphered range is record `+0x10` for `len & ~0x1F` bytes, in place in
the send buffer. The record header, the last `len mod 0x20` payload bytes and
the 0 to 3 pad bytes stay clear.

### Setup records and the other slots

- `0x00DA29C0` writes the string at `0x011275C0`,
  `=== tryToAddSecSetupPacket`, and calls `0x00DB2BD0` when manager `+0x78` is
  non-null (`0x00DA2A01` to `0x00DA2A0A`). `0x00DB2BD0` calls slot 1 at
  `0x00DB2CC2` and emits a record of size `0x278`, type 9.
- If manager `+0x78` is null or `0x00DB2BD0` returns zero, `0x00DA29C0` writes
  the string at `0x011275DC`, `=== tryToAddSetupPacket`, and calls
  `0x00DB2A90` (`0x00DA2A15` to `0x00DA2A4B`). That builder writes size `0x38`
  (`0x00DB2B18` to `0x00DB2B21`) and type 1 (`0x00DB2B26`).
- Slot 3 is called at `0x00DAF499` in `0x00DAF430` with two arguments. The
  next instruction at `0x00DAF49B` is a `lea`, so the result is not tested.
- Slot 5 is called at `0x00DB2E99` in `0x00DB2E00`. That function prepares
  size `0x290` (`0x00DB2E72`) and type `0x0A` (`0x00DB2E79`) and copies `0xA4`
  dwords into the send buffer only when `AL` is nonzero (`0x00DB2E9B` to
  `0x00DB2EB5`). Its caller at `0x00DAF55E` falls back to `0x00DB2D30` when
  `AL` is zero (`0x00DAF563` to `0x00DAF56E`). `0x00DB2D30` writes size `0x38`
  and type 2 (`0x00DB2DB3` to `0x00DB2DC6`).
- None of the builders `0x00DB2A90`, `0x00DB2BD0`, `0x00DB2D30` and
  `0x00DB2E00` contains a call through vtable `+0x18` or `+0x1C`.
- Slot 8 is called at `0x00DAC597`. The code first calls vtable `+0x14` on the
  object at manager `+0x08` with one dword (`0x00DAC584`), then tests manager
  `+0x78` (`0x00DAC586`) and passes the same dword to vtable `+0x20`. The same
  shape sits at `0x00DAC846`, `0x00DACA07`, `0x00DAF517` and `0x00DB356C`,
  each after a map erase through `0x00927440`.

### Other indirect call sites

| Vtable offset | Call VA | Function |
|---|---|---|
| `+0x18` | `0x004E443C` | `0x004E4320` |
| `+0x18` | `0x00DAE893` | `0x00DAE770`, called from `0x00DB4B80` |
| `+0x1C` | `0x00DA255D` | `0x00DA2330` |
| `+0x1C` | `0x00DAF7DD` | `0x00DAF5B0` |
| `+0x1C` | `0x00DB380D` | `0x00DB35E0` |

All five are null guarded.

### Sibling managers

The two other `ConnectionManagerTmpl` base constructors, `0x00DB3BB0` and
`0x00DB8330`, store to manager `+0x78` with `mov [esi+0x78],ebp` at
`0x00DB3C49` and `0x00DB83C9`. `EBP` is zero at both stores. The derived
constructors `0x00DB2820` and `0x00DB7C50` never write `+0x78`. A sweep of
`0x00D90000` to `0x00DC8000` and `0x004E2000` to `0x004E9000` found the Lobby
store at `0x00DA1A8C` as the only nonzero store to a manager `+0x78`.

### Two-argument helpers

`0x00DA0EB0` and `0x00DA0EE0` end with `ret 8`. Each loads the context from
`+0x30` and tests it, masks the full dword second argument with `0xFFFFFFE0`
(`0x00DA0EBB`, `0x00DA0EEB`), passes the first argument as both source and
destination, and calls `0x0045AB60` (`0x00DA0EC5`) or `0x0045ABB0`
(`0x00DA0EF5`). They return `AL = 1` after the call and `AL = 0` with a null
context (`0x00DA0ECF`, `0x00DA0EFF`). They have no logging call. No direct
call or jump in `.text` targets either address, and neither address appears as
a dword in the file.

### Logging sink

Slots 2, 4, 6 and 8 write unconditionally to the stream object at
`0x01363D30` through `0x004E7290`. A static initialiser at `0x00F2AF13` to
`0x00F2AF21` calls `0x009D4D67`, which returns `0x012EA8D8`, adds `0x20`, and
passes that pointer to `0x009D0966` with `ECX = 0x01363CE0`. A second at
`0x00F2AF32` to `0x00F2AF40` calls `0x00569460` with `ECX = 0x01363D30` and
arguments `0x01363CE0`, `0`, `1`. The PE subsystem field is 2, Windows GUI.
The file has no `AllocConsole`, `AttachConsole` or `freopen` name. It does
contain `SetStdHandle` and `GetStdHandle`.

## Interpretation

Each item here is an inference from the observations above.

- `0x009D364D` is the CRT pure-call stub. The base `CryptEngineInterface` is
  then an abstract interface and not a no-op engine.
- The hash in slot 4 is MD5. This rests on the initial vector, the 16-byte
  output and the little-endian bit count. The MD5 round constants
  `0xD76AA478` and `0xE8C7B756` are present at file offsets `0x939B5C` and
  `0x939B78`, but they were not tied to `0x00D3A1D0` by a call edge, and no
  test vector was run.
- The context is Blowfish shaped. 18 subkeys plus four tables of 256 dwords
  make `0x1048` bytes. `0x009D4600` is `memcpy`, `0x009D1B17` frees and
  `0x009D1B35` allocates.
- The cipher mode is ECB with no IV, on blocks read as two little-endian
  dwords.
- A non-null engine `+0x30` is what "secure session established" means. The
  only state slots 6 and 7 read is that pointer. Among the slot bodies the
  only non-null writer is slot 4 at `0x00DA1801`. Slot 8 does not clear it.
- Type-3 records exchanged before a type-10 record installs the context go
  out and come in clear, because engine `+0x30` is still null and slots 6 and
  7 skip the cipher.
- The effective cipher granularity on the lobby path is 32 bytes, because the
  slots mask the length before the 8-byte block loop sees it.
- The client's two directions use different lengths. Send masks the unpadded
  length `L`. Receive masks the padded length, record size minus `0x10`. By
  arithmetic the masked lengths agree except when `L mod 32` is 29, 30 or 31,
  where the receive formula covers one more `0x20`-byte chunk than the send
  formula. This compares the client's own two directions only.
- The dword at record `+0x0C` on send carries whatever the stack slot held.
- The dword passed to slot 8 is the connection id that keys the manager map.
- Of the five indirect sites, only `0x004E443C` and `0x00DA255D` are live for
  the Lobby engine. The other three are the Zone and Chat template
  instantiations.
- Zone and Chat have no crypt engine object. Their null-guarded sites never
  fire, so those channels pass records through by absence of an engine, not
  through a no-op engine.
- `0x00DA0EB0` and `0x00DA0EE0` are unreferenced leftover helpers.
- `0x01363D30` is the CRT `std::cout`, an output stream over a file buffer on
  the second CRT `FILE` entry. In a GUI launch with no console the text is
  formatted and then discarded unless the parent process supplies a stdout
  handle.

## Consequences for a server or client implementation

These follow from the observations and hold only as far as they do.

- Only records of type 3 pass through the cipher on the lobby channel, in
  both directions. The 16-byte record header is never enciphered.
- For a type-3 record sent to this client, the client deciphers exactly
  `(record_size - 0x10) & ~0x1F` bytes starting at record `+0x10`. Bytes past
  that point are taken as received.
- For a type-3 record sent by this client, exactly `L & ~0x1F` bytes starting
  at record `+0x10` are enciphered, where `L` is the payload length before
  padding to a multiple of 4. The record size on the wire is
  `(L + 0x13) & 0xFFFC`, so a receiver that sees only the padded size cannot
  always recover `L`.
- An inbound type-10 record must have size `0x290`. The client deciphers
  `0x280` bytes at record `+0x10` with the key it derived, independent of the
  type-3 mask.
- This client never commits an outbound type-10 record and never takes the
  slot 2 success path for an inbound type-9 record. Its answer paths are the
  type-1 and type-2 builders and the type-9 builder.
- The record dwords at `+0x04` and `+0x08` do not key the cipher.
- The Zone and Chat channels apply no cipher in this client.
- A client reimplementation that keeps slot 6 and slot 7 semantics must return
  success when no context is installed and leave the buffer unchanged.

## Unknowns and limits

- The meaning of the record dwords at `+0x04` and `+0x08` (packet `+0x14` and
  `+0x18`) is open. Their send-side writer was not traced.
- Which of the sibling parsers `0x00DAF5B0` and `0x00DB35E0` belongs to Zone
  and which to Chat is not stated here.
- The 32-byte mask and the difference between the send and receive length
  formulas have not been compared with a retail lobby capture. Whether retail
  lobby payload lengths ever have `L mod 32` of 29 to 31 is unknown. What the
  retail server did with trailing bytes is outside the client.
- Whether the retail launcher supplies a stdout handle is unknown. Whether a
  failed first write latches the stream fail state is also unknown.
- A store to a Zone or Chat manager `+0x78` from outside the swept ranges is
  not excluded. The sweeps match instruction patterns and can miss unusual
  encodings.
- The destructor body, the block routine body, the fixed-size branches of the
  parser for types other than 3, the callers `0x004E4840`, `0x00DAE770`,
  `0x00DAF5B0` and `0x00DB35E0`, the four further slot 8 sites, and the zero
  value of `EBP` at the sibling stores were each read once and not decoded a
  second time.
- The dispatch behaviour for inbound types 7 and 8 and the builders for those
  types were not opened.
- All statements are static. No runtime behaviour is asserted.
