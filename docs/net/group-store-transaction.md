# Client group store transaction

The retail client publishes a group from a `0x017C` header, member rows and a
`0x017E` end packet, and removes one on s2c `0x0143`. This page records the
header and player member row layouts, how a request is queued and applied to
the group store, what out of order or incomplete input does, and when the apply
raises callbacks or sends c2s `0x0133`.

Content member rows `0x0183` to `0x0186` are on the
[content group member rows page](content-group-member-rows.md). The queue
classes and addressing are on the
[shared work page](../event/group-shared-work-system.md). The captured
`0x0133` requests are on the [header request page](group-header-request.md).

## Binary and method

The executable is FINAL FANTASY XIV 1.23b `ffxivgame.exe`, 15996808 bytes,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
PE32 image base `0x00400000`. Addresses are VAs. Instructions and data were
read with `ghidra` CLI disassembly and cross references, zword decompilation,
`objdump` and Python Capstone x86-32 over the PE.

The `_group` values are sheet values of an installed 1.23b client, as on the
[occupancy page](group-occupancy-apply.md#binary-and-method).

- STATIC: read from instructions or data.
- MEASURED: read from the published samples of
  `xivl-captures:derived/payload_samples.json`, `samples.s2c`. These are
  samples, not the whole corpus.
- INFERRED: a reading that the instructions do not state by themselves.
- NOT TRACED: not established.

`C` is the group context, `P` is its processor `[C+8]` and `T` is the temporary
carrier `[C+0x0C]`. The group store is the map at `C+0x14`, keyed by the u64
group id. Offsets are application offsets, after the game message header.

## Header 0x017C

STATIC, from `0x006CC070`.

| Offset | Width | Use |
| --- | --- | --- |
| `+0x00` | u32 | Request key word |
| `+0x08` | u64 | Request key value |
| `+0x10` | u32 | [Change kind](#change-kind). Label of this page. Selects the request class and the apply rule |
| `+0x18` | u64 | Reference A, see [apply rule](#apply-rule) |
| `+0x20` | u64 | Reference B |
| `+0x28` | u64 | Group id |
| `+0x30` | u32 | Group type |
| `+0x38` | u64 | [Occupancy pair](group-occupancy-apply.md#the-header-writes-the-same-pair) |
| `+0x40` | i32 | Group name id |
| `+0x44` | text | Group name, NUL ended. The copy has no length bound (`[0x00F67298]` is -1) |
| `+0x64` | 4 u32 | [Chat tokens](#chat-tokens) |
| `+0x74` | u16 | Expected member count, zero extended (`0x006CC283`) |

The request key is (`+0x08`, `+0x00`), all 96 bits (`0x006CC2EA..0x006CC306`).
The member, `0x017D` and `0x017E` routes read the same three dwords and find
the pending request under `P+0x30`. The group id plays no part in that match.

MEASURED. `+0x10` is 0 or 3 and `+0x20` is zero. `+0x18` is zero when `+0x10`
is 0 and equals the group id when it is 3.

### Change kind

STATIC. On the `EntryBuilder` path the kind is stored at request `+0x0C` and is
not passed to the group record constructor `0x006D6E90`
(`0x006CC0BD`, `0x006CBF1F`, `0x006D6E59`). Its readers found are `0x006C5F40`
and `0x006C4AC0`. No callback receives it. INFERRED: there are no other
readers. They were not searched exhaustively.

### Chat tokens

STATIC. Header `+0x64..+0x73` is copied as four u32 into group record `+0x70`
(`0x006CC24F..0x006CC25B`, `0x006D79D0`), and a replacing header replaces them
with the record. A kind 14 header on the
[status update arm](#status-update-arm) does not copy them. Named group records
[`0x0188` and `0x0189`](named-group-record-routes.md#chat-tokens) are a second
source.

The lookup `0x006C7B80` walks the stored groups that list the local player, in
ascending group id (`0x006C7BD9..0x006C7D3D`). The first group whose tokens
contain the value supplies a u16 from its type's table (kind node `+0x28`) at
the token index. The lookup adds the group's rank among the player's groups of
that type, and 9 when the group id is a value in the
[`0x018A` current-group snapshot](s2c-018a-current-snapshot.md) under any key
(`[C+0x10]`, `0x006C7D63..0x006C7EE2`, `0x006C0E00`). There is no member count
test. A matching type with no table or a short one reaches `0x009D22B4`.

- Send: the `_chat` group branch takes token `index - 1` of the supplied group.
  A zero lookup result skips the c2s `0x00C9` emitter
  (`0x006E93B4..0x006E93ED`, `0x006C9690`). The shipped script passes index 1.
- Receive: s2c `0x00C9` application `+0x00` goes through the same lookup, and a
  zero result drops the message (`0x004D8E7B..0x004D8E90`,
  `0x005754E0..0x005754FC`). See
  [wire-protocol.md](wire-protocol.md#world-chat-selected-group-route).

The table values, the display types they give and the linkshell list order
are on [Named group apply and group chat display type](named-group-apply-and-chat-type.md#chat-display-type).

INFERRED: a server should keep tokens distinct across a player's groups,
because a shared value resolves to the lowest group id.

## Player member rows 0x017F to 0x0182

STATIC. The thunks `0x005762E0`, `0x005762F0`, `0x00576300` and `0x00576310`
reach `0x006C2F70`, `0x006C2FE0`, `0x006C3040` and `0x006C30A0`. All four
deliver through `0x006C19D0`.

| Opcode | Rows | Count | Bytes read |
| --- | ---: | --- | --- |
| `0x017F` | 8 of capacity | Signed byte at `+0x190` | Through `+0x190` |
| `0x0180` | 16 | Fixed | `0x310` |
| `0x0181` | 32 | Fixed | `0x610` |
| `0x0182` | 64 | Fixed | `0xC10` |

Rows start at `+0x10` with stride `0x30`. The sizes of the last three are
computed from base and stride.

`0x017F` sign extends its count byte (`0x006C2FB0`). `0x006C19D0` skips the
loop only for zero and then counts unsigned (`0x006C1A54..0x006C1A59`), with no
clamp to 8. A count of 9 or more reads past the eight rows and a negative byte
reads far past the message. The `0x0180` to `0x0182` routes deliver every row,
including unused ones. No test skips a zero actor id.

| Row offset | Width | Use |
| --- | --- | --- |
| `+0x00` | u32 | Member actor id |
| `+0x04` | u32 | Name id. Zero is stored as -1. A result of -1 sets the "name is literal" byte |
| `+0x08` | u32 | Layout id |
| `+0x0C` | u8 | Stored at name descriptor `+0x58`, see below |
| `+0x0D` | u8 | Only the value 1 is true (`0x006C1B6C`) |
| `+0x0E` | text | Name, copied to the first NUL with no length bound, so an unterminated name runs into the next row |

The `+0x0C` byte is stored with the name descriptor (`0x006C1AD9..0x006C1B4A`,
`0x006C0A8F..0x006C0A9E`).
[`_getMemberDisplayName`](../event/group-member-name-getters.md) returns it as
the second value when the name id is -1 (`0x0070030F`). Kind 3 entries copy the
stored descriptor, kind 0 entries read the actor's and kinds 1 and 2 give an
empty one (`0x006BF545..0x006BF548`), so the row byte is visible only through
kind 3 entries.

The `+0x0D` flag takes the role of the content row byte in
[What one row becomes](content-group-member-rows.md#what-one-row-becomes). The
rows reach the same `0x006CC760`, which appends one member entry per row on
every arm. It does not search for an earlier entry with the same actor id.

So a player group is complete only when the appended entries equal header
`+0x74`, across every member packet of the request. With a fixed size opcode
the header count has to equal the whole row capacity.

### Carrier snapshot

STATIC. When the [temporary carrier](../event/group-shared-work-system.md#temporary-processor)
is active (`T` nonnull and byte `T+8` nonzero), all four routes first call
`0x006C1040`.

- It does nothing when `T+4` already holds a snapshot.
- It scans the rows, using the same count, for the first whose `+0x00` is the
  local player id (`0x0075BBF0`). No match keeps nothing.
- On a match it allocates `0x198` bytes, zeroes them, copies application
  `+0x00..+0x0F`, copies that one row to `+0x10` and stores count 1 at `+0x190`
  (`0x006C1095..0x006C1130`).

The normal delivery to `P` then runs only when byte `T+0x0A` is nonzero, which
the carrier's creating header sets when its count is above 1 as a signed word
(`0x006CC5CE..0x006CC5D8`). Otherwise the packet reaches no request at this
point. The `0x0183` to `0x0186` routes have no snapshot and drop their rows.

## Carrier window

STATIC. The carrier is created once per context, by a header of type 10001
under the
[early self conditions](../script/group-control-name-selection.md#early-self-replay-and-member-append).
`0x006CC5B0` replays that header on the carrier's own processor `P'` with the
count forced to 1. The header also goes to `P` only when `T+0x0A` is set
(`0x006CC6D7..0x006CC6E1`).

| Input while `T+8` is nonzero | Effect |
| --- | --- |
| Later `0x017C` | Goes to `P` only, because `C+0x24` is already set (`0x006CC64B`) |
| `0x017D` | Looked up on `P'` with the word at `+0x18` forced to 1 (`0x006C2D30`), and on `P` only when `T+0x0A` is set |
| `0x017F` to `0x0182` | Snapshot, then `P` only when `T+0x0A` is set |
| `0x017E` | `0x006C3A60` replays the snapshot to `P'`, ends the `P'` request named by this packet's key and clears `T+8`. `P` also gets it only when `T+0x0A` is set |

Two consequences follow from those paths.

- `0x006C3A60` reads the snapshot pointer with no null test
  (`0x006C3A66..0x006C3A69`). A `0x017E` that arrives in this window before any
  member row for the local player dereferences null.
- The window belongs to whichever transaction ends first, not to the carrier
  header. INFERRED: between an early type 10001 header and its `0x017E` no
  other group's begin, rows or end may be sent. A `0x017D` or `0x017E` whose
  key `P'` does not hold takes the no pending key path below.

While `T` exists, `0x006CDF20` does not stage or dispatch anything on `P`. It
processes only `P'`, and only after byte `T+9` is set
(`0x006CDF4E..0x006CDF65`). `0x006C0DF0` sets that byte, called from slot 11 of
the `DesktopWidget` control vtable (`0x006E1D30`, call `0x006E1D62`). The first
apply destroys the carrier (`0x006CD8E0`, `0x006CD911..0x006CD930`), after
which `P` runs again.

## Transaction order and failures

STATIC.

| Input | Result |
| --- | --- |
| `0x017D` | Passes the signed word at `+0x18` to the request. `EntryBuilder` ignores it (`0x006C0560` is a bare return) |
| `0x017D` omitted | No effect on an ordinary group |
| Rows between header and `0x017E` | Appended to the pending request, with or without a `0x017D` |
| `0x017D`, rows or `0x017E` with no pending key | Invalid parameter routine `0x009D22B4`, then the end node is still dereferenced. INFERRED: the routine ends the process and does not return ([`0x009D22B4`](../script/native-argument-failure-routes.md#0x009d22b4)) |
| `0x017E` | Sets request byte `+0x3E` and erases the key from the `P+0x30` lookup (`0x006C39F0`) |
| `0x017E` omitted | The key stays in the lookup, so the [processor tick](#processor-tick-gates) evaluates and stages nothing until a [`0x0007`](#removal-by-s2c-0x0007) |
| A second header with a new key | A second, independent request on the queue |
| A second header with the same key | The lookup points to the new request. The old one stays queued and gets no more rows |

The readiness test of an `EntryBuilder`, `0x006CB5F0`, checks the member count,
the entries and the group name
([content page](content-group-member-rows.md#when-the-group-becomes-usable)),
not byte `+0x3E`. The wait for `0x017E` comes from the tick gate below, so a
request is not applied while its key is still in the lookup. An older request
orphaned by a reused key is the exception, and the lookup no longer points to
it.

### Processor tick gates

STATIC, from `0x006CDF20`.

- The tick calls the queue evaluation `0x006C5F40` and the stage step
  `0x006CDD20` only when the lookup count `P+0x38` is zero
  (`0x006CDFE4..0x006CDFF6`, carrier arm `0x006CDF61..0x006CDF7B`). Headers
  insert into the lookup, and `0x017E` and `0x0007` remove
  (`0x006C39CA..0x006C39E1`, `0x006C3A50`). One header without its `0x017E`
  therefore stalls all new queue work: group applies, removals, updaters and
  queued `0x017A` work.
- With a carrier only its processor runs, and only once byte `T+9` is set.
- Without a carrier, while `C+0x20` is unset the tick returns until the local
  player's actor exists with byte `+0x5C` set (`0x006CDF93..0x006CDFB8`).

INFERRED: before a drain the stage step requests the script resource at the
path in the group type's kind record `+0x2C`, and waits for the load callback
`0x006CDE30` when a load is needed (`0x006CDD58..0x006CDEB2`). The callback's
origin was not traced.

### Count mismatch blocks the queue

STATIC. `0x006C5F40` calls the readiness slot of every request on the queue
`P+8` (`0x006C5F80..0x006C5FDA`) and then acts on the front one.
`0x006C4AC0`, which can reorder or merge, acts only when both front
requests are ready. A count test that uses equality never passes once the
entries exceed or fall short of header `+0x74` with all rows sent. Such a
request stays at the front, and every later request on that queue waits behind
it: group headers, `0x0143` removals, `0x0187` updaters and queued `0x017A`
work. A second header for the same group does not supersede it, because that
merge also requires the older request to be ready.

One traced path removes it, and only while its key is still in the lookup.
`0x006C3870`, called first on the `0x0007` route (`0x006C8092`), deletes from
the queue each request that `P+0x30` still names and empties the lookup. No
traced path removes a blocked request that received its `0x017E`.

## Apply rule

STATIC, from `0x006CC149..0x006CC1F7` for headers that build an
`EntryBuilder` and `0x006C517F..0x006C51FA` for `0x0143`. The
[status updater](#status-update-arm) takes flag 1 and does not run this rule.
Each request stores one reference value and one flag (slot 2 and byte `+0x30`).

| Condition, tested on kind, reference A, reference B and group id | Reference | Flag |
| --- | --- | ---: |
| Kind is 0, or A equals the group id, or A and B are both zero | B | 1 |
| Otherwise | A | 0 |

`0x006C5F40` then treats the ready front request as follows. The index table at
`0x006C6290` holds `0,2,2,0,0,1,0,0,1,1,2,0,0,2,0` for kinds 0 to 14, and jump
table `0x006C6284` sends the two nonzero indexes to one target.

- Flag 1 and kind 0, 3, 4, 6, 7, 11, 12 or 14: applied alone. The reference is
  not read (`0x006C6102..0x006C612A`).
- Otherwise a zero reference never applies the request by itself. It goes to
  `0x006C4AC0` (`0x006C61A3..0x006C61A9`, `0x006C6213..0x006C621A`). So kind 1,
  2, 5, 8, 9, 10 or 13 with A and B zero waits for a partner or a fallback, and
  so does a nonzero kind with A zero and B nonzero.
- `0x006C3630` looks the reference up as a group id in the store and then in
  the pair list at `P+0x1C` (`0x006C05E0..0x006C07B9`). A request waiting on
  `P+8` does not count. A kind 5 or 8 condition feeds it: kind 5 or 8, flag 0,
  the own group exists and lists the local player, and the request's slot
  `+0x28` does not (`0x006C61AB..0x006C61ED`). A `BreakupBuilder` always
  answers false in that slot.
- If no referenced group exists, the request is applied alone unless that
  condition holds, in which case it is held. If the group exists, the request
  is held when its type's kind record byte `+0x24` (local player is a member
  of it, or the condition holds) or `+0x25` (otherwise) is `0x0F`.
- A held request has its reference cleared (slot 3). It can then leave only
  through `0x006C4AC0`.

`0x006C4AC0` examines two ready front requests.

| Case | Action |
| --- | --- |
| Same kind and same group id | The older request is deleted |
| Same kind, different ids, different flags | Applied together as one pair |
| Same kind 8, both flag 0 | The second group id is added to the first request's extra id list and the second is deleted |
| Same kind, other equal flags | Both applied, each alone |
| Different kinds | The first later request of the front kind, searched from the third entry, is moved up behind the front one. After more than `0x3C` consecutive evaluations without one, the front request is applied alone. A removal of a type 10001 group is instead noted in the list at `P+0xEC`, which `0x006C5F40` adds to the extra id list of a later front request of type 10001 (`0x006C6024..0x006C60FB`) |

The pair arm does not check that either reference names the other group
(`0x006C4B24..0x006C4CD4`). The removal that the client queues itself
(`0x006C5020`) has kind 0, flag 1 and a zero reference
(`0x006C50D2..0x006C5116`).

INFERRED: the references let a server describe a move between two groups that
the client applies in one step, by two ready requests of one kind (1, 2, 5, 8,
9, 10 or 13) with different group ids and flags. A first request with A and B
zero and a second whose A is the first group's id do not depend on the kind
record bytes. This was not run. The meaning of the individual kind values is
not established.

### Status update arm

STATIC. A header with `+0x10` equal to 14 builds an `OnlineStatusUpdater` in
place of an `EntryBuilder` when `0x006C2640` answers true. It compares header
`+0x74`, as a signed word, with the member count of the same group id
(`0x006C2A38..0x006C2A47`). It takes the newest matching request on the queue
`P+8`. If there is none, or it reports -1, it takes a match in the pair list at
`P+0x1C`, and failing that the held record's entries. An `EntryBuilder` reports
its header count. Unequal counts or an unknown group leave the header on the
`EntryBuilder` path.

The updater's expected count starts at -2 and comes from `0x017D` `+0x18`
(`0x006C3E00`), not from header `+0x74`. It is complete when the rows collected
equal that count (`0x006C01F0`). It keeps each row's actor id and `+0x0D` flag.
For this arm `0x017D` is required.

## What the apply does to the store

STATIC, from `0x006CD8E0`.

**Discard.** When the local identity at `C+0x20` is set, an incoming group whose
type's kind record byte `+0x25` is not `0x0F` and whose members do not include
that identity is destroyed (`0x006CD949..0x006CD9A3`). The store then treats
the request as having no incoming group, so a held group with that id is
removed. `+0x25` is `_group` column 7
([occupancy page](group-occupancy-apply.md#route-from-0x0187-to-the-group-record)):
it holds 15 only for types 10002, 90001, 90003, 90006 and 90007. The member
test answers false unless the ready latch `+0xF6` is set
(`0x006C3265`, `0x006CB745`). Nothing is discarded this way while `C+0x20` is
unset.

**Single current party.** An incoming type 10001 group with a different id than
the held type 10001 group removes the held one (`0x006DAE90`).

**Insert, replace or remove.** `0x006CBAC0` is keyed by the u64 group id.

| Incoming group | Held group with the id | Store | Route and callbacks |
| --- | --- | --- | --- |
| Present | None | Inserted | `0x006CBC90`, `0x006C8CF0`: builds the control, raises `_onInit`, then the [`/_init` test](#when-0x0133-is-sent) |
| Present | Present | Replaced whole, members are not merged | `0x006CD7D0`: the control (`+0x9C`) and work context (`+0xA0`) move to the new record. No `_onInit`, no `0x0133` |
| None | Present | Removed | `0x006C04E0` |
| None | None | Unchanged | None |

A group id of zero destroys the incoming object and changes nothing.

On replace, `0x006C8E40` and `0x006CCD00` run. `0x006C8E40` reaches its
`_onUpdateMemberInformation` calls only when the context state `+0x4C` is 2
(`0x006C950E..0x006C9516`). In that state `0x006CD160` also runs, and a changed
occupancy pair or name raises `_onUpdateGroupInformation` through
`0x00709CA0`. The members that `0x006CD160` and `0x006CCD00` select for
`_onUpdateMember` are STATIC in
[selection of the members](../event/on-update-member-fire-sites.md#selection-of-the-members).
The per member conditions of the `_onUpdateMemberInformation` calls in
`0x006C8E40` were not traced.

## Removal by 0x0143

STATIC. `0x004DD021`, `0x00576240` and `0x006C5DE0` reach `0x006C5150`, which
queues a `BreakupBuilder` (vtable `0x00FD42A4`) on `P+8`. It has no carrier
gate, no key lookup and needs no end packet. It is always ready.

| Offset | Width | Use |
| --- | --- | --- |
| `+0x00` | u32 | Change kind, as header `+0x10` |
| `+0x08` | u64 | Reference A |
| `+0x10` | u64 | Reference B |
| `+0x18` | u64 | Group to remove |

The packet removes the whole group. It names no member. It follows the
[apply rule](#apply-rule), so it takes effect after the requests queued ahead
of it. It yields no incoming group, so a held group with id `+0x18` is removed
and an unknown or zero id does nothing. If a header for the same group and kind
is queued directly ahead of it and both are ready, the header is deleted.

Removal raises `_onFinalize` (`0x006F6ED0`, call `0x006C0509`) and then
releases the control at record `+0x9C`. Removing the last type 10001 group also
sends c2s `0x0130` (`0x006DACD0`, see
[client update requests](client-update-requests.md#0x0130-group-request)).

MEASURED. `+0x00` is 0, 3, 4 or 7. `+0x08` is zero or equals `+0x18`, and
`+0x10` is zero.

## Other entry rewrites

The routines `0x006CA270`, `0x006CA8B0` and `0x006CB080` rewrite entries when an
actor's script is finalized or an online status update applies, and
`0x006C75B0` binds them again when a script initializes, see
[member demotion and presence](group-member-demotion.md).

## Removal by s2c 0x0007

STATIC. The `0x0007` element loop first passes each deleted actor key to
`0x005761D0`, `0x006CAFC0` and `0x006CA590` over the held groups, see
[actor sweep](#actor-sweep). After the loop `0x00575F60` reaches `0x006C8060`.
It first drops the [requests still in the lookup](#count-mismatch-blocks-the-queue),
then walks the held groups.

The kind record byte `+0x26` is `_group` column 1
(`xivl-client-structs:docs/stub-overload-native-contract.md`). Its value in the
installed `_group` sheet is true for types 10001, 20001, 20002, 50001, 50005 to
50009, 80001, 90004, 90005 and 90007, and false for the other rows.

- A group whose type's byte `+0x26` is nonzero is kept. If its type is 80001,
  it lists the local player and its context dword `+0x18` is nonzero, the
  context state is set to 1 and `/_init` is sent again (`0x006C81BF`). Other
  kept types send nothing.
- Any other group is listed for removal unless the local player is not a member
  and `0x006C07F0` is true. That test is true when some entry is of a kind
  other than 3, or is kind 3 with record byte `+0x65` set. A non-member group
  is therefore listed only when it is empty or every entry is kind 3 with
  `+0x65` clear.

The list goes to `0x006C67E0`. It copies the list, lets `0x006C4F40` add ids
from queued requests and calls `0x006C5020` for every entry
(`0x006C69E0..0x006C6A1D`). `0x006C5020` searches the queue and can queue a
`BreakupBuilder`. The conditions of `0x006C4F40` and of that search were not
traced in full. A later header of a removed group inserts it again.

### Actor sweep

STATIC. `0x005761D0` (one direct caller, `0x004DCA8E`) passes the deleted key to
`0x006CAFC0`, which skips keys whose top two bits are set and otherwise calls
`0x006CA590` for every held group (`0x006CB044`). For a group whose byte `+0x26`
is zero and that has no entry other than kind 3 with `+0x65` clear after the
pass, `0x006CA590` calls `0x006C5020` to queue its removal
(`0x006CA626..0x006CA62D`, `0x006CA75C..0x006CA781`, `0x006CA87F`).

INFERRED: the call `0x006D8B10` at `0x006CA72A` turns a matching entry into a
kind 3 entry. The staging record defaults `+0x65` to 0 and the kind 0
conversion sets it only for name id -1 (`0x006BF5C5`,
`0x006D7C86..0x006D7C8D`). So a type 10002 group whose named monsters are all
deleted is removed, and its next header asks again.

## When 0x0133 is sent

STATIC. On insert, `0x006CBC90` builds a work layout when any of four counts of
the group type entry (`+0x14` to `+0x20`) is positive and calls `0x006C8CF0`.
That routine creates the context at group `+0xA0`, builds the control, raises
`_onInit` (`0x006C8DE6`) and only then tests context `+0x18` (`0x006C8DF1`).

| Context `+0x18` | State `+0x4C` | Request |
| --- | ---: | --- |
| Zero | 2 | None |
| Nonzero | 1 | `0x006C72E0` with the group id and `/_init` (`0x006C8E1C`) |

STATIC. `+0x18` counts the container at context `+0x10`, to which the context's
listener slot `0x006C4200` (vtable `0x00FD4324`) appends. The group id passed is
the one of the applied request.

INFERRED: the listener runs while the control is built and initialized, so a
group whose class declares no synced work sends nothing. Its callers were not
traced. All four sheet counts (`_group` columns 16 to 19) are zero for types
10101, 50003, 50004, 50007, 90001, 90002, 90003, 90005 and 90006. That such a
type always ends with `+0x18` zero is not proved.

The other callers of `0x006C72E0` are the `0x0007` route above (`0x006C8060`),
the work stream request marker (`0x006C84A0`) and `GroupBase._updateWork`
(`0x006C7A80`). Their triggers and what the client waits for are on the
[client update requests page](client-update-requests.md#0x0133-group-work-request).
The image also holds calls at `0x006C7566` and `0x006C75A2` and a jump at
`0x006C7576`, in three small wrappers at `0x006C7550`, `0x006C7570` and
`0x006C7580`. No direct call, jump or stored address that reaches the wrappers
was found.
No reply wait, timeout or resend was found. The `0x3C` count in `0x006C4AC0`
paces queued requests, not `0x0133`.

So a group is requested again when it is removed and inserted again, on
`0x0007` for type 80001, on a work stream marker or by script. The insert
route sends no request when:

- the group is never applied: stuck behind a count mismatch, discarded, or still in
  the carrier window
- its context `+0x18` is zero
- the header replaces a held group

A header that replaces a held group is not one of these causes. The
[captured departures](group-header-request.md#departures-from-an-ask-once-rule)
are read against these routes on the header request page.

## Not established

- Retail server behaviour for any of these packets, including which change
  kinds it sends with nonzero references.
- Run time outcomes of the invalid parameter, null and freed memory paths. No
  client was run.
- Captured `0x0180`, `0x0181` or `0x0182`. None is in the published samples.
- The meaning of request key values and of row `+0x0C` values.
- When the processor `P` and its queue are rebuilt.

## Reproduction

```text
ghidra disasm 0x006CC070 -n 250
ghidra disasm 0x006C19D0 -n 200
ghidra disasm 0x006C1040 -n 100
ghidra disasm 0x006CC760 -n 320
ghidra disasm 0x006C5150 -n 90
ghidra disasm 0x006C5F40 -n 280
ghidra disasm 0x006C2640 -n 300
ghidra disasm 0x006C3630 -n 90
ghidra disasm 0x006C3870 -n 140
ghidra disasm 0x006C4AC0 -n 420
ghidra disasm 0x006CD8E0 -n 130
ghidra disasm 0x006CBAC0 -n 140
ghidra disasm 0x006CD7D0 -n 100
ghidra disasm 0x006C8CF0 -n 110
ghidra disasm 0x006C8060 -n 200
ghidra disasm 0x006CDF20 -n 80
ghidra disasm 0x006CDD20 -n 100
ghidra disasm 0x006C7B80 -n 280
ghidra disasm 0x006CAFC0 -n 60
ghidra disasm 0x006CA590 -n 250
ghidra x-ref to 0x006C72E0
ghidra x-ref to 0x006C04E0
```
