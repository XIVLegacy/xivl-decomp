# Lobby reply errors and the name confirmation screen

This page follows an `s2c 0x0002` error reply to a character operation and
shows which of its fields the name confirmation screen displays and what the
screen keeps drawn afterwards. The name request side is in
[draft world and registration requests](../input/sqwt-creation-menu-pointer.md#draft-world-and-registration-requests).

## Binary and method

The executable is FINAL FANTASY XIV 1.23b `ffxivgame.exe`, 15996808 bytes,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
PE32 image base `0x00400000`. Addresses are VAs. Ghidra 12.1.4 disassembly and
cross references through the `ghidra` CLI supplied the instructions. LLVM
objdump 21.0.0 decoded the switch arms at `0x0088E78F..0x0088E80C` and the
result arms at `0x006B2793..0x006B27F4`. Direct mapped-PE reads supplied the
table cells and RTTI names. Every statement here is static unless marked
INFERRED or labelled "runtime-confirmed, recomp build".

## Error reply to the operation

The reply handler `0x00DAD8F0` acts while the operation state at `+0x10` is 2.
It sends reply opcode 2 to virtual slot 2 and other opcodes to slot 1.

For `.?AVCharaMakeOperation@LobbyClient@Network@Application@@`, table
`0x01127FD4`, slot 2 is `0x00DAD7B0`. It takes the application bytes at
subpacket `+0x10` and continues only when their first dword equals operation
`+0x0C`. It builds this error record and passes it to virtual `+8` of the
callback object at operation `+0x34`, then sets the state to 4 and returns
zero. For a zero return `0x00DAD8F0` then rewrites state 4 to 3
(`0x00DAD930..0x00DAD944`). The lobby login, service login, character and game
login tables `0x01127FA4`, `0x01127FBC`, `0x01127FD4` and `0x01127FEC` all hold
`0x00DAD7B0` in slot 2.

| Record field | Source in the application bytes |
| --- | --- |
| `errorCode` at `+0x00` | dword at `+0x08` |
| `status` at `+0x04` | dword at `+0x0C` |
| message string | bytes from `+0x14` |
| `textId` at `+0x60` | u16 at `+0x10` |

`0x00DA44E0` and `0x00DA87C0` report a client timeout through the same
callback slot with `textId` 13001 and the string `TIMEOUT`. Their limits are in
[lobby client timing](lobby-client-timing.md).

## Callback classification

The callback object is
`.?AVRaptureLobbyCallback@Bootup@Menu@Main@Application@@`, table `0x01056A4C`,
whose slot 2 is `0x0088E5E0`. Let B be the BootupManager at callback `+0x68`.
The method first stores `0x1BC` at B `+0x1BAC`, then takes the first matching
case.

| Condition | Effect |
| --- | --- |
| `textId` 13002 and `errorCode` 1007 | stores `status` at B `+0x418C`, the [login queue](lobby-login-queue.md) |
| `errorCode` 1002 to 1006, or 3035 | stores `errorCode` at B `+0x1BB0` and raises no dialog |
| `textId` 13001, 13009, 13010 or 13011, `errorCode` 5003 | raises row 13100 |
| Same `textId` values, `errorCode` 1012 | raises row 13101 |
| Same `textId` values, other codes | raises row `textId` with `errorCode`, `status` and the message string |
| `textId` 13002 to 13007 | raises row `textId` with `errorCode` and `status` |
| Any other `textId` | raises row `textId` through `0x006A4340`, with no arguments |

The second case does not read `textId` or `status`. Rows 13100 and 13101 take
no arguments. For the other listed rows, `0x0088E669..0x0088E6D3` builds two
integer arguments through `0x004D3390` and appends `errorCode` and then
`status` to one list through `0x004D50D0`. The 13001 group then appends the
message string, built by `0x004D3AC0` at `0x0088E7C5`. `0x006A43D0` raises the
row with that list.

## Text rows raised for a reply

For `textId` 13004 or 13005 and an `errorCode` outside 1002 to 1006 and 3035,
the callback requests the `_text_error` row named by `textId`. `errorCode`
1007 is included, as its own case requires `textId` 13002. `0x006A43D0` calls
BootupManager virtual `+8`, which selects phase `0x19`, and then submits the
row through `0x004D95F0` to the ErrorDialogManager at `0x00570240`. See
[qualified BootupManager receiver](lobby-dial-refusal-and-error-text-suffix.md#qualified-bootupmanager-receiver).

The dialog result returns to `0x006B2710`. For rows 13002 to 13010, the byte
table at `0x006B2840` selects between two arms in cells `0x006B2838`.

| Rows | Arm | Phase selector passed to `0x006AF200` |
| --- | --- | ---: |
| 13004, 13005 | `0x006B27C5` | `0x15`, NamePhase |
| 13002, 13003, 13006 to 13010 | `0x006B2793` | 1, TitlePhase |

Both arms first clear B `+0x78`, `+0x1BAC`, `+0x1BB0` and `+0x1C98`. The
selector meanings are in
[standard creation phase destinations](../input/sqwt-creation-menu-pointer.md#standard-creation-phase-destinations)
and the
[dial refusal page](lobby-dial-refusal-and-error-text-suffix.md#selector-command-and-busy-flag-consumers).
Rows 13004 and 13005 therefore lead back to name entry. The row texts are
listed in `xivl-client-data:docs/boot-select-and-error-rows.md`.

## Dialog result destinations

`0x006B2710` receives the row of the closed dialog.

| Row | Arm | Effect |
| --- | --- | --- |
| 13000 to 13003, 13006 to 13011 | `0x006B2793` | TitlePhase, selector 1 |
| 13004, 13005 | `0x006B27C5` | NamePhase, selector `0x15` |
| 11002, 12001 | `0x006B2738` | calls `0x0044CB30`, then `0x004D71F0` |
| 15000 to 15002 | `0x006B2830` | returns with no effect |
| every other row, including 13100 and 13101 | `0x006B2805` | calls `0x004D71F0` |

`0x004D71F0` receives B `+0x04` and sets its byte `+0x504`, the latch of the
[Rapture container walk gates](rapture-walk-gate-state.md#byte-0x504). The
container step then returns zero, and the Rapture update `0x004B3C50` returns
that value (`0x004B3DE5`, `0x004B3E42`).

The English `xtx/_text_error` row 13101 reads `A version update is required.
Select Accept and launch FINAL FANTASY XIV again.` and row 13100 reads
`The lobby server connection has encountered an error.`. The resource files
are recorded in `xivl-client-data:docs/boot-select-and-error-rows.md`.

INFERRED. The client ends after either dialog is accepted. So `errorCode` 1012
with `textId` 13001, 13009, 13010 or 13011 asks for a relaunch, and
`errorCode` 5003 with the same values also ends the client.

## Name confirmation result

The name request is BootupManager update command 10. Its arm `0x006B0C90`
reads the update receiver S at B `+0x34`. Substate `0x1BC` at S `+0x1B78`,
which is B `+0x1BAC`, calls the request's stored callback at data `+0x64` with
the dword at S `+0x1B7C`, which is B `+0x1BB0`, ORed with `0x80000000`.
Substate `0x14D` calls it with zero.

Two name callbacks are registered for this request: `0x00866640`, from
`0x0086A220` and `0x00868DD0`, and `0x00889E60`, from `0x00889DE3`. On a
negative result each shows row 100275 (`0x187B3`) of `xtx/_text_ui` with the
low 31 bits of the result. The English row reads
`That name is not available. (Error Code: n)`. `0x00866640` shows nothing when
those bits are zero.

An error reply with `errorCode` 1002 to 1006 or 3035 therefore produces row
100275 with that code. The callback requests no `_text_error` row for it, and
its `textId` and `status` are not displayed.

For another code the callback stores substate `0x1BC` without writing B
`+0x1BB0`. The update clears that dword at `0x006B2593` when a command ends.
INFERRED: the name callback then receives only bit 31, so `0x00866640` shows
nothing beyond the requested `_text_error` row, while `0x00889E60` also shows
row 100275 with zero.

The name request function `0x00866500` also rejects a bad length locally with
`xtx/_text_ui` rows 100465 and 100466.

## What a rejection leaves drawn

For `textId` 13004 or 13005 and an `errorCode` outside 1002 to 1006 and 3035,
accepting the dialog runs `0x006B2710`. Its arm at `0x006B27C5` calls
`0x006AC890`, then `0x006AA250`, then `0x006AF200(0x15, 0)`.

`0x006AA250` is a hide routine over the BootupManager's forms. At
`0x006AA27C..0x006AA286` it loads B `+0x1BA8` and, when nonnull, calls the
Hide helper `0x006A4DB0` on it. That pointer is the
[BootupBg form](../resource/character-select-status-block.md#bootup-background).

The NamePhase arm of `0x006AF200`, `0x006AFE6D..0x006AFF06`, does not read
B `+0x1BA8` and does not call the BootupBg constructor `0x008838A0`. The
constructor's callers are `0x006AF2BE` (selector 3), `0x006AF4C6` (in the
selector 1 arm, when B `+0x1BA8` is null) and `0x006B23EE`.

INFERRED: BootupBg stays hidden on the return to name entry.

For an `errorCode` of 1002 to 1006 or 3035 the callback raises no dialog, so
this handler does not run for the reply.

### Recompiled build observation

The label for this result is "runtime-confirmed, recomp build", with the build
described in [recomp-observed pilot](recomp-observed-pilot.md#build-identity).
It is not retail-captured evidence. A local server answered a name
confirmation with `s2c 0x0002`.

| `textId` | `errorCode` | Dialog | Name screen after closing it |
| ---: | ---: | --- | --- |
| 13004 | 13004 | Row 13004 with the code and status 0 | The light background around the scene is black |
| 13004 | 1 | Row 13004 with the code and status 0 | The light background around the scene is black |
| 13004 | 1003 | Row 100275 of `xtx/_text_ui` | Unchanged |
| 13005 | 1003 | Row 100275 of `xtx/_text_ui` | Unchanged |

In the 13004 case the location step reached from that name screen also had the
black background. Leaving to the title screen and entering again drew it.

## Not established

- Delivery and timing on a retail client, including what is drawn behind a
  requested error dialog on a retail client.
- Whether a later Show of BootupBg runs on this route. The one Show found is
  [boot command 0x35](../resource/character-select-status-block.md#the-one-show),
  queued by lobby callback slot 3.
- Whether another writer of B `+0x1BB0` can run while the name command is
  pending.
- The handling of the parsed fields by callbacks other than
  `RaptureLobbyCallback`.

## Reproduction

```text
ghidra disasm 0x00DAD8F0 -n 40
ghidra disasm 0x00DAD7B0 -n 90
ghidra disasm 0x0088E5E0 -n 180
llvm-objdump -d --start-address=0x88E78F --stop-address=0x88E80E ffxivgame.exe
ghidra disasm 0x004D3390 -n 40
ghidra disasm 0x006A43D0 -n 20
ghidra disasm 0x006B2710 -n 30
llvm-objdump -d --start-address=0x6B2793 --stop-address=0x6B27F7 ffxivgame.exe
ghidra disasm 0x006B2738 -n 14
ghidra disasm 0x006B276A -n 75
ghidra disasm 0x004D71F0 -n 5
ghidra disasm 0x006B0C90 -n 40
ghidra disasm 0x006B0DDE -n 12
ghidra disasm 0x00866640 -n 80
ghidra disasm 0x00889E60 -n 60
ghidra x-ref to 0x00866640
ghidra x-ref to 0x00889E60
ghidra disasm 0x006AA250 -n 60
ghidra disasm 0x006A4DB0 -n 12
ghidra x-ref to 0x008838A0
llvm-objdump -d --start-address=0x6AF200 --stop-address=0x6AF500 ffxivgame.exe
llvm-objdump -d --start-address=0x6AFE6D --stop-address=0x6AFF0B ffxivgame.exe
```

Read the callback switch tables at `0x0088E858` and `0x0088E84C`, the result
tables at `0x006B2840` and `0x006B2838`, the two virtual tables named above,
command cell `0x006B2610` and the `0x006AF200` selector table at
`0x006B0098`.
