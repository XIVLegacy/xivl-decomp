# Ferry kick crash on the recomp build

This page records a crash. It is not a retail behavior. A GM-triggered ferry
scene on a local server killed the recomp client at the event kick `0x012F`,
with and without the actor bind that the server tried before the kick. The
label for the result is "runtime-confirmed, recomp build".

## Build identity

| Item | Value |
|---|---|
| Executable recompiled | `ffxivgame.exe`, 15996808 bytes |
| Executable SHA-256 | `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9` |
| Recomp build commit | `77f6df6` in the `ffxiv-123b-macOS` repository |
| Instruments | the client net log and the macOS crash report of each run |

## Procedure

For each run the character was moved with a GM command to zone 230 at
`-812.644, 8.0, 234.744`, next to the ferry dock. A second GM command then
started the ferry scene. The server answered with a notice event `0x0130`, the
client replied `0x012E`, and the server sent a `0x016B` followed by the kick
`0x012F` of the event named `ferryTravel`.

Four server variants were run. The variants changed only the actor bind that
precedes the kick, which instantiates a scene director actor in s2c `0x00CC`
with class path `DftSrt`.

| Variant | Bind before the kick |
|---|---|
| Unmodified | director with no parameters |
| No bind | none |
| Full bind | director with the string `/Quest/Scenario/DefaultTalk/DftSrt` and five false values |
| Early bind | the full bind sent in an earlier packet batch, the kick one round later |

## Observed

- All four runs ended the client process with `EXC_BAD_ACCESS`, signal
  `SIGBUS`, `KERN_PROTECTION_FAILURE` at address `0x0000020000000000`.
- The crashing thread had the same first ten recomp frames in all four runs:
  `f_00895d20`, `f_006ee680`, `f_0089d230`, `f_00794250`, `f_005836d0`,
  `f_00578970`, `f_004da680`, `f_004b3c50`, `f_004014b0`, `f_00403640`.
  These names are guest function addresses in the recompiled image, which
  match client VAs.
- The last inbound packet before the crash in each run was the `0x012F` kick
  of 112 bytes. The no-bind run never received a `0x00CC` for the director. The
  other three did.
- The crash came after the kick arrived, within the same second in the net log.

## Interpretation and limits

The bind payload was not the cause. The fault is identical when no director is
bound, when the director has no parameters and when it has a full parameter
list.

The crash may be a recomp limit, a retail client fault with a state the server
does not provide, or a server omission. This test cannot tell them apart.

There is no retail scene director `0x00CC` to compare. The retained
[airship boarding evidence](https://github.com/XIVLegacy/xivl-captures/blob/49e41749e693c6ed06b29b4694b4ddc3baad42a2/docs/airship-boarding-evidence.md)
finds four `PopulaceFlyingShip` NPC creations among 831 `0x00CC` records and
no `DftSrt` or `ferryTravel` string, no airship event, function or argument
identifier in the `0x0130` fields, and no airship scene name in `0x00CE`. So no
retail packet order exists here for the bind, the notice and the kick. The
director bind used by the local server is an authored choice, not retail
evidence.

Not tested: a client that never received the notice event, a kick with other
parameters, other ferry or airship zones, and a retail client.

## Cause in the client code

Label: STATIC. Binary `ffxivgame.exe`, SHA-256 above, image base
`0x00400000`, VAs. Tool: `ghidra disasm` on the analyzed program. Only
addresses and mnemonics are recorded.

- `0x006ee680` compares the kick type byte `[EBP]` with the type table at
  `0x012c3f7a`, bytes `01 02 03 04 05 32 33 34`. For the byte `05`, at
  `0x012c3f7e`, it calls `0x009da6cc` with the argument `0x012bf9c8`. When
  that returns zero it executes `LEA ECX,[EDI+0x118]` and `CALL 0x0071ca50`
  at `0x006ee8ac`, the non-director owner path. When it returns nonzero the
  call uses `[EDI+0x60]` instead. In this page's
  scene the owner is not a director.
- `0x0071ca50` walks the vector at `ECX+4` to `ECX+8` and calls `0x00445d20`
  on each element plus 4 with the name argument. It returns the matching
  element at `0x0071caaa`, or zero through `XOR EAX,EAX` at `0x0071cab6` when
  the walk ends. The name argument is the kick name, so the walk is a linear
  search of the owner's notice condition vector for a condition of that name.
- `0x006ee8e9` through `0x006ee8f7` pushes that result as the second argument
  and calls `0x00895d20`.
- `0x00895d20` starts `PUSH ESI`, `MOV ESI,[ESP+0xc]`, `MOV EAX,[ESI]`,
  `MOV EDX,[EAX+0x1c]` and ends the sequence with `CALL EDX` at
  `0x00895d2f`. It has no null test. A zero result from `0x0071ca50` makes
  `MOV EAX,[ESI]` read address 0 and the dependent call fault.

The instruction reading explains the crash as an unmatched kick name: the
client has no condition named `ferryTravel` for the attendant when the kick
arrives. The crash reports show the frames `f_00895d20` then `f_006ee680`,
in the order the reading predicts. Which exact load faulted was not checked
against the report registers.

## Live probes of the cause

Label: runtime-confirmed, recomp build. Each run used the same dock position
and ferry command as above.

| Run | Change | Result |
|---|---|---|
| h1 | notice condition `0x016B` sent with priority 0 and blocking 1 for `ferryTravel` | crash report with the same frames, last inbound packet the `0x012F` kick |
| h2 | kick event name `noticeEvent` instead of `ferryTravel` | no crash. The client answered about 170 ms later with an outgoing `0x012D` EventStart for owner `0x4730006F`, event `noticeEvent` |
| h3 | as h1, with the `0x016B` sent one second before the kick | the client log ends at the kick, the probe connection was refused afterwards, no crash report written |
| h4 | as h1, preceded by a type 5 `0x0136` status for `ferryTravel` | the same ending as h3 |

In h2 the name `noticeEvent` is a condition the client already holds for the
attendant, since the attendant's `0x016B` packets at spawn name it. That run
supports the unmatched-name reading. The condition logged in h1, h3 and h4
reached the client as a `0x016B` for owner `0x4730006F` and did not prevent
the crash. Why a condition registered at runtime with `0x016B` is not found by
the search was not explained. The runs h3 and h4 end without a crash report, so
the crash there is inferred from the log ending and the lost probe, not from
a report.

STATIC. A `0x016B` that reaches an actor whose Lua implementation is already
bound is ignored, as
[the binding window](event-message-binding-window.md#slot-behaviour) records.
INFERRED: that is why the condition sent at run time was not found, assuming
the attendant was bound in those runs.
