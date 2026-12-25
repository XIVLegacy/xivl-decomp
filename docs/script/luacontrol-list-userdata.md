# LuaControl list userdata

A native that returns many controls at once hands Lua one full userdata
instead of a table. The userdata wraps a
`Component::Lua::GameEngine::LuaManyTentativeControlCreator` and builds each
element on demand when a script indexes it. This page records the userdata
layout, the four metamethods, the index path and the one native found that
returns it.

## Artifact and method

Input: retail Windows 1.23b `ffxivgame.exe`, PE32 x86, 15,996,808 bytes,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
image base `0x00400000`. Addresses are VAs.

| Tool | Use |
| --- | --- |
| llvm-objdump 21.0.0, `-d --no-show-raw-insn` over the original file | Every instruction range cited below |
| Python 3 reads of the original file through the PE section table | Vtable words, pointer cells, C strings, and scans for a 4-byte immediate or a rel32 `CALL` target across the file |
| `config/ffxivgame.rtti.json`, `config/ffxivgame.vtable_slots.jsonl` | Class names for vtable addresses |
| `xivl-client-scripts:lua/napi_index.json` | Script-side binding and call sites of the native |

Analysis is static. Nothing here was observed in a running client.

Lua 5.1 API identities and the `0x00CF3xxx` state wrappers are taken from
[Widget work members](widget-work-members.md) (createtable `0x00DCE4E0`,
newuserdata `0x00DCECE0`, pushstring `0x00DCE1F0`, pushcclosure `0x00DCE2C0`,
rawset `0x00DCE680`, setmetatable `0x00DCE760`, pushnil `0x00DCE150`) and
[Number conversion semantics](number-conversion-semantics.md) (to number
`0x00DCDED0`, push number `0x00DCE170`, truncation `0x009D6600`).
`0x00DCE090` returns the block pointer for a full userdata (type 7, object
`+0x18`), the stored pointer for a light userdata (type 2) and 0 otherwise
(`0x00DCE090..0x00DCE0B5`), which is the shape of `lua_touserdata`.

## Verdict

| Claim | Tier |
| --- | --- |
| `0x00CFA400` is slot 2 (`+8`, cell `0x0110E0F8`) of the `StackOperator<LuaManyTentativeControlArray>` vtable `0x0110E0F0`, and that operator is entry 11 of the operator table built at `0x00CC9D60` | STATIC |
| The pushed value is a 4-byte full userdata holding a pointer to a 12-byte heap record `{creator, cached key, cached instance}` | STATIC |
| The metatable is a fresh table per push with exactly `__index` `0x00CFC8D0`, `__newindex` `0x00AB7340`, `__len` `0x00CFC950` and `__gc` `0x00CFC9E0` | STATIC |
| A creator whose count is zero is deleted at push time and Lua receives an empty plain table, not the userdata | STATIC |
| `__index` converts the key to a number, truncates it, and passes `key - 1` to creator slot 21 (`+0x54`) with no range test of its own. Keys are 1-based | STATIC |
| `__index` keeps one cached `(key, instance)` pair and returns it without calling the creator when the same key is read again | STATIC |
| A key that is neither a number nor convertible to one reads as key 0. `0x00CFC6D0` has no string-key or method lookup | STATIC |
| `__len` returns creator slot 20 (`+0x50`) as a number | STATIC |
| `__newindex` returns no values and stores nothing | STATIC |
| No `__call`, `__eq` or iteration metamethod is installed. A counted loop over `1..#value` is the only supported traversal | STATIC for the installed set, INFERRED for the traversal idiom |
| The only concrete creator class found is `s_GetAllItemTentativeCreator` (vtable `0x00FD6034`), built only by the target of the `Debug` native `_getAllItem` | STATIC for the scans, INFERRED for exhaustiveness |
| On a fresh userdata, key 0 matches the zeroed cache and reaches `0x00CD7A50` with a null instance, which reads `[instance + 8]` without a null test | STATIC for the instructions, UNPROVED as a runtime fault |
| The first list built by the registrar (`0x0072C1B0`, entry 11) is the return descriptor and the second (`0x0072C260`, entry 4) is the receiver | INFERRED |

## Operator and push path

