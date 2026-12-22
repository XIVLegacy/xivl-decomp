# Eorzea clock source

How the retail 1.23b client turns its server-synced timestamp into Eorzea time,
which of two clocks the weather manager hands out, and what writes each one.
Binary: `ffxivgame.exe` (SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`, all locators VA), disassembled with Capstone from the file bytes.

The timestamp object itself belongs to the
[cast timing clock](../actor/cast-timing-clock.md#native-clock-model). The use
of the clock by timelines is on the
[zone lighting page](zone-lighting-source-and-time-of-day.md#time-of-day).

## Verdict

| Claim | Tier | Section |
|---|---|---|
| Eorzea milliseconds are Unix milliseconds times the double `20.571428298950195` at `0x00FAADC0`, truncated, with no epoch, offset or later correction before world message 100 | STATIC | [Conversion](#conversion) |
| The constant is `144/7` rounded to single precision and widened to a double | STATIC | [Conversion](#conversion) |
| The packet-header seconds are Unix seconds | INFERRED, see the [epoch evidence](../actor/cast-timing-clock.md#castendclient-is-a-deadline) | [Conversion](#conversion) |
| The x87 precision control in force at the multiply keeps at least 53 bits | UNPROVED | [Conversion](#conversion) |
| Message 100 is published on every ordinary update of the map layout element | STATIC | [Publication](#publication) |
| Mode dword `+0xF4` selects the alternate clock `+0x120` for the clock readers | STATIC | [Alternate clock](#alternate-clock) |
| `BootupManager` selects the alternate clock and sets it to hour 10, and clears the mode on another path of the same function | STATIC | [Alternate clock](#alternate-clock) |
| The frame step `0x007E0BC0` advances the server clock only while byte `+0x118` is set, and no producer of that byte was found | STATIC, producer NOT FOUND | [Local step](#local-step) |
| Entering Eorzea hour 8 rolls a four-float colour-like value | STATIC, meaning UNPROVED | [Hour 8 roll](#hour-8-roll) |

## Conversion

The ordinary update `0x0059EBA0` (slot 6 of the vftable `0x00FAAD88`, RTTI
`.?AVMapLayoutElement@Map@Element@Main@Application@@`) reads the network
module's seconds at `+0x30C` and milliseconds at `+0x310`. The `+0x308` dword
is the slewed correction and is not read here.

| Step | Instructions |
|---|---|
| `ms = seconds * 1000 + milliseconds`, unsigned 64-bit | `0x0059EBC1..0x0059EBDA` |
| `ms` to x87 as an unsigned value | `0x0059EBDE..0x0059EBF5` |
| `fmul qword [0x00FAADC0]` | `0x0059EBF7` |
| Truncate to a 64-bit integer (`0x009D6636`) | `0x0059EBFD` |
| Divide by 1000 (`0x009D5880`) for whole seconds, keep the remainder as a float | `0x0059EC02..0x0059EC62` |

So for a server that wants the client's value:

```text
et_ms      = trunc(unix_ms * 20.571428298950195)
et_seconds = et_ms / 1000
et_frac_ms = et_ms % 1000
phase      = (et_seconds % 86400) / 86400
```

The phase rule is `0x007E13F0`, which divides whole seconds only by the dword
`86400` at `0x00FE5494`.

The double at `0x00FAADC0` is `00 00 00 20 49 92 34 40`. It is smaller than
`3600/175 = 144/7`. The difference grows with the epoch value. At Unix second
`1356930012` with zero milliseconds the client's whole Eorzea seconds are 370
behind `floor(unix * 144 / 7)`, which is about 18 real seconds. A server that schedules on
`144/7` therefore disagrees with the client clock.

The arithmetic above assumes 53-bit or wider x87 precision. A thread left in
single precision would round the product far more coarsely. The control word
at this call was not established.

The seconds come from the packet-header anchor and the local millisecond
advance described on the
[cast timing page](../actor/cast-timing-clock.md#native-clock-model) and the
[zone tick page](../net/zone-tick-cases.md#per-record-clock-step). Before the
first anchor they are the local `_time64` value.

## Publication

`0x0059EC66` calls `0x0059E110`, which stores the 16-byte record (64-bit
seconds, float remainder) at element `+0xF8` and posts it as message 100. The
scene operation switch `0x0062CDA0` sends operation `0x64` to `0x007E1600` on
the weather manager at actor `+0x158` (`0x0062CEA6..0x0062CEBF`).
`0x007E1600` copies the record to manager `+0x108` and to `+0xF8`, then feeds
seconds modulo 86400 to `0x0080B5E0` when the object at
`[manager+0x48]+0x368` is nonnull.

There is no interpolation on the message side. Between packets the value moves
because the network module's millisecond field moves, and message 100 samples
it on each update. INFERRED: the update and the network tick both run once per
frame.

The map layout actor constructor also calls `0x007E1600` with the seconds
value `36000` (`0x0062D995..0x0062D9A1`), which the next message 100 replaces.

## Alternate clock

| Operation | Writer | Manager field |
|---|---|---|
| 98 (`0x62`) | `0x007E0410` | `+0xF4`, mode dword |
| 100 (`0x64`) | `0x007E1600` | `+0x108`, server clock |
| 102 (`0x66`) | `0x007E1820` | `+0x120`, alternate clock |
| 104 (`0x68`) | `0x007E03D0` | `+0x134`, step multiplier |
| 108 (`0x6C`) | `0x007E0340` | `+0x118`, local step enable |
| 120 (`0x78`) | `0x007E06F0` | `+0x15C`, the [hour 8](#hour-8-roll) floats |

`0x007E13F0` and `0x007E0430` read `+0x120` when `+0xF4` is nonzero and
`+0x108` otherwise. The manager constructor writes mode 0, enable 0 and
multiplier 1 (`0x007E8C0C`, `0x007E8C64`, `0x007E8C7E`). The server clock keeps
updating while the alternate clock is selected.

Producers of operation 98:

- Function `0x006B0220`, a virtual of RTTI
  `.?AVBootupManager@Bootup@Menu@Main@Application@@`. `0x006B0A79` posts mode 1 through `0x0059E0F0`. `0x006B0A86`
  posts an alternate clock built by `0x0059C830` from day 0, hour 10, minute 0,
  second 0 through `0x0059E180`. `0x006B2561` posts mode 0.
- The cutscene path writes the mode directly, without the message. See the
  [time-of-day switch](cut-begin-viewport-and-clock.md#time-of-day-switch) and
  the [cut clip clock writes](cut-clip-clock-writes.md).

INFERRED: the alternate clock is a presentation override. Both
`BootupManager` posts carry constants, and no traced producer of operation 98
reads server data.

## Local step

`0x007E0BC0` is called once per manager update (`0x007E934C`). It copies
`+0x108` to `+0xF8` and returns when byte `+0x118` is zero. Otherwise it adds
`multiplier * delta * 6.0` (double `0x00F886C8`) to the float at `+0x110`.
It truncates that float divided by `30.0` (`0x00FE5490`), adds a nonzero
quotient to the seconds at `+0x108`, and reduces the float by `30.0` through
`0x009DAFBA` (`0x007E0CCB..0x007E0D0C`). INFERRED: that call is a floating
remainder.

The message 108 sender `0x0059D280` and the message 104 sender `0x0059D240`
have no direct `call` or `jmp` and no stored pointer in the file. INFERRED:
ordinary play never enables the local step.

## Hour 8 roll

`0x007E1600` computes `(seconds / 3600) % 24` for the new and the stored
value. When the new hour is 8 and the stored hour is not, it draws a number
modulo 100 (`0x007E16C9..0x007E16DC`) and stores four floats at `+0x15C`.
The new hour 8 test is at `0x007E1651` and the stored hour test at
`0x007E1687`.

| Draw | Floats |
|---|---|
| 98 | 1.25, 0.85, 0.15, 1.0 |
| 99 | 1.85, 0.25, 0.15, 1.0 |
| Other | 1.0, 1.0, 1.0, 1.0 |

A guard bit at `0x0134E048` makes the routine seed with 0 only once
(`0x007E1690..0x007E16AF`). The calls reach the C runtime generator at
`0x009D5761` and `0x009D576E` (multiplier `0x343FD`, increment `0x269EC3`),
whose state is per thread. The getter `0x007E0710` is called from the
[SunMoon clip](sky-celestial-layout-census.md#sunmoon-clip-v-0x01060f4c-vtable-enter-0x008d2a40-update-0x008d3990)
function at `0x008D3A6B`. Which surface the value tints was not traced.

## Open

- The x87 control word on the thread that runs `0x0059EBA0`.
- The relative order of the network tick, the element update and the manager
  update inside one frame.
- A producer for operations 104, 108 and 120. Their senders `0x0059D240`,
  `0x0059D280` and `0x0059E260` have no direct `call` or `jmp` and no stored
  pointer in the file.
