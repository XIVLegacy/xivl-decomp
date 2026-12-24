# s2c 0x018A current snapshot

This page records the payload that the retail client reads from clientbound
`0x018A` and how it replaces its stored state. The callback that follows is in
[Group work request and current consumer](group-work-request-and-current-consumer.md#snapshot-consumer-0x006c2200),
and the receiver objects are in
[One registry](group-occupancy-apply.md#one-registry).

## Identity and method

Retail FINAL FANTASY XIV 1.23b `ffxivgame.exe`, build `2012.09.19.0001`,
`15996808` bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. All addresses are VAs. Observations are `ghidra` CLI
disassembly of `0x00576380`, `0x006C82A0`, `0x006C6A70`, `0x006C58C0` and
`0x006D7550`. STATIC is read from instructions. INFERRED is an interpretation.
This was static analysis, without client execution.

## Payload

STATIC. Offsets are from the application payload.

| Offset | Width | Field |
|---:|---:|---|
| `+0x00 + 8*i` | 8 | Value of entry `i`, copied as two dwords |
| `+0x40 + 4*i` | u32 | Key of entry `i` |
| `+0x60` | s8 | Entry count |

The two arrays have room for eight entries. `0x006C6A70` reads the count with a
signed compare at `0x006C6AAD` and a sign extension at `0x006C6AD6`. It builds a
temporary ordered map keyed by the u32 and stores each value through the map
index operation `0x006D7550` (`0x006C6AB6..0x006C6AE2`). It reads nothing else
from the payload. The one retained sample carries 104 application bytes
(`xivl-captures:derived/payload_samples.json`, `samples.s2c.0x018a`), so bytes
`+0x61..+0x67` of that sample are not read.

## Snapshot replacement

STATIC. The message is a whole snapshot, not a delta. `0x006C58C0` compares the
temporary map with the stored map and appends a key to the pending changed list
at state `+0x0C` in three cases:

- the key is stored and the snapshot does not hold it
- the key is new
- the key is stored with a different value in either dword

It then replaces the stored map with the snapshot
(`0x006C5AE5..0x006C5B05`). A key with an equal value adds nothing to the list.

## Out-of-range input

| Input | Behavior |
|---|---|
| Count 0, or a byte from `0x80` to `0xFF` | The loop does not run. The snapshot is empty, so every stored key is removed and listed as changed. STATIC |
| Count 9 to 127 | No clamp. Entry 8 and later take their value from the key array and beyond, and their key from the count byte and beyond, up to reads past the 104 bytes of the retained sample. STATIC |
| The same key twice | The later value replaces the earlier one. INFERRED from the map index operation returning the existing entry |

A server should send at most eight entries with distinct keys, and send every
entry that stays current in each message.

## Keys and values

STATIC. The key is the number Lua passes to the
[current-group getters](group-work-request-and-current-consumer.md#current-group-getters),
and the two value dwords are one u64 group id, the `0x017C` header field at
`+0x28`.

The `0x00C9` [chat token lookup](group-store-transaction.md#chat-tokens) also
reads the values: it adds 9 to its u16 result for a group that is a value under
any key.

For a server:

- The group has to reach the client's
  [group store](group-store-transaction.md) through a complete transaction. It
  may arrive after the snapshot. The callback waits 1024 drain passes. After
  that the getter still resolves the group but no callback fires.
- Omitting a key clears it and fires `_onUpdateGroupCurrent(key, nil)`. A zero
  id makes the getter return nil and fires nothing.
- An identical snapshot fires nothing. A value change is detected by the id
  alone.

## Not established

- What a retail server sent. The one retained sample has count zero
  (`xivl-captures:derived/payload_samples.json`, `samples.s2c.0x018a`). Only key
  20002 is seen used by the client.
- Whether anything other than `0x018A` clears the snapshot.
