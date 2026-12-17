# Group layout id apply

s2c `0x018B` carries a layout id for one member of a group. This page records
which group record and member entry the client changes and which script callback
follows.

## Binary and method

The executable is FINAL FANTASY XIV 1.23b `ffxivgame.exe`, 15996808 bytes,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
PE32 image base `0x00400000`. Addresses are VAs. Ghidra 12.1.4 disassembly,
decompilation and memory reads through the `ghidra` CLI supplied the
instructions and data. STATIC means read from instructions or data. INFERRED
means a reading of a value the instructions only copy.

Below, `C` is the group container the receive path reaches, as defined by the
[shared work page](../event/group-shared-work-system.md).

## Route and request

STATIC. `0x005763A0` forwards `ECX+0x18` to `0x006C5DF0`, which calls
`0x006C5240` with the application record. Record offsets below are those of the
`0x38` byte application.

| Step | Sites |
| --- | --- |
| A layout id (record `+0x10`) of `-1` ends the call and queues nothing | `0x006C5240` entry, `0x006C5292`, `0x006C529D` |
| Record `+0x0C` zero stores `-1` as the name id, else the record value. Record `+0x16` is the name text and `+0x14` a flag byte | `0x006C52B3..0x006C5304` |
| A `0x98` byte updater of vtable `0x00FD41AC` is built by `0x006C4890` | `0x006C5326`, `0x006C5372` |
| The base constructor `0x006D6E20` stores record `+0x00` and `+0x04` at updater `+0x10` and `+0x14`, the group id pair | `0x006D6E20` |
| The updater keeps the dword at record `+0x08` at `+0x28`, the name id at `+0x2C` and the layout id at `+0x88` | `0x006C48DA..0x006C4900` |

## Apply

STATIC. Slot `+0x30` of vtable `0x00FD41AC` is `0x006C8360`, which calls
`0x006C7F50` and answers true. `0x006C7F50` finds the group record in the map at
`C+0x14` by the pair at updater `+0x10`. No record, no write. It then calls
`0x006C7870` on the found record with `C` and the updater (INFERRED from the
register setup, the decompiler drops the record argument).

`0x006C7870` walks the member entry vector of its group record (begin at
`+0x84`, end at `+0x88`, `0x10` byte entries). Each entry holds a pointer at
`+0x08` to a pair `{layout dword, key dword}` and a kind byte at `+0x0C`.

| Entry kind byte | Effect |
| --- | --- |
| 0 or 1 | When pair `+0x04` equals updater `+0x28` the entry matches. A layout dword equal to updater `+0x88` ends the walk with no change. Otherwise the layout dword is replaced |
| 2 | Skipped |
| 3 | Calls `0x006CE020` with the layout dword |

After a replacement the walk ends and `0x00700760` is called with the group
record, the group container and the entry index. It raises the Lua method
`_onUpdateMemberInformation` on the group control with the argument index plus
one, the one-based slot (string at `0x00700760`, argument `param_3 + 1`).

Unlike the `0x0187` store, no WorkSync state test guards this call.

## The pair order

STATIC. The row builder `0x006C1C00` (called from `0x006C3100`) passes each
`0x0183..0x0186` row's actor id and layout id to vtable slot `+0x40` of the
`EntryBuilder`. For an actor row, `0x006CC760` reaches `0x006CEB40`, which stores
its second argument (the layout id) at pair `+0x00` and the actor reference
dword at pair `+0x04`. `0x006CEAF0` does the same for the pending row. So the
key dword that `0x018B` matches is the row actor id, and the layout dword is the
row layout id.

INFERRED. Updater `+0x28` is the actor id: `0x006C5240` builds a handle object
from the record `+0x08` dword (`0x00CC9320`) and the constructor stores its first
dword. The record field named group handle in the opcode catalog is therefore
the member actor id.

## Open

- The meaning of record `+0x14` and `+0x15` and of the entry kind 3 call.
- Whether a retail capture holds a `0x018B` with a nonzero name id.

## Reproduction

```text
ghidra disasm 0x005763A0 -n 3
ghidra disasm 0x006C5240 -n 140
ghidra decompile 0x006C5240
ghidra disasm 0x006C4890 -n 60
ghidra decompile 0x006D6E20
ghidra memory read 0x00FD41AC 80
ghidra decompile 0x006C7F50
ghidra decompile 0x006C7870
ghidra decompile 0x00700760
ghidra decompile 0x006C1C00
ghidra decompile 0x006CEB40
```
