# Sound playback rules

This page records how the client places a listener, attenuates and pans a
positional sound, limits and stops sounds, fades them, and resolves a sound
number to a bank entry. The classes are those of
`SQEX::CDev::Engine::Sd::Driver` and `SQEX::CDev::Engine::Sd::Layout`.

Related pages hold the inputs and are not restated here:

- [Layout sound objects](layout-sound-objects.md): record fields, the distance
  rule of each class, the point update and the install census.
- [Sound effect triggers](sound-effect-triggers.md): the driver configuration
  text, the bus table and the configured bus gains.
- [Music song table](music-song-table.md): the module request path.

## Identity and method

Executable: retail FINAL FANTASY XIV 1.23b `ffxivgame.exe`, 15996808 bytes,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
image base `0x00400000`. All addresses are VA.

Tools are Capstone x86-32 decodes of the cited ranges, reads of the file-backed
sections for constants, strings and tables, and scans for rel32 calls and for
address dwords. `ghidra` CLI decompilation served only to find ranges.
Class names come from the
[RTTI catalog](../../config/ffxivgame.rtti.json).

STATIC marks a fact read from instructions or referenced data. INFERRED marks a
reading of such facts. MEASURED marks a read of installed files. Channel
measurements use an offline ffmpeg decode of the first 20 s of each file, mapped
back to stream order from the ffmpeg Vorbis layout. All results are static. No
client was run and no output was heard.

## Update order

STATIC. `0x00B8ED30` takes a delta. A negative delta is replaced by the time
since the previous call (`0x00B8ED77..0x00B8ED7F`). It then calls, in order:

1. listener manager slot `+4`, `0x00B4F590`
2. layout manager slot `+0x84`, then slot `+0x88`, `0x00B34C00`
3. slot `+0x18` of the object at `0x01367D7C`, which is not identified
4. sound driver slot `+0x24`

STATIC. The clock is `0x00555B20`. It multiplies the `QueryPerformanceCounter`
value by 1000 and divides by the `QueryPerformanceFrequency` value
(`0x00555B2C..0x00555B5F`, `0x004B3F63`), so the unit is the millisecond. The
driver update `0x00E39890` measures its own delta from the same clock and passes
it to every track (`0x00E39896..0x00E398AB`, `0x00B5B2A0..0x00B5B2BE`).

## Listener

### Selection

STATIC. The listener manager (table `0x010AC64C`) scans its listeners each
update. An enabled listener replaces the current pick when its priority is equal
or higher, so the later of two equal ones wins (`0x00B4F610..0x00B4F655`).
The manager copies the matrix of the pick to `+0x74` and its position to `+0x54`
(`0x00B4F67C..0x00B4F696`).

STATIC. The matrix a listener holds is world to listener. The position getter
`0x00B51690` inverts it and returns the translation row of the inverse. The
matrix setter `0x00B4F180` does not store a matrix with a NaN in its translation
(test `0x009DAEEA`).

### Source

STATIC. `CameraActor` creates a type 2 listener, sets priority 1 and enables it
(`0x0061B850..0x0061B886`). The camera container constructor `0x00A5F090`
creates one with priority 0 and disables it (`0x00A5F0DE..0x00A5F110`). Its
update `0x00A5E990` feeds the listener a matrix of the container.

STATIC. The camera transform builder `0x00617A80` starts from the camera view
matrix at actor `+0x250` (`0x0061822E..0x00618261`) and hands the result to the
listener (`0x006185B1..0x006185DB`). The working eye is `+0x310`, see
[camera transform inputs](../actor/camera-transform-inputs.md).

