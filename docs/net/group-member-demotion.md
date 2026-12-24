# Group member demotion and presence updates

A held group keeps one entry per member row. This page records the native
routines that rewrite entries in place, what calls them, what a rewritten entry
no longer does, how it is bound to an actor again and which group types pass the
type byte gates.

The entry kinds and readiness are on the
[content group member rows page](content-group-member-rows.md). The apply,
removal and `0x0007` routes are on the
[store transaction page](group-store-transaction.md).

## Binary and method

The executable is FINAL FANTASY XIV 1.23b `ffxivgame.exe`, 15996808 bytes,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
PE32 image base `0x00400000`. Addresses are VAs. Instructions were read with
Python Capstone x86-32 over the PE. Direct callers come from a rel32 `E8` and
`E9` scan of `.text`, table references from a dword scan of all sections and
class names from RTTI.

- STATIC: read from instructions or data.
- INFERRED: a reading that the instructions do not state by themselves.
- NOT TRACED: not established.

`C` is the group context and `Y` is the aggregate that holds the current player
([owner join](../event/player-profile-work-accessors.md#owner-join)). To demote
an entry is to replace it with a kind 3 entry that carries the layout id, actor
id and name of the old one.

## Who calls the demotion and status routines

STATIC.

| Routine | Caller chain | Scope |
| --- | --- | --- |
| `0x006CA270` demote by actor id | Request vtable slot `+0x18`, which for `EntryBuilder` (`0x006CAC90`) passes its own group record | Pending requests |
| `0x006CA270` | `0x006CAF10`, from `0x006CB080`, from `0x006E1603` | Every held group |
| `0x006CA590` demote by actor id | `0x006CACB0` (`EntryBuilder` slot `+0x1C`), `0x006CAFC0` (the `0x0007` sweep) and `0x006CA8B0` | Pending requests, held groups, one group |
| `0x006CA8B0` online status apply | `0x006CAEA0`, from `0x006CB070`, the `OnlineStatusUpdater` slot `+0x30` (table `0x00FD4254`) | The held group the updater names |

`0x006CAF10` first calls `0x006C62A0`, which calls slot `+0x18` of each pending
request, then walks the held groups. `0x006CAFC0` does the same with
`0x006C6540` and slot `+0x1C`. Both return at once for a key whose top two bits
are set (`0x006CAF1C..0x006CAF28`, `0x006CAFCC..0x006CAFD8`). The other two
builders hold a no-op in both slots.

### Script finalize, `0x006CB080`

STATIC. The chain above `0x006E1603` is:

| Step | Site |
| --- | --- |
| The `ActorBase` control slot 5 (`0x006F6900`) calls `0x0075BEA0` with the control's actor key when its byte `+0x5C` is set and `0x00CC7190` answers false | `0x006F6A42..0x006F6A5E` |
| `0x0075BEA0` finds the element of the key (`0x004D9910`) and enters `0x004D87E0` | `0x0075BEA0..0x0075BEB4` |
| `0x00574AB0` calls slot 3 of the element's actor implementation | `0x00574AE3..0x00574AEB` |
| `LuaActorImpl` slot 3 `0x00759600` calls `0x006E1580` on the control at implementation `+0x08` | `0x0075960D` |
| `0x006E1580` compares the control's key with `Y+0x10` and, when they differ, calls `0x006CB080` with the manager at `Y+0xE4` | `0x006E15D3..0x006E1603` |

`Y+0x10` is the key of the current player, stored beside the player control by
`0x00758E40`. So the current player is never demoted this way.

INFERRED: another actor's entries are demoted when its script instance is
finalized with the two tests of the first step passing, in the current player's
party as much as in a monster party. The routes that run control slot 5 are not
listed here
([`_delete` and finalize](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/talk-native-contract.md)).

## What a demotion does

STATIC, from `0x006CA270`. `0x006CA590` runs the same steps.

1. Each entry of kind 0, 1 or 2 with the actor id is rewritten as kind 3 through
   `0x006D8B10`. The kind 0 conversion copies the name descriptor of the actor
   control (`0x006D7C30`). It sets record byte `+0x65` only when the name id is
   -1, which is a literal name.
2. When a match was found and the group is ready (`+0xF6`) and has a control,
   `0x006C33F0` is called for the last matched index. It raises
   `_onUpdateMemberInformation` only when the context state is 2 and the type
   byte for this viewer is `0x0F`, see [type bytes](#type-bytes-by-group-type).
3. A group whose type has column 1 false, and that is left with no entry other
   than kind 3 with `+0x65` clear, is queued for removal through `0x006C5020`.

So a group of players is kept when its members leave view, and a monster party
whose monsters are named by name ids is removed when the last one is
finalized.

### A kind 3 entry answers as absent

STATIC. A kind 3 entry answers false to `_isExistInClientMember`
(`0x006D1C10`), so `_getMember` based scripts see no actor. Its actor id is
unchanged, so `_isMember` still finds it.

## Binding an entry to an actor again

STATIC. Held groups are revisited when a script control initializes. The routine
`0x00766F00` walks the pending controls, and for one that passes `0x00CC72A0` it
sets control byte `+0x5C` (`0x00767028`) and calls `0x006C96A0` with its key
(`0x007670A7`). That reaches `0x006C7FC0`, which calls `0x006C75B0` for every
held group. A key whose top two bits are set is skipped.

`0x006C75B0` looks only at kind 3 entries. The record byte `+0x64` is the
presence flag and `+0x65` marks an entry that may be bound.

| Entry and key | Effect |
| --- | --- |
| Same actor id | Goes to the flag test |
| Other actor id, `+0x64` zero, group type 10001, the control casts to `PlayerBase` and its name equals the entry's | The entry takes the new actor id and `+0x64` 1, then the flag test |
| Anything else | Unchanged |

The flag test needs both `+0x64` and `+0x65` nonzero, a control that is the
local player's or has `+0x5C` set, and a cast to `CharaBase` (the entry becomes
kind 0) or else to `DirectorBase` (kind 1). The member callback is then called
through `0x006C33F0` under the [type byte gate](#type-bytes-by-group-type). The
walk of a group ends at the first entry bound.

A demotion through `0x006CA270` or `0x006CA590` builds the kind 3 record with
`+0x64` 1 (`0x006BF570`) and sets `+0x65` only for a kind 0 entry whose name id
is -1. So:

- A demoted member with a literal name, which includes a player, is bound again
  when its actor's script initializes. No new group is needed.
- A demoted member named by a name id, or one demoted from kind 1 or 2, is not
  bound by this route.
- A member taken offline by the status apply below has `+0x64` 0. The same actor
  id is not bound until a later status sets the flag. In a player party a
  different actor id with the same name is bound.

Two other routes turn kind 3 entries into bound ones: the readiness test
`0x006CB5F0`, which returns early once its latch `+0xF6` is set, and the
[layout id apply](group-layout-apply.md#pending-entries-and-party-promotion).

## Online status apply, `0x006CA8B0`

STATIC. The updater is built for a header with change kind 14
([status update arm](group-store-transaction.md#status-update-arm)).
`0x006CAEA0` looks the group id up in the store and passes the held record to
`0x006CA8B0`. Its rows are pairs of actor id and the flag from row `+0x0D`.
Row `i` is applied to member entry `i`, by position, not by actor id.

| Entry at index `i` | Row flag | Effect |
| --- | ---: | --- |
| Kind 3 | Any | The row id is stored at record `+0x04`. The flag is stored at `+0x64`, and the index is noted when it changed |
| Other kind | 0 | The entry's old actor id is demoted through `0x006CA590` with its callback off. The new entry takes the row id and flag 0, and the index is noted |
| Other kind | Nonzero | Nothing is written |

When the row id differs from the entry's, the value held for the old id in the
map at group record `+0xA4` is moved to the row id first
(`0x006CA9A5..0x006CAA35`). What that map holds is NOT TRACED. After the rows,
each noted index goes to `0x006C33F0`, which raises
`_onUpdateMemberInformation` under the gate above. The apply itself adds and
removes no entry and keeps member order. The demotion it calls can still queue a
group whose type has column 1 false for removal.

The `+0x64` byte of a kind 3 entry is what `_isExistInWorldMember` returns
(`xivl-client-structs:docs/binding-map-native-contract.md`). Other kinds always
answer true. INFERRED: the flag is the member's presence in the world, so kind
14 is how a server takes a member offline without resending the group. A status
row with a nonzero flag sets `+0x64` again, and the
[binding route](#binding-an-entry-to-an-actor-again) applies at the next script
initialization of that actor.

## Type bytes by group type

STATIC. The kind record bytes `+0x24` and `+0x25` are `_group` columns 6 and 7.
The member byte is read when the local player is in the group, the other byte
otherwise. The values are from the `_group` sheet of an installed 1.23b client.

| Group type | Column 1 | Column 6 (member) | Column 7 (other) |
| --- | --- | ---: | ---: |
| 10001 player party | true | 15 | 7 |
| 10002 monster party | false | 15 | 15 |
| 10101 | false | 15 | 7 |
| 20001, 20002 | true | 11 | 0 |
| 30001, 30006, 30008 to 30010, 30012 to 30015, 30017, 30018, 90101 | false | 15 | 0 |
| 30002, 30011, 30016 | false | 0 | 0 |
| 30007 | false | 7 | 0 |
| 50001 | true | 15 | 0 |
| 50002 to 50004 | false | 15 | 0 |
| 50005, 50007 to 50009 | true | 0 | 0 |
| 50006 | true | 15 | 0 |
| 80001 retainer | true | 15 | 7 |
| 90001, 90006 | false | 15 | 15 |
| 90002 | false | 15 | 7 |
| 90003 | false | 7 | 15 |
| 90004 | true | 15 | 7 |
| 90005 | true | 15 | 0 |
| 90007 | true | 15 | 15 |

| Gate | Test |
| --- | --- |
| `_onUpdateMemberInformation` after a demotion, status apply or binding (`0x006C3466`, `0x006C347B`) | Byte equals 15 |
| Occupancy apply (`0x006C3608`, `0x006C360E`) | Byte equals 15 |
| Holding a request for its referenced group (`0x006C36FE`, `0x006C370F`) | Byte equals 15 |
| Discarding a group the player is not in (`0x006CD955`, `0x006CD989`) | Column 7 equals 15 keeps it |
| `0x006C5C45` | Column 6 equals 11 |

A group whose byte for the viewer is not 15, such as a member of type 30002,
30007, 30011 or 30016, therefore never raises the member callback from these
routes. The routine around `0x006C5C45` is entered through
`0x006C7AA0`, for which no direct call or stored address was found.

## Not established

- When `0x00CC7190` answers true.
- What the map at group record `+0xA4` holds.
- Whether a retail server resent groups on reappearance. No capture was read
  and no client was run.
- What `0x00CC72A0` tests.
- What the column bits mean. Every traced gate compares the whole byte.

## Reproduction

Disassemble each entry to its return with any x86-32 disassembler:
`0x006CA270`, `0x006CA590`, `0x006CA8B0`, `0x006CAEA0`, `0x006CAF10`,
`0x006CB070`, `0x006E1580`, `0x00759600`, `0x00574AB0`, `0x006F6900`,
`0x006C33F0`, `0x00766F00`, `0x006C7FC0` and `0x006C75B0`.
