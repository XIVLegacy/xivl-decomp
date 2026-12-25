# _onUpdateMember fire sites

The client raises the Lua callback `_onUpdateMember` from three native
routines. All three are reached from one place only, the update arm that runs
when a group header is applied for a group id the store already holds. This
page records the three literals, the call chain down to that arm, which
members are selected, the receiver and the argument vector of each variant.

The sibling callbacks `_onUpdateMemberInformation`,
`_onUpdateGroupInformation` and `_onUpdateGroupCurrent` are on the
[group information callbacks page](group-information-callbacks.md). The update
arm itself is on the
[group store transaction page](../net/group-store-transaction.md#what-the-apply-does-to-the-store)
and in
[a header for a group already held](../script/work-nesting-arrays.md#a-header-for-a-group-already-held).
The member entry kinds are on the
[content group member rows page](../net/content-group-member-rows.md#what-one-row-becomes).
The operator types and their appenders are in
[operator vector](event-base-callback-arguments.md#operator-vector). The three
fire routines and their two selectors are listed in
`xivl-client-scripts:docs/guildleve-party-continuity.md`, section "Native
group consumers", which leaves the carried byte and the callers open. This
page adds those.

## Input and method

The input is retail 1.23b `ffxivgame.exe`, image base `0x00400000`, size
15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`. Addresses
are VAs. Instructions were read with `llvm-objdump -d` over the PE. The
literal bytes and every caller set were read with Python over the file: a scan
of `.text` for `E8` and `E9` rel32 targets and a scan of the whole file for
the absolute address. zword decompilation of `0x006CCD00`, `0x006CD160` and
`0x006C8E40` served as a lead and each cited step was then read from the
disassembly. No client code ran.

- STATIC: read from instructions or data at the cited address.
- INFERRED: a reading that the instructions do not state by themselves.
- UNPROVED: not established.

`New` is the incoming group record and `Old` the held record with the same
group id, as the update arm `0x006CD7D0` receives them (`ECX` and third stack
argument). An entry is one `0x10` byte member entry of the record vector at
`+0x84..+0x88`, with a pointer at `+0x08` and a kind byte at `+0x0C`.

## Verdict

| Claim | Tier |
| --- | --- |
| Three separate copies of the literal `_onUpdateMember` exist, each with one reference | STATIC |
| The three fire routines are reached only through `0x006D3B20`, whose callers are `0x006CCD00` and `0x006CD160`, both called only from the update arm `0x006CD7D0` | STATIC |
| No fire happens unless the work context state `+0x4C` of the group equals 2 | STATIC |
| Every variant dispatches through `0x00CC7A90` with two operators. The second is always a boolean | STATIC |
| The first operator is an object, a string or nil, chosen by the member entry kind and not by the group type | STATIC |
| The boolean is 1 for a member selected from `New` and 0 for a member selected from `Old` | STATIC |
| The boolean means joined (1) or left (0) | INFERRED |
| None of the routines listed in [reach](#which-groups-reach-it) reads the group type at record `+0x04` | STATIC |
| No group type test lies anywhere between the update arm and the script call, including the callees not listed there | UNPROVED |
| The insert arm `0x006CBC90` and the removal `0x006C04E0` are not callers of `0x006D3B20` | STATIC for the caller set, see [reach](#which-groups-reach-it) |

## Literals and fire routines

STATIC. The three literals are separate 16 byte strings, `_onUpdateMember`
plus a NUL, at `0x00FD48F8`, `0x00FD4908` and `0x00FD4918` (Python read of
`.rdata`). Each address occurs once in the file, as the immediate of a `PUSH`.

| Literal | Pushed at | Fire routine | Called from | Stack bytes |
| --- | --- | --- | --- | --- |
| `0x00FD48F8` | `0x00700981` | `0x007008B0` | `0x006D038D` in `0x006D0350` | `RET 0x10` |
| `0x00FD4908` | `0x00700AE1` | `0x00700A10` | `0x006D3B7A` in `0x006D3B20` | `RET 0x10` |
| `0x00FD4918` | `0x00700C3E` | `0x00700B70` | `0x006D03A5` in `0x006D0350` and `0x006D3B94` in `0x006D3B20` | `RET 0x0C` |

No other rel32 call or jump targets a fire routine and no absolute copy of
their addresses exists in the file.

The three bodies share one shape. `S` is the first stack argument and `G` the
second.

1. `0x006E23B0` is called with a local holder, `S` and `G`
   (`0x007008F0`, `0x00700A50`, `0x00700BB0`). It is the routine that
   [wraps a group record](../net/group-work-request-and-current-consumer.md)
   as a script object. Inside it the control builder call at `0x006E2490`
   is followed by stores of the two qwords at `G` into the built object at
   `+0x68` and `+0x70` (`0x006E24A4..0x006E24B2`).
2. An empty operator vector is built (`0x0070091B`, `0x00700A7B`,
   `0x00700BDB`) and two operators are appended, see the next table.
3. A string object is built by `0x00447260` from the literal and the dword at
   `0x00F67298`, which holds `0xFFFFFFFF` in the file (`0x0070098A`,
   `0x00700AEA`, `0x00700C47`).
4. `0x00CD2980` on the holder returns `[[holder+4]]`, the built object
   (`0x007009A5`, `0x00700B05`, `0x00700C62`).
5. `0x00CC7A90` is called with `ECX` = `S` and the stack arguments built
   object, name string and operator vector, in that order
   (`0x007009AD`, `0x00700B0D`, `0x00700C6A`).

So all three dispatch through `0x00CC7A90`. None uses `0x00CD0940`.

## Argument vectors

STATIC. The appenders fix the operator type
([operator vector](event-base-callback-arguments.md#operator-vector)).
`0x00748D10` is not listed there. It takes entry 6 of the operator type table
returned by `0x00CCA210` (`0x00748D41..0x00748D64`), the nil entry of that
page.

| Fire routine | Operator 1 | Source | Operator 2 | Source |
| --- | --- | --- | --- | --- |
| `0x007008B0` | Object, `0x00748F20` at `0x00700964` | Third stack argument, a control pointer | Boolean, `0x00748BF0` at `0x00700975` | Fourth stack argument, a byte |
| `0x00700A10` | String, `0x00748C80` at `0x00700AC4` | Third stack argument, a pointer to a string object | Boolean, `0x00748BF0` at `0x00700AD5` | Fourth stack argument, a byte |
| `0x00700B70` | Nil, `0x00748D10` at `0x00700C21` | The address of a local byte at `[ESP+0x0F]` that the routine does not write | Boolean, `0x00748BF0` at `0x00700C32` | Third stack argument, a byte |

The script therefore receives two values after the receiver: the member as an
object, a name string or nil, then a boolean. This agrees with the script
signature `_onUpdateMember(self, actor, value)` recorded in
`xivl-client-scripts:docs/guildleve-party-continuity.md`.

## Selection of the variant

STATIC. Both selectors take a small stack record `T` that the callers build:

| `T` offset | Content | Written at |
| --- | --- | --- |
| `+0x00` | The dword behind the first stack argument of the update arm. `0x00CC7510`, `0x00CC7A50` and `0x00CC7A90` run with `ECX` = `T` and each loads this dword as the `ECX` of its inner calls (`0x00CC7510`, `0x00CC7A58`, `0x00CC7A93`). `0x00CC77F0` is called on `T` after each walk (`0x006CD4E3`, `0x006CD5B0`, `0x006CD0ED`) | `0x006CD436..0x006CD439`, `0x006CD503..0x006CD506`, `0x006CD042..0x006CD04C` |
| `+0x08` | Pointer to `New`. The upper dword of this qword is not initialised for this purpose | `0x006CD445..0x006CD44B`, `0x006CD512..0x006CD518`, `0x006CD055..0x006CD05B` |
| `+0x10` | The u64 behind the second stack argument of the update arm | `0x006CD451..0x006CD457`, `0x006CD51E..0x006CD524`, `0x006CD061..0x006CD067` |
| `+0x18` | Flag byte, see [selection of the members](#selection-of-the-members) | `0x006CD45D`, `0x006CD52A`, `0x006CD06D` |

The fire routines receive `S` = `T` and `G` = `T+8`, and the flag byte as the
boolean (`0x006D037E..0x006D0388`, `0x006D0397..0x006D03A0`,
`0x006D3B6B..0x006D3B75`, `0x006D3B86..0x006D3B8F`). `T+0x08` always points to
`New`, for members taken from `Old` as well, so `0x006E23B0` receives the new
record pointer in every case.

`0x006D3B20` runs with `ECX` = entry and `T` on the stack. It sign extends the
kind byte at entry `+0x0C` (`0x006D3B20`).

| Entry kind | Path | Result |
| ---: | --- | --- |
| 0, 1 | `0x006D0350` with entry `+0x08` (`0x006D3B30`, `0x006D3B42`) | Object or nil, below |
| 2 | Returns (`0x006D3B4D`) | No callback |
| 3 | Loads the record `R` = `[[entry+0x08]]` (`0x006D3B54`). When byte `R+0x61` is nonzero and the first byte of the text behind the string object at `R+0x0C` is nonzero (`0x006D3B56..0x006D3B65`), calls `0x00700A10` with the address `R+0x0C` | String |
| 3 | Otherwise, `0x00700B70` (`0x006D3B94`) | Nil |
| Other | Returns (`0x006D3B52`) | No callback |

`0x006D0350` passes the address `+4` of the pair it is given to `0x00CC7A50`
(`0x006D0356..0x006D035C`) and treats a nonzero result as a control. The dword
at that address is the one `0x006D3FE0` returns as the key of a kind 0 or
kind 1 entry (`0x006D4031`, `0x006D4051`). The
[content rows page](../net/content-group-member-rows.md#what-one-row-becomes)
reads it as the member actor id and `0x00CC7A50` as the control lookup.

| Control | Call | Result |
| --- | --- | --- |
| Found, and it equals the dword at `+0x0C` of the object `[[result]+4]`, where `result` is what `0x00CC7510` returns, or its byte `+0x5C` is nonzero (`0x006D0367..0x006D037C`) | `0x007008B0` with the control | Object |
| Not found, or found with neither condition | `0x00700B70` | Nil |

INFERRED: `R+0x0C` is the member name and `R+0x61` its availability byte, from
the record layout on the content rows page and from the string comparison
`0x00445D20` that `0x006C8E40` makes on the same field
(`0x006C92D0..0x006C92DB`). The `+0x0C` control of the first row is
the local player control, as
[the content rows page](../net/content-group-member-rows.md#what-one-row-becomes)
reads the same test.

## Selection of the members

STATIC. The update arm `0x006CD7D0` computes one byte, `[context+0x4C] == 2`
on the work context it has just moved to `New`
(`0x006CD85B..0x006CD86D`). It then calls, in this order:

1. `0x006C8E40` (`0x006CD87C`), always.
2. `0x006CCD00` (`0x006CD88B`), always, with the byte as fourth argument.
3. `0x00709CA0` under its own test and then `0x006CD160` (`0x006CD8C9`), only
   when the byte is set (`0x006CD890..0x006CD895`).

### State left by 0x006C8E40

`0x006C8E40` prepares the per member maps at record `+0xA4`, keyed by the
entry key that `0x006D3FE0` returns, that the later walk reads. The key is
read here as the member actor id.

- For each entry of `Old` whose actor id has no node in `Old+0xA4`, a node is
  inserted with the value `0x0134B370`, an address constant
  (`0x006C8EF0..0x006C8F51`). After this every entry of `Old` has a node, and
  a node inserted here holds a nonzero value. The value of a node that was
  already present is not changed by this step.
- For each node of `Old+0xA4`, when the membership test `0x006C3240` on `New`
  answers true for the node key (`0x006C9032`), the node value is stored in
  `New+0xA4` under the same key and the old node value is set to zero
  (`0x006C9049..0x006C9068`). When it answers false a name comparison path
  runs, and on a match the value moves the same way under the matched id
  (`0x006C93BB..0x006C93DA`).

So after it a member carried over from `Old` has a node in `New+0xA4`, and a
member of `Old` that was not matched keeps the value its node had in
`Old+0xA4`, which is nonzero when the node was inserted by the first step.
What the values are is not traced
([group member demotion](../net/group-member-demotion.md#not-established)).

### 0x006CD160, flag 1 then flag 0

| Pass | Walk | Entry is selected when | Flag `T+0x18` |
| --- | --- | --- | ---: |
| 1 | Entries of `New` (`0x006CD1D3..0x006CD2A1`) | Its key (`0x006D3FE0`) has no node in `New+0xA4` (`0x006CD23F..0x006CD27A`) | 1 (`0x006CD45D`) |
| 2 | Entries of `Old` (`0x006CD2DB..0x006CD3F3`) | Its key has a node in `Old+0xA4` whose dword at node `+0x0C` is nonzero (`0x006CD35F..0x006CD3C0`) | 0 (`0x006CD52A`) |

Each selected entry goes to `0x006D3B20`, all of pass 1 first
(`0x006CD4C3`) and then all of pass 2 (`0x006CD590`). A pass with no selected
entry builds no `T`.

INFERRED: flag 1 marks a member that the new header adds and flag 0 a member
that the new header no longer lists. The reading rests on the map state above.
The instructions carry no name for the byte.

### 0x006CCD00, flag 1

`0x006CCD00` returns at once when the size dword `Old+0xD8` of the container at
`Old+0xCC` is zero (`0x006CCD32..0x006CCD38`). Otherwise it walks the member
indices from the entry count of `Old` up to the entry count of `New`
(`0x006CCD7D..0x006CCEDB`). For an index that has a node in `Old+0xCC`
(`0x006CCDD0`) it stores the node value in `New+0xA4` under the key of
the entry of `New` at that index (`0x006CCE35..0x006CCE78`), calls
`0x006D0EE0` on `Old+0xCC` with that node (`0x006CCE86`), read as its erase,
and collects the entry (`0x006CCEB6`). When its fourth argument
is nonzero (`0x006CD00C..0x006CD025`) each collected entry goes to
`0x006D3B20` with flag 1 (`0x006CD06D`, `0x006CD0D0`).

Such an entry then has a node in `New+0xA4`, because the store goes through
`0x006D9180`, which inserts a node when the key has none
(`0x006D91DB..0x006D91FE`). So pass 1 of `0x006CD160` does not select it
again. The container at `+0xCC` is the index keyed one that
[the sync writer page](../net/sync-writer.md) lists for this routine. What
fills it is not traced here.

## Which groups reach it

STATIC. The chain is: request apply `0x006CD8E0` -> `0x006DB9A0`
(`0x006CDA49`) -> update arm `0x006CD7D0` (`0x006DB9E0`, `0x006DBA20`) ->
`0x006CCD00` and `0x006CD160` -> `0x006D3B20` -> fire routine. These two sites
are the only callers of `0x006CD7D0`, and `0x006CDA49` is the only caller of
`0x006DB9A0`. `0x006DB9A0` takes the update arm for a slot of its record in
which both dwords of a pair are nonzero, `+0x10` with `+0x2C`
(`0x006DB9C9..0x006DB9D5`) and `+0x14` with `+0x30`
(`0x006DBA09..0x006DBA15`). The
[group occupancy apply page](../net/group-occupancy-apply.md) reads the pair as
an incoming and a held record. The store upsert `0x006CBAC0` is not on this
call path. Its call sites (`0x006DAD4B`, `0x006DAF33`, `0x006DB0AB`,
`0x006DB148`, `0x006DB28B`) lie behind the entries `0x006DACD0`, `0x006DAE90`,
`0x006DB050` and `0x006DB1D0`, which `0x006CD8E0` calls before `0x006CDA49`
(`0x006CDA25..0x006CDA40`). The
[group store transaction page](../net/group-store-transaction.md#what-the-apply-does-to-the-store)
describes that step.

INFERRED from that page: the request is the one that an s2c `0x017C` header
opens, member rows fill and `0x017E` completes. So the callback is raised by a
second complete header, rows and end sequence for a held group id, not by a
member packet alone.

STATIC. None of `0x006CD7D0`, `0x006CCD00`, `0x006CD160`, `0x006D3B20`,
`0x006D0350` and the three fire routines reads record `+0x04`. Their callees,
among them `0x006C8E40`, `0x00709CA0`, `0x006E23B0` and `0x00CC7A90`, were not
checked for such a read. Within the listed routines the variant depends on the
entry kind and the control test only:

| Member entry | First argument |
| --- | --- |
| Kind 0 or 1, control is the local player's or has byte `+0x5C` set | The member's script object |
| Kind 0 or 1, otherwise | nil |
| Kind 2 | No callback for that member |
| Kind 3 with an available, non empty name | The name string |
| Kind 3 without one | nil |

INFERRED consequences, from the row rules on the pages linked above and not
run:

- Party, linkshell, retainer, content and relation groups all take the same
  path when their header is applied again. Which types a retail server
  republished is not established here.
- Content rows `0x0183` to `0x0186` carry an empty name, so a content member
  that is still kind 3 arrives as nil. A named player row for a member with no
  control arrives as its name string.

STATIC for the caller set of `0x006D3B20`: its only callers are `0x006CD0D0`
in `0x006CCD00` and `0x006CD4C3` and `0x006CD590` in `0x006CD160`. The insert
arm (`0x006CBC90`, `0x006C8CF0`) and the removal `0x006C04E0` are reached from
the other branches of `0x006DB9A0` (`0x006DB9EE`, `0x006DBA2E`, `0x006DBA04`)
and are not among those callers.

## Leads for a server

These are readings of the static paths, not observed behaviour.

- A group whose work context state is not 2, for example one still waiting
  for the answer to its `/_init` request, changes members silently.
- Members are announced only by republishing the whole group. The old and new
  member lists are compared by actor id, with a name comparison as the second
  attempt.
- `0x006C3240` answers false until the record's ready latch `+0xF6` is set
  ([content rows](../net/content-group-member-rows.md#consumers-of-the-entries)).
  Whether `New` can reach the update arm with the latch clear, which would
  send every old member through the name comparison, was not traced.
- A member whose entry is kind 2 at apply time gets no `_onUpdateMember`, and
  no later route raises it.
- The first argument for one member can differ between the join and the leave
  of that member, because the entry kind is read from the record that lists
  it.

## Open

- The identity of the dword at `T+0x00` beyond its use as the inner `ECX` of
  `0x00CC7510`, `0x00CC7A50` and `0x00CC7A90`, and what `0x00CC77F0` does to
  `T`.
- What the values of the map at record `+0xA4` are, and what the constant
  `0x0134B370` addresses.
- What fills the container at record `+0xCC` and when its size is nonzero at a
  header apply.
- The name comparison path of `0x006C8E40` (`0x006C9074..0x006C93A4`) is not
  traced here beyond its string comparison call and its final store. Which
  entries it can match is open.
- Whether any callee between the update arm and the script call tests the
  group type.
- Whether a node already present in `Old+0xA4` can hold a zero value when
  `0x006C8E40` starts, which would keep that member out of pass 2.
- Whether the object built by `0x006E23B0` for the receiver is the same script
  object as the control held at record `+0x9C`.
- The gates inside `0x00CC7A90` that can suppress the call.
- Which group types a retail server republished, and whether any capture shows
  a second `0x017C` for a held id followed by a script visible member change.
- The meaning of the boolean in each script class that overrides
  `_onUpdateMember`.

## Reproduction

```text
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0x7008b0 --stop-address=0x700cc0 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0x6d0350 --stop-address=0x6d03b0 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0x6d3b20 --stop-address=0x6d3ba0 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0x6ccd00 --stop-address=0x6cd160 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0x6cd160 --stop-address=0x6cd680 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0x6cd7d0 --stop-address=0x6cd8e0 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0x6c8e40 --stop-address=0x6c9400 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0x6db9a0 --stop-address=0x6dba50 ffxivgame.exe
```

Scan `.text` for `E8` and `E9` rel32 operands that resolve to each routine
address, and the file for each literal address as a little endian dword.
