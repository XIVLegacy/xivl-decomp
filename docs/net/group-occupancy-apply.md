# Group occupancy pair apply

Each client group record holds a pair of dwords at `+0x68` and `+0x6C` that
names another group, the pair `_getOccupancyGroup` reads. This page records how
s2c `0x0187` and the `0x017C` group header write that pair, when a change raises
a script callback, and which registry the group getters walk.

## Binary and method

The executable is FINAL FANTASY XIV 1.23b `ffxivgame.exe`, 15996808 bytes,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
PE32 image base `0x00400000`. Addresses are VAs. Ghidra 12.1.4 disassembly,
cross references and memory reads through the `ghidra` CLI supplied the
instructions and data. STATIC means read from instructions or data. The sheet
values come from the `_group` sheet of an installed 1.23b client, extracted with
the `xivl` command of xivl-tools.

Below, `C` is the group container the receive path reaches, as defined by the
[shared work page](../event/group-shared-work-system.md), and `P` is `[C+8]`.

## Route from 0x0187 to the group record

STATIC. A record offset in this table is an offset in the `0x0187` application.

| Step | Sites |
| --- | --- |
| `0x004DC690`, `0x00576390` and `0x006C8340` pass the record to `0x006C6B20` with `P` | route |
| `0x006C6B20` builds a `0x98` byte `PropertyUpdater` (constructor `0x006C5460`, vtable `0x00FD41E4`) and queues it at `P+8` | `0x006C6C4D..0x006C6C54` |
| The updater keeps record `+0x00` and `+0x04` at `+0x10` and `+0x14`, and record `+0x10` and `+0x14` at `+0x88` and `+0x8C` | `0x006C5460`, base `0x006D6E20` |
| `0x006CDF20` stages the queued updater and `0x006CDA80` calls its vtable slot `+0x30` with `C`, which reaches `0x006C3570` | `0x006CDAEB..0x006CDAFC`, `0x006C3AC0` |
| `0x006C3570` finds the group record in the map at `C+0x14` by the pair at updater `+0x10`. No record, no write | `0x006C3580..0x006C35BF` |
| It finds the kind record of the group's kind (record `+0x04`) in the map at `[C+4]+8` | `0x006C35C2..0x006C35D9` |
| When the identity at `C+0x20` is a member of the group (`0x006C3240`) the kind record byte `+0x24` is read, else byte `+0x25`. Only the value `0x0F` reaches `0x006C0080` | `0x006C35F9..0x006C361C` |
| `0x006C0080` stores updater `+0x88` and `+0x8C` at group record `+0x68` and `+0x6C` when they differ | `0x006C00A6..0x006C00BE` |

