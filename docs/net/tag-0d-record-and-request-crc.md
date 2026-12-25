# Tag 0x0D record and the event request check word

This page follows three leads left open by the
[tags 0x07 to 0x0C](tagged-parameter-tags-07-0c.md#open) and
[packer](lua-parameter-packers.md#open) pages:

- the layout of the tag `0x0D` record and whether the client reads it on the
  s2c `0x0133` `[servererror]` route
- the two calls between the parameter writer and the `0x012D` record
  constructor, and the value they put at application `+0x0C`
- the third value list packer, the `ReturnValueList` decoder and which tags a
  reference in this image can make the client write

Facts owned elsewhere are linked and not repeated:

- Tag widths, the decoder loop and its exit on tag `0x0D`:
  [tagged parameter stream](tagged-parameter-stream.md#decoder-loop).
- The writer object, its methods and the buffer windows:
  [stream writer](lua-parameter-packers.md#stream-writer) and
  [limits and overflow](lua-parameter-packers.md#limits-and-overflow).
- The first-tag test on `0x0133`:
  [UserData first tag](../event/user-data-receiver.md#first-tag-and-materialized-arguments).
- The `0x012D` field table of `0x0075E510` and `0x0075E230`:
  [outgoing records](../script/command-admission-records.md#outgoing-records).
- The CRC32 routine `0x00D3A380`:
  [CRC32 body](wire-protocol.md#crc32-body), and the `0x012E` use in
  `xivl-client-structs:structs/network/event-update.md`.

## Artifact and method

Retail Windows 1.23b `ffxivgame.exe`, size `15996808`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
image base `0x00400000`. Addresses are VAs. Static analysis only.

Tools: `llvm-objdump -d` over the cited ranges for every instruction claim, a
PE section reader in Python for vtable words, table entries, literals and the
reference scans, Python `zlib.crc32` for the derived check values, and the
tracked RTTI catalog `config/ffxivgame.rtti.json` for class names.

The reference scans are byte scans. The call scan matches every `E8` and `E9`
rel32 and every `0F 80..8F` rel32 in `.text` whose target equals the routine.
The data scan matches the routine address as a little-endian dword anywhere in
the file. Neither sees a computed target. "No reference" below means both
scans were empty.

Tiers: STATIC is an instruction or data cell of this image. INFERRED is a
conclusion named in the text. UNPROVED is a claim the evidence does not settle.

## Verdict

| Claim | Tier |
| --- | --- |
| The tag `0x0D` writer `0x00790380` emits `0D`, two bytes, a block and `0F`, writes no length and closes the writer | STATIC |
| The reader body `0x00792150` stores the bytes at cursor `+1` and `+2`, sign-extended, through two pointer arguments and copies as many following bytes as its destination vector already holds | STATIC |
| `0x00792150` is the reader of the tag `0x0D` record | INFERRED from the layout it shares with the writer. It does not test the tag byte |
| Neither routine nor the reader wrapper `0x00790470` has a reference in the image | STATIC, by byte scan |
| The `0x0133` route tests only that the first tag is `0x0D` and reads no other byte of the record | STATIC |
| The text that route reports is the fixed literal `[servererror]` with nothing from the packet appended | STATIC |
| The `0D u8 u8 block` layout is the layout of the server error record on `0x0133` | INFERRED |
| The meaning of the two bytes and the length and content of the block | UNPROVED |
| `0x00D3AB60` stores the vtable the catalog names `Sqex::Crypt::Crc32` and the result of `0x00D3A380` over its buffer argument with a zero starting value | STATIC |
| That result equals the standard reflected CRC32 of the span | INFERRED from the table contents and the loop shape. The routine was not executed |
| `0x00D3AAE0` returns the stored value and does nothing else | STATIC |
| In `0x0075E230`, `0x0075E3A0` and `0x0075E510` the span is the whole `0x80` byte stream buffer and the result is the dword at application `+0x0C` of c2s `0x012D` | STATIC |
| The check word of a `0x012D` from `0x0075E3A0` is `0x87236664` for a true Boolean and `0x1CDCADFD` for a false one, not `0x1DD99EDD` | INFERRED, computed from the STATIC bytes |
| The helper result at application `+0x04` of c2s `0x0134` is the `0x00D3A380` result over the 16 bytes at `+0x08` | STATIC |
| The third list packer `0x00790F70` and the `ReturnValueList` decoder `0x00790B20` have no reference | STATIC, by byte scan |
| References reach writers for tags `0x00` to `0x09` only | STATIC for the references, INFERRED for "only" |
| The run writer `0x00791AA0` compares neither the count byte nor the back-offset byte with a limit | STATIC |
| The count and back-offset bytes cannot wrap while the stream stays inside its window | INFERRED |

## Tag 0x0D

### Writer

`0x00790380` is a writer method with four stack arguments (`RET 0x10`). It
returns at once when the closed flag at `+0x22` is nonzero (`0x00790383`).
Otherwise it steps back over the terminator and writes, in order
(`0x007903A9..0x007903DE`):

| Bytes | Source |
| --- | --- |
| `0D` | immediate (`0x007903A9`) |
| 1 | low byte of argument 1 (`0x00790391`, `0x007903AF`) |
| 1 | low byte of argument 2 (`0x00790399`, `0x007903B9`) |
| L | copied from the pointer in argument 3 through `0x009D4600`, with L equal to argument 4 (`0x00790395`, `0x007903B1`, `0x007903C0`) |
| `0F` | immediate (`0x007903DE`) |

The remaining count drops by L plus 3 and then by 1 for the terminator
(`0x007903D2..0x007903EB`). The method then sets the closed flag
(`0x007903F2`). L is not written and is not compared with the remaining
count. STATIC.

### Reader

The reader object is the pair that `0x0078F810` fills: cursor at `+0` and
remaining length at `+4`. `0x00790470` is a method of it with three stack
arguments (`RET 0x0C`). It calls `0x00792150` with the cursor, the remaining
length, the three arguments and the address of the remaining length, and stores
the result as the new cursor (`0x00790470..0x00790494`).

`0x00792150`:

- does not test the tag byte or the remaining length
- stores the byte at cursor `+1`, sign-extended to a dword, through argument 1
  (`0x0079215A`, `0x00792161`)
- stores the byte at cursor `+2`, sign-extended, through argument 2
  (`0x00792163`, `0x00792173`)
- takes argument 3 as a vector with its begin pointer at `+4` and its end
  pointer at `+8`, and copies end minus begin bytes from cursor `+3` to the
  begin pointer through `0x009D4600` (`0x00792175..0x0079219E`)
- calls `0x009D22B4` first when the begin pointer is null or end equals begin
  (`0x00792188..0x00792193`). That routine is described under
  [0x009D22B4](../script/native-argument-failure-routes.md#0x009d22b4)
- when its last argument is nonzero, stores the remaining length minus the
  copied size minus 3 through it (`0x007921AA..0x007921D6`)
- returns cursor `+3`, the address of the first block byte, not the address
  after the block (`0x007921D9`)

STATIC. INFERRED: this is the reader of the record that `0x00790380` writes.
The basis is the shared shape of one skipped byte, byte, byte, block. The
block size is whatever the caller sized the destination to. The record carries
no length on either side.

### References

| Routine | Call references | Data references |
| --- | --- | --- |
| `0x00790380`, writer method | none | none |
| `0x00790470`, reader method | none | none |
| `0x00792150`, reader body | `0x0079048C` only | none |
| `0x0078FA60`, first tag is `0x0D` test | `0x008A01F9` only | none |
| `0x0078F810`, reader constructor | `0x00774C36`, `0x00897053`, `0x0089E36B`, `0x0089EBE1`, `0x0089F24D`, `0x0089FC9F`, `0x008A00CC`, `0x008A01E9` | none |

STATIC. Of the eight call sites that build a reader, only the one in
`0x008A0190` is followed by the test for a first tag of `0x0D`.

A linear `llvm-objdump` listing of `0x0078F700..0x00794200`,
`0x00890000..0x008A3000`, `0x00774000..0x00777000`,
`0x0075A000..0x0075F000` and `0x006E2000..0x006E4000` was searched for a
compare with or a store of the immediate `0x0D`. Besides `0x0078FA70` and
`0x007903A9` the hits are:

- byte stores of `0x0D` to a stack slot at a fixed ESP offset (`0x0089F8FD`,
  `0x00774FCE`, `0x0077503B`, `0x007750B5`, `0x0075DBC7`), and two loads of
  `0x0D` into a register that the next instruction stores to such a slot (`0x0078FFA3` with `0x0078FFA8`,
  `0x00774903` with `0x00774905`). INFERRED: these are exception state stores
- the item run trailer at `0x00791A86`, which is described under
  [The 08 run](#the-08-run-and-its-two-length-bytes)
- `0x008A14EC`, inside the byte run `0x008A149C..0x008A1501`. Every byte of
  the run is `0x0D` or lower, dwords that hold `.text` addresses precede it
  and `0xCC` padding follows it. The linear listing decodes the run as
  instructions. INFERRED: it is the index table of a switch and not code. Its
  reader was not traced

The same reading covers the stack store of `0x0B` at `0x0078FF23` that the
tags page left open. It is a byte store to the slot at `ESP+0xC4` in the
routine that starts at `0x0078FC90`, directly after a string construction from
the literal `os` (`0x00FE088C`, pushed at `0x0078FF15`). The same slot takes
`0x0A` at `0x0078FF08`, `0x0D` at `0x0078FFA8` and `0x0E` at `0x0078FFC3`,
the last after a construction from `PlayerBaseClass` (`0x00FE0898`). STATIC.
The destination is a stack slot and not a stream cursor, so it is not a tag
write. INFERRED: it is an exception state store.

### What the 0x0133 route does with the record

In `0x008A0190` the taken branch of the `0x0078FA60` test
(`0x008A01FE..0x008A0240`):

- builds a string from the literal at `0x01057280`, which reads
  `[servererror]` followed by a zero byte (`0x008A0209..0x008A0212`)
- calls `0x00CC7EA0` with that string and the first stack argument of the
  receiver as the object (`0x008A021F..0x008A022B`)
- destroys the string and joins the common exit at `0x008A033F`

No instruction on that branch reads the reader cursor again. The two bytes and
the block are never loaded. STATIC.

`0x00CC7EA0` loads the dword at `+0x1CC` of the object its receiver points to
and jumps to `0x00CD3540` (`0x00CC7EA0..0x00CC7EA8`). STATIC. The
[handler table](../script/delegate-command-producer.md#lua-error-inside-the-called-function) records
that engine `+0x1CC` holds the error handler, that handler slot 4
`0x0076F360` queues state 6 for a text starting `[servererror]` and calls
`0x0076F120`, and that `0x0076F120` raises code `0x9C40` (decimal `40000`).
`0x00CD3540` is the report routine of the
[Utf8String report arm](../script/native-argument-failure-routes.md#utf8string-report-arm).
INFERRED from those pages and the jump: a `0x0133` whose stream starts with
`0x0D` ends in the `[servererror]` arm of that handler with no detail from the
packet. The path from `0x00CD3540` to handler slot 4 was not retraced here.

### Is this the server error record

INFERRED, not STATIC. The basis:

- the only test for a leading `0x0D` in the image selects the
  `[servererror]` route
- the writer closes the stream after the record, so a `0x0D` record is always
  the last record. A stream written through one fresh writer would hold it
  alone, which matches a first-tag test
- the reader and writer bodies sit in the same codec as the other tags, and
  the client build keeps them without a caller

Against a stronger tier: no routine in this image parses the record, so the
image cannot show that a retail server filled the two bytes and the block, or
with what. A sender that mirrors the client needs only the byte `0x0D` at
stream offset 0.

## The check word of c2s 0x012D

### The two routines

`0x00D3AB60` is a constructor with two stack arguments, a buffer pointer and a
length (`RET 8`). It stores the vtable `0x0111280C` at object `+0` and zero at
`+4`. When the pointer is nonzero it calls `0x00D3A380` with EAX zero, ECX the
pointer and the length on the stack, and stores the result at `+4`
(`0x00D3AB60..0x00D3AB8B`). The catalog names `0x0111280C`
`Sqex::Crypt::Crc32`.

`0x00D3AAE0` is two instructions: it returns the dword at object `+4`
(`0x00D3AAE0..0x00D3AAE3`). The destructor `0x00D3AAC0` only restores the
vtable. Neighbouring methods are a reset at `0x00D3AAD0` and an update at
`0x00D3AB30`, which passes the stored value as the starting value
(`0x00D3AB39..0x00D3AB54`). STATIC.

`0x00D3A380` complements EAX on entry (`0x00D3A387`) and on exit
(`0x00D3A60D`). It consumes bytes one at a time through the table at
`0x01110808` until the pointer is aligned, then four bytes at a time through
the tables at `0x01110808`, `0x01110C08`, `0x01111008` and `0x01111408`, then
the tail bytes one at a time (`0x00D3A390..0x00D3A60B`). The first table
equals the reflected CRC32 table of polynomial `0xEDB88320` in all 256 entries,
and each later table equals the previous one advanced by one zero byte, by a
Python comparison of the file bytes. STATIC. INFERRED from the tables and the
loop shape: with a zero starting value the result equals `zlib.crc32` of the
span. The routine was not executed. The value is stored as a native dword,
which is little-endian on the wire, unlike the fields inside the stream.

### Span and destination in the three builders

Each builder clears a `0x80` byte stack buffer, constructs the writer over it
and then calls the two routines:

| Builder | Writer | Records appended | CRC call | Arguments | Value read |
| --- | --- | --- | --- | --- | --- |
| `0x0075E230` | `0x0075E2A3` | none | `0x0075E2E3` | buffer, `0x80` (`0x0075E2D2..0x0075E2DE`) | `0x0075E2F4` |
| `0x0075E3A0` | `0x0075E416` | one Boolean (`0x0075E436`) | `0x0075E44C` | buffer, `0x80` (`0x0075E43B..0x0075E447`) | `0x0075E45D` |
| `0x0075E510` | `0x0075E582` | none | `0x0075E5A3` | buffer, `0x80` (`0x0075E592..0x0075E59E`) | `0x0075E5B4` |

The buffer passed to the CRC is the one passed to the writer and later to the
record constructor as its seventh argument (`0x0075E3ED`, `0x0075E40A`,
`0x0075E440`, `0x0075E484` in `0x0075E3A0`). The value read is pushed as the
fourth argument of `0x00776760` (`0x0075E469`, `0x0075E4A2`). That constructor
stores its fourth argument at record `+0x24` (`0x0077677B`, `0x00776793`),
which is application `+0x0C` by the
[builder arguments](../script/command-admission-records.md#builder-arguments).
STATIC.

So the check word covers the whole 128 byte tail at application `+0x31`,
terminator and zero padding included, and nothing else. The four dwords, the
type byte and the 32 byte name are outside it.

The fourth `0x012D` route, through `0x0089E0D0`, makes the same pair of calls
at `0x0089E122` and `0x0089E133` over the byte vector whose pointers are at
`+8` and `+0x0C` of the object in ESI (`0x0089E104..0x0089E11D`). The caller side of that route is in
`xivl-client-structs:docs/command-talk-native-contract.md`, sections "NPC event
requests" and "Command requests".

### Derived values

The stream content of two builders is fixed and of the third has two forms.
`0x007900B0` writes `03` for a nonzero argument and `04` for zero
(`0x007900C0..0x007900D5`). `zlib.crc32` over the 128 bytes gives:

| Builder | Tail | Check word |
| --- | --- | --- |
| `0x0075E230`, `0x0075E510` | `0F`, 127 zero bytes | `0x1DD99EDD` |
| `0x0075E3A0`, last argument nonzero | `03 0F`, 126 zero bytes | `0x87236664` |
| `0x0075E3A0`, last argument zero | `04 0F`, 126 zero bytes | `0x1CDCADFD` |

The first row repeats the value that
`xivl-client-structs:docs/command-talk-native-contract.md` measures for the
empty stream. The other two are new here. INFERRED, since they are computed
and not read from the image. The call sites that pass each Boolean are on the
[type-0 kick roles](../event/event-base-callback-arguments.md#type-0-kick-field-roles-and-outgoing-records)
and [retry queue](../event/order-receiver-retry-queue.md) pages.

### Other users of the same class

The call scan finds 13 calls to `0x00D3AB60`. Besides the four above:

| Call | Span | Use |
| --- | --- | --- |
| `0x0075E6BE` | caller pointer and length | c2s `0x012E`, owned by `xivl-client-structs:structs/network/event-update.md` |
| `0x0075EC31` | 16 bytes of a stack buffer that is zeroed first (`0x0075EBDF..0x0075EBE5`) and whose bytes 0 to 14 are then written (`0x0075EBF0..0x0075EC21`), passed with length `0x10` (`0x0075EC23..0x0075EC2C`). Byte i is `0x61 + i` when the result of `0x009D576E` modulo `0x34` is below `0x1A` and `0x41 + i` otherwise | c2s `0x0134`. The result goes to record `+0x1C`, application `+0x04` (`0x0075EC58`), and the 16 bytes to application `+0x08`. This names the helper result of the [title request](../script/player-achievement-titles.md) |
| `0x008E8BC1` | a pointer chosen between a stack local and its address by a compare of another local with `0x10`, and a length from a third local (`0x008E8BA8..0x008E8BBC`). INFERRED: the bytes of a string object | not traced |
| `0x00CD83C7` | a buffer from its fifth byte on, with the result compared with EBX (`0x00CD83B8..0x00CD83DE`) | not traced |
| `0x00CDD5BA`, `0x00CE5DDD`, `0x00CE5F6D`, `0x00CE60BC`, `0x00CE627C` | a pointer loaded from a stack local and a length in ESI | not traced |

STATIC for the call sites and the `0x0134` row.

## Value list packers and the ReturnValueList decoder

### Third packer

`0x00790F70` takes four stack arguments (`RET 0x10`): a pointer whose first
dword it copies into a local, an object, a start index and a writer. It walks
the 16 byte elements of the vector whose begin and end pointers are at object
`+0x34` and `+0x38` (`0x00790FBC..0x00790FD3`) and calls `0x007933A0` for
each index from the start index (`0x00790FE0..0x00791000`). It builds a
temporary whose `+4` points at object `+0x30`, which is the shape
`0x007933A0` reads (`0x00790FEA`, `0x007933A9`). So it is the loop of
`0x00790ED0` over an embedded vector holder in place of a pointed one. It has
no count limit. No reference reaches it. STATIC.

### Per element dispatch

`0x007933A0` reads the signed variant index at element `+0x0C` and the value
pointer at element `+8` (`0x007933CE..0x007933D8`):

| Index | Route | Tag written |
| --- | --- | --- |
| 0 | `0x007923C0` -> `0x007915E0` | `00` |
| 1 | `0x00792410` -> `0x00791640` | `01` |
| 2 | `0x00792B70` -> `0x007900B0` | `03` or `04` |
| 3 | `0x00792B70` -> `0x007924C0` -> `0x007916A0` | `02` |
| 4 | `0x00792B70` -> `0x00792060` -> `0x0075AFA0`, which calls the item route `0x006F5260` (`0x0075B00E`) or the key method `0x007901F0` (`0x0075B026`) | `07`, `08` or `06` |
| 5 | `0x00792B70` returns (`0x00792BBB..0x00792BBE`) | nothing |
| 6 | `0x00792B70` -> `0x00792470` | `05` |
| other | `0x00792B70` returns (`0x00792BC0..0x00792BCE`) | nothing |

STATIC. This agrees with the
[completion reply serializer](../script/delegate-command-producer.md#completion-reply-serializer)
table and adds the call sites. The condition that chooses between the item and
the key in `0x0075AFA0` is owned by
[item control runs](../script/delegate-command-producer.md#item-control-runs).

### Writer methods against their copies

Every tag has one encoder body, and some have two entry wrappers: a writer
method that takes the value, and a copy that takes the packer's context pair.
The call scan gives, for each:

| Tag | Writer method | Referenced | Copy that the packers use | Referenced from |
| --- | --- | --- | --- | --- |
| `00` | `0x00790100` | no | `0x007923C0`, and inline at `0x00790DC1` | `0x007933E6`, inside `0x00790CE0` |
| `01` | `0x00790150` | no | `0x00792410`, and the leaf call at `0x00790E59` | `0x007933F9`, inside `0x00790CE0` |
| `02` | `0x007901A0` | no | `0x007924C0` | `0x00792B9A` |
| `03`, `04` | `0x007900B0` | `0x0075E436`, `0x00792B89` | none | |
| `05` | `0x007902E0` | no | `0x00792470` | `0x00792BC9` |
| `06` | `0x007901F0` | `0x0075B026` | none | |
| `07`, `08` | `0x00790BA0` | `0x006F5307` | none | |
| `09` | `0x00790400` | `0x006E3062` | none | |
| `0A` | `0x00790240` | no | none | |
| `0B` | `0x00790290` | no | none | |
| `0C` | `0x00790330` | no | none | |
| `0D` | `0x00790380` | no | none | |

STATIC. `0x00790100`, `0x00790150` and `0x007901A0` each test the closed flag,
call the leaf `0x007915E0`, `0x00791640` or `0x007916A0` and write the
terminator (`0x00790103..0x00790146`, `0x00790153..0x00790199`,
`0x007901A3..0x007901E6`). Their copies do the same on the writer found at
`+4` of the object the context pair points to (`0x007923C0..0x00792408`).

Joined with the nine constructor calls of the
[callers and buffers](lua-parameter-packers.md#callers-and-buffers) table,
the tags each c2s message can carry by direct reference are:

| Message | Routine | Tags |
| --- | --- | --- |
| `0x012D` command request | `0x006E2FB0` through `0x00790ED0` and `0x00790400` | `00` to `09`, `0F` |
| `0x012D` from `0x0075E3A0` | | `03` or `04`, `0F` |
| `0x012D` from `0x006E2E40`, `0x0075E230`, `0x0075E510` | | `0F` |
| `0x012E` completion | `0x00894AB0` through `0x00790CE0` | `00` to `08`, `0F`. The finalizer that writes `09` is not called there, as the producer page records |
| `0x012E` from `0x00894BC0`, `0x00896F70` | | `0F` |

INFERRED: the client never writes tags `0x0A` to `0x0D` c2s. The limits are
the ones the two earlier pages state: computed calls and hand-built streams
outside the codec.

### The 08 run and its two length bytes

`0x00791A30` turns the previous `07` record into a run. It stores `0x08` eight
bytes before the cursor, then writes the count byte `02`, the second slot word
and package byte, and the trailer byte `0x0D` (`0x00791A40..0x00791A86`). That
trailer is a back-offset, the record size `3*N + 7` for N equal to 2, and not a
tag. `0x00791AA0` extends a run. It reads the trailer byte L before the cursor,
adds 1 to the byte at trailer address minus L plus 9, which is the count byte
at record offset 8, overwrites the trailer with the new slot and package and
writes L plus 3 as the new trailer (`0x00791AB4..0x00791B0C`). Both bytes are
changed with 8-bit arithmetic and no compare. STATIC.

Derived: the trailer byte reaches `0x100` at N equal to 83 and the count byte
at N equal to 256. A run of N items takes `3*N + 7` stream bytes. The `0x80`
window holds `0x7F` record bytes, so N is at most 40 there, and at most 18 in
the `0x40` window. INFERRED: neither byte can wrap while the stream stays
inside its window. A longer run has already overrun the buffer, with the
consequences the packer page gives. No routine was found that bounds the item
count before the writer runs.

A reader that scans a c2s stream for a byte `0x0D` meets it as the last byte of
every two-item run. It is found only by stepping the `08` record by its count.

### ReturnValueList decoder

`0x00790B20` takes three stack arguments (`RET 0x0C`). It constructs the
visitor through `0x00793210` from the first and third, runs the decoder
`0x007906C0` on the reader in the second and returns 1 when visitor byte
`+0x1C` is still zero (`0x00790B44..0x00790B86`). The constructor stores table
`0x00FE11B0`, the dword the first argument points at as context at `+4`, the
third argument as the list at `+8`, zero in the three vector pointers at
`+0x10..+0x18` and a zero error byte at `+0x1C` (`0x00793237..0x0079326C`). No reference reaches
`0x00790B20`, and its constructor is called only from it (`0x00790B52`).
STATIC.

Slots of `0x00FE11B0`, read as dwords, with the list appender each calls on
visitor `+8`:

| Slot | Tag | Target | Appender |
| --- | --- | --- | --- |
| `+0x04` | `03`, `04` | `0x00793440` | `0x00748870` |
| `+0x08` | `00` | `0x00793460` | `0x00584F70` |
| `+0x0C` | `01` | `0x00793480` | `0x007489D0` |
| `+0x10` | `02` | `0x007934A0` | `0x007487C0` |
| `+0x14` | `06` | `0x007934C0` | `0x00748B30`, after the lookup `0x0075B050`. A zero lookup result sets byte `+0x1C` and is still appended (`0x00793507..0x00793520`) |
| `+0x18` | `07` | `0x00793550` | `0x00748A80` on a nonzero resolver result, `0x00748920` otherwise |
| `+0x1C` | `09` | `0x00792610` | shared with the other function visitors |
| `+0x20` | `08` | `0x00793680` | as `+0x18`, once per 8 byte pair of the run (`0x007937D6`) |
| `+0x2C` | `05` | `0x00793810` | `0x00748920` |
| `+0x24`, `+0x28`, `+0x30` | `0A`, `0B`, `0C` | `0x00776340` | none, `RET 4` |

`0x00793550` calls the resolver `0x0075B120` with a local result slot, the
address of visitor `+4`, the address of R, the address of P and the value of S
(`0x00793588..0x007935A2`), the same arguments as the kick visitor slot on the
tags page. When the result slot is zero it sets byte `+0x1C`, calls
`0x00813050` with a zero dword on the vector at `+0x0C`, whose begin and end
pointers are at `+0x10` and `+0x14`, when that vector holds fewer than two
dwords, and calls `0x00748920` (`0x00793602..0x0079363B`). `0x00793680` does
the same for each pair. STATIC.

So the class is a third instance of the function visitor template, differing
from the Kick and Call instances only in the appenders of its list type. The
failure arm of an item and the nil slot use the same appender. The resolver is
the stub the
[stream page](tagged-parameter-stream.md#item-tags-do-not-decode-in-this-image)
records, so every item takes the failure arm here as well. INFERRED: the
decoder was meant for a server reply that carries a list of return values, and
this client build has no message that uses it. The appenders were not opened.

## Leads for a sender

Stated as leads from the static reading, not as observed retail behaviour.

- A server error on `0x0133` needs only `0x0D` as the first stream byte and a
  nonzero stream length (`0x0078FA60`). The client reports the fixed text and ignores the rest of
  the record, so no error code or message placed after the tag reaches the
  player.
- A `0x0D` anywhere but first is an end of list to the decoder, as the stream
  page records, and reports nothing.
- A server that validates application `+0x0C` of `0x012D` against the single
  constant `0x1DD99EDD` rejects the requests that `0x0075E3A0` sends and every
  command request that carries arguments. The value is `zlib.crc32` of the 128
  bytes at application `+0x31`.
- The check word says nothing about the ids, the type byte or the name.
- A byte `0x0D` inside a c2s stream is not evidence of a tag `0x0D`. It is the
  trailer of a two-item run.

## Reproduction

Disassemble `0x00790380..0x007903FB`, `0x00790470..0x0079049A`,
`0x00792150..0x007921DE`, `0x0078FA60..0x0078FA7B`,
`0x008A0190..0x008A036E`, `0x00CC7EA0..0x00CC7EAD`,
`0x00D3AAC0..0x00D3AB8E`, `0x00D3A380..0x00D3A611`,
`0x0075E230..0x0075E670`, `0x0075EBF0..0x0075EC95`,
`0x00776760..0x007767D2`, `0x0089E100..0x0089E138`,
`0x00790B20..0x00790B9B`, `0x00790ED0..0x00791028`,
`0x007900B0..0x007901F0`, `0x007923C0..0x00792508`,
`0x00792B70..0x00792BD1`, `0x007933A0..0x00793418`,
`0x00791A30..0x00791B21`, `0x00793210..0x00793289` and
`0x00793440..0x00793825`. Read 13 dwords at `0x00FE11B0`, 14 bytes at
`0x01057280` and the four 256-entry tables from `0x01110808`. Compare the
first table with a generated CRC32 table and compute `zlib.crc32` over the
three 128 byte tails. Run the call and data scans for each routine in the
reference tables.

## Open

- What the two bytes and the block of a tag `0x0D` record mean, and how long
  the block is. No reader in this image is referenced, and the record has no
  length field.
- Whether a retail server sent anything after the `0x0D` tag on `0x0133`. No
  capture was read for this page.
- Whether a computed call reaches `0x00790380`, `0x00790470`, `0x00790B20` or
  `0x00790F70`.
- Which object has the vector holder at `+0x30` that `0x00790F70` expects.
- The list appenders `0x00748870`, `0x00584F70`, `0x007489D0`, `0x007487C0`,
  `0x00748B30`, `0x00748A80` and `0x00748920`, and the layout of
  `ReturnValueList`.
- The CRC users at `0x008E8BC1`, `0x00CD83C7`, `0x00CDD5BA`, `0x00CE5DDD`,
  `0x00CE5F6D`, `0x00CE60BC` and `0x00CE627C`.
- What `0x009D576E` returns, which selects the case of each of the 15 letters
  of the `0x0134` request.
- What reads the byte run `0x008A149C..0x008A1501`.
- The vector routine `0x00813050` that the item failure arms call.
- Whether any caller bounds the number of item arguments before the run
  writer.
- Whether a retail server checked the `0x012D` check word at all.
- No runtime execution or live wire behaviour was observed.
