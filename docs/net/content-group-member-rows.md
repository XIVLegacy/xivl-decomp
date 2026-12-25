# Content group member rows 0x0183 to 0x0186

s2c `0x0183` to `0x0186` add member rows to a group that a `0x017C` header is
still building. This page records their fields, the conditions under which a
row is dropped, the member entry each row becomes, when the group becomes
usable and which client code reads the entries.

## Binary and method

The executable is FINAL FANTASY XIV 1.23b `ffxivgame.exe`, 15996808 bytes,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
PE32 image base `0x00400000`. Addresses are VAs. Instructions and data were
read with Python Capstone x86-32 over the PE and with `ghidra` CLI
disassembly, decompilation and cross references. STATIC means read from
instructions or data. INFERRED marks a reading that the instructions do not
state by themselves.

`C`, `P` and the `0x017C` to `0x017E` routes are those of the
[shared work page](../event/group-shared-work-system.md#per-route-producer-and-update-paths).
Offsets are application offsets, after the game message header.

## Wire fields

STATIC.

| Offset | Width | `0x0183` | `0x0184`, `0x0185`, `0x0186` |
| --- | --- | --- | --- |
| `0x00` | u32 | Request key word | Same |
| `0x04` | 4 | Not read by these routes | Same |
| `0x08` | u64 | Request key pair | Same |
| `0x10` | `0x0C` per row | 8 rows of capacity | 16, 32 and 64 rows |
| `0x70` | signed byte | Row count | No count field |

| Row offset | Width | Use |
| --- | --- | --- |
| `+0x00` | u32 | Member actor id |
| `+0x04` | u32 | Member layout id, see [consumers](#consumers-of-the-entries) |
| `+0x08` | u8 | Only the value 1 is true (`0x006C1CCE..0x006C1CD9`) |
| `+0x09` | 3 | Not read |

The handlers are `0x00576320`, `0x00576330`, `0x00576340` and `0x00576350`,
which reach `0x006C3100`, `0x006C3150`, `0x006C31A0` and `0x006C31F0`. All four
pass the rows to `0x006C1C00`. The last three pass the constants `0x10`, `0x20`
and `0x40` as the count, so every row of the fixed array is processed. The
row loop has no test for a zero actor id. The application must therefore cover
`0xD0`, `0x190` and `0x310` bytes for them (computed from base and stride).

`0x006C3100` sign extends the count byte of `0x0183`. `0x006C1C00` skips the
loop for zero and compares unsigned (`0x006C1C80..0x006C1C85`), with no clamp
to 8. A negative byte therefore runs far past the message.

## When rows are dropped or fail

STATIC.

- **Carrier gate.** Each of the four routes returns without reading a row when
  `[C+0x0C]` is nonzero and its byte `+8` is nonzero. That object is the
  temporary carrier that a type `0x2711` header can create
  ([temporary processor](../event/group-shared-work-system.md#temporary-processor)).
  `0x006C6CA0` sets its byte `+8` to 1 and `0x006C3A60`, reached from `0x017E`,
  clears it. The `0x30` byte member routes retain records for replay through
  `0x006C1040`. These four routes have no call to it, so their rows are lost.
  The gate tests byte `+8` only, not byte `+0x0A`.
- **No pending request.** `0x006C1C00` looks up the request under `P+0x30` by
  the u32 at `0x00` and the u64 at `0x08` (`0x006D04A0`). The request exists
  from its `0x017C` header until its `0x017E`. On a miss the code calls the CRT
  invalid parameter routine `0x009D22B4` and then still dereferences the end
  node (`0x006C1C6B..0x006C1C82`). INFERRED: the routine ends the process and
  does not return ([`0x009D22B4`](../script/native-argument-failure-routes.md#0x009d22b4)). No client was
  run.

A server therefore has to send the rows between the header and the end packet
of that request, with the same key. When a login party sequence has created the
carrier, content rows sent before its `0x017E` are discarded.

## What one row becomes

STATIC. `0x006C1CF7` calls request vtable slot `+0x40`. For `EntryBuilder`
(vtable `0x00FD442C`) that is `0x006CD680`, which jumps to `0x006CC760` on the
group record at request `+0x38`. The row appends one `0x10` byte entry to the
record's vector (begin `+0x84`, end `+0x88`). No search for an existing entry
with the same actor id precedes the append.

Every row carries the name id `-1`, an empty name and a set "name is literal"
byte (`0x006C1CA8..0x006C1CC1`). Rows cannot name a member.

The entry holds a pointer at `+0x08` and a kind byte at `+0x0C`. The kinds are
chosen in this order.

| Order | Condition | Entry kind |
| ---: | --- | --- |
| 1 | Row byte is 1, a Lua control exists for the actor id (`0x00CC7A50`), it casts to `CharaBase`, it is the control at Lua manager `+0x0C` or has byte `+0x5C` set, and `[control+0x60]` has byte `+0x59` set | 0 |
| 1 | Same lookup, a `CharaBase` that fails the rest | 2 |
| 1 | Same lookup, not a `CharaBase`, control byte `+0x5C` nonzero | 1 |
| 1 | Same lookup, not a `CharaBase`, byte `+0x5C` zero | 2 |
| 2 | Actor id equals the local player id (`0x0075BBF0`, `[+0x1783C]`), whatever the row byte | 0 |
| 3 | Row byte is 1 and a `RaptureElement` is registered under the actor id (`0x004D9910`) | 2 |
| 4 | Otherwise | 3 |

The casts are `__RTDynamicCast` calls with the RTTI type descriptors of
`ActorBase` and `CharaBase` (`0x006CCA8F..0x006CCAA8`). Kinds 0 and 1 store
the pair {layout id, actor id} inside the entry and point `+0x08` at it. Kind 2
holds a `0x68` byte heap record (`0x006CFDB0`) that starts with the same two
words and keeps the name fields. Kind 3 holds a `0x6C` byte heap record
(`0x006CF6D0`) with the layout id, the actor id, the name fields, the row byte
at `+0x64` and 1 at `+0x65`.

## When the group becomes usable

STATIC. `0x006CB5F0` is the group record's readiness test. It answers true at
once when byte `+0xF6` is set. Otherwise all of these must hold, and it then
sets `+0xF6`.

1. The entry count equals the u16 at record `+0xF4`, which the header supplies
   from its application word `+0x74` (`0x006CC283..0x006CC2B6`, `0x006CBEA6`).
2. Every entry passes by kind, as below.
3. The group record name is available (record byte `+0x61` nonzero).

| Kind | Readiness |
| ---: | --- |
| 0, 1 | Ready |
| 2 | `0x006D8F30`. A `CharaBase` control that meets the kind 0 test turns the entry into kind 0. A `DirectorBase` control with byte `+0x5C` set turns it into kind 1. With no control and no registered element the entry turns back into kind 3 with record byte `+0x65` clear, and that pass still answers false. In every other case the group is not ready |
| 3 | `0x006D9570`. When record byte `+0x65` is set and an element is registered under the actor id, the entry turns into kind 2 and is tested again. Otherwise the answer is byte `+0x61`, which content rows set |

The count test is equality over all appended entries, across any mix of member
packets. Since `0x0184` to `0x0186` append every row, the header count has to
include unused rows of those packets. Fewer or extra entries leave the group
not ready.

A kind 3 content member whose actor has no registered element does not block
readiness. A member with a registered element but no Lua control that passes
the kind 2 test does. A row byte other than 1 only skips the immediate
classification of steps 1 and 3. The readiness test can still upgrade that
entry later.

The kind 2 test casts a control that is not a `CharaBase` to `DirectorBase` and
reads `+0x5C` of the result with no null test (`0x006D90AB..0x006D90C6`).

## Consumers of the entries

STATIC. `0x006D3FE0` returns an entry's actor id for all four kinds. The layout
id is the first word of the pair or record (`0x006C08A0`).

| Consumer | Reads |
| --- | --- |
| Membership test `0x006C3240` | Actor id. Answers false until `+0xF6` is set |
| `_getMemberLocation`, callback `0x007000A0` (registered at `0x0074D2B0`) | Layout id of the member at the one-based Lua index, returned as an integer |
| `_isMember` `0x006FFED0`, `_isExistInWorldMember` `0x006FFD10` | Member index found by actor id (`0x006C3320`) |
| [Member name getters](../event/group-member-name-getters.md) | Kind 3 gives the entry's name fields, kind 0 the actor's descriptor at `+0x60`, kinds 1 and 2 an empty descriptor |
| [`0x018D` map markers](s2c-018d-client-consumer.md#member-lookup-behind-text-and-layout) | Actor id as key, member name as marker text, layout id as marker `Layout` |
| [`0x018B`](group-layout-apply.md) | Replaces the layout id of one member |

The layout id reader has arms for kinds 0, 1 and 3 only. A kind 2 entry takes
its "bad cast" throw.

So the value the opcode catalog calls a layout id is what scripts receive as
the member's location (INFERRED naming from the native's name). The meaning of
particular values was not traced.

## Capture corroboration

`xivl-captures:studies/director-wire-identity` lists 904 populated `0x0183`
rows. All have the value 1 at row `+0x08`, and a packet holds 1 to 8 populated
rows. That study records no `0x0184` to `0x0186`, and `xivl-opcodes:opcodes.json`
lists no capture observation of them, so their reading above rests on the binary
alone.

## Not established

- What a retail server puts in unused rows of `0x0184` to `0x0186`.
- What sets the byte `+0x59` of the object at `+0x60`, and what besides script
  initialization (`0x00767028`) sets `CharaBase` or `ActorBase` byte `+0x5C`.
- What reads the row byte kept at kind 3 record `+0x64`.
- The other callers of `0x006D3FE0` (`0x006C8AC0`, `0x006C8E40`,
  `0x006CCD00`, `0x006CD160`; `0x006CA8B0` is on the
  [demotion page](group-member-demotion.md)) and of the index lookup `0x006C3320`
  (`0x006C3720`, and `0x005774F0` through `0x006C3560`).

## Reproduction

```text
ghidra disasm 0x006C3100 -n 90
ghidra disasm 0x006C1C00 -n 110
ghidra disasm 0x006CC760 -n 320
ghidra disasm 0x006CFDB0 -n 30
ghidra disasm 0x006CF6D0 -n 30
ghidra disasm 0x006CB5F0 -n 110
ghidra disasm 0x006D8F30 -n 150
ghidra disasm 0x006D9570 -n 70
ghidra disasm 0x006C08A0 -n 100
ghidra disasm 0x007000A0 -n 40
```
