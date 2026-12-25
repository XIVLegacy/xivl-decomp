# Mount rider attachment, reveal and release

How the client keeps a rider and its mount together, what hides the pair while
the mount motion ends, when the mount model goes away, and what the posture
dispatch tables select. The
[mount resolver page](goobbue-mount-resolver.md) owns the constraint matrix
and the mounted gait. The
[mounted movement page](mounted-movement-and-camera.md) owns the outline of
the mount and dismount handlers. This page settles items those pages leave
open.

Binary: retail 1.23b `ffxivgame.exe`, 15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VA. Instructions, vtable cells and switch tables
were decoded with Capstone from the section mapped file bytes. Direct callers
come from a scan of `.text` for `E8` and `E9` rel32 transfers. Class data came
from Zword and was checked against the bytes. All results are static. No
client ran.

`C` is the rider CharaActor and `M` its carrier, the actor that shows the
mount. `S = C+0x590` is the posture object, with selected state `S+0x5A8`,
committed `S+0x5A9`, desired `S+0x5AA`, phase `S+0x5AD` and subphase
`S+0x5AE`. `F = C+0x1530` is the
[fade object](actor-visibility.md#spawn-fade) and `P = S+0x1D0` the mounted
motion machine.

## Verdict

| Claim | Tier | Section |
|---|---|---|
| The carrier is placed on the rider, not the rider on the carrier. The joint is hierarchy record 0 and both local vectors are zero | STATIC | [Placement](#placement) |
| The mount path stores a position for the carrier only. The dismount path stores a move target for the carrier only | STATIC for the scanned call depth | [Position stores](#position-stores) |
| Motion state `0x18` plays `cbnm_ch_on` and `0x19` plays `cbnm_ch_off`. Their completion lets the handlers finish | STATIC | [Mount motion](#mount-motion), [Release](#release) |
| The rider's alpha goes to 0 when the mount motion completes. Rider and carrier then fade in together | STATIC for the writes, INFERRED for the look | [Reveal](#reveal) |
| Bit 3 of `+0x2AF0` makes a departing carrier follow the ground on its own | STATIC for the readers, INFERRED for the purpose | [Bit 3](#bit-3-of-0x2af0) |
| The carrier is released at the end of the dismount motion, not at the end of its own fade | STATIC | [Release](#release) |
| A mounted player gets no touch bits `0x02` and `0x04` | STATIC | [Touch byte](#touch-byte-while-mounted) |
| Table `0x007C1E70` is only ever indexed with 70 | STATIC | [Posture tables](#posture-tables) |
| The chocobo resume checker waits for element event `0x55` through bit 2 of element byte `+0x26D` | STATIC | [Resume checker](#resume-checker) |

## Placement

STATIC. Three steps of the carrier's own update place it. None of them writes
the rider.

| Step | Work |
|---|---|
| `0x007B6C20`, at `0x007B6C3A..0x007B6C76` | A nonzero `M+0x2B98` skips the movement of the carrier |
| `0x007A78E0`, at `0x007A78FA..0x007A7920` | Reads the rider position through slot `+0x88` and passes it to carrier slot `+0x74`. The [ground dispatch](ground-placement-acceptance.md#dispatch) lists this route |
| Slot 86, `0x00A5FF60` | Builds the [constraint matrix](goobbue-mount-resolver.md#qualified-hierarchy-matrix-and-zero-local-placement) and writes the carrier model matrix (`0x00A600EF`) and position (`0x00A600FD`) |

The link call `0x006627E0` passes the carrier as receiver, the rider as
source, selector 0 and two zero vectors (`0x00662806..0x0066282E`). `0x00A60620`
stores the selector at constraint `+0x24` and the vectors at `+0x00` and
`+0x10` (`0x00A606F4..0x00A60722`). Selector 0 reads the first hierarchy record
of the rider when its model has a hierarchy. The resolver page joins that
record to
[`n_root`](goobbue-mount-resolver.md#installed-idle-and-root-correspondence)
for the installed c001 skeleton.

INFERRED: no seat joint of the mount takes part in this path. How high the
rider sits is then a matter of the two ride poses, not of an offset in code.

While committed state is 15 or 91 and carrier slot `+0x268` returns 0, the rider
also stores its own Y scale divided by the carrier's Y scale at `C+0x470`
(`0x007B6D98..0x007B6E0A`).

## Position stores

STATIC. Direct calls below both handlers were followed for four levels, along
local branches but not through switch tables. The scan looked for SSE stores to
the position fields of the movement helper `H = actor+0xBF0` and for uses of
slots `+0x74` to `+0x84`.

| Handler | Routine | Actor | Store |
|---|---|---|---|
| Mount | `0x006667F0` through `0x0065CB80` (`0x00666999`) | Carrier | Rider position at `+0x11F0` (`0x0065CBCB`), then `0x007A7CC0` (`0x0065CC12`) sets `H+0x10`, `H+0x50`, `H+0x90` and `H+0xA0` (`0x007A7CFC..0x007A7D28`) and calls `0x0065B7F0` with mode 0 |
| Both | `0x007AFD90` through `0x007A5070` (`0x007AFF84`) | Rider | Copies the rider's current position to `H+0x10` (`0x007A50A5..0x007A50AE`). It moves nothing. Only the selected actor with a nonzero requested level reaches it (`0x007AFF42..0x007AFF54`) |
| Dismount | `0x007A76C0` (`0x007BE67F`) | Carrier | New target at `H+0x50` and the old one at `H+0x90` (`0x007A76FC..0x007A7711`) |

The dismount handler reaches the rider row through `0x00665140`. So no scanned
routine gives the rider a new position. Deeper calls, computed calls, switch arms
and stores through other addressing are outside this bound.

## Mount motion

STATIC. Subphase 1 of the mount handler calls `0x007AC5A0` with 0
(`0x007BE019..0x007BE01D`). It builds a delegate over `0x007A3D80`, which sets
`S+0x5B4` bit `0x2000`, and passes whether the committed state is 0 to the
mounted installer `0x008C0AD0` (`0x007AC6D3..0x007AC6EE`). The installer keeps
the delegate at `P+0x04`.

| Installer inputs | Result |
|---|---|
| Argument 0 and committed 0 | Motion state `0x18` (`0x008C0C5A..0x008C0C61`) and one more pending transition through `0x007A3010` (`0x008C0C6E`) |
| Anything else | State 1, the ride idle, and the delegate runs at once (`0x008C0CA0..0x008C0CB7`) |

The name table `0x008AA6F0` gives state `0x18` the name `cbnm_ch_on`
(`0x01059E40`) and state `0x19` the name `cbnm_ch_off` (`0x01059E4C`). The
[family name map](goobbue-mount-resolver.md#selected-idle-request-and-update-ownership)
turns `ch` into `gb` for a nonzero family. If the motion request fails for
state `0x18` or `0x19`, the metadata fallback is skipped and the completion
callback runs immediately (`0x008B5A66..0x008B5A72`, `0x008B5AEF..0x008B5B1A`).

Subphase 2 of the mount handler tests `0x007AC240` with `cbnm_ch_on`,
`cbnm_ch_id0` and `cbnm_ch_02f_lp0` (`0x007BE092..0x007BE0EA`). This is a test
of the motions now held by the actor, not of a resource lookup. It returns
true when the two counts at `C+0x44C` and `C+0x464` add to 0, or when they add
to 1, the first is nonzero and that motion has the given name
(`0x007AC246..0x007AC2E9`). INFERRED: the carrier is created only after the
earlier motions have left the stack. On a first mount the carrier does not
exist when state `0x18` starts.

OBSERVED. In the installed rider bank
`client/chara/pc/c001/act/cmn/rid/base/0000` (127776 bytes, SHA-256
`c40340015280ae3d402b01f41848d57f477d296deea7313c27d4877180aacb75`) the four
motions have these members. Rows are physical zero based RES rows. The last
column holds [Header](../resource/mtb-container-framing.md#header-payload)
payload `+0` and `+4`.

| Motion | Row | Offset | Length | Header values |
|---|---:|---:|---:|---|
| `cbnm_ch_off` | 2 | 9040 | 16973 | 30.0, 30.0 |
| `cbnm_ch_on` | 4 | 26808 | 11533 | 30.0, 30.0 |
| `cbnm_gb_off` | 24 | 89156 | 15565 | 30.0, 30.0 |
| `cbnm_gb_on` | 25 | 104724 | 11533 | 30.0, 30.0 |

INFERRED: each motion is 30 frames long, nominally 1 second at 30 frames a
second. The whole transition is longer by the waits for earlier motions and
for the banks. The carrier banks `client/chara/mon/m048/act/cmn/rdd/base/0000`
(55920 bytes) and `client/chara/mon/m702/act/cmn/rdd/base/0000` (51712 bytes)
hold no MTB row for an on or off motion.

## Reveal

STATIC. The order at the end of a mount is:

1. The completion callback `0x008ABF70` maps finished state `0x18` to
   `0x008ABFB5` (tables `0x008AC0A4` and `0x008AC08C`). It lowers the pending
   count, calls `0x00661BD0` with duration 0 on the rider (`0x008ABFC6`),
   starts state 1 and runs the delegate at `P+0x04` (`0x008ABFF2..0x008AC002`).
   `0x00661BD0` sends target zero with mask 8 to color lane 4 of `C+0x1560`.
   Mask 8 is alpha, and duration 0
   [assigns at once](model-state-color-transitions.md#shared-color-fade-storage).
   That alpha is `F+0xFC`, a factor of the fade alpha (`0x00843447..0x0084347B`).
2. Subphase 6 sees bit `0x2000`. It calls `0x00661C20` with 0
   (`0x007BE34B`), which sets the same lane back to one, and `0x0065D1E0`
   (`0x007BE352`), which stores 0 at `C+0x1538`.
3. It calls carrier slot `+0xA8` with 1 (`0x007BE36E`) and commits.

`C+0x1538` is `F+0x08`, the [spawn ramp](actor-visibility.md#spawn-fade).
`0x00843390` adds the tick argument over 30 to it up to 1 and multiplies it
into the alpha (`0x008433DF..0x00843417`, `0x0084347F`). The rider therefore
fades in again after each mount motion, subject to the conditions on that
page.

Two separate things can hide the carrier before this point:

- Subphase 2 calls carrier slot `+0xA8` with 0 (`0x007BE127..0x007BE12F`). The
  slot clears [gate bit `0x04`](actor-visibility.md#gate-evaluation), and the
  gate evaluation then sets hide bit `0x04` (`0x00852700..0x0085276E`).
- While the link holds, the gate copies the rider's visibility to hide bit
  `0x20` and uses the rider's alpha in place of the carrier's
  (`0x008527C5..0x008527FF`).

INFERRED: rider and mount appear together over about 30 ticks. The first item
keeps the mount out of sight while the rider is still drawn in the mount
motion.

The initial path `0x007BC110`, for an actor whose first state is 15, does not
call slot `+0xA8` after it creates the carrier (`0x007BC44E..0x007BC453`). Only
the copy from the rider then ties the visibility of the two.

Before subphase 6, the carrier must also pass the readiness test at
`0x007BE15F..0x007BE18D`. Its posture predicate `0x007A71E0` must be false and
its slot `+0x2BC` nonzero. That slot is `0x00669560`, which returns bit 11 of
`M+0x2B70`.

## Bit 3 of `+0x2AF0`

STATIC. The creator calls slot `+0x1B8` with 0 on the new carrier
(`0x00666A2C..0x00666A36`), which is also the constructor value. The dismount
departure calls it with 1 (`0x007BE6A2..0x007BE6AC`). The slot's bit has these
readers:

| Reader | Effect when set |
|---|---|
| `0x00857030` and `0x00857070` | With bit 4 also set, bit 2 becomes 1. That gives the actor [collision group](../resource/attribute-resource-and-scene-binding.md#character-group-index-and-collision-matrix) 7 and turns on the [proxy flags](local-actor-collision-and-fall.md), gravity among them |
| Slot 166, `0x0066102D..0x0066103F` | An actor whose ID has any of the top three bits set may take its [height from the ground](ground-placement-acceptance.md#other-actors-slot-166) |
| `0x0065BA90`, called at `0x007B079C` and `0x007B5541` | The distance to the move target ignores Y |
| `0x0065BA90`, called at `0x007AA6A2` | The Y component of a stored direction becomes 0 |
| `0x0065BA90`, called at `0x007A47BC` and `0x007A782B` | Both sites first require the top three ID bits clear |

The carrier gets a [pool ID](client-actor-pools-and-release.md#who-draws-scene-actor-ids)
of the client class, so the last row does not apply to it. INFERRED: a linked
carrier needs no ground test because it copies the rider, and the bit lets the
released one run off over terrain. No reader found changes drawing.

## Release

STATIC. Subphase 1 of the dismount handler calls `0x007AC400`. For committed
state 15 it builds a delegate over `0x007A3D70`, which sets `S+0x5B4` bit
`0x1000`, and calls `0x008BF980` on `P` (`0x007AC4CA..0x007AC4D5`). That
routine keeps the delegate at `P+0x18` and requests state `0x19` with blend
count 10 (`0x008BF996..0x008BF9AC`). The carrier is still linked, so a
successful rider request also goes to the carrier
(`0x008B5B1E..0x008B5B4C`).

When state `0x19` completes, `0x008AC00A` lowers the pending count and runs the
delegate (`0x008AC01E..0x008AC02A`). Subphase 7 then calls `0x00666040`
(`0x007BE897..0x007BE8A5`). This routine:

1. calls carrier slot `+0xC4` and clears `M+0x2B98` and `C+0x2B94`
   (`0x0066604E..0x00666066`)
2. passes the carrier to slot `+0x08` of `C+0x118` (`0x00666072..0x0066607E`),
   which is `0x007C9220`
3. so frees the carrier's pool ID and calls carrier slot `+0x260`
   (`0x007C925B..0x007C926A`), `0x00666500`

`0x00666500` deactivates the model through `0x00664460` (`0x0066653D`) and ends
in the base teardown `0x007CEF20`, which hands the actor to
[the delete queue](client-actor-pools-and-release.md#release). INFERRED: the
model stops drawing with this call and the memory goes at a later queue flush.

The departure starts earlier, in subphase 2. The sum it tests,
`C+0x464 + C+0x44C` (`0x007BE522..0x007BE52E`), is the motion count above.
INFERRED: "at most 1" means that the blend into the dismount motion has ended.
The [visit counter](mounted-movement-and-camera.md#dismount-handler) can start
the departure without that test. The release does not read the carrier alpha
fade of duration 20 (`0x007BE6AE..0x007BE6B2`). INFERRED: with the installed 30 frame dismount motion the fade
normally ends first.

Three other routes release a carrier:

| Site | Condition |
|---|---|
| `0x007C2BBE`, in the posture update `0x007C2B90` | Neither selected nor committed state is 15 or 91 and the reciprocal link holds (`0x007C2B93..0x007C2BBA`) |
| `0x006661A3..0x006661D5`, in the CharaActor destructor | The rider is destroyed while `C+0x2B94` is nonzero |
| `0x00666832..0x0066686A`, in the creator | A new carrier replaces an old one |

The first runs before the dispatch call at `0x007C2BCD`. It drops the mount
with no departure and no fade.
A rel32 scan found no caller of the twin routine `0x00665FF0`.

## Posture tables

STATIC. The tables belong to `0x007C0E10`. Phase 0 indexes the first with
committed state plus 1, so entry 0 is `0xFF`. It admits a change only when
the [guard](locomotion-selection.md#guarded-posture-selection-and-commit)
`0x007A7220` passes. One gate of that guard is the pending count that state
`0x18` and `0x19` raise.

### Committed state, `0x007C1D54` and `0x007C1D20`, 94 entries

| Committed | Arm | Selects |
|---|---|---|
| `0xFF` | `0x007C0ECB` | Phase 1 with the desired state, or with 0 when 11 is desired |
| 0 | `0x007C0F1D` | The second table |
| 1, 3 | `0x007C18CB` | Selected 0, phase 14, motion `cbnm_id0` |
| 2 | `0x007C120B` | Desired 1 or 3 commits in place. Any other gives selected 0, phase 5 |
| 11, 13 | `0x007C10EB` | Selected 0, phase 3 |
| 15 | `0x007C190B` | Selected 0, phase 9, the dismount |
| 30 | `0x007C127F` | [Craft](crafting-presentation.md#craft-posture-transitions) states 31 and 32. Any other gives selected 0, phase 7 |
| 31, 32 | `0x007C15AD` | Selected 30, phase 12 |
| 50, 51 | `0x007C1891` | Desired 50 or 51 commits at once. Any other gives selected 0, phase 7 |
| 70 | `0x007C10BC` | Selected 0, commits at once |
| 81 | `0x007C1115` | Desired 1 or 3 commits in place. Desired 2 commits as 2. Any other gives selected 0, phase 7 |
| 92 | `0x007C1935` | Selected 0, phase 11 |
| 4 to 10, 12, 14, 16 to 29, 33 to 49, 52 to 69, 71 to 80, 82 to 91 | `0x007C1CC7` | Nothing. The state stays |

### Desired state from committed 0, `0x007C1DD0` and `0x007C1DB4`, 92 entries

The index is desired state minus 1 (`0x007C0F26`).

| Desired | Arm | Selects |
|---|---|---|
| 1, 3 | `0x007C0F69` | Selected and committed at once |
| 2 | `0x007C1034` | Phase 4 |
| 11, 13 | `0x007C0F40` | Phase 2 |
| 15 | `0x007C0FE2` | Phase 8, the mount |
| 70 | `0x007C0F9D` | Selected 70, then the third table |
| 92 | `0x007C100B` | Phase 10 |
| Every other value from 4 to 91 | `0x007C105D` | Phase 6. Desired 31 and 32 select 30 first |

### Post table, `0x007C1E70` and `0x007C1E2C`, 93 entries

This table selects no state. Each arm calls `0x0065AA70` with one ID and then
commits through `0x007BA850`.

| State | ID | State | ID |
|---|---|---|---|
| 0 | `0xCF` | 30 | `0xDB` |
| 1 | `0xCB` | 31 | `0xDD` |
| 2 | `0xE7` | 32 | `0xDF` |
| 3 | `0xCD` | 50, 51 | `0xE1` |
| 11 | `0xD1` | 70 | `0xE3` |
| 13 | `0xD5` | 81 | `0xE5` |
| 14 | `0xD7` | 91 | `0xE9` |
| 15 | `0xD9` | 92 | `0xEB` |

Every other entry goes to `0x007C1591`, which commits without a post. The only
reader is `0x007C0FAC`, and only desired 70 reaches it. So the live entry is
70 with `0xE3`. The row for 91 is an ID, not a way out of that state. The
tables at `0x007C1F14`, `0x007C1FB8`, `0x007C205C`, `0x007BE3E8` (mount) and
`0x007BE97C` (dismount) map states to the same IDs. The tables at `0x007C2100`
and `0x007BC4D8` (initial path) give each ID plus 1.

## Touch byte while mounted

STATIC. Committed state 15 or 91 makes `0x007A40A0` true. The builder of the
[touch byte](contextual-touch-attributes.md#records-1-and-2) of event `0x60`
then skips bits `0x02` and `0x04` (`0x00667D9A..0x00667DD2`). Bit `0x02` means
that record 1 has material 1, and bit `0x04` that record 2 has material 2. Bits
`0x10` and `0x20` are still computed (`0x00667DD7..0x00667E0F`).

## Resume checker

STATIC. The class `s_WaitForTransformIntoChocoboResumeChecker` has its vtable
at `0x00FD5918`. The value `0x00BD5918` in the
[checker census](../net/receiver-class-inventory.md) is the RVA. The
WorldMaster native `0x006EC5E0`, `_transformIntoChocobo`, creates it with the
target element at `+0x04` (`0x006EC92C..0x006EC95F`).

1. The native calls `0x00589D30` on the element (through `0x0075F3B8`), which
   clears bit 2 of element byte `+0x26D` and sends command 9 with the selector
   (`0x00589D35..0x00589D49`).
2. The checker's slot 1, `0x00717B00`, reads that bit through `0x00585290`.
   Clear answers with the waiting value from `0x0130CECC` and set with the
   ready value from `0x01377ECC` (`0x00717B08..0x00717B1C`).
3. The bit is set by element event `0x55` (`0x0058E407`). The
   [event's poster](../resource/minimap-marker-entries.md#actor-entries) is
   the actor routine `0x0065FDA0`, while it serves an ID stored by
   `0x0065AA70`. The setter `0x005852A0` can also write the bit, but no direct
   call or address reference to it was found.

So the checker turns ready at the first served post after the call. The checker
reads neither the posture state nor `C+0x2B94`. It holds no timeout.

## Open

- The seat height of a drawn rider. No ride pose was evaluated.
- Whether the first `0x55` after `_transformIntoChocobo` always belongs to the
  new appearance.
- The effect of bit 31 of `C+0x474`, which the mount handler sets in subphase 1
  (`0x007BE042`) and clears in subphase 5 (`0x007BE1AA`).
- What makes a live character use state 91. Committed 91 has no exit in the
  phase 0 tables.
- Position stores below the scanned call depth.
- A retail observation of the reveal and the release.

## Reproduction

Disassemble `0x006627E0`, `0x007A78E0`, `0x007A7CC0`, `0x008C0AD0`,
`0x008ABF70`, `0x008BF980`, `0x007AC240`, `0x007BE33B..0x007BE385`,
`0x008526F0`, `0x00843390`, `0x00666040`, `0x007C9220`, `0x007C2B90` and
`0x00717B00`. Read the byte tables above with their jump tables, the class
cells `0x00FC0D34 + 0x1B8`, `+ 0x260` and `+ 0x2BC`, and container cell
`0x00FE8ABC + 0x08`. For the bank rows use the
[bank directory recipe](locomotion-bank-census.md#identity-and-method). The
entry of committed 91 must decode to `0x007C1CC7`, and the arm for desired 70
must be the only one that reaches `0x007C0FAC`.
