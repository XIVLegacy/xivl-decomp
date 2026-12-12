# Sqwt NumberInputBox pointer edit

A short primary-button press and release on an eligible stock quantity
arrow selects the digit on MouseDown and requests the signed step on
Click. A separate MouseRepeat route can also request a step. An effective
change can supply the subscribed hand-in widget with its new count.

## Inputs and method

Target is FINAL FANTASY XIV 1.23b build 2012.09.19.0001, `ffxivgame.exe`,
PE32 i386, base `0x00400000`, 15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
All addresses are VAs. Evidence IDs NI-POINTER-ROUTE, NI-POINTER-EDIT,
NI-POINTER-COMMAND, NI-KEYBOARD-DIGIT, NI-DIRECTION-CANDIDATE and
NI-DIGIT-FOCUS-RECIPIENT, NI-SHOP-DIGIT-KEY-INGRESS and
NI-SHOP-DIGIT-VERTICAL-STOP are STATIC. NI-POINTER-ASSET
and NI-POINTER-LUA are decoded client data. Ghidra CLI, Apple LLVM 21.0.0
and an independent PE section reader establish the instruction and table
identities.
Executable verification was static.

The [integer range](sqwt-number-input-box.md) page identifies the SQWT
inputs, names and exact container and decoded digests. The selected
`common/LABBasisNumberInputBox.tpl` subtree was decoded and re-encrypted
byte-exactly. The [hand-in script contract](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/event-item-select-widget-contract.md)
identifies `eventitemselectwidget.le.lpb` by the tracked encoded resource
path. The two base script identities are recorded in
`xivl-client-scripts:manifests/retail_lua_coverage.json` under
`widget/widgetbaseclass` and `widget/widgetbaseclass_common`. Their LPBs
and decoded Lua 5.1 payloads matched the manifest lengths and hashes.
The Lua findings use instruction PCs and absolute decoded-payload byte
positions from `xivl-client-scripts:tools/build_quest_contracts.py`.

## Short primary-button gesture

The [numeric callback](../input/sqex-mouse-numeric-callback.md) supplies
mask 1 to the primary-on and off fields for admitted cases `0x201` and
`0x202`. The [provider](../input/sqwt-rapture-mouse-device.md) and
[preview producer](../input/sqwt-mouse-preview-producer.md) own the
conditional feed and point-target join. On the admitted route with exact
mask 1 the named preview descriptors select the left-button methods.
This is a conditional static join from the callback state. The running
provider, callback installation and actual pointer sample remain outside
this trace.

