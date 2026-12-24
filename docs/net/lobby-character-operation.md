# Lobby character operation request and reply

This page records the action codes of lobby `c2s 0x000B`, the request fields
the client fills for each, and what it does with the `s2c 0x000E` reply.
The [error reply](lobby-reply-error-classification.md) has its own page.

## Binary and method

The executable is FINAL FANTASY XIV 1.23b `ffxivgame.exe`, 15996808 bytes,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
PE32 image base `0x00400000`. Addresses are VAs. Ghidra 12.1.4 decompilation,
disassembly and cross references through the `ghidra` CLI and LLVM objdump
disassembly supplied the instructions. The callback table was read from the PE.
No client ran. Statements are static unless marked INFERRED or UNKNOWN.

"App" below means the application bytes that follow the 0x10-byte subpacket
header.

## Action codes

Five wrappers build the character operation parameter. They are the only
direct callers of its installer `0x00DA4AE0`.

| Action | Operation | Wrapper | Call site | Reply callback slot and function |
| ---: | --- | --- | --- | --- |
| 1 | Reserve name | `0x004E09F0` | `0x006B0DB6` | `+0x34`, `0x0088E1F0` |
| 2 | Make | `0x004DFBA0` | `0x006B0F26` | `+0x38`, `0x0088E4F0` |
| 3 | Rename character | `0x004DFDF0` | `0x006B0D55` | `+0x40`, `0x0088E590` |
| 4 | Delete | `0x004DFCD0` | `0x006B0C0A` | `+0x3C`, `0x0088E540` |
| 6 | Rename retainer | `0x004DFF10` | `0x006B0CF9` | `+0x44`, `0x0088ED80` |

The reserve wrapper has a second direct call, `0x004E0BA1`, in a thunk at
`0x004E0B90` that passes slot 0. No direct call to the thunk or stored pointer
to it was found.

No wrapper produces action 5 or any value above 6. The callback table is
`0x01056A4C` (`RaptureLobbyCallback`).

## Request fields

The encoder `0x00DAA190` builds opcode `0x000B` with subpacket size `0x1E0` and
clears the 0x1D0 application bytes before writing
(`0x00DAA4C4..0x00DAA4CE`, and `0x00DAA356..0x00DAA360` for make).

| App offset | Field | Reserve 1 | Make 2 | Rename 3 | Delete 4 | Retainer 6 |
| --- | --- | --- | --- | --- | --- | --- |
| `+0x00`, u32 | Operation sequence | set | set | set | set | set |
| `+0x08`, u32 | Character id | 0 | draft `+0x134` | draft `+0x134` | command data `+4` | command data `+0x6C` |
| `+0x0C`, u32 | Unnamed | 0 | 0 | 0 | 0 | 0 |
| `+0x10`, u8 | Slot | manager `+0x4184` | draft `+0x130` | manager `+0x4184` | command data `+0` | command data `+0x6A` |
| `+0x11`, u8 | Action | 1 | 2, or `0x82` | 3 | 4 | 6 |
| `+0x12`, u16 | World | draft world | 0 | 0 | 0 | 0 |
| `+0x14`, char[32] | Name | draft name | empty | draft name | command data `+8` | dialog name |
| `+0x34`, char[400] | String | lobby owner `+0x180` | character data | zero | zero | zero |
| `+0x1C8`, u8 | Retainer key | zero | zero | zero | zero | command data `+0x70` |

"Draft" is the creation draft held at BootupManager `+0x3D3C`. The encoder
copies `+0x1C8` only for action 6 (`0x00DAA66C..0x00DAA673`). The name field is terminated at `+0x33`.

The make request carries no name and no world. Its wrapper stores an empty name
at `0x004DFC2B..0x004DFC4F` and clears the world word at `0x004DFC48`.

### Where the ids come from

The character select pick routine `0x0088B6D0` copies the picked record's byte
`+8` into draft `+0x130` and manager `+0x4184` (`0x006A9D30`), and its dword
`+4` into draft `+0x134`. The reserve reply callback `0x0088E1F0` overwrites
draft `+0x134` with dword `+4` of the first reply record. These two sites are
the only direct callers of the setter `0x00862850`. INFERRED: the make request
carries the character id that the reserve reply assigned.

