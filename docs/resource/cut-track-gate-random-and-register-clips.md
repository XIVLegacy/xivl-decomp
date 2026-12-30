# Cut scheduler track gate, RandomClip and register clips

The scheduler start walk skips a clip whose track node, or any ancestor of
that node, is disabled. `IfClip` is the only clip class traced here that
clears and sets those node flags. `RandomClip` draws a value that an `IfClip`
condition can read. `GetNumberRegisterClip` and `SetNumberRegisterClip` copy a
value between a register array and another clip. The `IfClip` record layout,
branch evaluation and condition operators are on
[the grand company mission bytecode page](../event/grand-company-mission-bytecode.md#ifclip-record).

## Source

Source: retail 1.23b `ffxivgame.exe`, PE32 x86, 15,996,808 bytes, image base
`0x00400000`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`. All
addresses are VAs. The tools were `ghidra` CLI decompilation and
disassembly of that image, and the vtable slot catalog
[ffxivgame.vtable_slots.jsonl](../../config/ffxivgame.vtable_slots.jsonl),
whose `fn_rva` values are RVAs (add `0x00400000`). D is a clip record with
the shared header on
[the clip layout page](cut-scheduler-clip-layout.md#clip-records). Values are
little-endian. S is the scheduler object of
[the clip timing page](cut-scheduler-clip-timing.md).

## Track table

The `@CTRK` child of the root chunk is built by `0x00A26850`. The parser
passes it the chunk data, which is the chunk start plus `0x10` (`0x00A25C92`
to `0x00A25CA0`, `0x00A272B0`). The result is stored at S+`0x58`.

| Data offset | Width | Field |
| ---: | ---: | --- |
| `+0x00` | 4 | `s32` track count N |
| `+0x04` | | First entry |

An entry starts with `s16` parent track, which is -1 for none. Byte `+3` has
an element count n in its low five bits, and `s16` elements follow from
`+4`. The next entry follows after `(2n + 7) & ~3` bytes (`0x00A268D7` to
`0x00A268E8`). The meaning of the elements is UNKNOWN. Their accessors are
`0x00A2A7E0` and `0x00A2A7F0`.

`0x00A26CA0` allocates N nodes of `0x14` bytes, and constructor `0x00A2A720`
zeroes the parent, first child, next sibling and entry pointer and sets the
byte at node +`0x0C` to 1. Every node therefore starts enabled. For entry k
with a parent p, `0x00A2A780` makes node p the parent of node k and pushes k
at the head of p's child list. `0x00A2A7D0` stores the entry pointer at node
+`0x10`. The node array is at container +`0x08` and the node count is at
container +`0x10`.

OBSERVED with a local walk of the layout above, not a tracked tool: the
`com0l110` scheduler has N = 50 and its entries fill the 256-byte chunk
exactly. In it the parent of track 44 and of track 46 is track 43, which is
the group word of the `IfClip` at track 43 on
[the mission bytecode page](../event/grand-company-mission-bytecode.md#aftermath-recognition-branch).
The same walk over every scheduler in the install found the entries filling
the chunk exactly, no parent outside the table, and no clip with a track
word outside the table.

## Begin gate

The clip track is `s16(D+0x08)`, read sign-extended by the default slot 22,
`0x00A21190`. The start walk `0x00A1D330` calls the gate `0x00A26B00` on it
at `0x00A1D46A` to `0x00A1D47F`. The gate compares the track as an unsigned
number with the node count and returns false when it is not below. Otherwise
`0x00A2A7A0` returns false at the first node on the parent chain whose byte
+`0x0C` is 0 and true at the end of the chain.

A false gate sends the walk to `0x00A1D776`, which advances the walk index
and tests the next clip. Three facts follow from the instructions:

- The gate comes before the start tick comparison at `0x00A1D485`, so a clip
  on a disabled track is passed over even when its start tick is still
  ahead.
- No begin runs for a passed-over clip, so its state stays 0.
- The walk index is stored to S+`0x94` at `0x00A1D729` when the walk ends,
  so a passed-over clip is not reached again by a later walk.

## IfClip effect on the nodes

The `IfClip` begin ends by calling `0x00A20000` with `s16(D+0x10)` and the
selected target (`0x00A29690`, `0x00A2972A`). With target -1 it jumps to
`0x00A26B70` on the node for `s16(D+0x10)`, which sets byte +`0x0C` to 0 on
each child of that node. Otherwise it jumps to `0x00A26B20` on the target
node. That routine sets byte +`0x0C` to 0 on each child of the target's
parent when the target has a parent, and then sets the target's byte to 1.
These array reads are not bounds checked.

## Condition operand order

The condition evaluator `0x00A2A9A0` pushes the condition literal, calls the
tested clip's slot 15 with no argument, and pushes the returned value and the
operator before `0x00A2A8A0` (`0x00A2A9E8` to `0x00A2A9FE`). The literal is
the third argument and the clip value the second, so operator 3 holds when
the clip value is above the literal. The operator table on the mission
bytecode page has that orientation. An operator of 0 holds for any existing
clip without using the value.

The clip is looked up in the container at S+`0x34` through `0x00A21430`,
which fails for an index that is negative or not below the count. The same
container backs `0x00A1B790`, which `0x00A1FFB0` calls, so the register clips
below address clips the same way.
INFERRED: this is the list that ClipSyncClip indexes address.

OBSERVED with a local walk, not a tracked tool: the install holds 1,012
`IfClip` records and 4,452 conditions. Every condition has type 0 and
operator 1, 2, 3 or 4. Each record ends exactly after its last condition,
so a literal such as 9999 is a condition value and not a trailer. Ten
conditions name an index outside their scheduler. The tested classes are
RaptureGetActorNumberClip, RaptureGetActorCategoryClip, NumberClip,
RaptureGetPlatformClip, RaptureAskClip and RaptureQuestInfoClip. That walk did
not cover the 42 `IfClip` records of the
[installed layouts](layout-scheduler-clips.md#random-branch), which all test a
RandomClip.

## Clip value accessors

Slot 14 stores a value and slot 15 returns it (`0x00A21110`, `0x00A21120` in
the base table). The base accessors keep a 16-bit word at clip +`0x30` and
return it sign-extended. The base begin `0x00A20F30` clears bit 16 of that
dword and ORs in `0xFFFF`, so a clip that calls the base begin holds -1.

The vtable catalog shows base slot 14 and 15 entries for 95 of the 102
classes of [the class census](cut-scheduler-clip-class-census.md). The seven
classes with other entries are MotionClip, ActionClip,
RaptureGetActorNumberClip, RaptureGetActorCategoryClip, NumberClip,
RaptureAskClip and RaptureQuestInfoClip. Which of the 95 write the word is
untraced. The two actor classes are under
[Actor value clips](#actor-value-clips).

NumberClip slot 14 and 15 are `0x00DFB230` and `0x00DFB240`, which store and
return the dword at clip +`0x38`. Its slot 1, `0x00DFB2A0`, calls the base
begin and then slot 14 with `s32(D+0x10)`. The value of a NumberClip that has
not begun is UNKNOWN.

## Actor value clips

RaptureGetActorNumberClip (vtable `0x01018D84`) and
RaptureGetActorCategoryClip (vtable `0x01019864`) read one value from a cast
actor when they begin. Slots 14 and 15 store and return the dword at clip
+`0x38` (`0x008239F0` and `0x00823A00`, `0x00823D50` and `0x00823D60`). Both
use this record:

| Offset | Width | Field |
| ---: | ---: | --- |
| `D+0x10` | 4 | Not read by slot 1 |
| `D+0x14` | 4 | Cast actor index |
| `D+0x18` | 4 | Field selector |

STATIC. Slot 1 is `0x00823AD0` for the number clip and `0x00823E30` for the
category clip. Each runs the base begin and stores -1 through slot 14. The
-1 stays when one of these holds:

- Virtual +`0x24` of the object at clip +`0x24` returns 0.
- Virtual +`0x1C` of the actor that `0x00A1FFA0` returns for `D+0x14` is
  false. An error text is logged.
- That actor fails the cast to `CharaActor`. An error text is logged.

Otherwise the result of a reader is stored at clip +`0x38`. V is the
CharaVisual at actor +`0x2B5C`, with the category at V+`0x54` and the number
at V+`0x58` of
[the base-model split](../actor/appearance-path-decoder.md#base-model-split).

| Clip | Selector | Reader | Value |
| --- | ---: | --- | --- |
| Number | id | `0x0065EA20` | The [appearance lane reader](../actor/face-word-lane-accessors.md#reader) for that id |
| Category | 0 | `0x0065EA90`, `0x006B70A0` | First table below |
| Category | 1 | `0x0065EA60`, `0x006B82D0` | 3 when V+`0x54` is nonzero, else the body class table of [the footstep page](footstep-detector-and-ground-material.md) |
| Category | other | none | -1 stays |

Selector 6 of the number clip resolves to word 0 of the first bank
(`0x006B7550` entry 0, `0x006B6E69`), which is V+`0x5C`. That is record dword
0, the base model value before the split, returned without a mask. For a PC
model it equals the number, so `c001` to `c009` give 1 to 9.

`0x006B70A0` returns 0 when V+`0x54` is nonzero or V+`0x58` is negative.
Otherwise it maps V+`0x58` through the byte table at `0x006B70E4`:

| V+`0x58` | Value |
| --- | ---: |
| 5, 6 | 1 |
| 3, 7, 9, 23 | 3 |
| Any other | 2 |

When virtual +`0x268` of the actor is nonzero, the number reader returns -1
and both category readers return 0.

OBSERVED with a local walk, not a tracked tool: the `client/cut` tree holds
552 number records, all with selector 6, and 331 category records, 329 with
selector 0 and 2 with selector 1. `D+0x10` is 0 in all of them, and every
cast actor index is inside the actor list of its scheduler.

UNKNOWN: the meaning of virtual +`0x268`, of the +`0x24` test and of the
category values. INFERRED: the appearance of the cast actor must be applied
before the clip begins for the value to describe it, because slot 1 reads
the visual once.

## RandomClip

RandomClip slot 1 is `0x00DE7CA0` and its slot 14 and 15 are the base
accessors. The record is:

| Offset | Width | Field |
| ---: | ---: | --- |
| `D+0x10` | 4 | `s32` row count |
| `D+0x14` | 8 each | Rows |

A row is `s16` low bound at `+0`, `s16` high bound at `+2` and `f32`
threshold at `+4`. The begin runs the base begin and then draws one random
word w1 with `0x00A012A0`. It forms the float whose bits are
`(w1 & 0x7FFFFF) | 0x3F800000` and subtracts the double 1.0
(`0x00F598A0`, `0x00A012C8` to `0x00A012CB`), which gives r in 0 up to
but not including 1. It takes the first row in order whose threshold is
above r. A row is skipped while its threshold is not above r. When no row
qualifies, the begin returns and the value stays at the base begin's -1.

For the chosen row `0x00A012E0` draws a second word w2 and returns
`((m + ((m >> 31) & 0xFFFF)) >> 16) + low`, with `m = (w2 & 0xFFFF) *
(high - low)` as signed 32-bit values and an arithmetic shift. The result is
at least low and below high for a high above low. It is stored through slot
14, so the 16-bit store truncates it. The routine then logs
`RandomClip(%d)=%d` through the pointer at `0x012651B4`.

The generator is the additive lagged state `0x00A011B0` operates on, at
offset `0x28` in a per-thread object found through the TLS slot index at
`0x01363F38`. Its seeding and the stream it produces are not traced, so a
draw is an input.

OBSERVED with a local walk, not a tracked tool: the `client/cut` tree holds 18
RandomClip records. Each has one row. Seventeen have bounds 1 and 6 and one
has bounds 0 and 4, all with threshold 1.0. Character banks under
`client/chara/pc` hold many more, some with several rows and thresholds below
1.0, as [idle fidgets](../actor/idle-fidgets.md#selection-and-timing)
shows.

## Register clips

Both classes use the same record fields and base begin.

| Offset | Width | Field |
| ---: | ---: | --- |
| `D+0x10` | 2 | `s16` index of the other clip |
| `D+0x12` | 2 | `s16` register index |

GetNumberRegisterClip slot 2 is `0x00DFAEC0`. It runs the base update, looks
up the clip at `s16(D+0x10)` through `0x00A1FFB0`, and when that exists reads
register `s16(D+0x12)` through vtable +`0x44` of the object at +`0xF0` of the
`0x00A20070` result and stores it through the clip's slot 14.

SetNumberRegisterClip slot 2 is `0x00DFB0A0`. It runs the base update, looks
up the clip at `s16(D+0x10)`, and when that exists reads its slot 15 value
and writes it to register `s16(D+0x12)` through vtable +`0x48` of the same
object.

The `ScheduleRegister` class has the matching slot 17 and slot 18
(`0x00A29AC0` and `0x00A29AD0`), which read and write the dword at
this+`4 + 4 * index` with no bounds check. INFERRED: the object at +`0xF0` is
a `ScheduleRegister`, because only the two slot offsets agree. The object
count, the register count and the source of register values are UNKNOWN. The
Lua argument path to register 1 is left open on the mission bytecode page.

Slot 2 is the update, which the start walk calls on each begun clip after the
walk ends (see [Update](cut-scheduler-clip-timing.md#update)). A register
clip therefore acts after every clip of the walk has begun.

OBSERVED with a local walk, not a tracked tool: the install uses register
indexes 0 to 7. GetNumberRegisterClip uses all eight and SetNumberRegisterClip
uses 0 to 7 as well.
