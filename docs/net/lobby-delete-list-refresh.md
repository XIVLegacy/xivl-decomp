# Character list after a delete or rename

This page follows a successful character delete from `s2c 0x000E` to the
rebuilt character selection. It also records what follows a successful rename.
The reply layout and cached lists are on
[lobby character operation](lobby-character-operation.md).

## Binary and method

The executable is FINAL FANTASY XIV 1.23b `ffxivgame.exe`, 15996808 bytes,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
PE32 image base `0x00400000`. Addresses are VAs. Ghidra 12.1.4 decompilation
and cross references through the `ghidra` CLI and LLVM objdump disassembly
supplied the instructions. No client ran. Statements are static unless marked
INFERRED.

L is the lobby client and B is the BootupManager.

## After the delete reply

| Step | Site | Effect |
| ---: | --- | --- |
| 1 | `0x0088E540` | stores `0x14D` at B `+0x1BAC` and overwrites the matching screen entry |
| 2 | command 8, `0x006B0C1B` | ends the command and calls `0x00888350` |
| 3 | `0x008881A0` | runs once the success byte and a countdown of `0x32` phase updates are both done. Clears the occupied byte of the slot and hides the `Deleting...` dialog |
| 4 | `0x00888290` | queues phase selector `0x0B`, CharacterDeleteEndPhase |
| 5 | `0x00887F80` | shows row 100229, `has been deleted.` after the name, with one button |
| 6 | `0x00887F30` | on the button, queues command `0x11` and then command `0x23` with the remembered account id |

Command `0x23` (`0x006B161A`) calls `0x004DFB20`, the
[service login](lobby-service-account-list.md#serverbound-0x0003) `c2s 0x0003`,
whose expected reply is `0x000D`. The command then waits for byte B `+0x1C26`.

The client therefore asks for a new character list itself, after the player
accepts the "has been deleted" dialog.

## The reply rebuilds both lists

The `0x000D` parser `0x00DA76B0` erases the lobby roster at L `+0x1D0` before
it appends, when bits 1 to 7 of app `+0x08` are all zero. A continuation chunk
appends.

After the final chunk the callback `0x0088EAD0`:

1. clears the eight occupied bytes,
2. calls `0x0088E870`, which empties the screen list at B `+0x1BF4`, copies the
   new roster into it and marks each slot with a nonempty appearance string,
3. queues command `0x1E` with `{5, 0}`, CharacterSelectionPhase, and
4. sets B `+0x1C26`, which lets command `0x23` finish.

The roster entry that the delete reply left in place is discarded by the new
list. Nothing on this route rebuilds the screen list from the old roster.

A list with no records makes `0x0088E870` raise row 50002. A server with no
characters left still has to send its slot records.

INFERRED: the server does not need to push a list before or after `0x000E`. A
deleted character appears again only if the list requested in step 6 still
holds it.

## Rename

Action 3 patches the name and flag byte of the lobby roster entry and the
matching screen entry ([callback effects](lobby-character-operation.md#callback-effects)).
A successful character rename then calls the login routine `0x0088BB00`
([rename dialog](../input/character-name-entry.md#character-rename-dialog)).
No list request is queued on that route.

A successful retainer rename rebuilds the screen list from the lobby roster.
Its completion callback `0x00889E60` shows row 100196, and the answer handler
`0x00889D00` then calls `0x0088BB00`.

## Not established

- What the client does with a `0x000D` that it did not request.
- What command `0x23` does when the lobby channel is not ready. `0x004DFB20`
  sends nothing then, and no release was traced.
- The meaning of commands `0x11`, `0x28` and `0x29`.
- How a refused service login on this route looks. It takes the general
  [error reply](lobby-reply-error-classification.md) path, and command `0x23`
  does not end on an error substate by itself.
- Retail delivery, timing and drawing.

## Reproduction

```text
ghidra decompile 0x008881A0
ghidra decompile 0x00888290
ghidra decompile 0x00887F80
ghidra decompile 0x00887F30
llvm-objdump -d --start-address=0x6B161A --stop-address=0x6B1680 ffxivgame.exe
ghidra decompile 0x004DFB20
ghidra decompile 0x00DA76B0
ghidra decompile 0x0088EAD0
ghidra decompile 0x0088E870
llvm-objdump -d --start-address=0x889D00 --stop-address=0x889F88 ffxivgame.exe
```
