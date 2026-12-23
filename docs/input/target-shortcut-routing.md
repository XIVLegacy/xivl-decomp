# Target shortcut key routing

This page records which keys of the default sheet issue the self, party, nearest,
last attacker and facing commands, and what on the native route and in markup
names them. No client ran and nothing here is a live observation.

## Input and method

Retail build `2012.09.19.0001`. The executable is identified in
[Escape routing](escape-key-routing.md#input-and-method). Sheet rows are from
`key_config`, identified in
`xivl-client-data:docs/movement-binding-rows.md`, read in binding column
`Layout0`. The 1155 decoded `client/sqwt` SQEX files and the 2671 decoded Lua
chunks were recovered as in Escape routing. Name searches over the executable
read its bytes as single byte and UTF-16LE text.

Tiers are STATIC (instructions or data, bytecode listings included), INFERRED
and UNKNOWN.

## Default keys

STATIC. The command names omit `UILuaCommands.`. A `$` slot takes a saved value
in place of its default
([substitutions](player-movement-command-origin.md#configuration-text-and-substitutions)).
The second row of each pair has an empty default.

| Rows | Command | Default of the first row |
| --- | --- | --- |
| 89-90 | `FaceTarget` | `H` |
| 91-92 | `TargetMyPlayer` | `F1` |
| 93-106 | `PartyTarget1` to `PartyTarget7`, one pair each | `F2` to `F8` |
| 107-108 | `TargetLastAttacker` | `F9` |
| 109-110 | `NearestEnemy` | `F10` |
| 111-112 | `NearestPC` | `F11` |
| 113-114 | `NearestNPC` | `F12` |

Rows 93-106 hold 1 in column 9 and the member number 1 to 7 in column 10.
`key_config` binds no key to `PartyTargetPrev` or `PartyTargetNext`.
[Sheet selector](escape-key-routing.md#sheet-selector) records that
`key_config` is the sheet of the default input mode.

Column 6 is false on rows 89-114, so none of these bindings repeats while its
key is held ([held keys](window-shortcut-routing.md#held-keys)).

## Native names

STATIC. The executable holds none of the strings `TargetMyPlayer`,
`PartyTarget1` through `PartyTarget7`, `PartyTargetPrev`, `PartyTargetNext`,
`TargetLastAttacker`, `NearestEnemy`, `NearestPC`, `NearestNPC` and
`FaceTarget`. No native element therefore compares a command object built from
one of these literals. A computed name is not excluded.

## Consumed lists and scripts

STATIC. A widget marks a command handled when it is in the consumed list
([consumed list](escape-key-routing.md#who-handles-cancel)). The fixed list of
non desktop widgets holds none of these commands. Of the 1155 markup files, only
`common/Desktop.form` and `common/Desktop.sd.form` name any of them as a
command. The `DesktopWindow` of `common/Desktop.form`, SHA-256
`c1c55278e57ea5cd557bc14e26fb751ab2bd1d77d637f5e250bd46529186a24e`, lists the
fifteen names above. `common/Desktop.sd.form`, SHA-256
`341bf18ad77197bf3dc632820f598bc8fa2d247197cf4d5199ea0626e65047b9`, lists only
`PartyTargetPrev` and `PartyTargetNext`. The desktop runs its script
subscriptions before it marks a listed command handled, so the shorter list
does not keep a command from the script.

The key configuration lists `configkey4.sml`, `configkeyTarget.sml` and
`configkeyinfo.sml` name only the substitution slots of the sheet.

Of the 2671 chunks, only the Desktop connector names these commands.

## Delivery

STATIC. The null target route walks the focused root first and the desktop pair
last, and a handled command does not end the walk
([null target route](escape-key-routing.md#null-target-route)).

INFERRED. A press of one of these keys reaches the `DesktopWidget` script in
ordinary play. Two links are unproved:

- Keyboard focus is not null in ordinary play. With it null nothing is routed.
  The reading that ordinary play leaves focus on the desktop is INFERRED in
  [Desktop](escape-key-routing.md#desktop).
- Nothing earlier on the route takes the key or stops the walk. The untraced
  places are those of
  [window shortcut delivery](window-shortcut-routing.md#delivery-with-a-window-focused).

What the script does with each command is in
`xivl-client-scripts:docs/desktop-target-shortcut-commands.md`. Which player
inputs send a record is on
[movement and target input](movement-and-target-input.md).

## Open items

- A focused text control and these keys.
- Saved key values and the `key_config2` profile in a live session.
- The writer of the identity `_getLastAttacker` reads. A linear disassembly of
  the code section lists many stores at displacement `0x134`. None was tied to
  the world object holding the identity. Not every receiver was traced, and
  computed addresses and block copies are not covered.
