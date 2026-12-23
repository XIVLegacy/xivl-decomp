# Client-local actor ID pools and release

The client hands its own scene actors IDs from a fixed bitmap of 2048 entries.
A CharaActor, including one the server spawned, takes nine of them for weapon
actors unless one of its words holds a sentinel. A full pool does not stop construction. The new actor
gets the ID `0xC0000000` instead. This page records the pools, who draws from
them, what frees an ID and what that means for a server that spawns actors.

Binary: `ffxivgame.exe`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VA. Instructions and table cells were decoded with
Capstone from the file bytes. A scan of the image for rel32 call and jump
targets and for dword operands found the callers. Zword lookups served as
leads.

Names used below: `T` RaptureActorContainer (vtable `0x00FE8ABC`), `W` the
receiver of dispatcher `0x004DC690`, `E` CharaElement, `C` CharaActor,
`K` CharaWeaponController (vtable `0x0103EE4C`). Class names are RTTI names.

## Verdict

| Claim | Tier | Section |
| --- | --- | --- |
| Scene actor IDs that the client chooses come from a 2048-bit pool based at `0xC2000000`. Allocation is next-fit | STATIC | [Pools](#pools) |
| A full pool yields the ID `0xC0000000` and the actor is still constructed | STATIC | [Exhaustion](#exhaustion) |
| A CharaActor keyed by the caller takes no pool ID for itself. Its weapon controller creates nine WeaponActors, each with a pool ID, unless word `C+0xE0` is `0x7FFFFFFF` | STATIC | [Weapon actors](#weapon-actors) |
| Ordinary server-spawned characters take the nine eagerly | INFERRED, no default other than zero was traced for `C+0xE0` | [Weapon actors](#weapon-actors) |
| The nine IDs return when the owning CharaActor is destructed from the deferred delete queue, not inside the `0x00CB` handler | STATIC for the chain, INFERRED for delivery of scene command `0x0E` | [Release](#release) |
| A `0x00CA` that needs a new element and gets none writes through a null pointer | STATIC | [Server-chosen IDs](#server-chosen-ids) |
| A removal of actors by distance | NOT FOUND | [Distance](#distance) |
| Hiding of actors by distance | UNPROVED | [Distance](#distance) |

## Pools

Static initializer code at `0x00F0BF30..0x00F0BF65` constructs three pool
objects through `0x00D35990`. An ID in the client class satisfies
`(id & 0xE0000000) == 0xC0000000`. Bits 24..27 select the pool and bits 0..23
the index.

| Object | Capacity | Base word | Draws through |
| --- | ---: | --- | --- |
| `0x01336B60` | `0x200` | `0x00FA1238` = `0xC0000000` | reservation by explicit ID, `0x00D35AF0` |
| `0x01336B78` | `0x200` | `0x00FA123C` = `0xC1000000` | allocator calls at `0x004D7275` and `0x004D7C18` |
| `0x01336B90` | `0x800` | `0x00FA1240` = `0xC2000000` | allocator call at `0x007C915B` |

Object layout: `+0x00` capacity, `+0x04` used count, `+0x08` word count,
`+0x0C` bitmap, `+0x10` cursor word, `+0x14` cursor bit.

The allocator `0x00D359C0` returns a free index and sets its bit. It searches
from the cursor to the end, wraps to word 0, then covers the lower bits of the
cursor word (`0x00D359F0..0x00D35A96`). It returns the capacity when nothing is
free. The release `0x00D35B30` clears a bit, decrements the used count and
leaves the cursor alone, so a freed index behind the cursor waits for the wrap.

## Who draws scene actor IDs

`T` slot routine `0x007C9110` takes a type, an ID and a name. It allocates only
when the ID argument is `0xC0000000` (`0x007C914E..0x007C9170`). Any other ID is
used as given. Its direct callers that pass `0xC0000000`:

| Call | Type passed | Actor |
| --- | --- | --- |
| `0x0061A3EB`, `0x0061C23C`, `0x006628B6`, `0x006668D7` | `0x11` | CharaActor |
| `0x00846376` | `0x12` | WeaponActor |
| `0x0061A45B` | `0x1B` | LightActor |
| `0x00628D2C` | `0x0B`, `0x14` or `0x15` | CommonResourceActor, BgObjActor or BgPlateActor |

`T` virtual slot `+0x04`, `0x007C9200`, is a wrapper that always passes
`0xC0000000`. Its computed callers were not enumerated, so the table is a lower
bound.

`0x006628B6` and `0x006668D7` create a further local CharaActor on behalf of an
existing actor. Their conditions were not traced.

Server-spawned characters are created with the packet key as the ID. The
construction route is owned by
[Fresh character admission to the keyed reply](../net/seam-layout-staging.md#fresh-character-admission-to-the-keyed-reply).
`T` command `0x0D` passes its key at `0x007C94CF` and `0x007C9546`.

## Who draws element IDs

`0x004D7C10` allocates from pool `0x01336B78` and passes the ID and a type
number to the element factory registry at `W+0x4AC` (`0x00537620`), so these
are elements that the client creates itself. When the pool is full it uses the
key `0xC0000000` (`0x004D7C1D..0x004D7C2A`). The type names are the RTTI names
of the classes that the registry entries, installed by `0x0053B230`, construct.

| Call | Type | Element |
| --- | ---: | --- |
| `0x00552336` | `0x0F` | SqwtElement |
| `0x0067A74E` | `0x0B` | CustomControlElement |
| `0x006A6007`, `0x006A86D0`, `0x006B38B2`, `0x00885E95` | `0x0A` | EffectElement |
| `0x006B38A6` | `0x05` | BootupElement |
| `0x0075BE17` | the caller's selector | See below |

`0x0075BE17` is in the identity routine `0x0075BE10` that `_createActor` uses,
with selector 0 (DaemonElement) for a SpreadSheet and `0x1A` (FormElement) for
a widget or DesktopUtil class, as
`xivl-client-structs:docs/create-actor-native-contract.md`, "Creation",
records. Script-created widgets and spreadsheets therefore share the 512 IDs of
this pool with the elements above.

The other allocator call, in `0x004D7270` at `0x004D7275`, only returns an ID.
A scan of `.text` for rel32 transfers and of the image for its address found no
caller and no dword naming that routine.

## Weapon actors

The CharaActor constructor builds `K` in place at `C+0x1960` (call
`0x0065F61C` to `0x008479A0`). `K` holds nine slots of stride `0xD0` from
`K+0x50`, with the actor pointer at slot `+0x08`. `K+0x7C4` is the owner and
`K+0x7C8` is `T`.

`K` virtual slot `+0x08`, `0x00847BE0`, does a one-time setup guarded by bit 30
of `K+0x10`. When the owner dword `+0xE0` is not `0x7FFFFFFF`
(`0x00847C0E..0x00847C18`), it calls `0x00846320` for all nine slots. The count
is the immediate 9 at `0x00847C1D`. No equipment test precedes the calls.
`0x00846320` requests type `0x12` with ID `0xC0000000`, stores the result in
the slot and stores the owner at WeaponActor `+0x238`.

When `+0xE0` is `0x7FFFFFFF`, the eager loop is skipped. `0x008465C0` and the
code at `0x008481D7..0x008481F6` then create one slot's actor on demand.

The base constructor stores zero to `C+0xE0` (`0x007CF068`). `0x007CCEC0`
sets the word. The calls at `0x0061A413` and `0x0061C264` pass `0x7FFFFFFF`
to local CharaActors. `T` command dispatcher `0x007C93C0` reaches the setter
from command `0x14`, and `0x007D23F0` passes a value on to the actors in the
list at `C+0xF0` (`0x007D242C`).

The update routine `0x007E6C00` walks the CharaActor map at `T+0x84`. For each
entry whose slot `+0x130` returns an object, it reads that object `+0x1494` and
calls slot `+0x08` of the `K` at `+0x1960` there (`0x007E6D14..0x007E6D4A`).
Its cadence was not traced.

The delete queue of [Release](#release) is flushed through `0x0060C2B0`
(transfer to `0x007C9060` at `0x0060C2B3`). That routine is called at
`0x004EABBD` in `0x004EAB20`, which is slot 32 of the `SceneThreadImpl` vtable
`0x00F931D4` (cell `0x00F93254`), and at `0x004EA1BD` in the slot 8 routine
`0x004EA1B0`. A queued actor, and the weapon IDs its destructor releases,
therefore stay allocated until the next such call. That slot 32 is the periodic
scene tick is INFERRED.

Arithmetic from these facts: 2048 entries hold nine weapons for at most 227
CharaActors, with five entries over. Every other pool user lowers that figure.

## Release

The pool is chosen from the ID, so one release covers all three pools.

| Release site | When |
| --- | --- |
| `0x007C925B` in `0x007C9220`, `T` virtual slot `+0x08` | Explicit release of a scene actor. It frees the bit for actor `+0xDC`, then calls actor slot `+0x260` |
| `0x007C91C2` | The factory returned null for an ID that `0x007C9110` had just chosen |
| `0x004DAD34` | Element removal `0x004DAC20`, immediate |
| `0x004DA8DC` | Element removal deferred while `W+0x17820` is set. IDs queue at `W+0x17824` |

The other direct transfers to `0x00D35B30` are a release wrapper at `0x004D9080`,
for which the scan found no caller, and `0x00758E33`, which serves an unrelated
pool object.

The destructor of `K`, `0x008476B0`, passes each non-null weapon pointer to `T`
slot `+0x08` (`0x008476F5..0x00847718`). The CharaActor destructor `0x00666130`
calls it at `0x00666342`. This is the path read here that returns weapon IDs.

The route from a server removal to that destructor is:

1. The `0x00CB` arm (`0x004DCCF6`) passes the guard that
   [Listed areas and the ID guard](current-area-master-list.md#listed-areas-and-the-id-guard)
   describes, finds the element, clears the target override if it matches and
   calls element slot 0 with 1.
2. The `E` destructor reaches the RaptureElement destructor `0x004DB6A0`
   (through the call at `0x00533FA1`). That removes the element through
   `0x004DAC20` and posts scene command `0x0E` for the key at `E+0x88`.
3. `0x007C93C0` sends command `0x0E` to actor slot `+0x260` (`0x007C96FE`).
   For CharaActor that is teardown `0x00666500`, which ends in `0x007CEF20`.
4. `0x007C9740` removes the actor from the maps and calls `0x007D2B80` with
   flag 1, which appends the pointer to the queue at `0x0134DFA0`.
5. `0x007C9060` flushes the queue through `0x007D2C40`, and `0x007D27A0` calls
   slot 0 of each actor with 1 (`0x007D28C7..0x007D28D3`). The destructor then
   releases the weapons. Each released weapon is torn down and queued in turn.

Opcode `0x0007` deletes elements by the same slot 0 call. Which elements it
keeps, including every client-class key, is owned by
[Elements deleted before the trim](current-area-master-list.md#elements-deleted-before-the-trim).
The `0x0006` arm (`0x004DC7D6`) only clears the staged pair range at
`W+0x17810`. It deletes no element. The arm addresses are listed in
[Receive dispatch ranges](../net/receive-dispatch-ranges.md).

`T` command `0x0A` (`0x007C9580`) and the `T` destructor (`0x007C97E1`) call
`0x007D2E50`. It calls slot `+0x260` on every listed actor whose word `+0xEC`
is zero, so it tears actors down without `0x00CB`.

## Exhaustion

At `0x007C9160..0x007C9170`, a returned index equal to the capacity leaves the
ID at `0xC0000000`. The factory is then called as usual. No error is raised on
this branch. If that factory returns null, `0x007C91C2` releases bit 0 of pool
`0x01336B60`.

Consequences read from the code:

- The CharaActor map at `T+0x84` is inserted by `std::map` unique insert
  (`0x004E5CA0`, reached from `0x007A039F`). A second local CharaActor with the
  sentinel ID is not entered. It is then missed by the update walk and by key
  lookup.
- Teardown erases that map by actor `+0xDC` with no pointer comparison
  (`0x007A0237..0x007A0273`). Tearing down any sentinel actor can erase the
  entry of another.
- WeaponActors are held by pointer in their `K` slot, so a sentinel weapon
  still exists. Releasing it clears bit 0 of pool `0x01336B60` and decrements
  that pool's used count.

What a player sees on exhaustion is UNPROVED. None of these branches was
followed to a rendering or camera effect.

## Server-chosen IDs

The element factory `0x004D90C0` first calls `0x004D9030`. For a client-class
ID with a pool number below 3, that reserves the bit and fails if it is set.
The key `0xC0000000` itself passes either way, because the failure value equals
the key (`0x004D906A..0x004D907A`). `0x00D35AF0` compares the index with no
capacity. Other IDs, including pool numbers 3 and above, pass through without
touching a pool.

The `0x00CA` arm (`0x004DCCBF`) looks the key up and creates the element only
when absent. It then stores 1 at element `+0x92` (`0x004DCCDD`) with no null
test. A failed reservation or factory therefore faults there.

A server should keep actor keys outside the client class, those with top bits
`110`. Such a key with a pool number below 3 takes a bit of a client pool, and
an index at or past the capacity reaches outside the bitmap.

A separate table at `T+0xD8` has `0x400` records of stride `0x7C`, keyed by
actor ID. The CharaActor constructor registers in it (`0x0065F81B` calls
`0x007D1C20`). With no free record the registration does nothing. The purpose
of the table was not traced.

No count limit on the element map was found in the routes above.

## Distance

The removals read here are driven by `0x00CB`, `0x0007`, element destructors
and `T` command `0x0A`. The pool release sites are those listed in
[Release](#release). None of the routines read tests distance. Computed calls of element slot 0 and
of `T` slot `+0x08` were not enumerated, so this is NOT FOUND, not an absence
proof. Render visibility and level of detail were not traced.

`0x00610D30` and `0x00616F90` are not removal routes. They read the locked
actor and write no pool, as
[Lock record and TargetActor](camera-held-keys-and-lock-aim.md#lock-record-and-targetactor)
describes.

## Open

- Whether weapon IDs of removed characters are free before newly spawned
  characters allocate theirs. It depends on the order of the flush and the
  receive dispatch within a frame, which was not traced.
- Computed users of `T` slot `+0x04`, and so the full set of pool consumers.
- Whether a retail server ever set `C+0xE0` to `0x7FFFFFFF` for a spawned
  character.
- The visible result of a full pool.
