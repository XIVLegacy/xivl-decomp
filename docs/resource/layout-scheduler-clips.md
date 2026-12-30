# Layout scheduler clips and block group overrides

This page records the clip classes that a map layout scheduler can build, how
the control clips branch and wait, and what the layout request `0x0064C000`
does with a name and a flag.

It continues
[SCB parsing and clip construction](scb-clip-factory-composition.md),
[clip timing](cut-scheduler-clip-timing.md) and
[track gate, RandomClip and register clips](cut-track-gate-random-and-register-clips.md).

## Evidence

The reviewed `ffxivgame.exe` has SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, size
15996808 and image base `0x00400000`. The instructions were read with the
Capstone disassembler, and vtable classes come from the RTTI in the image. The
file checks parsed the installed layouts with `tools/scb_clip_scheduler.py`.

All results are static. Statements are observed unless marked INFERRED or
UNKNOWN. D is the clip record and its payload starts at D+0x10. S is the
scheduler that owns the clip. The key of a clip is its class name.

## Registry

Two passes fill the clip factory map of the layout scheduler registry. Both
insert through `0x0063F710`.

### Base pass

`0x00A785B0` registers these keys.

| Key | Factory | Vtable |
|---|---|---|
| `IfClip` | `0x00A1F760` | `0x010988EC` |
| `GetNumberClip` | `0x00A87340` | `0x010A18C4` |
| `RandomClip` | `0x00A871F0` | `0x010A1804` |
| `ShowHideClip` | `0x00A870A0` | `0x010A1744` |
| `LayMovePosClip` | `0x00A86F50` | `0x010A1684` |
| `LaySetPosClip` | `0x00A86E00` | `0x010A15B4` |
| `LayTransformClip` | `0x00A86CB0` | `0x010A14DC` |
| `LayAmbientLightClip` | `0x00A86B90` | `0x010A13FC` |
| `LayDirectionalLightClip` | `0x00A86A40` | `0x010A131C` |
| `LayPointLightClip` | `0x00A868F0` | `0x010A1234` |
| `LaySpotLightClip` | `0x00A867A0` | `0x010A1154` |
| `LayEnvMapClip` | `0x00A86670` | `0x010A107C` |
| `LayFogParamClip` | `0x00A86400` | `0x010A0E34` |
| `LayWindParamClip` | `0x00A862B0` | `0x010A0D64` |
| `LayAnimationClip` | `0x00A86180` | `0x010A0C5C` |
| `LaySEClip` | `0x00A85D60` | `0x010A0A5C` |
| `LayVFXClip` | `0x00A85910` | `0x010A0834` |
| `LayCollisionOnOffClip` | `0x00A85420` | `0x010A0654` |

The keys `ShowHideClip`, `RandomClip` and `GetNumberClip` have no `Lay` prefix,
but they select the layout classes LayShowHideClip, LayRandomClip and
LayGetNumberClip.

### Application pass

`0x006375A0` registers these keys at `0x0063770C..0x00637877`.

| Key | Factory | Vtable |
|---|---|---|
| `LayRaptureMaterialClip` | `0x00836290` | `0x0103A3F4` |
| `LayRaptureMaterial2Clip` | `0x00835B90` | `0x01039F9C` |
| `LayRaptureLookAtClip` | `0x00837C20` | `0x0103BC7C` |
| `LayRaptureSunMoonClip` | `0x00837A60` | `0x0103BB5C` |
| `LayRaptureSunMoonChildClip` | `0x00837880` | `0x0103BA34` |
| `LayRaptureCallSchedulerClip` | `0x00837220` | `0x0103B54C` |
| `LayRaptureLoopOnOffClip` | `0x008372B0` | `0x0103B604` |
| `LayRaptureEffectLoopOnOffClip` | `0x008376B0` | `0x0103B904` |
| `LayRaptureEffectFadeOutClip` | `0x00837500` | `0x0103B7DC` |
| `LayRaptureWaitEndClip` | `0x00837340` | `0x0103B6BC` |
| `LayRaptureFogParamClip` | `0x006385E0` | `0x00FBE3CC` |
| `LayRaptureScreenEnvGlareClip` | `0x008364A0` | `0x0103A51C` |
| `LayRaptureCelestialSphereClip` | `0x008360E0` | `0x0103A1CC` |
| `LayRaptureCelestialSphereExClip` | `0x00836170` | `0x0103A284` |
| `LayRaptureExAlphaClip` | `0x00836200` | `0x0103A33C` |
| `LayRaptureVerticalFogClip` | `0x00835C20` | `0x0103A054` |
| `LayRaptureAmbientLightClip` | `0x006383A0` | `0x00FBE09C` |
| `LayRaptureDirectionalLightClip` | `0x00638430` | `0x00FBE16C` |
| `LayRapturePointLightClip` | `0x006384C0` | `0x00FBE23C` |
| `LayRaptureSpotLightClip` | `0x00638550` | `0x00FBE30C` |
| `LayRaptureEnvSoundClip` | `0x00834870` | `0x01039504` |
| `LaySEClip` | `0x00834250` | `0x01038EAC` |
| `LaySEFadeOutClip` | `0x00833CB0` | `0x01038604` |
| `LayVFXClip` | `0x00833870` | `0x010380E4` |
| `ClipSyncClip` | `0x0063C570` | `0x0109604C` |
| `FrameSyncClip` | `0x0063C600` | `0x010961BC` |

