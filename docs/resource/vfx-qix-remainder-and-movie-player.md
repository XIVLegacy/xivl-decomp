# Movie player, VFX manager phases and remaining Qix classes

[Documentation index](../README.md) | [VFX effect runtime](vfx-effect-runtime.md) | [Frame task phases](../script/frame-task-phase-table.md)

This page records the movie player path, the bodies of the QixManager phase
targets, the VFX model animation and instance records, the debug file loaders,
and the construction sites of Qix classes that no other page covers.

## Identity and method

The executable is FINAL FANTASY XIV 1.23b `ffxivgame.exe`, 15996808 bytes,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
PE32 image base `0x00400000`. Addresses are VAs. The observations come from
static disassembly with Capstone, Ghidra cross references, and a scan of the
image for relative calls, relative jumps and address dwords. No client was run.
STATIC means read from instructions or data. INFERRED means a consequence that
the reads do not close. UNKNOWN means unresolved. An empty cross reference
result is reported as such and does not prove absence.

## Movie player

[Registered media query](scene-frame-rate-setting.md#registered-media-query)
records the media service, the player factory and the playing query that holds
the scene rate.

### Media API

STATIC. The player table is `0x0113C39C`. Open is `0x00E12C00`, and the graph
builder is `0x00E12510`. The path is DirectShow with a custom surface allocator:

1. Create a Filter Graph Manager (class identifier at `0x0113CA94`, call at
   `0x00E12581`).
2. Create a Video Mixing Renderer 9 (class identifier at `0x0113CA84`, call at
   `0x00E1259E`). Set rendering mode 4, renderless (`0x00E125E8`), and 16
   streams (`0x00E125FC`).
3. Construct the client `TextureRenderer` (`0x00E130B0`, call at `0x00E1264E`)
   and pass it as the surface allocator (`0x00E1266C`).
4. Add the renderer under the name at `0x0113C344` (`0x00E1269C`).
5. Create a DMO wrapper filter through `0x00E12400` (call at `0x00E126C0`),
   set the property `_HIRESOUTPUT` (`0x0113C328`) to true, and add the filter as
   `WMA Filter` (`0x0113C310`).
6. Call RenderFile with the path (`0x00E126DC`), then set the start position to
   zero (`0x00E126FF`).

A negative result from a step ends the build with that result. Play is
`0x00E127C0`, Pause is `0x00E127E0`, Stop is `0x00E12820` and Close is
`0x00E12D20`.

### File and caller

STATIC. The `PhaseDemo` constructor `0x006A7B40` pushes resource `0x8AD00000`
(`0x006A7C1F`), formats its path through `0x0044B3A0`, and calls the open helper
`0x00CC6E40` with a pause argument of 1 (`0x006A7C31`). That call is the only
reference found to `0x00CC6E40`. No cutscene or script caller was found. The
constructor then passes resource `0x03A2000F` (`0x006A7C48`) to slot `+0x0C` of
the object that later returns the `_movie` sheet.

The installed `data/8A/D0/00/00.DAT` is 622881295 bytes and starts with an ASF
header. The header declares a play duration of 4425060000 units of 100
nanoseconds, a 3000 millisecond preroll, one 1280 by 720 `WMV3` video stream,
and one audio stream with format tag `0x162`, 6 channels and 44100 Hz.
`data/03/A2/00/0F.DAT` is present with 2121 bytes. Its content was not decoded.

### What starts it

STATIC. The phase factory `0x0055E010` builds `PhaseDemo` for two phase numbers:

| Phase | Next phase passed | Site | Requested by |
| ---: | ---: | --- | --- |
| `0x12` | `0x10`, `PhaseInstall` (`0x006A8650`) | `0x0055E371` | `InstallTitleMenu`: its `Button_Movie` click handler `0x008816F0` and its idle check `0x00881720`. Also `0x00881460` |
| `0x16` | `0x0A`, constructor `0x006B3210` | `0x0055E400` | The title screen |

The title handler `0x00886610` stores choice 1. Later `0x00886050` maps choice 1
to phase `0x16` and requests it (`0x008860FD`). The buttons are on
[bootup phase owners](bootup-phase-owners.md#title-screen).

`InstallTitleMenu` has the primary table `0x0105144C`. Its slot `+0x10`,
`0x00881AA0`, finds a second `Button_Movie` (`0x00881B13`), attaches
`0x008816F0` to it (`0x00881BB9`), and stores the current time in seconds at
`+0x220` (`0x00881BF2`). Slot `+0x04` of the secondary table `0x01051440` is the
idle check. It requests the movie once 30 seconds have passed since that time
(`0x00881730`). No reference to `0x00881460` was found.

### Subtitles and pause

STATIC. The movie opens paused. The `PhaseDemo` update `0x006A8250` requests the
`_movie` sheet (`0x006A82C3`) and reads its first row through `0x006A7FA0`. When
it has a row it releases the pause (`0x006A8327`). It scales the playback
position by 0.001 (`0x00FD1AC8`) and by 0.01 (`0x00FD1AC0`), and compares the
result with row column 4 for the start (`0x006A83BD`) and column 5 for the end
(`0x006A8360`). The player reports microseconds (`0x00E12950`), so the two sheet
columns are in tenths of a second. INFERRED for the unit.

### Drawing

STATIC. The task body `0x004E8AB0` calls the player draw wrapper `0x00ABD340`
(`0x004E8AFC`) before it calls the world object (`0x004E8B0F`). It is registered
under `DRAW_RAPTURE_WORLD_RAPTURE` (`0x004EA9CB`), not under `DRAW_MOVIE`. The
player draw `0x00E12A50` requires the playing byte and a current surface from
the `TextureRenderer`. It calls `0x00418590` (`0x00E12B05`), which computes a
centred 16:9 rectangle and copies the surface through `0x0041F020`.

### End, skip and failure

STATIC. The scene update `0x004E9700` calls the end check (`0x004E99EA`). The
check `0x00E12840` compares the current position with the stop position. When the
stop position is reached it stops the graph and clears the active, playing and
paused bytes. `PhaseDemo` then finds the player not playing and requests its
next phase (`0x006A827A..0x006A82A9`). Its destructor body `0x006A7EC0` stops
and closes the player through `0x00CC6E80` (`0x006A7F3C`).

STATIC. Open stores a failed build as an inactive player
(`0x00E12D0B..0x00E12D14`), and the open helper returns 1 regardless. The same
`PhaseDemo` test covers an inactive player. INFERRED: a missing file or any other
build failure ends the phase on its first update, with no message call in the
traced path. After a RenderFile failure the control interface is already stored,
so Play can still run the graph. The inactive byte still ends the phase.

STATIC. Slot `+0x0C` of the `PhaseDemo` table `0x00FD1AA0` is `0x006A7FE0`, which
requests the next phase. No caller of that slot was found, so the skip input is
UNKNOWN.

## QixManager phase targets

[Frame task phases](../script/frame-task-phase-table.md) records the task records
and their targets. This section records the bodies. `0x00A4C0B0` creates the
manager and stores it at `0x01367F44`. Its fields used here are the stage number
at `+0x64`, the context at `+0x6C`, the time delta at `+0x74`, the debug drawer
at `+0x7C` and the pack player at `+0x88`. The context table is `0x010B78D4`.

STATIC. The rows group by update, interval and draw, not by scheduler order:

| Phase | Body | Work |
| --- | --- | --- |
| `UPDATE_VFX_BEGIN` | `0x00BAAF40` | Sets stage 2 only |
| `UPDATE_VFX_QIX_ROOT` | `0x00BAB260` | Clears profile counters, stores the delta, calls context slot `+0x08` with it |
| `UPDATE_VFX_GRAPH_HIGH` | `0x00BAAF60` | Sets stage 6 only |
| `UPDATE_VFX_QIX_HIGH` | `0x00BAAF50` | Sets stage 10 only |
| `UPDATE_VFX_GRAPH_LOW` | `0x00BAB370` | Calls context slot `+0x24` with the delta |
| `UPDATE_VFX_QIX_LOW` | `0x00BAB2F0` | Calls context slot `+0x0C` with the delta |
| `UPDATE_VFX_QIX_DRAW_CONSTRUCT` | `0x00BAB3F0` | Calls context slot `+0x10` |
| `INTERVAL_VFX_SETTLE` | `0x00BAB1C0` | Calls context slot `+0x14` |
| `INTERVAL_VFX_ENDED_GC` | `0x00BAAFA0` | Calls context slot `+0x1C`, then updates the pack player when it is not null |
| `DRAW_VFX_D3_DEBUG` | `0x00BAAFE0` | Needs a debug byte. Runs the debug drawer, then context slot `+0x20` |
| `DRAW_VFX_D2_DEBUG` | `0x00BAB030` | Runs the debug drawer, then sets stage 0 |

The two HIGH bodies do no update work, so the root and LOW bodies carry it.

### Time step and pause

STATIC. The root, graph LOW and qix LOW bodies pass the stored delta. When the
float at `0x01367F48` is above zero (`0x00F62F70`) they instead pass the
truncated quotient of 300000 and that float. The reads are at `0x00BAB2AC`,
`0x00BAB327` and `0x00BAB3A7`. No writer of the float was found. No body in the
table tests a pause flag. The tick source, its zero gate and the scale of each
effect are on the [runtime page](vfx-effect-runtime.md).

## Model animation records

The [vmdl root](vfx-drawresource-and-shaders.md) carries an optional animation
chunk. Its tag is the dword `0x76667861` (`0x00C09871`), which is the bytes `axfv`
in a little endian file and `vfxa` in a big endian file. A byte search of the
140,179 `data` files other than the movie found `axfv` in four files and `vfxa` in
none. Compressed content was not expanded. All four are `SEDBvmdl` resources with
root variant 1, and the root pointer selects the chunk. Each chunk is version 4,
and every channel has kind 3, attribute `0x1B`, step 1 and a nonzero byte `+9`:

| File | Channels | Keys per set | Start | End |
| --- | ---: | ---: | ---: | ---: |
| `data/89/83/00/00.DAT` | 1 | 32 | 0 | 31 |
| `data/89/83/00/01.DAT` | 1 | 32 | 0 | 31 |
| `data/89/9B/00/00.DAT` | 1 | 32 | 0 | 31 |
| `data/89/8E/00/00.DAT` | 4 | 1 | 0 | 0 |

Both floats of every key equal the key index.

STATIC, for major version 3 and above:

| Record | Size | Content | Routine |
| --- | --- | --- | --- |
| AnimationKey | 8 | Two floats. The second is the value the sampler returns | `0x00C089B0` |
| AnimationKeySet | 8 plus keys | A dword, a key count, then the keys | `0x00C09200` |
| Animation | variable | A dword, a child count (s16), five byte fields at `+6..+0xA`, floats at `+0x0C` (step), `+0x10` (start) and `+0x14` (end), four index values from `+0x18`, then child indices | `0x00C09370` |

Below major version 3 a key is 17 bytes (`0x00C08950`).

### Channels and sampling

STATIC. `0x00C1CF70` builds one 64-byte channel per animation. A key set index
comes from animation `+0x1A`. Byte `+6` gives the channel kind and byte `+7` the
attribute. A zero byte at `+9` makes the channel repeat. No channel in the four
files repeats.

The sampler does not interpolate. `0x00C1EC70` takes the truncated time minus the
truncated start as the key index. `0x00C1ECF0` returns the value of that key, and
both of its fraction branches return the same key. Past the last key it returns
the last key, or the first key under negative speed. The sampler does not read
the first float of a key. A repeating channel wraps by the truncated length `end
- start + step` (`0x00C1CA50`).

### Targets

STATIC. The model resource slot `+0x3C`, `0x00C160C0`, resolves channel targets.
Kind 0 selects a 0x90-byte entry at model `+0x7C`, kind 2 a 0x38-byte entry at
`+0x64`, and kind 3 a 0x3C-byte entry at `+0x68`. Other kinds get no target. The
constructors name the last two as `VfxSinglePrimitiveBuffer` (`0x00C1E580`) and
`VfxMultPrimitiveBuffer` (`0x00C1E700`).

The update `0x00C1C430` acts only on kinds 2 and 3. It calls target slot `+8`
with the truncated key value when the attribute is `0x1B`, the channel has
started and byte `+0x3B` of the channel is not 1. Otherwise it passes -1. A
finished channel that does not repeat also passes -1, unless its current time
equals its start (`0x00C1C49D..0x00C1C4B4`).

- The single buffer slot `0x0080FA00` ignores the value.
- The multiple buffer slot `0x00C1E860` stores it at `+0x30`. The draw
  `0x00C1E730` uses it as an index into the array at `+0x38` and draws nothing
  for -1.

A kind 3 channel is thus a stepped selection of one primitive buffer. No channel
kind writes a shader constant in this update.

The model resource slot `+0x48`, `0x00C16870`, splits a frame number. It passes
the truncated frame to the animation update. It writes the fraction into the
shared value area once per material, through the index byte at `0x01308688`.

## Instance and index group records

STATIC, for major version 3 and above:

| Record | Content | Routine |
| --- | --- | --- |
| InstanceValue | 21 floats as seven triples, then an index value | `0x00C07030` |
| IndexGroupValue | A count, an index value, 26 bytes that the reader skips, then six arrays of count dwords from `+0x20`. The last array is copied as floats | `0x00C07420` |
| MultiIndexGroupValue | A count, an index value, 2 bytes that the reader skips, then count index values | `0x00C07C40` |

`0x00C15110` turns the chunk into a runtime resource:

- Each InstanceValue becomes a 0x70-byte record. The first six triples go to the
  matrix builder `0x00C1D9B0` (`0x00C1575C`). Its last vector argument is the
  seventh triple of the first record, for every record (`0x00C156A4`). The seventh
  triple is also stored at record `+0x50` with a fourth component of 1. The index value selects a
  resource identifier, which `0x00C14400` parses to a pair of numbers at record
  `+0x60`. The name `Default` gives zero for both.
- Each IndexGroupValue element becomes a 16-byte entry of five 16-bit indices and
  a float at `+0x0C` (`0x00C15880..0x00C158F9`).
- Each MultiIndexGroupValue element becomes a 16-bit index
  (`0x00C15A23..0x00C15A29`).

The model builder `0x00BE2600` copies 16 bytes from `+0x50` of the first instance
record to model `+0x44` (`0x00BE2A99..0x00BE2AAB`). The meaning of the triples,
of the five indices and of the group float is UNKNOWN.

## Debug and pack loaders

STATIC. The loose pack path is present but does not list files. The directory
constructor `0x00BE61E0` lists subdirectories through `0x00E3F930` and
`.veff.pkl` files through `0x00E3F960`. Both forward to `0x00E3F8C0`, which logs
the literal `non impl.` (`0x0113E7D0`), raises an assertion and returns false.

STATIC. The pack player `VeffbinPlayer` has its constructor `0x00BD0510` called
only from `0x00BAB130`, which stores it at manager `+0x88`. The manager
initializer clears that field (`0x00BABD45`). No relative call, relative jump or
address dword for `0x00BAB130` or for the player setup `0x00BD0640` was found in
the image. The debug input routine tests the field for null before
it starts playback (`0x00BB2A09..0x00BB2A17`). INFERRED: this path is not
reachable in retail.

STATIC. `PackResourceManager` is constructed in retail. The RaptureWorld
constructor calls `0x007C9DC0` at `0x0060CC19`. When no instance exists, that
routine calls the factory `0x007C9C50`, which calls the constructor `0x008C52F0`
(`0x007C9D12`). The first three slots of its table
`0x0105AB44` are stubs: `0x008C5290` and `0x008C52B0` return false and
`0x008C52A0` returns nothing. No load of a loose file was found in those slots.
Other uses of its file container (`0x008C6D80`) were not traced.

## Remaining Qix classes

A site is a call to the constructor, and the table is the primary one. STATIC for
the site. Whether each site runs in a given session is not traced. The list is not
a complete census of the Qix RTTI names.

| Class | Table | Constructor | Site |
| --- | --- | --- | --- |
| `Debug::StateManager` | `0x010BCB64` | `0x00BB2EE0` | `0x00BABD2C`, manager initializer |
| `Debug::Player::VeffbinPlayer` | `0x010C6920` | `0x00BD0510` | `0x00BAB180`, no caller found above it |
| `Thread::ThreadManager` | `0x010BE8EC` | `0x00BB91C0` | `0x00BAD8F9`, context constructor |
| `Thread::EffectThread` | `0x010C7F88` | `0x00BD63F0` | `0x00BB9608` |
| `Thread::BaseThread` | `0x010CB0EC` | `0x00BDCE70` | `0x00BD6419`, as the EffectThread base |
| `Draw::ScreenManager` | `0x010BEE8C` | `0x00BBA740` | `0x00BAEB54` |
| `Node::ProjectionMappingCollector` | `0x010C7E3C` | `0x00BD5760` | `0x00BAD638`, context constructor |
| `Node::ProjectionMappingCaster` | `0x010C7E2C` | `0x00BE8F10` | `0x00BD567D` |
| `Node::ProjectionMappingCasterDrawTag` | `0x010C7DC4` | `0x00BE87A0` | `0x00BE8F45`, inside the caster |
| `Node::ProjectionMappingReceiverDrawTag` | `0x010C7DF8` | `0x00BE8800` | `0x00BE8F55`, inside the caster |
| `Resource::QixDummyModel` | `0x010CDDD4` | `0x00BDFE60` | `0x00BC40E3` |
| `Resource::QixDummyTexture` | `0x010CE43C` | `0x00BE41A0` | `0x00BC5323` |
| `Resource::QixModel` | `0x010CE074` | `0x00BE04C0` | `0x00BC4421` |
| `Resource::QixTexture` | `0x010CE2F0` | `0x00BE3EF0` | `0x00BC54B8`, and `0x00BE41C6` as the QixDummyTexture base |
| `Pool::UnitInstancePool` | `0x010CED6C` | `0x00BE7520` | `0x00BD6E64` |
| `Graph::RingGenesisBuffer` | `0x010CF028` | `0x00BE8380` | `0x00BD4D91` |
| `Graph::SureGenesisBuffer` | `0x010CEF54` | `0x00BE8100` | `0x00BD4DDC` |
| `Node::QixDrawableObject` | `0x010CE79C` | `0x00BE5C50` | `0x00BCE23C` |
| `Node::QixDrawTag` | `0x010D0B14` | `0x00BF74D0` | `0x00BE5CBA` |
| `Node::QixSpliteDrawableObject` | `0x010CFF1C` | `0x00BF5B30` | `0x00BD81D7`, Sprite constructor |
| `Node::QixSpliteDrawTag` | `0x010CFE8C` | `0x00BF5C30` | `0x00BD81E9`, Sprite constructor |
| `Draw::EffectDrawableObject` | `0x010CA62C` | `0x00BDB0F0` | `0x00BB4F9B` |
| `Node::EffectDrawTag` | `0x010D05AC` | `0x00BF6710` | `0x00BDB14C`, inside EffectDrawableObject |
| `Sprite` | `0x010C90EC` | `0x00BD8140` | `0x00BD82D6` |
| `EffectCullingObject` | `0x010CAFA0` | `0x00BDCB20` | `0x00BB719D` |
| `Map::ControlModuleMap` | `0x010C8848` | `0x00BD7650` | `0x00BADEE3` |
| `ExResource::ExResourceManager` | `0x010C8170` | `0x00BD6D00` | `0x00BAD6B9`, context constructor |
| `CDevContext` | `0x010B78D4` | `0x00B9A600` | `0x00B9490F` |
| `DefaultContext` | `0x010C3604` | `0x00BC3AA0` | `0x00B9A623`, as the CDevContext base, and `0x00BAB882` |
| `CDevWorld` | `0x010B80AC` | `0x00B9B970` | `0x00B94D41` |
| `CDevHandleAdapter` | `0x010B96BC` | `0x00B9F580` | `0x00B9B9CB` |
| `CDevGroupEffect` | `0x010B8D8C` | `0x00B9E340` | `0x00B9E449` |
| `Sgnode::RootResourceSgnode` | `0x010B913C` | `0x00B9E7D0` | `0x00B95FE5` |
| `QixFindResourceManager` | `0x0105AF6C` | `0x008C7E20` | `0x007CC610` |
| `Controls::Resource::LocusShape` | `0x011272E0` | `0x00D9D3C0` | `0x00D7AB82` and `0x00D7C769` |
| `Controls::Resource::QixShape` | `0x01127450` | `0x00D9DC60` | `0x00D9D3C3`, as the LocusShape base |

## Limits

- Every result is static. Playback, timing and failure behavior were not
  observed in a running client.
- The input that skips the movie and the writer of the debug rate float are
  UNKNOWN.
- The older record versions and the consumers of the index groups were not
  traced to a conclusion.
- Scheduler order and the internals of the context slots are outside this page.
