# Cut scheduler actor and utility clips

This page records how the retail 1.23b client reads and runs nine clip classes
of an embedded `SEDBSCB` scheduler. D is the serialized clip record of the
[clip layout](cut-scheduler-clip-layout.md#clip-records), S is the scheduler
object, and offsets are relative to D unless a row says otherwise. All values
are little-endian. Start, end and phase rules are those of the
[clip timing page](cut-scheduler-clip-timing.md).

## Evidence

Addresses are VAs in retail 1.23b `ffxivgame.exe`, image base `0x00400000`,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
GNU `objdump` disassembly of that image supplied the instructions. Python
standard-library reads of the file-backed PE sections supplied vtable cells,
strings and constants. Class names come from the
[RTTI catalog](../../config/ffxivgame.rtti.json). These are static
observations without target execution. No byte checks for this page are in a
manifest.

OBSERVED values come from a local walk, with the
[scheduler parser](../../tools/scb_clip_scheduler.py), of the 689 schedulers
below `client/cut` of the same install. STATIC, INFERRED and UNKNOWN have the
meanings of the [first payloads page](cut-scheduler-clip-payloads.md#evidence).

## Classes

"Base" means the vtable keeps the base method. Slot 1 is begin, slot 2 update
and slot 8 the end tick.

| Class that runs | Registered key | Vtable | Slot 1 | Slot 2 | Slot 8 | Record bytes | Records |
| --- | --- | --- | --- | --- | --- | --- | ---: |
| RaptureActorUnbindClip | `UnbindActorClip` | `0x010327AC` | `0x0082E790` | base | base | `0x10` | 666 |
| Plugins PhysicsEnableClip | `PhysicsEnableClip` | `0x011367E4` | `0x00DEF680` | base | base | variable | 580 |
| RaptureAutoWaveStartClip | same | `0x0101CCBC` | `0x00825480` | base | base | `0x14` | 1,227 |
| RaptureAutoWaveEndClip | same | `0x0101D714` | `0x008256B0` | base | base | `0x14` | 995 |
| RaptureFootstepOnOffClip | same | `0x0100E1F4` | `0x0081C440` | base | base | `0x18` | 979 |
| RaptureCameraClipOnOffClip | same | `0x01007ECC` | `0x00819F30` | base | base | `0x1C` | 502 |
| RaptureMovePosClip | `MovePosClip` | `0x0102FEF4` | `0x0082B590` | `0x0082B500` | `0x0082A890` | `0x4C` | 268 |
| Plugins StopSkipClip | `StopSkipClip` | `0x01137E1C` | `0x00DF2690` | `0x00DF26E0` | base | `0x10` | 33 |
| RaptureEffectEndClip | same | `0x010148A4` | `0x00821530` | base | base | `0x18`, `0x1C` | 86 |

The base group inserts the engine factories for `MovePosClip`
(`0x00A4E590`) and `UnbindActorClip` (`0x00A4E750`). The Rapture group then
inserts `0x0063BE20` and `0x0063C060` under the same keys
(`0x00636AF3..0x00636B03`, `0x00636C2F..0x00636C3F`), which build the Rapture
classes above. `PhysicsEnableClip` (factory `0x00A4E8A0`) and `StopSkipClip`
(factory `0x00A4EEC0`) have only the base registration that was found.

A class with a base slot 8 has a duration of 0 ticks. No class on this page
restores actor, camera or flag state in slot 3 or slot 4 (RaptureActorUnbindClip
slot 3, `0x00A16150`, is empty). RaptureMovePosClip slot 4 only releases its
curve.

"Owner" below is the value at clip +0x24. Its virtual `+0x24` returns the
character listener, and its virtual `+0x0C` the effect listener. INFERRED: in a
cut these are RaptureCutCharacterListener (vtable `0x00FBE8BC`) and
CutEffectListener (vtable `0x00FBE71C`). "Cut object" below is the pointer at
+0x68 of the result of `0x00A20030` then `0x0060B360`. A clip that needs it
does nothing when the chain is null.

## RaptureActorUnbindClip

The record has no class fields. It names one actor by `u8(D+3)`.

Slot 1 (`0x0082E790`), STATIC:

1. Without the cut object it returns without the base begin.
2. A null bound actor (record slot 23) gives the base begin and phase 0.
3. A record whose class is not `ProxyActor` gives the base begin only.
4. When record slot 29 is true (bit 0 of actor record byte +0x20) and the
   [query word](cut-scheduler-clip-layout.md#actor-binding) has kind 2 and a
   nonnegative value, it takes the
   [constructed binding name](cut-proxy-actor-names.md) and calls
   `0x0061AF60`. That routine looks the name up through the object at +0x118 of
   the cut object and appends a found actor, once, to the list at +0x210
   (`0x0061A310`).
5. It runs the engine UnbindActorClip begin `0x00A161B0` and sets phase 0.

The update of the cut object walks the +0x210 list, removes each actor from
its +0x200 vector (`0x00616490`) and calls virtual `+0x08` of the +0x118
object on it (`0x0061742C..0x006175A2`). INFERRED: this destroys a cut-created
actor on a later update than the clip.

The engine begin `0x00A161B0` requires the record class `ProxyActor` and calls
character listener slot 4 (`0x00A07FF0`), which appends the actor record to
the list at `S+0x1B8`. The running-clip pass calls `0x00A1DE10` at
`0x00A1E2A7`. For each listed record that virtual `+0x00` of the object at
the pointer path `[[S+0x74]+4]+0x10` accepts (its name interface at record
+0x60 is the argument), it
calls slot 3 and slot 4 on every running clip of that actor and removes the
clip from the running list. It logs the format string at `0x01097950`, which
begins `UnbindActorClip:` and says in Japanese that the clip is force-ended.
The pass does not remove the record from `S+0x1B8`, and it does nothing when
that object pointer is null. `0x00A1EAC0`, called at `0x00A1F058` and
`0x00A1F129`, calls record virtual `+0x70` with the result of virtual `+0x60`
for each listed record and empties the list. INFERRED: those are scheduler stop
paths. The meaning of the accept test and of that record virtual is UNKNOWN.

## PhysicsEnableClip

The constructor `0x00DEF620` sets a legacy flag when the
[class key entry byte](cut-scheduler-clip-payloads.md#class-key-entry) is 1 or
less. The current form is:

| Offset | Width | Field |
| --- | --- | --- |
| `D+0x10` | u8 | entry count |
| `D+0x14` | | entries |
| entry +0 | s32 | blend time in ticks |
| entry +4 | u8 | L, the byte length of the name field |
| entry +5 | u8 | bit 0 enables, bit 1 is a second flag |
| entry +6 | u8 | mode |
| entry +7 | L bytes | NUL padded set name |

The next entry is at entry +7+L. Slot 29 (`0x00DEF760`) returns the record end
rounded up to 4. In the legacy form the whole byte +5 is the enable test, the
name starts at +6, the mode is 0, the second flag is 1 and the step stays 7+L.

Slot 1 (`0x00DEF680`) requires record slot 7 and calls character listener slot
32 once per entry with the clip, record, name, enable, blend time, mode and
second flag.

The base listener method `0x00A08A80` takes the record's bound actor, calls
its virtual `+0x12C` and then virtual `+0x40` of the result, and finds the
name through virtual `+0x0C` of that object. It replaces mode 0 with 1,
converts the blend time to seconds by 300000, and calls `0x00ACA250` when the
enable value is 1 and `0x00AC95D0` otherwise. A null virtual `+0x12C` result
returns silently. A null virtual `+0x40` result or a negative name index logs a
warning. It does not read the second flag. The object holds the actor's
named PHB groups, and the two calls switch one group on or off. They are
[chain groups](cloth-chain-dynamics.md#resource-and-reach) for secondary motion
and [IK groups](../actor/foot-placement-and-hip-ik.md#when-foot-fixation-runs)
such as `y_asi_l`.

The Rapture listener override `0x00832420` requires a CharaActor for which
`0x0065BB20` returns bit 1 of `actor+0x2830` set, and otherwise does nothing,
including for the authored name. The meaning of that bit is UNKNOWN. For an
actor
with `+0xE0 == 0x7FFFFFFF` and bit 4 of byte `+0x2B74`, it first applies the
same arguments to extra names. It then always applies the authored name.

| Authored name contains | Extra names | Suffixes |
| --- | --- | --- |
| `b_base_kami` | `b_hir_ke_%s` | `cf uf of cl ul ol cr ur or cb ub ob up si` (table `0x012CED74`) |
| `b_base_skirt`, `b_base_maedare` or `b_base_pch` | `b_base_pch_%s` | `f l r b` (table `0x012CED64`) |

OBSERVED: the key entry byte is 2 in all records, every record parses to its
exact length, and `D+0x11..D+0x13` are 0. Blend times are 0, 60000 and 100000.
Bit 0 is 0 in 8,961 entries and 1 in 592. Bit 1 is never set. The mode is 1 in
9,551 entries and 2 in 2. Names include `b_base_*`, `b_hir_ke_*`, `y_hara`,
`y_ude_r`, `y_ude_l`, `y_asi_r`, `y_asi_l`, `k0` and `t0`.

The meaning of the mode values and of the second flag is UNKNOWN.

## RaptureAutoWaveStartClip and RaptureAutoWaveEndClip

Each reads one `u32(D+0x10)`. Each requires record slot 7, casts the bound
actor to CharaActor, and acts only while CharaActor slot 154 returns 0. The
fields below are on the motion controller M at actor `+0x4C0`.

Start (`0x00825480`, `0x0065EB90`, `0x007A0C20`) stores `D+0x10 / 100.0` as a
float at `M+0x64` and 1 in the state byte at `M+0xA8`, whatever the previous
state. It starts no motion itself. OBSERVED:
the value is 50 in 903 records, 100 in 281, and 0, 10, 35, 70, 75 or 80 in the
rest.

A motion starts through `0x0065A690(actor, kind, argument)`. It needs
`M+0xA8` in 1 to 4, a kind below 4, and `0x007A0C90`, which accepts only from
state 1. It stores the name, sets state 2 and keeps its argument at `M+0x60`.
The kind selects a motion name:

| Kind | Name |
| ---: | --- |
| 0 | `cbna_add_all` |
| 1 | `cbna_add_rfix` |
| 2 | `cbna_add_lfix` |
| 3 | `cbna_add_lrfix` |

The found route to it is slot 1 of RaptureMccStopAndAutoWaveClip (vtable
`0x01036FFC`), which passes its `u32(D+0x10)` as the kind through `0x0065EC10`
(`0x0083213D`). The same method activates up to five
[IK groups](../actor/foot-placement-and-hip-ik.md#when-foot-fixation-runs) from
`D+0x14..D+0x24`. OBSERVED: that class name occurs inside `SEDBMCB` blocks of 984
files below `client/chara`, 890 under `pc` and 94 under `mon`. [ACB
and MCB container layouts](acb-mcb-container-layouts.md) gives the record
layout. INFERRED: the cut arms the wave, and the actor's
own motion then starts an additive hand or body layer.

The controller update `0x007AE010`, called at `0x007BF8A3`, advances the state.
State 2 runs `0x007AD620`, which requests the `mcb` and `mtb` resources of the
name and sets state 3. `0x007AD620` also sets bits `0x110` on the listed motion
entries (list at `M+0x08`) whose first dword equals `M+0x60` and gives their
handles weight 0.0. State 3 waits for the resources, then `0x007A0CD0` creates
the motion instance, passes the `M+0x64` value to its virtual `+0x88`, sets 1.0
through virtual `+0x40`, starts it and leaves state 4. State 5 subtracts the
update's float argument divided by 30.0 from `M+0x64`, passes the result to
virtual `+0x88`, and releases the instance with state 0 once the value is not
above 0. INFERRED: virtual `+0x88` is the layer strength, so state 5 is a fade
out. The time unit of the argument was not traced.

End (`0x008256B0`, `0x0065A5E0`) with a nonzero `D+0x10` calls `0x007AD310`,
the deferred release: state 1 returns to 0, state 3 releases its resources and
returns to 0, state 4 becomes 5, and states 2 and 5 are left unchanged. A zero
value calls `0x007AD430`, which releases at once and returns to state 0. Both
run nothing when the state is already 0, and both otherwise restore the weights
of the muted entries. In either case the end clip then looks up `y_hara`,
`y_ude_r`, `y_ude_l`, `y_asi_r` and `y_asi_l` in the PhysicsEnableClip object
and passes each found set to `0x00AC95D0` with 0.0 and mode 1, the disable call.
OBSERVED: the value is 1 in 703 records and 0 in 292.

## RaptureFootstepOnOffClip

Slot 1 (`0x0081C440`) stores `u8(D+0x14) != 0` in the byte at +0x4D8 of the cut
object (`0x0060ECA0`). It reads no actor. The object is constructed with 0
(`0x00619374`) and its begin routine writes 0 again (`0x00611D3B`).

The [footstep member](footstep-detector-and-ground-material.md) reads this byte
at `0x007D1023`. INFERRED (link: the pointer it follows from `C+0x118` is the
same cut object): while the byte is 0, an actor with `C+0xE0 == 0x7FFFFFFF`
(INFERRED: cut-created) makes neither a footstep sound nor a footstep visual on
the ordinary path. The test at `0x007D1155` branches to `0x007D11D3`, past both
sound calls (`0x007D11B5`, `0x007D11C0`) and the visual call `0x007D11CD`. No
read of the byte was found on the explicit trigger path of that page.

OBSERVED: `D+0x10` is 0 in all records. `D+0x14` is 1 in 826 and 0 in 153.

## RaptureCameraClipOnOffClip

Despite the name, the fields are two floats and not a switch. Slot 1
(`0x00819F30`) passes `f32(D+0x14)` and `f32(D+0x18)` to `0x00611A00`. They go
to the first [near and far clip](rotation-basis-and-camera-quake.md#near-and-far-clip)
pair, camera `+0x950C4` and `+0x950C8`, through `0x0060F1E0` and `0x0060F240`.
A value that is not at least 0.0 selects the cut object's saved value at +0x480
or +0x484. The begin routine captures those values
(`0x00611CE7..0x00611CF4`) and the end routine restores them
(`0x00611E94..0x00611EB3`). This is RaptureCameraNearFarClip selector 0 with
both values applied. What the pair controls is on
[near and far view range pairs](view-range-pairs.md).

OBSERVED: `D+0x10` is 0. The first float is 0.1, 0.2 or 0.25 in the common
pairs, so INFERRED near and far. The first ranges from -1.0 to 40.0 and the
second from -1.0 to 100000.0, so the restore route ships.

## RaptureMovePosClip

This clip moves, turns and scales the bound actor along one authored ratio
curve.

| Offset | Width | Field |
| --- | --- | --- |
| `+0x10` | u32 | end tick (slot 8) |
| `+0x14` | u16 | index into the scheduler `@FCURVE` resource |
| `+0x18` | 3 f32 | A, position |
| `+0x24` | 3 f32 | B, rotation in radians |
| `+0x30` | 3 f32 | C, scale |
| `+0x3C..+0x3E` | u8 each | apply position x, y, z |
| `+0x3F..+0x41` | u8 each | apply rotation x, y, z |
| `+0x42..+0x44` | u8 each | apply scale x, y, z |
| `+0x45` | u8 | A and B are absolute targets |
| `+0x46` | u8 | when `+0x45` is 0, A is relative to the actor's facing |
| `+0x47` | u8 | take rotation from the travel direction |
| `+0x48` | u8 | with `+0x47`, leave pitch alone |

Begin (`0x0082B590`, `0x0082A8D0`) opens the curve resource and takes channel
`tx` of its group `MoveRatio`. It requires record slot 7 and reads the actor's
position P, rotation R and scale Sc through character listener slots 12, 14
and 16. P and R are converted into scheduler space by the inverse of the origin
position `S+0x10` and rotation `S+0x20`. Then:

- Position delta: `A - P` with `+0x45`. Otherwise A, rotated first by the
  actor's current unconverted (world) rotation when `+0x46` is set.
- Rotation delta: `B - R` with `+0x45`, otherwise B. The difference is not
  wrapped to the shortest turn.
- Scale delta: always `C - Sc`.

Update (`0x0082B500`, `0x0082AF30`) evaluates the curve at the elapsed ticks
divided by the ticks per frame, as a float, giving r. Each enabled component is
`start + delta * r`. A disabled component keeps its starting value. With
`+0x47`, rotation y is `atan2(dx, dz)` of the position delta and, unless
`+0x48` is set, rotation x is `atan2(-dy, sqrt(dx*dx + dz*dz))`. When
`0x00A1C050` returns true for the actor, listener slot 18 converts the three
vectors back through the scheduler origin. Listener slots 13, 15 and 17 are
called only for a group with at least one enabled component. They call actor
virtuals `+0x74`, `+0x8C` and `+0x98` (CharaActor `0x0065B840`, `0x00A5F8C0`,
`0x00660CD0`). These are not the `0x0065E660` setters of
[SetPosClip](cut-scheduler-clip-payloads.md#setposclip).

Slot 3 (`0x0082A8A0`) adds nothing to the base end and slot 4 (`0x0082A750`)
releases the curve. No final target is written at the end. The last update
evaluates the curve at its elapsed value.

OBSERVED: all records are 0x4C bytes with key entry byte 1. `+0x45` is 1 in
every record, so the relative routes are STATIC only. `+0x47` and `+0x48` are 0
in every record. `+0x46` is 1 in 11 records, where it has no effect because
`+0x45` is set.

## StopSkipClip

The record has no class fields. Slot 1 (`0x00DF2690`) clears an update counter
at clip +0x38. When the [skip mode](cut-scheduler-clip-timing.md#skip-state)
`S+0xC8` is nonzero it writes 0 to it and calls slot 12 with 1. Slot 2
(`0x00DF26E0`) calls slot 12 with 0 once the counter is at least 1 and then
increments the counter. So a skip in progress ends at this clip, and the clip
holds the scheduler time until its second update. Without a skip it ends like a
zero-length clip. A later skip request is accepted again.

OBSERVED: 33 records in 18 schedulers, all 0x10 bytes.

## RaptureEffectEndClip

| Offset | Width | Field |
| --- | --- | --- |
| `+0x10` | s16 | count |
| `+0x14` | s16 each | [clip list indexes](cut-scheduler-clip-timing.md#clip-index-word) |

Slot 1 (`0x00821530`) looks up each index through `0x00A1FFB0`. A missing clip
logs a warning. A clip whose class name is `ActionClip` gets virtual `+0xC8`.
It does not end that ActionClip and sets no phase.

On RaptureActionClip (vtable `0x01033BEC`) that virtual is `0x0082FD20`. When
byte +0x40 is set and the child scheduler exists, it walks the child's clips.
For each one in state 2, not aborted, with class name `EffectClip` and a
nonzero dword at +0x40, it calls effect listener slot 8 (`0x00A06650`), which
calls virtual `+0x38` of that object with 1. INFERRED: this stops the effects
that the listed ActionClip's child scheduler is playing.

OBSERVED: 85 records hold one index and one holds three. All 88 indexes name
an ActionClip.
