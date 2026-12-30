# Text input services and the IME path

The client reads composed text through IMM32 window messages on every path. The
Text Services Framework (TSF, the "Cicero" classes) is only an alternative
source for the candidate list. Composition text is written into the TextBox
document while it is being composed, but it is not copied to the `Text`
property. The result is copied to `Text` when it arrives. The software keyboard
request is reachable and ends in a stub that opens nothing.

This page covers the service object, the choice of path, the window messages,
the TextBox rules, the per-control switch, the candidate window and the software
keyboard. These parts have their own pages:

- Plain characters:
  [ordinary ASCII text route](../resource/sqwt-number-input-pointer-edit.md#ordinary-ascii-text-after-the-first-digit).
- The allowed-character filter:
  [character restriction](address-list-naming-text-entry.md#character-restriction).
- Name box rules: [character and retainer name entry](character-name-entry.md).
- Caret, selection and document edits:
  [tab, scroll and text parts](../resource/sqwt-tab-scroll-text-parts.md).

## Input and method

The input is `ffxivgame.exe` 1.23b `2012.09.19.0001`, `15996808` bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs. Instructions and data were read with capstone
and pefile scripts. Class names come from `config/ffxivgame.rtti.json` and
`config/ffxivgame.vtable_slots.jsonl`. The work is static. Nothing was observed
in a running client.

Statements are read from instructions or data unless marked INFERRED. `UNKNOWN`
marks what the instructions do not settle.

## The service object

`RaptureTextService` is a member of the main application object at `+0x17CE0`.
Its constructor `0x0054E310` has one caller, `0x004DC519`. It runs the base
constructor `0x0044DB70`, sets the vtables, then calls the initializer
`0x0044DFD0` and `SetMode(1)`. `0x0044DBA0` is the base destructor.

The base keeps its state in globals, so there is one service per process.

| Global | Content |
|---|---|
| `0x0132CF40` | service pointer |
| `0x0132CF44` | composing byte |
| `0x0132CF48` | window handle |
| `0x0132CF4C` | input context from `ImmGetContext` |
| `0x0132CF50` | candidate strings |
| `0x0132CF60` | candidate pointers |
| `0x0132CF70` | composition string |
| `0x0132CFC8` | result string |
| `0x0132D01C` | composition attribute bytes |
| `0x01266DFC` | selected candidate index, -1 for none |
| `0x012EA658` | take candidates from IMM32, initially 1 |

### Primary vtable

The base table is `0x00F674C4` and the `RaptureTextService` table is
`0x00FA2E0C`. Both have 20 slots. A slot with one address below is shared.

| Slot | Offset | Address | Behaviour |
|---:|---:|---|---|
| 0 | `+0x00` | `0x0044E240`, Rapture `0x00557C50` | deleting destructor |
| 1 | `+0x04` | `0x0044DFD0` | initialize, see [path choice](#path-choice) |
| 2 | `+0x08` | `0x0044D7C0` | per-frame call, does nothing |
| 3 | `+0x0C` | `0x0044D7D0` | shut down TSF, release the input context |
| 4 | `+0x10` | `0x0044D800` | send the current candidate selection again |
| 5 | `+0x14` | `0x0044D830` | select candidate: `ImmNotifyIME(ctx, 0x12, 0, index)` for index 0 or more |
| 6 | `+0x18` | `0x0044D850` | return the selected candidate index |
| 7 | `+0x1C` | `0x0044D9A0` | nonzero detaches the input context from the window, zero attaches the saved one |
| 8 | `+0x20` | `0x0044D860` | [SetMode](#input-mode) |
| 9 | `+0x24` | `0x0044D9D0` | [GetMode](#input-mode) |
| 10 | `+0x28` | `0x0044DAA0` | return the roman conversion bit `0x10` |
| 11 | `+0x2C` | `0x0044DA40` | 0 sets the roman bit, 1 clears it |
| 12 | `+0x30` | `0x0044DAD0` | end the composition, see below |
| 13 | `+0x34` | `0x00B73290`, Rapture `0x004E5A60` | base returns 1, Rapture returns byte `+0x0C` |
| 14 | `+0x38` | `0x0044DB30` | return the composing byte |
| 15 | `+0x3C` | `0x00A72A30`, Rapture `0x005524B0` | composition changed |
| 16 | `+0x40` | `0x00776340`, Rapture `0x0054B2E0` | result text |
| 17 | `+0x44` | `0x00712B40`, Rapture `0x0054B400` | candidate list opened |
| 18 | `+0x48` | `0x00712B40`, Rapture `0x0054B420` | candidate list changed |
| 19 | `+0x4C` | `0x006CE2E0`, Rapture `0x0054E3B0` | candidate list closed |

The base versions of slots 15 to 19 do nothing.

Slot 12 takes 0 or 1 and ignores other values. Each value makes two
`ImmNotifyIME` calls:

| Argument | First call | Second call |
|---:|---|---|
| 0 | close candidate `0x11`, index 0, value 0 | composition string `0x15`, revert 3 |
| 1 | close candidate `0x11`, index 0, value 0 | composition string `0x15`, cancel 4 |

### Input mode

`SetMode` maps a mode to the IMM32 open status and conversion bits:

| Mode | Open status | Conversion bits |
|---:|---|---|
| 0 | closed, when it was open | unchanged |
| 2 | opened, when it was closed | clear 4, then set `0x0B` (full-width katakana) |
| 3 | opened, when it was closed | clear 7, then set 8 (full-width alphanumeric) |
| any other | opened, when it was closed | clear 6, then set 9 (full-width hiragana) |

`GetMode` returns 0 when the IME is closed. With the full-shape bit 8 set it
returns 2 for katakana (bit 2), else 1 for native (bit 1), else 3. Without the
full-shape bit it is not a pure read: it writes the hiragana bits and returns 1.

## Path choice

The initializer `0x0044DFD0` runs once, in this order:

1. `GetVersionExA`. A platform id other than 2 or a major version of 4 or less
   returns 0 with nothing set up.
2. Install the callbacks at `0x01363C20..0x01363C38`.
3. Store `ImmGetContext(window)` in `0x0132CF4C`.
4. Try TSF through `0x00459510`.
5. Set `0x012EA658` to 0 when TSF succeeded and to 1 when it failed.
6. Return true when the input context is not null.

No configuration value and no language test takes part.

`0x00459510` succeeds only when every step succeeds:

1. `CoInitialize`, then `CoCreateInstance` of the TSF thread manager (CLSID at
   `0x011080D0`) as `ITfThreadMgrEx` (IID at `0x00F67958`).
2. `ActivateEx` with flags 4, `TF_TMAE_UIELEMENTENABLEDONLY`.
3. Allocate a `CUIElementSink` (`0x004591C0`).
4. Advise it as `ITfUIElementSink` through `ITfSource` (`0x00458B30`).

An already advised sink returns true at once. Any failure goes to `0x00458A80`,
which calls `ImmDisableTextFrameService(-1)` and
`AssociateFocus(window, NULL)` on a thread manager, and returns false.

INFERRED: the IMM32 candidate path is therefore the one for systems without
`ITfThreadMgrEx`, and newer systems use TSF.

| Data | TSF succeeded | TSF failed |
|---|---|---|
| composition text, attributes, cursor | IMM32 messages | IMM32 messages |
| result text | IMM32 messages | IMM32 messages |
| candidate list | `CUIElementSink` | `WM_IME_NOTIFY` |

### Cicero classes

`CUIElementSink` (`0x00F678F8`) handles the candidate list only:

| Method | Address | Rule |
|---|---|---|
| BeginUIElement | `0x00459220` | sets the show flag to 0, so the system draws nothing. Count above 0 opens the list, otherwise returns `0x80070057` |
| UpdateUIElement | `0x00459270` | rebuilds the list and reports a change with last index `count - 1`, or returns `0x80070057` for an empty list |
| EndUIElement | `0x00458E80` | closes the list when the element is a candidate list |

The reader `0x00458F30` takes the selection, the count and every string from
`ITfCandidateListUIElement`. It does not read the page index. A string that
fails to load becomes empty. When all fail the count is 0.

`CCiceroEventSink` (`0x00F67938`, second table `0x00F67924`) would read text
through a TSF edit sink. Its constructor `0x00459320` has no call, jump or data
reference in the image, and its vtables are referenced only by its own
constructor and destructor. INFERRED: it is never created.

`CiceroCandidateInterface` (`0x00F67490`) is the secondary base of the service.
The `TextService` table is `0x00F674A8`:

| Offset | Address | Behaviour |
|---:|---|---|
| `+0x00` | `0x0044DDB0` | begin: clear the list, reserve the count |
| `+0x04` | `0x0044DFC0` | add one string |
| `+0x08` | `0x0044D740` | show: store the index, call slot 17 |
| `+0x0C` | `0x0044D770` | update, see below |
| `+0x10` | `0x0044DCE0` | end: call slot 19, clear the list, index -1 |

Update calls slot 18 with the new selection first. When the selection differs
from the stored index it stores the new index and stops. When it is equal and
the last index is above 0, it calls slot 5 instead: with the last index if the
selection is 0, and with 0 for any other selection. The stored index is left
alone. INFERRED: this makes the selection wrap around at either end when the
input method reports the same candidate twice.

## Window messages

The window procedure `0x00401C20` first offers a message to two application
hooks, then calls `0x0044DB40`, which calls `0x009D0260`. A handled message
returns 0 without `DefWindowProcW`. Other messages reach `DefWindowProcW`
(`0x00402311`) with the `lParam` that `0x009D0260` may have changed. A null
input context makes `0x009D0260` do nothing.

| Message | Action | Handled |
|---|---|---|
| `0x0051` input language change | none | yes |
| `0x010D` start, `0x010F` composition | see below | yes |
| `0x010E` end composition | result callback with an empty string | yes |
| `0x0281` set context | `lParam` is masked with `0x3FFFFFF0` | no |
| `0x0282` notify | candidate codes 5, 3 and 4 when `0x012EA658` is not 0 | yes, for every code |

The `0x0281` mask clears the show bits of the composition window, the guideline
and the four candidate windows, so the system draws none of them.

For `0x010D` and `0x010F`:

1. When `lParam` has `0x800`, read the result string and call the result
   callback.
2. Then, when `lParam` has 8, read the composition string, its attributes
   (`0x10`) and the cursor (`0x80`), and call the composition callback.

Each read passes a buffer size of `0x1FF` bytes. A failed read gives an empty
string. One message can carry both parts, and the result always goes first.

The composition callback `0x0044DE90` sets the composing byte, converts the text
to UTF-8 and reduces each attribute byte to 1 when it is 1 or 3 and to 0
otherwise. It then calls slot 15. The result callback `0x0044D710` clears the
composing byte and calls slot 16.

INFERRED: because the composition message never reaches `DefWindowProcW`, the
system does not also produce character messages for the same text.

Without TSF, notify code 5 opens the list, 3 changes it and 4 closes it
(`0x009D0170`, `0x009D01F0`, `0x009D0240`). Only candidate list 0 is read. A
change with no open list acts as an open.

### Keys the IME has taken

The message pump `0x004014B0` looks at `WM_KEYDOWN` and `WM_KEYUP` whose key is
`0xE5` (`VK_PROCESSKEY`) before `TranslateMessage`:

- When the candidate window shows a TextBox completion list (byte `+0xB0`,
  read by `0x00547150`), the key is replaced with `ImmGetVirtualKey`.
- Otherwise it is replaced only when `ImmGetVirtualKey` returns 9, the Tab key
  (`0x00401558`).

Any other processed key stays `0xE5`. INFERRED: menus and shortcuts then do not
see the keys that the user types into an active IME.

## From the service to the TextBox

Slot 16 copies the result to service `+0x10` and replaces every ideographic
space U+3000 with an ASCII space (`0x0054B2E0`, literals `0x00FA2050` and
`0x00FA204C`). Composition text is not changed this way.

Slots 15 and 16 raise the same desktop text event as a plain character, id
`0x57`. Its arguments are `TextCompositionEventArgs` (`0x00FA264C`): `+0x1C` is
the result text and `+0x20` a composition record.

| Record offset | Content |
|---:|---|
| `+0x54` | result text |
| `+0x58` | composition text |
| `+0x5C` | attributes, one dword per entry |
| `+0x60` | cursor inside the composition |

A result event (`0x00545CF0`) has an empty composition. A composition event
(`0x005524B0`) has an empty result.

### TextBox rules

The TextInput handler is `0x0097A570`. Editor fields are complete TextBox
offsets.

| Field | Content |
|---:|---|
| `+0x1730` | composition start, -1 when none is active |
| `+0x1734` | composition length in characters |
| `+0x1738` | composition length in bytes |

1. A read-only box marks the event handled and changes nothing. An event that is
   already handled is ignored.
2. With an active composition, a nonempty result whose first byte is below
   `0x20` is ignored. Any other event first selects the old composition.
3. A nonempty result clears the composition start and length.
4. The result is inserted through virtual `+0x120` (`0x0095B3F0`) over the
   selection. That method applies the allowed-character filter and MaxLength. An
   empty result only deletes the selection. That is the old composition, or the
   user's selection when a new composition starts.
5. The new composition length is stored. Zero clears the start. A new
   composition starts at the caret.
6. A nonempty composition is inserted through virtual `+0x11C` (`0x00958C80`).
   This call skips the allowed-character filter and MaxLength.
7. Virtual `+0x15C` (`0x0095B970`) updates the caret and the marks. The event is
   marked handled.

The filter and MaxLength therefore act on the committed result, never on the
text shown during composition.

`0x00958C80` copies the document to the `Text` property only when no composition
is active. The outcomes are:

| Outcome | Trigger | Text property |
|---|---|---|
| commit | nonempty result | written once, after the result is inserted |
| cancel | end message or an empty composition | not written |
| start over a selection | first composition event | written once without the selected text, before the composition is inserted |

A cancel does not bring back a selection that the composition replaced.

A change of the `Text` property during a composition cancels the composition
through the service (`0x00958EF8`, `0x00956BC0`).

`RaptureTextBox` overrides the handler at `0x0066B5F0`:

1. A one-byte skip value at `+0x1A6C` is compared with the first byte of the
   composition record's own string at record `+0x00`. On a match the event is
   dropped and the skip value is cleared.
2. While the completion list is open, count `+0x1A64`, the event is dropped.
   Both drops mark the event handled.
3. The composition and its attributes are copied.
4. When the string at `+0x60` of the document `+0x1A70` is not empty and
   MaxLength is not 0, a length test on the document and the result can drop the
   whole event (`0x0066B732..0x0066B7E4`). This drop does not mark the event
   handled.
5. The base handler runs.

### Enter and line breaks

STATIC. A TextBox edit adds a line break only with `AcceptsReturn`, bit `0x20` of
`+0x370`. The property descriptor is `0x0135DC94` (name at `0x01074AE4`,
`0x00F251E0`), and the constructor clears the bit (`0x0097D3E9`).

1. The KeyDown handler `0x0097A380` tests for keys `0x0D` and `0x0A`
   (`0x0097A3D0..0x0097A3D8`). It gets there only with the event unhandled and no
   bit of `0x0B` set in the modifier dword `0x01356FC8`.
2. Unless the box is read-only, bit `0x20` of `+0x371`, it offers the one-byte
   text `0x0A` to virtual `+0x120` (`0x0097A409..0x0097A446`).
3. It marks the event handled only when `AcceptsReturn` is set
   (`0x0097A459..0x0097A462`).

With `AcceptsReturn` clear, virtual `+0x11C` cuts any inserted text at its first
CR or LF (`0x00958CDA..0x00958D4C`, the two characters are at `0x0106EBE4`). A
text that starts with one is not cut but refused, before the selection is erased
(`0x00958D62..0x00958D6E`, `0x00958764..0x00958772`). Enter therefore changes
nothing in such a box, and this handler leaves its key event unhandled.

Among the 620 `.form` and 482 `.tpl` files decoded from the installed
`client/sqwt` directory, only the `LinkshellNamingWidget` and
`SupportDeskGMCallWidget` forms declare `AcceptsReturn`.

### MaxLength in bytes

STATIC. Bit `0x04` of `+0x197C` selects the byte mode of `0x0095B3F0`
(`0x0095B48F..0x0095B4E0`). Its room formula is that of
[paste](../resource/sqwt-tab-scroll-text-parts.md#current-plain-row-paste-capacity),
except that the composition bytes do not count:

```text
room = MaxLength - (document count - composition bytes) + 1
```

`0x0097A370` returns the composition bytes, `+0x1738`. A room below 1 drops the
text, and a text of at most room bytes is inserted whole. INFERRED: for a single
plain row the document count includes one terminal unit, so a limit of `384b`
holds 384 bytes.

### Caret and marks

`0x0095B970` works only when control byte `+0x15D` has bit `0x20`. With
attributes present it does this:

- `CaretIndex` becomes composition start plus cursor, at least 0.
- The caret rectangle is taken at the first attribute that equals 1, or at the
  end of the composition when none does.
- The rectangle is made absolute and stored on the desktop at `+0x47C..+0x488`
  by `0x0091A3E0`, which also passes it to the candidate window.
- One 16-byte cell per composed character is written to the vector at
  `+0x17A8`, with the attribute at cell `+0x0F`.

The draw method `0x00959FC0` paints every cell. A cell with attribute 1, the part
being converted, also gets a filled rectangle.

## Enabling per control

Controls reach the service through `RaptureSqwtInterface` (`0x00FA2D8C`, getter
`0x00974220`):

| Slot | Address | Service call |
|---:|---|---|
| `+0x30` | `0x00548570` | SetMode |
| `+0x34` | `0x005485B0` | GetMode |
| `+0x38` | `0x00548590` | slot 7 with the inverted argument, so 1 enables |
| `+0x3C` | `0x005485D0` | slot 12 with 1, cancel |

Two attached properties decide. `InputMethod.IsInputMethodEnabled`
(`0x01360058`) is false when absent (`0x0098B4F0`).
`InputMethod.SqwtInputMethodStatus` (`0x013600A0`) accepts these names from the
table at `0x012DFF78`: `Disabled` 0, `Allowed` 1, `Enabled` 2, `0`, `1`, and the
misspelled `Desabled` 0. An unknown name gives 1.

When a control itself receives keyboard focus (`0x00930D20`):

| SqwtInputMethodStatus | Action |
|---|---|
| `Disabled` | detach the IME |
| `Allowed` or absent | follow `IsInputMethodEnabled`: true attaches the IME and restores the saved mode, false detaches it |
| `Enabled` | attach the IME and set mode 1, hiragana |

The saved mode `0x0135F711` starts at 0, so the first allowed box opens with the
IME closed. An ordinary control has no property and detaches the IME.

When the control loses keyboard focus (`0x009299D0`, `0x0098B830`) and the IME
was enabled, the client saves the current mode, cancels the composition and
detaches the IME, in that order. The mode is one process-wide byte, so it moves
from box to box.

The command `ApplicationCommands.ImeOff` (`0x013580E8`, handler `0x0092D5A0`)
marks itself handled and has two outcomes. On a control whose IME is enabled the
context stays attached and mode 0 closes the IME. On any other control the IME is
detached. With `SqwtInputMethodStatus` present, every value but `Disabled` counts
as enabled here and `IsInputMethodEnabled` is not read.

Constructors that write `IsInputMethodEnabled` through `0x0098B5B0`:

| Class | Value | Call site |
|---|---|---|
| TextBoxBase | true | `0x0097D6B6` |
| NumberInputBox, inner text box | false | `0x0069D949` |
| LogControl | false | `0x00595F17` |

Markup can set the same properties. The forms were not surveyed.

## Candidate window

`RaptureCandidateList` (`0x00FA2C9C`, constructor `0x00552880`) loads
`\system\ime\CandidateList.form` and holds nine rows, `ListBoxItem_Ime_1` to
`ListBoxItem_Ime_9`. The service raises event id `0x58` with a phase: 0 open, 1
change, 2 close. The desktop arm `0x0091ADA6` forwards it, then places the
window at the stored caret rectangle.

| Slot | Address | Behaviour |
|---:|---|---|
| `+0x04` | `0x00547080` | phases 0 and 1 show and fill, phase 2 hides |
| `+0x08` | `0x0054A0F0` | show the window, measure the text column offset |
| `+0x0C` | `0x0054A180` | fill |
| `+0x10` | `0x005470D0` | hide, clear the source byte `+0xB0` |
| `+0x14` | `0x0054A400` | place |

Fill rules:

- Page is `selection / 9` and the highlighted row is `selection % 9`. The input
  method's own page size is not used.
- Rows past the end of the list are collapsed.
- The page label shows page plus 1. The count label shows
  `(count - 1) / 9 + 1`. Both use `%u`.

The window has no paging of its own. A page changes only when the reported
selection crosses a multiple of nine.

Placement rules, with the caret rectangle as x, y, width and height:

1. Left is x minus the offset of the text column, so candidates line up with the
   composed text. Top is y plus height.
2. Both are raised to 0 when negative.
3. When left plus window width passes the desktop width, left becomes desktop
   width minus window width.
4. When top plus window height passes the desktop height, top becomes y minus
   window height, above the line. This result is not clamped again.
5. SqwtDrawOrder is set to 1.5 (`0x00FA2CB4`).
6. Left and top are divided by the scale at `0x012E0360`, initially 1.0.

The constructor also attaches `0x005470F0`, which places the window again at the
rectangle it last stored.

`RaptureTextBox` completion uses the same window through `0x0066A330` with a
nonzero source value at event `+0x28`. The show step sets byte `+0xB0` for such
an event. While that byte is set, the fill step skips IME candidate events. A
completion event still takes the window over from an IME list, because show sets
the byte before fill tests it. A close event from either source hides the window
and clears the byte.

## Language dependence

The service, the IMM32 code and the TSF code test no language. The candidate
window takes the language id in its constructor. The ids are in
[the language token](../resource/sqwt-form-locale-resolution.md#the-language-token).

| Language | Candidate text |
|---|---|
| `ja`, `chs`, `cht` | shown as supplied |
| `en` | first letter uppercased, unless the second byte is `.` |
| `de` | first letter uppercased |
| `fr` | first letter uppercased, and some accented letters lose the accent |

The change is made at display time by `0x00547160` on a copy. The candidate
itself keeps its spelling.

The letter rule is `0x00445220`, limited to the first character. `a` to `z` and
the UTF-8 pair for the oe ligature (`C5 93`) are uppercased for all three
languages. For a first byte `C3` the second byte decides:

| Second byte | `en`, `de` | `fr` |
|---|---|---|
| `A0..A5` | second byte minus `0x20` | `A` |
| `A8..AB` | second byte minus `0x20` | `E` |
| `AC..AF` | second byte minus `0x20` | `I` |
| `B2..B6` | second byte minus `0x20` | `O` |
| `B9..BC` | second byte minus `0x20` | `U` |
| `A6`, `A7`, `B0`, `B1`, `B8`, `BD`, `BE` | second byte minus `0x20` | unchanged |
| any other | unchanged | unchanged |

## Software keyboard

The device is embedded in `RaptureSqwtInterface` at `+0x330`, with vtable
`0x00FA28B8`. The `ApplicationCommands.Operate` arm of the TextBox command
handler (`0x0095B06B..0x0095B135`) requests it through interface slot `+0x5C`
(`0x0054B1B0`). The request turns the allowed-character classes into a type:

| Allowed classes | Type at `+0x334` |
|---|---:|
| Number only | 0 |
| Alphabet only | 1 |
| Alphabet and Number | 2 |
| any other | 3 |

It then calls device slot `+0x10`. That slot is `0x0080FA00`, which returns 0
and does nothing else. The per-frame slot `+0x08` (`0x006CE2E0`) is empty too. The
request is reachable, but no keyboard opens and no text comes back from it.

## Open

- UNKNOWN: which path a given Windows version takes, and the message order of a
  real input method. Both need a live client.
- UNKNOWN: a caller of service slot 13 and the use of its byte `+0x0C`. The
  constructor caller derives the byte from configuration group 2 key 8
  (`0x004DC4F0..0x004DC50E`).
- UNKNOWN: which key or script raises `ApplicationCommands.ImeOff`, and what uses
  the key name `ImeModeChange` at `0x012E2E00`.
- The MaxLength arms inside `0x0095B3F0` were not reduced to a rule for a result
  that is longer than the free space.
- UNKNOWN: what other bindings do with an Enter key event that a TextBox without
  `AcceptsReturn` leaves unhandled.
- The per-form use of the two InputMethod properties and the layout of the
  candidate window are not listed.
- No pointer handler for picking a candidate was found in the candidate window
  constructor. A handler attached by the form was not excluded.
- UNKNOWN: what the string at `+0x60` of the `RaptureTextBox` document holds
  when the whole-event length test applies, and the exact limit of that test.