With no followed object the view matrix is used unchanged, so the listener is at
the eye for every key (`0x006182BF..0x006182CD`). Otherwise the context key at
`+0x434` is tested first, and only other keys reach the test of `+0x448` bit 0.
That bit is the [cutscene takeover](../actor/camera-scripted-control.md#cutscene-takeover)
bit. A first person key therefore keeps its offset while the bit is set.

| Context key | Listener |
|---|---|
| 1, 3, 5, 7 | view matrix composed with a translation of (0, 0, `+0x42C`) (`0x006182D3..0x00618379`) |
| any other, with bit 0 of `+0x448` clear | view rotation with a moved origin, below |
| any other, with that bit set | view matrix unchanged (`0x0061837E..0x00618385`) |

STATIC. Keys 1, 3, 5 and 7 are the
[first person contexts](../actor/camera-input-chain.md#context-keys). `+0x42C` is a
distance along the view Z axis. The `CameraElement` constructor stores -2.0, from
`0x00FA5134`, at element `+0x13C` (`0x0056643F`). Element slot 6 sends it as camera
command 6 (`0x00562663..0x00562684`), and the command stores it at `+0x42C`
(`0x0061A863..0x0061A865`). The [view basis](../actor/camera-transform-inputs.md#view-basis-and-packed-matrix)
has negative Z ahead, so on its ordinary branch the offset is straight behind the
eye:

```text
listener = eye - 2.0 * normalize(target - eye)
```

- The eye is the working eye `+0x310`. The offset follows pitch and yaw, and the
  orientation stays that of the camera.
- This branch reads neither the scale `+0x430` nor the followed position
  (`0x006182F1..0x00618379`).
- The `CameraActor` constructor stores 0.0 (`0x0061B799`). Until the first
  command 6 the listener is at the eye.
- A key change takes effect at once, also while the eye still moves in a blend.

INFERRED. The value stays -2.0 in normal play. The only other writer found for
element `+0x13C` is the setter `0x0055C6E0`, which has no rel32 caller and no
address dword.

STATIC. The moved origin is `0x0061838B..0x006184DF`. P is the position that
slot `+0x88` of the followed object returns, and d is the 3D distance from the
eye to P.

```text
w = clamp(d - 2.0, 0.0, 2.0) * 0.5 * scale
listener = eye + (P - eye) * w
```

`scale` is the float at `+0x430`, which camera command 7 stores
(`0x0061A87F..0x0061A881`). The value 2.0 is at `0x00F62F64` and 0.5 at
`0x00F59898`.

INFERRED. `scale` is `listener_position_scale` divided by 100, by the message 7
path of [Listener scale](layout-sound-objects.md#listener-scale). At 0 the
listener is at the eye. Past 4.0 units it stands at the fraction `scale` of the
way to P. Below 2.0 units it stays at the eye. The orientation is always that of
the camera.

STATIC. The object is the one `0x00616310` returns for the handle at `+0x440`,
or else the object at `[[actor + 0x118] + 0xD0]` (`0x006182A6..0x006182CD`).

## Attenuation after the distance rule

The distance formula, its near and far fields and its clamping are on
[Distance rule](layout-sound-objects.md#distance-rule). The steps below follow
it.

### Rear attenuation

STATIC. `0x00B2A840` changes nothing unless the layout manager pan mode `+0x2C`
is nonzero and bit 3 of record byte `+0x0C` is clear (`0x00B2A84B..0x00B2A86B`).
It also changes nothing when the sound's voice handle is live and virtual
`+0xDC` of the driver sound does not return 1 (`0x00B2A86D..0x00B2A884`,
`0x00B5BF59`). That virtual returns the voice channel count for the mono, dialog,
order, cycle, random and stream classes (`0x00B732C0`) and 0 for the classes with
several tracks (`0x005C5C80`). Once a voice is live, only one-channel voices of
the first group pass. For a listener-relative vector v the routine computes:

```text
a = atan2(v[2], v[0]) + pi/2, wrapped to at most pi
r = sin(|a| - pi/2)
e = 2 * (1 - atan2(v[1], v[2]) / (pi/2)), applied to r only when e <= 1
gain   = max(0, gain   * (1 - r * manager[+0x40]))
filter = max(0, filter * (1 - r * manager[+0x44]))
```

Nothing changes when r is 0 or less (`0x00B2A8FD..0x00B2A90C`). The helper
`0x009D63B0` is a sine (`0x009D641D`). The constructor sets both factors to
0.18, from `0x010AAB38` (`0x00B356BB..0x00B356CC`).

INFERRED. With negative Z ahead, r is 1 straight behind the listener and
negative ahead, so this lowers sounds behind the listener. The gain factor is
0.82 straight behind at listener height and 1 at the side or ahead. The second
output is named filter because the voice update sends it on that path.

STATIC. The startup routine writes the pan mode from configuration `+0x38`
(`0x00B91B22..0x00B91B31`). The reader sets that field to 0 (`0x00B68328`) and
only `LISTENER_PAN_MODE NORMAL` stores 1 (`0x00B67E9D..0x00B67EB5`). Neither
embedded configuration text, `0x00F542A0` or `0x00F545C0`, has a
`LISTENER_PAN_MODE` line, so the mode is 0 after startup.

STATIC. The setter `0x00B36650` is manager slot `+0x38` (cell `0x010AAEBC`). The
Dolby switch `0x00B8E850` calls it with 1 for a disable request and with 2 for an
enable request on a driver of at least 8 channels. An enable request on fewer
channels changes nothing (`0x00B8E85F..0x00B8E89E`).

STATIC. The sound settings branch `0x004DB800` runs for group 3 and for the event
of all groups. It always calls the second virtual of the object at receiver
`+0x484`. In `SoundModule` and `RaptureSoundModule` that virtual is the Dolby
switch call `0x00441AA0`. The completion routine of the configuration load,
`0x004B8540`, raises the event with group -1.

INFERRED. Rear attenuation is on in the shipped client. The object at `+0x484` is
taken to be the sound module, as on
[Runtime switches](sound-configuration-container.md#runtime-switches), and the
load is taken to run in a normal session. The setting is `dolby_iiz`, whose store
default is 0 (`xivl-client-structs:docs/user-config-store-contract.md`, Group 3).
The default therefore stores pan mode 1.

#### Module plays on a 3D bus

STATIC. A cached module play, `0x004429D0`, calls driver slot `+0x34`
(`0x00E39910`), which passes the literal flag word 1 to the create routine
`0x00E39460` (`0x00E39932`). With flag `0x10` clear and a bank held in memory,
the bus mode selects the layout call. `0x00B573A0` reads the mode from bus byte
`+0x0A`, bit 0, which the parser sets for `3D` (`0x00B67F1D..0x00B67F2C`).

| Bus mode | Call | Record |
|---|---|---|
| 3D (`0x00E39638..0x00E3968D`) | `0x00E37E70`, then `0x00B31470` | the [table C record](sscf-sound-records.md#table-c-record) of the container (`0x00B3154C..0x00B31560`), changed as below |
| 2D (`0x00E396DF..0x00E3971F`) | `0x00E37EB0`, then `0x00B31600` | a default record of type 3 |

The 3D call works on a copy of the record. It writes the bank and the entry,
sets bit 5 of byte `+0x04` and divides InteriorFac by 0.3
(`0x00B31573..0x00B315A7`, constant `0x00FB7DE0`). Byte `+0x0C` and CenterFac keep
the values of the file.

Both calls go to the layout factory `0x00B30420`. The 2D call also sets bit 3 of
sound `+0xA4` (`0x00B316F1`, `0x00B2E600`), and the 3D call does not. The
[point update](layout-sound-objects.md#point-update) skips the distance rule and
with it `0x00B2A840` when that bit is set.

STATIC. The module play then sets the position (`0x00443A10`). A position whose
squared length is below 0.0001 (`0x00F67200`) sets the same bit instead
(`0x00443AB8..0x00443AC2`). Such a play has no distance rule, no rear attenuation
and zero angles, also on a 3D bus.

MEASURED. A Python standard-library read of the first sound entry and table C
record of the 34666 installed `SEDBSSCF` files that hold a stream gives 34355
files on the 3D buses 2, 3, 5, 6 and 7. Bit 3 of record byte `+0x0C` is clear and
CenterFac is 0 in all of them except 425 files on bus 3, the `VOICE` bus. Those
425 have the bit set and CenterFac 1.0. Each of the two values alone rules out
rear attenuation.

INFERRED. The type byte of these records is 3, so the factory builds a
PointSound. While the pan mode is nonzero, rear attenuation therefore reaches
effect and voice sounds of a module play at a position that passes the length
test above. The exceptions are those 425 voice files and, once the voice is live,
sounds that do not pass the channel test. The class is joined from the file type
byte and the factory table and was not seen on a live object.

### Distance filter

STATIC. `0x00B2A6F0` acts only with bit 6 of record byte `+0x0C` set. It
writes sound `+0x90`:

| Distance d | Value |
|---|---|
| below near | 1.0 |
| near to far | `(1 - (d - near) / (far - near)) * k + floor` |
| above far | `floor` |

The manager constructor sets near 100.0, far 1500.0, k 0.8625 and floor 0.075
(`0x00B356E2..0x00B3571E`, constants `0x010AAB40`, `0x010AAB44`, `0x012F9E98`,
`0x010AAB48`). The sum at d equal to near is 0.9375, so the value steps there.

STATIC. The voice update multiplies `+0x90`, `+0x84` and `+0xB0` and passes the
product to `0x00B535B0` (`0x00B4A79B..0x00B4A7E5`). The unit of that value is not
established.

### Listener state factor

STATIC. The listener manager holds an interpolator at `+0x20`. When dword
`+0x74` of the picked listener changes, the manager ramps the interpolator over
300 to 0.05 for a nonzero value and to 1.0 for zero
(`0x00B4F6B4..0x00B4F6EA`, constant `0x0109C418`). With f its value:

- With nonzero record byte `+0x6C`, the filter product above is also multiplied
  by f (`0x00B4A7A7..0x00B4A7D7`).
- On the angle path with that byte nonzero, the gain is multiplied by
  `f * 0.3 + 0.7` (`0x00B4A718..0x00B4A744`, constants `0x00FB7DE0` and
  `0x00FC33B8`).

What sets listener `+0x74` is not traced.

### Obstruction modes

STATIC. The dispatcher `0x00B2C950` calls `0x00B2C090` for modes 1 and 3 and
`0x00B2C550` for modes 2 and 3. The second routine asks `0x00B32590` first, and
that function always returns false (`0x00B32590..0x00B32592`), so the routine
leaves without a change (`0x00B2C5A2..0x00B2C5A9`). Mode 2 therefore does
nothing and mode 3 equals mode 1. The constructor sets mode 1 (`0x00B3572D`),
and the setter `0x00B36640` has no rel32 caller.

STATIC. `0x00B2C090` skips the obstruction query when bit 2 of record byte
`+0x0C` is set (`0x00B2C10C..0x00B2C110`). When the query `0x00B32CF0` reports
an obstruction, the routine compares two candidate gains and keeps the larger.
In one branch it also replaces the source position by a point that the query
returned (`0x00B2C260..0x00B2C2D1`).

## Panning

STATIC. PointSound slot `+0x38` is `0x00B4A4A0`. Layout manager field `+0x24`
selects the path: 1 selects a vector path through `0x00B53330`, and other values
select angles (`0x00B4A631..0x00B4A6DC`). The constructor stores 1 and startup
stores 2 (`0x00B91AF5..0x00B91B02`), so the shipped client takes the angle path.

STATIC. `0x00B49940` forms the angles from the listener-relative position v at
sound `+0x60`:

```text
azimuth   = atan2(v[0], -v[2])
elevation = atan2(v[1], sqrt(v[0]^2 + v[2]^2))
```

- Both are multiplied by 2.0 and divided by pi (`0x00B49AEC..0x00B49B07`,
  constants `0x00F63028` and `0x00F62F48`), so 1.0 is a right angle.
- A zero pair keeps the previous angle, sound `+0x98` or `+0x9C`
  (`0x00B49A18..0x00B49A42`, `0x00B49A8E..0x00B49ABE`).
- Both are 0 when CenterFac is 1.0 or bit 3 of sound `+0xA4` is set
  (`0x00B499A4..0x00B499C7`).
- With bit 7 of record byte `+4`, a fixed direction replaces the azimuth and the
  elevation is 0 (`0x00B499C9..0x00B499FE`).
- With bit 4 of record byte `+0x0C`, the routine returns 0 for both angles
  (`0x00B4999A..0x00B4999E`) and sets parameter bit 3, which selects the LFE
  channel alone ([Speaker matrix](#speaker-matrix)).

STATIC. LineSound (`0x00B454F0`) and PolyLineSound (`0x00B42C10`) form the same
two angles from their listener-relative vector and pass the interior factor at
sound `+0x8C`. They send CenterFac 0. InteriorFac is record `+0x64` for a line and
`+0x148` for a poly line.

- With bit 3 of sound `+0xA4` set, they send zero angles and parameter bit 1, and
  set the gain to 1.0.
- With bit 7 of record byte `+4` set, a fixed direction replaces the azimuth, and
  the elevation and the interior factor are 0.

STATIC. CenterFac and the interior factor at sound `+0x8C` travel with the
angles (`0x00B4997A..0x00B4997D`, `0x00B49ADF..0x00B49AE5`). The track stores
all of them from `+0x1D4` (`0x00B6AF40`). `0x00B6A380` calls slot `+0xBC` of the
voice at track `+4`, a `VoiceXA2` (table `0x010B425C`, slot `0x00B8AAA0`), with
three floats and the parameter block at `+0x1DC`:

1. azimuth, the sum of the ramp `+0x9C`, `+0xB8`, `+0x1D4` and `+0x1BC`
2. a front to back term c, the sum of the ramp `+0xC0` and `+0xDC`
3. elevation, `+0x1D8`

STATIC. `0x00B2A650` computes the interior factor from distance d, the two radii
and InteriorFac.

| Record byte `+0x0C` bit 7 | Rule |
|---|---|
| clear | `L = MinRange * InteriorFac`, factor `1 - d / L` |
| set | `e = d - MaxRange`, `L = (MinRange - MaxRange) * InteriorFac`, factor `1 - e / L`, and 1.0 when e is 0 or less |

The factor is 0 when L is 0 or the distance exceeds L.

### Speaker matrix

STATIC. `0x00B88870` adds a voice modulator output to the azimuth (`+0x164`) and
one to c (`+0x174`) (`0x00B88882..0x00B888A7`). It takes the matrix from listener
manager slot `+0xBC`, `0x00B4E800`, whose core is `0x00B4E100`. It multiplies the
matrix by the voice volume `+0x14` and submits it through virtual `+0x40` of the
source voice. INFERRED: by the XAudio2 interface order that virtual is
`SetOutputMatrix`. The destination count is the configured channel count, 8 with
the shipped text.

STATIC. `0x00B4E800` tests these cases first, in this order
(`0x00B4E805..0x00B4E8A9`). Channels not named get 0.

| Case | Output |
|---|---|
| parameter bit 3 | LFE 1.0 |
| CenterFac 1.0 | centre 1.0 |
| parameter bit 0 | front, rear and height pairs 0.707, LFE 0.3 |
| parameter bit 1 | front pair 0.707, LFE 0.3 |

STATIC. Every other case uses a ring of four virtual speakers. Startup selects
layout 2 of the table `0x012FA138` (`0x00B91B04..0x00B91B11`). With azimuth 0
ahead and positive right, the speakers are front left -45, front right +45, rear
right +120 and rear left -120 degrees. With t the fraction of the arc from
speaker P to the next speaker N:

```text
P = cos(t * 90 deg)
N = sin(t * 90 deg)
```

The other two speakers and the centre get 0. The LFE channel gets 0.3 at every
angle and spread (`0x010AC394`).

STATIC. The interior factor f is a spread (`0x00B4E8AC..0x00B4E922`,
`0x00B4E49A..0x00B4E559`).

```text
s = max(0, 1 - (1 - f) * |1 - 2c|)
g = g * cos(s * 90 deg) + 0.5 * sin(s * 90 deg)
```

With c equal to 0, s equals f. A negative `1 - 2c` also turns the bearing by 180
degrees. With s of 1 or more all four speakers get 0.5.

### Two-speaker result

STATIC. On a two-channel device the
[stereo stage](sound-configuration-container.md#downmix) folds six channels with
these factors (`0x00B83D00`, `0x010B32A0`, `0x010B32B8`). It does not normalize.

| Output | FL | FR | C | LFE | RL | RR |
|---|---:|---:|---:|---:|---:|---:|
| left | 0.89 | 0.11 | 0.58 | 0.385 | 0.92 | 0 |
| right | 0.11 | 0.89 | 0.58 | 0.385 | 0 | 0.92 |

INFERRED. These are the (left, right) factors of each channel of a voice with
several channels, before gain and without parameter bit 4. The six-channel row
depends on the default matrix, see [Voice channels](#voice-channels).

| Voice | 0 | 1 | 2 | 3 | 4 | 5 | 6 and 7 |
|---|---|---|---|---|---|---|---|
| 4 channels | (0.89, 0.11) | (0.11, 0.89) | (0.92, 0) | (0, 0.92) | | | |
| 6 channels, not kind 11 | (0.89, 0.11) | (0.11, 0.89) | (0.58, 0.58) | (0.385, 0.385) | (0.92, 0) | (0, 0.92) | |
| 8 channels | (0.89, 0.11) | (0.11, 0.89) | (0.58, 0.58) | (0.385, 0.385) | (0.92, 0) | (0, 0.92) | (0, 0) |

For a six-channel kind 11 voice, channels 0, 2 and 4 each have (0.89, 0.11) and
channels 1, 3 and 5 each have (0.11, 0.89), times the
[weight of their pair](sscf-sound-records.md#kind-11-mix-states).

INFERRED. These (left, right) gains of a one-channel voice are computed from the
constants above, before the volume and any rear attenuation.

| Bearing | s = 0 | s = 0.5 | s = 1 |
|---|---|---|---|
| ahead | (0.8226, 0.8226) | (1.2943, 1.2943) | (1.0755, 1.0755) |
| 45 degrees right | (0.2255, 1.0055) | (0.8721, 1.4236) | (1.0755, 1.0755) |
| 90 degrees right | (0.1802, 1.3829) | (0.8400, 1.6905) | (1.0755, 1.0755) |
| 120 degrees right | (0.1155, 1.0355) | (0.7943, 1.4449) | (1.0755, 1.0755) |
| behind | (0.7660, 0.7660) | (1.2543, 1.2543) | (1.0755, 1.0755) |

The far side is not silent at any bearing. At 90 degrees it is about 17.7 dB
below the near side with s 0 and about 6.1 dB below with s 0.5.

### Voice channels

STATIC. The channel count of the voice selects the use of the matrix.

| Channels | Rule |
|---:|---|
| 1 | the matrix above |
| 2 | left channel at azimuth - 0.5 and right channel at azimuth + 0.5, 45 degrees to each side, each with the same spread and its own LFE 0.3. Parameter bit 1 is cleared first, so its case above does not apply (`0x00B88B0A..0x00B88C0C`) |
| 4 | no angles or spread, channels go to FL, FR, RL and RR at the voice volume `+0x14` (`0x00B89176..0x00B89264`) |
| 8 | no angles or spread, channels 0 to 5 go to outputs 0 to 5 at the voice volume `+0x14`, and 6 and 7 to outputs 6 and 7 only with parameter bit 4 (`0x00B893CF`) |
| 3, 5, 6, 7 | no matrix is set here |

With parameter bit 4 a four-channel voice also sends 0.32 of each front channel
and 0.48 of each rear channel to the height channel on its side (`0x010B4228`,
`0x010B4220`).

STATIC. The arms for four and eight channels read neither CenterFac nor parameter
bits 0, 1 and 3, so the early cases above do not apply to them. Voice setup stores
1.0 at `+0x14` (`0x00B87FE0..0x00B88017`). Voice creation can replace it from the
track (`0x00B8AF2A..0x00B8AF3C`). Voice creation also submits the four-channel
routing at 1.0 itself, before any pan call (`0x00B8B387..0x00B8B48C`).

STATIC. No traced matrix call applies to a six-channel voice outside
[kind 11](sscf-sound-records.md#kind-11-mix-states). The direct setter
`0x00B887E0` is reached from the kind 11 routines and from voice creation, which
uses it only for four channels and some two-channel voices. The voice format is
16-bit PCM with a channel count and no speaker mask
(`0x00B8838C..0x00B883C9`).

INFERRED. A six-channel voice outside kind 11 therefore uses the default XAudio2
matrix. By the public channel conventions that sends channels 0 to 5 to FL, FR,
C, LFE, RL and RR at 1.0. The XAudio2 library was not read.

INFERRED. Position pan does not apply to voices of four, six or eight channels.
Distance attenuation does, because it uses the source voice volume and not the
matrix (`0x00B884B0`). [Rear attenuation](#rear-attenuation) does not once the
voice is live.

MEASURED. The installed containers whose first stream has more than two channels
all use codec 6. Values are in stream channel order, and medians where a row
covers several files.

| Channels | Files | Buses | Observation |
|---:|---:|---|---|
| 4 | 435 | 5 | channels 0/1 correlate at 0.10 and 2/3 at 0.15, every other pair at 0.01 or less |
| 6 | 84 | 11 | channels 0/1 correlate at 0.72, channels 2 to 5 are silent or nearly silent |
| 6 | 1, `data/8A/E2/00/00.DAT` | 2 | channels 2 and 3 are silent, channels 0, 1, 4 and 5 are loud |
| 6 | 1, `data/07/FE/00/05.DAT`, kind 11 | 1 | pairs 0/1, 2/3 and 4/5 correlate at 0.31, 0.06 and 0.29, every cross pair is within 0.04 of zero |
| 8 | 6 | 11 | channel 2 is nearly silent, channel 3 has the largest share of energy below 200 Hz, channels 6/7 are a quiet pair |

INFERRED. The four-channel files fit a front pair and a rear pair. The
eight-channel files fit FL, FR, C, LFE, RL and RR for channels 0 to 5. The bus 2
file fits that order by its silent channels 2 and 3. The bus 11 six-channel files
test only the front pair.

### Sound kinds and entry flags

STATIC. The [sound kind](sscf-sound-records.md#kind-and-runtime-class) and the
entry flags change the call in `0x00B6A380`.

- Kinds 6, 8 and 10 use zero for all three floats. Their parameter block still
  applies. Kind 11 gets no pan call. Its matrix goes out without the volume
  factor `+0x14` (`0x00B887E0..0x00B8885C`).
- Entry flag bit 6 (virtual `+0x14C`, `0x00B70F60`) also gives zeros while Pro
  Logic IIz is enabled (`0x00B8E8B0`).
- Entry flag bit 3 (virtual `+0x148`, `0x00B70F50`) keeps new angles out of the
  track.
- Entry flag bit 9 (virtual `+0x154`, `0x00B70F80`) adds 0.08 of each front gain
  to the rear on its side after the ring and spread
  (`0x00B6DCE4..0x00B6DCF0`, `0x00B4E988`). The early cases do not reach it.
- StereoSound sets the pan of its two tracks to -1 and +1, a right angle to each
  side of the bearing, when a constructor flag is nonzero
  (`0x00B71CBE..0x00B71CF5`).

### Height channels

STATIC. Elevation changes the matrix only with parameter bit 4 set.
`0x00B6DC90` sets it only when the pan mode is 2. When driver virtual `+0xEC`
(`0x00E39A60`) returns nonzero, the bus value `0x00B52050` must also be 1, or 2
with a four-channel voice. INFERRED: with the default `dolby_iiz` of 0 elevation
does not change the matrix. It still enters
[rear attenuation](#rear-attenuation).

STATIC. With the bit set, elevation e moves energy to a height pair
(`0x00B4E317..0x00B4E494`).

| e, 1.0 is a right angle | Rule |
|---|---|
| 0 or less | no height gain |
| up to 1/6 | the front pair fades into the height pair by the cosine and sine of `6e * 90 deg` |
| 1/6 to 2/3 | the height pair holds the whole front pair |
| above 2/3 | the height and rear gains of each side mix by an angle that grows to 45 degrees at 1.0 |

In the last row, height is `cos * front + sin * rear`, rear is
`cos * rear + sin * front`, and the front pair stays 0. The spread then covers six
values, the four speakers and the height pair.

STATIC. The Pro Logic IIz stage `0x00B83FF0` delays the height channels HL and HR
by 10 ms (`0x00B83F30`) and folds them into the rear pair:

```text
RL = RL + 0.6165 * HL + 0.3467 * HR
RR = RR - (0.6165 * HR + 0.3467 * HL)
```

### Installed spread values

MEASURED. These are reads of the layout record in the installed sound banks.

| Files | CenterFac | InteriorFac | Ranges |
|---|---:|---:|---|
| 770 below `data/08/07` and 45 below `data/1A/46`, the two footstep sounds | 0 | 0 | MaxRange 0, MinRange 30 |
| 1203 below `data/5B` | 0 | 0 | mostly 10 and 30 |

The footstep records also have RangeVolume 1.0 and Volume 1.0, and all their
streams have one channel. INFERRED: footsteps have no spread from the interior
factor.

MEASURED. A byte pattern scan of 126 `.DAT` files below `data/29` found
InteriorFac 1.0 in all 1149 line and all 106 poly line records. Record byte
`+0x0C` is 0 in each of them and in the 671 point records of the same scan. The
full point census is on
[Layout sound objects](layout-sound-objects.md). INFERRED: most placed layout
sounds use `s = 1 - d / MinRange` while c is 0. They are spread evenly at the source and fully
directional at the outer range.

### Pitch from motion

STATIC. `0x00B2B660` returns a pitch factor from DopplerFac F, the previous
listener-relative position and the current one. The two lengths are p and c.

```text
q = ((p - c) / 5.0 + 11.3333) / 11.3333
factor = max(0, q * F + (1 - F))
```

The constants are at `0x00F886D8` and `0x010AA720`. The result is 1.0 when F is
0 or before a second position exists (`0x00B2B669..0x00B2B68C`). The function
reads no elapsed time. The caller multiplies the factor by record Pitch
(`0x00B4A760..0x00B4A796`). It skips the whole pitch step when bit 1 of sound
`+0xA4` is set (`0x00B4A757..0x00B4A75E`).

## Voice limits

### Global limit

STATIC. `0x00B5E280` allocates one array of tracks, stride `0x254`, whose count
is configuration `+4` or an override at `+0xE74` of the object `0x00B591F0`
returns (`0x00B5E2A5..0x00B5E2D2`). `MAX_SOUND` writes configuration `+4`
(`0x00B67BA0..0x00B67BE4`). The reader default is `0x40` (`0x00B682F1`).

STATIC. `0x00B59720` returns the first free track. The sound factory
`0x00B5DDC0` returns null when none is free for a single-track sound
(`0x00B5E0A4..0x00B5E0AB`). No sound is stopped to make room on this path.

### Bus limit

STATIC. The start routine `0x00B705A0` works on the state at sound `+0xE8`.

| State | Result of a start |
|---|---|
| bit 3 set, stopping | refused with 5 (`0x00B705C9..0x00B705D2`) |
| 0 | limit check, below |
| 1 | stays waiting, returns 1 (`0x00B70755`) |
| 2 | returns 2 (`0x00B70662`) |

STATIC. The check compares the input limit, bus byte `+8` (`0x00B57320`), with
the number of sounds on the bus, `+0x94` (`0x00B61FC0`). When the count is
larger it picks a victim, stops it with time 0, and puts the new sound in state
1 (`0x00B706ED..0x00B70755`). The victim is stopped at once and the new sound
starts from a later update.

STATIC. A sound of a bank with bit 3 of `+0x48` set skips the check when bank
slot `+0x84` returns 0 (`0x00B70679..0x00B7068E`).

STATIC. A waiting sound tries again in each update `0x00B70BF0`. It goes on when
the count is within the limit, or when the number of sounds that are not waiting
is below it (`0x00B70CED..0x00B70D0E`, `0x00B62080`). It then starts, or stops
with time 0 when `0x00B6F760` counts a track whose source fails a test
(`0x00B70D10..0x00B70D34`).

STATIC. The check at creation, `0x00B572A0`, never refuses for a full bus,
because the routine it asks then, `0x00B61FD0`, always returns true.

### Victim

STATIC. `0x00B62A40` chooses among the sounds of the bus.

1. Sounds with state bit 3 or 5 are skipped (`0x00B5D7A0`, mask `0x28`).
2. The lowest priority byte is found (`0x00B62AB0..0x00B62AD8`).
3. Up to `0x80` sounds with that priority are collected
   (`0x00B62B13..0x00B62B5D`).
4. The one with the smallest serial is returned (`0x00B62B70..0x00B62B9E`).

The start routine passes 1, which selects step 4. An argument of 0 would return
the first match (`0x00B62B41..0x00B62B49`).

STATIC. The serial is a global counter that the sound constructor increments and
stores at `+0x170` (`0x00B6FE54..0x00B6FE82`). The victim is therefore the oldest
sound of the lowest priority. Distance and gain take no part.

### Priority rules of a record

STATIC. `0x00B59AB0` applies an action to other live sounds. The action is the
second byte of the rule group that it selects (`0x00B59C50..0x00B59C69`). Its
jump table is `0x00B5A048`, indexed by the action minus 1.

| Action | Effect on each matching sound | VA |
|---:|---|---|
| 1 | stop with time 0 | `0x00B59C70` |
| 2 | add a signed value to its priority byte, clamped to 0 through 255 | `0x00B59CC5` |
| 3 | stop with the time in the rule | `0x00B59D19` |
| 4 | scale the value of its second interpolator | `0x00B59D61` |
| 5 | stop only the one with the lowest priority, with time 0 | `0x00B59DCA` |
| 6 | pass the rule value to sound slot `+0x48` with time 0 | `0x00B59E4C` |
| 7 | scale the value of its volume interpolator | `0x00B59E9F` |
| 8 | stop only the first one that is not stopping, with time 0 | `0x00B59F01` |
| 12 | stop only the one with the smallest 64-bit value at `+0x140`, with time 0 | `0x00B59F69` |

Actions 9 to 11 do nothing (`0x00B5A003`). The first byte of the selected group
is a separate field. The value 7 there makes the play routine refuse the new
sound (`0x00E38F85..0x00E38FA6`).

### Layout lists

STATIC. Layout sounds pass a separate per bus list before they reach the driver.
An offered sound goes ahead of an entry with the same priority when its gain is
at least equal (`0x00B34135..0x00B34151`). A sound pushed off the end is
stopped with time 0 or removed, unless `0x00B29C00` exempts it
(`0x00B341C9..0x00B34231`).

STATIC. `0x00B34C00` runs last in the layout update. It treats a sound that was
listed in the last update and is absent now in the same way
(`0x00B34E51..0x00B34F17`). It then sorts each list by sound
ID, ascending (`0x00B34F83..0x00B34F8C`, comparator `0x00B32540`), and calls
class slot `+0x38` of each entry (`0x00B35045..0x00B3504C`). That slot creates
the voice when none exists and refreshes its gain, pan, pitch and filter.

## ENABLE_SCD_PRIORITY

STATIC. The keyword stores 1 in configuration byte `+0x175`
(`0x00B68142..0x00B68154`). Startup passes it to `0x00B325A0`, which sets or
clears bit 3 of layout manager `+0x30` (`0x00B91B33..0x00B91B41`). Both embedded
texts contain the keyword.

STATIC. The one rel32 call to the reader of that bit, `0x00B325C0`, is in
`0x00B2B240`.

- Set: the priority of a layout sound, `+0x30`, becomes byte `+2` of its bank
  entry (`0x00B2B34B..0x00B2B369`, `0x00B60908..0x00B60910`).
- Clear: `+0x30` keeps the 0 its constructor stored (`0x00B2AF79`).

INFERRED. The switch changes only the ranking in the layout lists. With it off,
every layout sound of a bus has equal priority and gain alone ranks them. The
driver victim rule reads the sound's own priority byte `+0x12`
(`0x00B70EC0`) and does not consult the switch.

## Fades and stops

### Interpolator

STATIC. Volume and pause levels use one interpolator class.
`0x00B570D0` takes a target and a time word.

- A word of 0 sets the value at once.
- Otherwise the low 28 bits are the duration and the top 4 bits the curve.
- The step is (target - current) / duration (`0x00B570ED..0x00B5710C`).
- `0x00B56ED0` subtracts the update delta and adds step times delta. At the end
  it stores the target.

INFERRED. Durations are milliseconds, since the deltas come from the clock above.

STATIC. `0x00B57120` returns the value. With t the elapsed fraction and D the
absolute difference, the curves are:

| Curve | Value | Helper |
|---:|---|---|
| 0 | linear | none |
| 1 | `start + D * (1 - (1 - t^2)^3)` | `0x00B56FF0` |
| 2 | `target + D * (1 - (1 - (1 - t)^2)^3)` | `0x00B57060` |
| 3 | `start + D * (1 - (1 - t)^2)^3` | `0x00B57020` |
| 4 | `target + D * (1 - t^2)^3` | `0x00B570A0` |

A curve number above 4 returns the linear value (`0x00B57160..0x00B57186`).
INFERRED: curves 1 and 3 are for rises and 2 and 4 for falls, since D has no
sign.

### Fade in

STATIC. A sound that starts with a value of 0 or more at `+0x124` first sets its
volume to 0 and then ramps to `+0x120` over that time
(`0x00B74301..0x00B74333`). The constructor stores -1 there (`0x00B6FDC3`), so
the default start has no fade.

STATIC. A layout voice with bit 8 of sound `+0xA4` set starts through
`0x00B555C0`, which sets the start gain at once and ramps to the target over a
given time (`0x00B4A883..0x00B4A8B5`, `0x00B556EC..0x00B5571E`).

### Stop

STATIC. `0x00B52C40` is the stop call on a sound handle. A negative handle goes
to the layout stop `0x00B2D3F0`. Others reach sound slot `+0x10`
(`0x00B52C9E..0x00B52CC5`).

STATIC. For a single-track sound that slot is `0x00B743B0`.

- With a nonzero time, a sound that is not paused and has a nonzero volume ramps
  its volume to 0 over that time (`0x00B743B6..0x00B743F2`).
- In every other case its track stops at once (`0x00B743FE..0x00B7440F`).
- Both set the state to 8 (`0x00B703BB`), which removes the sound from the victim
  search and refuses a new start.
- When the ramp reaches 0 the update stops the track
  (`0x00B74FD3..0x00B74FF6`).

STATIC. `0x00B71FE0` is that slot for MultiSound (`0x010B1244`), StereoSound
(`0x010B107C`) and four other classes with several tracks. It
applies the same rule and stops each track of the array at `+0x32C`, whose count
is `+0x328` (`0x00B71FEA..0x00B72065`).

STATIC. A track stop `0x00B6BFA0` has the same shape with its own interpolator at
`+0x54`. The track update stops the source once that value is 0 or less
(`0x00B6D1D7..0x00B6D1FC`).

STATIC. Release times of the music and effect module are times of this call.
Module slot 6, `0x00441C60`, passes its duration argument unchanged to
`0x00B52C40` (`0x00441C76..0x00441C7D`). INFERRED: the release argument 500 of
the [location request release](sound-effect-triggers.md#location-request-release)
is 500 milliseconds.

STATIC. A layout sound that falls out of range is stopped with time 0
(`0x00B4AB5C..0x00B4AB67`), so range exit has no fade of its own.

### Pause

STATIC. The single-track update `0x00B74C80` compares a requested pause bit with
the applied one at `+0x114`. The remaining bits of that dword are a time. A pause
ramps a separate level at `+0xB0` to 0, and a resume ramps it to 1.0. A time of
0 applies either at once (`0x00B74C87..0x00B74DCC`). The sound is held when the
level reaches 0 (`0x00B74E5B..0x00B74E8F`).

### Combined gain

STATIC. The gain a single-track sound sends to its track is the product of its
volume interpolator `+0x20`, the interpolator `+0x304`, the floats `+0xEC`,
`+0xF0` and `+0x11C`, and the pause level (`0x00B74F8B..0x00B74FCE`). The track
multiplies its fade, its volume interpolator and `+0x1CC`, applies the volume
curve helper `0x00B91F00` and multiplies by `+0x1C0` (`0x00B6BB70`).

## Sound number to bank and entry

STATIC. A sound number is `bank number * 1000 + entry number`.

- The bank number is the u16 at bank header `+6`, stored at bank `+0x10`
  (`0x00B77F27..0x00B77F2C`). The bank header offset is the u16 at file `+0x0E`
  (`0x00B77EE8`). With the usual offset `0x30` the field is at file `0x36`.
- The entry number is the u16 at entry `+0x0C` (`0x00B7813A`, `0x00B781E1`).

STATIC. `0x00B5E950` resolves a number. It divides by 1000, takes the quotient
modulo 64 as a bucket of the table `0x013671D8`, and walks the bucket for a bank
with that number (`0x00B5E974..0x00B5E9D3`). Bank slot `+0x20`, `0x00B780D0`,
then searches the entries for the remainder and returns its index, or -1. The
first bank that holds the entry wins, and the outputs are the bank handle
`+0x14` and the index (`0x00B5E9DF..0x00B5EA28`). A loaded bank joins its bucket
in `0x00B60C10`.

STATIC. A play names its sound in one of two ways, by bit 0 of the flags of
`0x00E39460` (`0x00E394A7..0x00E394CE`).

| Bit 0 | Input | Entry |
|---|---|---|
| set | bank handle and entry index | bank slot `+0x0C`, `0x00B77FA0` |
| clear | sound number | bank slot `+0x24`, `0x00B78170` |

- A bank handle is a slot index in its top 10 bits and is checked against the
  full handle at bank `+0x14` (`0x00B5E86D..0x00B5E89D`).
- The index form does not fail on a bad index. An index past the entry count
  becomes entry 0 (`0x00B77FA3..0x00B77FB0`). The number form returns nothing for
  an unknown entry.

STATIC. A layout record uses both forms (`0x00B2A7E0`). With a u16 at record `+6`
other than `0xFFFF`, record `+8` is the bank handle and `+6` the entry index.
With `0xFFFF`, record `+8` is a sound number and is resolved as above.

STATIC. A driver sound handle is a slot in its low 9 bits and a serial above
them. The serial runs from 1 to `0x3FFFFF` (`0x00B5DE5E..0x00B5DE68`,
`0x00B599F0`, `0x00B5977E`). Handles below 0 belong to layout sounds.

MEASURED. A Python standard-library read of the 1203 `SEDBSSCF` files below
`data/5B` gives one entry per file, bank numbers 5002 to 8030 and entry
numbers 0 to 162, all below 1000. They form 1182 distinct sound numbers.
21 numbers occur in more than one file, so a number does not name one file.

## Open

- The unit of the filter value.
- Which installed sounds drive the front to back term or the pan ramp through
  track commands. A front to back term of 0 is UNPROVED for those sounds. The
  track commands of the banks below `data/08/07`, `data/1A/46` and `data/5B` were
  not decoded.
- The angle routines of PointDirSound, SurfaceSound, DirectionSound and
  AmbientSound.
- InteriorFac of the sound banks outside those three directories.
- The default XAudio2 matrix of a six-channel voice (UNPROVED), and whether a
  six-channel sound takes the voice creation branch with reverb destinations
  (`0x00B8B053..0x00B8B0C9`). That branch sets the voice volume `+0x14` to 0 and
  relies on later matrix calls.
- Whether the Vorbis decoder of the client keeps the stream channel order. The
  measured orders above assume it (INFERRED).
- Whether parameter bit 4 is ever set for the installed eight-channel sounds, and
  whether an installed four or eight channel sound gets a volume `+0x14` other
  than 1.0.
- The result on a device with more than two channels, and the level after the
  mastering voice and its limiter.
- Which of its two candidate gains `0x00B2C090` takes from the direct path and
  which from the path around an obstruction.
- The other values of the first byte of a rule group, the 64-bit value that
  action 12 compares, and which records carry rules.
- State 2 of a sound. A routine at `0x00B70890` returns 2 when the first other
  sound of its list has a higher priority. Otherwise it returns 0, or 1 after it
  stops others with time 0. No rel32 call, jump or address dword names it.
- The writers of the fade in fields `+0x120` and `+0x124`.
- Calls to the setter `0x0055C6E0` through a register or a computed pointer.
- Which eye `CameraActor` holds during a cut, and so where a first person listener
  stands in the scene of a cut.
- The first person listener with an active local view adjustment, `+0x46C` above
  0, or a degenerate look direction.
- Whether the object that the listener moves toward is always the followed
  character.
- The track allocation of the sound classes with several tracks when too few
  tracks are free.
