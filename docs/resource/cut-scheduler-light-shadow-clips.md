# Cut scheduler light and shadow clips

This page records how the retail 1.23b client reads and runs five clip classes
of an embedded `SEDBSCB` scheduler: LightAddClip, ShadowOnOffClip, ShadowClip,
ShadowDirectionClip and RaptureLightActorClip. The
[clip layout](cut-scheduler-clip-layout.md#clip-records) owns the record frame
and the [clip timing page](cut-scheduler-clip-timing.md) owns the tick unit and
the scheduler tick. D is the serialized clip record and offsets are relative to
D. All values are little-endian. S is the scheduler object.

## Evidence

Addresses are VAs in retail 1.23b `ffxivgame.exe`, PE32 x86, image base
`0x00400000`, 15,996,808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
The listings are GNU objdump 2.46.1 disassembly of that file. The vtable
catalog `config/ffxivgame.vtable_slots.jsonl` named the tables. These are
static observations without target execution.

STATIC means the cited instructions or tables show it. INFERRED means a name or
role fits the static facts and the install data but no instruction names it.
OBSERVED means a count or range over the `client/cut` tree of one install,
walked with `tools/scb_clip_scheduler.py`. UNKNOWN means the path was not
followed.

## Registration and objects

STATIC. The base registrar `0x00a4c2a0` inserts four of the keys. The Rapture
group of `0x00635760` erases `ShadowOnOffClip` (`0x00636deb`) and inserts its
own factory for it (`0x00636e19`), and repeats this for a second registry
(`0x006374b8`, `0x006374df`). It inserts `RaptureLightActorClip` at
`0x006369ad`. So a cut builds the Rapture class for `ShadowOnOffClip`.

| Key | Factory | Object built | Primary vtable | Slot 1 | Slot 2 | Slot 8 |
| --- | --- | --- | --- | --- | --- | --- |
| LightAddClip | `0x00a4e2f0` | Plugins LightAddClip | `0x01135a84` | `0x00decef0` | `0x00decae0` | `0x00decad0` |
| ShadowClip | `0x00a4ed00` | Plugins ShadowClip | `0x0113783c` | `0x00df1d20` | `0x00df1990` | `0x00df1270` |
| ShadowDirectionClip | `0x00a4ed70` | Plugins ShadowDirectionClip | `0x011379bc` | `0x00df22a0` | `0x00df2220` | `0x00df2020` |
| ShadowOnOffClip | `0x0063c3c0` | RaptureCharaShadowOnOffClip | `0x01035b24` | `0x00831c20` | `0x00a20f90` | `0x00a21080` |
| RaptureLightActorClip | `0x0063bac0` | RaptureLightActorClip | `0x0102c094` | `0x00829460` | `0x00a20f90` | `0x00a21080` |

The base class of the replaced key, Plugins ShadowOnOffClip (`0x01137b3c`, slot
1 `0x00df2520`), reads the same four bytes and calls listener slots 26 to 29
with them.

## Listeners

STATIC. Each clip reaches the game through the listener holder at clip +0x24.
The cut player builds that holder at `0x006357e7..0x0063585b` from the listener
instances that `0x0063e310` constructs.

| Holder slot | Listener | Table | Used by |
| ---: | --- | --- | --- |
| 2 (`+0x08`) | CutDrawEnvListener | `0x00fbe704` | LightAddClip |
| 4 (`+0x10`) | RaptureCutLightEnvListener | `0x00fbea98` | LightAddClip |
| 5 (`+0x14`) | RaptureCutLightListener | `0x00fbea54` | LightAddClip |
| 6 (`+0x18`) | RaptureCutPostEffectListener | `0x00fbe974` | ShadowClip, ShadowDirectionClip |
| 9 (`+0x24`) | RaptureCutCharacterListener | `0x00fbe8bc` | LightAddClip type 3 |

## Ends

| Class | Slot 8, the end tick |
| --- | --- |
| LightAddClip | `u32(D+0x10)` plus the low dword of clip +0x60 |
| ShadowClip, ShadowDirectionClip | `u32(D+0x10)` |
| ShadowOnOffClip, RaptureLightActorClip | the start tick `u32(D+4)` |

LightAddClip slot 1 stores the 64 bit word S+0xa0 at clip +0x58 and slot 2
stores its change since then at clip +0x60 (`0x00decf3a..0x00decf57`,
`0x00decaf8..0x00decb10`). This is the word that
[LocalCameraClip](cut-scheduler-clip-timing.md#clip-start-and-end) adds to its
end.

## ShadowClip

STATIC. ShadowClip overrides the depth buffer shadow settings. Slot 1 copies
bits 0 to 21 of `u32(D+0x14)` to clip +0x38. It asks the post effect listener
for its settings block (listener slot 18, `0x0063e930`, which returns
`u32(listener+4)+0x530`), copies the 0x71 byte block, overwrites the flagged
fields and writes the block back (listener slot 19, `0x0063ee40`). Slot 19
stores the block, applies it with settings mask `0x40` and also copies it to a second settings record of the cut scene (`0x0060e340`). The
apply takes the listener's whole shadow range, not only the flagged fields, so a
field that no clip has written applies with the value the listener block holds. The block is the
`+0x530..+0x5A0` range of the settings object that the
[projection shadow map page](projection-shadow-map.md#settings-reset-and-apply)
describes, so the `S` column below is an offset in that object.

Slot 1 selects the record form from byte +4 of the class key entry at clip
+0x18 (`0x00df1f1d..0x00df1f46`): 3 or more calls `0x00df1a00`, 2 calls
`0x00df16d0` and lower values call `0x00df1440`. OBSERVED: every ShadowClip
record has key byte 3, so the table below is the `0x00df1a00` form. The other
two forms read different offsets and were not tabulated.

| Flag bit | Source | Block | S | Meaning | Default |
| ---: | --- | ---: | --- | --- | --- |
| 0 or 3 | the bit itself | `0x00` | `0x530` | enable is bit 0 OR bit 3 | 1 |
| 1 | the bit itself | none | none | curve mode | |
| 2 | the bit itself | `0x01` | `0x531` | byte, no traced reader | |
| 3 | the bit itself | `0x70` | `0x5A0` | byte, no traced reader | |
| 4 to 7 | `f32` at `+0x48`, `+0x4c`, `+0x50`, `+0x54` | `0x50..0x5c` | `0x580` | shadow colour r, g, b, a | 0.5, 0.5, 0.5, 0.7 |
| 8 | `f32(D+0x58)` | `0x04` | `0x534` | bias factor | 0.002 |
| 9 to 12 | `f32` at `+0x18`, `+0x1c`, `+0x20`, `+0x24` | `0x60..0x6c` | `0x590..0x59C` | first split and three more words | 12, 0, 0 |
| 13 | `f32(D+0x28)` | `0x0c` | `0x53C` | slope | 1.0 |
| 14 | `f32(D+0x2c)` | `0x10` | `0x540` | cascade 0 focus fraction | 0.2 |
| 15 | `f32(D+0x30)` | `0x18` | `0x548` | fade range | 16 |
| 16 | `f32(D+0x34)` | `0x1c` | `0x54C` | not decoded | 10 |
| 17 | `f32(D+0x38)` | `0x20` | `0x550` | not decoded | 12 |
| 18 | `f32(D+0x3c)` | `0x24` | `0x554` | offset radius | 0.5 |
| 19 | `f32(D+0x40)` | `0x14` | `0x544` | cascade 1 focus fraction | 0.2 |
| 20 | `f32(D+0x44)` | `0x28` | `0x558` | first near distance override | -1.0 |
| 21 | `f32(D+0x5c)` | `0x2c` | `0x55C` | not decoded | 1.0 |

A field whose bit is clear keeps the value that the listener block held. Bit 21
is the exception in the constant form: a clear bit writes 1.0
(`0x00df1cbf..0x00df1cd5`).

In curve mode (bit 1) the record fields of bits 4 to 8 are not read. `u16(D+0x48)`
is an index into the scheduler's `@FCURVE` table (`0x00a20090`). Slot 1 loads
that container, finds its `DepthBufferShadow` node and takes five channels.
`ty`, `tz`, `rx` and `ry` drive colour r, g, b and a, and `tx` drives the bias
factor, each only when its flag bit is set (`0x00df1b4a..0x00df1c59`,
channel name pointers at `0x01097e24`). Slot 1 writes the constant fields 9 to
20 and leaves bit 21 and the curve fields alone. Slot 2 evaluates the channels
at frame = elapsed ticks / ticks per frame and writes the block again on every
update (`0x00df1990`, `0x00df1350`).

No ShadowClip method restores the previous block. Slot 3 is the base method and
slot 4 `0x00df1290` only releases the curve.

OBSERVED: 1,116 records, 1,098 of 0x60 bytes and 18 of 0x4c bytes. The 0x4c
records are the curve mode records (flags `0x3ffff3`) and have an end above the
start. The other records end at their start tick. Flags are `0x3ffff1` in 1,089 records, `0x3ffff3` in the 18 curve records,
`0x3ffff0`, which turns the shadow off, in 3, and one of five other values in
the remaining 6. The fade range is 0.0 in 365 constant records. In the constant form
`+0x20` is 50.0 and `+0x24` is 0.0 in every record, colour components are
within 0 to 0.71 with alpha within 0 to 1, and the bias lies within 0.0003 to
0.4. All 18 curve indices name an `FCurveNNNN.fcr` entry with a
`DepthBufferShadow` node.

## ShadowDirectionClip

STATIC. ShadowDirectionClip fixes the direction of the shadow light in the same
block. Flag bits are those of `u32(D+0x14)`.

| Flag bit | Use |
| ---: | --- |
| 0 | Written to block `+0x02`, S `0x532`. |
| 1 | Curve mode. Has an effect only when bit 0 is set. |
| 2, 3, 4 | Direction x, y, z come from `f32` at `+0x18`, `+0x1c`, `+0x20`, or from curve channels `tx`, `ty`, `tz`. Block `+0x30..+0x38`, S `0x560`. |
| 5 | Stored at clip +0x3d. The fourth channel `rx` is loaded in curve mode but never evaluated. |

The settings apply sends S `0x532` to context byte `+0x684` (`0x00a58ba0` to
`0x00c47e00`) and S `0x560` to context `+0x664` (`0x00a58b20` to `0x00c47e10`).
The [shadow transform](projection-shadow-map.md#shadow-transform-update) uses
`+0x664` as the light direction while `+0x684` is set. Its light eye is the
bounds centre plus radius times that vector, so the vector points from the
scene toward the light.

Slot 1 reads the current block and writes it back with block `+0x02` set to
bit 0. With bit 0 clear no direction field is read, so the clip releases the
fixed direction. In curve mode `u16(D+0x18)` is the `@FCURVE` index, the node
name is `ShadowDirection` (`0x01137a64`), and slot 2 evaluates the channels at
the elapsed frame (`0x00df2220`, `0x00df2160`). Slot 1 does not change the
direction before the first evaluation.

Slot 3 `0x00df20f0` writes block `+0x02` as 0 only when bits 0 and 1 are both
set. A constant direction therefore stays after its clip ends.

OBSERVED: 643 records. 601 are 0x28 bytes with flags `0x3d` (600) or `0x3c`
(1), and all end at their start tick. 42 are 0x1c bytes with flags `0x3f` and
end above the start. The constant vectors with bit 0 set have length 1.0 in 598
records. All 42 curve indices name an entry with a `ShadowDirection` node.

## ShadowOnOffClip

STATIC. Slot 1 `0x00831c20` resolves the actor record with `u8(D+3)`, requires
its slot 7 to be true and casts its slot 23 result to CharaActor. It then calls
four helpers, `0x0065eea0`, `0x0065eed0`, `0x0065ef00` and `0x0065ef30`, with
the four bytes as booleans (nonzero is true). Each helper does nothing when the
actor's virtual `+0x268` returns nonzero. Otherwise it calls a CharaActor
virtual that stores one bit of the byte at actor+0x2AE0, the
[chara shadow helper](projection-shadow-map.md#chara-helper-initialization-and-activation).
The record has no restore and no end method.

| Offset | CharaActor slot | Helper bit | Effect |
| --- | --- | ---: | --- |
| `0x10` | 124, `0x0065b730` | `0x02` | stored, no forwarding reader traced |
| `0x11` | 125, `0x0065b750` | `0x04` | stored, no forwarding reader traced |
| `0x12` | 128, `0x0065b770` | `0x08` | main light shadow caster candidate |
| `0x13` | 130, `0x0065b790` | `0x10` | drawable bit `0x20` candidate |

The helper update `0x007d1980` runs only while helper bit `0x01` is set. It
requests drawable bit `0x10`, the
[caster bit](projection-shadow-map.md#caster-selection), from helper bit `0x08`
after its own gates, and drawable bit `0x20` from helper bit `0x10` without
them. The update does not read helper bits `0x02` and `0x04`. Whether another
reader exists is UNKNOWN. The actor setup of the same helper writes these bits
again, so a clip value holds until the next setup, reset or clip.

OBSERVED: all 1,135 records are 0x14 bytes. The four bytes are `00 00 01 01` in
796, `00 00 00 00` in 164, `00 00 01 00` in 92, `01 00 01 00` in 55 and other
values in 28.

## RaptureLightActorClip

STATIC. Slot 1 `0x00829460` resolves a CharaActor as above. A flag is
`u8(D+0x14) != 0` when key entry byte +4 is 0, and false otherwise
(`0x008294ca..0x008294df`). `0x0065ecd0` writes the flag to bit 1 of the dword
at actor+0x2B74, under the virtual `+0x268` guard. Slot 1 then reads the object M at `+0x68` of the cut scene object and takes the
character controller C from CharaActor slot 76 (`+0x130`, which returns actor
`+0x18`). It passes one byte of M to `0x0061ea10`, which writes it to bit 1 of
`C+0x58` and calls `0x007d81e0` when that bit changed. The byte is `M+0x4c4`
when actor+0x2B74 bit 1 is set or `u32(u32(actor+0x2B5C)+0x54)` is not 3, and
`M+0x4c5` otherwise (`0x0061d500`, `0x0061d520`). The value 3 is the
[bgobj category](../actor/appearance-path-decoder.md). The constructor of M sets
both bytes to 1 (`0x0061934a`, `0x00619351`). Setters `0x00614490` and
`0x0061b3d0` change them.

The [controller installation](chara-engine-samplers-and-light-inputs.md#conditional-character-controller-installation-v-unless-marked)
describes what bit 1 (mask 2) of `C+0x58` does to the model's light source.
The two groups and the clip that switches them are under
[Cut overrides](chara-engine-samplers-and-light-inputs.md#cut-overrides).

STATIC. Flag 1 moves a category 3 actor from the BG object group to the
character group, and flag 0 moves it back. An actor of another category stays in
the character group. The move applies the new group's light value at once, but
not its DrawEnv value. It also makes the actor take cut lights of type 2 instead
of type 1, by the [light byte](cut-light-set-and-motion.md#light-byte-0xf9)
filter. The clip has no end action, so the move lasts until another such clip or
the actor's removal.

OBSERVED: all 32 records are 0x18 bytes with `+0x10..+0x13` zero,
`u8(D+0x14)` = 1 and key byte 0, so none moves an actor back. They are in 10
cuts:

| Cut | Records | Block | Start in the block |
| --- | ---: | ---: | --- |
| `gc010740` | 1 | 50 | 0.03 s |
| `man0g020` | 5 | 1 | 0.13 s |
| `man0l010` | 2 | 1, 5 | 0.17 s, 4.97 s |
| `man0l020` | 1 | 1 | 0.17 s |
| `man0l030` | 1 | 1 | 0.17 s |
| `man0l040` | 1 | 1 | 0.30 s |
| `man0u010` | 2 | 1 | 0.37 s |
| `man2g000` | 12 | 1 | 0.30 s in 11, 0.40 s in 1 |
| `man2l030` | 6 | 1 | 0.13 s |
| `sum6w020` | 1 | 50 | 0.03 s |

## LightAddClip

STATIC. LightAddClip adds an authored light set to the scene and plays a motion
on it.

| Offset | Width | Field |
| --- | ---: | --- |
| `0x10` | 4 | end tick before the hold change |
| `0x14` | 4 | `u32` attach type, 0 to 3 |
| `0x18` | 2 | `u16` pair index n |
| `0x1a` | 1 | flags |
| `0x1b` | 1 | actor ordinal for type 3, `0xff` for none |

The scheduler table at `u32(S+0x50)+0x28` (`0x00a1caa0`) holds the pair.
Entry 2n is the light resource and entry 2n+1 is its motion (`0x00a200b0`,
`0x00a200d0`, `0x00a220a0`). An entry is a 16 byte name, a `u32` size at
`+0x10` and the data at `+0x20`. The error branch for a bad index cannot be
reached, because it tests the sign of a zero extended 16 bit value.

Slot 1 does the following in order.

1. Records the S+0xa0 word and resolves the actor record with `u8(D+3)`. When
   the light listener or the character listener is null, it sets the abort bit
   (slot 18) and stops.
2. Loads entry 2n and creates a named resource from it, then loads entry 2n+1
   as an `mtb` object.
3. Creates a scene light named `LightAddClip%d` with `s16(D+0x0c)` from the
   resource (light listener slot 2, `0x008325e0`), then calls the light's
   virtual `+0xa8` with 0 (listener slot 4).
4. Adds the motion to the light's animation controller and passes bit 1 of
   `u8(D+0x1a)` to it (listener slot 6, `0x00a06a20`).
5. Sets the transform from S+0x20, S+0x10 and the scale (1, 1, 1, 1) (listener
   slot 12, `0x00832870`). S+0x20 is the
   [stage origin](cut-background-setup-inputs.md) INFERRED on that page.
6. Calls motion methods `+0x20` and `+0x04` with 0.0, then `+0x0c` to start it.
7. When the motion handle is valid and bit 0 of `u8(D+0x1a)` is clear, adds one
   to four global counters (`0x01374c60`, `0x01374c68`, `0x01374c6c`,
   `0x01374e74`) and calls `0x00c24030(0)` (`0x00ded2df`), which lowers the
   renderer count at `+0x950d8`.
8. Takes the light node through the light's virtual (listener slot 5), sets the
   abort bit when it is null, and attaches the node by type.

| Type | Attach | Light byte `+0xf9` |
| ---: | --- | --- |
| 0 | scene light environment, bucket 1 | unchanged |
| 1 | scene light environment, bucket 1 | 2 |
| 2 | scene light environment, bucket 1 | 1 |
| 3 | actor `u8(D+0x1b)` only, bucket 1; skipped for `0xff` | 1, or 2 as below |

Types 0 to 2 go through the light environment listener (`0x00a06870`), which
adds each light of the node with `0x00c32840`. Type 3 goes through character
listener slot 24 (`0x00832380`, `0x00662080`). It adds the lights to the light
set of the actor's drawable and to nine part records at actor+0x1960. The byte is 2 when bit 1 of actor+0x2B74 is clear and
`u32(u32(actor+0x2B5C)+0x54)` is 3. The method does nothing when the actor's
virtual `+0x268` returns nonzero or the actor has no drawable.

Slot 2 `0x00decae0` runs the base update, stores the hold change, sets the
phase word to 2 while the held count S+0x4c is above 0 and to 0 otherwise, and
sets the motion frame to elapsed ticks / ticks per frame (listener slot 8).

Slot 3 `0x00decbd0` reverses step 7 with `0x00c24030(1)` (`0x00decc53`), stops the motion and detaches the node
from the environment or from the actor. Slot 4 `0x00decde0` removes the motion,
destroys the light and releases both resources. It has no detach call of its
own.

STATIC: the step 6 calls set the motion rate to 0 and the time to 0, so the clip
alone drives the motion time. The light and motion formats, the light byte
`+0xf9` and the counters are on
[cut light sets and their motion](cut-light-set-and-motion.md).

OBSERVED: all 1,474 records are 0x1c bytes with key byte 1 and an end above the
start. The type is 0 in 80, 1 in 152, 2 in 476 and 3 in 766 records. n is 0 to
85. The flags are 1 in 1,466 records and 0 in 8, so bit 1 is never set.
`+0x1b` names an actor in all 766 type 3 records. In types 0 to 2 it is
`0xff` in 688 records and another value in 20, where the attach does not read
it. In every record entry 2n is a `SEDBRES`
that holds a `SEDBwrb` light set, entry 2n+1 is a `SEDBmtb`, and both have the
same name.

## Open items

- The names position, rotation and scale for the three light transform vectors
  are INFERRED from the SetPosClip sources.
- Whether the cut start copies weather shadow values into the post effect
  listener block is UNKNOWN. The listener constructs that block with the reset
  defaults (`0x00a09baa`, `0x00a5be80`). What restores it, or the renderer,
  after a cut is UNKNOWN.
- The base forms of ShadowClip for key bytes below 3 are not tabulated.
- The categories of the actors that the RaptureLightActorClip records name, and
  so how many of them change group.
