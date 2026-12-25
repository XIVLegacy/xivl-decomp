# Sqwt input binding markup and gesture matching

`KeyBinding`, `CharBinding`, `MouseBinding` and `PadBinding` elements inside an
`InputBindings` collection become a gesture, a command, a parameter and an
optional target. This page gives the attribute grammar, the complete name to
code tables, the match rule of each gesture class, the order in which one
element tries its bindings, and what marks an event handled.

Every matching binding is tried in declared order. The walk does not stop at the
first match. A successful command normally marks the event handled, and that
is what keeps later bindings from running. Pad bindings consume only their own
button bits, so one pad event can run several bindings.

The focus chain and routes are on other pages:

- [Keyboard and pad route][kbd-route]
- [Pad route entries][pad-route]
- [Pointer route](../input/sqwt-pointer-route.md)

Keyboard, pad and text events visit the focused element first, then its
collected ancestors. This page covers what happens at each visited element.
The axis bindings of the key configuration document are on
[movement command origin](../input/player-movement-command-origin.md) and
[keyboard movement bindings](../input/keyboard-movement-bindings.md).

## Input and method

Retail `ffxivgame.exe` 1.23b (`2012.09.19.0001`), `15996808` bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs. Instructions were read with Capstone, and the
tables, strings and vtable cells were read from the PE file bytes. Class names
come from the [RTTI catalog](../../config/ffxivgame.rtti.json). Markup counts
come from decoding every `.form`, `.tpl`, `.style` and `.xml` file under
`client/sqwt` with the `extract-resource` command of `xivl-tools`.

This is static work. Nothing was observed in a running client. STATIC marks
instructions or data, MEASURED marks the installed markup, and INFERRED marks a
conclusion drawn from them.

## Two readers

