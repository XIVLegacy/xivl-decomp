# AddressListNamingWidget name box text entry

This page records how a typed ASCII character reaches the name boxes of the
standard `widget/AddressListNamingWidget.form` and which characters the boxes
keep. It covers the character restriction, the keyboard focus the name box
needs, the Tab bindings and the read of an unwritten Text. No client ran, so
no statement here is a live observation except those marked HOST RUN.

## Input and method

The input is retail `ffxivgame.exe` 1.23b `2012.09.19.0001`, `15996808`
bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. All addresses are VA. The instruments were the Ghidra CLI
(read only: `decompile`, `disasm`, `memory read`, `find string`). The form
declarations were read from the installed `widget/AddressListNamingWidget.form`
with the repository's own form decoder.

Tiers are MARKUP (read from the form), STATIC (read from instructions or
data), HOST RUN (observed in a run of the shipped script on a host that is not
the retail client), INFERRED (the unproved link is named) and UNKNOWN.

## Form declarations

MARKUP. `TextBox_Name` and `TextBox_Name_2` declare `MaxLength` 15, `MaxLines`
1, `CharacterCasing` Normal, `SqwtStyle` `TEB_basis_input` and
`InputMethod.SqwtInputAllowedChars` `Alphabet`. `TextBox_Name_3`, the third
box of the Chinese layout, declares `Alphabet, Number` and a long
`StringData.Value0` range list. The first two boxes declare no
`InputMethod.AcceptChars`.

HOST RUN. After the shipped `init` of mode 0 ran, the resolved
`InputMethod.AcceptChars` of `TextBox_Name` read `A-Z a-z`. The contract page
[address-list-naming-widget-contract](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/address-list-naming-widget-contract.md)
states that the western input configures alphabetic fields. The script's
write of that property is not read from the script body here.

## Character restriction