Let C be the NumberInputBox, D the selected NumberLabel and B either
RepeatButton at D+`0xAA0` or D+`0xE54`. The [digit grid](sqwt-number-input-digit-grid.md)
establishes initial selection and visibility. The [button frame](sqwt-number-input-button-frames.md)
page establishes the arranged, clipped hit box. The
[child-first point query](sqwt-command-parameter-consumer.md#local-hit-flags-and-child-first-query)
can select a child whose own local hit flag is set even when an ancestor
has its local hit flag clear. RepeatButton shares that query path. The
following case assumes the selected arrow is visible, eligible and is
the retained recipient of both press and release, with no repeat or
double-click report and with the local handled and stop gates admitted.

| Input event | Dispatcher and RepeatButton table cell | Effect on the admitted path |
| --- | --- | --- |
| PreviewMouseLeftButtonDown, id `0x0D` | `0x0091D4BE`, `+0xAC`, `0x010798A8 -> 0x0097EFF0` | After the base call, a clear handled byte and true local IsHitTestVisible admit the IsPressed write. The eligible update sets bit `0x20` at B+`0x3AE`. |
| MouseDown, id `0x08` | `0x0091D514`, `+0xBC`, `0x010798B8 -> 0x00936F70` | The call at `0x00936FA5` invokes the ordinary handler store through `0x0091F4B0`. Its dispatch checks the owner, stop byte and store pointer at `0x0091F4B3..0x0091F4D5`. |
| PreviewMouseLeftButtonUp, id `0x0F` | `0x0091D4D0`, `+0xB0`, `0x010798AC -> 0x0097F080` | The base call precedes the handled and hit flag gates. The method snapshots IsPressed, clears it on the eligible update branch, and invokes `0x0097EBA0` at `0x0097F11E` for ClickMode 2 and the set snapshot. |
| MouseRepeat, id `0x1C` | `0x0091D424`, `+0xA0`, `0x0107989C -> 0x00998890` | After the base handler, a clear handled byte and exact mask 1 issue a separate Click through `0x009987C0` at `0x009988B2`. |

The generic producer submits the preview down at `0x0091AA79`, then
MouseDown at `0x0091AA97` when the first call returns a target. Its
MouseDown descriptor is `0x0135942C`, initialized with id `0x08` and
strategy 0 at `0x00F22C40..0x00F22C56`. Its dispatcher calls the
`+0xBC` method before named MouseLeftButtonDown specialization. The
repeat pair at `0x0091AB1F` and `0x0091AB3D` uses a separate provider
mask and descriptors. MouseRepeat descriptor `0x013593B4` is initialized
with id `0x1C` and strategy 2 at `0x00F22BB0..0x00F22BC6`. The producer's
separate up argument reaches preview at `0x0091ABCE`.

The NumberLabel constructor registers the same MouseDown handler on both
B input interfaces at `0x0069DE78..0x0069DE95`. The handler at
`0x0069CCA0` stores D at C+`0x3B84`, refreshes the old and new arrow
visibility and reveals places through D (`0x0069CCB2..0x0069CCD1`).
The constructor also requests Focusable false on both arrows at
`0x0069E1B3..0x0069E1C8` through descriptor `0x0135975C`.
This selection is separate from keyboard focus. ButtonBase supplies
ClickMode 2 and starts IsPressed clear. The IsPressed initializer
writes flags `0x80` at `0x00F25E39`. In `0x0097F277..0x0097F2D3`
that seeds low metadata bit `0x02`, admitting the internal pressed
mutation when retained. The default ClickMode 2 takes the release
Click branch and leaves the earlier preview-down ClickMode 1 branch
outside this short-press profile. The count-2 branch in `0x00936F70`
is also outside this profile.

## Click target, step and effective value

At `0x0069E7CA..0x0069E7D2` the rebuild calls the digit command builder
with the decimal place and C. `0x0069C340..0x0069C3F5` installs the
`Slider.AddCommandParameter` command `0x013609B0` on both B objects,
sets kind-1 parameter integer 0 to the place or its negation, and
calls the explicit CommandTarget setter `0x00954180` with C for both
arrows. For the ones place, Up and Down therefore request `+1` and `-1`.
The rebuild also selects the ones place before a player changes it.

`0x0097EBA0` raises Click id `0x38` with B as source. RepeatButton
input slot 13 selects `0x0097ECE0`, and its Click case calls primary
slot 71 `0x0097EB60`. With the stored CommandTarget retained, the
lookup at `0x0097ED2E` returns B+`0x378`'s pointee C, and the
recipient adds `0xB4` before calling command `+8` at `0x0097ED73`.
The command was constructed as a RoutedCommand at `0x00F27FE9`.
The [command route](sqwt-command-parameter-consumer.md#target-and-route)
therefore runs PreviewExecuted and then Executed under its ordinary
handled and stop gates, using C's explicit interface.

NumberInputBox input table cell `0x00FCB288` maps Executed virtual
`+0x104` to `0x0069C5E0`, which calls integer Slider at `0x0069C614`.
Its base store runs first at `0x009970AA`. C's exact Executed
handler `0x0069C1F0` consumes a negative step below `-1` when integer
1 is zero and the sum is at most zero. For an unhandled
AddCommandParameter, the Slider adds integer 0 to the effective Value,
quantizes by SmallChange, and calls the typed Value setter at
`0x00997169`. The constructed SmallChange is 1. The usual signed
range clamps the resulting request. Only a changed effective value
raises integer ValueChanged (`0x0135ADE8`, id `0x30`, strategy 0) with
C as source and original source (`0x00967215..0x009672C8`).

## Middle digit and embedded text editor

STATIC. Let C be the complete NumberInputBox and D one current generated
NumberLabel from C's digit vector. D's middle ContentPresenter is at
`D+0x36C`, with its input interface at `D+0x420`. The rebuild installs a
MouseEventHandler owned by C with callback `0x0069C020` on that interface
at `0x0069E655..0x0069E6F9`. Its descriptor is `0x013596EC`,
PreviewMouseDown. Initializer `0x00F22BE0` uses name `0x0106BFB0`, id 7
and strategy 2. Each arrow has its own input interface.

On that admitted callback, `0x0069C020..0x0069C06B` requests VisualOpacity
1, IsHitTestVisible true and Focusable true on the embedded TextBox at
`C+0x11D0`, then requests focus through that editor's input `+0x38` and
marks event `+0x19`. The handler runs on the press and limits its
writes to the editor and the event. The primary-press profile requires the
native point route, current presenter attachment and handler store gates.
The arrow handler selects on MouseDown and steps on release. The
[generated digit geometry](sqwt-number-input-digit-grid.md#digit-controls-and-value-binding)
owns the ContentPresenter and arrow layout.

The constructor also registers `0x0069BF00` on C's own KeyDown descriptor
`0x01359614` (`0x0069DB3C..0x0069DB64`). Initializer `0x00F22EE0` supplies
name `0x0106C0EC`, id 2 and strategy 0. If event source `+8` equals complete
C and key dword `+0x2C` is `0x30..0x39`, the handler replaces editor Text
with the corresponding one-character ASCII digit. It then requests the same
opacity, hit, focusable and focus state and marks the event
(`0x0069BF2C..0x0069BFFA`). A separate `0x60..0x69` key arm subtracts
`0x30` to derive the same character. The source comparison appears in the first arm. The
contract starts with the routed KeyDown record. The OS key producer,
modifier priority, repeat behavior and general text input remain unverified.

Constructor `0x0069DA31..0x0069DA53` binds editor Text descriptor
`0x0135A660` to C's Value descriptor `0x0135ADF4` with mode byte 1 at
Binding `+0xA4`. The [binding mode](sqwt-keyframe-target-binding.md#observed-controltemplate-owner-and-binding)
is OneWay. The constructor's `0x00959710` call sets TextAlignment
descriptor `0x0135A588` to byte 1 (`0x0069D98F..0x0069D99F`).
The current editor Text pointer is at editor `+0x1758`, complete
`C+0x2928`. The bounded ASCII insertion path is described below. General selection,
deletion, paste, IME and accepted nondecimal input remain outside this trace.

The middle handler preserves the current Text. NumberInputBox's
focus-change callback `0x0069CE70..0x0069D044`, registered
on the editor at `0x0069DAC0..0x0069DB1D`, compares the new focus interface
at event `+0x2C` with editor input `C+0x1284`. On equality it makes the
editor visible to painting/input and sets each generated digit's opacity
and hit flag to zero. Otherwise it hides the editor and restores digit
opacity and hit flags. It resets C's selected place `+0x3B84` to the first
vector entry and refreshes the two affected arrow pairs. The editor
keeps its current buffer under the middle press and this focus callback.
The OneWay binding supplies later Value changes. General caret and selection
behavior belongs to the separate focus and input-method path at
`0x00930D20 -> 0x0098BB00`.

### Ordinary ASCII text after the first digit

STATIC. The ordinary TextInput descriptor is `0x01359710`, name
`0x0106C150`, id `0x24`, strategy 0 (`0x00F23030..0x00F23046`).
Dispatcher `0x0091D320` selects input virtual `+0x88` for that id. The
constructed TextBox input table `0x0106EC8C` has cell `0x0106ED14` pointing
to `0x0097A570`. This is a text record, separate from KeyDown.

The desktop input handler `0x0091AC80` has an id-`0x57` arm at
`0x0091ACBD`. It excludes exact Text strings LF and CR, then submits
PreviewTextInput `0x01359780` and TextInput `0x01359710`, in that order,
through current-focus router `0x0091EE90` (`0x0091ACE2..0x0091ACF8`).
That router requires nonzero current focus `0x01357020`, builds the retained
input route and supplies its current source/original source before invoking
eligible entries. The producer of the id-`0x57` record and OS character
notification order remain outside this trace. A host supplying one ordinary
text record for one character is an interoperability input assumption.

At `0x0097A579`, the TextBox handler first calls its inherited handler store.
Editor IsReadOnly, complete editor `+0x371` mask `0x20`, consumes the event
without insertion (`0x0097A57E..0x0097A58D`). This property is descriptor
`0x0135D7E4`, name `0x01074AD8`, initialized at `0x00F251C0`.
Otherwise insertion requires the handled pointer at event `+0x10` still
to read zero (`0x0097A590..0x0097A596`). Event `+0x1C` points to the text
string and `+0x20` to nonnull input metadata. The ordinary profile below
requires no retained composition and an empty metadata string at `+0x58`.
The handler forwards the text to complete TextBox virtual `+0x120` at
`0x0097A611..0x0097A629`, then marks the event at `0x0097A6C0`.

TextBox primary table `0x0106EDB4` selects `0x0095B3F0` at `+0x120`
and `0x00958C80` at `+0x11C`. The first method checks any input-character
restriction and MaxLength before calling the second. Restriction reader
`0x0098B880` returns `0xFF` when attached
InputMethod.SqwtInputAllowedChars, descriptor `0x013600E8`, is absent.
Under that result `0x009568A0` leaves the supplied text unchanged. Other
restriction modes and custom character matching are outside this profile.

NumberInputBox rebuild sets editor MaxLength, descriptor `0x0135A4EC`,
through `0x00959590` at `0x0069EAB7` to the generated digit count. The same
count supplies the editor column span. MaxLength lives at editor `+0x1764`.
Positive Maximum 50 therefore gives two digit cells and MaxLength 2. The
MaxLength branch in `0x0095B3F0` accounts for the existing document and any
selection before admitting or shortening input. The bounded case below
requires that admission and uses one plain ASCII digit within two-character
capacity. The numeric range clamp runs on commit.

The underlying insertion `0x009586C0` starts from CaretIndex at editor
`+0x1750`. A nonempty ASCII digit passes its first-byte checks
(`0x009586E5..0x009586F4`). If SelectionLength at `+0x1748` is nonzero,
`0x009585D0` removes the selected range and clears it before insertion.
Otherwise insertion uses the current caret. It calls the document's `+0x14`
at `0x009587B0` and returns the resulting position. The constructed editor
uses WrapTextDocument, whose `+0x14 -> 0x0098C180` forwards to its contained
LineTextDocument `+0x14 -> 0x0098C8F0`. That method splices the supplied text
at the requested position and returns the original position plus the
inserted character delta (`0x0098CBC7..0x0098CC0A`).

`0x00958C80` stores that returned position in CaretIndex and synchronizes
the resulting document back into Text through `0x00958A80` on the
non-composition path. The latter requests the Text property notification
after updating its retained string. The TextInput route updates the editor
buffer and caret. Value keeps its prior setting until the commit route
consumes the resulting Text.

STATIC. The initial own-box digit seed uses whole-Text replacement. Text's
ordinal-3 callback is `0x00958ED0 -> 0x00958800`. With ordinary writable
selection and caret cells, the replacement clears SelectionStart to -1 and
SelectionLength to 0, rebuilds the document from Text, then assigns
CaretIndex from the returned insertion position
(`0x00958829..0x00958953`, `0x009589CD..0x009589EE`). ASCII seed `1`
gives caret 1 and clears the selection.

A later top-row ASCII KeyDown originates from the focused editor. The
NumberInputBox seed arm requires exact source C. The associated TextInput
record can use the insertion route above. The separate numpad seed arm
has its own source conditions. The middle-press and NumberInputBox focus
callbacks preserve the current Text and selection. Physical pointer caret placement,
selection overrides, composition, paste, held repeats and first-key character
notification suppression remain unverified.

INFERRED bounded case. With the current constructed editor writable,
IsReadOnly false, no character restriction, no composition and admitted
MaxLength 2, an own-box ASCII seed `1` followed by one TextInput record
containing `2` yields Text `12`, CaretIndex 2 and no selection. For prior
Value 7 and bounds 1..50, Value stays 7 until Operate commits 12 and raises
one effective ValueChanged. The fixture starts with two admitted input
records. OS event ordering and duplicate suppression remain unverified.
LLVM instructions, descriptor and name data, vtable cells and PE identity
checks corroborated the Ghidra leads.

### Commit and editor cancel

STATIC. NumberInputBox Executed handler `0x0069C5E0` receives input C+0xB4
and calls the Slider handler first. Its source comparison at
`0x0069C619..0x0069C624` is input receiver `+0x111C`, exactly complete
editor `C+0x11D0`, against event source `+8`. The comparison requires
the exact embedded editor.

| Admitted editor-source command | Ordered effect | Native locator |
| --- | --- | --- |
| `ApplicationCommands.Operate`, `0x01357C88` | Set editor opacity, hit flag and Focusable to zero. Read Text or empty fallback. Convert through `0x00988A30` and request C's typed Value. Save effective Value at `C+0x3B80`, request focus on C and mark handled | `0x0069C62A..0x0069C6A1` |
| `ApplicationCommands.MoveFocus`, `0x01357968`, integer-0 low byte 10 | Set the same editor opacity, hit and Focusable to zero. The NumberInputBox arm ends after hiding the editor and preserves Text and Value | `0x0069C6AA..0x0069C6EA` |

The constructor builds an Escape key gesture, key `0x1B` with modifier mask
0, and a KeyBinding for MoveFocus with kind-1 integer 0 equal to 10
(`0x0069D883..0x0069D8FA`). It inserts that binding into the embedded
editor's collection at editor `+0xE0` (`0x0069D925..0x0069D939`). Actual
key dispatch, admission and focus movement remain the ordinary binding and
base-handler conditions.

The integer converter and signed range are the
[ordinary Value path](sqwt-number-input-box.md#range-properties-and-event).
Only an effective changed Value raises ValueChanged. The existing template
and current widget subscriptions remain necessary for the Lua quantity
consumer. A decimal Text commit uses the integer converter and Value
setter. The negative-place gate belongs to AddCommandParameter. ValueChanged
requires an effective value change after clamping. The
[digit-source MoveFocus branch](#keyboard-digit-focus-and-value-commands)
owns the saved-value restoration.

The [Search form](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/search-recruitment-native-boundaries.md#begin-search-activation-and-first-use-filters)
selects this constructed type for CustomControl_LevelFrom and
CustomControl_LevelTo. The ShopEdit mode-12 section below identifies its
CustomControl_NumberInput and numeric template. The three selected type
attributes and form cipher round trips were independently checked. Their
widget-specific persistence, subscription and result behavior remain separate.

INFERRED bounded shared behavior. An admitted current middle-digit primary
press can reveal the editor in Search or ShopEdit without changing Value.
An admitted own-box key 7 can instead seed Text with `7`. With bounds 1..50
and prior Value 12, editor-source Operate then requests effective Value 7
and one changed ValueChanged event. Editor-source MoveFocus 10 before the
commit leaves Value 12 and requests no ValueChanged. This derived fixture
covers the same constructed NumberInputBox under each widget's callback
and focus gates. The observations use static analysis.

## Conditional hand-in command delivery

The Label that wraps each NumberInputBox selects
`ControlTemplate_Label_NumberInputBox`. Its EventTrigger at template
line 5 declares `RoutedEvent=ValueChanged`, `SourceType=Slider` and
no SourceName. The action at line 6 supplies command
`NumberInputBox.ValueChanged`, `PropertyName1=Value`, a one-Int format
and no CommandTarget. The independent sound action is at line 7.

EventTrigger setter `0x009B1680` selects RoutedEvent name resolution
through `0x009B1F50` for property index 0, and SourceType storage at
`+0x54` for index 2. Descriptor resolution through `0x00914BB0` calls
`0x0097F900`, whose registry resolves the named event. The checked
ValueChanged initializer supplies the single literal at `0x0106FD84`
and descriptor `0x0135ADE8` (`0x00F23F70..0x00F23F86`).

With the form and template attached as declared, the bubbled event can
reach the containing Label. Label input slot 13 (`0x010737C0`)
selects `0x00935380`, which calls `0x00938BA0`. Its current-template
trigger pass runs under the stop and template guards. EventTrigger
virtual `+8` (`0x0107D55C`) selects `0x009B1820`. Its descriptor
comparison is at `0x009B1865..0x009B186B`. The SourceType comparison
at `0x009B1871..0x009B189E` uses event source `+0x08`, so this is a
class test on C. Integer Slider constructor `0x009985A0` installs
class descriptor `0x0136064C` with name Slider at
`0x009986F7..0x0099871E`. NumberInputBox `0x0069D2D9..0x0069D2FE`
appends its name through the same constructor `0x00933290` before
replacing the class pointer. That constructor copies the prior class
path and appends a dot-delimited component. `0x009335D0` uses the
source's current class descriptor and `0x00933400` searches its path
for the dot-delimited `Slider` component (`0x00933439..0x00933496`).
This admits the NumberInputBox subclass when the descriptor and
source are retained.

The admitted `ExecuteCommandAction` reads the source property at
`0x009B29D4`, formats and parses the Int record (`0x009B2B1F`), and
uses C as the default target (`0x009B2B40..0x009B2B7E`). This produces
an Executed command on C's interface with one integer, the effective
Value. The ordinary form subscriber uses the named control's own
handler store. The [subscription and argument gates](sqwt-command-parameter-consumer.md#subscription-gate)
remain conditions for delivery. No form-controller gate is named for
EventItemSelectWidget in the checked seven-widget table.

| Installed script | Location | Observed operation |
| --- | --- | --- |
| `EventItemSelectWidget.initAsk` | `root/proto0` PCs 207-210 and 243-250, last call byte 1683 | Loop 1 through 16 registers `setControlCommandCondition` for each `CustomControl_NumberInput_` plus its row number and `NumberInputBox.ValueChanged`. |
| `WidgetBaseClass.setControlCommandCondition` | `widgetbaseclass_common` `root/proto55` PCs 0-4, call byte 17114 | Passes the control, command and numeric priority 5 to `_setUICommandCondition`. |
| `WidgetBaseClass._onUICommandEvent` | `widgetbaseclass` `root/proto6` PCs 6-12, call byte 2650 | Forwards to `processUICommandEvent`. |
| `WidgetBaseClass.processUICommandEvent` | `widgetbaseclass_common` `root/proto13` PCs 189-195, call byte 10738 | The checked command has no earlier matching arm. The default branch forwards all five arguments. |
| `EventItemSelectWidget.processUICommandDefault` | `root/proto5` PCs 0-3, call byte 5351 | The command match calls `setOperateButtonEnable`, which reads the current widget values. |

The registered numeric priority selects `_onUICommandEvent` under the
normal form and Lua actor gates. For a root form lookup the one-int adapter at `0x0075D550`
uses `0x008A3FE0` and `0x006F58A0`, which joins the supplied-context
gate at `0x006F593C`. The resulting static chain is conditional on the
ordinary input target, successful form and trigger attachment, accepted
range write, live owner and eligible scheduler. Clamped no-change edits
produce no new ValueChanged event. General keyboard and editor input, pad,
repeat cadence, alternate pointer targets, command loss under concurrent
priority-5 events, actual sound and original live delivery remain open.

## Keyboard digit focus and value commands

STATIC. The [Layout0 binding rows](../script/main-menu-command-route.md#key-bindings)
associate `ApplicationCommands.MoveFocus` (`0x01357968`) integer 0
values 1, 2, 3 and 4 with Left, Up, Right and Down. Value 9 is the
descendant focus request and 10 requests the tab-stop ancestor in the
[generic focus path](../input/sqwt-pointer-route.md#focus-movement-codes).
The branches below start at the delivered focus or command event.

The NumberLabel constructor at `0x0069DC8F` installs input table
`0x00FCB44C` at D+`0xB4`. GotKeyboardFocus slot `+0xE8`
(`0x00FCB534 -> 0x0069CC50`) reads the parent at input `+0x1154`,
stores complete D in C+`0x3B84`, and calls `0x0069C1A0` for the old
and new nonnull selections (`0x0069CC54..0x0069CC7F`). That helper
requests raw Visibility 2 on both arrows of the selected digit and 1 on
both arrows of the unselected digit. The focus handler then calls its
base at `0x0069CC8B` and writes 1 to the focus flag at `0x01356F31`
through `0x0091B580` (`0x0069CC92`). Its effect here is digit selection
and visibility. The value changes through the command paths below.

The NumberInputBox candidate virtual `+0x68`
(`0x00FCB1EC -> 0x0069C2B0`) handles code 9 by returning D+`0xB4`
from selected D at C+`0x3B84`. When selection is null, it reads
index 0 of the current vector at C+`0x397C` and returns that digit's
input interface when nonnull (`0x0069C2BA..0x0069C2F8`). The
vector access requires a nonempty vector. Other codes delegate to
`0x0092E650` at `0x0069C307`.

NumberLabel Executed slot `+0x104`
(`0x00FCB550 -> 0x0069C0F0`) first calls FrameworkElement
`0x0092D1F0`. That base calls the inherited handler store, checks the
handled pointer at event `+0x10` and, on the MoveFocus arm, writes 1
to event `+0x19` and calls input virtual `+0x64`
(`0x00FCB4B0 -> 0x0091CD60`, call at `0x0092D326`). The latter can
request focus on a candidate returned by `+0x68`. On NumberLabel,
that cell (`0x00FCB4B4`) selects generic `0x0092E650`. After the base,
the digit tests the command and the low byte at event `+0x7C`
directly. The base's handled mark leaves its digit-specific branch
eligible. Byte 2 sends the command of D+`0xAA0` and byte 4 sends the
command of D+`0xE54`, through `0x00953C80` at `0x0069C114` and
`0x0069C128`. The helper requires an assigned Command at arrow
`+0x370`, uses its stored parameter at `+0x380`, and passes the input
interface of the explicit target at `+0x378` when present. The
[configured arrow commands](#click-target-step-and-effective-value)
request the selected decimal place or its negation through
`Slider.AddCommandParameter`. The ordinary command and Value gates
also apply to this dispatch.

When NumberInputBox Executed (`0x00FCB288 -> 0x0069C5E0`) receives a
digit-source MoveFocus, it calls its Slider base first and then
matches event source `+8` against the stored target at D+`0x340`
for an exact member of C's current digit vector
(`0x0069C72C..0x0069C74A -> 0x0069C250..0x0069C2AC`).

| Integer-0 low byte | Matching digit | Box effect and locator |
| --- | --- | --- |
| 10 | Any matched digit | Request saved Value at C+`0x3B80` through typed setter `0x00967090` (`0x0069C753..0x0069C76A`). |
| 3 | Vector index 0, the ones digit | Dispatch `Slider.MinimizeValue` (`0x01360AF0`) on C's input at `0x0069C76F..0x0069C7FA`. |
| 1 | Vector index count minus 1, the largest place | Dispatch `Slider.MaximizeValue` (`0x01360A50`) on C's input at `0x0069C7B0..0x0069C7FA`. |

Initializers `0x00F28020` and `0x00F280A0` bind the max and min
command objects to the names at `0x01078E58` and `0x01078E70`.
On an admitted nested command, the integer Slider reads Maximum or
Minimum and takes the ordinary quantization and Value setter
(`0x0099712E..0x00997169`). The saved Value is sampled by the
NumberInputBox's `IsKeyboardFocusWithinChanged` callback
`0x0069C230` when C+`0x15D` bit 5 is set. Its constructor
registration is at `0x0069DBCC..0x0069DBF1`, on descriptor
`0x01359468` with name `0x0106BE24`.

### Earlier Layout0 slot bindings in standard ShopEdit

MEASURED. The authenticated `key_config` replay pinned by
[Layout0 vertical focus](sqwt-listbox-constructed-parts.md#layout0-vertical-keyboard-focus)
puts `UILuaCommands.PushSlotPrev` at row 1007 and
`UILuaCommands.PushSlotNext` at row 1025, before MoveFocus rows 1013 and
1031. They share the corresponding unmodified Up and Down defaults.
Their parameter kind is 0, and repeat is enabled. These are distinct from
the Desktop's Shift-modified, group-0
[ActionBarSlot aliases](sqwt-command-parameter-consumer.md#actionmenu-keyboard-aliases).

STATIC. Keyboard collection walker `0x00921110` calls command slot `+8`
at `0x00921233` and compares AL with 1 at `0x00921235`. Only that exact
result reaches gesture reset at `0x0092126D`. A different result reaches
the next entry through `0x0092126F..0x00921276`. The walker can reach a later
matching MoveFocus binding after an unhandled match.
The [RoutedCommand result](sqwt-command-parameter-consumer.md#executed-event-delivery)
is the last routed event's handled byte.

MEASURED. The standard ShopEdit form identified below has no root
`ConsumedCommand` attribute. Its selected template
`widget/ShopEditWidget.tpl` is 577 bytes, SHA-256
`874bfe4f44bd57ab43d574e2b94b5173a5f6a7414ede1477bbfe844eca45ac57`,
with decoded SHA-256
`67bc6670e6e1d12b408b7629870c899ff2cd5a7143b9ad54356c1977eb5e5bf1`.
It supplies the numeric ValueChanged action and no PushSlot action.
ShopEdit `root/proto0` registers root Cancel at PC 51, Done and Back
Operate at PCs 54 and 57, their Cancel subscriptions at PCs 60 and 63,
and numeric ValueChanged at PC 71. The corresponding decoded byte
positions are 873, 885, 897, 909, 921 and 953. The original ShopEdit,
`widgetbaseclass_common` and Desktop connector chunks contain no PushSlot
name constants. The [common consumed-list rewrite](../input/escape-key-routing.md#who-handles-cancel)
and the authenticated `common/Desktop.form` consumed list also omit both
PushSlot names. Computed registration and later property changes remain
outside the declaration and operand census.

STATIC. ShopEdit is outside the
[form gate factory's selected names](sqwt-command-parameter-consumer.md#form-gate-object).
The ordinary handler's
[subscription miss](sqwt-command-parameter-consumer.md#subscription-gate)
returns without a Lua call. Desktop input cell `0x01069328` selects
`0x0091A170`, which handles only Window Close, MoveWindow and ResizeWindow
before delegating to `0x00926320` (`0x0091A17F..0x0091A19F`). The latter
has the ordinary [Window command arms](sqwt-anime-property.md#window-handler).
These native arms do not identify the PushSlot commands. A fresh fallback
RoutedCommand clears its native gate word `+0x78` at `0x00928D15`.
An [existing same-name registry hit](sqwt-command-parameter-consumer.md#command-name-resolution)
retains its current object and has no equivalent fresh-construction guarantee.

INFERRED bounded fallthrough. With the generated ContentLabel as the
retained ShopEdit recipient, the attached ordinary ancestor route,
slot commands of the
[qualified RoutedCommand family and no-gate route](sqwt-command-parameter-consumer.md#retained-pushslot-construction-and-the-no-gate-route),
unchanged shipped subscriptions and consumed lists,
and no ActionMenu scope or additional interceptor, an unhandled PushSlot
attempt permits the later MoveFocus binding. Live key delivery and initial
digit focus remain unobserved. The NumberLabel's executed
Up or Down step above still uses its original D after its base call, even
if that call moved focus. Preserving focus is a separate claim, and the
ShopEdit callback still tests current focus-within when it runs.

Reproduce by verifying the pinned executable, decoding the selected SQWT
carriers with exact re-encryption, and reading the original LPBs with
`xivl-client-scripts:tools/retail_script.py` and `ChunkReader` from
`tools/build_quest_contracts.py`. Match the script manifest digests before
reading the PCs. Compare Ghidra disassembly and section-mapped original
instructions for `0x00921110..0x0092128D`, `0x0091A170..0x0091A19F`,
`0x00926320` and `0x00928C90..0x00928D18`. Current profile substitutions,
same-name registry reuse, modified handlers, current scope selection and
the base directional candidate remain admission conditions.

### A requested digit gives focus to its ContentLabel

STATIC. NumberLabel D owns a ContentPresenter at D+`0x36C` and
a generated ContentLabel L stored in the Content object lane at
D+`0x340`. The digit constructor writes the string Content at
`0x0069E0A5` and reads and casts the generated object at
`0x0069E0BB..0x0069E0D8`. The ContentLabel constructor
`0x009354E0` calls Control at `0x0093550C`. Its descriptors
`0x012BD09C` and `0x01269E68` identify the ContentLabel and Control
types. Control initializes IsTabStop true (`0x00938F49..0x00938F53`).
L's constructor requests Focusable and IsHitTestVisible false
(`0x00935613`, `0x0093561D`). The digit constructor requests both
true on that exact L after the cast (`0x0069E0F2`, `0x0069E1A5`).
L's primary tab-stop getter is `0x0106B488 -> 0x00936F50`.

The retained digit template supplies the Grid and ContentPresenter.
The Content transfer `0x00934A50` reaches its presenter through
`0x009349B0 -> 0x0092B340`. The presenter attaches the Content
at `0x0099D108` and `0x0099D110`. On the admitted path the parent
attach stores complete parent `+0x240` and input parent `+0x60`
(`0x0093145B`, `0x00931405 -> 0x0091E180`). The
[constructed digit grid](sqwt-number-input-digit-grid.md#control-and-template-grid)
owns the embedded part layout.

The box's mode 9 candidate is D's input interface, as traced above.
The candidate request at `0x0091CD7F` enters D's
`0x00FCB484 -> 0x0091E3E0`. The ordinary non-scope-root branch
requests mode 0x0F at `0x0091E610..0x0091E61E`. D's
`0x0092E650 -> 0x0092E6A7 -> 0x0092E5F0` tests visible-chain,
enabled, Focusable and IsTabStop on the self path. D's Label base
requests IsTabStop false. The fallback at `0x0092E635` searches
descendants using `0x0092E020`. That search recurses beneath
ineligible intermediates (`0x0092E20D..0x0092E243`).
The admitted tree has L eligible beneath the nonfocusable Grid
and ContentPresenter, with both arrow buttons Focusable false.
D's focus request invokes the returned L interface's focus method
at `0x0091E62F`. L can retain itself on the mode 0x0F self path.

After the modal, preview and request gates admit the change, the focus
store (`0x0091E75C`) sets the current input recipient
(`0x01357020`) to L+`0xB4`. GotKeyboardFocus
(`0x0135945C`, route call `0x0091E880`) can bubble from L through
the presenter and Grid to D's `0x0069CC50` handler. That handler
selects D at C+`0x3B84`. A subsequent null-target command can use L
as its source. The box compares that source to D+`0x340` at
`0x0069C29A` for the digit-specific command effects above.

The installed Gil script selects its named NumberInputBox and then
focuses the modal editor. The default Layout0 Enter bindings include
LogControlPressKey, Operate and MoveFocus 9. The digit path begins
when the last binding reaches the focused box. Earlier handled bindings,
a different focus recipient, a rejected preview or an inactive modal
can prevent that delivery. Actual retail key delivery and lateral
selection remain open.
[Gil editor and focus request](https://github.com/XIVLegacy/xivl-client-scripts/blob/79858cd638d9710bf28eeba34d4b77b6de9ea4bc/docs/player-trade-lifecycle.md#gil-editor-and-offer-lookup)
and [Layout0 bindings](../script/main-menu-command-route.md#key-bindings).

### NumberLabel pointer entry and anchor visibility

STATIC. Let D be a current NumberLabel and L its generated ContentLabel stored at
D+`0x340`. The NumberLabel input interface is D+`0xB4` and its table
is `0x00FCB44C`.

| Input event | Input slot and table cell | Method |
| --- | --- | --- |
| MouseEnter | `+0xF4`, `0x00FCB540` | `0x0069C140` |
| MouseLeave | `+0xFC`, `0x00FCB548` | `0x0069C170` |
| GotAnchor | `+0xDC`, `0x00FCB528` | `0x0069C830` |
| LostAnchor | `+0xE0`, `0x00FCB52C` | `0x0069C420` |

The [enter and leave producer](../input/sqwt-pointer-route.md#enter-and-leave)
sends locally hit-test-visible entered ancestors their own source events.
The source stores at `0x0091E3AE` and `0x0091E3B6` precede the route call
at `0x0091E3B9`. Entering a retained digit subtree from outside that
NumberLabel can therefore supply an own-D MouseEnter, in addition to
bubbled events from its descendants. This requires the producer's
nonnull prior target, entered-chain, local hit, enabled, handled and
stop conditions. A null prior target does not produce this enter list.

`0x0069C140` calls the inherited MouseEnter handler at `0x0069C149`.
It then requires event `+0x10` to point to a clear handled byte
(`0x0069C14E..0x0069C154`) and event source `+0x08` to equal complete D
(`0x0069C156..0x0069C15F`). Only then does it request focus through D's
input virtual `+0x38` (`0x0069C161..0x0069C168`). A merely bubbled
ContentLabel source does not pass this equality. The previously traced
[requested-digit focus path](#a-requested-digit-gives-focus-to-its-contentlabel)
can resolve this request to the eligible L beneath the digit template.
Actual focus acceptance remains subject to its modal, preview,
redirection, visibility, enabled and tab-stop conditions. This MouseEnter
body does not issue a value command or a Click. MouseLeave's cell enters
`0x0069C170`, an unconditional jump to ordinary `0x0092A810`. That
NumberLabel override adds no selected-digit or Value write on leave.

The UIElement constructor sets local IsHitTestVisible bit 5 at complete
`+0x15A` (`0x0093C8B3..0x0093C8BF`). Getter `0x00939E80` reads that bit
through the input interface. The observed NumberLabel constructor inherits
the Label path. Its explicit `0x0093C300` call at `0x0069E1A5` requests true on L. The NumberLabel's current effective
eligibility still depends on its retained property and input state.

`0x0069C830` calls the inherited anchor handler at `0x0069C85D`.
Its arrow writes require an unhandled event and source equal to L
(`0x0069C862..0x0069C873`). It requests raw Visibility 2 on D's Up and
Down arrows through `0x0093C2A0` at `0x0069C88C` and `0x0069C8A8`.
The receivers are input-relative `+0x9EC` and `+0xDA0`, or complete
D+`0xAA0` and D+`0xE54`. These arrow writes do not directly assign the
box's selected digit at C+`0x3B84`.

`0x0069C420` calls the inherited anchor handler at `0x0069C429`.
Its hide arm requires an unhandled event, source equal to L, and D
unequal to C's current selected digit
(`0x0069C42E..0x0069C455`). It requests raw Visibility 1 on both arrows
at `0x0069C467` and `0x0069C47C`. The selected digit is excluded from
that hide arm. The separate GotKeyboardFocus and arrow MouseDown paths
own selected-digit writes.

INFERRED bounded pointer case. With a retained eligible digit subtree,
non-null prior pointer target outside D, admitted own-D MouseEnter,
and a successful D-to-L focus request, GotKeyboardFocus can select D
and show its arrows without changing Value. A later admitted arrow
MouseDown and Click can use that digit's already configured decimal
place. Pointer coordinates, current clipping and occlusion, retained source
identity and focus-preview acceptance remain conditions. Live delivery,
middle-digit selection Click and Left or Right navigation remain open.

Reproduce with Ghidra function and table inspection, and LLVM disassembly
of the verified image at `0x0069C140..0x0069C175`,
`0x0069C420..0x0069C484`, `0x0069C830..0x0069C8AE`,
`0x0091E39B..0x0091E3BF` and `0x0093C8B3..0x0093C8C5`.
Check the table values from section-mapped PE bytes independently of the
Ghidra import. These observations used LLVM objdump 21.0.0 on the pinned
executable above and are static.

### Directional candidate gates

STATIC. The NumberLabel table's candidate cell `0x00FCB4B4` enters
`0x0092E650`. For all four directions, the first four bytes at
`0x0092E838` select the anchor gate `0x0092E672` and the first four
bytes at `0x0092E86C` select the directional search `0x0092E808`.
A null AnchorElement or raw Visibility other than 2 fails the
predicate `0x0091B7B0`. The failure path requests cursor hide
(`0x0092E67D`) and anchor Visibility 2 (`0x0092E684`), then returns
null without a search (`0x0092E68C`). The NumberLabel's separate
Up and Down handlers still follow their base call (above).

On the open-anchor path, `0x0092E815` calls `0x0092C920` with the
complete source element. NumberLabel primary slot `+0xB4`
(`0x00FCB628 -> 0x0092A0F0`) returns zero, so this source takes the
parent read at `0x0092C96D`. The search starts from the current
logical parent's collection at `+0x260` through `0x0092C99E`.
On a miss it reads `KeyboardNavigation.DirectionalNavigation`
(`0x0135FFC8`) at `0x0092C9AB..0x0092CA10`. Raw 1 is
[Cycle](sqwt-listbox-constructed-parts.md#vertical-scan-endpoints).
That branch either stops or walks the opposite direction depending
on the incoming option at `0x0092CA15`. The Executed adapter's
option is true when event `+0x98` is zero
(`0x0092D304..0x0092D326 -> 0x0091CD60..0x0091CD72`). The opposite-direction slots
(`0x0092CB18..0x0092CB24`) map 1 to 3, 2 to 4, 3 to 1 and 4 to 2.
On the other branch the root and parent tests at
`0x0092CA90..0x0092CAED` govern continuation above this parent.

The collection scan `0x0092C540` visits its pointer vector in order.
It checks input slot `+0x5C` at `0x0092C675..0x0092C68A`. With
complete candidate `+0x204` bit 5 set, the next branch supplies
score zero and goes directly to the eligibility tests
(`0x0092C690..0x0092C69B`). With that bit clear it intersects
the candidate rectangle and rejects zero width or height
(`0x0092C6F7..0x0092C75A`), then calls `0x00929E00`;
that scorer returns zero for matching reference coordinates and
rejects a nonpositive direction result (`0x00929E00..0x00929E54`).
The scan checks a nonnegative score against the best retained one
(`0x0092C7DD..0x0092C805`). Passing the score test still requires
effective enabled, Focusable and IsTabStop for direct selection
(`0x0092C80B..0x0092C835`). An ineligible element can contribute
an eligible descendant through the recursive scan at `0x0092C852`.
The descendant branch excludes the interface held in `0x01356FCC`.
The NumberLabel table selects the ordinary visibility, enabled
and Focusable cells `0x00FCB4A8`, `0x00FCB458` and `0x00FCB450`.
Its primary IsTabStop cell `0x00FCB658 -> 0x00936F50` reads the
ordinary flag. The Label base constructor requests IsTabStop false
(`0x0097436F -> 0x00937FC0`). This initial flag and the general
scan make the current candidate state material to a horizontal key.

The [constructed NumberInputBox grid](sqwt-number-input-digit-grid.md#control-and-template-grid)
gives each digit a column. Which control the full scan returns for
each direction still requires the effective IsTabStop, layout and
focus state. Physical ingress to the digit,
repeat cadence and live delivery remain open.

### A sufficient vertical stop inside standard ShopEdit

STATIC. A failed search does not always ascend to the Window. In
`0x0092C920`, the exact current logical parent supplies the
DirectionalNavigation read at `0x0092C9AB..0x0092CA10`. After a non-Cycle
result, `0x0092CAA9` tests that parent's membership in `0x013615B0`.
With no membership, true Focusable at input `+4` and true IsTabStop at
primary `+0xE4`, `0x0092CAB5..0x0092CAD8` returns null through
`0x0092CAF4`. The ascent call at `0x0092CAED` is bypassed. The
[scope registry](sqwt-qualified-property-lookup.md#actionmenu-stackpanel-focus-declarations)
uses the exact owner. A Window scope alone does not give its numeric
child membership. The scope-test option at `0x0092D304..0x0092D326` requires zero in
event integer 7. The one-integer binding record retains that zero under
the [ordinary record initialization](sqwt-command-parameter-grammar.md#parser-entry-and-record-layout).

STATIC. Retain the [constructed numeric graph](sqwt-number-input-digit-grid.md#control-and-template-grid):
NumberLabel D is a child of embedded Grid G, and G is the current template
root attached beneath box C. The Control defaults on C are Focusable
and IsTabStop true, as recorded under [focus before the quantity step](#focus-before-the-quantity-step).
The separate attached FocusScope default is false. The digit arrows
request Focusable false. C also requests false for its maximize and
minimize Buttons at `0x0069D7D7` and `0x0069D7E8`, through
`0x0093C3C0` and descriptor `0x0135975C`. These constructor and handler
facts do not establish the current bounds, clipping, editor state,
changed properties or child attachments.

STATIC. On the ordinary rectangle path, `0x0092B030` takes rectangle
left X at `0x0092B047..0x0092B04F` and height times 0.5 at
`0x0092B051..0x0092B05B`. It does not take half the width. The search
adds Visual offsets through the current `+0xA4` chain, storing each sum
as binary32 before conversion (`0x0092C5E1..0x0092C612`). Keep that
order when deriving references. A final rectangle plus half its height
is not an independent proof of the same stored reference.

STATIC. `0x009D6600` supplies a signed 32-bit result in EAX.
With `0x0137B8E8` nonzero, `0x009D6612..0x009D661B` stores the input
as double and uses CVTTSD2SI. The zero branch at
`0x009D6636..0x009D66AA` obtains an x87 rounded integer, subtracts it
from the original input and corrects by the residual sign and carry.
For binary32 inputs of magnitude below 2^24 and normal return, both
branches give the same truncation toward zero in EAX. The direct flag
writer at `0x009F6600` takes the CPU/guarded-instruction probe result
from `0x009F659B`. Static initialization does not establish the running
flag or floating-point exception state.

INFERRED sufficient geometry. Require the retained graph, a nonscope C
with the two true eligibility flags and no Cycle value on G or C, the
constructed child vectors with no foreign child, and no eligible
focusable tab-stop descendant outside the generated digits. This
includes inactive editor and ineligible arrow and limit subtrees.
Require the ordinary clear-`+0x204`-mask-`0x20` rectangle path for G and
the digits, fully visible unclipped rectangles with positive extents,
and finite in-range inputs to the conversions above. Let (Xs,Rs) be D's
converted left and vertical reference after the stored offset sums, and (Xj,Rj) those of
G or another digit. Require each pair to differ from (Xs,Rs), excluding
the immediate reference-equality arm at `0x00929E00`. Each nonnegative
q is the truncated height from primary `+0xA8` with argument 1, shifted
right by 2. That getter's clip intersection must preserve the supplied
height. For Up require Rs-qs <= Rj+qj. For Down require Rj-qj <= Rs+qs.
Require the signed additions and differences in range. The strict
vertical-side test at `0x00929E36..0x00929E54` then rejects that
candidate before descendant search. Both inequalities can hold with
different heights and fractional positions or widths. Even widths are
not required. The current D is skipped by identity. With all G and
peer-digit candidates rejected, both searches are empty and C stops
ascent. Done and Back, outside C, are not visited on this qualified path.

STATIC. A false movement result makes FrameworkElement issue
`ApplicationCommands.NotMovedFocus` (`0x01357DC8`) with the direction
at `0x0092D330..0x0092D35C`. This nested command precedes return to
NumberLabel and its separate configured value step. The ordinary
NumberLabel, integer Slider, NumberInputBox, Window and Desktop arms
do not assign a new focus for that command. The checked ShopEdit,
common and Desktop connector chunks contain no NotMovedFocus name
constant. The selected numeric and Window dictionaries and default
style also contain no NotMovedFocus action, and the shipped consumed
lists above omit it. Preservation on this path also requires the
absence of a current additional handler, subscription, registry
replacement or nested-command interceptor.

The geometry conditions are current inputs. Verify them from the same
credited layout and retained digit identities before admitting a key,
and recheck the input owner before the value write and callback.
The named callback still tests focus-within at delivery. Constructor
facts alone do not establish this geometry, successful focus admission
or a live ShopEdit key result. Reproduce the stop and ordering checks
with Ghidra and section-mapped original instructions at
`0x0092CA89..0x0092CAF6`, `0x0069D6E1..0x0069D7E8`,
`0x0092AF70..0x0092B07F`, `0x00929E00..0x00929E54` and
`0x0092D304..0x0092D378` and `0x009D6600..0x009D66AA`. The supplied
finite geometry is a sufficient case. The native rectangle and focus
target remain current inputs to verify.

## ShopEditWidget mode 12

The [ShopBuy selection contract](https://github.com/XIVLegacy/xivl-client-scripts/blob/c3340f42170201f3aedcdbb89ed04012cff22c5f/docs/shop-buy-selection-contract.md#row-and-quantity-selection)
owns the row, count and confirmation result. Here the quantity control is
the standard `widget/ShopEditWidget.form` carrier (9177 bytes, SHA-256
`23fb6f4c044126501e718779db8f2fe8512f5a3acdfc5c13cc70c2fc00c75fc5`,
decoded SHA-256
`1009c0fdfc908746c26f1c1b5e854c8f8bc07fbc67a0cdfb32f4f32168370c13`).
Line 5 merges the same numeric dictionary described above. At lines
76 and 77, `Label_NumberInput_1` selects
`ControlTemplate_Label_NumberInputBox` and contains
`CustomControl_NumberInput` of type `NumberInputBox`. The child
declares no range or focus overrides and does not request the separate
Slider style. `Button_Done` and `Button_Back` at lines 122 and 123
declare `UILuaCommands.Operate`. These identities were checked by SQWT
roundtrip and XML start-element line numbers (MEASURED).

The ShopEdit LPB `n1635q/r2vu561qn1635q.le.lpb` and the shared widget
LPBs matched the encoded and decoded pins in
[xivl-client-scripts](https://github.com/XIVLegacy/xivl-client-scripts/blob/c3340f42170201f3aedcdbb89ed04012cff22c5f/manifests/retail_lua_coverage.json).
Read the zero-based prototype PCs with the same Lua 5.1 replay as above.

- ShopEdit `main/f0` PCs 68-71 register `NumberInputBox.ValueChanged`
  on the named numeric control before initial setup. The shared
  `widgetbaseclass_common` helper `main/f55` PCs 0-4 calls
  `_setUICommandCondition` with priority 5. The selected template
  action uses the effective Value and record kind 1. The
  [native subscription](sqwt-command-parameter-consumer.md#subscription-gate)
  stores numeric condition kind 0. These kinds are separate.
- `main/f1` PC 360 selects mode 12, PC 371 sets count 1, and PCs
  373-420 derive the maximum. It starts at the current item's
  `stackMax`. When supplied money is below `pricedata * stackMax`,
  it substitutes floor of money divided by `pricedata`. For item
  IDs strictly between 1000002 and 1000101 it caps that maximum at
  999. PC 429 supplies value 1, minimum 1 and that maximum.
  `main/f4` writes Minimum, Maximum and Value in that order at
  PCs 6, 12 and 16. `main/f1` PCs 454-495 request quantity
  control visibility according to the `stackable == 1` branch.
- `processAfterShow` (`main/f3`, PCs 0-4) requests `Button_Back`
  when its explicit argument is Boolean true. `main/f5` first
  sets logical focus to that control, and requests keyboard focus
  only when the desktop's focused widget already equals self
  (PCs 4-14). This gives a conditional initial request rather
  than a measured live recipient.

### Focus before the quantity step

STATIC. The RepeatButton preview-down base call at `0x0097EFFE`
reaches `0x0092EB90`. After the base returns, a clear handled byte
and original source equal to the arrow admit its call to
`0x0092EA10` at `0x0092EBB7`. With the constructor's Focusable
false retained on the arrow, the ordinary non-Window path reaches
`0x0092B150` at `0x0092EB0F`. This searches complete logical parents
through `+0x240`, checking registry exclusion, enabled/input
admission, Focusable, visibility and tab admission, and requests the
first eligible ancestor's input `+0x38` at `0x0092EB25`. This occurs
before the MouseDown digit-selection handler and release Click.

The NumberLabel constructor's arrow-child insertion callback
(`0x0069DE97..0x0069DECC`) and NumberInputBox's digit insertion
callback (`0x0069E5BF..0x0069E5DC`) reach `0x009955D0` for the
embedded Grids. Both controls install their Grid templates through
`0x00938170`. On the admitted current-template branch
`0x00936EB9..0x00936ED7`, the owner attaches its Grid. These insertion
paths use `0x009313C0`, which can store the complete parent at
`0x0093145B` and the input parent through `0x00931405 -> 0x0091E180`
at input `+0x60`. The resulting path is arrow, digit Grid, NumberLabel,
box Grid, NumberInputBox. It assumes the selected roots and attachment
stores are retained.

Grid construction requests Focusable false (`0x00995CE4..0x00995CEA`).
Label construction requests IsTabStop false through `0x0097436F`
and `0x00937FC0`. NumberInputBox inherits the Control constructor's
Focusable true request at `0x00939063` and initial IsTabStop true
at `0x00938F49..0x00938F53`. On that retained, admitted path
the ancestor candidate is the NumberInputBox. Its input table
`0x00FCB184` selects `0x0091E3E0` at `+0x38` and
`0x0069C2B0` at `+0x68`. Selection mode `0x0F` delegates to
`0x0092E650 -> 0x0092E5F0`, which can retain the box interface.
The separate mode 9 arm can choose a retained digit or the first
vector digit. Preview cancellation, candidate redirection, actual
pointer containment and current widget/input guards remain conditions.

The admitted focus store at `0x0091E75C` precedes the
GotKeyboardFocus delivery at `0x0091E880`. When the box receives it,
its `+0xE8` entry `0x00930D20` calls `0x0093D370` at
`0x00930DED`. Input `+0x14` selects `0x0091C4B0`, which returns
true for the current focus interface itself or any of its input
parents. The guarded refresh stores the sample at box `+0x15D` bit 5.
The LostKeyboardFocus entry `0x009299D0` similarly resamples the
current interface chain. The registered getter ordinal 5 selects
`0x0093A2F6 -> 0x0093E220` and reads that stored bit.
The ordinary property read formats True or False and the
[WidgetBase Lua getter](https://github.com/XIVLegacy/xivl-client-structs/blob/8a8930c6da61d1ff8b3d442fe169396805394d23/docs/chocobo-naming-native-contract.md)
converts the result to Boolean through case 6 at `0x005382A6`.

The short release step and current ValueChanged template action
follow the paths above. ShopEdit `main/f8` PCs 0-14 checks wait status
and the zero operation, then forwards integer argument 1 to
`updateNumber`. `main/f9` PCs 0-8 stores the integer only if
the current named control's IsKeyboardFocusWithin read is Boolean true.
Done consumes that stored count through the linked ShopBuy selection
contract. A clamped no-change step produces no new ValueChanged.
The LPB can reject the callback even after a changed range value if
focus has moved before delivery. This trace establishes the
conditional short-press route and leaves live focus acceptance,
scheduler timing, other modes and repeated presses open.
