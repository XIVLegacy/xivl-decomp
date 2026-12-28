# Login event gate

`PlayerBaseClass._onLoginEvent` takes its code and argument from the MyPlayer
bytes `+0x161` and `+0x162`. MyPlayer slot 4 `0x0070A350` calls it only when a
flag at `+0x163` is set and the actor key at `+0x130`, which `_readyInnBed`
records, resolves to a control with byte `+0x5C` set. A code of `0x15` or more
then stays at `+0x161` until a Block record ends and its cleanup stores 0. This
page records the gate and that close.

## Binary and method

The executable is `ffxivgame.exe`, 15,996,808 bytes, image base `0x00400000`,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
All addresses are VAs. Function bodies were read with Ghidra CLI and checked
with Capstone as x86-32 against the section bytes. Class names come from RTTI
at the vtables named. All statements are STATIC unless marked. No live client
was observed. Script PCs are zero-based within the named prototype of the
decoded client Lua.

## Source of the code and argument

The incoming opcode `0x01A7` supplies both bytes. Its application byte `0x00`
is stored at pending record `+0xC7` and byte `0x01` at `+0xC8`, one byte each,
while the actor still has a NullActorImpl. The LuaActorImpl cell for the same
slot is a bare return.
[Actor pre-bind state](../actor/actor-pre-bind-state.md) owns the delivery
window and
[mount and dream state](../net/mount-and-dream-state.md#0x01a7-player-dream)
owns the packet fields.

MyPlayer slot 30 `0x006F3420` copies `+0xC7` to `+0x161` at `0x006F349C` and
`+0xC8` to `+0x162` at `0x006F34AC`, then clears `+0x163` at `0x006F34B2`. Before
these copies it stores dword `+0x4C` of its argument at `+0x128`
(`0x006F3453..0x006F3459`), the
[control C word](../actor/actor-instantiation-and-self-player.md) of the
`0x00CC` record. It then branches on the code.

| Code in `+0x161` | Slot 30 effect |
| --- | --- |
| 1, 2, `0x14` | Calls `0x0075B4C0` with 0, sets byte `+0x165` and stores dword `[0x0134B78C]` at `+0x128` (`0x006F357C..0x006F3592`) |
| `0x15`, `0x23` | Passes `0x04FE8000` and the player key to `0x0075C420`, then stores the sign-extended `+0x162` at `+0x128` |
| Other signed values from `0x16` | The same with `0x04FE803B` |
| Other signed values below `0x15` | Neither |

The static initializer `0x00F17FD0` sets dword `[0x0134B78C]` to `0xA0F05E29`.
Its low 16 bits, `0x5E29`, are 24105, the id of the login event command. When
`+0x128` is not the null handle `dword[0x0130C778]`, `_executeCommand`
`0x0070A010` pushes false unless it equals the key of the command actor
(`0x0070A129..0x0070A13B`). INFERRED: `0xA0F05E29` is the key of static command
actor 24105, so codes 1, 2 and `0x14` reserve the event slot for the login
command.

The constructor `0x006F9140` clears `+0x161`, `+0x162` and `+0x163`
(`0x006F92B9..0x006F92C5`).

## Bed key

The constructor initializes the key at `+0x130` through `0x00CC9310`, which
reads the global dword `[0x0130C778]`, `0xE0000000` in the mapped image.
The `_readyInnBed` body `0x00706700` does nothing to the key while `+0x161` is
zero. Otherwise it stores the key of its character argument at `+0x130`
(`0x00706791`), as
[Block event cleanup](../script/chat-log-window-and-nameplate.md#visibility-in-block-event-cleanup)
also records. For a signed code of `0x15` or more it also stores the null
handle at `+0x128` (`0x007067A8..0x007067C0`), which replaces the argument
byte that slot 30 stored there. The key comparison above then does not apply, and the
[refusals for a null `+0x128`](../input/user-macro-runner.md#refusals-in-_executecommand)
do. The return values are in
`xivl-client-structs:docs/zone-in-native-contract.md`.

`ObjectBed.initForEvent` calls `_readyInnBed` on the current player with the
bed as argument, as the
[inn bed client hook](https://github.com/XIVLegacy/xivl-client-scripts/blob/7e8b9549148f02e8892897db27c24c9521ce89f7/docs/inn-bed-client-hook.md)
records.

## Flag writers

A linear scan of `0x006C0000..0x008C0000` for the 32-bit displacement `0x163`
found three stores of 1. The other accesses are the clears in slot 30, the
constructor and slot 4, and the test in slot 4.

| Store | Routine | Condition on `+0x161` | Reached from |
| --- | --- | --- | --- |
| `0x006E1DC6` | `0x006E1D70`, slot 12 of the DesktopWidget vtable `0x00FD5B8C` (cell `0x00FD5BBC`) | 1, 2 or `0x14` | The virtual slot. Its caller was not identified |
| `0x0070405F` | `0x00703F60` | Signed value `0x15` or more, with completion code 1 | The post-warp gate `0x008A44D0`, call at `0x008A4592` |
| `0x006DE362` | `0x006DE350` | 1, 2 or `0x14` | No relative call, relative jump or raw pointer to `0x006DE350` was found |

`0x006E1D70` runs its body only when DesktopWidget byte `+0x5C` equals 1. It
passes itself and the key `0xC0000007` to `0x0075BE30` and calls
`0x0075BC10` before it tests the player byte. It reaches the player as
`[[Y+4]+0x0C]`, where Y is the dword at the pointer that `0x00CC7510` returns.

The completion code of `0x00703F60` is the type of the local arrival that ends,
as [completion code source](../net/chocobo-rental-state.md#completion-code-source-and-callback-names)
records. The test is at `0x0070400C..0x00704013`. The arm that sets the flag
first makes these requests, and the [cleanup](#cleanup-at-record-end) makes the
opposite ones.

| Call in `0x00703F60` | Request | Opposite call in `0x00703970` |
| --- | --- | --- |
| `0x00704026`, `0x0075B240` | Take one player control lock | `0x00703A77`, `0x0075B250` |
| `0x0070402D`, `0x0075B270` | Take one target cursor lock | `0x00703A7E`, `0x0075B280` |
| `0x00704046`, `0x0075B630` with 0 | Hide the player nameplate | `0x00703A27`, `0x0075B630` with 1 |
| `0x0070404F`, `0x0075C770` | Post weapon record `0x47` for slot 0 with value 1 | `0x007039F8`, `0x0075C790` with value 0, only while element byte `+0x274` bit 4 is clear |

[The weapon hide page](../net/s2c-00e4-0135-0176.md#conditions-of-the-client-calls)
owns the weapon calls, including a second caller of `0x0075C770` and the
INFERRED hide and restore reading of the two values. `0x00703F60` also clears
the [manager gate byte](../script/command-admission-state.md#gate-byte) at
`0x00703FA8`, before it sets the flag.

No writer found sets `+0x163` for code 0, for codes 3 to `0x13` or for negative
codes.

## Fire and clear

MyPlayer slot 4 `0x0070A350` is cell `0x00FD786C`.
[Upstream control slot 4](../resource/sqwt-command-parameter-consumer.md#upstream-control-slot-4)
owns how the engine object walk selects slot 4. The login branch requires all
of the following (`0x0070A3DE..0x0070A409`):

1. Byte `+0x163` is nonzero.
2. `0x00CC7A50` finds a control for the key at `+0x130`.
3. That control's byte `+0x5C` is nonzero.

It then calls `_onLoginEvent` (literal `0x00FD4C14`) on the player with three
arguments: the sign-extended `+0x161`, the sign-extended `+0x162` and the
control found for `+0x130` (`0x0070A443..0x0070A4AD`).

`0x0071CD30` reads value 0 of the call's results as a byte
(`0x0070A4C3..0x0070A4CE`). When it is nonzero, slot 4 clears `+0x161` if it
holds 1, 2 or `0x14`, and clears `+0x162` and `+0x163`
(`0x0070A4D2..0x0070A4F2`). Codes from `0x15` stay in `+0x161` until the
[cleanup at a record end](#cleanup-at-record-end). When the result
is zero the three bytes keep their values, so a later slot 4 pass that meets
the same conditions attempts the call again. INFERRED.

That attempt can still be refused in script. The player's `command` method
leaves `playerWork.commandBurstBlocker` alone when `canCommand` refuses. Once
`canCommand` has passed, `command` sets the member to 1 whatever
`_executeCommand` returned, and `canCommand` refuses 24105 while the member
[reads nonnil](../input/user-macro-runner.md#spacing-between-lines).

INFERRED: a code set by `0x01A7` reaches Lua only after a bed object has run
`_readyInnBed`, the flag writer for that code range has run and the bed control
has byte `+0x5C` set. The
[login event command contract](https://github.com/XIVLegacy/xivl-client-scripts/blob/7e8b9549148f02e8892897db27c24c9521ce89f7/docs/login-event-command-contract.md)
owns what the script does with the arguments.

## Command record and close

### Name and form

Command 24105 runs under the name `commandContent`. OBSERVED: row 24105 of the
installed sheet `command` holds 4 in logical column 29, an s32 at byte `+0x23`
of data resource `0x01030386` (561 bytes, SHA-256
`a90599744616028dd412f1d0d4a73514f18ec2dc467969d05f3a8c8bab206218`).
`getPriority` reads that column, and
[the name rules](../script/command-admission-state.md#priority-sources) map
priority 4 of a `SystemCommandBaseClass` command to `commandContent`.
`LoginEventCommand` derives from that class directly
(`command/system/logineventcommand` root PCs 0-6).

OBSERVED: each `commandContent` row of
`xivl-captures:studies/command-registration/derived/occurrences.csv` has
priority byte 4 and selector byte 0. The factory `0x006F1C20` builds a
`CommandBlock` (vtable `0x01056CC4`) when the selector equals
`byte[0x0134C3FE]` (`0x006F1C4F..0x006F1C80`). INFERRED: the command takes the
Block form. This rests on that
[cell keeping its zero-fill value](push-condition-receivers.md#selector-cell-references)
and on the player holding the captured definition.

[The Block manager](event-base-callback-arguments.md#manager-admission-and-replacement)
activates, stages or refuses it. Activation stores an
`ExecutionClientSideBlockEvent` (vtable `0x01057080`) at `PlayerManager` `+0x08`
and runs `0x008962C0`, which sets record byte `+0x21` at `0x008963C5` and starts
`_onCommandEvent` with the kind word at `0x0134BC18` (`0xC9`, set at
`0x00F18620..0x00F1862A`).

### Outgoing request

`_onCommandEvent` calls `fire` first for 24105 and returns on a true result,
before `_callServerOnCommand` (`playerbaseclass` root/proto42 PCs 0-15).
`_callServerOnCommand` `0x006E8B30` is the call that reaches the EventStart
sender `0x006E2FB0` (`0x006E8BF9`).

| Path | c2s `0x012D` |
| --- | --- |
| Activated, code `0x15` or more | None. `fire` returns true |
| Activated, code 1 or 2 | Only when `fire` returns false |
| Activated, code `0x14` | Sent. `fire` returns false |
| Staged | One [staged request](../script/command-admission-records.md#staged-request) without the command arguments, before `fire` runs. An admitted record then follows the rows above |

A staged command also makes `_executeCommand` return true. INFERRED: slot 4 then
clears `+0x162` and `+0x163` before the command has run. If the server answers
with selector 3, the login event does not retry, and a code of `0x15` or more
stays until some Block record ends.

### Cleanup at record end

The record of an activated command reaches the cleanup through its complete
slot `0x00893D00` or its cancel slot `0x00893C80`, whichever runs first.

| End | Route | `_onPostCommand` | Cleanup call |
| --- | --- | --- | --- |
| Thread completion | `0x00896090 -> 0x00893AB0 -> 0x00893D00` | true | `0x00893D4A` |
| Thread termination | `0x00896260 -> 0x00893B00 -> 0x00893C80` | false, after `_onCommandCancel` | `0x00893CE4` |
| EndEvent selector 0 with the record's name | `0x008934A0 -> 0x00893D00` | true | `0x00893D4A` |
| EndEvent selector 1 with the record's name | `0x00893520 -> 0x00893C80` | false, after `_onCommandCancel` | `0x00893CE4` |

Both record methods call `_onPostCommand` and the cleanup only when `+0x21` is
set, and clear it first. An activated run whose `fire` returns true ends by
thread completion unless another route comes first. The
[record slot table](event-type-executor-classes.md#record-layout-and-slots)
lists the other callers of both slots, and
[EndEvent type bytes](event-type-executor-classes.md#endevent-type-bytes-for-a-talk-event)
owns the selectors and the later removal of a client record.

Cleanup `0x00703970` resets `+0x128` and `+0x12C` to the null handle where they
equal the record key (`0x007039A3..0x007039D0`). For a signed `+0x161` of `0x15`
or more it makes the opposite requests of [the flag writer](#flag-writers) and
the [bed nameplate request](../script/chat-log-window-and-nameplate.md#visibility-in-block-event-cleanup),
stores 0 at `+0x161` (`0x00703A83`) and stores the null handle at `+0x130`
(`0x00703A8F`).

The branch tests `+0x161` only, not which command or event ended. The client
and server Block records
[share this cleanup](../script/player-achievement-titles.md#the-drain).
INFERRED: any Block record that ends with `+0x21` set while the code is `0x15`
or more clears the code and makes these requests. When the login command is the
active record, the code keeps its value until that record reaches the cleanup.

## Unknowns

- Whether the player manager is idle, and whether `+0x12C` holds the null
  handle, when slot 4 calls `_onLoginEvent`.
- Whether a `commandContent` definition is installed on the player before that
  call. The [missing definition case](../script/command-admission-records.md#a-nil-or-unknown-name)
  is recorded separately.
- A store to `byte[0x0134C3FE]` through a pointer computed at run time.
- The caller of DesktopWidget slot 12 and its order against `_readyInnBed`.
- A route to `0x006DE350`, including a computed one.
- Stores that reach `+0x163` through another base, a register offset or a wider
  store at a lower displacement.
- Writers of `+0x130` that take the field address or copy a larger block.
- Which codes and arguments a retail server sent, and any retail `0x012D` for
  24105.
