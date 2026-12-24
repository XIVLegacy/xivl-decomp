# Group work request source and current-group consumer

Two group routes were left open by neighbouring pages. The c2s `0x0133`
builder route in [group-header-request.md](group-header-request.md) names
`0x006C7A80` as one caller of `0x006C72E0` without saying which object supplies
the reference pointer. The callback table in
[group-information-callbacks.md](../event/group-information-callbacks.md) names
`0x006C2200` as the only caller of the `_onUpdateGroupCurrent` routines without
saying what it walks. This page records both, and the Lua getters that read the
same current-group state.

## Input and method

The input is retail 1.23b `ffxivgame.exe`, image base `0x00400000`, size
15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`. The
observations come from Ghidra 12.1.4 through ghidra-cli: disassembly of
`0x006C7A80`, `0x006C72E0`, `0x0075E950`, `0x006C2200`, `0x00700E70` and
`0x00700FF0`, `x-ref to` on those addresses and on `0x006E8890`, and a string
search for `_updateWork` and the three callback names. The control id chain,
target forms and getters were also read with zword and `objdump`.

## Work request reference words

`0x006C7A80` has one caller, `0x006E8A4D` in `0x006E8890`, which loads `ECX`
with a control address plus `0x68` (`ADD ECX,0x68` at `0x006E8A4A`) before the
call. The routine `0x006E8890` is referenced as
data at `0x0073EF67` and `0x0073EF9E` in `0x0073EF30`, and that routine holds
the data reference to the literal `_updateWork` (`0x00FD683C`) at
`0x0073F019`. INFERRED: `0x006E8890` is the native bound to `_updateWork` on
the group object. STATIC for the rest of this section.

`0x006C7A80` takes the control address in `ECX` and the work path object as its
stack argument. It loads the object at `[[ECX]+0xA0]` as the receiver of
`0x006C72E0` (`0x006C7A8C..0x006C7A94`) and passes `ECX + 8` as the reference
pointer (`LEA EDX,[ECX+0x8]` at `0x006C7A89`). With the `+0x68` of the caller
the two reference dwords are therefore the control dwords at `+0x70` and
`+0x74`. `0x006C72E0` serializes the path and hands the reference pointer to
`0x0075E950` at `0x006C74E7`, which is the builder of c2s `0x0133`
(`0x00000133` and size `0x38` at `0x0075EA09` and `0x0075EA11`, submitted
through `0x004D6D30`). So this route sends the request at once. It sets no
context state and does not use the
[chara request queue](work-request-queue.md) or its `/_init` early return.

## Control group id

The control dwords `+0x70` and `+0x74` are the low and high dwords of the u64
group id at `0x017C` application `+0x28`. STATIC.

| Step | Sites |
| --- | --- |
| The `EntryBuilder` request keeps the header group id at request `+0x10` and `+0x14`. The header reference (`+0x18` or `+0x20`, see the [apply rule](group-store-transaction.md#apply-rule)) goes to request `+0x28` and `+0x2C` | `0x006CC170..0x006CC17F`, `0x006CC2A5..0x006CC2B6`, `0x006CBF09..0x006CBF1F`, `0x006D6E5C..0x006D6E64`, `0x006D6EC4`, `0x006D6ED1..0x006D6EE7` |
| A copy of request `+0x10` and `+0x14` is the id that reaches `0x006CBC90` and `0x006C8CF0`. The mapping from the local copy to the drain record was not fully derived | `0x006CDB6E..0x006CDB78`, `0x006CBD5C..0x006CBD6A` |
| `0x006C8CF0` builds a 16-byte block: group entry pointer, an unset dword, id low, id high | `0x006C8DC3..0x006C8DE6` |
| `0x006E2510` copies the block to control `+0x68..+0x77`, before `_onInit` is called | `0x006F6DCF`, `0x006E2637..0x006E2645`, `0x006F6E2E`, `0x006F6E66` |

Other traced writes of control `+0x68..+0x77` copy a block into other controls
or zero it (`0x006DD035..0x006DD044`, `0x006DD180..0x006DD1C5`). No traced
route changes the id of an existing control. The search does not cover every
store encoding or block copy. `0x006CD7D0` moves a control to a replacing group
record without rewriting the id.

NOT TRACED. Whether the group entry pointer at control `+0x68` is refreshed
when a replacing header supersedes a held group.

## `_updateWork` arguments and target

STATIC. The native takes `(work, member)` and a third cell, or
`(work, member, first, last)`. It requires three argument cells and reads the
range only when the third cell is not nil (`0x006E88FF`, `0x006E8939`,
`0x006E8970..0x006E8A0B`). It keeps `first - 1` and `last - 1` as 16-bit
values. INFERRED: a two-argument script call works because the binder pads the
omitted cell with nil. That was not traced for this binder.

| Form | 32-byte target |
| --- | --- |
| No range | `work`, `/`, `member` |
| Range | byte `09`, u16 `first - 1`, u16 `last - 1`, `work`, `/`, `member` |

The words are little endian in the arm that runs while the dword at
`0x0134B368` is not positive. That dword is not file backed and every direct
store found writes -1. The rest of the block is zero and no terminator is
added. Nothing checks the length against 32
(`0x006C741E..0x006C74A9`, `0x006CEA20..0x006CEA98`, `0x00CCAAF0..0x00CCAC4C`,
`0x0075E974..0x0075E9B5`).

INFERRED example, derived from the serializer and not captured. For id
`0x2680000000002FE4` and `_updateWork("groupWork", "x")` the application is
`E4 2F 00 00 00 00 80 26`, then `groupWork/x`, zero filled to 40 bytes. With
`first` 1 and `last` 4 the target starts `09 00 00 03 00`.

## Snapshot consumer `0x006C2200`

The s2c `0x018A` route that fills the state is on the
[snapshot page](s2c-018a-current-snapshot.md) and in
[wire-protocol.md](wire-protocol.md). The consumer walks a pending list of
changed keys on the state in `ECX`. STATIC.

- The pending list is a list object at `+0x0C` with its first node pointer at
  `+0x10` and a count dword at `+0x14`. The routine returns at `0x006C23A6`
  when the count is zero. Each node carries a 16-bit counter at node `+0x0C`.
- For each node `0x006D0430` looks the key up in the state. When the lookup
  yields no entry, `0x00700FF0` is called (`0x006C228C`). It resolves the script
  object of the identity passed second to the drain through `0x00CC7A50`,
  requires the byte at `+0x5C` of that object to be nonzero and fires
  `_onUpdateGroupCurrent(key, nil)` (`0x00FD4950`).
- When an entry exists, `0x006C1510` looks its u64 up in the group store of the
  third argument (`0x006C22AE`, `0x006C22B6`). A nonzero result goes to
  `0x00700E70` (`0x006C22F5`), which resolves the same identity, requires the
  same `+0x5C` byte, wraps the record through `0x006E23B0` and fires
  `_onUpdateGroupCurrent(key, group)` (`0x00FD4938`). A zero result, which
  includes a zero id, increments the counter at node `+0x0C` (`0x006C22C9`) and
  keeps the node pending.
- A fired node stores `0x400` in the counter (`0x006C2304`), whether or not the
  script object resolved, so a notification can be lost. After the pass a node
  whose counter compares at or above `0x400` is erased
  (`CMP word ptr [ESI+0xC],0x400` at `0x006C2356`). An unresolved key is
  therefore retried for 1024 passes.

The drain requires only a store record. It does not run the readiness test
that the [getter](#current-group-getters) runs.

### Caller and identity

STATIC. No packet handler calls the drain. The processor tick `0x006CDF20`
calls it at `0x006CE005` as `0x006C2200(C, C+0x20, C)` with the state
`[C+0x10]` in `ECX`, where `C` is the group context. The identity that receives
the callback is the second argument, the address `C+0x20`. While `C+0x20` holds
the null id the tick fills it from the local actor (`0x006CDF93..0x006CDFCE`),
so the receiver is the local player.

The drain does not run while the
[temporary carrier](group-store-transaction.md#carrier-window) exists, while
`C+0x20` is unset and the local actor is not ready, or while `[C+0x10]` is null.
Outer gates at `0x004DA93B` and `0x00578996` can skip the whole path, and the
counters do not advance then. The rate of the tick was not established.

## Current-group getters

STATIC.

- `_getGroupCurrent` (thunk `0x0071DFE0`, selector 0) and
  `_getExtendedTemporaryGroupCurrent` (thunk `0x0071E000`, selector 1) call
  vtable slot `+0x98`. The MyPlayer slot is `0x00706A40`, which reaches
  `0x00701710`. The CharaBase slot is a bare `RET 8`.
- `0x006E2240` overwrites `ECX` before reading the selector, so both natives
  behave the same.
- The getter looks the u32 key up in the snapshot on every call
  (`0x006C17F0`, `0x006C14A0`). A null state, an absent key, a zero id or a
  failed store lookup gives nil. So does a record that fails the
  [readiness test](content-group-member-rows.md#when-the-group-becomes-usable)
  `0x006CB5F0` (`0x00701790..0x007017BB`, `0x006CB950`).
- A second native reader looks up key `0x4E22` (20002) through the same
  registry (`0x00577388..0x005773AC`). Its use was not traced.

The key is the number Lua passes to the getter and the value is a group id. The
registry the getter reads is the one the drain path fills, see
[One registry](group-occupancy-apply.md#one-registry).

## Reproduction

Run `ghidra x-ref to 0x006C7A80` and `ghidra x-ref to 0x006E8890`, then
disassemble `0x006C7A80`, `0x006C72E0` and `0x006C2200` and match the locators.
Run `ghidra find string _updateWork` and `ghidra x-ref to 0x00FD683C`.
Disassemble `0x006C8CF0`, `0x006E2510`, `0x006CDF20`, `0x00701710` and the two
getter thunks.
