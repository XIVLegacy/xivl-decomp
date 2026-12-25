# Enmity query and chara iteration natives

Two natives read the enmity indicator that Map opcode `0x0195` stores on an
`NpcBase`. `NpcBase._isEnmity` tests its own receiver. `PlayerBase._haveEnmityCharacters`
walks the client actor map with the functor `s_HasEnmityCharaIterate` and
reports whether any actor carries an indicator. The same walker serves four
sibling functors that search the map by a dword key, by actor class, or by
name. `Debug._getAllCharacter` does not use that walker. It filters the
vector of control pointers that `0x00D0A470` returns through a separate
`GetAllCharacterFilter` family.

## Artifact and method

Input: retail 1.23b `ffxivgame.exe`, build `2012.09.19.0001`, PE32 x86,
15,996,808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs.

| Tool | Use |
| --- | --- |
| llvm-objdump 21.0.0, `-d --no-show-raw-insn` over the original file | Every instruction range cited below |
| Python 3 reads of the original file through the PE section table | Vtable words, C strings, RTTI type names behind a vtable or type descriptor, and scans of `.text` for a 4-byte immediate or a rel32 `CALL` target |
| `config/ffxivgame.rtti.json`, `config/ffxivgame.vtable_slots.jsonl` | Class names and slot cells for vtable addresses |
| `xivl-client-scripts:lua/napi_index.json` | Script-side binding and call sites |

Analysis is static. Nothing here was observed in a running client. STATIC is
read from instructions or data. INFERRED joins STATIC items. UNPROVED is not
established.

P is the `ExecuteParameters` argument of a native target. `P+0x04` is its
accessor, `P+0x10` its argument cells and `P+0x1C` its result vector.

## Verdict

| Claim | Tier |
| --- | --- |
| `_isEnmity` is registered on `NpcBase`, reads no argument, and appends one bool that is true when the word at `NpcBase+0x158` is not `0xFFFF` | STATIC |
| `_isEnmity` does not read the identity dword at `NpcBase+0x154`, and a word of 0 yields true | STATIC |
| `_haveEnmityCharacters` is registered on `PlayerBase` and jumps through vtable `+0x180`. `MyPlayer` holds `0x00705700` there and `PlayerBase` holds a bare `RET 4` | STATIC |
| `0x00705700` builds an `s_HasEnmityCharaIterate`, runs the walker `0x00764150` and appends the functor's flag byte as one bool | STATIC |
| The walker steps through the tree at root `+0x4E4` by in-order successor and stops at the first callback that returns 0 | STATIC |
| The walk visits keys in ascending unsigned order | STATIC for the successor step, with the unsigned insertion compare recorded on the linked page |
| The tree maps an actor id dword to a native actor object | INFERRED, with the tree recorded on the linked pages |
| `s_HasEnmityCharaIterate` sets its flag for the first key that resolves to an `ActorBase` with a nonzero byte `+0x5C` whose virtual `+0x60` result word is not `0xFFFF` | STATIC |
| Only an `NpcBase` can satisfy that test, because every other `Control` class holds the constant reader in slot 24 | STATIC for the tracked slot table, INFERRED for exhaustiveness |
| The `HateStatusReceiver` apply routine and the `NpcBase` constructor store the word and the dword, and the linked sweep records no other store of the word | STATIC, recorded on the linked pages |
| `s_CharaIterate`, `s_CharaIterateActorClass` and `s_CharaIterateDisplayName` stop at the first match and keep its key. `s_CharaIterateDisplayNameMulti` never stops and replaces its kept match whenever a match's float is below both of its stored floats | STATIC |
| `_getAllCharacter` is registered on `Debug`, takes one string, and filters a vector of control pointers through a `GetAllCharacterFilter` checker chosen by that string | STATIC |
| `_getAllCharacter` appends a tag 0 count cell and then one object cell for each kept control | STATIC |
| The first type list a registrar builds is the return descriptor and the second is the argument descriptor | INFERRED |
| `_getAllCharacter` reaches Lua as a 1-based array table | INFERRED |
| Result order of `_getAllCharacter` | UNPROVED |
| What `_haveEnmityCharacters` yields on a `PlayerBase` that is not `MyPlayer` | UNPROVED |
| Any script use of `_isEnmity` | UNPROVED |

## Registration

