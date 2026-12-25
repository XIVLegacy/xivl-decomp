# Script control lifecycle states, key allocation and work memory pools

This page covers the script engine object model of the retail 1.23b client:
the state word of a script record and what each value means, the
`0x10009` branch of the destroy routine, when the walk `0x00CDB5C0` runs, which
objects receive a client allocated key and how those keys relate to actor ids
that arrive on the wire, the id space object at engine `+0x1C4`, the fixed work
memory pools per control class, and the full collection at `0x0076892A`.

It does not restate the finalize slot dispatch of
[item transaction internals](../net/item-transaction-internals.md#when-the-finalize-slot-runs),
the range predicate of
[event base callback arguments](../event/event-base-callback-arguments.md#runeventfunction-binding),
the class map inserts of
[group store internals](../net/group-store-internals.md#0x00cc7190), the
static actor conversion of the
[static actor registry](../resource/static-actor-registry.md#existing-entry-identity-conversion)
or the stepped collector of the
[Lua GC controller](lua-gc-controller.md).

Labels: STATIC means read from instructions or data in the pinned executable.
INFERRED means a consequence that the cited instructions do not state and that
was not run. UNPROVED means the trace did not reach an answer.

## Inputs

`ffxivgame.exe`, build `2012.09.19.0001`, PE32 x86, 15,996,808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs.

| Tool | Use |
|---|---|
| llvm-objdump 21.0.0, linear disassembly of `.text` | Every instruction range cited below |
| Python 3 scan of `.text` for a rel32 `call` or `jmp` to a target | Every "callers" statement. It does not see a call through a register or a table |
| Python 3 scan of the file for a 32 bit literal | Every "references" statement for a data address |
| Direct PE section reads | The dwords at `0x0130D4E0..0x0130D508`, the dword at `0x0130C778`, the bytes at `0x012BFB65..0x012BFB67` and `0x0130D426`, vtable cells, type descriptor names |
| `config/ffxivgame.vtable_slots.jsonl` and `config/ffxivgame.rtti.json` | Class names of vtables |
| zword `decompile` | A first reading of `0x00CD9360` only. No claim rests on it |

No client was run.

Names used below. The engine is the object whose `+0x04` holds the Lua state
handle and whose `+0x1CC` holds the error handler. A record is the script
entry built by `0x00CE2BC0`, with the state word at `+0x08`. S is the id space
object at engine `+0x1C4`. The id space constructor is `0x00D03B70`, called at
`0x00CD8C19`.

## Verdict

| Question | Answer | Tier |
|---|---|---|
| What the dwords `0x0130D4F4..0x0130D508` are | Six tokens `0x10006..0x1000B`. Five of them, `0x10007..0x1000B`, key one Lua registry table each. Four of them, `0x10007..0x1000A`, are the values of record `+0x08` | STATIC |
| Writers of record `+0x08` | The constructor writes `0x10007`. `0x00CE1660`, `0x00CE1680` and `0x00CE16A0` write `0x10008`, `0x10009` and `0x1000A`. No other writer was found | STATIC |
| State `0x10007` | The constructor default. A record stays in this state until one of the three setters runs. This page calls it a class record | STATIC for the writers, INFERRED for the name |
| State `0x10008` | A record made by `0x00CDCBA0` under an id the caller supplies, the engine root record, and the record of one untraced routine that sets the state at `0x00CDA2D7` | STATIC |
| State `0x10009` | A record made by the control factory `0x00CD9360` under a key that S allocates. Its control is cast to `LuaTentativeControl` | STATIC |
| State `0x1000A` | A record made by `0x00CD99F0` under a class `0x0F` key from S, or by `0x00CDDE20` under the id its caller supplies | STATIC for the sites, UNPROVED that every id `0x00CDDE20` stores is in class `0x0F` |
| The `0x10009` branch of `0x00CDAEB0` | A report, not a queue. `0x00CD5D20` calls error handler slot `+0xAC`, which is `ret 8` in all three handler vtables. The record is left intact | STATIC |
| Drain of a destroy queue | No queue exists on this path. A `0x10009` record is released through `0x00CD8210`, which returns it to a free state for reuse when its count in S was 1 | STATIC for the routine, INFERRED that it is the only release |
| When `0x00CDB5C0` runs | When the script engine holder is reset or destroyed. Its three callers are the holder reset `0x00CC9650`, the holder destructor `0x00CC9B40` and the engine destructor `0x00CDC040` | STATIC |
| What `0x00CDB5C0` walks | The registry table of token `0x10008` only | STATIC |
| Which objects get a key from `0x00D038C0` | Factory records, with class byte 1, 2 or 3 at every direct call chain found, and the records of `0x00CD99F0` with class `0x0F` | STATIC |
| Key classes 1, 2 and 3 | Class 1 comes from the group control builders, class 2 from the item control builders, class 3 from one site whose result is cast to `WidgetHandle` | STATIC for the bytes and sites, INFERRED for the class 3 reading |
| Relation to wire actor ids | An instance takes the id it is handed and S allocates nothing for it. The only count map inserts found are in the two S routines that create an id | STATIC for the sites found |
| Reference count gate | S `+0x54` is set to 1 by the constructor. The one routine that clears it has no direct caller | STATIC for the sites, UNPROVED that it stays 1 |
| Pool per control class | Eleven triplets of static provider objects. Sixteen of the 33 objects own a `WorkMemoryAllocator::Impl`. `NpcBase` and `PlayerBase` own none | STATIC |
| A full pool | Allocate slot 1 stores 0 to address 0 when the free list is at its end, in every `Impl` class | STATIC |
| Where slot 1 is called | Not located | UNPROVED |
| The collection at `0x0076892A` | Unconditional in `0x007687F0`, straight after the instance creation call `0x0078BBB0` returns | STATIC |

## Record state tokens

STATIC. The file holds consecutive dwords at `0x0130D4E0..0x0130D508`:
`0x10000`, `0x10001`, `0x10002`, `0x10004`, `0x10005`, `0x10006`, `0x10007`,
`0x10008`, `0x10009`, `0x1000A`, `0x1000B`. Every use found pushes one of them
as a light userdata key or compares it with record `+0x08`.

The engine setup routine `0x00CD8990` copies the five dwords
`0x0130D4F8..0x0130D508` to a local array and, for each, pushes the value as a
light userdata, creates an empty table and stores it in the registry
(`0x00CD89E8..0x00CD8A44`, through `0x00CF32C0`, `0x00CF3270` and
`0x00CF3AD0`, the last of which passes index `0xFFFFD8F0` to the raw set
`0x00DCE680`). So tokens `0x10007..0x1000B` each name one registry table.

The table maker `0x00CD7690` takes a pointer to a token. It reads the registry
table of that token (`0x00CD769A..0x00CD76A7`), builds the new table and its
4 byte holder userdata, and ends by storing the new table in the token table
under the holder pointer as a light userdata key (`0x00CD7799..0x00CD77AC`).
The destroy routine removes the same entry: it reads the token from record
`+0x08` through `0x00CDE4C0`, reads the token table, and stores nil under the
holder pointer from record `+0x04` (`0x00CDAFBA..0x00CDAFFB`).

So the registry table of a token holds the Lua tables of every live record in
that state, keyed by holder pointer.

| Token | Cell | Registry table made at setup | Record state | Other use |
|---|---|---|---|---|
| `0x10006` | `0x0130D4F4` | No | No | Registry key at `0x00D114C8`, `0x00D114F6` and `0x00D116E5`, in a routine not traced |
| `0x10007` | `0x0130D4F8` | Yes | Yes | Registry read at `0x00CD7AAF` |
| `0x10008` | `0x0130D4FC` | Yes | Yes | Walked by `0x00CDB5C0` |
| `0x10009` | `0x0130D500` | Yes | Yes | Walked twice by the factory `0x00CD9360` |
| `0x1000A` | `0x0130D504` | Yes | Yes | |
| `0x1000B` | `0x0130D508` | Yes | No | Registry key of the object at engine `+0x1C0` (`0x00CF0BBE`, `0x00CF0D47`, `0x00CF10C6`, `0x00CF170E`), as on the [scene binding page](../resource/attribute-resource-and-scene-binding.md). The cell is also read at `0x00CD8A46` in engine setup and its address is an operand at `0x00CD7CE8`, in a routine not traced |

### Writers of record +0x08

STATIC. A file scan for each cell address finds these stores to a record.

| State | Writer | Call sites of the writer | Table token passed when the Lua table is made |
|---|---|---|---|
| `0x10007` | Constructor `0x00CE2BC0` at `0x00CE2C00..0x00CE2C06` | Every record starts here | `0x0130D4F8` is pushed at `0x00CD8CC7`, `0x00CD9F64` and `0x00CDA0D4`. The class link step passes the parent's own token (`0x00CD928A..0x00CD9292`) |
| `0x10008` | `0x00CE1660` | `0x00CD8D73`, `0x00CDA2D7`, `0x00CDCE8F` | `0x0130D4FC` at `0x00CDCCE4`, `0x00CDCD07`, `0x00CDCDA7` and `0x00CDA214` |
| `0x10009` | `0x00CE1680` | `0x00CD97CA` | `0x0130D500` at `0x00CD9772` |
| `0x1000A` | `0x00CE16A0` | `0x00CD9B39`, `0x00CDE198` | `0x0130D504` at `0x00CD9A9E` and `0x00CDE0AF`, both passed to `0x00CD7970` |

Each of the three setters also clears record bytes `+0x7B` and `+0x7C`.
`0x00CE1680` alone subtracts 1 from the word at `+0x74` of the parent record
(`0x00CE1690..0x00CE1693`). The clone routine `0x00CE2D50` adds 1 to that word
on the record it clones (`0x00CE2D83..0x00CE2D88`) and subtracts 1 from that
record's word at `+0x78` when it is above 0 (`0x00CE2D7F..0x00CE2D98`). So a
`0x10009` record does not stay counted on its class and the other two states
do.

What each call site is:

- `0x00CD8D73` is in engine setup. The record is the one stored at engine
  `+0x1BC` (`0x00CD8D18`), and its byte `+0x7E` is set to 1 first
  (`0x00CD8D69`).
- `0x00CDCE8F` is in the instance creator `0x00CDCBA0`, after the clone
  `0x00CE2D50` at `0x00CDCE4B` and after `0x00CE1CC0` stores the caller's id
  (`0x00CDCE80..0x00CDCE88`). Its callers are `0x00CC7811` and `0x00CC8081`.
  The [master list page](../actor/current-area-master-list.md) and the
  [instantiation page](../actor/actor-instantiation-and-self-player.md) trace
  the actor route into it.
- `0x00CDA2D7` is in a routine that starts near `0x00CDA0A0` and has no direct
  caller. It was not traced.
- `0x00CD97CA` is in the control factory `0x00CD9360`, on the branch that
  found no record to reuse (`0x00CD9761..0x00CD9799`).
- `0x00CD9B39` is in `0x00CD99F0`, which the
  [bootstrap page](lua-bootstrap-chunks.md) records as the maker of the
  `global`, `math`, `string` and `table` controls.
- `0x00CDE198` is in `0x00CDDE20`, which clones a class record and stores the
  id that the caller supplies (`0x00CDE150..0x00CDE1A1`). Its callers are
  `0x00CC78C9`, `0x00D135CB`, `0x00D2B3CF` and `0x00D2FF32`. It takes the class
  name from `0x00D13480` on the object at engine `+0x1C8` with the id and
  looks the class up through `0x00CD8870` (`0x00CDDE64..0x00CDDEA7`). Only on
  the branch where that lookup fails does it test the id: an id other than
  `0xE0000000` that passes `0x00D035D0` and has a record in the engine
  container at `+0x17C` returns that record (`0x00CDDEEC..0x00CDDF4E`). The
  create branch holds no class test of the id and no lookup in `+0x17C`.

### Names

STATIC. Two type descriptors anchor the names. `0x012C0828` is
`.?AVLuaTentativeControl@GameEngine@Lua@Component@@` and `0x012C0A28` is
`.?AVLuaGlobalTentativeControl@GameEngine@Lua@Component@@`.

- `0x00CE1BB0`, for a record whose byte `+0x7E` is 0 (`0x00CE1BD5`), tests
  record `+0x08` for `0x10009` only and then casts the control at record
  `+0x00` to `LuaTentativeControl` (`0x00CE1BDF..0x00CE1C09`). The release helpers `0x00CE1890` and
  `0x00CE1920` make the same cast (`0x00CE18B6`, `0x00CE1946`) without a
  state test and call slots `+0x04` and `+0x08` of the result through
  `0x00CCCAF0` and `0x00CCCB00`.
- The instance creator tests the class control against both types. It
  reports through `0x00CD5CA0` for `LuaTentativeControl` and through
  `0x00CD5E10` for `LuaGlobalTentativeControl` (`0x00CDCC6E..0x00CDCCBF`).
  Both reports fall through to the creation path at `0x00CDCCC4`, and their
  handler slots are the `ret 8` stubs listed under
  [destroy by state](#destroy-by-state), so the test does not stop the
  creation.

INFERRED names, used in the rest of this page.

| State | Name | Basis |
|---|---|---|
| `0x10007` | class | The constructor default, and the only state the three range predicates reject |
| `0x10008` | instance | Made by the instance creator under the caller's id |
| `0x10009` | tentative | The only state whose record is cast to `LuaTentativeControl` |
| `0x1000A` | global tentative | Made by `0x00CD99F0` for the library controls and by `0x00CDDE20`. That its control is a `LuaGlobalTentativeControl` was not read from a cast on a `0x1000A` record |

### Predicates

STATIC. Five small routines read the state. The first three are cited on other
pages without their bodies.

| Routine | True for |
|---|---|
| `0x00CE16C0` | `0x10008`, `0x10009`, `0x1000A` |
| `0x00CE16F0` | `0x10009`, `0x1000A` |
| `0x00CE1710` | `0x1000A` |
| `0x00CE1720` | Any state other than `0x10007`. Callers `0x00D04CCB` and `0x00D04E49` |
| inline in `0x00CE2AD0` | `0x10008` only (`0x00CE2ADF..0x00CE2AFE`) |

## Destroy by state

STATIC. The linked page gives the branch table of `0x00CDAEB0`. This section
adds the bodies behind it.

### State 0x10009: a report and a return

The cell `0x0130D500` is in `.data` and holds `0x00010009` in the file. Two
predicates on record `+0x08` select the arm. `0x00CE16F0` answers 1 when the
dword equals the cell `0x0130D500` or the cell `0x0130D504`
(`0x00CE16F0..0x00CE170B`), and `0x00CE1710` answers 1 only for the cell
`0x0130D504` (`0x00CE1710..0x00CE171E`). `0x00CDAEB0` calls the first at
`0x00CDAEDE` and the second at `0x00CDAEE9`, and the `je` at `0x00CDAEF2`
takes the arm at `0x00CDB090` when the first answered 1 and the second
answered 0. So the arm runs for state `0x10009` and for no other state.

The arm ends in its own epilogue and `ret 4` at `0x00CDB0C8..0x00CDB0DA`. It
does not rejoin the common path `0x00CDAF4B..0x00CDB08D`, so none of the
destroy steps of the next section run for a `0x10009` record, the slot `+0x14`
dispatch through `0x00CE24C0` at `0x00CDAF72` included.

`0x00CD5D20` has the same shape as the four report routines of the
[class definition page](define-class-repeat-definition.md#failure-reports). It
builds a position string through `0x00CD3410` from the dword at handler `+0x04`
and calls slot `+0xAC` of the handler with that string and its one stack
argument (`0x00CD5D46..0x00CD5D6F`). The handler is the object at engine
`+0x1CC` (`0x00CDB09A`). The argument is the name returned by `0x00CC6FA0`,
which copies the name at `+0x50` of the parent record at record `+0x0C`, or an
empty string when that pointer is null (`0x00CC6FCB..0x00CC6FF4`,
`0x00CDB090..0x00CDB0B2`). `0x00CDB0B2` is the only direct `call` to
`0x00CD5D20` in `.text`.

Slot `+0xAC` holds `0x00CD2FA0` in the three handler vtables `0x0110E564`,
`0x00FE0184` and `0x00FE0FAC`. Its bytes are `C2 08 00`, a `ret 8`.

After the call `0x00CDAEB0` releases the temporary string and returns
(`0x00CDB0B7..0x00CDB0DA`). No instruction of the arm or of `0x00CD5D20`
writes to the engine or to the record. The stores are to stack locals, and the
helpers `0x00CD3410`, `0x00CD2A30`, `0x00CD2B00` and `0x00446F50` receive stack
locals and the dword at handler `+0x04`. `0x00CD3410` was not traced past its
own body. So the destroy routine refuses a tentative record, the refusal is
silent with these three handlers, and no destroy is queued for a later call.

The same holds for the other reporters seen on these paths. Slots `+0x58`,
`+0x5C`, `+0x60`, `+0x64`, `+0x68`, `+0x74`, `+0x78`, `+0x7C`, `+0x80`,
`+0xA8` and `+0xB4` are `ret 8` and slot `+0x6C` is `ret 0xC` in all three
vtables. They serve `0x00CD5120`, `0x00CD51A0`, `0x00CD5220`, `0x00CD52A0`,
`0x00CD5320`, `0x00CD54A0`, `0x00CD5520`, `0x00CD55A0`, `0x00CD5620`,
`0x00CD5CA0`, `0x00CD5E10` and `0x00CD53A0`.

### Release of a tentative record

STATIC. `0x00CD8210` takes a record. Its callers are `0x00CCD7FA`,
`0x00CCD8B0`, `0x00CCDB4E`, `0x00CD2972`, `0x00CFFDCF`, `0x00D0071C`,
`0x00D2AC98` and `0x00D2AFA2`. In order it:

1. Calls `0x00CE1890`, tentative slot `+0x04` (`0x00CD823F`).
2. Reads the record id and asks `0x00D033A0` whether its count in S is exactly
   1. If so it calls `0x00CE1920`, tentative slot `+0x08`
   (`0x00CD8250..0x00CD8271`).
3. Calls `0x00D03490`, which subtracts 1 from the count and erases the id from
   S at zero (`0x00CD8283`, `0x00D034CF..0x00D034EC`).
4. When step 2 found a count of 1, sets the record name to an empty string
   through `0x00CE15C0` and sets the record id to the base value of its key
   class through `0x00D03610` and `0x00CE1CC0` (`0x00CD828C..0x00CD82CE`).

`0x00CE1CC0` stores the id at record `+0x70` and, when `0x00D03680` finds the
id equal to the base value of its class, sets record byte `+0x7E` to 1
(`0x00CE1CCE..0x00CE1CE6`). So a released tentative record stays allocated and
in the `0x10009` table, with a base id and no name.

The factory reuses such records. Before it creates anything, `0x00CD9360`
walks the `0x10009` table twice.

| Walk | Instructions | A record matches when | Effect |
|---|---|---|---|
| Live | `0x00CD9460..0x00CD952A`, hit at `0x00CD9672`. Skipped when the first argument is an empty name (`0x00CD9411..0x00CD941B`, `0x00CD9479`) | Its id is not a base value, its class byte equals the requested one (`0x00D03360`) and its dword `+0x54`, the second dword of the name member at `+0x50`, equals the second dword of the local string that was assigned from the result of `0x00CEDE40` on the name argument (`0x00CD9426..0x00CD9435`, `0x00CD94F7..0x00CD94FE`) | `0x00D037A0` adds a reference, `0x00CD7850` is called at `0x00CD96A8` and the record is returned (`0x00CD9672..0x00CD9700`) |
| Free | `0x00CD954A..0x00CD9667`, hit at `0x00CD9705` | Its id is a base value, its class byte equals the requested one, and either `0x00CE1620` cannot resolve its stored parent name or that parent name equals the requested class name through the string compare `0x00445D20` (`0x00CD95D6..0x00CD963F`) | The record gets the parent again through `0x00CE1600` and joins the new record tail at `0x00CD9845` |

The shared tail sets the name, calls `0x00D038C0` for a key and stores it
through `0x00CE1CC0` (`0x00CD9845..0x00CD986F`).

INFERRED. Tentative records are pooled. One is never freed by the destroy
routine. It cycles between a keyed state and a free state for the life of the
engine. No path from a tentative record to the record destructor `0x00CE2970`
was found apart from the collector route below.

### States 0x1000A, 0x10008 and 0x10007

STATIC. For `0x1000A` the routine first reads the record id and asks
`0x00D13500` on the object at engine `+0x1C8`. A true answer takes
`0x00D03700`, which releases one reference. A false answer takes `0x00D03500`,
which erases the id from the count map (`0x00CDAEF8..0x00CDAF35`).

The common path then runs for `0x1000A`, `0x10008` and any other state, which
by the writers above is `0x10007`. It opens with `0x00CF5450` on the object at
engine `+0x184` with a copy of the record id (`0x00CDAF4B..0x00CDAF6A`), a
call not traced here. Then:

1. The finalize dispatch `0x00CE24C0` (`0x00CDAF72`), as on the linked page.
2. `0x00CF0B90` on the object at engine `+0x1C0` with the holder pointer
   (`0x00CDAF77..0x00CDAF8C`).
3. `0x00CE2AD0` (`0x00CDAF94`). For `0x10008` only, it calls `0x00D11A00` on a
   non null wrapper at record `+0x14` and, when record `+0x70` is not
   `0xE0000000`, calls `0x00CEADF0` on the object at engine `+0x214` with the
   id (`0x00CE2B00..0x00CE2B25`). For every state it sets byte `+0x7E`, clears
   the vector at `+0x30` and, with a parent at `+0x0C`, jumps to `0x00CE27A0`
   on the parent.
4. `0x00D0A650` on engine `+0x17C` and `0x00CDA870` (`0x00CDAF99..0x00CDAFA8`).
5. `0x00CE1CC0` with a pointer to `0x0130C778`, which sets record `+0x70` to
   `0xE0000000` (`0x00CDAFAD..0x00CDAFB5`).
6. The token table entry is set to nil, as described above.
7. The record name at `+0x50` is pushed as a string and nil is stored under it
   in the globals table (`0x00CDB009..0x00CDB035`, `0x00CF3A70` passes index
   `0xFFFFD8EE`).
8. `0x00CDAB80` with the name, and for a record that `0x00CE16C0` rejects,
   `0x00D0BA80` on engine `+0x1D0` (`0x00CDB03A..0x00CDB057`).

The routine does not free the record. The only direct caller of the freeing
routine `0x00CE2B80` is `0x00D080CC`. INFERRED: that site is the collector
callback of the holder userdata, so the record memory goes when the Lua
collector frees the holder.

`0x00CE27A0` does nothing when the parent word `+0x74` is 0. Otherwise it
subtracts 1 from it. When that word and the word at `+0x78` are then both 0, the parent has a name, and `0x00CE33E0` does not
find the name in the object at engine `+0x210`, it calls `0x00CDAEB0` on the
parent (`0x00CE27A3..0x00CE27DF`). `0x00CE2750` does the same after
subtracting 1 from `+0x78`, and `0x00CE2880` has a third copy at `0x00CE290E`.
`0x00CE1650`, called at `0x00CC706E`, adds 1 to `+0x78`.

INFERRED. A class record is destroyed with its last instance unless something
holds it through `+0x78` or its name is in the set at engine `+0x210`. The
next instantiation of that class name would need the class defined again. The
contents of the set at `+0x210` were not traced.

## Engine release walk 0x00CDB5C0

STATIC. The three direct callers:

| Call | In | What it is |
|---|---|---|
| `0x00CC965A` | `0x00CC9650` | Holder reset. With a non null engine at holder `+0x00` it calls `0x00CDB5C0`, then the engine destructor `0x00CDC040`, frees the engine and clears the holder (`0x00CC9653..0x00CC9675`) |
| `0x00CC9B77` | `0x00CC9B40` | Holder destructor, the same three steps (`0x00CC9B69..0x00CC9B92`) |
| `0x00CDC074` | `0x00CDC040` | The engine destructor calls the walk first |

`0x00CDB5C0` returns at once when engine `+0x04` is null (`0x00CDB5E8..0x00CDB5EF`)
and it clears `+0x04` itself at `0x00CDB77D`. So on the first two routes the
second call from the destructor does nothing.

The engine destructor has four direct call sites: `0x00CC9667` and
`0x00CC9B84` after the walk calls above, `0x00CC9BA8` later in `0x00CC9B40`,
and `0x00CC9BD9` in `0x00CC9BD0`, whose only direct reference is the jump at
`0x00EF4D17`. Each of them reaches the walk through `0x00CDC074`.

`0x00CC9650` has one caller, `0x00578263` in `0x00578230`. `0x00CC9B40` is
called at `0x0057820A` in `0x00578090`, at `0x00578270` in `0x00578230`, at
`0x0057A471` in `0x0057A3C0` and at `0x00581699`. The
[logout page](../net/logout-and-title-return.md#reset-0x004daf00) records
`0x00578230` as the script engine release of the reset, called at
`0x004D9C4E`, `0x004DB0B5` and `0x004DCE82`.

So the walk runs once per engine, when the engine is released. It is not a
per frame or per zone pass.

Its body, in order:

1. Sets engine byte `+0x225` (`0x00CDB5FD`) and calls `0x00CF0ED0` on a non
   null object at `+0x1C0`.
2. Reads the registry table of token `0x10008` and iterates it with the next
   routine `0x00DCEBD0` (`0x00CDB615..0x00CDB655`). For each value it reads
   the holder under the light userdata key from `0x0130D4E0`, takes the record
   from the holder, calls control slot `+0x14` through `0x00CCC9E0` and then
   `0x00CDA870` (`0x00CDB660..0x00CDB6C1`).
3. With a non null S, calls the sweep `0x00CDB180` described under
   [reference counts](#reference-counts).
4. Destroys and clears the objects at `+0x214`, `+0x04`, `+0x1C0`, `+0x1D0`,
   `+0x00` and `+0x1C4`, and clears `+0x1BC` (`0x00CDB708..0x00CDB804`). The
   member at `+0x218` is released through its slot 0 and reset to the static
   address `0x0130D028`, not to 0 (`0x00CDB737..0x00CDB75A`). When handler byte `+0x08` is set it first
   clears S `+0x55` (`0x00CDB7CE..0x00CDB7E1`).

The loop of step 2 covers the `0x10008` table only. Records in the `0x10007`,
`0x10009` and `0x1000A` tables do not get slot `+0x14` from that loop. The
sweep of step 3 can still hand a class `0x0F` id in the set at `+0x1B0` to the
destroy routine, whose common path holds the finalize dispatch.

Byte `+0x225` is cleared at `0x00CDC788` in the engine constructor and has one
reader in the scanned range `0x00CC6000..0x00D40000`, at `0x00D0D2C1`. There a
set byte skips an indirect call through slot `+0x18` of the object at `+0x04`
of the reader's own object (`0x00D0D2C1..0x00D0D2EE`). That routine was not
identified.

## Id space object at engine +0x1C4

### Layout and routines

STATIC. The constructor `0x00D03B70` builds two hash containers, at S `+0x04`
and S `+0x2C`, sets bytes `+0x54` and `+0x55` to 1, and stores `0xA0000000` as
the value of class 0 (`0x00D03BA4..0x00D03BE6`).

| Member | Content |
|---|---|
| S `+0x04` | Map from a class byte to a node whose `+0x0C` is the base value of that class |
| S `+0x2C` | Map from an id to a node whose `+0x0C` is a reference count |
| S `+0x54` | Gate byte of the reference count |
| S `+0x55` | A second byte, written at `0x00D03BD9` and `0x00CDB7E1`. No reader was found in the scanned range |

The class byte of an id is `(id >> 20) & 0xF` (`0x00D03340`). The null id
`0xE0000000` at `0x0130C778` is tested by the callers before they ask S
(`0x00CD8166`, `0x00CD8198`, `0x00CD81D8`, `0x00CDB134`, `0x00CDB1F0`,
`0x00CDCC41`, `0x00CDDEEF`, `0x00CE2B0F`).

| Routine | Does | Direct callers |
|---|---|---|
| `0x00D03360` | True when the class byte of the id equals the byte argument | `0x00CD94EE`, `0x00CD95CD` |
| `0x00D033A0` | True when the id is in the count map with count 1 | `0x00CD8265` |
| `0x00D03420` | Returns the count, or 0 for an absent id | `0x00CDB1D7`, `0x00CDDF68` |
| `0x00D03490` | Count minus 1, erase at 0 | `0x00CD8283` |
| `0x00D03500` | Erase the id | `0x00CDAF29` |
| `0x00D03610` | Returns the base value of the id's class | `0x00CD82C0` |
| `0x00D03680` | True when the class is registered and the id equals its base value (`0x00D036ED`) | `0x00CCE0E0`, `0x00CD94D5`, `0x00CD95B0`, `0x00CE1CD8` |
| `0x00D03700` | Release, described below | `0x00CDAF35`, `0x00CDB0F4` |
| `0x00D037A0` | Add a reference, described below | `0x00CCE0F0`, `0x00CD968A`, `0x00D2C95E`, and through the jump `0x00CD80D0` from `0x00CC7162` and `0x00D30478` |
| `0x00D038C0` | Allocate a key in a class | `0x00CD9861`, `0x00CD9B4E` |
| `0x00D03A50` | Convert a low id to a class `0x0F` key | `0x00CD806A` |

The predicates `0x00D03540` and `0x00D035D0` are on the
[event base page](../event/event-base-callback-arguments.md#runeventfunction-binding).

### Which objects get a key

STATIC. `0x00D038C0` takes a pointer to a class byte. It creates the class
node with base `(class + 0xA00) << 20` when absent, then counts up from base
plus 1 and returns the first value that the count map does not hold
(`0x00D03911..0x00D039BB`). It inserts the key with a count of 0 when the key
is in class `0x0F`, and with a count of 1 otherwise (`0x00D039CA..0x00D03A2F`).

The search always starts at base plus 1, so a released key is handed out again
before any higher value.

| Caller | Class byte | Objects |
|---|---|---|
| `0x00CD9861` in the factory `0x00CD9360` | The byte its third argument points to (`0x00CD9851..0x00CD9861`) | Tentative records |
| `0x00CD9B4E` in `0x00CD99F0` | The byte at `0x0130D426`, which is `0x0F` (`0x00CD9B44`) | The `global`, `math`, `string` and `table` records |

The factory has seven direct call sites, one in each of `0x00CC80A0`,
`0x00CC8140`, `0x00CC81E0`, `0x00CC8280`, `0x00CC8340`, `0x00CC83C0` and
`0x00CC8440`. `0x00CC8340` and `0x00CC83C0` have no direct caller. The nine
callers of the other five push one of three pointers as the class argument.
The file bytes at `0x012BFB65`, `0x012BFB66` and `0x012BFB67` are 1, 2 and 3.

| Pointer | Class | Key range base | Push sites | Builder |
|---|---|---|---|---|
| `0x012BFB65` | 1 | `0xA0100000` | `0x006E2306`, `0x006E247B`, `0x006E2607` | The group control builders of the [group control name page](group-control-name-selection.md) and the [work nesting page](work-nesting-arrays.md) |
| `0x012BFB66` | 2 | `0xA0200000` | `0x006E2845`, `0x006E287D`, `0x006E28BA`, `0x006E2A37` | The item control builders `0x006E2770` and `0x006E2970` of the [item package page](item-package-client-model.md) |
| `0x012BFB67` | 3 | `0xA0300000` | `0x006DF0B9` | One site, before the call at `0x006DF0CA`. The pushes at `0x006DF0AB..0x006DF0B0` name the descriptors of `WidgetHandle` and `LuaControl` for a cast |

INFERRED. Class 3 keys belong to widget handle controls. The builder around
`0x006DF0CA` was not read beyond those pushes.

`0x00D03A50` always uses class `0x0F`. It returns base plus its argument and,
when that id is absent from the count map, inserts it with a count of 0
(`0x00D03AFD..0x00D03B45`). The linked registry page covers the route into it.
The third class map insert, at `0x00D04AA8`, serves only the constructor's
class 0, as the group store page records.

So four classes of key come from the client itself: 1, 2 and 3 for tentative
records, and `0x0F` for the library records and for converted static ids.
Class 0 has a base and no allocation site.

### Reference counts

STATIC. `0x00D037A0`, add a reference:

- With gate byte `+0x54` equal to 0 and an id that passes `0x00D03540` with
  class `0x0F`, it returns without counting (`0x00D037A6..0x00D037D3`).
- Otherwise it looks the id up in the count map and adds 1 to node `+0x0C`
  (`0x00D037D5..0x00D03808`). It does not insert. When the lookup returns the
  end node it calls `0x009D22B4` first (`0x00D037FA..0x00D03803`).

`0x00D03700`, release:

- With gate byte `+0x54` equal to 0 it returns false (`0x00D03706..0x00D0370C`).
- An absent id, or a count of 0, returns true (`0x00D0374E..0x00D0376D`).
- Otherwise it subtracts 1 and returns whether the count reached 0
  (`0x00D03780..0x00D03794`).

One clearing site of the gate byte was found, `0x00CD85B0`, reached by the
jump at `0x00CC96F2`. The routine at `0x00CC96F0` has no direct caller and its
address does not occur as a dword in the file. The readers found through a
pointer loaded from engine `+0x1C4` or through S itself are `0x00D03706`,
`0x00D037A6`, `0x00CDA9D9` and `0x00CDDF62`. Two more byte compares at
`+0x54`, at `0x00D2AC1C` and `0x00D2C90A`, use a base register that was not
traced.

The release by id is `0x00CDB0E0`, reached by the jump at `0x00CC7172` from
six sites (`0x006DCFD9`, `0x006F7F5C`, `0x00707E06`, `0x00707F77`,
`0x0076799B`, `0x008A3658`) and called at `0x00D2AC09` and `0x00D30209`. It
calls `0x00D03700`, then looks the id up in a set at engine `+0x1B0`. When the
id is not in that set, is not `0xE0000000`, passes `0x00D035D0` and has a
record in engine `+0x17C`, and the release returned true, it calls the destroy
routine on that record (`0x00CDB0ED..0x00CDB16E`).

The set at engine `+0x1B0` is filled by `0x00CDA9D0`, which inserts an id only
when the gate byte is set and the id is absent (`0x00CDA9D0..0x00CDAA1E`). Its
one route is the jump at `0x00CC71A2`, called at `0x008A2769`. The sweep
`0x00CDB180` walks the set, destroys the record of each class `0x0F` id whose
count is 0, and empties the set (`0x00CDB188..0x00CDB259`). It is reached by
the jump at `0x00CC71B2` from `0x00893C73`, `0x00893CEB`, `0x00893D51`,
`0x00893E58` and `0x00893EC1`, and from the engine release walk.

INFERRED. A class `0x0F` record lives while something holds a reference to its
id. The last release destroys it at once, unless the id was put in the set at
`+0x1B0`, in which case the sweep destroys it later. Those five sweep callers
were not traced.

The add and convert wrappers are paired at their call sites. `0x00CC70E0`
(convert) is called at `0x006DDAD7`, `0x006E2087`, `0x006FF443`, `0x00767A4C`,
`0x0078CD06` and `0x008A33D3`, and `0x00CC7160` (add) at `0x006DDB02`,
`0x006E20BE`, `0x006FF46D`, `0x00767A5D`, `0x0078CD68` and `0x008A3430`.
`0x00CC70E0` has two more callers, `0x0078CEE4` and `0x00792EC2`.

### Relation to wire actor ids

STATIC. The instance creator does not ask S for a key.

- With an id other than `0xE0000000` it first looks the id up in engine
  `+0x17C` through `0x00CD8160`. A hit reports through `0x00CD5520` and
  returns the existing record (`0x00CDCC3F..0x00CDCC69`).
- Otherwise it creates the record and stores the caller's id with
  `0x00CE1CC0` (`0x00CDCE80..0x00CDCE88`).

The count map inserts found are in `0x00D038C0` and `0x00D03A50`. The
insert routine `0x00D04570` has two callers, `0x00D03A2F` in the first and
`0x00D04B38` in the helper `0x00D04AE0` that the second calls at `0x00D03B40`.
So, on the inserts found, an id that arrives from the server is in the count
map only if the client created the same value first.

INFERRED consequences:

- An actor id from the wire carries no reference count. A release of it
  through `0x00CDB0E0` returns true from `0x00D03700` and then destroys
  nothing unless the id is in class `0x0F`.
- Instance ids and client keys share one lookup container, engine `+0x17C`.
  The classes `0xA01`, `0xA02`, `0xA03` and `0xA0F` are client allocated from
  1 upward, lowest free value first.
- An instance whose id equals a registered base value (`0xA0000000`, and
  `0xA0100000`, `0xA0200000`, `0xA0300000` or `0xA0F00000` once those classes
  exist) gets record byte `+0x7E` set by `0x00CE1CC0`, the mark of a free
  tentative record.

The page on [server chosen ids](../actor/client-actor-pools-and-release.md#server-chosen-ids)
covers the separate scene actor pools.

## Work memory pools

STATIC. `Component::Lua::GameEngine::WorkMemoryAllocator::ImplInterface` is
the vtable `0x00FDFFA4`, with a destructor in slot 0 and six pure slots. The
catalog holds 13 `Impl<size,count>` vtables at `0x00FDFFE4..0x00FE0164`, in
steps of `0x20`.

### One Impl

Every `Impl` has the same shape. For `Impl<64,800>`, vtable `0x00FE0164`:

| Slot | Function | Body |
|---|---|---|
| 0 | `0x0077B3F0` | Destructor |
| 1 | `0x0077B390` | Allocate. Loads the free head at `+0xC80C`. When it equals the end at `+0xC810` it stores 0 to address 0 (`0x0077B39E`). It then returns the head and stores the head's first dword as the new head |
| 2 | `0x0077B3C0` | Free. Stores the old head in the block and makes the block the head |
| 3 | `0x0077B370` | Returns the block size, `0x40` |
| 4 | `0x0077AD90` | Returns the buffer start, object `+0x09`. Shared by all 13 classes |
| 5 | `0x0077B3E0` | Returns the buffer end |
| 6 | `0x0077B380` | Returns the buffer size, `0xC800` |

The constructor links each block to the next and the last block to the end
address, as the linked item page describes. So the free list is exhausted
exactly when the head equals the end, and slot 1 then writes through a null
pointer before it reads the end address as a block. The store is skipped only
by the branch for a head that differs from the end, and no slot grows the
buffer.

A script that reads each constructor and each slot 1 finds the same store in
all 13 classes.

| Class | Vtable | Constructor | Block | Count | Null store in slot 1 |
|---|---|---|---|---|---|
| `Impl<18688,1>` | `0x00FDFFE4` | `0x0077A270` | `0x4900` | 1 | `0x0077A30E` |
| `Impl<512,1>` | `0x00FE0004` | `0x0077A3D0` | `0x200` | 1 | `0x0077A45E` |
| `Impl<10496,1>` | `0x00FE0024` | `0x0077A520` | `0x2900` | 1 | `0x0077A5BE` |
| `Impl<256,16>` | `0x00FE0044` | `0x0077A680` | `0x100` | 16 | `0x0077A71E` |
| `Impl<512,4>` | `0x00FE0064` | `0x0077A7E0` | `0x200` | 4 | `0x0077A88E` |
| `Impl<256,64>` | `0x00FE0084` | `0x0077A950` | `0x100` | 64 | `0x0077A9EE` |
| `Impl<384,64>` | `0x00FE00A4` | `0x0077AAB0` | `0x180` | 64 | `0x0077AB5E` |
| `Impl<1408,2>` | `0x00FE00C4` | `0x0077AC20` | `0x580` | 2 | `0x0077ACCE` |
| `Impl<20480,8>` | `0x00FE00E4` | `0x0077ADA0` | `0x5000` | 8 | `0x0077AE4E` |
| `Impl<1024,8>` | `0x00FE0104` | `0x0077AF10` | `0x400` | 8 | `0x0077AFBE` |
| `Impl<1280,8>` | `0x00FE0124` | `0x0077B080` | `0x500` | 8 | `0x0077B12E` |
| `Impl<512,8>` | `0x00FE0144` | `0x0077B1F0` | `0x200` | 8 | `0x0077A71E`, slot 1 shared with `Impl<256,16>` |
| `Impl<64,800>` | `0x00FE0164` | `0x0077B2F0` | `0x40` | 800 | `0x0077B39E` |

`Impl<512,8>` shares slots 1, 2, 5 and 6 with `Impl<256,16>`. Both buffers
are `0x1000` bytes, so the head and end offsets agree.

### Provider objects per control class

STATIC. The static provider objects sit at `0x0134BC70..0x0134C070` in steps
of `0x20`. A static initializer in `0x00F188E0..0x00F19140` either passes the
object to an outer constructor that allocates an `Impl` and stores it in the
first dword, or constructs only the member at `+0x04`. In the second case the
object address occurs in the file only as the push in a slot 6 routine and in
an exit handler, and the object lies past the raw data of `.data`.

Control slot 6 passes three provider objects to Operator slots `+0x34`,
`+0x38` and `+0x3C`. The item page traces that call and the
[access classes](../net/sync-writer-classes.md#access-classes) section names
the selector of each Operator slot: save for `+0x34`, temp for `+0x38`, sync
for `+0x3C`.

| Slot 6 | Control classes with that slot | Save `+0x34` | Temp `+0x38` | Sync `+0x3C` |
|---|---|---|---|---|
| `0x006DE3E0` | `MyPlayer` | `0x0134BC90` `Impl<512,1>` | `0x0134BC70` `Impl<18688,1>` | `0x0134BCB0` `Impl<10496,1>` |
| `0x006DE610`, `0x006DEAC0` | `NpcBase`, `PlayerBase` | `0x0134BCF0` none | `0x0134BCD0` none | `0x0134BD10` none |
| `0x006DCB10` | `DirectorBase` | `0x0134BD50` none | `0x0134BD30` `Impl<256,16>` | `0x0134BD70` `Impl<256,16>` |
| `0x006DC000` | `AreaBase`, `PrivateAreaBase` | `0x0134BDB0` none | `0x0134BD90` `Impl<512,4>` | `0x0134BDD0` none |
| `0x006DC570`, `0x006DC950`, `0x006DECE0` | `CutScene`, `Debug`, `SpreadSheet` | `0x0134BE10` none | `0x0134BDF0` `Impl<256,64>` | `0x0134BE30` none |
| `0x006DEE90` | `WidgetBase` | `0x0134BE70` none | `0x0134BE50` `Impl<384,64>` | `0x0134BE90` none |
| `0x006DCA90`, `0x00776D50` | `DesktopWidget`, `DesktopUtil` | `0x0134BED0` none | `0x0134BEB0` `Impl<1408,2>` | `0x0134BEF0` none |
| `0x006DCA40` | `DebugBase` | `0x0134BF30` `Impl<1024,8>` | `0x0134BF10` `Impl<20480,8>` | `0x0134BF50` none |
| `0x006DC490` | `CommandDebuggerBase` | `0x0134BF90` `Impl<512,8>` | `0x0134BF70` `Impl<1280,8>` | `0x0134BFB0` none |
| `0x006DD540` | `ItemBase` | `0x0134BFF0` none | `0x0134BFD0` none | `0x0134C010` `Impl<64,800>` |
| `0x006DD1F0` | `GroupBase` | `0x0134C050` none | `0x0134C030` `Impl<256,64>` | `0x0134C070` `Impl<256,64>` |

The class column lists the vtables in the catalog whose slot 6 holds exactly
that function. A derived class without its own slot 6 inherits its parent's
row. The initializer sites are `0x00F188E5`, `0x00F18905`, `0x00F18925`,
`0x00F18A65`, `0x00F18AE5`, `0x00F18B05`, `0x00F18BE5`, `0x00F18CC5`,
`0x00F18DA5`, `0x00F18E85`, `0x00F18EA5`, `0x00F18F25`, `0x00F18F45`,
`0x00F19085`, `0x00F190A5` and `0x00F19125`. The allocation sizes pushed by
the outer constructors are the buffer size plus `0x14`.

Three points follow from the table.

- `0x0134BCD0`, `0x0134BCF0` and `0x0134BD10` hold no `Impl`. The container
  install `0x00CFE640` returns when the first dword of its argument is 0
  (`0x00CFE669..0x00CFE671`), so `NpcBase` and `PlayerBase` containers get no
  provider and keep the branch without one.
- `CutScene`, `Debug` and `SpreadSheet` share one pool object, and so do
  `DesktopWidget` and `DesktopUtil`.
- `MyPlayer` has one block per container.

### Behaviour at the limit

STATIC. The apply routine `0x00CFE800` shows one use of a provider. With a
provider present and an empty container buffer it calls slot 3 of the `Impl`
and resizes the buffer to that many bytes through `0x00CFF830`
(`0x00CFE83E..0x00CFE85E`). So a container buffer is one block long.

UNPROVED. The call of slot 1 was not located. The resize goes through
`0x00CFF630` and the allocator of the buffer, which were not read, and a
search of the scanned range for a direct `call [reg+4]` form found none.

INFERRED, on the reading that a container takes one block when its buffer is
first filled and returns it when the buffer is released. The number of live
containers of one kind is bounded by the count of the pool: 16 for director
temp and sync, 4 for area temp, 64 for widget temp, 64 for group temp and
sync, 64 shared by cutscene, debug and spreadsheet temp, 2 for desktop widget
temp, 800 for item sync and 1 for each `MyPlayer` container. One more
allocation than that reaches the null store in slot 1. Whether a released
tentative record returns its block was not traced.

## Full collection at 0x0076892A

STATIC. `0x007687F0` calls `0x0078BBB0` at `0x00768923` and then, with no
branch between, passes the address at `+0x04` of the object in `edi`, the
same address it pushed as the first argument of `0x0078BBB0` at
`0x0076891B..0x0076891E`, to `0x00CC7760` (`0x00768928..0x0076892A`).
`0x00CC7760` reads the engine pointer from that address. The three conditional jumps before
that point, at `0x0076886F`, `0x0076889C` and `0x007688E3`, all land at or
before `0x007688F9`. `0x00CC7760` jumps through `0x00CD7CB0` to `0x00CF3B60`,
which the [GC page](lua-gc-controller.md#other-game-side-lua_gc-call-sites)
records as `lua_gc(L, 2, 0)` without the gate byte.

`0x007687F0` has two callers, `0x00772DF4` in the listener `0x00772C80` and
`0x00774618` in `0x00774530`. The
[initializer route page](../net/guildleve-initializer-route.md) and the
[target selection page](target-selection-receivers.md) record `0x007687F0` as
the binder that passes key, class and value vector to `0x0078BBB0` for
instance creation and the `_onInit` hand off.

So every pass through the binder runs one full collection after the instance
is created, whatever the stepped controller is doing. Paths that throw out of
`0x0078BBB0` skip it.

INFERRED. The cost of a full collection is paid once per script instance that
the binder creates, so a burst of instantiations costs one full collection
each. This is also the point where holders of records destroyed earlier are
freed.

## Leads for a server

These are INFERRED from the sections above and were not run.

- A second instantiation under an id that already has a record does not
  replace it. The creator returns the existing record and the report goes to a
  `ret 8` stub.
- Ids of the form `0xA01xxxxx`, `0xA02xxxxx`, `0xA03xxxxx` and `0xA0Fxxxxx`
  are handed out by the client from 1 upward for groups, items, widget handles
  and static or library records. A server id in one of those ranges can
  collide with a record the client made itself, in the one container both
  share.
- A director, area, group or item control count above the pool count of its
  class is a candidate for a client fault, on the one block per container
  reading.
- The slot `+0x14` loop of the engine release walk covers instances only.
  Tentative records get no finalize call from it. A class `0x0F` record can
  still reach the destroy routine through the sweep the walk calls.
- A class record can be destroyed with its last instance. Whether the classes
  a server names are protected by the set at engine `+0x210` is open.

## Open

- The caller of `Impl` slot 1 and slot 2, and so the exact number of blocks a
  control takes and when it returns them.
- Whether a `0x1000A` record's control is a `LuaGlobalTentativeControl`, read
  from a cast on such a record.
- Whether every id that the four callers of `0x00CDDE20` pass is in class
  `0x0F`. The create branch does not test it.
- What `0x00CF5450` on engine `+0x184` does at the head of the destroy common
  path, and what `0x00CD7850` does on the live walk hit.
- The base objects of the byte compares at `+0x54` at `0x00D2AC1C` and
  `0x00D2C90A`, and so whether the gate byte has more readers.
- Any insert into the count map of S that does not go through `0x00D04570`.
- The routine around `0x00CDA0A0` that sets `0x10008` at `0x00CDA2D7`, and its
  indirect caller.
- The contents and writers of the set at engine `+0x210`, and the callers of
  `0x00CE1650` beyond `0x00CC706E`.
- Whether `0x00D080CC` is the collector callback of the holder userdata.
- The eight callers of `0x00CD8210` and the events that release a tentative
  record.
- The five callers of the sweep route `0x00CC71B0` and the one caller of the
  set insert at `0x008A2769`.
- Whether anything reaches `0x00CC96F0` through a table, and so whether the
  gate byte S `+0x54` is ever cleared.
- Any reader of S `+0x55` outside the scanned range.
- The builder around `0x006DF0CA` and the identity of class 3 controls.
- The routine that uses token `0x10006` at `0x00D114C8`.
- The reader of engine byte `+0x225` at `0x00D0D2C1`.
- What `0x00D13500` on engine `+0x1C8` decides for a `0x1000A` record.
- What `0x009D22B4` does when `0x00D037A0` is given an id that is not in the
  count map. The
  [failure routes page](native-argument-failure-routes.md#0x009d22b4) owns
  that routine.
- Run-time behavior. No client was run.

## Reproduction

1. Verify the executable size and SHA-256 above.
2. Read the dwords at `0x0130D4E0..0x0130D508`, the dword at `0x0130C778`, the
   bytes at `0x012BFB65..0x012BFB67` and the byte at `0x0130D426` from the PE
   sections.
3. Disassemble with
   `llvm-objdump -d --no-show-raw-insn --x86-asm-syntax=intel` over
   `0x00CE1600..0x00CE1740`, `0x00CDAEB0..0x00CDB260`,
   `0x00CDB5C0..0x00CDB820`, `0x00CD5D20..0x00CD5D95`,
   `0x00CD8210..0x00CD8300`, `0x00CD9360..0x00CD99F0`,
   `0x00D03340..0x00D03C00`, `0x0077A270..0x0077B440`,
   `0x006DC000..0x006DEEC0`, `0x00F188E0..0x00F19140` and
   `0x007687F0..0x00768950`.
4. Scan `.text` for a rel32 `call` or `jmp` to each routine named in a
   "callers" statement, and scan the file for each cell and provider address
   as a 32 bit literal.
5. Read the cells at `+0xAC` of the vtables `0x0110E564`, `0x00FE0184` and
   `0x00FE0FAC`, and the seven cells of each vtable at
   `0x00FDFFA4..0x00FE0164`.
