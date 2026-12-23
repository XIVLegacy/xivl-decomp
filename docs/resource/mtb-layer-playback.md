# MTB layer time, looping and mixing

How `MotionController` advances the time of each motion layer, wraps or clamps
it, and hands layers to the pose walks. The
[motion blob finding](mtb-fixed-motion-calculator.md) owns the channel decode,
the two walks and the row writes. The
[header scalar consumer](mtb-header-scalar-consumer.md) owns how a container
reaches a layer.

## Identity and method

Executable: retail FINAL FANTASY XIV 1.23b `ffxivgame.exe`, build
`2012.09.19.0001`, size `15996808` bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
image base `0x00400000`. All addresses are VA.

STATIC below means read from instructions decoded with Capstone, with vtable
dwords and constants read from the file bytes. Nothing was executed. Names
such as "loop" and "rate" describe what the instructions do with a field.

Classes: controller `MotionController` (vftable `0x0109E464`), wrapper
`MotionLayerController` (vftable `0x0109E2DC`, layer pointer at `+0x04`),
layer `MotionControlLayer` (vftable `0x0113B2B4`).

## Layer fields

STATIC. The range at layer `+0x04` is built by `0x00E08D80`.

| Layer offset | Meaning | Default and source |
|---|---|---|
| `+0x04` | start frame | 0 |
| `+0x08` | end frame | 0, then the container value on `0x00DFCA80` |
| `+0x0C`, `+0x10` | unit factors | 30.0, 30.0 |
| `+0x14` | current time in frames, the frame that the walks pass to Calculate | start |
| `+0x18` | end minus start | |
| `+0x1C` | loop byte, set by layer slot `+0x2C`, read by slot `+0x30` | 1 |
| `+0x1D` | end reached byte, read by slot `+0x34` | 0 |
| `+0x90` | flags: bit 0 additive (mode 1), bit 1, bit 2 contributing, bit 3 just started | 0 |
| `+0x94` | playback rate, set by slot `+0x64`, read by slot `+0x68` | 1.0 |
| `+0x38` vector | weight per unit, clamped to 0 through 1 by slots `+0x1C` (one unit) and `+0x20` (all) | |
| `+0x4C` vector | budget multiplier per unit, set by slot `+0x24` | 1.0 |

Layer slot `+0x28` returns weight times multiplier. Slot `+0x6C` returns the
weight alone.

## Time advance

STATIC. Update `0x00A6EF50` receives a delta in units of 1/300000 s. It
returns when controller byte `+0x5D8` is 0, when virtual `+0x68` fails or when
the delta is not positive. For every entry of the two layer lists (`+0x10` for
mode 0 layers, `+0x24` for additive layers) whose wrapper is not paused
(wrapper dword `+0x08` bit 1 clear) and whose layer is not just started
(bit 3 clear):

```
time = time + delta * 30 / 300000 * rate
```

Wrapper slot `+0x08` reads the time and slot `+0x04` sets it through layer
slot `+0x0C` (`0x00E08F40`). Frames are therefore 1/30 s at rate 1.0. The
controller then runs `0x00A6E810`, and afterwards clears bit 3 of each layer.
A layer is sampled at its start time on the first update after it starts.

## Loop and clamp

STATIC. Every advance and every time assignment ends in `0x00E08DD0`, which
clears the end byte first. `fmod` is the CRT routine named by the descriptor at
`0x012EAD70`, reached through `0x009DAFBA`.

| Case | Loop byte 1 | Loop byte 0 |
|---|---|---|
| `start <= time < end` | unchanged | unchanged |
| `time >= end`, `d = time - end` | `time - length + fmod(d, length)`, end byte 1 | `end`, end byte 1 |
| `time < start`, `d = start - time` | `time + length - fmod(d, length)` | `start` |

The wrap is not `start + fmod(time - start, length)`. With start 0 and an
overshoot `d` smaller than the length, the new time is `2 * d`
(`0x00E08E8A..0x00E08EBC`). An overshoot of 0 wraps to the start. A client that
wants the retail loop phase reproduces the formula in the table.

