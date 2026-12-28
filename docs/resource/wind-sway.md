# Wind sway of plants and other waving models

The client moves a waving vertex by a plain world-space vector that the active
DrawEnv's wind supplies. The vertex programs hold no wave function and no
position term. This page owns the wind driver, the register fill, the shader
formula, the wind clock, the installed curve files and the presets each weather
uses.

Owners of the neighboring facts:

- [Layout object creators](layout-object-creators.md#wind) for the serialized
  Wind node and how its curve resources load.
- [Selected body shader constant join](../actor/body-shader-constant-join.md#waveanim-handle-table)
  for the driver's constant handles.
- [Weather runtime operands and defaults](weather-runtime-defaults.md#wind-during-a-fade)
  for the wind during a weather fade.
- [Projection shadow map](projection-shadow-map.md#wind-in-the-caster-pass) for
  the wind in the caster pass.
- [Bounded MTB FixedCurve scalar sampling](mtb-fixed-curve.md) for the type 2
  curve codec.

## Identity and method

Executable: retail 1.23b `ffxivgame.exe`, 15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. All addresses are VAs. Code was read with the `ghidra` CLI over
Ghidra 12.1.4. Vertex programs were decoded with
[`d3d9_shader_decode.py`](../../tools/d3d9_shader_decode.py). Layouts and curve
files of an installed client were parsed with Python `struct`.

STATIC means the cited instructions show it. MEASURED means the installed files
show it. INFERRED combines observations. No client was run.

## Shader formula

MEASURED. 461 vertex programs in 364 installed files declare `wavingIndex`, and
all use the same arithmetic:

```text
a0   = floor(wavingIndex.xyz)
clip = worldViewProj * position
     + wavingDirR * COLOR1.x * wavingPowerR[a0.x].x
     + wavingDirG * COLOR1.y * wavingPowerG[a0.y].x
     + wavingDirB * COLOR1.z * wavingPowerB[a0.z].x
```

`COLOR1.w` is not used. The offset reaches only the clip position and its
`TEXCOORD2` copy. The normal, the world position output and the lighting stay
unswayed. Example: `data/92/02/00/58.DAT`, `vs_3_0` at file offset `0x140`.

STATIC. The direction constants are already multiplied by the view and
projection matrix with w 0, so the offset is in world units. No model rotation
or scale applies to it.

## Wind driver

STATIC. `WaveAnimShaderDriver` apply `0x00C656E0` reads the drawable index at
context `+0x784` and the wind parameter object at context `+0x788`. It takes the
set count from `0x00C458B0`.

| Constant | Value written | Locator |
|---|---|---|
| `wavingIndex` | `(i & 3, (i >> 2) & 3, (i >> 4) & 3, 0)`, with `i` the drawable index modulo the set count, or 0 for a count of 0 or 1 | `0x00C65760..0x00C657BD` |
| `wavingPowerR[k]`, `wavingPowerG[k]`, `wavingPowerB[k]` | The power of set k at the wind clock, for up to 4 sets | `0x00C65A70..0x00C65AB1` |
| `wavingDirR`, `wavingDirG`, `wavingDirB` | The directions of the last set, because each set overwrites them | `0x00C65995..0x00C65AFE` |

With 4 sets, `i` is below 4, so only `wavingIndex.x` carries it. R therefore
uses set `i`, while G and B always use set 0.

STATIC. For each direction the driver takes the shortest arc from (0,0,1) to the
wind base direction (`0x0042F7A0`), rotates the set direction by it
(`0x00C66000`) and multiplies the result by the matrix at context `+0x160`
(`0x0042EC50`).

STATIC. The base direction is the wind instance's Euler rotation applied to
(0,0,1), times the instance scale (`0x00A81A60`, `0x00A817D0`). The driver
normalizes it before the arc (`0x0042EAD0`, call at `0x00C65811`), so its length
does not change the sway. MEASURED: the installed rotation is 0 or 0.7854 radians
about Y and the scale is 1.

| Rotation about Y | Layout groups |
|---|---|
| 0.7854 | roc, lak, art_r0, fst_f0 and art_f0 except the calm `dwev_01` nodes, and the ocn_o2 weathers 8007 and 8017 |
| 0 | All others, including sea_s, wil, art_s0, art_w0 and srt |

INFERRED from the two parts above, for heading y and the installed files:

| Wind | R direction | G direction | B direction |
|---|---|---|---|
| 4 sets | `(-sin y, 0, -cos y)` | `(-cos y, 0, sin y)` | `(cos y, 0, -sin y)` |
| 1 set, no direction tracks | `(sin y, 0, cos y)` | `(sin y, 0, cos y)` | `(sin y, 0, cos y)` |

### Order against the material values

STATIC. Each draw writes the material PRAM defaults first (`0x00C3ECA0`, or
`0x00C3EFD0` in the depth draw) and then runs the model node drivers
(`0x00C336C0`, `0x00C56ED0`). The driver therefore overwrites the PRAM waving
values.

MEASURED. Those PRAM values are not all zero. `wavingPowerB` is 0.001 in 13 of
the 461 records and every other power is 0. The directions are 0 in 430 records
and the set 0 directions in 31.

STATIC. The driver has a second branch for `wavingPower0` to `wavingPower3`,
`wavingPowerSub`, `wavingDir` and `wavingDirSub`. MEASURED: no installed curve
file feeds it.

## Drawable index

STATIC. The drawable constructor stores a global counter `0x01374BFC` at
drawable `+0x2C4` and raises the counter by one (`0x00C2EC76..0x00C2ECAA`). The
main scheduler path copies the value to context `+0x784`
(`0x00C59BC1..0x00C59BCA`). Creation order therefore decides which R set a
drawable uses. An instanced drawable has one index for all its placements.

STATIC. Byte `+5` of the [BG instance
property](map-layout-open-fields.md#nine-descriptor-node-bg-instance-property)
can replace the index with its low 2 bits when its bit 7 is set (`0x00625E60`).
MEASURED: the byte is 0 on all 232072 root BG instances and all 142457 BG
children of unit trees, so no installed layout uses the override.

## Wind source of a draw

STATIC. The main draw `0x00C58310` uses the drawable's own DrawEnv at `+0xF4`,
or the scheduler default when that is null. When both are null the context keeps
the wind of the previous draw. A DrawEnv without a Wind node has zero sets and
gives no offset. The caster pass has a
[different fallback](projection-shadow-map.md#wind-in-the-caster-pass).

INFERRED. BGParts and BGChip models share the display model and draw path, so
both reach the driver.

No distance test or graphics setting was seen on the traced driver path. Other
options were not searched.

## Clock

STATIC. `0x00C46910` advances a curve set by
`ticks / 300000 * 29.970029830932617` (`0x00F67020`, `0x010D7E10`) and subtracts
the period while the time is greater than it. The period is the curve header
length. The time starts at 0 and has no position or instance term. `0x00C45A40`
passes the ticks to every set, and `0x00C46AE0` evaluates a power.

INFERRED. 300000 ticks are one second, so the outdoor period of 300 units lasts
10.01 s and the indoor period of 240 units lasts 8.008 s.

## Curve files

MEASURED. 29 standalone `SEDBmtb` files carry waving tracks, all of the R, G and
B kind. An outdoor file holds one set: three type 2 Hermite power curves and
nine constant direction lanes.

| Preset | Files, sets 0 to 3 | R power | G power | B power |
|---|---|---|---|---|
| Calm | `data/5C/E6/00/01.DAT` to `04.DAT`, `05.DAT` to `08.DAT`, `data/89/92/00/14.DAT` to `17.DAT` | -0.034 to 0.130 | -0.022 to 0.130 | -0.032 to 0.123 |
| Moderate | `data/5C/E6/00/0D.DAT` to `10.DAT` | -0.026 to 0.258 | -0.016 to 0.258 | -0.021 to 0.243 |
| Strong | `data/5C/E6/00/09.DAT` to `0C.DAT`, `11.DAT` to `14.DAT` | -0.391 to 0.581 | -0.392 to 0.581 | -0.314 to 0.391 |
| `wav00` | `data/89/7F/00/07.DAT` to `0A.DAT` | -0.115 to 0.182 | -0.115 to 0.182 | -0.115 to 0.182 |
| Indoor, one set | `data/89/92/00/18.DAT` | -0.016 to 0.012 | -0.015 to 0.017 | -0.018 to 0.016 |

The preset names other than `wav00` are descriptions. The internal file names are
`wind_00_00` to `wind_00_03` for calm, `wind_01_*` for moderate, `wind_02_*` and
`wind_03_*` for strong and `wind_11_00` for indoor. The two strong presets have
equal power curves. The ranges cover all sets of a preset, rounded, in world
units at `COLOR1` 1.

The four sets of a preset are nearly one curve shape. Relative to set 0, sets 1,
2 and 3 are shifted by about 75, 150 and 225 units, or 225, 150 and 81 in
`wav00`. Calm sets 2 and 3 are near-exact shifts. The others differ from a pure
shift by up to 0.019 rms, or 0.025 in `wav00`, so one file does not stand for
the others.

| Set | R direction | G direction | B direction |
|---:|---|---|---|
| 0 | (1,0,0) | (0,0,-1) | (0,0,1) |
| 1 | (-1,0,0) | (0,0,1) | (0,0,-1) |
| 2 | (0,0,1) | (1,0,0) | (-1,0,0) |
| 3 | (0,0,-1) | (-1,0,0) | (1,0,0) |

`data/5C/E6/00/11.DAT`, set 0 of the second strong preset, holds (0,0,0) for B.
Only set 3 reaches the shader, so the zero vector does not show. The indoor file
has no direction lanes, so its three directions are the default (0,0,1)
(`0x00C46FA8..0x00C46FC7`, in the set constructor `0x00C46F30`).

`wavingPowerR` of `data/5C/E6/00/0D.DAT`, rounded to 4 decimals:

| Time | 0 | 42 | 79 | 109 | 150 | 184 | 220 | 264 | 300 |
|---|---|---|---|---|---|---|---|---|---|
| Value | 0 | 0.2582 | -0.0118 | 0.2520 | -0.0202 | 0.1539 | 0.0447 | 0.0904 | 0 |

## Presets by weather

MEASURED. A weather layout's DrawEnv names a Wind node, and the node's entry
names select curve files through the layout's own resource table. The node name
does not identify the preset. For example, `wind_02_0000` resolves to the
moderate files in 73 nodes and to a calm set in 1.

| Region | `wtr_fine`, `wtr_suny`, `wtr_clod`, `wtr_rain` | `wtr_mist` | Weather with the strong preset |
|---:|---|---|---|
| 101 | Moderate | Calm | 8006 `wtr_stom` |
| 102 | Moderate | Calm | 8006 `wtr_stom` |
| 103 | Moderate | Calm | 8010 `wtr_bolt` |
| 104 | Moderate | Calm | 8012 `wtr_sand` |
| 105 | Moderate | Calm, also 8017 `wtr_fogd` | None |

The table gives the outdoor DrawEnv `dwev_00`. Seasonal weathers are mostly
moderate. The strong preset also applies to 8010 `wtr_bolt` in the ocn_o1, ocn_o2
and srt_o0 groups and to 8006 `wtr_stom` in ocn_o2. Other DrawEnvs with wind:

- `dwev_11` has the indoor preset in the sea_s0 weathers except `wtr_h001` and
  `wtr_h002`, in sea_s1, in art_s0 and in the ocn_o2 storm weather.
- `dwev_01` repeats the `dwev_00` preset in fst_f0 and art_f0. Its heading is 0
  instead of 0.7854 in the calm weathers there.

The other weather DrawEnvs have no Wind node. Five nodes in layouts that the
region table does not list as weather name the `wav00` preset.

## Models that sway

MEASURED. The waving models belong to 1051 BGParts and 2 BGChip base nodes. Only
52 of their placed drawables have the
[caster bit](projection-shadow-map.md#bg-caster-bit-source).

MEASURED. 33 layouts also hold waving names. All of them belong to embedded
curve files, and none is left over that could name a constant for a layout
material clip.

## Open

- The index of each individual plant. It depends on the runtime creation order
  of all drawables, which no file fixes.
- The phase of the clock against a retail recording.
- The range of `COLOR1` in the plant meshes, and so the largest sway of a plant.
- Graphics options outside the traced driver path.
- Client behavior in a running game.
