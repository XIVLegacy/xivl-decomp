# Status record slot and system flag reads

What `_getSubStatStatus` returns to Lua from the CharaBase status record, and
which code writes the word that `_getSystemFlag` reads.

## Evidence identity

- Binary: `ffxivgame.exe` retail 1.23b, image base `0x00400000`, size
  `15996808`, SHA-256
  `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
  Addresses are VAs.
- Tools: Ghidra 12.1.4 decompiler and cross references through the `ghidra`
  CLI, and Capstone 5.0.7 in x86 32-bit mode over the file-backed PE sections.
- Tiers: STATIC is read from instructions and data. INFERRED needs the stated
  assumption. UNKNOWN was not established.

The native signatures and the slot index rule are in the
[achievement and target contract](https://github.com/XIVLegacy/xivl-client-structs/blob/b635abcaf2b92449c2336196386b4fa7676bea36/docs/achievement-target-native-contract.md).
The wire id to status object path is in
[status wire translation](status-wire-translation.md).

## Status record

`0x006EEC00` returns the record at CharaBase `+0xDC` and creates it on first
use through `0x006EEA80`.

| Record offset | Content | Store sites through the getter |
| --- | --- | --- |
| `+0x04` | Vector of 20 dwords, one per status slot | `0x00707D60` |
| `+0x10` | [Net status word](player-nameplate-icons.md) | `0x006EECA9`, `0x006EED0B`, `0x006FA9DA` |
| `+0x14` | System flag word | `0x006FAEB6` |
| `+0x18` | Sub-stat mode byte | `0x006EECC3`, `0x006EED24` |

The constructor `0x006EEA80` zeroes `+0x10`, `+0x14` and `+0x18` (STATIC).

## Slot values are status object pointers

`0x007084B0` passes its arguments to `0x00707D60` on the record of the
receiving CharaBase (`0x007084B0..0x007084D1`). Its third stack argument is the
value that `0x00707D60` stores in the slot (STATIC).

`0x007084B0` has two direct callers.

| Caller | Value passed | Change callback |
| --- | --- | --- |
| `ChangeActorSubStatStatusReceiver` slot 3, `0x008A3687` | Receiver `+0x10`, the object that slot 2 [casts to `StatusBase`](status-wire-translation.md#receiver-use) | Raised |
| `0x007643F0`, `0x0076445E` | Dword `+4` of each 12-byte entry of a list, with slot byte `+8` | Suppressed |

The slot therefore holds a 32-bit native pointer to a `StatusBase` control, or
0. It does not hold the u16 wire id or the status row id. This is STATIC for
the receiver path. It is INFERRED for the list path, on the assumption that
both writers of one vector store one type. The list is replayed from
`0x006EECD0` at `0x006EED5C`.

### What Lua receives

`_getSubStatStatus` (`0x006FA150`) pushes nil for a zero slot. A nonzero slot
goes to `0x00748B30`, which builds a cell with tag 4 through `0x0073DDD0`. The
`LuaControl*` push slot `0x00CF9D60` calls `0x00CD7A30` on the pointer and
pushes the result through `0x00CD7A50`. `0x00CD7A30` returns the dword at
control `+4`, apart from one case that it takes from the engine object at
`+0x1BC`.

Lua therefore receives the script object of the status control, not a number
(STATIC for the routines, INFERRED that the tag 4 cell is pushed by that slot
and that the result is the script instance). The shipped
scripts agree. `DesktopWidget.getCharacterBufferStatus` calls
`getStatus(slot)`, tests for nil, then calls `getStatusId()` and
`getStatusIcon()` on the result. `CharaBaseClass.getStatusTime` compares each
slot result with the value passed to it, to find that value's slot.

`_onChangeSubStatStatus` uses the same representation. `0x00707D60` appends
the 1-based slot, the new pointer and the old pointer, the pointers through
`0x00748F20`, which calls `0x00748B30`. The store and notification order is in
[status effect widget lifecycle](../script/status-effect-widget-lifecycle.md#population-and-refresh).
When the new pointer equals a nonzero stored pointer, the helper does not store
or notify, but still calls `0x00CC7170` with that control
(`0x00707DBE..0x00707E1A`, STATIC).

## System flag word

`_getSystemFlag` (`0x006FA330`) reads one int, ignores it and pushes bit 0 of
record `+0x14` (`0x006FA36F..0x006FA388`).

Apart from the constructor, the only store to `+0x14` found through the getter
is `0x006FAEB6` in `0x006FAE70`. All direct callers of `0x006EEC00` were reviewed for it. The
writer replaces the whole dword. When the dword changed it raises
`_onChangeSystemFlag(1, new, old)`, where the booleans are bit 0 of each word.
A change in other bits only still raises the callback.

### Producer

STATIC.

| Step | VA |
| --- | --- |
| Element receive routine `0x0058CCA0` falls through to `0x004D8860` | `0x0058D678` |
| Opcode `0x018E` takes the case at `0x004D8B1E` (byte table `0x004D8C24`, index opcode minus `0xCC`) and passes message `+0x10` to the thunk `0x00575120` | `0x004D8B30` |
| The thunk jumps through actor implementation slot `+0x100`. The `LuaActorImpl` cell `0x00FDFC2C` holds `0x0075A060` | `0x00575124` |
| `0x0075A060` builds a `ChangeSystemStatReceiver` from the message dword and applies it | `0x0075A091`, `0x0075A0AA` |
| `0x0089CA80` casts the control to `CharaBase` and calls `0x006FAE70` with receiver `+4` | `0x0089CA80..0x0089CAA8` |

The route matches slot 64 of the
[actor implementation slot map](../net/actorimpl-receiver-dispatch.md).

The initial copy at `0x006EECD0` writes `+0x10`, `+0x18` and the status list.
It does not write `+0x14` (STATIC for that routine).

The receiver is named for a system stat and the Lua surface for a system flag.
The shipped `DepictionJudge` passes the constant 1 and reads the result for a
retainer's marker and nameplate icon.

## Not established

- The meaning of any bit of the system flag word, including bit 0, beyond the
  script uses above.
- Stores to record `+0x14` or the slot vector that load `+0xDC` without the
  getter.
- The element type of the list that `0x007643F0` replays, from its producer.
- When the receiver that the `NullActorImpl` slot (`0x00762520`) builds and
  hands to `0x007945A0` is later applied.
- Whether a retail server sent `0x018E`, and with which values. No capture was
  examined.
- Script identity of two results for the same status id across actors.
