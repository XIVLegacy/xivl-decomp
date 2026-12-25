# Sound driver configuration, buses and effects

This page records how the retail 1.23b client configures its sound driver.
It covers the binary `SDCF` container, its relation to the embedded text
configuration, the buses built from either one, the effect classes and the
downmix stages. The reviewed `ffxivgame.exe` has SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
15996808 bytes, image base `0x00400000`.

The text itself, its retail values and the bus of a sound container are on
[driver configuration](sound-effect-triggers.md#driver-configuration).

## Method and limits

Instructions were read with the Capstone disassembler and zword. All results
are static. Nothing here was observed in a running client. OBSERVED marks
what the instructions do. INFERRED marks a reading of purpose or of a join
between them. Calls into XAudio2 are named from its public interface
order and are followed only to the call.

## Verdict

- OBSERVED. The retail startup path passes one of two texts embedded in the
  executable to the driver. The traced calls name no configuration file.
- OBSERVED. A complete `SDCF` reader is compiled in. No direct call, jump or
  stored pointer to its entry `0x00B92090` was found.
- INFERRED. Retail runs from the text and never from `SDCF`. A computed
  target would not be visible to the reference scan.
- OBSERVED. Retail text yields one master bus and eleven numbered buses, one
  bus effect, one reverb and a master effect chain.

## Which configuration is loaded

OBSERVED. `0x00A51E30` pushes the text pointer at startup object `+0x48` and
a second argument from `+0x50`. It calls the enabled initializer
`0x00B91B70` or the disabled one `0x00B91C40`. The
[device disable arm](../input/system-configuration-consumers.md#sound-device-disable-arm)
covers that choice.

The enabled initializer runs in this order:

1. The text goes to the `ConfigReader` constructor `0x00B682A0`, called at
   `0x00B91BB3`. It stores defaults first and then parses with `0x00B67B60`.
2. XAudio2 is set up by `0x00B64950`.
3. `0x00B918D0` constructs the `SoundDriver` through `0x00E391C0`. That
   constructor calls the bus setup `0x00B590D0` at `0x00E39236`.

A null text or a failed parse selects a fallback with three buses at
`0x00B683A5..0x00B6840E`.

OBSERVED. The `SDCF` entry `0x00B92090` takes a pointer to an 8-byte pair and
a pointer to an `SDCF` blob. The pair is stored at `+0xE74` and `+0xE78` of
the configuration object `0x01366228` by `0x00B63230`. The blob goes to the
reader `0x00B63270`. A nonzero reader result installs defaults through
`0x00B63DE0`. The entry then sets byte 0 of the object at `0x00B920DB`,
clears both arguments and jumps to the same initializer `0x00B91B70`.

Byte 0 is the source selector. Later readers test it and take the `SDCF`
values when it is nonzero, otherwise the text values. Examples are the bus
count at `0x00B57FCB`, the DSP bus setup at `0x00B5814C`, the effect setup
at `0x00B587B7` and the master setup at `0x00B5917A`.

## SDCF container

OBSERVED. All fields are read in native little-endian order with no swap.
Offsets in the header are from the blob start.

| Offset | Width | Reader use |
|---|---:|---|
| `+0x00` | 4 | Tag `SDCF`, compared with `0x010AD9B4`. A mismatch returns -1 at `0x00B6334B` |
| `+0x04` | 4 | Must be zero, tested at `0x00B63365` |
| `+0x08` | 1 | Section count, read at `0x00B6336F` |
| `+0x10` | 16 each | Section entries |

The other header bytes are copied and not used by the reader. A section
entry is read at `0x00B63394..0x00B633CB`:

| Offset | Width | Reader use |
|---|---:|---|
| `+0x00` | 4 | Section tag |
| `+0x04` | 4 | Section offset from the blob start |
| `+0x08` | 8 | Copied, no use found in the reader |

Unknown tags are skipped. Every known section starts with a 0x10-byte head
whose first byte is the record count. Records follow the head.

| Tag | Tag VA | Record size | Limit in the reader | Copy |
|---|---|---:|---|---|
| `BUS ` | `0x010AD9BC` | 0x04 | 16 records, `0x00B63493` | `0x00B63490..0x00B634BA` |
| `ATTR` | `0x010AD9C4` | 0x7C | table of 12, `0x00B63593` | `0x00B635A7..0x00B635B7` |
| `MACR` | `0x010AD9CC` | 0xA0 | 8 records, `0x00B636B6` | `0x00B636CA..0x00B636E0` |
| `ROUT` | `0x010AD9D4` | 0x20 | none in the loop | `0x00B637E0..0x00B63811` |
| `EFCT` | `0x010AD9DC` | variable | none found | `0x00B63920..0x00B63B71` |

The object holds 16 route slots and 17 effect group slots, initialized at
`0x00B63F43..0x00B63F99`. The missing limits on those two sections are a
property of the reader, not evidence of a larger table.

### BUS

A record is four bytes. The default constructor writes the first byte as 4,
0x20 and 4 for three buses and sets the word at `+2` to 1 for the second one
(`0x00B63E04..0x00B63E57`). The accessor is `0x00B62F80`.

INFERRED. The first byte is a sound limit and the word is a limit mode. The
text parser fills the same shape, where the third value of a `BUS` line
equal to 3 sets the word to 1 at `0x00B67F1D..0x00B67F2C`.

### ATTR

The count in the object starts at 1 at `0x00B6357E`. Entry 0 therefore stays
the default and file records fill entries 1 to 11. The accessor `0x00B62F50`
returns entry 0 for an index past the count. Its callers are `0x00B6F8F6`
and `0x00E38EC8`. The second one passes the word at `+6` of a sound record.
The record fields were not traced.

### MACR

`0x00B63CE0` evaluates the macros. It is called at `0x00B5A969` for a sound,
only when the source selector is nonzero.

| Offset | Width | Use |
|---|---:|---|
| `+0x00` | 1 | Action type, only 1 has an effect |
| `+0x01` | 1 | Condition count. Zero runs the action without a test |
| `+0x10` | 4 | Float factor |
| `+0x20` | 16 each | Conditions |

A condition holds four 32-bit fields: a type at `+0`, a comparison at `+4`,
an operand at `+8` and a join operator at `+0xC`. Type 1 is evaluated and
other types are true. The left side is the integer from the sound's virtual
`+0x104`. The comparisons 1 to 8 at `0x00B63FC0` are greater, greater or
equal, less, less or equal, equal, not equal, logical and, and logical or.
Any other code gives false. The join at `0x00B64080` applies the same eight
codes to the running result and the new one. The first condition skips it.
When the result is true, the value from the sound's
virtual `+0xFC` is multiplied by the factor and passed to virtual `+0x30`.

### ROUT

Byte 0 is a bus number, compared at `0x00B631E0`. Byte 1 is a destination
count and bytes from `+2` are destinations. `0x00B687F7..0x00B68854` turns
each destination into an output voice. Destination 0 is the master path. A
destination `n` above 0 is the voice of bus `n`. This is the only bus to bus
parenting found.

### EFCT

The section holds groups, one after another. Each group has a 0x10-byte head:

| Offset | Width | Use |
|---|---:|---|
| `+0x00` | 4 | Payload size, so the next group is at this value plus 0x10 |
| `+0x04` | 1 | Effect count |
| `+0x05` | 1 each | Type byte per effect |

The type byte selects the payload copy through the table at `0x00B63C1C`.

| Type | Bytes copied | Bytes consumed | VA |
|---:|---:|---:|---|
| 1 | 0x30 | 0x30 | `0x00B639CA` |
| 2 | 0x20 | 0x20 | `0x00B63A05` |
| 3 | 0x50 | 0x90 | `0x00B63AB2` |
| 4 | 0x20 | 0x20 | `0x00B63A2B` |
| 5 | 0x20 | 0x20 | `0x00B63A4E` |
| 6 | 0xA0 | 0xA0 | `0x00B63A74` |
| 7 | 0x20 | 0x20 | `0x00B63AED` |

A memory group has four payload pointers. The effect builder asserts when a
group has more than three effects at `0x00B58B75`. It reads groups 0 to N,
where N is the route count. Group 0 becomes the start of the master effect
chain at `0x00B58640`. The `BusXA2` constructor takes the group whose index is
its route's bus number.

## Buses

OBSERVED. `0x00B590D0` builds the graph in this order: effect lists
`0x00B58780`, master bus `0x00B58640`, reverb `0x00B57EA0`, buses
`0x00B57FA0`, DSP buses `0x00B58120`. The last three are skipped when the
device failure byte `0x01367661` is set. The reverb is also skipped when
`0x013661F8` is nonzero, tested at `0x00B591A0`.

| Object | Class | Location |
|---|---|---|
| Master | `MasterBusXA2`, vtable `0x010AF048` | `0x01366220` |
| Bus 1 to N | `Bus`, vtable `0x010AD994` | table `0x0136621C`, count `0x01366224` |
| DSP bus 1 to N | `BusXA2`, vtable `0x010AEE64` | table `0x01366218`, count `0x01366208` |

In text mode N is `MAX_BUS`, read at `0x00B57FE0`. It is 11 in the retail
text. The bus name on a `BUS` line is skipped by the parser, so only the
number survives. Bus number 0 is the master, because the selector at
`0x00B57540` is compared with the constant 0 at `0x010AD934`.

### Volume categories

This table joins the bus names of the text with the
[configured bus gains](sound-effect-triggers.md#configured-bus-gains). The
join is by bus number.

| Setting | Buses |
|---|---|
| `music_volume` | 1 `MUSIC`, 8 `StringendoMUSIC` |
| `sys_volume` | 4 `System` |
| `se_volume` | 2 `SE`, 6 `Foot`, 7 `PlacedNPC`, 11 `HQ` |
| `voice_volume` | 3 `VOICE` |
| `env_sound_volume` | 5 `BG` |
| none | 9 `NULL9`, 10 `NULL10` |

OBSERVED. The bus virtual `+0x0C` is `0x00B62620`. With a zero duration it
stores the gain and walks the sound list at bus `+0x8C`. Each sound receives
the product of the two bus gains at `+0x0C` and `+0x30` through
`0x00B53890`. With a nonzero duration it starts a ramp, which `0x00B62490`
advances and publishes the same way. Neither body sets a volume on a bus
voice. The category volume acts on the sounds of the bus.

### Voices

OBSERVED. The `BusXA2` constructor `0x00B686E0` has two text mode cases.

- With an effect list, the bus gets its own submix voice at
  `0x00B689CC..0x00B689FE`. Its processing stage is 0xFF minus the bus
  number. It has a null send list and an effect chain.
- With no effect list, the bus uses the shared submix voice `0x01367644`.
  `0x00B64D80` creates it on first use and sends it to the master path.

In text mode the source voice setup `0x00B8AE60` looks up the output voice by
the sound's bus number at `0x00B8B023`, through the voice table read by
`0x00B64200`. A null voice abandons the setup.

INFERRED. With the retail text, bus 8 has its own voice and the other ten
share one, since only bus 8 gets an effect. A null send list means the
mastering voice in the XAudio2 interface. No retail bus feeds another bus.

The master path is the submix voice `0x01367638` when it exists, otherwise
the mastering voice `0x01367634`. The mastering voice is made at
`0x00B68F21` with the configured channel count and the device rate
`0x012FA824`. The extra submix voice is made at `0x00B68F76..0x00B68FAE` only
when the mastering voice was created and the device rate differs from the
value at `0x012FA828`, which is 44100 in the file.

## Effects

### Classes

OBSERVED. In text mode `0x00B587C3..0x00B589C6` builds one effect, on the bus
named by the first value of `STRINGENDO_SETTING`. In `SDCF` mode byte 0 of
the payload selects the class at `0x00B58C15` through the table
`0x00B5909C`. This byte is separate from the type byte in the group head.

| Payload byte 0 | Class | Vtable | Constructor |
|---:|---|---|---|
| 1 | `CompressorXA2` | `0x010AF2BC` | `0x00B69A10` |
| 2, 3, 4 | `GranularSynthesizerXA2` | `0x010AF1CC` | `0x00B69680` |
| 5 | filter, see below | | |
| 7 | `GranularPitchShiftXA2` | `0x010AF0F8` | `0x00B69350` |
| 0, 6 | no object | | |
| text only | `StringendoEffectXA2` | `0x010AF38C` | `0x00B69D10` |

Payload 5 selects a filter by its byte at `+0x10`, through `0x00B590BC`:

| Value | Class | Vtable | Constructor |
|---:|---|---|---|
| 1 | `LowpassFilterXA2` | `0x010AD284` | `0x00B592F0` |
| 2 | `HighpassFilterXA2` | `0x010AD2CC` | `0x00B59440` |
| 3 | `BandpassFilterXA2` | `0x010AD314` | `0x00B59510` |
| 4 | `BandEliminateFilterXA2` | `0x010AD364` | `0x00B595E0` |

### Setting parameters

OBSERVED. The bus effect classes share a virtual order. `+0x04` enables with
zero and disables with nonzero. `+0x08` queries the state. `+0x0C` sets a
parameter from a value, an index and a duration. `+0x10` advances ramps.
`+0x14` attaches the effect to a voice and a chain index. `+0x18` returns the
processing object. `+0x24` publishes.

The driver update `0x00B57420` calls `+0x10` on the reverb and on the granular,
compressor, pitch shift and stringendo effects. The builder puts bus filters
in none of the lists it walks. The caller is covered in
[system configuration consumers](../input/system-configuration-consumers.md).

A publish call submits a small block through `SetEffectParameters`:

| Class | Block | Source | Publish VA |
|---|---:|---|---|
| Compressor | 0x14 | five ramped values, seeded from payload `+0x10..+0x20` | `0x00B69970` |
| Pitch shift | 0x08 | reciprocal of payload `+0x10`, scaled payload `+0x14` | `0x00B692F0` |
| Stringendo | 0x04 | one reciprocal float | `0x00B69CC0` |
| Filters | 0x14 | computed from three ramped values | `0x00B66020` |

The filter setters are `0x00B64F90`, `0x00B65040` and `0x00B65090`, chosen by
the parameter index at `0x00B64F40`. The filter constructors pass a null
payload to the base constructor `0x00B654C0`. The payload floats are thus not
applied at construction.

The retail stringendo volumes and fade times are copied to `0x013661C8` and
`0x013661C4` at `0x00B587D2..0x00B58841`.

`EffectController` (vtable `0x010AD550`) and `ReverbController` (vtable
`0x010ACA84`) hold a pointer to an effect and forward calls to it.

### Reverb

OBSERVED. `0x00B57ED4` sets the reverb count to 1. It does not read
`MAX_REVERB`. `ReverbXA2` (vtable `0x010AE76C`, constructor `0x00B672C0`) is
not part of a bus. It owns a one-channel submix voice with the reverb effect
at `0x00B675B7` and a second submix voice with no effect at `0x00B6760C`.
Both send to the master path. Its 0x34-byte parameter block is submitted at
`0x00B66AB6..0x00B66AC5`. The first block is index 2, counted from 0, of
the preset table at `0x012FA960`. `0x00B67280` selects others with stride 0x34.

## Downmix

OBSERVED. `0x00B57D10` appends stages to the master effect chain in this
order.

| Stage | Condition | Vtable | Pointer |
|---|---|---|---|
| `ProLogicIIzXA2` | configured channels equal 8, `0x00B57D4E` | `0x010AE334` | `0x01366214` |
| `StereoDownmixerXA2` | device channels at least 2, `0x00B57DB2` | `0x010AE2B4` | `0x01366210` |
| `AudioBounceXA2` | `USE_BOUNCE` set, `0x00B57E1F` | `0x010AE16C` | `0x0136620C` |

The `MasterBusXA2` constructor `0x00B68D30` adds an XAudio2 volume meter after
these stages. It passes the chain to the mastering voice.

The configured channel count comes from `OUTPUT_CHANNELS` and defaults to 8
at `0x00B682E4`. The retail text has neither that line nor `USE_BOUNCE`. The
device channel count `0x012FA820` comes from the XAudio2 device details at
`0x00B64AC2..0x00B64B12`.

- `ProLogicIIzXA2` reports six output channels at `0x00B666C0` and starts
  enabled through `0x00B73290`. Its process body `0x00B83FF0` copies the first
  six channels. It adds a weighted sum of input channels 6 and 7 to output
  channel 4 and subtracts one from output channel 5. The factors are the
  doubles at `0x010B34D8` and `0x010B34E0`. Channel numbers count from 0.
  When disabled it only copies.
- `StereoDownmixerXA2` starts enabled only when the device has exactly two
  channels, tested at `0x00B66512`. It reports the device channel count as its
  output count at `0x00A29AA0`. Its process body `0x00B83D00` sums the
  input channels into two outputs with the factors at `0x010B32A0` and
  `0x010B32B8`. Further output channels are cleared. When disabled it copies
  as many channels as both sides have.

INFERRED. Retail mixes eight channels, folds them to six and then folds to
two only on a stereo device.

### Runtime switches

OBSERVED. `SoundDriver` (vtable `0x0113D854`) has a set and a query virtual
for each of the first two stages.

| Stage | Set | Query |
|---|---|---|
| Pro Logic IIz | `+0xD8`, `0x00E38B30` | `+0xDC`, `0x00E38B60` |
| Stereo | `+0xE0`, `0x00E38B80` | `+0xE4`, `0x00E38BB0` |

The wrapper `0x00B8E850` calls the Pro Logic setter. An enable request is
dropped when the driver's channel count is below 8 at `0x00B8E86D`. Its only
direct caller is `0x00441AA5`, in the second virtual of `SoundModule`
(vtable `0x00F67038`) and `RaptureSoundModule` (vtable `0x00F90F9C`). The
stereo wrapper `0x00B8E8D0` has no direct caller or stored pointer.

INFERRED. Native sound key 3 drives this switch. `0x004DB911..0x004DB92D`
passes its equality to 1 to the second virtual of the object at receiver
`+0x484`. The same object is the `this` of the gain setter `0x00442430`,
which uses the gain array that the `SoundModule` constructor `0x00442580`
builds at `+8`. The construction of that receiver was not followed.

## Installed data check

The loaders name no path or resource for an `SDCF` blob. The tag occurs once
in the executable, as the compare string. A bounded sample read the first
bytes of every file under `data/03/5B`, `data/07/FE`, `data/0B/45`,
`data/01/03` and `data/01/13`, 4707 client files in all. None starts with
`SDCF`. In `data/03/5B` and `data/07/FE` every non-empty file starts with
`SEDBSSCF`. The rest of the installation was not checked, and a tag inside
another container was not searched for.

## Open boundaries

- Whether a computed call can reach `0x00B92090`.
- The fields of an `ATTR` record and the spare bytes of `BUS` and `ROUT`.
- The purpose of `EFCT` types and payload values that build no object.
- The names of the five compressor parameters.
- The device channel count, enabled stages and audible result in a live
  client.
