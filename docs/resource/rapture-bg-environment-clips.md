# Rapture background and environment clips

This page records how the retail 1.23b client constructs and runs ten
`Application::Scene::Cut::Clip` classes: RaptureBgLoadClip,
RaptureBgLightTargetClip, RaptureBgPointLightOnOffClip,
RaptureBgClippingModeClip, RaptureBgCameraClipControlClip,
RaptureScreenEnvPosClip, Rapture2DMapClip, RaptureShadowLocalAABBClip,
RaptureFogParamClip and RaptureVerticalFogClip. It covers the creator, the
record fields, the slots that differ from the shared clip base, the call each
clip makes into its listener or manager, and whether anything is restored. The
[clip layout](cut-scheduler-clip-layout.md#clip-records) owns the record frame
and the [clip timing page](cut-scheduler-clip-timing.md) owns the tick, the
phase word and the end rule. D is the serialized clip record, F is the begin
context argument and all values are little-endian.

## Evidence

Addresses are VAs in retail 1.23b `ffxivgame.exe`, PE32 x86, image base
`0x00400000`, 15,996,808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
The listings are LLVM 21.0.0 `llvm-objdump -d` disassembly of that file. Vtable
cells, float constants and strings are Python 3.10 standard-library reads at
the file offsets the PE section table gives. Call sites of a function are a
Python scan of the code section for `E8` calls with that target, and stores of
a vtable or key address are a scan for the 32 bit immediate. The class names
and vtable addresses come from `config/ffxivgame.rtti.json` and
`config/ffxivgame.vtable_slots.jsonl`. The zword function index gave the
function starts `0x006283D0` and `0x0062A740`. These are static observations
without target execution.

STATIC means the cited instructions or data show it. INFERRED means a role
fits the static facts but no instruction names it. UNPROVED means the path was
not followed to a result. OBSERVED marks a count over the `client/cut` tree of
one install whose `game.ver` reads `2012.09.19.0001` and whose executable has
the hash above, walked with `tools/scb_clip_scheduler.py`. Counts only are
recorded.

## Verdict

| Claim | Tier | Section |
| --- | --- | --- |
| Eight of the ten classes are registered by `0x00635760` under their own key and built by a factory of their own. RaptureFogParamClip and RaptureVerticalFogClip have no key and are built only as the base of the two `Lay` classes that `0x006375A0` registers | STATIC | [Creators](#creators) |
| The eight cut classes override slot 0 and slot 1 only, except RaptureBgLoadClip, which also overrides slot 2. None overrides slot 3, slot 4 or slot 8, so none has an end method and each has a duration of 0 | STATIC | [Slots](#slots) |
| RaptureBgLoadClip adds one extra focus point, a position and a radius for a named layout, to the scene through `0x00610270`, in one of 32 slots that it first releases | STATIC | [RaptureBgLoadClip](#rapturebgloadclip) |
| With `u8(D+0x20)` nonzero RaptureBgLoadClip takes phase 1 and holds the scheduler time until `0x00626A80` returns false. With zero it takes phase 2 and waits the same way without holding the time | STATIC | [RaptureBgLoadClip](#rapturebgloadclip) |
| RaptureBgLoadClip does not release its focus point when it ends | STATIC | [RaptureBgLoadClip](#rapturebgloadclip) |
| RaptureBgLightTargetClip writes the two cut scene bytes `M+0x4C4` and `M+0x4C5` and bits 1 and 3 of the character controller byte `C+0x58` for two groups of actors, selected by flag bits 0 to 5 | STATIC | [RaptureBgLightTargetClip](#rapturebglighttargetclip) |
| RaptureBgPointLightOnOffClip writes byte `+0x1A5` of the object at scene `+0x158` and runs `0x007E6C00` on it once | STATIC | [RaptureBgPointLightOnOffClip](#rapturebgpointlightonoffclip) |
| RaptureBgClippingModeClip stores `u32(D+0x14) == 1` at scene byte `+0x1EC`. RaptureBgCameraClipControlClip stores `u32(D+0x14) != 0` at scene byte `+0x1BA`. Both then set the scene vectors `+0x310` and `+0x320` to the largest float | STATIC | [Clipping mode and camera clip control](#clipping-mode-and-camera-clip-control) |
| RaptureScreenEnvPosClip writes a stage transformed point to holder `+0x70` of the object at `+0x470` of the container's `+0x64` actor and sets bit `0x10` of holder byte `+0x86`. A zero enable byte clears that bit | STATIC | [RaptureScreenEnvPosClip](#rapturescreenenvposclip) |
| That holder is the RaptureScreenEnvController, so the clip moves the point from which the environment under the viewer is queried | INFERRED | [RaptureScreenEnvPosClip](#rapturescreenenvposclip) |
| Rapture2DMapClip posts actor event `0xB` with kind 4 and `u32(D+0x18)` when `u32(D+0x14)` is 1, and actor event `0xC` with kind 4 when it is 0. Kind 4 is the tag `PlaneMap` | STATIC | [Rapture2DMapClip](#rapture2dmapclip) |
| The third word of the Rapture2DMapClip show payload is not written by the clip | STATIC | [Rapture2DMapClip](#rapture2dmapclip) |
| RaptureShadowLocalAABBClip writes bit 0 of `u8(D+0x14)` to render context byte `+0x6A8` and a box of two stage transformed corners to `+0x688..+0x6A7` | STATIC | [RaptureShadowLocalAABBClip](#raptureshadowlocalaabbclip) |
| RaptureFogParamClip owns slots 1 and 2 that the weather fog page records under the `Lay` name. It writes entry 0 of the fog record of each matched DrawEnv and the character and VFX copies | STATIC | [RaptureFogParamClip](#rapturefogparamclip) |
| RaptureVerticalFogClip evaluates four curve groups each update and writes the four vectors at `+0x418`, `+0x428`, `+0x438` and `+0x448` of its target | STATIC | [RaptureVerticalFogClip](#raptureverticalfogclip) |
| That target is a DrawEnv and the four vectors are the vertical fog range, top, middle and bottom colours | INFERRED | [RaptureVerticalFogClip](#raptureverticalfogclip) |
| No class on this page saves or restores the state it writes | STATIC | [Restore](#restore) |
| The cut end routine `0x00610040` sets the 32 handle cells of its record to -1 with no release call, writes the byte saved at cut begin back to render context `+0x6A8` and, on its mask 2 arm, stores 1 at WeatherManager `+0x1A5` when that byte is 0 | STATIC | [Restore](#restore) |

## Creators

STATIC. CDevSchedulerManager slot 3, `0x00635760`, inserts eight keys through
`0x0063F710`, the [registration](cut-scheduler-clip-layout.md#registration)
call of the cut clip registry. Each site stores the key literal and the
factory in a stack pair. A factory called with a size pointer stores the
object size and returns 0. Otherwise it takes that many bytes from the arena
and calls the constructor with the record and the class key entry.

| Key | Literal | Key store | Factory | Bytes | Constructor | Main vtable |
| --- | --- | --- | --- | ---: | --- | --- |
| `RaptureShadowLocalAABBClip` | `0x00FBC800` | `0x006359FB` | `0x006389D0` | `0x38` | `0x00813660` | `0x00FFA64C` |
| `Rapture2DMapClip` | `0x00FBC850` | `0x00635AB3` | `0x00638C10` | `0x38` | `0x00814A60` | `0x00FFCFAC` |
| `RaptureBgLoadClip` | `0x00FBC954` | `0x00635CAD` | `0x00639240` | `0x3C` | `0x008179E0` | `0x0100439C` |
| `RaptureBgLightTargetClip` | `0x00FBC980` | `0x00635D09` | `0x00639360` | `0x38` | `0x008186B0` | `0x0100498C` |
| `RaptureBgPointLightOnOffClip` | `0x00FBC99C` | `0x00635D37` | `0x006393F0` | `0x38` | `0x008189A0` | `0x01004C84` |
| `RaptureBgClippingModeClip` | `0x00FBC9BC` | `0x00635D65` | `0x00639480` | `0x38` | `0x00818BB0` | `0x01004F7C` |
| `RaptureBgCameraClipControlClip` | `0x00FBC9D8` | `0x00635D93` | `0x00639510` | `0x38` | `0x00818DC0` | `0x01005274` |
| `RaptureScreenEnvPosClip` | `0x00FBCA10` | `0x00635DEF` | `0x00639630` | `0x38` | `0x00819550` | `0x01005FC4` |

Each constructor runs a base constructor of its own that calls `0x00A21260`,
then stores the main vtable at +0 and a second table at +8. Each key literal
has one immediate reference in the image, and each constructor has one call
site, in its factory. The RaptureBgLoadClip constructor also stores 0 at clip
+0x38 (`0x00817A2C`).

STATIC. The two fog classes have no key of their own. The image holds no NUL
bounded string `RaptureFogParamClip` or `RaptureVerticalFogClip`. Each
constructor has one call site, in the constructor of a derived class:

| Class | Constructor | Called from | Derived class | Derived factory | Bytes | Derived key |
| --- | --- | --- | --- | --- | ---: | --- |
| RaptureFogParamClip, `0x00FF6394` | `0x0080FA80` | `0x00638234` in `0x00638200` | LayRaptureFogParamClip, `0x00FBE3CC` | `0x006385E0` | `0xB0` | `0x00FBEB90`, stored at `0x00637765` |
| RaptureVerticalFogClip, `0x01039EE4` | `0x00834BD0` | `0x008351C4` in `0x00835190` | LayRaptureVerticalFogClip, `0x0103A054` | `0x00835C20` | `0x44` | pointer at `0x012CF170` to `0x01039710`, read at `0x00835923` |

Both derived keys are inserted by `0x006375A0`, directly at `0x00637775` and
through `0x00835920` at `0x00637793`. `0x006375A0` is the layout scheduler
registration that the [show and hide page](showhide-clip-dispatch.md) records
as CDevSchedulerManager slot 4. A cut scene scheduler therefore has no factory
for either fog class. Each `Lay` table differs from its base table in slot 0
alone, so every behaviour below is the base class code.

## Slots

STATIC. The ten main tables have 42 slots. The eight cut classes share slots 2
to 41 with each other, with the exceptions in the table. Slot 8 of that shared
set, `0x00A21080`, jumps to slot 7, so the end tick is the start tick. Slot 3
`0x00A21000` and slot 4 `0x00A21010` are the base methods. Slot 29
`0x00823CE0` returns D+0x14.

| Class | Slot 0 | Slot 1 | Other slots that differ |
| --- | --- | --- | --- |
| RaptureBgLoadClip | `0x00818000` | `0x00817AA0` | slot 2 `0x00817980` |
| RaptureBgLightTargetClip | `0x008188B0` | `0x00818770` | none |
| RaptureBgPointLightOnOffClip | `0x00818AC0` | `0x00818A60` | none |
| RaptureBgClippingModeClip | `0x00818CD0` | `0x00818C70` | none |
| RaptureBgCameraClipControlClip | `0x00818EE0` | `0x00818E80` | none |
| RaptureScreenEnvPosClip | `0x00819920` | `0x00819610` | none |
| Rapture2DMapClip | `0x00814D20` | `0x00814B20` | none |
| RaptureShadowLocalAABBClip | `0x00813AC0` | `0x00813720` | none |
| RaptureFogParamClip | `0x008111A0` | `0x0080FBF0` | slot 2 `0x0080FFF0`, slot 3 `0x00A0F510`, slot 4 `0x00A0F520`, slot 8 `0x0063E7D0`, slot 29 `0x00638390` |
| RaptureVerticalFogClip | `0x00835B80` | `0x00835740` | slot 2 `0x00834E20`, slot 8 `0x00835000`, slot 29 `0x00835AE0` |

The fog slots 3 and 4 are jumps to the base methods. Both fog slot 8 methods
return `u32(D+0x18)`. Fog slot 29 returns D+0x44 and vertical fog slot 29
returns D+0x20.

Every slot 1 calls the base begin `0x00A20F30` first. The RaptureFogParamClip
slot 1 reaches it as the first call of `0x00A0F990` (`0x00A0F9BB`). The eight
cut classes then resolve the actor container K with `0x00A20030(F)` and
`0x0060B360`, as the
[BG action clip](cut-bg-action-clip.md#begin-context-and-record-fields)
does, and return
when either is null. They use three words of K:

| Word | Used by | Role recorded elsewhere |
| --- | --- | --- |
| `H = u32(K+0x64)` | RaptureScreenEnvPosClip | The camera actor cache of the [sun and moon page](sun-moon-orientation.md) |
| `M = u32(K+0x68)` | RaptureBgLoadClip, RaptureBgLightTargetClip, Rapture2DMapClip, RaptureShadowLocalAABBClip | The cut manager actor of the [background setup page](cut-background-setup-inputs.md) |
| `B = u32(K+0x78)` | RaptureBgLoadClip, RaptureBgPointLightOnOffClip, RaptureBgClippingModeClip, RaptureBgCameraClipControlClip | The scene object B of the same page |

A null word returns before any record field is used. The classes that take M
also test the computed address M+`0x164` for zero, and RaptureScreenEnvPosClip
tests H+`0x474` the same way (`0x00819661`).

## RaptureBgLoadClip

STATIC. Slot 1 `0x00817AA0` requires M and B. It returns when the class key
entry byte `u8(key+4)` is not 0 (`0x00817B47`, `0x00817B68`).

| Offset | Width | Read at | Use |
| --- | ---: | --- | --- |
| `0x14` | 4 | `0x00817B6E` | Name index, resolved through `0x00A20080(F)` |
| `0x18` | 4 | `0x00817B81` | Focus slot, 0 to 31 |
| `0x1C` | 4 | `0x00817B84` | `f32` radius |
| `0x20` | 1 | `0x00817B7D` | Wait flag, nonzero is true |
| `0x21` | 1 | `0x00817B79` | Signed focus type, 0 or 1 |
| `0x24` | 4 | `0x00817C4D` | Type 0: signed actor ordinal |
| `0x24`, `0x28`, `0x2C` | 12 | `0x00817BAA..0x00817BC0` | Type 1: `f32` x, y, z |

The method passes the name to `0x00623E70` on B (`0x00817BDC`), the
[layout origin lookup](cut-background-setup-inputs.md) of the background setup
page, and returns when it answers false. The position then depends on the
type.

| Type | Position | Failure |
| ---: | --- | --- |
| 0 | The actor record for the ordinal (`0x00A1FFA0`) must answer true at its slot 7. Its slot 23 result is cast with `0x009DA6CC` to the type at `0x012B7810`. The cast object's virtual `+0x88` gives a vector, and the position is that vector minus the layout origin with w 1.0 (`0x00817E32..0x00817E72`) | A negative ordinal, a false slot 7 or a failed cast logs one of the literals at `0x01003A28`, `0x01003A70` and `0x01003AC0` and returns with no phase set |
| 1 | (x, y, z, 1.0) from the record, with no origin subtracted (`0x00817C55..0x00817CA7`) | none |
| other | none | Logs the literal at `0x01003B0C` and skips the request, but still sets the phase below (`0x00817BFA..0x00817C48`) |

Both position arms build a string from the name and call `0x006139E0` on
M+`0x164` with `(M, string, slot, radius, position)`. It returns when M is
null and otherwise forwards the last four to `0x00610270` on M+`0x340`:

1. A slot of `0x20` or above returns (`0x00610276`).
2. The table of 32 handles at M+`0x400` holds the slot's handle. A handle that
   is not negative is released through `0x0062ADC0` on the scene
   `u32(M+0x340)` and the cell is set to -1 (`0x0061027D..0x00610290`).
3. When the radius is above the float 0.0 at `0x01086650`, the cell takes the
   result of `0x0062C590(name, position, radius)` on the same scene
   (`0x0061029B..0x006102C8`).

`0x0062C590` finds the layout manager for the name through `0x00645E50` on
scene +`0x17C`. It returns -1 on a miss, -2 when the manager byte `+0xF4` is 0
and -3 when the scene vector at `+0x124` already holds `0x20` entries. It also
returns -1 when scene `+0x17C` is null. Else it raises the radius to at least
8.0 (`0x00FBAC18`), caps it at 10000.0 (`0x00FA5124`) when the manager type
dword `+0x150` is `0x1000` and at 1024.0 (`0x00FBAC1C`) for any other value,
builds a `0x80` byte entry with `0x0062E530`, appends it to that vector through
`0x0079EE80` and returns the entry's first dword. The
[block streaming page](layout-block-streaming.md)
records the manager type dword and reads the
extra focus point list at scene `+0x128`, the begin pointer of this vector, so
the clip is a producer of those points. A radius of 0 or below only releases
the slot.

After the request slot 1 calls the phase setter `0x00A210F0` with 1 when the
wait flag is set and with 2 otherwise, and stores 0 at clip +0x38
(`0x00817EC9..0x00817EE3`).

Slot 2 `0x00817980` runs the base update. On the first call with clip +0x38
equal to 0 it stores 1 there and returns. On later calls it resolves K and B
again and calls `0x00626A80(B)`, the pending predicate of the
[layout residency page](layout-residency-and-seam-join.md). When that returns
false it calls its own slot 12 with 0, which lets the
[end rule](cut-scheduler-clip-timing.md#end) end the clip. A null K or B on
that call leaves the phase as it is.

So the clip waits for the scene to report nothing pending, not for the named
layout alone. By the [phase word](cut-scheduler-clip-timing.md#phase-word)
contract, phase 1 holds the scheduler time and phase 2 does not. The earliest
end is the second update.

OBSERVED: 141 records in 39 schedulers, all `0x30` bytes with key byte 0. The
wait flag is 1 in 134 and 0 in 7. The focus type is 1 in 140 and 0 in 1, whose
ordinal is 12. The radius is 0.0 in 2 records and from 32.0 to 10000.0 in the
others. The slot is 0 to 15, 19, 20, 21 or 30. The name index is 20 to 52.

## RaptureBgLightTargetClip

STATIC. Slot 1 `0x00818770` requires M. It forms a flag word W and two gate
bits X and Y from the class key entry byte (`0x008187B9..0x008187F3`).

| Key byte | W | X | Y |
| ---: | --- | --- | --- |
| 0 | `u32(D+0x14)` | 1 | 1 |
| 1 | `u32(D+0x14)` | bit 4 of W | bit 5 of W |
| other | The begin argument word with its low byte replaced by 1, so bits 0 to 3 are 1, 0, 0, 0 | 1 | 1 |

| Bit of W | Use |
| ---: | --- |
| 0 | Apply group A |
| 1 | Group A value a |
| 2 | Apply group B |
| 3 | Group B value b |

With bit 0 set the method calls `0x006163D0(M, a)` and then
`0x006163F0(M, a OR NOT X)` (`0x0081881C..0x00818848`). With bit 2 set it calls
`0x0061BDC0(M, b)` and then `0x00616410(M, b OR NOT Y)`
(`0x00818851..0x00818883`). Each is a null guard around one setter.

| Setter | Stores | Actor filter | Controller byte `C+0x58` |
| --- | --- | --- | --- |
| `0x00614490` | `M+0x4C4 = a` | bit 1 of actor +`0x2B74` set, or `0x0065DAA0` false | bit 1 = a |
| `0x00614560` | none | same | bit 3 = a OR NOT X |
| `0x0061B3D0` | `M+0x4C5 = b` | bit 1 of actor +`0x2B74` clear and `0x0065DAA0` true | bit 1 = b |
| `0x00614630` | none | same | bit 3 = b OR NOT Y |

Each setter walks the actor vector at M+`0x200`, takes entries whose virtual
`+0x38` returns `0x11`, applies the filter, takes the controller C from actor
virtual `+0x130` and, when the bit differs, stores it and calls `0x007D81E0`.
`0x0065DAA0` returns `u32(u32(actor+0x2B5C)+0x54) == 3`. The two bytes and the
group split are the ones that
[RaptureLightActorClip](cut-scheduler-light-shadow-clips.md#rapturelightactorclip)
reads when it picks a value for one actor, and the
[controller installation](chara-engine-samplers-and-light-inputs.md#conditional-character-controller-installation-v-unless-marked)
records what masks 2 and 8 of `C+0x58` gate.

`0x0061B3D0` also reaches the WeatherManager `W2 = u32(B'+0x158)`, where B'
is the scene of the container that `0x0060B360(u32(M+0x114))` returns. With b
zero it calls `0x007E0790(W2, 0, M+0x490)`, `0x008DCF30` on M+`0x4B0`, and
`0x00627BD0` and `0x00627F00` on B' with M+`0x490`. With b nonzero it calls
`0x007E0790(W2, 1, 0)` and `0x007E0D20(W2)` (`0x0061B3E6..0x0061B433`).
`0x007E0790` stores its byte at W2+`0x1A7` and its pointer at W2+`0x1A8`. The
[begin viewport page](cut-begin-viewport-and-clock.md) records a save of those
two fields. What the four callees do was not followed.

OBSERVED: 77 records in 37 schedulers, all `0x18` bytes. 75 have key byte 1
and 2 have key byte 0. W is `0x3D` in 36, `0x35` in 19, `0x2D` in 10 and
`0x3F` in 5 of the key byte 1 records, and one of five other values in the
remaining 5. The key byte 0 records hold 7 and `0xF`.

## RaptureBgPointLightOnOffClip

STATIC. Slot 1 `0x00818A60` requires B and `E = u32(B+0x158)`. It tail calls
`0x007E6E70(E, u8(D+0x14) != 0)` (`0x00818A95..0x00818AA5`). That routine
stores the byte at E+`0x1A5` and calls `0x007E6C00(E)`.

E is the manager that the
[zone lighting page](zone-lighting-source-and-time-of-day.md) names
WeatherManager at `+0x158` of the scene. `0x007E6C00` runs `0x007E6800` over
the list at E+`0x4C` (`0x007E6C52`), `0x007E6A30` over the list at E+`0x58`
(`0x007E6CAF`) and then the character walk that the
[actor pools page](../actor/client-actor-pools-and-release.md) records. The
clip runs that routine once for either value.

A search of the linear disassembly for the displacement `0x1A5` on a base
register other than ESP finds five sites: the store in `0x007E6E70`, a store of
1 at `0x007E8D71` beside stores to `+0x1A4`, `+0x1A6` and `+0x1A7`, and three
compares.

| Compare | In | Use |
| --- | --- | --- |
| `0x007E6D7C` | `0x007E6D70`, no direct call or jump found | With E+`0x1A6` and E+`0x1A5` both nonzero it calls `0x007E2020`, then `0x007E0D20` on false or `0x007E6C00` and a store of 0 at E+`0x1A6` on true |
| `0x007E6DCB` | `0x007E6DB0`, called from `0x0062AC06` | The same gate and the same two arms (`0x007E6DC2..0x007E6DED`) |
| `0x00610078` | `0x00610040`, the cut end routine of [Restore](#restore) | When the byte is 0 it calls `0x007E6E70(E, 1)` at `0x00610084` |

`0x007E6E70` has one more call site, `0x0062CF4A`, which passes a byte read
through a pointer argument with ECX loaded from `+0x158` of the object in ESI.
That caller was not followed.

So while E+`0x1A5` is 0 neither gated routine acts on a nonzero E+`0x1A6`.
Whether `0x007E6C00` itself turns lights off for a zero byte was not followed.

OBSERVED: 9 records in 5 schedulers, all `0x18` bytes with key byte 0. The
byte is 0 in 5 and 1 in 4, and `D+0x15..0x17` are 0.

## Clipping mode and camera clip control

STATIC. Both slot 1 methods require B and read one dword.

| Class | Slot 1 | Store | Then |
| --- | --- | --- | --- |
| RaptureBgClippingModeClip | `0x00818C70` | `u8(B+0x1EC) = (u32(D+0x14) == 1)` at `0x00818CA5` | `0x00624ED0(B)` |
| RaptureBgCameraClipControlClip | `0x00818E80` | `u8(B+0x1BA) = (u32(D+0x14) != 0)` at `0x00818EB5` | `0x00624ED0(B)` |

`0x00624ED0` stores the float at `0x00FBA384`, `3.4028235e38`, in all four
lanes of B+`0x310` and B+`0x320`. So the clipping mode has two effective
values, 1 and anything else, and the camera clip control has two, 0 and
anything else.

INFERRED: the readers below address the byte through their own receiver or
through the global `0x0133DEF4`. That this object is B rests on the shared
offsets `+0x1BA`, `+0x1EC`, `+0x310` and `+0x320`.

| Byte | Reader | Observation |
| --- | --- | --- |
| `+0x1EC` | `0x0062A88B` in `0x0062A740` | The routine is slot 162 of BgModelActor, BgObjActor and BgPlateActor in the slot catalog, whose final write the [floor model page](floor-model-visibility.md#pixel-clipping) records as the near pixel clip. It reads the byte from the object at the global `0x0133DEF4` (`0x0062A77F`), and a nonzero byte skips a comparison of two floats (`0x0062A892`) |
| `+0x1BA` | `0x00624EF0` | Returns the byte of its receiver. No direct call was found |
| `+0x1BA` | `0x00624F00`, called from `0x007FB452` and `0x007FD1DC` | Returns true when the byte of its receiver is 0. Otherwise it forms the half extent and the centre of its box argument with the float 0.5 at `0x00F62F60` and returns the result of `0x0062E5C0` with receiver `+0x210` |
| `+0x1BA` | `0x006286D8` in `0x006283D0`, called from `0x0062ABAD` | A nonzero byte of the receiver admits a distance test against receiver `+0x320` |

Other writers: the constructor `0x0062D520` stores BL in both bytes
(`0x0062D692`, `0x0062D74C`, with EBX zeroed at `0x0062D55D`), and
`0x0062B660`, the scene reset of the
[layout residency page](layout-residency-and-seam-join.md),
stores 0 at `+0x1BA` (`0x0062B6DD`)
and, on the branch where `0x00443E40` returns 2, at `+0x1EC` (`0x0062B715`).
`0x00613F95` also writes `+0x1BA` of an object in ECX before a call of
`0x00624ED0`, the third call site of that routine. That site was not followed.

INFERRED: B+`0x310` and B+`0x320` cache positions that the per frame routines
compare against, and the largest float forces the next comparison to
recompute. The stores at `0x006286CF` and `0x00628722` write vectors there.

OBSERVED: no record of either class exists in the 689 schedulers.

## RaptureScreenEnvPosClip

STATIC. Slot 1 `0x00819610` requires H. It reads the class key entry byte, the
enable byte `u8(D+0x14)` and the `f32` triple at `D+0x18`, `D+0x1C` and
`D+0x20`.

With key byte 0 and a nonzero enable byte it takes the scheduler
`S = u32(F+0xC)` (`0x00A20070`) and its vectors S+`0x10` and S+`0x20`. It
builds a matrix from S+`0x10` with `0x0062DDC0`, a second from S+`0x20` with
`0x00430430`, multiplies them with `0x0042EDB0` and applies the product to
(x, y, z, 1.0) with `0x0042F210` (`0x008196AF..0x008197B6`). It passes the
result to `0x0060E450(H, &p)`, which calls `0x007D9E00` on `u32(H+0x470)`.
`0x007D9E00` stores the vector at holder `+0x70` and sets bit `0x10` of holder
byte `+0x86`.

With any other key byte or a zero enable byte it calls `0x0060E470(H, 0)`,
which clears bit `0x10` of the same byte and leaves `+0x70` as it is
(`0x00819804`, `0x0060E470..0x0060E48E`). Each of the three routines has this
one call site.

INFERRED: the holder is the RaptureScreenEnvController. The
[environment path page](weather-sky-fog-environment-path.md#followed-position-and-direction)
records a controller kept at `+0x470` of its owner whose position query starts
at holder `+0x70` in place of `+0x40` while bit `0x10` of `+0x86` is set, and
lists the writer of `+0x70` and the setter of that bit as unknown. These are
that writer and that setter. S+`0x10` and S+`0x20` are the stage rotation and
origin, as in [LightAddClip](cut-scheduler-light-shadow-clips.md#lightaddclip)
step 5.

OBSERVED: 23 records in 16 schedulers, all `0x24` bytes with key byte 0. The
enable byte is 1 in 21 and 0 in 2.

## Rapture2DMapClip

STATIC. Slot 1 `0x00814B20` requires M and returns unless the class key entry
byte is 1 (`0x00814BA5`). It reads `u32(D+0x14)` as a mode and `u32(D+0x18)`
as a value.

| Mode | Call | Post through `0x007CE7B0` on M |
| ---: | --- | --- |
| 1 | `0x00814CA0` at `0x00814C54` | Event `0xB`, `0x14` bytes: 4, the value, one word the clip does not write, `0x0134E1C4`, `0x0134E1B4` |
| 0 | `0x00814CE0` at `0x00814C6D` | Event `0xC`, 8 bytes: 4, then the dword at the stack cell that holds M |
| other | none | none |

`0x0134E1C4` and `0x0134E1B4` are two static vector objects that the method
zeroes on first use under the guard bits at `0x0134E1D4`
(`0x00814BB7..0x00814C26`). Nothing appends to them here.

The [actor event queue](../net/combat-result-element.md#actor-event-queue)
owns the delivery. Events `0xB` and `0xC` are the show and hide records of the
[caption route](cut-caption-actor-bindings.md#conditional-callback-route),
where the first payload word is the kind, the second and third are two
scalars and the last two are an integer and a string vector. The
[prompt page](../event/cutscene-prompt-and-return-register.md#prompt-request)
lists kind 4 as the tag `PlaneMap`. So the clip asks for
`_onShowUIClip("PlaneMap", value, word)` with empty vectors and for
`_onHideUIClip("PlaneMap", word)`.

This page stops at the post.
`xivl-client-scripts:docs/cutscene-replay-skip-contract.md`, section "PlaneMap
cutscene hook", records that the show handler passes its third argument to
`openMapForCutScene` and that the hide handler calls `closeMapForCutScene`.
`xivl-client-scripts:docs/cutscene-caption-script-route.md`, section "Hide",
records that the hide handler does not read the scalar.

OBSERVED: 14 records in 6 schedulers, all `0x1C` bytes with key byte 1. Seven
have mode 1 and seven have mode 0. The values are seven digit numbers from
11000102 to 11001405, and six of the seven mode 0 records repeat the value of
a mode 1 record of the same scheduler.

## RaptureShadowLocalAABBClip

STATIC. Slot 1 `0x00813720` requires M. It does not read the class key entry.

| Offset | Width | Use |
| --- | ---: | --- |
| `0x14` | 1 | Bit 0 is the enable flag (`0x0081380E`) |
| `0x18`, `0x1C`, `0x20` | 12 | `f32` centre x, y, z |
| `0x24`, `0x28`, `0x2C` | 12 | `f32` size x, y, z |

The method multiplies the size by the double 0.5 at `0x00F59898` and forms the
two corners centre minus half and centre plus half with w 1.0
(`0x0081376D..0x0081384D`). It builds the stage matrix from S+`0x10` and
S+`0x20` as RaptureScreenEnvPosClip does, applies it to each corner
(`0x0081393E`, `0x0081396C`) and copies the two results into a box with
`0x007FF910`. It does not sort the lanes after the transform.

It then takes the object at `0x01365558` and calls `0x00A58D20` with the flag
and `0x00A58D60` with the box (`0x008139A0..0x008139B5`). Both resolve the
context O as `u32(obj+0x10)` virtual `+0x18` plus `0x30`. `0x00C479F0` stores
the flag at O+`0x6A8` and `0x00C48850` stores the 32 byte box at
O+`0x688..+0x6A7`. `0x00A58D60` has this one call site. `0x00A58D20` is also
the target of the jump at `0x006101C8`, in the cut end routine of
[Restore](#restore).

The [floor shadow page](floor-shadow-context.md) records the getter
`0x00C47A80` of O+`0x6A8` and the branch it selects in `0x00C270C0`. The box
getter `0x00C47E90` is called beside it at `0x00C271FB` and at `0x00C2B1F1`.
What the renderer does with the box is outside this page.

OBSERVED: no record of this class exists in the 689 schedulers.

## RaptureFogParamClip

STATIC. Slot 1 `0x0080FBF0` and slot 2 `0x0080FFF0` are the two methods that
the [weather fog page](weather-fog-parameters.md#clip-plugin) describes under
`LayRaptureFogParamClip`. They belong to this class, and the `Lay` table
inherits them. That page owns the record fields, the plugin OnEnter and OnIdle,
the mode at `D+0x20`, the write of fog entry 0 of each matched DrawEnv and the

[character and VFX copies](weather-fog-parameters.md#character-and-vfx-fog-copies).

This page adds the object. The constructor `0x0080FA80` runs the plugin
constructor `0x00A0FF00`, zeroes clip +0x94 to +0xAC, and allocates two `0x30`
byte records with `0x009D1B35`, kept at clip +0x8C and +0x90
(`0x0080FAB5..0x0080FB28`). The destructor `0x0080FB50` frees both and runs
`0x00A0FE50`. Slot 8 gives `u32(D+0x18)` as the end tick.

## RaptureVerticalFogClip

STATIC. The constructor `0x00834BD0` stores at clip +0x38 the pointer at
`0x013657B4` less 4, or 0 when that pointer is null, and zeroes clip +0x3C
and +0x40.

| Offset | Width | Use |
| --- | ---: | --- |
| `0x03` | 1 | Actor ordinal, passed to `0x00A1FFA0` at `0x0083587E`. The result is not used |
| `0x14` | 4 | Index into the scheduler `@FCURVE` table (`0x00A20090`, `0x00835776`) |
| `0x18` | 4 | End tick (slot 8) |
| `0x1C` | 4 | Name index, resolved through `0x00A20080(F)` (`0x00835899`) |
| `0x20` | | Address returned by slot 29 |

Slot 1 `0x00835740` asserts a nonnull table entry with the name `pCurve`,
loads the entry's data through `0x00A2D1B0` with the type tag `0x00666372`
and asserts the results with the names `animNode` and `pContainer`
(`0x0083578E..0x00835871`). It keeps the container, the word at +0x54 of the
loaded object, at clip +0x3C. It then resolves the target: the interface at +4
of the clip +0x38 object, virtual `+0x1A0`, then virtual `+0x14` of that result
with the name, then virtual `+0xA0` of that result, stored at clip +0x40
(`0x00835883..0x008358BA`). The source name in the assertions is
`RaptureVerticalFogClip.cpp` (`0x01039978`).

Slot 2 `0x00834E20` runs the base update and takes the frame as the elapsed
ticks from slot 9 divided by the ticks per frame from `0x00A1FFC0(F)`, the
dword at `0x012ED240` (`0x00834E33..0x00834E70`). It evaluates four curve
groups of the container at that frame and writes four vectors to the target.

| Group | Literal | Channels | Vector | Setter | Target offset |
| --- | --- | --- | --- | --- | --- |
| `Range` | `0x01039B18` | `tx`, `ty`, `tz` | (tx, ty, tz, 1.0) | `0x00C1F440` | `+0x418` |
| `TopColor` | `0x01039B20` | all seven | (tx * rx, ty * ry, tz * rz, sx) | `0x00C1F4F0` | `+0x428` |
| `MiddleColor` | `0x01039B2C` | all seven | same form | `0x00C1F510` | `+0x438` |
| `BottomColor` | `0x01039B38` | all seven | same form | `0x00C1F530` | `+0x448` |

The colour helper `0x00834CB0` looks up `tx`, `ty`, `tz`, `sx`, `rx`, `ry` and
`rz` (name pointers at `0x01097E24..0x01097E3C`) in the group and evaluates
each at the frame through the channel's virtual `+0xC`.

INFERRED: the target is a DrawEnv. The
[vertical fog section](weather-fog-parameters.md#vertical-fog) records the
getters of DrawEnv `+0x418`, `+0x428`, `+0x438` and `+0x448` as the sources of
`vfogRange` and the three colours, and its unknown list names this clip
arithmetic as the writer of `+0x418..+0x457`. The group names match the
vertical fog container of the
[curve container page](weather-light-curve-container-shape.md).

Relative to the fog clip, this clip writes no fog entry, no fog count and no
character or VFX copy. It reads no mode field. Slot 2 does not test clip
+0x40 before the four writes.

## Restore

STATIC. None of the ten classes overrides slot 3 or slot 4 with code of its
own, and no slot 1 or slot 2 above reads the previous value of what it writes.

STATIC. Some of that state is written again by the cut end, outside these
classes. The [begin viewport page](cut-begin-viewport-and-clock.md) records the
pair `0x0060FFC0` and `0x00610040`, which the cut begin and the cut end call on
`+0x340` of their own object (`0x00611CB4`, `0x00611E32..0x00611E3C`).
`0x00610270` takes the same `+0x340` offset from M and uses the same layout,
with the scene at record `+0` and the handle cells at record `+0xC0`. That page records that the cut end
passes 0 when its `+0x1E8` word equals 4. Otherwise it passes -1
(`0x00611E28`).

| Site in `0x00610040` | Condition | Effect |
| --- | --- | --- |
| `0x00610054..0x00610068` | Mask 2 of the argument | `0x007E0790(E, u8(rec+0x21), u32(rec+0x24))`, the two values that `0x0060FFC0` read from E+`0x1A7` and E+`0x1A8` (`0x0061000A..0x00610020`) |
| `0x00610078..0x00610084` | Mask 2 of the argument and E+`0x1A5` equal to 0 | `0x007E6E70(E, 1)` |
| `0x006100D8..0x00610192` | Always | Stores -1 in the 32 cells `rec+0xC0..+0x13C`. No call of `0x0062ADC0` is made |
| `0x006101B3..0x006101C8` | Always | Jumps to `0x00A58D20` with `u8(rec+0x20)`, the byte that `0x0060FFC0` read through the getter wrapper `0x00A58D40` (`0x0060FFE8..0x0060FFEF`) |

E here is `u32(u32(rec)+0x158)`. INFERRED: the record is the one at M+`0x340`
of the clips above, from the matching receiver offset and cell offsets.

| Class | State left after the clip |
| --- | --- |
| RaptureBgLoadClip | The handle stays in its cell until a later record names the same slot or the cut end stores -1 there. The cut end store does not release the focus point |
| RaptureBgLightTargetClip | The two bytes and the controller bits keep the last written values. E+`0x1A7` and E+`0x1A8` take the cut begin values again on the mask 2 arm of the cut end |
| RaptureBgPointLightOnOffClip | E+`0x1A5` keeps the last value until the cut end arm above or the caller at `0x0062CF4A` writes it |
| RaptureBgClippingModeClip, RaptureBgCameraClipControlClip | The byte keeps the last value until one of the writers listed in that section stores it |
| RaptureScreenEnvPosClip | Bit `0x10` stays set until this clip runs its clearing arm. No other call site of `0x0060E470` was found |
| Rapture2DMapClip | No event `0xC` is posted by this class unless a mode 0 record runs |
| RaptureShadowLocalAABBClip | The box keeps the last value. The flag keeps the last value until the cut end writes the cut begin value back |
| RaptureFogParamClip, RaptureVerticalFogClip | The last evaluated values stay in the target |

## Open

- Whether anything removes the entries that RaptureBgLoadClip appended to the
  vector at scene `+0x124` when a cut scene ends is UNPROVED. `0x0062ADC0` has
  the one call site in `0x00610270`, and the cut end only overwrites the
  handle cells. The calls of `0x0062D1C0` and `0x0062C760` on mask 1 of the
  cut end argument (`0x006100B3`, `0x006100C7`) and the walk of a vector at
  `+0x124` of ECX that starts at `0x0062B557` were not traced.
- The second caller of `0x00610270`, the wrapper `0x00612240`, has no direct
  call site. Its user is UNPROVED.
- The unread record words of RaptureBgLoadClip, `D+0x10` and `D+0x22`, have no
  reader in this class. `D+0x10` differs from the start tick in all 141
  records.
- The names of flag bits 0 to 5 of RaptureBgLightTargetClip and the effect of
  `0x007E0790`, `0x00627BD0`, `0x00627F00` and `0x007E0D20` are UNPROVED.
- Whether `0x007E6C00` removes point lights while E+`0x1A5` is 0 is UNPROVED.
  The caller of `0x007E6E70` at `0x0062CF4A` and the predicate `0x007E2020`
  were not followed.
- The two floats that the `+0x1EC` byte selects between in `0x0062A740`, and
  the object that `0x0062E5C0` tests at `+0x210`, were not named. Whether
  the byte compare at `0x007FB54F`, on an object in EBX that also receives
  `0x00624890`, reads the same byte is UNPROVED.
- The identity of H as the owner S of the environment path page rests on the
  matching `+0x470`, `+0x70` and `+0x86` offsets.
- The value of the unwritten third word of the Rapture2DMapClip show payload
  at run time, and the meaning of the seven digit value, are UNPROVED.
- The readers of the local box at O+`0x688` were located, not traced.
- The classes of the clip +0x38 object and of the two intermediate results in
  the RaptureVerticalFogClip target lookup are UNPROVED.
