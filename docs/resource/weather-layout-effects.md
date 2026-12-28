# Weather layout effects and roof fade

Which VFX each installed weather layout places, and how the retail client
fades them indoors and during a weather change. No client was run.

Addresses are VAs in 1.23b `ffxivgame.exe` (15996808 bytes, image base
`0x00400000`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`), read as
Ghidra x86-32 listings. The installed layouts are those named by the type 0
rows of the [pinned region table](region-weather-resource-rows.md). Their
objects were read with `parse_layout` as in the
[TimeLine census](layout-time-and-weather-switches.md#census), and their effect
files with the [Qix container](../../tools/vfx_qix_resource.py),
[effect body](../../tools/vfx_effect_body.py) and
[emitter body](../../tools/vfx_emitter_body.py) readers.

## Start and stop

STATIC for the Limsa rain package. The weather ID selects a type 0 region row,
and the row's layout enters the
[weather queue](../net/weather-transition-runtime.md#resource-queue-behavior).
[Block activation](limsa-rain-presentation.md#state-5-vfx-activation-and-qix-group-request)
then creates the placed effect. The traced route tests serialized instance bits
0 and 2, no weather ID and no TimeLine clip. The effect ends when its layout is
[retired](../net/weather-transition-runtime.md#queue-retirement-and-weather-cleanup).

INFERRED: every other weather layout takes the same route. All of their VFX
instances have bits 0 and 2 set, which fits.

Zone layouts are a second source of weather effects, through
[conditioned TimeLine records](layout-time-and-weather-switches.md#weather-only-records).
INFERRED: the visible weather clouds are the effects below, because no enable
of `VolumetricCloudFilter` was found in the
[ranges searched](post-effect-chain.md#compiled-but-not-enabled).

## Effects by weather

MEASURED. Regions are the first root that owns each layout. Other roots share
these files. The layouts of test roots 901, 911, 913, 914 and 930 are not
installed.

| ID | Regions | Placed effects |
| ---: | --- | --- |
| 8001 | 109 | `vfx_cld_tud01` |
| 8001 | all others | none |
| 8002 | 101-105, 108, 112, 113, 801-805 | `vfx_cloud` |
| 8002 | 109 | `vfx_clouds` |
| 8003 | 101-105, 108, 112, 113, 801-805 | `vfx_cloud` |
| 8004 | all | none |
| 8006 | 101, 113, 801 | `vfx_cam_stom`, `vfx_stom_cloud` |
| 8006 | 102, 802 | `vfx_cam_stom`, `vfx_cloud` |
| 8007 | 101-105, 108, 113, 801-804 | `vfx_cam_rain`, `vfx_cloud` |
| 8007 | 208 | none |
| 8010 | 103, 111-113, 803, 805 | `vfx_cam_rain`, `vfx_cam_thdr`, `vfx_cloud` |
| 8012 | 104, 804 | `vfx_cam_sand` |
| 8014 | 104 | `vfx_cam_fire` |
| 8017 | 105, 113 | `vfx_cam_fogd` |
| 8027 | 103 | `vfx_cam_xmas`, `vfx_cloud` |
| 8027 | 101, 104 | none |
| 8028 | 102 | `vfx_smn01` |
| 8028 | 103 | `moguri01` |
| 8028 | 104 | `vfx_cam_fire` |
| 8028 | 109 | `vfx_maka_sky1` |
| 8029 | all | none |
| 8030 | all | `vfx_lastwtr`, `vfx_clouds1` |
| 8031 | all | `vfx_aurora01`, `vfx_stars0001` |
| 8032 | all | `vfx_tunder1`, `vfx_lastwtr`, `vfx_clouds1` |
| 8065 | 101, 103, 104, 111 | `vfx_cloud` |
| 8065 | 102, 105 | none |
| 8066 | 111 | `vfx_cloud` |
| 8066 | 101, 103, 104 | none |
| 8068 | 104 | `vfx_cloud` |
| 8068 | 103 | none |
| 8067, 8069, 8081 | all | none |

"All" means every installed layout with that ID. The 8069 layout defines
`vfx_cam_fire` but places no instance of it.

No row has ID 8008 or 8009, and no row token names snow. INFERRED: a request
for an ID that the region lacks takes its
[fallback row](weather-sky-fog-environment-path.md#rows-are-consumed-by-weathermanager-not-by-the-layout-submit-loop).
That is 8001 in 45 roots, which starts no rain or lightning. In region 111 it
is 8010, so 8008 or 8009 starts rain, lightning and clouds there.

## Effect contents

MEASURED from the control modules of each effect file.

| Effect | Units |
| --- | --- |
| Rain | A camera-bound `GenerateTimeArea` spawner of `DrawResource` drops, and a separate `ManyGenerateDrawRainFilter` unit for the streaks |
| Storm, sand | Two camera-bound `GenerateMaster` spawners, each with one `DrawResource` particle |
| Fog 8017 | Three camera-bound `DrawResource` units, no emitter |
| Heat 8014 | Two camera-bound `GenerateMaster` units, two turbulence units and four `DrawResource` units |
| Lightning 8010 | A camera-bound `GenerateTimeVertex` unit and three `DrawResource` units with four models |
| `vfx_cloud`, `vfx_stom_cloud` | One or two plain `Position3D` `DrawResource` units, no emitter |

The effects of 8006 to 8017 hold no light control module. INFERRED: lightning is
drawn as models, and these effects do not relight the zone.

Camera-bound means that the unit holds `Position3DCameraBind`. INFERRED: that
module is what makes an effect follow the camera, since no other camera
attachment was found in the data read. Every weather `LaySettings` and VFX
instance translation is (0, 0, 0). Rotation and scale were not surveyed.

The region 103 weather 8010 cloud, VEFF `0x5D210074`, has constant position
(0, 120, 0), scale (1.6, 0.27, 1.6) and Y angle 0.175. The cloud models sampled
(region 101 weathers 8002, 8003, 8006 and 8007, region 103 weathers 8002, 8007
and 8010) reference three textures each. The rain drop models sampled reference
one.

## Rain packages outside the three cities

MEASURED. The [city census](city-rain-package-census.md) covers regions 101,
103 and 104. The 8007 rain files of region 102 differ from Limsa's only in
printable string bytes, with equal lengths. Region 105 matches in the same way
except for a longer Vins, 2,232 bytes against 1,632.

| Payload | `vfx_cam_rain` definition | `cbind_rain` instance | Instance property target | `wtr_rain` LaySettings |
| --- | --- | --- | --- | --- |
| `0x28D90011` (102) | `0x8280` | `0x5CC0` | `0x82D0` | `0x3960` |
| `0x03E70007` (105) | `0x7904` | `0x56F0` | `0x7954` | `0x3750` |

Both use group key `0x00460000`. The 8007 packages of regions 108, 113 and 801
to 804 and all 8010 packages differ from Limsa's in at least one file length or
in nonprintable bytes.

## Roof fade

STATIC. The rule is a name test on the environment under the followed position.
It contains no ray toward the sky, occluder or depth test.

1. `0x007DCDF0` writes the indoor flag, WeatherManager byte `+0x1A4`, at
   `0x007DCEAD` when the DrawEnv object selected at the
   [followed position](weather-sky-fog-environment-path.md#lane-selection-by-spatial-drawenv-name)
   changes. The flag is 1 when the object's name does not contain `dwev_0`
   (`0x009D6090`, literal at `0x00FEE454`). Lanes `dwev_1x` and `dwev_2x` are
   therefore indoors. When neither the query nor its
   [fallback](weather-sky-fog-environment-path.md#position-query-0x007db9c0)
   `0x007DB940` finds an object, the flag stays.
2. The manager update `0x007E91D0` moves the float at `+0x1A0` by 0.05
   (`0x00FA7AE0`) per 30 Hz frame, down while the flag is set and up while it
   is clear, clamped to 0 through 1 (`0x007E9351..0x007E93E3`). A full fade
   takes 20 frames, 0.667 seconds. The constructor stores 0.0 and a clear flag
   (`0x007E8D63`, `0x007E8D6B`), so under a new manager these effects start at
   alpha 0 and fade in only while the flag is clear.
3. `0x007FF040` sets property byte `+0xB4` when the instance name contains
   `cbind_`. Only those effects take `+0x1A0` as their
   [roof alpha](layout-time-and-weather-switches.md#weather-layout-vfx-alpha).
   The others keep 1.0. Effects of zone layouts do not take this fade, because
   the routine acts only for a layout in the weather queue.

MEASURED: every camera-bound weather effect has a `cbind_` instance name except
`vfx_stars0001` in region 805. The cloud, `vfx_lastwtr` and `vfx_aurora01`
instances are unnamed. Rain, storm, sand, heat, 8017 fog and lightning
therefore fade indoors, and clouds do not.

## Weather change fade

STATIC. The crossfade needs mode 3 in WeatherManager `+0x158`. Registering a
type 0 layout (`0x007E80F0`) sets the mode to 1 with one queued layout and 3
with two. The queue erase `0x007E7770` sets it to 1 with one left and 0 with
none. The ordinary queue route thus holds mode 3 exactly while two weathers are
queued.

In mode 3 (`0x007FCF30`), effects of the older layout get `1 - f` and those of
the other layout get `f`, where `f` is the
[weather fraction](../net/weather-transition-runtime.md#elapsed-and-target-counters).
In any other mode they get 1.0. The submitted colour is (1, 1, 1, a), where `a`
is the smaller of this value and the roof alpha, not their product
(`0x007FE280`).

World message 106 can also set the mode (`0x0062CF16`) through `0x007E1580`,
which forces 0 with an empty queue and turns 2 into 1 with one entry. Its
sender and values were not traced, so another mode during a two-weather change
is not excluded.

INFERRED: the one alpha scales both the drops and the streaks. `0x00A877D0`
passes the colour to virtual `+0x4C` of the created group effect, and the
[leaf tint](limsa-rain-presentation.md#selected-leaf-tint-and-life-inputs)
multiplies each child's colour. The step between the two was not traced.

## Open

- The call path from the group effect's virtual `+0x4C` to each leaf tint.
- The sender and values of world message 106.
- Serialized instance bits 3 and 8. They are set on nearly all unnamed cloud
  and sky instances and clear on nearly all `cbind_` ones. No reader was traced.
- Cloud draw order against the sky dome and the world, and the cloud material
  inputs.
- Lightning strike placement and spacing. The `GenerateTimeVertex` handler is
  only INFERRED on the [emitter page](vfx-generate-emitters.md).
- Whether the numbered sounds in the 8010 layouts are thunder is UNPROVED. See
  [Thunder](music-modes-and-weather-ambience.md#thunder).
- Per effect use of the `ColorRGBALeafEx`
  [distance ramps](vfx-leaf-distance-ramps-and-cull.md), which some cloud
  effects carry, and of GPU occlusion alpha.
