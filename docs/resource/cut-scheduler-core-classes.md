# Cut scheduler core classes

This page records the `SQEX::CDev::Engine::Cut::Scheduler` classes of the
retail 1.23b client that the clip pages use without naming: the register
arithmetic and string clips, the string half of `ScheduleRegister`, the
branch object `IfTrack`, the clock class `ScheduleTimer`, the clip argument
`ClipParameter`, the parsed resource object `CutSceneResourceData` with its
data pack table, and the container and iterator classes of the namespace. It
also covers the two `RaptureMoveRegister` listeners and the
`ICutScenePlayerControl` interface. Facts that another page already holds are
linked and not repeated. D is a clip record with the header of
[the clip layout page](cut-scheduler-clip-layout.md#clip-records), S is the
scheduler object of [the clip timing page](cut-scheduler-clip-timing.md), and
W is the `CutSceneObject` wrapper of
[the runtime owners page](cutscene-runtime-owners.md). Values are
little-endian.

## Evidence

Source: retail 1.23b `ffxivgame.exe`, PE32 x86, 15,996,808 bytes, image base
`0x00400000`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`. All
addresses are VAs. Nothing was executed.

- Instructions: `llvm-objdump -d --x86-asm-syntax=intel` over the image, by
  address range.
- Vtable cells, jump tables, strings and constants: `python3` reads of the
  file bytes through the PE section table.
- Writers of a vtable address and callers of a routine: a `python3` scan of
  `.text` for the dword and for `E8` and `E9` branches to the address.
- Class names and slot counts: the tracked
  [RTTI catalog](../../config/ffxivgame.rtti.json), whose `rva` values are
  RVAs (add `0x00400000`).

STATIC means the cited instructions or data show it. INFERRED is an
interpretation of them. UNPROVED means it was not established. Slot numbers
count from 0. No byte checks for this page are in a manifest.

## Verdict

| Claim | Tier |
| --- | --- |
| `CalculateRegisterClip` acts in slot 1. It combines one register with a literal or with a second register through one of eight operators, stores the result through its own slot 14 and writes it to a destination register | STATIC |
| The operators 0 to 7 are add, subtract, multiply, signed quotient, signed remainder, bitwise AND, left shift and arithmetic right shift. Any other operator gives 0, and so does a zero divisor after an assertion | STATIC |
| `SetStringRegisterClip` and `GetStringRegisterClip` act in slot 2 and copy a 31 byte string between another clip and a string register | STATIC |
| `StringClip` keeps a 31 byte string at clip +`0x38`, loaded from D+`0x10` in slot 1 | STATIC |
| `ScheduleRegister` holds eight dwords at +`0x04` and five 32 byte strings at +`0x24`. It is `0xC4` bytes and sits at S+`0xF0` | STATIC |
| `IfTrack` is the `0x24` byte branch object of an `IfClip`: target track, combine mode and a vector of `Condition` pointers | STATIC |
| `ScheduleTimer` is the clock at S+`0xD0` of the timing page. It counts ticks in a signed 64 bit field and advances by the global ticks per frame times a rate | STATIC |
| `ClipParameter` is the argument of clip slots 1 and 2. Its +`0x0C` is the scheduler, and its methods forward to scheduler fields | STATIC |
| `CutSceneResourceData` is the parsed scheduler object at `u32(S+0x50)`. It owns the directory view, the class tables, the block, block instance and data pack containers, the track table pointer and the resource table | STATIC |
| A `DataPack` wraps one `@CDPT` record. The container finds a pack by the `u16` id at record +`0x0A` or by name | STATIC |
| The pack payload is the bytes after the name | INFERRED |
| The container, iterator and factory classes of the namespace are arena-allocated pointer arrays and record cursors with one virtual slot each, except `ClipIterator` and `ClipIteratorContainsHierarchy`, which have four | STATIC |
| `RaptureMoveRegisterListener` slot 8 copies string register 4 of the outer scheduler into string register 4 of a sub scheduler | STATIC |
| `RaptureMoveRegisterScheduleControllerListener` slot 4 does the same copy for an object reached through a different slot. The class of that object | UNPROVED |
| `ICutScenePlayerControl` is a 12 slot interface with eleven pure cells. Its one implementation is `CutScenePlayerControl` | STATIC for the tables, INFERRED for the pure-call identity of `0x009D364D` |

## Register clips

### Tables

STATIC. Each class has a one slot secondary table at clip +`0x08` and a 42
slot primary table. Cells not listed equal the `ClipBase` table `0x01097E64`,
except slot 0, which holds a per-class cell (`0x00DFAE30`, `0x00DFB020`,
`0x00DFB200` and `0x00DFB3F0` in table order).
The constructors call the base constructor `0x00A21260` and the factories
allocate the object size from an arena and report the same size when asked.

| Class | Primary | Secondary | Constructor | Factory call | Object | Slot 1 | Slot 2 | Slot 29 |
| --- | --- | --- | --- | --- | ---: | --- | --- | --- |
| `CalculateRegisterClip` | `0x0113A7DC` | `0x0113A7D0` | `0x00DFAB40` | `0x00A4F84A` | `0x38` | `0x00DFAD40` | `0x00DFAB30` | `0x00DFAE20` |
| `GetStringRegisterClip` | `0x0113AB4C` | `0x0113AB40` | `0x00DFAF60` | `0x00A4F92A` | `0x38` | `0x00DFAF50` | `0x00DFAFB0` | `0x00823CE0` |
| `SetStringRegisterClip` | `0x0113AE2C` | `0x0113AE20` | `0x00DFB140` | `0x00A4FA0A` | `0x38` | `0x00DFB130` | `0x00DFB190` | `0x00823CE0` |
| `StringClip` | `0x0113B10C` | `0x0113B100` | `0x00DFB360` | `0x00A4FAEA` | `0x58` | `0x00DFB3B0` | `0x00DFB300` | `0x00A172A0` |

`0x00DFAB30`, `0x00DFAF50`, `0x00DFB130` and `0x00DFB300` are single jumps to
the base slot 2 `0x00A20F90` or the base slot 1 `0x00A20F30`. `StringClip`
also replaces slot 16 (`0x00DFB310`) and slot 17 (`0x00DFB320`). The
destructors restore the `BaseClipImpl` tables of the RTTI catalog, whose data
type names are `CALCULATEREGISTERCLIP_CLIP_DATA`, `GETSTRINGREGISTER_CLIP_DATA`,
`SETSTRINGREGISTER_CLIP_DATA` and `STRING_CLIP_DATA`.

`GetNumberRegisterClip`, `SetNumberRegisterClip` and `NumberClip` are on
[the track gate and register clips page](cut-track-gate-random-and-register-clips.md#register-clips).

### CalculateRegisterClip

STATIC. Slot 1 `0x00DFAD40` runs the base begin, takes the scheduler from its
argument through `0x00A20070` and uses the register object at S+`0xF0`
through its slot 17 (read, vtable +`0x44`) and slot 18 (write, vtable
+`0x48`).

| Offset | Width | Field |
| ---: | ---: | --- |
| `D+0x10` | 1 | `s8` destination register |
| `D+0x11` | 1 | `u8` mode |
| `D+0x12` | 1 | `s8` operator |
| `D+0x13` | 1 | `s8` first source register |
| `D+0x14` | 1 | `s8` second source register, mode 1 only |
| `D+0x18` | 4 | `s32` literal |

Slot 29 returns D+`0x1C`. The
[class census](cut-scheduler-clip-class-census.csv) gives every installed
record of the class a length of 28 bytes, which agrees.

| Mode | Value 1 | Value 2 | Result |
| ---: | --- | --- | --- |
| 0 | register `s8(D+0x13)` | `s32(D+0x18)` | operator applied to the two values (`0x00DFAD69..0x00DFAD83`) |
| 1 | register `s8(D+0x13)` | register `s8(D+0x14)` | operator applied to the two values (`0x00DFADAE..0x00DFADD3`) |
| Other | none | none | `s32(D+0x18)` (`0x00DFADFA`) |

In every mode the result goes to the clip's own slot 14 and then to register
`s8(D+0x10)`. Slot 14 of this class is the base accessor, so the clip keeps
the low 16 bits and the register receives all 32
([clip value accessors](cut-track-gate-random-and-register-clips.md#clip-value-accessors)).

The operator routine `0x00DFAC40` takes the operator, value 1 and value 2. It
jumps through the eight cell table at `0x00DFAD18` for an operator of 7 or
less as an unsigned number and returns 0 for a larger one.

| Operator | Arm | Result |
| ---: | --- | --- |
| 0 | `0x00DFAC55` | value 1 + value 2 |
| 1 | `0x00DFAC63` | value 1 - value 2 |
| 2 | `0x00DFAC6F` | value 1 * value 2, signed 32 bit `IMUL` |
| 3 | `0x00DFAC7C` | quotient of `CDQ` and `IDIV` |
| 4 | `0x00DFACB2` | remainder of `CDQ` and `IDIV` |
| 5 | `0x00DFACEA` | value 1 AND value 2 |
| 6 | `0x00DFACF6` | value 1 shifted left by the low byte of value 2 (`SHL` by `CL`) |
| 7 | `0x00DFAD04` | value 1 shifted right arithmetically by the low byte of value 2 (`SAR` by `CL`) |

A zero value 2 in arm 3 or 4 calls the assertion routine `0x00406550` with
the expression `value2!=0` (`0x0113A884`), the file `.\CalculateRegisterClip.cpp`
(`0x0113A8B4`) and the function name
`SQEX::CDev::Engine::Cut::Scheduler::CalculateRegisterClip::Arithmetic`
(`0x0113A8D0`), with line `0x66` or `0x6B`. When value 2 is still zero after
that call the routine returns 0.

The register indexes are sign-extended bytes and no instruction checks them.

INFERRED. The class works at its begin, while the number and string register
clips work in the update that the start walk runs after it
([update](cut-scheduler-clip-timing.md#update)). A calculation therefore
precedes the register copies of clips begun in the same walk.

### SetStringRegisterClip and GetStringRegisterClip

STATIC. Both read the record fields of the number register clips: the `s16`
index of the other clip at D+`0x10` and the `s16` register index at
D+`0x12`. Both run the base update first and do nothing when `0x00A1FFB0`
finds no clip at that index.

- `SetStringRegisterClip` slot 2 `0x00DFB190` calls slot 16 of the other clip
  (vtable +`0x40`) and passes the returned pointer with the register index to
  slot 30 of the register object (vtable +`0x78`).
- `GetStringRegisterClip` slot 2 `0x00DFAFB0` calls slot 29 of the register
  object (vtable +`0x74`) with the register index and passes the returned
  pointer to slot 17 of the other clip (vtable +`0x44`).

OBSERVED from the tracked
[class census](cut-scheduler-clip-class-census.csv): it has a
`CalculateRegisterClip` row and no row for `SetStringRegisterClip`,
`GetStringRegisterClip` or `StringClip`, so the `client/cut` tree holds no
record of those three.

### StringClip

STATIC. The constructor writes no field beyond the base. Slot 1 `0x00DFB3B0`
runs the base begin and calls the clip's own slot 17 with D+`0x10`. Slot 17
`0x00DFB320` copies 31 bytes from its argument to clip +`0x38` through
+`0x56`. Slot 16 `0x00DFB310` returns clip +`0x38`. Slot 29 `0x00A172A0`
returns D+`0x30`.

INFERRED. The record carries a 32 byte text field at D+`0x10`, of which the
client keeps 31 bytes. The clip is the string source that a type 1
[IfClip condition](../event/grand-company-mission-bytecode.md#evaluation)
reads through slot 16. Neither the constructor nor slot 17 writes clip
+`0x57`, and the base slot 17 is `0x00776340`, a bare return.

## ScheduleRegister

The identity of the object at S+`0xF0`, its constructor call `0x00A1ED45` and
the indexed number slots 17 and 18 are on
[the caption bindings page](cut-caption-actor-bindings.md#actual-parameter-interface-and-read).
This section adds the rest of table `0x010989AC`.

STATIC. Constructor `0x00A29A50` zeroes the eight dwords at +`0x04` to
+`0x20` and then `0xA0` bytes from +`0x24`. The next scheduler field that the
scheduler constructor writes is S+`0x1B4` (`0x00A1ED52`), which is S+`0xF0`
plus `0xC4`.

| Slots | Routines | Operation |
| --- | --- | --- |
| 0 | `0x00A29CE0` | Deleting destructor. It restores the `IScheduleRegister` table `0x0109788C` |
| 1 to 16 | odd slots `0x008D5570`, `0x007143E0`, `0x00CB1C80`, `0x00A29AA0`, `0x00C4BAE0`, `0x00410780`, `0x0060DE70`, `0x00A87F40` | Return dword k at +`0x04 + 4k` for k = 0 to 7. The even slot after each stores its argument there |
| 17, 18 | `0x00A29AC0`, `0x00A29AD0` | Indexed dword read and write |
| 19 to 28 | odd slots `0x00C1AE10`, `0x00A29B20`, `0x00A29B70`, `0x00A29BC0`, `0x00A29C20` | Return the address of string j at +`0x24 + 0x20j` for j = 0 to 4. The even slot after each copies 31 bytes from its argument to that string |
| 29 | `0x00A29C80` | Returns this + `0x24` + `0x20` * index |
| 30 | `0x00A29C90` | Copies 31 bytes from its second argument to this + `0x24` + `0x20` * index |

No slot checks an index. Dword index 8 is the first four bytes of string 0,
and string index 5 is past the object.

INFERRED. A scheduler has eight number registers and five string registers of
31 characters. The copies never write byte 31 of a string, which the
constructor zeroed. `0x00DE7955..0x00DE7984` hands the address of S+`0xF0` to
a sub scheduler inside a `ScheduleDataTransfer`
([ScheduleActor start](cut-plugins-script-clips.md#start)), whose slot 1
`0x007143E0` returns that address.

## IfTrack

The `IfClip` record, the branch test `0x00A28F30`, the condition operators
and the node flags that a selected target sets are on
[the mission bytecode page](../event/grand-company-mission-bytecode.md#ifclip-record)
and [the track gate page](cut-track-gate-random-and-register-clips.md#ifclip-effect-on-the-nodes).
The branch object named there is an `IfTrack`.

STATIC. Table `0x01098998` has one slot, the deleting destructor
`0x00A297C0`. The branch builder `0x00A29390` allocates `0x24` bytes per
branch (`0x00A2950C`) and writes the table at `0x00A2954D`.

| Offset | Field | Writer |
| ---: | --- | --- |
| `+0x08` | `s32` target track, the sign-extended `s16` at branch +0 | `0x00A2953E` |
| `+0x0C` | `u8` combine mode, the byte at branch +3 | `0x00A29553` |
| `+0x10` | Vector of `Condition` pointers, copied from a local vector through `0x00A67DE0` | `0x00A29556` |

The destructor body `0x00A29110` calls slot 0 of each condition with 1 and
frees the vector storage. The clip keeps its `IfTrack` pointers in the vector
at clip +`0x38`. It stores the record cursor after the last branch at clip
+`0x4C` (`0x00A29663`), which slot 29 `0x00A28F10` returns.

A `Condition` (table `0x01098AB0`, constructor `0x00A2A820`) is 8 bytes: the
table and a pointer to the condition record. `0x00A2AAC0` takes it from a
pool cursor that advances 8 bytes per condition. The `IfClip` constructor
`0x00A291E0` sizes that pool by adding 8 per condition of every branch
(`0x00A29280`) and allocates it under the tag `CDev.Engine.Cut.Scheduler`
(`0x01097934`). The accessors `0x00A2A850`, `0x00A2A860` and `0x00A2A870`
return the operator byte, the `s16` clip index and the `s32` value of the
record. `ConditionDataIterator` (table `0x01098AB8`, constructor
`0x00A2AA10`) holds the record cursor at +4 and the remaining count at +8.

INFERRED. An `IfTrack` is one branch of the clip: the conditions it evaluates
are the clip values of other clips against literals, and what it gates is the
track named by its target, through the node flags of the track table.

## ScheduleTimer

The clock routines, the tick unit and the ticks per frame global
`0x012ED240` are on
[the clip timing page](cut-scheduler-clip-timing.md#time-unit). The clock
initializer of that page, `0x00A20310`, writes table `0x01097B64`, which the
RTTI catalog names `ScheduleTimer`. Its one slot is the deleting destructor
`0x00A20560`.

STATIC. Fields, from the initializer and the routines below:

| Offset | Width | Field |
| ---: | ---: | --- |
| `+0x08` | 8 | Signed tick count |
| `+0x10` | 4 | `s32` pending delta |
| `+0x14` | 4 | `f32` rate, 1.0 (`0x00F54F70`) at construction |
| `+0x18` | 1 | Rate enable byte, 1 at construction |

Routines the timing page does not list:

| Routine | Operation |
| --- | --- |
| `0x00A20350`, `0x00A20360` | Return and store the 64 bit tick count |
| `0x00A20380` | Returns the constant `0x493E0`, which is 300000 |
| `0x00A20390` | Stores the rate, or 0.0 for a negative argument |
| `0x00A20400` | Returns the tick count divided by the ticks per frame, as a float |
| `0x00A20450` | Stores its argument times the ticks per frame as the tick count |
| `0x00A20470`, `0x00A20480` | Return and store the ticks per frame global |
| `0x00A20520` | Subtracts the truncation of ticks per frame times the rate from the tick count. The rate is the float at +`0x14`, or 1.0 when the byte at +`0x18` is 0 |

INFERRED. The clock has no source of its own. Apart from the direct stores
above it moves only when a caller runs the advance `0x00A204D0`, one frame of
ticks per call scaled by the rate, so its unit is 1/300000 of a second of
scheduler time and not wall time.

## ClipParameter

STATIC. Table `0x01097B00` has one slot, the deleting destructor
`0x00A202F0`. Constructor `0x00A1FF70` stores its argument at +`0x0C` and
zeroes +`0x08` and +`0x10`. The scan finds eleven call sites, among them
`0x00A1D368`. Clip slot 1 and slot 2 routines call the methods
below on their argument, for instance `0x00DFAD55` and `0x00DFAFC9`.

| Method | Result |
| --- | --- |
| `0x00A20070` | `u32(this+0x0C)`, the scheduler S |
| `0x00A1FFA0` | Actor by index: jumps to `0x00A1B730` on S, which runs `0x00A21C80` on the container `u32(S+0x70)` |
| `0x00A1FFB0` | Clip by index: jumps to `0x00A1B790` on S, which runs `0x00A21430` on the container `u32(S+0x34)` |
| `0x00A1FFF0` | The clip container `u32(S+0x34)` |
| `0x00A1FFC0`, `0x00A1FFD0` | The ticks per frame global and the constant 300000 |
| `0x00A20000` | The track enable call of the [track gate page](cut-track-gate-random-and-register-clips.md#ifclip-effect-on-the-nodes), on `u32(S+0x58)` |
| `0x00A20040` | The `ResourceReference` `u32(S+0x74)` |
| `0x00A20030` | `u32(u32(R+4)+4)` for that reference R |
| `0x00A200F0`, `0x00A20100` | Store and return the dword at this +`0x10` |
| `0x00A20150` | The byte at S+`0x92` |
| `0x00A20160`, `0x00A201D0`, `0x00A20260` | Format the literal at `0x01097B08`, whose ASCII part is `[WARNING] ClipParameter::GetResource()`, pass the buffer to the routine in the cell `0x012651B4`, and then call slot 0 of the reference `u32(S+0x74)` |

INFERRED. The object is the per-walk view of the scheduler that a clip is
given: it is how a clip reaches other clips, actors, registers, the track
table and the resource reference.

UNPROVED: the meaning of the dwords at +`0x08` and +`0x10`.

## CutSceneResourceData

STATIC. Table `0x0109800C` has one slot, `0x00A23180`, which calls the
destructor body `0x00A23120`. Constructor `0x00A230B0` has three callers,
`0x00A22A65`, `0x00A23C05` and `0x00A24F5B`. The last is in the `SEDBSCB`
build, which allocates under the tag `CDev.Engine.Cut.Scheduler.Pre`
(`0x010980A0`) and starts its arena at object +`0x68` (`0x00A24F33`). The
[name provider page](combat-motion-name-provider.md#resourcereference-and-serialized-provider)
calls this object P, with `P = u32(S+0x50)`.

| Offset | Field | Writer |
| ---: | --- | --- |
| `+0x04` | Constructor argument, `u32(node+0x40)` on the `SEDBSCB` path | `0x00A23100` |
| `+0x08` | `LocalResourceContainer`, `0x14` bytes | `0x00A230D6` |
| `+0x1C`, `+0x28` | Two 12 byte members zeroed by `0x00A22010`. `0x00A27080` later copies a two dword view into each: +`0x1C` from the directory entry keyed `@FCURVE` (`0x00A27095..0x00A270CA`, see [the directory section](uldah-halloween-material.md#directory-construction-and-descriptor-selection)) and +`0x28` from the entry keyed `Light` (key pointer `0x01095ADC` in the cell `0x01097FA0`, `0x00A270DC..0x00A27104`) | `0x00A230E6`, `0x00A230F3` |
| `+0x38` | Resource table object of the name provider page | `0x00A26E21` |
| `+0x3C` | `BlockContainer`, from `@CBKT` | `0x00A24533` |
| `+0x40` | `BlockInstanceContainer`, from `@CCNT` | `0x00A24572` |
| `+0x44` | `DataPackContainer`, from `@CDPT` (`0x01098214`). Zero at construction | `0x00A245C6`, `0x00A23103` |
| `+0x48` | `@CTRK` data pointer | `0x00A24597` |
| `+0x4C`, `+0x50` | Actor class count and table | `0x00A271BA`, `0x00A271CA` |
| `+0x54`, `+0x58` | Clip class count and table | `0x00A2721A`, `0x00A2722A` |
| `+0x5C` | Pointer to an 8 byte arena record whose first dword is the directory entry keyed `String` (key pointer `0x00FAB6E8` in the cell `0x01097FAC`). Both class table fills read it (`0x00A271D7`, `0x00A27237`) | `0x00A27169` |

A class table entry is 8 bytes: the name address and, at +4, the byte at +2
of the 4 byte source record (`0x00A271D4..0x00A271EE`), which
[the ACB and MCB page](acb-mcb-container-layouts.md#root-chunk) calls the
class revision. The MCB parser `0x00A22230` fills +`0x3C` to
+`0x48` of the same object from the 8 byte chunk form of
[the ACB and MCB page](acb-mcb-container-layouts.md#root-chunk)
(`0x00A22348..0x00A22393`), and the ACB parser stores its data pack
container at +`0x44` as well (`0x00A23518`).

After the parse, `0x00A250BC..0x00A250C2` copies the `DataPackContainer`
pointer to +8 of the resource table object at +`0x38`. The build then
compares the bytes the arena used with the size computed beforehand and logs
`malloc size error.` (`0x01097520`) on a difference.

`LocalResourceContainer` (table `0x01097F70`, slot 0 `0x00A21FF0`) is a view
of the `@CRST` directory of
[the clip layout page](cut-scheduler-clip-layout.md#resource-header-and-directory).
`0x00A26D70` fills it with the entry count at +4, the offset table at +8, the
base at +`0x0C` and a header size at +`0x10`. `0x00A21F60` returns base plus
offset k and `0x00A21FE0` the count. `0x00A21F90` compares up to 8 bytes at
base plus offset k plus the header size with its argument through
`0x009D5475` and returns that address plus `0x10` for the first match, or 0.

INFERRED. The object owns nothing of the file. Every field is a pointer into
the resource span or into the arena that follows the object, so a clip sees
resource data through record pointers and never through a copy.

## DataPack classes

STATIC. `0x00A29F00` builds the container from the data H of the `@CDPT`
chunk (chunk +`0x10`, `0x00A245B8`) or of the `@DPT` chunk of the 8 byte
form (chunk +8, `0x00A2236A`).

| Offset | Width | Field |
| ---: | ---: | --- |
| `H+0x06` | 2 | `u16` offset of the first record from H |
| `H+0x0C` | 2 | `u16` record count |

A record P:

| Offset | Width | Field |
| ---: | ---: | --- |
| `P+0x00` | 4 | Offset from P to the next record |
| `P+0x04` | 2 | `u16` offset of the name from P |
| `P+0x06` | 2 | `u16` length used in the name compare |
| `P+0x0A` | 2 | `u16` pack id |

| Class | Table | Slot 0 | Object |
| --- | --- | --- | --- |
| `DataPack` | `0x01098A98` | `0x00A29DE0` | `0x10` bytes: P at +4, `P + u16(P+4)` at +8, `P + u16(P+4) + u16(P+6)` at +`0x0C` (`0x00A29F89..0x00A29FA7`) |
| `DataPackIterator` | `0x01098AA0` | `0x00A2A080` | H at +4, first record at +8, cursor at +`0x0C`, index at +`0x10` (`0x00A29ED0`). `0x00A29E10` steps by the dword at the cursor and ends at the count |
| `DataPackContainer` | `0x01098AA8` | `0x00A2A710` | `0x18` bytes: pointer array at +8, capacity at +`0x0C`, count at +`0x10`, H at +`0x14` (`0x00A2A6D0`) |
| `ClipDataIterator` | `0x01098A90` | `0x00A29DC0` | Clip record cursor at +4 and remaining count at +8 (`0x00A29D50`). `0x00A29D90` steps by the `s16` at the cursor, the link word of a clip record |

The size routine `0x00A29FF0` reserves `0x18 + 20 * count` bytes, which is
the container, one pointer and one `DataPack` per record. `0x00A2A010` binds
an already built container to a new H.

Lookups:

- `0x00A2A630` returns 0 for a negative id and otherwise the first pack whose
  `u16(P+0x0A)` equals the id, or 0.
- `0x00A2A680` returns the first pack for which the bounded compare
  `0x009D5475` of the name at pack +8 with the argument over `u16(P+6)` bytes
  is zero.
- `0x00A25870` runs the id lookup on the container at +8 of the resource
  table object. It logs the literal at `0x01098498` when no container is set
  and the literal at `0x01098464`, which ends in `dataPackID=%d`, when the id
  is not found. `0x00A259C0` assigns the name at pack +8 to a `std::string`
  and returns 1, or returns 0 after the same log.
- `0x00A27730` and `0x00A27800` are the same two routines on a
  `ResourceReference`, through `u32(R+0x10)`. `0x00A27800` is the id form of
  [LoadClip](cut-plugins-script-clips.md#loadclip) (`0x00DE8304`,
  `0x00DE8808`). Its other callers `0x00A2793F`, `0x00A27A2F` and
  `0x00A27B1F` were not read.

INFERRED. A data pack is a named, numbered blob of the scheduler resource.
A clip that holds a pack id gets the pack name, and the listener loads by
that name. The pointer at pack +`0x0C` is the first byte after the name, so
it is where a payload would start. No reader of that pointer was found.

## Containers, iterators and factories

STATIC. Every class below has the one slot named, its destructor entry,
unless more are listed. The entries of the iterator and factory classes free
the object when bit 0 of their argument is set. The container entries read
(`0x00A215A0`, `0x00A21E70`, `0x00A26A50`, `0x00A28110`, `0x00A26D40`) do not
test that bit. The containers share one shape: a pointer array, a
capacity and a count, with the array taken from the arena cursor at +8 of
the allocator argument. An append stores at the count and increments it with
no capacity test.

| Class | Table | Slot 0 | Constructor | Fields and methods |
| --- | --- | --- | --- | --- |
| `ClipContainer` | `0x01097F58` | `0x00A215A0` | `0x00A213B0` | Array +8, capacity +`0x0C`, count +`0x10`, owns byte +`0x14`, allocator +`0x18`. `0x00A21430` is the bounds checked lookup, `0x00A21470` the index of a clip pointer, `0x00A21520` the append. The scheduler clip list is at S+`0x34` |
| `ActorContainer` | `0x01097F68` | `0x00A21E70` | `0x00A21DE0` | Array +8, capacity +`0x0C`, count +`0x10`. `0x00A21C80` is the bounds checked lookup. `0x00A21CB0` returns the first actor whose slot 9 is true and whose slot 13 equals the argument. The scheduler actor list is at S+`0x70` (`0x00A1B730`) |
| `ActorIterator` | `0x01097F60` | `0x00A21E50` | `0x00A21E20` | Key +4, index +8, container +`0x0C`. `0x00A21D80` advances to the next actor whose slot 4 equals the key. `0x00A21D50` returns the current actor |
| `ClipIterator` | `0x01098748` | `0x00A28AD0` | `0x00A28D50` | Container +4, key +8, index +`0x0C`, current clip +`0x10`. Slot 1 `0x00A28B20` returns the current clip, slot 2 `0x00A28B30` advances to the next clip whose slot 5 equals the key, slot 3 `0x00A28B90` tests the current clip. Clip slot 5 `0x00A21030` returns `u8(D+2)`, the class ordinal |
| `ClipIteratorContainsHierarchy` | `0x01098734` | `0x00A28E90` | `0x00A28DB0` | 32 embedded `ClipIterator` objects of `0x14` bytes from +4, 32 owned pointers from +`0x284`, count +`0x304`, position +`0x308`, current clip +`0x30C`. `0x00A28C40` adds an iterator and refuses a 33rd. Slots 1 to 3 are `0x00A28CB0`, `0x00A28E40` and `0x00A28CC0` |
| `BlockContainer` | `0x010985E4` | `0x00A26A50` | `0x00A26A10` | Array +`0x0C`, capacity +`0x10`, count +`0x14`. `0x00A26990` is the lookup of the [played block](cut-scheduler-clip-timing.md#played-block) section |
| `BlockInstanceContainer` | `0x01098648` | `0x00A28110` | `0x00A280D0` | Array +8, count +`0x10`. `0x00A28090` is the lookup |
| `BlockInstance` | `0x01098630` | `0x00A27D30` | `0x00A27CF0` | Record +4, `Connection` array +`0x0C`, count +`0x14`. The transition test `0x00A27C50` is on [the scheduler release page](../actor/chara-scheduler-release.md#when-a-scheduler-ends) |
| `Connection` | `0x01098640` | `0x00A28010` | `0x00A27F90` | Record +4, `Condition` array +`0x0C`, count +`0x14`. `0x00A27EF0` evaluates it with the condition routine `0x00A2A9A0` that `IfClip` uses |
| `ConnectionDataIterator` | `0x01098638` | `0x00A27FF0` | `0x00A27DA0` | Record cursor +4, remaining count +8. The step `0x00A27DE0` walks the conditions of the current record to find the next one |
| `TrackContainer` | `0x010985EC` | `0x00A26D40` | `0x00A26CA0` | The node array of [the track table](cut-track-gate-random-and-register-clips.md#track-table) |
| `ChunkIterator` | `0x010985F4` | `0x00A27410` | `0x00A27270` | Chunk cursor +4, remaining count +8. Data at chunk +`0x10` (`0x00A272B0`), step `16 * u16(chunk+6)` (`0x00A27320`) |
| `ChunkIterator8` | `0x010985FC` | `0x00A27430` | `0x00A27350` | Same fields. Data at chunk +8 (`0x00A27390`), step `8 * u16(chunk+4)` (`0x00A273E0`) |
| `Scheduler::ListenerIterator` | `0x01094268` | `0x00A05090` | `0x00A1E0A0`, `0x00A1E0E0` | `0x00A1E0E0` builds it over the collection at +`0x10` of its argument and `0x00A1E0A0` over the collection at +`0x10` of `u32(argument+0xB8)`. `0x00A1E0E0` has eleven call sites, `0x00A03430` to `0x00A04E15`, one of them in the slot 8 notify routine `0x00A04B30` of [the listener slot table](cutscene-runtime-owners.md#scheduler-listener-slots). `0x00A1E0A0` has one, `0x00DE7901` |
| `ClipContainerFactory` | `0x01098650` | `0x00A28920` | `0x00A28170` | Three arguments at +8, +`0x0C` and +`0x10` |
| `ActorContainerFactory` | `0x010989A0` | `0x00A29A30` | `0x00A298A0` | Two arguments at +4 and +8 |
| `BlockFactory` | `0x01098AC0` | `0x00A2AEA0` | `0x00A2AE70` | One argument at +8. `0x00A2AD90` and `0x00A2AE00` each take 8 arena bytes and construct an object there from that argument, through `0x00A2B0D0` and `0x00A2B160` |

`ClipListenerHolderContainer` (table `0x00FBEBAC`) is on
[the show and hide dispatch page](showhide-clip-dispatch.md).

## RaptureMoveRegister listeners

STATIC. `Application::Scene::Cut::Register::RaptureMoveRegister` is a
template with the two listener classes as arguments. Its table `0x00FF557C`
has one slot, `0x0080F120`. Constructor `0x0080EFC0` stores its two
arguments at +4 and +8, builds a `RaptureMoveRegisterListener` at +`0x0C`
and a `RaptureMoveRegisterScheduleControllerListener` at +`0x10`, and passes
the second to slot 15 (vtable +`0x3C`) of the object that slot 77 (vtable
+`0x134`) of the +8 argument returns. The destructor `0x0080F080` passes it
to slot 18 (vtable +`0x48`) of the same object. The one caller of the
constructor is `0x0080E6D5`, which runs it on the same `this` that receives
the `Application::Scene::Vfx::RaptureSchEffectContainer` table `0x00FF55E4`
at `0x0080E6E7`.
`0x0080F3C0` creates a scheduler through the creator `0x00635690` and passes
the listener at +`0x0C` to slot 59 (vtable +`0xEC`) of the new wrapper, the
listener registration of the runtime owners page.

| Class | Table | Base table | Slots that are not stubs |
| --- | --- | --- | --- |
| `RaptureMoveRegisterListener` | `0x00FF53C8` | `ISchedulerListener` `0x00FB7A84` | 5 `0x0086D250` returns its second argument, 6 `0x0080FA00` returns 0, 8 `0x008D0B50`, 11 `0x0080EE00` deleting destructor |
| `RaptureMoveRegisterScheduleControllerListener` | `0x00FF53FC` | `ISceneObject::IScheduleListener` `0x00FF53AC` | 4 `0x008D0BA0`, 5 `0x0080EEC0` deleting destructor |

The other cells are `0x00712B40`, `0x00776340` and `0x00A72A30`, which only
return.

Slot 8 `0x008D0B50` takes two arguments. It calls slot 1 of the second,
which gives an object A, and slot 50 (vtable +`0xC8`) of the first, which
gives an object B. When slot 27 of A (vtable +`0x6C`) returns nonzero it
passes that result to slot 28 of B (vtable +`0x70`). The scheduler reaches
listener slot 8 through `0x00A1BF60` and `0x00A04B30`, with a wrapper and a
`ScheduleDataTransfer` as the two arguments (`0x00DE797A..0x00DE7984`,
`0x00A04C47..0x00A04C49`). Wrapper slot 50 `0x00A03AF0` returns the register
object of its scheduler, `u32(W+8)` plus `0xF0`, or 0 when wrapper slot 14 is
false, and transfer slot 1 returns the register object it carries. The slot 8
body does not test B for 0. Slots 27 and 28 of `ScheduleRegister` are the address and the copy
of string 4.

Slot 4 `0x008D0BA0` of the controller listener has the same body with slot
22 (vtable +`0x58`) in place of slot 50.

INFERRED. When a `ScheduleActor` starts a sub scheduler, this listener moves
string register 4 from the outer scheduler to the sub scheduler. The number
registers are not copied by it. The owner is the effect container, so the
copy serves schedulers that the effect code starts.

## ICutScenePlayerControl

STATIC. Table `0x00FEF27C` has 12 cells. Cell 0 is the deleting destructor
`0x007DFAA0`, and cells 1 to 11 all hold `0x009D364D`, the address that the
pure cells of `ISchedulerListener` and `ClipBase` slot 29 also hold. The
table is stored by four instructions: `0x007DFA90`, a two instruction routine
reached only by jumps from `0x00EABD03` and `0x00EABD6C`, `0x007DFAA8` in its
own slot 0, `0x007DFB25` at the end of the `CutScenePlayerControl` destructor
body `0x007DFAD0`, and `0x007DFE4A` in the `CutScenePlayerControl`
constructor `0x007DFE20`, which stores table `0x00FEF2B0` over it at
`0x007DFE5A`. The dword scan finds no other store, so
`CutScenePlayerControl` is the only class in the image that replaces the
cells.

The behaviour of the implementing slots 1 to 10 is in
[the control slots table](cutscene-runtime-owners.md#control-slots). This
table adds the two slots that table omits and a role for each.

| Slot | Implementation | Asks the player to | Tier |
| ---: | --- | --- | --- |
| 0 | `0x007E0120` | Destroy the control | STATIC |
| 1 | `0x007DFEC0` | Take a scheduler resource node and a reference object and create the wrapper | STATIC |
| 2 | `0x007DFCA0` | Play | INFERRED |
| 3 | `0x007DFCC0` | Stop, then release once stopped | INFERRED |
| 4 | `0x007DFD30` | Pause | INFERRED |
| 5, 6 | `0x007DFD50`, `0x007DFD80` | Read and write a number register by index | STATIC |
| 7, 8 | `0x007DFDA0`, `0x007DFDD0` | Read and write a string register by index, through register slots 29 and 30 | STATIC |
| 9 | `0x005C5C80` | Nothing. It returns false | STATIC |
| 10 | `0x007DFDF0` | Report the scheduler state word | STATIC |
| 11 | `0x007DFE10` | Nothing. It is a bare return | STATIC |

The RTTI catalog holds a local class of slot 1 whose name carries the method
signature `CutScenePlayerControl::SetScheduleData(ResourceNode*,
IReferenceResource*)`. Its table `0x00FEF2E4` is written in `0x007DFB50`,
which slot 1 calls at `0x007DFF10`. Slot 1 is therefore `SetScheduleData`.
No other slot name is in the image.

## Open

- The meaning of `ClipParameter` +`0x08` and +`0x10`, and the readers of the
  byte at S+`0x92`.
- The content of the `@FCURVE` and `Light` directory entries that the two
  views at `CutSceneResourceData` +`0x1C` and +`0x28` point at. `0x00A22020`
  stores the entry address T and `T + ((2 * u16(T) + 0x11) & ~0x0F)`, and
  `0x00A220A0` adds `16 * u16(T + 2 + 2k)` to the second, but the readers of
  the +`0x28` view were not traced.
- Any reader of the `DataPack` pointer at +`0x0C`, and the `@CDPT` record
  bytes at `P+0x08`. The callers `0x00A2793F`, `0x00A27A2F` and `0x00A27B1F`
  of the id lookup.
- Whether a scheduler outside `client/cut`, such as a character bank or a
  layout, holds a `StringClip`, `SetStringRegisterClip` or
  `GetStringRegisterClip` record.
- The script or native path that writes string registers 0 to 3. Only the
  copy of string 4 was traced.
- The class of the first argument of
  `RaptureMoveRegisterScheduleControllerListener` slot 4 and the caller of
  that slot.
- The behaviour of `CalculateRegisterClip` operators 3 and 4 for the pair
  `0x80000000` and -1, which `IDIV` cannot represent. No instruction guards
  it.
- The meaning of `ICutScenePlayerControl` slots 9 and 11, which the one
  implementation leaves empty.
- The arguments of `ClipContainerFactory`, `ActorContainerFactory` and
  `BlockFactory`, and the bodies of their build routines.
