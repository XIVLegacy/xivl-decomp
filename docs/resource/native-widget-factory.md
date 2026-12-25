# Native widget factory, kind table and UICommands dispatch

The pinned `ffxivgame.exe` builds C++ widget objects through one factory, and
each constructor names one form literal. The per-kind rows are in
[`native_widget_factory_kinds.json`](https://github.com/XIVLegacy/xivl-client-structs/blob/main/manifests/native_widget_factory_kinds.json).
This page records how a kind is chosen, how a widget receives a UICommand and
what is not established. The executable is pinned by SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. The observations come from Ghidra 12.1.4 through ghidra-cli
cross-references, disassembly and PE section reads.

## Form tree is a property of the kind

The factory `0x0066DD00` switches on a kind through 61 arms. Each arm requests a
fixed object size from `0x009D1B35` and calls one constructor, and each
constructor pushes one NUL-terminated form literal. STATIC. No arm and no
constructor tests a flag, a setting or a pad state to choose between the
`\widget\` and the `\widget_c\` form. Of the 61 kinds, 47 name a `\widget_c\`
form and 14 name a `\widget\` form. The 47 `widget_c` kinds cover 46 distinct
forms, because `PartyManagerWidget.form` is named by both kind `0x2F` and kind
`0x43`. The 14 `widget\` kinds are `0x00`, `0x01`, `0x03` through `0x09`,
`0x0A`, `0x0B`, `0x0C`, `0x34` and `0x37`, and kinds `0x04`, `0x34` and `0x37`
share the `DefaultAskWidget` constructor `0x00529A80`. The constructor and
literal of every kind are in the manifest.

The tree a native widget loads is therefore fixed by which kind a creator
passes. The open question moves from the factory to the creators.

## Creators

Three functions call the factory. STATIC.

| Function | Kind | Callers |
|---|---|---|
| `0x0066ED80` | the constant `1` (`ItemSearchWidget`, a `\widget\` form), stored at host `+0xC8` | `0x0075BB30`, reached from the `_waitForItemSearchWidget` callback `0x006E1B90` (`xivl-client-structs:docs/desktop-state-native-contract.md`) |
| `0x0066ECA0` | the kind argument | direct callers listed below |
| `0x0066ECF0` | the constant `0x3C` (`MainMenuWidget`, a `\widget_c\` form), stored at host `+0x1B4` | none, see [Kind 0x3C creator](#kind-0x3c-creator) |

`0x0066ECA0` stores the new object in the slot table at host `+0xC4 + 4 * kind`
and ORs the global mask at `0x00F9D07C` into object `+0x224`. Its callers are of
three shapes.

1. Per-class handlers that pass a constant kind (among them `0x0F`, `0x10`, `0x1B`, `0x04`,
   `0x33`, `0x37`, `0x42`, `0x53`, `0x52`, `0x15`, `0x38`, `0x5B`) after
   comparing the incoming button against a stored button field. These are the
   `Operate` slot of a native widget class, described below.
2. The wrapper `0x004F52A0`, which has callers that pass `0x36`, `0x39`, `0x3A`,
   `0x48` and `0x5A`, and the dynamic caller `0x004FB270`.
3. The `_progFunc` operation 0 callback `0x0059F680`
   (`xivl-client-structs:docs/progfunc-native-call-contract.md`, Callback),
   which passes a kind read from a script argument.

The one recorded Lua call site of `_progFunc` is in `global_u` line 268
(`xivl-client-scripts:lua/napi_index.json`, `_progFunc`), and operations 0 and 1
have no recorded Lua call site. So the only creator of a native root widget
that is reachable from script has no recorded caller. The creators in shapes 1
and 2 are themselves native widgets, which are children of a root.

### MainMenu table

The `Selection` slot `+0x38` of the `MainMenuWidget` vtable `0x00F9EF0C` is
`0x0051AC50` (cell `0x00F9EF44`, vtable stored by the constructor `0x0052AF50`
at `0x0052AFB0`). When the source is the list control at `+0x33C` it opens a
child by indexing the table at `0x00F9AB12` with stride 8, using the selection
index as the row.
Each row is four signed 16-bit words, the kind, a text id, zero and the row
index. STATIC. The rows are:

| Row | Kind | Text id |
|---:|---:|---:|
| 0 | `0x51` | 2128 |
| 1 | `0x28` | 2129 |
| 2 | `0x02` | 2102 |
| 3 | `0x14` | 2115 |
| 4 | `0x2D` | 2103 |
| 5 | `0x67` | 2104 |
| 6 | `0x45` | 2109 |
| 7 | `0x19` | 2107 |
| 8 | `0x69` | 2113 |
| 9 | `0x4D` | 2114 |
| 10 | `0x3D` | 2106 |
| 11 | `0x40` | 2124 |
| 12 | `0x5C` | 2111 |
| 13 | -1 | 2112 |
| 14 | `0x54` | 2105 |
| 15 | `0x1E` | 2108 |
| 16 | -1 | 2110 |

A row with kind -1 creates nothing. Rows 1 and 2 are kinds `0x28`
and `0x02`, the `EquipWidget` and `ActionEquipWidget` carriers of the DragDrop
templates in
[the drag and drop pipeline](../input/sqwt-drag-drop-pipeline.md#boundary).
This is the creator that page reports as not located.

## Kind 0x3C creator

`0x0066ECF0` is the only code that passes `0x3C` to the factory. It calls the
factory with the constant, runs the same base constructor `0x004FFCF0` as the
other creators with parent kind 0, stores the object at host `+0x1B4`
(`0xC4 + 4 * 0x3C`) and ORs the mask at `0x00F9D07C` into object `+0x224`.
It is the same shape as `0x0066ED80`. STATIC.

Nothing references `0x0066ECF0`. A scan of the whole `.text` section for
`rel32` `call` and `jmp` operands finds no site that targets it, and a scan of
the whole file for its 32-bit little-endian value finds no data reference, so
no vtable cell, table row or pushed address names it. The neighbour
`0x0066ED20`, which dispatches slot `+0x7C` of the object at host `+0xCC`, has
no reference either. The one caller of `0x0066ED80` is the thunk `0x0075BB30`
(`mov ecx, [ecx]`, the host getter `0x004D7380`, `jmp 0x0066ED80`), and no
sibling thunk jumps to `0x0066ECF0`. STATIC for the absence of direct
references. Indirect transfers through a computed register are not covered.

No other path passes `0x3C`. The direct callers of `0x0066ECA0` and of the
wrapper `0x004F52A0` and the child opener `0x004FD7F0` push constant kinds, and
none of them is `0x3C`. The MainMenu table rows above hold `0x3D` in row 10 and
no `0x3C`. The `_progFunc` operation 0 callback `0x0059F680` passes a script
integer. STATIC.

The constants pushed by the callers of `0x0066ECA0` are: `0x04`, `0x0F`, `0x10`,
`0x11`, `0x15`, `0x1A`, `0x1B`, `0x1C`, `0x1D`, `0x2A`, `0x30`, `0x33`, `0x37`,
`0x38`, `0x42`, `0x52`, `0x53`, `0x5B`, the parent-qualified `0x09`, `0x0A`
(parent 1) and `0x0B`, `0x0C` (parent 9) through the caller-cleaned `0x004D7380`
return, the wrapper constants `0x34`, `0x35`, `0x36`, `0x39`, `0x3A`, `0x48`,
`0x5A`, `0x66`, `0x73`, the child opener constants `0x43`, `0x46`, `0x47`,
`0x48`, and the table kinds. Of the 61 kinds, 11 have no constant or table
creator at all: `0x00`, `0x03`, `0x05`, `0x06`, `0x07`, `0x08`, `0x12`, `0x2C`,
`0x2F`, `0x49` and `0x3C`. The first 10 are reachable only through the script
operation, and `0x3C` also through the unreferenced `0x0066ECF0`. Each creator
of a constant kind runs inside a class handler, so the object it opens is a
child of a live native widget. The one native widget created outside a native
parent with a reachable caller is kind 1.

### `_progFunc` operation 0 callers

The decoded corpus of 2671 client Lua scripts contains one `_progFunc` token,
in the `_getLanguage` inline wrapper of `global_u`, which loads the global and
calls it with the literal `3` (OBSERVED, a local decoded corpus that is not
tracked, line 268 of the recorded call site in
`xivl-client-scripts:lua/napi_index.json`, `_progFunc`, `callsiteCount` 1).
That is operation 3, the language getter. No script passes operation 0 or 1,
and no script reads the name through another global or builds it from a
string, because the corpus has no `_G[...]` index and its one `loadstring` use is in
the debug input command. The native side reaches `0x0059F680` only through
the registered callback `0x0075CE70`, whose call is at `0x0075CE82`. So no client script creates a native root widget, and the
creator of kind `0x3C` does not run in the 1.23b client.

## UICommands

`0x00F141A0` registers the names with ids in this order, and the id is the
second argument of `0x00928D90` at each site. STATIC.

| Id | Name | Id | Name |
|---:|---|---:|---|
| 0 | `UICommands.Dummy` | 8 | `UICommands.LeaveMouseFocus` |
| 1 | `UICommands.Operate` | 9 | `UICommands.EnterKeyboardFocus` |
| 2 | `UICommands.Cancel` | 10 | `UICommands.LeaveKeyboardFocus` |
| 3 | `UICommands.Close` | 11 | `UICommands.EnterSelectorMouseFocus` |
| 4 | `UICommands.Selection` | 12 | `UICommands.EnterSelectorKeyboardFocus` |
| 5 | `UICommands.SelectionChanged` | 13 | `UICommands.Function1` |
| 6 | `UICommands.SelectionChangedOnce` | 14 | `UICommands.Function2` |
| 7 | `UICommands.EnterMouseFocus` | 15 | `UICommands.Dropped` |

The 16 names are not 46 handlers. The 46 is the count of distinct `widget_c`
form literals. The handler table is a virtual table of each native widget class.
The shared dispatcher `0x004FFF30` is slot index 2 (`+0x08`) of the class vtables
and has 63 data references. It takes the command id, the source element, the
event and an argument record, and calls a class slot. STATIC.

| Id | Class slot | Extra |
|---:|---:|---|
| 1 | `+0x2C` | |
| 2 | `+0x30` | |
| 3 | `+0x34` | |
| 4 | `+0x38` | third argument is the int at source `+0x480`, skipped when negative |
| 5, 6 | `+0x3C` | same index at source `+0x480` |
| 7 | `+0x40` | |
| 8 | `+0x44` | |
| 9 | `+0x48` | |
| 10 | `+0x4C` | |
| 11 | `+0x58` | third argument is the int at source `+0x490`, skipped when negative |
| 12 | `+0x5C` | third argument is the int at source `+0x498`, skipped when negative |
| 13 | `+0x64` | |
| 14 | `+0x68` | |
| 15 | `+0x6C` | three values from the argument record at `+0x1C`, `+0x20` and `+0x24` |
| 16, 17 | `+0x70`, `+0x74` | no `UICommands` name literal carries these ids |
| other | `+0x78` | returns the slot result |

Id 0 reaches the default slot. When the byte at object `+0x22C` is nonzero, ids 1
through 17 return 1 without a call. The wrapper
`0x004F52A0` and the handlers of shape 1 each increment that byte after a child
opens. The form-ready callback `0x00506670` subtracts 1 again and makes the child
modal (`0x00506706..0x00506732`), so the byte blocks the first 17 ids only while
the child form loads. The
[shared life cycle](../script/native-social-and-support-widgets.md#shared-life-cycle)
owns this rule and the second decrement in the unlink `0x004FFD70`, which tests
the parent's own flag.

The base `ConfigWidget` vtable at `0x00F9E1BC` shows the layout. Slot `+0x08` is
`0x004FFF30`, slots `+0x14` through `+0x28` are the shared target `0x006CE2E0`,
and slot `+0x2C` is `0x00508780`, the `Operate` handler that opens `0x1C`,
`0x1A`, `0x5A`, `0x3A` and `0x39` and falls into a loop over buttons at
`+0x230`. Each class overrides the slots it uses, so a handler table per class
is the set of overridden cells in that class vtable. The cells of all 61 classes
are not listed here.

## Not established

- Whether any server-sent or data-driven state reaches `0x0066ECF0`. No
  static reference exists, so only an indirect transfer would.
- The Lua name to native kind relation. `desktopWidget:openMainMenuRootWidget`
  takes a name string (`xivl-decomp:docs/input/log-setting-opener-press-links.md`)
  and its native target was not traced to this factory.
- The kind `0x5A` case. The factory has an arm for `0x5A` that builds
  `UserMacroEditWidget.form`, and kind `0x54` builds `SupportDeskWidget.form`.
- No live retail session was observed.

## Reproduction

Scan `.text` for `E8` and `E9` operands that resolve to `0x0066ECF0`, and the
file for its 32-bit value. Read the `.text` bytes at `0x0066ECF0` to see the
constant `0x3C`. Grep the decoded Lua corpus for `_progFunc`. Run
`x-ref to 0x0066DD00`, `x-ref to 0x0066ECA0` and `x-ref to 0x004F52A0`, then
decompile the creators. Read the table at `0x00F9AB12` from the PE. Disassemble
`0x00F141A0` and match the pushed id before each call of `0x00928D90`.
