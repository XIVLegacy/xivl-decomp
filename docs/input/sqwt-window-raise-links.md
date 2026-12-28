# Sqwt Window raise links

This page closes three links that the [Window raise](sqwt-pointer-route.md#raise)
section left open. It records what the script keyboard focus native reaches,
what a Hide does to the keyboard focus within bit of a Window, and what the
modal registration and blocker raise change. It also records what holds keyboard
focus [after a hide, close or detach](#focus-after-a-hide-close-or-detach). It
then lists the links that each raise route still needs. No client ran, so no
statement here is a live observation.

## Input and method

The input is retail `ffxivgame.exe` 1.23b `2012.09.19.0001`, `15996808`
bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. All addresses are VA. The instruments were the Ghidra CLI (read
only: `disasm`, `x-ref to`, `memory read`, `function list`) and LLVM objdump
21.0.0 linear disassembly of the pinned executable. The call closures below are
a scan of `rel32` call and tail `jmp` edges over the Ghidra function bodies of
the analyzed program (94322 functions). Their counts depend on those function
boundaries. Indirect calls are not followed.

Tiers are STATIC (read from instructions, data or decoded script), MEASURED
(counted in decoded markup), INFERRED (the unproved link is named), UNPROVED (a
reading that may be incomplete) and UNKNOWN. E is a complete element and
I = E+`0xB4` is its input interface.

## Script keyboard focus route

STATIC. `_setKeyboardFocusedWidget` reaches `0x00535A00` through
`0x006FDCF0 -> 0x0075BA30`. The function resolves its argument in the map at
`0x013369CC` (lookup `0x0071D420`, end node `0x013369D0`). The node value at
`+0x10` is the form. `0x00535A5C` calls `0x00535690` on that form with key 0.
That reads the map at form `+0xD4` and returns the node value at `+0x10`, a
name scope container. The call at `0x00535A77` then takes the object at
container `+0x2C`, reads the table at its `+0xB4` and calls table slot `+0x38`
with no stack arguments. Only the container pointer is tested for null, so a
container with a zero `+0x2C` would fault at `0x00535A68`.

STATIC. Key 0 is the number of the first load that takes the increment arm.
The FormElement constructor `0x0053AF60` zeroes form `+0x94` (`0x0053AFA6`, `0x0053AFC9`). Load start
`0x005377C0` records that counter under the reader (`0x00537847`) and
increments it for every kind except 3 (`0x005378CD..0x005378DB`). Completion
`0x005387F0` passes the container and the recorded number to `0x00538760` at
`0x00538963`.

STATIC. The container constructor `0x0096E4D0` zeroes `+0x2C` (`0x0096E53C`).
The `Window` arm of the markup element dispatch stores its Window at
`+0x2C` of the container that the parent markup object holds at `+4`
(`mov [eax+0x2C], esi` at `0x0094B69A`, after the child reader call at
`0x0094B68E`). The container reaches the root markup object as `+4` through
[load scope identity](sqwt-press-focus-script-query.md#load-scope-identity).
The Window constructor `0x009246F0` stores table `0x01069F94` at E+`0xB4`
(`0x0092472A`). Cell `0x01069FCC` of that table, slot 14, is `0x0091E3E0`.
It returns with a plain `ret` at `0x0091E4FB` and takes no stack argument, so
the call at `0x00535A77` supplies its frame. Its first gates are virtual `+4`
and `+0x5C` of the receiver (`0x0091E418..0x0091E42B`).

STATIC. For a form whose first load has a `Window` root, the native therefore
requests focus on that Window with the Window as requester. That is the
[Window focus redirect](sqwt-button-local-focus-flags.md#window-focus-redirect):
success with no write when the Window already holds focus (`0x0091E442`),
otherwise a request on the remembered element, on its mode `0x0F` result, or on
the first eligible descendant.

UNKNOWN. A form whose first load has another root. The instruction scan of
stores to a `+0x2C` field through a general register in `0x00530000..0x0054FFFF`
and `0x00940000..0x009AFFFF` lists other classes, and none was matched to the
container. A computed write to the container is not excluded. A form with a
second `Window` element would leave the later one at `+0x2C`.

## Focus within bit across a Hide

STATIC. The holder of keyboard focus, `0x01357020`, has two writers, the commit
inside `0x0091E3E0` (`0x0091E75C`) and the destructor `0x0091DBD0`
(`0x0091DC8D`, null). Every other reference is a read. The Window bit E+`0x15D`
mask `0x20` is stored from `0x0091C4B0`, a walk of `+0x60` parents from that
holder, by the focus handlers of the
[Window focus refreshes](sqwt-button-local-focus-flags.md#selection-at-click-and-focus-within).
So the bit can change only through a commit or a destruction that changes the
holder or its parent chain.

STATIC. The Window handler `0x00926320` reaches the Hide arm for descriptor
`0x01357788`. Unless the log window skip applies, which the
[Anime page](../resource/sqwt-anime-property.md#window_logwidget-global) reads
as dead, it calls hide routine `0x00921F30` (`0x009266DE`) and then
`0x0092ABC0` (`0x009266E4`). `0x0092ABC0` is the popup help
[close helper](popup-help-call-sites.md#close-helper-callers). It acts when the
retained help source `0x013587C8` is nonnull. The history reorder `0x0091DEC0`,
which erases a pair and inserts it at the begin of the focus history vector
([vector operations](player-movement-command-origin.md)), has three direct call
sites. Two are the skip branches (`0x009263C5`, `0x00926699`) and the third is
the `FocusOrderToBottom` arm of `0x0092D1F0` (`0x0092D584`). The ordinary Hide
does not reach it. In the `FocusOrderToBottom` arm, when the receiver is its own window
(`0x0092D55C..0x0092D578`) and its bit E+`0x15D` mask `0x20` is set (`0x0092D589`), the arm calls
history selection `0x0091D030` (`0x0092D596`), which moves focus off that
Window. It is the one listed writer that clears the bit on purpose.

STATIC. The direct call closure of `0x00921F30` and `0x0092ABC0` holds 346
bodies. It reaches none of `0x0091E3E0`, `0x0091D030`, `0x0092E880`,
`0x00930E60`, `0x0091D9D0` and `0x0091DBD0`. No instruction in it loads or
calls table slot `+0x38` or `+0x98` through a general register. The same
closure reaches the visibility setter `0x0093C2A0`, so the visibility write
itself runs through the callback below.

STATIC. The Visibility arm of callback `0x0093B700` (ordinal 1, from
`0x0093B7E0`) writes IsVisible through `0x0093A3B0` (`0x0093B7F8`) and
VisualVisibility through `0x009404A0` (`0x0093B804`) on E only. The
VisualVisibility callback `0x0093FE00` forwards values to the render node at
E+`0xA0` and does no input work. The IsVisible callback arm (descriptor
`0x013593D8`, ordinal 7 at `0x00F22A0F`) raises PreviewIsVisibleChangedEvent
(`0x013594E4`) and IsVisibleChangedEvent (`0x01359680`) with E as the first
argument of the raise helper `0x0093DCC0` and calls primary slot 31 of E
(`0x0093BA18`). For a Window slot 31 is `0x009261E0` (cell `0x0106A138`). With
a false value it skips the recursive Show (`0x009261F1`) and the blocker raise
(`0x00926238`), stores the value byte through the pointer at E+`0x430` when it
is nonnull (`0x0092620F..0x0092621C`) and calls `0x00929EC0`.

STATIC. `0x00929EC0` calls primary slot 38 (`+0x98`) at `0x00929EF8` only when
all three of these hold. The event source (`+8`) is E. Slot 4 of the table at
E+`0xB4` returns 1, which is `0x0091C4A0`, an equality test of I with
`0x01357020`. The new value byte (`+0x1C`) is 0. Slot 38 of a Window is
`0x00930E60` (cell `0x0106A154`), which enters `0x0092E880`. The direct closure
of `0x0093B700`, `0x009261E0` and `0x00929EC0` holds 535 bodies. Its loads of
`+0x98` are `0x00929EF0` (this call) and `0x0093B8CB` (the arm for ordinal 4,
E+`0x15C` mask `0x20`). Its loads of `+0x38` are in the history selection
`0x0091D030` (`0x0091D148`, `0x0091D155`, `0x0091D18A`), the blocker raise
`0x00923190` (`0x009231DE`), the show routine (`0x00923880`) and render code
(`0x0098FC95`, reached through `0x00940260`). The first four are reached only
through the true arm of slot 31, not the false arm.

Result for a Window E hidden while a descendant D holds focus. The gate at
`0x00929EC0` fails because I is not the holder, no request is made, the holder
stays D and the bit stays set.

INFERRED. No indirect call during the Hide moves the holder. The unresolved
sites are the property engine dispatch to `0x0093B700`, the handlers of the
two IsVisible events above, handlers of the commands that the Window template
triggers run, and the `0x0092ABC0` command when E owns the help. The
[template triggers](#timing) and the [script hide](#script-side) themselves
contain no focus request.

STATIC consequence. The show routine `0x009237D0` returns at `0x009237DA` when
the bit is set. A repeat Show of a Window whose focused descendant stayed
focused makes no raise, no modal refresh and no focus request. A repeat Show
raises only when the holder is not inside the Window at that Show, for example
after a press on another Window moved it. When the Window itself held focus at
the Hide, the [Window fallback](#focus-after-a-hide-close-or-detach) runs.

## Focus after a hide, close or detach

The holder is `0x01357020`. The anchor is `0x01356FCC`, which the
[script focus query](sqwt-press-focus-script-query.md#form-resolution) reads. E
is the Window and D is a control inside it.

STATIC for each native arm. That no template or script handler moves focus in
between is INFERRED.

| Operation | D held focus | E itself held focus |
| --- | --- | --- |
| `Hide`, `InvisibleWindow`, plain Visibility write | D stays the holder and the anchor. The history pair of E stays too | The Window fallback below |
| `Close`, `DestroyWindow` | D stays through the Visibility write. The detach then runs history selection | The Visibility write has already run the Window fallback |
| Detach (`0x0092FBE0`, slot `+0x54`, `0x0091D9D0`) | History selection (`0x0091DB2E`), then an anchor write to the Desktop when it returns 0 | The same |
| Destruction (`0x0091DBD0`) | It detaches first when it has a parent. If the dying element is still the holder, both globals become null (`0x0091DC83..0x0091DC97`) | The same |
| `FocusOrderToBottom` on E | The pair of E moves to the begin of the vector (`0x0092D584`). History selection then runs because the focus within bit is set (`0x0092D589`) | The same |

The rows for `Close` and `DestroyWindow` need TLS context `+0x1C` nonzero, which
gates the whole [removal body](../resource/sqwt-window-command-effects.md#close),
and a logical parent at E+`0x240`. On a Desktop child the detach erases the pair
of E first when TLS context `+0x10` is nonzero
([detachment](player-movement-command-origin.md#route-entry-construction-and-lifetime)).
The live values of both are UNKNOWN.

STATIC. The Window fallback `0x0092E880` first climbs the logical parents at
`+0x240` while the element is disabled or not effectively visible. For a hidden
E whose parent is null or the Desktop, it requests focus on the Window that
`0x00923020` selects (`0x0092E9A3..0x0092E9D1`). That is a visible modal blocker
or E, and E is refused as not visible. It then runs history selection
(`0x0092E9D3`). If both fail, `0x0091B890` writes only the anchor, so the anchor
can be the Desktop while the holder is still the old element.

### History selection

STATIC. [Reverse selection](player-movement-command-origin.md#route-entry-construction-and-lifetime)
`0x0091D030` scans the pairs from the last, which is the most recently committed
scope unless a reorder moved it. It skips the last pair when there are at least
two pairs and the recipient of that pair is the current holder. It takes a scope
that is focusable, effectively visible and enabled. It requests focus on the
remembered recipient of that scope, then on the scope, and stops at the first
success. With no success it requests the Desktop. A hidden Window is never chosen. The Desktop has its own
pair, so it wins when it was focused later than every other eligible Window. A
chosen Window can pass focus on through the
[Window focus redirect](sqwt-button-local-focus-flags.md#window-focus-redirect).
A visible Window sent to the bottom stays eligible, after every other pair and
before the final Desktop request.

UNKNOWN. The live pair order, and so the Window that a given close selects.

### Timing

MEASURED. In the
[installed markup set](https://github.com/XIVLegacy/xivl-client-data/blob/main/docs/sqwt-window-hiding-census.md),
133 of 136 `Hiding` triggers begin a storyboard that completes with
`ApplicationCommands.InvisibleWindow`. By the same method, 135 of 137 `Closing`
triggers begin one that completes with `ApplicationCommands.DestroyWindow`. The
other two `Closing` triggers are in `TutorialWidgetK15.tpl` and
`TutorialWidgetP15.tpl` and hold only a command. None of these triggers executes a focus command.

INFERRED. The storyboard [cancels the immediate write](../resource/sqwt-anime-property.md#cancel-byte),
so the hide or detach, and any focus move it causes, comes when the storyboard
completes. D keeps the keyboard during the animation. The open link is live
trigger delivery.

### What moves focus off a hidden control

STATIC for each arm:

- The show of another focusable Window that is not blocked, or a blocker raise
  through `0x00923190`. That raise also runs when IsModal changes on a visible
  Window (`0x00923AFD`), and it starts from the window of the anchor, hidden or
  not.
- An admitted press or script request on another element.
- `FocusOrderToBottom` on E, or a later detach or destruction.
- A Focusable change on the holder itself, which runs its slot 38
  (`0x0093B8CB`).

A repeat Show of E makes no request, and a request on D or E is refused while E
is hidden. The change arm of `0x009238A0` for `SqwtIsEnableInput` (ordinal
`0x10`, byte map `0x00923CF0`) does nothing, so that write moves no focus there.
The base callback at `0x009238DC` was not read for this property.

STATIC. The IsVisibleChanged handler `0x0092B860` acts only when a logical
ancestor of its receiver is the anchor (`0x0092B820`). An ancestor that is not a
tab stop then requests its first eligible descendant (`0x0092FBA0`). A Window
that itself holds focus can lose it this way when a control inside changes
visibility. Hiding E with D as the anchor does not meet that test.

### Script side

STATIC for the calls, read from the decoded Lua of the widget scripts that
[`lua/registry.json`](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/lua/registry.json)
lists. `common` is `widgetbaseclass_common`, `connector` is
`desktopwidget_connector`, and `fN` is `main/fN`. The carrier hashes of these
two, LogWidget and ActionMenuWidget are in the
[Escape reproduction](escape-key-routing.md#reproduction).

- `hide` (`common` f43 PCs 0 to 41) returns early for a widget that is not
  shown. Otherwise it requests input off, then `Anime` `Hide`, or Visibility
  `Hidden` when its first argument is false. It makes no focus request.
- `close` (`common` f38 PCs 0 to 6) requests input off, `processClosing` and
  `_delete`. It makes no focus request, and neither does the connector close
  chain (f525 to f528).
- No override of `processAfterHide`, `processClosing` or `_onFinalize` in the
  widget scripts calls a focus function.

INFERRED. `_delete` reaches the native Close. Its
[native override](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/fade-actor-group-native-contract.md#widget-delete-override)
makes a slot 0 call on the resolved object. If that object is the form, the form
destructor `0x0053AC10` builds the listener `0x0053A0E0`, which calls
`0x00921B00` on the form Window (`0x0053A1AE`, STATIC). The form is then gone
before the closing storyboard ends.

| Script step | Focus request |
| --- | --- |
| MainMenuWidget close (f2) | None, `hide` only |
| AskWidget, CommonAskWidget and CommonDialogWidget close | None. The two ask widgets focus the [default answer](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/ask-widget-answer-focus.md#default-answer-and-focus) after a show |
| ItemListWidget `closeSubWidget` (f61), ShopSellWidget `closeShopEdit` (f40) | Only the gated refresh below |
| ActionMenuWidget dismiss (connector f168) | None on the arm that hides. The arm that keeps the menu shown requests the Desktop, if the menu is the focused widget and no macro bar is shown |
| Desktop mode change (connector f149 PC 389), sub target selection (connector f24 PC 121), tutorial page 15 (connector f163 PC 53) | The Desktop, after the hides or the close wait. The mode change arm that returns early makes no request |
| TradeEditWidget f43 and f44, CraftEditWidget f50 | The parent widget |
| PcMatchingFindWidget `closeViewWidget` (f20) | Itself, when the result list is not empty |
| LogWidget end of input (f32), ConsoleIconTrayWidget Cancel and Deactivated, StatusEffectWidget Cancel while focused, ActionMenuWidget Deactivated with no decided target | `ApplicationCommands.FocusOrderToBottom`, which names no target |

This table is not a complete list. Other hide and close handlers were checked by
a census of calls and not read one by one.

The gated refresh `setWindowFocus` (ItemListWidget f18, ShopSellWidget f8)
always writes LogicalFocus. It requests keyboard focus only when
`_getKeyboardFocusedWidget` already returns that widget. INFERRED: right after a
child hide or close the anchor is still inside the child, so the parent makes no
request on this path.

### Keys while a hidden window holds focus

STATIC. Key routing starts from the holder and has no visibility test. The input
off request of `hide` and `close` targets `SqwtIsEnableInput`. With that bit
clear, E marks key preview events handled
([Window input gate](sqwt-pointer-route.md#window-input-gate)). The main event reuses the same
event object (`0x0091AD0B..0x0091AD82`), and a binding without the handled
events flag skips it (`0x0092119F..0x009211AD`). Ordinary key bindings, those of
the Desktop and `MoveFocus` 10 included, therefore do not run while D holds
focus inside E and the bit is clear. After a hide that leaves the bit set they
can run. That the script write reaches the live Window is INFERRED.

UNPROVED. Read literally, a main menu or item sub menu closed by key leaves key
input swallowed until a press or another focus request. No repair was found in
the scripts, in the `Hiding` triggers, or in the readers of the holder and the
anchor that were opened. A mover may have been missed, so this page does not
claim that retail behaves this way. The observation that would settle it is to
open the main menu by key, close it with Escape and press the menu key again.

## Show routine, modal registration and blocker raise

STATIC. `0x00923790(byte)` (callers include the IsActive arm at `0x00923A4A`
with 1) does nothing unless E+`0x20` bit 0 is set. It removes E from the group
at E+`0x438` (`0x00923690`), inserts it under the current E+`0x3EC` with the
byte (`0x009231F0`) and copies the group to E+`0x438`
(`0x00923799..0x009237BE`). It calls no visual or hit function. The direct
closure of `0x00923790` does not reach `0x0093FD70`, `0x0091AE20`,
`0x00940800` or `0x00940B30`.

STATIC. The modal record map at `0x01357094` has these readers and writers,
from the cross references of `0x01357094` and `0x01357098`. The insert
`0x009231F0`, the remove `0x00923690`, the static destructor `0x00F35940` and
two scans, `0x00922C20` (called at `0x0092302B` for the desktop element) and the
blocker choice `0x00922E10` (called at `0x00923083` and `0x0092A9D2`). Record
order is therefore read only when a blocker is chosen.

STATIC. With byte 1, `0x009231F0` takes the insertion that places the record
after existing records of an equal key (`0x00923321`,
[modal order](sqwt-pointer-route.md#modal-registration-and-order)). A raise
through `0x00923790(1)` therefore moves E to the last place among the records
that share its SqwtModalOrder and leaves every record of another key where it
was. The reverse blocker scan reaches that place first. It changes which modal
is the blocker only when two or more consulted modals share a key.

STATIC. The IsActive true arm (`0x00923A3D..0x00923A81`) runs
`0x00923790(1)`, then the visual raise `0x0093FD70` at `0x00923A51`, then the
skin active bit `0x00929980(1)` and the Activated raise (table `+0x120`). A
false value runs `0x00929980(0)` and the Deactivated raise (`+0x124`) and does
not raise the window.

STATIC. The show routine `0x009237D0`, with the bit clear, does the modal
re-registration with byte 1 only when E+`0x20` bit 0 is set
(`0x009237E0..0x00923808`), raises E (`0x00923811`) and selects
`B = 0x00923020(E)`. When B is another window it raises B (`0x00923825`) and,
when B+`0x20` bit 0 is set, re-registers B with byte 1
(`0x0092382A..0x00923854`), then returns. When B is E
and the incoming byte is 1 and E+`0x15C` mask `0x20` is set, it calls table
slot `+0x38` of I, the focus request (`0x0092386A..0x00923889`). B is raised
after E, so B ends above E in the visual order. The raise of B requests no
focus.

STATIC. `0x00923190` is a separate blocker raise. It reads the anchor
`0x01356FCC`, casts it by RTTI (`0x009DA6CC`, source type `0x01269D3C`) to its
complete element, takes that element's window through primary `+0xB0` and
selects `B = 0x00923020` of it. When B differs from
that window, it raises B (`0x009231D3`) and tail calls slot `+0x38` of B's
interface (`0x009231DE..0x009231E9`), so B also receives a focus request. Its
callers are `0x0092623C`, in slot 31 on a true value for a Window with
E+`0x3C8` mask `0x20` (IsModal), and `0x00923AFD`. Attach `0x00923100`
calls `0x0093FD70` at `0x00923176` and slot 57 `0x00923D10` calls it at
`0x00923D98`. What those two raise is read from the existing Raise section and
was not re-read here.

## A raise route through 0x00923E30

STATIC. `0x00923E30` has two arms. Window primary slots 28, 29 and 30 (cells
`0x0106A12C`, `0x0106A130` and `0x0106A134`, targets `0x00923F30`, `0x00926A90`
and `0x00923F50`) call it after a base handler with the event argument.

- The arm for a receiver that is not the desktop element (`0x00923E3C`)
  needs slot 4 of I to return 1, the byte at event `+0x1C` to be 1, and then
  requests focus on the result of its slot `+0x68` with mode byte 9
  (`0x00923E65..0x00923E85`).
- The arm for the desktop element (`0x00923E8C`) needs E+`0x15C` mask `0x20`
  clear, casts the event source to a Window with E+`0x20` bit 0 that is not the
  receiver, needs the desktop interface to equal `0x01356FCC` and the byte at
  `+0x1C` to be 1, takes that Window's `+0xB0` result and, when slots `+0xC`,
  `+4` and `+0x5C` of its interface all return 1, calls `0x009237D0` on it with
  byte 1 (`0x00923F1C`).

UNKNOWN. Which events deliver slots 28, 29 and 30, and whether a Show or a
press reaches the desktop arm. The base handlers show that slot 28 calls slot
38 when the source is the receiver (`0x00929940`) and that slot 30 is empty
(`0x009398B0`). This is a raise route that the [Raise](sqwt-pointer-route.md#raise)
list of three kinds does not name.

## Links left for each raise

The links that follow are the ones this page adds or narrows. The links of the
[Raise](sqwt-pointer-route.md#raise) section and of
[the press focus page](sqwt-press-focus-script-query.md#strict-link-count)
that it does not change stay as written there.

Repeat Show, reaching `0x00923811`:

1. The show routine is reached. The Anime route to it has the open joins of the
   [Anime page](../resource/sqwt-anime-property.md#open-questions) and its
   CALIBRATION latch. A Visibility write that turns IsVisible true reaches it
   through slot 31 (`0x00926204`) for a Window with no logical parent, STATIC
   from the write on, and the engine join to the write stays INFERRED.
2. The Window was attached and the Hide did not detach it (INFERRED, the Hide
   closure above reaches no removal).
3. The bit is clear at that Show. The holder is outside the Window. After a
   Hide with a focused descendant the bit is set (STATIC given the INFERRED
   link above), so the raise needs a focus move outside the Window between the
   Hide and the Show, and the client's focus owner has to agree with the holder.
   No tracked page links the client's `DesktopFocus` to the holder
   `0x01357020`.

Script keyboard change, `_setKeyboardFocusedWidget` on a form with a `Window`
root:

1. The route to the Window focus redirect is STATIC (closed above).
2. The bit is clear before the call, as in link 3 above.
3. The redirect lands inside this Window (INFERRED, the
   [redirect](sqwt-button-local-focus-flags.md#window-focus-redirect) link) and
   the request is admitted.
4. Nothing between the commit store and the Window sample moves focus out of the
   Window (INFERRED, the
   [press join 4](sqwt-pointer-route.md#raise), handlers not swept).

Press: the joins 1 to 4 of the [Raise](sqwt-pointer-route.md#raise) section, link
L, the live Focusable and IsTabStop values of the recipient, and link 3 of the
repeat Show list for the bit before the press.

Modal blocker: raising a Window raises its blocker above it through
`0x009237D0` and `0x00923190`. The modal records change order only among equal
SqwtModalOrder keys.
