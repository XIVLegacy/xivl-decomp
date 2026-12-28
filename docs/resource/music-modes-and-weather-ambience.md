# Music levels and weather ambience

SetMusic modes 5 and 6 switch between two mixes of song 5. Modes 7 through 14
set two different kinds of level. Modes 7 through 10 pick a volume level stored
in the song file, and three installed songs carry one. Modes 11 through 14 pick
one of four driver wide stringendo values, which apply to sounds on bus 8. A
mounted player element writes the same file level every update. Weather and
area ambience has no native sound table. A layout clip gates each sound on the
DrawEnv name below the camera, an indoor bit, the layout name, the time and the
selected weather layout. Thunder is a sound definition inside some weather
layouts.

The [music control page](../net/music-control-runtime.md) owns the SetMusic
receiver and its mode table. The
[client music page](client-music-initiators.md) owns the call census, the
cutscene gate, the two parameter cells and the environment sound fade. This
page adds what the level arguments do and how ambience is selected.

## Binary and method

The executable is `ffxivgame.exe`, 15996808 bytes, image base `0x00400000`,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
All addresses are VA. Instructions and constants were decoded with Capstone
from the file bytes. Zword decompile and string lookups served as leads. File
observations are Python standard library reads of the 1.23b installation,
build `2012.09.19.0001`.

## Verdict