The kind record bytes `+0x24` and `+0x25` are `_group` columns 6 and 7
(`xivl-client-structs:docs/stub-overload-native-contract.md`, "GroupBase
_getProperty"). Row 10002, the monster party kind, holds 15 in both, so a held
monster group takes every `0x0187`. Row 10001 holds 15 and 7.

So the occupying group id of `0x0187` is the u64 at application `+0x10`, and
the occupied group is named by the u64 at `+0x00`. A zero id at `+0x10` stores
a zero pair.

`0x006C0080` has one other direct caller, `0x006C5750` (site `0x006C57EA`),
slot `+0x30` of the `EntryLinkShellBuilder` vtable `0x00FD447C`. When
`0x006C1510` finds the group, it builds a `PropertyUpdater` from the fields at
`+0x08` and `+0x68` of the record the builder holds at `+0x38` and calls
`0x006C0080` without the kind byte test above.

## Application fields and the name

STATIC, from `0x006C6B20`, `0x006C5460`, `0x006D6E20` and `0x006C0080`.

| Offset | Width | Use |
| --- | --- | --- |
| `0x00` | u64 | Group to change |
| `0x08` | 8 | Not read by this route |
| `0x10` | u64 | Occupying group id |
| `0x18` | u32 | Name id. Zero is stored as `-1` |
| `0x1C` | text | Name string |

The packet also renames the group at `0x00`. `0x006C0080` compares only the
name string with the record's (`0x00445DB0`). When the strings differ it copies
the name id, the string and the two descriptor bytes. A packet that differs
only in name id changes nothing about the name. A packet with an empty string
replaces a nonempty stored string. This happens behind the same kind record
test as the pair write.

## Notification and sync state

STATIC. `0x006C0080` also stores the record name. When the pair or the name
changed and the WorkSync state at `[[group+0xA0]+0x4C]` is 2, it calls
`0x00709CA0`, which raises `_onUpdateGroupInformation`
(`0x006C00F9..0x006C012E`, see the
[group information callbacks](../event/group-information-callbacks.md)). In any
other state the store is silent.

STATIC. `0x006C0140` sets the state to 2 (`0x006C017C`) when an applied work
target equals the target object at `0x0134C4B0`. Its initializer `0x00F195C0`
builds it from the strings at `0x00FE0593` (empty) and `0x00FE0594` (`_init`),
the `/_init` target. `0x006C8CF0` sets 2 at once for a group with no synced
property, see the
[work nesting page](../script/work-nesting-arrays.md#gates-on-the-invocation).

## The header writes the same pair

STATIC. `0x006CC070` builds the group request from a `0x017C` application. It
passes application `+0x38` (`0x006CC294`) through `0x006CBEE0` to the group
record constructor `0x006CBDD0`, which stores those eight bytes at record
`+0x68` and `+0x6C` (`0x006CBE1E`, `0x006CBE2C`).

For a header of a group already held, `0x006CDA80` calls `0x006CD8E0`
(`0x006CDCC1`), which calls `0x006DB9A0` (`0x006CDA49`). That routine calls
`0x006CD7D0` (`0x006DB9E0`, `0x006DBA20`) for each of its two record slots that
holds both an incoming and a held record. `0x006CD7D0` keeps the new record. It
moves the WorkSync and operator objects to it, compares the old pair with the
new one (`0x006CD819..0x006CD842`) and calls `0x00709CA0` at state 2. A resent
header therefore replaces the occupancy pair with its own `+0x38` value, zero
included.

## One registry

STATIC. `0x0057A3C0` publishes `C` at `H+0x18` (`0x0057A73B`, `0x0057A769`),
wraps it with `0x006BFDA0` into a four byte object `M` whose first dword is `C`
(`0x0057A93C..0x0057A942`), and passes `M` to `0x00773270` (`0x0057A9E9`),
which stores it at `+0xE4` (`0x0077336B`). The registry at `+0xE4` that the Lua
group natives walk is the container the receive path writes.

STATIC. The two getters the depiction judge uses read it so.

| Native | Rule | Sites |
| --- | --- | --- |
| `_getGroup` | Walks the map of `C` in key order and returns the first record whose kind equals the argument and whose member entries hold the receiver identity | `0x006C4560`, `0x006C3E50`, `0x006C3B30` |
| `_getOccupancyGroup` | Looks up the receiver record pair `+0x68` and `+0x6C` in the map of `C`. A missing record, or one that fails the validity test `0x006CB950`, gives nil | `0x00700680..0x007006EC` |

The member entries of a content group, whose rows arrive in `0x0183` to
`0x0186`, are built from the row actor id: `0x00576320`, `0x006C3100` and
`0x006C1C00` pass the row to the `EntryBuilder` (vtable `0x00FD442C`), whose
`0x006CD680` and `0x006CC760` make an actor entry for a bound actor and a
pending entry otherwise. The readiness test `0x006CB5F0` resolves pending
entries. The [member rows page](content-group-member-rows.md) gives the exact
conditions.

## Open

- Whether a retail capture holds a `0x017C` header with a nonzero `+0x38`.
- The meaning of the kind record values other than 15.
- When a retail client asks for the `/_init` work of a group it holds, beyond
  the cases of the [header request page](group-header-request.md).

## Reproduction

```text
ghidra disasm 0x006C6B20 -n 90
ghidra disasm 0x006C5460 -n 40
ghidra disasm 0x006C3570 -n 62
ghidra disasm 0x006C0080 -n 62
ghidra disasm 0x006C0140 -n 30
ghidra disasm 0x00F195C0 -n 20
ghidra disasm 0x006CC070 -n 170
ghidra disasm 0x006CBDD0 -n 40
ghidra disasm 0x006CD7D0 -n 90
ghidra x-ref to 0x006CD7D0
ghidra decompile 0x006DB9A0
ghidra x-ref to 0x006C0080
ghidra disasm 0x006C5750 -n 60
ghidra disasm 0x0057A93C -n 50
ghidra disasm 0x006C3E50 -n 80
ghidra disasm 0x00700680 -n 50
```
