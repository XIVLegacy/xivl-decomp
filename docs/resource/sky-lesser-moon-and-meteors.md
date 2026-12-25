# Lesser moon orbit and meteor group visibility

How `LayRaptureSunMoonChildClip` places `sky0_moonchild` and `sky0_meteor118`,
and which scene state shows the meteor groups of `sky_celestial`.

Binary: `ffxivgame.exe` (SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`, all locators VA), disassembled with Capstone from the file bytes.
Layout values are from `data/29/B0/00/0E.DAT` (region 103 layout `0x29B0000E`).
Offsets written as `0x0E.DAT+N` are file offsets in that file.

STATIC means read from instructions or data. INFERRED means the evidence is
consistent with the claim and does not close it.

## Verdict

| Claim | Tier | Section |
| --- | --- | --- |
| The clip orbits the node named in its record, `sky0_moon` in both region 103 records, not the sky origin | STATIC | [Record](#record) |
| The orbit angle comes from the Eorzea clock and weather manager `+0x17C`, not from clip ticks | STATIC | [Orbit angle](#orbit-angle) |
| With the constructor value `+0x17C = 0.2`, one revolution takes 5 Eorzea days, 21000 real seconds | STATIC for the arithmetic, INFERRED that no retail path changes the value | [Orbit angle](#orbit-angle) |
| The offset is built in a basis that faces the camera from the reference node | STATIC, INFERRED that the camera getter vector is its position | [Position](#position) |
| The clip sets a node colour from weather manager `+0x16C` and sets no rotation | STATIC | [Colour](#colour) |
| Weathers 8030 and 8032 clear all eight weather bits of the meteor group masks | STATIC | [Weather gate](#weather-gate) |
| `sky0_moonchild` is a child of `sgrp_meteor117`, which the constructor masks leave hidden | STATIC | [Groups](#groups) |

## Vtable

`LayRaptureSunMoonChildClip` has vftable `0x0103BA34`. Its base
`RaptureSunMoonChildClip` has vftable `0x010602EC`. Both use enter `0x008D1720`,
slot 8 `0x008D1810` and update `0x008D1D60`. Slot 8 returns the record dword at
`+0x64`, the clip length.

## Record

| Offset | Type | Meaning | `sky0_moonchild` | `sky0_meteor118` |
| ---: | --- | --- | ---: | ---: |
| `+0x14` | string | name of the reference node | `sky0_moon` | `sky0_moon` |
| `+0x54` | float | radius R | 160 | 210 |
| `+0x58` | float | side scale `sx` | 2 | 2 |
| `+0x5C` | float | depth scale `sz` | 1 | 1 |
| `+0x60` | i32 | tilt in degrees | 45 | 45 |
| `+0x64` | u32 | clip length | 2400000 | 2400000 |

The records start at `0x0E.DAT+0x5B40` and `0x0E.DAT+0x5ED0`.

The enter looks up the reference node by the string at `+0x14` and keeps it at
clip `+0x3C` (`0x008D17AD..0x008D17BB`). It keeps the clip's own target at
`+0x44` and the target's type id at `+0x48`. It keeps the
[camera actor](sun-moon-orientation.md#camera-actor) at `+0x5C`. The update
returns without output when the target transform or the reference node is
null. It does not read the clip length.

## Orbit angle

T is the 64-bit clock that `0x007E0430` selects, the
[server or alternate clock](eorzea-clock-source.md#alternate-clock). k is the
float at weather manager `+0x17C`.

```text
D     = (T + 43200) / 86400              low 32 bits
u     = ((T + 43200) mod 86400) / 86400  as a float, asserted in [0, 1]
theta = ((D mod 5) + u) * 2pi * k
theta = theta - 2pi * trunc((theta +/- pi) / 2pi)
```

The sign in the last line is that of theta (`0x008D1E0E..0x008D20EF`). The
`2pi` factor of the third line is the float at `0x012DB2B8`. The manager
constructor writes `0.2` to `+0x17C` (`0x007E8D23..0x007E8D2B`). The only other
writer is [scene operation 124](eorzea-clock-source.md#scene-operation-values),
whose sender has no traced caller.

With k = 0.2 the angle reduces to
`2pi * ((T + 43200) mod 432000) / 432000`. Theta is zero when
`T mod 432000 = 388800`, which is an Eorzea noon.

## Position

The reference node position is the result of its virtual `+0x58`. Call it M.
The update normalizes `camera - M` into F, where the camera vector is camera
virtual `+0x88`. It calls the builder `0x008D1820` with eye F, at zero and up
`(0, 1, 0, 0)`, which yields the same rows as the
[look-at basis](rotation-basis-and-camera-quake.md#look-at-basis):

```text
X = normalize(up x F)
Y = F x X
```

The tilt `phi = record[+0x60] * pi / 180` feeds an
[`Rx` matrix](rotation-basis-and-camera-quake.md#euler-order) (`0x00669250`),
which is multiplied ahead of the basis (`0x008D2183`). The vector
`(R * sx * sin(theta), 0, R * sz * cos(theta))` goes through that product
(`0x008D2188..0x008D21CF`), so:

```text
A = R * sx * sin(theta)
B = R * sz * cos(theta)
position = M + A * X - B * sin(phi) * Y + B * cos(phi) * F
```

The sum goes to the target transform virtual `+0x34` (`0x008D2228`). At theta
zero the body is between the reference node and the camera, below the node.

Whether virtual `+0x34` takes a local or a world position was not traced. The
two records sit in `sgrp_meteor` groups, whose instances carry translations on
the [census page](sky-celestial-layout-census.md#region-103-layout-0x29b0000e-v).

## Colour

After the position, the update passes the four floats at weather manager
`+0x16C` to the target (`0x008D2241..0x008D235D`). For type ids 1 and 2 it
takes the model object and calls virtual `+0xCC`. For type id `0xF` it calls
virtual `+0x44` of the effect object. This is the same setter chain as the
[hour 8 tint](eorzea-clock-source.md#hour-8-tint-target), which describes what
virtual `+0xCC` colours. The constructor value is `(1, 1, 1, 1)`, and the only
other writer is
[scene operation 122](eorzea-clock-source.md#scene-operation-values).

## Groups

The names are the pointer table at `0x012B82BC`, listed with their
indices on the
[cut status page](cut-status-and-parameter-clips.md#layout-satellite-request).
The children come from the group records of the region 103 layout. A group
record holds a child list offset at `+0x28` and a count at `+0x2C`. The offset
is relative to `0x0E.DAT+0x7C4`.

| Index | Group | Record file offset | Children |
| ---: | --- | ---: | --- |
| 0 | `sgrp_meteor` | `0x2658` | `vfx_meteo_003` |
| 1 | `sgrp_meteor117` | `0x26A8` | `sky0_moonchild`, `time_moonchild` |
| 2 | `sgrp_meteor118` | `0x26F8` | `sky0_meteor118`, `time_meteor118` |
| 3 | `sgrp_meteor119` | none | no node in this layout |
| 4 | `sgrp_meteor120` | `0x2748` | `sky0_meteor120`, `time_meteor120` |
| 5 | `sgrp_meteor121` | `0x2798` | `vfx_meteo_001_002` |
| 6 | `sgrp_meteor122` | `0x27E8` | `vfx_meteo_002_002` |
| 7 | `sgrp_meteor123` | `0x2838` | `vfx_meteo_003_002` |

## Visibility

`0x0062AEB0` finds the layout `sky_celestial` and applies one flag to each
group. It does nothing for a group while the layout state at `+0x140` is below
5. S is the dword at scene `+0x1F0`.

```text
visible(i) = bit i of m35C                       when S = 3
visible(i) = bit i of (m358 & m35C & m360)       otherwise
```

| Mask | Constructor value | Writers |
| --- | --- | --- |
| `+0x358` | 1 | Scene operation `0x7E` `{u32 index, u8 flag}` through `0x0062B7B0`, which then applies visibility |
| `+0x35C` | `0xFFFFFFFF` | `0x00624E00`, the [satellite command](cut-status-and-parameter-clips.md#layout-satellite-request). `0x00627880` sets or clears all eight bits, called with 0 at `0x00611CCC` and 1 at `0x00611E82` |
| `+0x360` | `0xFFFFFFFF` | `0x00627940`, the weather gate. `0x00624E30` has no direct caller |

The constructor values are stored at `0x0062D7FB..0x0062D832`.

So the constructor state shows group 0 only. The
[SetDalamud path](ambient-garlean-fleet.md#binary-evidence) emits eight
operation `0x7E` records from `0x0059CA60` that set the selected index and
clear the other seven. Selector 1 therefore shows the lesser moon, 2 shows
`sky0_meteor118` and 4 shows `sky0_meteor120`, subject to the other two masks.

## Weather gate

`0x00627940(show)` sets or clears bits 0 to 7 of `+0x360` together. It does
not apply visibility itself. Its two callers compute the same condition.

```text
id   = scene[+0x19C] if nonzero else scene[+0x18C]
show = id != 8030 and id != 8032
```

- `0x00629F60`, called from scene operation `0x14` at `0x0062CE2C`.
- The weather change routine at `0x0062D1C0`, at `0x0062D3FB..0x0062D42F`,
  after it stores the new id at `+0x18C`.

The groups change on the next run of `0x0062AEB0`. It runs from operation
`0x7E`, from the update at `0x0062B220` when byte `+0x364` is set, from
`0x0062B660`, from `0x0062BD10` and from the scene constructor. The weather
routine can call `0x0062B660` before it updates the mask.

## Not established

- The frame order of the SunMoon update of `sky0_moon` and this clip.
- Whether target virtual `+0x34` takes a local or a world position.
- The rotation that the lesser moon disc holds, since this clip sets none.
- How soon after a weather change to 8030 or 8032 the next visibility run
  occurs.
- The meaning of scene state 3 and of the handlers that call `0x00627880`.
- Group contents in sky layouts other than region 103.
