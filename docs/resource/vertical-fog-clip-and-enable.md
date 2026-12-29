# Vertical fog enable, curves and blend

This page records which draws get vertical fog, how the fog clip maps its curves
to the four constants, and what happens between weathers. The shader formula is
on [weather fog parameters](weather-fog-parameters.md#vertical-fog) and the clip
record on
[layout scheduler clips](layout-scheduler-clips.md#vertical-fog-clip).

## Artifact and method

Input: retail 1.23b `ffxivgame.exe`, 15,996,808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs. The observations use `ghidra` CLI disassembly,
decompilation and cross references, direct PE reads, and read-only parses of
the files of one install with the same executable. No client ran.

STATIC is read from instructions or file bytes. OBSERVED is a count or range
over that install. INFERRED joins such facts. UNKNOWN is not established.

## Enable

STATIC. The one store found to draw context byte C `+0xBA0` is `0x00C43E9E` in
MeshDrawTag slot 1 (`0x00C439C0`). It copies bit 3 of drawable byte `+0x2A8` on
every such draw. The context reset `0x00C48C40` skips the byte. A write through
a derived pointer was not excluded.

STATIC. The drawable constructor sets the bit (`0x00C2EBC4..0x00C2EC15`). The
layout model setup replaces it for BGChip and BGParts models with bit 6 of byte
`+0x06` of their [property record](map-layout-open-fields.md)
(`0x00628F35..0x00628F78`, `0x00A767E5..0x00A767F7`).

OBSERVED. That bit is set on all 117,124 such records in 154 layouts. INFERRED:
the enable is on for every installed zone model drawn this way, and the real
gate is whether the pixel program declares the constants.

STATIC. The driver block has more tests. C byte `+0x773` must be zero
(`0x00C230E5`), the `vfogRange` handle must exist and C `+0xC38` must be nonnull.
The material route at `0x00C3E1D0` does not test `+0x773`.

OBSERVED. 551 installed files hold 1,719 copies of `ps_3_0` programs that
declare `vfogRange`, and all of them declare the other three constants. Their
files are resources of 13 layouts only, of the tokens `fst_f0`, `roc_r0`,
`art_f0`, `art_r0` and `prv_s0_gov01`. INFERRED: no other zone, character or
effect shows vertical fog.

## Curves

STATIC. The clip update `0x00834E20` samples at x = elapsed ticks / ticks per
frame:

| Group | Value | Setter |
| --- | --- | --- |
| `Range` | (tx, ty, tz, 1.0) | `0x00C1F440` |
| `TopColor` | (tx * rx, ty * ry, tz * rz, sx) | `0x00C1F4F0` |
| `MiddleColor` | the same form | `0x00C1F510` |
| `BottomColor` | the same form | `0x00C1F530` |

The helper `0x00834CB0` applies no 1/255 factor, clamp or gamma, and does not
multiply the alpha. The vectors are stored at DrawEnv `+0x418`, `+0x428`,
`+0x438` and `+0x448` and are uploaded unchanged as `vfogRange`, `vfogTopColor`,
`vfogMidColor` and `vfogBottomColor` (`0x00C2318F..0x00C233B8`).

OBSERVED on all 171 clips. The property mask is `0x0007` for `Range` and
`0xE017` for a colour, with records in the order tx, ty, tz, rx, ry, rz, sx.
`Range` is constant. The other records are type 0 or type 2
[fixed curves](mtb-fixed-curve.md), which hold their end values outside the
keys. The last keys lie at 100 to 240.

INFERRED. x runs from 0 to 240 over one Eorzea day, 10 units per hour.

## Installed values

OBSERVED:

- `fst_f0` ranges are (-28, -48, -150), (-28, -40, -130) and (-28, -100, -150).
  `roc_r0` ranges are (-250, -462.486, -643.216), (-250, -450, -800) and
  (-100, -360, -600). `art_f0` and `art_r0` follow them.
- In those clips the top alpha is 0. The middle alpha is 0.36 to 0.8039, and 0
  on every (-28, -100, -150) clip. The bottom alpha is 1, except in the
  `fst_f0` `wtr_smmn` and `wtr_h004` clips, where all three are 0.
- In `data/29/B0/00/0F.DAT` (`fst_f0` `wtr_fine`) all three colours are
  (0.001, 0.004, 0.005) at x = 0 and (0.0157, 0.0282, 0.0313) at x = 120.
- 100 clips hold (256, -256, -512), among them the rain clips of `roc_r0`,
  `art_r0` and `art_f0`. Fifteen of the 100 are white with middle and bottom
  alpha 1, such as `wil_w0` `wtr_fine`.

INFERRED. The white set would wash out a scene on every material, so the fog
belongs only on programs that declare the constants.

## Weather change and no clip

STATIC. The DrawEnv constructor sets the range (0, -5, -10, 1) and zero colours
(`0x00C1FF03..0x00C1FFE7`). INFERRED: a DrawEnv that no clip targets shows no
vertical fog, because its alpha is 0.

STATIC. Between two weathers each of the four vectors is old + (new - old) * t,
with the t of the distance fog and light blend (`0x008CB230..0x008CB333`,
`0x007E9E40`). The blend also runs when the distance fog blend is skipped, as in
the fade of a [viewer lane change](weather-fog-parameters.md#viewer-lane-change).
That fade writes no vertical fog.

STATIC. The clones that `0x0083BBE0` builds at tree node `+0x68` to `+0x74` do
not copy the four vectors. The clip writes the original at `+0x64`. The weather
work set copies all five through `0x008CB370` and blends its `+0x70` from the
`+0x64` of its sources (`0x007E4E68..0x007E4E9D`). Background models ask for
index 3, which is node `+0x70` (`0x008073C0`, `0x007E4600`), and effects for
index 0, 1 or 2 (`0x00807770`), each under
[its own DrawEnv name](zone-lighting-source-and-time-of-day.md#scenery-drawenv-and-light-set).
INFERRED: zone models in the work set therefore draw with the blended clip
values.

## Open conditions

- Which passes use MeshDrawTag slot 2, which keeps the last value of the byte.
- Whether a program with these constants is used by a material that sets
  C `+0x773`.
- Which layouts still match a live zone when the lookup `0x007E44A0` uses a
  layout's own tree, whose `+0x70` clone has no vertical fog.
- Write order when two clips target one DrawEnv.
- The heights of the ranges against the terrain, and any live result.

## Reproduction

Check the digest. Disassemble the cited ranges. Decode the
LayRaptureVerticalFogClip records of the weather layouts with the group and
property order above.
