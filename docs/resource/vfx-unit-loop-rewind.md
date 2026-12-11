# Qix unit loop: time wrap, graph rewind and Genesis rebase

[Documentation index](../README.md) | [Generate emitters](vfx-generate-emitters.md)

This page records what a frame does to a Qix unit and to its graph bindings when
the unit time passes its loop end. The repeat condition on a selected rain unit
is under
[Selected RainFilter unit repeat](limsa-rain-presentation.md#selected-rainfilter-unit-repeat).

## Identity and method

The executable is FINAL FANTASY XIV 1.23b `ffxivgame.exe`, 15996808 bytes,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
PE32 image base `0x00400000`. Addresses are VAs. The observations come from
static disassembly with Ghidra and Capstone. No client was run. STATIC means
read from instructions or data. INFERRED means a consequence that the reads do
not close. UNKNOWN means unresolved.

## Frame passes

STATIC. The unit time and graphs are advanced by methods of the effect context.
Each walks a unit list:

| Method | List at context | Per unit |
| --- | --- | --- |
| `0x00BB4930` | `+0x128` | The graph update `0x00BCC1E0` (`0x00BB4986`) |
| `0x00BB49A0` | `+0x134` | `0x00BCD260` (`0x00BB49F6`). Its calls are at `0x00BAD01C` and `0x00BAD2DC` |
| `0x00BC6450` | `+0x128` | The time advance `0x00BCE890` (`0x00BC648D`), then `0x00BCD0D0` when bit 23 of the unit data flags is set, the control calc `0x00BCDD80` and the event pass `0x00BCC830` |

The first two pass the delta at context `+0xD0`, scaled by the unit float
`+0x94` when bit 6 of the unit flags at `+0x98` is set, and a new time of unit
time `+0x8C` plus that delta. The order among these three methods in a frame is
not traced. INFERRED: the graph update precedes the time advance, since it adds
the delta to the stored time itself.

STATIC. `0x00BC6690` is a separate pass over the list at context `+0x110`. It
handles only a unit with bit 1 of `+0x98` set, clears that bit, and does the
update below only when the unit dword at `+4` is nonzero. It first runs a zero
delta pre-pass: `0x00BCC1E0`, `0x00BCDD80` and, only when the unit time is
nonzero, `0x00BCE890`. It then calls `0x00BCD260` when bit 13 of the unit data
flags at `+0x30` is set, and runs the graph update, the time advance,
`0x00BCD0D0`, the control calc and, when bit 14 of `+0x98` is set, the event
pass. `0x00BCD260` calls the second graph update `0x00BCC370` and, under the
same bit 14, the event pass. The writer that sets bit 1 is not traced here.

## Time advance

STATIC. `0x00BCE890` wraps the unit time when bit 1 of instance byte `+0x0F` is
set. The loop end is the sum of unit data words `+0x2C` and `+0x30`, and byte
`+0x34` is the repeat count. The count `0xFF` takes the path that calls
`0x00BB35D0(1)`, whose true result ends the loop. The wrapped time is the
remainder plus the loop start. Before storing it the routine calls module
descriptor slot `+0x80` through `0x00BDB640`, with the period, on the controls
of the unit. In
[`vfx_effect_runtime.json`](../../config/vfx_effect_runtime.json) only
`ContinualPolygonNormal` and `ManyGenerateContinualPolygonNormalCylinder` have
that slot. The child schedule index, the word at unit `+0xA6`, is not reset
before the child creation routine `0x00BCE770` runs.

## Graph update across the loop end

STATIC. `0x00BCC1E0` updates the graphs whose module byte `+1` has bit 3 clear,
and `0x00BCC370` those with bit 3 set, the Genesis graphs. When the unit loops,
under the same repeat count check, and the new time is at or past the loop end:

1. The graphs are updated to the loop end (`0x00BCC000`) when the unit time held
   at `+0x8C` is before it.
2. They are rewound (`0x00BCC120`).
3. For each further whole period they are updated over one period to the loop
   end and rewound again.
4. They are updated over the remainder from the loop start.

Both routines also hold a call that would update to the loop end minus 1
(`0x00BCC2C6..0x00BCC2D7` and `0x00BCC472..0x00BCC483`). Its guard,
`(loop end - 1) - new time >= 0`, is false on this branch.

## Rewind

STATIC. `0x00BCC120` calls `0x00BE4F70` for each graph. That routine finds the
segment that holds the loop start (unit data word `+0x2C`) and calls module slot
`+0x28` with the value, the current segment, the loop start segment, the
position `(loop end - current segment start) / 5000`, the position
`(loop start - start segment start) / 5000` and the flags byte. It then stores
the start index minus 1 in the segment cursor word at `+0x18`.

INFERRED. For a start index of 0 the cursor becomes -1, and the next
[graph update](vfx-generate-emitters.md#graph-time-and-the-frame-stage) enters
segment 0 again. The graph update `0x00BE4550` adds the word at `+0x1C` to a
nonnegative cursor and then clears that word. The rewind does not write it, and
its value at a rewind is not traced, so the same conclusion is not drawn for a
later start segment.

## Polynomial modules

STATIC. The polynomial modules have slot `+0x20` = `0x00BEC2C0` (the evaluator),
`+0x24` = `0x00BEC470` and `+0x28` = `0x00BEC710`. `0x00BEC2C0` evaluates the
segment and adds the carried value when the segment degree byte is nonzero. With
degree 0 it returns at `0x00BEC2D6` without writing a component.

STATIC. `0x00BEC710` takes for each component the change
`P(current segment, x_end) - P(start segment, x_start)`, where the two positions
are the ones the rewind passes. When the magnitude of the change is at least
1e-4 (binary64 at `0x00FE1E38`, negated at `0x010CF418`), it stores
`0x00BE9160(carried + change, mode)` as the new carried value. `0x00BE9160`
applies `fmod` only when the magnitude exceeds 1e6 (`0x00F909C8` and
`0x010CF268`). Mode 0 takes the remainder by 1e6 and mode 1 by two pi
(`0x00F62FE0`).

## Genesis modules

STATIC. The Genesis modules have slot `+0x1C` = `0x00BECFA0`, which zeroes the
emitted count, `+0x20` = `0x00BED1B0`, `+0x24` = `0x00BECFC0`, which bursts only
for degree 0, and `+0x28` = `0x00BED0A0`. With `N` the count routine
`0x00BECA90`, `0x00BED0A0` sets the emitted count at `+0x0C` to
`N(start segment, x_start) - (N(current segment, x_end) - emitted)`.

INFERRED. The part of the finished loop that was not yet turned into events is
kept, and the next loop counts from its start value again.

## Boundary

UNKNOWN: the effect of descriptor slot `+0x80` on the two continual polygon
modules, whose caller is the time advance above, and whether any writer sets bit
0 of the owner dword `+0x28`, which would end the repeat, for a placed layout
effect.