The layer default is looping. `0x00A70E40`, slot `+0x38` of the
[MccObject](../actor/locomotion-selection.md#motion-object-state), forwards a
loop value through wrapper slot `+0x24` to layer slot `+0x2C`. Its callers were
not swept here.

## Start, stop and layer order

STATIC. Controller slot `+0x0C` (`0x00A6F640`, arguments layer index and key
byte) sets the layer's just started bit, removes an existing entry for that
index, inserts `{key, layer, index}` into the additive list when layer slot
`+0x48` is true and into the normal list otherwise, and sets bit 2. Controller
slot `+0x10` (`0x00A6F840`) removes the index from both lists. A layer in
neither list is not advanced or sampled.

`0x00A6E810` calls the per layer pass `0x00DFD920`, then the budget pass
`0x00DFE0C0`. It restores the saved pose and runs the mixer only when the
normal list is not empty and owner virtual `+0x148` is nonnull. The restore has
one
[exception](mtb-fixed-motion-calculator.md#motion-controller-reset-and-walk-order).
The budget pass sorts the normal list by ascending key and copies it to a walk
list, then appends the additive entries in insertion order. The blend walk
reads that walk list. So every mode 0 layer is applied before every mode 1
layer, and among mode 0 layers a higher key lands on top.

## Budget pass

STATIC. For each layer in the normal list, `0x00DFD920` sets every multiplier
to 1.0 through `0x00DFD700` and clears bit 2. When the list of 12 byte entries
at layer `+0x5C` is not empty, it then sets the multiplier of each unit index
that has an entry, through slot `+0x24`. The value is 0, 1 or the result of
`0x00E02530` (`0x00DFD9B6..0x00DFDBB1`). What fills that list is UNKNOWN.

When the normal list holds more than one layer, `0x00DFE0C0` visits each unit
index and walks the layers from the lowest key with a running total. A layer
whose weight plus the total stays below 1.0 adds its weight. Otherwise its
multiplier becomes `1.0 - total` and the total becomes 1.0. A later layer on
that unit therefore gets multiplier 0 once the total is full.

The blend walk does not scale the sampled pose by the multiplier. It weighs
with layer slot `+0x6C`, the raw weight, and writes 1.0 back to the multiplier.
The [walk selection](mtb-fixed-motion-calculator.md#layer-walks-to-calculate)
reads slot `+0x28`, so a multiplier can select the blend walk for a single
layer. The single walk samples mode 0 units at weight 1.0 and weighs mode 1
units with slot `+0x28`.

In the same case of more than one normal layer, the pass then calls layer slot
`+0x54` on each normal layer. It sets bit 2 when the layer is just started or
some enabled unit has a positive weight times multiplier, and clears it
otherwise. Additive layers get bit 2 set in every case.

## Mixing rule for an implementation

This restates the [walks](mtb-fixed-motion-calculator.md#layer-walks-to-calculate)
in order. STATIC for the steps, subject to the helpers listed there as unread.

1. Advance and wrap each layer time.
2. Reset each joint to the saved pose, apart from the
   [reset exception](mtb-fixed-motion-calculator.md#motion-controller-reset-and-walk-order).
3. For mode 0 layers in ascending key order, blend the row toward the sample by
   the unit weight. The first layer that samples a unit index uses weight 1.0.
4. For additive layers, add the weighted delta.

A crossfade is therefore two listed layers whose weights change over time. The
ramps and curves are on the
[named motion blend path](motion-resource-request.md#named-motion-blend-path)
and the
[locomotion blend state](../actor/locomotion-selection.md#blend-state-and-weight).
That their motion object weight calls reach layer slots `+0x1C` or `+0x20` is
INFERRED.

## Root motion

UNKNOWN. The traced sample writes joint rows. No step on this page or on the
motion blob page moves the actor from a root joint. The unread sample helpers
and the other consumers of the pose were not searched for such a step.

The executable's RTTI names a scheduler clip `RootMoveClip`. OBSERVED: a plain
byte search for that name over all 51784 files under `client` of a
`2012.09.19.0001` install found no occurrence, so no uncompressed installed
scheduler declares the class. The same scan found the string `MotionClip` in
10440 of those files. The code of `RootMoveClip` was not read.

## Open

- The unit index to MTB pair map in every layer.
- Which motions run at run time. No client execution was observed.
- The callers of the loop, rate and weight setters.
- The role of layer bits 1 and 2 outside this pass, the source and timing of
  the layer `+0x5C` entries, and the role of the eight objects at
  controller `+0x57C` that `0x00A6F640` can start for a normal layer.
- Root motion, as above.
