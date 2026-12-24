# Character select restrictions

This page records how the character select phase turns a character list slot
into restriction flags, what each flag shows and blocks, the world pick
messages, the delete confirmation and the nameday gate. The list record layout
is `xivl-client-structs:manifests/lobby_character_list_projection.json`. The
status panel is on the
[status block](character-select-status-block.md) page.

## Input and method

The input is retail `ffxivgame.exe` 1.23b `2012.09.19.0001`, `15996808`
bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs. The `ghidra` CLI supplied decompilation,
disassembly and cross references, and `config/ffxivgame.vtable_slots.jsonl`
supplied class slots. String rows were decoded from installed English
`xtx/_text_ui` and `xtx/_text_error` sheets. No client ran.

Tiers are STATIC (read from instructions or data), INFERRED (a stated join)
and UNKNOWN.

## Slot flags

STATIC. `0x006AAF50(index)` returns a flag word for the `0x2E0` byte slot. The
slot is a copy of the list record from record `+0x10`, so slot `+9` is record
`+0x19`. The bit tests are at `0x006AAFF4..0x006AB0C2` and use mask bytes
`0x012BDEF0` (1), `0x012BDEF4` (2) and `0x012BDEFC` (8).

| Condition | Flag |
| --- | ---: |
| Slot byte `+9` bit `0x01` | `0x04` |
| Slot byte `+9` bit `0x02` | `0x40` |
| Slot byte `+9` bit `0x08` | `0x100` |
| Slot dword `+4` is zero | `0x08` |
| Appearance string at slot `+0x40` is empty | `0x80`, and `0x10` when `+4` is nonzero |
| Decoded `ClientSelectDataN` `loginFlag` is zero | `0x02` |
| Index is past the last slot | `0x20` only |

The `loginFlag` read is GAM id 102, a `u64`
([`gam_registry.h`](../../include/net/gam_registry.h)), tested at
`0x006AB184..0x006AB18B`. It runs only for a nonempty appearance string.

INFERRED: dword `+4` is zero for an empty slot, since the pick handler takes
the new character route on it.

## Status message

STATIC. `0x00884A70(flags)` stores a text row at phase `+0x294`, unless bit 7
of the `BootupManager` byte `+0x1CA0` is set. The first match wins.

| Flag | Row | English text |
| ---: | ---: | --- |
| `0x04` | 100130 | The option associated with this character has expired. To reactivate it, access the Option List from the FINAL FANTASY XIV Service Account page. |
| `0x40` | 100133 | The character name must be changed. |
| `0x02` | 100283 | A display error occurred, but your character data has been saved. Enter the game to remedy this issue. |
| `0x10` | 100299 | Unable to connect to World server. |

With none of them the stored row is 0. The status writer `0x00884CB0` hides the
detail elements when the flags have any bit of `0x3A` (`0x02`, `0x08`, `0x10`
or `0x20`).

## Pick and login

STATIC. `CharacterSelectionPhase` slot 20 `0x0088C4C0` handles a row pick. When
world selection is not skipped (`BootupManager` `+0x41E8` is nonzero) and bit 5
of `BootupManager` byte `+0x1CA0` is clear, a row with flag `0x04` or `0x10` takes no
pick. When world selection is skipped this handler does not test the flags.

STATIC. The completion handler `0x0088BD50` (slot 8) reads the flags of an
occupied slot before login. With `0x40` it opens the
[rename dialog](../input/character-name-entry.md#character-rename-dialog) with
the slot name at `+0x10` through `0x008D9ED0`, and does not call the login
routine `0x0088BB00`. When bit 5 of `BootupManager` byte `+0x1CA0` is set, it queues
another command for an occupied slot and returns before this test.

`0x008837C0` shows an element when any slot has flag `0x100`. The element and
the meaning of record bit `0x08` are UNKNOWN.

## World pick messages

The mask tests and row ids are under
[world rows](../input/sqwt-creation-menu-pointer.md#world-rows). The rows read
as follows, in test order, for byte `+3` of the `0x50` byte world record.

| Bit | Row | English text |
| ---: | ---: | --- |
| `0x02` | 100136 | Unable to select World due to high population. |
| `0x01` | 100137 | Unable to establish connection to World. A Lodestone pointer follows. |
| `0x04` | 100138 | Unable to select World due to ongoing maintenance. A Lodestone pointer follows. |

STATIC. In `0x0088C4C0`, a pick of an empty slot while world selection is not
skipped calls `0x0088C7D0` on the world vector. When the vector is absent or
empty it raises error `0xC353` (50003) at `0x0088C6DD` through `0x008D5C50`.
`_text_error` row 50003 reads `Unable to access the World list.` followed by a
pointer to the official site.

## Delete confirmation

STATIC. `CharacterDeletePhase` slot 21 `0x00888D00` acts on a row pick only
when the byte at `+0x3DB4` plus the slot index is nonzero (INFERRED: the slot
is occupied). It does not test the flags above.

`0x00889070` builds one dialog with two buttons: message row 100227 (deleted
characters cannot be retrieved, confirm deletion of the named character),
first button row 100213 `Delete`, second button row 100212 `Cancel`. The answer
callback `0x00888DA0` queues bootup command `0x1E` with value 9 for result 0
and with value 8 for any other result. INFERRED: result 0 is the first button,
as in the rename Yes or No dialog. Neither function asks for the name to be
typed again. Value 9 selects CharacterDeleteConfirmPhase, not the end phase
([selector table](../net/lobby-make-delete-refusal.md#the-deleteend-message)).
After a successful delete, `CharacterDeleteEndPhase` slot 6 `0x00887F80` shows
row 100229, the name followed by `has been deleted.`

## Nameday and guardian gate

STATIC. `0x00864CF0`, called from the `BirthdayPhase` forward route, reads
three draft bytes:

1. If `+0x7B` or `+0x7C` is zero it shows row 100270, `Sun of nameday not
   selected.`
2. Otherwise, if `+0x7A` is zero it shows row 100271, `Guardian not selected.`

INFERRED: `+0x7A` is the guardian and `+0x7B` and `+0x7C` are the nameday
parts. Which of the two is the moon is UNKNOWN.
