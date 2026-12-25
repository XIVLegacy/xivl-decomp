# `_getHydaelynDay`, its calendar siblings and `_canStealth`

Call contracts of the four `WorldMaster` calendar natives and of the
`AreaBase` native `_canStealth` in the retail 1.23b client. None of the four
calendar natives reads a clock. Each converts a seconds value that the script
passes in. `_canStealth` returns one byte of the area control.
Binary: `ffxivgame.exe` (SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, 15996808
bytes, image base `0x00400000`, all locators VA). Instructions were read with
`llvm-objdump -d` on the file. Strings, the callback address scan and the
multiplier check were done with Python on the file bytes.

Already recorded elsewhere and not repeated here:

- The `_getHydaelynDay` callback, its registrar and its day formula, on the
  [WorldMaster page](../actor/world-master.md#time--calendar).
- The byte that `_canStealth` returns and the setup bundle that fills it, on
  the [area setup bundle](../actor/actor-instantiation-and-self-player.md#area-setup-bundle)
  and the [area control list](../actor/current-area-master-list.md) pages.
- `_getServerTime` and the clock behind it, on the
  [cast timing clock page](../actor/cast-timing-clock.md#native-clock-model).
- The tray arithmetic that these natives duplicate, on the
  [tray clock and date](../resource/system-tray-clock-and-date.md#date-text)
  and [tray moon indicator](../resource/system-tray-moon-indicator.md#clock-input-and-icon-output)
  pages.
- The other Eorzea clock, which lighting reads, on the
  [Eorzea clock source page](../resource/eorzea-clock-source.md#which-clock-drives-what).

## Verdict

| Claim | Tier | Section |
|---|---|---|
| The four calendar callbacks read argument cell 0 as a dword and read no `WorldMaster` member, NetworkModule field or weather manager field | STATIC | [Calendar natives](#calendar-natives) |
| The day divide is the multiply by `0xF9A9342D` and a 44-bit shift, which equals `floor(t / 4200)` for every unsigned 32-bit `t` | STATIC | [Divide by 4200](#divide-by-4200) |
| `_getHydaelynDay` returns one integer in 1 to 32 | STATIC | [Returns and ranges](#returns-and-ranges) |
| `_getHydaelynTime` returns four integers in the order month, day, hour, minute | STATIC | [Returns and ranges](#returns-and-ranges) |
| `_getHydaelynMoon` returns one integer in 1 to 8 and `_getHydaelynHour` one integer in 0 to 23 | STATIC | [Returns and ranges](#returns-and-ranges) |
| The value scripts pass is the `_getServerTime` result | INFERRED | [Clock source](#clock-source) |
| No decoded client script calls `_getHydaelynDay` | STATIC for the script index, see its limits | [Clock source](#clock-source) |
| `_canStealth` reads no argument and returns the byte at receiver `+0xB9` through the tag 2 return wrapper `0x00748870` | STATIC | [`_canStealth`](#_canstealth) |
| Tag 2 return cells are Lua Booleans | INFERRED | [`_canStealth`](#_canstealth) |
| No decoded client script calls `_canStealth` | STATIC for the script index, see its limits | [`_canStealth`](#_canstealth) |
| A native reader of control `+0xB9` other than the callback | UNPROVED | [Open](#open) |

## Calendar natives

| Lua name | Name literal | Registrar | Callback | Callback address loaded at |
|---|---|---|---|---|
| `_getHydaelynHour` | `0x00FD8280` | `0x00752B40` | `0x00707A00` | `0x00752B77` |
| `_getHydaelynDay` | `0x00FD8294` | `0x00752C90` | `0x00707A80` | `0x00752CC7` |
| `_getHydaelynTime` | `0x00FD82A4` | `0x00752DE0` | `0x00707AF0` | `0x00752E17` |
| `_getHydaelynMoon` | `0x00FD82B8` | `0x00752F30` | `0x00707C00` | `0x00752F67` |

STATIC. Each registrar loads its callback with `mov esi, imm32` and pushes its
name literal (`0x00752C29`, `0x00752D79`, `0x00752EC9`, `0x00753019`). A scan
of the file for each callback address as a little-endian dword finds only
that one operand for `0x00707A00`, `0x00707AF0` and `0x00707C00`. For
`0x00707A80` it also finds three hits at `0x004D2142`, `0x004D215D` and
`0x004D21AD`. Each is the instruction `cmp byte ptr [edx + 0x70], 0`, whose
four encoding bytes equal that dword, and is not a reference. No `call` or
`jmp` rel32 in the file targets any of the four callbacks.

STATIC. The four callbacks open the same way. They take the argument cell
vector from the call context at `[arg+0x10]`, test that it is nonempty and
call `0x009D22B4` when it is empty (`0x00707A8D..0x00707A9E` in the day
callback). They then read cell 0 through the int reader `0x005819A0` with the
index operand 0 (`0x00707AAB..0x00707AB0`) and use the dword it points to.
The failure outcomes of that reader and of `0x009D22B4` are on the
[argument failure page](native-argument-failure-routes.md#which-argument-shapes-reach-it).

STATIC. Between the reader call and the result push, each callback uses only
that dword, immediates and the C runtime helpers named below. `ecx` on entry
is not read. The receiver object is therefore not an input, and neither is
the clock at `WorldMaster+0x60`.

### Divide by 4200

STATIC. The day callback executes `mov eax, 0xF9A9342D`, `mul dword [ecx]`,
`shr edx, 0xC` (`0x00707AB7..0x00707ABE`). Taking the high dword and shifting
by 12 is a shift of the 64-bit product by 44. `0xF9A9342D` is
`ceil(2^44 / 4200)`. The product `0xF9A9342D * 4200` exceeds `2^44` by 584,
and `584 * 2^32 < 2^44`, so the result equals `floor(t / 4200)` for every
unsigned 32-bit `t`. The multiply is unsigned. A `t` of `0x80000000` or more
is not treated as negative.

STATIC. The hour and minute arithmetic uses 64-bit helpers with the divisor
as an immediate: `push 0x1068` (4200) at `0x00707A40`, `0x00707B88` and
`0x00707BC2`. `0x009D5840` is the 64-bit multiply, `0x009D5880` the unsigned
64-bit divide and `0x009D9AB0` the unsigned 64-bit remainder, read from their
instructions (`mul` and `div` only, no sign handling). The hour callback does
not call `0x009D5840`. It forms the 64-bit product inline with
`mov ecx, 0x18`, `mul ecx` (`0x00707A37..0x00707A3C`).

### Returns and ranges

With `t` the unsigned dword argument and integer division throughout:

| Native | Results, in push order | Range | Instructions |
|---|---|---|---|
| `_getHydaelynHour` | `(t * 24 / 4200) % 24`, product in 64 bits | 0 to 23 | `0x00707A35..0x00707A68` |
| `_getHydaelynDay` | `((t / 4200) & 31) + 1` | 1 to 32 | `0x00707AB7..0x00707AD8` |
| `_getHydaelynTime` | 1. `((t / 4200) >> 5) % 12 + 1` | 1 to 12 | `0x00707B27..0x00707B50` |
| | 2. `((t / 4200) & 31) + 1` | 1 to 32 | `0x00707B55..0x00707B76` |
| | 3. `(t * 24 / 4200) % 24` | 0 to 23 | `0x00707B7B..0x00707BAF` |
| | 4. `(t * 1440 / 4200) % 60` | 0 to 59 | `0x00707BB4..0x00707BE9` |
| `_getHydaelynMoon` | `(((t / 4200) & 31) + 4) >> 2` | 1 to 8 | `0x00707C37..0x00707C5B` |

STATIC. The month divide is the same multiply with `shr eax, 0x11` on the
high dword (`0x00707B2E..0x00707B32`), a divide by `4200 * 32 = 134400`,
followed by `div` by 12 (`0x00707B35..0x00707B3A`). The immediates `0x18`,
`0x5A0` and `0x3C` carry 24, 1440 and 60 (`0x00707B7E`, `0x00707BB5`,
`0x00707BCF`). The hour remainder takes its 24 from `push 0x18` at
`0x00707A4E` and `0x00707B95`.

STATIC. Every result is pushed through the integer return wrapper
`0x00584F70`, once per value, on the return list at `[arg+0x1C]`. The Lua
side receives numbers. The conversion is on the
[number conversion page](number-conversion-semantics.md#returns). All ranges
above are positive, so its signed conversion does not matter here.

Consequences read from the table:

- One day is 4200 input units, a month is 32 days and a year is 12 months.
  The day counter starts at 1 when `t` is 0.
- The moon result changes every 4 days within the 32-day month. Days 1 to 4
  give 1, days 29 to 32 give 8.
- These formulas equal the tray date, tray clock and tray moon icon
  arithmetic linked above, term for term. The tray reads the NetworkModule
  seconds itself. The natives read their argument.

## Clock source

STATIC. The natives have no clock source of their own. The seconds value is
whatever the script passes as the first argument.

INFERRED: scripts pass `worldMaster:_getServerTime()`. The decoded script
index in `xivl-client-scripts` (`lua/napi_index.json`) lists one call site of
`_getHydaelynHour`, at line 7 of `world/worldmaster_event`, a script that also
calls `_getServerTime`. It lists `_getHydaelynTime` and `_getHydaelynMoon`
once each in `commanddebugger/commanddebuggerdev`. The index records names
and lines, not argument expressions, so the argument itself was not read.
`_getServerTime` returns the whole seconds cached at `WorldMaster+0x60`
(callback `0x007079A0`), as the cast timing page records. With that input the
natives agree with the tray and not with the single precision clock that
lighting reads.

The same index has no call site for `_getHydaelynDay`. Its only script
occurrence is the binding declaration `_getHydaelynDay_inl` in
`world/worldmaster_u` (`lua/registry.json`). The index covers decoded script
files only and may trail the corpus.

## `_canStealth`

STATIC. Registrar `0x00749F80` loads callback `0x006F9780` at `0x00749FB7`
and pushes the name literal `0x00FD7ADC` at `0x0074A069`. The address
`0x006F9780` occurs once in the file as a dword, in that operand.

STATIC. The callback is seven instructions before its return
(`0x006F9780..0x006F9798`). It adds `0xB9` to the receiver in `ecx`, and
passes that address to the return wrapper `0x00748870` on the return list at
`[arg+0x1C]`. It reads no argument cell and makes no other call. The callback
has no arity test of its own. The wrapper builds the value through
`0x00583E30`, where the integer wrapper uses `0x00583D90` (`0x007488B6`,
`0x00584FB6`). `0x00583E30` copies one byte and sets the cell tag byte to 2
(`0x00583E9A..0x00583EA9`). `0x00583D90` copies a dword and sets tag 0
(`0x00583DFA..0x00583E09`). The wrapper is called once, so one value is
returned.

INFERRED. Tag 2 is the Boolean cell tag, which makes `0x00748870` the Boolean
return wrapper. The tag value is read here. Its Boolean meaning rests on the
other Boolean natives that share the wrapper, such as the `sete` results
below, and the push routine for tag 2 cells was not read.

The callback does not test or normalise the byte. The neighbouring
`_canRideChocobo` and `_isWarpRideChocobo` callbacks compare `+0xB8` with 1
and 2 and push the `sete` result (`0x006F9721..0x006F9740`,
`0x006F9751..0x006F9770`). `_canStealth` and `_isInn` (`0x006F97A0`, which
adds `0xBA`) pass the address of the stored byte itself.

What writes `+0xB9` is on the linked area setup bundle page: the constructor
zero, and the copy of the bundle's first Boolean when the area control is
inserted. The value is zone data delivered by the server in the area setup
record. It is not a work member, and the callback reads no player or actor
state.

The decoded script index has no call site for `_canStealth`. Its only
occurrence is the declaration `_canStealth_inl` under `AreaBaseClass` in
`lua/registry.json`.

## Open

- The argument expression at each script call site of the calendar natives.
  The script index used here records names and lines only.
- A caller of `_getHydaelynDay` or `_canStealth` in any script. None is
  indexed. A call built from a computed method name would not be indexed.
- Native readers of area control `+0xB9`. No scan for byte reads at that
  offset was made, so whether any client system other than the Lua callback
  consumes the stealth flag is not established.
- The push routine for tag 2 return cells, and whether the wrapper
  `0x00748870` yields Lua `true` for a stored byte other than 0 or 1. The
  setter path that would store such a byte was not checked for
  normalisation.
- What a script does with the `_canStealth` result. With no indexed caller,
  the gate it was meant to drive is unknown.