STATIC. Each registrar has the shape recorded for the
[NpcBase break natives](../event/npc-break-natives.md#registration). The
holder class is read from the RTTI of the `MemberFunctionHolder` vtable that
the innermost builder stores.

| Native | Name string | Registrar | Target | Holder path and vtable |
| --- | --- | --- | --- | --- |
| `_isEnmity` | `0x00FD8048` | `0x00750A70` | `0x00706C40` (`0x00750AA7`) | `0x0072D400` -> `0x0072D260` -> `0x0072D060`, `NpcBase` holder `0x00FD6524` |
| `_haveEnmityCharacters` | `0x00FD6BB0` | `0x00734710` | `0x0071E500` (`0x00734747`) | `0x007267D0` -> `0x007248D0` -> `0x0071E880`, `PlayerBase` holder `0x00FD6028` |
| `_getAllCharacter` | `0x00FD6E00` | `0x00736930` | `0x006E7BA0` (`0x00736967`) | `0x00726930` -> `0x00724A70` -> `0x0071AAE0`, `Debug` holder `0x00FD5B4C` |

A scan of the file finds each name address as an immediate once, at
`0x00750B59`, `0x007347F9` and `0x00736A19`. `0x00750A70` is called once, from
`0x00754A53`.

Each registrar builds two type lists before the holder call. A builder
reserves capacity 1, reads the operator table through `0x00CCA210` and appends
one entry. The entry indexes follow the
[operator vector](../event/event-base-callback-arguments.md#operator-vector)
and the [LuaControl list userdata](luacontrol-list-userdata.md#operator-and-push-path)
page, which names entry 10.

| Native | First list | Second list |
| --- | --- | --- |
| `_isEnmity` | `0x00728B70`, entry 2, bool (`0x00728BE6..0x00728BFB`) | `0x0072B440`, empty |
| `_haveEnmityCharacters` | `0x00728B70`, entry 2, bool | `0x0072B440`, empty |
| `_getAllCharacter` | `0x0072B870`, entry 10, `LuaControlArray` (`0x0072B8DC..0x0072B8FB`) | `0x0072B5B0`, entry 3, string (`0x0072B61C..0x0072B63B`) |

INFERRED. The first list is the return descriptor and the second is the
argument descriptor. The two bool natives append one bool and read no cell.
`_getAllCharacter` reads cell 0 as a string and appends object cells. Both
match that assignment and neither matches the reverse.

`xivl-client-scripts:lua/napi_index.json` binds `_haveEnmityCharacters` to
`PlayerBaseClass` with one call site, `widget/desktopwidget_connector` line
2076, and `_getAllCharacter` to `Debug` with 17 call sites: 13 in the two
`commanddebugger` scripts, three in `debug/overloadmonitor` and one in
`system/debug_utility`. It has no `_isEnmity` key.

## _isEnmity

STATIC. `0x00706C40` compares the word at receiver `+0x158` with `0xFFFF`,
takes `SETNE` into a local byte, and appends that byte through `0x00748870`
on `[P+0x1C]` (`0x00706C41..0x00706C62`). It reads no argument cell and no
other receiver field. `0x00748870` builds a 16-byte cell through
`0x00583E30`, which copies the byte to cell `+0` and stores tag 2 at cell
`+0x0C` (`0x00583E9A..0x00583EA9`), and appends it through `0x00584EE0`
(`0x0074889A..0x007488CB`). Tag 2 is the boolean tag of the
[operator vector](../event/event-base-callback-arguments.md#operator-vector).

The word is the enmity indicator of
[Target-bar enmity](../resource/target-bar-enmity.md#npc-fields-and-level-selection).
That page records the `0x0195` apply routine `0x0089D030`, the dword at
`NpcBase+0x154`, the word at `+0x158`, the constructor defaults of 0 and
`0xFFFF`, and the link to the opcode catalog and the capture study.
`HateStatusReceiver` vtable `0x0105733C` holds `0x008A10A0` in slot 0 and
`0x0089D030` in slot 1.

Two differences from the target bar follow from the instructions.

- `_isEnmity` is true for a word of 0. The target-bar helper maps both 0 and
  `0xFFFF` to level 0.
- `_isEnmity` ignores the identity dword at `+0x154`. The target-bar reader
  `0x006E3530` compares it with the local identity for level 4.

## _haveEnmityCharacters

STATIC. The registered target `0x0071E500` loads the receiver vtable and jumps
to the cell at `+0x180` (`0x0071E500..0x0071E508`). It sits in a run of
identical stubs, one per vtable cell, that covers at least `+0x160` through
`+0x188` (`0x0071E480..0x0071E528`). `PlayerBase` vtable
`0x00FD5E04` holds `0x00776340` in that cell (`0x00FD5F84`), which is
`RET 4`. `MyPlayer` vtable `0x00FD785C` holds `0x00705700` (`0x00FD79DC`).

`0x00705700` runs these steps.

1. `0x00CC7510` on `[P+0x04]` returns a pointer to an object pointer. X is the
   dword at `+4` of that object (`0x00705729..0x00705736`).
2. `0x00716600` constructs the functor on the stack from `[P+0x04]`. It stores
   vtable `0x00FD4FC4` and then `0x00FD5648`, copies the first dword of that
   accessor to functor `+4`, and clears the flag byte at `+8`
   (`0x00716627..0x00716647`).
3. The walker `0x00764150` runs with `this` = `[X]` and the functor
   (`0x0070574B..0x00705752`).
4. The flag byte at functor `+8` is appended as a bool through `0x00748870`
   (`0x00705757..0x0070576C`).
5. `0x00716670` restores vtable `0x00FD5648`, calls `0x00CC77F0` on functor
   `+4` and stores the interface vtable (`0x00716698..0x007166B6`).

The native reads no argument cell and does not read a field of its receiver.
Its inputs are the accessor at `[P+0x04]` and the tree the walker visits.

## Walker and interface

STATIC. `RaptureSystemProxy::CharaIterateInterface` vtable `0x00FD4FC4` has two
slots: the deleting destructor `0x00712C60` and a pure-call cell `0x009D364D`.
Each functor below replaces slot 1 with its test. The callback takes one
pointer to a dword key and returns a byte. A nonzero byte continues the walk.

`0x00764150` reads R = `[this]`, takes the container address `R+0x4E4` from
the accessor `0x004D73A0`, and reads the head node at container `+4`
(`0x00764153..0x00764163`). It starts at the head's first dword, calls functor
slot 1 with the address of node `+0x0C`, and returns when the callback returns
0 or the node equals the head (`0x0076417D..0x007641A5`). It advances through
`0x009172C0`, which is an in-order successor step over nodes with left,
parent and right links at `+0`, `+4`, `+8` and a nil byte at `+0x15`
(`0x009172CD..0x0091731E`).

The container is the tree that
[Cut actor-class appearance requests](../resource/cut-actor-class-update.md#zero-class-appearance-source)
records as W+`0x4E4`, with insertion `0x004E5CA0` comparing unsigned node
keys at `+0x0C` and the node value at `+0x10`. The lookup `0x0071D420`, which
`0x004DB3A4` runs on a container at displacement `+0x4E4`, also compares node
`+0x0C` with `JAE` and `JB` (`0x0071D437..0x0071D45F`). With the successor
step, the walk visits keys in ascending unsigned order.

INFERRED. The tree maps an actor id to a native actor object. Two neighbours
of the walker take the same container from `0x004D73A0` and load node `+0x10`
into `ECX` as the receiver of a call (`0x00763F48`, `0x00764117..0x0076411A`).
They compare node `+0x0C` with the dword at `R+0x1783C`, read directly at
`0x00763EE4` and through `0x004D7490` at `0x007640BB`, and skip the equal node
(`0x00763F31..0x00763F38`, `0x00764104..0x0076410B`). The
[ferry scene notice producer](../net/ferry-scene-notice-producer.md) page
reads that dword as the local actor id, and the
[name plate startup](chat-log-window-and-nameplate.md#npc-visibility-startup)
section records the insertion of a type-8 actor into this tree. INFERRED from
the RTTI nesting of the interface: the walker's `this` is the
`RaptureSystemProxy`.

A scan for rel32 calls finds 13 calls to the walker. The table in
[Sibling functors](#sibling-functors) lists them.

## s_HasEnmityCharaIterate

STATIC. Vtable `0x00FD5648` holds the deleting destructor `0x007167A0` and the
callback `0x007166D0`. The vtable address appears as an immediate only in the
constructor `0x00716600` and the destructor `0x00716670`, and the constructor
is called only from `0x0070573E`.

The callback wraps the key through `0x00CC9320`, resolves it with
`0x00CC7A50` on functor `+4`, and casts the result with `__RTDynamicCast`
`0x009DA6CC` from `LuaControl` (type descriptor `0x01270B4C`) to `ActorBase`
(`0x01270964`) (`0x007166F6..0x00716728`). It then applies three tests
(`0x00716743..0x00716762`).

1. The cast result is nonnull.
2. The byte at `+0x5C` of that object is nonzero.
3. Virtual `+0x60`, called with a local pair buffer and the address of
   functor `+4`, returns a pointer to a pair whose word at `+2` is not `0xFFFF`.

When all three hold it stores 1 at functor `+8` and returns 0, which ends the
walk (`0x00716764..0x00716768`). Otherwise it returns 1.

Virtual `+0x60` is slot 24. The
[battle log relation offsets](../resource/battle-log-line-path.md#bl-04-relation-offsets)
record its two bodies: `0x0071B1E0` stores byte 0 and word `0xFFFF`, and the
`NpcBase` body `0x006E3530` copies the word at `NpcBase+0x158`. In
`config/ffxivgame.vtable_slots.jsonl` every `Control` class with a slot 24
holds `0x0071B1E0` except `NpcBase`. The functor never reads the pair's byte,
so the identity dword at `+0x154` does not affect the result.

INFERRED. `_haveEnmityCharacters` is true when the actor map holds at least
one `NpcBase` that passes the `+0x5C` test and whose indicator word is not
`0xFFFF`. A word of 0 counts, as it does for `_isEnmity`.

## Sibling functors

STATIC. All four live in the same anonymous namespace as
`s_HasEnmityCharaIterate` and derive from the same interface. Each callback
resolves the key the same way, casts from `LuaControl`, and requires a nonzero
byte at `+0x5C`.

| Class | Vtable | Callback | Cast target | Match test | On match |
| --- | --- | --- | --- | --- | --- |
| `s_CharaIterate` | `0x00FD58F0` | `0x00719480` | `CharaBase` (`0x012709A4`) | D = first dword of the record that the pointer at `CharaBase+0x60` addresses, with `0xFFFFFFFF` read as 0. D equals functor `+8` (`0x007194FA..0x0071950D`) | Stores the key at functor `+0x0C`, returns 0 |
| `s_CharaIterateActorClass` | `0x00FD590C` | `0x007179A0` | `NpcBase` (`0x012709E4`) | `0x00CC7B90` with the wrapped key, `0x1389` and `-1` equals functor `+8` (`0x00717A0D..0x00717A23`) | Stores the key at functor `+0x0C`, returns 0 |
| `s_CharaIterateDisplayName` | `0x00FD5360` | `0x00718F40` | `CharaBase` | Byte `+0x59` of the same record is nonzero and `0x00445D20`, called on record `+4` with the string object at functor `+8`, returns nonzero (`0x00718FAA..0x00718FC1`) | Stores the key at functor `+0x5C`, returns 0 |
| `s_CharaIterateDisplayNameMulti` | `0x00FD5370` | `0x00719020` | `CharaBase` | Same byte and string test against functor `+0x0C`, then a float produced by `0x0075C230` on functor `+8`, `0x0042E4C0` and `0x0042F740` is below both functor `+0x78` and functor `+0x74` (`0x007190A0..0x00719109`) | Stores the object at functor `+0x70` and the float at `+0x74`, returns 1 |

`s_CharaIterate` initialises `+0x0C` to 0 (`0x0071770E`).
`s_CharaIterateActorClass` does the same in its constructor (`0x0071791E`)
and in both inline builds (`0x006EC8F3`, `0x006ECCF9`).
`s_CharaIterateDisplayName` initialises `+0x5C` to 0 (`0x00713B3C`). With the
ascending walk, the three stopping functors keep the match with the lowest
key. `s_CharaIterateDisplayNameMulti` always returns 1, so it visits the whole
map.

INFERRED from the class names: record `+4` is the display name, and the
`0x1389` read is the actor class id. The meaning of the dword that
`s_CharaIterate` compares is UNPROVED. The quantity that the
`s_CharaIterateDisplayNameMulti` float measures is UNPROVED.

The 13 walker calls, with the functor each caller constructs and the
registered name whose registrar holds the caller as its target:

| Walker call | Caller | Functor | Registered name | Holder class |
| --- | --- | --- | --- | --- |
| `0x00705752` | `0x00705700` | `s_HasEnmityCharaIterate` | `_haveEnmityCharacters` | `PlayerBase` |
| `0x006E6BDC` | `0x006E6B10` | `s_CharaIterate` | `_runCharaSchedulerTutorial` | `WorldMaster` |
| `0x006E6CEA` | `0x006E6C20` | `s_CharaIterate` | `_waitForCharaSchedulerTutorialFinished` | `WorldMaster` |
| `0x006E6E26` | `0x006E6D90` | `s_CharaIterate` | `_lookAtPlayerTutorial` | `WorldMaster` |
| `0x006E6F25` | `0x006E6E90` | `s_CharaIterate` | `_cancelLookAtPlayerTutorial` | `WorldMaster` |
| `0x006E6FF9` | `0x006E6F60` | `s_CharaIterate` | `_aimCameraTutorial` | `WorldMaster` |
| `0x006E70E9` | `0x006E7050` | `s_CharaIterate` | `_cancelAimCameraTutorial` | `WorldMaster` |
| `0x006E71B6` | `0x006E7130` | `s_CharaIterateActorClass` | `_aimCameraChocobo` | `WorldMaster` |
| `0x006E7276` | `0x006E71F0` | `s_CharaIterateActorClass` | `_cancelAimCameraChocobo` | `WorldMaster` |
| `0x006EC909` | `0x006EC5E0` | `s_CharaIterateActorClass`, built inline at `0x006EC8D4` | `_transformIntoChocobo` | `WorldMaster` |
| `0x006ECD13` | `0x006ECA20` | `s_CharaIterateActorClass`, built inline at `0x006ECCDA` | `_cancelTransformIntoChocobo` | `WorldMaster` |
| `0x006E7E3F` | `0x006E7D70` | `s_CharaIterateDisplayName` | `_setTargetCharacterByDisplayName` | `DesktopWidget` |
| `0x006FDB90` | `0x006FDAA0` | `s_CharaIterateDisplayNameMulti` | `_getCharacterByDisplayNameForTextCommand` | `DesktopWidget` |

The `WorldMaster` holder is vtable `0x00FD5B70`, reached through
`0x00726CA0`. The `DesktopWidget` holder is `0x00FD5C34`, reached through
`0x00726BF0`. Each caller address is the immediate of one `MOV ESI` in a
registrar, and the name is the string that registrar pushes. What each of these natives does with the key it finds is outside
this page.

## _getAllCharacter

STATIC. `0x006E7BA0` reads cell 0 through `0x0071CE70` and compares it with
four literals through `0x00445D60`, in this order (`0x006E7BF5..0x006E7CBD`).
Each arm allocates an 8-byte holder. The holder constructor allocates the
checker, 4 bytes for a `TypeChecker` and `0x5C` bytes for the
`DefaultChecker`, and stores its pointer at holder `+4`
(`0x00719D9A..0x00719DC6`, `0x0071B2CA..0x0071B300`). All checkers derive from
`Common::Control::Debug::GetAllCharacterFilter::CheckerInterface`
(`0x00FD51BC`).

| Argument | Literal | Checker vtable | Slot 1 test |
| --- | --- | --- | --- |
| `ActorBaseClass` | `0x00FD46DC` | `TypeChecker<ActorBase>` `0x00FD5928` | `0x007181F0`, cast to `ActorBase` succeeds |
| `CharaBaseClass` | `0x00FD46EC` | `TypeChecker<CharaBase>` `0x00FD5934` | `0x00718220`, cast to `CharaBase` succeeds |
| `PlayerBaseClass` | `0x00FD46FC` | `TypeChecker<PlayerBase>` `0x00FD5940` | `0x00718250`, cast to `PlayerBase` (`0x012BFA48`) succeeds |
| `NpcBaseClass` | `0x00FD470C` | `TypeChecker<NpcBase>` `0x00FD594C` | `0x00718280`, cast to `NpcBase` succeeds |
| any other string | none | `DefaultChecker` `0x00FD5A08`, built by `0x0071B2A0` -> `0x00718980`, which copies the first dword of `[P+0x04]` to checker `+4` and the string to checker `+8` | `0x00718A00`, `0x00CC7210` on checker `+4` with the control and the stored string |

`0x00CC7210` resolves the control's registry entry through `0x00CD7A30` and
passes it with the string to `0x00CD8100` (`0x00CC7210..0x00CC722D`). That
routine is not traced here.

`0x0078C620` then runs with P and the holder (`0x006E7D2B..0x006E7D31`).

1. `0x00CC88D0` on `[P+0x04]` fills a vector of control pointers through
   `0x00CDAD20`, which copies the vector that `0x00D0A470` returns for the
   engine member at `+0x17C` (`0x0078C689..0x0078C691`,
   `0x00CDAD59..0x00CDAD6D`).
2. For each element it requires `0x00CC72A0` to return true, `0x00CC7310` to
   return false and slot 1 of the checker at holder `+4` to return true
   (`0x0078C706..0x0078C751`). `0x00CC72A0` returns byte `+0x7D` of the
   control's registry entry, the byte that
   [actor instantiation](../actor/actor-instantiation-and-self-player.md)
   records.
3. It reads a string for the control through `0x00CC7520`, which takes it
   from `+0x50` of the registry entry (`0x00CC7531..0x00CC7539`). A string of
   at least 7 characters whose first 7 equal `__debug` (`0x00FE04A8`) is
   dropped (`0x0078C75E..0x0078C79B`). INFERRED from the literal: the string
   is the control's name.
4. The surviving pointer is appended to a local vector (`0x0078C7A8..0x0078C7AD`).

After the loop it appends the element count as a tag 0 cell through
`0x00584F70` and then each kept control through `0x00748B30`, in vector order
(`0x0078C7D6..0x0078C873`). `0x00748B30` builds a tag 4 cell, as the
[LuaControl list userdata](luacontrol-list-userdata.md#native-that-returns-it)
page records.

The entry 10 operator is `StackOperator<LuaControlArray>`, vtable
`0x0110E0C8`, whose slot 2 is `0x00CFA1D0`. That converter calls `0x00CF33A0`, recorded on other pages as the nil push,
for a tag 6 first cell and throws `bad cast` (`0x00F91C08`) for any other nonzero
tag (`0x00CFA253..0x00CFA29B`). For a tag 0 cell it reads the count, calls
`0x00CF3280` with it, and for each index below the count requires tag 4 on the
next cell, pushes the index plus 1 as a number, resolves the object and calls
`0x00CF3400` (`0x00CFA2A0..0x00CFA35B`). A cell with another tag throws
`bad cast` (`0x00CFA2FC..0x00CFA300`, `0x00CFA3D6`).

INFERRED. Lua receives one table whose keys 1 through count hold the kept
controls in vector order. The
[Metatable](luacontrol-list-userdata.md#metatable) section of the LuaControl
list userdata page records `0x00CF3280` as a createtable push and
`0x00CF3400` as a rawset at a stack index. Here `0x00CF3280` receives the
count and 0, and `0x00CF3400` receives the `0x00CF34C0` result taken right
after that push (`0x00CFA2B1..0x00CFA2CA`, `0x00CFA34B..0x00CFA352`).

The receiver is not read. The functors of the previous section are not
involved, and no enmity field is read.

## Open

- The set of actors the walk can visit is not bounded here. Insertion into
  and removal from the `+0x4E4` tree are recorded on the
  [Cut actor-class appearance requests](../resource/cut-actor-class-update.md#zero-class-appearance-source)
  and [State-ID transition helper](../net/state-id-transition-helper.md#clearing-removal-and-source-selection)
  pages. Which actor kinds reach the insertion, and whether every inserted
  actor resolves through `0x00CC7A50` to a `LuaControl`, is UNPROVED.
- `0x004D73A0` has six rel32 callers. The three outside the walker and its
  two neighbours, at `0x00563779`, `0x005650AF` and `0x005777E5`, are not
  traced here.
- UNPROVED: that the container `0x004DB3A4` looks up at displacement `+0x4E4`
  belongs to the same object as the walker's R.
- UNPROVED: the meaning of the byte at `ActorBase+0x5C` that every functor
  requires. The battle log page records the same gate without a meaning.
- UNPROVED: the vector order that `0x00D0A470` returns, and therefore the
  order of the `_getAllCharacter` result.
- UNPROVED: what Lua sees when `_haveEnmityCharacters` runs on a `PlayerBase`
  that is not `MyPlayer`. The `RET 4` body appends no cell while the return
  descriptor declares one bool.
- UNPROVED: any script caller of `_isEnmity`. The script index has no key for
  it.
- UNPROVED: the meaning of indicator values other than `0xFFFF`. `_isEnmity`
  and `s_HasEnmityCharaIterate` treat 0 as present, while the target-bar
  helper treats 0 as level 0.
- The record at `CharaBase+0x60`, the dword `s_CharaIterate` compares and the
  `0x1389` read of `0x00CC7B90` are not traced.
- `0x00CD8100`, the `DefaultChecker` test, and `0x00CC7310` are not traced.
- No client ran. Whether a server clears the indicator before an `NpcBase`
  leaves the map is not observable statically. The stores of the word that
  the battle log page's sweep records are the constructor default and the
  `0x0195` apply routine.
- `_getTargetCharacter` (`0x006FD990`) does not call the walker. Its body is
  not traced here.
