# Window shortcut key routing

This page records which keys of the default sheet issue the window commands,
which of them issue again while held, and why a shown game window does not keep
them from the desktop. No client ran and nothing here is a live observation.

## Input and method

Retail build `2012.09.19.0001`. Sheet rows are from `key_config`, identified in
`xivl-client-data:docs/movement-binding-rows.md`, read in binding column
`Layout0`. The sheets, the 1155 decoded `client/sqwt` SQEX files and the 2671
decoded Lua chunks were recovered as in
[Escape routing](escape-key-routing.md#input-and-method).

Tiers are STATIC (instructions or data, bytecode listings included), INFERRED
and UNKNOWN.

## Default keys

STATIC. A `$` slot takes a saved value in place of its default
([substitutions](player-movement-command-origin.md#configuration-text-and-substitutions)).
The command names omit `UILuaCommands.`.

| Rows | Command | Default |
| --- | --- | --- |
| 117-122 | `ShortCutActionStatusMenu`, `ShortCutActionEquipMenu`, `ShortCutActionActionMenu` | none |
| 123-132 | `ShortCutBonusMenu`, `ShortCutActionItemMenu`, `ShortCutActionJournalMenu`, `ShortCutAchievementMenu`, `ShortCutSearchMenu` | none |
| 133-140 | `ShortCutActionPartyMenu`, `ShortCutActionCommunicationMenu`, `ShortCutActionLinkshellMenu`, `ShortCutActionRetainerMenu` | none |
| 141-142 | `MapNavigation` | `M` in row 141 |
| 143-162 | `ShortCutActionQuestLSMenu` through `ShortCutActionLootMenu` | none |
| 171-172 | `ActionBarSlotNext` | Shift+Down in row 171 |
| 173-174 | `ActionBarSlotPrev` | Shift+Up in row 173 |

A row modifier column of `**` with a slot value such as `Down Shift` takes the
modifier from the slot value. Rows 171-174 emit no `Modifiers` field and their
defaults pack an inline Shift mask
([ActionMenu keyboard aliases](../resource/sqwt-command-parameter-consumer.md#actionmenu-keyboard-aliases)).
Rows 85 and 87 bind unmodified Down and Up to other commands.

## Held keys

STATIC. The key binding emitter adds `IsRepeat="True"` only when the loaded
record byte `+0xBC` is set (`0x00551BE1..0x00551BF6`), and the markup
constructor leaves IsRepeat clear otherwise
([markup defaults](../resource/sqwt-track-rectangle-requests.md#keyboard-release-into-the-sound-preview-binding)).
IsRepeat is gesture field `+0x21`. The matcher `0x0068C5D0` rejects an event
whose byte `+0x29` is 1 when that field is clear (`0x0068C60E..0x0068C618`).
The byte is the repeat flag of the
[keyboard event](keyboard-movement-bindings.md#keyboard-event-fields).

Column 6 is true on rows 171-174 and false on rows 117-162, in `key_config` and
in `key_config3`. The
[alias rows](../resource/sqwt-command-parameter-consumer.md#actionmenu-keyboard-aliases)
emit `IsRepeat=True`. A repeated KeyDown can therefore issue an action bar
command again, while a held map or menu key issues its command once. The
`ActionMenuWidget` script returns while its slot transition runs, as the same
alias section records.

## Unbound shortcut variants

STATIC. `key_config`, `key_config2` and `key_config3` bind neither
`UILuaCommands.ShortCutActionCtrl` nor `UILuaCommands.ShortCutActionAlt`. The
separate extraction product `key_config(2).csv`
(`xivl-client-data:docs/movement-binding-rows.md`), for which no runtime request
is established, binds the first in rows 94-103 and the second in rows 104-113.
None of the 2671 chunks names either. `LogWidget`, `ActionMenuWidget` and
`common/Desktop.sd.form` markup lists them as consumed commands.

## Consumed lists

STATIC. A widget marks a command handled when it is in the consumed list, which
a non desktop `WidgetBaseClass` widget builds from a fixed list and the entries
of its own form ([consumed list](escape-key-routing.md#who-handles-cancel)).
The fixed list holds none of the commands in the table above.

Of the 1155 markup files, only `common/Desktop.form` and
`common/Desktop.sd.form` name any of them.
`common/Desktop.form` has SHA-256
`c1c55278e57ea5cd557bc14e26fb751ab2bd1d77d637f5e250bd46529186a24e`. No widget
form, template or style adds one to a consumed list.

Of the 2671 chunks, the Desktop connector names the map and menu commands.
`ConsoleIconTrayWidget` also names `ShortCutActionQuestLSMenu`, to send it to
the desktop, and `ActionMenuWidget` also names the two action bar commands,
which it handles.

## Delivery with a window focused

STATIC. The null target route walks the focused root first and the desktop pair
last, and a handled command does not end the walk
([null target route](escape-key-routing.md#null-target-route)).

INFERRED. A press of one of these keys reaches the `DesktopWidget` script
while a game window holds keyboard focus, including the window the command
itself opened. The one unproved link is that nothing earlier on the route takes
the key or stops the walk. Three such places were not traced. They are the form
gate object arm, the raw key handling of a focused control, and the desktop
PreviewKeyDown gate. That gate marks the key event handled while desktop input
`+0x32C` bit `0x20` is clear, and the binding walker then skips a binding
without HandledEventsToo
([ActionMenu keyboard aliases](../resource/sqwt-command-parameter-consumer.md#actionmenu-keyboard-aliases)).
The state of that bit in a live session is UNKNOWN.

The script gates and the map toggle are in
`xivl-client-scripts:docs/desktop-window-shortcut-commands.md`.

## Open items

- A focused text control and these keys.
- The key repeat rate of a live session.
- Saved key values and the `key_config2` profile in a live session.
