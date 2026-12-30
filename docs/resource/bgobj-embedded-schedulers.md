# BG-object embedded schedulers

Standalone `cmn` and `lib` action banks are not the complete BG-object
presentation corpus. A recursive decode of all 236 FFXIV 1.23b
BG-object model binaries found 2,972 resources across 93 families and 224
appearance variants.

The model payloads contain 122 scheduler instances in 47 families and 104
embedded VEFF instances in 40 families. Twenty-nine scheduler-bearing families
and 23 VEFF-bearing families have no standalone action bank. Their
presentations must therefore be inventoried from the model slot itself rather
than classified as missing from the client.

Portable seasonal model identities and their unresolved placement boundary are
recorded in [Seasonal BG-object assets](seasonal-bgobj-assets.md).

Twenty-two legacy PWIB envelopes declare exactly 12 bytes beyond their
physical files. Padding those envelopes in parser memory yields structurally
complete resources. No file is modified. Other size mismatches are
not accepted by this rule.

## Model slots and appearance fields

The complete BG-object model atlas contains 93 `b###` families, 224
`e###` asset directories, and 236 model binaries. The extra model slots come
from variants that carry more than one of `top_mdl`, `met_mdl`, and `sho_mdl`.
Those slots join to the official appearance table through `body`, `head`, and
`feet`, respectively, using the exact serialized variant value: e001 is 1024,
e002 is 2048, and later variants continue in 1024 increments.

The client DAT export and the actor-appearance SQL contain the same 586 BG
appearance rows with no differing IDs. They reduce to 227 distinct equipment
and model signatures. Of the 236 model slots, 226 have at least one
official appearance binding and ten do not:

| Model slot | Required appearance value |
| --- | ---: |
| `b900/e001/top_mdl` | `body=1024` |
| `b930/e002/top_mdl` | `body=2048` |
| `b931/e002/top_mdl` | `body=2048` |
| `b932/e002/top_mdl` | `body=2048` |
| `b933/e001/sho_mdl` | `feet=1024` |
| `b934/e001/sho_mdl` | `feet=1024` |
| `b935/e001/sho_mdl` | `feet=1024` |
| `b964/e002/top_mdl` | `body=2048` |
| `b998/e005/top_mdl` | `body=5120` |
| `b998/e007/top_mdl` | `body=7168` |

Family b900 exists in the model tree without an official appearance
base. Conversely, official appearance base b956 has no corresponding client model
family. Synthetic appearance rows can exercise an unbound model slot, but
they are test inputs and must not be described as official or retail mappings.

## Scheduler graph

The 122 instances reduce to 115 unique scheduler hashes. Parsing every
authored block produces 143 blocks and 569 clips:

| Clip class | Count |
| --- | ---: |
| `BindActorClip` | 122 |
| `RaptureChantSyncClip` | 113 |
| `ActionClip` | 89 |
| `RaptureCharaNodeGroupMaskClip` | 72 |
| `RaptureSoundClip` | 62 |
| `KillClip` | 26 |
| `MotionClip` | 25 |
| `ClipSyncClip` | 21 |
| `RaptureEffectEndClip` | 16 |
| `RaptureGetParamClip` | 12 |
| `IfClip` | 4 |
| `RaptureCasterManagedSchClip` | 4 |
| `RaptureCharaColorFadeClip` | 3 |

All 89 ActionClips resolve uniquely through ACB, VINS, and a leaf resource.
Those leaves produce 101 VEFF edges: 77 actions have one effect and 12 have
two. All 86 unique embedded VEFF hashes are reached, although three duplicate
VEFF instances are not selected by an action edge. Twenty-five MotionClips
resolve both BCM and same-ID BTM companions. All 16 effect-end clips select
one ActionClip, and the four managed-scheduler clips select exact sibling SCBs.

The scheduler entry ABI is `<HBBI>`. The high byte identifies the CACT actor.
It is not a track-flags byte. Treating only the first authored block as active
would omit 21 blocks and 87 clips.

## Aetherial-gate fixture

