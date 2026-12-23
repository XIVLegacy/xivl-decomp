# NpcBase break natives

`_breakTalk`, `_breakEmote`, `_breakPush` and `_breakNotice` cancel the Lua
thread that calls them, when that thread is one the player's `PlayerManager`
tracks. The four natives behave the same. None of them selects an event by
kind, reads a condition vector or reads its receiver. `DirectorBase` registers
a `_breakNotice` with the same behavior.

## Artifact and method

Input: retail 1.23b `ffxivgame.exe`, 15,996,808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs. The observations use `ghidra` CLI
disassembly, decompilation and cross references. No client ran.

The script observations read the 2,671 decompiled files whose SHA-256 values
match `xivl-client-scripts:manifests/scripts.json`.

STATIC is read from instructions or data. INFERRED joins STATIC items. UNKNOWN
is not established. P is the object that owns the calling thread. G is the
`PlayerManager` at P+`0xF8`.

## Registration

STATIC.

| Native | Name string | Registrar | Thunk | Code pointer pushed |
| --- | --- | --- | --- | --- |
| `NpcBase._breakTalk` | `0x00FD6ED8` | `0x007377A0` | `0x006E1320` | `0x012C3F7A` |
| `NpcBase._breakEmote` | `0x00FD6EE4` | `0x007378F0` | `0x006E1340` | `0x012C3F7C` |
| `NpcBase._breakPush` | `0x00FD6EF0` | `0x00737A40` | `0x006E1360` | `0x012C3F7B` |
| `NpcBase._breakNotice` | `0x00FD6EFC` | `0x00737B90` | `0x006E1380` | `0x012C3F7E` |
| `DirectorBase._breakNotice` | `0x00FD6EFC` | `0x0073BFD0` | `0x006E1E30` | `0x012C3F7E` |

Each name string is referenced only by the registrars in this table.

