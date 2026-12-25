# Lua stack operator table and return marshalling

Every Lua native registered through the engine functor declares its arguments
and returns as entries of one operator table. Each entry is a
`Component::Lua::GameEngine::Parameter::StackOperator<T>` object with nine
virtual slots. This page records the nine slots of all fourteen built-in
operators, of the interface and of `WhichStackOperator`, the two array
operators and the lazy integer array view, and what the return marshaller
hands to Lua when a native pushes fewer or more result cells than it
declared.

## Input and method

Input: retail Windows 1.23b `ffxivgame.exe`, PE32 x86, preferred image base
`0x00400000`, 15,996,808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Addresses are preferred VAs. No client code ran.

| Tool | Use |
| --- | --- |
| llvm-objdump 21.0.0, `-d --no-show-raw-insn`, Intel syntax, over the original file | Every instruction range cited below |
| Python 3 reads of the original file through the PE section table | Vtable words, string literals, the jump table at `0x00DCE048`, C++ `FuncInfo` and `ThrowInfo` words, scans of `.text` for `E8 rel32` calls to a target and of the file for a 4-byte immediate |
| `config/ffxivgame.rtti.json`, `config/ffxivgame.vtable_slots.jsonl` | Class names for vtable addresses |

Caller lists cover direct calls only. No decompiler output is used on this
page.

Tiers: STATIC is read from instructions or data at the cited address.
INFERRED is a join across cited facts that no single instruction states.
UNPROVED has a lead and no closing evidence.

This page does not restate the following and links to them instead:

- The index to type order of the fourteen entries and the registrar shape:
  `xivl-client-structs:docs/widget-native-call-contract.md`, section
  Registration.
- The marshalling readers of entries 0 to 9, the typed cell readers and the
  argument failure routes:
  [Native argument failure routes](native-argument-failure-routes.md).
- The entry 11 push converter and its userdata:
  [LuaControl list userdata](luacontrol-list-userdata.md).
