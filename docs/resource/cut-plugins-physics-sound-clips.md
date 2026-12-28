# Cut Plugins physics, wind, sound and culling clips

This page records how the retail 1.23b client reads and runs twelve engine clip
classes of the `SQEX::CDev::Engine::Cut::Plugins` namespace:
PhysicsCollectEnableClip, PhysicsPauseClip, PhysicsResetClip,
PhysicsEnableDrawClip, WindClip, WindParamClip, SEClip, SEVolumeClip,
EffectTurnOffClip, CullingOnOffClip, ClippingClip and BGActionClip. It also
covers `RapturePhysicsEnableDrawClip`, which the application registers under the
key `PhysicsEnableDrawClip` and which is the only class here with wide installed
use.

D is the serialized clip record of the
[clip layout](cut-scheduler-clip-layout.md#clip-records), S is the scheduler
object and "ctx" is the context argument of slots 1 to 4. Offsets are relative
to D unless a row says otherwise. Values are little-endian. Slot 1 is begin,
slot 2 update, slot 3 exit, slot 4 end, slot 8 the end tick and slot 29 the
record end. Their call order, the state word and the phase word are on the
[clip timing page](cut-scheduler-clip-timing.md). Listener names and holder
slots are those of the
[listener table](cutscene-runtime-owners.md).

## Evidence

Addresses are VAs in retail 1.23b `ffxivgame.exe`, PE32 x86, image base
`0x00400000`, 15,996,808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
The Capstone disassembler over the file-backed PE sections supplied every
instruction cited. Python reads of the same sections supplied vtable cells,
strings, constants and direct call sites. Class names come from the
[RTTI catalog](../../config/ffxivgame.rtti.json) and the
[vtable slot catalog](../../config/ffxivgame.vtable_slots.jsonl). The file
checks read an installed client. All results are static, without target
execution. No byte checks for this page are in a manifest.

STATIC means the cited instructions show it. OBSERVED means the installed files
show it. INFERRED means a name or role fits the static facts but no instruction
names it. UNPROVED means the path was not followed.

## Verdict

| Claim | Tier |
| --- | --- |
| The four physics clips share the entry list of PhysicsEnableClip and read different flag bits of it | STATIC |
| None of PhysicsCollectEnable, PhysicsPause and PhysicsReset restores anything at its end | STATIC |
| The application replaces PhysicsEnableDrawClip in both registries it fills | STATIC |
| The replacement turns the named groups off at begin and turns them on again after its end, with a delay of 3 manager steps | STATIC for the calls, INFERRED that the delay unit is one actor update |
| A group turned off this way is still simulated and only its joint output stops | INFERRED from the two instance flag bits |
| PhysicsEnableDrawClip records of 48, 184 and 312 bytes hold 1, 6 and 12 group names | OBSERVED |
| WindClip writes no wind object | STATIC |
| WindParamClip switches one environment between named wind parameter rows and does not blend | STATIC |
| SEClip fades its sound at exit only when `u8(D+0x26)` is nonzero | STATIC |
| SEVolumeClip multiplies the elapsed fraction into the volume twice | STATIC |
| CullingOnOffClip, ClippingClip, EffectTurnOffClip and BGActionClip act only at begin | STATIC |
| Of the twelve base keys only `PhysicsEnableDrawClip` and `CullingOnOffClip` occur in the installed files | OBSERVED for uncompressed names |

## Classes and registration

The base registrar is `0x00A4C2A0`. A second registrar, `0x00A4CDB0`, fills the
registry of `0x00A65600`. Both insert through `0x0063F710`. A dash means that
the second registrar has no such row.

| Class | Primary vtable | Constructor | Factory | Object bytes | Key literal | Base row | Second row |
| --- | --- | --- | --- | ---: | --- | --- | --- |
| PhysicsCollectEnableClip | `0x01138894` | `0x00DF4870` | `0x00A4F1D0` | `0x40` | `0x0109B460` | `0x00A4CAE8` | `0x00A4D24A` |
| PhysicsPauseClip | `0x01138A04` | `0x00DF4A30` | `0x00A4F240` | `0x40` | `0x0109B44C` | `0x00A4CB09` | `0x00A4D271` |
| PhysicsResetClip | `0x01138B74` | `0x00DF4B80` | `0x00A4F2B0` | `0x40` | `0x0109B438` | `0x00A4CB2A` | `0x00A4D298` |
| PhysicsEnableDrawClip | `0x01138724` | `0x00DF4650` | `0x00A4F160` | `0x40` | `0x0109B47C` | `0x00A4CAC7` | `0x00A4D223` |
| WindClip | `0x01139354` | `0x00DF64A0` | `0x00A4F4E0` | `0x38` | `0x0109B3E0` | `0x00A4CBCF` | `0x00A4D334` |
| SEClip | `0x0113503C` | `0x00DEA490` | `0x00A4DFE0` | `0x64` | `0x0109B720` | `0x00A4C59F` | `0x00A4D001` |
| SEVolumeClip | `0x011385AC` | `0x00DF4290` | `0x00A4F0F0` | `0x3C` | `0x0109B494` | `0x00A4CAA6` | - |
| EffectTurnOffClip | `0x01139004` | `0x00DF5A70` | `0x00A4F400` | `0x38` | `0x0109B400` | `0x00A4CB8D` | `0x00A4D2E6` |
| CullingOnOffClip | `0x01136D3C` | `0x00DEFC90` | `0x00A4E9F0` | `0x38` | `0x0109B5A4` | `0x00A4C896` | - |
| ClippingClip | `0x01139814` | `0x00DF6BF0` | `0x00A4F630` | `0x38` | `0x0109B3B4` | `0x00A4CC32` | - |
| BGActionClip | `0x01136634` | `0x00DEF4A0` | `0x00A4E830` | `0x38` | `0x0109B5EC` | `0x00A4C812` | - |

STATIC. The application registrar `0x00635760` registers
RapturePhysicsEnableDrawClip (primary vtable `0x010350CC`, constructor
`0x00830E40`, factory `0x0063C330`, object `0x44` bytes) under
`PhysicsEnableDrawClip` at `0x00636DCA` and again, for the registry of
`0x00A65600`, at `0x0063749E`. The insert `0x0063F710` leaves an existing key
unchanged. Each of the two inserts is therefore preceded by the erase
`0x0063F920` with the same key text (`0x00636D9C`, `0x00637477`), so the
application factory is the one that remains.

STATIC. None of these registrars has a row for WindParamClip (primary vtable
`0x01139F24`, constructor `0x00DF84C0`). The constructor has two direct call
sites. One, `0x00A8621F`, is in a constructor that then stores the
LayWindParamClip vtable `0x010A0D64`. The other, `0x00A86312`, is in the
LayWindParamClip factory `0x00A862B0`. So the class runs only as the base of
LayWindParamClip as far as these scans show.

## Physics clips

### Shared record

The record has the form of
[PhysicsEnableClip](cut-actor-utility-clips.md#physicsenableclip).

| Offset | Width | Field |
| --- | --- | --- |
| `+0x10` | u8 | entry count |
| `+0x12` | u16 | last frame, read only by RapturePhysicsEnableDrawClip |
| `+0x14` | | entries |
| entry +0 | s32 | time in ticks |
| entry +4 | u8 | L, the byte length of the name field |
| entry +5 | u8 | flags |
| entry +6 | u8 | mode |
| entry +7 | L bytes | NUL terminated group name |

The next entry is at entry +7+L. Slot 29 returns the end of the list rounded up
to 4 (`0x00DF4990`, `0x00DF4B40`, `0x00DF4C80`, `0x00DF4830`, and `0x00830FC0`
for the application class).

| Class | Begin | Listener slot | Listener method | Flag bit | Entry fields that take effect |
| --- | --- | ---: | --- | ---: | --- |
| PhysicsCollectEnableClip | `0x00DF48D0` | 33 | `0x00A08BB0` | 0 | name, time, mode |
| PhysicsEnableDrawClip | `0x00DF46B0` | 34 | `0x00A08D00` | 2 | name, time, mode |
| PhysicsPauseClip | `0x00DF4A90` | 35 | `0x00A08E30` | 3 | name |
| PhysicsResetClip | `0x00DF4BE0` | 36 | `0x00A08F20` | none | name, time |

STATIC. Each begin requires record slot 7 and the character listener in holder
slot 9, then makes one listener call per entry. Each has the base slot 8
(`0x00A21080`), so its end tick is its start tick. None of the four sets a
phase. The listener methods reach the group collection of the bound actor
through actor virtual `+0x12C` and virtual `+0x40` of its result, and convert a
time to seconds by dividing by 300000. The groups are those of the
[cloth and chain page](cloth-chain-dynamics.md#resource-and-reach).

### PhysicsCollectEnableClip

STATIC. The listener method walks every group and acts on each one whose name
starts with the authored name. An empty authored name matches every group. With
bit 0 set it calls `0x00ACA250`, which creates the group instance through
`0x00ACA200` when there is none and then calls instance virtual `+4`. Otherwise
it calls `0x00AC95D0`, which calls instance virtual `+8`. Mode 0 becomes mode 1.
These are the two calls of PhysicsEnableClip, applied to a name prefix instead
of one name. No match is not reported. Nothing is restored.

### PhysicsPauseClip

STATIC. The listener method finds one group by name. Bit 3 set calls
`0x00AC96E0` and instance virtual `+0x20`, whose base body `0x00AD6310` sets bit
2 of instance byte `+0x24`. Bit 3 clear calls `0x00AC9700` and virtual `+0x1C`,
whose base body `0x00AD6300` clears it. The time and the mode have no effect. A
missing group logs the text at `0x01095094`. A paused group stays paused until
another clip clears the bit.

### PhysicsResetClip

STATIC. A nonempty name calls `0x00AC9560` for that group. An empty name calls
`0x00AC9580`, which visits every group that has an instance. Both call instance
virtual `+0x24` with the time in seconds. The chain body is `0x00ADC220`, the
[reset](cloth-chain-dynamics.md#reset) of the cloth page. The flags and the mode
have no effect.

### PhysicsEnableDrawClip, engine class

STATIC. With bit 2 set the listener method calls `0x00AC9680` and instance
virtual `+0x14`. Otherwise it calls `0x00AC96B0` and virtual `+0x18`. Slot 3
(`0x00DF4770`) repeats the calls with bit 2 inverted. That is a fixed inverse of
the authored value, not a saved state. It calls the base begin `0x00A20F30`
where the other classes call the base exit `0x00A21000`.

| Instance class | Vtable | Virtual `+0x14` | Virtual `+0x18` |
| --- | --- | --- | --- |
| BaseInstance | `0x010A8FF0` | `0x00AD6750` sets bit 1 of byte `+0x24` | `0x00AD6830` clears it |
| ChainInstance | `0x010A9664` | `0x00AD9D60` also sets byte `+0xAE` | `0x00AD9D90` clears byte `+0xAE` at once without a blend time, otherwise the step `0x00ADA660` clears it when the blend is done (`0x00ADA687..0x00ADA6B0`) |
| ClippingInstance | `0x010A9554` | `0x00AD7EF0`, empty | `0x00AD7F00`, empty |
| IKInstance | `0x010A91B8` | `0x00ACAFE0`, same as virtual `+4` | `0x00ACB000`, same as virtual `+8` |

STATIC. The base bodies for enable, virtual `+4` (`0x00AD6570`) and `+8`
(`0x00AD6650`), use bit 0 of the same byte.

STATIC. The chain step requests [joint output](cloth-chain-dynamics.md#joint-output)
only when byte `+0xAE` is nonzero, and byte `+0xAF` separately runs the solver. So
once byte `+0xAE` is clear, a chain with the solver on keeps simulating and
writes no joint. A timed draw off still writes joints until its blend is done.
INFERRED: "draw" is the application of the simulated result to the joints.

### RapturePhysicsEnableDrawClip

STATIC. This class does not call the listener. It only tests that the listener
exists. It requires record slot 7 and a bound CharaActor.

- Begin (`0x00831000`) builds a request from the object at ctx+8 and one row
  per entry: the name, the time, and bit 2 of the flags. It passes the request
  to `0x0084B130` on the manager at CharaActor `+0x1200`. It does not read the
  mode or bit 1.
- Begin then stores at clip `+0x40` the current time of the ctx+8 object in
  frames less the elapsed time of the clip in frames
  (`0x00831160..0x008311CA`). For the
  [MccObject](acb-mcb-container-layouts.md#mccscheduler-end) that time is slot
  `+0x10`, `0x00A70C80`. That ctx+8 is an MccObject is INFERRED from the motion
  code that registers the same object with the manager (`0x007B7863`).
- Slot 8 (`0x00830F90`) returns
  `(u16(D+0x12) + s32(clip+0x40) + 1) * 10000`. When the time of the ctx+8
  object equals the scheduler time, clip `+0x40` is the start frame, and the
  clip lasts `u16(D+0x12) + 1` frames at 30 per second. So `D+0x12` is the last
  frame counted from the start of the clip, not from the start of the block.
  The constructor does not write clip `+0x40`.
- Exit (`0x00830F10`) calls the base exit and passes the ctx+8 object to
  `0x0084AFD0` on the same manager.

STATIC. The manager is constructed by `0x0084A5B0` from `0x0065F3A9`. Its
request, release and flush calls do nothing unless bit 9 of actor `+0x2B70` is
set, actor virtual `+0x268` returns 0 and actor virtual `+0x258` returns
nonzero. For CharaActor the virtuals read the same dword. `0x00669650` returns
bit 6. `0x006694E0` returns 1 when bit 5 is set and bits 0 to 3 are clear.

1. `0x0084B070` adds an entry for a motion object to the end of one of two
   lists, at manager `+0x04` or `+0x1C`, chosen by its byte argument. Before
   that it copies the current entry to the release queue, and after it the
   current entry to the apply queue at manager `+0x44` (`0x0084AA30`). The
   current entry is the last one of the list at `+0x1C`, or of the list at
   `+0x04` when that list is empty.
   `0x0084B130` finds the entry of the requesting object and copies the request
   into it. When that is the current entry, it goes to the apply queue again.
2. `0x0084AFD0` copies the current entry to the release queue at manager `+0x34`
   with the count 3.0 (`0x0084AB30`). It does nothing when that entry belongs to
   another object.
3. `0x0084A650` is the step. The actor calls it with 1.0 at `0x00660C7E`. It
   subtracts its argument from the release count when no apply request waits.
   When the same object is in both queues, both requests are dropped. It then
   builds one row per name. An apply request gives off. A release whose count has
   run out, or that meets another apply request, gives on. A name that is in both
   requests gets no row, so that group stays off across the change of motion
   (`0x0084A889..0x0084A8C5`).
4. `0x00848F80` makes one row effective. It keeps the set of names that it has
   turned off at manager `+0x54`. Off for a name in the set does nothing, and on
   for a name outside the set does nothing. Off calls `0x00AC96B0` and on calls
   `0x00AC9680`, the two calls of the engine class, on the group found by name,
   with mode 1 and `u8(time / 10000) / 30` seconds.

STATIC. The step does not read the stored flag bit. `0x0084ADB0`, called at
`0x007ACBB7`, flushes the release queue at once with time 0 and does read it: a
row with the bit clear is turned on and a row with the bit set is turned off.

The result for the player character is that a motion with such a clip shows its
own animation on the named joints for the length of the clip, and the simulated
result blends back in afterwards. The visible result is INFERRED.

## Wind clips

### WindClip

| Offset | Width | Field |
| --- | --- | --- |
| `+0x10` | s32 | end tick (`0x00DF64F0`) |
| `+0x14` | u8 | nonzero sets phase 2 at begin |

STATIC. The record ends at D+`0x18` (`0x00DF6490`). Begin (`0x00DF6500`) sets
phase 2 when record slot 7 is true, the character listener exists and
`u8(D+0x14)` is nonzero. Update (`0x00DF6550`), exit (`0x00DF6590`) and end
(`0x00DF65D0`) call the base method, fetch the character listener and discard
it. The class writes no wind value and none of its slots clears phase 2.

### WindParamClip

| Offset | Width | Field |
| --- | --- | --- |
| `+0x14` | s32 | end tick (`0x00A862A0`) |
| `+0x18` | text | NUL terminated name of a wind object, at most 64 bytes |
| after the NUL | s32 | row count, not aligned |
| rows | s32, then text | frame and NUL terminated wind parameter name |

STATIC. The constructor measures the first text with `0x009E9C6A`, which stops
at a NUL or at 64 bytes. It stores the rows in a map at clip `+0x80` with the
frame as key. Slot 29 (`0x00DEFC20`) returns D+`0x18` and does not cover the
text.

STATIC. Begin (`0x00DF8240`) divides the end tick by the ticks per frame and
rounds the quotient to n. It adds the first row again n frames later. It then
takes the last row of the map, which can be the row just added, and adds it
again n frames earlier. When all rows lie within n frames of the first row, this
second step only rewrites the first row with its own value. The added row gives
frames after the last row of the record an upper neighbour.

STATIC. Update (`0x00DF80A0`) returns without the base update until the type
`0x13` object that each row names is found and ready (`0x00DF9EB0`). It then
runs `0x00DF7FB0` once. That step finds the first environment whose wind object,
at environment `+0x3DC`, has the name at D+`0x18` (`0x00DF9300`). It copies that
wind object into clip `+0x50` (`0x00DF9B60`). Each update finds the two rows
around the elapsed frame. `0x00DF7E40` takes the lower row when the fraction is
below 0.5 and the upper row otherwise, and `0x00DF7D80` hands the environment to
the object of that row. There is no blend. Exit and end jump to the base methods
(`0x00DF9130`, `0x00DF9140`). The saved wind object is copied back in the
destructor (`0x00DF83B0..0x00DF83FB`), so the wind stays changed until the clip
object is destroyed. The key `LayWindParamClip` occurs in no installed layout
([layout clip page](layout-scheduler-clips.md)). The installed wind presets and
their effect on models are on the [wind sway page](wind-sway.md#curve-files).

## Sound clips

### SEClip

| Offset | Width | Field |
| --- | --- | --- |
| `+0x10` | u32 | end tick (`0x00DEA2F0`) |
| `+0x14` | s32 | sound resource index |
| `+0x18` | u32 | sound index in the resource |
| `+0x1C` | u32 | volume in percent |
| `+0x20` | f32 | value for sound listener slot 7 |
| `+0x25` | u8 | nonzero attaches the sound to a model element |
| `+0x26` | u8 | nonzero fades the sound at exit |
| `+0x27` | u8 | bit 0 sets phase 2, bit 1 passes the f32 at `+0x38` to sound listener slot 2 instead of 0 |
| `+0x28` | s32 | start time in frames |
| `+0x2C` | s32 | fade time in frames |
| `+0x30` | s16 | actor ordinal used when the record of `u8(D+3)` has no bound actor and it is not negative, class key entry byte 5 or more |
| `+0x32` | s16 | element name index, class key entry byte 6 or more |
| `+0x34` | s32 | class key entry byte 6 or more: when this and `u16(D+0x30)` are nonzero, the argument of resource listener slot 4 |
| `+0x34` | text | element name, class key entry byte 4 |
| `+0x38` | text | element name, class key entry byte 5 |

STATIC. The record ends at D+`0x3C` (`0x00DF2D40`). Frames become ticks as
300000 divided by the scheduler frame rate. Begin (`0x00DEA5F0`) needs the sound
listener in holder slot 8 and the resource listener in holder slot 12. When one
is missing it logs `0x011350E8` and aborts. A resource that is not found logs
`0x011351C0` and aborts. Resource listener slot 4 (`0x00A07760`) returns bit 0
of its last argument, and a zero result aborts the clip without a log. Sound
listener slot 0 (`0x00A073C0`) creates the sound handle, which the clip keeps at
`+0x4C`. Slot 2 (`0x00A074E0`) starts it. An
attached sound takes its element from character listener slot 21
(`0x00A08840`), and a missing element logs `0x01135188`. The attachment needs
class key entry byte 4 or more. `CutSoundListener` slot 2 does not read the
value from `+0x38`.

STATIC. Update (`0x00DEA270`) sets phase 0 when the handle fails either test
`0x00B52B70` or `0x00B52FB0`. INFERRED: with bit 0 of `+0x27` the clip holds its
phase until the sound is over.

STATIC. Exit (`0x00DEAB20`) calls sound listener slot 3 (`0x00A07410`) with the
fade time when `u8(D+0x26)` is nonzero. That method reaches the handle stop call
`0x00B52C40` with milliseconds (`0x00B55330`). It then always calls slot 1,
which `CutSoundListener` leaves empty (`0x00A07400`). So with `+0x26` zero the
exit does not stop the sound. Slot 4 (`0x00DEA2B0`) adds nothing. How a sound
plays after this is on the [sound playback page](sound-playback-rules.md).

STATIC. SEClip has a second interface, `ISEVolume` (vtable `0x01135020`), at clip
`+0x38`. Its slot 32 (`0x00DEACB0`) returns it.

| Slot | Body | Effect |
| ---: | --- | --- |
| 0 | `0x00DEA3F0` | returns `u32(D+0x1C) * 0.01` |
| 1 | `0x00DEA260` | returns the current volume, clip `+0x40` |
| 2 | `0x00DEA420` | stores the volume and passes it to sound listener slot 6 (`0x00A07460`) with time 0 while the handle is live |

### SEVolumeClip

| Offset | Width | Field |
| --- | --- | --- |
| `+0x10` | s32 | end tick (`0x00DF4340`) |
| `+0x14` | s32 | target volume in percent |
| `+0x18` | u16 | target count n |
| `+0x1C` | s16 each | [clip list indexes](cut-scheduler-clip-timing.md#clip-index-word) |

STATIC. The record ends at `D + ((2n + 0x21) & ~3)` (`0x00DF4350`). Begin
(`0x00DF4370`) allocates 12 bytes per target and aborts when n is 0. Update
(`0x00DF41A0`) computes t, the elapsed time over the duration, or 1 for a zero
duration, and calls slot 42 (`0x00DF4440`). For each index the target must exist,
be in state 2, not be aborted and return a nonnull slot 32. The base slot 32
(`0x00A21250`) returns 0. The clip captures the current volume of a target the
first time these tests pass and does not repeat them for that target. Slot 43 (`0x00DF4240`) then sets

`v = start + t * (base * percent * 0.01 * t - start)`

where base is ISEVolume slot 0 of the target. The factor t is there twice, so
the ramp is not linear. For a start equal to base and 100 percent, the volume at
half time is 0.75 of base. Exit (`0x00DF4210`) calls slot 42 with t equal to 1,
which leaves `base * percent / 100`. The old volume is not restored.

## Effect and culling clips

### EffectTurnOffClip

| Offset | Width | Field |
| --- | --- | --- |
| `+0x10` | s16 | target count n |
| `+0x12` | u8 | bit 0, returned by slot 35 (`0x00DF5AE0`) |
| `+0x14` | s16 each | clip list indexes |

STATIC. The record ends at `D + ((2n + 0x19) & ~3)` (`0x00DF5AC0`). Begin
(`0x00DF5B10`) uses the effect listener in holder slot 3. A target must exist, be
in state 2 and not be aborted. Otherwise it logs `0x011390B0`. When the class
name of the target is `EffectClip` and its dword `+0x40` is nonzero, the clip
passes that object to effect listener slot 8 (`0x00A06650`), which calls virtual
`+0x38` of the object with 1. RaptureEffectEndClip reaches the
[same call](cut-actor-utility-clips.md#raptureeffectendclip) through an
ActionClip. There is no phase and no restore. No reader of slot 35 was followed.

### CullingOnOffClip

STATIC. The record is one flag, `u8(D+0x10)`, and ends at D+`0x14`
(`0x00823CE0`). Begin (`0x00DEFCE0`) passes it with S+`0x74` to slot 11 of the
camera listener in holder slot 1. `0x00A05EE0` follows S+`0x74` to an object and
stores the flag at `+0x7A5` of the object that its dword `+0x20` points to, when
that is nonnull. It does not use the actor record. The other slots do nothing
more than the base, so the value stays after the clip. Another
CullingOnOffClip has to write the opposite value.

OBSERVED: the 54 records of the
[class census](cut-scheduler-clip-class-census.csv) are 20 bytes each, which is
the size that slot 29 returns. 35 hold 0 and 19 hold 1, and `+0x11..+0x13` are 0.

### ClippingClip

STATIC. The record is one flag, `u8(D+0x10)`, and ends at D+`0x14`. Begin
(`0x00DF6C40`) calls slot 11 of the character listener. `0x00A07DC0` takes the
bound actor, calls its virtual `+0x11C` and passes the flag to virtual `+0x84` of
the result. For CharaActor virtual `+0x11C` is `0x00CB1C80`, which returns actor
`+0x0C`. There is no restore. The name does not tie the clip to the
ClippingInstance groups of the physics clips. The object was not followed.

### BGActionClip

| Offset | Width | Field |
| --- | --- | --- |
| `+0x10` | u32 | action id |
| `+0x14` | u32 | byte length of the name |
| `+0x18` | text | map object name |

STATIC. The record ends at D+`0x18` plus the length, without rounding
(`0x00DEF510`). Begin (`0x00DEF520`) asks slot 0 of the background listener in
holder slot 0 (`0x00A05180`) for the object. The search is `0x00A94CC0`, which
finds the name first and the id below it, and accepts only an object whose
property type is 7. When it is null the clip logs `0x011366DC`. Otherwise
listener slot 1 (`0x00A051A0`) calls virtual `+0x0C` of the result with 0 and -1.
Exit is the base method. Listener slot 2 (`0x00A051C0`), which calls virtual
`+0x10`, is not called by this clip, so the action is not stopped at the end.
The installed background clips use a different class,
[RaptureBgActionClip](cut-bg-action-clip.md).

## Installed records

OBSERVED. A search of every file under `client/` and `data/` looked for the
twelve class names followed by NUL, with any longer name that ends in one of them
counted apart. It reads names that are stored uncompressed at any depth of a
container.

| Name | `client/` | `data/` |
| --- | ---: | ---: |
| `PhysicsEnableDrawClip` | 8,758 | 0 |
| `CullingOnOffClip` | 19 | 0 |
| `LaySEClip` | 0 | 765 |
| the other ten names | 0 | 0 |

The counts are class table entries, not records. PhysicsPauseClip,
PhysicsResetClip, PhysicsCollectEnableClip, WindClip, WindParamClip, SEClip,
SEVolumeClip, EffectTurnOffClip, ClippingClip and BGActionClip have no installed
use within this search. The text `SEClip` also occurs six times as an XML
element value in `client/chara/mon/m051/act/emp_emp/bid/base/0000`. Those are not
class table entries. `LaySEClip` belongs to the
[layout clips](layout-scheduler-clips.md#sound-clips).

### PhysicsEnableDrawClip payloads

The [container page](acb-mcb-container-layouts.md#clip-classes) counts the
records and sizes. They are in 4,716 files: 7,378 records under
`client/chara/pc`, 95 under `client/chara/mon`, 1,281 under `client/cut` and 4
under `client/vfx`. All are in MCB containers.

OBSERVED. In all 8,758 records the record size equals `0x14` plus the sum of
`7 + L`, rounded up to 4. This is the length that slot 29 computes. Every name
field holds a NUL.

| Record bytes | Entries | Records | Groups named |
| ---: | ---: | ---: | --- |
| 48 | 1 | 1,164 | `b_base_buki_sebo_l` |
| 76 | 2 | 303 | `b_base_buki_sebo_l`, `b_base_buki_sebo_r` |
| 128 | 4 | 1 | the `buki` and `buki2` groups at `kosi`, left and right |
| 184 | 6 | 2,419 | the four `kosi` groups and the two `sebo` groups |
| 184 | 7 | 1 | `b_base_maedare_l`, four `b_base_pch` groups and two `kosi_l` groups |
| 312 | 12 | 4,837 | the six groups of the 184 byte form, `b_base_skirt`, `b_base_maedare` and `b_base_pch_l`, `_r`, `_b`, `_f` |
| 356 | 14 | 27 | the twelve above, `b_base_pch_f_l` and `b_base_pch_f_r` |
| 364 | 18 | 6 | `b_base_kami` and seventeen `b_hir_ke` groups |

The 312 byte form has two orders of the same twelve names, with 4,589 and 248
records. The `kosi` names are `b_base_buki_kosi_l`, `b_base_buki_kosi_r`,
`b_base_buki2_kosi_l` and `b_base_buki2_kosi_r`. INFERRED from the names: `buki`
is the weapon, `kosi` the waist, `sebo` the back, `maedare` and `pch` are front
cloth and pouches, and `kami` and `ke` are hair.

OBSERVED. The mode is 1 in all 74,825 entries. The time is 100000 ticks, one
third of a second, in 74,328 entries and 0 in 497. The flag byte is 4 in 836
entries and 0 in 73,989. `D+0x11` is 0. The 836 entries are in 76 records of 312
bytes, 42 under `client/chara/pc` and 34 under `client/cut/mot`. As the manager
step does not read the bit, those records behave like the others outside the
flush path.

OBSERVED. `D+0x12` equals the end tick of its block divided by 10000 in 6,806
records, is lower in 1,880 and higher in 72. The start tick is 0 in 8,352
records. So most of these clips cover a whole motion. Of the 406 records with a
later start, the start frame plus `D+0x12` equals the block end in 168 and is
below it in 238.

## Limits and open items

- The search does not see names inside compressed data.
- The reader of byte `+0x7A5` that CullingOnOffClip writes, and so which value
  turns culling on.
- The object behind actor virtual `+0x11C` and its virtual `+0x84` for
  ClippingClip.
- The value of clip `+0x40` of RapturePhysicsEnableDrawClip before its begin.
- The meaning of modes 2 and 3, and of flag bit 1, which no listener method read
  here uses.
- The meaning of the actor bits at `+0x2B70` that gate the manager.
- The second manager at CharaActor `+0x1264`, which is stepped beside this one
  (`0x00660C8F`), was not read.
- The role of the f32 at SEClip D+`0x20` beyond the listener calls that take it.
- Whether a listener other than `CutSoundListener` is ever in holder slot 8 for
  SEClip.
- Whether the doubled factor in SEVolumeClip is intended.
- Client behavior in a running game.
