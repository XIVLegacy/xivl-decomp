# Group store internals

The group store pages leave a shared set of items open: what the per member
maps of a group record hold, who reads a member entry key, which callers of the
request routine `0x006C72E0` put c2s `0x0133` on the wire, when two script
predicates answer true, what the `_group` type bytes mean to native code, and
what the request key and the name byte of a member row are. This page records
what the binary settles for each and what stays open.

It adds to these pages and does not repeat them:

- [Client group store transaction](group-store-transaction.md) for the header,
  rows, apply rule and the `0x0133` insert route
- [Group member demotion and presence updates](group-member-demotion.md) for
  the two predicates and the type byte table
- [Content group member rows](content-group-member-rows.md) for the entry kinds
- [_onUpdateMember fire sites](../event/on-update-member-fire-sites.md) for the
  two walks that read the maps
- [Sync writer](sync-writer.md#member-storage-and-pointer-consumers) for the
  member record and its three byte vectors
- [Group work request source](group-work-request-and-current-consumer.md) and
  [client update requests](client-update-requests.md#0x0133-group-work-request)
  for the `0x0133` payload and `_updateWork` arguments
- [Actor work request queue](work-request-queue.md) for the c2s `0x012F` sender
  `0x00767C00`

## Binary and method

The executable is FINAL FANTASY XIV 1.23b `ffxivgame.exe`, 15996808 bytes,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
PE32 image base `0x00400000`. Addresses are VAs.

- Instructions were read with `llvm-objdump -d` over the PE.
- Caller sets come from a Python scan of `.text` for `E8` and `E9` rel32
  operands, and stored addresses from a Python scan of the whole file for the
  little endian dword. Data bytes were read with Python through the PE section
  table.
- zword decompilation of `0x00D038C0` and `0x00D037A0` served as a lead. Each
  cited step was then read from the disassembly.
- Sample values come from `xivl-captures:derived/payload_samples.json`,
  `samples.s2c`. These are published samples, not the whole corpus, and their
  text bytes are scrubbed.

No client code ran.

- STATIC: read from instructions or data at the cited address.
- INFERRED: a reading that the instructions do not state by themselves. Every
  claim that rests on the samples is INFERRED.
- UNPROVED: not established.

`C`, `P` and the group record offsets are those of the
[store transaction page](group-store-transaction.md#binary-and-method). An
entry is one `0x10` byte member entry of the record vector at `+0x84..+0x88`.

## Verdict

| Claim | Tier |
| --- | --- |
| The map at group record `+0xA4` is keyed by the member key that `0x006D3FE0` returns and holds one pointer per member, to a `0x30` byte member work record | STATIC |
| `0x0134B370` is a static, empty member work record. Its address is stored as the value of a listed member that has no record of its own | STATIC |
| The container at record `+0xCC` is keyed by member index and holds work records written for an index past the member vector. The only site that creates one is `0x006C8C20`, reached only from `SharedWork` slot 27 through `0x006C97A0` | STATIC |
| A parked `+0xCC` record is not returned to `SharedWork` slots 22 to 26 until a replacing header lists a member at that index | STATIC |
| `0x006C72E0` reaches the `0x0133` builder on every call. It has no early return, no `/_init` test and no queue | STATIC |
| `GroupBase._updateWork` sends one c2s `0x0133` per call | STATIC for the path from `0x006E8A4D`, INFERRED for the binding of `0x006E8890` to the Lua name |
| The submit `0x004D6D30` hands the record on only when the dword at `+0x174EC` of its receiver is nonzero | STATIC |
| A request marker for `/_init` in a group work stream sends c2s `0x0133`. The same marker in an actor work stream sends nothing | STATIC |
| `0x00CC7190` answers true only for a key whose bits `0xF0F00000` equal `0xA0F00000` | STATIC for the compare and for the three insert sites of the class map. A store to an existing node outside those sites was not found |
| The allocator `0x00D038C0` draws its class `0x0F` keys from that range | STATIC |
| Every key of that range is one the client allocated for itself | UNPROVED |
| Native code reads the type bytes `+0x24` and `+0x25` only as whole bytes, against 15 and, in one routine with no caller found, against 11 | STATIC for the byte operand hits in the two address ranges scanned |
| No bit of those bytes has a separate native meaning | INFERRED |
| The byte at s2c `0x018B` application `+0x15` is not read on the route `0x004DD15D` -> `0x006C5240` | STATIC for that route. A second consumer of the packet was not searched for |
| The header route uses the request key only as the key of the pending request map, and the four lookup callers are the only callers of `0x006D04A0` | STATIC |
| The request key has no other native consumer | INFERRED |
| The key dword at header `+0x00` is the zone id | INFERRED from samples |
| Player row `+0x0C` and `0x018B` `+0x14` are one per character value | INFERRED from samples |

## Member work records

### The map at +0xA4

STATIC. `0x006D3FE0` switches on the kind byte at entry `+0x0C`. For the four
kinds 0 to 3 it returns the dword at `+0x04` of the object that entry `+0x08`
points to, for kinds 2 and 3 through one more pointer
(`0x006D4021..0x006D4054`). This page calls that dword the entry key. The
[content rows page](content-group-member-rows.md#consumers-of-the-entries)
reads it as the member actor id. Every keyed lookup found in the container at
record `+0xA4` goes through `0x006D1170` with that key, and every store found
goes through `0x006D9180`, which inserts a node when the key has none and
returns the address of the dword at node `+0x0C`. That dword is the value.

The value is a pointer to a member work record. `0x006C8AC0` takes a member
index, reads the entry key (`0x006C8B34`) and looks it up (`0x006C8B56`). When
the key has no node, or the node value is the address `0x0134B370`
(`0x006C8B90`), it allocates `0x30` bytes (`0x006C8BBB`), runs the record
constructor `0x006C4930` on them (`0x006C8BD4`) and stores the pointer under
the key (`0x006C8BEB..0x006C8BF0`). Otherwise it returns the node value. The
constructor clears three begin, end and capacity triples at `+0x04`, `+0x14` and
`+0x24` (`0x006C4963..0x006C4992`). The [sync writer page](sync-writer.md#member-storage-and-pointer-consumers)
describes the three byte vectors and their readers.

INFERRED. The map answers two questions at once: whether a key is known to the
record, by the presence of a node, and where the member's synced work bytes
are, by the value.

### The static record 0x0134B370

STATIC. `0x0134B370` lies past the file backed part of `.data`. The static
initializer at `0x00F17C80` runs the same constructor `0x006C4930` on it and
registers `0x00F32AA0` for exit, which runs the record destructor `0x006C23B0`
on it (`0x00F17C80..0x00F17C8F`, `0x00F32AA0..0x00F32AA5`). The address occurs
five times in the file: those two, and three users.

| Site | Use |
| --- | --- |
| `0x006C8F51` in `0x006C8E40` | Stored as the value of each entry of the held record whose key has no node |
| `0x006C8B90` in `0x006C8AC0` | A node with this value is treated like a missing node, and a heap record replaces it |
| `0x006CB172` in the group record destructor `0x006CB090` | A node with this value, or with a null value, is not freed. Any other value is destroyed with `0x006C23B0` and released (`0x006CB172..0x006CB194`) |

INFERRED. It is a shared empty record that marks a listed member with no work
record of its own. No write of work bytes through it was found. `0x006C8AC0`,
the routine through which the `SharedWork` slots get a record, replaces it
before returning.

### Who writes a value

STATIC. `0x006D9180` has six callers.

| Site | Value stored |
| --- | --- |
| `0x006C8BEB` in `0x006C8AC0` | A new heap record |
| `0x006C8F4C` in `0x006C8E40` | The address `0x0134B370` |
| `0x006C9053` and `0x006C93C6` in `0x006C8E40` | The value of the held record's node, stored in the incoming record. The first site stores under the same key. The second stores under the key that the name comparison path selected (`0x006C93BB..0x006C93CE`). The held node is then set to zero (`0x006C9068`, `0x006C93DA`) |
| `0x006CAA2C` in `0x006CA8B0` | The value of the node of the old key, stored under the new key after the old node is erased with `0x006D0D30` (`0x006CAA10..0x006CAA35`) |
| `0x006CCE64` in `0x006CCD00` | The value of a `+0xCC` node, see below |

INFERRED. A node of a live record holds a nonzero value. The only zero stores
found are the two in `0x006C8E40`, on the held record, and the null result of
a failed allocation at `0x006C8BBB` or `0x006C8C85`. This bears on one open
item of the [fire sites page](../event/on-update-member-fire-sites.md#open):
the second pass of `0x006CD160`, which selects nodes of the held record with a
nonzero value, is read as seeing the members that `0x006C8E40` did not carry
over by either of its two stores.

### The container at +0xCC

STATIC. `0x006C8C20` looks its argument up in the container at record `+0xCC`
(`0x006C8C52..0x006C8C5B`). On a miss it allocates and constructs a `0x30`
byte record the same way and stores it under that argument through
`0x006D9250` (`0x006C8C85..0x006C8CBA`). Its one caller passes a member index,
not an entry key.

Its only caller is `0x006C97A0` (`0x006C97DC`), which resolves a member work
record for the `SharedWork` slots:

1. It calls `0x006C1510` on the object at `SharedWork +0x04` with a pointer to
   `SharedWork +0x08` and returns 0 when the result is null
   (`0x006C97A4..0x006C97B8`). The result is used as the group record.
2. It calls `0x006C8AC0` with the index (`0x006C97C4`). That routine returns 0
   when the index is at or past the entry count (`0x006C8AE9..0x006C8B08`).
3. On 0 it returns 0 unless its second argument is nonzero
   (`0x006C97CF..0x006C97D3`). Only then does it call `0x006C8C20`.

`0x006C97A0` has six callers, one in each of the `SharedWork` slots 22 to 27
of vtable `0x00FD4334` (`config/ffxivgame.vtable_slots.jsonl`, and the six
dwords at `0x00FD438C`). Slots 22 to 26 push 0 as the second argument
(`0x006C993A`, `0x006C99BA`, `0x006C9A3A`, `0x006C9ABA`, `0x006C9B3A`). Slot
27, `0x006C9BB0`, copies its source buffer into the vector at record `+0x24`
(`0x006C9C56..0x006C9C77`). It computes the argument itself
(`0x006C9BCF..0x006C9C16`):

- 0 when the index is below the entry count of the group record
- otherwise 1 when any byte of the source buffer is nonzero, and 0 when every
  byte is zero or the length is zero

So a record is parked under `+0xCC` only when a slot 27 write carries a nonzero
byte for a member index at or past the entry count of the group record. A
write of zeros to such an index gets no record and copies nothing
(`0x006C9C24..0x006C9C28`). Slots 22 to 26 never reach `0x006C8C20`, so a
parked record is not returned to them.

STATIC. `0x006CCD00` is the consumer, on the header apply for a group already
held. `New` and `Old` are as on the
[fire sites page](../event/on-update-member-fire-sites.md#input-and-method).

- It returns at once when `Old +0xD8` is zero (`0x006CCD32..0x006CCD38`).
- For each index from the entry count of `Old` up to the entry count of `New`
  that has a node in `Old +0xCC`, the node value is stored in `New +0xA4`
  under the key of the entry of `New` at that index, and the node is erased
  from `Old +0xCC` (`0x006CCDC0..0x006CCE86`).
- Every node left in `Old +0xCC` is then stored in `New +0xCC` under its index
  (`0x006CCEE1..0x006CCF5E`), and the node list of `Old +0xCC` is emptied
  without freeing the values (`0x006CCF60..0x006CCFA4`).

So a parked record is carried from the held record to its replacement, and it
binds to the entry that a replacing header lists at its index when that index
lies at or past the entry count of the held record. The destructor
`0x006CB090` frees whatever is still parked when the group record dies
(`0x006CB240..0x006CB28F`).

INFERRED. The pair lets a server send a group work stream that covers member
slots before the header that lists those members. The order a retail server
used is not established.

## Readers of the entry key and the member index

STATIC. `0x006D3FE0` has nine call sites and no stored address.

| Site | Routine | Use |
| --- | --- | --- |
| `0x006C32BD` | `0x006C3240` | Membership test |
| `0x006C3396` | `0x006C3320` | Index of the first entry with a given key, or -1 |
| `0x006C8B34` | `0x006C8AC0` | Member work record by index, above |
| `0x006C8EF0`, `0x006C90D8` | `0x006C8E40` | Map preparation on a replacing header |
| `0x006CA998` | `0x006CA8B0` | [Online status apply](group-member-demotion.md#online-status-apply-0x006ca8b0) |
| `0x006CCE35` | `0x006CCD00` | Key of the new entry at a parked index |
| `0x006CD21F`, `0x006CD33C` | `0x006CD160` | The two [member walks](../event/on-update-member-fire-sites.md#0x006cd160-flag-1-then-flag-0) |

STATIC. `0x006C3320` compares the first dword of its second argument with each
entry key in order and returns the first index (`0x006C336A..0x006C33EB`). It
has one call site, `0x006C3772` in `0x006C3720`, and one jump, from the thunk
`0x006C3560`, which loads the record from a holder first.

| Reached from | Routine |
| --- | --- |
| `0x006C3772` | `0x006C3720`, below |
| `0x00574054`, `0x0057408F` | The [`0x018D` member lookup](s2c-018d-client-consumer.md#member-lookup-behind-text-and-layout) |
| `0x006FFDAD`, `0x006FFDEA`, `0x006FFE32` | `_isExistInWorldMember`, `0x006FFD10` |
| `0x006FFF65`, `0x006FFFA6`, `0x00700009` | `_isMember`, `0x006FFED0` |
| `0x00577560` | `0x005774F0`. No rel32 call or jump and no stored address reaches it |

### The display name route 0x006C3720

STATIC. `0x006C3720` walks the node list at `+0x14` of its receiver and takes
the record at node `+0x18` (`0x006C3727..0x006C376D`). For each record in which
`0x006C3320` finds the key it calls `0x00700760` with the index
(`0x006C3769..0x006C37B1`), the routine that raises
`_onUpdateMemberInformation` with the index plus one
([group information callbacks](../event/group-information-callbacks.md#member-information-index)).
Between the lookup and the call it tests neither the work context state
`+0x4C`, nor a type byte, nor the ready latch `+0xF6`.

It is entered through the thunk `0x006C3E40`, which loads the first dword of
its receiver (`0x006C3E40`) and whose two callers are `0x006FB1AC` and
`0x006FB3E1`. Both follow a call of `0x00CC7A90` with a string built from the
literal `_onUpdateDisplayName` at `0x00FD44F8` (pushed at `0x006FB157` and
`0x006FB379`, calls at `0x006FB17A` and `0x006FB3A3`). Both load the receiver
from `+0xE4` of an object held in `EBX` (`0x006FB1A5`, `0x006FB3DA`). At the
second site `EBX` is the dword at `+0x04` of the object that `0x00CC7510`
returns a pointer to (`0x006FB3BB..0x006FB3C2`).

INFERRED. The object that the
[display name page](../resource/display-name-id-zero.md) calls a display name
sink at core work `+0xE4` is the group manager `M` of
[One registry](group-occupancy-apply.md#one-registry). The reading rests on the
shared offset `+0xE4`, on the thunk loading a first dword as `M` holds `C`, and
on the walk of a list at `+0x14`. That the `EBX` object is the one
`0x00773270` fills was not traced here. On that reading, when an actor's
display name is set or resolved, every held group that lists that actor id
raises `_onUpdateMemberInformation` for its slot. Unlike `0x006C33F0`, the
route has no state 2 test and no type byte test between the lookup and the
call.

## Which callers of 0x006C72E0 send 0x0133

STATIC. `0x006C72E0` has two arms, chosen by byte `+0xAC` of the target
(`0x006C734C`). Both end at `0x006C74D6`, and the call of the builder
`0x0075E950` at `0x006C74E7` follows with no branch between. The routine has no
other exit before it. The builder writes type `0x133` and size `0x38`
(`0x0075EA09`, `0x0075EA11`) and has no branch around its submit call at
`0x0075EA26`. So every call of `0x006C72E0` that returns builds one `0x0133`
record and submits it.

The submit `0x004D6D30` loads the dword at `+0x174EC` of its receiver. When it
is zero the routine returns 0 in `AL` and nothing is handed on. Otherwise it
jumps to `0x004E0240` (`0x004D6D30..0x004D6D41`). What lies behind that jump
is outside this page.

The scan finds six calls and one jump.

| Site | In | Sends when |
| --- | --- | --- |
| `0x006C8E1C` | `0x006C8CF0` | A group is inserted and its work context `+0x18` is nonzero. Target `/_init`. See [the insert route](group-store-transaction.md#when-0x0133-is-sent) |
| `0x006C81BF` | `0x006C8060` | s2c `0x0007`, for a kept type 80001 group that lists the local player and has context `+0x18` nonzero. Target `/_init` |
| `0x006C87C5` | `0x006C84A0` | A group work stream holds a request marker, below. Target as decoded |
| `0x006C7A96` | `0x006C7A80` | `GroupBase._updateWork` is called. Target from the script arguments |
| `0x006C7566`, `0x006C7576`, `0x006C75A2` | Wrappers `0x006C7550`, `0x006C7570`, `0x006C7580` | Never, as far as the scan shows. No rel32 call or jump and no stored address reaches any of the three |

### The stream marker

STATIC. The group stream parser `0x006C84A0` reads a tag byte and compares it
with the bytes at `0x00FE059B`, `0x00FE05A0` and `0x00FE05A1`
(`0x006C85B4..0x006C85D6`), which hold `0x60`, `0x82` and `0xA4`. A tag in
`0x60..0x81` or at `0xA4` and above builds a target of `tag - 0x60` or
`tag - 0xA4` bytes through `0x00CCAC60` (`0x006C8721..0x006C875B`) and calls
`0x006C72E0` at `0x006C87C5`. No test of the target or of the context state
lies between.

The actor work stream has the same request bands, and its parser calls the
sender `0x00767C00` at `0x00775531`
([re-request by the parser](work-request-queue.md#re-request-by-the-parser)).
That sender returns without sending for `/_init`, see the table below.

The band `0x82..0xA3` is the completion band. Only there does the parser
compare the decoded target with the two objects at `0x0134C4B0` and
`0x0134C504`, and only when the context state `+0x4C` is 1
(`0x006C8614..0x006C8647`). Both addresses lie past the file backed part of
`.data`. The linked pages read the pair as the `/_init` target.

### _updateWork on a group and on a chara

STATIC. `0x006E8890` reaches `0x006C7A80` at `0x006E8A4D`. Before the call it
reads its argument cells. The conditional branches found are bounds tests on
the cell vector and the compare of the byte at cell array `+0x2C` with 6 at
`0x006E897D`. Each of them rejoins the path to the call. `0x006C7A80` is nine
instructions up to and including the call, then a return, with no branch
(`0x006C7A80..0x006C7A9B`). So a call of `0x006E8890` that returns from its
argument reads sends one c2s `0x0133`, at once. The address of `0x006E8890`
is loaded once, at `0x0073EF67`. Its binding to the name
`GroupBase._updateWork` is taken from the linked pages and is INFERRED here.

The native of the same Lua name on `CharaBaseClass` is a different path. The
[work request queue page](work-request-queue.md#request-queue) traces it to
`0x00767FC0` and the sender `0x00767C00`, whose builder `0x0075E770` writes
type `0x12F` and size `0x38` (`0x0075E822`, `0x0075E82A`). Three things that
path does have no counterpart in `0x006C72E0`.

| Step | Chara path | Group path |
| --- | --- | --- |
| Target equals `/_init` | `0x00767C00` compares the target with `0x0134C4B0` and its member with `0x0134C504` and returns without sending when both match (`0x00767C33..0x00767C52`) | No compare. The insert and `0x0007` routes pass `0x0134C4B0` itself as the target |
| Requests of the self player | Serialized through the deque at `+0x24`. With the deque not empty the request is appended, or dropped when already queued, and nothing is sent (`0x00768024..0x007680BF`) | No queue. Each call sends |
| Opcode | c2s `0x012F` | c2s `0x0133` |

## The two script predicates

### 0x00CC7190

STATIC. The chain `0x00CC7190` -> `0x00CD80F0` -> `0x00D035D0` and its two
tests are on the
[event base callback page](../event/event-base-callback-arguments.md#runeventfunction-binding).
Three facts fix the key range.

- The class byte compared at `0x00D035F5` is the byte at `0x0130D426`, which
  holds `0x0F` in the file. The address occurs five times in the file, as four
  reads and one pushed pointer. No store to it was found.
- `0x00D03540` takes the class byte as `(key >> 0x14) & 0xF` (`0x00D03348`),
  looks it up in the map at classifier `+4`, and compares
  `key & 0xF0F00000` with the dword at node `+0x0C` (`0x00D035AD..0x00D035B9`).
- The node is created by the key allocator `0x00D038C0` when the class has
  none, with the value `(class + 0xA00) << 0x14` (`0x00D03911..0x00D03948`).
  `0x00D03A50` creates it the same way (`0x00D03AA3..0x00D03ADD`). For class
  `0x0F` the value is `0xA0F00000`.

So the predicate is true exactly for keys whose bits `0xF0F00000` equal
`0xA0F00000`, once class `0x0F` is registered. The mask leaves bits 24 to 27
free, so the accepted keys are `0xA0F00000` to `0xA0FFFFFF` and the same range
under each other value of those four bits. `0x00D038C0` hands out a key by
counting up from the stored base plus one until a value is unused in the map
at classifier `+0x2C` (`0x00D03970..0x00D039BB`). Its caller at `0x00CD9B4E`
passes a pointer to the byte `0x0130D426` as the class (`0x00CD9B44`).

STATIC. The insert routine of the class map, `0x00D04090`, has three callers.
Two are the sites above. The third is in `0x00D04A50` at `0x00D04AA8`, a find
or insert that stores 0 and returns the address of the value. Its one caller,
`0x00D03BE1`, passes class byte 0 and stores `0xA0000000` through the result
(`0x00D03BDC..0x00D03BE6`). So every insert of class `0x0F` stores
`0xA0F00000`. The other callers of the lookup `0x00D03DC0` on this map
(`0x00D0356A`, `0x00D03640`, `0x00D036AA`) only read the node.

INFERRED. The predicate marks the key range that the client's own allocator
draws from. It does not show that every key in the range was allocated by the
client. The `xivl-captures:studies/director-wire-identity` page names a static
actor key `0xA0F1B0D1` of the same form.

For the [demotion route](group-member-demotion.md#script-finalize-0x006cb080)
this means a control whose key is in that range is never passed to
`0x0075BEA0` when its script is finalized, and every other key can be.

### 0x00CC72A0

Already established: it reads byte `+0x7D` of the script instance record that
`0x00CD7A30` resolves. The record constructor clears the byte and the
activation `0x00CE1DD0` stores its argument there
([gate writer candidates](../actor/run-event-gate-candidates.md#traced-writers),
[callers of the activation](../actor/run-event-gate-candidates.md#explicit-activation-and-fresh-records)).
So `0x00766F00` binds group entries for a control only after its script
instance has been activated with a nonzero byte.

## Type bytes of the kind record

STATIC. The loader `0x006C9CF0` builds a row record at `ESP +0x294`
(`0x006C9E94`), requests `_group` columns 6 and 7 (`0x006C9EAA`, `0x006C9EB5`)
and stores the results at record `+0x24` and `+0x25` (`0x006C9EBB`,
`0x006C9ED7`, after allowing for the pushes pending at each store). The record
sits at node `+0x10` of the kind map, so the same bytes appear as `+0x34` and
`+0x35` of a node.

The disassembly of `0x006BF000..0x006DC000` and `0x006FF000..0x0070B000` was
searched for every byte operand at those four displacements on a single
register other than `ESP`. Word and dword operands that would cover the bytes
were not searched. These are the hits read as the kind record or its node.

| Site | Operation |
| --- | --- |
| `0x006C3466`, `0x006C347B` | Compare with 15, `_onUpdateMemberInformation` gate of `0x006C33F0` |
| `0x006C3608`, `0x006C360E` | Compare with 15, occupancy apply |
| `0x006C36FE`, `0x006C370F` | Compare with 15, hold for a referenced group |
| `0x006CD955`, `0x006CD989` | Compare `+0x25` with 15, discard of a group the player is not in |
| `0x006BFC82`, `0x006BFC92` | Compare with 15 in two accessors, `0x006BFC80` and `0x006BFC90`. No rel32 call or jump and no stored address reaches either |
| `0x006C5C45` | Compare `+0x24` with 11 |
| `0x006D728D..0x006D7298` | Copy of both bytes in the record copy |
| `0x006D7BEB`, `0x006D7BEE` | Clear of both bytes in the record constructor |
| `0x0070051C`, `0x00700522` | Selectors 6 and 7 of `GroupBase._getProperty`, pushed to Lua as integers |

The search has four more hits at `+0x24`: stores of a register at `0x006C7B61`
and `0x006CAD72`, a compare with 0 at `0x006CC64B` and a store of 1 at
`0x006CC6D9`. INFERRED: they belong to other objects. At the first two sites
the same base holds pointers at `+0x0C` and `+0x10` that are released or
cleared (`0x006C7B3B..0x006C7B55`, `0x006CAD43..0x006CAD4B`), where the kind
record holds column values (`0x006C9FA3`, `0x006C9FB5`). The last two are in
one routine, on its receiver. Their owners are not identified.

No hit is a `test`, an `and` or a shift. Two accessors return the
whole record. `0x006C1460` (callers `0x006CD950`, `0x006CD984`) feeds the
discard test above. `0x006C2140` is called at `0x007004B1` by the
`_getProperty` native above and at `0x006E21FB` by a reader of the word table
at record `+0x18` (`0x006E2206..0x006E222C`), which touches neither byte.

So native code separates the values 15 and not 15, and nothing else, on every
path that has a caller. The values 0, 7 and 11 of the
[type byte table](group-member-demotion.md#type-bytes-by-group-type) behave
alike there.

The compare with 11 is in `0x006C5B30`. It walks the store, tests each group
with `0x006C3B30` (`0x006C5BB8`), and for a group whose node byte `+0x34` is 11
calls `0x00782ED0` on a local list (`0x006C5C45..0x006C5C82`). In the sheet
only types 20001 and 20002 hold 11.
The routine is entered through the thunk `0x006C7AA0`, which nothing found
reaches.

INFERRED. The bit patterns of 7, 11 and 15 suggest a mask, but no native
instruction reads a single bit. A script could read the bytes through
`_getProperty(6)` and `_getProperty(7)`. The five decoded call sites all pass
selector 0 (`xivl-client-structs:docs/stub-overload-native-contract.md`,
"Group kind record"). So no shipped reader of the individual bits is known.

STATIC. Columns `0x14` to `0x17` fill record bytes `+0x27` to `+0x2A`
(`0x006C9FD3..0x006CA01B`). In the same two address ranges the hits at those
displacements that are read as the kind record are the record copy
(`0x006D72A2..0x006D72C2`), the clear in the record constructor
(`0x006D7BF4..0x006D7BFD`) and selectors `0x14` to `0x17` of `_getProperty`
(`0x007005DB..0x007005EA`). The same search also hits compares with 0 and
stores at `+0x28` and `+0x29` in container code, among them
`0x006D2E1F..0x006D2F1B`, `0x006C25ED`, `0x006C39A0` and `0x006D5412`.
INFERRED: those are flag bytes of tree nodes, not kind record bytes.

## Request key, name byte and the unread byte

### Request key

STATIC. The header route `0x006CC070` reads the dwords at header `+0x08`,
`+0x0C` and `+0x00` at two sites and at both passes them only as the key of an
insert into the pending request map at `P +0x30` (`0x006CC121..0x006CC13D`,
`0x006CC2EA..0x006CC306`, insert `0x006D75F0`). The routine never passes the
header pointer itself to a callee, so the request object does not receive
them. The lookup `0x006D04A0` has four callers, at `0x006C1A2D`, `0x006C1C57`,
`0x006C2A7B` and `0x006C3A1D`. The
[store transaction page](group-store-transaction.md#header-0x017c) assigns
them to the member, `0x017D` and `0x017E` routes. The
[carrier snapshot](group-store-transaction.md#carrier-snapshot) copies the key
with the first sixteen application bytes.

INFERRED. No callback and no outgoing packet receives the key. A reader of a
stored map key other than the lookup was not searched for. On that reading its
meaning cannot be read from the client.

INFERRED from the samples. In the 49 sampled `0x017C` headers the dword at
`+0x04` is zero and the dword at `+0x00` takes the values 150, 151, 154, 155,
162, 172, 206 and 244. In the nine captures whose samples also hold s2c
`0x0005`, the header value equals the dword at application `+0x04` of an
`0x0005` sample of the same capture, with one exception: `teleport_to_gridania`
has headers with 154 and 206 and one `0x0005` sample with 206. That dword is
read here as the zone id, so the key dword is read as the zone the transaction
was built for. The u64 at `+0x08` differs between the headers of one capture
and its upper dword lies in `0x1534..0x153B`. The
`xivl-captures:studies/director-wire-identity` page calls it a sequence or
session value.

### Name byte

STATIC. Player row `+0x0C`
([rows](group-store-transaction.md#player-member-rows-0x017f-to-0x0182)) and
`0x018B` application `+0x14`
([fields](group-layout-apply.md#application-fields), `0x006C52EE`,
`0x006C5304`) both become byte `+0x58` of a member name descriptor. The
[display name page](../resource/display-name-id-zero.md#payload-layout)
records a byte at the same offset of the name structure that a display name
packet fills, and follows it into element 4 of the text context of a name
lookup. For a group member the reader recorded on the
[member name getters page](../event/group-member-name-getters.md) is the
string arm of `_getMemberDisplayName`. No other reader was searched for here.

INFERRED from the samples. The byte follows the character, not the packet or
the group.

| Packet | Samples | Values |
| --- | --- | --- |
| `0x017F` rows | 44 rows in 29 packets | `+0x0C` is 0 in 40 rows and 1 in 4. `+0x0D` is 1 in 33 rows and 0 in 11 |
| `0x018B` | 31 | `+0x14` is 0 in 27 and 1 in 4. `+0x15` is 1 in all 31 |

One member id carries 0 in every row and every `0x018B` that names it, and
another carries 1 in every one. The 11 rows with `+0x0D` zero share one actor
id, a zero name id and layout id -1. What the two values of the name byte
select is UNPROVED.

### 0x018B +0x15

STATIC. The route is `0x004DD15D` -> `0x005763A0` -> `0x006C5DF0` ->
`0x006C5240`. Each of the three routines is reached by one rel32 call or jump
and no stored address. `0x006C5240` reads `+0x08`, `+0x0C`, `+0x10`, `+0x14`
and the text at `+0x16` (`0x006C5292..0x006C535A`) and passes the record start
to the updater constructor `0x006C4890`. That constructor hands it to the base
constructor `0x006D6E20`, which reads `+0x00` and `+0x04`
(`0x006D6E55..0x006D6E64`). Neither stores the pointer. No instruction on the
route reads a byte at `+0x15`. Whether the dispatch at `0x004DD15D` is the only
consumer of the packet was not checked here.

INFERRED. The `0x018B` tail has the layout of a player row tail: a name id,
then a layout id, then one byte for the descriptor, one further byte and the
name text. In a row the further byte is the presence flag `+0x0D`. In the
samples the `0x018B` byte is always 1. So `+0x15` is read as the same flag,
sent and ignored.

## Leads for a server

These are readings of the static paths, not observed behaviour.

- A `/_init` request marker in a group work stream makes the client send
  `0x0133` for `/_init` again. A server that answers every `/_init` request
  with a stream that itself ends in such a marker would be asked without end.
  The actor work path drops the same marker.
- Work bytes sent for member slot `N` of a group that lists fewer members are
  kept only when one of them is nonzero, are unreadable until a later header
  lists a member at slot `N`, and then belong to whichever member that is.
- On the INFERRED reading of the display name route,
  `_onUpdateMemberInformation` can reach a group script whose work context is
  not in state 2, through a display name change of one of its members.
- A group type whose byte for the viewer is 0, 7 or 11 gets the same native
  treatment on every path found with a caller. Only 15 passes the compares.
- The byte at `0x018B` `+0x15` does not change a member's presence. Only a
  kind 14 header does that
  ([status apply](group-member-demotion.md#online-status-apply-0x006ca8b0)).

## Open

- Whether a key in the `0xA0F` range can also come from the server, and so
  whether `0x00CC7190` separates client allocated keys from all others.
- Which objects the allocator call at `0x00CD9B4E` creates, and the class
  byte the other caller of `0x00D038C0` passes (`0x00CD9861`).
- Whether the object whose `+0xE4` the display name callers load is the one
  `0x00773270` fills.
- Whether any consumer of s2c `0x018B` other than the route through
  `0x004DD15D` exists, and whether any code reads a stored request key of the
  map at `P +0x30` other than the lookup `0x006D04A0`.
- Which objects the four further `+0x24` byte hits at `0x006C7B61`,
  `0x006CAD72`, `0x006CC64B` and `0x006CC6D9` belong to.
- What the name byte selects in the text rows that read element 4, and what
  the scripts do with the second result of `_getMemberDisplayName`. The decoded
  script bodies were not read.
- Whether the key word equals the zone id in every capture. Only the published
  samples were read, and the `0x0005` field was not traced in the client here.
- What the u64 at header `+0x08` is.
- Whether a retail server sent work for member slots ahead of their rows, and
  whether any capture holds a `/_init` request marker in a group stream.
- What lies behind `0x004E0240` and when the dword at `+0x174EC` is zero.
- A reader of `_group` columns 6 and 7 outside the two address ranges scanned
  or through a word or dword operand, and any script that passes selector 6
  or 7.
- The purpose of the unreached routines `0x005774F0`, `0x006C5B30`,
  `0x006BFC80`, `0x006BFC90` and the three wrappers of `0x006C72E0`. A vtable
  or table reference built at run time is not excluded by the scans.
- The name comparison path of `0x006C8E40` (`0x006C9074..0x006C93A4`), which
  can also move a value between keys.

## Reproduction

```text
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0x6c72e0 --stop-address=0x6c75b0 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0x75e950 --stop-address=0x75ea42 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0x4d6d30 --stop-address=0x4d6d44 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0x767c00 --stop-address=0x767e90 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0x767fc0 --stop-address=0x7680d0 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0x6c84a0 --stop-address=0x6c8ac0 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0x6c8ac0 --stop-address=0x6c8cf0 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0x6c4930 --stop-address=0x6c49b0 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0x6c97a0 --stop-address=0x6c9c90 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0x6ccd00 --stop-address=0x6cd160 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0x6cb090 --stop-address=0x6cb2a0 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0x6c3320 --stop-address=0x6c37d0 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0x6fb100 --stop-address=0x6fb3f0 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0x6c5b30 --stop-address=0x6c5ca1 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0x6c9cf0 --stop-address=0x6ca270 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0x6c5240 --stop-address=0x6c5400 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0xd03340 --stop-address=0xd03610 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0xd038c0 --stop-address=0xd03b20 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0xd03b80 --stop-address=0xd03c00 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0xd04a50 --stop-address=0xd04ad2 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0x6c4890 --stop-address=0x6c4930 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0x6d6e20 --stop-address=0x6d6e8f ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0x6cc070 --stop-address=0x6cc380 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel --start-address=0xf17c80 --stop-address=0xf17c96 ffxivgame.exe
```

Scan `.text` for `E8` and `E9` rel32 operands that resolve to `0x006C72E0`,
`0x006D3FE0`, `0x006C3320`, `0x006C3560`, `0x006C3E40`, `0x006C97A0`,
`0x006C8C20`, `0x006D9180`, `0x006D04A0`, `0x00D04090`, `0x00D04A50` and each
routine named as unreached.
Scan the file for the dwords `0x0134B370` and `0x0130D426`. Read the byte at
`0x0130D426` and the three bytes at `0x00FE059B`, `0x00FE05A0` and
`0x00FE05A1`. For the sample rows, read `samples.s2c` of
`xivl-captures:derived/payload_samples.json` for `0x017c`, `0x017f`, `0x018b`
and `0x0005`, with the application starting sixteen bytes into each sample.
