# Sqwt TimerLabel

[Documentation index](../README.md) |
[Return countdown](../script/main-menu-command-route.md#return-countdown) |
[StatusEffectWidget lifecycle](../script/status-effect-widget-lifecycle.md)

The custom control `TimerLabel` is a Label subclass that formats a countdown
or count-up on a 125 millisecond timer. It writes its own Content, Foreground,
FontEdgeColor and Visibility. It is a separate class from `TimerTextBlock`.

## Identity and method

The input is retail FINAL FANTASY XIV 1.23b `ffxivgame.exe`, build
`2012.09.19.0001`, PE32 x86, size `15996808` bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
image base `0x00400000`. Addresses are VAs. The observations use ghidra-cli
with Ghidra for disassembly, cross-references and data reads, and LLVM objdump
as an independent decoding of the control body. Decompiler renderings supplied
leads. STATIC identifies instructions and original data. INFERRED identifies
a bounded interpretation. UNKNOWN retains an unresolved edge. No client
execution or visible frame was observed.

The class is
`.?AVTimerLabel@CustomControl@SqwtInterface@Main@Application@@`. The
[RTTI catalog](../../config/ffxivgame.rtti.json) lists its tables.

## Factory and construction

STATIC. The custom control factory branch at `0x005496D1..0x00549709` compares
the type name with the literal `TimerLabel` at `0x00FA1590`, requests `0x3E0`
bytes and calls constructor `0x0069BB90`. The constructor also has a caller at
`0x00555260`. This page does not trace which markup reaches that second
caller.

The constructor:

- calls the Label constructor `0x009742A0`, then installs tables
  `0x00FCACF4` at `+0`, `0x00FCABCC` at `+0xB4` and `0x00FCABB4` at `+0x194`
- builds a `Sqwt::Threading::TimerCallback` for this class (table
  `0x00FCABA8`) at `+0x370` through `0x0069B0C0`, with function `0x0069B280`,
  and a timer on it at `+0x388` through `0x00987090`
- initializes the stored start at `+0x3D4` to zero, the previous shown value
  at `+0x3D8` to -999999, byte `+0x3D0` to 0 and the end latch byte `+0x3DC`
  to **1**
- requests the style named by the literal `LAB_null` (`0x00FCAA60`) through
  `0x0092F4C0`, the
  [SqwtStyle wrapper](sqwt-number-input-digit-grid.md)
- writes the string `0` to `IntData.Value0`, `FloatData.Value0` and
  `FloatData.Value1` through `0x00912850`, in that order
- resets the timer through `0x009871C0` with due value 0 and period 125

Primary table `0x00FCACF4` slot 6 is `0x0069BB60`. It calls the inherited body
`0x00934B60`. It then calls the timer function `0x0069B280` when the dword at
argument `+0x70` equals descriptor address `0x0135F908`. That address is the
[attached `IntData.Value0` descriptor](sqwt-qualified-property-lookup.md#a-concrete-attached-provider).
It differs from the control's own descriptor `0x01346628`, which carries the
same name. Whether a particular property write reaches this slot with
`0x0135F908` is UNKNOWN.

## Property inputs

STATIC. Initializers `0x00F15220..0x00F1527A` name six descriptors through
`0x009108E0` with literals in `0x00FCA9F0..0x00FCAA5B`. Function `0x0069B280`
reads all six through getter `0x00911020` on each call. It parses the floats
with `atof` (`0x009DAB73`) into binary32 and the integers with `atol`
(`0x009D6FDD`).

| Descriptor | Name | Use in `0x0069B280` |
|---|---|---|
| `0x013465EC` | `FloatData.Value0` | start |
| `0x01346600` | `FloatData.Value1` | target |
| `0x01346614` | `FloatData.Value2` | warning threshold |
| `0x01346628` | `IntData.Value0` | restart request |
| `0x0134663C` | `IntData.Value1` | first command threshold |
| `0x01346650` | `IntData.Value2` | second command threshold |

The [status lifecycle](../script/status-effect-widget-lifecycle.md#initialization-and-clearing)
records a script helper that writes the first, second and fourth names on a
status timer label.

## Restart

STATIC. A call does not restart only when the stored start equals the parsed
`FloatData.Value0` and the parsed `IntData.Value0` is zero. A changed start or
a nonzero `IntData.Value0` restarts. The restart:

1. stores the new start at `+0x3D4`
2. resets the timer at `+0x388` through `0x009871C0` with due value 0 and
   period 125
3. writes the string `0`, held at `0x01346668` from literal `0x00FCAA5C`, to
   `IntData.Value0` through `0x00912850`
4. stores -999999 at `+0x3D8`, 1 at `+0x3D0` and 0 at the end latch `+0x3DC`

The restarting call uses elapsed time zero. Other calls obtain elapsed time
from `0x00986A10` on the same timer. The
[Sqwt clock](sqwt-double-animation-clock.md#clock-source-units-and-epoch)
owns its origin and its conditional millisecond units.

A target or threshold change alone does not restart. Because the constructor
sets the end latch, `TimerEnd` below requires an earlier restart.

## Displayed value

STATIC. The branch compares the binary32 target with the stored start. `ms`
is the unsigned 64-bit elapsed value, and `floor(ms / 1000)` is the unsigned
division at `0x009D5880`. Conversion `0x009D6600` truncates toward zero. This
describes its branch through `CVTTSD2SI`, selected by a nonzero dword at
`0x0137B8E8`. The other branch was not walked. Comparisons with the target and
the warning threshold convert the integer shown value to binary32.

| Relation | Shown value | End condition |
|---|---|---|
| target < start | `trunc(start - floor(ms / 1000))` | shown strictly below target |
| target > start | `trunc(start + floor(ms / 1000))` | shown strictly above target |
| target = start | `trunc(start)` | none |

When the end condition holds, the shown value becomes the target truncated to
an integer. In the same arm, if the end latch is zero, the function routes
command object `0x0133B298` from the interface at `+0xB4` through
`0x00927FA0`, then sets the latch. The object is initialized from the literal
`RaptureCommands.TimerEnd` at `0x00FA857C` by `0x00F0EE50`. A restart clears
the latch. No other write in `0x0069B280` clears it.

Reaching the target exactly neither clamps nor ends. With integer start `N`
above target 0, elapsed time of `N` whole seconds shows zero, and the end
condition first holds at `N + 1` whole seconds. These are values at sampled
timer calls, not observed display times. INFERRED from the arithmetic.

### Threshold commands

STATIC. In the two unequal arms, when the previous shown value at `+0x3D8` is
not -999999, the function tests two crossings after the end test. A countdown
requires previous > threshold >= shown. A count-up requires previous <
threshold <= shown. `IntData.Value1` routes object `0x0133B338`, initialized
from `RaptureCommands.TimerCommand1` (`0x00FA8598`, `0x00F0EED0`).
`IntData.Value2` routes object `0x0133B3D8`, initialized from
`RaptureCommands.TimerCommand2` (`0x00FA85B8`, `0x00F0EF50`). Every call that
reaches the end of the function stores its shown value at `+0x3D8`.

## Text

STATIC, at `0x0069B65A..0x0069B9B2`. The function negates a shown value that
is zero or negative, so the text has no sign. For that value `v`,
`h = v / 3600`, `m = (v % 3600) / 60` and `s = v % 60`. It builds the string in
this order:

1. If `h` is nonzero, `h` with width 2 and fill `0`, then the literal `:` at
   `0x00FCAA6C`.
2. If `m` is nonzero, `m` with width 2 and fill `0`, then the literal `:` at
   `0x00FCAA70`. Otherwise the literal `00:` at `0x00FCAA74`.
3. `s` with width 2 and fill `0`.

Width is requested through manipulator `0x009D171F`, whose target
`0x009D1713` writes stream offset `+0x18`. The fill is byte `0x30` stored at
stream offset `+0x30`. Reading these as C++ stream width and fill is INFERRED.

The result therefore has the shape `MM:SS` for a magnitude under one hour,
including `00:SS` under one minute, and `HH:MM:SS` from one hour. Width 2 is a
minimum, so an hour count of 100 or more keeps its digits. INFERRED. This
formatter uses no text sheet and selects nothing by language. The string goes
to Content through `0x009350A0`, which supplies
[descriptor `0x01358F94`](sqwt-listbox-constructed-parts.md).

## Appearance

STATIC. After the Content request, each call requests FontEdgeColor through
`0x00938050` (descriptor `0x013590C4`), Foreground through `0x00938020`
(descriptor `0x01359244`) and Visibility through `0x0093C2A0` (descriptor
`0x013596BC`), in that order. These are setter requests. Property admission
decides whether a value is stored.

A call takes the warning arm only when its own test holds. On a countdown the
shown value, after any clamp, is strictly below `FloatData.Value2`. On a
count-up it is strictly above that value. The equal arm and every other result
take the steady arm.

| Arm | Foreground source | FontEdgeColor source | Visibility |
|---|---|---|---:|
| Steady | `0x012BC7F8` | `0x012BC828` | 2 |
| Warning | `0x012BC818` | `0x012BC808` | 1 or 2 |

The warning arm reads elapsed time again through `0x00986A10`. It requests 1
when the unsigned remainder `elapsed % 500` is below 250, and 2 otherwise.
The [Visibility text table](sqwt-tab-scroll-text-parts.md#scrollviewer-and-scrollcontentpresenter)
owns the values: 1 is Hidden and 2 is Visible.

Each colour source is four binary32 lanes. In native order, rounded to three
decimals:

| Source | Lanes |
|---|---|
| `0x012BC7F8` | `(1, 0.953, 0.953, 0.953)` |
| `0x012BC808` | `(1, 0.149, 0.149, 0.149)` |
| `0x012BC818` | `(1, 0.898, 0.478, 0.271)` |
| `0x012BC828` | `(1, 0.149, 0.149, 0.149)` |

Reading lane 0 as alpha, followed by red, green and blue, is INFERRED. The
[damage plate lane order](damage-plate-form-rules.md) gives the same bounded
reading on its checked drawing path. That path was not walked for this
control, and no framebuffer colour is established.

## Limits

This page does not establish which values a given form or script supplies for
`FloatData.Value2`, `IntData.Value1` or `IntData.Value2`, whether any receiver
handles the three commands, how the control's font properties resolve, or any
rendered pixels. Nonfinite and out-of-range numeric inputs are not assigned a
result.
