# Login event gate

`PlayerBaseClass._onLoginEvent` takes its code and argument from the MyPlayer
bytes `+0x161` and `+0x162`. MyPlayer slot 4 `0x0070A350` calls it only when a
flag at `+0x163` is set and the actor key at `+0x130`, which `_readyInnBed`
records, resolves to a control with byte `+0x5C` set. This page records that
gate.

## Binary and method

The executable is `ffxivgame.exe`, 15,996,808 bytes, image base `0x00400000`,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
All addresses are VAs. Function bodies were read with Ghidra CLI and checked
with Capstone as x86-32 against the section bytes. Class names come from RTTI
at the vtables named. All statements are STATIC unless marked. No live client
was observed.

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

The constructor `0x006F9140` clears `+0x161`, `+0x162` and `+0x163`
(`0x006F92B9..0x006F92C5`).

## Bed key

The constructor initializes the key at `+0x130` through `0x00CC9310`, which
reads the global dword `[0x0130C778]`, `0xE0000000` in the mapped image.
The `_readyInnBed` body `0x00706700` does nothing to the key while `+0x161` is
zero. Otherwise it stores the key of its character argument at `+0x130`
(`0x00706791`), as
[Block event cleanup](../script/chat-log-window-and-nameplate.md#visibility-in-block-event-cleanup)
also records. The return values are in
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
records. The test is at `0x0070400C..0x00704013`.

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
(`0x0070A4D2..0x0070A4F2`). Codes from `0x15` stay in `+0x161`. When the result
is zero the three bytes keep their values, so a later slot 4 pass that meets
the same conditions attempts the call again. INFERRED.

INFERRED: a code set by `0x01A7` reaches Lua only after a bed object has run
`_readyInnBed`, the flag writer for that code range has run and the bed control
has byte `+0x5C` set. The
[login event command contract](https://github.com/XIVLegacy/xivl-client-scripts/blob/7e8b9549148f02e8892897db27c24c9521ce89f7/docs/login-event-command-contract.md)
owns what the script does with the arguments.

## Unknowns

- The caller of DesktopWidget slot 12 and its order against `_readyInnBed`.
- A route to `0x006DE350`, including a computed one.
- Stores that reach `+0x163` through another base, a register offset or a wider
  store at a lower displacement.
- Writers of `+0x130` that take the field address or copy a larger block.
- Which codes and arguments a retail server sent.
