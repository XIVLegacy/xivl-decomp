# ACB and MCB container layouts

An MCB holds the timed clips of one motion. An ACB holds the timed clips of
one action, most often one effect. The retail 1.23b client reads both with the
same chunk grammar, which differs from the grammar of the
[SCB scheduler](cut-scheduler-clip-layout.md#resource-header-and-directory).
This page gives the layout as the client reads it, the joins from each
container to other resources, the part of the scheduler end rule that is
specific to the two classes, and a census of the installed files.

## Evidence identity

Addresses are VAs in retail 1.23b `ffxivgame.exe`, PE32 x86, image base
`0x00400000`, 15,996,808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Functions were located with zword and ghidra-cli `0.2.2`. Every rule below
marked STATIC was read from instructions decoded with Capstone 5.0.7 in x86-32
mode, or from the cited vtable cell. OBSERVED marks file measurements made
with Python 3.10 standard-library reads of an install whose `game.ver` reads
`2012.09.19.0001`. INFERRED marks an interpretation. All results are static.
No client execution was observed. Values are little-endian.

## Nodes and revision check

STATIC. Factory `0x00DFB700` builds an `MccResourceNode` for type `mcb` and an
`AccResourceNode` for type `acb`, through constructors `0x00A22E80` and
`0x00A24020`. The [resource source page](timeline-scb-resource-binding.md)
describes the copy and view forms of this factory. Both nodes keep the
container pointer R at node `+0x50`.

Slot 6 of each node vtable checks the header and computes the memory that the
parsed object needs. It stores that size as a word at node `+0x58`.

| Step | MCB | ACB |
| --- | --- | --- |
| Primary vtable and slot 6 cell | `0x010980E4`, `0x010980FC` | `0x01098194`, `0x010981AC` |
| Slot 6 | `0x00A22900` | `0x00A23AA0` |
| Check and size routine | `0x00A225B0` | `0x00A23750` |
| `u32(R+0x08)` must be at least 2 | `0x00A225D1` | `0x00A23771` |
| `u8(R+0x0C)` must be 0 | `0x00A2263C` | `0x00A237DC` |
| Parser | `0x00A22990` | `0x00A23B30` |
| Scheduler factory | `0x00A1B570` | `0x00A1A470` |
| Second revision check | `0x00A1B462` | `0x00A1A362` |

The revision test is a lower bound, not an equality. A failure logs the file
value and the constant 2 and returns zero. The MCB message is at `0x010977A4`
and the ACB message at `0x01097534`. A nonzero endian byte logs the string at
`0x01098080` and returns zero.

## Chunk directory

STATIC. `T = R + u16(R+0x0E)` must start with `@RST`
(`0x00A2269F..0x00A226C5`). Every chunk has an 8-byte header.

| Chunk offset | Width | Meaning | Read at |
| --- | ---: | --- | --- |
| `+0x00` | 4 | Tag | `0x00A273A0` |
| `+0x04` | 2 | Chunk length in units of 8 bytes, header included | `0x00A273E0` |
| `+0x06` | 2 | Entry count of the chunk | `0x00A273B3` |
| `+0x08` | | Chunk data | `0x00A27399` |

The `@RST` data is a table of `s16(T+6)` dword offsets. The base for them is
the end of the `@RST` chunk (`0x00A2273F..0x00A22773`, `0x00A21F60`):

```text
E = T + 8*u16(T+4)
chunk[i] = E + u32(T+8+4*i)
name[i] = chunk[i]+8
data[i] = chunk[i]+0x18
```

`0x00A21F90` finds a chunk by comparing up to 8 bytes of its name and returns
the data address. `0x00A27080` looks up `@FCURVE`, `Light`, `CTrkPro`,
`String`, `ClipGid` and `Element`. The parsers find `RIDTBL` separately: from
index 1 upward, the chunk must have the tag `@RES` and the name `RIDTBL`
(`0x00A22180` for MCB, `0x00A23320` for ACB). The readers of the `Effect`
chunk are under [Effect chunk](#effect-chunk).

## Root chunk

STATIC. `chunk[0]` is the root. `s8(chunk[0]+0x14)` is its child count, and
the first child is the chunk after it (`0x00A22797..0x00A227C6`). MCB parser
`0x00A22230` and ACB parser `0x00A233D0` compare each child with the same five
tags and skip any other tag.

| Tag | Data, from child `+8` | Reader |
| --- | --- | --- |
| `@ATT` | Actor classes, 4 bytes each: u16 `String` index, u8 class revision | `0x00A271B0` |
| `@CPT` | Clip classes, same form | `0x00A27210` |
| `@BKT` | Blocks, one chunk each | `0x00A2A3B0` |
| `@DPT` | Data pack table | `0x00A29F00` |
| `@TRK` | Track table, kept as a pointer | `0x00A2238E` |

A second pass reads the actor records and the tracks (`0x00A1AE20` for MCB,
`0x00A19D20` for ACB).

- `String` index `n` names the NUL-terminated text at `S + s16(S+2*n)`, where
  S is the `String` data (`0x00A27234..0x00A27240`).
- `@ACT` holds `s16(+6)` records from `+8`. A record starts with an s16 length
  and a u8 `@ATT` index (`0x00A1AA20..0x00A1AA4A`).
- `@TRK` holds a dword count at `+8` and records from `+0x0C`. A record starts
  with an s16 parent index, where -1 means none. Its length is
  `(2*(u8(+3) & 0x1F) + 7) & ~3` (`0x00A268B0..0x00A268E8`).

## Block and clip records

STATIC. `@BKT` data is a chain of chunks. For each one `0x00A2A3B0` passes the
chunk data to `0x00A2AE00`, which builds a `LightBlock`, vtable `0x01098AEC`.

| `LightBlock` data offset | Width | Meaning | Slot |
| --- | ---: | --- | --- |
| `+0x00` | 4 | Start tick | 1, `0x00A2B190` |
| `+0x04` | 4 | End tick | 2, `0x00A2B1A0` |
| `+0x08` | 2 | Clip record count | 4, `0x00A2B1C0` |
| `+0x10` | | First clip record | 7, `0x00A2B280` |

Slots 5 and 6 return 0 (`0x00A2B1D0`, `0x00A2B1E0`). The name "end tick" rests
on the comparison under [MccScheduler end](#mccscheduler-end). No container
supplies a block instance chunk. The parsers pass a count of 1 and a static
`@CBIS` record, `0x01097FE8` for MCB (`0x00A2284E`) and `0x01098150` for ACB
(`0x00A234E1`).

A clip record has the header of an
[SCB clip record](cut-scheduler-clip-layout.md#clip-records). The iterator
adds `s16(D)` to reach the next record (`0x00A29D97..0x00A29D9E`). Builder
`0x00A28510` selects the `@CPT` entry with `u8(D+2)` (`0x00A2861C`) and calls
the factory registered for that class name (`0x00A28695`). It does not compare
the ordinal with the class count.

Start and end ticks use the
[scheduler time unit](cut-scheduler-clip-timing.md#time-unit), 10000 ticks for
one frame at 30 frames per second. The start test and the end test of a clip
are the [common scheduler rules](cut-scheduler-clip-timing.md#begin).

## Joins

### RIDTBL

STATIC. The `RIDTBL` data H has two parts. Constructor `0x00A25690` retains
both. The names are 16-byte cells from `H + u16(H+6)`. The second part is at
`K = H + u32(H+8)`, and its type dwords start at `K + u16(K+6)`. The count of
each part is the u16 at its own `+0x0C` (`0x00A2751F`, `0x00A27715`). The
[name provider page](combat-motion-name-provider.md#resourcereference-and-serialized-provider)
covers the name lookup.

ResourceReference slot 0, `0x00A274F0`, takes an index, reads the name and the
type at that index, and calls slot 1, `0x00A27490`. Slot 1 asks the listener
given by the caller first and the retained provider second, each through its
virtual `+0x10` with the type and the name. The first nonzero result wins.

### MCB to MTB

The [motion request](motion-resource-request.md#request-assembly) finds an MCB
by name under type `0x006D6362`. The MCB then selects its own MTB.

STATIC. `MccScheduler::CreateMotion`, `0x00A18D40`, takes actor record 0 and
passes `u32(record+4)` to ResourceReference slot 0
(`0x00A18E30..0x00A18E67`, getter `0x00A17510`). It passes the resource to the
`MotionController` and keeps the returned index at scheduler `+0x1D0` and the
motion at `+0x1D4` (`0x00A18E9F..0x00A18F31`). The
[motion length section](../actor/crafting-presentation.md#motion-length)
identifies those receivers. A missing actor, controller or resource and an
index of -1 each log one error and return 0.

The same record holds these fields:

| Record offset | Read | Use |
| --- | --- | --- |
| `+0x04` | u32, `0x00A17510` | `RIDTBL` index of the motion |
| `+0x08` | u8, `0x00A17520` | Layer count, limited by motion virtual `+0x30` (`0x00A18F42..0x00A18F75`) |
| `+0x0C` bit 6 | `0x00A17560` | Loop byte of the `MccObject`, set at `0x00A710E8` through `0x00A70E40` |

Layer `i` uses actor record `i+1`. `CreateMotion` passes the layer and the
result of `0x00A17420` to motion virtual `+0x34`
(`0x00A18F7B..0x00A18FA2`). That result is 1 only when byte `+0x6C` of the
runtime actor object is nonzero and bit 6 of `u8(record+6)` is set.

### Effect chunk

STATIC. The `Effect` data is a 16-byte name and a type dword. Four functions
read the pointer to the chunk name at `0x01097FA4` and look the pair up. An
empty name skips the request in each.

| Function | Use |
| --- | --- |
| `0x00A17720` | ActionClip helper. It parses the ACB and requests the pair from the provider of its parent scheduler (`0x00A17769..0x00A177C3`). |
| `0x00A1C8A0` | Scheduler setup for both factories (`0x00A1A3C4`, `0x00A1B4C4`). It requests the pair through the scheduler's own ResourceReference (`0x00A1C8CF..0x00A1C915`). |
| `0x00A01420` | It parses an `scb`, `acb` or `mcb` node and stores the resource that a supplied provider returns (`0x00A0148A..0x00A014D8`). `0x00A016F0` calls it for each `RIDTBL` entry that the provider resolves (`0x00A01720..0x00A01772`). |
| `0x00A013B0` | It makes the same request as scheduler setup and returns the result (`0x00A013B6..0x00A0140A`). No caller was found. |

The
[Paladin example](../actor/job-change-effect.md#paladin-listener-and-creator-ownership)
follows the result to an effect.

An ACB is itself the target of an ActionClip name index, as described in the
[ActionClip payload](cut-scheduler-clip-payloads-ranks-14-22.md#actionclip).
An action therefore reaches a visual through ActionClip, ACB, `Effect` and
VINS. A MotionClip record in an ACB reaches an MCB through the
[name index](cut-scheduler-clip-payloads.md#motionclip) at `D+0x10` and the
`RIDTBL` of the ACB. No sound resource type occurs in an installed ACB or MCB
`RIDTBL`.

## MccScheduler end

The [crafting page](../actor/crafting-presentation.md#scheduler-time-and-its-step)
owns the clock step and its caller, `MccObject` slot `+0x50`, `0x00A71160`.
The end differs from the SCB scheduler.

STATIC. The step `0x00A1F3C0` changes the block or ends the scheduler through
`0x00A1E820` only when `0x00A1E380` returns nonzero (`0x00A1F4FA..0x00A1F505`)
or in skip mode 1 (`0x00A1F465..0x00A1F47B`). `0x00A1E380` returns the result
of scheduler virtual `+0x44` (`0x00A1E522..0x00A1E527`).

| Class | Cell | Method | Result |
| --- | --- | --- | --- |
| Scheduler | `0x01097A98` | `0x00A1CB60` | 1 when no clip is held and the time has reached the block end tick |
| MccScheduler | `0x010971A0` | `0x00A187D0` | always 0 |
| AccScheduler | `0x010976A0` | `0x00A1A580` | always 0 |

So outside skip mode 1 the step does not end an MccScheduler or an
AccScheduler at the block end tick. Virtual `+0x40`, `0x00A1CBD0`, still
reports that the end tick was reached.

`0x00A71160` compares the scheduler time plus one step with a length L before
it calls the step. L is `MccObject` virtual `+0x20`, `0x00A70C30`: the motion
length at `+0x24`, or the dword at `+0x28` when that is nonzero and lower.

- Loop byte `+0x14` is 1 (`0x00A711D2..0x00A7120E`): at L the scheduler time
  is set to the loop start at `+0x2C` plus the overshoot, through `0x00A1C640`.
  The dword at `+0x18` is incremented.
- Otherwise (`0x00A71214..0x00A7121F`): at L the dword at `+0x18` is set to 1.
  The scheduler time is not changed.
- Both cases then call virtual `+0x50` of the object that CharaActor virtual
  `+0x134` returns (`0x00A71226..0x00A71246`). For a `ScheduleController` that
  is `0x00A66400`, which calls virtual `+4` of each entry of its listener
  vectors. `MccListener` has the empty method `0x00A09F40` in that slot. That
  an `MccListener` is in one of those vectors was not shown.

`0x00A1C640` sets bit 5 of scheduler byte `+0x90`. The next step then ends each
clip in state 2 and [phase](cut-scheduler-clip-timing.md#phase-word) 0 or 2,
except a phase 2 clip with a nonzero virtual `+0x64` result. It clears the clip
cursor and the flag (`0x00A1EF7B..0x00A1F0A3`).

Release is a separate action of the owner. `0x00A71130` removes the motion
through `0x00A18770` and deletes the scheduler. Controller virtuals `+0x10`
and `+0x14` call it (`0x00A65FBE`, `0x00A66970`).

## Installed census

OBSERVED. The census scanned every file below `client/vfx`, `client/cut`,
`client/chara/mon`, `client/chara/wep`, `client/chara/bgobj` and
`client/chara/pc`, 47,586 files, and all 140,180 files below `data` for
`SEDBMCB` and `SEDBACB`. It parsed each hit with the rules above. The
`client/script` and `client/sqwt` trees held neither signature.

| Measurement | MCB | ACB |
| --- | ---: | ---: |
| Containers | 50,738 | 4,632 |
| Files that hold them | 16,449 | 1,776 |
| Revision 2, endian byte 0, header size `0x30` | 50,738 | 4,632 |
| Clip records | 127,008 | 5,064 |

By tree the MCB counts are 29,654 in `pc`, 13,489 in `cut`, 6,961 in `mon`, 546
in `wep`, 74 in `bgobj` and 14 in `vfx`. The ACB counts are 65, 1,758, 1,365,
0, 128 and 1,044. The other 272 ACBs are below `data`, 220 in
`data/15/D9/00/00.DAT` and 52 in `data/15/D9/00/01.DAT`. No MCB is below
`data`.

Every container met these rules without a mismatch:

- The class ordinal is below the class count. All records fit in the block
  chunk, with 0 or 4 bytes left.
- There is one block, with the tag `@BLK` and start tick 0.
- Record starts, read as signed values, are in ascending order and below the
  block end tick. Every start and end tick is a multiple of 10000. In 18 MCBs,
  the first start is -100000, always on `RaptureNqActionEndClip`.
- `s16(D+0x0C)` is the position of the record.
- The root child count is 7. The children are `@ATT`, `@CPT`, `@ACT`, `@TRK`,
  `@BKT` and two `@RES`. The two `@RES` are `chunk[1]` and `chunk[2]`, which
  the walk reaches after the root's own five chunks and skips. No container
  has a `@DPT` child.

Chunk names are fixed for MCB: `motionC`, `RIDTBL`, `Effect`, `String` and
`ClipGid`. ACB has three sets:

| ACB chunk names | Containers |
| --- | ---: |
| `actionC`, `RIDTBL`, `@FCURVE`, `Effect`, `Element`, `String`, `ClipGid` | 4,612 |
| `actionC`, `RIDTBL`, `Effect`, `CTrkPro`, `String`, `ClipGid` | 19 |
| `actionC`, `RIDTBL`, `Effect`, `String`, `ClipGid` | 1 |

MCB actor classes are `MotionCommand` and `LayerActor`. The only ACB actor class
is `ActionActor` in 4,608 containers, which include the 20 of the last two
sets. The other 24, all in the first set, have `ActionActor` and `ProxyActor`.

### Clip classes

Size is the whole record, so the payload is 16 bytes less. Revision is the u8
of the `@CPT` entry.

| MCB class | Records | Size in bytes (records) | Revision |
| --- | ---: | --- | --- |
| `MotionCommandClip` | 50,738 | 16 | 1 |
| `IKTargetLimitClip` | 18,355 | 452 (17,851), 352 (501), 52 (3) | 1 |
| `RapturePhysicsIgnoreLookAtClip` | 12,967 | 28 | 0 |
| `RaptureFacialPoseForMccClip` | 9,957 | 64 (9,955), 60 (2) | 1 for 64, 0 for 60 |
| `PhysicsEnableDrawClip` | 8,758 | 312 (4,837), 184 (2,420), 48 (1,164), 76 (303), 356 (27), 364 (6), 128 (1) | 0 |
| `RaptureNqActionEndClip` | 5,460 | 20 | 0 |
| `RaptureFootstepTriggerClip` | 4,387 | 24 | 0 |
| `RaptureNqActionStartClip` | 3,843 | 20 | 0 |
| `RaptureWeaponAutoScaleClip` | 2,322 | 28 | 0 |
| `RaptureMccStopAndAutoWaveClip` | 2,242 | 40 | 0 |
| `RaptureCharaActionSoundClip` | 1,758 | 32 | 0 |
| `RaptureWeaponAutoConstClip` | 1,517 | 24 | 0 |
| `RaptureSoundClip` | 1,488 | 64 (1,223), 44 (265) | 2 and 3 for both sizes |
| `RaptureWeaponAnimationClip` | 1,359 | 60 (1,352), 52 (7) | 1 for 60, 0 for 52 |
| `RaptureSoundPauseClip` | 828 | 28 | 0 |
| `RaptureFootstepLoopTriggerClip` | 525 | 24 | 0 |
| `RaptureFacialIgnoreBlinkClip` | 426 | 20 | 0 |
| `RaptureCameraQuakeClip` | 78 | 24 | 0 |

Every MCB has exactly one `MotionCommandClip`, at tick 0, with no payload.

| ACB class | Records | Size in bytes | Revision |
| --- | ---: | ---: | ---: |
| `EffectClip` | 4,918 | 48 | 1 |
| `MotionClip` | 64 | 44 | 2 |
| `RaptureCharaColorFadeClip` | 23 | 60 | 0 |
| `KillClip` | 15 | 24 | 1 |
| `RaptureSoundClip` | 13 | 44 | 3 |
| `RaptureFacialLipSyncClip` | 11 | 24 | 0 |
| `RapturePhysicsLookAtClip` | 9 | 52 | 0 |
| `RaptureFacialPoseForSchClip` | 8 | 56 | 0 |
| `ShowHideClip` | 2 | 20 | 1 |
| `RaptureTurnClip` | 1 | 20 | 0 |

### Join checks

OBSERVED. The RIDTBL type of every container and the `Effect` type of the 272
ACBs below `data` were read. An MCB `RIDTBL` holds one `mtb` entry. An ACB
`RIDTBL` holds only `mcb` and `mtb` entries or none. Those 272 ACBs have an
empty `RIDTBL` and an `Effect` name of type `vins`.

The RES directories of the six `client` trees were also walked, with the `pc`
tree limited to `c001`. That covers 24,054 MCBs and 4,300 ACBs. Of the MCBs,
6,960 sit in a RES directory nested inside another entry. Names are compared by
the last path component.

- Actor record 0 of each MCB has index 0. The layer count plus 1 equals the
  actor record count.
- 24,053 MCBs have a `RIDTBL` name equal to their own entry name. The exception
  is in `client/chara/bgobj/b922/act/cmn/lib/base/0101`, where the entry name
  ends in `.win32`.
- 24,049 MCBs have an MTB of that name in the same file. The other five are
  that container and four in `client/chara/mon/m917/act/2sp_emp/wss/base`,
  files `0018` and `0019`.
- 4,280 of these ACBs have an `Effect` name, always of type `vins`. 4,258 of
  them have a VINS of that name in the same file. The other 22 are four below
  `client/chara/bgobj` and 18 in `client/cut/man40635/DataSet`.
- The 20 ACBs with an empty `Effect` name are all below `client/cut`. 19
  of them have `RIDTBL` entries, of types `mcb` and `mtb`. The other 4,281
  ACBs have none. All 64 MotionClip indexes select an `mcb` entry.

A missing name in the same file is not proof of a failed lookup. Where the
provider searches was not traced here.

## Limits

- `@DPT`, `Light` and the `@FCURVE`, `Element` and `CTrkPro` contents were not
  decoded. Neither were the other bytes of the actor records.
- This corpus walk leaves clip payloads outside its decoded inventory.
  The static layouts are documented for
  [IKTargetLimitClip](rapture-facial-physics-chara-clips.md#raptureiktargetlimitclip),
  [RapturePhysicsIgnoreLookAtClip](rapture-facial-physics-chara-clips.md#rapturephysicsignorelookatclip)
  and [RaptureSoundPauseClip](rapture-loop-effect-sound-sky-clips.md#rapturesoundpauseclip).
  The `RaptureNqActionStartClip` and `RaptureNqActionEndClip` payloads remain open.
- `PhysicsEnableDrawClip` has its own
  [payload section](cut-plugins-physics-sound-clips.md#physicsenabledrawclip-payloads).
- The code that calls the controller's release virtuals after a motion ends
  was not traced here.
- The end of an AccScheduler by its ActionClip was not reread.
- The `Effect` names of the ACBs below `data` were not matched to VINS entries.
