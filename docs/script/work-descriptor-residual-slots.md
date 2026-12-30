# Work descriptor residual slots: dump, swap, alternate store and member walk

[Work member type descriptors](work-type-descriptors.md) tables the 29 slots
of the `Component::Lua::GameEngine::Work` descriptor classes and leaves the
callers of several slots open. This page records those callers: who runs the
slot 17 byte swap, what slots 18 and 19 print and who collects the text, what
the slot 25 store does, which event starts the slot 6 member walk, and what
the argument objects of slots 12 to 15 and 28 are. It also bounds
`WorkAccessorBase`.

Other pages own the parts they already record. This page links to them and
does not restate them.

- Slot table, descriptor sizes, tags and the per class bodies:
  [Work member type descriptors](work-type-descriptors.md#tables-and-slots).
- The dword at `0x0134B368`, its 37 stores of -1 and writer byte `+0x0E`:
  [Writer byte +0x0E](../net/sync-writer-classes.md#writer-byte-0x0e).
- The gated call `0x00CC7EE0` after the item work block apply:
  [The gated call after the apply](../net/s2c-0176-0190-lookup-entry.md#the-gated-call-after-the-apply).
- `ErrorMessage` slots 67 and 68, `0x00D2AB60` and the slot 6 walker
  `0x00D1D600`:
  [Work ErrorMessage class](../net/work-error-message.md#call-sites).
- Work keys `_save`, `_temp`, `_sync`, `_tag`, `_bind` and `_debug`:
  [Widget work members](widget-work-members.md#member-creation).
- `_bindWork_lua` and `_bindWorkNestingArray_lua`:
  [Lua bootstrap chunks](lua-bootstrap-chunks.md).
- The engine routines without a reference, record `+0x10` and the save
  selector byte `0x01377FB9`:
  [Whole container routines](../event/group-client-save-and-temp-tables.md#whole-container-routines).

## Identity and method

| Item | Identity |
|---|---|
| Executable | `ffxivgame.exe`, FINAL FANTASY XIV 1.23b, build `2012.09.19.0001`, PE32 x86 |
| Size | `15996808` bytes |
| SHA-256 | `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9` |
| Image base | VA `0x00400000`. All addresses below are VAs |
| Tools | `llvm-objdump -d -M intel` over the file. Python reads of vtable cells, string literals and RTTI records through the PE section table. A Python scan of `.text` for `E8` and `E9` rel32 operands that resolve to a given address, and a Python scan of the whole file for a given little-endian dword. zword `xrefs` as a second reference search for three entries. Class names and slot lists from `config/ffxivgame.rtti.json` and `config/ffxivgame.vtable_slots.jsonl` |

STATIC is read from instructions or data at the cited address. INFERRED is a
reading that joins STATIC facts, with the join stated. UNPROVED is a
statement the evidence does not reach. No client code ran.

"No reference found" on this page means the rel32 scan and the dword scan
both return nothing for the entry address. A call through a computed pointer
is not excluded by either scan.

## Verdict

| Claim | Tier |
|---|---|
| Slot 17 has one walker, `0x00D1D780`, called only from `0x00D16310`, which walks the `_sync` pool at container `+0x68` | STATIC |
| `0x00D16310` is called only from `0x00CE4F20`, the tail of `0x00CC7EE0`, which runs only while the dword at `0x0134B368` is above zero | STATIC |
| The slot 17 swap therefore never runs on this executable | INFERRED |
| `ActorInformation` slot 17 `0x00D2B400` reverses the four bytes of an actor cell. `ReserveInformation` and `NestingInformation` keep the empty body | STATIC |
| Slot 18 prints one declaration list entry as Lua source text. Slot 19 prints the `_reserve` or `_nesting` declaration of a structural member and is empty for scalars | STATIC for the appended text and the empty body, INFERRED for the declaration reading |
| No slot 18 or slot 19 body calls a cell reader. The values they print are descriptor fields | STATIC |
| `0x00D178D0` and `0x00D179C0` collect that text per work container. `0x00CDCF40` wraps it in `function __lge_defineWork(actor,firstLoad)`, loads it as chunk `work.lua` and emits a CRC32 dword followed by the dumped chunk | STATIC for the text and the calls, INFERRED for the output layout |
| `0x00CD8350` checks the CRC32, loads the chunk and calls the global `__lge_defineWork` with two arguments | STATIC for the calls, INFERRED for the Lua reading |
| The producer entry `0x00CC8BD0`, the consumer entry `0x00CC8920` and the text variant entry `0x00CC7740` have no reference | STATIC |
| The work definition chunk is neither produced nor consumed in retail play | INFERRED |
| The write routine `0x00D272D0` calls slot 25 in place of the store when byte `+0x48` of the object behind its storage argument is set. The one setter found is the `_bind` key. The shared slot 25 body reads the assigned value as a number or a two element list and files a 12 byte record through `0x00CE67F0`. Neither routine stores through the cell location | STATIC |
| Slot 25 is the native half of `_bindWork` and is not a requested write path | INFERRED |
| `0x00D16150`, the slot 6 walk over all three pools, is called only from `0x00CE4C60` and `0x00CE5140`, which run when a work record is released or destroyed | STATIC for the callers, INFERRED for the release reading |
| The slot 6 walk, and so `ErrorMessage` slots 67 and 68, is not part of a server work update | INFERRED |
| The seven argument call at `0x00D22DC6` is the element slot 6 call inside the `Array2DInformation` slot 6 double loop | STATIC |
| The `2Darray` factory passes the element lookup result to the constructor untested, so a zero result is dereferenced at `0x00D23A76` | STATIC |
| The `WorkAccessorBase` table holds a destructor and ten cells with the pure call stub value `0x009D364D`. Its constructor has no reference, and no RTTI record names it as a base | STATIC |
| The `integer24` slot 14 body reads `+0x08` and `+0x0C` of its fourth argument and calls its slot `+0x10`. The `WorkAccessorBase` constructor initializes fields at those offsets | STATIC |
| That fourth argument is a `WorkAccessorBase` | INFERRED |
| On the `0x00CE4AB0` route the slot 12 visitor is the object at work record `+0x10` | STATIC |
| The class of that object | UNPROVED |

## Slot 17: in-place byte swap

### Bodies

STATIC. Six tables hold a slot 17 body of their own: the five below and
`Array2DInformation`. Every other descriptor table holds `0x00D25C50`, which
is `RET 0x1C` alone.

| Class | Slot 17 | Cell read and write | Observation |
|---|---|---|---|
| `Integer16Information` | `0x00D294B0` | `0x00D11CF0`, `0x00D11D30` | Exchanges the two bytes (`0x00D2950C..0x00D29524`) |
| `Integer32Information` | `0x00D29E00` | `0x00D11E50`, `0x00D11E90` | Reverses the four bytes (`0x00D29E60..0x00D29E89`) |
| `FloatInformation` | `0x00D2A2D0` | `0x00D11F90`, `0x00D11FD0` | Stores the value with `FSTP`, reverses the four bytes, then reloads the reversed dword with `FLD` and stores it again with `FSTP` as the argument of the write (`0x00D2A330..0x00D2A366`) |
| `ActorInformation` | `0x00D2B400` | `0x00D12040`, `0x00D12080` | Reverses the four bytes (`0x00D2B460..0x00D2B489`) |
| `ArrayInformation` | `0x00D22B00` | none | Calls slot 17 of the element descriptor at `+0x14` once per element, `+0x10` times (`0x00D22B27..0x00D22B85`) |

[Registration and fan-out](work-type-descriptors.md#registration-and-fan-out)
records the `Array2DInformation` body `0x00D23480`. The four scalar bodies
return at once when the storage dword is zero and use the
[element index](work-type-descriptors.md#element-index) rule. The array body
has no test of its own.

STATIC. `ReserveInformation` (`0x0110F8F4`) and `NestingInformation`
(`0x0110F974`) hold `0x00D25C50` in slot 17, read from the vtable cells. The
walk below does not descend into the fields of a nested record.

INFERRED. The float body passes the reversed bit pattern through the x87
stack. A reversed pattern that is a signalling NaN can change on that load.
No path reaches the body, so this has no effect.

### Caller chain

STATIC. In the descriptor code range `0x00D10000..0x00D2F000` three sites
load `+0x44` from a descriptor vtable: `0x00D1D7E4`, `0x00D22B46` and
`0x00D234F6`. The last two are the array and 2D bodies above. The slot bodies
have no rel32 caller.

| Step | Routine | Observation |
|---|---|---|
| 1 | `0x00765CB9`, `0x00765D71` | The two calls of `0x00CC7EE0`. The linked page owns the gate on `0x0134B368` |
| 2 | `0x00CC7EE0` | Passes its argument to the record lookup `0x00CEAC50` and tail jumps to `0x00CE4F20` with the result as receiver (`0x00CC7EE7..0x00CC7EFE`). The linked page records the argument as the Operator |
| 3 | `0x00CE4F20` | Walks the list whose head pointer is at record `+0x20` and calls `0x00D16310` on the dword at node `+0x1C` (`0x00CE4F53..0x00CE4FB7`). Its one reference is the jump at `0x00CC7EFE` |
| 4 | `0x00D16310` | Returns when container `+0x68` is zero. Otherwise builds a key record through `0x00D16080`, stores the byte at `0x0130D423` in it and calls `0x00D1D780` on `+0x68` (`0x00D16336..0x00D1636E`). Its one caller is `0x00CE4FA1` |
| 5 | `0x00D1D780` | Walks the member map and calls slot 17 of each member descriptor with the three index sentinels `0x0130D78C`, `0x0130D798` and `0x0130D79C` (`0x00D1D7DA..0x00D1D7FF`). Its one caller is `0x00D1636E` |

The file byte at `0x0130D423` is 2.
[Widget work members](widget-work-members.md#member-creation) records
container `+0x68` as the `_sync` pool.

INFERRED. The chain is the host byte order fix for a block that
`0x00765CF0` wrote into the `_sync` pool as raw bytes. On a host where
`0x0134B368` is above zero it would reverse every 16 bit, 32 bit, float and
actor cell of that pool after the block copy. The linked writer page records
that the dword is 0 and then -1 on this executable, so step 1 never calls
step 2. The join that is not STATIC is the absence of a computed store to
`0x0134B368`.

This is the same selector that sets writer byte `+0x0E`. The writers reverse
bytes of one property record as it arrives. The slot 17 walk reverses a whole
pool after a block copy. Neither runs here.

## Slots 18 and 19: declaration text

### The append routine

STATIC. `0x004E7290` takes a stream object and a C string and has several
hundred callers across the image. The bodies below pass it short literals.
They append a string object through `0x00567C10` and `0x004488F0` on stream
`+0x04`, and a number through `0x005434A0`.

INFERRED. `0x004E7290` is a stream insert of a C string. It is not specific
to this subsystem.

### Slot 18

STATIC. Slot 18 takes four arguments and returns with `RET 0x10`. The
literals are read from the file at the pushed addresses.

| Class | Body | Text appended |
|---|---|---|
| Scalars | `0x00D276E0` | `{"`, then `_X_` when descriptor byte `+0x0E` is set, the member name, `","`. Inside an `array`: the name from `0x00D212F0`, `",`, a number, `,"`. Inside a `2Darray`: the name from `0x00D21340`, `",`, a number, `,`, a number, `,"`. Then the slot 24 tag name and `"},` with a line feed (`0x00D2771D..0x00D2788F`) |
| `StringInformation` | `0x00D2D940` | The same head, the tag name, `",`, the dword at descriptor `+0x10` as a number (`0x00D2DAF8..0x00D2DB01`), and `},` with a line feed (`0x00D2D979..0x00D2DB0C`) |
| `TimerInformation` | `0x00D2DB50` | The same head, the tag name, then `",true},` when descriptor byte `+0x10` is set (`0x00D2DCD1`) or `",false},` when it is clear, with a line feed (`0x00D2DB89..0x00D2DD46`) |
| `ReserveInformation`, `NestingInformation` | `0x00D24A00` | `{"`, optional `_X_`, the name, `","`, the tag name, `",`, a number, `},`. A second arm adds the `0x00D212F0` name and one more number (`0x00D24A5F..0x00D24BF7`) |
| `AssignInformation` | `0x00D24940` | `{"`, the name from `0x00D212A0`, `",`, a number, `},` (`0x00D2497C..0x00D249C4`) |
| `ArrayInformation`, `Array2DInformation` | `0x00D22BA0`, `0x00D23570` | Forward to slot 18 of the element descriptor |

The scalar body takes neither arm when its second argument points to the
value of the dword at `0x0130D788`. Otherwise it takes the `array` arm when
its third argument points to the value of the dword at `0x0130D798` and the
`2Darray` arm when it does not (`0x00D27769..0x00D27794`). The walker below
passes the addresses `0x0130D788` and `0x0130D798` themselves.

INFERRED. The text of one entry has the shape of one declaration list entry,
`{"name","tag"}`, `{"name","array",count,"tag"}` or
`{"name","2Darray",rows,columns,"tag"}`. `0x00D212F0` and `0x00D21340` are
read as the `array` and `2Darray` name getters, the second from
[Declaration](work-type-descriptors.md#declaration).

STATIC. The declaration walker `0x00D1E0F0` pushes the literal `_X_` at
`0x0110F690` and `0x0110F698` (`0x00D1E26E`, `0x00D1E33A`) and sets a flag
byte to 1 on that arm (`0x00D1E300`). After the descriptor factory returns
it calls descriptor slot 26 when the flag is set
(`0x00D1E4C2..0x00D1E4CF`). The shared slot 26 body `0x00D25950` sets
descriptor byte `+0x0E`.

INFERRED. A member name that starts with `_X_` is declared without the
prefix and marks the descriptor, and slot 18 prints the prefix back. What
else reads the mark was not traced, apart from slot 19 below.

### Slot 19

STATIC. Slot 19 takes four arguments. The scalar tables, `AssignInformation`
and `Array2DInformation` hold `0x00D27440`, which is `RET 0x10` alone.

| Class | Body | Observation |
|---|---|---|
| `ReserveInformation` | `0x00D24C50` | Returns when byte `+0x0E` is set (`0x00D24C79..0x00D24C7E`). Appends the path argument, `.`, the member name, `._`, the slot 24 tag name and `=nil` with a line feed. When record 0 has a nonzero `+0x48` it appends the same left side, `={` with a line feed, the output of `0x00D1C5C0` and `}` (`0x00D24C93..0x00D24E2F`). With a count at `+0x14` that is not the sentinel it does the same per element with `[`, a number and `]._` (`0x00D24E3C..0x00D25044`) |
| `NestingInformation` | `0x00D25080` | Appends `if firstLoad then` with a line feed, the `={` and `}` form without the `=nil` line, and `end` (`0x00D250BB..0x00D25329`) |
| `ArrayInformation` | `0x00D22BD0` | Forwards to slot 19 of the element descriptor |

`0x00D1C5C0` jumps to the slot 18 walker `0x00D1EF30` on the dword at record
`+0x48` when that dword is not zero.

INFERRED. `._` followed by the tag name gives the keys `_reserve` and
`_nesting` that [Nested members](widget-work-members.md#nested-members)
records. Slot 19 prints the nested declaration of a structural member. It
prints no value.

### Walkers and collectors

STATIC. `0x00D1EF30` and `0x00D1F050` each fill a local vector through
`0x00D1E680` and call slot 18 or slot 19 of the descriptor at entry `+0x10`
for every entry (`0x00D1EFDC..0x00D1EFF1`, `0x00D1F0FC..0x00D1F111`).

| Routine | Callers | Text |
|---|---|---|
| `0x00D178D0` | `0x00CDD2BF`, `0x00CDDB6F` | When container `+0x60` is set: the name argument, `.`, the string at container `+0x08`, `._save={`, the slot 18 walk of `+0x60`, `}`. Then the same for `+0x64` with `._temp={` (`0x00D178DA..0x00D179A6`) |
| `0x00D179C0` | `0x00CDD2EB`, `0x00CDDB80` | Builds the path from the name argument, `.` and the string at container `+0x08`. Runs the slot 19 walk of `+0x60` and of `+0x64`. When container `+0x6C` is set it appends `if firstLoad then`, the path, `.`, `_tag`, `=`, the string object at `+0x6C` and `end` (`0x00D17A0E..0x00D17B5A`) |

The literal `._save={` is at `0x0110F27C`, file offset `0x00D0F27C`.
Neither routine reads container `+0x68`, the `_sync` pool.

### The work definition chunk

STATIC. `0x00CDCF40` is the one caller of both collectors that also compiles
the text. Its receiver is the engine and its arguments are a key and an
output byte vector.

1. It looks the key up in the record registry at engine `+0x214` through
   `0x00CEB490` and in the entry table at engine `+0x17C` through
   `0x00D0A370`, then collects 16 byte elements while `0x00D0A2B0` returns an
   entry with a nonzero `+0x0C` (`0x00CDCF8B..0x00CDD074`).
2. It appends `function `, the string behind pointer cell `0x0130D514`
   (`__lge_defineWork`) and `(actor,firstLoad)` (`0x00CDD0D9..0x00CDD10D`).
3. When the word vector at entry `+0x24` is not empty it appends
   `if firstLoad then`, the string behind `0x0130D518`
   (`__lge_setLoopInterval`), `(`, the name `actor`, then `,` and each word
   masked with `0x7FFF`, then `)` and `end` (`0x00CDD112..0x00CDD213`).
4. For each collected element it asks `0x00CE4FE0` for a container. For a
   nonzero result it appends `if firstLoad then`, calls `0x00D178D0`,
   appends `end` and calls `0x00D179C0` (`0x00CDD288..0x00CDD2EB`).
5. It fills a dword vector through `0x00CE4020`. When that is not empty it
   appends `if firstLoad==false then`, then per dword the string behind
   `0x0130D51C` (`__lge_syncById`), `(actor,`, the number and `)`, then `end`
   (`0x00CDD316..0x00CDD419`).
6. It appends `end`, passes the text and the name `work.lua` (`0x0110E970`)
   to `0x00CF4680` on engine `+0x08` (`0x00CDD42A..0x00CDD4B7`).
7. When the result dword of that call is not zero it copies the text to a
   new buffer and stores a register to address 0 (`0x00CDD4CD..0x00CDD544`).
   The code after that store joins step 8.
8. On both arms it calls `0x00CF4920` with a local byte vector, calls
   `0x00CF3860` with 1, builds a `Sqex::Crypt::Crc32` (vtable `0x0111280C`)
   over the vector through `0x00D3AB60`, reads the value through
   `0x00D3AAE0` and calls `0x00D310E0` on the output vector with the vector
   size plus 4 (`0x00CDD576..0x00CDD5EA`). `0x00D310E0` compares its
   argument with the capacity of the receiver and reallocates when the
   capacity is smaller (`0x00D310F1..0x00D3110C`).

INFERRED. The text is one Lua function that declares again, on an actor, the
`_save` and `_temp` layouts, the nested declarations, the `_tag` text and the
loop interval, and that calls `__lge_syncById` per synced id on a later load.
It carries no member value. Step 6 is a chunk load, step 8 a chunk dump, and
the output is a CRC32 dword followed by the dumped chunk. The output layout
is read from the reserved size in step 8 and from the check in the consumer
below. The appends that follow step 8 were not read. Step 7 is read as a
forced fault on a compile error.

STATIC. The consumer `0x00CD8350` takes the engine, a key and a byte vector.

| Sites | Observation |
|---|---|
| `0x00CD83B8..0x00CD83F8` | Reads the first dword, runs the same `Crc32` over the bytes after it and returns 0 when they differ |
| `0x00CD840C..0x00CD845D` | Passes the name `work.lua` (`0x0110E97C`), the bytes after the first dword and their count to `0x00CD7DC0` |
| `0x00CD8472..0x00CD84AA` | Finds the entry of the key through `0x00D0A370`. A local byte starts at 1 and is cleared when entry `+0x14` is set and `0x00D12320` on it returns true |
| `0x00CD84AF..0x00CD84C2` | Calls `0x00CE1BB0` on the entry and, on true, clears entry byte `+0x7E`. The saved result byte is stored to entry `+0x7E` at `0x00CD856B` |
| `0x00CD84D6..0x00CD8529` | Pushes the `0x0130D514` name through `0x00CF3360`, calls `0x00CF3A50`, pushes the entry through `0x00CD7A50` and the local byte through `0x00CF3320`, and calls `0x00CF4010` with a count of 2 |
| `0x00CD853D..0x00CD8553` | Pushes the same name, calls `0x00CF33A0` and `0x00CF3A70` |

INFERRED. The consumer runs the chunk, calls
`__lge_defineWork(actor, firstLoad)` and then sets the global to nil.
`firstLoad` is false when the entry already holds a work wrapper that
`0x00D12320` accepts. `0x00CD7DC0` is the chunk loader that
[Embedded chunks](lua-bootstrap-chunks.md#embedded-chunks) records.

STATIC. `0x00CDD940` is a second producer. It appends `function `, the same
name and `(actor)`, calls `0x00D178D0` and `0x00D179C0` per container and
appends `end` to a stream that its caller supplies
(`0x00CDDABE..0x00CDDB9D`). It compiles nothing.

### Reach

STATIC. Each entry below is a thunk or wrapper in the engine facade range.

| Entry | Body | Reference found |
|---|---|---|
| `0x00CC8BD0` | Calls `0x00CDCF40` at `0x00CC8C15` | none |
| `0x00CC8920` | Copies its vector argument and calls `0x00CD8350` at `0x00CC898E` | none |
| `0x00CC7740` | `mov ecx,[ecx]` and a jump to `0x00CDD940` | none |

`0x00CDCF40`, `0x00CD8350` and `0x00CDD940` each have the one caller listed.
zword `xrefs` returns no reference for the three entries, with the note that
register calls are not covered.
[Whole container routines](../event/group-client-save-and-temp-tables.md#whole-container-routines)
lists `0x00CC8BD0` among the engine routines without a reference and leaves
`0x00CDCF40` unread. This section is that reading.

STATIC. The pointer cells `0x0130D518` and `0x0130D51C` are also read at
`0x00CD904C` and `0x00CD906E`, where the names are bound to the native bodies
`0x00D083B0` and `0x00D09810` through `0x00CF32E0`. `0x0130D514` and
`0x0130D518` are also read at `0x00D09A79` and `0x00D09A91`, where each name
is passed to the string compare `0x00D07E10`.

INFERRED. The work definition chunk is not built and not applied in retail
play. The two natives stay registered, so a script could call them by name.
Whether any shipped script does was not examined.

## Slot 25: bind record

STATIC. The write routine `0x00D272D0` returns when the storage dword is
zero (`0x00D272FD`) and then calls `0x00D12210` on the storage argument.
`0x00D12210` returns the byte at `+0x48` of the object the storage points
to. On true the routine calls slot 25 with its own arguments
and the sentinel address `0x0130D788`, and returns without calling slot 27
or slot 1 (`0x00D27306..0x00D27339`).

STATIC. `0x00D12200` stores its byte argument at the same `+0x48`. It has
one caller, `0x00D17859`, in the `_bind` arm of the work `__newindex` routine
(`0x00D1783B..0x00D17859`). The value is stack index 3 converted through
`0x00CF35E0`. A store to that byte from another routine was not searched
for.

STATIC. The shared slot 25 body `0x00D27480`:

| Sites | Observation |
|---|---|
| `0x00D2748A..0x00D27499` | Tests the stack top through `0x00CF3740`, the table test of the descriptor page |
| `0x00D2749B..0x00D274DD` | Table: reads elements 1 and 2 through `0x00CF3480`, converts each with `0x00CF35C0` and truncates with `0x009D6600` |
| `0x00D274DF..0x00D274EB` | Not a table: converts the stack top the same way. The second value stays -1 |
| `0x00D274ED..0x00D27523` | Reduces the three index arguments by the element index rule and takes the cell location through `0x00D25900` |
| `0x00D27528..0x00D2753C` | Calls slot 3 and shifts the width right by 3 |
| `0x00D27538..0x00D27558` | Calls `0x00D12220` with the first value, the addresses of key record `+0x2C` and `+0x14`, the address of the cell location, the second value, its own fourth argument and the byte width |

`0x00D12220` loads the dword the storage points to and jumps to `0x00CE67F0`.
That routine looks the first value up in the map object at `0x01377F20`
(`0x00CE6821..0x00CE6838`). When an entry is found whose dword `+0x10`
equals the cell location it files nothing (`0x00CE6873..0x00CE687F`). It
builds a 12 byte record from the two key record bytes, the cell location
dword, a word that is `0xFFFF` when the sixth argument points to the value
of the dword at `0x0130D788` and the low word of the pointed value
otherwise, the low byte of the second value or `0xFF` when that is
negative, and the width byte. It stores the record under the first value
in the map at `0x01377F20` when the lookup found no entry, and otherwise
in a map found under the receiver in the map object at `0x01377F48`
(`0x00CE688A..0x00CE6A91`). No instruction of `0x00D27480` or
`0x00CE67F0` stores through the cell location dword. The callees of
`0x00CE67F0` were not read.

Slot 25 by class:

| Class | Slot 25 |
|---|---|
| Scalars other than `timer` | `0x00D27480` |
| `ArrayInformation` | `0x00D21FA0` |
| `TimerInformation`, `AssignInformation`, `Array2DInformation`, `ReserveInformation`, `NestingInformation` | `0x00D25C50`, empty |

INFERRED. Slot 25 is the native half of `_bindWork`. The linked bootstrap
page records that `_bindWork_lua` sets `_bind` to true, assigns the bind id
to the member and sets `_bind` back to false, and that
`_bindWorkNestingArray_lua` assigns a two element list. Those are the number
and the table that the body reads. With `_bind` set, an assignment files the
member's location under the id and leaves the member value unchanged. It is
not a requested write, and no send was found in `0x00D27480` or
`0x00CE67F0`. The join that is not STATIC is the script text, which is
taken from the linked page.

The reader `0x00CE5040` searches the same two maps (`0x00CE5050`,
`0x00CE50E1`). It has nine callers in `0x00CE52BC..0x00CE58E5`, which were
not read.

## Slot 6: member walk at release

### Sites

STATIC. [Work ErrorMessage class](../net/work-error-message.md#call-sites)
owns the slot 6 bodies, the walker `0x00D1D600` and the three pool calls in
`0x00D16150`. Two descriptor bodies forward slot 6 to an element descriptor.

| Body | Observation |
|---|---|
| `ArrayInformation` slot 6, `0x00D21F00` | Loops `+0x10` times. Stores the loop count plus 1 in a local through `0x00D1A620`, which subtracts 1 from a positive value, and passes the address of that local as the fifth argument, with its own arguments 1 to 4, 6 and 7 unchanged (`0x00D21F27..0x00D21F85`) |
| `Array2DInformation` slot 6, `0x00D22D50` | The double loop of [Registration and fan-out](work-type-descriptors.md#registration-and-fan-out). The call at `0x00D22DC6..0x00D22DE7` pushes seven arguments: its own first four, the address of the row index, the address of `+0x14` and the address of the column index |

Slot 6 returns with `RET 0x1C`, so seven arguments is the slot's own
signature and the 2D site adds none.

### Callers of the walk

STATIC. `0x00D16150` has two callers.

| Caller | Observation |
|---|---|
| `0x00CE4C60` | Walks the list at record `+0x1C` and calls `0x00D16150` on the dword at node `+0x1C` (`0x00CE4C93..0x00CE4CFF`). Then calls `0x00CCBC10` on the dword at record `+0x04` and clears record `+0x04` (`0x00CE4D01..0x00CE4D0E`) |
| `0x00CE5140` | Walks the same list. Calls `0x00D16150` only while record `+0x04` is not zero (`0x00CE51A9..0x00CE51CF`). Then destroys each container through `0x00D17350` and frees it, empties the list, and releases the object at record `+0x04` through its slot 1 and slot 0 or through `0x00CCBC10` (`0x00CE51E7..0x00CE5260`) |

Record `+0x04` is the Operator that
[item transaction internals](../net/item-transaction-internals.md) records as
the first constructor argument.

STATIC. The callers of those two routines are registry routines on the
object at engine `+0x214`.

| Routine | Calls | Its callers |
|---|---|---|
| `0x00CEACB0` | `0x00CE4C60` at `0x00CEACC2`, then `0x00CE5140` at `0x00CEAD5F` for the registry entry that holds the record, and frees the record | Jump at `0x00CFFA5E` |
| `0x00CEADF0` | Finds a record by key through `0x00CEBCA0`, calls `0x00CE5140` at `0x00CEAE3A` and frees it | `0x00CE2B25`, with the key at entry `+0x70`, in a routine that then sets entry byte `+0x7E` |
| `0x00CEAE80` | `0x00CE5140` at `0x00CEAF0D` | Jump at `0x00CFFA4F` |
| `0x00CEB0C0` | `0x00CE5140` at `0x00CEB156` and at `0x00CEB2C4`, each inside a loop. `0x00CEB290` is the head of the second loop and the jump at `0x00CEB357` is its back edge | `0x00CDB714`, `0x00CDC0E0`, `0x00CDC90A` and `0x00CDE639`, each followed by a free of the registry object |

`0x00CFFA40` selects `0x00CEAE80` or `0x00CEACB0` by a byte at `+0x08` of its
receiver. Its one caller is `0x00CCBCD7` in `0x00CCBC80`, which is slot 1 of
`Work::Memory::Operator` (vtable `0x0110E2AC`).

`0x00CEAC50` is the record lookup and returns at `0x00CEACAD`. The call at
`0x00CEACC2` belongs to the next routine, `0x00CEACB0`.

INFERRED. The slot 6 walk runs when a work record is removed from the
registry, when an Operator releases its records, and when the registry is
destroyed. For an actor member the slot 6 body hands the stored key to
`0x00D2AB60`, which the linked page records. Slot 6 is therefore a per
member release hook, and the two `ErrorMessage` reports reached through it
belong to teardown. No path from the `0x0137` property parser to
`0x00D16150` was found.

## Slot 16: callers

STATIC. The slot 16 walker `0x00D1D6C0` loads `+0x40` at `0x00D1D724`. Its
callers are `0x00D16220`, which selects the `_save` or `_temp` pool by a
selector byte, and `0x00D1C230`, which walks the dword at record `+0x48`.

| Caller of `0x00D16220` | Inside | Reach |
|---|---|---|
| `0x00CE4B4A` | `0x00CE4AB0`, after the slot 12 walk | Record `+0x10` set, see the next section |
| `0x00CE4DC9` | `0x00CE4D40` | Called at `0x00CC8BA6` and by a jump from the facade entry `0x00CC7FB0`, which has no reference |
| `0x00CE4EB9` | `0x00CE4E30` | Called at `0x00CC8AA6` |

The linked save table page lists `0x00CE4D40` and `0x00CE4E30` as the pool
walks of two whole container routines without a reference.

INFERRED. Slot 16 runs after a whole pool has been filled from a block, so
that a `timer` member is scheduled from its stored bytes. Every route found
starts at a routine without a reference or needs record `+0x10`.

## Argument objects of slots 12 to 15 and 28

### Slot 12 and the record +0x10 object

STATIC. The slot 12 walker is `0x00D1EA60`. Its fifth argument is an object
with a vtable.

| Call on the object | Sites | Use |
|---|---|---|
| Slot `+0x08` | `0x00D1EA9A..0x00D1EAA3` | Returns a pointer. When it is not zero the walker calls `0x00D17C40` on it per member |
| Slot `+0x04` | `0x00D1EAA7..0x00D1EAB2` | Returns a byte flag |
| Slot `+0x1C` | `0x00D1EAC7..0x00D1EAF1` | Called with five arguments, three of them strings, when key record `+0x18` is set |
| Slot `+0x0C` | `0x00D1EAFA..0x00D1EB1A` | Called with three arguments, two of them strings, otherwise |
| Slots `+0x10` and `+0x20` | [slot 12 row](work-type-descriptors.md#tables-and-slots) | Called by the member's slot 12 body with the name and the byte width |

With the flag set and the `+0x0C` form taken, the walker calls descriptor
slot 20 and, on false, tests the descriptor with the dynamic cast
`0x009DA6CC` from `InitializeInformation` (`0x0130D608`) to
`NestingInformation` (`0x0130D7FC`). A member that passes either test is
moved to a second vector and visited after the others
(`0x00D1EBE2..0x00D1ED12`).

STATIC. `0x00D1EA60` has two callers. `0x00D16A70` runs it on the `_save`
pool at container `+0x60` with the selector byte `0x01377FB9`
(`0x00D16A96..0x00D16AD7`). `0x00D1C50D` runs it for a nested record.
`0x00D16A70` is called at `0x00CDB574` and at `0x00CE4B38`. The second site
is in `0x00CE4AB0`, which loads the object from record `+0x10`, calls its
slot `+0x08`, passes a nonzero result to `0x00D17C20` and then passes the
record `+0x10` object as the walker's object (`0x00CE4B04..0x00CE4B38`).

The linked save table page records that `0x00CE4AB0` runs from the `_save`
declaration `0x00D163A0` only when record `+0x10` is set. It records one
store of a pointer to record `+0x10`, in `0x00CE40A0`, which is reached
after a lookup in a container. The one insert into that container that the
linked page found is reached from an entry without a reference, and the
linked page did not search for another insert.

INFERRED. The slot 12 visitor is a save backend. At declaration of a `_save`
pool it is told each member's name and byte width. Slot 12 runs on the
`0x00CE4AB0` route only when record `+0x10` is set, which the linked page
leaves open. The route through `0x00CDB574` was not traced.

### WorkAccessorBase

STATIC. `Component::Lua::GameEngine::WorkAccessorBase` has vtable
`0x0110F2D0` with 11 slots. Slot 0 is the deleting destructor `0x00D17E10`.
Slots 1 to 10 hold `0x009D364D`, the cell value that the
[descriptor page](work-type-descriptors.md#tables-and-slots) reads as the
pure call stub. The two cells after slot 10 hold `0x2E` and
`0x5D`, which are text bytes.

Its RTTI hierarchy record at `0x0119EAF8` lists four classes: itself,
`LgeBase`, `LgeCommonMemoryAllocator` and `LgeBasicMemoryAllocator`, the last
three at member offset 4. The type descriptor `0x0130D6CC` is referenced from
two places in the file, its own locator and its own base class record. No
other class record names it as a base.

| Routine | Observation | Reference found |
|---|---|---|
| `0x00D17DD0` | Constructor. Stores the vtable, clears `+0x04`, `+0x08` and `+0x0C`, constructs a string at `+0x10` through `0x00CD2AF0` and clears `+0x20` | none |
| `0x00D17E00` | Destructor without delete | none |
| `0x00D17E10` | Deleting destructor | the vtable cell |
| `0x00D17C20` | Stores two arguments at `+0x04` and `+0x08` | `0x00CDB490`, `0x00CE4B1F`, `0x00CE4BFF` |
| `0x00D17C40` | Stores its first argument at `+0x0C`, copies the second into the string at `+0x10` and stores the third at `+0x20` | `0x00D1EC46` |
| `0x00D17C70` | Calls slot 14 of the descriptor at `+0x20` with the three index sentinels and itself | none |
| `0x00D17C90` | The same with one index converted through `0x00D1A620` | none |
| `0x00D17D10` | The same with three index values converted through `0x00D1A670`, `0x00D1A650` and `0x00D1A620` | none |

The vtable address occurs three times in the file, in those two destructors
and the constructor.

The routines from `0x00D17C20` to `0x00D17D10` write no vtable. They are
listed with the class because they use the fields that the constructor
initializes and sit directly before it in the image.

INFERRED. Those routines are `WorkAccessorBase` methods. `WorkAccessorBase`
is abstract and no class derived from it exists in this executable. The
object that slot `+0x08` of the record `+0x10` object returns has this
layout, since `0x00D17C20` and `0x00D17C40` fill the fields that the
`integer24` slot 14 body reads. With no derived class and no constructor
reference, such an object is not built here.

### Slots 13, 14 and 15

STATIC. The `integer24` slot 14 body `0x00D298E0` calls slot `+0x10` of its
fourth argument to obtain the value, then stores it with the storage at
argument `+0x08` and the key record at argument `+0x0C`
(`0x00D298E2..0x00D29952`). Those offsets are fields that the
`WorkAccessorBase` constructor and `0x00D17C20` write. The other slot 14
bodies were not read here.
The descriptor sites that load slot 14 are `0x00D17C78`, `0x00D17CD5` and
`0x00D17D82` in the three accessor methods, and the array and 2D forwards
`0x00D22A45` and `0x00D23351`.

STATIC. Slots 13 and 15 are each loaded at one site outside the array and 2D
forwards.

| Slot | Site | Routine | Observation | Chain upward |
|---|---|---|---|---|
| 13 | `0x00D16B97` | `0x00D16B00` | Looks a member name up in the `_save`, `_temp` and `_sync` pools in that order through `0x00D1DF90` and calls slot 13 of the last lookup result | `0x00CE2126` in `0x00CE2040`, called at `0x00CC74BD` in the facade entry `0x00CC7490`, no reference |
| 15 | `0x00D16C77` | `0x00D16BE0` | The same lookup, then slot 15 | `0x00CE2267` in `0x00CE2180`, called at `0x00CC74FD` in the facade entry `0x00CC74D0`, no reference |

Neither routine tests the lookup result before loading its vtable
(`0x00D16B91..0x00D16B97`, `0x00D16C71..0x00D16C77`).

INFERRED. Slots 13 and 15 are a native get and set of one member by name
through a value object, and slot 14 is the set through an accessor. All
three are reached only from entries without a reference.

### Slot 28

STATIC. The thunk `0x00D27430` loads the vtable of its receiver and jumps to
slot `+0x70`. Its one caller is `0x00D1AC8E` in `0x00D1AAC0`. That routine
calls slot `+0x04` of its third argument with three strings
(`0x00D1ABD1..0x00D1ABF8`) and then slot 28 of a member descriptor with that
argument. `0x00D1AAC0` is called at `0x00CE4388` in `0x00CE4340`, on the
object at record `+0x14`. `0x00CE4340` is called at `0x00CC7F7B` in the
facade entry `0x00CC7F10`, which has no reference.

The [descriptor page](work-type-descriptors.md#tables-and-slots) records
that a slot 28 body passes descriptor word `+0x0C`, an index and the cell
value to slot `+0x14` or `+0x18` of its argument.

## The 2D element lookup

[Declaration](work-type-descriptors.md#declaration) records the element map
behind `0x0137813C`, the tags it holds, the zero return of `0x00D25DB0` for
a tag that is not in the map and the constructor read without a null test.

STATIC. The `2Darray` factory stores the result of `0x00D25DB0` in a
register at `0x00D24813`, allocates `0x30` bytes, writes the result into a
stack cell at `0x00D2483E` and calls the constructor `0x00D23A40` at
`0x00D24895` with that cell as the fourth argument. The only test between
the lookup and the call is on the allocation (`0x00D24823`). The
constructor loads the vtable from its fourth argument at
`0x00D23A72..0x00D23A76`.

INFERRED. A `2Darray` entry whose element tag the linked page lists as
absent from the map therefore reads address 0. The tag comes from the
declaring script. No path from a packet to the tag was looked for.

STATIC. The other caller of `0x00D25DB0`, at `0x00D1E4BD` in the declaration
walker, uses the map whose pointer is at `0x01378118`. With the `_X_` flag
set it loads the vtable of the result at `0x00D1E4C8` without a test.

## What this means for a server

| Topic | Reading | Tier |
|---|---|---|
| Byte order of a work block | The client swaps nothing after the block copy. Multibyte cells of the `_sync` pool are taken in wire order, little endian | INFERRED, on the linked `0x0134B368` record |
| Work definition chunk | No packet path builds or applies it. A server has no chunk of this kind to send | INFERRED |
| `_bindWork` ids | Client local. The bind record is filed by the script's own assignment and no request leaves the client on that path | INFERRED |
| Actor member release | The slot 6 walk runs when the work record is destroyed, not when a property record arrives | INFERRED |

## Open

- A computed call into `0x00CC8BD0`, `0x00CC8920`, `0x00CC7740`,
  `0x00CC7490`, `0x00CC74D0`, `0x00CC7F10` or `0x00CC7FB0`. The scans cover
  rel32 operands and literal dwords only.
- The class of the object at record `+0x10`, and whether any class
  implements the visitor slots `+0x04` to `+0x20`.
- The route to the slot 12 walk through `0x00CDB574`.
- The bytes that `0x00CDCF40` writes into the output vector after the
  resize at `0x00CDD5EA`. The four calls of `0x00CDF8A0` that follow were
  not read.
- The bodies of the natives `0x00D083B0` and `0x00D09810`, and whether a
  shipped script calls `__lge_setLoopInterval` or `__lge_syncById` by name.
- The layout and the readers of the bind maps at `0x01377F20` and
  `0x01377F48`, and what the callers of `0x00CE5040` do with a record.
- The `ArrayInformation` slot 25 body `0x00D21FA0`.
- Every reader of descriptor byte `+0x0E` other than slots 18 and 19, and
  so what the `_X_` name prefix does at run time.
- The meaning of descriptor dword `+0x10` that the `string` slot 18 body
  prints after the tag name, and of descriptor byte `+0x10` that the `timer`
  body prints as `true` or `false`.
- The routine around `0x00CE2B25` that removes a record by the key at entry
  `+0x70`.
- Whether any site other than `0x00D1D673`, `0x00D21F46` and `0x00D22DC6`
  calls descriptor slot 6. Other loads of `+0x18` from a vtable in
  `0x00D10000..0x00D2F000`, for example `0x00D2BA7B` and `0x00D2BB37`, were
  not classified by receiver.
- Which routines store record `+0x14`, the receiver of `0x00D1AAC0` on the
  slot 28 route.
- Whether record `+0x10` is ever set. The linked save table page leaves the
  inserts into the container behind `0x00CEB720` open.
- The slot 14 bodies other than `0x00D298E0`, and whether each reads the
  same fields of its fourth argument.
- The callees of `0x00CE67F0`, and so whether any of them sends or stores
  through the cell location.
- A run-time read of `0x0134B368`. The slot 17 verdict rests on the linked
  static record of its stores.

## Reproduction

```text
llvm-objdump -d -M intel --no-show-raw-insn --start-address=0xD16310 --stop-address=0xD16397 ffxivgame.exe
llvm-objdump -d -M intel --no-show-raw-insn --start-address=0xD1D780 --stop-address=0xD1D822 ffxivgame.exe
llvm-objdump -d -M intel --no-show-raw-insn --start-address=0xCE4F20 --stop-address=0xCE4FD0 ffxivgame.exe
llvm-objdump -d -M intel --no-show-raw-insn --start-address=0xD178D0 --stop-address=0xD17B80 ffxivgame.exe
llvm-objdump -d -M intel --no-show-raw-insn --start-address=0xCDCF40 --stop-address=0xCDD940 ffxivgame.exe
llvm-objdump -d -M intel --no-show-raw-insn --start-address=0xCD8350 --stop-address=0xCD85B0 ffxivgame.exe
llvm-objdump -d -M intel --no-show-raw-insn --start-address=0xD272D0 --stop-address=0xD27570 ffxivgame.exe
llvm-objdump -d -M intel --no-show-raw-insn --start-address=0xCE4C60 --stop-address=0xCE5280 ffxivgame.exe
llvm-objdump -d -M intel --no-show-raw-insn --start-address=0xCEACB0 --stop-address=0xCEB300 ffxivgame.exe
llvm-objdump -d -M intel --no-show-raw-insn --start-address=0xD1EA60 --stop-address=0xD1ED80 ffxivgame.exe
llvm-objdump -d -M intel --no-show-raw-insn --start-address=0xD17C20 --stop-address=0xD17E40 ffxivgame.exe
```

```text
slot 17      0x00D294B0 0x00D29E00 0x00D2A2D0 0x00D2B400 0x00D22B00
slot 18      0x00D276E0 0x00D2D940 0x00D2DB50 0x00D24A00 0x00D24940
slot 19      0x00D27440 0x00D24C50 0x00D25080 0x00D22BD0
walkers      0x00D1D600 0x00D1D6C0 0x00D1D780 0x00D1EF30 0x00D1F050
bind         0x00D27480 0x00D12200 0x00D12210 0x00D12220 0x00CE67F0
facade       0x00CC7490 0x00CC74D0 0x00CC7740 0x00CC7F10 0x00CC7FB0
             0x00CC8920 0x00CC8BD0
```

Read the vtable cells at `0x0110F2D0`, the string literals at
`0x0110E8CC..0x0110E97C`, `0x0110F27C..0x0110F2C4`, `0x0110F6CC..0x0110F780`
and `0x0110F9EC..0x0110FA4C`, the pointer cells `0x0130D514`, `0x0130D518`
and `0x0130D51C`, and the RTTI records at `0x0119EAE4` and `0x0119EAF8`.
Scan `.text` for `E8` and `E9` operands that resolve to each facade entry,
and the file for each entry as a little-endian dword.
