# Saved key text and slot substitution

The retail client keeps the player's key changes in one game store string and
resolves it against the `[@name=default]` slots of the `key_config` sheet while
it builds the binding document. This page records the text format, how a group
reads its tokens, how a value replaces a default, what the save path writes and
what stays open. No client ran and nothing here is a live observation.

## Input and method

Retail `ffxivgame.exe` 1.23b (`2012.09.19.0001`), `15996808` bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs. Ghidra CLI decompilation and disassembly gave
the control flow, and the literals were read from the PE file bytes through
the section table. Tiers are STATIC (instructions or data), INFERRED and
UNKNOWN. Related pages are the
[movement command origin](player-movement-command-origin.md#configuration-text-and-substitutions),
the [sheet selector and reselect](escape-key-routing.md#sheet-selector) and the
client structs
[user config store](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/user-config-store-contract.md).

## Literals

STATIC. The scan and replace code compare against these strings.

| VA | Bytes | Use |
|---|---|---|
| `0x00FC3A48`, `0x00FC3A58` | `"[@` (quote, bracket, at) | Token opening |
| `0x00FC3A4C`, `0x00FC3A5C` | `=` | Name and value separator |
| `0x00FC3A50`, `0x00FC3A60` | `]"` (bracket, quote) | Token closing |
| `0x00FC3A54`, `0x00FC3A64` | `$` | Name marker |
| `0x00FC3944` | `"[@@]"` (six bytes) | Group marker |
| `0x00FC3A68`, `0x00FC3A6C`, `0x00FC3A70` | Three save path pieces, the token opening, `=` and the closing | Writer |

The quote characters belong to the token. A generated attribute reads
`Key="[@KeyMainMenu1$=Home]"`, so the quote before the bracket is the attribute
quote, and the same quoted form is what a saved text must hold.

## Where the text lives

STATIC. `0x00682A20` reads the string through `0x00443E70` with indices
`[2,8]` on the game store receiver, the record named `keyconfig` (Lua group 3
key 9), as the
[user config store contract](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/user-config-store-contract.md)
lists it. It is a string record with an empty default.

## Reading a group

STATIC. For group `j`, `0x00682A20` finds the start of the text, runs the scan
`0x006822E0` over it and then replaces tokens in the generated document.

- Start. `j = 0` starts at offset 0. For `j > 0` the loop at
  `0x00682B14..0x00682B9C` finds the group marker from the previous position
  `j` times and steps over its six bytes each time. When a marker is missing
  the start is the end of the text, so the group is empty.
- Scan `0x006822E0`. It finds the token opening from position 0 (`0x006823D0`).
  When the byte three after the opening is `@` the scan stops
  (`0x006823F3..0x006823FB`), which ends the group at the next marker. It finds
  `=` from that byte (`0x00682406..0x0068240C`), takes the name as the text in
  between (`0x0068242F`), finds the closing from the byte after `=`
  (`0x0068248B`) and takes the value as the text in between (`0x006824FC`). A
  token with no `=` or no closing is skipped. Every path resumes the search
  for the next opening from the first byte of the name (`0x00682830..0x0068284A`).
- Name key. When the name holds a `$` anywhere (`0x006824A0`, a last-position
  search of the one byte), its last character is erased (`0x006824BD..0x006824E0`).
  A name with no `$` is used as written. Names compare as exact strings in a
  `std::map` per group (`0x01340FC8 + 12 * j`).
- Default pass. `0x00682930` clears the map for a profile other than 1 (profile 1
  fills only an empty map) and runs the scan over the generated text with the
  insert flag. A name the map holds is replaced and a new name is inserted
  (`0x00682703..0x006827CE`), so the last token of a name in the generated text
  sets its default.
  When `0x00682A20` receives param_4 0 and param_5 1 it first makes an extra
  `0x00682930` call with insert flag 1 and replace flag 0, before the call
  described here.
- Saved pass. `0x00682A20` then runs the scan over the saved text with both flags
  clear (`FUN_006822E0(j, text, 0, 0)`). A name the map holds takes the saved
  value (`0x00682587..0x006826DE`, erase then insert) and a name it does not
  hold is ignored (`0x0068270B` tests the insert flag).
- Replacement `0x006814B0`, run when the caller's replacement flag is set. It
  finds each opening, takes the name to `=`, drops a `$` the same way and
  replaces the span from the bracket to the closing bracket with the map value
  (`0x00681583..0x00681710`). The quotes stay, so a value lands as `Key="Home"`.
  There is no attribute escaping.

## Duplicate keys

STATIC. For a found name with a nonempty value, `0x006825E6` calls
`0x00681AD0` before the entry is replaced. The call sits in the found-name
branch and no test of the insert flag precedes it, so the default pass reaches it
too for a name the generated text repeats, and the saved pass reaches it for
every token whose name the map holds. It walks the group map and parses
each other entry's value with `0x00946CD0` into a key code and three modifier
flags. For the first entry whose code equals the new value's, and either the
modifier flags match or one of the two names has no `$` (the set at
`0x01340FE0` holds the names without `$`, filled by `0x00686210` in the default
pass), it assigns an empty string to that entry's value (`0x00681C11`).
A token read from a text therefore steals a key from the first other holder in
name order, so the final map can differ from the plain token values.

## What the save path writes

STATIC. `KeyConfig.Save` reaches `0x006819C0`
([command contract](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/keyconfig-save-command-contract.md)).
For `j = 0` and `1` it calls `0x006817F0`, which walks every entry of the map
in name order and appends the token opening, the entry's name (the key, with
its `$` already removed), `=`, the entry's value and the closing, then appends
a group marker (`0x00681878..0x00681910`). A nonempty result goes to the
string setter `0x00443E00` with `[2,8]`, and the two documents are generated,
replaced from the map and parsed again (`0x006819C0`, loop over `0x0054F340`,
`0x006814B0` and `0x0054CAF0`). The text a retail save writes therefore holds
every name of both groups, including entries cleared by a steal. Whether a read
of that text ends with the map it was written from is not established, because
a token's value can equal the value of an entry that a later token has yet to
replace and the step clears at that moment.

## Group index

STATIC. `0x00553340` stores a group list at `P + 0x5C + 12 * P[0x78]` and
advances `P[0x78]` by one and the range vector position by two at
`0x00553A8C` and `0x00553A90` for each pair of the enabled-row range vector. The
generator `0x0054F340` selects the same list by `j`. So group `j` is the `j`th
pair of that vector. The
[first window alias defaults](player-movement-command-origin.md#first-window-alias-defaults-and-readiness)
and the [main menu route](../script/main-menu-command-route.md#decide-and-chat-input)
place the first pair, rows 1 to 262, in group 0.

## When it runs

STATIC. A character game file load calls the store listener with group -1 and
key -1, which rereads the profile and parses the sheets again
([reselect](escape-key-routing.md#reselect)). The Lua string setter calls the
listener with its own group, and the listener acts only for group -1 or 0, so a
write to `keyconfig` alone does not parse again. `KeyConfig.Save` parses again
as described above.

## Open

- UNKNOWN. How the vector at `ExcelSheet + 0x44` is filled. The pairs of the
  enable resources of `key_config` are `(1, 262)` and `(1001, 48)`
  ([movement binding rows](https://github.com/XIVLegacy/xivl-client-data/blob/main/docs/movement-binding-rows.md)),
  and the group assignment of the second pair rests on the vector holding them
  in file order.
- UNKNOWN. Which control writes a changed value into the map before a save, and
  whether the stored text is ever written by another path.
- UNKNOWN. The key name table at `0x012E2D68` (90 pairs) decides code equality
  for the duplicate step. Names that share a code, such as `Return` and
  `Enter`, are one key there.
- UNKNOWN. Whether a missing character game file calls the listener.
