# PartyRootWidget edit-state entry

The native recruitment support module keeps one entry for `Window_PartyRootWidget`.
While that window is visible the entry sends serverbound Map `0x01C5`, waits
for clientbound Map `0x01C5`, and writes `IntData.Value3` and `IntData.Value2`
of `Button_PcMatching_Edit`. The installed `PartyRootWidget` script closes on
Cancel only after that write, or after its own party latch. This page records
the native side and where the static trace stops.

## Input and method

Retail `ffxivgame.exe` 1.23b (`2012.09.19.0001`), `15996808` bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Ghidra CLI disassembly and cross references. The markup was read
with `xivl extract-resource --as sqwt` from `xivl-tools` and the script with
`xivl-client-scripts:tools/retail_script.py`. No client ran. Tiers are STATIC
(instructions or data), SCRIPT (decoded bytecode), INFERRED and UNKNOWN.

## Entry table

STATIC. The module constructor `0x004CAA80` builds a vector of entries of
`0x41` bytes at module `+0x0C`. An entry holds a window name from `+0x00` and a
state byte at `+0x40`. The constructor stores the name `Window_PartyRootWidget`
(`0x00F8D8D0`) as entry 0, followed by `Window_PcMatchingEditWidget`,
`Window_PcMatchingFindWidget`, `Window_PcMatchingViewWidget`,
`Window_IgnoreListWidget`, `Window_AddressListWidget` and
`Window_SupportDeskWidget`. The
stack image that becomes entry 0 ends in a state byte of 1 (the byte store at
`[ESP+0x280]` at `0x004CAB06`, 0x40 bytes after the first name byte). The other entries read
here also end in 1.

## Per frame step

STATIC. `0x004DA680` calls `0x004CDE10` once per update. For each window in its
list and each entry, `0x004B6360` returns the window's form object when the
form's name text equals the entry name, else 0
(`0x004B63C4..0x004B63DE`, `0x004B63F3`). For a match the step reads
`FUN_00535690(form, 0)`, then byte `+0x135` bit 0 of the object at its `+0x2C`
(`0x004CDF3A..0x004CDF42`).

- Bit clear: a state other than 1 is set to 1 and the shared operation word at
  `A+0x10` is set to 0 (A is the operation object at module `+0x18`). A
  visible-to-hidden change therefore re-arms the entry.
- Bit set and state 1: `0x004CD9B0` stores state 2 and calls the entry handler,
  which for index 0 is `0x004C80C0`.
- Bit set and state 3: `0x004CDAD0` calls the same handler.
- Bit set and state 5 at index 0: the handler is called directly.
- Other states take no action.

