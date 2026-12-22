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
as an independent decoding of the cited instructions. Decompiler renderings
supplied leads. STATIC identifies instructions and original data. INFERRED identifies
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

### Factory name admission

STATIC. RaptureSqwtInterface construction at `0x0054E260` builds
CustomControlExtension through `0x005463E0` (table `0x00FA2808`). It registers
the name `CustomControl` (`0x00FA14E0`) in registry `0x0094AA00` with overwrite
argument 1 (`0x00546444..0x0054644D`). MarkupObject table `0x0106D668` slot
`+0x08` is element handler `0x0094AD90`. At `0x0094B5B3` it looks up the element
name through `0x009492A0`, then calls the extension's slot `+0x04` at
`0x0094B5C6`. That slot is `0x00549330`.

`0x00549330` reads attribute `Type` (`0x00FA150C`). Separate branches for
`KeyConfigControl` and `TextBox` precede the type name chain. The chain compares
names byte for byte through `0x00445D60`, and `0x005496D1` matches
`TimerLabel`. After construction, the shared tail wraps the object
(`0x00546540 -> 0x00946830`) and applies the same markup node to it through
`0x00947040`. The node's name and attributes therefore go to the TimerLabel
object itself. The [installed status timers](#installed-statuseffectwidget-timer)
identify two declarations.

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
A [changed attached write](#changed-integer-write-and-the-property-hook)
reaches this slot with that address.

## Property inputs

STATIC. Initializers `0x00F15220..0x00F1527A` build six name descriptors
through `0x009108E0` with literals in `0x00FCA9F0..0x00FCAA5B`. Function
`0x0069B280` passes all six to getter `0x00911020` on each call, with flag 0.
It parses the floats with `atof` (`0x009DAB73`) into binary32 and the integers
with `atol` (`0x009D6FDD`).

These six are name objects. Their dotted text routes each read to an
[attached holder](#script-writes-and-control-reads). It does not select a
property of the TimerLabel class. The attached registers have separate
descriptor objects with the same text, such as `0x0135F908` beside
`0x01346628` for `IntData.Value0` and `0x0135FC68` beside `0x013465EC` for
`FloatData.Value0`.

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

## Script writes and control reads

### Name routing

STATIC. The widget [native property entry](../script/widget-property-entry.md)
`0x006F4F70` and its [property setter](sqwt-anime-property.md#setter) reach
`0x00537DE0`. That setter resolves the part through `0x00537950` and calls
`0x00912850` on it with mode 0 (`0x00537F55..0x00537F63`). The gates before
that call belong to the setter page. For a numeric value that passes the first
gate at `0x00537E3D..0x00537E44`, the later `ShowInactive` gate at
`0x00537F3B..0x00537F53` does not stop the call.

The constructor writes and the restart write-back use `0x00912850` on the
control itself. Both the setter and getter `0x00911020` have a
[qualified name branch](sqwt-qualified-property-lookup.md#qualified-generic-lookup):

| Step | Write | Read |
|---|---|---|
| Dotted branch | `0x0091287D` | `0x0091102A..0x0091104B` |
| Global lookup `0x00910ED0`, cleared prefix scalar | same lookup | same lookup |
| Full name fallback on a miss, context map `+0x21B0` | `0x0095ED50` | `0x0095EE10` |
| Holder for this receiver | register slot `+0x04` | register slot `+0x04` |
| Access on the holder, register descriptor `+0x28` | `0x00912850` | `0x00911020` |

The two fallbacks use the same context map, flag test, full hash test and
receiver-keyed [register lookup](sqwt-qualified-property-lookup.md#a-concrete-attached-provider)
(`0x009600E0`). For one receiver, one name and one thread context, a write by
name and the control's read therefore resolve to the same holder. If the
global lookup supplied a receiver, both sides would redirect to it in the same
way. The suffix descriptor has a zero scalar. Comparator `0x00965FF0` compares
a dotted table entry by its cleared suffix scalar
(`0x00966012..0x00966047`), so the one-entry attached table matches.

### Holder factories and conversion

| Item | `IntData.Value0` | `FloatData.Value0` |
|---|---|---|
| Register table | `0x01078554` | `0x01078590` |
| Slot `+0x08` miss factory | `0x00993630 -> 0x009931A0` | `0x00993660 -> 0x00993330` |
| Holder constructor | `0x0095F6E0` (table `0x0106F4FC`) | `0x0095F7C0` |
| Info object and table | `0x0135F92C`, `0x010785F4` | table `0x0107862C` |
| Writer | `0x0095EAC0 -> 0x009415B0 -> 0x0095E200` | `0x0095EAF0 -> 0x0095E7B0 -> 0x00941350` |
| Read text | `%d` | `%f` through `0x00988D50` |

STATIC. The float writer preprocesses through `0x00916310` and converts with
`atof` through `0x00988CD0`. The float reader `0x0095E630` uses `%f`
(`0x010772B4`) when the output string starts empty, as it does on the checked
read. An integer written as `%d` text, stored as binary32, read as `%f` text
and parsed with `atof` is unchanged while its magnitude is below `2^24`. This
last statement is INFERRED from binary32 precision.

Holder state bits 0 and 1 come from descriptor `+0x18` bits 5 and 7. The flag
dwords at `0x0135F920`, `0x0135FC80`, `0x0135FCC8` and `0x0135FD10` have one
found cross-reference each, an initializer that writes zero. A mode 0 write is
admitted with those values unchanged. The cross-reference search does not
exclude computed writes.

The value preprocessing path consults interface slot `+0x4C`
(`0x00548610`). The predicate behind it was not walked. The numeric
statements assume that preprocessing leaves plain numeric text unchanged.

### Changed integer write and the property hook

STATIC. In `0x0095E200`, a refused write returns before the store and an equal
integer skips notification. A changed integer with notify argument 1 calls
`0x0095DCE0` at `0x0095E274` with callback `0x0095D890` and the descriptor
pointer at holder `+0x30`. For the Int holder, `0x0095F6E0` stores the receiver
at `+0x2C` and register descriptor `0x0135F908` at `+0x30`. `0x0095DCE0` builds
a change record through `0x00590380`, with the descriptor at record `+0x70`,
and calls the callback. `0x0095D890` tail-jumps to the receiver's slot `+0x18`.
For TimerLabel that is `0x0069BB60`, whose descriptor test passes and calls
`0x0069B280`.

Every admitted, notifying change of the label's attached `IntData.Value0`
therefore runs the timer function inside the writing call. This route needs no
timer dispatch. A record with another descriptor, including a
`FloatData.Value0` change, does not pass the test at `0x0069BB6E`. Such a change
is read by a later call of the timer function.

## Setter admission and storage

STATIC. The timer function makes all four of its
[output requests](#appearance) with mode 0 and notify 1
(`0x0069B9B2..0x0069BA7E`). Content store `0x009367B0`, colour store
`0x00939200` and Visibility store `0x009BCB50` refuse a mode 0 request when
holder bit 1 is set. Otherwise they store on change. Holder bit 1 comes from
descriptor `+0x18` bit 7.

| Property | Descriptor flag dword value | Initializer locator |
|---|---:|---|
| Foreground | `0x38` | `0x00F22559` |
| FontEdgeColor | `0x38` | `0x00F22589` |
| Visibility | `5` | `0x00F22919` |
| Content | zero fill, no direct write found | [ContentTemplate write gates](sqwt-qualified-property-lookup.md#contenttemplate-write-gates-and-fresh-content) |

Bit 7 is clear in each case. Holder initializers `0x009C1F60` (colours) and
`0x00973EF0` (Visibility, called at `0x0093C8AE`) derive the holder bits from
the descriptor. The Content holder statement rests on the linked finding. An
admitted mode 0 write clears holder bit 0, which stops a later
[inherited write](sqwt-font-property-inheritance.md#inheritance-gates) to that
holder. Foreground peer delivery in `0x009370B0` is made only with bit 0 clear
(`0x009370C7`). A pending binding bit `0x10` is cancelled through `0x009157C0`
before a store. It is not a refusal.

A search of `0x0090F000..0x009D0000` found no immediate OR that sets bit 1 in
those holder offsets. Register-sourced and out-of-range writes are not
excluded.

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
owns its source, origin and conditional millisecond units. The timer function
divides that value by 1000 (`0x0069B4EA..0x0069B4FA`,
`0x0069B769..0x0069B779`).

INFERRED. Reading the quotient as whole seconds rests on successful
QueryPerformanceCounter and QueryPerformanceFrequency results, a nonzero
frequency and a `counter * 1000` product that fits 64 bits.

A target or threshold change alone does not restart. Because the constructor
sets the end latch, `TimerEnd` below requires an earlier restart.

### Stored write-back and nested call

STATIC. The restart's `0` at `0x0069B49C` uses the
[attached write route](#script-writes-and-control-reads), so it is stored in the
label's attached integer holder. The next call reads zero. It restarts again
only after a changed start or a new nonzero integer.

When the write-back changes a nonzero integer to zero, the
[property hook](#changed-integer-write-and-the-property-hook) calls the timer
function again inside the first call. The stored start is already current, so
the nested call does not restart while the start text is unchanged. The timer
reset has set the origin to the all ones value, for which `0x00986A10` returns
zero. The nested call runs before the stores to `+0x3D8`, `+0x3D0` and `+0x3DC`
at `0x0069B4A1..0x0069B4B2`. It therefore sees the older previous value and end
latch. The effect of those older values on command routing was not observed.

A restart caused by a nonzero integer write happens inside that write. A
restart caused only by a changed `FloatData.Value0` waits for a later call. The
timer origin is set later, on a
[dispatcher visit](#timer-dispatch). The delay to that visit is UNKNOWN.

## Timer dispatch

STATIC. Timer constructor `0x00987090` places the timer and its callback object
on thread context list `+0x20C8`. Dispatcher `0x00986C70` skips an entry whose
byte `+0x04` is 1. On the first admitted visit it sets the origin to the
supplied clock plus the due value (`0x00986DE3..0x00986E27`). When the entry is
due it calls callback slot `+0x04` (`0x00986E8B..0x00986E94`), which reaches
thunk `0x008757E0` and then `0x0069B280`. The dispatcher makes no visibility
test.

STATIC. `0x00986A10` returns zero while the due qword at timer `+0x18` or the
origin qword at `+0x30` is all ones (`0x00986A13..0x00986A2E`). Otherwise it
returns the last dispatcher clock minus the origin. It does not test whether
the entry is due.

The checked caller chain is
`0x004DAA10 -> 0x005527A0 -> 0x0093DB50 -> 0x0093D6C0 -> 0x00986C70`. The
[clock page](sqwt-double-animation-clock.md#clock-source-units-and-epoch) and
its caller findings own the other route into `0x0093D6C0`.

### Thread context

STATIC. The dispatcher, timer constructor and qualified property
fallbacks select the same TLS index at `0x01363F38` through `FS:[0x2C]`.
The timer constructor uses context `+0x1C` at `0x009870DB..0x0098710B`.
Dispatcher `0x00986C70` reads that context at `0x00986C77..0x00986C9F`.
The qualified writer and reader use its attached register map `+0x21B0`
at `0x0095ED50..0x0095ED7C` and `0x0095EE10..0x0095EE3C`.

#### Ordinary asynchronous form completion

STATIC. The [form request](sqwt-form-locale-resolution.md#lua-entry)
constructs reader R at `0x0053781E` and calls the selected opener at
`0x00537892`. On successful open, the opener constructs a new context at
`0x0096BC1F`, stores it at R `+0xE8` and calls `0x0096B4B0` at
`0x0096BC38`. The shared loader at `0x0135B290` is installed by the
successful allocation branch of `0x0096AF50` at `0x0096AF95`. The Desktop
constructor calls that initializer at `0x0091B1FC`.

With the shared loader present, `0x0096B4C9` appends R to the range at
loader `+8/+0x0C`. The Sqwt update wrapper calls `0x0096B470` after the
timer work returns (`0x0093DB6C..0x0093DB73`). Its nonnull-loader branch
enters `0x0096AFE0`, which swaps that range with worker range
`+0x18/+0x1C` when the worker is idle (`0x0096B01B..0x0096B074`).
The loader constructor installs worker method `0x0096AA10` at
`0x0096AEE4` and starts its thread at `0x0096AF2D`. That worker passes
each reader to `0x0096A7A0` at `0x0096AA55..0x0096AA57` and clears the
busy byte at `0x0096AA6A`. The reader adopts R `+0xE8` at
`0x0096A828` through `0x009924E0`, which installs it only if the worker's
TLS context is empty. Its ordinary text path parses at `0x0096A8A2`
and clears the worker TLS context at `0x0096A8D3` on return.
When that parse constructs the retained TimerLabel, its constructor
registers the embedded timer at `0x0069BC10` and writes the attached
properties on the same receiver at `0x0069BCA9`, `0x0069BCBB` and
`0x0069BCCD`.

A later idle-loader swap makes the completed range available to the
update wrapper. The frame calls `0x0096BF50` at `0x0096B0EC` with
`0x0096AC90`, which is invoked on each completed reader at
`0x0096BF68..0x0096BF6B`. On its admitted path, the callback passes
flag 0 to `0x0096ABC0` at `0x0096ACAC`. With shutdown clear, that
function merges R `+0xE8` through `0x009925C0` at `0x0096AC54` and
drains activation at `0x0096AC59` before the completion event at
`0x0096ACD3`. The merge requires a nonnull current TLS context
(`0x009925C6..0x009925E5`). It appends the source active and pending
timer ranges to that context through `0x009874C0` at `0x00992A04` and
`0x00992A7A`. It also reaches the [attached register
transfer](sqwt-keyframe-target-binding.md#observed-page-peer-binding-initialization)
at `0x00992EB8 -> 0x009911A0`. Register lookup uses context `+0x21B0`
and transfers per-owner entries for matching registers at
`0x0099123F -> 0x0095F4D0`. The insertion at `0x00994A90` uses the
owner key and can keep an existing destination entry. Load context
destruction follows the merge.

#### Status refresh

STATIC. In Rapture update `0x004B3C50`, the
[status submission route](../actor/status-wire-translation.md#submission-and-frame-order)
from the network call at `0x004B3CCC` can attempt a receiver immediately
when its queue is empty. It calls `0x00794250` at `0x0076C85A`.
After network processing returns, the call at `0x004B3DD4` enters
`0x004DAA10`. The [Sqwt wrapper](sqwt-double-animation-clock.md#timer-dispatch-order-and-lifetime)
called at `0x005527C1` takes its regular sample dispatches at `0x0093D701`
and, on normal exit, `0x0093DB2E`, then runs shared reader completion at
`0x0093DB73`. The tail transfer at `0x004DAB41` enters gated update
`0x004DA680`. Its [receiver drain](../event/order-receiver-retry-queue.md#retry-cadence)
can reach `0x005836D0` through `0x004DA948 -> 0x00578970` and
`0x00578A1A -> 0x005836D0`. It calls the same dispatcher at `0x00583770`.

When slot 2 returns the success marker, the dispatcher calls receiver slot 3
at `0x00794279` on either route. The status receiver selects `0x008A3630`
from cell `0x010575D4`. Its admitted owner arm calls `0x007084B0` at
`0x008A3687`, then `0x00707D60` at `0x007084CC`. A changed status takes
the call at `0x00707F2B` to `0x00CC7A90` with method name
`_onChangeSubStatStatus`.

The admitted method invocation enters `0x00CCF7D0` at `0x00CC7ABC`,
then calls `0x00CCECB0` at `0x00CCF862` and `0x00CCFFE0` at
`0x00CCED4D`. The [VM call paths](../script/delegate-command-producer.md)
at `0x00CD009C` and `0x00CD00AB` run the method inline up to a yield,
error or return on their admitted fresh-invocation arms. The
[local-player Lua branch](../script/status-effect-widget-lifecycle.md#population-and-refresh)
refreshes static widget 16 at connector `main/f79` PCs 84..88, with
the call at LPB offset `0xFF3D`. In StatusEffectWidget `main/f10`, a positive
status with changed lost time and positive remaining and lost times
passes (slot, remaining time, 0) at PCs 76..80. The other timing arm
passes (slot, 0, 0) at PCs 86..90. In the called `main/f15`, PCs 0..5 build
`Button_StatusEffect_<i>:CustomControl_TimerLabel`. Calls at PCs 10,
15 and 20 (LPB offsets `0x12BB`, `0x12CF` and `0x12E3`) request
`FloatData.Value0` from the second argument, `FloatData.Value1` from
the third and integer `IntData.Value0=1` through `setControlProperty`.
Common `main/f68` PCs 0..5 forward (nil, part, property, value) to
`_setProperty` at LPB offset `0x49DF`. The loaded form and registered
WidgetBase callable at `0x006F4F70` must be selected.

The [form name lookup](sqwt-name-lookup-cache.md#lookup-0x00537950)
has a root fallback at `0x00537A6F..0x00537AA3`. It builds the name
path through `0x0052D420 -> 0x004EC300`. That parser finds colon
bytes at `0x004EC309..0x004EC33E`, hashes the segments and stores
their count at `0x004EC37C`. The root fallback enters `0x00910980`
through `0x0053C31C`. Its loop passes each segment to the selected
node's `+0x20` (`0x009109A2..0x009109BF`). Button, Label and
TimerLabel use the recursive logical-child lookup `0x00910A10` in
that slot. A retained cache hit can instead supply the part directly.

INFERRED. On either route, the context join requires the shared loader to
have merged the timer constructed under R's context into the frame context
before the write. The form must retain that TimerLabel and the matched
registers must preserve its owner-keyed holders. When the part lookup selects
that label and the admitted Lua call writes before a yield, the writer and
the dispatcher share the frame's Sqwt context if TLS `+0x1C` still holds the
merged context at both points. The immediate route runs before regular
completion in that update and does not establish that the label was ready.

The changed integer write restarts the timer within the Lua write.
The reset through `0x009871C0` sets due 0 and period 125, and writes
an all-ones origin at `0x0098734B..0x0098734E`. The first later admitted
[dispatcher visit](#timer-dispatch) sets a new origin from its sample
and calls the due-zero timer at elapsed zero. An immediate restart that
survives until the first regular pass of this update can take its first
sample there if that pass admits the same timer and no earlier pass has
sampled it. After a deferred restart both regular passes of this update
have already run. Later due callbacks read the same holders while the
context and label are retained. The window-load route can also enter the
wrapper. Frame cadence, the first sample's actual delay and frame, startup
readiness and live part resolution remain UNKNOWN.

## Displayed value

STATIC. The branch compares the binary32 target with the stored start. `ms`
is the unsigned 64-bit elapsed value, and `floor(ms / 1000)` is the unsigned
division at `0x009D5880`. Conversion `0x009D6600` truncates toward zero. A
nonzero dword at `0x0137B8E8` selects its `CVTTSD2SI` branch. The other branch,
`0x009D6636..0x009D66A9`, is an x87 store and correction sequence that also
truncates toward zero for in-range values. Comparisons with the target and the
warning threshold convert the integer shown value to binary32.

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

## Consumers of the timer commands

STATIC. Cross references and a byte search of the image for the two object
addresses find the initializers (`0x00F0EED0`, `0x00F0EF50`), their exit
destructors and the firing sites in `0x0069B280`. The two name literals are
referenced only by the initializers. All 2671 script chunks of the client,
decoded with `xivl-client-scripts:tools/retail_script.py`, contain no
`TimerCommand` byte string. Two of them contain `TimerEnd`.

INFERRED: the first and second command thresholds reach no script or native
handler by object or by name. Form resources were not decoded, so a markup
binding is not excluded.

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

### Width and fill

STATIC. Width is requested through manipulator `0x009D171F`, whose target
`0x009D1713` writes 2 to stream offset `+0x18`. The fill is byte `0x30` stored at
stream offset `+0x30`. Integer insertion `0x005434A0` reads that fill
(`0x00543536`) and calls the number facet through `0x0053BA60`, slot `+0x1C`.
Facet table `0x00F91BC8` supplies `0x004E79D0` there. It formats with `%ld`
(call `0x004E54A0`, format `0x00F91C18`) and continues in `0x004E6FA0`.
`0x004E6FA0` reads the width at `0x004E7107` and pads only when the width
exceeds the text length. It tests adjust flags `0x1C0` at stream offset `+0x10`
(`0x004E7121`). With neither left `0x40` nor internal `0x100` set, it writes the
fill before the text (`0x004E71AC -> 0x004E5730`). It then clears the width
(`0x004E721E`). The initial stream flags are `0x201` (`0x0054048F`), and the
timer function sets none of the adjust flags.

INFERRED. Applying this padding to the timer text assumes that the stream keeps
that facet. A search for a replacement facet was not exhaustive.

INFERRED, under the same facet assumption. The result has the shape `MM:SS`
for a magnitude under one hour, including `00:SS` under one minute, and
`HH:MM:SS` from one hour. Width 2 is a minimum, so an hour count of 100 or more
keeps its digits. Locale grouping for longer hour counts was not assessed.

STATIC. This formatter uses no text sheet and selects nothing by language. The
string goes to Content through `0x009350A0`, which supplies
[descriptor `0x01358F94`](sqwt-listbox-constructed-parts.md).

## Appearance

STATIC. After the Content request, each call requests FontEdgeColor through
`0x00938050` (descriptor `0x013590C4`), Foreground through `0x00938020`
(descriptor `0x01359244`) and Visibility through `0x0093C2A0` (descriptor
`0x013596BC`), in that order. These are setter requests.
[Property admission](#setter-admission-and-storage) decides whether a value is
stored.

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

STATIC. On the [text colour lane route](sqwt-text-colour-lanes.md), under the
conditions listed there, lane 0 moves to shader colour component 3 and lanes
1, 2 and 3 move to components 0, 1 and 2. On its edge branch, FontEdgeColor
lane 0 does not reach the output, and output component 3 comes from the
Foreground vector.

INFERRED. Under the Direct3D 9 contracts named on that page, component 3 is
alpha and components 0, 1 and 2 are red, green and blue.

The [draw join](#draw-join) follows the two vectors through inherited
properties to a generated ContentLabel. That path serializes the owner's
binary32 lanes before storing them on the child. The
[peer push finding](damage-plate-form-rules.md#foreground-to-the-drawing-peer)
owns the separate gates on pushing colours to a Control's own peer.
Framebuffer colour remains UNKNOWN.

## Font properties and style request

The constructor's `LAB_null` request does not name a font property.
[Font property inheritance](sqwt-font-property-inheritance.md) owns how
FontSize, FontType and FontEdge reach a control from its parents and what the
style request can write on the TimerLabel.

## Installed StatusEffectWidget timer

MEASURED. Both StatusEffectWidget Window roots declare FontEdge True.
Their slot Buttons select `ControlTemplate_IconButton`. In its standard
template at lines 8 to 9 and its SD template at lines 12 to 13, outer
`Label_Timer` selects `LAB_null`, declares FontSize 11, FontType 0 and
FontStyle Italic, and contains `CustomControl_TimerLabel` of Type
`TimerLabel`. The child declares Margin `0,4,0,0` and
`FloatData.Value0..2` zero. Its font properties and Template are omitted.
The outer Label selects `ControlTemplate_Label_ClipToBounds`, defined in
those same dictionaries at lines 61 to 63 and 65 to 67 respectively. In
both definitions the root ContentPresenter sets ClipToBounds False and
uses the default ContentSource.

The [form and style digests](../script/status-effect-widget-lifecycle.md#form-defaults)
identify the four installed carriers and `common/default.style`. Decoding
the carriers with `xivl extract-resource --as sqwt` gives the template
digests in the [storyboard census](../script/timed-inform-widgets.md#storyboard-begintime-census).
The `LAB_null` Label Frame in `common/default.style` (lines 1977 to 1986)
declares its normal Skin as `NULL`, FontColor `#fff3f3f3` and
FontEdgeColor `#ff262626`. Its Frame values describe a style source
separate from the inherited text brush below.

STATIC. FontStyle descriptor `0x01359308`, Control table index 8, has
flags `0x3A` (`0x00F224B0..0x00F224C9`). Its getter uses `0x00915260`
at `0x009377AB`. The setter parses Italic as mask 1 (`0x00915219`) and
requests the style holder at Control `+0x324` through
`0x009384AF..0x009384DB -> 0x00937950`.

INFERRED. When the markup values store, both presenters match and
[logical inheritance](sqwt-font-property-inheritance.md#inheritance-gates)
succeeds, the outer Label supplies type 0, size 11 and Italic, and the
Window supplies FontEdge True. Active scaling, intervening writes and
renderer selection still qualify the effective font.

A countdown to target zero stays in the steady appearance arm while
the warning threshold retains the declared zero. The
[StatusEffectWidget lifecycle](../script/status-effect-widget-lifecycle.md#initialization-and-clearing)
owns status slot visibility and timer restart requests.

## Draw join

### Generated ContentLabel

STATIC. TimerLabel table `0x00FCACF4` and Label table `0x010738B4` select
`0x00936DB0` at primary `+0x88`. This body submits the
[Background brush](npcsay-backdrop-draw.md#from-element-to-quad-code).
The text source is a generated `Sqwt::Controls::Primitive::ContentLabel`
on the following branch.

The changed string Content request through `0x009350A0 -> 0x009367B0`
retains its text at owner `+0x344` and notifies `0x00935980`. The request
sets mask 2 at `0x009350D0..0x009350D4`. The holder transfer at
`0x00936717..0x00936721` copies that mask to owner `+0x34C`. In the
callback the Content index is 0. The string arm requires mask 2 to be
set (`0x00935A1B..0x00935A28`). With a null payload at owner `+0x340`
(`0x00935A2E..0x00935A35`), it allocates a
`0x34C`-byte child, calls `0x009354E0` at `0x00935A56` and
saves it at owner `+0x364` at `0x00935A69`. The constructor calls
Control `0x00938C80` and installs ContentLabel table `0x0106B3A4` at
`0x0093551A`. It has its own text holder at child `+0x33C`.

The callback makes a nested object Content request for the child at
`0x00935A93 -> 0x00934FF0`. On admission the object-only update retains
the earlier text lane. A nonnull child at owner `+0x364` then receives that
lane at `0x00935AB7..0x00935ACE`. Writer `0x00935200` uses the child's
text holder at `0x00935230..0x00935281`. A subsequent string-only update
with the generated payload retained can reach the same child without
another allocation. A different existing payload remains a separate case.

### Presenting the child

STATIC. ContentControl construction at `0x009362BE..0x00936306` creates
a ContentPresenter through `0x0099D650` and requests a default
ControlTemplate with this presenter as its root. The FrameworkTemplate
constructor stores that root at template `+0xB0` at `0x0099B28E`.
The presenter's constructed ContentSource is `Content`.
The [ordinary template attach](../input/sqwt-button-local-focus-flags.md#element-attachment)
reads that root and attaches it visually at `0x00936ECF` and logically at
`0x00936ED7` before calling the owner's template hook at `0x00936EEE`.

The object-payload notification at `0x00935AD3..0x00935AEF` reaches
`0x009349B0 -> 0x0092B340`, which looks for the matching logical
ContentPresenter. The ordinary presenter Content callback attaches the
payload visually at `0x0099D108 -> 0x00940B30` and logically at
`0x0099D110 -> 0x009313C0`. TimerLabel's inherited template hook
`+0x10C -> 0x00934A50` can separately deliver the retained payload
through `0x00934A6A..0x00934AC3` when a template attaches.
[Content and template attachment](../input/sqwt-press-focus-script-query.md#attach-rules-by-child-kind)

INFERRED. With the default template and admitted attachment, the visual
and logical chain is TimerLabel, ContentPresenter, generated ContentLabel.
This requires successful construction, a matching current presenter,
accepted setters and retention of the new payload. A replacement
template, a different ContentSource or a locally set child value can
change the result.

### Child font and colours

STATIC. The
[attachment and change routes](sqwt-font-property-inheritance.md#inheritance-gates)
copy FontSize, FontType, FontStyle, FontEdge, Foreground and FontEdgeColor
through the logical tree with mode 1. Their descriptor flags admit inherited
transfer. The presenter lacks the Control holders, so the read can
climb to the owner and a notifying change can forward to the child.
The generated child's own holders still decide whether the copy stores.
Its Control callbacks assemble the font handle and style through the
linked [FontSize](sqwt-font-size-property-bridge.md),
[FontType](sqwt-font-type-property-bridge.md) and
[FontEdge](sqwt-font-edge-property-bridge.md) bridges.

The colour copy uses text. Control getter arms at `0x009376EC..0x00937716`
send Foreground and FontEdgeColor through `0x009391E0 -> 0x00914E10`.
For a nonsentinel value the formatter multiplies each binary32 lane by
the double 255 at `0x00F598B0`, truncates to integer and writes
`#%02x%02x%02x%02x` (`0x00914E61..0x00914EA1`). The integer helper's
`CVTTSD2SI` arm is at `0x009D6615`. For the positive lanes here the x87
arm at `0x009D6636..0x009D6693` corrects a rounded-up integer towards
zero. Mode-1 setter arms `0x00938389..0x009383CA` reach
`0x009393D0 -> 0x00914D40` and divide the parsed byte fields by 255
before the child colour store. The parse still requires preprocessing
to retain the ordinary hex text.

INFERRED from the four file-backed vectors in [Appearance](#appearance)
and that transfer. The generated child's admitted steady Foreground
comes from `#fff3f3f3`, the warning Foreground from `#ffe47945` and both
edge colours from `#ff252525`. This is the inherited input to the child
brush, with lanes in the file's order.

STATIC. ContentLabel primary `+0x88` selects `0x00935D40`. With its
own nonempty text, it supplies the font handle at child `+0x2CC` and
style at `+0x324` to the run construction at
`0x00935E3E..0x00935E98`. The ordinary unsplit path copies the child's
Foreground and FontEdgeColor at `+0x300/+0x308` to a FontColorBrush
(`0x009360B3..0x00936103`) and calls `0x0098B470` at `0x00936136`.
Brush slot `+4` selects `0x009A2EA0`, which passes both vectors to
drawing context `+4` at `0x009A2ED4`. With DrawingToolContext
`0x00FA28E4`, that slot reaches `0x00559F00 -> 0x0054D7B0` and the
[DrawText colour and cache rules](bitmap-font-edge-text-dispatch.md#td-02-command-colors-and-cached-state).
The selected backend, cache and override gates still apply.

### Visibility of the visual subtree

STATIC. An admitted notifying Visibility change takes
`0x0093B7E0..0x0093B804`. It tests owner `+0x158` for 2 and requests
that Boolean as VisualVisibility through `0x009404A0`. The changed
VisualVisibility callback reads owner `+0x84` bit 5 and sends it to the
current peer's `+0x2C` at `0x0093FE8A..0x0093FEA5`. Peer acquisition
can also send the dirty retained bit at `0x0093F978..0x0093F997`.
DrawingToolContext cell `0x00FA2910` selects `0x00559F90`, which
stages that bit at record `+0x354`. The flush sends local item
`0x26` for 0 at `0x0054E908..0x0054E93D` and for 1 at
`0x0054F0C3..0x0054F0EA`. Admitted WindowActor dispatch through
`0x007FA8FF -> 0x008CEC60` stores it at current WindowContext
`+0x12B` at `0x008CF378`.

The [context parent route](sqwt-render-transform.md#consoleicontray-push-icon-descendant-draw)
places the child contexts under their visual parents. Draw
`0x008CE7D0` checks `+0x12B` at `0x008CE80C..0x008CE813` before
the ordinary child traversal at `0x008CEB47..0x008CEB85`. With
the tracked context parentage and delivered visibility state, a
Hidden TimerLabel suppresses the visit to its text descendant.
The output rule depends on the retained scene tree and successful
message delivery.

### Reproduction

Read the confirmed PE with Ghidra or LLVM objdump. Check TimerLabel,
Label, ContentLabel and DrawingToolContext table cells and follow
`0x00935980`, `0x009354E0`, `0x009349B0`, `0x00934A50` and
`0x0099D0A0` for the payload and its parent. Read colour formatter
`0x00914E10`, parser `0x00914D40` and the four binary32 vectors
in Appearance, then follow `0x00935D40` to the brush. Follow
`0x0093B700`, `0x0093FE00`, `0x00559F90`, `0x0054E890`,
`0x008CEC60` and `0x008CE7D0` for visual visibility.

## Limits

The actual selected instance, retained presenter and effective runtime
font remain UNKNOWN. The standard Main Menu
[Return template](../script/main-menu-command-route.md#return-countdown)
declares TimerTextBlock and uses a separate draw route. The
[thread context](#thread-context) join is conditional on the selected status
submission and ordinary shared-loader routes. Actual attached inputs on a
live part, command consumers, rendered pixels and nonfinite or
out-of-range inputs remain outside this finding.
