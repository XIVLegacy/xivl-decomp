# Eorzea clock source

How the retail 1.23b client turns its server-synced timestamp into Eorzea time,
which of two clocks the weather manager hands out, and what writes each one.
The on-screen system tray clock does not read either of them. See
[which clock drives what](#which-clock-drives-what).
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
| The system tray clock and date compute from whole packet seconds with integer arithmetic at exactly `144/7`, bypassing the weather manager | STATIC | [Which clock drives what](#which-clock-drives-what) |
| Eorzea milliseconds are Unix milliseconds times the double `20.571428298950195` at `0x00FAADC0`, truncated, with no epoch, offset or later correction before world message 100 | STATIC | [Conversion](#conversion) |
| The constant is `144/7` rounded to single precision and widened to a double | STATIC | [Conversion](#conversion) |
| The packet-header seconds are Unix seconds | INFERRED, see the [epoch evidence](../actor/cast-timing-clock.md#castendclient-is-a-deadline) | [Conversion](#conversion) |
| The x87 precision control in force at the multiply keeps at least 53 bits | UNPROVED | [Conversion](#conversion) |
| Message 100 is published on every ordinary update of the map layout element | STATIC | [Publication](#publication) |
| Mode dword `+0xF4` selects the alternate clock `+0x120` for the clock readers | STATIC | [Alternate clock](#alternate-clock) |
| `BootupManager` selects the alternate clock and sets it to hour 10, and clears the mode on another path of the same function | STATIC | [Alternate clock](#alternate-clock) |
| The frame step `0x007E0BC0` advances the server clock only while byte `+0x118` is set, and no producer of that byte was found | STATIC, producer NOT FOUND | [Local step](#local-step) |
| Entering Eorzea hour 8 rolls a four-float tint | STATIC | [Hour 8 roll](#hour-8-roll) |
| The tint reaches the node colour of `sky0_moon`, a factor of the `modulateColor` pixel constant | STATIC for the record gate and calls, INFERRED for the model object | [Hour 8 tint target](#hour-8-tint-target) |

## Which clock drives what

Both readings start from the NetworkModule seconds at `+0x30C`. They convert
them separately.

| Consumer | Input | Conversion | Tier |
|---|---|---|---|
| Time-of-day phase for [zone lighting](zone-lighting-source-and-time-of-day.md#time-of-day), through weather manager reader `0x007E13F0` | Seconds and milliseconds, through message 100 | [Single precision constant](#conversion). The [alternate clock](#alternate-clock) can replace it | STATIC |
| System tray [clock](system-tray-clock-and-date.md#clock-text), callback `0x006A0910` | Whole seconds `S` only | `floor(S * 24 / 4200) % 24` and `floor(S * 1440 / 4200) % 60`, unsigned 64-bit integers | STATIC |
| System tray [date](system-tray-clock-and-date.md#date-text), callback `0x006A0DC0` | Whole seconds `S` only | Unsigned integer arithmetic on `S` | STATIC |

`24 / 4200` of an hour per real second is exactly `144/7` Eorzea seconds per
real second. The tray clock reads no weather manager field, so the alternate
clock and the local step do not reach it. The two readings differ by the error
in the single precision constant. At Unix second `1797963084` with zero
milliseconds the manager's whole Eorzea seconds are 490 behind
`floor(S * 144 / 7)`, about 8 Eorzea minutes or 24 real seconds. That figure
assumes the precision condition under [Conversion](#conversion).

The weather ID does not come from either conversion. Its sources are on the
[weather indicator page](system-tray-weather-indicator.md#current-map-and-weather-input).

### Tray observation

The label for this result is "runtime-confirmed, recomp build", with recomp
build commit `77f6df6` and the executable named in the
[recomp-observed pilot](../net/recomp-observed-pilot.md#build-identity). A
local server supplied the packet headers, whose timestamps stayed within 0.01
seconds of the host clock. Eight captures of the tray over about
13 seconds were compared with the host Unix time taken from each capture
file's modification time. Each clock text equalled the tray arithmetic for
that whole second or the one before it. The date text read `10/23`, which
matches the tray date arithmetic. The clock text was 7 or 8 displayed minutes
ahead of the single precision conversion of the same host time, computed
outside the client.

The observation covers the tray text only. It did not read the weather manager
clock, the lighting phase or the x87 control word, and it is not an observation
of the retail build.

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
behind `floor(unix * 144 / 7)`, which is about 18 real seconds. A server that
schedules on `144/7` therefore matches the tray clock but not the weather
manager clock that lighting reads.

The arithmetic above assumes 53-bit or wider x87 precision. Exact rational
arithmetic with the product rounded to 53 or 64 significant bits gives the same
whole seconds as the unrounded product at both Unix seconds quoted on this
page. A thread left in single precision would round far more coarsely. Rounding
the product alone would move it in steps of `2097152` Eorzea milliseconds at
the earlier value and `4194304` at the later one. The control word at this call
was not established.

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
| 116 (`0x74`) | `0x007E06D0` | `+0x130`, [moon phase override](sun-moon-orientation.md#moon-phase-index) |
| 120 (`0x78`) | `0x007E06F0` | `+0x15C`, the [hour 8](#hour-8-roll) floats |
| 122 (`0x7A`) | `0x007E0720` | `+0x16C`, [lesser moon colour](sky-lesser-moon-and-meteors.md#colour) |
| 124 (`0x7C`) | `0x007E0750` | `+0x17C`, [lesser moon orbit rate](sky-lesser-moon-and-meteors.md#orbit-angle) |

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
whose state is per thread. The floats are stored only on that transition and hold
until `0x007E1600` sees the next one. Regular updates reach it one Eorzea day
later. A clock set can reach it sooner, and updates more than one Eorzea hour
apart can skip hour 8. The local clock step adds to `+0x108` directly
(`0x007E0CED..0x007E0CF3`) and does not roll. The check reads the server
clock, not the alternate clock.

## Hour 8 tint target

The getter `0x007E0710` has one direct caller, `0x008D3A6B` in the
[SunMoon clip](sky-celestial-layout-census.md#sunmoon-clip-v-0x01060f4c-vtable-enter-0x008d2a40-update-0x008d3990)
update. The call is reached only when the clip has a target object and the
record word `+0x28` is nonzero (`0x008D3A34..0x008D3A5E`). The update then
dispatches on the target type id.

| Type id | Calls | Value passed |
|---:|---|---|
| 1, 2 | property virtual `+0xC4`, then virtual `+0xA4`, then the model's virtual `+0x11C`, then virtual `+0xCC` (`0x008D3B11..0x008D3BD0`) | the four floats |
| `0xF` | effect object virtual `+0x30` with a position, then virtual `+0x44` (`0x008D3A92..0x008D3B0C`) | the four floats for `+0x44` |
| 4 (light) | none | none |

INFERRED: virtual `+0xCC` of the object reached is `RaptureModelObject` slot 51
(`0x008DDF80`, vftable `0x010653A4`), the node colour setter of the
[character lighting page](chara-lighting-model.md). It stores the vector at
model `+0x90` and calls `0x00C2E020`, which copies lanes x, y and z to node
`+0xB0` and keeps the node's w. The
[draw context](pram-packed-render-state.md#ordinary-draw-context) takes that
vector, and `modulateColor` is its product with the mesh tag colour. The tint
therefore multiplies the red, green and blue output of the node's materials.
Alpha is unchanged.

In the region 103 sky layout the record word is nonzero for `sky0_moon` and
the `dmy_sky_moonlin` test track. It is zero for `sky0_sun` and
`sky0_meteor120`. The two directional lights have type id 4. The
[lesser moon clip](sky-lesser-moon-and-meteors.md#colour) reads `+0x16C`
instead, so the roll does not reach `sky0_moonchild` or `sky0_meteor118`.

## Scene operation values

| Field | Constructor value | Writer | Reader | Sender |
|---|---|---|---|---|
| `+0x130` | `0xFFFFFFFF` | operation `0x74` | `0x008D34F8`, moon phase | `0x0059D2C0` |
| `+0x15C` | `(1, 1, 1, 1)` | operation `0x78` and the hour 8 roll | `0x008D3A6B`, SunMoon tint | `0x0059E260` |
| `+0x16C` | `(1, 1, 1, 1)` | operation `0x7A` | `0x008D2248`, SunMoonChild colour | `0x0059E2B0` |
| `+0x17C` | `0.2` | operation `0x7C` | `0x008D1E59`, SunMoonChild orbit rate | `0x0059D2E0` |

The manager constructor stores are at `0x007E8C8B..0x007E8D2B`. The writers
are the setters named in the [alternate clock](#alternate-clock) table, called
from the switch `0x0062CDA0` at `0x0062CF56..0x0062CFDF`. Each sender stores
its argument in the map layout element (`+0xC8`, `+0xCC`, `+0xDC`, `+0xEC`)
and posts the operation. The element constructor writes the same initial
values there (`0x0059EF45..0x0059EF93`). No sender has a direct `call` or
`jmp` or a stored pointer in the file. INFERRED: in retail 1.23b only the hour
8 roll changes any of these four fields.

## Open

- The x87 control word on the thread that runs `0x0059EBA0`.
- The relative order of the network tick, the element update and the manager
  update inside one frame.
- A producer for operations 104 and 108. Their senders `0x0059D240` and
  `0x0059D280` have no direct `call` or `jmp` and no stored pointer in the
  file.
- Indirect calls to the four [scene operation](#scene-operation-values)
  senders through computed addresses.
- Whether another writer replaces the tinted node colour later in a frame.
