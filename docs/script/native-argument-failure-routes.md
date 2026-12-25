# Native argument failure routes

A Lua native registered through the engine functor does not read the Lua
stack itself. The marshaller turns the stack into a vector of tagged cells,
and the callback then reads typed cells from that vector. A wrong or missing
argument can fail at either step, and the client has three distinct outcomes:

- a Lua error raised through `0x00CF38A0`, with the text built by `0x00CCA730`
  or by one of the other ten call sites of `0x00CF38A0`
- a read through a null pointer inside two marshalling readers, before any
  report is built
- the routine `0x009D22B4`, which reaches `TerminateProcess` when its
  handler cell decodes to null

Two more cases produce no failure at all: a value that is not a number at an
`int` or `float` formal becomes 0, and any value other than nil and false at
a `bool` formal becomes true.

## Input and method

Input: retail Windows 1.23b `ffxivgame.exe`, PE32 x86, preferred image base
`0x00400000`, 15,996,808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Addresses are preferred VAs. No client code ran.

Instructions were read with `llvm-objdump` 21.0.0 (`-d`, Intel syntax) over
the original file. String literals, vtable words, import names and C++
exception `FuncInfo` words were read from the file bytes through the PE
section table with Python. Caller lists are a byte scan of `.text` for
`E8 rel32` calls to the stated target, so they cover direct calls only. The
ghidra-cli 0.2.2 decompiler over Ghidra 12.1.4 gave leads for the functions
named below, and every claim taken from it was checked against the
instruction listing. RTTI names come from `config/ffxivgame.rtti.json` and
`config/ffxivgame.vtable_slots.jsonl`.

Tiers: STATIC is read from instructions or data at the cited address.
INFERRED is a join across cited facts that no single instruction states.
UNPROVED has a lead and no closing evidence.

The registrar shape, the cell tags and the per-native argument lists are
recorded in `xivl-client-structs:docs/widget-native-call-contract.md`,
section Argument marshalling, and
`xivl-client-structs:docs/nameplate-group-native-contract.md`. This page
does not restate them. It adds what the failure routes do.

## Verdict

| Claim | Tier |
| --- | --- |
| `0x00CCA730` builds `invalid argument: <n>, <name>`, pushes it as a Lua string and calls `0x00CF38A0`. `<n>` is the cell index plus 1 and `<name>` is the name of the expected type | STATIC |
| `0x00CCA730` has 26 direct call sites, all inside 16 typed cell readers. Each site follows a cell tag mismatch or a failed class cast | STATIC |
| `0x00CF38A0` has 11 direct call sites. Each pushes a text first, and `0x00CF38A0` then calls the Lua error routine `0x00DCEBC0` | STATIC |
| Control does not return to the native after `0x00CF38A0` while `L+0x70` is nonzero. The traced frames from the typed reader up to `0x00D08000` carry no try block | INFERRED |
| At an `int`, `float`, `bool`, `Utf8String`, `LuaControl*`, `Table` or `IndividualIndex` formal, an omitted argument and a present nil both become a tag 6 cell. No typed cell reader accepts tag 6, so a typed read of that cell calls `0x00CCA730` | STATIC |
| A value that is neither nil nor a table at a `LuaControl*` formal makes reader `0x00CFB3F0` read through a null pointer at `0x00CFB47D`. A table with no userdata under the engine key does the same | STATIC |
| A value that is neither nil nor a userdata at an `IndividualIndex` formal makes reader `0x00CFB810` read through a null pointer at `0x00CFB890` | STATIC |
| A value that is neither nil nor a string at a `Utf8String` formal reaches `0x00CD3540` with the text `<type name> is not string` | STATIC |
| `0x009D22B4` reaches `TerminateProcess` with exit code `0xC000000D` when the handler cell `0x01363F1C` decodes to null | STATIC |
| The handler cell decodes to null. Its only store by address is `0x009D218E`, whose one direct caller passes the result of `0x009DF17E` | INFERRED |
| A list of fixed type formals always yields one cell per formal, so a callback size test below the declared count does not fail on argument shape | INFERRED |
| A callback that indexes past the cells a `Variable` formal produced reaches `0x009D22B4` | INFERRED |
| The outcome of the two null reads at run time | UNPROVED |

## Call chain