| Claim | Tier | Section |
| --- | --- | --- |
| Modes 7 through 10 select level 0 through 3 of the playing stream, and an index at or above the level count does nothing | STATIC | [Stream levels](#stream-levels) |
| A stream with a level block starts at level 0 | STATIC | [Stream levels](#stream-levels) |
| A level in the same packet as a song that is not loaded does not reach that song | STATIC | [Level sent with a new song](#level-sent-with-a-new-song) |
| Of the installed sound files, only songs 64, 83 and 91 have a level block, with two levels each | OBSERVED | [Songs with levels](#songs-with-levels) |
| Modes 5 and 6 request mix state 0 and 1 of a kind 11 sound, and a value sent before the song is loaded is not kept for it | STATIC | [Mix states](#mix-states) |
| Song 5 is the only installed kind 11 sound | OBSERVED | [Mix states](#mix-states) |
| Element states 15 and 91 are the mounted states | INFERRED, nameplate string labels and the mounted resolver | [Mounted driver](#mounted-driver) |
| In those states the element selects level 1 when its float `+0x868` times 30 exceeds speed slot 1, else level 0 | STATIC | [Mounted driver](#mounted-driver) |
| What stores a nonzero value in `+0x868` | UNPROVED | [Mounted driver](#mounted-driver) |
| Modes 11 through 14 select entry 0 through 3 of a driver table, modes 1, 2 and 5 through 10 select entry 0, and modes 3 and 4 leave it | STATIC | [Stringendo levels](#stringendo-levels) |
| The table holds 1.0, 1.23, 1.56 and 2.0 with time 4500, from the driver configuration text | INFERRED, the parser assignment of the text tokens | [Stringendo levels](#stringendo-levels) |
| The value is a playback rate and not a gain | INFERRED, the XAudio2 meaning of the source voice slot | [Stringendo levels](#stringendo-levels) |
| Song 97 is the only installed song on bus 8 | OBSERVED | [Stringendo levels](#stringendo-levels) |
| An environment sound clip selects on DrawEnv name, indoor bit, layout name, time window and weather layout | STATIC | [Ambience selection](#ambience-selection) |
| The selected weather layout changes at weather fraction 0.5 | STATIC | [Weather layout](#weather-layout) |
| Reverb level follows a per DrawEnv list in the Sky layout | STATIC for the code, INFERRED for the Sky layout being the mode one object | [Reverb list](#reverb-list) |
| Thunder sound definitions exist in seven weather layouts, all `wtr_xmas` rows | OBSERVED | [Thunder](#thunder) |
| Native code that plays a thunder sound for a weather ID | NOT FOUND | [Thunder](#thunder) |

## Stream levels

Modes 7 through 10 call `0x004B5740(1, mode - 7)`. The value reaches the
selected handle through `0x00443960`, `0x00B53FD0` and `0x00B5C110`, which
calls sound virtual `+0x78`. The sixteen `Sd::Driver` sound class tables,
`StreamSound` among them, all hold `0x00B6F2D0` there.

A handle that still waits for its sound takes another path. `0x00B53FD0` calls
`0x00B2EB90` for a negative handle, and `0x00B29FD0` keeps the index at
`+0xCC` of the pending object. The pending sound classes send it again after
they create their handle (for example `0x00B40B79..0x00B40B83`). This path
starts only once a sound object exists. A song whose resource is not yet loaded
has none, see [Level sent with a new song](#level-sent-with-a-new-song).

`0x00B6F2D0` returns without action when byte `+0x289` is zero, when the index
is not below the count at `+0x28A`, or when it equals the current index at
`+0x301`. Otherwise it moves the gain ramp at `+0x304` to the float of the new
entry and stores the index. Entries are 16 bytes from `+0x29C`.

| Entry offset | Content |
| --- | --- |
| `+0x00` | f32 level |
| `+0x04` | u32 time word used when the level index rises from this entry |
| `+0x08` | u32 time word used when the level index falls from this entry |

A zero time word sets the gain at once (`0x00B56F10`). Otherwise `0x00B570D0`
takes the low 28 bits as the duration and the top nibble as a curve selector.
The block is a ramp object of vftable `0x010ACB10`. With selector 0 the ramp
is linear: `0x00B570D0` stores the step `(target - current) / duration`, and
slot 2 `0x00B56ED0` adds step times the elapsed delta until the duration runs
out. The four other selector arms of `0x00B57120` were not traced. The words
of the three installed blocks have selector 0, so their level changes are
linear ramps of 500 rising and 2000 falling. The unit is milliseconds
(INFERRED from the driver ramp of the same class, see
[Stringendo levels](#stringendo-levels)).

The loader `0x00B6ED30` reads the block from the sound entry of the container,
whose offset table starts at file offset `0x50` ([bus of a
container](sound-effect-triggers.md#bus-of-a-container)). It copies `0x50`
bytes into object `+0x288` when bit `0x800` of the flags dword at entry `+0x04`
is set (`0x00B6EE59..0x00B6EE7D`). The block starts at entry `+0x10 + a + b`.
`a` is the dword at entry `+0x10` when flag `0x100` is set, else 0. `b` is the
first byte of a 16 byte chunk when flag `0x400` is set, else 0. Block byte `+1`
enables the levels, byte `+2` is the count and the entries start at block
`+0x14`. Byte `+1` holds `0x50` in the three installed blocks, and the code
tests it only for zero. With a nonzero count the loader sets the gain to the
entry 0 level (`0x00B6EE87..0x00B6EE97`).

The level has no packet field of its own. A request for the song the slot
already holds does not restart it, so a mode 7 through 10 packet with that song
ID changes only the level. Modes 1 through 6 and 11 through 14 do not select a
stream level.

### Level sent with a new song

STATIC. The mode 7 through 10 arm `0x004BBD17` calls
`request(ID, 0)` and then, in the same call, `0x004B5740(1, mode - 7)`
(`0x004BBD2C`, `0x004BBD43`). The result for a new song depends on the state of
its request in the module map. The table follows request slot 4, whose use is
INFERRED ([request path](music-song-table.md#request-path)). The miss path of
slot 5 `0x00441F00` queues through the same constructor (`0x004435FD`).

| Request state | What request slot 4 does | Level in the same packet |
| --- | --- | --- |
| Loaded, with a sound ID | The map hit reaches `0x004429D0` at `0x00441C41`, which creates the controller and copies its handle into the slot (`0x00442A47`) before returning | Sent to the new handle |
| Not in the map | `0x00441E96` builds the request, whose constructor `0x00442AA0` queues the play record (`0x00442AF9`). The slot gets no handle until the load callback `0x00443390` replays the queue (`0x00443449`) | Not sent to the new song |

In the second case `0x00B53FD0` finds the slot handle either zero, where it does
nothing (`0x00B54029`), or left from the released song, because the stop
`0x00B52C40` does not write the handle. The index stays in cell `0x0132F324`.
The queued play `0x00443A10` reads neither cell. The new song therefore starts
at level 0. A scan of the image for the two cell addresses finds them only in
`0x004B5740` and the module reset, and a rel32 scan finds three calls of
`0x004B5740`: this mode arm and two in the
[mounted driver](#mounted-driver). The driver is the exception. It selects a
level on every update in a mounted state. Outside those states it sends cell
`0x0132F324` once more while bit 2 of element byte `+0x274` is clear, and that
is the only call that resends a stored cell. That a level sent to a sound
created in the same call takes effect is INFERRED.

A song is not in the map on its first request and after the
[idle reaper](music-song-table.md#failed-load) has removed its entry. A request
that is still loading takes the queue path of `0x004429D0` and behaves as the
second row.

### Songs with levels

A pattern over every `SEDBSSCF` file of the installation, 77694 files, finds
flag `0x800` in three sound entries, all with flags `0x801`.

| Song | File SHA-256 | Level 0 | Level 1 | Time 0 to 1 | Time 1 to 0 |
| ---: | --- | ---: | ---: | ---: | ---: |
| 64 | `98387bb8d3f815776a861723b9bb627d73151e83d315d0e82bcd321fc4f263e2` | 0.45 | 1.0 | 500 | 2000 |
| 83 | `638401f5602f57ced286228b04068af379ccfd5f4be5c224d32bc4e193bd72e4` | 0.3 | 1.0 | 500 | 2000 |
| 91 | `61e038b910f944971d93928595a6c199e2a36e18e13d5a7de2d4ee4c14acbda1` | 0.43 | 1.0 | 500 | 2000 |

For these songs mode 7 is the quiet level and mode 8 is full level. Modes 9 and
10 do nothing. For every other installed song modes 7 through 10 change no
level. The [song name catalog](music-song-names.md) holds the names.

## Mix states

STATIC. Modes 5 and 6 call `0x004B5710` with 0.0 and 1.0 and time 0
(`0x004BBCD6`, `0x004BBD0D`). The value reaches the selected handle through
`0x00443940`, `0x00B53F20` and `0x00B5BFC0`, which calls sound virtual `+0x74`.
For a MonoSound that virtual passes the value on only when byte `+0x331` is set,
which marks [kind 11](sscf-sound-records.md#kind-and-runtime-class)
(`0x00B750D5`). Values 0.0 and 1.0 then request states 0 and 1 of the
[kind 11 mix](sscf-sound-records.md#kind-11-mix-states), and the change waits for
the next mark in the song.

INFERRED. Songs are normally
[loaded whole](sound-stream-codecs.md#whole-or-streamed), which makes song 5 a
MonoSound. For it, mode 5 selects the mix on channels 0 and 1, and mode 6 the mix
on channels 2 and 3. For every other installed song the two modes change no
mix.

STATIC. Both modes first call `request(ID, 0)`, which returns early when the slot
already holds the song (`0x004B767D..0x004B768A`). They then select
[stringendo entry 0](#stringendo-levels) (`0x004BBCC4`, `0x004BBCFB`). A mode 5
or 6 packet with the playing song therefore does not restart it.

STATIC. The value has no parameter cell. With a slot handle of 0 it is dropped
(`0x00B53F74..0x00B53F79`), and with the handle of the released song it goes to
that sound if it still exists. A song that is not loaded when the packet arrives
therefore starts in state 0, as in
[Level sent with a new song](#level-sent-with-a-new-song). A negative handle
keeps the value at `+0xB4` of the pending object and the time at `+0xB8`
(`0x00B29F9D..0x00B29FC4`).

## Mounted driver

The [parameter driver](client-music-initiators.md#parameter-cells)
`0x00588F60` runs for the local element. When the state at `+0xF0` is 15 or 91
it calls `0x004B5740(0, n)` on every update, so it drives the same stream level
as modes 7 through 10. Those two states take the
[nameplate selector](../actor/nameplate-layout-and-attachment.md#attachment-selector)
arm with `EID_NAME_CHO` and `EID_NAME_GB`.

`n` is 1 when f32 `+0x868` times 30.0 (double at `0x00FA7B18`) exceeds the
value `0x0058EB40` returns for slot 1, else 0. That routine searches 16 records
of f32 and u16 slot from `+0x188`, the
[`0x00D0` speed list](../actor/locomotion-selection.md#speed-table), and
returns 0.0 on a miss. Slot 1 is the walk speed. That `+0x868` is the current
speed per tick is INFERRED from this comparison. A scan of `.text` for direct
displacement stores to `+0x868` finds three, at `0x00589481`, `0x0058B647` and
`0x0058BB99`. All three store 0.0, and no store of a computed speed was found.

While mounted, a mode 7 through 10 packet still writes cell 1 and selects the
level once, and the next element update selects the driver's level again. The
first update outside states 15 and 91 sends cell 1 once more. No part of this
driver chooses a song. The mount song comes from a SetMusic packet.

## Stringendo levels

The [control entry](../net/music-control-runtime.md#consumed-mode-values) calls
`0x00B908F0(mode - 11)` for modes 11 through 14 and `0x00B908F0(0)` for modes
1, 2, 5 through 10 and the internal mode `-10000`. The delayed song update of
mode 4 calls it with 0 at `0x004BBE49`. Modes 3 and 4 do not call it
themselves. `0x00B908F0` calls virtual `+0xF8` of the SoundDriver at global
`0x01367D74`. The `SoundDriver` slot is `0x00E38CF0`. It reads entry `n` of two
arrays, a float at `[0x013661C8]` (`0x00B579B0`) and a time word at
`[0x013661C4]` (`0x00B579E0`), and clamps `n` to the last entry. It ramps the
global value at `0x01367118` to the float over the time word (`0x00B59950`).
The driver update copies the ramp value to `0x012FA6E8`
(`0x00B5B241..0x00B5B24B`). The slot
also passes the same pair to a driver effect object (`0x00B5E530`). The
`StringendoEffectXA2` class exists in the image. Its processing was not traced.

The driver setup `0x00B587D2..0x00B58849` fills the count and both arrays from
its configuration record. It stores record `+0x64` at `0x012FA6EC`, the count
from `+0x68`, the floats from `+0x6C` and the time words from `+0x7C`. The
[driver configuration](sound-effect-triggers.md#driver-configuration) text reads
`STRINGENDO_SETTING 8 4`, `STRINGENDO_VOLUMES 1.0 1.23 1.56 2.0` and
`STRINGENDO_FADE_TIMES 4500 4500 4500 4500`, which matches bus 8, four entries,
the floats and the times.

The ramp time is in milliseconds. `SoundDriver` slot 10 `0x00E39890` takes
`0x00555B20`, which is `QueryPerformanceCounter * 1000 /
QueryPerformanceFrequency`, subtracts the previous value and passes the
difference to `0x00B5B1E0`. That routine advances the ramp at `0x01367118`
through `0x00B56ED0`. So a mode 11 through 14 change takes 4.5 seconds.

`0x00B6D2E0` includes the value at `0x012FA6E8` in the product it stores at
`+0x1D0` only when the sound's bus byte equals `0x012FA6EC`
(`0x00B6D2F4..0x00B6D300`). The bus byte comes from sound virtual `+0x90`
(`0x00B70DF0`, object byte `+0x11`). `0x00B6CF66..0x00B6CF7E` multiplies the
product by two more ramp values and calls voice virtual `+0x84` with it, apart
from the volume chain. `VoiceXA2` holds `0x00B89C90` there, which calls source
voice slot `+0x68` with the float and 0. In XAudio2 2.7 that slot is
`SetFrequencyRatio`. Under that reading, INFERRED, modes 11 through 14 play a
bus 8 sound at 1.0, 1.23, 1.56 and 2.0 times its rate, whatever the
configuration keyword is called.

Bus 8 is the `StringendoMUSIC` line and takes the
[music volume](sound-effect-triggers.md#configured-bus-gains). Among song
files 1 through 109, only song 97 names bus 8 (SHA-256
`8287fb7d3224ae0e4f0c50e70a7aa9aeedd05978a03dc6cbc557cc9d7fc997fe`). Modes 11
through 14 therefore have no rate effect on the other songs.

## Ambience selection

### Listener surface

`EnvironmentSoundManager` slot 1 `0x008086B0` casts a segment through the
object at `[[G+0x118]+0x64]`, position `+0x3A0`, where G is what `0x00623C60`
returns. That this is the camera is INFERRED. The segment runs from 1.0 above
to 30.0 below (`0x00F54F70`, `0x00FEE2A8`), query `0x00A95240`. On a miss it
tries the position of virtual `+0x88` of `[G+0x164]`.

A hit goes to `0x007D4130`, the
[position query and DrawEnv lookup](weather-sky-fog-environment-path.md#position-query-0x007db9c0).
The manager keeps three values.

| Manager offset | Value |
| --- | --- |
| `+0x34` | name of the DrawEnv object the hit triangle selects (virtual `+0xA4`) |
| `+0x88` | bit 12 of the hit triangle's attribute word, the indoor flag |
| `+0x8C` | string at `+8` of the settings node of the layout that owns the hit shape |

With no hit the values are kept. The manager does not apply the weather layout
object swap that the screen environment path applies. When the name or the flag
changes, byte `+0x2C` is set until a counter of delta ticks over 300000.0
exceeds 2.0 (`0x008089AA..0x00808A32`). That byte is the argument that shortens
the [environment sound fade](client-music-initiators.md#ambient-layout-sound)
from divisor 3.0 to 1.0. A change of area therefore crossfades three times
faster for that interval.

### Clip conditions

`LayRaptureEnvSoundClip` tick `0x008344A0` asserts its target SE instance only
while all of these hold. The constructor reads record offsets `+0x14`,
`+0x15`, `+0x18` and `+0x38` (`0x008343A6..0x008343D1`). The tick reads start
and end through clip virtuals `+0x1C` (`0x00A21070`, record `+0x04`) and
`+0x20` (`0x00834490`, record `+0x10`).

| Record offset | Condition |
| --- | --- |
| `+0x04`, `+0x10` | start is at or below the tick time and the time is below end |
| `+0x18` | the name equals manager `+0x34` |
| `+0x14` | the byte equals manager `+0x88` |
| `+0x15`, `+0x38` | mode 1 requires the string to equal manager `+0x8C`, mode 2 requires it to differ, mode 0 ignores it |
| none | the SE instance's layout is the selected weather layout |

A pattern scan of the MapLayout files that name the clip class reads 4361
records of this shape, 72 bytes each. The strings used with modes 1 and 2 are
`sea_s0_twn01` and `wil_w0_twn01`, so manager `+0x8C` holds a layout name
(INFERRED). DrawEnv names run over `dwev_NN` values.

The common windows are 0 to 600000, 600000 to 1800000, 1800000 to 2400000 and
0 to 2400000.

### Clip time

STATIC. The clips live in the weather layouts, and the tick above is slot 38
(`+0x98`) of the clip. The weather layout calls that slot with
`(int)(length * phase)`, where phase is the Eorzea time of day and length is
the largest clip end time of the scheduler, see
[time of day](zone-lighting-source-and-time-of-day.md#time-of-day). A clip is
active while `start <= time < end`.

OBSERVED (structure-only read). Of the 133 installed schedulers that hold this
clip, 132 have a largest end of 2400000, so for them 100000 ticks are one
Eorzea hour and the common windows are 0:00 to 6:00, 6:00 to 18:00, 18:00 to
24:00 and all day. Short windows 490000 to 590000 and 1890000 to 1990000 also
occur, which are 4:54 to 5:54 and 18:54 to 19:54. The one other scheduler, in
`data/8C/E6/00/01.DAT`, holds six clips from 0 to 9000000 and is always active.
The `@CBLK` length words read only 9000000 in 130 of the 133 schedulers, and
2400000 or 9000000 in the other 3. That word is not the length the seek uses. A server therefore sets the day and night ambience only through
the clock it gives the client, see
[Eorzea clock source](eorzea-clock-source.md#conversion).

### Weather layout

The last condition compares the instance's layout with what `0x007E4030(0)`
returns on the WeatherManager. That is an object of the
[weather queue](../net/weather-transition-runtime.md#resource-queue-behavior) at
`+0x6C`. With one entry it is that entry. With two it is the older entry while
the weather fraction of `0x007E2330` is below 0.5 (`0x00F62F60`) and the newer
entry from 0.5 on. Ambience therefore switches sets at the middle of a weather
transition, and the per sound fade covers the change.

### Reverb list

`EnvironmentSoundManager` also reads a list from the layout settings node of
the object at `WeatherManager+0x7C`, which is the
[mode one store](../net/weather-transition-runtime.md#mode-one-id-and-wrapper-ordering)
at `0x007E814A`. It rebuilds the list when that layout changes, and only when
bit 2 of the node byte `+0x2C` is set. Each 12 byte source record holds a name,
an f32 level and an indoor byte. It becomes a `DrawEnvReverb` object
(vtable `0x00FF48C4`).

A record is on when its name equals manager `+0x34` and its byte equals the
indoor flag. Slot 1 `0x008081E0` moves its current value toward the level, or
toward 0 when off, by `level * ticks / 300000.0 / 3.0` per update, clamped. The
sum of all current values goes to virtual `+0x24` of the object that
`0x00B8FFA0(0)` returns, through `0x00B55930` (`0x00808C63..0x00808C87`). The
class name indicates a reverb amount (INFERRED).

OBSERVED (structure-only read). Bit 2 of the node byte `+0x2C` is set in all
287 installed layouts, and only the 21 installed Sky layouts hold records,
6 to 18 of them, as a run at node `+0x60` with the count at `+0x64`
(INFERRED that this run is the source list). Each record is a name reference, a
float level and a byte indoor flag. The names are DrawEnv names `dwev_NN`, and
the levels run from 0.05 to 0.4.

### Thunder

Image strings that hold `thunder` belong to UI element names and to the
`Thunder` VFX controls. A string search found no native path from a weather ID
to a thunder sound. A scan of the 287 MapLayout files of the installation for
definition names that contain `thund` or `kaminari` finds these.

| Names | Files |
| --- | --- |
| `sdef_spot_thund_in`, `sdef_spot_thund_out` | `29/B0/00/1A`, `61/5A/00/1D`, `28/D9/00/19` |
| `sdef_thund_in`, `sdef_thund_out` | `25/B1/00/0C`, `92/05/00/0E`, `03/E7/00/0E`, `89/ED/00/0F` |
| `sdef_no_thund` | `AB/F4/00/05` |

The seven layouts in the first two rows are `wtr_xmas` rows of the region table
`03/C0/00/00.DAT`. No definition name containing `thund` was found for
`wtr_bolt` or `wtr_stom`. What their numbered sound definitions sound like, and
how a thunder definition spaces its strikes, are UNPROVED. The
[seasonal weather selectors](city-seasonal-weather-selectors.md) list the
lightning effect names of the same layouts.

## Server implications

- Battle, mount and weather pick no song in the client. The server sends the
  song and restores the earlier one, for example with modes 2 and 3.
- For songs 64, 83 and 91 send mode 8 for the full mix and mode 7 for the quiet
  mix. A mounted client overrides both with its own speed rule.
- Mode 6 selects the second mix of song 5 only once the song has a sound. A
  mode 6 packet that arrives before song 5 is loaded leaves it on the first mix.
- To start song 64, 83 or 91 at full level, send mode 8 again with the same
  song ID after the client has had time to load it. The first packet may leave
  it at level 0. No traced path reports the end of the load to the server, so
  the delay is CALIBRATION.
- Modes 11 through 14 matter only for a sound on bus 8.
- No traced ambience path reads a sound ID from a packet. Selection follows the
  position, the selected weather layout and the clip time window.

## Open

- The writer of a nonzero element float `+0x868`, without which the mounted
  driver always selects level 0.
- The four nonzero ramp selectors.
- The `StringendoEffectXA2` processing.
- Whether a mode 6 packet that also starts song 5, when the song is already
  loaded, takes effect at the first mark (UNPROVED). The chain from the play call
  to the start routine was not followed end to end. A sound that waits for a free
  bus place requests state 0 when it starts.
- Whether retail sends modes 5 through 14, which only a capture can answer.
- The driver parameter behind virtual `+0x24`.
