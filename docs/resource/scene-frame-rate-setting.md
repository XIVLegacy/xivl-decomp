# Scene frame-rate setting consumer

At startup, SceneThreadImpl copies the selected `config.sys` rate from
SystemConfig. A type-6 ScenePacket can replace that rate. The bound
INTERVAL_FRAMEWORK_SWAP callback computes an integer microsecond period from
the selected positive rate and waits against timeGetTime. Measured display
cadence and the D3D Present boundary remain outside this trace.

## Input and method

The input is retail 1.23b `ffxivgame.exe`, build `2012.09.19.0001`, PE32 x86,
image base `0x00400000`, 15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
All addresses below are absolute VAs. Ghidra supplied the focused function
and table leads. Section-mapped PE reads and LLVM COFF disassembly checked
instructions, callback records, imports and constants. Authored positive-rate
vectors checked the integer periods. No original client was executed.

The [configuration store](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/user-config-store-contract.md#group-4-lua-group-5)
registers GameConfig native group 4/key 8 as draw_frame_rate, default 60.
The [System configuration contract](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/config-system-widget-contract.md)
owns the work-64 UI selection and GameManager changed-value publication.
Native helper `0x004B4F70` reads that group/key, and GameManager
`0x00560FE0` constructs key 0/type 6/size 4 through `0x004EC130` and
submits through `0x004D6780` when its retained value changes.

## SceneThreadImpl type-6 application

STATIC. The [SceneModule queue and scene pump](attribute-resource-and-scene-binding.md#container-command-39-and-non-cut-activation)
join the element's retained poster to SceneThreadImpl and its packet ring.
In that pump, `0x004E9700`, the command switch reads the u16 at record
`+0x94`, subtracts 3 and dispatches through table `0x004E9A14`
(`0x004E97F0..0x004E9803`). Its index 3, command 6, selects
`0x004E98AD`. It reads the size at `+0x96`. A size at most `0x78`
uses the first inline dword at `+0x10` and stores it to thread `T+0x424`
at `0x004E98C9`. A larger size dereferences the pointer at `+0x10`
and stores its first dword at `0x004E98BC`.

This branch has no actor-key comparison or value clamp. The named producer's
size-4 packet supplies the inline case. These observations do not qualify
truncated or malformed records. The branch updates the rate field. It does
not reset the wait callback's retained timestamp or call a graphics present
operation on this branch.

## Bound swap callback

STATIC. SceneThreadImpl primary table `0x00F931D4`, identified by RTTI
`Application::Scene::SceneThreadImpl`, has slot 35 at `0x00F93260`
pointing to `0x004E8D40`. Its framework base constructor `0x00A4A730`
binds an INTERVAL_FRAMEWORK_SWAP record at owner `+0x340`
(`0x00A4ABB0..0x00A4ABEC`). The record retains the owner at `+0x0C`,
member thunk `0x00A4B0E0` at `+0x10`, zero adjustment at `+0x14`,
and key 520 from `0x01093720` at `+0x18`. The string pointer at
`0x01093724` names that record.

The record's callback `0x004EB9A0` adds its member adjustment to the
supplied receiver and tailcalls the member function. Thunk `0x00A4B0E0`
loads the receiver's primary table and tailcalls virtual `+0x8C`, slot 35.
With the bound receiver and SceneThreadImpl table retained, this reaches
`0x004E8D40` on the same T whose rate the packet pump updates. The
registered record is a static invocation join. Runtime task admission,
concurrent replacement and actual callback cadence are not observations.

## Rate selection and wait period

STATIC. The callback reads the current rate from `T+0x424` at
`0x004E8D97` only when both conditions hold:

- The low byte returned by `0x00ABD1C0` is zero.
- The integer read from the retained config object `T+0x41C`, group 2/key 8,
  fallback 0, is outside 4 through 6. The range test is unsigned subtraction
  by 4 followed by comparison with 2 (`0x004E8D7A..0x004E8D91`).

Otherwise it uses 30 at `0x004E8EA7`. The retained config pointer is the
SystemConfig constructor input described below, separate from the GameConfig
value carried by command 6. The service query reaches the registered media
player described below.

For positive selected rate r, the unsigned division at `0x004E8DF2` computes
`floor(1000000 / r)`. The operands at `0x004E8DE5..0x004E8DF2`
carry zero high words. The callback samples the imported timeGetTime at
IAT `0x00F3E55C` and multiplies its milliseconds by 1000. It retains a
64-bit timestamp in globals `0x013302A0/0x013302A4`, initialized under
flag `0x013302A8`. The bounded 30 and 60 settings yield periods 33333
and 16666 microseconds, respectively.

Sleep is imported at IAT `0x00F3E1C8`. The callback uses it in its wait
branches, including a one-millisecond sleep when the sampled clock is behind
the retained timestamp or the period has already elapsed. The ordinary
under-period path uses remaining whole milliseconds. Its longer path
resamples the clock.
The timestamp is retained across accepted rate changes. This establishes
an interval-wait consumer, not a simulation delta, animation clock or exact
achieved rate. Zero and invalid settings are outside the positive-rate case.

## Presentation boundary

After its wait and timestamp update, the callback calls `0x00A48A70` at
`0x004E8F90`. That base method returns immediately. It can then call
`0x0061C9A0` on the nonnull `+0x80` object of the current world's
actor container (`0x004E8F95..0x004E8FAA`).
This finding does not identify a D3D Present call or result at either edge.
The [final gamma blit](present-gamma-blit.md) is a separate rendering contract.
Its complete ordering against this callback, fullscreen selection, display
synchronization, device blocking and other renderer limits remain open.

## Retained SystemConfig input

STATIC. Main constructor `0x00401750` constructs Rapture at `Main+0x30`
and SystemConfig at `Main+0x3A0`, calling `0x004B8640` at `0x0040179D`.
The SystemConfig constructor writes table `0x00F90A50`, identified by RTTI
`.?AVSystemConfig@Misc@Application@@`. Rapture constructor `0x004B3B50`
writes table `0x00F8CC1C` to its interface at component `+0x04`
(`0x004B3B9C`). That table's first slot is `0x004B2DF0`.

Main initialization keeps `Main+0x3A0` in ESI from `0x00402C01` and
pushes it as the second argument to the `Main+0x34` interface's slot-0
call at `0x00403546..0x0040354B`. Rapture initialization `0x004B2DF0`
loads that argument into ESI at `0x004B2E2B` and passes it as the first
argument to SceneModule constructor `0x004E81A0` at `0x004B356B`.
SceneModule forwards it to SceneThread constructor `0x004EAC80` at
`0x004E81F8`. SceneThread inserts its own receiver before that argument
when calling SceneThreadImpl constructor `0x004EA870` at `0x004EAD17`.
SceneThreadImpl loads this second incoming argument at `0x004EA947` and
stores it to `T+0x41C` at `0x004EA956`.

The [System store](https://github.com/XIVLegacy/xivl-client-structs/blob/14d9964eb983c25852e5147e1fb2a59254a42fb0/docs/user-config-store-contract.md#system-store)
registers native group 2/key 8 as `gamemode`, type 1, min 0, max 8 and
default 2. The registration is `0x004B937B -> 0x00443CF0`, with the
name literal at `0x00F8FF08`. Its record is array `+0x34E0`, its retained
int is array `+0x3540`, and its default is array `+0x3544`. The constructor
default passes the callback's outside-4-through-6 predicate. The callback
samples the retained value.

The shared int setter `0x00443DD0` writes record `+0x60` at
`0x00443DEF`. Int reset `0x00443DA0` copies the default there for type 1
at `0x00443DC0..0x00443DC3`. The shared config parser `0x004448E0`
can write a parsed fourth token there at `0x00444B4A`. A current writer or override value for this System record remains open.
The [Lua config targets](https://github.com/XIVLegacy/xivl-client-structs/blob/14d9964eb983c25852e5147e1fb2a59254a42fb0/docs/user-config-store-contract.md#record-model)
resolve GameConfig.

## Startup rate and type-6 replacement

STATIC. The [startup consumer](../input/system-configuration-consumers.md#direct-startup-joins)
uses normalized `config.sys` offset `0x44` as an index into
`[60, 30, 20, 15, 10]` at `0x00403412..0x00403441`. The writer at
`0x0040344C` passes the selected dword to `0x00443DD0` with group 9,
key 10 and the SystemConfig receiver in ECX. Its receiver is the same
`Main+0x3A0` member passed to the scene constructor. SceneThreadImpl
reads its group 9/key 10 `scene_frame_rate` through `0x00443E40` at
`0x004EA96E` and stores the result to `T+0x424` at `0x004EA973`.
At `0x004E98BC` and `0x004E98C9`, the type-6 consumer replaces that
same dword. The ordinary callback arm at `0x004E8D97` reads the
current dword directly. The applied packet value controls that wait even
when it exceeds the startup rate.

The [GameManager publication contract](https://github.com/XIVLegacy/xivl-client-scripts/blob/d4ab5822362b7d90a0f6ddf44f6fb8c03ab6168e/docs/config-system-widget-contract.md#gamemanager-publication-of-the-frame-rate-setting)
identifies the separate GameConfig `draw_frame_rate` producer. The constructor
stores 60 in the producer's cache at `0x00560133`. Table slot 6 at
`0x00FA4AC0` selects `0x005628E0`, which calls `0x00560FE0` at
`0x005628E5`. Given the initialized cache and an admitted call, a stored
60 takes the equality skip at `0x00561035`. A stored 30 updates the
cache at `0x00561040` and submits one type-6 packet. Repeated 30 skips
publication. A later changed 60 can publish again and, when applied by
the scene thread, replace the rate.

For example, utility index 2 seeds the scene rate to 20. With the admitted
GameManager samples 60, 30, 30, 60 and application of each submitted
packet, the traced rate field takes the values 20, 30, 30, 60. This is a
static sequence for the named paths. Initial slot admission, the
ordering of its first sample against scene updates and wait callbacks,
and other renderer limit paths remain open.

## Registered media query

STATIC. Helper `0x00ABD1C0` serializes access through critical section
`0x01365B60`, returns zero when global `0x01365B58` is null, and
otherwise loads the player from wrapper `+0x00` and dispatches that player's
virtual `+0x24` (`0x00ABD216..0x00ABD21E`). Wrapper constructor
`0x00ABD750` publishes itself at `0x00ABD7DA`. Its assertion and
qualified method literals at `0x010A8E1C` and `0x010A8E58` identify
`MediaPlayer::s_instance` and
`SQEX::CDev::Engine::Media::Player::MediaPlayer::MediaPlayer`.

Constructor `0x00CC6E90`, identified by table `0x0110DF04` and RTTI
`.?AVCDevMedia@CDev@Sqex@@`, supplies the factory table `0x0110DEF8`
and calls registration `0x00ABD920` at `0x00CC6F0D`. The factory RTTI is
`.?AVDefaultPlayerFactory@Win@Player@Media@Engine@CDev@SQEX@@`.
Wrapper construction calls factory virtual `+0x04` at `0x00ABD7EF`.
The default factory's slot at `0x0110DEFC` selects `0x00E12330`, which
calls player constructor `0x00E129D0` at `0x00E1236D`.

That constructor installs table `0x0113C39C`, identified by RTTI
`.?AVPlayer@Win@0Media@Engine@CDev@SQEX@@`, and clears player byte
`+0x06` at `0x00E129E0`. Its virtual `+0x24` cell `0x0113C3C0`
selects `0x00E128C0`, which returns that byte. Later writers include `0x00E127D7`. The retained byte supplies the current
query result.

The default config and player values satisfy both selected-rate predicates.
A current config value outside 4 through 6 and a false current media query
permit the positive rate stored in `T+0x424`. The selected 30 and 60 interval
calculations depend on those retained values. Achieved cadence remains open.

## Reproduction

Authenticate the executable, then inspect `0x004E9700`, table
`0x004E9A14`, slot cell `0x00F93260`, `0x00A4A730`,
`0x004EB9A0`, `0x00A4B0E0` and `0x004E8D40`. Check the named imports
through the PE import descriptors. Read the rate stores and division operands
from their instructions, keeping the packet type, inline-size branch,
receiver identity, retained config predicate and current rate distinct.
Follow ESI from `0x00402C01` to the startup setter and the
Main-to-SceneThreadImpl constructor arguments. Compare the constructor
store at `0x004EA973` with the two type-6 stores and the callback load.
Check the GameManager cache seed, slot pointer and equality branch.
Check the System record registration, media factory, player table, byte
initialization and getter.
A synthetic rate sequence 60,30,30,60 can test changed publication separately
from the two positive-rate period calculations. It cannot establish original
runtime task delivery, OS scheduling or historical display cadence.