Model slot `b925/e001/top_mdl/0001` contains scheduler `initf_idle`, SHA-256
`b5a9ed639bd342290dc4a9ffd87090d9c4f6bc972208c8f815378bd9bc36a13b`.
Its `ProxyActor_0021` graph binds action `etl0_1`, chant and sound
synchronization, and VEFF `2zWElCetl0_1`. The 30,540-byte VEFF has SHA-256
`758160331f93f18bb80879792098c1d33deeb71a5ac48c1d1f51963328864e08`.

The sound clip and the ActionClip are at tick 0 and the RaptureChantSyncClip is
at tick 10000. This model-owned presentation explains why the aetherial gate
does not need a separate action-bank file. The
[first main state](#start-from-the-first-main-state) requests its root.

## Root and child topology

Of the 122 scheduler instances, 118 are model-slot roots: 100
`initf_idle` resources in top or met slots and 18 `2nitf_idle` resources in
shoe slots. The other four are b992/e001 child schedulers named `ex128`,
`ex64`, `ex32`, and `ex16`. Compiled managed-scheduler clips select those
children by sibling resource ID. They have no start of their own.

MEASURED. Six variants hold both a top root and a shoe root: b913, b914, b930,
b931, b962 and b964, all e001. No variant holds the same root name in two slots.
No installed BG-object directory has a `bid` or `fid` bank, so no body idle bank
competes for these names.

`CharaActionQue` vtable slot 7 points to the resolver at `0x00844660` in the
pinned executable. It accepts direct SCB names and expands these aliases:

| Input | Selected scheduler |
| --- | --- |
| `@0` | `initf_idle` |
| `@1`, non-`emp` marker | `initb_idle` |
| `@1`, `emp` marker | `initf_idle` |
| `@2` | `initp_idle` |

Ids 200 to 236 select the 37 names at `0x012C45C0`: 206 is `@1`, 208 is
`initf_idle`, 226 is `@2` and 228 is `@0`. Ids 1200 to 1236 select the same
names with the first character replaced by `2`
([controller state writer](../actor/weapon-slot-attach-and-sheathe.md#controller-state-writer)),
so 1208 is `2nitf_idle`, and 1206, 1226 and 1228 are not aliases. The name is
built at run time by the store at `0x00798845`, which is why the executable
contains no `2nitf_idle` literal.

The queue constructor has one direct owner, the generic request function at
`0x00845e80`. Eleven sites call its generic wrapper `0x00846080` and one site,
reached from opcode `0x0144` cases 5 and 6, calls the direct-name wrapper. All
twelve sites forward actor fields, caller values, or packet payload. The
constant for the embedded roots is set earlier, where the first main state posts
its controller id.

## Start from the first main state

STATIC. The addresses below are VAs in the
[identified `ffxivgame.exe`](../actor/weapon-slot-attach-and-sheathe.md#identity-and-method),
read from Ghidra disassembly.

1. The desired, selected and committed state bytes start as `0xFF`. When posture
   phase 0 admits a first desired state that differs from the committed `0xFF`,
   it copies it to the selected byte and enters phase 1
   (`0x007C0ECB..0x007C0EE6`). A first desired state `0x0B` selects 0 instead
   (`0x007C0F01`).
2. Phase 1 `0x007BC110` requests the idle kind, sets bit `0x400` at `S+0x5B4`
   when that request changed the kind (`0x007BC47B`), and waits until the bit is
   clear. The
   [posture resource wait](../actor/locomotion-selection.md#posture-resource-wait-and-request-fallback)
   owns that clear and its conditions. For selected state 0 it then posts
   controller id `0xD0` through `0x0065AA70`
   (`0x007BC1D5`, `0x007BC237`).
3. The [controller state writer](../actor/weapon-slot-attach-and-sheathe.md#controller-state-writer)
   consumer `0x0065FDA0` queues two category `0x7F` requests, id 208 with request
   type 3 and id 1208 with request type 4. They ask for `initf_idle` and
   `2nitf_idle`.
4. `0x00798470` passes [each name](../actor/cast-selector-schedulers.md#name-dispatch)
   to `0x00844660`. Unless `0x0065DF20` reports the actor refused, that routine
   asks the actor for an `scb` resource of the name, wraps it through `0x00844250`
   and starts the wrapper (`0x008448F7`). Entry flag bit 2 would defer that start,
   and request types 3 and 4 do not set it. All of this happens when the controller
   tick activates the entry, not at the insert. A missing name writes entry
   state 2 and plays nothing.

The lookup reaches the embedded schedulers because the actor's
[ordered local roots](actor-motion-resource-provider.md#ordered-local-roots-and-fallback-graph)
include its loaded model files. CharaVisual slot 6 `0x00632440` attaches a loaded
root through actor virtual `+0x18` for every
[load mode](../actor/appearance-resource-slots.md#load-record) except 3, and that
call inserts it at position 0. Model files use mode 2.

These two names cover all 118 roots. A successful lookup is a start request.
Wrapper readiness and the effect controller remain separate conditions.

INFERRED for a given live actor. The idle kind apply `0x006B9600` does nothing
until the [ready bit](../actor/idle-bank-selection.md#helper-fields) that follows
the model and bank stages is set, so the post follows those loads.

Other state cases:

- First state `0x46` posts `0xE4`. Its name is `@0`, which also resolves to
  `initf_idle`. Its second request does not reach `2nitf_idle`.
- A return to state 0 from state 1 or 3 posts `0xD0` again (`0x007C1C52`, posture
  phase 16 of the
  [return to field](../actor/locomotion-selection.md#fall-progression-and-return-to-field)),
  so both names are requested again. The other live changes to state 0 post
  `0xCF`, `ams2f_idle` (`0x007AC7F0` and the phase tables), a name no BG-object
  model scheduler has.
- An actor that never receives a state gets no post on this path. Every direct
  call to `0x0065AA70` lies in `0x007AC882..0x007C1CB4`, and only the two sites
  above push `0xD0`. Indirect calls were not excluded.
- The writer stores 0 instead of the id when bit 0 of visual byte `+0x4C` is
  set. The recorded writer of that bit is the `emp_emp` `bid` bank fallback, so
  the override is not expected here (INFERRED).

MEASURED. In the local retail captures, read with
`xivl-captures:tools/extractors/extract_payload_samples.py`, all 67 actor
instances whose `0x00D6` base model is 20000 to 39999, counted once per capture,
received `0x0134` with all eight bytes zero. None changed state later. They
include 5 AetheryteParent with model 20902, 1 AetheryteChild with 20925, 27
MiningPoint with 20966 to 20969 and 11 GuildleveSearchPoint with 20997.

### Hold and stop

MEASURED. Of the 118 roots, 102 hold at least one RaptureChantSyncClip. The 16
without one are b901 (3), b938, b976, b978, b984 (9) and b992. Of these 16, the
b901, b938, b978 and b984 roots hold only a bind clip and a MotionClip. Every
block instance of the b992 root [has a transition](#effects-behind-a-condition).
The other 15 have one block instance with no transition.

STATIC. By the
[end rule](../actor/chara-scheduler-release.md#when-a-scheduler-ends) for
scheduler mode 0, the b992 root does not end by itself and the other 15 end after
one pass. That these runs stay in mode 0 is INFERRED.

STATIC. A RaptureChantSyncClip holds the scheduler clock until its
[chant value](../actor/cast-selector-schedulers.md#chant-wait-and-release) is
nonzero. It passes at once when the member address it forms is null. A later
category `0x7F` request from `0x0065FDA0` carries route flag 0, so its join
writes 0 and releases nothing. A root held there does not finish by itself on
the known paths. That its effect and looping sound persist for the whole hold is
INFERRED, since it also depends on the effect and sound data.

INFERRED. A later main state ends the idle presentation. Its controller id queues
new type 3 and type 4 entries in the same two buckets, whose limit is 1, so the
next [limit pass](../actor/chara-scheduler-release.md#limits-and-tick-order) that
runs marks the running entry as ending even when the new name is not found. No
BG-object model scheduler has the name of a live post other than the `0xD0`
above, so nothing replaces the idle, and only a return to state 0 from state 1
or 3 requests it again.

### Effects behind a condition

MEASURED. Twelve roots, in b936/e003 to e009, b989/e001 to e004 and b992/e001,
hold one RaptureGetParamClip each, with the name `extrastat`. Its value selects
what they play. The conditions below are `@CBIS` transitions
([layout and order](../actor/chara-scheduler-release.md#when-a-scheduler-ends))
or [IfClip branches](../event/grand-company-mission-bytecode.md#ifclip-record).
Both use operators 7 (AND is nonzero) and 8 (AND is zero) of `0x00A2A8A0`.

STATIC. The clip reads its value once, when it begins (vtable `0x0101AD3C`,
slot 1 `0x008244E0`). It first stores -1, then compares the string at record
`+0x14` with five names (table `0x0101ADE4`):

| Name | Value |
| --- | --- |
| `day`, `hour`, `minute`, `second` | Field of the [selected clock](cut-begin-viewport-and-clock.md#time-of-day-switch), from `0x00824270` |
| `extrastat` | Low byte of the dword at CharaActor `+0x160` (`0x00824420`, `0x0065F0F0`, mask at `0x008246B6`), or 0 when `0x00824420` finds no CharaActor for the clip |
| Any other | -1 |

STATIC. The CharaActor constructor sets that dword to 0 (`0x0065F220`). Scene
command `0x41` writes it (`0x0066398A`), and s2c opcode `0x0145` posts that
command with its first payload dword
([packet route](../net/actorimpl-receiver-dispatch.md#native-extra-stat-dispatch-and-mutable-holder)).
Two other routines could change it. `0x00587110` posts the same command and
`0x0065BEB0` stores the dword. A rel32 scan and a dword scan of the file found
no reference to either.

The embedded effect of each family then depends on the byte as follows. The
records are MEASURED, from the schedulers that `tools/scb_clip_scheduler.py`
finds in the installed models. The rules that read them are STATIC.

- b936/e003 to e009
  ([banks](magitek-circle-geometry.md#initializer-condition-and-one-shot-resources)):
  block instance 0 lasts 10000 ticks and reads the byte. Bit `0x80` set
  selects instance 1, which holds the ActionClip, the sounds and a chant hold. Bit
  `0x80` clear selects instance 2, which holds only a chant hold. Both return to
  instance 0 without a condition. With the default 0 the embedded effect does not
  start.
- b989/e001 to e004: an IfClip at tick 0 tests bit `0x02`. Clear selects track 7,
  whose child track 8 has the ActionClip at tick 10000, a chant hold at 20000,
  the effect end at 30000 and a KillClip at 400000. Set selects track 9, whose
  child track 10 has only a chant hold at 10000. With the default 0 the effect
  starts. The one block instance lasts 410000 ticks and returns to itself.
- b992/e001: 19 block instances poll the byte and start the four
  [child schedulers](#root-and-child-topology) in order. Instance 0 lasts 10000
  ticks and goes to instance 1.

| b992 test instance | Bit that starts a child | Child | Next test | Bit `0x08` | No match |
| ---: | --- | --- | ---: | --- | --- |
| 1 | `0x80` | `ex128` | 4 | Not tested | Wait, then instance 1 |
| 4 | `0x40` | `ex64` | 8 | Reset | Wait, then instance 4 |
| 8 | `0x20` | `ex32` | 12 | Reset | Wait, then instance 8 |
| 12 | `0x10` | `ex16` | 16 | Reset | Wait, then instance 12 |
| 16 | None | None | None | Reset | Wait, then instance 16 |

The stage bit is tested before `0x08`. The reset is a 640000 tick block of color
fades and node group masks that returns to instance 1. The wait is an empty
100000 tick block.

INFERRED. A change of the byte while a b936 or b989 root is in a chant hold does
not switch its effect until the hold is released, because the clip reads the
byte only when it begins.

MEASURED. In the local retail captures, read with
`xivl-captures:tools/extractors/extract_group_combat_contracts.py`, all 92 s2c
`0x0145` records to actors whose `0x00D6` base model is 20000 to 39999 carry the
value 0. None of those actors has base model 20936, 20989 or 20992, so the
captures do not show the bits above in use.

INFERRED from the [action graph](#scheduler-graph). The embedded effects have no
separate starter.

## Static owner coverage

A hash-locked join of the embedded-only families against official appearance
fields, actor-class rows, the checked-in server placement table, and local and
recovered class scripts covers 82 variants and 86 model slots. Those
slots contain 62 embedded scheduler instances and 53 VEFF instances from the
families without standalone banks.

Eighty-three of the 86 slots have at least one official appearance-field
owner. The three exceptions are the `sho_mdl` slots for `b933/e001`,
`b934/e001`, and `b935/e001`. Their body slots have appearance owners, but no
official appearance field equals the value required to select those shoe
slots. The shoe assets therefore remain client assets without an
official slot binding.

The 83 mapped slots join to 226 actor-class rows:

| Client class path | Actor classes | Placed classes | Placement rows |
| --- | ---: | ---: | ---: |
| `/Chara/Npc/Object/Aetheryte/AetheryteChild` | 81 | 63 | 67 |
| `/Chara/Npc/Object/Aetheryte/AetheryteParent` | 37 | 35 | 37 |
| `/Chara/Npc/Object/MiningPoint` | 6 | 1 | 1 |
| `/Chara/Npc/Object/RaidDungeonLight` | 1 | 1 | 16 |
| `/Chara/Npc/Populace/PopulaceHamletPushEvent` | 1 | 0 | 0 |
| `/Chara/Npc/Populace/PopulaceStandard` | 3 | 3 | 23 |
| empty class path | 97 | 0 | 0 |

All 129 nonempty-path rows resolve both a local class script and a recovered
retail class script. The 97 empty-path rows cannot be joined to script behavior
from family or appearance alone. Overall, 103 actor classes have 144 checked-in
placement rows and 123 actor classes are static-only.

The placement counts describe the examined server data, not original retail
world ownership. Appearance plus actor class proves a valid static client
owner. A placement row proves that the project constructs that owner. Neither
one selects the root scheduler, which the
[first main state](#start-from-the-first-main-state) requests by name.

The joined script corpus contains 531 actor-ID literal references, but a
literal reference is not receiver ownership. Only three class scripts expose
an animation-call surface in this scope, and all three arguments are dynamic:
`AetheryteChild` and `AetheryteParent` call `PlayAnimation` with a guildleve
sheet result, while recovered `PopulaceHamletPushEvent` forwards a variable to
`_runCharaScheduler`. No literal call matches an embedded scheduler ID.

The residual report has 58 family/variant rows covering all 62 scheduler
instances, and none has an exact script selector. Four b992 child schedulers do
have exact incoming managed-scheduler edges, but an internal edge is not a
script selector. The roots start from the main state and need no script selector.

### b925 ownership detail

The b925/e001 model slot joins to 83 actor classes. Eighty-one use
`/Chara/Npc/Object/Aetheryte/AetheryteChild`. Of these, 63 have checked-in
placements and 18 do not. Four unplaced child classes - 1280023, 1280056,
1280087, and 1280116 - still occur as numeric references in recovered retail
scripts. The other 14 lack both a placement and a static script reference in
the examined corpora. Two additional b925 actor rows have empty class paths
and no placement.

These joins establish that the b925 model is shared by the AetheryteChild
class family. Class construction alone does not request the embedded
`initf_idle` scheduler. The first main state does.

## Evidence boundary

The embedded graph proves client resource availability, model-slot ownership,
internal child selection, and appearance and class associations where explicitly
joined. The start path is static code reading. No live client was observed, and
historical world placement is not proved.

## Open

- UNPROVED: the exact frame of the start after the last load.
- UNPROVED: whether a changed appearance on a living actor posts `0xD0` again.
- UNPROVED: whether the held effect and sound fade or cut when the queue entry
  is stopped.
- UNPROVED: what the 15 roots that end after one pass leave on screen, including
  whether their MotionClip keeps moving the model.
- UNPROVED: which server event sets the `extrastat` bits `0x80`, `0x40`, `0x20`,
  `0x10`, `0x08` and `0x02`.
- UNPROVED: whether a `0x0145` that arrives before the scene actor exists reaches
  CharaActor `+0x160`. No replay from element `+0x128` was found, and the search
  was not exhaustive.
- UNPROVED: whether the [distance and occlusion tests](../actor/actor-visibility.md#camera-distance)
  that hide a character also hide a held effect.