STATIC. Plain TextBox insertion `0x0095B3F0` (primary table `+0x120`) calls
`0x009568A0` on the supplied text before its MaxLength handling, then forwards
the result to the insertion at `+0x11C` (`0x00958C80`). The
[ordinary ASCII text route](../resource/sqwt-number-input-pointer-edit.md#ordinary-ascii-text-after-the-first-digit)
describes the caller.

STATIC. `0x009568A0` returns without changing the text when the first byte is
below `0x20` or when the class mask is `0xFF`. Otherwise it keeps the longest
prefix whose every character passes. A character passes when the accepted
list holds it. Otherwise it passes unless one of these holds: bit 2 of the
mask is clear and the character is neither a letter nor a digit, bit 0 is
clear and it is a letter, or bit 1 is clear and it is a digit.

STATIC. The class mask reader `0x0098B880` returns `0xFF` when
`InputMethod.SqwtInputAllowedChars` (descriptor `0x013600E8`) is absent. With
the property present it ORs the value of each table entry whose name occurs in
the property text, compared without case as a substring search (`0x0097FC70`).
The table at `0x012DFF50` holds `Non` 0, `Alphabet` 1, `Number` 2, `Symbol` 4
and `All` 0xFF, and the reader returns `0xFF` when no name occurs. The value
`Alphabet` therefore gives mask 1: letters pass, digits, spaces and symbols do
not. `Alphabet, Number` gives 3.

STATIC. The accepted list is `InputMethod.AcceptChars` (descriptor
`0x01360370`). `0x0098BA00` answers true for a character the list holds and
also answers true when the list parses to nothing. The list parser `0x0097FE70`
splits the text on a space (`0x010762D8`) and each token on `-`
(`0x010762DC`). A token that is one character gives a one character range and
`a-b` gives an inclusive range. The membership test is `0x0097FD60`. A token
that names a key, holds a hex value or has another shape goes through the value
parser `0x00946CD0`, which is not read here.

Consequence. With the western `A-Z a-z` list a typed ASCII letter is kept, and a
digit, a space or a symbol is dropped because the list and the Alphabet mask
both refuse it.

## Keyboard focus of the name box

STATIC. The shipped `setFocus(control)` calls `setLogicalFocus(control)` and
calls `setKeyboardFocusedControl(control)` only when the Desktop's
keyboard-focused widget is the naming widget
([contract](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/address-list-naming-widget-contract.md),
`setFocus`). `init` of modes 0 and 1 reaches `setFocus("TextBox_Name")` through
`confirm(false)`, before the window is shown.

STATIC. The show routine `0x009237D0` of a modal window makes the focus request
of table slot `+0x38` when the modal blocker is the window itself, the incoming
byte is 1 and the window's `+0x15C` mask `0x20` is set
([Show routine, modal registration and blocker raise](sqwt-window-raise-links.md#show-routine-modal-registration-and-blocker-raise)).

INFERRED, link 1. That focus request makes the shown naming window the
Desktop's keyboard-focused widget. The same link serves the point allotment
window, whose open mark rests on it.

INFERRED, link 2. When the window takes the keyboard, the control the script's
`setLogicalFocus` left on the root `LogicalFocus` becomes its keyboard-focused
control, so `TextBox_Name` holds keyboard focus with no pointer press.

INFERRED, link 5. Insertion, caret and Backspace follow the
[plain TextBox facts](log-setting-opener-press-links.md#title-field-edit-profile)
for the same `TEB_basis_input` style (the name box template and bindings were
not compared with the title box).

STATIC. A Space typed into a name box inserts nothing in retail. The
restriction above refuses it, because the `A-Z a-z` list holds no space and the
`Alphabet` mask clears bit 2. The refused key is still a key of the focused
text box, so it does not reach the chat entry.

## Pointer press on a name box

STATIC. The plain TextBox holds Focusable true and IsTabStop true from its
Control constructor, and the generic focus-on-press arm applies to its text
area and the field
([Standard NamePhase field press](sqwt-pointer-route.md#standard-namephase-field-press)).
The naming form's boxes declare `SqwtStyle` `TEB_basis_input`, `MaxLength` 15
and no `Focusable` or `IsTabStop` value.

INFERRED, link 6. An unhandled left press whose original source is the text
area or the field of `TextBox_Name` or `TextBox_Name_2` of a shown, enabled,
uncovered naming window gives that TextBox the keyboard focus, so the second
box takes typed letters after a press with no Tab. Hit containment and
clipping of the field are runtime conditions.

## Enter in a name box

STATIC. The `key_config` rows of Enter bind `RaptureCommands.LogControlPressKey`,
`ApplicationCommands.Operate` and `ApplicationCommands.MoveFocus` 9 in that
order, and the form binds no Enter of its own
([Enter and a default button](sqwt-pointer-route.md#enter-and-a-default-button)).
`LogControlPressKey` handles the key only for a log control that waits for a
press, and Operate goes to the keyboard focus route.

HOST RUN. The shipped script holds an `ApplicationCommands.Operate` condition on
`TextBox_Name` and `TextBox_Name_2`, and its
`processUICommandApplicationOperate` advances western Name to Name_2 and Name_2
to Decide
([contract](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/address-list-naming-widget-contract.md)).

INFERRED, link 7. With no log control waiting for a key, Enter in the focused
name box raises `ApplicationCommands.Operate` with that box as the event
control, so the box does not give the key to the chat entry and the script moves
the focus. UNKNOWN: the Decide route of Enter from the Decide button.

## Tab and Shift+Tab

MARKUP. The standard `widget/AddressListNamingWidget.form` and its `.sd` form
declare two `Window.InputBindings` entries on the root Window. A `KeyBinding`
of Key `Tab` names `UILuaCommands.TabNext` and a `KeyBinding` of Key `Tab`
with Modifiers `Shift` names `UILuaCommands.TabPrevious`. The strings
`TabNext` and `TabPrevious` are in no part of `ffxivgame.exe` (the Ghidra
string search for both is empty), so the commands are named by markup and by
the shipped script alone.

HOST RUN. After the shipped `init` of mode 0 ran, the script held command
conditions for `UILuaCommands.TabNext` and `UILuaCommands.TabPrevious` on
`TextBox_Name`, `TextBox_Name_2`, `Button_Decide` and `Button_Cancel`, and for
`ApplicationCommands.Operate` on both text boxes.

INFERRED, link 3. A Tab press while a text box holds the keyboard focus
reaches the Window binding and raises the command with the focused control as
the event control. The
[contract](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/address-list-naming-widget-contract.md)
`processUICommandDefault` then maps `TextBox_Name` to `TextBox_Name_2` and
`TextBox_Name_2` to `Button_Decide` for TabNext. The binding walker that runs
a Window binding is the one recorded in
[Escape routing](escape-key-routing.md#two-commands-in-row-order).

## Read of a TextBox Text nothing wrote

STATIC. The WidgetBase `_getProperty` entry `0x006EBA80` hands its name and
property arguments to `0x0075B870` or `0x0075B8A0`, which call `0x00538500`
or `0x00538130`. `0x00538130` reads the property text through `0x00537FA0`
and the descriptor type tag through `0x00537AF0`. A descriptor lookup that
fails leaves the tag at 1 or 0xFF. The tag switch pushes an int for tags 2 and
3, a float for 4, a Boolean for 6, vectors for 7 to 0xB, and calls the string
callback with the property text for 0xC and 0x14. No other tag pushes a value.
The script does not read nil then. The return check `0x00CF9630` refuses the Nil
probe and calls `0x00CD3540`, which raises a Lua error on an ordinary call. The
[TimerIcon page](../resource/sqwt-timer-icon-recast-inputs.md#timespan-return-selection)
owns the guards.

UNKNOWN. The type tag of the TextBox `Text` descriptor and the text a string
read returns while no write has stored one.

INFERRED, link 4. The `Text` read is the string kind and an unwritten box
reads the empty string. The shipped `getInputName` compares the read with `""`
and passes any other value to `convertNameText`. With a tag that pushes nothing,
the read itself would raise the error on every Accept.