STATIC. `0x00D08000` calls `0x00D04DA0` (`0x00D0803F`), which calls the
executor `0x00D19B70` (`0x00D04EB4`). That is the only direct call to the
executor in `.text`. The executor calls the marshaller `0x00D19A20`
(`0x00D19C16`, its only direct caller) and then slot `+4` of the object at
its receiver `+0x10` through a register (`0x00D19D3B`).

INFERRED. That indirect call is the holder invoke that reaches the
registered callback, as `xivl-client-structs:docs/talk-native-contract.md`
records. The callback reads cells through the typed readers below.

The marshaller walks the declared formals. For each one it calls
`0x00CFAA10` (`0x00D19B00`), which either appends a tag 6 placeholder when
the cursor is above the Lua top, or calls slot `+4` of the declared
`StackOperator` (`0x00CFAABC`). Those two steps are recorded in
[LogControl and pool feed](../resource/logcontrol-pool-feed.md#conditional-four-explicit-native-frame).

So one argument is inspected twice: once by the marshalling reader of its
declared type, which builds the cell, and once by the typed cell reader in
the callback, which checks the tag.

## Marshalling readers

STATIC. Slot `+4` of each `StackOperator` vtable is the marshalling reader.
The `int`, `float`, `bool`, `Utf8String`, `LuaControl*`, `Table` and
`IndividualIndex` readers each call `0x00CF3760` before any other test of
the value. It is true when the type query `0x00DCDCE0` returns 0, and the
reader then appends a tag 6 cell through `0x00583F70` (tag store at
`0x00583FD9`) and `0x00584EE0`. Each returning path of those seven readers
and of the `Nil` reader calls `0x00584EE0` once and adds 1 to the shared
cursor once.

| Declared type | Reader | Present value that is not nil |
| --- | --- | --- |
| `int` | `0x00CFAC40` | Number conversion `0x00CF35C0`, then `0x009D6600`. No type test. See [number conversion](number-conversion-semantics.md#native-arguments-and-returns) |
| `float` | `0x00CFADF0` | Number conversion `0x00CF35C0`, then a single precision store. No type test |
| `bool` | `0x00CFB240` | `0x00CF35E0`, which is true when `0x00DCDF50` returns 1. `0x00DCDF50` returns 0 only for type 0 and for type 1 with a zero value |
| `Utf8String` | `0x00CFAFA0` | Type test `0x00CF3820` (type 4) at `0x00CFB040`. Failure calls `0x00CD3540` as described below. Then `0x00CF3600`, which calls `0x00DCDF80` |
| `LuaControl*` | `0x00CFB3F0` | `0x00CD77D0` at `0x00CFB478`, then `mov ecx, [eax]` at `0x00CFB47D` with no test of `eax` |
| `Table` | `0x00CFB670` | `0x00CFCA70`. No type test |
| `IndividualIndex` | `0x00CFB810` | `0x00CF3620` at `0x00CFB88B`, then `mov eax, [eax]` at `0x00CFB890` with no test of `eax` |
| `Nil` | `0x00CFB9C0` | Appends a tag 6 cell without reading the value |
| `AutoReleaseTentative` | `0x00CF8460` | The body is `ret 0x14`. It appends nothing and does not move the cursor |
| `Variable` | `0x00CF8980` | Recorded in `xivl-client-structs:docs/widget-native-call-contract.md`, section Variable argument reader |

### Null reads

STATIC. `0x00CD77D0` returns 0 at `0x00CD77E7` when the value is not type 5
(`0x00CF3740`). For a table it pushes the light userdata key held in the
dword at `0x0130D4E0` (`0x00CD7807`), does a raw get on the table
(`0x00CD780F`, `0x00DCE460`), and accepts the result only when `0x00DCDDC0`
reports type 7 or type 2 (`0x00CD7818`). Otherwise it returns 0 at
`0x00CD7843`. For an accepted userdata it returns the dword the userdata
pointer addresses (`0x00CD7839`), so a userdata holding a zero dword also
returns 0. The executor tests the result of its own call for zero before use
(call `0x00D19BC0`, test `0x00D19BC5`). The control reader does not: the
instruction after the call at `0x00CFB478` loads a dword through the
returned pointer.

`0x00CF3620` calls `0x00DCE090`, which returns 0 for every type other than 2
and 7 (`0x00DCE0AA`). The `IndividualIndex` reader loads a dword through
that result at `0x00CFB890` with no test, and then loads through the loaded
dword at `0x00CFB892` and `0x00CFB894`.

INFERRED. A number, a string or a boolean at a `LuaControl*` formal, and a
table that is not an engine object, produce a read of address 0 inside the
marshaller. The same holds for any value that is not nil and not a userdata
at an `IndividualIndex` formal. Neither path builds a report first.
`0x00CFB3F0`, `0x00CFAA10` and `0x00D19B70` have no try block, as the table
in [No return to the native](#no-return-to-the-native) records.

UNPROVED. What the process does with that access violation. No structured
exception filter on the path was traced.

### Utf8String report arm

STATIC. For a present value that is not nil and not type 4, `0x00CFAFA0`
takes the type name through `0x00CF35A0` (`0x00DCDCE0`, then `0x00DCDD00`),
appends the literal ` is not string` (`0x0110EC2C`, pushed at `0x00CFB06A`)
and passes the result to `0x00CD3540` at `0x00CFB0A0`. The receiver is the
dword at `+0x1CC` of the object returned by `0x00CF3CE0` (`0x00CFB097`).

`0x00CD3540` sets receiver byte `+8` to 1 (`0x00CD35A7`) and then has two
arms. The guards at `0x00CD35C1..0x00CD35E6` are recorded in
[TimeSpan return selection](../resource/sqwt-timer-icon-recast-inputs.md#timespan-return-selection).

| Arm | Addresses | Effect |
| --- | --- | --- |
| Error | `0x00CD35F3..0x00CD3685` | Joins the text, the newline literal `0x0110E520` and the string built by `0x00CD3280`, pushes it through `0x00CF3340` (`0x00CD3647`) and calls `0x00CF38A0` |
| Report | `0x00CD368F..0x00CD3772` | Runs a block at `0x00CD3695..0x00CD36D5` when dword `+0x10` of the object the guards tested is nonzero, not traced here. Then joins the text, the newline literal `0x0110E524` and the same string, calls receiver vtable `+0x10` with it (`0x00CD373B`), clears byte `+0x13B` of the tested object (`0x00CD3772`) and returns |

When `0x00CD3540` returns, the reader continues at `0x00CFB0C9`, the same
address a type 4 value reaches. It calls `0x00CF3600` (`0x00CFB0D3`), builds
a string object from the result through `0x00447260` (`0x00CFB0E9`), builds
a cell from that through `0x0073DF70` (`0x00CFB112`) and appends it
(`0x00CFB12B`). The effect of byte `+8` on later calls is
recorded in [Rapture walk gate state](../net/rapture-walk-gate-state.md).

## Typed cell readers and `0x00CCA730`

STATIC. Each typed reader compares the cell tag byte at `+0x0C` with one
value. On a match it returns the cell payload. On a mismatch it takes the
type registry from `0x00CCA210`, loads the entry for the expected type and
calls `0x00CCA730` with the reader's index argument and that entry. The cast
readers also call `0x00CCA730` when the cast `0x009DA6CC`, from source type
`0x01270B4C` to the listed target, returns null for a non-null control. At
that site the entry comes from `0x0071A020`, which returns the same registry
entry `+0x10`. The instructions after each call return the address of a
static default cell.

| Reader | Tag | Registry entry | `0x00CCA730` sites | Default cell |
| --- | --- | --- | --- | --- |
| `0x005819A0` | 0 | `+0x00` | `0x00581A3C` | `0x0133899C` |
| `0x0071BAC0` | 1 | `+0x04` | `0x0071BB5E` | `0x0134B478` |
| `0x0071BA00` | 2 | `+0x08` | `0x0071BA9D` | `0x0134B470` |
| `0x0071CE70` | 3 | `+0x0C` | `0x0071CF3C` | `0x0134B4C8` |
| `0x0071BEB0` | 4, no cast | `+0x10` | `0x0071BF50` | `0x0134B498` |
| `0x0071C2A0` | 8 | `+0x20` | `0x0071C357` | `0x0134B4B8` |
| `0x0071A050` | 4, cast to `0x012C0864` | `+0x10` | `0x0071A0E0`, `0x0071A12C` | `0x0134B450` |
| `0x0071A160` | 4, cast to `0x012709E4` | `+0x10` | `0x0071A1F0`, `0x0071A23C` | `0x0134B458` |
| `0x0071A270` | 4, cast to `0x012C07E8` | `+0x10` | `0x0071A300`, `0x0071A34C` | `0x0134B460` |
| `0x0071A380` | 4, cast to `0x012C19A4` | `+0x10` | `0x0071A410`, `0x0071A45C` | `0x0134B468` |
| `0x0071BB80` | 4, cast to `0x01270964` | `+0x10` | `0x0071BC10`, `0x0071BC5C` | `0x0134B480` |
| `0x0071BC90` | 4, cast to `0x012709A4` | `+0x10` | `0x0071BD20`, `0x0071BD6C` | `0x0134B488` |
| `0x0071BDA0` | 4, cast to `0x012BFA48` | `+0x10` | `0x0071BE30`, `0x0071BE7C` | `0x0134B490` |
| `0x0071BF70` | 4, cast to `0x012C09A8` | `+0x10` | `0x0071C000`, `0x0071C04C` | `0x0134B4A0` |
| `0x0071C080` | 4, cast to `0x012C2308` | `+0x10` | `0x0071C110`, `0x0071C15C` | `0x0134B4A8` |
| `0x0071C190` | 4, cast to `0x012C1964` | `+0x10` | `0x0071C220`, `0x0071C26C` | `0x0134B4B0` |

For a cast reader the first site is the failed cast and the second is the tag
mismatch. Those are all 26 direct calls to `0x00CCA730` in `.text`. The scan
found 220 direct calls to the int reader `0x005819A0`, 128 to the string
reader `0x0071CE70`, 41 to the float reader `0x0071BAC0` and 13 to the bool
reader `0x0071BA00`.

Six wrappers add a vector size test before the same readers: `0x00581AE0`
(int), `0x0071B980` and `0x0071B9C0` (casts `0x0071A160` and `0x0071A270`),
`0x0071CCB0` (cast `0x0071BB80`), `0x0071CCF0` (`0x0071BEB0`) and
`0x0071CD90` (tag 8). On failure each calls `0x009D22B4` and then falls
through to the read at the same index (`0x00581AFF..0x00581B15`).
`0x0071CD30` has the same test before the bool reader (`0x0071CD5D`,
`0x0071CD74`), over a vector at its receiver `+0x30`.

### What `0x00CCA730` does

STATIC. The receiver is the object the readers were called on. Its `+8`
holds the Lua state wrapper.

1. A null `+8` fails the test at `0x00CCA76B..0x00CCA776` and falls into
   `mov dword ptr [0], 0` at `0x00CCA778`. No report is built on that path.
2. `0x00CCA710` (`0x00CCA78F`) calls vtable slot `+0x1C` of the operator
   object at registry entry `+4`, which returns the type name string.
3. The text is the literal `invalid argument: ` (`0x0110E190`, pushed at
   `0x00CCA7B5`), the index argument plus 1 (`add edi, 1` at `0x00CCA7C3`,
   appended by `0x005434A0`), the literal `, ` (`0x0110E18C`, `0x00CCA7DC`)
   and the type name (`0x00CCA7FF`).
4. `0x00CF3360` pushes the text on the Lua stack (`0x00CCA81A`) and
   `0x00CF38A0` is called with the same wrapper (`0x00CCA822`).

The name slot of each operator pushes one literal:

| Operator | Vtable | Slot `+0x1C` | Name |
| --- | --- | --- | --- |
| `int` | `0x0110DF38` | `0x00CF8280` | `integer` |
| `float` | `0x0110DF60` | `0x00CF82D0` | `float` |
| `bool` | `0x0110DF88` | `0x00CF8370` | `boolean` |
| `Utf8String` | `0x0110DFB0` | `0x00CF8320` | `string` |
| `LuaControl*` | `0x0110DFD8` | `0x00CF83C0` | `actor` |
| `AutoReleaseTentative` | `0x0110E000` | `0x00CF8430` | `temporary actor` |
| `Nil` | `0x0110E028` | `0x00CF8540` | `nil` |
| `Table` | `0x0110E050` | `0x00CF8490` | `table` |
| `IndividualIndex` | `0x0110E078` | `0x00CF8500` | Copies the runtime string object at `0x01377FF8`. No literal |
| `Variable` | `0x0110E0A0` | `0x00CF8590` | `variable` |

INFERRED. The number is printed in decimal. A callback that reads its first
cell as an int and finds a Nil cell therefore raises
`invalid argument: 1, integer`. The name is the expected type, not the type
that was passed. A failed class cast and a wrong tag at a control formal
both print `actor`.

## `0x00CF38A0` and its call sites

`0x00CF38A0` stores a flag in the registry and calls the Lua error routine
`0x00DCEBC0`, as recorded in
[require reentry](require-reentry.md#test-before-any-load). The byte scan
finds 11 direct calls. Each site pushes its text before the call, through
`0x00CF3360` or `0x00CF3340`.

| Site | Function | Text |
| --- | --- | --- |
| `0x00CCA822` | `0x00CCA730` | `invalid argument: <n>, <name>` |
| `0x00D19B4A` | Marshaller `0x00D19A20` | `%s,%i` with `Component::Lua::GameEngine::Functor::GetArguments_` (`0x0110F5B4`) and `0x9A` |
| `0x00D19D73` | Executor `0x00D19B70` | `%s,%i` with `Component::Lua::GameEngine::Functor::Execute` (`0x0110F57C`) and `0x71` |
| `0x00D197CB` | Return marshaller `0x00D196F0` | `%s,%i` with `Component::Lua::GameEngine::Functor::PushReturns_` (`0x0110F5F0`) and `0xB5` |
| `0x00CD3685` | `0x00CD3540` | The caller's text, a newline and the `0x00CD3280` string |
| `0x00CD432F` | `0x00CD4220` | The caller's text with newline literal `0x0110E540` |
| `0x00CD447F` | `0x00CD4370` | The caller's text with newline literal `0x0110E544` |
| `0x00CCD08B` | `0x00CCCD80` | `%s,%i` with `Component::Lua::GameEngine::LuaThreadImpl::PrepareStackForCallBaseClassFunction_` (`0x0110E390`) and `0x167` |
| `0x00CCD13C` | `0x00CCCD80` | The same name (`0x0110E3F0`) and `0x17A` |
| `0x00CCD258` | `0x00CCD1B0` | `%s,%i` with a `LuaThreadImpl::PushCallStack` name, recorded on the require page |
| `0x00CCD420` | `0x00CCD390` | `%s,%i` with `Component::Lua::GameEngine::LuaThreadImpl::YieldLua` (`0x0110E44C`) and `0x27F` |

Three of these depend on argument shape:

- `GetArguments_`. After the formals are read, the marshaller compares the
  cursor with the saved Lua top (`0x00D19B11..0x00D19B15`). A cursor at or
  below the top means unread values remain, and the report is raised. Surplus
  arguments to a fixed list reach it. So does a `Variable` suffix that stops
  at a value whose type is not 0, 1, 3, 4 or 5.
- `Execute`. The holder invoke returned false (`0x00D19D3D`), which
  `xivl-client-structs:docs/talk-native-contract.md` ties to a receiver that
  fails its class cast.
- `invalid argument`. A cell tag mismatch or failed cast, as above.

### No return to the native

STATIC. `0x00DCEBC0` calls `0x00DD1E60` and has `xor eax, eax` and `ret`
after it. The require page records that `0x00DD1E60` ends in `0x00DCF9C0`,
which throws a C++ exception when `L+0x70` is nonzero and otherwise calls the
panic function and the process exit path.

STATIC. Each function below registers a handler stub that loads the listed
`FuncInfo` and jumps to `0x009D1DB6`. Each record holds 0 at `+0x0C`, the
try block count:

| Function | `FuncInfo` |
| --- | --- |
| `0x00CCA730` | `0x0124E314` |
| `0x005819A0` | `0x011C63C0` |
| `0x0071BA00` | `0x011EFDD8` |
| `0x0071BAC0` | `0x011EFE04` |
| `0x0071BEB0` | `0x011EFEB4` |
| `0x0071CE70` | `0x011F00FC` |
| `0x00CD3540` | `0x0124F2EC` |
| `0x00CFAA10` | `0x01254070` |
| `0x00CFAFA0` | `0x01254188` |
| `0x00CFB3F0` | `0x01254270` |
| `0x00D04DA0` | `0x012553F0` |
| `0x00D08000` | `0x01255730` |
| `0x00D19B70` | `0x01257990` |

The marshaller `0x00D19A20` installs no exception frame at all.

INFERRED. The exception leaves the reader, the callback and the executor
without being caught there, so the callback does not continue and pushes no
results. The code after each `0x00CCA730` call that returns a default cell
is reached only if `0x00CF38A0` returns, which the listed instructions do
not allow while `L+0x70` is nonzero. Individual callbacks were not checked
for try blocks of their own.

What the engine does with the error once a protected call or resume returns
it, including the `0x012D` diagnostic records and code `0x9C40`, is recorded
in
[delegate command producer](delegate-command-producer.md#lua-error-inside-the-called-function).

## `0x009D22B4`

STATIC. `0x009D22B4` pushes five zeros and calls `0x009D2290`. That routine
passes the dword at `0x01363F1C` to the decode routine `0x009DF187` and jumps
to the result when it is not null (`0x009D22A4`). Otherwise it calls
`0x009DF94A` with 2 and jumps to `0x009D2194`.

- `0x009DF94A` is `and dword ptr [0x0137B8E0], 0` and `ret`. It changes no
  control flow.
- `0x009D2194` builds an exception record with code `0xC000000D`
  (`0x009D2231`), calls `IsDebuggerPresent` (`0x009D223E`),
  `SetUnhandledExceptionFilter` with 0 (`0x009D2248`) and
  `UnhandledExceptionFilter` (`0x009D2252`), then `GetCurrentProcess`
  (`0x009D226D`) and `TerminateProcess` with `0xC000000D` (`0x009D2274`).
  The import names were read from the cells `0x00F3E304`, `0x00F3E300`,
  `0x00F3E2FC`, `0x00F3E1CC` and `0x00F3E2F8`.
- The address `0x01363F1C` occurs twice in the file: the read at
  `0x009D2293` and the store `mov [0x01363F1C], eax` at `0x009D218E`. The
  store routine `0x009D218A` has one direct caller, `0x009D9163`, inside a
  routine that passes the result of `0x009DF17E` (`0x009D914F`) to a run of
  such setters. `0x009DF17E` calls `0x009DF110` with 0.

STATIC. `0x009DF110` and `0x009DF187` have the same shape. Each takes a
function pointer from a per-thread record (`+0x1F8` at `0x009DF13C`,
`+0x1FC` at `0x009DF1B3`) or, failing that, resolves one by name through
`GetProcAddress` on the `KERNEL32.DLL` module handle (`EncodePointer` at
`0x01086EA8`, `DecodePointer` at `0x01086EB8`), and calls it on its
argument. With no pointer found each returns its argument unchanged.

INFERRED. The cell holds an encoded null for the life of the process, the
decode yields null, and `0x009D22B4` does not return: it ends the process
with exit code `0xC000000D`. The basis is the absence of any other store by
address. A store through a computed pointer is not excluded by a byte scan.
This closes the two unknowns that
`xivl-client-structs:docs/target-cursor-native-contract.md`, section
Selection and the failure path, leaves open for this routine, to the stated
tier.

### Which argument shapes reach it

The call appears in three places on the native path.

STATIC. Registry bound tests. Each typed reader and the `Variable` reader
test the type registry size before loading an entry (`0x00581A2A`,
`0x0071CF29`). `0x00CCA210` returns the registry pointer held at
`0x01377E74` and constructs it through `0x00CC9D60` (`0x00CCA272`) only when
that cell is null (`0x00CCA248`). The test reads no argument.

STATIC. Marshaller tests. `0x00D19A7E`, `0x00D19A8B` and `0x00D19AE3` test
the cell vector bounds and the declared list index. None reads an argument.

STATIC. Callback size tests. A callback tests the cell vector size before
each indexed read and calls `0x009D22B4` when the index is not below the
size, for example `0x006E3E22`, `0x006E3E55` and `0x006E3E93` in the
callback at `0x006E3E00`, and the wrappers listed above.

INFERRED. For a declared list made only of `int`, `float`, `bool`,
`Utf8String`, `LuaControl*`, `Table`, `IndividualIndex` and `Nil` formals,
the vector holds exactly one cell per formal on every path that returns:
`0x00D19A20` empties the vector first (`0x00D19A9F`, `0x0078A910` called with
its begin and end), an omitted position appends one placeholder
(`0x00CFAA7D`) and each reader appends once. A callback size test for an
index below the declared count then cannot fail because an argument is
missing, nil or of the wrong type. Such a call reaches `0x00CCA730` instead.
`xivl-client-structs:docs/command-talk-native-contract.md` describes a call
that omits a declared trailing argument as reaching `0x009D22B4` and leaves
open whether the executor pads the vector. The placeholder is that padding,
so such a call reaches the tag test and not the size test.

INFERRED. Two declared types break the one cell rule. A `Variable` formal
appends one cell per value it accepts, and one placeholder when no value is
present. A callback that reads a fixed index past those cells fails its size
test. An `AutoReleaseTentative` formal with a present value appends nothing.
No callback with either shape was traced to a failing test on this page.

## Server-supplied values

None of the instructions cited on this page reads a network buffer. On this
path a server value reaches a native only as a Lua value that a script
forwards. The Lua types the client
builds from event and command parameters are listed in
[EventBase callback arguments](../event/event-base-callback-arguments.md#operator-vector):
number, boolean, string, object and nil.

INFERRED, conditional on a script forwarding the value unchanged to a
native formal:

| Value at the formal | Declared type | Outcome |
| --- | --- | --- |
| nil, or the position omitted | `int`, `float`, `bool`, `Utf8String`, `LuaControl*`, `Table`, `IndividualIndex` | Lua error `invalid argument: <n>, <name>` when the callback reads that cell through a typed reader |
| number, boolean or string | `LuaControl*` | Null read at `0x00CFB47D` |
| table that is not an engine object | `LuaControl*` | Null read at `0x00CFB47D` |
| object of another class | cast reader | Lua error `invalid argument: <n>, actor` |
| anything but nil and userdata | `IndividualIndex` | Null read at `0x00CFB890` |
| number, boolean or object | `Utf8String` | `<type name> is not string` through `0x00CD3540` |
| string or boolean | `int`, `float` | Converted. A value with no number form gives 0. No report |
| number, string or object | `bool` | True. No report |
| more values than formals | fixed list | Lua error with the `GetArguments_` text |
| fewer suffix values than the callback indexes | `Variable` | `0x009D22B4` when the callback has a size test, then process termination to the tier stated above |

The only route on this page traced to a process exit call with no Lua
protected call condition is `0x009D22B4`, to the INFERRED tier stated
above. The Lua error routes end the process only when `L+0x70` is zero,
which is the unprotected case. The null reads raise an access
violation whose handling was not traced.

## Open

- What handles the access violation from the null reads at `0x00CFB47D` and
  `0x00CFB890`, and whether any enclosing frame catches structured
  exceptions.
- Whether a shipped script ever forwards a server value of the wrong Lua
  type to a `LuaControl*` or `IndividualIndex` formal.
- A concrete callback that indexes past the cells of a `Variable` formal, or
  that reads a cell declared `AutoReleaseTentative`.
- Which paths reach `0x00CCA730` with a null wrapper at receiver `+8`, the
  branch that writes to address 0.
- Whether any native runs with `L+0x70` zero, the case in which a Lua error
  exits the process.
- The string `0x00CF3600` yields on the report arm of the `Utf8String`
  reader when the value has no string form, and what `0x00447260` does with
  it.
- The content of the string built by `0x00CD3280` and appended to the
  `0x00CD3540` text.
- The callers of `0x00CD4220` (`0x00D09069`, `0x00D091E7`, `0x00D092BC`) and
  `0x00CD4370` (`0x00D1D36D`), and the texts they pass.
- Cell vectors filled by paths other than `0x00D19A20`. The one cell rule
  above is stated for that marshaller only. `0x00CFAA10` has three other
  direct call sites, `0x00CD0DD9`, `0x00CD0FD9` and `0x00CD11FE`, not traced
  here.
- The identity of the object whose slot `+4` the executor calls at
  `0x00D19D3B`, taken here from the talk contract page and not read from a
  vtable.
- Any store to `0x01363F1C` through a computed pointer.
- Decimal formatting by `0x005434A0`, read from its use and not from its
  body.
