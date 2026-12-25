# Sqwt property change delivery to style Triggers

A write to `IntData.Value2` of a Button, from a Lua `_setProperty` or from the
native step of a widget module, ends in one routine and changes one cell. This
page records how that change reaches a property Trigger of the element's Style,
for the shipped `Style_Button_Operate`. The native writers are the window steps of
[PartyRootWidget edit-state entry](../net/party-root-edit-state-entry.md) and
[friend and ignore list rows](../net/friend-and-ignore-list-rows.md).

## Input and method

Retail `ffxivgame.exe` 1.23b (`2012.09.19.0001`), `15996808` bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Ghidra CLI disassembly, decompilation for orientation and cross
references. `widget/AddressListWidget.tpl` and `widget/IgnoreListWidget.form` were
read with `xivl extract-resource --as sqwt`. No client ran. Tiers are STATIC
(instructions or data), INFERRED and UNKNOWN. E is the Button and I is E `+0xB4`.

## Markup

The template declares `Style_Button_Operate` for `Button` with one trigger,
`<Trigger Property="IntData.Value2">` holding `<ExecuteCommandAction
Command="UILuaCommands.PropertyChanged" />` and no `Value`. `Button_Add` of
`Window_IgnoreListWidget` and of `Window_AddressListWidget` takes it through
`Style="{StaticResource Style_Button_Operate}"`. The trigger has no tested value,
so the compare helper is skipped.

## Route of the write

STATIC.

