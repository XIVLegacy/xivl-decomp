# Rapture battle and look-at clips

This page records how the retail 1.23b client reads and runs ten
`Application::Scene::Cut::Clip` classes that no other page covers, and the one
listener class that RaptureCasterSchClip embeds. D is the serialized clip
record of the [clip layout](cut-scheduler-clip-layout.md#clip-records), S is
the scheduler object, C is the context that the scheduler passes to a clip
method, and offsets are relative to D unless a row says otherwise. All values
are little-endian. Begin, update, end and phase rules are those of the
[clip timing page](cut-scheduler-clip-timing.md).

## Evidence

Addresses are VAs in retail 1.23b `ffxivgame.exe`, PE32 x86, 15,996,808 bytes,
image base `0x00400000`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
`llvm-objdump -d` (Intel syntax) on that image supplied the instructions.
Python standard-library reads of the file-backed PE sections supplied vtable
cells, strings, float constants and the rel32 call and immediate scans. Class
names and vtable addresses come from the
[RTTI catalog](../../config/ffxivgame.rtti.json). These are static
observations without target execution. No byte checks for this page are in a
manifest.

OBSERVED marks counts and names from Python standard-library parsers run over
the 46,759 files below `client/chara` and `client/cut` of an install whose
`game.ver` reads `2012.09.19.0001`. Only the two Nq classes and
RaptureNqIdleSetClip were counted.

STATIC means the cited instructions or data show it. INFERRED means a role
fits the static facts but no instruction names it. UNPROVED means the path was
not followed far enough to state it.

## Verdict

| Claim | Tier |
| --- | --- |
| RaptureNqActionStartClip and RaptureNqActionEndClip read no class field. Each hands the bound actor and the dword at C+8 to a routine on the component at actor `+0x3AC` that requests an `_st` or `_ed` name under the type words `mcb` and `mtb` | STATIC |
| For a scheduler of an `MccObject`, the dword at C+8 is that object | STATIC |
| The `_st` motion blends in over 5 units of 1/30 s, holds for 15 and is released. The `_ed` motion plays at weight 1 to its end and fades over 20. Both sit one layer below the motion that holds the clip | STATIC |
| After a start clip the main motion stays at weight 0 for 5 units and blends in over the next 10 | STATIC |
| RaptureTargetSchClip makes one call of virtual `+0x08` of the effect controller at target actor `+0x12F0` per entry of the vfx parameter target list, with `s32(D+0x20)` updates between entries | STATIC for the calls, INFERRED for the child scheduler start |
| RaptureLookAtClip turns the bound actor toward a named object on every update until the end tick `u32(D+0x54)` | STATIC for the calls, INFERRED for the facing role |
| RaptureAttentionLookAtClip writes a group 1 look-at slot on every other actor of the registry, carrying the bound actor's dword `+0xDC`, when a distance priority beats the word read at the group 0 slot | STATIC |
| RaptureCallSchedulerClip shares every method cell but the destructor with LayRaptureCallSchedulerClip, and RaptureWaitEndClip with LayRaptureWaitEndClip | STATIC |
| RaptureWaitEndClip sets phase 1 at begin and sets phase 0 only when slot 20 of the manipulator found by `u32(D+0x14)` returns 3 or 4 | STATIC |
| That slot 20 value is the state of the child scheduler, on tables `0x0109F484` and `0x010942E4` | INFERRED |
| RaptureLoadPackClip and RaptureModelScaleClip change no actor, pack or scale state | STATIC |
| RaptureActionMainStatusDummyClip stores one of the bytes 0, 30, 1, 13, 11, 30 at CharaActor `+0x1350` through `0x0065BBC0`, for an index 0 to 5 | STATIC |
| RaptureCasterSchClipListener slot 9 erases its argument from the set at `+0x44` of its RaptureCasterSchClip. The one direct caller of the notifier that reaches slot 9 is the Scheduler destructor | STATIC |
| Which shipped schedulers hold the other eight classes, and their record values | UNPROVED |

## Coverage check

The [census](cut-scheduler-clip-class-census.md) lists one of these classes,
RaptureNqActionEndClip at rank 100 with two 20 byte records, and links no
layout for it. None of the ten is on a payloads page. Two neighbours are
already documented and are not restated here:

- Slot 1 of RaptureCallSchedulerClip, `0x00836730`, is the method that the
  [wrapper receiver selection](limsa-fireworks-scheduler-bindings.md#clip-lookup-and-scheduler-interface)
  section reads for LayRaptureCallSchedulerClip. This page adds the fields that
  section does not name.
- RaptureCasterSchClip itself is on the
  [effect caster page](../actor/effect-caster-and-damage-side.md#caster-clip-enter-routines).
  This page adds only its embedded listener.

## Classes

The catalog gives each class two tables. The table at the address in the
second column has one slot and sits at clip `+0x08`. The primary table, 12
bytes later, holds the clip methods. "Base" means the cell equals the one in
RaptureAutoWaveStartClip (primary `0x0101CCBC`), whose slots 2 to 41 are the
base methods of the
[utility clips page](cut-actor-utility-clips.md#classes). Slot 1 is begin,
slot 2 update, slot 8 the end tick and slot 29 the record end.

| Class | `+0x08` table | Primary | Slot 1 | Slot 2 | Slot 8 | Slot 29 |
| --- | --- | --- | --- | --- | --- | --- |
| RaptureNqActionStartClip | `0x01025328` | `0x01025334` | `0x008271E0` | `0x008272C0` | base | base |
| RaptureNqActionEndClip | `0x01025D80` | `0x01025D8C` | `0x008275C0` | base | base | base |
| RaptureTargetSchClip | `0x00FF9190` | `0x00FF919C` | `0x00812DB0` | `0x00812E90` | base | `0x00813000`, D+0x28 |
| RaptureLookAtClip | `0x01018290` | `0x0101829C` | `0x00823010` | `0x00823180` | `0x00823640`, `u32(D+0x54)` | `0x00823710`, D+0x58 |
| RaptureAttentionLookAtClip | `0x01016AF0` | `0x01016AFC` | `0x00822590` | `0x008224C0`, a jump to the base update | base | base |
| RaptureCallSchedulerClip | `0x0103B318` | `0x0103B324` | `0x00836730` | `0x008365A0`, a jump to the base update | `0x00836850`, `u32(D+0x28)` | `0x0082FAA0`, D+0x2C |
| RaptureWaitEndClip | `0x0103B488` | `0x0103B494` | `0x00836DC0` | `0x00836600` | `0x00836AB0`, `u32(D+0x1C)` | `0x00835AE0`, D+0x20 |
| RaptureLoadPackClip | `0x00FF86D0` | `0x00FF86DC` | `0x00812760` | `0x00812680` | `0x00812690`, returns 0 | `0x00A172A0`, D+0x30 |
| RaptureModelScaleClip | `0x01007468` | `0x01007474` | `0x00819BA0` | base | base | base |
| RaptureActionMainStatusDummyClip | `0x0102D538` | `0x0102D544` | `0x00829990` | base | base | base |

RaptureLookAtClip has two more cells than the others: slot 42 `0x00823120`
and slot 43 `0x00823000`. Slots 3 and 4 of RaptureCallSchedulerClip
(`0x008365C0`, `0x008365B0`) and of RaptureWaitEndClip (`0x00836640`,
`0x00836650`) are jumps to the base methods `0x00A21000` and `0x00A21010`.
No class on this page overrides slot 30, so each begins only under the
[first begin test](cut-scheduler-clip-timing.md#begin).

The base slot 29 `0x00823CE0` returns D+0x14. That is the record end only for
a record with no class fields.

## Registration

Each factory is inserted through `0x0063F710` with a key literal equal to the
class name. Each factory calls the constructor that stores the primary table
of its class. A scan of the disassembly found these immediate operands equal
to the factory entries. The address given is that of the immediate, 4 bytes
into the storing instruction.

| Class | Factory | Factory immediate, key literal |
| --- | --- | --- |
| RaptureNqActionStartClip | `0x0063B400` | `0x00636781`, `0x00FBCF84`. Also `0x006370CB`, `0x00FBD374` |
| RaptureNqActionEndClip | `0x0063B490` | `0x006367AF`, `0x00FBCFA0`. Also `0x006370F2`, `0x00FBD390` |
| RaptureTargetSchClip | `0x006388B0` | `0x006359AB`, `0x00FBC7D0` |
| RaptureLookAtClip | `0x0063A8C0` | `0x006363E9`, `0x00FBCD70` |
| RaptureAttentionLookAtClip | `0x0063A710` | `0x0063635B`, `0x00FBCD20` |
| RaptureLoadPackClip | `0x00638820` | `0x0063597D`, `0x00FBC7BC` |
| RaptureModelScaleClip | `0x00639750` | `0x00635E57`, `0x00FBCA48` |
| RaptureActionMainStatusDummyClip | `0x0063BBE0` | `0x006369FC`, `0x00FBD100`. Also `0x006373B0`, `0x00FBD588` |

The first site of each row lies in the Rapture group of the
[registration section](cut-scheduler-clip-payloads.md#registration), where
each insert takes its receiver from `0x00A02360` and then `0x00A01540`. The
second sites of the two Nq classes and of the Dummy class lie in runs of
inserts whose receiver comes from `0x00A65600` (calls at `0x006370AD`,
`0x006370D4` and `0x00637392`), the singleton of the
[global MotionClip registration](combat-motion-name-provider.md).

The constructors of RaptureCallSchedulerClip (`0x00836660`) and
RaptureWaitEndClip (`0x008369E0`) have one direct caller each, `0x00836BB4`
and `0x00836D34`, inside the constructors of the Lay classes. No direct
call builds the two Rapture classes as complete objects. The three insert
routines next to these constructors (`0x00836E60..0x00836EEC`) register the
keys `LayRaptureCallSchedulerClip`, `LayRaptureLoopOnOffClip` and
`LayRaptureWaitEndClip` (pointer cells `0x012CF81C..0x012CF824`).
RaptureLookAtClip is also a base: its constructor
`0x00823050` is called at `0x0063A927` by its own factory and at `0x00837B54`
by the constructor that stores primary table `0x0103BC7C`, which the catalog
names LayRaptureLookAtClip.

## Shared helpers

| Item | Locator | Observation |
| --- | --- | --- |
| Context | `0x00A1FF70`, `0x00A1D379` | C+0 is table `0x01097B00`, C+8 is `u32(S+0x5C)`, C+0xC is S and C+0x10 is the overshoot. The [initializer context](uldah-halloween-material.md#initializer-context) page owns this |
| Actor record | `0x00A1FFA0` | Returns record `u8(D+3)` of the collection at `S+0x70` |
| Record slot 7 | record virtual `+0x1C` | The bound test that the documented clips use |
| Record slot 23 | record virtual `+0x5C` | The bound actor |
| Owner | clip `+0x24` | Its virtual `+0x24` returns the character listener |
| Phase setter | slot 12, `0x00A210F0` | Stores the [phase word](cut-scheduler-clip-timing.md#phase-word) |

## RaptureNqActionStartClip and RaptureNqActionEndClip

Neither class reads a field past the shared header. The census record size
of 20 bytes for the End class agrees with that.

Start, STATIC:

1. Slot 1 (`0x008271E0`) runs the base begin and sets phase 2.
2. Slot 2 (`0x008272C0`) runs the base update. When record slot 7 is false it
   returns and the phase stays 2.
3. Otherwise, with a nonnull bound actor, it calls `0x0065E420(actor, X)`
   where X is the dword at C+8 (`0x00827304..0x00827309`). ECX is actor
   `+0x11B4` and the callee does not read it.
4. It sets phase 0 (`0x0082730E..0x00827317`).

The start clip therefore acts on its first update and ends on that update,
as a zero length clip.

End, STATIC: slot 1 (`0x008275C0`) runs the base begin, requires a nonnull
character listener and a true record slot 7, and calls
`0x0065E460(actor, X)`. It sets no phase.

`0x0065E420` and `0x0065E460` share three guards: a nonnull actor, a zero
result of actor virtual `+0x268` (slot 154), and `s32(actor+0x134C) > 0`.
That field is the value that
[RaptureNqMotionBlendOnOffClip](cut-scheduler-clip-payloads-ranks-7-13.md#rapturenqmotionblendonoffclip)
stores, and it is -1 while the blend is off. They then call `0x007B08E0`
(start) or `0x007B0B80` (end) on the component N at actor `+0x3AC`, the
component whose 16 byte buffer at N+4
[RaptureNqIdleSetClip](cut-scheduler-clip-payloads-ranks-14-22.md#rapturenqidlesetclip)
fills. The dword at N+0 is the owning actor: the CharaActor constructor
calls `0x007A80A0` on actor `+0x3AC` with the actor at `0x0065F283`, and that
routine stores its argument at N+0. Both routines below reach the actor
through that dword.

The buffer at N+4 is empty after that call and after the resets
`0x007A4F10` and `0x007A4F60`, and its direct writer is `0x007A4FB0`, STATIC.
Without a RaptureNqIdleSetClip both requests below stop at their N+4 test. The
two resets also zero the motion slots without releasing their instances.

`0x007B08E0(N, X)`, STATIC:

- It requires a true [full-body gate](../actor/effect-caster-and-damage-side.md#full-body-gate-0x007a3ee0)
  `0x007A3EE0` on actor `+0x590` and a nonzero byte at N+4.
- X virtual `+0xB8` fills a local name buffer.
- On the motion controller M at actor `+0x4C0` it requires that `0x007AD770`
  is false and `0x007AD7E0` is true. The first walks the list at M+8 and
  answers true for an entry without bit `0x400` of its dword `+0x6C` whose
  dword `+8` is not X. The second answers true for an entry whose dword `+8`
  is X.
- The name prefix selects a format. The argument is the address N+9, five
  bytes into the buffer.

| Prefix of the X name | Start format | End format |
| --- | --- | --- |
| `cbfm_` (`0x00FE7470`, `0x00FE74B4`) | `cbfm_%s_st` | `cbfm_%s_ed` |
| `cbfp_u_` (`0x00FE7478`, `0x00FE74BC`) | `cbfp_u_%s_st` | `cbfp_u_%s_ed` |
| `cbfp_n_` (`0x00FE7480`, `0x00FE74C4`) | `cbfp_n_%s_st` | `cbfp_n_%s_ed` |

- It requests the formatted name twice through `0x00662720` on the actor,
  with the type words `0x006D6362` (`mcb`) and `0x006D7462` (`mtb`). When
  both results are nonnull it stores X, the `mcb` result and the `mtb` result
  at N+0x74, N+0x78 and N+0x7C (`0x007B0A8B..0x007B0A91`).

`0x007B0B80(N, X)` applies the same two entry gates. When another entry
without bit `0x400` exists, or X is not in the list, it calls
`0x007AD200(M, X)` and returns. Otherwise it formats the `_ed` name, makes
the same two requests and stores the triple at N+0x80, N+0x84 and N+0x88
(`0x007B0D45..0x007B0D51`).

X is the `MccObject` whose own scheduler holds the clip, STATIC. `0x00A71080`
stores the `MccObject` at `S+0x5C` of the scheduler it is given
(`0x00A710AF`), after the scheduler constructor zeroed that field
(`0x00A1EC78`). Its one direct caller is `0x00A66F80`, the
[creator of motion objects](../actor/crafting-presentation.md#layer-motion-objects).
INFERRED: the `cbfm_` and `cbfp_` names are full-body motions, and the `_st`
and `_ed` motions are an intro and an outro for the current idle.

### Start and end motion slots

CharaActor slot 142 (`0x006679C0`) calls the motion controller update
`0x007BF7C0` on M and then the component update `0x007B15E0` on N, with the
same float dt (`0x0066806C`, `0x0066807E`). One dt unit is a
[nominal 1/30 s](../actor/chara-turn-chase.md#delta-unit). STATIC: slot 142
skips both when actor virtual `+0x268` returns nonzero, when actor `+0xE0` is
`0x7FFFFFFF` and virtual `+0x270` returns 0, and when bit `0x200` of actor
`+0x2B70` is clear (`0x00667A51..0x00667A81`, `0x00667B98`, `0x00667EE7`).

`0x007B15E0`, STATIC, takes the start triple at N+0x74 through `0x007B0AB0`,
then the end triple at N+0x80 through `0x007B0D70`, and clears each triple even
when no motion was made. Only one start and one end can therefore be pending.
A later request before the update overwrites the earlier one. It then advances
four slots of 0x18 bytes from N+0x14, a slot filled in the same call included.

| Slot offset | Content |
| --- | --- |
| `+0x00` | X, or 0 after the countdown removal of X below |
| `+0x04`, `+0x08` | the `mcb` and `mtb` results |
| `+0x0C` | the playing `_st` or `_ed` instance, 0 for a free slot |
| `+0x10` | float timer |
| `+0x14` | state in bits 0 to 9, count in bits 10 to 19 |

Both setups take the first free slot and pass the `mcb` result to
`0x0065DB60`, which returns a new
[MccObject or 0](motion-resource-request.md#immediate-submission-and-motion-object-boundary).
They then set the instance layer to the layer of X minus 1 (virtuals `+0x84`
and `+0x7C`), the loop byte to 0 (`+0x38`), the weight (`+0x88`) and run state
1 (`+0x30`). STATIC:

- Start, `0x007B0AB0`: state 1, count 5, timer 0, weight 0.0. It then calls
  `0x007AD150(M, X)`.
- End, `0x007B0D70`: state 3, timer 0, weight 1.0. It calls
  `0x007AD200(M, X)` before it configures the instance.

With no free slot or a zero instance, neither setup touches the blend of X.

Each update adds dt to the timer of an occupied slot and then acts on the
state, STATIC (jump table `0x007B1940`):

| State | Count | Weight of the instance | Leaves when |
| ---: | ---: | --- | --- |
| 1 | 5 | timer / 5 | timer reaches 5: weight 1.0, timer 0, state 2 with count 15 |
| 2 | 15 | not written | timer reaches 15: release, with no fade out |
| 3 | not read | not written | the instance frame reaches its length frame: state 4 with count 20, timer = the overshoot in whole frames |
| 4 | 20 | 1 - timer / 20 | timer reaches 20: release |
| 5 | 5 | 1 - timer / 5 | timer reaches 5: release |

Frames are `trunc(ticks * 30.0 / 300000.0)` of the time and length virtuals
`+0x10` and `+0x14`. Release goes through `0x0065DBA0` and zeroes the slot. The
layer weight setter `0x00E011B0` clamps to 0 through 1.

After the state step, while slot `+0x00` is nonzero, the instance layer is
moved back to the layer of X minus 1 through virtual `+0x80` when it differs
(`0x007B18EB..0x007B1920`). When the removal countdown of an item of M runs
out, `0x007AE100` calls `0x007A80F0(N, X)` (`0x007AE22D`, its one direct
call). That zeroes the link in each slot and drops a pending triple of X. The
slot itself keeps running. INFERRED: the
instance is applied directly below X, because lower
[layer keys are applied first](mtb-layer-playback.md#start-stop-and-layer-order).

The cleared loop byte makes the layer time
[clamp at the end frame](mtb-layer-playback.md#loop-and-clamp), STATIC. An
`_st` or `_ed` shorter than its slot life therefore holds its last frame
until release.

State 5 has one setter, `0x007A4FD0(N)`, STATIC. For each occupied slot in any
state it reads w, the weight times the budget multiplier of unit 0 (virtual
`+0xA0`), and sets state 5, count 5 and timer (1 - w) * 5. Its two direct
callers are the movement update `0x007AFD90` (`0x007B0182`) and the turn start
`0x007B0530` (`0x007B0680`), each right after
[`0x007ADD80`](../actor/chara-scheduler-release.md#movement-and-the-motion-list).
Unlike that routine it does not test the cut begun byte. `0x007ADD80` fades
only `cbem` items, so this pair of calls fades the `_st` and `_ed` instances
of a `cbfm_` or `cbfp_` X but not X itself.

### Blend of the main motion

A list entry of M holds its layer item at entry `+8`, so entry `+0x58`,
`+0x66`, `+0x67`, `+0x68` and `+0x6C` are item `+0x50`, `+0x5E`, `+0x5F`,
`+0x60` and `+0x64` of the
[named motion blend path](motion-resource-request.md#named-motion-blend-path).
That section owns the handlers of the blend states.

`0x007AD150(M, X)`, STATIC, sets flag `0x4000`, elapsed 0, blend-in count 15
and blend state 3 in each entry of X, and weight 0.0 on its first motion
object. State 3 does not read the stored 15. It holds weight 0 while elapsed is
below 5 and then blends in over 10 units. Flag `0x4000` refuses the automatic
blend out, so X does not fade by itself near its end after a start clip.

`0x007AD200(M, X)`, STATIC, acts on the first entry of X, whatever its blend
state. It sets elapsed 0, blend state 2 and a blend-out count equal to the
length frame minus the current frame minus 1, kept as a signed byte. It returns
that count, or 1 without an entry. State 3 of the slot stores the result and
does not read it. When the `_ed` resources do not resolve, `0x007B0B80` returns
without this call (`0x007B0D3F`).

INFERRED, for dt 1, the linear curve and update 0 as the one that takes the
start triple: the `_st` weight is 0.2, 0.4, 0.6, 0.8 and 1.0 on updates 0 to 4
and stays 1.0 until its release on update 19. The weight of X is 0 through
update 5 and rises by 0.1 per update to 1.0 on update 15.

### Installed start and end clips

The [MCB clip census](acb-mcb-container-layouts.md#clip-classes) owns the
record counts. OBSERVED below `client/chara` and `client/cut`, over 50,724
MCBs that all parse:

| Measurement | MCBs |
| --- | ---: |
| Start and end clip | 3,523 |
| Start clip only | 320 |
| End clip only | 1,928 |
| End clip 20, 22, 25 or 30 frames before the block end | 4,933, 450, 41, 27 |

- Every start clip is at frame 0. No MCB holds two clips of one class.
- In 18 MCBs, named `cbem_bed_out_1` and `cbem_bed_in_2`, the block is 10 frames
  long and the end clip is at frame -10.
- 1,709 of these MCBs have a `cbem_` name and 9 a `cber_` name. The rest are
  `cbfm_` or `cbfp_`.
- The `_st` and `_ed` names that an installed idle name can form are
  `cbfm_id0` to `cbfm_id3` and `cbfp_u_id0` to `cbfp_u_id3`, 16 names. No
  `cbfp_n_` name ends in `_st` or `_ed`.
- The block length of both `id0_st` motions is 15 frames and that of both
  `id0_ed` motions is 40. The `id1` to `id3` lengths vary by file, 12 to 20
  for `_st` and 41 to 55 for `_ed`.
- RaptureNqIdleSetClip has 4,442 records below `client/cut` and 89 below
  `client/chara`. Its names outside the `id0` to `id3` suffixes are
  `cbfm_chair_idle`, `cbfm_rx_chair01`, `cbfm_rx_chair02`, `cbfm_ad_id0`,
  `cbfm_gb_id0`, `cbfm_id00`, `cbfm_sleep01` and `cbnm_01f_lp0`. None of them
  forms an installed `_st` or `_ed` name.
- The only `SEDBSCB` records of either class are two end clips at frame 2 in
  `client/cut/man1l610/man1l610`.

INFERRED: if the block end equals the motion length, the end clip gives X a
blend-out count of about 19, 21, 24 or 29. The 18 clips at frame -10 are
outside this estimate.

## RaptureTargetSchClip

This is the target side sibling of
[RaptureCasterSchClip](../actor/effect-caster-and-damage-side.md#caster-clip-child-start).

| Offset | Width | Field | Read at |
| --- | --- | --- | --- |
| `+0x10` | 16 bytes | child scheduler name, copied with a 16 byte bound | `0x00812BE3`, `0x0081297A` |
| `+0x20` | s32 | updates between two targets | `0x00812EDA` |
| `+0x24` | u8 | parameter copy mode | `0x00812CB7` |

The constructor `0x00812AC0` zeroes the target cursor at clip `+0x58` and the
update counter at clip `+0x5C`.

The vfx parameter P is the dword that virtual `+0x6C` of the object at
`S+0xF0` points to (`0x00812DD7..0x00812DEE`).

Slot 1 (`0x00812DB0`), STATIC:

1. Base begin.
2. A null P formats `[ERROR] RaptureTargetSchClip: None Set VfxParameter :
   vfxParameter = NULL` (`0x00FF88D0`) and sets the abort bit through slot 18.
3. A P whose dword `+4` is not `0x00766678` gets slot 10 with 3, which stores
   state 3 (`0x00A210D0`).
4. Otherwise it zeroes byte P+0xE (`0x0080A7E0`), sets phase 2 and runs the
   worker `0x00812B50` once.

Slot 2 (`0x00812E90`) runs the base update. When clip `+0x5C` is not below
`s32(D+0x20)` it runs the worker and zeroes the counter. It then adds 1 to
the counter. With F = `s32(D+0x20)`, the worker therefore runs at begin, on
update F + 1 and then on every Fth update. With F of 0 or less it runs on
every update. With F of 1 it runs on every update but the first.

The worker `0x00812B50`, STATIC. N is the entry count of the target list of P
(`0x0080B0F0`, 16 byte entries from P+0x2C).

1. It returns at once unless P is a vfx parameter, `s8(P+0xE) < N` and clip
   `+0x58 < N`. This exit sets no phase.
2. `0x00812890` finds the child resource. It returns 0 unless virtual
   `+0x10` of the actor record equals the value that `0x00A1BB80` returns on
   S for the literal `ProxyActor` (`0x00FF8920`). The object at record
   `+0x60` yields a query block through its virtual `+0x14`. When the dword
   at block `+0` is 2, the routine puts dword `+8` of list entry clip `+0x58`
   at block `+8` for the duration of one resolve and then restores the old
   value. The resolve is virtual `+0x00` of the object whose pointer is at
   `+0x10` of `[[S+0x74]+4]`, and its result is the target actor. The routine
   asks the actor's virtual `+0x10` for the name at D+0x10 with type word
   `0x00736362` (`scb`). On a hit it also returns that entry's dword `+8` as
   the id. On a miss or without an actor it asks `0x007CB890` on the object R
   that virtual `+0x08` of `[[[S+0x74]+4]+4]` returns, and the returned id
   stays -1. INFERRED: R is the resource manager of the scheduler.
3. Without a resource it appends 0 to the dword list at P+0x38
   (`0x00813050`) and goes to step 7.
4. It resolves the target actor again the same way and copies P
   (`0x007C7F80`). With a nonzero `u8(D+0x24)` it copies list entry clip
   `+0x58` into bytes `+0x18..+0x27` of the copy (`0x0080B110`) and zeroes
   byte `+0xF` of the copy. Otherwise it stores the low byte of the cursor at
   byte `+0xF`.
5. With a nonnull actor and a nonnull `actor+0x12F0` it calls virtual `+0x08`
   of that effect controller with the id of step 2, the value that R
   virtual `+0x6C` returns for the resource, the resource and the copy
   (`0x00812CF0..0x00812D01`).
6. It appends 1 to the list at P+0x38 for a nonzero result and 0 otherwise.
7. It adds 1 to byte P+0xE (`0x0080A7F0`) and to clip `+0x58`. When either
   has reached N it sets phase 0.

So the clip makes one effect controller call per target, in list order,
spaced by the D+0x20 field, and sets phase 0 once the last target was
handled. It keeps no set of children and does not wait for them. INFERRED:
each call starts one child scheduler, as the
[caster child start](../actor/effect-caster-and-damage-side.md#caster-clip-child-start)
records for the same controller call. With an empty target list step 1
never sets phase 0, so the clip stays in phase 2 until the scheduler ends it.

## RaptureLookAtClip

| Offset | Width | Field | Read at |
| --- | --- | --- | --- |
| `+0x14` | up to `+0x54` | target name, passed by address | `0x0082314E..0x00823151` |
| `+0x54` | u32 | end tick | `0x00823640` |

The constructor `0x00823050` copies the global `0x013657B4` to clip `+0x38`
and zeroes clip `+0x3C`. That global is the one the
[Lay clip constructors](limsa-fireworks-scheduler-bindings.md#wrapper-receiver-selection)
capture. Its type was not established here.

Slot 1 (`0x00823010`) runs the base begin, then slot 43, which is empty
(`RET 4`), then slot 42. Slot 42 (`0x00823120`) zeroes clip `+0x3C`. When the
cut object chain (`0x00A20030`, `0x0060B360`) is nonnull it calls virtual
`+0xEC` of the object at clip `+0x38` with 5 and the address D+0x14, and on a
null result again with 14. The result is the target T at clip `+0x3C`.

Slot 2 (`0x00823180`) runs the base update. With a nonnull T and a nonnull
character listener, STATIC:

1. Listener slot 12 (virtual `+0x30`) receives the clip and the actor
   record `u8(D+3)` and fills three floats P. T virtual `+0x58` returns three
   floats Q. INFERRED: both are positions.
2. The direction is Q - P, normalized by `0x0042EAD0`. When P equals Q in
   all three components it is the constant (0, 0, -1).
3. When the direction equals the constant (0, 1, 0) in all three components
   the method returns without a write.
4. Otherwise it takes the cross product of (0, 1, 0) and the direction with
   `0x0042E930`, normalizes it, takes the cross product of the direction and
   that vector, normalizes it, packs the three vectors as a matrix
   and converts it with `0x00823740`, the
   [matrix to angle conversion](vfx-generate-emitters.md).
5. Listener slot 15 (virtual `+0x3C`) receives the clip, the record and the
   angles (`0x00823601..0x00823616`). That is the rotation setter that
   [RaptureMovePosClip](cut-actor-utility-clips.md#rapturemoveposclip) uses.

The clip runs from its start tick to `u32(D+0x54)` and repeats the write on
every update. It sets no phase and restores nothing at its end. INFERRED: the
clip keeps the whole actor facing a named layout object, unlike the
[physics look-at clip](cut-scheduler-clip-payloads.md#rapturephysicslookatclip),
which drives the look-at controller.

## RaptureAttentionLookAtClip

| Offset | Width | Field |
| --- | --- | --- |
| `+0x14` | u16 | A, subtracted from the squared distance |
| `+0x16` | u16 | B, the priority at distance A |
| `+0x18` | u16 | K, the priority lost per unit of squared distance |
| `+0x1A` | u16 | second slot word |
| `+0x1C` | u16 | exclusive upper bound of a random third slot word |
| `+0x28` | u32 | argument of `0x00A20080`, whose result fills the node name argument of the writer |
| `+0x2C` | 3 f32 | offset vector |

All are read at `0x00822631..0x00822674`.

Slot 1 (`0x00822590`), STATIC: after the base begin it requires the cut
object pointer at `+0x68` of the `0x00A20030`, `0x0060B360` chain, a nonnull
character listener, a true record slot 7 and a bound actor that casts to
CharaActor (`0x009DA6CC` with the descriptors `0x012B7C48` and `0x012B7810`).
It calls `0x00666A90`, which returns when actor virtual `+0x268` is nonzero
and otherwise calls `0x00666580`.

`0x00666580`, STATIC:

1. It reads the bound actor's position through virtual `+0x88`.
2. It walks the list at `+0x84` of the registry at actor `+0x118`. Each node
   holds an actor at `+0x10`. A null entry and the bound actor are skipped.
3. For each other actor it takes the squared distance d between the two
   positions, truncated to an integer, and computes `v = B - (d - A) * K`.
4. It draws `r = 0x00A012E0(0, u16(D+0x1C))`. That helper scales a 16 bit
   value of `0x00A011B0` into the range from its first argument up to, but
   not including, its second. It reads both arguments as signed words, so a
   field of `0x8000` or more acts as a negative bound.
5. For slot 0 and slot 1 it reads the word at controller `+0x20 + slot *
   0x40` of the other actor (`0x00853E20` on actor `+0x2620`). When v is
   greater, signed, it calls `0x00854880` with the slot, 1, v, `u16(D+0x1A)`,
   r, the dword at `+0xDC` of the bound actor, the result of `0x00A20080`
   for `u32(D+0x28)`, 0, the weight
   1.0 and the three floats.

`0x00854880` is the group 1 wrapper of the `0x200` slot writer on the
[actor controller](../actor/chara-look-at-consumers.md#actor-controller), so
slot 0 is the `k0` constraint and slot 1 the `s0` constraint. The word that
step 5 compares is at the group 0 slot position.

The clip is instant. It sets no phase, and slot 2 is the base update.
INFERRED: the bound actor draws the head and upper body of nearby actors
toward it, and the pull weakens with squared distance. The clip does not
clear the slots it wrote.

## RaptureCallSchedulerClip

Every primary cell from slot 1 on equals the cell of
LayRaptureCallSchedulerClip (primary `0x0103B54C`). Slot 1 `0x00836730`
finds a scheduler manipulator from the numeric key `u32(D+0x14)`, as the
[clip lookup section](limsa-fireworks-scheduler-bindings.md#clip-lookup-and-scheduler-interface)
records. H below is the interface pointer that the method calls through, 4
bytes into the complete object, and H slots are cells of the table at H+0.
The remaining reads of that method are:

| Offset | Width | Field | Read at | Use |
| --- | --- | --- | --- | --- |
| `+0x14` | u32 | instance key | `0x00836743` | The lookup of the linked section |
| `+0x18` | u32 | child start time | `0x0083682A` | Added to the delta below and passed to H slot 3 |
| `+0x1C` | u32 | switch | `0x0083679A` | 1 calls H slot 13 with 1, 2 calls it with 0, any other value skips the call |
| `+0x20` | u32 | switch | `0x008367BA` | 1 calls H slot 7 with `u32(D+0x24)` |
| `+0x24` | u32 | value for H slot 7 | `0x008367C5` | |
| `+0x28` | u32 | end tick | `0x00836853` | Slot 8 |

After those calls the method reads a float through virtual `+0x64` of the
object whose pointer is at `S+0xB8` and passes it to H slot 17
(`0x008367DA..0x008367FE`). It
then takes `S+0x1CC` minus the dword at `S+0xD8`
(`0x00A1B8E0`, the low dword of the pair at `+8` of the object at `S+0xD0`),
replaces a signed value that is not above 0 with 0, adds
`u32(D+0x18)` and calls H slot 3 with that sum and -1
(`0x00836800..0x0083683B`).

On the `LaySchedulerManipulator` table `0x0109F484` the cells are
`0x00A77E20` (slot 13, copies bit 0 of its argument into bit 0 of H+0x20),
`0x00A77DC0` (slot 7, stores its argument at H+0x14), `0x00A77E70` (slot 17,
forwards the float to virtual `+0x60` of the wrapper at H+8) and `0x00A77D10`
(slot 3). The
[TimeLine callback table](timeline-weather-record-view.md) owns slots 3, 7
and 13. Wrapper table `0x010942E4` has `0x00A03720` at `+0x60`, which stores
the float at wrapper `+0x24` when wrapper virtual `+0x38` is true, and
`0x00A03740` at `+0x64`, which returns that float, or 1.0 (`0x00FB7A60`) when
virtual `+0x38` is false. That the object at `S+0xB8` uses this table was
not shown here.

The clip sets no phase, and slots 2, 3 and 4 are the base methods. It runs
from its start tick to `u32(D+0x28)` and makes no call on the child at its
end. INFERRED: it starts a keyed child timeline at a start time, hands it
the parent's playback rate, and does not stop it.

## RaptureWaitEndClip

| Offset | Width | Field | Read at |
| --- | --- | --- | --- |
| `+0x14` | u32 | instance key, as for the call clip | `0x00836DD2` |
| `+0x1C` | u32 | end tick | `0x00836AB3` |

Slot 1 (`0x00836DC0`), STATIC: after the base begin it runs the same lookup
as the call clip and stores the complete manipulator object, H - 4, or 0, at
clip `+0x40`. A null S takes an assert call. It then sets phase 1.

Slot 2 (`0x00836600`) runs the base update. With a nonzero clip `+0x40` it
calls H slot 20, through the table at `+4` of that object, and sets phase 0
when the result is 3 or 4
(`0x00836613..0x0083662D`). On table `0x0109F484` slot 20 is `0x00A77EB0`,
which forwards to virtual `+0x44` of the wrapper at H+8. On wrapper table
`0x010942E4` that cell is `0x00A03650`, which returns `u32(S+0x8C)` of the
wrapped scheduler, or 0 when wrapper virtual `+0x38` is false. `S+0x8C` is
the [scheduler state](../actor/chara-scheduler-release.md).

Phase 1 [holds the scheduler time](cut-scheduler-clip-timing.md#phase-word),
and the held pass ends a clip without a duration test. So the parent stops
at this clip's start tick until the child scheduler reports state 3 or 4,
and the end tick field plays no part on that route. With a zero clip `+0x40`
no path in slot 2 leaves phase 1.

## RaptureLoadPackClip

Slot 1 (`0x00812760`) is `RET 4`. It does not run the base begin
`0x00A20F30`, so none of that routine's stores happen, the state 1 at clip
`+0x1C` among them. Slot 2 (`0x00812680`) forwards to slot
10 with 3, which stores state 3, and does not run the base update. Slot 8
returns 0. Slot 29 returns D+0x30, so a record carries 0x20 bytes of class
fields that no method of the class reads. The constructor `0x008126A0` and
the destructor only store tables and chain to their bases. STATIC: the class
loads nothing.
INFERRED: it is a stub kept for data compatibility, and whatever consumes its
fields, if anything does, lies outside the clip.

## RaptureModelScaleClip

Slot 1 (`0x00819BA0`) runs the base begin, calls `0x00A20030` and, for a
nonnull result, `0x0060B360`, and discards the result. It reads no field and
no actor. Every other cell is base. STATIC: the class sets no scale. The
working scale clip is
[RaptureScaleClip](cut-scheduler-clip-payloads-ranks-14-22.md).

## RaptureActionMainStatusDummyClip

| Offset | Width | Field | Read at |
| --- | --- | --- | --- |
| `+0x10` | u32 | index into a table of six dwords | `0x008299EE` |

Slot 1 (`0x00829990`), STATIC: after the base begin it requires a true
record slot 7 and a bound actor that casts to CharaActor. It builds this
table of dwords on the stack (`0x008299F8..0x00829A1C`), reads the low byte
of entry `index` and jumps to `0x0065BBC0` with the actor and that byte.

| Index | 0 | 1 | 2 | 3 | 4 | 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Value | 0 | 30 | 1 | 13 | 11 | 30 |

The index has no bound test. A value above 5 reads a byte of the stack
past the table.

`0x0065BBC0` stores the byte at actor `+0x1350`, writes 60.0 to the camera
countdown and posts record `0x53`, as the
[focus blend section](../actor/mounted-movement-and-camera.md#focus-blend)
records. The clip is instant and restores nothing. INFERRED: the values are
main state numbers, and the clip sets the state byte that presentation code
reads without a posture change of the actor, which fits the word Dummy in
the class name.

## RaptureCasterSchClipListener

The table `0x01011798` has 12 cells and the RTTI base
`SQEX::CDev::Engine::Cut::Scheduler::ISchedulerListener` (table
`0x00FB7A84`). The constructor `0x0081E940` stores the table and one pointer
at listener `+4`. Its one caller is the RaptureCasterSchClip constructor at
`0x0081DF84`, which builds the listener in place at clip `+0x3C` and passes
the clip.

| Slot | Cell | Body |
| ---: | --- | --- |
| 0, 1, 3, 4, 7, 8 | `0x00712B40` | `RET 8` |
| 2 | `0x00A72A30` | `RET 0x10` |
| 5 | `0x0086D250` | Returns its second argument, the unchanged block proposal of the [scheduler end rules](../actor/chara-scheduler-release.md#when-a-scheduler-ends) |
| 6 | `0x0080FA00` | Returns false |
| 9 | `0x0081DD40` | Forwards to `0x0081DC70` on the clip |
| 10 | `0x00776340` | `RET 4` |
| 11 | `0x0081E9A0` | Deleting destructor |

STATIC, attach. The child start `0x0081DFF0` of the caster clip, after the
effect controller returns a child object W, passes a float to W virtual
`+0x60`, appends 1 to the list at P+0x38 and calls W virtual `+0xEC` with the
listener address (`0x0081E1BA..0x0081E1C8`). On a true result it inserts W
into the set at clip `+0x44` (`0x00655E20`).

STATIC, notify. `0x00A04C90` copies the listener list of its receiver and
calls slot 9 of each with the receiver (`0x00A04D97..0x00A04D9F`). Its one
direct caller is the destructor `0x00A1F1C0` of the class with table
`0x01097A54`, which the catalog names
`SQEX::CDev::Engine::Cut::Scheduler::Scheduler`. It makes the call on the
object whose pointer is at its `+0xB8`, when that pointer is nonnull
(`0x00A1F1FA..0x00A1F206`).
`0x0081DC70` looks the argument up in the set at clip `+0x44`
(`0x0062F320`). A miss logs the string at `0x01010EA8`, which begins
`[WARNING]RaptureCasterSchClip::DelinkingChildScheduler`. On a hit or a
miss it then erases the returned range (`0x00654B60`).

STATIC, effect. Slot 2 of the caster clip, `0x0081E250`, sets phase 0 only
when its entry index has reached the entry count and the set size at clip
`+0x4C` is 0 (`0x0081E2EF..0x0081E301`). The clip destructor `0x0081DD50`
calls virtual `+0x34` of each remaining child and removes the listener
through virtual `+0xF0`.

So a RaptureCasterSchClip, unlike RaptureTargetSchClip, does not set phase 0
while its set at clip `+0x44` holds an entry. INFERRED: the entries are the
child scheduler objects it started, and each leaves the set when its
Scheduler is destroyed. Indirect calls of `0x00A04C90` were not searched.

## Open

- Which `SEDBSCB` or `SEDBMCB` blocks hold the classes other than the two Nq
  classes, their record sizes and their field values are UNPROVED.
- The order of the schedule controller step, which runs the clips and advances
  the instance time, against slot 142 inside one frame is UNPROVED. The
  visible frame of each weight can shift by one update.
- Whether the MCB block end equals the motion length for motions with an end
  clip is UNPROVED.
- What C+8 holds for the two end clips in the cut scheduler of `man1l610` is
  UNPROVED. The constructor leaves `S+0x5C` at 0, and no exhaustive search for
  another writer was made.
- The order of an `_st` and an `_ed` instance on the same layer value is
  UNPROVED.
- The budget multiplier when `0x007A4FD0` reads the weight is UNPROVED. With a
  value other than 1.0 the fade starts from the product, not from the weight.
- The byte flag that also leads the movement update to `0x007A4FD0`
  (`0x007B0165`) was not identified.
- Uses of slot `+0x04` and `+0x08` outside the routines read here were not
  searched.
- The fourth branch of the prefix test in `0x007B08E0` and `0x007B0B80`,
  taken when no prefix matches, reads a stack dword that the routine did not
  set on that path. Unless that dword is 1, 2 or 3 the requested name stays
  empty (`0x007B0CB0..0x007B0D19`). Its value is UNPROVED. INFERRED: the
  installed `cbem_` and `cber_` motions with these clips reach it when the
  other gates pass.
- The type of the object at global `0x013657B4`, the meaning of the kinds 5
  and 14 of its virtual `+0xEC`, and the format of the RaptureLookAtClip name
  field are unknown. `u32(D+0x10)` of that class is unread.
- The matrix row order and the angle convention of step 4 of
  RaptureLookAtClip were not worked out.
- In RaptureAttentionLookAtClip the roles of the second and third slot words
  inside the look-at controller, and why the compared word is read at the
  group 0 position while the write goes to group 1, are unknown.
  `u32(D+0x10)` and `D+0x1E..D+0x27` are unread.
- `u32(D+0x10)` of RaptureCallSchedulerClip and `D+0x10`, `D+0x18` of
  RaptureWaitEndClip are unread. The meaning of bit 0 of H+0x20 and of the
  value at H+0x14 is owned by the TimeLine page and stays open there.
- The value that R virtual `+0x6C` returns for the child resource in
  RaptureTargetSchClip step 5, the identity of R, and the body of the effect
  controller call were not read here. The
  [caster child start](../actor/effect-caster-and-damage-side.md#caster-clip-child-start)
  reads the same call for the caster clip.
- The object whose virtual `+0x6C` at `S+0xF0` yields the vfx parameter was
  not typed.
- Is the object at `S+0xB8`, which supplies the float of
  RaptureCallSchedulerClip and receives the notifier call of the Scheduler
  destructor, an object with table `0x010942E4`?
- Which of the two registries serves a lookup of the three keys that are
  inserted twice was not followed.
- Does any indirect call reach `0x00A04C90`, the notifier that calls
  listener slot 9?
- Record `0x53` and the readers of actor `+0x1350` other than the camera were
  not followed from this clip.