Bit 0 at UIElement `+0x135` is effective visibility in
`xivl-client-structs:docs/native-input-ui-boundaries.md` (IsVisible descriptor
`0x013593D8`). The list `0x004CDE10` walks is the container element map, and every
FormElement enrolls in it, and the object at `FUN_00535690(form, 0)+0x2C` is the
form root whose name the step compares (STATIC,
[Why the step sees a window](friend-and-ignore-list-rows.md#why-the-step-sees-a-window)).
Bit 0 is the effective IsVisible cell, which falls on Hide and rises on a repeat
Show ([UIElement IsVisible cell](../resource/uielement-isvisible-cell.md), STATIC).
The three gates that precede the step are in
[Rapture container walk gates](rapture-walk-gate-state.md). INFERRED: that root
is the Window element.

## Handler for entry 0

STATIC, `0x004C80C0`, with E the form object, A the operation object and i the
entry index (0).

| Entry state | Action |
| --- | --- |
| 2 | Calls `0x004B7990` on A (`0x004C8353..0x004C835D`). A nonzero return sets the entry to state 3 |
| 3 | Acts only while `A+0x10` is 2 (`0x004C81ED`), described below |
| 5 | Writes `IntData.Value2` 1 to `Button_PcMatching_Edit` of E (`0x004C814A..0x004C81AA`), then sets the entry to state 1 |

`0x004B7990` returns 0 unless `A+0x10` is 0. Then it builds a record with
opcode `0x01C5`, IPC length `0x18` and a zero application dword. It sends only when `0x004D7460` returns nonzero. That gate is
untraced, so what it tests is unknown. It then passes the record to
`0x004E0240`, and on a true return sets `A+0x10` to 1 and returns 1
(`0x004B79AD..0x004B79F3`). This is the producer of the serverbound `0x01C5`
in `xivl-opcodes:opcodes.json`.

In state 3 with `A+0x10` equal to 2 the handler computes a mode M
(`0x004C81F7..0x004C8219`). It is 0 when the dwords `A+0x88` and `A+0x8C` are
both 0, else 2 when the byte `A+0x94` is 1, else 1. With both dwords 0 and the
byte `A+0x80` equal to 1 it also emits UI text `0x0B8C` and clears `A+0x80`
(`0x004C821B..0x004C8231`). It then writes, in order, `IntData.Value3` = M and
`IntData.Value2` = 2 to `Button_PcMatching_Edit` of E through `0x004B6430`
(`0x004C8237..0x004C830B`). That helper builds the decimal value and enters the
FormElement setter `0x00537DE0`
(`xivl-decomp:docs/net/current-recruitment-member-count.md`, "Offset and display
contract"). Last it clears `A+0x10` and sets the entry to state 4
(`0x004C833B`).

## Clientbound 0x01C5

STATIC. `0x004CE190` selects `0x004B5EF0` for opcode `0x01C5` and passes it IPC
`+0x10`, the same dispatcher as in
`xivl-client-structs:docs/search-recruitment-wire-contract.md`. The ZoneProtoDown
callback `0x00DB8F40` is a separate no-op. With P the application pointer:

| P | Effect |
| --- | --- |
| `+0x0D` byte equals 1 | `A+0x88`, `A+0x8C`, `A+0x90` take the dwords at `+0x00`, `+0x04`, `+0x08`, `A+0x94` takes the byte at `+0x0C`, `A+0x10` becomes 2 |
| `+0x0D` byte not 1 | `A+0x88`, `A+0x8C`, `A+0x90` and `A+0x94` become 0, `A+0x10` becomes 2 |

Any application bytes therefore complete the wait. The packet is read for at
least 14 application bytes by the first row, which is not an observed size.
Which dwords mean what is UNKNOWN. Both rows set 2, and `A+0x10` is the only
word the entry step waits on.

## Script side

SCRIPT, `xivl-client-scripts:docs/party-root-widget-contract.md`. The form
`widget/PartyRootWidget.form` carries a `Style` on `Button_PcMatching_Edit`
with `Trigger Property="IntData.Value2"` running `ExecuteCommandAction`
`UILuaCommands.PropertyChanged` (`widget/PartyRootWidget.tpl`). The script
subscribes that command on the Button. For a read of signal 2
`processUICommandDefault` writes `work.root` 2, and `processUICommandCancel`
closes the window while `work.closeOK` is true or `work.root` is 2. `init`
writes signal 1 and `update` arms `closeOK` only on a party shrink after open.
With neither, Cancel does nothing.

## Not established

- That a native write through `0x00537DE0` executes the command on the Button.
  The change event and its delivery to the Trigger handler are STATIC in
  [Sqwt property change delivery](../resource/sqwt-property-change-delivery.md).
  INFERRED: that the Button's trigger collections hold the style Trigger and that
  its property name resolves to the descriptor.
- The meaning of the application dwords and the byte at `+0x0C`.
- The producer of entry state 5 for index 0. The state is written at
  `0x004BBFB0`, `0x004BF6D5`, `0x004C2B75`, `0x004C98CD` and `0x004CC7DE` for
  other callers' indices, and which of them reaches index 0 was not traced.
- Which window holds keyboard focus when Escape is pressed, see
  [Escape routing](../input/escape-key-routing.md#focus-in-a-widget-window).

## Reproduction

1. Check the executable digest.
2. Disassemble `0x004CAA80`, `0x004CDE10`, `0x004CD9B0`, `0x004CDAD0`,
   `0x004C80C0`, `0x004B7990`, `0x004B5EF0`, `0x004B6360` and `0x004CE190`.
   List references to `0x00F8D8D0`.
3. Read `widget/PartyRootWidget.form` and `.tpl` from `client/sqwt` with
   `xivl extract-resource --as sqwt`, and `n1635q/u9sqlsvvqn1635q.le.lpb` as the
   contract page lists.