1. The native helper `0x004B6430` builds the decimal text and enters
   `0x00537DE0` with the part name, the property name, the text and the request
   id. A Lua `_setProperty` of a string also ends in `0x00537DE0`
   ([Anime route to the setter](sqwt-anime-property.md#route-to-the-setter)). The
   setter calls the string property engine `0x00912850` with flag 0
   (`0x00537F55..0x00537F68`). The same routine serves both writers, so the
   native write is the script write.
2. The descriptor of `IntData.Value2` is `0x0135F998` and its info block
   `0x0135F9BC` holds the getter `0x0095E600` and the writer `0x0095EAC0`
   (`0x00F26D60..0x00F26D6A`)
   ([qualified property lookup](sqwt-qualified-property-lookup.md#a-concrete-attached-provider)).
   The writer, for property index 0, calls `0x009415B0` with the callback
   `0x0095D890`, the setter object and the notify flag 1 (`0x0095EAC6..0x0095EAE0`).
   The numeric store `0x0095E200` accepts a flag 0 write while cell bit 1 is clear,
   which the cell constructor `0x0093DC40` leaves clear, and writes the new dword
   only when it differs from the old one (`0x0095E257`). A differing value with the
   notify flag calls `0x0095DCE0` (`0x0095E268..0x0095E272`).
3. `0x0095DCE0` builds the event record through `0x00590380` and then calls the
   callback with it. The record is a
   `Sqwt::DependencyPropertyChangedEventArgs` (vtable `0x00FA90A8`) whose event
   descriptor at `+4` is `0x01356D9C`, with the changed descriptor at `+0x70`, its
   metadata flags at `+0x74` and a changed flag in bit 1 of byte `+0x78`
   (`0x00590380`, `0x005903F8..0x00590413`). The event descriptor is built at
   `0x00F206D0` through `0x0097F6C0` with byte `+5` equal to `0x42`
   (`0x00F206D9`, `0x0097F70D`). The bytes `+0x14` to `+0x17` of the record are 0
   and `+0x18` is 1.
4. `0x0095D890` loads the receiver from the setter object `+0x2C` and jumps to its
   slot at `+0x18`. For a Button that slot is `0x00934B60`, which calls `0x0092DF20`
   and then `0x0093BD80`. After the descriptor specific arms, `0x0093BD80` sets the
   record `+8` and `+0xC` to the element, reads the current value text into
   record `+0x1C` (`0x00911020`, `0x0093BEB0..0x0093BEBD`) and calls slot 13
   (`+0x34`) of I with the record (`0x0093BEC2..0x0093BED2`). It is reached only
   when bit 1 of `+0x78` is set (`0x0093BDCA`), which the notify flag 1 of step
   2 sets.
5. Slot 13 of the Button interface table `0x01073B84` is `0x0097ECE0`. For any event
   whose descriptor byte `+5` is not `0x38` it calls `0x00935380`
   (`0x0097ECE9`, `0x0097ED93..0x0097ED96`). That routine calls `0x00938BA0`, which
   calls `0x0092D060`, which calls `0x00939800` and then walks three trigger
   collections of I at `+0x148` (`0x0092D060`), `+0x264` (`0x00938BA0`) and `+0x2A0`
   (`0x00935380`). Each member gets virtual `+8` with the owner, the record and the
   collection, and a true return stops the walk
   ([event passes](sqwt-window-trigger-order.md#conditional-event-passes)).
6. The property Trigger's `+8` cell `0x0107D0E0` selects `0x009B0620`. It requires
   `[record+4]` byte `+5` equal to `0x42` (`0x009B062F`), the tested descriptor
   held at Trigger `+0x7C` and compared at `0x009B0642` with record `+0x70`. The
   call to `0x00911180` returns only a type code for the descriptor. Only when
   the compare text at `+0x84` is non empty is it compared with the value text
   that step 4 left at record `+0x1C` (`0x009B0675`)
   ([property Trigger](sqwt-trigger-conditions.md#property-trigger)). The test
   then calls the action walker `0x009B1820` (`0x009B0695`). The Trigger
   constructor `0x009B0990` passes the same event descriptor `0x01356D9C` to
   `0x009B15F0` (`0x009B0AB4..0x009B0ABB`), which stores it as the `RoutedEvent`
   at Trigger `+0x44` through `0x009B1EB0` (`0x009B160F`, `0x009B1F1F`).

So an `IntData.Value2` change raises the same `DependencyPropertyChangedEventArgs`
event as any other dependency property change and offers it to every trigger
collection of the element. The record that `0x009B0620` expects is the one built
at step 3.

## Not established

- INFERRED: that the three collections of I hold `Style_Button_Operate`'s trigger.
  The installation of a Style attribute into the collections is read only for the
  Window styles of
  [window style and template event order](sqwt-window-trigger-order.md).
- INFERRED: that the Trigger's `Property="IntData.Value2"` resolves to the
  descriptor `0x0135F998`. The parser `0x009B0810` and its lookup `0x00910F60` were
  not read for this name. The qualified lookup of a Binding path to the same
  descriptor is recorded in
  [style reverse binding](sqwt-style-reverse-binding.md).
- The action walker `0x009B1820` and the shared bytes `+0x14` and `+0x15`
  that can return early. Their initial values here are 0, so the early return
  arm needs both set (page above), which this record does not do.
- The route from `ExecuteCommandAction` to the Lua command handler is not repeated
  here. The page names the command `UILuaCommands.PropertyChanged` only.
- Slot 13 of other element classes was not read. This page covers the Button.

## Reproduction

1. Check the executable digest.
2. Disassemble `0x00537DE0` (call at `0x00537F55`), `0x0095EAC0`, `0x0095E200`,
   `0x0095DCE0`, `0x0095D890`, `0x00590380`, `0x00934B60`, `0x0092DF20`,
   `0x0093BD80` (entry `0x0093BDCA` and tail `0x0093BEAB..0x0093BED2`),
   `0x0097ECE0`, `0x00935380`, `0x00938BA0`, `0x0092D060` and `0x009B0620`.
3. Read the initializers `0x00F206D0` and `0x00F26D20..0x00F26D6A`, and the table
   at `0x01073B84` (slot 13 at `0x01073BB8`).
4. Extract `widget/AddressListWidget.tpl` with `xivl extract-resource --as sqwt`.
