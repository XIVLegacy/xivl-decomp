# DesktopWidget container and WidgetBase natives

Five `DesktopWidget` natives and two `WidgetBase` natives, with the route that
turns a pending widget container record into a widget and the route that
destroys one. The page gives the arguments, the checks, the returns, the
effects and the failure arms as rules.

Everything here is a static reading. Nothing was observed in a running client.

## Input and method

The input is retail `ffxivgame.exe`, version 2012.09.19.0001, 15996808 bytes,
image base `0x00400000`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`. Addresses
are virtual addresses. Python Capstone produced x86-32 linear listings and
`pefile` located the sections. Vtable slots were read from the image and
compared with `config/ffxivgame.vtable_slots.jsonl`. Statements about direct
callers come from a search for relative calls and raw pointers, so an indirect
caller is not excluded. Facts are `STATIC` unless a line says `INFERRED`.

## Vocabulary

| Term | Meaning |
|---|---|
| Container `C` | The `WidgetContainer` at offset `+0x114` of the object `Y`. `0x00CC7510` returns a cell. Its dword is `X`, and `Y` is the dword at `X+4` (`0x006FE508..0x006FE512`) |
| Entry | 8 bytes in a vector with its begin at `C+0x0C` and its end at `C+0x10`. Identity dword at `+0x00`, state byte at `+0x04` |
| Empty identity | The dword at `0x0130C778`, image value `0xE0000000` |
| Pending map | Map at `C+0x18`, keyed by the resource name |
| Dirty byte | `C+0x24` |
| Form | The `FormElement` that belongs to a widget identity, found by `0x004D9910` |
| Invalid-parameter route | `0x009D22B4`, see [failure routes](native-argument-failure-routes.md#0x009d22b4) |
| Type error | `0x00CCA730`, see [typed cell readers](native-argument-failure-routes.md#typed-cell-readers-and-0x00cca730) |

`xivl-client-structs:docs/desktop-state-native-contract.md` records the other
five container natives, `_createWidgetInWidgetContainer`,
`_isExistWidgetInWidgetContainer`, `_isCreatingWidgetInWidgetContainer`,
`_getWidgetFromWidgetContainer` and `_deleteCreatingWidgetInWidgetContainer`,
and the per-frame pass over the entries.

## Registration

`0x00757EA0` is the `DesktopWidget` switchboard and `0x00754A60` is the
`WidgetBase` switchboard. Each registrar has one direct caller, in the
switchboard of its class. The callback column gives the function and the site
that loads its pointer.

| Native | Class | Registrar, caller | Callback, load | Name literal, push |
|---|---|---|---|---|
| `_reserveWidgetContainer` | `DesktopWidget` | `0x0073A980`, `0x007581B0` | `0x006E5820`, `0x0073A9B7` | `0x00FD71D0`, `0x0073AA69` |
| `_getWidgetContainerSize` | `DesktopWidget` | `0x00752210`, `0x007581C5` | `0x006FE500`, `0x00752247` | `0x00FD81C8`, `0x007522F9` |
| `_setLockonCursorImage` | `DesktopWidget` | `0x00739F00`, `0x0075804B` | `0x006E5540`, `0x00739F37` | `0x00FD7124`, `0x00739FE9` |
| `_clearLogPool` | `DesktopWidget` | `0x00739090`, `0x00757EE6` | `0x006E1AD0`, `0x007390C7` | `0x00FD7014`, `0x00739179` |
| `_getCharacterByDisplayNameForTextCommand` | `DesktopWidget` | `0x007514F0`, `0x00757FCD` | `0x006FDAA0`, `0x00751527` | `0x00FD80D0`, `0x007515D9` |
| `_removeItem` | `WidgetBase` | `0x007384C0`, `0x00754B0F` | `0x006EBD90`, `0x007384F7` | `0x00FD6F74`, `0x007385A9` |
| `_setParentWidget` | `WidgetBase` | `0x00738A00`, `0x00754B78` | `0x006E6A40`, `0x00738A37` | `0x00FD6FCC`, `0x00738AE9` |

| Native | Argument | Return | Yields |
|---|---|---|---|
| `_reserveWidgetContainer` | `int` | none | no |
| `_getWidgetContainerSize` | none | `int` | no |
| `_setLockonCursorImage` | `int` | none | no |
| `_clearLogPool` | none | none | no |
| `_getCharacterByDisplayNameForTextCommand` | `Utf8String` | `LuaControl*` or nil | no |
| `_removeItem` | `Utf8String` | none | no |
| `_setParentWidget` | `LuaControl*` | none | no |

A callback that reads an argument first tests that the cell vector is not empty
and takes the invalid-parameter route when it is. A cell of the wrong type
takes the type error.

## Container size

The constructor `0x007731C0` fills the vector with 32 entries (`0x00773223`,
fill routine `0x007843B0`). Each starts with the empty identity and state byte
0 (`0x00776870`). The dirty byte starts at 0 (`0x00773245`). The one direct
caller, `0x007734D3`, stores the object at `Y+0x114` (`0x007734E1`). The
container therefore has 32 slots before any script call.

### `_getWidgetContainerSize`

The callback returns `(end - begin) / 8` (`0x006FE518..0x006FE52B`), or 0 when
the begin pointer is null (`0x006FE51E..0x006FE522`). This is the number of
slots. It counts empty slots, and it does not look at an identity or at a state
byte.

### `_reserveWidgetContainer`

The callback passes the integer `N` unchanged to `0x0076A870`
(`0x006E584E..0x006E586B`). It does not subtract 1 and does not test a range.
`0x0076A870` builds one default entry and calls the vector resize `0x00783D40`
(`0x0076A8B6`). The compare is unsigned (`0x00783D86`).

| Case | Effect |
|---|---|
| `N` above the count | Appends default entries up to `N` (`0x00783DAE`). Existing entries keep their content |
| `N` equal to the count | None (`0x00783DC5`) |
| `N` below the count | Erases the entries from index `N` to the end (`0x00783DFE`) |
| `N` equal to 0 | Erases every entry |
| Negative `N` | Read as a large unsigned count, so it takes the append arm. No length test stops it, see below |

The native sets the size. It is not a capacity hint, and it can shrink.

The insert `0x008A1680` compares the number of added entries with `0xFFFFFFFF`
minus the count (`0x008A16ED..0x008A16F4`). The added number is `N` minus the
count, so it never exceeds that limit and the length error `0x006D20B0` is not
reached from this native. The new block size is the entry capacity times 8 in
32 bits (`0x008A1756..0x008A1764`), which wraps for a large `N`. The outcome
was not run.

A shrink only drops the entries. It does not destroy the widgets they named,
cancel a pending record or set the dirty byte. A pending record keeps its slot
number. When its load ends and the slot is at or above the new count, the
completion takes the invalid-parameter route (`0x007738F2`, or `0x007737F0` for
a cancelled record), and so does the failure handler (`0x0077302F`).

## From a pending record to a widget

`C` has the RTTI class `Application::Lua::Script::Client::WidgetContainer` and
the vtable `0x00FE0488`.

| Slot | Target | Role |
|---|---|---|
| 0 | `0x0078A970` | Deleting destructor |
| 1 | `0x00773760` | Load completed |
| 2 | `0x00772FE0` | Load failed |

### Request

`_createWidgetInWidgetContainer` is the one direct caller of `0x00775DD0`
(`0x0070958D`). The routine takes a zero-based slot, a name and the remaining
argument cells.

1. The key is the literal `/Widget/` (`0x00FDF6E0`) followed by the name
   (`0x00775E21..0x00775E48`).
2. The class name is the text after the last `/` of the name, or the whole name
   when it has no `/` (`0x00775E7D..0x00775EF1`).
3. `0x0078B750` returns the pending record of that key and inserts one only
   when the key is absent (`0x0078B796..0x0078B7DE`).
4. The routine overwrites the record in both cases (`0x00775F57..0x00775F7D`).
5. It tests the slot against the count, with the invalid-parameter route on
   failure (`0x00775F80..0x00775F93`). The record is already in the map then.
6. It sets the entry state byte to 1 and leaves the entry identity as it was
   (`0x00775FA7`).
7. It calls `0x00CC76F0` with the key and with `C` as the listener
   (`0x00775F9B..0x00775FAC`).

| Record offset | Map node offset | Content |
|---|---|---|
| `+0x00` | `+0x60` | Class name |
| `+0x54` | `+0xB4` | Argument cells |
| `+0x64` | `+0xC4` | Zero-based slot |
| `+0x68` | `+0xC8` | Cancelled byte. A new record starts at 0 (`0x00789E61`) |

`0x00CC76F0` is the deferred require route. The
[class require table](work-nesting-arrays.md#class-require) gives the load
outcomes that call listener slot `+4` or `+8`.

A second request for the same name while the first is pending replaces the
class name, the cells, the slot and the cancelled byte of the one record. The
state byte of the first slot stays 1.

### Load failed

`0x00772FE0` finds the record by key, sets the state byte of its slot to 0
(`0x00773046`) and erases the record. It does not write the entry identity. A
missing record takes the invalid-parameter route.

### Load completed

`0x00773760` finds the record by key. A missing record takes the
invalid-parameter route.

When the cancelled byte is set, the routine erases the record, stores the empty
identity and state byte 0 in the entry (`0x007737FA..0x00773805`) and creates
nothing. Otherwise it runs these steps.

1. Copy the argument cells (`0x00773884`).
2. Call `0x00CC7A20` with the script context at `C+4` and the class name
   (`0x00773889..0x0077388F`). The result is the native control of the class
   record, the class prototype, or 0 when the engine has no such class.
3. Call `0x006DBE00` on the prototype (`0x007738B5`). It jumps to virtual slot
   27, offset `+0x6C`, with the context, the string global `0x01377E78` as the
   instance name, the class name, the cells and a zero word. That global is not
   empty. Its static initializer builds it from the literal `__lge_anonymous`
   (`0x00F2CEC6..0x00F2CED0`).
4. Take the identity of the returned control with `0x00CC73B0` (`0x007738D2`).
5. Test the slot against the current count, with the invalid-parameter route on
   failure (`0x007738DE..0x007738F4`).
6. Store the identity in the entry (`0x007738FE`).
7. Erase the record (`0x00773921`) and set the dirty byte (`0x00773926`).

The state byte is still 1 after step 7. The per-frame pass `0x00764FD0` clears
it when the control is ready and then raises
`_onCreatedWidgetInWidgetContainer`.

Neither the prototype nor the created control is tested for null. A chunk that
loads and does not define the class makes `0x006DBE00` read a null control.
That outcome was not run.

### Virtual slot 27

`0x006E3920` is slot 27 for a `WidgetBase` prototype. `DesktopWidget` holds
`0x0060CFC0`, which returns 0 (cell `0x00FD5BF8`).

1. Ask slot 20 (`+0x50`) for the element type. `0x005F5F70` returns `0x1A`,
   the `FormElement` type.
2. Call `0x0075BE10` with the type (`0x006E3966`). It allocates an identity and
   builds the empty form element under it. The identity is a pool index plus
   `0xC1000000`, or `0xC0000000` when the pool is full (`0x004D7C10`).
3. Call `0x0078BBB0` with the instance name, the class name, the identity and
   the cells (`0x006E39AA`). It creates the instance and then hands the cells
   to `_onInit` (`0x00FE04F0`). `0x00CC7800` can refuse the creation and return
   0, and the result is not tested.
4. Call `0x0075BE30` to bind the control to the form element (`0x006E39C7`).
5. Return the control.

The instance name is always `__lge_anonymous` on this route. The creation core
compares the name with the same global (`0x00CDCCF7..0x00CDCD05`) and on a match
builds a name that starts with `_anonymous` (`0x00CDCD07..0x00CDCD36`,
`0x00CDC9B1`).

The `_onInit` call of step 3 comes before the binding of step 4 and before the
container stores the identity. The first run of `_onInit` therefore starts while
`_getWidgetFromWidgetContainer` cannot yet return the new widget.
`xivl-client-structs:docs/create-actor-native-contract.md` records the creation
core, its refusals and the ready byte.

## Destroying a container widget

`0x006DBE20` is not part of the creation route. It is the destroy forwarder. It
takes a widget control as receiver, with the script context, the address of the
identity and a word pointer. It has two direct callers.

| Caller | Route |
|---|---|
| `0x0076525B` | `0x00765150`, the worker of `_deleteCreatingWidgetInWidgetContainer`, for an entry that holds an identity |
| `0x0076B607` | `0x0076B580`, a loop that destroys every identity of a copied list (`0x0076B5AC`) |

The first caller does not test the control for null. An identity that no longer
resolves would reach the forwarder with a null receiver.

`0x006DBE20` makes two calls in this order.

1. `0x00CC7370` on the script engine (`0x006DBE2B`), which enters
   `0x00CDAEB0`. A widget instance has the category word at `0x0130D4FC`, so it
   skips the permission branch and is destroyed. The engine calls control slot
   5 first, then removes the record and stores the empty identity in it
   (`0x00CDAFAD..0x00CDAFB5`).
2. Control slot 28, offset `+0x70` (`0x006DBE38..0x006DBE42`). `WidgetBase`
   holds `0x006E3A00`. `DesktopWidget` holds the empty `0x00A72A20`
   (cell `0x00FD5BFC`).

`WidgetBase` slot 5 is `0x006F6900`. It raises `_onFinalize` (`0x00FD44D0`)
with no arguments when the control record byte `+0x80` is set. That byte is set
when the instance initialization ends (`0x00CE1E54`, `0x00CE26C6`). A widget
destroyed before that gets no `_onFinalize`.

Slot 28 `0x006E3A00` releases the native side.

1. `0x007652D0` clears every container entry with that identity to the empty
   identity and state byte 0 (`0x006E3A1B`).
2. `0x0075B770` asks whether the form has a loaded root, record key 0
   (`0x006E3A2E`).
   The form lookup result is not tested for null here
   (`0x0075B779..0x0075B788`), so an element that is already gone would fault.
3. When it has, `0x0075BEC0` deletes the form element now (`0x006E3A44`).
4. When it has not, `0x0076A8E0` adds the identity once to the list at
   `Y+0x100` (`0x006E3A55`).

`0x00765340` drains that list. It runs each frame at `0x00578A49`, before the
container pass at `0x00578A6C`. For each identity it tests the same loaded root.
A loaded form is deleted and leaves the list (`0x007653B8..0x007653E8`). A form
that has no loaded root stays for a later frame (`0x007653F4..0x00765400`). The
form lookup is not tested for null before that test
(`0x007653A6..0x007653AF`).

So a widget that is deleted while its form loads loses its script object at
once and its native form element after the load ends. INFERRED: when the load
never gives a root, this list never deletes the form element.

## `_setLockonCursorImage`

The callback passes the image number unchanged to `0x0075F2E0`. That routine
checks the current cursor index, `TargetElement+0xB8`, against the cursor
vector at `+0xA8`, with the invalid-parameter route on failure
(`0x0075F2EB..0x0075F30A`). It then calls `0x00562410`.

`0x00562410` does not use the cursor. It calls the image setter `0x00561F10` on
the two objects in the globals `0x0133728C` and `0x01337290`
(`0x00562410..0x00562428`), with no null test. The cursor constructor builds
that pair once for all cursors (`0x00564CE7..0x00564D46`). These rules follow.

- The lock-on image is one value for the client. It is not a value per cursor.
- A missing current cursor makes the call fail even though the cursor is not
  used.
- `_setTargetCursorImage` writes the image of one cursor through `0x005623E0`.
  This native does not change that value.

The setter keeps the image at `+0x9C`, which starts at -1 (`0x0055E99A`).

| Image | Effect on the lock-on pair |
|---|---|
| Equal to the stored image | None |
| 0 | Uses the stored image again (`0x00561F54..0x00561F58`), so a stored 1 submits its command again |
| 1 | Submits `RaptureCommands.DisplayLockonImage` (`0x005621F8`, literal `0x00FA3804`), then stores the image |
| Any other value | Stores the image and refreshes. No command is submitted |

The stored write is `0x00562242` and the refresh is `0x00562248`. The
[image arms](../resource/target-cursor-visual-source.md#image-arms-and-installed-pieces)
give the setter in full.

## `_clearLogPool`

The native takes no argument and returns nothing. Its effect is recorded in
[Pool clear](../resource/logcontrol-pool-feed.md#pool-clear).

## `_getCharacterByDisplayNameForTextCommand`

The native returns the nearest character with the given display name inside the
targetable distance, or nil. The callback visits the client actor map with
`0x00764150` (`0x006FDB90`) and the visitor vtable `0x00FD5370`, whose slot 1 is
`0x00719020`. The visitor always asks for the next actor (`0x00719124`).

An actor is a candidate when all of these hold.

1. Its identity resolves to a `CharaBase` control (`0x00719086..0x00719098`).
2. The control byte `+0x5C` is not 0 (`0x0071909A`).
3. The byte `+0x59` of the record at control `+0x60` is not 0 (`0x007190A3`).
   The record pointer is not tested for null.
4. The display name at record `+4` equals the argument (`0x007190B0`). The
   compare is exact in length and bytes, so it is case sensitive.
5. The distance is below the maximum (`0x007190F4`).
6. The distance is below the best distance so far (`0x00719105`).

Both compares are strict. The distance is the three-axis length between the
candidate position and the local character position, in world units. The best
distance starts at 9999.0 (`0x00FD5368`). The nearest candidate wins, and the
first one in map order wins a tie. The local character is not excluded, and its
distance is 0.

The maximum is the float at `DesktopWidget+0x74` (`0x006FDB63`).

- The constructor sets it to 0.0 (`0x006E06A1`), and with 0.0 no character
  passes rule 5. The native returns nil until a script sets a distance.
- `_setTargetableDistance` stores its distance there (`0x006E52B5`) before it
  uses its cursor index. The last call wins for every cursor.

The callback resolves the local position before the walk (`0x006FDB4A`).
`0x0075C230` does not test the local character for null
(`0x0075C23B..0x0075C24B`), so a call without one would fault. That outcome was
not run.

`_setTargetCharacterByDisplayName` uses another visitor, `0x00718F40`. That one
takes the first name match and has no distance rule.

## `_removeItem`

The callback finds the form of the receiver through `0x0075B930` and calls
`0x0053A630` on it with the name. The form is not tested for null
(`0x0075B939..0x0075B945`). The name must be a key of the form map at `+0xEC`,
the map that also resolves a
[property scope name](../resource/sqwt-script-property-bridge.md#names). Load
completion and `_addItem` fill it. Any other name is ignored
(`0x0053A64B..0x0053A66D`), and that includes an element of the form that is
not a key of the map. For a key, the routine looks up the element of that name
in the loaded piece, hands it to `0x0093CC70` and erases the key. The effects
on the name maps and the cache are in
[Fill and clear](../resource/sqwt-name-lookup-cache.md#fill-and-clear).

The callback reads no inventory item and no container slot.

## `_setParentWidget`

The receiver is the child and the argument is the parent widget.
`0x0071C190` reads the argument. A nil, another cell type or a control that is
not a `WidgetBase` takes the type error. The callback takes the parent identity
and calls `0x0075BA70` (`0x006E6AE8`), which finds the form of the child and
calls `0x005393B0` on it. The form of the child is not tested for null.

`0x005393B0` applies these rules in order.

1. Return when the child form has no loaded root, record key 0 (`0x005393C0`).
2. Return when the form map `0x013369CC` has no form for the parent identity
   (`0x00539402`).
3. Return when the parent form has no loaded root (`0x00539423`).
4. When both roots hold a window at record `+0x2C`, set `Owner` of the child
   window to the parent window (`0x00539428..0x00539437`).
5. Read `Owner` of the child window at `+0x3A8` (`0x0053943C`). Return when it
   is null. The child window is not tested for null here.
6. Find the form that contains the owner with `0x005358C0`. Return when there is
   none (`0x00539451`).
7. Link the child form to that form with `0x00539110`.

`0x00539110` removes the child from its old parent form (`0x00539113`), stores
the new parent at form `+0xD8` (`0x00539127`) and appends the child to the list
at parent form `+0xDC` (`0x00539131`). A child has at most one parent form.

A return at rule 1, 2, 3, 5 or 6 is silent. The script gets no result, and the
link is not retried. Both forms must be loaded before the call. The
[window owner route](../input/sqwt-pointer-route.md#standard-inventory-and-item-submenu)
shows where the shipped `_onInit` makes the call.

## Reproduction

SHA-256 of the image bytes at each address, for the byte count shown.

| Address | Bytes | SHA-256 |
|---|---:|---|
| `0x006E5820` | 86 | `fa69d070d2c099506c0ff849f49135b4f98977fa3c75225de2a5f32fc5950682` |
| `0x0076A870` | 111 | `ced3d54ba6d4f1a7abbf5efa1f7357362246e67ea78828f97fdf6a3f280b62cb` |
| `0x00783D40` | 234 | `de50506f9079d21f27c57faf1fdddc2e57a09486e1a42cb2747f296007ce1c1a` |
| `0x006FE500` | 72 | `e7f3effaea71c987dc192388b3271ff14be6208bae82c955898bee5c243e8318` |
| `0x007731C0` | 166 | `a9a026606f227f8a183dd3ffcd3e33a6679d16f56cf48a10dbb760866df3d12d` |
| `0x00775DD0` | 582 | `53e1d89ca9339bbab0381e08fbac0eee3bf077422dfe3f92e1a2c53fa7ce116b` |
| `0x00773760` | 511 | `beaa52cecf104c2bef46f00825e7af2e32d5fc7afe462538c5c8d789987e3c07` |
| `0x00772FE0` | 122 | `fd1bc21bfe1bc8300a243aa13f2b4e52548bb9aec5297e3e4182fa4ab8ad9e90` |
| `0x006E3920` | 212 | `70e6a126319cc1af087b87c17a2a58ff31cc1104fefaccda375a2517f4eebf90` |
| `0x006DBE20` | 41 | `398c8014ec32287dd7524cc730f02d2c7e50c3d09662eea35c0025ec420648d4` |
| `0x006E3A00` | 95 | `534e06362718a803001b05656e3f02e7603e8af6a85b71a38a7a9a81a8950ee7` |
| `0x00765340` | 207 | `2755baa6339797c2dddb8b603926933b4de46d5de9e713a61de104ad3555c806` |
| `0x006E5540` | 82 | `0088331ba3a9d11c568405a3352d6152973542564e1e514aa1716dbdc4ad12e0` |
| `0x0075F2E0` | 71 | `bb5bc85f5e218e131db9ca79616bf40fca69dd10a04e2f6055ff42f56e4f4971` |
| `0x00562410` | 33 | `8f502be75b2e7bbde6d78339152957cfc7fc6357cf885524836cf0a8a12ed324` |
| `0x006FDAA0` | 336 | `753ee02836d58d1eecd0ae1057286304d4cc6e7e1f57788019d71f53af542502` |
| `0x00719020` | 294 | `6dffc25c8da3c017908a0aeed99e4aeb664fac3bce8bbbca078e0a953e2dc9d9` |
| `0x006E6A40` | 194 | `6cc94c7d43b073004b358bf8afd2cb3073644a8d2b6371ec08c8d010676c4508` |
| `0x005393B0` | 193 | `83fc08a55c0570fcb8c21723c477c717d069068bbc73629913d3a26c0ef64f69` |

## Open

- How many listener calls follow two requests for one name while the first is
  pending. `0x00D0C440` queues every request without a name test
  (`0x00D0C486..0x00D0C495`). The first completion consumes the shared record.
  A second call would find no record and take the invalid-parameter route.
- The result of a completed load whose chunk does not define the class, of a
  refused instance creation, and of a delete whose identity is stale. The code
  has no null test on these arms, and none was run.
- The result of a negative or very large `_reserveWidgetContainer` count.
- The conditions that start the loop `0x0076B580`, and what fills its list. It
  has six direct callers.
- When the element that `_removeItem` hands to `0x0093CC70` is destroyed. The
  [Close section](../resource/sqwt-window-command-effects.md#close) has the
  removal itself.
- The writer of the byte at `+0x59` of the character record that the name
  search tests. `xivl-client-structs:docs/nameplate-group-native-contract.md`
  infers that it says the name is ready.
- Whether shipped scripts call the first five natives and `_removeItem`. The
  call index `xivl-client-scripts:lua/napi_index.json` lists a call site only
  for `_setParentWidget`.