STATIC. The load worker takes a binary arm when the first word of the decrypted
file is `0x70DD` (`0x00981050`), and an XML arm otherwise
([loader](../input/sqwt-press-focus-script-query.md#loader-and-dispatch)). The
`Xaml*Binding` classes belong to the XML arm and the `*BindingFactor` classes to
the binary arm.

MEASURED. None of the 1123 decoded files starts with `0x70DD`. That markup
therefore reaches the `Xaml*Binding` classes, not the factor classes. The
installed `.skin`, `.sml` and `.css` files were not decoded.

STATIC. The client also writes binding markup itself. The key configuration
writer has literals for `KeyBinding`, `MouseBinding`, `PadBinding` and
`CharBinding`, and for the attributes `Key`, `KeyTo`, `Char`, `Modifiers`,
`MouseAction` and `PadAction` (`0x00FA1A40..0x00FA1EA0`, `CharBinding` used at
`0x0054FADA`). That text is not in the installed counts below. Its content is on
[key configuration substitution](../input/key-config-substitution.md).

| Element | XML reader slot 3 | XML construct slot 8 | XML vtable | Binary attribute slot 6 | Binary construct slot 8 | Factor vtable |
|---|---|---|---|---|---|---|
| `KeyBinding` | `0x00948620` | `0x009474C0` | `0x0106DD40` | `0x009CEEA0` | `0x009CF500` | `0x01083C44` |
| `MouseBinding` | `0x00948720` | `0x009475F0` | `0x0106DD68` | `0x009CEFA0` | `0x009CF5A0` | `0x01083C6C` |
| `PadBinding` | `0x00948890` | `0x00947710` | `0x0106DD90` | `0x009CF1F0` | `0x009CF640` | `0x01083C94` |
| `CharBinding` | `0x00948AB0` | `0x00947830` | `0x0106DDB8` | none | none | none |

The XML child dispatch is `0x0094A750`. It compares the element name without
case in the order `KeyBinding`, `MouseBinding`, `PadBinding`, `CharBinding`. Any
other child name is accepted and ignored. The collection is opened by an element
name that contains `.InputBindings` (`0x0094B995`).

The binary arm numbers its element names. `KeyBinding`, `MouseBinding` and
`PadBinding` are numbers `0x47`, `0x48` and `0x49`, registered at
`0x009C5607..0x009C5698`. The name array in `0x009816F0` has no
`CharBinding`.

## Common attributes

STATIC. `0x00948350` reads these for all four classes in the XML arm. Attribute
names compare without case. Unknown names are ignored. The defaults are written
by `0x00556D20`.

| Attribute | Markup object | Value | Default |
|---|---|---|---|
| `SqwtIsUpdate` | `+0x16C` | Boolean | false |
| `SqwtShowAnchor` | `+0x16B` | Boolean | false |
| `HandledEventsToo` | `+0x16A` | Boolean | false |
| `IsUp` | `+0x168` | Boolean | false |
| `IsRepeat` | `+0x169` | Boolean | false |
| `Modifiers` | `+0x74` | Modifier mask | 0 |
| `Command` | `+0x78` | Command name | empty |
| `CommandParameter` | `+0xCC` | [Parameter text](sqwt-command-parameter-grammar.md) | kind 0 |
| `CommandTarget` | `+0x144` | [Binding expression](../input/player-movement-command-origin.md#parsed-targets-and-installed-groups) | null |

A Boolean is true only when the whole text equals `True` without case
(`0x00988F90`). Every other text is false, including `1` and `True ` with a
space.

The modifier parser `0x00946FD0` starts from 0 and ORs the value of every name
found anywhere in the text, without case. No separator is required.

| Modifier name | Mask |
|---|---|
| `Alt` | 1 |
| `Control` | 2 |
| `Shift` | 4 |

Each class adds its own attributes:

| Class | Attribute | Name compare | Markup object | Default |
|---|---|---|---|---|
| Key | `Key` | exact case | `+0x174` word, and `+0x74` | 0 |
| Key | `KeyTo` | exact case | `+0x176` word | 0 |
| Mouse | `MouseAction` | no case | `+0x174` byte, and `+0x168` | 4 |
| Pad | `PadAction` | no case | `+0x174` dword | 0 |
| Pad | `IsReleased` | no case | `+0x168` | false |
| Char | `Char` | no case | `+0x174` string | empty |

An empty value of `Key`, `KeyTo`, `MouseAction`, `PadAction` or `Char` is
ignored. `IsReleased` and `IsUp` write the same byte, so on a `PadBinding`
either name works.

`Key` writes the whole modifier dword from its own inline modifiers
(`0x0094867D..0x009486A6`), and `Modifiers` writes the same dword. The later
attribute wins. `Key="Tab" Modifiers="Shift"` gives Shift, and
`Modifiers="Shift" Key="Tab"` gives no modifier. `KeyTo` discards its inline
modifiers. MEASURED: all 36 installed `KeyBinding` elements with `Modifiers`
write `Key` first.

## Key names

STATIC. `0x00946CD0` parses `Key`, `KeyTo` and `Char`.

1. The text before the first space is compared without case with the 90 pairs
   at `0x012E2D68`, in order. The first match gives the code.
2. With no match, `0x` is searched anywhere in the whole text without case. The
   text after it is read as a hexadecimal number.
3. With neither, the code is the first UTF-8 code point of the text. No case
   folding is applied.
4. ` Alt`, ` Control` and ` Shift` are then searched in the whole text, each
   with its leading space and with exact case. Each hit sets one flag.

`Key` and `KeyTo` keep the low 16 bits.

| Code | Names |
|---|---|
| `0x08`, `0x09` | `Back`, `Tab` |
| `0x0C` | `Clear`, `CrSel` |
| `0x0D` | `Return`, `Enter` |
| `0x13`, `0x14` | `Pause`, then `Capital` and `CapsLock` |
| `0x15` | `KanaMode`, `HangulMode` |
| `0x17`, `0x18` | `JunjaMode`, `FinalMode` |
| `0x19` | `HanjaMode`, `KanjiMode` |
| `0x1B` | `Escape` |
| `0x1C` to `0x1F` | `ImeConvert`, `ImeNonConvert`, `ImeAccept`, `ImeModeChange` |
| `0x20` to `0x24` | `Space`, `PageUp`, `PageDown`, `End`, `Home` |
| `0x25` to `0x28` | `Left`, `Up`, `Right`, `Down` |
| `0x29` to `0x2B` | `Select`, `Print`, `Execute` |
| `0x2C` | `Snapshot`, `PrintScreen` |
| `0x2D` to `0x2F` | `Insert`, `Delete`, `Help` |
| `0x5B` to `0x5D` | `LWin`, `RWin`, `Apps` |
| `0x60` to `0x69` | `NumPad0` to `NumPad9` |
| `0x6A` to `0x6F` | `Multiply`, `Add`, `Separator`, `Subtract`, `Decimal`, `Divide` |
| `0x70` to `0x87` | `F1` to `F24` |
| `0x90`, `0x91` | `NumLock`, `Scroll` |
| `0xF6` to `0xF8` | `Attn`, `CrSel`, `ExSel` |
| `0xFA` to `0xFE` | `Play`, `Zoom`, `NoName`, `PA1`, `OemClear` |

`CrSel` occurs twice. The first entry wins, so the name gives `0x0C` and the
`0xF7` entry is unreachable by name.

The table has no letters, digits, punctuation names or Shift, Control and Alt
keys. INFERRED from step 3: an unknown word becomes its first character, so
`Shift` as a key gives `0x53`, the code of `S`. An uppercase letter gives its
virtual key. A lowercase letter does not: `a` gives `0x61`, which is `NumPad1`.

`Char` keeps only the low byte of the code as a one byte string
(`0x00948AF7..0x00948B0E`) and discards the modifiers. A key name also works
there. A code whose low byte is 0 leaves the string empty.

## Mouse action names

STATIC. `0x00948720` compares the whole value without case with the first
table, then the second. A hit in the second table also sets the `IsUp` byte. A
hit in the first table does not clear it.

| First table | Action | Second table | Action |
|---|---|---|---|
| `LeftClick` | 0 | `LeftUp` | 0 |
| `LeftDoubleClick` | 1 | `MiddleUp` | 2 |
| `MiddleClick` | 2 | `RightUp` | 5 |
| `MiddleDoubleClick` | 3 | `WheelUp` | 7 |
| `RightClick` | 5 | | |
| `RightDoubleClick` | 6 | | |
| `WheelClick` | 7 | | |

Action 4 is the unset value and builds no binding. MEASURED: installed files use
only `LeftClick` and `LeftUp`.

## Pad action names

STATIC. `0x005557A0` clears the mask and ORs the bit of every name found
anywhere in the value, without case. `+` has no meaning of its own, and trailing
spaces do no harm.

| Name | Bit | Name | Bit | Name | Bit |
|---|---|---|---|---|---|
| `LUp` | `0x1` | `RLeft` | `0x40` | `R2` | `0x1000` |
| `LDown` | `0x2` | `RRight` | `0x80` | `R3` | `0x2000` |
| `LLeft` | `0x4` | `L1` | `0x100` | `Select` | `0x4000` |
| `LRight` | `0x8` | `L2` | `0x200` | `Start` | `0x8000` |
| `RUp` | `0x10` | `L3` | `0x400` | `AxisL` | `0x10000` |
| `RDown` | `0x20` | `R1` | `0x800` | `AxisR` | `0x20000` |

MEASURED. Installed combinations are `L1` with `RUp`, `RDown`, `RLeft` and
`RRight`, and `RLeft` with `LUp` and `LDown`. No installed `PadBinding` uses
an axis, `Select`, `Start`, `L3` or `R3`. None of the 1123 files contains
`CharBinding`, `KeyTo` or `SqwtIsUpdate`.

## Construction

STATIC. Construct slot 8 resolves the command name through `0x0096E850`. An
unknown name does not stop the binding. The registry lookup `0x00928280` fails,
and `0x00928F90` then creates and registers a command with that name
(`0x00929076..0x00929096`, `0x00928C90`). An empty or missing `Command` takes
the same path with an empty name.

The function returns null when the class value is unset: key 0, action 4, pad
mask 0 or an empty character string. The other null arms are a null command
pointer and a failed allocation of the binding. The collection consumer
`0x0094AC10` then adds nothing. No error is reported on these arms.

| Gesture | Constructor | Fields |
|---|---|---|
| `KeyGesture` `0x00FC5AA4` | `0x0068C550` | Key `+0x18`, KeyTo `+0x1A`, modifiers `+0x1C`, IsUp `+0x20`, IsRepeat `+0x21` |
| `MouseGesture` `0x0106D7F0` | `0x0094D870` | Action `+0x18`, modifiers `+0x1C`, IsRepeat `+0x20`, IsUp `+0x21` |
| `PadGesture` `0x00FC5AD4` | `0x0068C730` | Mask `+0x18`, modifiers `+0x1C`, axis index `+0x20`, IsReleased `+0x24`, IsRepeat `+0x25`, retained press bits `+0x28` |
| `CharGesture` `0x0106D820` | `0x0094DC50` | String `+0x18` |

Markup always passes axis index 0 (`0x0094779F`). A `CharGesture` receives no
modifiers, `IsUp` or `IsRepeat`, so those attributes have no effect on it.

The base constructor `0x00982300` stores the command at binding `+0x18`, a copy
of the parameter at `+0x1C`, the target at `+0x94`, the gesture at `+0x98` and
flags at `+0x9C`.

| Flag | Attribute | Effect |
|---|---|---|
| 1 | `HandledEventsToo` | Admits an event that is already handled. For a pad it also selects other state fields |
| 2 | `SqwtShowAnchor` | After a successful command, calls `0x0090EBC0(0)` and `0x0091B530(1)` |
| 4 | `SqwtIsUpdate` | Adds the binding to the per update list at thread context `+0x2170` |

The per update list calls binding slot 2. All four classes on this page have
the constant false body `0x00981F40` there, so `SqwtIsUpdate` gives them no
polling behavior.

## Gesture classes

STATIC. `Sqwt::Input::InputGesture` (`0x00FA2E9C`) has 11 slots. Each event
family has a match slot and a consume slot. A class overrides the match slot of
its own family, and every other match slot returns false (`0x00846210`).

| Event family | Match slot | Overridden by | Consume slot |
|---|---|---|---|
| Text | 2 | `CharGesture` `0x0094DCC0` | 6 |
| Pad | 3 | `PadGesture` `0x0099A340` | 7, `PadGesture` `0x0099A440` |
| Mouse | 4 | `MouseGesture` `0x0094DB20`, `RaptureMouseAxisGesture` `0x00547C10` | 8 |
| Key | 5 | `KeyGesture` `0x0068C5D0`, `RaptureKeyAxisGesture` `0x0054A5C0` | 9 |

Every consume slot except the pad override is `0x005584F0`, which sets event
byte `+0x19`. The event constructors point event `+0x10` at that same byte
(`0x005457F9`, `0x009824DF`), so it is the handled byte the walkers test.
`RaptureAxisGesture` (`0x00FA2EEC`) overrides no match slot.

A match slot takes the target, the binding's own parameter, the event and the
`HandledEventsToo` bit.

### Modifiers

The key and mouse rules compare the gesture mask for equality with the global
`0x01356FC8`. An unmodified gesture therefore fails while any of the three
modifiers is held. The only direct write to that global is at `0x0091AD3D`, on
the key event arm of the root dispatcher. It copies the state that the keyboard
device built from the Shift, Control and Menu key cells
(`0x0055300A..0x00553024`, cell array `0x01378144` indexed by virtual key).
INFERRED: a mouse gesture sees the modifiers of the latest dispatched key
event.

Pad and character gestures test no modifiers. The pad gesture stores its mask
and `0x0099A340` never reads it.

### Key rule

STATIC, `0x0068C5D0`, in order:

1. Event up byte `+0x2B` must equal the gesture IsUp byte.
2. When IsRepeat is clear, an event with repeat byte `+0x29` equal to 1 fails.
3. With KeyTo 0, the event key `+0x2C` must equal Key. With KeyTo set, the event
   key must be in the closed range Key to KeyTo. The parameter is then replaced
   by an integer parameter (kind 1) that holds the event key.
4. The modifier mask must be equal.
5. Parameter `+0x74` receives 1 for a repeat event and 0 otherwise.

IsRepeat admits repeats in addition to the first press. It does not require
them. Step 3 replaces the parameter before step 4 can still refuse the match.

### Character rule

STATIC, `0x0094DCC0`. The gesture string must equal the event text at `+0x20`.
Case matters. The parameter is unchanged. The text handler runs the bindings
only for text of at least one character (`0x0091F377..0x0091F382`). The root
dispatcher drops the texts LF and CR before routing (`0x0091ACBD..0x0091ACDD`),
so a `Char` of `Return` cannot match on that path. INFERRED: a one byte string
cannot match a multibyte character.

### Mouse rule

STATIC, `0x0094D8E0`. The modifier mask must be equal first. Event descriptor
ids are `0x08` MouseDown, `0x18` MouseUp and `0x1E` MouseWheel.

With IsUp clear:

- For id `0x1E`, only action 7 matches, when device slot `+0x08` (wheel value)
  is not 0. IsRepeat is not tested.
- For id `0x08` with IsRepeat clear, a nonzero device slot `+0x1C` (repeat
  mask) for the action's button fails. The button masks are 1 for actions 0 and
  1, 2 for 2 and 3, 4 for 5 and 6, and 0 for 7.
- For id `0x08`, the action is then tested as below.
- Any other id fails.

| Action | MouseDown test | MouseUp test, IsUp set |
|---|---|---|
| 0 Left | event `+0x24` is 1 | event `+0x24` is 0 |
| 2 Middle | event `+0x25` is 1 | event `+0x25` is 0 |
| 5 Right | event `+0x26` is 1 | event `+0x26` is 0 |
| 1, 3, 6 double | device slot `+0x10` for the mask is 2, and the button byte is 1 | fails |
| 7 Wheel | wheel value is not 0 | wheel value is 0 |

With IsUp set, only id `0x18` can match, and IsRepeat is not tested.

These tests read the button state and not the button that caused the event.
INFERRED: `LeftUp` also matches a right button release while the left button
is not held, and `LeftClick` also matches a middle press while the left button
is held. `LeftClick` has no double click test, so it does not exclude the second
press.

On a match, `0x0094DB85..0x0094DBE2` replaces the binding's parameter with a
kind 3 record: integer X at `+0x58`, integer Y at `+0x5C`, wheel value at
`+0x60` and 0 at `+0x74`. A declared `CommandParameter` on a `MouseBinding` is
therefore never delivered by an event match.

### Pad rule

STATIC, `0x0099A340`. The event keeps raw fields and a consumable copy of each
(`0x009824B0`). The state names follow the [pad record producer][pad-record] and
the [routed match][pad-route].

| State | Raw | Consumable |
|---|---|---|
| Held | `+0x34` | `+0x4C` |
| Newly pressed | `+0x38` | `+0x48` |
| Repeat | `+0x3C` | `+0x50` |
| Released | `+0x40` | `+0x54` |

An axis index outside -1 to 5 matches at once. Markup cannot produce one.

With IsReleased set:

1. The raw released mask must be nonzero.
2. The consumable released mask must share a bit with the action. With
   `HandledEventsToo`, the raw mask is used instead.
3. All action bits must be in the raw released mask. A combination must be
   released within one event.

IsRepeat is not read on this arm and the parameter is not written.

With IsReleased clear:

1. All action bits must be held, in the consumable mask, or in the raw mask with
   `HandledEventsToo`.
2. Without IsRepeat, at least one action bit must be newly pressed in the
   consumable mask. The other bits may have been held before, so the buttons of
   a combination can go down in any order.
3. With IsRepeat, a newly pressed action bit matches and is retained at gesture
   `+0x28`. Without one, a retained bit must be in the consumable repeat mask.
   If that fails, the gesture calls its own consume slot and refuses.

`HandledEventsToo` replaces only the held mask on this arm. The newly pressed
and repeat tests still use the consumable masks.

On a match, bit `0x10000` writes the left axis pair (event `+0x24`, `+0x28`) and
bit `0x20000` writes the right pair (`+0x2C`, `+0x30`) to parameter
`+0x58 + 4 * index` and the next dword. With both bits the right pair wins.
Parameter `+0x74` receives event `+0x58` masked by the action. The parameter
kind is unchanged.

## Order on one element

STATIC. Eight input handlers run bindings, all in the same stages.

| Event | Id | Handler | Command stage | Binding walker |
|---|---|---|---|---|
| KeyDown | `0x02` | `0x0091F440` | `0x00920D80` | `0x00921110` |
| KeyUp | `0x04` | `0x0091F3D0` | `0x00920D80` | `0x00921110` |
| MouseDown | `0x08` | `0x0091F4B0` | `0x009204D0` | `0x009212A0` |
| MouseMove | `0x12` | `0x0091F2E0` | `0x009204D0` | `0x009212A0` |
| MouseUp | `0x18` | `0x0091F520` | `0x009204D0` | `0x009212A0` |
| MouseWheel | `0x1E` | `0x0091F270` | `0x009204D0` | `0x009212A0` |
| TextInput | `0x24` | `0x0091F350` | `0x00920860` | `0x00920BF0` |
| PadChange | `0x26` | `0x0091F200` | `0x0091FFB0` | `0x00920340` |

The preview events have no binding stage. An element class can override a
handler slot and run its own code before this one.

1. Subscribed handlers at interface `+0x4C` run when the stop byte event `+0x17`
   is 0.
2. The command stage walks the element's `CommandBinding` list at interface
   `+0x10`. For each one it tries the gestures in the command's own collection,
   at command `+0x7C`. It passes the current focus interface as the match target
   and 0 for `HandledEventsToo`. The command receives an empty parameter and a
   null target. The stage is skipped for a handled event and ends as soon as the
   event becomes handled.
3. The provider at interface `+0x6C`, when present, returns a collection for
   this element. A nonempty collection is walked. This is how the desktop
   supplies the [key configuration groups][provider].
4. The element's own collection at interface `+0x28` is walked. The markup
   collection is this one, complete element `+0xDC`.

The stop byte is not tested again between the stages.

The command constructors (`0x00928BC6..0x00928C33` without a name and
`0x00928C90` with one) leave the command's gesture collection empty. The five
direct calls of the append helper `0x0068CAA0` (`0x0068CF9A`, `0x0068D03A`,
`0x0094AC5A`, `0x009823FD`, `0x009CF768`) add to binding collections or to a
binding's own gesture list. INFERRED: stage 2 finds no gesture unless another
writer exists.

## Binding walk

STATIC. The four walkers are the same apart from the match and consume slots.
They take the count once and run in append order, which is declared order for
markup. For each binding:

1. If the handled byte is 1 and `HandledEventsToo` is clear, skip it.
2. If the target is not null, its input slot `+0x5C` must return true.
   [That slot][slot-5c] checks visibility along the ancestor chain for the
   checked Grid.
3. The gesture's match slot must return true.
4. Command slot `+0x04` (CanExecute) must accept the parameter and target.
5. Command slot `+0x08` (Execute) runs with the parameter, the target and a null
   source event.
6. If the result is not 1, go to the next binding. The event is not consumed.
7. If the result is 1, `SqwtShowAnchor` is applied first. Then, if the
   collection serial at `+0x20` has changed since the walk began, the walk ends
   at once and the event is not consumed. Otherwise the gesture's consume slot
   runs and the walk goes to the next binding.

For key, mouse and text events the consume slot marks the event handled. Later
bindings on this element and on outer elements then run only with
`HandledEventsToo`. Handled does not end the route. The
[stop byte](../input/sqwt-pointer-route.md#gotkeyboardfocus-route) does.

A refused CanExecute or a failed Execute leaves the event open. A second binding
with the same gesture is then a fallback for the first.

### Pad consumption

STATIC, `0x0099A440` and `0x009825D0`. The consume call removes the action bits
from the event:

- With IsReleased clear, from `+0x48`, `+0x4C`, `+0x50` and `+0x58`.
- With IsReleased set, from `+0x54` only.

The handled byte is set only when `+0x48` and `+0x54` are then both 0. Remaining
held or repeat bits do not keep the event open.

INFERRED consequences for an implementer:

- Two buttons pressed in one update can run two bindings.
- Declared order decides between `L1+RLeft` and `RLeft`. The one that runs first
  removes the `RLeft` bit and the other then fails its held test.
- A held `IsRepeat` binding without a repeat tick consumes its bits without
  running its command. A later binding for the same button then fails. This
  call can also set the handled byte, because it uses the same test.
- `HandledEventsToo` restores the held and released masks but not the newly
  pressed mask. A press that an earlier binding consumed does not match again.

## Binary arm differences

STATIC. The common reader is `0x009CE7E0`, keyed by the attribute numbers of the
name array in `0x009816F0`.

| Number | Attribute | Factor context |
|---|---|---|
| `0x0E` | `SqwtShowAnchor` | `+0x198` |
| `0x0F` | `HandledEventsToo` | `+0x197` |
| `0x10` | `IsUp` | `+0x195` |
| `0x11` | `IsRepeat` | `+0x196` |
| `0x12` | `Modifiers` | `+0xA4` |
| `0x13` | `Command` | `+0xA8` |
| `0x14` | `CommandParameter` | `+0xFC` |
| `0x15` | `CommandTarget` | `+0x174` |
| `0x16` | `Key` | `+0xA0` |
| `0x17` | `MouseAction` | `+0x98` |
| `0x18` | `IsReleased` | `+0x195` |
| `0x19` | `PadAction` | `+0x9C` |

- `Key` uses no name table. It reads the hexadecimal number after `0x`, or else
  the first byte of the text (`0x009CEF1C..0x009CEF63`). Inline modifiers are
  not read.
- `KeyTo` and `SqwtIsUpdate` have no number. The gesture gets KeyTo 0
  (`0x009CFE26`) and flag byte `+0x199` stays at its cleared value.
- A `MouseAction` that is not in the first table sets the IsUp byte even when
  the second table also fails (`0x009CF1B2`). The action then stays 4 and no
  binding is built.
- The Boolean, modifier, mouse and pad values are the same as in the XML arm.

## Open

- Which providers other than the desktop one exist at interface `+0x6C`, and the
  live focus chain for any form.
- Whether a native writer other than `0x0068CAA0` fills a command's gesture
  collection.
- The full rule of `RaptureMouseAxisGesture` (`0x00547C10`). Its helper
  `0x00547BC0` tests equal modifiers and the held button of action 0, 2 or 5.
- Overrides of the eight input handlers in control classes. Only the shared
  bodies were traced here.
- The unit and origin of the X and Y values in the mouse parameter.
- Whether any file uses the binary arm. None of the 1123 decoded files does.

[kbd-route]: ../script/main-menu-command-route.md#decide-and-chat-input
[pad-route]: sqwt-command-parameter-consumer.md#routed-padchange-and-repeat-match
[pad-record]: sqwt-track-rectangle-requests.md#pad-release-into-the-sound-preview-binding
[slot-5c]: sqwt-command-parameter-consumer.md#window-focus-candidate-search
[provider]: ../input/player-movement-command-origin.md#provider-and-configuration-boundary
