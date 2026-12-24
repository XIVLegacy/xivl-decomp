# Cut scheduler equipment and weapon clips

This page records how the retail 1.23b client reads seven clip classes of an
embedded `SEDBSCB` scheduler that act on the weapon controller of a cut actor:
RaptureEquipShowHideClip, RaptureEquipScaleClip,
RaptureEquipConstrainClip, RaptureEquipUnconstrainClip,
RaptureWeaponAutoConstClip, RaptureWeaponAutoScaleClip and
RaptureWeaponAnimationClip. D is the serialized clip record of the
[clip layout](cut-scheduler-clip-layout.md#clip-records), offsets are relative
to D unless a row says otherwise, and values are little-endian. The "equip" in
these names is a weapon controller slot, not an armour slot.

## Evidence

Executable: retail 1.23b `ffxivgame.exe`, size `15996808` bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. All native addresses are VA. Instructions were read with GNU
objdump `2.46.1` (Intel syntax). Vtable cells, strings and constants were read
from the file with Python `3.14` `struct`, and vtable cells were also compared
with `config/ffxivgame.vtable_slots.jsonl`. Claims are STATIC unless labelled.
No client execution was observed.

OBSERVED values come from parsing every `SEDB` `scb` scheduler below the
installed `client/cut` tree with `tools/scb_clip_scheduler.py`. In that tree
every record of the seven classes belongs to an actor of class ProxyActor.

## Entry points

Each class overrides slot 1, the begin method. Slots 3 and 4, the end methods,
and slot 8, the end tick, are the base methods, so every clip has a duration of
0 ([timing](cut-scheduler-clip-timing.md#clip-start-and-end)). Slot 2 is
`0x00A20F90` or a jump to it. Slot 30 is `0x00B73290`, which returns true. No
method of these classes restores what slot 1 changed.

| Class | Primary vtable | Slot 1 | Record bytes (OBSERVED) | Key entry byte (OBSERVED) |
| --- | --- | --- | --- | --- |
| RaptureEquipShowHideClip | `0x00FFF90C` | `0x008157A0` | 28 | 0 |
| RaptureEquipScaleClip | `0x01000364` | `0x00815AE0` | 36 | 1 |
| RaptureEquipConstrainClip | `0x00FFE45C` | `0x00815220` | 80 to 100 | 2 |
| RaptureEquipUnconstrainClip | `0x00FFEEB4` | `0x00815540` | 24 | 0 |
| RaptureWeaponAutoConstClip | `0x010267E4` | `0x008277E0` | 24 | 0 |
| RaptureWeaponAutoScaleClip | `0x0102723C` | `0x00827A30` | 28 | 0 |
| RaptureWeaponAnimationClip | `0x01027C94` | `0x00827C80` | 60 | 1 |

## Actor and receiver

Each slot 1 calls the base begin `0x00A20F30`, resolves the actor record with
`u8(D+3)`, requires record slot 7 to be true and casts the record slot 23
result from IActor to CharaActor. The gates before that differ.

| Class | RaptureActor cast (`0x0060B360`) of the context object | RaptureActor `+0x68` nonzero |
| --- | --- | --- |
| ShowHide, Unconstrain | required | required |
| Constrain, AutoConst, AutoScale, Animation | required | not tested |
| Scale | not tested | not tested |

All except Scale then call a method of the pointer at `actor+0x9C` when it is
nonzero. `0x0065F979..0x0065F97F` stores `actor+0x11B4` there, and
`0x0065F389` installs vtable `0x00FC0B44` at `actor+0x11B4`, whose RTTI name is
CharaActorClipListener. Scale computes `actor+0x11B4` itself. Every listener
method used here returns without effect when the actor's virtual `+0x268` is
nonzero. For CharaActor that is `0x00669650`
([bit 6 test](../net/target-cycle-and-pick.md)).

| Class | Listener byte offset | Method | Controller call, with `K = actor+0x1960` |
| --- | ---: | --- | --- |
| AutoConst | `+0x10` | `0x0065E1E0` | `0x008466E0(slot, flag)` |
| Constrain | `+0x14` | `0x0065E190` | `0x0065BC40`, then `0x00846630(slot, name, position, rotation, scale, bit, 1)` |
| Unconstrain | `+0x18` | `0x0065E220` | `0x00846720(slot)` |
| Animation | `+0x1C` | `0x0065E250` | `0x00847AE0(slot, name, D+0x38, D+0x34, rate)` |
| AutoScale | `+0x24` | `0x0065E2A0` | `0x008472A0(slot, flag, frames)` |
| ShowHide | `+0x28` | `0x0065E2E0` | `0x008468F0(slot, visible)` |
| Scale | `+0x2C` | `0x00662AE0` | `0x00661640`, then `0x00846870(slot, vector, frames, bit)` |

The controller setters ignore a slot of 9 or more. They write the entry
`E = K + 0x50 + slot * 0xD0` of the
[weapon slot page](../actor/weapon-slot-attach-and-sheathe.md).

## Payloads

All unlisted bytes from `+0x10` were not read by slot 1.

| Class | Offset | Width | Meaning |
| --- | --- | ---: | --- |
| ShowHide | `+0x14` | 4 | Slot |
| ShowHide | `+0x18` | 1 | Visible when nonzero |
| Unconstrain | `+0x14` | 4 | Slot |
| AutoConst | `+0x10` | 4 | Flag, bit 0 used |
| AutoConst | `+0x14` | 4 | Slot |
| AutoScale | `+0x10` | 4 | Flag, selects the attach record |
| AutoScale | `+0x14` | 4 | Slot |
| AutoScale | `+0x18` | 4 | Blend length in frames, signed |
| Scale | `+0x14` | 4 | Slot |
| Scale | `+0x18` | 4 | `f32` factor, used as (f, f, f, 1.0) |
| Scale, key byte 0 | `+0x1C` | 4 | Blend length in frames. The extra bit is 0 |
| Scale, key byte 1 | `+0x1C` | 1 | The extra bit, `!= 0` |
| Scale, key byte 1 | `+0x20` | 4 | Blend length in frames |
| Animation | `+0x10` | 4 | Slot |
| Animation | `+0x14` | 32 | NUL padded animation name |
| Animation | `+0x34` | 4 | Integer, converted to float by the consumer |
| Animation | `+0x38` | 4 | Passed on and not read by the consumer |

Scale with another key entry byte returns after the cast
(`0x00815B3B..0x00815B70`).

### Constrain record

| Offset | Width | Meaning |
| --- | ---: | --- |
| `+0x14` | 4 | Slot |
| `+0x18` | 12 | Position vector, stored at `E+0x20` |
| `+0x24` | 12 | Rotation vector, stored at `E+0x30`. INFERRED radians from the values |
| `+0x30` | 12 | Scale vector, target at `E+0x40` |
| `+0x3D` | 1 | Drawn flag, read only when the key entry byte is 2 or more, else 0. Bit 13 receives its inverse |
| `+0x40` | 4 | `n1`, byte length of the first string field |
| `+0x44` | `n1` | First string |
| `+0x44+n1` | 4 | Byte length of the second string field |
| `+0x48+n1` | variable | Second string, the joint name. 16 bytes are copied |

Slot 1 passes the second string and not the first to the listener
(`0x00815351..0x00815361`). Its last argument is 1 when the byte at `+0x3D`
is zero and 0 otherwise (`0x00815329..0x00815341`). `0x0065BC40` passes that
value on as the bit 13 argument of `0x00846630`, with the save argument set
to 1. Bit 13 is therefore set when `+0x3D` is zero.

`0x00846630` stores the name, position and rotation, sets the pending attach
value 3, writes the bit and sets bit 12. For the attach blend it writes the
record scale to the target `E+0x40` when bit 18 is clear, then (save argument
1) copies `E+0x40` to the from value `E+0x50` and writes the record scale to
`E+0x40` again. With bit 18 clear, from and target are both the record scale.
With bit 18 set, from is the old target. It leaves the blend length and
elapsed values unchanged (`0x00846685..0x008466AA`).

### Observed values

- ShowHide: slots 0 to 5, mostly 0 and 1. `+0x18` is 0 in 1,115 records and 1
  in 393. `+0x10` is 0.
- AutoConst: slots 0, 1 and 5. Flags 0 and 1.
- AutoScale: slots 0, 1 and 5. Flags 0 and 1. Every blend length is 0.
- Scale: all 44 records use key byte 1. Slots 0, 1 and 4. The blend length is 1
  in 42 records and 0 in 2.
- Unconstrain: the three records name slot 0.
- Constrain: the first string is empty, `EID_R_HAND`, `EID_HEIGHT` or
  `EID_WAIST`. The second is a joint name such as `n_buki_r` or `n_buki_l`, or
  empty. `+0x3D` is 1 in 225 records and 0 in 80. All six records naming
  `j_buki_sebo_r` carry 0, and 150 of the 209 records naming `n_buki_r` on slot
  0 carry 1. INFERRED from this and the bit 13 reading below: 1 means drawn and
  0 means sheathed. The scale vector is (1, 1, 1) in every record.
- Animation: names are `cbnw_id0`, `cbbw_id0` (some with one trailing space) and
  `cblw_id0_p_1`. `+0x34` is 0, 15 or 20. `+0x38` is 0 or 2.

## Controller effects

The per-frame method is CharaWeaponController slot 2, `0x00847BE0`, called with
the actor's frame delta by CharaActor slot 142 (`0x00668102..0x0066811A`). The
delta unit is the nominal 1/30 second frame of
[turn and chase](../actor/chara-turn-chase.md#delta-unit), so the blend lengths
above are frames and not scheduler ticks.

The setters only record state, except that AutoScale reads the attach record
when it runs. The per-slot pass acts on a slot only when the
entry has a weapon model at `E+0x08` whose virtual `+0x290` is true
(`0x0084810F..0x00848135`), so a change made while the model loads applies
later.

### Visibility

`0x008468F0` copies the visible byte to bit 14 of `E+0x0C`. The entry reset
`0x008475B0` sets bit 14. Controller slot 3, `0x008463F0`, gives each loaded
model virtual `+0xA8` the value "bit 14 set and actor virtual `+0xAC` true".
The caller of slot 3 was not traced.

### Attach state

Bits 3 to 6 of `E+0x0C` hold a pending attach operation, which `0x00847330`
consumes. It clears the value only after the operation succeeds. A failed
`+0x258` test, attach lookup or joint index test leaves it pending for the
next update.

| Value | Set by | Effect on the next update |
| ---: | --- | --- |
| 1 | Unconstrain, `0x00846720` | Calls `0x008A5380` on the model, which releases the constraint (INFERRED), then clears the value. |
| 2 | AutoConst, `0x008466E0` | Looks up the attach record of the slot for bit 13. A joint index below 15 loads the joint name from the table at `0x012D0F80`, the record offsets and, unless bit 18 is set, the record scale into `E+0x40`. It then clears bit 12 and continues as value 3. |
| 3 | Constrain, `0x00846630`, or value 2 | Applies the joint name, position and rotation with `0x008A52C0`, then clears the value. |

Values 1 and 3 also require actor virtual `+0x258` to be nonzero. The attach
lookup `0x00847210` requires it too, with a nonzero `actor+0x2B0C` and a
nonempty slot tag. In value 3, when bit 12 is set or the slot tag
is `tbl`, the attach record scale for (slot, bit 13) is first written to
`E+0x50`. A Constrain record sets bit 12, so for it a successful lookup
replaces the displayed attach scale with the attach record's scale.
`0x008466E0` sets bit 12 too, but value 2 clears it before value 3 runs.

AutoConst writes bit 0 of its flag to bit 13, and Constrain writes the inverse
of its `+0x3D` byte. The
[weapon slot page](../actor/weapon-slot-attach-and-sheathe.md#flag-bit-13-and-its-writers)
reads bit 13 as sheathed (INFERRED there).

### Scale

The entry holds two independent blends.

| Blend | From | Target | Length | Elapsed | Writers here |
| --- | --- | --- | --- | --- | --- |
| Attach | `E+0x50` | `E+0x40` | `E+0x60` | `E+0x64` | AutoScale, Constrain, attach lookup |
| Clip | `E+0x80` | `E+0x70` | `E+0x90` | `E+0x94` | Scale |

`0x008472A0` looks up the attach record for (slot, flag). The lookup takes a
hand index of the slot from `0x008464F0`: 1 for slots 1, 6 and 8, 2 for slot 2,
3 for slot 3 and 0 otherwise. On success it writes
(s, s, s, 0) from the record scale to `E+0x40`. A failed lookup leaves the
target unchanged. Either way it sets length and elapsed to 0, then sets the
length when `frames > 0`, else copies target to from. It does not change bit 13.

`0x00846870` moves the old clip target to from, stores the new vector as target,
sets bit 15 of `E+0x0C` to the extra bit and sets elapsed to 0. A positive
length is stored. Otherwise the from value is also the new target. A retarget
during a blend therefore starts from the previous target, not from the value on
screen.

For each blend, `0x00848276..0x00848368` computes the value as
`from + (to - from) * elapsed / length` while the length is positive, else
`from`. It then adds the delta to elapsed, and when elapsed reaches the length
it copies the target to from and zeroes both counters. The model receives, through
`0x008A5530`, the componentwise product of the clip value, the attach value and
the [hide gate](../actor/weapon-slot-attach-and-sheathe.md#hide-gate) factor.
A running attach blend also sets bit 18. While it is set, pending value 2 does
not overwrite `E+0x40`, and Constrain takes its from value from the old target
as described above. Controller initialization `0x00847160` clears bit 18 with
the mask `0xFFFBCF87`. No other clear was found in
`0x00846000..0x0084A000`.

`0x00847160` also sets the from and target of both blends of all nine slots to
(1, 1, 1, 0) and the lengths and elapsed values to 0. The same per-frame method
has a further writer of the attach blend of slots 7 and 8
(`0x00848148..0x00848269`), which was not traced.

`0x00848405` passes bit 15 to `0x008A5520`, which changes the low two bits of a
word of the model's `+0x1B0` member. Their meaning was not traced. Actor setup
`0x00664890` calls `0x00846870` with (1, 1, 1, 1), length 0 and extra bit 1,
then `0x008466E0` with flag 1, for slots 0 to 6 only
(`0x00664B4A..0x00664B75`). Those slots start with bit 13 set and pending
value 2.

### Weapon animation

The slot 1 rate is 1.0, or the value of virtual `+0x44` of the context object at
`ctx+8` when that pointer is nonzero, multiplied by a manager float when
present (`0x00827D04..0x00827D59`). `0x00847AE0` copies the name with a size of
16 and appends a request to a queue at `E+0x9C`. `0x00847760` handles the front
request when all nine slots pass the load test `0x00846540`, the slot's
throttle `u16(E+0xC4)` is 0 and the model is loaded. After an attempt it sets the
throttle to 16 and it counts down by one per call, so a slot attempts at most one
request per 17 calls. The calls come from the per-frame method (`0x00847FD3`,
loaded models only) and from each append (`0x00847B48`). Past the nine-slot
test, a slot with `E+0x00` zero and either no model or `E+0x04` zero has its
queue cleared. A failed start keeps the request.

`0x00846750` rejects an empty name, which then stays at the front of the queue,
and turns the first `_ch_` in a name into `_`. `0x008A6490` requires model virtual `+0x268` zero and virtual `+0x134`
nonzero. It looks up the name in the model's own resources as `mcb` and as
`mtb`, and queues playback only when both exist. A missing resource still
consumes the request. The fourth character of the name picks the model's queue.

| `name[3]` | Queue | Request flag byte |
| --- | ---: | ---: |
| `g`, `w` | 0 | 0 |
| `o`, `q` | 1 | 1 |
| `d` | 1 | 0 |
| other | 2 | 0 |

The request carries the two resources, `+0x34` as a float and the rate.
INFERRED: `+0x34` is a transition length. Every installed name has `w` as its
fourth character and so uses queue 0.

## Unknowns

- What actor virtual `+0x258` and `+0xAC` test.
- Whether the resource lookup matches the installed names that carry a trailing
  space.
- The meaning of the extra bit of Scale and of the flag byte of the animation
  queues.
- The units and use of the animation request value from `+0x34`.
- Whether the end of a cut resets the controller of an actor it did not create.