The registrar for `_breakTalk` reaches `0x0072D060`, which stores a
`MemberFunctionHolder` of RTTI type
`void (NpcBase::*)(ExecuteParameters const&) const`. The four `NpcBase`
registrars call the same builders. Each builds its two type lists through
`0x0072B440`, which appends no entry, as
[the repeat definition page](../script/define-class-repeat-definition.md#entry-points)
records for that builder. So the natives declare no argument and no result.
The thunks read only the call context at parameter `+0x08`. They read no Lua
argument and do not use the receiver.

The installed name carries the suffix `_cpp`. `0x007634B0` passes `_cpp`
(`0x00FDF2CC`, `0x007635B1`) through `0x00CC96A0` to the engine string at
`+0x1C`, and `0x00CE1750` appends that string to a registered name. The
[descriptor resolver](../script/lua-call-function-bridge.md#descriptor-resolution-and-alias-installation)
then installs the public name.

## What the natives do

STATIC. The `NpcBase` thunks call `0x006E12A0`. The `DirectorBase` thunk has
the same steps inline (`0x006E1E56..0x006E1E82`). The steps are:

1. `0x00CD2820` returns P, the first dword of the record at thread `+0x10`.
2. `0x00CD2660` copies the thread word at thread `+0x14`.
3. `0x00894520` runs with `this` = `[P+0xF8]` and the arguments P, the address
   of the thread word and the code pointer.

Both readers go through the pointer at call context `+0x04`. The thread
constructor `0x00CCE2D0` stores an owner at `+0x10` and the thread word at
`+0x14`, so that pointer is INFERRED to be the calling thread. That the first
dword of its owner record is the native object the thread was created for is
INFERRED.

`0x00894520` returns with `RET 0xC` and never reads its third argument. The
code pointer therefore has no effect, and the four natives do not differ.

`0x00894520` then selects a thread of P by the thread word alone.

| Thread word of the caller | Thread selected |
| --- | --- |
| Equals the word at `0x0134BC18`, token `0xC9` | P, token `0xC9`, through `0x006DE170` |
| Equals the word at `0x0134BC1C`, token `0xCA` | P, token `0xCA`, through `0x006DE1E0` |
| Matches record `+0x20` of a NonBlock list entry (list at G+`0x10`, compare at node `+0x28`) | P, that token, through `0x006DE2D0` |
| Anything else | None. The routine returns. |

The selected token is the caller's own thread word. The thread owner is P, so
the selected thread is INFERRED to be the calling thread.

`0x00CD09A0` then runs on that thread. When `0x00CCD340` finds a nonempty
vector at thread `+0xDC`, `0x00CCD560` installs a `CancelResumeChecker`
(vtable `0x0110E504`) as the resume checker at thread `+0xE8`. With an empty
slot it installs through `0x00CCD390`. Otherwise it releases the previous
checker and stores the new one itself (`0x00CCD5F5..0x00CCD60B`). With an empty
vector nothing happens.

The natives resume no waiter and send no packet themselves. They do not read
the pending record at G+`0xC`, the active record at G+8, or a condition vector
of any actor. Of G, `0x00894520` uses only G+`0x04` and the NonBlock list.

## Effect of the cancel

The cancel takes effect in the scheduler, not inside the native. The
[admission page](server-order-talk-admission.md#endevent-selector) records the
route from the checker to `PlayerManager` listener slot 2, `0x00896260`. That
slot selects by token, as the
[dispatcher note](../net/dispatcher-subscriber-swap.md#playermanager-token-dispatch)
records. The callback names and the server ordered rule are on the
[cancel routes page](event-cancel-routes.md#the-cancel-boolean).

| Token | Routine | STATIC effect |
| --- | --- | --- |
| `0xC9` | `0x00893B00` | If record `+0x1D` is clear, runs record slot 1 with false. Turns a set G+`0x1C` into G+`0x1D`, deletes the active record and clears G+8. It calls no sender directly. |
| `0xCA` | `0x00894BC0` | If record `+0x1D` is clear, runs record slot 1 with true. Clears record `+0x20`. With `+0x22` nonzero it sends c2s `0x012E` through `0x00894090` and keeps the record. With `+0x22` zero it writes 1 there and cancels the `0xC9` thread or runs `0x00893B00`. |
| `0xCC..0xD3` | `0x00895E60` | If node `+0x25` is not 1, runs record slot 1 with false. Erases the list entry. |

INFERRED from those routines and the record slots:

- From a client block event, `_onEventCancel(false)` and then
  `_onPostEvent(false)` run. A server ordered record gets no
  `_onEventCancel(false)`. The `_onPostEvent` call requires record `+0x21`.
- From a delegated function, the event receives `_onEventCancel(true)`. With
  record `+0x22` at its constructed value 1, the client answers with `0x012E`
  and the server still has to end the event. The reply fields are on the
  [delegate command page](../script/delegate-command-producer.md#completion-reply-serializer).
- Of these three routines, only `0x00893B00` turns a set G+`0x1C` into
  G+`0x1D`. The `0xCA` routine reaches it only through its `+0x22` zero arm.
  Normal completion of the block event makes the same change, as the
  [admission page](server-order-talk-admission.md#endevent-selector) records.

## Who calls them

STATIC. In the shipped scripts the four names occur only in descriptor strings:

| Script | Descriptors | Returned strings |
| --- | --- | --- |
| `chara/npc/npcbaseclass_u` | `_breakTalk_inl`, `_breakEmote_inl`, `_breakPush_inl`, `_breakNotice_inl` | `self` and the matching `_cpp` name |
| `director/directorbaseclass_u` | `_breakNotice_inl` | `self`, `_breakNotice_cpp` |

The descriptors only install the alias. No shipped script calls any of the
natives by literal name.

INFERRED. A server could name one of them in a
[RunEventFunction request](event-base-callback-arguments.md#runeventfunction-binding)
whose bound object is an `NpcBase`, or a `DirectorBase` for `_breakNotice`,
because that path looks the method up by the supplied name. It would run on the
`0xCA` thread.

## Unknown

- Whether a retail server ever named one of these natives.
- Whether a script builds one of these names at run time.
- Whether a later yield in the same run replaces the cancel checker before the
  scheduler polls it, and whether a thread that returns without yielding still
  takes the completion route.
- The effect of a call from a thread whose owner is not a player. P+`0xF8` is
  read without a type test.
- Any live behavior.

## Reproduction

Check the digest. Disassemble `0x006E12A0..0x006E1395`,
`0x006E1E30..0x006E1EA9`, `0x00894520`, `0x00CD2820`, `0x00CD2660`,
`0x00CD09A0`, `0x00CCD340`, `0x00CCD560`, `0x00CCD390`, `0x00896260`,
`0x00893AB0`, `0x00893B00`, `0x00894BC0` and `0x00895E60`. Read the registrars in the
registration table. Search the hash-matched scripts for `_break`.
