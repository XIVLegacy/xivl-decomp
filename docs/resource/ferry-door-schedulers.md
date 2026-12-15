# Ferry door schedulers

The FFXIV 1.23b layout resources distinguish independently callable
voyage doors from door motion nested beneath the docked-ship scheduler. Native
addresses below refer to the pinned executable with image base `0x00400000`
and SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.

## Layout owners

| Role | Layout | Resource | Binding | Unit tree |
| --- | ---: | --- | --- | --- |
| Limsa docked ship | 196 | `sea_s0_lin01` | 456 | `sgrp_teikisen` |
| Thanalan docked ship | 496 | `wil_w0_lin01` | 456 | `sgrp_teikisen` |
| Voyage line 1 | 5142 | `srt_o0_lin01` | 323 | `sgrp_bg_door_d1` |
| Voyage line 1 | 5142 | `srt_o0_lin01` | 326 | `sgrp_bg_door_d2` |
| Voyage line 2 | 5143 | `srt_o0_lin02` | 323 | `sgrp_bg_door_d1` |
| Voyage line 2 | 5143 | `srt_o0_lin02` | 326 | `sgrp_bg_door_d2` |

The two voyage layouts contain the same four scheduler payloads. Their
instances are mirrored across the route: layout 5142 places instances 323 and
326 at `(10.2920, 7.75, -5.4863)` and `(-3.9854, 4.75, -5.4898)`; layout 5143
places them at `(-10.2920, 7.75, 5.4863)` and
`(3.9854, 4.75, 5.4898)`.

## Public aliases and effects

Each voyage-door unit tree publishes the aliases used by the actor animation
packet:

| Binding | Alias | Timeline | Controlled members |
| ---: | --- | --- | --- |
| 323 | `open` | `time_bg_door_d1_open` | four leaves, sound, two collision boxes |
| 323 | `clos` | `time_bg_door_d1_clos` | four leaves, sound, two collision boxes |
| 326 | `open` | `time_bg_door_d2_open` | two leaves, sound, two collision boxes |
| 326 | `clos` | `time_bg_door_d2_clos` | two leaves, sound, two collision boxes |

All four timelines have a raw SCB span of 450,000 units. The open timelines
disable both collision boxes at raw start value 150,000; the close timelines
enable them at raw start value 440,000. The client timebase for these SCB
fields is not established here. The payload hashes are identical in layouts
5142 and 5143:

| Timeline | SCB SHA-256 |
| --- | --- |
| `time_bg_door_d1_open` | `63d24dec761b07a91a027d467d8cec2b9aaaa2fdfd0d90c3de3fb6723ef4a9d4` |
| `time_bg_door_d1_clos` | `2dd675fd910edaa26da4cadca0fb654d9f06605e3241d2d8ca55490be20141b9` |
| `time_bg_door_d2_open` | `3ca85710ae2ba08ed9a2a6b50c597375021537c4bf68e9b540a04f93c3f6bfa1` |
| `time_bg_door_d2_clos` | `8a0357e0bc6a877eefe48c8fbd08b39d1b6d256cfc52501b4e24bb51c86e8f96` |

The strings `sdef_door_l_open` and `sdef_door_l_clos` refer to sound
definitions reached by `LaySEClip`; they are not scheduler aliases. The same
applies to the dock-resource strings `sdef_door_a_open/clos` and
`sdef_door_b_open/clos`.

The actor-packet switch at `0x0058cca0` handles the associated map-object
messages. Packet `0x00d8` creates a binding from the instance ID at packet
offset `+0x10` and layout ID at `+0x14`. Packet `0x00d9` resolves an animation
through that binding. The helper at `0x00585320` copies four name bytes and
then writes a terminator, matching `open` and `clos` exactly.

## Layout 5142 binding 323 open leaf transforms