The operator table and its accessor `0x00CCA210` are described in
[Event base callback arguments](../event/event-base-callback-arguments.md#operator-vector),
which lists entries 0 to 6. `0x00CC9D60` appends 14 entries through
`0x0078DD00`. The eleventh and twelfth appends store vtables `0x0110E0C8`
(`0x00CCA0DF`, appended at `0x00CCA102`) and `0x0110E0F0` (`0x00CCA12E`,
appended at `0x00CCA151`), so `StackOperator<LuaControlArray>` is entry 10 and
`StackOperator<LuaManyTentativeControlArray>` is entry 11. A file scan finds
`0x0110E0F0` as an immediate only at `0x00CCA130`.

Vtable `0x0110E0F0` has 9 slots: `0x00CC9C50`, `0x00CF86C0`, `0x00CFA400`,
`0x00CF86D0`, `0x00CF86E0`, `0x00CF86F0`, `0x00CF8970`, `0x00CF8690`,
`0x00CC9C10`. Only slot 2, the push converter, is traced here.

`0x00CFA400` takes `(state wrapper, cell vector, pointer to cell index)` and
returns 1 after adding 1 to the index (`0x00CFA5F6`). It copies the 16-byte
cell at the index through `0x00584670` and branches on the tag byte at cell
`+0xC`:

| Tag | Path | Locator |
| --- | --- | --- |
| 6 | pushnil through `0x00CF33A0` | `0x00CFA48A..0x00CFA494` |
| 4 | Creator path below | `0x00CFA49E..0x00CFA4BF` |
| other | Builds an exception object from the string `bad cast` (`0x00F91C08`) and throws it through `0x009D1B9F` | `0x00CFA4A2..0x00CFA4BA` |

On the tag 4 path the object pointer is `[[cell + 8]]`. It goes through
`__RTDynamicCast` `0x009DA6CC` from type descriptor `0x01270B4C`
(`.?AVLuaControl@GameEngine@Lua@Component@@`) to `0x012BFC80`
(`.?AVLuaManyTentativeControlCreator@GameEngine@Lua@Component@@`) at
`0x00CFA4C5..0x00CFA4D2`. The result is dereferenced at `0x00CFA4D9` with no
null test.

The converter then calls creator slot 20 (`+0x50`, `0x00CFA4DB..0x00CFA4E3`):

- Zero: creator slot 0 is called with argument 1 (`0x00CFA4E9..0x00CFA4F1`),
  then `0x00CF3270` pushes `createtable(0, 0)` (`0x00CFA4F5`). Slot 0 of both
  vtables is a deleting destructor (`0x0070A950`, `0x00725410`), so the
  creator is gone and the script holds an empty table.
- Nonzero: `0x00CF32A0` calls newuserdata with size 4 (`0x00CFA4FF..0x00CFA503`),
  `0x009D1B35` allocates `0xC` bytes (`0x00CFA508..0x00CFA50E`), the record is
  filled as below, and its pointer is written into the userdata block
  (`0x00CFA54E..0x00CFA554`).

## Userdata layout

| Location | Content | Written at |
| --- | --- | --- |
| userdata `+0x0` | Pointer to record R. The block is 4 bytes | `0x00CFA554` |
| R `+0x0` | Creator pointer, the dynamic cast result | `0x00CFA51E` |
| R `+0x4` | Cached key, initially 0 | `0x00CFA525`, later `0x00CFC87C` |
| R `+0x8` | Cached script instance S, initially 0 | `0x00CFA528`, later `0x00CFC87F` |

R owns the creator: `__gc` deletes it. Nothing on the traced paths adds a
reference to S for the cache.

## Metatable

`0x00CF3280` pushes `createtable(0, 4)` (`0x00CFA552..0x00CFA559`). Four
key and closure pairs follow, each as pushstring of a pointer cell,
pushcclosure with zero upvalues through `0x00CF32E0`, then rawset at index
`-3` through `0x00CF3400`. `0x00CF3910` then calls setmetatable at index `-2`
(`0x00CFA5ED..0x00CFA5F1`).

| Key cell -> string | Closure | Locator |
| --- | --- | --- |
| `0x0110EA94` -> `0x0110EA8C` `__index` | `0x00CFC8D0` | `0x00CFA55E..0x00CFA57D` |
| `0x0110EA88` -> `0x0110EA7C` `__newindex` | `0x00AB7340` | `0x00CFA582..0x00CFA5A0` |
| `0x0110EAA0` -> `0x0110EA98` `__len` | `0x00CFC950` | `0x00CFA5A5..0x00CFA5C4` |
| `0x0110EAAC` -> `0x0110EAA4` `__gc` | `0x00CFC9E0` | `0x00CFA5C9..0x00CFA5E8` |

The metatable is built on every push. It is not stored in the registry and
carries no type name, so two list values never share a metatable.

`0x00AB7340` is `XOR EAX,EAX` then `RET`. As a Lua C function it returns zero
values, so an assignment through the userdata is accepted and discarded.

## __index

`0x00CFC8D0` reads the userdata at stack index 1 through `0x00CF3620`
(`0x00CFC901..0x00CFC90F`), loads R from it, calls `0x00CFC6D0` with `ECX = R`
and the state wrapper (`0x00CFC914..0x00CFC91B`), and returns 1.

`0x00CFC6D0`:

| Step | Observation | Locator |
| --- | --- | --- |
| Manager | `0x00CF3CE0` pushes the dword read from cell `0x0130D4E0` as a light userdata (`0x00DCE380`), calls rawget `0x00DCE460` at index `-10000`, and returns the `0x00DCE090` pointer of the result, M | `0x00CFC706..0x00CFC711` |
| Key | to number on stack index 2 through `0x00CF35C0`, then `0x009D6600` truncation toward zero | `0x00CFC70D..0x00CFC718` |
| Cache test | `CMP [R+4], key`. Equal jumps to the push step | `0x00CFC71D..0x00CFC724` |
| Call frame | Resolves the thread object X through `0x00CF0AA0` on `[M+0x1C0]`, interns `DummyClass` (`0x0110EC6C`) and `dummyFunction` (`0x0110EC5C`) through `0x00CEDE40` on `[M+0x18]`, and enters a call-stack frame labelled `DummyClass:dummyFunction` (`0x0110EC40`) through `0x00CCD1B0` | `0x00CFC72A..0x00CFC7FA` |
| Previous S | When `[R+8]` is nonzero it is passed to `0x00CCCD60` on X, which forwards `(X+0xD4, [X+0xC], S)` to `0x00D00400` | `0x00CFC838..0x00CFC842` |
| Create | Stores M into a one-dword local wrapper through `0x00CC77E0`, then calls creator slot 21 (`+0x54`) with `(pointer to wrapper, key - 1)` | `0x00CFC847..0x00CFC870` |
| Resolve | Passes the returned control to `0x00CD7A30` on M and stores key at `R+4` and the result S at `R+8` | `0x00CFC872..0x00CFC87F` |
| Frame exit | `0x00CCDED0` on X | `0x00CFC87A..0x00CFC882` |
| Push | `0x00CD7A50(M, state wrapper, [R+8])` | `0x00CFC8A2..0x00CFC8A9` |

`0x00CCD1B0` and `0x00CCDED0` are the call-stack enter and leave pair
described in [Require reentry](require-reentry.md). `0x00CD7A30` returns 0 for
a null control, `[M+0x1BC]` when the control equals `[[M+0x1BC]]` and
`[control+4]` otherwise (`0x00CD7A30..0x00CD7A4A`).

Consequences that follow from those instructions and from the to-number
behaviour recorded in
[Number conversion semantics](number-conversion-semantics.md):

- The index base is 1. Lua key `k` reaches the creator as element `k - 1`.
- `0x00CFC6D0` has no test of the key against slot 20. Range handling is left
  to the creator's slot 21.
- A fractional key is truncated, so `1.9` reads element 0.
- A string key goes through the same to-number call. A numeric string is
  converted. Any other value yields 0.0 and therefore key 0. No branch
  inspects the key type, so the userdata exposes no named fields or methods.
- Only one element is cached. Reading key `a`, then `b`, then `a` calls slot
  21 three times. Reading `a` twice in a row calls it once.
- R starts with cached key 0 and S 0. Key 0 on a userdata that has not yet
  produced an element takes the cache branch and reaches `0x00CD7A50` with a
  null S. `0x00CD7A53..0x00CD7A60` load S and call `0x00CDE4C0`, which reads
  `[S+8]`, with no null test. After any element has been produced, key 0
  misses the cache and reaches slot 21 with index `0xFFFFFFFF`.

## __len and __gc

`0x00CFC950` loads R from the userdata at index 1, calls creator slot 20
(`0x00CFC994..0x00CFC99D`), converts the 32-bit result with `FILD` and pushes
it through `0x00CF3300` (`0x00CFC99F..0x00CFC9B4`). It returns 1.

`0x00CFC9E0` loads R. When R is nonzero it calls creator slot 0 with argument
1 if the creator pointer is nonzero (`0x00CFCA2B..0x00CFCA37`), then frees R
through `0x009D1B17` (`0x00CFCA39..0x00CFCA3A`). It returns 0. It does not
touch `R+8`.

INFERRED. Reference Lua 5.1 honours `__len` on userdata, and its base
library `ipairs` and `pairs` require a table argument. On that basis the
supported traversal is a counted loop from 1 to `#value`, and the empty table
of the zero-count case runs the same loop zero times. The client's length
opcode handler and its copies of those two library functions were not
inspected.

## Creator class

`LuaManyTentativeControlCreator` vtable `0x00FD4EEC` has 22 slots. Slots 20
and 21 hold `0x009D364D`, the pure-call stub, so the class is abstract. Slots
1 to 19 are identical in the two creator vtables below and are not traced.
Its constructor `0x0070A8A0` calls base constructor `0x00CCCB70` and
stores the vtable at `0x0070A8D5`. A rel32 scan finds one caller of
`0x0070A8A0`, at `0x007252D8`.

That caller is the constructor `0x007252B0` of
`Application::Lua::Script::Client::Control::_anon_FD906835::s_GetAllItemTentativeCreator`
(vtable `0x00FD6034`, stored at `0x007252ED`). The RTTI base class descriptor
`0x0115CA9C` for the abstract creator is referenced by its own base array and
by one other, the array of locator `0x0115EF18`, which belongs to that class.

| Slot | Target | Observation |
| --- | --- | --- |
| 0 | `0x00725410` | Deleting destructor over `0x00725330` |
| 20 (`+0x50`) | `0x005CDCC0` | Returns `([this+0x10] - [this+0xC]) >> 2`, or 0 when `[this+0xC]` is null. The element count of a dword vector |
| 21 (`+0x54`) | `0x007253D0` | Takes `(wrapper, index)`. Calls `0x009D22B4` when `[this+0xC]` is null or the unsigned `index >= count` (`0x007253D3..0x007253EB`). The instructions after that call read dword `[this+0xC][index]` and call `0x006E2770` with `ECX = this+0x18` and `(wrapper, element, 0)`, returning its result |

The constructor copies the caller's vector into `this+0x8` through
`0x00723330` and constructs the member at `this+0x18` through `0x006DD450`.
The object is allocated with size `0x8C` (`0x006FD6BD`). `0x006E2770` is the
item control builder described in
[Item package client model](item-package-client-model.md).

## Native that returns it

`0x00750290` registers one native. It loads target `0x006FD500`
(`0x007502C7`), builds one operator list through `0x0072C1B0` and another
through `0x0072C260`, passes both with the target to `0x00726930`
(`0x007502FB..0x0075030A`) and installs the result under the string
`_getAllItem` (`0x00FD8000`) through `0x00CCCAD0` (`0x00750379..0x007503A9`).

`0x0072C1B0` takes the operator table from `0x00CCA210`, requires more than
`0xB` entries and appends the entry at `+0x2C`, entry 11
(`0x0072C206..0x0072C23B`). Its only caller is `0x007502D0`. `0x0072C260`
appends the entry at `+0x10`, entry 4, `StackOperator<LuaControl*>`, and has
60 callers.

`0x00750290` is called once, from `0x00757E8F` inside `0x00757CE0`, which is
slot 2 of vtable `0x00FD51DC`,
`Application::Lua::Script::Client::Control::Debug`.
`xivl-client-scripts:lua/napi_index.json`, key `_getAllItem`, records the
binding class `Debug` with script `system/debug_u` and four call sites, all in
`commanddebugger/commanddebuggerdev`.

The target `0x006FD500` gathers dwords into a local vector
(`0x006FD5C0..0x006FD6B8`), allocates the creator and constructs it from that
vector (`0x006FD6BD..0x006FD6DE`), and appends it to the result vector through
`0x00748B30` (`0x006FD6EC..0x006FD701`). `0x00748B30` builds a tag 4 cell, as
recorded in [Status record slot reads](../actor/status-record-slot-reads.md).
That tag is the one `0x00CFA400` accepts.

llvm-objdump over the 72 bytes after each of the 285 calls to `0x00CCA210`
shows a compare with `0xB` only after the call at `0x0072C206`, and a `+0x2C`
displacement on a register other than `ESP` only there. Fourteen of those
windows call `0x00CCA2D0`. That accessor is not traced.

## Open

- Whether the client reaches `_getAllItem` in a retail session. Its only
  recorded callers are in the command debugger script.
- What `0x00D00400` does with the previous instance S, and whether it is the
  release that keeps the single-entry cache from leaking controls.
- What slot 21 does for a key above the count, or for key 0 after the first
  element, if `0x009D22B4` returns. Its non-return is recorded as INFERRED in
  [Native argument failure routes](native-argument-failure-routes.md#0x009d22b4).
  The instructions after the call read past the vector.
- Whether the client's length opcode and base library match reference Lua 5.1
  for a userdata with `__len`.
- Whether the null-S read in `0x00CD7A50` faults or is caught. No handler was
  traced.
- The behaviour of `0x00CFA400` when the dynamic cast fails. The null result
  is dereferenced at `0x00CFA4D9`.
- The pop converter and the other seven slots of vtable `0x0110E0F0`, and
  whether any path passes this userdata back from Lua to native code.
- Whether `0x00CCA2D0`, the second accessor over the operator table, can
  select entry 11 for a native other than `_getAllItem`, and whether any
  creator subclass is built without calling `0x0070A8A0`.
- Which of the two registrar lists `0x00726930` treats as the return
  descriptor. The assignment above rests on the push converter being the only
  consumer that fits the tag 4 result cell.
- The source of the dwords that `0x006FD500` gathers, and the purpose of the
  `0x1000` argument passed to `0x007222D0` at `0x006FD5A1`.
- `StackOperator<LuaControlArray>` (entry 10, vtable `0x0110E0C8`, push
  converter `0x00CFA1D0`) is a separate operator and is not traced here.