The registrars of `LayVFXClip` (`0x00833720`), `LaySEClip` (`0x00834100`),
`LaySEFadeOutClip` (`0x00833B60`) and `LayRaptureEnvSoundClip` (`0x00834720`)
first pass the key to `0x0063F920`, which finds the range of map nodes with that
key and hands it to the range routine `0x0063F830`. They insert the key
afterwards. `0x0063F830` removes the nodes, so the application classes
serve `LayVFXClip` and `LaySEClip`. The passes run in this order.
`0x006375A0` first calls `0x00A4D430` (`0x006375C8`), which reaches the base pass
through manager slots 6 and 10 (`0x00A72BC0`, `0x00A72BD0`). Both passes fill the
object that manager slot 4 returns.

## Installed use

A header scan of 140,180 installed files found 287 layouts, which start with
`MapLayoutResourceData`. All 287 parsed. 262 of them hold schedulers, with
3,854 schedulers and 23,090 clips. A clip runs through its factory's class above.

| Key | Clips | Layouts | Payload source |
|---|---:|---:|---|
| `LayRaptureEnvSoundClip` | 4847 | 133 | [Client music initiators](client-music-initiators.md) |
| `LayRaptureDirectionalLightClip` | 2816 | 160 | [Light curve containers](weather-light-curve-container-shape.md) |
| `ShowHideClip` | 1964 | 46 | [ShowHide dispatch](showhide-clip-dispatch.md) |
| `LayCollisionOnOffClip` | 1591 | 79 | [Below](#collision-clip) |
| `LayTransformClip` | 1560 | 98 | [Transmission tower](transmission-tower-rendering.md) |
| `LayRaptureAmbientLightClip` | 1248 | 139 | [Zone lighting source](zone-lighting-source-and-time-of-day.md) |
| `LayRaptureFogParamClip` | 1195 | 139 | [Fog parameters](weather-fog-parameters.md) |
| `LayVFXClip` | 1180 | 68 | [Below](#effect-clip) |
| `LayRaptureMaterial2Clip` | 1159 | 137 | [Halloween material](uldah-halloween-material.md) |
| `LayRaptureScreenEnvGlareClip` | 1084 | 139 | [Glare latitude](screen-env-glare-latitude.md) |
| `LayRaptureSunMoonClip` | 1076 | 160 | [SunMoon clip](sky-celestial-layout-census.md#sunmoon-clip-v-0x01060f4c-vtable-enter-0x008d2a40-update-0x008d3990) |
| `LaySEClip` | 837 | 82 | [Below](#sound-clips) |
| `LayRaptureExAlphaClip` | 788 | 149 | [Celestial layout census](sky-celestial-layout-census.md) |
| `LayRapturePointLightClip` | 253 | 51 | [Zone lighting source](zone-lighting-source-and-time-of-day.md) |
| `LayRaptureEffectFadeOutClip` | 245 | 53 | [Below](#effect-fade-and-effect-loop-clips) |
| `LayEnvMapClip` | 212 | 132 | [Zone lighting source](zone-lighting-source-and-time-of-day.md) |
| `LayRaptureCallSchedulerClip` | 211 | 46 | [Below](#call-clip) |
| `LayRaptureVerticalFogClip` | 171 | 139 | [Below](#vertical-fog-clip) |
| `LaySetPosClip` | 159 | 18 | [SetPosClip](cut-scheduler-clip-payloads.md#setposclip) |
| `LayRaptureCelestialSphereExClip` | 139 | 139 | [Celestial layout census](sky-celestial-layout-census.md) |
| `LaySEFadeOutClip` | 110 | 46 | [Below](#sound-clips) |
| `LayRaptureLoopOnOffClip` | 83 | 37 | [Below](#loop-clip) |
| `IfClip` | 42 | 7 | [IfClip record](../event/grand-company-mission-bytecode.md) |
| `LayRaptureEffectLoopOnOffClip` | 36 | 12 | [Below](#effect-fade-and-effect-loop-clips) |
| `LayRaptureWaitEndClip` | 30 | 26 | [Below](#wait-end-clip) |
| `LayRaptureSunMoonChildClip` | 30 | 21 | [Lesser moon](sky-lesser-moon-and-meteors.md) |
| `FrameSyncClip` | 13 | 8 | [Below](#frame-delay-clip) |
| `RandomClip` | 9 | 7 | [RandomClip](cut-track-gate-random-and-register-clips.md) |
| `LayRaptureSpotLightClip` | 1 | 1 | [Zone lighting source](zone-lighting-source-and-time-of-day.md) |
| `ClipSyncClip` | 1 | 1 | [ClipSyncClip](cut-scheduler-clip-payloads.md#clipsyncclip) |

The spot light class holds the begin `0x0080FEB0` and update `0x00810800` in its
vtable, the methods that the linked page gives for the other light clips.

The page linked for `LaySetPosClip` covers RaptureSetPosClip. The layout class has
its own begin, `0x00DE7E00`. It reads the same nine floats and nine override flags
at the same offsets, and it does not read D+0x37.

Twelve registered keys occur in no installed layout. They are `GetNumberClip`,
`LayMovePosClip`, `LayAnimationClip`, `LayWindParamClip`, `LayFogParamClip`,
`LayAmbientLightClip`, `LayDirectionalLightClip`, `LayPointLightClip`,
`LaySpotLightClip`, `LayRaptureMaterialClip`, `LayRaptureCelestialSphereClip`
and `LayRaptureLookAtClip`.

## Clip behavior

The base methods are begin `0x00A20F30`, update `0x00A20F90`, exit `0x00A21000`
and end `0x00A21010`. The clips below use them unless a method is named. A
clip that names an actor uses ordinal `u8(D+3)` through `0x00A1FFA0`.

Five clips name another object by a key at `u32(D+0x14)`. They look the key up
in the unit and take the instance found. The call, loop and wait clips then take
its scheduler manipulator. The
[call receiver page](limsa-fireworks-scheduler-bindings.md) owns that lookup.
These clips do not read D+0x10 in the methods read here.

### Transform clip flags

STATIC. The update `0x00A0E6A0` reads the flag byte at record `+0x18`
(`0x00A0E6D1`, `0x00A0E865`, `0x00A0EA0D`). With an operation context present:

| Flag byte | Effect in the update |
|---|---|
| `0x02` set | Nothing is sampled or written (`0x00A0E6D1..0x00A0E6D9`) |
| `0x02` clear | `tx`, `ty` and `tz` are sampled, whatever the other bits are |
| `0x80` set | `rx`, `ry` and `rz` are not sampled. The rotation comes from a vector joined to the new translation (`0x00A0E876..0x00A0E926`). INFERRED: the direction of travel |
| `0x80` clear, `0x08` set, `0x20` clear | `rx`, `ry` and `rz` are all sampled (`0x00A0E970..0x00A0E9C4`) |
| `0x80` clear, `0x08` set, `0x20` set | Only `ry` is sampled. X and Z keep the clip's retained rotation |
| `0x80` and `0x08` clear | No rotation is sampled |
| `0x40` set | `sx`, `sy` and `sz` are sampled (`0x00A0EA17..0x00A0EAB7`) |

The rotation curves are in degrees. Each is multiplied by the widened f32 pi at
`0x00F62F48` and divided by 180.0 at `0x00F62F40`. The sampled curves are held at
clip `+0x3C`, `+0x40` and `+0x44` for translation, `+0x48`, `+0x4C` and `+0x50`
for rotation, and `+0x54`, `+0x58` and `+0x5C` for scale. The curve coordinate is
on the [ferry door page](ferry-door-schedulers.md#layout-5142-binding-323-open-leaf-transforms).

### Call clip

LayRaptureCallSchedulerClip begin is `0x00836730`. It does nothing more when the
instance has no scheduler. Otherwise it runs these steps on the manipulator.

1. A dword 1 at D+0x1C sets the manipulator flag through slot 13, a 2 clears it,
   and any other value leaves it (`0x00836797..0x008367B5`).
2. A dword 1 at D+0x20 passes D+0x24 to slot 7 (`0x008367B7..0x008367CF`), which
   stores it as the stop time at manipulator +0x14 (`0x00A77DC0`).
3. The rate of the calling scheduler is copied through slot 17
   (`0x008367D1..0x008367FE`).
4. Slot 3 starts the target. Its first argument is D+0x18 plus the larger of 0
   and S+0x1CC minus the time from `0x00A1B8E0`. Its second is -1
   (`0x00836800..0x0083683B`).

Slot 3, `0x00A77D10`, calls slot 8 after the start, and slot 8 (`0x00A77DD0`)
sets +0x14 to -1. Slot 3 stores a new stop time only when its second argument is
above 0. The value of step 2 is therefore lost when step 4 starts the target.

The end tick is D+0x28 (`0x00836850`). Update, exit and end only jump to the
base methods, so the end of the clip does not stop the target. Installed records
have D+0x1C 0 on 131 clips and 1 on 80. D+0x20 is 0 and D+0x24 is -1 on all 211.

### Loop clip

LayRaptureLoopOnOffClip begin is `0x00836930`. A dword 1 at D+0x18 sets the
manipulator flag through slot 13 and a 2 clears it. Another value or a missing
scheduler has no effect. The end tick is D+0x1C (`0x008369D0`). Slot 13 is
`0x00A77E20` and writes bit 0 of manipulator +0x20.

The bit is a loop flag. When a scheduler goes from state 2 or 3 to state 4,
`0x00A1D1F0` can call its listeners through `0x00A1BD90` and `0x00A04710`. The
manipulator's listener method `0x00A78400` sets bit 2 of the same dword when bit 0
is set. The manipulator update, slot 24 (`0x00A782E0`), then starts the scheduler
again at 0 and clears bit 2 (`0x00A78358..0x00A7836D`).

80 installed clips carry 2 and 3 carry 0. No installed loop clip sets the flag.

### Effect fade and effect loop clips

LayRaptureEffectFadeOutClip begin is `0x008D1020`. It takes the instance of the
key and calls instance virtual +0x9C with 0. It then takes the effect from
property virtual +0x94 and an object E from effect virtual +0x64. A null instance,
effect or E ends the method. It converts the float at D+0x18 to ticks by dividing
by 60 (`0x00F9D4C8`) and multiplying by 300000 (`0x00F67020`). With the
[inferred tick unit](cut-scheduler-clip-timing.md#time-unit) the float is a count
of 1/60 second frames. It passes the ticks to E virtual +0xA4, then calls +0x98
with 4 and +0x38 with 1. The end tick is D+0x1C (`0x008D10F0`). The float is 0 on
166 installed clips, 60 on 48, 30 on 13, 1 on 8, 40, 120, 200 or 300 on 2 each, and
700 or 1000 on one each.

LayRaptureEffectLoopOnOffClip begin is `0x008D1300`. It reaches E the same way,
without the +0x9C call, and only calls E virtual +0x38 with 1. It does not read
D+0x18, which holds 2 on 35 installed clips and 0 on one. The end tick is D+0x1C
(`0x008D1380`).

### Effect clip

The application LayVFXClip begin is `0x00833400`. It requires an actor instance
of type 0x0F whose name is not `vfx_sui01_2`, `vfx_sui01_3` or `vfx_sui02_2`.
Any other case sets the abort bit. It then calls instance virtual +0x98 with 1 and
starts the effect from these fields. INFERRED: +0x98 shows the instance with 1 and
hides it with 0, here and in the sound clips.

| Field | Use |
|---|---|
| `s32(D+0x10)` | End tick (`0x00833710`) |
| `u8(D+0x14)` | Nonzero sets phase 2, which keeps the clip past its duration |
| `u8(D+0x15)` | Nonzero takes the effect from property virtual +0xB0. Zero uses +0x94 and then effect +0x0C |
| `u8(D+0x16)` | Nonzero enables the start offset |
| `s32(D+0x18)` | Start offset in 1/30 second frames (`0x008334ED..0x00833511`) |

A null effect sets the abort bit. Update `0x008335A0` acts only when D+0x14 is
nonzero. It clears the phase when effect virtual +0x40 returns nonzero. Exit
`0x00833650` hides the instance and calls effect +0x14 when D+0x14 and D+0x15
are both 0.

The installed bytes at D+0x14, D+0x15 and D+0x16 are 1, 0, 1 on 913 clips, 0, 1,
1 on 180, 1, 1, 1 on 64 and 0, 0, 1 on 23.

### Sound clips

The application LaySEClip begin is `0x00833E90`. It requires an instance of type
6 and logs an error otherwise. It shows the instance and passes `s16(D+0x16)`,
converted from 1/30 second frames to milliseconds, to property virtual +0x84. A
false result logs `PlaySound Failed`. Exit `0x00833FE0` acts when `u8(D+0x14)` is
0. It hides the instance and passes `s32(D+0x18)`, converted the same way, to
property virtual +0x88. The end tick is D+0x10 (`0x00833E80`). D+0x14 is 1 on 809
installed clips, which therefore leave the sound running, and 0 on 28.

LaySEFadeOutClip begin is `0x00833A40`. For an instance of type 6 it calls instance
virtual +0x9C with 0 and passes `s32(D+0x10)`, converted the same way, to property
virtual +0x88. Its end tick is its start tick. Installed values run from 1 to 450.

### Collision clip

LayCollisionOnOffClip begin is `0x00A852F0`. It passes the test `u8(D+0x10) != 0`
to property virtual +0x48 of the actor's instance. A null property logs an error.
The method does not call the base begin. The byte is 0 on 850 installed clips and
1 on 741.

### Frame delay clip

FrameSyncClip begin is `0x00A102E0`. It adds `s32(D+0x10)` to a random draw
from `0x00A012E0` with bounds 0 and `u16(D+0x14)`, the upper one excluded. It multiplies the sum by the
ticks per frame, stores it at clip +0x38 and sets phase 1. Update `0x00A10260`
sets phase 0 when the elapsed ticks exceed clip +0x38. The clip therefore
[holds the scheduler time](cut-scheduler-clip-timing.md#phase-word) for a
random number of frames.

### Vertical fog clip

LayRaptureVerticalFogClip begin is `0x00835740`. It resolves the curve resource
of D+0x14 through `0x00A20090` and `0x00A2D1B0`, and resolves D+0x1C
through `0x00A20080` to the target object at clip +0x40. Update `0x00834E20`
divides the elapsed ticks by the ticks per frame and samples the channels
`Range`, `TopColor`, `MiddleColor` and `BottomColor`. It writes them to the
target through `0x00C1F440`, `0x00C1F4F0`, `0x00C1F510` and `0x00C1F530`. The end
tick is D+0x18 (`0x00835000`), which is 2,400,000 on all 171 clips. The component
order and the draws that use the result are on
[vertical fog enable, curves and blend](vertical-fog-clip-and-enable.md).

## Random branch

LayRandomClip and the cut RandomClip share begin `0x00DE7CA0`, which stores the
drawn value in the clip. The IfClip begin `0x00A29690` reads the tested clip's
value and hands the scheduler a target track for its own group. The linked pages
own both records. The value alone changes nothing.

All 9 installed RandomClip records start at tick 0 and have one row with low
bound 1 and high bound 3, 4 or 5. They draw from 1 to the high bound minus 1. The
42 IfClip records lie in the same 9 schedulers. Each has one branch and one
condition with operator 1, equality, on clip index 0, the RandomClip. The target
track is always a child of the group track. A case is therefore a subtree of
tracks that plays only for its number.

In two schedulers, in `data/89/ED/00/03.DAT` and `data/89/ED/00/04.DAT`, the draw
runs from 1 to 3 but the conditions test only 1 and 2. INFERRED: a 3 plays no
case. The conditions of the other seven cover every value.

No installed layout has a GetNumberClip, and neither pass registers another
number clip. Begin of the unused class is `0x00DE9F20`. Bit 0 of `u8(D+0x10)`
chooses between its virtual slots 43 and 42 as the value source, and slot 42
`0x00DE9E60` stores the low word of the dword at D+0x14 (`0x00A21110`). Slot 43
`0x00DE9E70` stores the length of the string at D+0x14.

## Wait end clip

LayRaptureWaitEndClip begin is `0x00836DC0`. It resolves the scheduler of the key
at D+0x14, stores the manipulator at clip +0x40 and sets phase 1, which holds the
time of the calling scheduler. The instance pointer is used with no null test
(`0x00836DE7`).

Update `0x00836600` calls manipulator slot 20 (`0x00A77EB0`). That returns the
state dword S+0x8C of the target scheduler through `0x00A03650`, or 0 when the
target holds no scheduler. When the value is 3 or 4 the update sets phase 0. State
4 is [finished](../actor/chara-scheduler-release.md). State 3 is entered from state
2 on request (`0x00A1D2A7..0x00A1D2B0`), and manipulator slot 5 requests it
(`0x00A77D80`). INFERRED: state 3 is a pause. When clip
+0x40 is null the update never clears the phase. INFERRED: the caller is then
held for good.

The class reads its end tick from D+0x1C (`0x00836AB0`). Installed records are
0x1C bytes long, so that dword belongs to the next data. A held clip ends without
a duration check, so the value is not used on that path.

All 30 installed clips start at tick 0. In 27 of the 30 schedulers a loop clip
clears the flag of the same key at the same tick. In two more the loop clip of that
key carries 0 and does nothing, and one has none. In 27 a call clip starts a
neighboring key, 26 at the same tick and one at tick 10000. In 25 the call clip
precedes the wait clip in the file. INFERRED: the group ends the loop of one
scheduler, starts its successor and runs the later clips, such as fades, after
the old one has finished.

## Layout request 0x0064C000

`0x0064C000` is a method of the layout manager M. It takes a flag byte, a block
name and a group name. It does not look up a scheduler. Its two direct callers
are `0x00623D2F` and `0x00626580`.

`0x00623CF0` finds M by layout name through `0x00645E50` and returns when none
matches. It is called by scene operation `0x15` (`0x0062CE4E`) and by the
[0x00D9 map object path](../net/map-object-binding-requests.md) (`0x0080636A`).

### With a block name

An empty group name returns with no effect. Otherwise `0x0064A3B0` stores the
flag in the map at M+0x1F4 under the block name joined to the group name. A new
pair makes a record with the flag, the block name and the group name. A known
pair only has its flag replaced (`0x0064A505..0x0064A513`).

When M+0x140 is 5 or more, `0x00645550` follows. It searches the live blocks for
the block name through `0x00644550` and releases a match through `0x0064DC30`.
Match or not, it recomputes the manager state through `0x00644B10` and sets
M+0x1B0 and M+0x1B1 to 1. INFERRED: the block is then built again. Below 5 the
flag is only stored.

`0x006462B0` reads the map. Its only direct call, at `0x007FC050` in
`0x007FBFF0`, passes the block name and the name of a unit tree group. An empty
group name falls back to a name of the unit tree (`0x007FD894..0x007FD8AB`). The
stored flag replaces the default from the
[group flag](map-layout-open-fields.md#group-0x28-and-0x2c). A 0 makes
`0x007FD830` skip the group's children, and any other value lets it create them.
RaptureLayoutUnitInfo slot 51 (`0x007FF810`) makes the same test and skips its
child and subgroup walk on 0.

The names that take effect are therefore the group names of the named block. A
name that matches no group stays in the map without a reader match. No error path
was seen, and the block release does not depend on the match. The layout teardown
`0x0064A280` empties the map through `0x00647580`.

### With an empty block name

The group name is ignored. M+0x1B2 becomes 1 when the flag is 0, and 0 otherwise.
When M+0x140 is 5 or more, a 0 flag also tears down the current layout, and either
flag recomputes the state through `0x00644B10`. The request then switches the
whole layout.

### From a map object

The `0x00D9` branch passes the first three name bytes, and `0x0059DD60` rejects a
longer name. `0x00806320` passes the string at map object +0x28 as the block name.
The constructor `0x00805790` clears that string. The bind routine `0x00806400`
copies the name of the owning block into it from block +0x88, or clears it when
no block is given (`0x00806442..0x00806475`). A second bind path in `0x00806670`
clears it (`0x00806768`).

A three-byte name thus switches a group in the object's block when the object has
one. The flag 1 admits the group and 0 leaves it out. Without a block the name is
ignored and the flag switches the layout. Commands that wait on the object go
through `0x00626460`. With a block name it stores every name first and then
releases the block once (`0x00626510`, `0x0062652B`). Its callers are
`0x00802CC6` and `0x008047BB`.

## Unknowns

- The names of the effect and property virtual methods called above.
- How the missing base begin of LayCollisionOnOffClip affects its later states.
- Whether clips of one tick begin in file order in a layout scheduler.
- Whether an installed unit tree group has a three-byte name.
- Live behavior of any clip or of `0x0064C000`.

## Verification

Read the VAs above in the identified executable. Parse each installed file that
starts with `MapLayoutResourceData` with `tools/scb_clip_scheduler.py` and count
its clips by class name.