The 88,960-byte DAT `0x89ED0003` contains the selected instance
`isgrp_000323` at file offset `0xA7A0` (node 940). Its reference at
`0xA7DC` selects `sgrp_bg_door_d1` at `0x6F10`. Direct child key 11
at `0x80C0` carries alias `open` and points to timeline
`time_bg_door_d1_open` at `0xD9E4`. The timeline declares the
3,136-byte SCB at `0xE740` with the hash above. The LYB declaration
walker in `xivl-tools:tools/research/census_layout.py`, SCB reader
`tools/scb_clip_scheduler.py` and MTB views in `tools/verify_cut_camera.py`
establish the selected records.

Four 0x24-byte `@CACT` records each have a unique member key at
`+0x20` that matches a child key at `+0x1C` in the unit tree closure.
The [serialized member-key getter](../actor/lay-scheduler-member-publication.md#serialized-lookup-key)
supplies the key. [UnitTree child registration](limsa-fireworks-scheduler-bindings.md#unittree-child-key-table)
requires the constructed actor and matching UnitInfo context. The four
transform clips in the selected `@CBLK` at `0xE9E0` start at 0,
have end 450000, rotation flags `0x28` at `+0x18` and curve extent
45 at `+0x1C`. Their actor ordinals at `+0x03` and curve ordinals
at `+0x1A` make these joins:

| Clip file offset | Actor ordinal / member key | Child file offset / name | Curve ordinal / descriptor offset | Y angles at curve x = 0, 24, 45 (degrees) |
| --- | --- | --- | --- | --- |
| `0xEA20` | 3 / 8 | `0x8060` / `_ro` | 0 / `0xEB90` | 0, 64, 78 |
| `0xEA60` | 2 / 7 | `0x8030` / `_ri` | 1 / `0xED50` | 0, 64, 78 |
| `0xEA80` | 0 / 5 | `0x7FA0` / `_li` | 2 / `0xEF10` | 0, -64, -78 |
| `0xEAA0` | 1 / 6 | `0x7FD0` / `_lo` | 3 / `0xF0D0` | 0, -64, -78 |

The `@FCURVE` entry at `0xEB60` has its count and offset view at
`0xEB80`. The four offsets select descriptors in 16-byte units from
`0xEB90`. Descriptor `+0x10` gives a 406-byte body length. The
bounded version `0x43` MTB starts at descriptor `+0x20`.
`TransForm.ry` is a three-key type-2 fixed curve. Endpoint tangents
are zero. Both middle tangents are 1.7333333492279053 on the right
and -1.7333333492279053 on the left. The other translation and
rotation lanes are zero and scale lanes are one. `MoveRatio.tx` is
type-4 with pairs (0, 0) and (45, 1).

Original PE section reads and LLVM 21.0.0 disassembly locate
LayTransformClip table `0x010A14DC`, with COL `0x0118BA04` and type
descriptor `0x012F35A0`. Its init `0x00A0ECA0` resolves the curve
ordinal through `0x00A20090` at `0x00A0ED5A`. With the actor and
operation context admitted, it looks up `TransForm.ry` and `MoveRatio.tx`
at `0x00A0EEC0` and `0x00A0EF2D`, then retains them at clip
`+0x4C` and `+0x60` (`0x00A0EEC5`, `0x00A0EF3B`). Update `0x00A0E6A0` tests for a
context and clear flag `0x02`, then calls clip vtable slot `+0xA8`
at `0x00A0E759`. That selects `0x00A0DC50`, which obtains local
elapsed L via clip vtable slot `+0x24` at `0x00A0DC6F`. Cell
`0x010A1500` selects `0x00A210A0`, which reads clip object `+0x28`.

The coordinate helper evaluates MoveRatio at extent times L divided
by the signed clip duration with minimum 1. It clamps the ratio to
[0, 1] and multiplies by extent (`0x00A0DCAC..0x00A0DCE8`). For the
selected records and L in [0, 450000], the ideal curve coordinate is
L / 10000. At L = 0, 240000 and 450000 the ideal coordinates are the
three key positions in the table. The `0x28` flags select only Y
sampling for rotation. Update converts its degrees using the widened
f32 pi constant at `0x00F62F48` and f64 180.0 at `0x00F62F40`,
and calls context virtual `+0x3C` with the rotation at `0x00A0EC76`.

This establishes the authored leaf curves and the conditional native
sample and dispatch. Actual binding and operation-context identity,
world and draw transforms, delivered samples, wall-clock duration
and visible playback remain open.

### Conditional ordinary clip delta

The transform update passes the clip and its supplied scheduler context to
`0x00A20F90` at `0x00A0E6B5` before the operation-context and transform
gates. The context constructor `0x00A1FF70` retains scheduler S at
context `+0x0C`. The running pass calls clip slot 2 at `0x00A1E1E7`.
The tick path writes scheduler position minus clip start into its context
at `0x00A1D6E8` and calls begin and update at `0x00A1D6FA` and
`0x00A1D7D2`. Transform begin reaches `0x00A20F30` at
`0x00A0ECCA`, which stores that overshoot at clip `+0x28` and sets
state 1.

The first update clears delta at clip `+0x2C` and changes state to 2.
Later updates get the mutable frame dword from `0x012ED240` through
`0x00A1FFC0 -> 0x00A1B840 -> 0x00A20470`. The multiplier is f32
S `+0xE4` when S `+0xE8` is nonzero, otherwise 1.0
(`0x00A20070 -> 0x00A1B830 -> 0x00A203B0`). On the finite, in-range
branch the signed dword rounds to f32, widens to f64, multiplies by the
factor and truncates to signed i32 (`0x00A20FCA..0x00A20FDC`).
The wrapped sum replaces elapsed only when unsigned below
`0x7FFFFFFF` (`0x00A20FED`). Duration checks also depend on state
and phase (`0x00A1D7F3`, `0x00A1E208`).

The image value at `0x012ED240` is 10010. The raw setter writes at
`0x00A20484`. The rate setter at `0x00A204A9` writes truncated
`300000.0 / rate` on its finite, in-range path. The guarded
CutSceneObject slot 22 path calls it with a caller float at
`0x00A036F3`. The ordinary CutScenePlayer update gets its rate
through world slot 4 then configuration slot 2
(`0x00A025E7`, `0x00A025F2`), and calls the setter at
`0x00A025F8`. RaptureWorld cell `0x00FB6F54` selects
`0x0060DE60`, which reads `0x01365574`. Framework publishes its
`+0x20` ApplicationConfiguration at `0x00A5E494`. The
SceneThreadImpl accessor (`0x00F931E8 -> 0x008DDB90`) resolves that
same configuration. Its selected initializer writes f32 30.0 to
configuration `+0x04` through slot 1 at `0x004E9F14`. Slot 2
`0x00A558C0` reads the value. With the same configuration and 30.0 value retained and the ordinary
branch admitted, the divisor is 10000.

The [Framework callback](action-queue-scheduler-handoff.md#framework-callback-entry)
forwards a pointer to the processed count through `0x00A4A118` and
`0x00A48977` to `0x00A025C0`. The [selected scene
clock](../actor/character-movement-displacement.md#selected-scene-clock-input)
establishes the conditional QPC conversion to 300000 units per second
and carry quantization. Further processing can change the count before
delivery, and the shared pointer leaves prior callback writes open.
After writing the divisor, the queue update skips iteration on a zero
count or its disable byte. It rereads
the configured rate at `0x00A0261F` and uses the processed count,
a separately computed divisor and the player multiplier. The branch
at `0x00A02823..0x00A02871` applies the wrapper multiplier or the
128.0 override when S `+0xC8` is nonzero. LayScheduler's rate slot
(`0x010A0498 -> 0x00A1B810 -> 0x00A20390`) writes S `+0xE4`.
The clip delta can therefore vary between updates at a fixed divisor.

With the selected Timeline and its factory and registry available,
`0x00A784CA` calls `0x00A02F20`. Lay factory `0x00A78D80`
constructs a LayScheduler via `0x00A84EE0`, and the creation helper
retains it in the queue record at `0x00A030E5` and links that record
at `0x00A03107..0x00A0311D`. The ordinary update calls
`0x00A1F3C0` at `0x00A02883`. That path requires nonnull S `+0x50`
and admitted state and wrapper branches to reach `0x00A1E380` at
`0x00A1F4FA`. It runs the running pass, then skips the tick scan when
signed S `+0x4C` is positive. The selected clip class is registered at
`0x00A86C80` and its factory path installs table `0x010A14DC` at
`0x00A86D1B`. Update eligibility requires the same retained queue
and scheduler and successful clip population, start and admission.
Actual configuration retention, selected ferry binding, callback
cadence, endpoint delivery, wall-clock duration and visible playback
remain open.

### TimeLine queue item identity

The TimeLine initializer at `0x00A784CA` supplies its selected factory to
`0x00A02F20` and stores the returned wrapper W at manipulator H+8 at
`0x00A784D5`. On the successful allocation and factory branch, the helper
extracts the constructed LayScheduler S, supplies S to wrapper constructor
`0x00A05000` at `0x00A03098`, and stores W at S+0xB8 at
`0x00A030BB`. W retains S at W+8 under the
[synchronous callback contract](timeline-weather-record-view.md#synchronous-scheduler-callback).

The same helper constructs a CutSceneItemObject K at
`0x00A030D9..0x00A030E8`. It writes zero to K+0x0C/+0x10, S to
K+4 and W to K+8. It supplies K to ring-node allocator `0x008EA4E0`
at `0x00A03107`, increments the queue count at `0x00A03112`, then
links the returned N before the sentinel at `0x00A03117/0x00A0311D`.
These are the same item offsets and ring shape consumed by the
[retained-item updater](action-queue-scheduler-handoff.md#retained-item-and-scheduler-update).
The common update block loads ECX through N+8 -> K+4 at
`0x00A0287D/0x00A02880`, then calls `0x00A1F3C0` at
`0x00A02883`. With those links retained, it supplies the same S that
this factory produced, not another scheduler selected by the alias.

This join requires nonnull current H+8=W and W+8=S, successful item
and node allocation, the same queue J, retained ring membership and the
updater's enable, processed-count and per-item readiness branches.
The queue can detach K and later clear S/W through the linked cleanup
contract. The instructions do not establish a live Tower or ferry
occurrence, selected callback cadence, or current processed count and rates.
The conditional clip delta above remains necessary. In particular, creation
and retention do not turn an authored clip duration into elapsed wall time.

Reproduce the join with Ghidra and LLVM i386 disassembly against the pinned
PE. Compare the initializer call/store at `0x00A784CA/0x00A784D5`,
wrapper construction and retention at `0x00A03095..0x00A030C6`,
item stores at `0x00A030D9..0x00A030EB`, ring insertion at
`0x00A030ED..0x00A0311F`, and updater receiver loads/call at
`0x00A0287D..0x00A02888`. Preserve normal returns, allocation results
and object retention across intervening calls. This is static ownership
and dispatch evidence, without an original runtime observation.

## Voyage door leaf rotations

STATIC (file decode). The region table DAT `0x03C00000` (`data/03/C0/00/00.DAT`,
SHA-256 `c04b0d998aea4c1b13ed322292a5aa5af45485c698da2315171c3c024bcb9a74`)
holds root 805 (`srt_o0`) at `0xB170`, whose [row
layout](region-weather-resource-rows.md#selected-non-weather-resource-rows)
is the one the selector reads. The root's 15 child rows follow it. Two of
them own the voyage layouts:

| Row offset | Child key | Type | Resource key | Token |
| ---: | ---: | ---: | --- | --- |
| `0xB410` | 5142 | `0x4001` | `0x89ED0003` | `srt_o0_lin01` |
| `0xB440` | 5143 | `0x4001` | `0x89ED0004` | `srt_o0_lin02` |

The other layout rows of region 805 are `srt_o0_low_w0` (5145), `srt_o0_low_s0`
(5144) and `srt_o0_low` (5141), all type `0x1000` with keys `0x89ED0000`,
`0x89ED0001` and `0x89ED0002`. The root has no type `0x2000`, `0x2001`,
`0x2002`, `0x2003` or `0x3000` child. Types 0 and 1 are the only ones the
[normal construction](map-layout-selector.md#normal-construction-and-name-resolution)
leaves out, so the two `0x4001` rows are submitted with the region. INFERRED: bindings
323 and 326 of these layouts exist only while region 805 is loaded. What
selects region 805 and what sends the map-object packets are not established
by this page.

The decoded leaf timelines of the four voyage-door SCBs follow. Each
timeline has block 1 with length 450000, one `LaySEClip`, two
`LayCollisionOnOffClip` records and the transform clips below. Every transform
clip has start 0, end 450000, mode 0, rotation flags `0x28` at `+0x18`, curve
extent 45 at `+0x1C`, raw value 0, a nine-lane TransForm group (mask `0xE077`)
whose only non-constant lane is rotation Y (lane mask `0x4000`) and a
`MoveRatio` linear curve with pairs (0, 0) and (45, 1). Each leaf is a fixed
curve whose keys are (x, y degrees, incoming tangent, outgoing tangent). The
tangent magnitude is 1.7333333 on every middle key and zero on the end keys.

| Binding | Alias | Leaf (member key, name) | Clip actor / curve ordinal | Keys (x: degrees) |
| ---: | --- | --- | --- | --- |
| 323 | `open` | 8 `_ro`, 7 `_ri` | 3 / 0, 2 / 1 | 0: 0, 24: 64, 45: 78 |
| 323 | `open` | 5 `_li`, 6 `_lo` | 0 / 2, 1 / 3 | 0: 0, 24: -64, 45: -78 |
| 323 | `clos` | 8 `_ro`, 7 `_ri` | 3 / 0, 2 / 1 | 0: 78, 25: 18, 45: 0 |
| 323 | `clos` | 5 `_li`, 6 `_lo` | 0 / 2, 1 / 3 | 0: -78, 25: -18, 45: 0 |
| 326 | `open` | 6 `_r` | 1 / 0 | 0: 0, 24: -64, 45: -78 |
| 326 | `open` | 5 `_l` | 0 / 1 | 0: 0, 24: 64, 45: 78 |
| 326 | `clos` | 6 `_r` | 1 / 0 | 0: -78, 25: -18, 45: 0 |
| 326 | `clos` | 5 `_l` | 0 / 1 | 0: 78, 25: 18, 45: 0 |

The middle tangents carry the sign of the slope: open keys 24 use +1.7333333
for positive leaves and -1.7333333 for negative leaves, and close keys 25 use
-1.7333333 for positive leaves and +1.7333333 for negative leaves. Layouts 5142
and 5143 give the same keys for every row. The member keys are the `+0x20`
key of each clip's `LayUnitMemberActor` record. In the d1 tree they join
`grp_l/grp_l_set` children `_li` (5, `0x7FA0`) and `_lo` (6, `0x7FD0`) and
`grp_r/grp_r_set` children `_ri` (7, `0x8030`) and `_ro` (8, `0x8060`) for
layout 5142. In the d2 tree they join `grp_l/grp_l_set` child `_l` (5,
`0x81B0`) and `grp_r/grp_r_set` child `_r` (6, `0x8210`) for layout 5142. The
other children of those groups are the collision boxes `_box_l` and `_box_r`
that the collision clips address.

The embedded SCB of each timeline in layout 5142 starts at `0xE740` (323 open),
`0xF380` (323 clos), `0xFFC0` (326 open) and `0x107F0` (326 clos). Layout 5143
starts them at `0xE570`, `0xF1B0`, `0xFDF0` and `0x10620`. The 326 SCBs are
2,096 bytes. Their transform clips start at `0x10270` and `0x10290` (open) and
`0x10AA0` and `0x10AC0` (close) in layout 5142.

INFERRED. The clips use the same `LayTransformClip` class, flags and curve
shape as the 323 open leaves, so the native sample and dispatch described
above apply to the new rows. No separate native read of the close or 326
clips was made. The two collision clips and the sound clip are not decoded
here. The wall-clock duration, the time unit the packet offset uses and the
visible result remain unobserved.

Reproduce the rows with a layout parser that walks the unit tree groups, the
actor records and the `@FCURVE` entries of each embedded SCB. The key read at
actor `+0x20`, the clip curve ordinal at `+0x1A` and the Y rotation curve of the
TransForm group are the only inputs.

## Docked-ship boundary

Bindings `196/456` and `496/456` expose `spin`, `spot`, `_ex_show`,
`_ex_hide`, `_in_show`, `_in_hide`, `vst1`, `vst2`, `vst3`, and `set0` from
`sgrp_teikisen`. They do not expose a standalone `open` or `clos` alias.
Their resources contain eight `time_bg_door_a*` and `time_bg_door_b*`
timelines, and the ship sequences invoke nested schedulers, but that proves
only authored internal capability. It does not prove that a caller can safely
address an individual dock-side door.

The dock decoder also reports `unexpected collision body size` for
`time_bg_door_b1_open` and `time_bg_door_b2_open` in both dock resources.
Those four timelines remain only partially decoded. Their close counterparts
and all A-door timelines decode, but the successful neighbors do not justify
inventing the missing collision records.

## Scripted map-object selectors

The 1.23b `MapObjShipPort` script is LPB
`729s9/wu7/x9uv80/x9uv80r21uuvsq.le.lpb` (SHA-256
`01a5ae6466cfe2717c22d22eb4e491c3942bd5b6e53e64ffc4a688e448c5267f`);
its 1,044-byte decoded payload has SHA-256
`74ff78c013cb389e77314f77f00cdb5ce8d7d065889d1f35e1b78ca55e755fb8`.
The matched script is
`lua/scripts/chara/npc/mapobj/mapobjshipport.lua` in
`xivl-client-scripts:manifests/retail_lua_coverage.json`.
`MapObjShipPort.initForEvent` uses its second argument `A1` to select a cycle
of 600 when `A1` is 196 or 496, and 300 otherwise. It reads
`worldMaster:_getServerTime()` once and takes the result modulo that cycle.
For `A1` values 131, 321, or 431, it calls `stt0` when the phase is in
`[cycle/2 - 40, cycle/2 - 20)`, passing `phase - cycle/2 + 40` clamped at
zero. It calls `end0` when the phase is in
`[cycle/2 - 10, cycle/2 + 10)`, passing `phase - cycle/2 - 10` clamped at
zero; that expression is negative throughout the tested interval, so the
passed value is zero. It makes no scheduler call for those three `A1` values
outside the two intervals. For `A1` 196 or 496, it calls `spot` in the first
half with the phase as its offset and `spin` in the second half with the
phase relative to the half-cycle. The remaining values use the reverse
`spin`/`spot` order. It calls `_setGroundOn(false)` after the selector.

The 1.23b `MapObjShipRouteLand` script is LPB
`729s9/wu7/x9uv80/x9uv80r21usvpq5y9w6.le.lpb` (SHA-256
`f18f8d6c5b5717108a14ef0a36d01082e8400e7884424731d8a725d69dde6298`);
its 756-byte decoded payload has SHA-256
`9fdbfe23fa56d493849fd09a83dcb40cfe1c121a47f20a04f703d04702bfc74e`.
The matched script is
`lua/scripts/chara/npc/mapobj/mapobjshiprouteland.lua` in the same coverage
manifest. `MapObjShipRouteLand.initForEvent` checks `A1 == 5145`; if true,
it tests `_getServerTime() % 600 < 240` and calls `fdot` with
`240 - _getServerTime() % 600` when that test passes. The value used for
the call is from a separate time read. For other `A1` values, it tests
`_getServerTime() % 600 >= 360` and calls `fdin` with
`_getServerTime() % 600 - 360` when that test passes, again using another
time read. It then calls `_setGroundOn(false)`.

These bodies establish the numeric selectors, branch intervals, scheduler
names, and arguments in the client initializer. They do not identify the
meaning of `A1`, the units used by `_getServerTime()` or the offset argument,
the route or endpoint, or visible playback. Their authored calls do not
establish that a scheduler ran in a historical session.

## Native midstream bridge

The pinned executable named above was mapped with pefile 2024.8.26 and decoded
with Capstone 5.0.7 for x86-32. Wrapper VA `0x00737F80` loads handler VA
`0x006F3BA0` into its setup sequence; the wrapper also passes the string at
`0x00FD6F2C`, whose bytes spell `_runBgSchedulerFromMidstream`. The helper
contracts in that sequence are not assigned here.

In the handler, argument index 1 is read as a 32-bit float at
`0x006F3C21-0x006F3C33`. Instructions at `0x006F3C3B-0x006F3C45` multiply
that value by the double at `0x00F91C48` (`1000.0`). The following conversion
sets the x87 rounding mode to truncate toward zero and stores an integer with
`fistp`; the low 32 bits proceed into later member-container work. This
establishes the native numeric transformation, not the argument's semantic
unit, a milliseconds or ticks interpretation, server scheduling, or visible
playback.

## Summer-named strings

The resources at `0x89ED0003` and `0x89ED0004` each contain the
literal names `time_bg_smmr_show` and `time_bg_smmr_hide`:

| DAT key | String | Offset |
| --- | --- | ---: |
| `0x89ED0003` | `time_bg_smmr_show` | `0x500F` |
| `0x89ED0003` | `time_bg_smmr_hide` | `0x5021` |
| `0x89ED0004` | `time_bg_smmr_show` | `0x4F06` |
| `0x89ED0004` | `time_bg_smmr_hide` | `0x4F18` |

| DAT key | DAT SHA-256 |
| --- | --- |
| `0x89ED0003` | `d1f86185bc09c0f5b0875c2a85052685cdab8c295b1dc46c68eae928d2999b47` |
| `0x89ED0004` | `47eb8f538bda6d354f7595e168d9ba6a5d7d901acde594021e1ed8fca4abc5df` |

These offsets establish resident names only. They do not identify an event,
owner, call route, or historical activation.
The source inventory is `support_resource_scheduler_strings.csv` rows 9-12;
the layout-key associations are listed in `region_resource_all_rows.csv`
rows 961-962. The strings and offsets were checked against the DAT
bytes.

## Evidence identity and limits

| Layout | DAT SHA-256 |
| ---: | --- |
| 196 | `35f5df6d3138398f8b6fcba0025b4a870eb8370cbaaabad423ae8da4f17fa4db` |
| 496 | `fbd36f5d2fa3b9681815d52ecd4030d274bcc2f837589186a29cba1a2d96c98d` |
| 5142 | `d1f86185bc09c0f5b0875c2a85052685cdab8c295b1dc46c68eae928d2999b47` |
| 5143 | `47eb8f538bda6d354f7595e168d9ba6a5d7d901acde594021e1ed8fca4abc5df` |

The resources prove layout ownership, callable aliases, authored transforms,
sound clips, and collision timing. They do not supply the server schedule,
proximity policy, active route, actor spawn mapping, or historical runtime
selection. Those behaviors need independent server or capture evidence; they
must not be inferred from resource names or mirrored coordinates.
