# JobQuestComplete receiver and staged presentation

`JobQuestCompleteTripleReceiver` turns map opcode `0x01A2` into three timed
script callbacks on a quest actor. It lets the server complete a job quest
with no NPC interaction.

Facts below come from retail 1.23b `ffxivgame.exe`, size `15996808`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs. The listings were read with Ghidra and the
zword analyzer. Script facts name `xivl-client-scripts` sources.

## Opcode route

| Step | Locator | Observation |
| --- | --- | --- |
| Dispatcher | `0x004DC690` | `0x01A2` takes the [element-routed arm](../net/receive-dispatch-ranges.md#element-routed-opcodes), CharaElement slot 9 at `0x0058CCA0` |
| Element gate | `0x0058CCE5..0x0058CD5D` | When `0x004D8830` returns zero, `0x01A2` is out of range of the reduced switch and is not handled |
| Case selection | `0x0058D330..0x0058D345` | Index `0x01A2 - 0x0135`, byte table `0x0058D994` value `0x14`, dword table `0x0058D930` |
| Case arm | `0x0058D612..0x0058D61C` | Passes the packet view plus `0x10` through thunk `0x00575210` |
| Thunk | `0x00575210` | Calls slot `+0x138` of the bound actor implementation |
| LuaActorImpl slot 78 | cell `0x00FDFC64`, target `0x0076C690` | Builds the receiver with `0x0089D270` and calls `0x00785BF0` |

## Body

The constructor copies 24 bytes from the application body to receiver
`+0x08..+0x1F`. The presenter constructor `0x006DDA90` reads these fields.

| Body offset | Type | Use |
| ---: | --- | --- |
| `+0x00` | u32 | Actor reference, resolved and cast to `QuestBase` |
| `+0x04` | i32 | `a`, third-step argument |
| `+0x08` | i8 | `b`, third-step argument |
| `+0x09..+0x10` | 8 x i8 | Item arguments |
| `+0x11..+0x17` | 7 bytes | Copied, not read by the presenter |

INFERRED: the actor reference is the full static actor id of the quest, not
the bare quest number.

## Receiver and presenter

Slot 5 `0x0089E520` calls `0x006F9520` with receiver `+0x08`. That function
allocates one `0x24`-byte presenter and stores it at `+0x110` of the player
object. It cancels and frees a previous presenter first. The presenter is one
state machine and is not an array of completion records.

MyPlayer slot 4 `0x0070A350` calls the ticker `0x00709EB0` while `+0x110` is
set, and frees the presenter when the ticker returns true. The ticker switches
on presenter `+0x0C` through the table at `0x00709EE4`. Time is read with
`0x009D5725`, which returns whole seconds.

| State | Handler | Wait | Action | Next |
| ---: | --- | --- | --- | ---: |
| 0 | `0x006DDB30` | Quest actor resolves and byte `+0x7D` from `0x00CC72A0` is set | Record the time | 1 |
| 1 | `0x006F7FA0` | 1 second | `_onJobQuestCompleteFirst()` | 2 |
| 2 | `0x006F80D0` | 8 seconds | `_onJobQuestCompleteSecond()` | 3 |
| 3 | `0x007037E0` | 6 seconds | `_onJobQuestCompleteThird(a, b, i1..i8)` | 4 |
| 4 | none | none | Ticker returns true | freed |

Each wait is measured from the previous step. A zero item byte is pushed as
nil.

## Cancellation

`0x006F7CD0` calls the cancel callbacks for the steps that have not run.

| State | Cancel callbacks |
| ---: | --- |
| 0 | none |
| 1 | `_onCancelJobQuestCompleteFirst`, `Second`, `Third` |
| 2 | `Second`, `Third` |
| 3 | `Third` |

A replacing `0x01A2` takes this path. MyPlayer slot 5 `0x00706A50` sets state 4
before the call, so its teardown runs no cancel callback.

A warp of the local player also takes it. The pre warp gate `0x008A4410`
calls `0x006F94D0`, which runs `0x006F7CD0`, frees the presenter and clears
`+0x110` before it looks at the warp state word
(`0x006F94D4..0x006F94F5`). The values that keep the
[event gate](event-cancel-routes.md#warp-gate-at-g0x1e) open therefore still
cancel the presenter. The callers `0x00759BB0` and `0x0075AE30` are the
LuaActorImpl and NullActorImpl
[pre warp slots](../net/s2c-0193-native-state.md#charaelement-implementation-and-current-control-owner).
INFERRED: a warp during the sequence drops the steps that have not run,
including the reward widget step.

The name `_cancelJobQuestCompleteTriple` is registered at `0x00735519`. No
script in the client corpus calls it. MyPlayer vtable slot 122 (cell
`0x00FD7A44`) is `0x006F95F0`, which cancels, frees and clears the presenter
the same way and does not touch the event gate. That the name binds to this
slot is the inference recorded in
`xivl-client-structs:manifests/symbols.json`.

## Script side

`quest/questbaseclass.lua:121-231` forwards each step to the matching
`onJobQuestComplete*` method and leaves the three cancel methods empty.
The third step also does this before it calls
`onJobQuestCompleteThird`:

1. Runs player scheduler `0x04000BDE`.
2. Calls `openQuestRewardWidget(questId, a, b, items...)`. The widget opens in
   mode 2, which sets an 8 second timer finish
   (`widget/ask/questrewardwidget.lua:11-174`).

In `setRewardData` (`widget/ask/questrewardwidget.lua:242-546`):

- `a` is the number shown by reward types -13 (text 5052) and -16 (text 5061).
  INFERRED: it is the experience amount.
- `b` is a 1-based column choice. The value column is `base + 5 + (b - 1)` of
  `questNewReward`, with a fall back to `base + 5` when the value is negative.
- Each item argument is a 1-based block ordinal. A block has 13 columns.

Fourteen job quest scripts under `quest/scenario/` implement the first and
second methods. The first opens a public information dialog and the second
opens `showGetJobAbilityWidget`. Twelve of them implement the third method,
which calls `showEventBeforeNpsLS`.

## Limits

All results are static. No packet capture of `0x01A2` and no live client run
were used. The receiver gate in `0x00785BF0` and its registry were not mapped
to a player-visible condition.