For action 6, the dialog answer handler `0x00889D00` fills the command data
from dialog `+0x290` (slot), `+0x294` (id) and `+0x298` (key byte). INFERRED
from the [retainer record consumers](retainer-lobby-record-consumers.md#compatible-downstream-lobby-consumers-conditional-on-callback-identity):
the key byte is retainer record `+0x08`.

### Reserve string

Lobby owner `+0x180` matches the `NetworkModule` string loaded from
configuration category 4, index `0x0B`, with built-in default `plan-simple`
(`0x004E0F71..0x004E0F9B`). INFERRED: the reserve wrapper's owner is that
object. The meaning of the value is UNKNOWN.

### Make is segmented

Action 2 sends one request for each part of the character data string
(`0x00DAA2FA..0x00DAA482`). Each part is copied with a 400-byte bound and
app `+0x1C3` is then cleared, so a part carries at most 399 bytes. The next
part starts after the bytes sent. The client sets bit `0x80` of the action
while that byte offset is below the value of `0x00445E50`, which counts UTF-8
characters. An empty string sends no request, although the operation still
waits for reply `0x000E`.

## Reply `0x000E`

### Layout

| App offset | Field | Client use |
| --- | --- | --- |
| `+0x00`, u32 | Sequence | Logged only in `0x00DAAC30` |
| `+0x08`, u8 | Unnamed | Not read on this path |
| `+0x09`, u8 | Record count | Zero skips all record handling (`0x00DA7A59`). Nonzero values are not distinguished |
| `+0x0A`, u16 | Action | Selects the arm at `0x00DAAD1C` |
| `+0x10` | Record, 0x1D0 bytes | One record is read |

The record becomes a character slot: slot offset `n` is app `+0x10+n`, the
same frame as the
[character list slot](../resource/character-select-restrictions.md#slot-flags).

| App offset | Slot offset | Field |
| --- | --- | --- |
| `+0x10`, u32 | `+0x00` | Match key, logged as `pid` |
| `+0x14`, u32 | `+0x04` | Character id, `cid`. Zero marks an empty slot (INFERRED on the linked page) |
| `+0x18`, u8 | `+0x08` | Slot, also used as a list index by make |
| `+0x19`, u8 | `+0x09` | Slot flag bits, including rename required |
| `+0x1C`, u32 | `+0x0C` | Logged as `tkt` |
| `+0x20`, char | `+0x10` | Name. Rename copies 32 bytes |
| `+0x40`, char | `+0x30` | World name, logged as `wld` |
| `+0x50`, char | `+0x40` | Appearance string, read by the list rebuild `0x0088E870` |

The next field starts at app `+0x50`, so the world name has 16 bytes before the
appearance string.

The client reads app through `+0x1DF`. The full length a server sends is
UNKNOWN.

### No request echo in the handler

`0x00DAAC30` takes the action from the reply. Neither it nor the dispatcher
`0x00DAD8F0` compares the reply sequence, action, id, slot or name with the
request. This differs from the `0x0002` error arm, which requires the sequence.
The comparisons that do happen are against cached records, described below.

The success handler `0x00DA79D0` always returns zero (`0x00DA7E5A`). The
receive method therefore calls the success router `0x00DA5190` and returns
zero, which ends the operation at the first `0x000E`. The router calls no
callback when lobby client `+0x08` is zero. Actions 0, 5 and above 6 reach the
default arm, which calls nothing.

### Cached lists

Four lists matter. L is the lobby client and M is BootupManager.

| List | Address | Stride |
| --- | --- | ---: |
| Lobby character roster | L `+0x1D0` | `0x2E0` |
| Lobby retainer records | L `+0x204` | `0x30` |
| Operation result list | L `+0x214` | `0x2E0` |
| Screen character list | M `+0x1BF4` | `0x2E0` |

`0x00DA79D0` first empties the result list. With a nonzero count it then acts by
action.

| Action | Lobby roster and retainer records | Result list |
| ---: | --- | --- |
| 1, 4, 6 | Unchanged | The reply record |
| 2 | If app `+0x18` is a roster index and that entry's `+0` equals app `+0x10`, the entry is replaced. Otherwise the roster is unchanged and a line is logged. A retainer record is added or replaced, see below | The reply record |
| 3 | The entry whose `+0` equals app `+0x10` gets app `+0x20` as name and app `+0x19` at `+9` | That updated entry. The reply record only if the result list is still empty |

Action 2 builds a retainer record with id app `+0x14`, key byte 1 and zeros
elsewhere. It attaches it to the replaced roster entry and to the first result
record, and stores it in the retainer records when the id is nonzero
(`0x00DA7DB5..0x00DA7E55`). The purpose of that record is UNKNOWN.

Action 3 also attaches every retainer record whose id equals app `+0x14` to the
first result record (`0x00DA8139..0x00DA81DA`).

### Callback effects

Every callback stores state `0x14D`, success, at M `+0x1BAC`.

| Action | Effect on the screen list |
| ---: | --- |
| 1 | No list change. Stores result record `+4` in draft `+0x134` |
| 2, 3, 4 | `0x0088E450` finds the screen entry whose `+0` equals the result record's `+0` and overwrites it, including its retainer records. No match changes nothing. It neither appends nor erases |
| 6 | `0x0088E870` rebuilds the whole screen list from the lobby roster. The reply record is not used |

Consequences:

- For make, app `+0x10` must equal the `+0` dword of a screen entry or this
  callback changes nothing. The request does not carry that value. INFERRED: it
  is the value that entry received in the server's list record, and app `+0x18`
  should be that entry's index, which keeps the roster in step and keeps slot
  byte `+8` usable by later requests.
- For delete, the matching screen entry is replaced by the reply record, so
  the reply supplies the content of the emptied slot. This reply path leaves the
  old entry in the lobby roster. The delete route then requests a new list,
  which replaces that roster
  ([character list after a delete](lobby-delete-list-refresh.md)).
- For actions 1 to 4, a zero count leaves the result list empty. Each callback
  then takes its range failure call `0x009D22B4` before reading the first
  record. INFERRED: a success reply for these actions needs a nonzero count.
- For action 6, the reply does not supply the new retainer name. The same
  receive method accepts `0x0017` retainer records and keeps the operation
  running
  ([parser](retainer-lobby-record-consumers.md#parser-and-distribution)).
  INFERRED: a server delivers the new name in `0x0017` before `0x000E`.

## Not established

- The meaning of app `+0x0C` in the request, and of app `+0x08` in the reply.
- What a retail server placed in any reply field, and the length it sent.
- The meaning of the `pid` and `tkt` labels beyond the uses above.
- Screen actions taken by the make completion after success. Delete and rename
  are on [character list after a delete or rename](lobby-delete-list-refresh.md).
- Whether the sequence is filtered before the operation receives a reply.

## Reproduction

```text
ghidra decompile 0x00DAA190
ghidra disasm 0x00DAA1FF -n 200
ghidra decompile 0x00DAAC30
ghidra disasm 0x00DAAC30 -n 330
ghidra disasm 0x00DA79D0 -n 130
ghidra disasm 0x00DA7C90 -n 130
ghidra disasm 0x00DA7EE2 -n 260
ghidra decompile 0x00DA5190
ghidra disasm 0x006B0BD9 -n 40
ghidra disasm 0x006B0C90 -n 130
ghidra disasm 0x006B0EF5 -n 30
ghidra decompile 0x0088B6D0
ghidra disasm 0x00889D00 -n 80
ghidra decompile 0x0088E450
ghidra decompile 0x0088E870
ghidra x-ref to 0x00DA4AE0
ghidra x-ref to 0x00862850
llvm-objdump -d --no-show-raw-insn ffxivgame.exe
```

Decompile each wrapper and callback in the action table, and read the callback
table at `0x01056A4C`.
