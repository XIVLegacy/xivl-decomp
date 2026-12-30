# Lua class descriptor tables and native name resolution

This page records parts of the Lua class system that the neighbouring pages
do not cover: what the fields at `+0x54`, `+0x58` and `+0x5C` hold and which
objects carry them, how the metatable builders `0x00D20540`
and `0x00D207A0` and the row writer `0x00D2E760` relate through the shared
write routine `0x00D272D0`, what `0x00D16080` is, how a native reaches the
class table under a `_cpp` name and how an `_inl` descriptor maps onto it,
what the six close-shim call sites outside the registry function close, and
what the counting pass of a native registration run sizes.

Other pages own the parts they already record, and this page links to them.

- Parent links, the repeat case and the two close shims:
  [Script class definition and repeat definition](define-class-repeat-definition.md)
  and [Native class registration parents](native-class-registration-parents.md).
- The instance work userdata, the nested userdata and the declaration
  vocabulary: [Widget work members](widget-work-members.md).
- Descriptor vtable slots, the `2Darray` objects and their metamethod bodies:
  [Work member type descriptors](work-type-descriptors.md#lua-objects).
- Element records of a `nesting` array and the userdata cache:
  [Work arrays of nesting members](work-nesting-arrays.md).
- The `_inl` resolver body:
  [Descriptor resolution and alias installation](lua-call-function-bridge.md#descriptor-resolution-and-alias-installation).

## Identity and method

| Item | Identity |
|---|---|
| Executable | `ffxivgame.exe`, FINAL FANTASY XIV 1.23b, build `2012.09.19.0001`, PE32 x86 |
| Size | `15996808` bytes |
| SHA-256 | `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9` |
| Image base | VA `0x00400000`. All addresses below are VAs |
| Tools | Capstone 5.0.7 in 32-bit mode over the file bytes, located through the PE section table, for every cited instruction range. `llvm-objdump -d` over the same file for the first reading of each body. Caller sets are a Python byte scan of `.text` for `call` and `jmp` rel32 instructions, so they hold direct callers only. Vtable cells, pointer cells and string literals are Python reads of the same file. Class names come from `config/ffxivgame.rtti.json` |

STATIC is read from instructions or data at the cited address. INFERRED is a
reading that joins STATIC facts, with the join stated. UNPROVED is a
statement the evidence does not reach. No client code ran.

## Verdict

| Claim | Tier |
|---|---|
| The constructors of the `array` and `2Darray` front objects write `+0x54`, `+0x58` and `+0x5C`. `+0x54` is a descriptor pointer, `+0x58` the first count and `+0x5C`, in the `2Darray` object only, the second count | STATIC |
| The instance work object constructor `0x00D174B0` also writes three dwords at `+0x54`, `+0x58` and `+0x5C`, copied from an argument. Their meaning is not read here | STATIC |
| The `array` and `2Darray` objects embed one `0x30`-byte declaration context at `+0x04`, copied by `0x00D16080`, followed by two 16-byte name references. The nested record embeds the context at `+0x00` followed by one name reference. The instance work object has the same `+0x04` layout, with its context built by `0x00D15F70`. The `0x28`-byte object holds no context | STATIC |
| `0x00D16080` is the copy constructor of that context. It has 13 direct call sites | STATIC |
| `0x00D272D0` has four direct call sites. They are in the `__newindex` bodies of the instance work userdata, the nested record, the `array` object and the `2Darray` row | STATIC |
| `0x00D20540` builds the metatable of the `array` member object. `0x00D207A0` builds the metatable of the nested record. `0x00D2E760` is slot 1 of `MetamethodArray2D::ImplArray2D`. What the three have in common is the context layout and the write routine | STATIC |
| The `array` object is `0x5C` bytes and its constructor writes no vtable. Its `__index` and `__newindex` admit keys 1 through the count at `+0x58`. `__newindex` returns with no store for any other key and `__index` pushes nil | STATIC |
| A native is installed in its class table by a raw set under the registered name with the engine suffix appended. The suffix is assigned from the literal `_cpp` at the one direct call site of `0x00CC96A0` | STATIC |
| The installed value is a C closure over `0x00D08000` whose one upvalue is a light userdata pointer to the functor | STATIC |
| The resolver `0x00D07890` does not derive a `_cpp` name from an `_inl` name. The `_inl` function supplies the target key as its second returned string, and the resolver only requires that the engine suffix is not empty | STATIC |
| No other native step derives a `_cpp` name from an `_inl` name. The join is the single reference to each of the literals at `0x00FDF2CC` and `0x0110F02C`. Readers of the engine string at `+0x1C` were not enumerated | INFERRED |
| A public name and its `_cpp` name hold the same closure value, so a call through either reaches the same functor with no name lookup at call time | INFERRED |
| The four literal shim sites close `WidgetBaseClass`, `DesktopWidgetBaseClass`, `DesktopWidget` and `DesktopUtil` | STATIC |
| The two sites in `0x00772C80` close the class name of the deferred actor record and the name `MyPlayer`, and only on the arm that registers the `MyPlayer` prototype | STATIC |
| The counting flag is byte `+0x0E` of a 16-byte registration context. `0x00CCCC10` builds a context with the flag set, calls the object's vtable slot 2 and returns word `+0x0C`. `0x00CCCB90` builds one with the flag clear | STATIC |
| The count sizes a vector of `0x58`-byte functor slots held at class record `+0x1C`. The second pass, with the flag clear, constructs one functor in place per registrar | STATIC |
| The vector is sized once so that the functor pointers held by the closures stay valid | INFERRED |
| 409 registrars install through `0x00CCCAD0`, in 17 runs that are vtable slot 2 of 17 control classes. They carry 393 distinct names | STATIC |
| `0x0072CD40` is a functor wrapper for `AreaBase` members, not a list builder. `0x00CCCAD0` is the installer every registrar ends with | STATIC |
| `0x0072D810` builds the argument list of exactly three registrars | STATIC |
| What `0x009D22B4` does when a run registers more natives than the counting pass reported | UNPROVED |

## Front objects and the fields at `+0x54`

STATIC. A declared work member that Lua reads as a value of its own is fronted
by a small native object. Five metatable builders are read here.

| Builder | Keys | Object | Constructor | Size | Made by |
|---|---|---|---|---:|---|
| `0x00D20B00` | `__newindex`, `__index`, `__gc`, `__pow` | Instance work object | `0x00D174B0` | `0x90` | [Work userdata](widget-work-members.md#work-userdata) |
| `0x00D207A0` | the same four | Nested record | `0x00D1C100` | `0x54` | `0x00D20F10` and `0x00D20FD0` (`push 0x54` at `0x00D20F4F` and `0x00D2100F`), and the push `0x00D20A40` |
| `0x00D20540` | those four and `__len` | `array` object | `0x00D2E230` | `0x5C` | `0x00D20CB0` (`push 0x5C` at `0x00D20CEF`), and the push `0x00D20980` |
| `0x00D20670` | those four and `__len` | `2Darray` whole array and row | `0x00D2E4D0` as base | `0x60`, `0x64` | [Lua objects](work-type-descriptors.md#lua-objects) |
| `0x00D208A0` | `__newindex`, `__index`, `__gc` | A `0x28`-byte object | `0x00D2EFB0` | `0x28` | `push 0x28` at `0x00D210CF`. Its closures `0x00D2F7A0` and `0x00D2F820` call `0x00D2EA50` and `0x00D2EA60`, which hold none of the four call sites of `0x00D272D0` |

The key strings are the pointer cells `0x0110EA88` (`__newindex`),
`0x0110EA94` (`__index`), `0x0110EAA0` (`__len`), `0x0110EAAC` (`__gc`) and
`0x0110EAC4` (`__pow`). `0x00D20540` pushes them in that order with the
closures `0x00D2F1A0`, `0x00D2F220`, `0x00D2F2A0`, `0x00D2F330` and
`0x00D2F340` (`0x00D2054D..0x00D20635`). The first two closures take two
upvalues and the other three take none.

The layouts, from the three constructors:

| Offset | `array` object, `0x00D2E230` | `2Darray` base, `0x00D2E4D0` | Nested record, `0x00D1C100` |
|---:|---|---|---|
| `+0x00` | not written | vtable, `0x01110074` in the base | context starts here |
| `+0x04` | context, `0x30` bytes | context, `0x30` bytes | |
| `+0x30` | | | name reference |
| `+0x34` | name reference | name reference | |
| `+0x40` | | | origin |
| `+0x44` | name reference | name reference | capacity |
| `+0x48` | | | zero, the layout pointer |
| `+0x4C` | | | index word, then flag bytes `+0x4E` to `+0x50` |
| `+0x54` | element descriptor | descriptor | |
| `+0x58` | count | first count | |
| `+0x5C` | | second count | |

Sites: `0x00D2E25D..0x00D2E299` for the `array` object,
`0x00D2E4FD..0x00D2E548` for the `2Darray` base, and
`0x00D1C12D..0x00D1C175` for the nested record. The name references are
copied by `0x00CD2B30`, which copies three dwords, clears the fourth and
takes a reference through `0x00CEDD30` when the first dword is not zero.

So the `array` and `2Darray` front objects carry fields at `+0x54`, `+0x58`
and `+0x5C`. They are a descriptor pointer and the declared counts. The row
object adds its row index at `+0x60`, as the
[Lua objects](work-type-descriptors.md#lua-objects) table records.

The instance work object has the same layout through `+0x44`. Its constructor
`0x00D174B0` builds the context at `+0x04` through `0x00D15F70`
(`0x00D174E8..0x00D17502`), which takes the fields as separate arguments and
stores 0 at context `+0x00`. It copies the two name references to `+0x34` and
`+0x44` and then copies three dwords from its fifth argument to `+0x54`,
`+0x58` and `+0x5C` (`0x00D17534..0x00D17546`). The `0x28`-byte object's
constructor `0x00D2EFB0` copies one name reference to `+0x00`, three dwords to
`+0x10`, `+0x14` and `+0x18`, and zeroes `+0x1C` through `+0x24`. It holds no
context.

The `array` object comes from `ArrayInformation` (vtable `0x0110F804`). Slot 4,
`0x00D21E00`, passes descriptor `+0x14` and the address of descriptor `+0x10`
to `0x00D20CB0` (`0x00D21E37..0x00D21E64`) and keeps the result at descriptor
`+0x18`. Slot 7, `0x00D216A0`, pushes that object through `0x00D20980`
(`0x00D216D4..0x00D216E4`). So object `+0x54` is the element descriptor and
`+0x58` is the declared element count.

### The context and `0x00D16080`

STATIC. `0x00D16080` copies a `0x30`-byte record field by field
(`0x00D160AD..0x00D160E7`).

| Offset | Size | Copy |
|---:|---:|---|
| `+0x00` | 4 | dword |
| `+0x04` | 16 | name reference, through `0x00CD2B30` |
| `+0x14` | 1 | byte |
| `+0x18` | 16 | name reference, through `0x00CD2B30` |
| `+0x28` | 4 | dword |
| `+0x2C` | 1 | byte |

It is a copy constructor. Its 13 direct call sites are ten copies into stack locals
(`0x00D16180`, `0x00D16265`, `0x00D162B2`, `0x00D16345`, `0x00D16AA5`,
`0x00D16B2F`, `0x00D16C0F`, `0x00D21962`, `0x00D23E62`, `0x00D265C9`) and
three copies into a front object (`0x00D1C12D` at record `+0x00`, `0x00D2E260`
at `array` object `+0x04`, `0x00D2E506` at `2Darray` object `+0x04`).
[Work arrays of nesting members](work-nesting-arrays.md) reads `+0x18` as the
member name and `+0x28` as the element index. The write routine below reads
`+0x00` as an optional owner object and `+0x2C` as a mode byte.

### The write routine `0x00D272D0`

STATIC. `0x00D272D0` is a thiscall on a member descriptor with eight stack
arguments (`ret 0x20` at `0x00D273F9`). Its four call sites pass the same
shape.

| Call site | In | Context | Indexes passed as arguments 6, 7 and 8 |
|---|---|---|---|
| `0x00D176B2` | Instance work `__newindex`, `0x00D175B0` | work object `+0x04` | the three -1 cells `0x0130D78C`, `0x0130D798`, `0x0130D79C` |
| `0x00D1C91C` | Nested record `__newindex`, `0x00D1C810` | the record itself | the same three cells |
| `0x00D2E05E` | `array` `__newindex`, `0x00D2DFD0` | object `+0x04` | key minus 1, then `0x0130D798` and `0x0130D79C` |
| `0x00D2E819` | `2Darray` row slot 1, `0x00D2E760` | object `+0x04` | row index at `+0x60`, column count at `+0x5C`, key minus 1 |

Argument 1 is the context. Argument 2 is the storage holder, read from
upvalue 2 of the running closure by `0x00D20490` at the `array` and `2Darray`
sites. Argument 3 is the object's first name reference. Argument 4 is the
second name reference at `+0x44` at the `array` and `2Darray` sites and a
stack local at the other two. Argument 5 is the Lua state wrapper. Arguments
6, 7 and 8 are passed by address.

The body does this:

1. Returns at once when the first dword of the storage holder is zero
   (`0x00D272FD..0x00D27300`).
2. Reads byte `+0x48` of the object the holder points to, through
   `0x00D12210`. When it is set, calls descriptor slot 25 (`+0x64`) and
   returns (`0x00D27306..0x00D27339`).
3. Otherwise calls descriptor slot 27 (`+0x6C`), the Lua store
   (`0x00D2733E..0x00D27353`).
4. When the store returned true and context byte `+0x2C` equals the byte at
   `0x01377FB9`, notifies. With context `+0x00` zero it calls the
   descriptor's own slot 1 (`0x00D2736D..0x00D273A2`). With context `+0x00`
   set it calls slot 1 of that owner object, passing context `+0x28`
   (`0x00D273A6..0x00D273D3`).

[Work member type descriptors](work-type-descriptors.md#tables-and-slots)
names slots 1, 25 and 27.

So the relationship of the three named routines is this. `0x00D20540` and
`0x00D207A0` are sibling metatable builders for two different front objects.
`0x00D2E760` is the row `__newindex` of a third. Each object embeds a context
made by `0x00D16080`, and each `__newindex` ends in `0x00D272D0` on a member
descriptor. No other join between them was read.

### The `array` object's metamethods

STATIC. `0x00D2F1A0`, `0x00D2F220` and `0x00D2F2A0` read the object pointer
from the userdata at stack index 1.

| Key | Body | Observed effect |
|---|---|---|
| `__newindex` | `0x00D2DFD0` | Converts stack index 2 to an integer. A key of 0 or less, or above `+0x58`, returns with no store and no report (`0x00D2E00D..0x00D2E014`). Otherwise calls `0x00D272D0` on the element descriptor |
| `__index` | `0x00D2E0A0` | The same bound. An admitted key calls element descriptor slot 7. Another key pushes nil, as [Element read](work-nesting-arrays.md#element-read) records |
| `__len` | `0x00D2F2A0` | Pushes `+0x58` as a number (`0x00D2F2E4..0x00D2F2FE`) |
| `__gc` | `0x00D2F330` | Returns 0 |
| `__pow` | `0x00D2F340 -> 0x00D2E170` | True for a number from 1 through `+0x58` (`0x00D2E178..0x00D2E1A7`) |

## Native names and the `_cpp` suffix

### The suffix

STATIC. `0x007634B0` builds a string from the literal `_cpp` at `0x00FDF2CC`
(`0x007635B1`, the only reference to that literal) and passes it to
`0x00CC96A0` on the engine handle (`0x007635C7..0x007635CE`). `0x00CC96A0`
loads the handle's first dword and jumps to `0x00CD7630`, which assigns the
string at engine `+0x1C` through `0x00447450`. `0x00CC96A0` has no other
direct caller. The same handle is then passed to the class registrar at
`0x00763660..0x00763669`, which uses it as the receiver of `0x00CC9700`
(`0x0075FA7A..0x0075FA83`).

### Installation

STATIC. Each of the 409 registrars ends with `0x00CCCAD0(name, functor, context)`.
The steps from there:

| Site | Observed effect |
|---|---|
| `0x00CCCAD0..0x00CCCAE9` | Calls `0x00CE1750` on context `+0x04`, the class record, with context `+0x00`, the engine, then the name and the functor |
| `0x00CE179C..0x00CE17A6` | Builds a local string from the name followed by the string at engine `+0x1C`, through `0x0044AB90` |
| `0x00CE17AE..0x00CE17C5` | Interns that string in the name pool at engine `+0x18` through `0x00CEDE40` |
| `0x00CE17CA..0x00CE17D9` | Copies the record's own name reference, record `+0x50`, to functor `+0x34` |
| `0x00CE17DE..0x00CE17E6` | Copies the interned method name to functor `+0x44` |
| `0x00CE17EB..0x00CE17EF -> 0x00CD7670 -> 0x00D07820` | Hands the functor and the record on |
| `0x00D0782F..0x00D07831` | Pushes the record's class table through `0x00CD7A50` |
| `0x00D07841..0x00D0784E` | Pushes the string of functor `+0x44` |
| `0x00D07862..0x00D07873` | Pushes the functor as a light userdata and makes a C closure over `0x00D08000` with that one upvalue |
| `0x00D07878..0x00D0787B` | Stores the closure in the class table through `0x00CF3400`, the wrapper of rawset `0x00DCE680` |

So a registrar that names `_getJob` leaves the class table with the raw key
`_getJob_cpp`. The store is raw, so the class `__newindex` closure does not
run and no alias is made at this step. The functor keeps the class name and
the suffixed method name at `+0x34` and `+0x44`, the same two offsets the
front objects above use for their name references.

At a call, `0x00D08000` calls `0x00D04DA0`, which reads upvalue 1 as a
userdata pointer (`0x00D04DD4..0x00D04DE0`). The functor is reached by that
pointer. [Native argument failure routes](native-argument-failure-routes.md)
follows the call from there.

### The `_inl` side

STATIC. The class `__newindex` path `0x00D07BB0 -> 0x00D07890`, recorded on
the [reflective call bridge page](lua-call-function-bridge.md#descriptor-resolution-and-alias-installation),
holds the one reference to the `_inl` literal at `0x0110F02C` and reads the
engine suffix. Its conditions, read again here:

- The string at engine `+0x1C` is not empty (`0x00D078E4..0x00D078EA`). The
  resolver does not compare it with `_cpp` or append it to anything.
- The assigned key ends with the literal `_inl` at `0x0110F02C`
  (`0x00D07909..0x00D07974`).
- The assigned function, called with no argument, returns two strings. The
  first is compared with `self` at `0x0110F034` (`0x00D07A08..0x00D07A14`).
  `self` selects the table being assigned to. Another string selects the
  table of the class of that name through `0x00CD8870` and `0x00CD7A50`
  (`0x00D07A2C..0x00D07A45`).
- The second string is looked up in the selected table and its registered
  parents through `0x00CD7B00` (`0x00D07A5D..0x00D07A73`), and the result
  must be a function.

The public name is then the assigned key with `_inl` removed, and it receives
the looked up value.

So the step that maps an `_inl` name onto the registered functor is data, not
code. The script's descriptor function returns the literal key, for example
`_getJob_cpp`, and the native side matches it only because registration
appended the same suffix. A descriptor that returns a key no registrar
installed finds no function, and the bridge page records that ordinary
closure installation follows.

INFERRED. The alias step assigns the looked up closure itself, so
`_getJob` and `_getJob_cpp` are two keys for one closure and one functor.
The join is the duplicate and assign at `0x00D07B48..0x00D07B5A` on the
bridge page and the upvalue read above.

## Close shim call sites

STATIC. `0x00CC71E0` has 27 direct callers and `0x00CC71F0` has 17. The
[repeat definition page](define-class-repeat-definition.md#close-step) accounts
for all but six.

| Site | Shim | Name | Source of the name |
|---|---|---|---|
| `0x00763A9F` | `0x00CC71E0` | `WidgetBaseClass` | literal `0x00FDF3B4`, pushed at `0x00763A80` |
| `0x00763AD9` | `0x00CC71E0` | `DesktopWidgetBaseClass` | literal `0x00FDF3C4`, pushed at `0x00763ABA` |
| `0x00763B14` | `0x00CC71F0` | `DesktopWidget` | literal `0x00FDF3DC`, pushed at `0x00763AF5` |
| `0x00763B4F` | `0x00CC71F0` | `DesktopUtil` | literal `0x00FDF3EC`, pushed at `0x00763B30` |
| `0x00772DB0` | `0x00CC71F0` | the class name of the deferred record | string object at `[this+0x2C]+0x58` |
| `0x00772DBC` | `0x00CC71F0` | `MyPlayer` | local string, see below |

The first four agree with row 7 of
[Lua bootstrap chunks](lua-bootstrap-chunks.md).

The last two are in `0x00772C80`, the deferred creation routine that
[the selection producers page](../input/chara-selection-producers.md)
describes. The routine copies the record's class name into a local string
(`0x00772CCA..0x00772CD2`). When the record's first dword equals the result of
`0x004D7490` (`0x00772CEF..0x00772CFF`), it calls `0x004489C0` on the local
with the literal `MyPlayer` at `0x00FD898C` (`0x00772D05..0x00772D0E`).
`0x004489C0` copies the literal to the start of the string buffer and
terminates it there (`0x004489EA..0x004489FA`), so the local then holds
`MyPlayer` alone. The selection producers page words this step as an append.
The instructions read as an assignment.

On that arm the routine registers a `0x168`-byte object built by `0x006F9140`
through `0x00CC8010`, with the local string and the record's class name as the
two name arguments (`0x00772D21..0x00772D8B`), and then closes both names
(`0x00772DA7..0x00772DBC`). On the other arm it closes nothing. The local
string is also the class name argument of the creation call `0x007687F0` at
`0x00772DE8..0x00772DF4` on both arms.

INFERRED. The two closes therefore run when the record whose first dword
matches the `0x004D7490` result is consumed, and not for a record on the
other arm. The join with the local player is the reading of that comparison
on [the self player page](../actor/actor-instantiation-and-self-player.md).
How many times a session takes that arm was not established. The class name
is whatever the record carries. Its producer is not traced here.

## Registration runs and the counting pass

STATIC. A native control object registers its natives in vtable slot 2. The
slot takes one stack argument, a 16-byte context.

| Offset | Content | Counting pass | Registering pass |
|---:|---|---|---|
| `+0x00` | engine | 0 | set |
| `+0x04` | class record | 0 | set |
| `+0x08` | functor table | 0 | set |
| `+0x0C` | word, count | 0 on entry | 0 |
| `+0x0E` | byte, counting flag | 1 | 0 |

`0x00CCCC10` builds the counting context on its stack, stores 1 at `+0x0E`
(`0x00CCCC2E`), calls slot 2 (`0x00CCCC25..0x00CCCC33`) and returns the word
at `+0x0C` (`0x00CCCC35`). `0x00CCCB90` builds the registering context from
its three arguments, stores 0 at `+0x0C` and `+0x0E`
(`0x00CCCBB1..0x00CCCBB6`) and calls the same slot. Each has one caller, both
in `0x00CE1D00`.

Inside a run every registrar call has the same guard. In the `PlayerBase` run
the last guarded pair is `0x007547A6..0x007547BA`. With the flag set the run
adds 1 to the word and skips the call. With it clear it calls the registrar
with the object and the context. So the count is the number of guarded
registrar sites in the run, and no registrar runs during the counting pass.

`0x00CE1D00` is a thiscall on the class record with the engine as its
argument. Its direct callers are `0x00CD91A7`, in the parent link routine
`0x00CD9160`, and `0x00CD8D5E`.

| Site | Observed effect |
|---|---|
| `0x00CE1D25..0x00CE1D44` | Returns when record byte `+0x7A` is set, or when the record kind at `+0x08` equals the dword at `0x0130D4FC`, `0x0130D500` or `0x0130D504`. Those cells hold `0x10008`, `0x10009` and `0x1000A` in the file |
| `0x00CE1D46..0x00CE1D51` | Counts through `0x00CCCC10` on the native object at record `+0x00`. Returns when the count is zero |
| `0x00CE1D53..0x00CE1D70` | Allocates `0x14` bytes and constructs a table through `0x00D19990` with the count |
| `0x00CE1D79..0x00CE1D87` | Stores the table at record `+0x1C` through `0x00CE2FA0`, which destroys a previous one |
| `0x00CE1D8C..0x00CE1D97` | Calls `0x00CCCB90` with the engine, the record and the table |

The table constructor zeroes dwords `+0x04` through `+0x10`, zeroes a
`0x58`-byte template and calls `0x00D1A4F0` (`0x00D199BC..0x00D199F5`). That
routine grows the vector at `+0x04` and `+0x08` to the count, with the element
stride `0x58` shown by the divide constant `0x2E8BA2E9` and shift 4
(`0x00D1A51E..0x00D1A572`).

Each registrar passes context `+0x08` as the receiver of its functor wrapper
(`0x0072AF7F..0x0072AF8A` for `_getEntrustItem`). The wrapper `0x007267D0`
reads the next index at table `+0x10`, calls `0x009D22B4` when the index is
not below the element count (`0x007267F7..0x0072681B`), constructs the functor
in place at `+0x04` plus index times `0x58` (`0x00726820..0x00726853`) and adds
1 to the index (`0x00726864`). `0x0072CD40` has the same body with constructor
`0x0072CBA0`.

The functor slot, from the constructor `0x007248D0`:

| Offset | Content | Site |
|---:|---|---|
| `+0x00` | 16 bytes, zeroed and then the member holder | `0x00724940..0x0072496B` |
| `+0x10` | holder pointer returned by `0x0071E880` | `0x00724975` |
| `+0x14` | argument list | `0x007248F8..0x00724907` |
| `+0x24` | return list | `0x00724914..0x0072491C` |
| `+0x34` | class name reference, filled by `0x00CE1750` | `0x00724926..0x00724929` |
| `+0x44` | method name reference, filled by `0x00CE1750` | `0x00724933..0x00724936` |
| `+0x54` | not written by this constructor | |

The list roles at `+0x14` and `+0x24` follow
[the leftover natives page](player-leftover-natives.md#registration).

INFERRED. The count exists so the vector is sized once. The closures hold raw
pointers into it, and a later growth would move the functors. The join is the
light userdata upvalue above and the single resize in the table constructor.

`0x009D22B4` pushes five zero arguments and calls `0x009D2290`
(`0x009D22B4..0x009D22C3`). Its effect was not read.

### The 17 runs

STATIC. `0x00CCCAD0` has 409 direct callers, each in a registrar of its own,
and each registrar has one direct caller. The callers fall in 17 routines, and
each routine is the slot 2 cell of one control vtable. Guard counts and
registrar counts agree for every run. The `GroupBase` run follows the
`CharaBase` run directly, which returns at `0x00757B6D`.

| Class | Vtable | Run | Registrars | Functor wrappers |
|---|---|---|---:|---|
| `Math` | `0x00FD559C` | `0x00740EC0` | 4 | `0x00726F60` |
| `ActorBase` | `0x00FD4FE4` | `0x00753C30` | 8 | `0x00726300`, `0x007263B0` |
| `AreaBase` | `0x00FD63D4` | `0x00753CF0` | 9 | `0x0072CD40`, `0x0072CDF0` |
| `ItemBase` | `0x00FD5484` | `0x00753DD0` | 20 | `0x00726670` |
| `PlayerBase` | `0x00FD5E04` | `0x00753F90` | 99 | `0x007267D0`, `0x00726720` |
| `CutScene` | `0x00FD597C` | `0x007547D0` | 5 | `0x00726880` |
| `NpcBase` | `0x00FD647C` | `0x00754850` | 24 | `0x0072D400`, `0x0072D4B0` |
| `WidgetBase` | `0x00FD5A74` | `0x00754A60` | 24 | `0x00726A90`, `0x007269E0` |
| `WorldMaster` | `0x00FD5864` | `0x00754C70` | 23 | `0x00726CA0` |
| `PrivateAreaBase` | `0x00FD653C` | `0x00754E70` | 1 | `0x0072DB00` |
| `CharaBase` | `0x00FD5CAC` | `0x007574A0` | 82 | `0x00726460`, `0x00726510` |
| `GroupBase` | `0x00FD53CC` | `0x00757B70` | 16 | `0x007265C0` |
| `Debug` | `0x00FD51DC` | `0x00757CE0` | 20 | `0x00726930` |
| `DesktopWidget` | `0x00FD5B8C` | `0x00757EA0` | 44 | `0x00726BF0`, `0x00726B40` |
| `DirectorBase` | `0x00FD5D6C` | `0x00758260` | 5 | `0x00726D50` |
| `Global` | `0x00FD60AC` | `0x007582E0` | 15 | `0x00726E00`, `0x00726EB0` |
| `SpreadSheet` | `0x00FD7744` | `0x00758670` | 10 | `0x00746CB0`, `0x00746D60` |

The 409 registrars carry 393 distinct name literals. Twelve names are
registered by more than one class: `_breakNotice`, `_getDisplayName`,
`_getExtendedTemporaryGroupByDisplayName`, `_getGroupByDisplayName`,
`_getItem`, `_getKind`, `_getLocalizedDisplayName`, `_getProperty`,
`_printLog`, `_setFilename`, `_transformIntoChocobo` and `_updateWork`.

## List builders

STATIC. Every registrar has the same seven calls: two list builders, one
functor wrapper, two list releases through `0x0044D350`, the name string
through `0x00447260` and the installer `0x00CCCAD0`. The first builder's
result is the functor's return list and the second's is its argument list,
with the tier the
[leftover natives page](player-leftover-natives.md#registration) gives that
order. 29 distinct routines appear as the first builder and 65 as the second.

The routines the neighbouring pages name are of three kinds. The type names
in the third column follow
[the leftover natives page](player-leftover-natives.md#registration) and
[the NPC state query page](npc-state-query-natives.md).

| Routine | Kind | Entries appended | Use |
|---|---|---|---|
| `0x00728B70` | list builder | registry offset 8, `bool` | return list of 70 registrars, argument list of 7 |
| `0x00728C20` | list builder | registry offset 0, `int` | return list of 71, argument list of 88, both lists of 24 |
| `0x0072B440` | list builder | none | return list of 171, argument list of 134, both lists of 39 |
| `0x0072D810` | list builder | registry offsets `0x0C` and `0x10`, `Utf8String` and `LuaControl*` | argument list of 3 |
| `0x0072CD40` | functor wrapper | not a list | 8 `AreaBase` registrars. Constructor `0x0072CBA0`, holder `0x0072C9A0`, holder vtable `0x00FD6464` |
| `0x00CCCAD0` | installer | not a list | all 409 registrars |

The catalog names vtable `0x00FD6464` as `MemberFunctionHolder` of
`void (AreaBase::*)(ExecuteParameters const&) const`.

Uses per run. Each cell is return list uses, then argument list uses.

| Class | `0x00728B70` | `0x00728C20` | `0x0072B440` |
|---|---|---|---|
| `Math` | 0, 0 | 1, 0 | 0, 0 |
| `ActorBase` | 0, 1 | 1, 0 | 5, 3 |
| `AreaBase` | 4, 1 | 2, 1 | 1, 7 |
| `ItemBase` | 6, 0 | 9, 1 | 2, 18 |
| `PlayerBase` | 25, 1 | 34, 26 | 34, 41 |
| `CutScene` | 0, 0 | 0, 0 | 3, 2 |
| `NpcBase` | 6, 0 | 0, 0 | 18, 7 |
| `WidgetBase` | 2, 0 | 1, 1 | 16, 4 |
| `WorldMaster` | 1, 0 | 4, 12 | 14, 4 |
| `PrivateAreaBase` | 0, 0 | 0, 0 | 0, 1 |
| `CharaBase` | 13, 3 | 10, 28 | 30, 21 |
| `GroupBase` | 3, 0 | 3, 5 | 2, 7 |
| `Debug` | 1, 0 | 1, 0 | 5, 2 |
| `DesktopWidget` | 4, 1 | 3, 11 | 28, 12 |
| `DirectorBase` | 0, 0 | 0, 0 | 3, 2 |
| `Global` | 4, 0 | 2, 1 | 3, 1 |
| `SpreadSheet` | 1, 0 | 0, 2 | 7, 2 |

### `0x00728B70` as the return list

These 70 natives declare one `bool` result.

- `AreaBase`: `_canRideChocobo`, `_canStealth`, `_isInn`, `_isWarpRideChocobo`.
- `ItemBase`: `_isAttached`, `_isDealing`, `_isEquipping`, `_isLocking`,
  `_isRare`, `_isStackable`.
- `PlayerBase`: `_canExecuteCommand`, `_canExecuteEmote`, `_canExecuteTalk`,
  `_canGetTrophy`, `_canStoreItem`, `_executeCommand`, `_executeEmote`,
  `_executeTalk`, `_hasAchievementItem`, `_hasAchievementTitle`,
  `_haveEnmityCharacters`, `_isAchievedTrophy`, `_isCameraControlEnabled`,
  `_isCommandPlaying`, `_isCompletedCutSceneReplayQuest`,
  `_isDoneAchievement`, `_isDoneAchievementRateList`, `_isEnabledGoobbue`,
  `_isEventPlaying`, `_isFading`, `_isLockonControlEnabled`,
  `_isPlayerControlEnabled`, `_isPushingOut`, `_isTouching`, `_readyInnBed`.
- `NpcBase`: `_isEmotable`, `_isEnmity`, `_isMapObj`, `_isPushable`,
  `_isPushing`, `_isTalkable`.
- `WidgetBase`: `_isKeyboardFocused`, `_setKeyboardFocusedControl`.
- `WorldMaster`: `_isKeyboardOnlyTutorial`.
- `CharaBase`: `_containsDamageAttribute`, `_getGrandOnExtraStat`,
  `_getNetStatSystem`, `_getNetStatUser`, `_getSubStatBreakage`,
  `_getSubStatGuard`, `_getSystemFlag`, `_hasItemPackage`,
  `_isAccessibleInServer`, `_isActorMainStatMode`, `_isItemDealing`,
  `_isLockingItem`, `_isNameplateVisible`.
- `GroupBase`: `_isExistInClientMember`, `_isExistInWorldMember`,
  `_isMember`.
- `Debug`: `_isSpreadSheetExistAttribute`.
- `DesktopWidget`: `_isCreatingWidgetInWidgetContainer`,
  `_isExistWidgetInWidgetContainer`, `_isTargetCursorControlEnabled`,
  `_setKeyboardFocusedWidget`.
- `Global`: `_canCreateActorByName`, `_isExistActor`, `_isExistStaticActor`,
  `_isInstanceOf`.
- `SpreadSheet`: `_isExistKey`.

### `0x00728B70` as the argument list

These seven natives declare one `bool` argument and an empty result:
`ActorBase._restrictYieldFunction`, `AreaBase._setInstanceRaid`,
`PlayerBase._forceCameraTPSMode`, `CharaBase._setGroundOn`,
`CharaBase._setNameplateVisible`, `CharaBase._setVisible` and
`DesktopWidget._setAllTargetCursorMask`.

### `0x00728C20` as both lists

These 24 natives declare one `int` argument and one `int` result.

- `ItemBase`: `_getLockingInfo`.
- `PlayerBase`: `_countAchievementItem`, `_countAchievementRateList`,
  `_countStoredItem`, `_getAchievementCategoryId`, `_getAchievementPoint`,
  `_getAchievementSheetDataIcon`, `_getAchievementSheetDataItem`,
  `_getAchievementSheetDataPoint`, `_getAchievementSheetDataTitle`,
  `_getAchievementTitle`, `_getEnableAchievementTitle`,
  `_getEnableEntrustItem`, `_getEntrustItem`, `_getGrandCompanyRank`,
  `_getOccupancyContentsTime`.
- `WorldMaster`: `_getHydaelynDay`, `_getHydaelynHour`, `_getHydaelynMoon`.
- `CharaBase`: `_getItemPackageCapacity`, `_getItemPackageFreeSpace`,
  `_getSubStatChant`, `_getSubStatWaste`.
- `GroupBase`: `_getMemberLocation`.

### `0x0072B440` as both lists

These 39 natives declare no argument and no result.

- `ActorBase`: `_delete`.
- `ItemBase`: `_updateWork`.
- `PlayerBase`: `_breakCommand`, `_cancelFading`,
  `_cancelJobQuestCompleteTriple`, `_clearAchievementRateCache`,
  `_fadeInAfterWarp`, `_fadeInNowLoadingForNoticeEventJustInArea`,
  `_lockCameraControl`, `_lockLockonControl`, `_lockPlayerControl`,
  `_resetFade`, `_unlockCameraControl`, `_unlockLockonControl`,
  `_unlockPlayerControl`, `_waitForFading`.
- `CutScene`: `_loadCutScene`, `_skip`.
- `NpcBase`: `_breakEmote`, `_breakNotice`, `_breakPush`, `_breakTalk`,
  `_releaseItemSpreadSheetContainer`.
- `WidgetBase`: `_loadForm`.
- `CharaBase`: `_cancelLookAt`, `_turnBack`, `_waitForTurning`.
- `GroupBase`: `_updateMemberAndInformation`.
- `DesktopWidget`: `_clearLogPool`, `_lockTargetCursorControl`,
  `_saveUserConfig`, `_saveUserMacro`, `_unlockTargetCursorControl`,
  `_waitForCameraTutorial`, `_waitForItemSearchWidget`.
- `DirectorBase`: `_breakNotice`, `_waitForHamletDefenseScore`.
- `Global`: `_prepareAllCommandStaticActor`.
- `SpreadSheet`: `_loadAllKeyPermanently`.

### `0x0072D810` and `0x0072CD40`

| Native | Registrar | Name literal | Return list | Argument list | Wrapper |
|---|---|---|---|---|---|
| `PlayerBase._isCommandPlaying` | `0x00731920` | `0x00FD6908` | `0x00728B70` | `0x0072D810` | `0x007267D0` |
| `PlayerBase._countCommandPlaying` | `0x00731A70` | `0x00FD691C` | `0x00728C20` | `0x0072D810` | `0x007267D0` |
| `NpcBase._isPushing` | `0x00750920` | `0x00FD803C` | `0x00728B70` | `0x0072D810` | `0x0072D400` |
| `AreaBase._getRegion` | `0x00749A40` | `0x00FD7A9C` | `0x00728C20` | `0x0072B440` | `0x0072CD40` |
| `AreaBase._getZoneName` | `0x00749B90` | `0x00FD7AA8` | `0x0072B5B0` | `0x0072B440` | `0x0072CD40` |
| `AreaBase._canRideChocobo` | `0x00749CE0` | `0x00FD7AB8` | `0x00728B70` | `0x0072B440` | `0x0072CD40` |
| `AreaBase._isWarpRideChocobo` | `0x00749E30` | `0x00FD7AC8` | `0x00728B70` | `0x0072B440` | `0x0072CD40` |
| `AreaBase._canStealth` | `0x00749F80` | `0x00FD7ADC` | `0x00728B70` | `0x0072B440` | `0x0072CD40` |
| `AreaBase._isInn` | `0x0074A0D0` | `0x00FD7AE8` | `0x00728B70` | `0x0072B440` | `0x0072CD40` |
| `AreaBase._countHamletSupplyRanking` | `0x0074A220` | `0x00FD7AF0` | `0x00728C20` | `0x0072B440` | `0x0072CD40` |
| `AreaBase._getHamletSupplyRanking` | `0x0074A370` | `0x00FD7B0C` | `0x007437F0` | `0x00728C20` | `0x0072CD40` |

[The hamlet defense page](hamlet-defense-natives.md) lists `0x0072CD40` as
the wrapper call of the two ranking natives. It is the third call of those
registrars, and their two lists are the ones in this table.

## What a client reimplementation must match

- A native exists in its class table under `name` plus `_cpp`, as a raw key.
  The plain name exists only after a script chunk assigns `name_inl` on a
  class table and that function returns the owner string and an installed
  key.
- The second returned string of a descriptor is the lookup key as written. A
  host must not rebuild it from the `_inl` name.
- The first returned string selects the table: `self` for the class being
  assigned to, otherwise a class name.
- INFERRED. A method that a class does not alias is still reachable by its
  `_cpp` key by code that indexes the table with that string. The join is the
  raw store above and the indexing of the `_callFunction_lua` body on the
  bridge page.
- Twelve names are registered by more than one class. INFERRED from the
  per-class tables: resolution depends on the receiver's class chain, not on
  the name alone.
- A write to an `array` member with a key outside 1 through the declared
  count stores nothing and raises nothing. A read returns nil. The length is
  the declared count whatever the values are.
- A write that reaches `0x00D272D0` stores nothing and calls nothing when the
  first dword of the storage holder is zero.
- `MyPlayer` and the record's class name are closed in the deferred creation
  routine `0x00772C80`, on the arm described above, and not by the registry
  function.

## Open

- UNPROVED: the effect of `0x009D22B4` and its callee `0x009D2290`. The
  functor wrappers call it when a run registers more natives than it counted,
  and the vector code calls it on a bad range.
- The three dwords the instance work object constructor `0x00D174B0` copies
  to `+0x54`, `+0x58` and `+0x5C`, and the three dwords of the `0x28`-byte
  object at `+0x10` to `+0x18`.
- Whether any routine other than `0x00CCCC10` and `0x00CCCB90` builds a
  registration context. Slot 2 is reached by indirect call, so a byte scan
  for direct callers does not answer it.
- The readers of the engine string at `+0x1C` other than `0x00CE1750` and
  `0x00D07890`.
- How often a session takes the `MyPlayer` arm of `0x00772C80`.
- The functor dword at `+0x54`. The constructor `0x007248D0` does not write
  it. The other 25 wrappers' constructors were not read for it.
- The record byte `+0x7A` and the three record kinds that skip native
  registration in `0x00CE1D00`. `0x00CD9F30` passes 0 for the byte
  (`0x00CD9FC0`). Which routes create a record with the byte set, or with one
  of the three kinds, was not traced.
- The second caller of `0x00CE1D00` at `0x00CD8D5E`, in the engine
  initializer `0x00CD8990`, and the record at engine `+0x1BC` it registers.
- The writers of the byte at `0x01377FB9`, which `0x00D272D0` compares with
  context byte `+0x2C` before it notifies. The address has no file bytes.
- What the two name references at `+0x34` and `+0x44` of a front object hold.
  The functor's pair is the class name and the method name. The front
  objects' pair was not followed to its sources.
- The `0x28`-byte object of builder `0x00D208A0` and its two metamethod
  bodies `0x00D2EA50` and `0x00D2EA60`.
- Whether `0x00D2E230` leaves the first dword of the `array` object unset on
  purpose. No reader of it was searched for.
- The producer of the class name string at deferred record `+0x58`, and so
  which name the local arm of `0x00772C80` closes.
- Whether any shipped descriptor returns a first string other than `self`, or
  a second string that does not end in `_cpp`. No script corpus was read for
  this page.
- The remaining 61 argument list builders and 26 return list builders were
  counted, not read.
- No client run was made.

## Reproduction

Check the size and SHA-256. Decode each body with Capstone in 32-bit mode from
its file offset, starting at the VA given and stopping at the return.

```text
front objects   0x00D20540 0x00D207A0 0x00D208A0 0x00D20980 0x00D20CB0
                0x00D2E230 0x00D2E4D0 0x00D1C100 0x00D2DFD0 0x00D2E0A0
                0x00D2E170 0x00D2E760 0x00D2F1A0 0x00D2F220 0x00D2F2A0
context, write  0x00D16080 0x00CD2B30 0x00D272D0 0x00D12210 0x00D20490
array info      0x00D21E00 0x00D216A0
suffix, install 0x007634B0 0x00CC96A0 0x00CD7630 0x00CCCAD0 0x00CE1750
                0x0044AB90 0x00CD7670 0x00D07820 0x00D08000 0x00D04DA0
resolver        0x00D07890
shim sites      0x00763A74 0x00772C80 0x004489C0
counting pass   0x00CCCC10 0x00CCCB90 0x00CE1D00 0x00CE2BC0 0x00CE2FA0 0x00D19990
                0x00D1A4F0 0x007267D0 0x0072CD40 0x007248D0 0x009D22B4
runs            the 17 run addresses in the table above
```

Read the pointer cells `0x0110EA88`, `0x0110EA94`, `0x0110EAA0`, `0x0110EAAC`
and `0x0110EAC4`, the literals at `0x00FDF2CC`, `0x0110F02C`, `0x0110F034`,
`0x00FD898C` and `0x00FDF3B4` to `0x00FDF3EC`, and the dwords at
`0x0130D4F8` to `0x0130D504`.

For the census, scan `.text` for `call` rel32 instructions whose target is
`0x00CCCAD0`. For each site, find the enclosing routine by the preceding
`push -1` and `push` of a handler address after padding or a return, and
decode from there to the site. The first three calls are the two list builders
and the wrapper. The literal pushed before the call to `0x00447260` is the
name. Scan again for the one direct caller of each routine, and assign it to
the run whose start is the nearest slot 2 cell value at or below the call
site. In each run, count the `cmp byte ptr [reg+0xE], 0` guards and the calls.
