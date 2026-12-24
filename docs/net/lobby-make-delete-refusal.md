# Lobby refusal of character make or delete

This page records what happens to the pending boot command when the lobby
answers a character make (action 2) or delete (action 4) with `s2c 0x0002`.
The error callback and its rows are on
[lobby reply errors](lobby-reply-error-classification.md). The success reply is
on [lobby character operation](lobby-character-operation.md).

## Binary and method

The executable is FINAL FANTASY XIV 1.23b `ffxivgame.exe`, 15996808 bytes,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
PE32 image base `0x00400000`. Addresses are VAs. Ghidra 12.1.4 decompilation
and cross references through the `ghidra` CLI and LLVM objdump disassembly
supplied the instructions. Tables were read from the PE. No client ran.
Statements are static unless marked INFERRED.

B is the BootupManager.

## The two command arms

Delete is boot command 8 and make is boot command `0x0C`. The table at
`0x006B25EC`, indexed by command minus 1, selects `0x006B0BD9` and
`0x006B0EF5`. Both arms read the substate at B `+0x1BAC`.

| Substate | Delete | Make |
| --- | --- | --- |
| 0 | calls `0x004DFCD0` and adds 1 | calls `0x004DFBA0` and adds 1 |
| `0x14D` | ends the command and calls its callback | ends the command and calls its callback when nonnull |
| any other | exits (`0x006B0C1B..0x006B0C20`) | exits (`0x006B0F37..0x006B0F3C`) |

The error callback `0x0088E5E0` stores `0x1BC`, which is "any other". Neither
arm reads the code at B `+0x1BB0`.

## A pending command blocks the queue

The current command id is at B `+0x78`. The update takes a queued command only
while that dword is zero (`0x006B0296..0x006B029B`). Commands queued behind a
pending make or delete therefore do not run.

`0x006AE6D0` can save a pending command and run another in its place. Its one
direct caller, `0x0088656C`, is in the title screen `Button_Start` handler
`0x008864D0` ([phase owners](../resource/bootup-phase-owners.md)), which is not
on screen during a make or delete.

## Codes that raise no dialog

For `errorCode` 1002 to 1006 and 3035 the callback raises no dialog. The same
is true for `textId` 13002 with `errorCode` 1007, which only stores `status`
for the [login queue](lobby-login-queue.md). Only game login command `0x26`
reads that value.

In these cases the command stays pending at substate `0x1BC`. The handlers on
this path show no text and release nothing. The reply handler `0x00DAD8F0`
acts only while the operation state is 2, and the error reply moves it on, so
a later reply does not reach this operation through that handler.

### What is left on screen

For delete, the pending command belongs to `CharacterDeletingPhase`. Its slot 6
`0x00888360` queues a dialog with no buttons, row 100228 `Deleting...`, and
then command 8. The dialog is hidden by `0x008881A0`, which returns early until
the byte at phase `+0x371` is set. The success callback `0x00888350` sets that
byte. `0x00888280` also sets it, but no direct call or stored pointer to that
routine was found. INFERRED: `Deleting...` stays drawn with no control.

For make, the accept handler `0x00865980` sets the DecisionPhase latch at
`+0x218`, hides the phase and then queues command `0x0C` (`0x00865A91`).
INFERRED: the confirmation window is gone and does not return.

## Codes that raise a dialog

The closed dialog returns its row to `0x006B2710`. Every arm except the one
for rows 15000 to 15002 clears B `+0x78`, `+0x1BAC` and `+0x1BB0` and calls
`0x006AC890`, which erases every queued command. The make or delete is dropped.
Substate zero is not reached again for it, so the request is not sent again.

| Row of the dialog | Where the client goes |
| --- | --- |
| 13000 to 13003, 13006 to 13011 | TitlePhase |
| 13004, 13005 | NamePhase, for delete as well as make |
| 11002, 12001, 13100, 13101 and other rows | the arms that call `0x004D71F0`, see [dialog result destinations](lobby-reply-error-classification.md#dialog-result-destinations) |
| 15000 to 15002 | nowhere |

Rows 15000 to 15002 take the arm at `0x006B2830`
(`0x006B27F7..0x006B2803`), which returns without clearing anything. The dialog
closes and the command stays pending, as for a suppressed code.

The row is not always the `textId`. `textId` 13001, 13009, 13010 and 13011
with `errorCode` 5003 or 1012 raise rows 13100 or 13101.

## The DeleteEnd message

The "has been deleted" row 100229 is shown by `CharacterDeleteEndPhase` slot 6
`0x00887F80`. It is not reached after a refusal.

The delete answer value 9 does not select that phase. The phase switch table at
`0x006B0098` maps these selectors:

| Selector | Constructor | Phase |
| ---: | --- | --- |
| 8 | `0x00888AE0` | CharacterDeletePhase |
| 9 | `0x00888510` | CharacterDeleteConfirmPhase |
| `0x0A` | `0x00888080` | CharacterDeletingPhase |
| `0x0B` | `0x00887E10` | CharacterDeleteEndPhase |

Selector `0x0B` is queued by CharacterDeletingPhase update `0x00888290` in its
state 3. The phase enters that state through `0x008881A0`, which needs the
success byte described above. See
[the success route](lobby-delete-list-refresh.md).

## Not established

- Whether another source can raise a dialog while a refused command is pending.
  A dialog result other than 15000 to 15002 would clear it.
- Whether any global input leaves either stuck screen.
- What a closed lobby connection raises when no operation is pending.
- Every writer of B `+0x78`. Those traced are the command arms, the phase
  command preemption above, the dialog result handler, `0x006AD530` at
  `0x006AE409` from command `0x27`, `0x006ACFE0` from command `0x29` and
  `0x006A8D70`, for which no direct call or stored pointer was found.
- Whether a `textId` with no `xtx/_text_error` row draws a dialog that can be
  closed. Without a result, `0x006B2710` does not run. The
  [dialog queue](lobby-dial-refusal-and-error-text-suffix.md) has a fallback
  for unavailable rows that was not traced to the screen.
- What NamePhase shows when a delete refusal leads to it.
- What is drawn on a retail client.

## Reproduction

```text
llvm-objdump -d --start-address=0x6B0280 --stop-address=0x6B0700 ffxivgame.exe
llvm-objdump -d --start-address=0x6B0BD9 --stop-address=0x6B0F70 ffxivgame.exe
llvm-objdump -d --start-address=0x6B2710 --stop-address=0x6B2835 ffxivgame.exe
ghidra decompile 0x006AC890
ghidra decompile 0x006AE6D0
ghidra decompile 0x00888360
ghidra decompile 0x00888290
ghidra decompile 0x008881A0
llvm-objdump -d --start-address=0x888350 --stop-address=0x888360 ffxivgame.exe
llvm-objdump -d --start-address=0x865980 --stop-address=0x865B9A ffxivgame.exe
llvm-objdump -d --start-address=0x6AF82D --stop-address=0x6AF970 ffxivgame.exe
llvm-objdump -d --start-address=0x6AE3A2 --stop-address=0x6AE418 ffxivgame.exe
llvm-objdump -d --start-address=0x6B18A9 --stop-address=0x6B18FB ffxivgame.exe
llvm-objdump -d --start-address=0x6A8D70 --stop-address=0x6A8D82 ffxivgame.exe
ghidra x-ref to 0x006AD530
```

Read the command table at `0x006B25EC`, the selector table at `0x006B0098` and
the phase classes in `config/ffxivgame.vtable_slots.jsonl`.