- The number conversions inside the `int` and `float` slots:
  [Number conversion semantics](number-conversion-semantics.md#native-arguments-and-returns).
- Lua API identities of the `0x00DCDxxx` and `0x00DCExxx` routines:
  [Widget work members](widget-work-members.md) and the LuaControl list
  userdata page.

A cell is the 16-byte tagged value those pages describe, with the payload
pointer at `+0x08` and the tag byte at `+0x0C`. `L` below is the Lua state
wrapper whose first dword is the Lua state.

## Verdict

| Claim | Tier |
| --- | --- |
| All fourteen built-in operator vtables hold nine slots. Slot 0 is the shared deleting destructor `0x00CC9C50` and slot 8 the shared identity compare `0x00CC9C10` | STATIC |
| Slot `+0x04` reads a Lua value into cells, slot `+0x08` pushes cells to Lua, slot `+0x0C` writes a Lua value to a byte vector, slot `+0x10` appends one default cell, slot `+0x14` tests a Lua stack value, slot `+0x18` tests a cell tag, slot `+0x1C` returns the type name | STATIC for each body, INFERRED for the role names |
| A push converter returns the number of Lua values it pushed, and the return marshaller `0x00D196F0` returns the sum as the native's result count | STATIC for the sums, INFERRED for the meaning |
| The `IndividualIndex` and `VariantVectorArray` push converters push nothing, do not move the cursor and return 0 | STATIC |
| The `Table` push converter pushes a new empty table whatever the cell holds, and the `Nil` push converter pushes nil whatever the cell holds | STATIC |
| The `AutoReleaseTentative` push converter has no tag 6 arm. Any tag other than 5 throws `std::bad_cast` | STATIC |
| The `LuaControlArray`, `IntegerArray` and `VariantVectorArray` readers append one tag 6 cell for nil and otherwise one tag 7 cell that carries no table content. None tests that the value is a table | STATIC |
| The `VariantVectorArray` reader probes keys 1 to 8 of the value with no table test and discards the result | STATIC |
| The `IntegerArray` and `LuaControlArray` push converters consume one tag 0 count cell and then count cells of tag 0 or tag 4, build one Lua table with keys 1 to count, add count plus 1 to the cursor and return 1 | STATIC |
| A wrong tag inside either array throws `std::bad_cast`. A count larger than the remaining cells reaches `0x009D22B4` | STATIC |
| `0x00CCA2D0` does not select an entry by index. It builds a `WhichStackOperator` over a list of entries, searches the table from entry 14 on for an equal one and appends the new one when none matches | STATIC |
| The integer array view `0x00CD0B80` sizes itself from the Lua length query and fetches each element on first use through the `int` reader. An element that is nil throws `std::bad_cast` at `0x00CD0E20` | STATIC |
| A number or a nonempty string at an `IntegerArray` formal gives the view a nonzero length, and the element fetch then runs a raw table read on a value that is not a table | INFERRED |
| When a native pushes fewer cells than declared, an operator that rejects tag 6 pushes nothing and reports through `0x00CD47E0` and `0x00CD3540`. Lua receives fewer values unless the report raises | STATIC for the arm, UNPROVED for which `0x00CD3540` arm runs |
| When a native pushes fewer cells than declared and the operator is `Nil`, or a `Which` that lists `Nil`, the push converter runs anyway and its bounds test reaches `0x009D22B4`. A `Variable` return pushes one nil | STATIC |
| When a native pushes more cells than the declared operators consume, `0x00D196F0` raises a Lua error with the `PushReturns_` text and line `0xB5` after the declared values are pushed | STATIC |
| The `Variable` push converter loops without progress on a cell whose tag is 7 or 8 | STATIC for the instructions, UNPROVED at run time |
| `0x00D03540` and `0x00CCD380` are not part of result conversion. The first is the lookup the EventBase callback arguments page records as the group membership test, the second reads thread `+0xE8`. The indirect call at `0x00D19E07` is slot `+4` of the object at engine `+0x218`, not a `StackOperator` slot | STATIC for the calls, the `0x00D03540` identity is the linked page's |
| When thread `+0xE8` is nonzero after the callback, the executor returns -1 and never calls `0x00D196F0`, so the native's result cells are not pushed | STATIC |
| No list builder selects entry 13, `VariantVectorArray` | INFERRED from a pattern scan |

## Table and accessors

STATIC. `0x00CC9D60` builds the table. For each entry it allocates an 8-byte
record and a 4-byte operator object, stores the vtable in the operator,
stores the operator pointer at record `+4` and appends the record pointer
through `0x0078DD00`. The fourteen vtable stores are at `0x00CC9DC9`,
`0x00CC9E18`, `0x00CC9E67`, `0x00CC9EB6`, `0x00CC9F05`, `0x00CC9F54`,
`0x00CC9FA3`, `0x00CC9FF2`, `0x00CCA041`, `0x00CCA090`, `0x00CCA0DF`,
`0x00CCA12E`, `0x00CCA17D` and `0x00CCA1CC`. The file scan finds the
immediates `0x0110E118` and `0x0110E140` only at the last two stores.
`0x00CC9D60` has one direct caller, `0x00CCA272` inside `0x00CCA210`.

A consumer reaches entry `n` as the dword at `4n` from the vector begin and
the operator as the dword at `+4` of that record.

### `0x00CCA2D0`

STATIC. `0x00CCA2D0` takes one argument, a list of entry record pointers. It
allocates a record and has `0x00CCA6A0` build a 20-byte
`WhichStackOperator` in it (`0x00CCA32F`). `0x00CCA470` stores vtable
`0x0110E168` and copies the list to operator `+4` through `0x005831A0`. The
routine then walks the table from begin `+0x38`, which is entry 14
(`0x00CCA350`), and calls slot `+0x20` of each operator with the new
operator (`0x00CCA39A`). On a match it destroys the new record and returns
the existing one (`0x00CCA3AF..0x00CCA3E3`). With no match it appends the new
record (`0x00CCA421` or `0x00CCA448`) and returns it. The walk and the append
run between calls to the import cells `0x00F3E16C` and `0x00F3E168` on the
object at `0x01377E5C` (`0x00CCA305`, `0x00CCA3DD`, `0x00CCA452`).

So the table grows past 14 entries at run time, one entry per distinct
alternative list, and entries from 14 on are all `WhichStackOperator`.

The byte scan finds 14 direct calls to `0x00CCA2D0`:

| Call site | Enclosing routine | Direct callers of that routine |
| --- | --- | --- |
| `0x0072C454` | `0x0072C410` | 1 |
| `0x0072C504` | `0x0072C4C0` | 16 |
| `0x0072C614` | `0x0072C5D0` | 1 |
| `0x0073E0F4` | `0x0073E0B0` | 1 |
| `0x0073E584` | `0x0073E540` | 1 |
| `0x00740904` | `0x007408C0` | 1 |
| `0x007409B4` | `0x00740970` | 1 |
| `0x00740A64` | `0x00740A20` | 2 |
| `0x00742254` | `0x00742210` | 1 |
| `0x00742304` | `0x007422C0` | 1 |
| `0x00743B54` | `0x00743B10` | 1 |
| `0x007478A4` | `0x00747860` | 1 |
| `0x00CD12EB` | `0x00CD1290` | 0 |
| `0x00CF982D` | `0x00CF97D0`, slot `+0x0C` of `VariantVectorArray` | reached through the vtable |

INFERRED. The first twelve are registrar list builders. `0x0072C410` was
read: it calls `0x00CCA210`, then `0x00CCA2D0`, and appends the returned
record through `0x0078DD00` (`0x0072C44D..0x0072C46A`). The other eleven
bodies were not read and are grouped with it by address only. The
alternative list is recorded only for `0x0072C4C0`, on the
[temporary item group natives](chara-temporary-item-group-natives.md) page.

STATIC. The last two take their list from `0x00CD19F0`, which appends entries
0, 1, 3, 2 and 4 in that order (`0x00CD1A69`, `0x00CD1AA8`, `0x00CD19C4`,
`0x00CD1964`, `0x00CD1912`): `int`, `float`, `Utf8String`, `bool` and
`LuaControl*`.

## Slots

STATIC. Vtable words read from the file. Each of the fourteen vtables and
the interface vtable has nine words before the next object's RTTI locator
pointer. The word after the ninth slot of `0x0110E168` is `0x0000202C`,
not a code address.

| Entry | Type | Vtable | `+0x04` read | `+0x08` push | `+0x0C` | `+0x10` | `+0x14` | `+0x18` | `+0x1C` name |
| ---: | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | `int` | `0x0110DF38` | `0x00CFAC40` | `0x00CF9940` | `0x00CF8F50` | `0x00CFAD30` | `0x00CF82B0` | `0x00CF8880` | `0x00CF8280` |
| 1 | `float` | `0x0110DF60` | `0x00CFADF0` | `0x00CF9A50` | `0x00CF8FF0` | `0x00CFAEE0` | `0x00CF8300` | `0x00CF8890` | `0x00CF82D0` |
| 2 | `bool` | `0x0110DF88` | `0x00CFB240` | `0x00CF9C60` | `0x00CF92D0` | `0x00CFB330` | `0x00CF83A0` | `0x00CF88B0` | `0x00CF8370` |
| 3 | `Utf8String` | `0x0110DFB0` | `0x00CFAFA0` | `0x00CF9B60` | `0x00CF9090` | `0x00CFB180` | `0x00CF8350` | `0x00CF88A0` | `0x00CF8320` |
| 4 | `LuaControl*` | `0x0110DFD8` | `0x00CFB3F0` | `0x00CF9D60` | `0x00CF9340` | `0x00CFB4F0` | `0x00CF83F0` | `0x00CF88C0` | `0x00CF83C0` |
| 5 | `AutoReleaseTentative` | `0x0110E000` | `0x00CF8460` | `0x00CF9E80` | `0x00CF8470` | `0x00CFB5B0` | `0x00CF8480` | `0x00CF88D0` | `0x00CF8430` |
| 6 | `Nil` | `0x0110E028` | `0x00CFB9C0` | `0x00CFA0D0` | `0x00CF9540` | `0x00CFBA80` | `0x00CF8570` | `0x00CF8960` | `0x00CF8540` |
| 7 | `Table` | `0x0110E050` | `0x00CFB670` | `0x00CF9FD0` | `0x00CF9400` | `0x00CFB750` | `0x00CF84C0` | `0x00CF88E0` | `0x00CF8490` |
| 8 | `IndividualIndex` | `0x0110E078` | `0x00CFB810` | `0x00CF8530` | `0x00CF9430` | `0x00CFB900` | `0x00CF88F0` | `0x00CF8950` | `0x00CF8500` |
| 9 | `Variable` | `0x0110E0A0` | `0x00CF8980` | `0x00CFBB40` | `0x00CF8B00` | `0x00CFBED0` | `0x00CF85C0` | `0x00CF85D0` | `0x00CF8590` |
| 10 | `LuaControlArray` | `0x0110E0C8` | `0x00CFBF90` | `0x00CFA1D0` | `0x00CF8C90` | `0x00CFC070` | `0x00CF8610` | `0x00CF8680` | `0x00CF85E0` |
| 11 | `LuaManyTentativeControlArray` | `0x0110E0F0` | `0x00CF86C0` | `0x00CFA400` | `0x00CF86D0` | `0x00CF86E0` | `0x00CF86F0` | `0x00CF8970` | `0x00CF8690` |
| 12 | `IntegerArray` | `0x0110E118` | `0x00CFC130` | `0x00CFA640` | `0x00CF8D40` | `0x00CFC210` | `0x00CF8730` | `0x00CF87A0` | `0x00CF8700` |
| 13 | `VariantVectorArray` | `0x0110E140` | `0x00CFC2D0` | `0x00CF87E0` | `0x00CF97D0` | `0x00CFC420` | `0x00CF87F0` | `0x00CF8870` | `0x00CF87B0` |
| 14 on | `WhichStackOperator` | `0x0110E168` | `0x00CFC4E0` | `0x00CFA850` | `0x00CF9570` | `0x00CFC610` | `0x00C37620` | `0x00CF8EE0` | `0x00CF8DE0` |

Slot `+0x00` is `0x00CC9C50` for the fourteen built-in operators. It stores
the interface vtable `0x0110DF10` and frees the object when bit 0 of its
argument is set. `WhichStackOperator` has `0x00CCA5B0`, which first releases
the alternative list through `0x00CCA530`. Slot `+0x20` is `0x00CC9C10` for
the fourteen, a pointer compare of the receiver with the argument.
`WhichStackOperator` has `0x00CCA660`, which casts the argument from
`StackOperatorInterface` (`0x0130C780`) to `WhichStackOperator`
(`0x0130CD60`) through `0x009DA6CC` and compares the two alternative lists
element by element through `0x00CCA5D0` and `0x00CCA4D0`.

The interface vtable `0x0110DF10` has `0x00CC9C50` in slot 0 and the stub
`0x009D364D` in slots 1 to 8. The stub passes the dword at `0x01364654` to
`0x009DF187` and calls the result when it is not null.

### Slot `+0x04`, read

Signature, read from the `ret 0x14` of each body and from the two callers:
`(L, pointer to stack cursor, cell vector, a fourth value, a flag)`.
`0x00CFAA10` passes its own fourth argument and the constant 1
(`0x00CFAAA7..0x00CFAABC`). `0x00CFAAE0` passes the cell count plus 1 and
the constant 0 (`0x00CFAC06..0x00CFAC16`).

Entries 0 to 9 are recorded on the
[failure routes page](native-argument-failure-routes.md#marshalling-readers).
The remaining readers:

| Reader | Behaviour |
| --- | --- |
| `LuaControlArray` `0x00CFBF90` | Type test `0x00CF3760` at `0x00CFBFBF`. Nil appends a tag 6 cell (`0x00CFBFE4`, `0x00CFBFFA`). Any other value appends a cell built by `0x00CFCA70` (`0x00CFC021`, `0x00CFC037`). Cursor plus 1 at `0x00CFC04D` |
| `LuaManyTentativeControlArray` `0x00CF86C0` | The body is `ret 0x14`. It appends nothing and does not move the cursor |
| `IntegerArray` `0x00CFC130` | Same shape as entry 10: nil test at `0x00CFC15F`, tag 6 at `0x00CFC184`, `0x00CFCA70` at `0x00CFC1C1`, cursor plus 1 at `0x00CFC1ED` |
| `VariantVectorArray` `0x00CFC2D0` | Nil appends a tag 6 cell (`0x00CFC329`, `0x00CFC33F`). Otherwise it reads keys 1 to 8 of the value through `0x00CF3480` (`0x00CFC367`), stops at the first nil (`0x00CFC370`) and pops each read. It then appends a tag 7 cell whose payload is its own stack address (`0x00CFC39F..0x00CFC3B7`). The loop counter is not used after the loop. Cursor plus 1 at `0x00CFC400` |
| `WhichStackOperator` `0x00CFC4E0` | Nil appends a tag 6 cell and adds 1 to the cursor (`0x00CFC540..0x00CFC564`). Otherwise it walks the alternatives, calls slot `+0x14` of each with the cursor value (`0x00CFC5B8`) and forwards all five arguments to slot `+0x04` of the first that accepts (`0x00CFC5F2`). When none accepts it appends nothing and leaves the cursor |

`0x00CFCA70` sets the cell payload to the cell's own address (`0x00CFCABA`)
and the tag to 7 (`0x00CFCABD`). It reads nothing from the Lua stack. So the
table, the two array readers and the variant reader all produce a marker
cell, and the table content stays on the Lua stack.

`0x00CF3480` forwards to `0x00DCE4A0`, which indexes the value by an integer
through `0x00DD4770` with no type test of the indexed value
(`0x00DCE4AB..0x00DCE4B8`). The variant reader reaches it for any value that
is not nil.

### Slot `+0x08`, push

Signature: `(L, cell vector, pointer to cell cursor)`, `ret 0xC`, result in
`EAX`. Every converter that reads a cell first tests the cursor against the
vector size and calls `0x009D22B4` when it is not below it, for example
`0x00CF9986..0x00CF9994`. The outcome of `0x009D22B4` is recorded on the
[failure routes page](native-argument-failure-routes.md#0x009d22b4).

| Entry | Converter | Accepted cell | Tag 6 cell | Any other tag | Cursor | Result |
| ---: | --- | --- | --- | --- | --- | --- |
| 0 | `0x00CF9940` | Tag 0. Pushes the dword as a number (`0x00CF99FA..0x00CF9A07`) | Pushes nil (`0x00CF99CE`) | Throws (`0x00CF99F1`) | plus 1 | 1 |
| 1 | `0x00CF9A50` | Tag 1, number push at `0x00CF9B17` | Nil (`0x00CF9ADE`) | Throws (`0x00CF9B01`) | plus 1 | 1 |
| 2 | `0x00CF9C60` | Tag 2, boolean push `0x00CF3320` at `0x00CF9D20` | Nil (`0x00CF9CEE`) | Throws (`0x00CF9D11`) | plus 1 | 1 |
| 3 | `0x00CF9B60` | Tag 3, string push `0x00CF3340` at `0x00CF9C20` | Nil (`0x00CF9BEF`) | Throws (`0x00CF9C12`) | plus 1 | 1 |
| 4 | `0x00CF9D60` | Tag 4. A null control pointer pushes nil (`0x00CF9E28..0x00CF9E2A`). Otherwise `0x00CD7A30` and `0x00CD7A50` (`0x00CF9E33`, `0x00CF9E3C`) | Nil (`0x00CF9DFA`) | Throws (`0x00CF9E1D`) | plus 1 | 1 |
| 5 | `0x00CF9E80` | Tag 5. `0x00CCDE00` on the thread record from `0x00CF0AA0`, then `0x00CD7A50` (`0x00CF9F44..0x00CF9F55`) | Throws. There is no nil arm (`0x00CF9F07..0x00CF9F2E`) | Throws | plus 1 | 1 |
| 6 | `0x00CFA0D0` | No tag test. Pushes nil (`0x00CFA157`) | Nil | Nil | plus 1 | 1 |
| 7 | `0x00CF9FD0` | No tag test. Pushes a new table through `0x00CF3270`, which calls createtable with 0 and 0 (`0x00CFA057`) | Empty table | Empty table | plus 1 | 1 |
| 8 | `0x00CF8530` | The body is `xor eax, eax` and `ret 0xC` | Nothing | Nothing | unchanged | 0 |
| 9 | `0x00CFBB40` | See [Variable push](#variable-push) | | | | values pushed |
| 10 | `0x00CFA1D0` | See [Array push converters](#array-push-converters) | Nil, plus 1 | Throws | plus count plus 1 | 1 |
| 11 | `0x00CFA400` | Recorded on the [LuaControl list userdata](luacontrol-list-userdata.md#operator-and-push-path) page | | | | |
| 12 | `0x00CFA640` | See [Array push converters](#array-push-converters) | Nil, plus 1 | Throws | plus count plus 1 | 1 |
| 13 | `0x00CF87E0` | The body is `xor eax, eax` and `ret 0xC` | Nothing | Nothing | unchanged | 0 |
| 14 on | `0x00CFA850` | See [Which push](#which-push). The cursor and result are those of the selected alternative | Nil, plus 1, result 1 | A cell no alternative accepts: nothing | unchanged | 0 |

Throws means the converter builds an exception object from the literal
`bad cast` (`0x00F91C08`) through `0x009D19BB` and throws it through
`0x009D1B9F` with the `ThrowInfo` at `0x011B31F8`. That record's catchable
type array lists `std::bad_cast` (`0x0126A5A4`) and `std::exception`
(`0x0126508C`).

INFERRED. The result is the number of Lua values pushed. Each converter that
pushes one value returns 1, the two empty bodies return 0, and
`0x00CFBB40` and `0x00D196F0` add results up.

#### Variable push

STATIC, `0x00CFBB40`.

- When the vector is empty or the cursor is not below its size
  (`0x00CFBB8D..0x00CFBB9D`), it builds a local vector holding one tag 6
  cell, calls slot `+0x08` of entry 6 on it with a local cursor of 0
  (`0x00CFBC1E..0x00CFBC38`) and returns 1. The caller's cursor is not
  written.
- Otherwise it loads entries 0, 1, 3, 2, 4, 5 and 6 in that order
  (`0x00CFBCA1`, `0x00CFBCCA`, `0x00CFBCF4`, `0x00CFBD1E`, `0x00CFBD48`,
  `0x00CFBD72`, `0x00CFBD9C`). For each cell from the cursor to the end it
  calls slot `+0x18` of each of the seven in turn (`0x00CFBE15`) and slot
  `+0x08` of the first that accepts, with a local cursor (`0x00CFBE3C`). The
  results are summed (`0x00CFBE3E`), added to the caller's cursor
  (`0x00CFBE9E`) and returned.
- When none of the seven accepts the cell, control goes to `0x00CFBE42`
  with the local cursor unchanged, and the loop test at
  `0x00CFBE88..0x00CFBE90` compares the same index again. The seven
  predicates accept tags 0, 1, 3, 2, 4, 5 and 6. A cell with tag 7 or 8
  repeats the walk with no exit.

So a `Variable` return emits every remaining cell as one Lua value each, in
cell order, and one nil when no cell remains.

#### Which push

STATIC, `0x00CFA850`. A tag 6 cell pushes nil, adds 1 to the cursor and
returns 1 (`0x00CFA8D3..0x00CFA900`). Otherwise it walks the alternatives,
calls slot `+0x18` of each with a copy of the cell (`0x00CFA958`) and calls
slot `+0x08` of the first that accepts with a local copy of the cursor
(`0x00CFA992`). It adds that call's result to the caller's cursor
(`0x00CFA99C`) and returns it. With no accepting alternative the result is
0, the cursor is unchanged and nothing is pushed.

INFERRED. The cursor advance equals the selected converter's result, not the
cells it consumed. For the fixed one-cell alternatives the two agree. An
`LuaControlArray`, `IntegerArray` or `VariantVectorArray` alternative could
not be selected here, since slot `+0x18` of entries 10, 12 and 13 returns
false.

#### Array push converters

STATIC. `0x00CFA1D0` (`LuaControlArray`) and `0x00CFA640` (`IntegerArray`)
share one shape. The first is partly recorded on the
[enmity and chara iteration](enmity-and-chara-iteration-natives.md) page.

1. The cell at the cursor is copied. Tag 6 pushes nil, adds 1 to the cursor
   and returns 1 (`0x00CFA253..0x00CFA27A`, `0x00CFA6C5..0x00CFA6F0`). A tag
   other than 0 throws (`0x00CFA29B`, `0x00CFA711`).
2. The dword of the tag 0 cell is the count. `0x00CF3280` pushes a table
   with that count as the array size (`0x00CFA2BA`, `0x00CFA725`) and
   `0x00CF34C0` takes its stack index.
3. For `i` from 0 below the count, the cell at cursor plus 1 plus `i` is
   bounds tested (`0x00CFA2E3..0x00CFA2F1`, `0x00CFA765..0x00CFA778`). The
   key `i + 1` is pushed as a number. The element cell must have tag 4
   (`0x00CFA2FC`) or tag 0 (`0x00CFA783`), otherwise the converter throws
   (`0x00CFA3EE`, `0x00CFA844`). The value is pushed and `0x00CF3400` stores
   the pair in the table (`0x00CFA352`, `0x00CFA7A9`).
4. The cursor grows by count plus 1 (`0x00CFA36D..0x00CFA370`,
   `0x00CFA7C4..0x00CFA7C7`) and the result is 1.

Differences. The control array resolves each element through `0x00CD7A30`
and `0x00CD7A50` (`0x00CFA33D`, `0x00CFA346`), and a null control pointer is
replaced by the dword at `[[engine + 0x1BC]]` before that
(`0x00CFA30B..0x00CFA319`). The scalar `LuaControl*` converter pushes nil
for a null pointer instead. In the integer array the key is pushed before
the element tag test, so a throw at `0x00CFA844` leaves the table and one
key on the Lua stack.

STATIC. The loop is skipped when the count is zero or negative (`jle` at
`0x00CFA2CE` and `0x00CFA739`). The cursor add uses the signed count, so a
count of -1 leaves the cursor unchanged and a lower count moves it back.
The count also reaches createtable unchecked.

STATIC. `0x00748FB0` builds such a cell run for the integer case. It
appends entry 12 to an operator list (`0x00749005..0x00749013`), then
appends the element count of an integer vector as a tag 0 cell through
`0x00584F70` (`0x0074904A`) and each element as a tag 0 cell
(`0x00749088`). Its direct callers are `0x006FBBAA` and `0x00703008`. A
second body at `0x007490B0` appends the same entry
(`0x007490DB..0x007490E9`) and has one direct caller, `0x006FBFB2`. Its
cell appends were not read. The control array counterpart is the
count and control appends recorded on the enmity page.

### Slot `+0x0C`, byte writer

STATIC. Signature `(L, pointer to stack cursor, byte vector)`, `ret 0xC`.
The bodies of entries 0 to 4, 6 to 8, 10, 12 and 13 test the Lua value at
the cursor, append bytes one at a time and add 1 to the cursor whether or
not the test passed. Nothing is appended when the test fails. The appends
go through `0x00CDFEE0`, except the string bytes of entry 3, which are
stored inline or through `0x00CDF8A0` (`0x00CF9228..0x00CF924F`). Entries 9
and 14 delegate to another entry's slot `+0x0C` and leave the cursor to it.

| Entry | Body | Test | Bytes appended |
| ---: | --- | --- | --- |
| 0 | `0x00CF8F50` | Lua type 3 (`0x00CF3840`) | `3`, then the truncated integer as four bytes, high byte first (`0x00CF8F85..0x00CF8FD9`) |
| 1 | `0x00CF8FF0` | Lua type 3 | `3`, then the single precision bits as four bytes, high byte first |
| 2 | `0x00CF92D0` | Lua type 1 (`0x00CF3700`) | `1`, then `1` or `0` (`0x00CF92F4..0x00CF9332`) |
| 3 | `0x00CF9090` | Lua type 4 (`0x00CF3820`) | `4`, then each byte of the string with no terminator (`0x00CF90EF`, `0x00CF91FB..0x00CF924F`) |
| 4 | `0x00CF9340` | Lua type 5 | `5`, then four bytes, high byte first, of the dword `0x00CC7030` yields for the control `0x00CD77D0` resolves (`0x00CF936A..0x00CF93E5`). The result of `0x00CD77D0` is not tested |
| 5 | `0x00CF8470` | none | The body is `ret 0xC` |
| 6 | `0x00CF9540` | Lua type 0 | `0` |
| 7 | `0x00CF9400` | Lua type 5 | `5` |
| 8 | `0x00CF9430` | `0x00CF37A0` | `3`, then eight bytes, high byte first, of the qword addressed by the dword that the `0x00CF3620` result points to (`0x00CF9458..0x00CF952A`) |
| 9 | `0x00CF8B00` | Cursor against the Lua top (`0x00CF8B09..0x00CF8B16`) | A loop that runs while the cursor is at or below the top (`0x00CF8C78..0x00CF8C7C`). Each pass selects entry 0 for a number `0x00CF3670` accepts, entry 1 for another number, entry 3 for a string, entry 2 for a boolean, entry 4 for a table or entry 6 for nil, and calls its slot `+0x0C` (`0x00CF8B25..0x00CF8C76`) |
| 10 | `0x00CF8C90` | Lua type 5 | For keys 1 to the length, reads the element and calls slot `+0x0C` of entry 4 (`0x00CF8CE4..0x00CF8D2B`) |
| 11 | `0x00CF86D0` | none | The body is `ret 0xC` |
| 12 | `0x00CF8D40` | Lua type 5 | The same loop with entry 0 (`0x00CF8D8C..0x00CF8DD2`) |
| 13 | `0x00CF97D0` | Lua type 5 | For each element that is a table, for each of its elements, slot `+0x0C` of the `Which` entry built from `0x00CD19F0` through `0x00CCA2D0` (`0x00CF981A..0x00CF98F5`) |
| 14 on | `0x00CF9570` | none | Nil appends `0` and adds 1 to the cursor. Otherwise slot `+0x0C` of the first alternative whose slot `+0x14` accepts (`0x00CF95F7`, `0x00CF9627`). With no accepting alternative nothing is appended and the cursor is unchanged |

In the entry 9 loop the selected entry register is zeroed at `0x00CF8B23`.
A value of any other type, such as a function, takes none of the six arms
(`0x00CF8C3F`) and reaches the read of `+4` from that null register at
`0x00CF8C6B`.

The leading bytes equal the Lua type numbers the same bodies test for,
except for entry 8, which writes `3` after the `0x00CF37A0` test. The array
writers append no count and no end marker. `0x00CDFEE0` has 39 direct
callers. Thirty-one are in these bodies and eight are at
`0x00CE60FD..0x00CE62ED`, not read here.

### Slot `+0x10`, default cell

STATIC. Signature `(cell vector)`, `ret 0x4`. Each body builds one cell and
appends it through `0x00584EE0`.

| Entry | Body | Cell constructor and tag |
| ---: | --- | --- |
| 0 | `0x00CFAD30` | `0x00583D90` with a zero dword, tag 0 (`0x00583E09`) |
| 1 | `0x00CFAEE0` | `0x0073E010`, tag 1 (`0x0073E089`) |
| 2 | `0x00CFB330` | `0x00583E30` with a zero byte, tag 2 (`0x00583EA9`) |
| 3 | `0x00CFB180` | `0x0073DF70`, tag 3 (`0x0073DFED`) |
| 4 | `0x00CFB4F0` | `0x0073DDD0`, tag 4 (`0x0073DE49`) |
| 5 | `0x00CFB5B0` | `0x0073DE70`, tag 5 (`0x0073DEE9`) |
| 6 | `0x00CFBA80` | `0x00583F70`, tag 6 |
| 7 | `0x00CFB750` | `0x00CFCA70`, tag 7 |
| 8 | `0x00CFB900` | `0x00CFCAD0`, tag 8 (`0x00CFCB2B`) |
| 9 | `0x00CFBED0` | `0x00583F70`, tag 6 |
| 10 | `0x00CFC070` | `0x00CFCA70`, tag 7 |
| 11 | `0x00CF86E0` | The body is `ret 0x4`. No cell |
| 12 | `0x00CFC210` | `0x00CFCA70`, tag 7 |
| 13 | `0x00CFC420` | `0x00CFCA70`, tag 7 |
| 14 on | `0x00CFC610` | `0x00583F70`, tag 6 |

The payload values the constructors of entries 1, 3, 4, 5 and 8 store were
not read. No call through this slot occurs in the routines read for this
page. The image was not searched for one.

### Slot `+0x14`, Lua value test

STATIC. Signature `(L, stack index)`, `ret 0x8`, result in `AL`.

| Entry | Body | True when |
| ---: | --- | --- |
| 0 | `0x00CF82B0` | `0x00CF3670`: Lua type 3 and the number equals its own integer conversion (`0x00CF3687..0x00CF36BC`) |
| 1 | `0x00CF8300` | Lua type 3 |
| 2 | `0x00CF83A0` | Lua type 1 |
| 3 | `0x00CF8350` | Lua type 4 |
| 4 | `0x00CF83F0` | Lua type 5 and `0x00CF3930` finds a metatable. The metatable is popped (`0x00CF8416`) |
| 5 | `0x00CF8480` | Never |
| 6 | `0x00CF8570` | Lua type 0 |
| 7 | `0x00CF84C0` | Lua type 5 and no metatable |
| 8 | `0x00CF88F0` | `0x00CF37A0` is true, the pointer from `0x00CF3620` and the dword it addresses are not null, and `0x00D11170` on engine `+0x21C` accepts that dword |
| 9 | `0x00CF85C0` | Never |
| 10 | `0x00CF8610` | Lua type 5, no metatable, and either length 0 or element 1 has a metatable |
| 11 | `0x00CF86F0` | Never |
| 12 | `0x00CF8730` | Lua type 5, no metatable, and either length 0 or element 1 passes `0x00CF3670` |
| 13 | `0x00CF87F0` | Lua type 5, no metatable, and either length 0 or element 1 is a table with no metatable |
| 14 on | `0x00C37620` | Never |

`0x00CF3930` forwards to `0x00DCE520`, which pushes the metatable when one
exists and returns whether it did.

STATIC. The control array test does not balance the Lua stack on its
nonempty arms. It pushes element 1 (`0x00CF8651`) and asks for that
element's metatable (`0x00CF865A`). With no metatable it returns false at
`0x00CF863B` and element 1 stays on the stack. With a metatable it pops one
value (`0x00CF8667`), which removes the metatable and leaves element 1. The
integer array and variant array tests pop what they push (`0x00CF878D`,
`0x00CF8816`, `0x00CF8854`, `0x00CF8862`).

The callers of this slot found here are the `Which` reader (`0x00CFC5B8`)
and the `Which` byte writer (`0x00CF95F7`). A `Which` nested inside a
`Which` is never accepted by this test.

### Slot `+0x18`, cell tag test

STATIC. Signature `(cell)`, `ret 0x4`. Each body compares the tag byte at
cell `+0x0C` with one constant.

| Entry | Body | Accepts |
| ---: | --- | --- |
| 0 | `0x00CF8880` | tag 0 |
| 1 | `0x00CF8890` | tag 1 |
| 2 | `0x00CF88B0` | tag 2 |
| 3 | `0x00CF88A0` | tag 3 |
| 4 | `0x00CF88C0` | tag 4 |
| 5 | `0x00CF88D0` | tag 5 |
| 6 | `0x00CF8960` | tag 6 |
| 7 | `0x00CF88E0` | tag 7 |
| 8 | `0x00CF8950` | tag 8 |
| 9 | `0x00CF85D0` | every cell |
| 10 | `0x00CF8680` | no cell |
| 11 | `0x00CF8970` | tag 4 |
| 12 | `0x00CF87A0` | no cell |
| 13 | `0x00CF8870` | no cell |
| 14 on | `0x00CF8EE0` | a cell that slot `+0x18` of any alternative accepts (`0x00CF8F27`) |

### Slot `+0x1C`, type name

STATIC. The names of entries 0 to 9 are listed on the
[failure routes page](native-argument-failure-routes.md#what-0x00cca730-does).
The rest:

| Entry | Body | Name |
| ---: | --- | --- |
| 10 | `0x00CF85E0` | `actor array` (`0x0110EBA4`) |
| 11 | `0x00CF8690` | `actor array`, the same literal |
| 12 | `0x00CF8700` | `integer array` (`0x0110EBB4`) |
| 13 | `0x00CF87B0` | `2d array` (`0x0110EBC8`) |
| 14 on | `0x00CF8DE0` | The names of the alternatives in list order, joined by `,` (`0x0110EC3C`, appended at `0x00CF8E6F` whenever the text so far is not empty) |

## Integer array view

The callback of `_encodeBonusPoint` is the one direct user. Its bit packing
is recorded on the
[stat codec page](chara-stat-codec-natives.md#_encodebonuspoint). This
section adds the view itself.

STATIC. `0x00718000` has one direct caller, `0x006FB696`. It passes the
accessor's `+4` member, its `+8` member plus the position, and the position
plus 1 to `0x00CD0B80` (`0x00718026..0x00718042`), whose only direct caller
it is. The callback does not test the tag of the argument cell before that
call (`0x006FB687..0x006FB696`).

`0x00CD0B80` stores the three values at view `+0x00`, `+0x04` and `+0x08`,
stores entry 0 at `+0x0C` (`0x00CD0BE0..0x00CD0BE2`) and sizes the cache at
`+0x14` with one zeroed 8-byte entry per element of the length
`0x00CF34A0` returns for the stack index at `+0x04`
(`0x00CD0BEE..0x00CD0C09`, `0x00CD18A0`).

`0x00CF34A0` forwards to `0x00DCDFF0`. That routine switches on the value
type through the five-entry table at `0x00DCE048`:

| Lua type | Target | Result |
| --- | --- | --- |
| 3 | `0x00DCE033` | Calls `0x00DDE900` on the stack slot, then takes the type 4 arm when that returns nonzero |
| 4 | `0x00DCE015` | Dword `+0x0C` of the object |
| 5 | `0x00DCE025` | `0x00DD4A60` on the object |
| 6 | `0x00DCE041` | 0 |
| 7 | `0x00DCE01D` | Dword `+0x10` of the object |
| other | `0x00DCE041` | 0 |

INFERRED. This is the shape of the Lua 5.1 length query: string length,
table border, userdata size, and a number converted to a string in place
first.

STATIC. The element fetch `0x00CD0CF0` takes an index. A cache entry whose
byte `+4` is nonzero is returned as is (`0x00CD0D3A..0x00CD0D67`).
Otherwise:

1. It pushes the number index plus 1, with an unsigned correction for a
   negative dword (`0x00CD0D6C..0x00CD0D8C`).
2. `0x00CF3460` replaces that key with the value under it in the object at
   the stored stack index (`0x00CD0D97`). It forwards to `0x00DCE460`, which
   passes the indexed value's object pointer to `0x00DD4850` with no type
   test (`0x00DCE46B..0x00DCE47A`).
3. It reserves a one-cell vector, takes the Lua top as the cursor
   (`0x00CD0DB9..0x00CD0DC3`) and calls `0x00CFAA10` on the `int` operator
   (`0x00CD0DD9`). The cursor equals the top, so `0x00CFAA10` calls the
   `int` reader on the fetched value.
4. It pops one value (`0x00CD0DE2`).
5. An empty vector reaches `0x009D22B4` (`0x00CD0DFA`). A cell whose tag is
   not 0 throws `std::bad_cast` (`0x00CD0E03..0x00CD0E20`).
6. The dword of the cell is stored in the cache entry and its byte `+4` is
   set to 1 (`0x00CD0E49`, `0x00CD0E6B`).

So the per-element conversion is the `int` reader's. A number is truncated,
a string or boolean converts as the
[number conversion page](number-conversion-semantics.md#native-arguments-and-returns)
records, and nil becomes a tag 6 cell, which fails the tag test at
`0x00CD0E03`. A nil inside the range the length query reported therefore
throws.

INFERRED, argument shapes at the `IntegerArray` formal:

| Value | Reader cell | View length | Outcome |
| --- | --- | --- | --- |
| nil or omitted | tag 6 | 0 | The callback loop is skipped |
| table | tag 7 | border | One fetch per element as above |
| boolean, function, light userdata, thread | tag 7 | 0 | The loop is skipped |
| string of length n | tag 7 | n | For n above 0 the fetch runs `0x00DCE460` on a string object |
| number | tag 7 | length of its text when `0x00DDE900` succeeds | As the string row. `0x00DDE900` receives the stack slot itself |
| full userdata | tag 7 | dword `+0x10` | For a nonzero value the fetch runs `0x00DCE460` on a userdata object |

Two sibling constructors sit next to it. `0x00CD0C30` stores entry 4 at
view `+0x0C` (`0x00CD0C93..0x00CD0C96`) and `0x00CD1290` stores the `Which`
entry from `0x00CD19F0` and `0x00CCA2D0` (`0x00CD12D8..0x00CD12F6`). The
byte scan finds no direct call to either, and neither address occurs as a
4-byte immediate in the file. Their element fetches call `0x00CFAA10` at
`0x00CD0FD9` and `0x00CD11FE`.

## Missing position dispatchers

STATIC. `0x00CFAA10` is recorded on the failure routes page. It has four
direct callers: the marshaller (`0x00D19B00`) and the three view fetches
(`0x00CD0DD9`, `0x00CD0FD9`, `0x00CD11FE`).

STATIC. `0x00CFAAE0` is a second dispatcher with three direct callers,
`0x00CCF154`, `0x00CCF64C` and `0x00CCFE94`, on the paths the
[Lua callback dispatcher](lua-callback-dispatcher.md) page describes. When
the cursor is above the Lua top (`0x00CFAB30`) it builds a tag 6 cell and
asks slot `+0x18` of the operator whether it accepts it (`0x00CFAB6F`). On
yes it appends the cell (`0x00CFAB7C`). On no it calls `0x00CD47E0` on
engine `+0x1CC` with the string object at `0x01266B10`, the operator's type
name and the cell count plus 1 (`0x00CFAB83..0x00CFABC7`) and appends
nothing. Neither arm moves the cursor. When the position is present it calls
slot `+0x04` with the cell count plus 1 and a flag of 0 (`0x00CFAC16`).

So the two dispatchers differ on an omitted position: `0x00CFAA10` always
pads with a tag 6 cell, and `0x00CFAAE0` pads only for an operator that
accepts tag 6, which is `Nil`, `Variable` or a `Which` that lists `Nil`.

## Return marshalling

### Executor tail

STATIC, `0x00D19B70` after the holder invoke at `0x00D19D3B`. The start of
the executor and the `Execute` report are recorded on the failure routes
page.

1. `0x00D19D93` calls `0x00D03540` on engine `+0x1C4` with the value
   `0x00CC7030` yields for the receiver (`0x00D19CD1`). That is the
   membership lookup recorded in
   [EventBase callback arguments](../event/event-base-callback-arguments.md).
   Its byte result is kept as an argument for step 3 or 5.
2. `0x00D19DD7` calls `0x00CCD380` on the thread record. Its body is a test
   of thread `+0xE8` for nonzero (`0x00CCD380..0x00CCD38B`), the checker
   slot the [LogControl message wait](../resource/logcontrol-message-wait.md)
   page describes.
3. Nonzero: `0x00D19E07` calls slot `+4` of the object at engine `+0x218`
   with four arguments, among them the step 1 byte. The executor then
   releases its locals and returns -1 (`0x00D19F02`). `0x00D196F0` is not
   called on this arm.
4. Zero: when thread `+0x10` equals the receiver control and `0x00CE1BB0`
   returns true (`0x00D19F0A..0x00D19F1F`), it calls `0x00D19590` and joins
   the step 3 cleanup, which also returns -1.
5. Otherwise `0x00D19F42` calls `0x00D196F0` with `L` and the result cell
   vector, keeps the result in `ESI`, makes the same engine `+0x218` slot
   `+4` call (`0x00D19F6C`) and returns `ESI` (`0x00D1A067`).

A null receiver at Lua position 1 pushes nil and returns 1 before any of
this (`0x00D19BC0..0x00D19BD4`).

INFERRED. A callback that installs a wait checker has its result cells
dropped: the -1 return is taken before the cells are converted. The engine
`+0x218` object and `0x00D19590` are outside this page.

### `0x00D196F0`

STATIC. Arguments `(L, result cell vector)`, receiver the functor record.
`0x00D19F42` is its only direct caller.

1. It saves the Lua top (`0x00D1971A`) and zeroes a pushed total and a cell
   cursor.
2. For each entry of the declared return list, whose begin and end are at
   record `+0x28` and `+0x2C`, it calls `0x00CF9630` on that entry's
   operator with `L`, the saved top, the cell vector and the cursor address,
   and adds the result to the total (`0x00D1975C..0x00D19776`).
3. After the loop, when the vector is not empty and the cursor is below its
   size (`0x00D19787..0x00D1979A`), it formats `%s,%i` (`0x0110F624`) with
   `Component::Lua::GameEngine::Functor::PushReturns_` (`0x0110F5F0`) and
   `0xB5`, pushes the text and calls `0x00CF38A0` (`0x00D197CB`), the
   Lua error raise recorded on the
   [failure routes page](native-argument-failure-routes.md#0x00cf38a0-and-its-call-sites).
4. It returns the total.

It installs no exception frame.

### `0x00CF9630`

STATIC. Three direct callers: `0x00D19771`, `0x00CCF3D6` and `0x00CCFF7C`.

- When the vector is not empty and the cursor is below its size
  (`0x00CF9679..0x00CF968A`), it calls slot `+0x08` of the operator and
  returns its result (`0x00CF979E..0x00CF97A8`).
- Otherwise it builds a temporary tag 6 cell and calls slot `+0x18`
  (`0x00CF96AC..0x00CF96C8`). On yes it makes the same slot `+0x08` call,
  with the cursor still at or past the end.
- On no it calls `0x00CD47E0` on engine `+0x1CC` with the string object at
  `0x01266B10`, the type name and the value `top + 1 - saved top`
  (`0x00CF96F1..0x00CF9715`), then `0x00CD3540` on the same object with the
  literal
  `Component::Lua::GameEngine::Parameter::StackOperatorInterface::PushReturnsToStack`
  (`0x0110EBD8`, `0x00CF975C`), and returns 0.

`0x00CD47E0` has two direct callers, this one and `0x00CFABC7`. The guards
that choose between the error arm and the report arm of `0x00CD3540` are
recorded in
[TimeSpan return selection](../resource/sqwt-timer-icon-recast-inputs.md#timespan-return-selection),
which traces this path for four `Which` returns.

### What Lua receives

INFERRED from the three sections above. `d` is the number of declared return
operators and the cells are those the callback appended.

| Case | Outcome |
| --- | --- |
| One matching cell per declared fixed operator | One Lua value per operator, in order. The count returned to the VM is `d` |
| A tag 6 cell at an `int`, `float`, `bool`, `Utf8String`, `LuaControl*`, array or `Which` return | nil in that position |
| A cell of another type at an `int`, `float`, `bool`, `Utf8String`, `LuaControl*` or `AutoReleaseTentative` return, or a tag 6 cell at `AutoReleaseTentative` | `std::bad_cast` thrown from the converter. Values pushed before it stay on the Lua stack |
| Any cell at a `Table` return | An empty table. The cell is consumed and its content ignored |
| Any cell at a `Nil` return | nil. The cell is consumed |
| A cell at an `IndividualIndex` or `VariantVectorArray` return | Nothing pushed and the cell not consumed. The next operator sees the same cell. If it is still unconsumed at the end, the `PushReturns_` Lua error |
| A cell no alternative accepts at a `Which` return | The same as the previous row |
| Fewer cells than operators, at an operator that rejects tag 6 | Nothing pushed for that operator and the `PushReturnsToStack` report. On the report arm the native returns fewer values than declared, down to zero, and a Lua caller reads the missing ones as nil. On the error arm a Lua error is raised |
| Fewer cells than operators, at a `Nil` return or a `Which` that lists `Nil` | The push converter's bounds test calls `0x009D22B4` (`0x00CFA123`, `0x00CFA8A9`) |
| No cell left at a `Variable` return | One nil |
| More cells than the fixed operators consume | The declared values are pushed first, then the `PushReturns_` Lua error |
| Any number of cells at a trailing `Variable` return | One value per remaining cell. No surplus is possible, apart from the tag 7 or 8 loop above |
| An array count cell larger than the cells that follow | `0x009D22B4` from the element bounds test |
| An array count cell smaller than the cells that follow | The table holds count elements and the rest are surplus cells, which gives the `PushReturns_` Lua error unless later operators consume them |
| A wait checker installed during the callback | No cell is converted. The C function returns -1 |

This closes, to the stated tiers, the open item of
[PlayerBase leftover natives](player-leftover-natives.md#open) about a
native that declares one int result and pushes none, and the one of the
[stat codec page](chara-stat-codec-natives.md#open) about a cell count that
differs from the seven declared `int` returns: fewer cells take the
`PushReturnsToStack` report row for each missing position, and more cells
take the `PushReturns_` error row.

### Exception frames

STATIC. Each routine below registers a handler stub that loads the listed
`FuncInfo`. Each record holds 0 at `+0x0C`, the try block count.

| Routine | `FuncInfo` |
| --- | --- |
| `0x00CF9630` | `0x01253DF0` |
| `0x00CFA1D0` | `0x01253FA8` |
| `0x00CFA640` | `0x01254018` |
| `0x00CFA850` | `0x01254044` |
| `0x00CFBB40` | `0x0125441C` |
| `0x00CD0CF0` | `0x0124EE90` |
| `0x00718000` | `0x011EF61C` |

`0x00D196F0` has no frame, and the failure routes page records a zero try
block count for the executor `0x00D19B70`.

INFERRED. A `std::bad_cast` thrown by a push converter or by the view fetch
is not caught between the throw and the executor's caller. It leaves the
native the same way the Lua error exception does, without being a Lua error
object.

## Server-supplied values

No instruction cited here reads a network buffer. The link to server data is
indirect, through scripts that forward values to natives and through
natives whose result cells depend on synced state.

INFERRED, as leads for a server implementer:

- A script value forwarded to an `IntegerArray` formal must be a table of
  numbers with no nil inside its border, or nil. A string, a number or a
  userdata there reaches a raw table read on a non-table object, and a hole
  throws `std::bad_cast`.
- A native that returns a control array resolves every element. A null
  element is not returned as nil. It is replaced by the dword at
  `[[engine + 0x1BC]]`.
- A native declared with fixed returns that appends no cell on some branch
  gives the script fewer values, and the engine error handler receives a
  report each time. Whether that report is visible or fatal depends on the
  `0x00CD3540` guards.

## Open

- What catches the `std::bad_cast` exception, and what the Lua state looks
  like afterwards. The values a converter pushed before the throw are still
  on the Lua stack at that point.
- Which arm of `0x00CD3540` runs for a missing return cell in an ordinary
  native call. The guards are recorded on the TimeSpan page and were not
  re-read here.
- The consumer of the slot `+0x0C` byte stream. No caller of the slot was
  found outside the operator bodies, and the eight other callers of
  `0x00CDFEE0` at `0x00CE60FD..0x00CE62ED` were not read.
- Any caller of slot `+0x10`. The image was not searched for an indirect
  call through that offset on an operator.
- The roles of the fourth and fifth arguments of slot `+0x04`. Only the
  values the two dispatchers pass were read.
- The bodies of the eleven call sites of `0x00CCA2D0` grouped with
  `0x0072C410` as registrar list builders, their alternative lists other
  than that of `0x0072C4C0`, and whether any native declares a `Which` as a
  return next to a `Nil` alternative, the shape that reaches `0x009D22B4`
  on a missing cell.
- Whether any native declares `VariantVectorArray`, `IndividualIndex` or
  `Table` as a return. A scan of the 72 bytes after each of the 285 direct
  calls to `0x00CCA210` for `cmp eax, n` followed by `ja` finds entry 7
  once (`0x0072884F`), entry 8 three times, entry 9 ten times, entry 10 once
  (`0x0072B8C6`), entry 11 once (`0x0072C206`), entry 12 three times
  (`0x0072BC46`, `0x00748FE2`, `0x007490B8`) and entry 13 never. Which of
  those lists are argument lists and which are return lists was not
  separated.
- The natives behind the four direct callers of the entry 12 list builder
  `0x0072BBF0` (`0x0074C887`, `0x0074C9C0`, `0x0074FEE0`, `0x00750D50`) and
  the callers of the integer run builders `0x00748FB0` and `0x007490B0`.
- Whether any native reads a `LuaControlArray` or `VariantVectorArray`
  argument. The two sibling views have no direct caller, and an inlined
  copy was not searched for.
- Whether the unbalanced Lua stack in the control array value test
  `0x00CF8610` is ever reached. It needs a `Which` that lists entry 10.
- What createtable and the cursor do at run time for a negative array count
  cell, and whether any native can append one.
- The `Variable` push loop on a tag 7 or tag 8 cell at run time, and
  whether any native with a `Variable` return appends such a cell.
- Whether the entry 9 byte writer `0x00CF8B00` is ever handed a value that
  is not a number, string, boolean, table or nil.
- The object at engine `+0x218`, its slot `+4` and `0x00D19590`.
- The behaviour of `0x00DD4850` and `0x00DD4770` when handed an object that
  is not a table. Only the absence of a type test before them was read.
- The stub `0x009D364D` in the interface vtable beyond its first call.
