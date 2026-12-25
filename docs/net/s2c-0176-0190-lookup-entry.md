# s2c 0x0176 and 0x0190 lookup entry

The work commands of s2c `0x0176` and `0x0190` look their two dword key up in
one container. This page names that container, lists every site that inserts
into it, resolves the virtual call behind the lookup, and records how the
`0x0176` route builds its `_onUpdateWork` call from the entry.

Most of the `0x0190` side is already recorded and is linked, not repeated:

- [Item modifier block and normalItemWork](../script/item-modifier-work.md)
  holds the item work registry, the `Work::Memory::Operator` per item id, the
  body of Operator slot `+0x2C`, and the member offsets of the 64 byte block.
- [Map s2c 0x0190 work block](resolved-payload-fields.md#map-s2c-0x0190-work-block)
  holds the `0x0190` field table and the receiver chain of its command.
- [s2c 0x0176](s2c-00e4-0135-0176.md#s2c-0x0176) holds the `0x0176` payload
  copy and its command queue.

What this page adds is the `0x0176` side of the same lookup, the insertion
census, the registry constructor, and the callback construction.

## Input and method

The target is retail `ffxivgame.exe`, 1.23b build `2012.09.19.0001`, PE32 x86,
`15996808` bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs. No client was run.

`llvm-objdump -d --x86-asm-syntax=intel` over the cited ranges produced every
instruction claim. A Python read of the PE section table and file bytes
produced the vtable word, the string literal, the byte at `0x0130D423`, the
range hashes, and two scans of `.text`: one for `rel32` calls and jumps to a
target together with stored copies of its address in any section, and one for
stores of the form `mov [reg+0x11C], reg`. Neither scan sees a call through a
register. `ghidra` CLI decompilation and cross references and the `zword`
caller index were used as leads only. The RTTI name of vtable `0x0110E2AC`
comes from
[`ffxivgame.vtable_slots.jsonl`](../../config/ffxivgame.vtable_slots.jsonl).

Tiers: STATIC is an instruction or data read. INFERRED is a conclusion drawn
from STATIC items and named in the text. UNPROVED is not established.

| Range | Bytes | SHA-256 |
| --- | ---: | --- |
| `[0x0089B9B0,0x0089B9D9)` | 41 | `9f7c8b63e33c789fe9627b58ce64cf14ac239ad16f169ac7c353519e4829f5c3` |
| `[0x00765C40,0x00765CE2)` | 162 | `b4df6f1b15ad78d310afe346f2d4e58265ad33a159781c18a8e8f406699c4551` |
| `[0x00765CF0,0x00765D80)` | 144 | `ab69cd527509ee3ba0001cd6d2a3c0966efac98d0c6270540e85e26a371aadd4` |
| `[0x006F73B0,0x006F7526)` | 374 | `c19633b0cf988a4f70e026cd089888078d9883f29f7732ad6cc6b506d693cda8` |
| `[0x006E2970,0x006E2AE9)` | 377 | `d7b1942a2b1b49952b84caaac812937077329e6c8904323d8c8214c144eba3c9` |
| `[0x00770F90,0x00771112)` | 386 | `5ba41e462e79769e31f2823a5bb504d0d6420db42d7420746ec4d01d25be08be` |
| `[0x00771120,0x00771230)` | 272 | `a94d8bff8796a2cec2d5a8bbebd3a17c17531a9089eb9d91a46f307ee0371a0c` |
| `[0x0076E210,0x0076E26E)` | 94 | `96b80e9789e8b1bb43262c113fe9425a84b6651b500547d708d0881ee753bb5d` |
| `[0x00CEFB70,0x00CEFBD6)` | 102 | `b9a0ced94592ba762869f00d3a872293500545dfc317403625aa45a62bd4e363` |
| `[0x00CCBAF0,0x00CCBB22)` | 50 | `df5703c5366c7a05711ef446738d08faf59e6b2b91a08a7cf86c57595ecfde71` |
| `[0x00CCC590,0x00CCC71F)` | 399 | `6cee3f074a7889109593a9cc510fbc27d5100d36fdbf81550b4d5fe09e64c086` |
| `[0x00CCBFA0,0x00CCC06A)` | 202 | `024284a608123ac379d63d259e99cda0cb2c0e56d8b7dddee2f89204e38b025c` |

## Verdict

| Claim | Tier |
| --- | --- |
| The `0x0176` command slot `0x0089B9B0` and the `0x0190` command slot `0x0089B9E0` take their lookup receiver from the same chain, `[[[R]+4]+0x11C]` with `R` the result of `0x00CC7510` | STATIC |
| A `0x14` byte registry is built by `0x0076E210` and stored at receiver `+0x11C` in the constructor `0x00773270` (`0x00773546`) | STATIC |
| That store is the only one that fills the `+0x11C` field the chain reads | INFERRED, the other `+0x11C` stores were not classified |
| The registry map at `+0x04` is ordered by the pair (second key dword, first key dword), compared unsigned | STATIC |
| Map nodes are created only through `0x00789610`, whose two callers are `0x00770F90` and `0x00771120` | STATIC for the direct call scan, INFERRED for completeness |
| Both callers store the result of `0x00CCC590` as the entry object. The object that routine returns gets vtable `0x0110E2AC` at `0x00CCBFD5`, and neither cited range stores to its first dword afterwards | STATIC |
| The target of `0x00765C99: CALL EDX` and of `0x00765D49: CALL EDX` is `0x00CCBAF0`, slot `+0x2C` of `Component::Lua::GameEngine::Work::Memory::Operator` | INFERRED from the two rows above |
| The key is the 64-bit item id of a `NormalItem`, first payload dword low and second dword high | STATIC for the registration key, INFERRED for the word order name |
| The 16 payload dwords of `0x0176` replace the `_sync` storage of that Operator, the same 64 byte `normalItemWork` block that `0x0190` writes | STATIC for the identical argument and call shape of the two routes, INFERRED for the destination, which rests on the resolved call target |
| `0x0176` then raises `_onUpdateWork` on a new item control built from the first item object in the entry list, with an empty operand list | STATIC for the call chain, INFERRED for the empty operand list |
| The first list element is the earliest registered object still in the list | INFERRED from the tail append in `0x00770F90` |
| The control fields `+0x64`, `+0x68`, `+0x6C` and `+0x70` are filled from that item object's record at item `+0x08` | STATIC for the stores, the field names come from the linked request page |
| The call between the apply and the callback, `0x00CC7EE0`, runs only while the dword at `0x0134B368` is positive | STATIC |
| An entry whose item list is empty reaches the call of `0x009D22B4` at `0x00765CC7` | STATIC |
| Whether such an entry can exist when a `0x0176` arrives | UNPROVED |

## The registry

STATIC. Slot 9 of `UpdateWorkCommand`, `0x0089B9B0`, and slot 9 of
`ServerOrderUpdateWorkCommand`, `0x0089B9E0`, are the same instruction sequence
apart from the last call target. Each passes its stack argument to `0x00CC7510`
as ECX, loads the dword behind the returned address, then `+0x04`, then
`+0x11C`, and uses that as ECX (`0x0089B9B4..0x0089B9C6`,
`0x0089B9E4..0x0089B9F6`). Each pushes record `+0x10`, the value vector, and
record `+0x08`, the key (`0x0089B9C2..0x0089B9CF`). `0x0089B9B0` calls
`0x00765C40` and `0x0089B9E0` calls `0x00765CF0`. The scan finds no other
caller of `0x00765C40`, and one other caller of `0x00765CF0`, the `NormalItem`
apply at `0x006E9505` that [the item work
page](../script/item-modifier-work.md#applying-the-block) describes.

STATIC. `0x00773270` allocates `0x14` bytes at `0x0077351E`, constructs them
with `0x0076E210` and stores the pointer at its own receiver `+0x11C`
(`0x00773546`). `0x0076E210` initialises the container at `+0x04` through
`0x00787220` and copies the dword behind its argument to `+0x10`
(`0x0076E238..0x0076E24E`). It writes no vtable. The scan finds no other caller
of `0x0076E210`. The receiver of `0x00773270` is the object that [the text
command page](../input/text-command-parser.md) calls CoreWork.

The scan for stores to `[reg+0x11C]` finds 41 sites. One is this store. The
others were not classified by receiver type, so that scan does not by itself
show that no other code replaces the pointer.

`0x00765C40` and `0x00765CF0` pass the address of registry `+0x10` on, to
`0x00CC7EE0` as receiver and, on the `0x0176` route, to `0x006F73B0` as
argument. This page calls that address the engine cell.

### Map order and node layout

STATIC. The find routine `0x00CEFB70` calls the lower bound `0x00CF50C0` and
then rejects the candidate when the key is below it. It compares key `+0x04`
with node `+0x14` first and key `+0x00` with node `+0x10` second, both with
unsigned branches (`0x00CEFB9C..0x00CEFBAB`). The pair therefore orders as one
unsigned 64-bit value whose low dword is the first key dword.

| Node offset | Content | Locator |
| --- | --- | --- |
| `+0x10` | Key, first dword | `0x00CEFBA8` |
| `+0x14` | Key, second dword | `0x00CEFB9F` |
| `+0x18` | Entry object pointer | `0x00765C8C`, `0x00765D3C` |
| `+0x1C` | List of item objects, head pointer at `+0x20`, element count at `+0x24` | `0x007710D2..0x007710FA`, `0x00769F2C` |

`0x00CEFB70` has five direct callers besides the four on this page and the
removal routine `0x00769EE0`. They were not examined.

## Insertion census

The method is a scan for direct calls, tail jumps and stored addresses. A
slot target or an inlined copy of the insert would not appear.

| Routine | Role | Direct callers found |
| --- | --- | --- |
| `0x00788990` | Inserts a built node | `0x0078968F` only |
| `0x00786870` | Builds the key and value pair for a node | `0x0078967B` only |
| `0x00789610` | Find or insert by key, returns the value address | `0x007710A0`, `0x007711F7` |
| `0x00770F90` | Registers an item object | `0x006EFED6`, `0x006EFF6B` |
| `0x00771120` | Get or create by id | `0x006E2806`, `0x006E2A1A` |

No stored copy of any of the five addresses was found.

STATIC. `0x00770F90` reads its key from argument `+0x10` and `+0x14`
(`0x00770FBB..0x00770FBE`). When the key is absent it calls `0x00CCC590` with
argument 0, appends the argument pointer to a new list and stores the object
and the list in a new node (`0x00771036..0x007710A7`). When the key is present
it appends the argument pointer to the entry list and leaves the entry object
alone (`0x007710D2..0x007710FA`). The append passes the list head and the
head's back link to the node builder `0x00778580`, which stores them as the
new node's forward and back links (`0x007785CE..0x007785DD`), so the new node
sits at the tail. INFERRED: the first element is the earliest registered
object that is still in the list.
`0x00771120` returns node `+0x18` when the key is present and otherwise makes
an entry whose object comes from `0x00CCC590` with argument 0 and whose list
is empty (`0x007711A3..0x007711F7`).

The two callers of `0x00770F90` are the `NormalItem` constructor `0x006EFE70`
and its copy routine `0x006EFF00`, and the two callers of `0x00771120` are the
control creators `0x006E2770` and `0x006E2970`. Their roles are recorded on
[the item work page](../script/item-modifier-work.md#work-objects-by-item-id).
The constructor passes the registry it has just stored at item `+0xC0` and the
item itself (`0x006EFEB2..0x006EFED6`), so the key is item `+0x10` and `+0x14`,
the fields that page names the 64-bit item id.

STATIC. `0x00CCC590` allocates `0x50` bytes, constructs them with
`0x00CCBFA0` (`0x00CCC63D..0x00CCC686`) and returns that object
(`0x00CCC68B`, `0x00CCC709`). `0x00CCBFA0` writes
`0x0110E2AC` at `0x00CCBFD5`, and no later instruction of either range stores
to the first dword of the object. The callees of the two ranges were not
read for such a store. The vtable catalog names `0x0110E2AC`
`Component::Lua::GameEngine::Work::Memory::Operator`. The file dword at
`0x0110E2D8`, slot `+0x2C`, is `0x00CCBAF0`.

`0x00CCC590` has a third direct caller, `0x006C8D6F`, in the group creation
routine `0x006C8CF0`. That routine does not call `0x00789610`, so its Operator
does not enter this map.

INFERRED. Every entry object in the registry map is an Operator with vtable
`0x0110E2AC`, so both indirect calls reach `0x00CCBAF0`. The inference rests
on the census above and on no code overwriting node `+0x18` or the object's
vtable pointer after insertion. Neither negative was proved beyond the scans.

Removal is the reverse path. The `NormalItem` destructor body calls
`0x00769EE0` (`0x006E946E`, the only direct caller found). When the list
count at node `+0x24` is 1 that routine calls Operator slots `+0x04` and
`+0x00` and then `0x007839B0` with the node (`0x00769F2C..0x00769F7A`).
Otherwise it calls `0x0071D960` and `0x0077B780` on the entry list with the
item pointer (`0x00769F89..0x00769FB5`). Those callees were not read here.
The [item work page](../script/item-modifier-work.md#work-objects-by-item-id)
describes the two arms as destroying the Operator and removing the object
from the entry.

## Key and values

INFERRED from the registration key. Payload `+0x00` of `0x0176` and of `0x0190`
is the low dword of an item id and payload `+0x04` is the high dword. Inside
`0x00765C40` and `0x00765CF0` the key pointer is used once, as the argument of
the find `0x00CEFB70` (`0x00765C4D..0x00765C58`, `0x00765CFD..0x00765D08`). The
two dwords are compared with the keys of the registry map and with nothing else
in those routines. A key with no entry returns before any write or callback
(`0x00765C77`, `0x00765D27`).

STATIC. Both lookups push the vector object and call Operator slot `+0x2C`
(`0x00765C8C..0x00765C99`, `0x00765D3C..0x00765D49`). `0x00CCBAF0` indexes the
Operator's container vector with the byte at `0x0130D423`, whose file value is
2, and jumps to slot `+0x20` of that container (`0x00CCBAF9..0x00CCBB20`). The
[item work page](../script/item-modifier-work.md#applying-the-block) follows
that jump to the `_sync` container write and gives the
[member offsets](../script/item-modifier-work.md#member-offsets) of the block.
The 16 dwords of `0x0176` are therefore not 16 separate values. They are the
64 bytes of the `normalItemWork._sync` block, read by the script members at
the byte offsets of that table.

### The gated call after the apply

STATIC. After the virtual call both routines read the dword at `0x0134B368`.
Zero is replaced by -1. A positive value calls `0x00CC7EE0` with registry
`+0x10` as receiver and the Operator as argument (`0x00765C9B..0x00765CB9`,
`0x00765D4B..0x00765D71`). `0x00CC7EE0` calls `0x00CEAC50` with the Operator on
the object at `[[cell]]+0x214`, then tail jumps to `0x00CE4F20` with that
result as receiver and the dword behind the cell as argument
(`0x00CC7EE7..0x00CC7EFE`). The item work page names `0x00CEAC50` the work
record lookup of an Operator. The dword at `0x0134B368` is the selector that
[the group work request page](group-work-request-and-current-consumer.md) and
[the property stream page](work-property-stream.md) describe. Its address lies
past the raw data of `.data`, so it has no file value, and both stores on this
page write -1 (`0x00765CA4`, `0x00765D57`). INFERRED from those pages: the call
does not run, since they record no store of a positive value. What `0x00CE4F20`
does was not traced.

## The `_onUpdateWork` call

Only `0x00765C40` continues past the gate. `0x00765CF0` returns.

STATIC. `0x00765C40` loads the list head from node `+0x20` and its first
element (`0x00765CBE..0x00765CC1`). When the first element is the head, the
list is empty and it calls `0x009D22B4` (`0x00765CC3..0x00765CC7`). That
routine pushes five zero arguments and calls `0x009D2290`
(`0x009D22B4..0x009D22BB`), the shape of the CRT invalid parameter helper.
INFERRED: it is that helper. The same call guards the iterator checks at
`0x00765C6C`, `0x00765C7D` and `0x00765C87`. `0x00765C40` then loads the item
object pointer from element `+0x08`, pushes registry `+0x10` and calls
`0x006F73B0` with the item object as receiver (`0x00765CCC..0x00765CD3`). The
scan finds no other caller of `0x006F73B0`.

STATIC. `0x006F73B0` does three things.

1. It calls the control creator `0x006E2970` with a local handle, the engine
   cell and the item object (`0x006F7408..0x006F7416`). The receiver of that
   call is a second local object built by `0x006DD450`.
2. It builds a zeroed vector and passes it to the operand list constructor
   `0x00584E10` (`0x006F7423..0x006F7440`). The calls between that
   constructor and the dispatch are `0x0044D350`, `0x00447260` and
   `0x00CD2980`, and none takes the operand list. INFERRED: the operand list
   is empty. The same shape is recorded for
   other callbacks on
   [the state callback page](../script/state-callback-fire-contracts.md).
3. It builds a string from the literal at `0x00FD4998`, `_onUpdateWork`, and
   calls the dispatcher `0x00CC7A90` on the engine cell with the control taken
   from the handle through `0x00CD2980`, the name and the operand list
   (`0x006F7471..0x006F74AF`). See
   [the dispatcher page](../script/lua-callback-dispatcher.md) for what that
   call does with a handler that yields, fails or is missing.

The handle is passed to `0x00CD2960` at `0x006F74E1` after the
dispatch. What that call does to the script object was not traced.

STATIC. `0x006E2970` calls item virtual `+0x10` with the engine cell and a
local output object (`0x006E29CD..0x006E29DE`). That object is later the second
argument of the control constructor. Its content was not traced here. When the
family dword at item `+0x84` is 0 it takes the registry through the same
`0x00CC7510` chain and calls `0x00771120` with item `+0x10` and `+0x14`
(`0x006E29EB..0x006E2A1A`). For any other family value the Operator argument is
0. It passes the Operator to the control constructor `0x00CC8280`
(`0x006E2A36..0x006E2A48`). It then takes the handle's object through
`0x00CD2980`, passes it through the five argument call `0x009DA6CC` and fills
four fields of the result from the record pointer at item `+0x08`
(`0x006E2A66..0x006E2AA9`). This page calls that result the control.

| Control offset | Source | Name on [the 0x0132 request](client-update-requests.md#0x0132-item-work-request) |
| --- | --- | --- |
| `+0x64` | Dword at `P+0x00`, with `P` the dword behind `[item+8]` | Owner |
| `+0x68` | Dword at `P+0x04` | Package key |
| `+0x6C` | Dword at `[item+8]+0x04` | Slot |
| `+0x70` | Byte, 1 when the byte at `P+0x21` is 0, else 0 | Variant byte |

INFERRED. The callback receives one thing, its receiver. The receiver is a new
item control built on the Operator that was just written, and its owner,
package key and slot fields are those of the first item object in the entry
list. The payload key, the payload values and the source actor of the packet
are not passed as arguments. How the script reads the new values from the
control is on the item work page.

The item objects of one id can be more than one. A staged package copy
registers its own objects, as [the item work
page](../script/item-modifier-work.md#order-of-construction-and-destruction)
records. The callback control then carries the fields of whichever object is
first in the entry list.

The shipped handler is `NormalItemBaseClass._onUpdateWork`, which
[the request page](client-update-requests.md#0x0132-item-work-request)
describes.

### Empty list

STATIC. Of the two routines that insert, `0x00771120` is the one that makes
an entry with an empty list. Its callers are the two control creators, and
both call it only for an item object whose family dword at `+0x84` is 0
(`0x006E27D4`, `0x006E29EB`). INFERRED: a `NormalItem` registers itself in
its constructor, so for such an object the entry already exists and
`0x00771120` takes the found branch. UNPROVED: whether any object with family
0 reaches a creator without having registered, which is the only route found
to an empty list. If one did, a later `0x0176` for that id would reach the
call at `0x00765CC7`.

## Consequences for a sender

These follow from the rows above, INFERRED ones included, and are stated as
leads, not as observed retail traffic.

- A `0x0176` or `0x0190` whose key has no entry in the registry map changes
  nothing and raises nothing. The entries found are made when a `NormalItem`
  is constructed or a control is created for a family 0 item.
- The 64 bytes replace the whole block. A sender that wants to change one
  member has to send every member.
- `0x0176` does not echo the slot and package key of a `0x0132` request. The
  client derives them from its own item object.
- The same block can be overwritten later by a full item record that carries
  a modifier block, as the item work page records.

## Open

- Whether any code other than `0x00773546` stores to CoreWork `+0x11C`. The
  40 other stores to a `+0x11C` displacement were not classified.
- Whether an inlined or indirectly called insert into the registry map exists.
  The census covers direct calls, tail jumps and stored addresses only.
- Whether node `+0x18` or an Operator's vtable pointer is rewritten after
  insertion.
- Whether an entry with an empty item list can exist.
- What the five other direct callers of `0x00CEFB70` look up, and whether any
  of them acts on this registry.
- What `0x0071D960` and `0x0077B780` do in the removal arm of `0x00769EE0`,
  and whether that arm can leave an entry with an empty list.
- Whether `0x009D22B4` returns to its caller. The page reads the call at
  `0x00765CC7` only as reached.
- What the output object of item virtual `+0x10` holds in `0x006E2970`.
- What `0x00CE4F20` does with the work record. The gate in front of it was
  not seen open.
- What the handle release at `0x006F74E1` does to the control, and whether
  the control outlives the callback.
- The parameter list that `NormalItemBaseClass._onUpdateWork` declares. The
  native side passes none.
- Which pass drains the command queues and when, which server events send
  either opcode, and the retail application size of `0x0176`. These remain as
  listed on the opcode pages.
- No capture of `0x0176` is recorded, so the item id reading of its key rests
  on the client side alone.
