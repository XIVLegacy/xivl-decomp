# Sqwt header press, window show and the keyboard focus query

This page traces which native writes decide the answer of the script keyboard
focus query after a left press on an `ItemListWidget` tab header and after the
window is shown. It also records the logical attachment that markup load and
the built-in templates perform on the header chain. No client ran, so no
statement here is a live observation.

For the header press, the expected answer of the query for `ItemListWidget` is
true. That answer is INFERRED and rests on
[three unproved links](#strict-link-count), L, H and J7, and on two
additional premises that the count leaves out.

## Input and method

The input is retail `ffxivgame.exe` 1.23b `2012.09.19.0001`, `15996808`
bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. All addresses are VA. Ghidra CLI decompilation and cross
references located the bodies. Capstone 5.0.7 over file backed PE sections
checked the cited instructions. Class tables come from
`config/ffxivgame.vtable_slots.jsonl` (RVA plus base). Markup is from an
installed client under `client/sqwt/`, decoded in memory or into temporary
storage with `xivl-tools:tools/blowfish.py`. Sizes and hashes are those of the
raw installed files.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `widget/ItemListWidget.form` | 49304 | `65a8c82bc93664231778fe1b704b27254e03a759f4ec37fa23e6ae2f516a46be` |
| `widget/ItemListWidget.tpl` | 16943 | `ba8b86dbf36558e6086721524833d17528be08b11bf72c062d0b76fd318de7d5` |
| `common/WINBasisWithTitle.tpl` | 7175 | `636d5dd7dbdb0b9d12b08cea875ee0bde729a1e9de9c1cd58eea2d7f66d06daa` |

Tiers are STATIC (read from instructions or data), MARKUP (a reading of decoded
markup), INFERRED (a stated join is unproved) and UNKNOWN. E is a complete
element and I = E+`0xB4` is its input interface.

## Findings owned elsewhere

| Subject | Home |
| --- | --- |
| Press focus arm cases, focus request gates and PreviewGotKeyboardFocus override | [Button focus](sqwt-button-focus-recipient.md#focus-request-conditions) |
| Window redirect of a focus request and `IsKeyboardFocusWithin` | [Local focus flags](sqwt-button-local-focus-flags.md#window-focus-redirect) |
| Release to selection, TabControl focus move and content swap | [TabItem header selection](sqwt-tab-header-selection.md#write-order-and-content-swap) |
| Raise, modal block and blocker choice | [Pointer route](sqwt-pointer-route.md#raise) |
| Anime `Show` rewrite, `ShowInactive` and the show routine | [Anime property](../resource/sqwt-anime-property.md#show-and-hide-routines) |
| `LogicalFocus` callback, ListBox row selector and focus notifications | [Window trigger order](../resource/sqwt-window-trigger-order.md#focus-transfer-and-refresh) |
| ScrollViewer constructed parts and content placement | [ListBox constructed parts](../resource/sqwt-listbox-constructed-parts.md) |
| Script gates, the item list open path and its focus requests | `xivl-client-scripts:docs/item-list-open-focus.md` |

## What the script query reads

### Focus commit

STATIC. On the commit arm of focus request `0x0091E3E0`:

1. `0x0091E75C` stores the target input interface in `0x01357020`.
2. `0x0091E762` calls `0x0091B890` with that interface.
3. `0x0091B949` stores it in `0x01356FCC`. The AnchorElement and Visibility
   tests in `0x0091B890` gate only the LostAnchor and GotAnchor dispatches.
   Each of their branches reaches `0x0091B949`.

The early arm for a requester that already holds focus
(`0x0091E442..0x0091E4E3`) writes neither global.

STATIC, bounded to the Ghidra cross reference list.

| Global | Writers | Reached from |
| --- | --- | --- |
| `0x01356FCC` | `0x0091B949` only | `0x0091B890`, called at `0x0091E762`, at `0x0091DB4A` in `0x0091D9D0`, at `0x0091DC97` in `0x0091DBD0` and at `0x0092E998`, `0x0092E9EB` and `0x0092E9F9` in `0x0092E880` |
| `0x01357020` | `0x0091E75C` and `0x0091DC8D` | The commit and `0x0091DBD0`, which stores null |

Computed writes are not excluded. `0x0092E880` is the fallback for an element
that can no longer keep the anchor. `0x00930E60` calls it when input slot
`+0x10` returns 1. It walks the element and its logical parents and requests
focus on an eligible element or descendant. Some arms return after that request
whatever its result is. Its fallback arms try the window that `0x00923020`
selects and history focus `0x0091D030`. When those fail, it writes only
`0x01356FCC`, with the desktop interface or null.

### Form resolution

STATIC. The script binding reaches `0x006FDBF0 -> 0x0075BA10 -> 0x005359D0`.
`0x005359D0` reads `0x01356FCC`, not `0x01357020`, and passes the complete
element at interface `+0x64` to `0x005358C0`. That routine walks the
registered forms (list head `0x013369D0`) and calls `0x00535780` with the form
as receiver.

- `0x00535780` starts at the element and follows logical parent `+0x240` up to
  null or the desktop element at `0x01356E10`. At each element it takes the
  name scope pointer at `+0x298`. The first nonnull scope for which
  `0x00535700` returns an index other than -1 ends the walk.
- `0x00535700` searches the map at form `+0xD4` for a value equal to that
  scope (`0x008CF900` compares node `+0x10`) and returns the node key.
- Name registration `0x0096E580` stores its receiver at element `+0x298`.
  Markup reader `0x00947040` calls it at `0x00947120` for a named element and
  at `0x0094717E`, with a generated name, for an unnamed one. In both calls the
  receiver is the value at markup object `+4`. Both need a nonnull element
  whose `+0x298` is zero. [Load scope identity](#load-scope-identity) covers the
  other direct callers.
- `0x00538760` stores its first argument in the form map under its second.
  Its one cross reference is `0x00538963` in load completion `0x005387F0`,
  which the FormElement constructor `0x0053AF60` builds into the handler at
  form `+0x208` (`0x0053B101..0x0053B10E`). The map insert `0x00542410` has one
  other caller, `0x00538FB7` in `0x00538B70`, which builds its own
  XamlControlContainer (`0x00538BFF`) and stores it in the same map under
  counter `+0x94`.

### Load scope identity

STATIC. The object that completion puts in the form map is the name scope that
the XML arm gives its markup objects. This is the path of a script
[form load](../resource/log-widget-window-placement.md), whose native
`_loadForm` forwards through `0x0075B750` to `0x00537D50`, which calls load
start `0x005377C0` at `0x00537DAD`.

STATIC for the script requests. `ItemListWidget` takes that path through its
base class and binds none of `_onInit`, `initCommon`, `getFormName` or
`loadFormData`. Prototype indices and PCs are zero based, and the resources are
those of `xivl-client-scripts:docs/item-list-open-focus.md`.

| Method | Prototype / code start | PCs | Request |
| --- | --- | --- | --- |
| Base `_onInit` | `widgetbaseclass` `root/proto0` / `0x33C` | 83-86 | Calls `initCommon`, passing on its extra operands |
| Common `initCommon` | `widgetbaseclass_common` `root/proto0` / `0x19FA` | 26-39 | With a nil `getFormName` result, strips the path from its second argument, then calls `loadFormData` |
| Common `getFormName` | `widgetbaseclass_common` `root/proto2` / `0x2019` | 0 | Returns nil |
| Base `loadFormData` | `widgetbaseclass` `root/proto3` / `0x87F` | 0-4 | `_setFilename` with the name, then `_loadForm` |

That the stripped operand is `ItemListWidget` on a live widget is not
established, because the route to `_onInit` is not traced. It is an
[additional premise](#strict-link-count).

1. Load start `0x005377C0` builds a XamlReader (`0x0096B120`), subscribes the
   handler at form `+0x208` to it (`0x00537842`), records counter `+0x94` under
   that reader in the map at form `+0x1F8` and opens the file with `0x0096BA70`
   (`0x00537892`).
2. For a file that exists and a reader with no stream at `+0xE8`, `0x0096BA70`
   builds a `Sqwt::Markup::XamlControlContainer` (`0x0096BB9D`) and stores it
   at reader `+0xE4` (`0x0096BBE1`).
3. Load worker `0x0096A7A0` takes the binary arm only for a first word of
   `0x70DD` (`0x00981050`). Otherwise `0x0096A889..0x0096A8A2` passes reader
   `+0xE4` to XML arm `0x0096A580`, and `0x0096A4C0` gives it to the root
   markup object as `+4` (`0x0096A50D..0x0096A518`). Child markup object
   constructor `0x00946830` copies the parent `+4`.
4. [Completion](sqwt-creation-pointer-joins.md) `0x0096AC90` hands the handler
   the reader and a record at reader `+0xE0`. `0x005387F0` finds the reader in
   map `+0x1F8`, takes the pointer at record `+4`, which is reader `+0xE4`,
   clears it there and calls `0x00538760` with it and the recorded number
   (`0x0053894C..0x00538963`).

The installed `ItemListWidget.form` decodes to XML text. The other direct
callers of `0x0096E580` register an element that they have just built
(`0x00534150`, `0x005341F0`, `0x00534290` and `0x009C49A0`) or read binary
markup records (`0x00557600`). Computed calls are not excluded.

An element that the reader registered carries its own scope, so the walk needs
no logical parent for it. Any other element depends on the attachment below.

## Header content element

STATIC. HeaderedContentControl has the properties Header (descriptor
`0x0135B318`, a content object at E+`0x36C`) and HeaderTextUI (`0x0135B33C`, a
string at E+`0x384`), named by `0x00F244C0` and `0x00F244E0`. TabItem
constructor `0x009BB0F0` calls its constructor `0x0096CA50` at `0x009BB11C`.
The content object holds an element pointer at E+`0x370`. Its flags at
E+`0x37C` record whether its last source carried an element (mask `4`) or a
string (mask `2`).

- **Default.** The constructor builds a member ContentLabel at E+`0x730` (call
  to `0x009354E0` at `0x0096CB67`). Unless the property gate at E+`0x380` mask
  `2` is set, it assigns Header an object that carries this member as its
  element (`0x0096CD44..0x0096CDCA`). It gives the presenter at E+`0xD40` the
  ContentSource `Header` (`0x0096CCA8..0x0096CCB3`).
- **Change callback.** In the Header arm of `0x0096C710`, a string goes to the
  member ContentLabel (`0x0096C822..0x0096C844`), and an object that carries an
  element has it placed by `0x0096C390` (`0x0096C849..0x0096C85D`). The
  HeaderTextUI arm (`0x0096C75D`) builds a string only object from E+`0x384`
  and assigns it to Header.
- **SetValue.** The Header arm (`0x0096C960`) of thunk `0x0096C920` calls
  `0x0096CEA0`. A converter `0x00916310` result other than the marker
  `0x01356DA8` becomes a string only object through `0x00936570` and
  `0x009162D0`. For the marker, the arm sets mask `0x10` at E+`0x380` and
  stores no value.
- **Retention.** Copy routine `0x00936700` replaces the element pointer only
  when the source carries an element. A string only assignment therefore keeps
  the pointer. Template routine `0x0096C4F0` places the element at E+`0x370`
  without testing mask `4`.

STATIC for what ContentLabel builds. Constructor `0x009354E0` calls Control
constructor `0x00938C80`, and its own body calls neither template root routine
`0x0099B2B0` nor template setter `0x00938170`. Its three class tables differ
from the Control tables only in slot 0 of each and in slots 10, 34, 47 and 55
of primary table `0x0106B3A4` (Control `0x0106BB54`). Slot 10 (`0x00934A00`)
jumps to the Control slot 10 target. Slot 34 (`0x00935D40`) draws the string
itself. Slot 55 (`0x00935810`) measures a nonempty string and otherwise calls
the Control routine `0x00937310`. Slot 47 (`0x00934DD0`) returns a name record
for `Text`. None of these overrides adds a child. Its input slot 43 is
`0x0092EB90`, and its primary `+0xB0` is the climb `0x0092B1F0`.

MARKUP. The form writes a `Header` attribute with an `@` value on `TabItem_1`
to `TabItem_4` and on `TabItem_6`. `TabItem_5` has none. No tab item has a
`Header` property element.

**Link H**, INFERRED: the element that each header presenter shows is this
member ContentLabel. The unproved step is that Header of each tab item
receives no element value. How markup applies the attribute, how its `@` value
is resolved later and which styles, scripts or native code write Header at run
time were not traced.

## Constructed focus values on the header chain

| Element | Value | Tier and locator |
| --- | --- | --- |
| `TabItem` | Constructor requests Focusable true. The form sets `Focusable="False"` on each of `TabItem_1` to `TabItem_6` | STATIC, call at `0x009BB267`. MARKUP |
| `TabControl` | The form sets `IsTabStop="False"` on `TabControl_ItemList` | MARKUP |
| TabControl `TabPanel` at `+0xC18` | Focusable false | STATIC, `0x009BC656` |
| Left and right `RepeatButton` at `+0x4AC` and `+0x860` | Focusable false | STATIC, `0x009BC6C1` and `0x009BC741` |
| Panel base of Grid, StackPanel and VirtualizingStackPanel | Focusable false and IsHitTestVisible false | STATIC, `0x00995CEA` and `0x00995CF5` in `0x00995B70` |
| `ContentLabel` | Focusable false and IsHitTestVisible false | STATIC, `0x00935613` and `0x0093561D` in `0x009354E0` |
| `ContentPresenter`, also the base of the [ScrollContentPresenter](../resource/sqwt-number-input-button-frames.md#hand-in-viewport-evidence) | Focusable false and IsHitTestVisible false | STATIC, `0x0099D650` |
| `TextBlock` | Focusable false and IsHitTestVisible false | STATIC on the [Button page](sqwt-button-focus-recipient.md#plain-button-gates) |
| ScrollViewer, base of the ListBox viewer | Focusable false | STATIC, `0x0097363C` in `0x00973190`, called by `0x0096D140` |
| Window | Focusable true and IsTabStop false as constructed. The form root sets neither | STATIC on the Button page. MARKUP |

These are constructed and markup values. Runtime writes by skins, styles,
scripts or native code were not swept. That live elements keep these values is
part of [link L](#logical-attachment-on-the-header-chain).

Given links L and H, every header leaf that the [case
conditions](#header-press-chain) admit is not Focusable. No element between
that leaf and the Window is both Focusable and a tab stop, and the Window is
not a tab stop. The leaf therefore fails the Focusable and enabled tests
(`0x0092EAA1..0x0092EAB2`), which jump to `0x0092EB0D`. The ancestor search
`0x0092B150` there finds nothing, and the press arm takes its owner Window
fallback (`0x0092EB27..0x0092EB80`). If primary `+0xB0` of the leaf returns
null, the arm makes no request. That slot climbs `+0x240` through
`0x0092B1F0` for ContentPresenter, ContentLabel and the panel and tab
classes, and the Window slot `0x00921BD0` returns itself.

The missing tab stops alone would not reach the fallback. A leaf that is
Focusable and enabled but not a tab stop goes to a descendant search and then
the ancestor search. With no candidate, the arm returns at `0x0092EAF8` without
a request.

## Header press chain

These are case conditions and are not counted:

- The point resolves to an `ItemListWidget` header, and the hit leaf is the
  `TabItem`, its template Grid, a header presenter or the element that
  presenter shows. Header rectangles are a separate open question.
- The ancestor search accepts no element above the Window. This is a premise
  about the live tree, not a choice of scenario. The parents above this Window
  were not read, so it is assumed. It is an
  [additional premise](#strict-link-count) beside the link count.
- The window is the top hit, is not modal blocked, has SqwtIsEnableInput true
  and its elements are enabled.
- Before the press, `0x01357020` is outside this window and equals
  `0x01356FCC`.
- The pressed tab is not the selected one.
- The script gates `updatecount` and `editWidgetOpen` are open.

| # | Link | Rating |
| --- | --- | --- |
| J1 | The hit returns one of the leaves that the case conditions list. J3 needs each of them to be not Focusable | STATIC under the case conditions |
| J2 | Input slot 43 of the leaf reaches `0x0092EA10` on the left press. Slot 43 is `0x0092EB90` in the tables of TabItem, TabPanel, TabControl, Grid, StackPanel, VirtualizingStackPanel, ContentPresenter, TextBlock, ContentLabel, Border, TabItemBorder, SelectedContentPanel, ListBox, Label and Window. It calls `0x0092EA10` only for an unhandled event whose original source is the element | STATIC for these classes. That the presented element is a ContentLabel needs H |
| J3 | The request targets the owner Window. A Window leaf takes the arm at `0x0092EA4A`. Mode `0x0F` (`0x0092E6A7`) on a visible Focusable Window ends at worst in `0x00923020`, which is the window itself with no blocker, so the candidate is nonnull | INFERRED through L and H. The arms are STATIC |
| J4 | `0x0091E3E0` admits the request. For the Window requester it can redirect to the remembered element of its route pair, to the first eligible descendant or to the Window itself. If the remembered element's mode `0x0F` selector returns that element, `0x0091E5BE..0x0091E5E1` requests it and returns that result, even a failure. Execution continues into the Window selector when the selector returns null, or returns another element whose request fails. The selector call at `0x0091E60B..0x0091E61E` runs for any requester that reaches it, so a redirected ListBox row also runs its own selector | STATIC gates. Inherits L where it climbs |
| J5 | PreviewGotKeyboardFocus does not refuse it | STATIC under the case conditions, bounded to direct references. See below |
| J6 | The commit writes both globals, and the query resolves the new recipient to this form | STATIC for the commit, the lookup and the [load scope](#load-scope-identity). The form answer needs L where it climbs |
| J7 | Nothing moves `0x01356FCC` out of `ItemListWidget` before the TabChanged callback reads it | INFERRED. See below |

The left press makes the request. Release performs selection, and
`0x009BBB00` moves focus only when keyboard focus is already within the
TabControl. The press does not rest on a separate activation call. Which
element receives focus is UNKNOWN.

This chain does not mean that every press focuses its window. A Focusable and
enabled leaf that is not a tab stop and finds no candidate leaves focus
unchanged, a disabled target is pre handled and a Window that is not Focusable
gets no fallback request.

### J5 reference census

STATIC. Descriptor `0x01359450` (PreviewGotKeyboardFocus) has three cross
references: the raise at `0x0091E678`, the initializer at `0x00F2318E` and the
exit cleanup at `0x00F361A0`. No native handler store subscribes it by direct
reference. Subscriptions through a computed descriptor are not excluded.

The one slot 57 override, Window `0x00923D10`, selects with `0x00923020`, the
routine that the hit query uses. Its branch under window E+`0x20` bit 0 removes
and registers this window's own modal record before that selector call and
does not set the handled byte.

### J7 contents

J7 is one join over everything that can run between the admitted press commit
and the script read.

- STATIC. The followups read are Window input slot 58 `0x00930D20`, TabItem
  slot 58 `0x009BAD20` and the TabControl focus move at `0x009BBB00` on
  release.
- When the Window redirect picks a remembered element in the old tab content,
  `0x009BBB00` requests focus on the added item or its content element and
  hides the old content before the markup trigger. The
  [anchor fallback](#focus-commit) can then run and can write `0x01356FCC`
  alone. Whether its requests inside the window succeed in the live tree is
  UNKNOWN.
- A change of focus within can raise the window and raise Activated or
  Deactivated. The `WINBasisWithTitle` template turns both into script
  commands. The script reactions of the old and new focus owners are not
  traced here. The log window has its own
  [reaction](../script/chat-log-window-and-nameplate.md#chat-line-on-focus-loss).
- The [standard LeftClick MoveFocus binding](sqwt-pointer-route.md#standard-leftclick-movefocus-binding)
  can run during bubbling MouseDown after the press request. For an
  admitted row 251, MoveFocus uses the low byte of integer device X.
  Direction 11 can request an earlier eligible focus recipient. Row
  admission, the actual coordinate and the resulting focus are open.
- LostFocus descriptor `0x013596E0` has the raise at `0x0091E7CF`, the
  initializer at `0x00F2309E` and the exit cleanup at `0x00F36150` as its only
  cross references.
- LostKeyboardFocus descriptor `0x013595B4` has the raise at `0x0091E7A4`, the
  initializer at `0x00F231EE`, the exit cleanup at `0x00F361C0` and one
  subscription at `0x0069DB16` in the NumberInputBox constructor `0x0069D140`,
  with handler `0x0069CE70`. It matters only when the old focus is in a
  NumberInputBox. The change chains of the properties that handler writes were
  not read.
- Class virtual handlers of both events, the command handlers behind markup
  triggers on them, script focus calls and the delay before the queued script
  callback were not swept.

## Activation and raise

STATIC. The [raise arms](sqwt-pointer-route.md#raise) copy keyboard focus
within into IsActive, and a true IsActive raises the window. The direct calls
of raise routine `0x0093FD70` remove the visual from its parent and add it
again (`0x0093F660`, `0x0093FBE0`). When its index changed it calls primary
`+0x4C`. Its direct calls do not include the focus removal routines
`0x0091D9D0` or `0x0091DBD0`. Its callees were not swept.

No change of focus within, and so no raise by this route, follows when focus
was already within the window. The
[GotKeyboardFocus route](sqwt-pointer-route.md#gotkeyboardfocus-route) takes
every input parent of the recipient, within the bounds written there. That a
given header press raises stays INFERRED through L, H and
[raise join 4](sqwt-pointer-route.md#raise): nothing that runs between the
commit and the Window's sample moves focus or its holder out of the Window or
destroys an element of the route. That span is the early part of the
[J7 contents](#j7-contents) and includes the old recipient's LostKeyboardFocus
reactions. The query result does not depend on the raise.

## Window show focus step

STATIC. For `ShowInactive` the call at `0x00926403` runs
`0x00925AA0(1,1,1)`. That routine sets Visibility at `0x00925B17`, calls
`0x009237D0` at `0x00925B23` and only then can raise Shown at `0x00925B85`.
`0x009237D0` requests focus on the window at `0x00923889` as follows.

| Premise | Locator |
| --- | --- |
| The Anime write reaches `ShowInactive` through the [rewrite and dispatch gates](../resource/sqwt-anime-property.md#rule-for-a-ui-runtime) | Anime page |
| PreviewExecuted and the base Executed handler leave the command unhandled, and the branch is not the log window skip | Anime page |
| Keyboard focus within, E+`0x15D` mask `0x20`, is clear. A set bit skips the whole step | `0x009237D3` |
| `0x00923020` returns this window. Another selected window is raised instead and receives no request here | `0x00923818..0x00923821` |
| The incoming byte equals 1 | `0x0092386A` |
| Focusable, E+`0x15C` mask `0x20`, is set | `0x00923871` |
| The request passes the Focusable, visible chain, top level scope and preview gates of `0x0091E3E0` | `0x0091E3E0` |
| No later focus change precedes the read | Not a native instruction |

The native request on the window is STATIC under these premises. It can
redirect, as J4 records, so the committed element can be a remembered element,
a descendant or the window. That a later script query returns the
`ItemListWidget` form needs link L where the committed element has no scope of
its own. This is not an unconditional retail result.

The first recipient is INFERRED to be the target of the form's `LogicalFocus`
write. The missing step is that the name lookup in `0x00922AC0` succeeds
during initialization, so that its route pair exists at show. For a ListBox
target, the [row selector](../resource/sqwt-window-trigger-order.md#itemselectwidget-modal-show-and-cancel)
can return a row. The exact element is UNKNOWN. Focus after later frames,
including the Shown storyboard and reactions of other windows, was not traced.

## Logical attachment on the header chain

### Loader and dispatch

STATIC. The XML arm `0x0096A580` calls `0x0096A4C0`. With no supplied markup
object, that builds a root one through `0x009467D0` (table `0x0106D668`) and
calls `0x009472C0`. Its slot 1 call reaches `0x00946940`, which for an element
node calls slot 2, `0x0094AD90`, the element dispatch. The `Window` arm
(`0x0094B628..0x0094B68E`) and the `Grid` arm (`0x0094B79F..0x0094B7EB`, markup
object `0x0094E380`) are read there. The registered creators for StackPanel,
TabControl and TabItem are `0x009516B0`, `0x00952E50` and `0x00952CA0`.

STATIC. These paths build the markup object through `0x00946830`. For a
nonnull element it calls slot 4 of the parent markup object, which in the
cited tables is `0x00946AB0` and forwards to slot 1 of the parent's child add
interface. This happens before the attributes of the child are read. The root
markup object has no such interface.

### Logical attach

STATIC. `0x009313C0(parent, child)` returns when the child is the parent or
already has it at `+0x240`. Otherwise it removes the child from an old parent,
calls parent input slot `+0x50` and writes child `+0x240`. The write requires
child flags `+0x248` mask `3`. The property is `Parent` (descriptor
`0x01358B3C`, options `0x80` from `0x00F21D50`). The element constructor
registers it through `0x0099D830`, which turns option bit 7 into flag bit 1, so
the gate holds unless a later write clears it.

### Attach rules by child kind

STATIC.

- **Panel add.** The Grid and StackPanel child add routine `0x00995650`
  attaches visually (`0x00940B30`) and logically (`0x009313C0`). The two add
  callbacks of the Panel children collection at E+`0x2A8` (`0x009955B0` and
  `0x009955D0`, registered in `0x00995B70`) do both with the panel as parent.
- **Content child.** The Window and TabItem child add routine `0x00935160` only
  writes Content, E+`0x33C`. Change callback `0x00935980` calls `0x009349B0`,
  which uses `0x0092B340` to find a ContentPresenter whose ContentSource, at
  presenter `+0x2AC`, matches `Content` without regard to case. `Content` is
  the constructed ContentSource (`0x0099D6BF..0x0099D6DE`), so an unnamed
  presenter can match. The search does not enter child ContentControls. The
  presenter callback arm `0x0099D0C6` attaches the content with the presenter
  as logical parent. Slot `+0x118` of the Window table is a bare return. With
  no matching presenter these routines give the content no parent.
- **Later template.** `0x00934A50` places existing Content into the presenter
  of a new template, subject to its tests of the current parent. The TabItem
  routine `0x0096C4F0` calls it and also places the header.
- **TabControl child.** `0x00960870` requires a null ItemsSource, a child with
  no parent and the generator at E+`0x368`. Generator add `0x009BB450` reaches
  `0x009C3FE0`, which queues the item while there is no items host and
  otherwise adds it to the host's children through `0x00530FA0`. Set panel
  `0x009C3BD0` drains the queue into the host. The logical parent of a TabItem
  is therefore the items host panel and not the TabControl.

### The chain, upward

STATIC for each routine.

| Child to logical parent | Routine |
| --- | --- |
| Element a header presenter shows to that presenter | Arm `0x0099D0C6` |
| Header presenter to the header template Grid | Constructor `0x0096CA50`, Panel collection |
| That Grid to the TabItem | [Template root attach](sqwt-button-local-focus-flags.md#element-attachment) `0x00936DF0` |
| TabItem to items host panel | Generator paths above |
| Items host is the `TabPanel` ItemsPanel | TabControl template change `0x009BC1A0` |
| ListBox panel to ScrollViewer content | Viewer constructor `0x0096D140` sets Content, and a presenter shows it |
| ScrollContentPresenter to ScrollViewer Grid | `0x00971EF0` |
| That Grid to ScrollViewer | Template root attach |
| ScrollViewer to the ListBox base of `TabPanel` | `0x0096DB91` and `0x0096DB99` |
| `TabPanel` to the TabControl template Grid at `+0x2200` | `0x009BC57A..0x009BC7B8`, Panel collection |
| That Grid to the TabControl | Template root attach |
| TabControl through `Grid_TabList` and `StackPanel_1` to `Grid_Base` | Markup, `0x00995650` |
| `Grid_Base` to the Window template ContentPresenter | Content push `0x009349B0` or later template `0x00934A50` |
| That presenter through two template Grids to the Window | Markup, then template root attach |

MARKUP. `ItemListWidget.form` nests `Window`, `Grid_Base`, `StackPanel_1`,
`Grid_TabList`, `TabControl_ItemList` and `TabItem_1` to `TabItem_6`. Its
`Window.Template` is a `StaticResource` of
`ControlTemplate_Window_WINBasisWithTitle`. That template has one
ContentPresenter, which has no Name or ContentSource attribute and lies in two
Grids.

The logical chain is therefore not the markup chain. Content and item children
get their logical parent from a template presenter or an items host.

The [header content element](#header-content-element) section covers what a
header presenter shows.

**Link L**, INFERRED: the live templates are the ones read here, and the live
header chain keeps the
[constructed and markup focus values](#constructed-focus-values-on-the-header-chain).

- The `Window.Template` property element sets the Template, and the
  [resource lookup](sqwt-creation-pointer-joins.md#template-root) yields the
  measured window template. Neither the property element handling nor the
  lookup was traced. Without a live presenter, `Grid_Base` gets no logical
  parent from the child add.
- The constructed templates of TabControl, TabItem, `TabPanel` and
  ScrollViewer are live, or a replacement attaches the same way and keeps a
  `TabPanel` and content presenters. No live template gives the header
  ContentLabel an element below it.
- These trees are placed by the routines above. Viewer table cell
  `0x01071FA0` leads to `0x00971EF0`, but the call of that slot and the order of
  the viewer content placement were not traced. Not every caller of visual
  attach `0x00940B30` was checked.

## Target Settings radio focus and Decide

MARKUP. The stock `widget/ConfigTargetWidget.form` is 14755 bytes with SHA-256
`b56f2697212db54cba061983466d0b9c25bc8ff28ab0c32ba4352a8cc709b340`.
Its decoded 14747 bytes have SHA-256
`51045d8734b3968cbfa7b478f7a80ee8e74d1f017e342da99f141211d5600467`.
Lines 42 to 44 and 63 to 65 declare two sets of three 16 by 16 radios in
`Group_OperationType` and `Group_CursorType`. Each radio names
`RAB_basis` and `UILuaCommands.Operate` and supplies no template, focus
attribute, command target or input binding. The Window declares
`KeyboardNavigation.DirectionalNavigation` as `Cycle` (line 1).
The installed `common/default.style` (353783 bytes, SHA-256
`632b314cb2257fcbee42d4b002989a58dfeb42e64af864c1f5356336dc233dc0`)
maps the radio's checked and unchecked bullet frames through
`RAB_basis_checked` and `RAB_basis_unChecked` (lines 2622 to 2624).
Both frame styles declare `SkinFocused` as `NULL` (lines 1877 to 1901).

STATIC. Constructor `0x009746F0` creates a BulletDecorator at RadioButton
+`0x3C0` (`0x0097475E..0x0097476B`) and supplies it as the embedded template
root at `0x00974782`. The constructed focus candidate is its BulletControl
at BulletDecorator +`0x2B0`, or RadioButton +`0x670`. The RadioButton
requests Focusable true on the BulletControl at `0x0097482A` and IsTabStop
false on itself at `0x00974837`. The BulletControl input Focusable cell
`0x01083E70 -> 0x0091C3D0` reads the Focusable bit, while primary
`0x01084078 -> 0x00929F00` returns true for IsTabStop. RadioButton's primary
IsTabStop cell `0x01074200 -> 0x00936F50` reads its stored flag.

STATIC. The constructed nodes take these attachment routes when the
corresponding property and template operations are admitted.

| Link | Locator |
| --- | --- |
| BulletControl to Grid | BulletDecorator constructor forms BulletControl at `0x009C9C92` and Grid at +`0x558` at `0x009C9CDB..0x009C9CE6`. It inserts BulletControl into the Grid's panel collection through `0x009C9D85..0x009C9DA1` and the collection's add callback at `0x009C9DBA`. |
| Grid to BulletDecorator | The constructor sets Child to Grid at `0x009C9E8C..0x009C9ED1`. Child callback `0x009C97A0` calls the visual and logical attachment helpers `0x00940B30` and `0x009313C0` at `0x009C97E9..0x009C97F8` or `0x009C9802..0x009C980A`. |
| BulletDecorator to RadioButton | The RadioButton requests its embedded template at `0x0097487E -> 0x00938170`. The current-template arm `0x00936EB9..0x00936ED7` attaches its root. |
| Logical parents to the routed input chain | `0x009313C0` calls parent input slot +`0x50` at `0x00931405`. RadioButton cell `0x01074044` selects `0x0091E180`, which writes the child interface's parent at +`0x60`, the chain read by `0x0091E1C0`. |

STATIC. BulletControl preview press cell `0x01083F18` selects
`0x0092EB90`. When the BulletControl is the original source of an
unhandled preview left press, the [press arm](sqwt-pointer-route.md#focus-on-press)
can request focus on it through `0x0092EACD` and input cell
`0x01083EA4 -> 0x0091E3E0`. When the enabled and Focusable radio
itself is the original source, the non-tab-stop branch calls the
descendant search with mode 9 at `0x0092EACF..0x0092EAD7` and requests
focus on the returned candidate. Both branches still require the
[focus request gates](sqwt-button-focus-recipient.md#focus-request-conditions).

STATIC. The [Layout0 bindings](../script/main-menu-command-route.md#key-bindings)
name `ApplicationCommands.Operate` for the default Enter at row 11. The
`key_config` pad row 229 names the same command, with `RRight` in column 3 and
`RDown` in columns 12 to 15. For the ordinary untargeted command, the
[focus scope route](sqwt-button-focus-recipient.md#selection-rule) at
`0x0091F590 -> 0x0091EE90` takes the admitted pair's recipient and can
bubble from BulletControl through the retained parent links. BulletControl
and BulletDecorator Executed cells (`0x01083F70` and `0x01084400`) use
`0x0092D1F0`. RadioButton Executed cell `0x010740F8 -> 0x0095D530` calls
`0x0097EDB0`. Its unhandled Operate arm compares descriptor `0x01357C88`
at `0x0097EDE3..0x0097EDF7`, marks the command handled and raises Click
from the RadioButton at `0x0097EE41..0x0097EE90`.

The RadioButton Click cell `0x01074028 -> 0x0097ECE0` calls primary
slot 71 at `0x0097ED20` before dispatching the retained command. Cell
`0x01074238 -> 0x0095D2B0` calls primary slot 75 at `0x0095D2BB`, which is
`0x01074248 -> 0x00974640`. This arm goes to the checked setter only if
unchecked. Its changed callback unchecks peers in the group through
`0x00974AE0 -> 0x00974A00`. The retained `UILuaCommands.Operate` can then
reach the [named Lua work setter](https://github.com/XIVLegacy/xivl-client-scripts/blob/5597e3ace51e17e7d81c20741a594e45187012e4/docs/config-target-widget-contract.md#radio-group-work-slots).

INFERRED. The stock BulletControl qualifies as the focus recipient under its
retained graph and flags. If press focus commits, its scope pair survives,
and the unhandled Decide reaches the RadioButton ancestor, the checked
transition and command delivery take the same Click route as a pointer
activation. The physical hit leaf, initial focus on Show, settled focus
art, current controller profile and button mapping remain open. The default
directional command can first reveal the anchor without moving focus.
Subsequent candidates depend on the current geometry and ancestor search
in the [directional route](sqwt-pointer-route.md#directional-movement-and-anchor-visibility).
The Cycle declaration alone supplies no next-radio rule.

Extract the named files with `xivl extract-resource --as sqwt` and verify
the result with `xivl verify-extraction --source`. Check the cited lines
against those decoded resources. Use Ghidra and LLVM objdump 21.0.0 on the
pinned executable above to trace the constructor calls and dispatched
handlers. Read the cited table cells from PE file-backed sections and
check the targets against the class table catalog. This is a static trace.

### Target Settings anchor and vertical focus

MARKUP. The stock Target Settings form declares no LogicalFocus or Anchor
on the Window or six radios. The selected `common/WINBasis.tpl` is 6278 bytes
with SHA-256
`27d03aca012d1554a3cf8ecd1b5e8da22cc7c815c6f92a1d6d0557dad3bcc5aa`.
Its decoded 6270 bytes have SHA-256
`d3227d9200d301ba715250e393d8e09c0ca2d39080754e1ed517692fa7d50700`.
Its Window template has no named focus assignment. GotKeyboardFocus at
lines 60 to 62 requests a sound. The Target Settings LPB's initializer and
update in the [script contract](https://github.com/XIVLegacy/xivl-client-scripts/blob/5597e3ace51e17e7d81c20741a594e45187012e4/docs/config-target-widget-contract.md#child-shape)
request modal and checked state. It inherits the common BeforeShow and
AfterShow methods, which each return true without a focus request
(`widgetbaseclass_common` decoded lines 955 to 970, Lua payload SHA-256
`7c45426b1a9f168557d84e420c5767c6fdea4abf90b976b546af4e6a5de5f`).
The generic [Show focus step](#window-show-focus-step) can still redirect
to a remembered or eligible element. The [fresh Show](#target-settings-focus-on-fresh-show)
trace identifies a conditional first candidate.

STATIC. The [ordinary mouse hide](../resource/sqwt-combobox-dropdown.md#pointer-open-anchor-reveal-and-the-next-vertical-request)
requests Visibility 0 on Desktop +`0x458` at `0x0091A9F7`. Focus commit
updates the keyboard and anchor recipients without revealing that object.
Layout0 rows 1013 and 1031 request MoveFocus 2 (Up) and 4 (Down). For a
focused BulletControl, cells `0x01083ED0` and `0x01083ED4` select
`0x0091CD60` and `0x0092E650`. This route checks the current AnchorElement
Visibility at `0x0092E672`. When hidden, it requests 2 at `0x0092E684`
and returns no focus candidate at `0x0092E68C`. INFERRED for a retained
radio press focus, admitted hide and no intervening reveal. The first
admitted vertical request can reveal the anchor while keeping the same
recipient. A subsequent request can search only if the reveal committed
and the gate remains open. Layout0 Enter row 11 also supplies SqwtShowAnchor.
An admitted Operate that returns 1 can request the reveal after execution
at `0x0092121F..0x00921246`. If that reveal already committed, the first
following vertical request can search.

STATIC. BulletControl's GotAnchor cell `0x01083F48 -> 0x0092C010` refreshes
IsAnchorWithin through `0x0093D510` and calls its primary
`0x01084034 -> 0x00930C20` with argument 6. The [skin status rule](sqwt-pointer-route.md#sqwtskinstatus)
selects 6 on IsAnchorWithin under the earlier priority gates. The exact
RAB Frame rows for SkinAnchored are `RAB_basis_checked_H` and
`RAB_basis_unChecked_H` in the same style carrier (lines 1884 and 1896).
The installed `common/default.skin` is 141967 bytes with SHA-256
`6788f2986d9cc8aeab83fcdbcf7a9115d3576ecfabf40529cc861f41f0df5640`.
At lines 1594 to 1602 the checked and unchecked H cells take rectangles
`842,777,20,20` and `652,770,20,20` in `common/default.dds` with
HitMargin 2. Condition 6 and the checked image part select these frames
when their style resolves and the status request commits.

STATIC. The same GotAnchor handler also selects a separate Anchor child.
Only the original event source supplies its own +`0x1F4` field at
`0x0092C037..0x0092C049`. FrameworkElement initializes that holder to
null at `0x0092F80F..0x0092F82B`. The Window constructor separately
requests the shared ArrowLeftSide object at `0x00924B4A..0x00924B55`.
The Anchor descriptor `0x0135897C` is in the FrameworkElement property
list at `0x012E0BA8` and has inheritance flags `0x30` at `0x00F21FC9`.
On the [attachment pull](../resource/sqwt-font-property-inheritance.md#inheritance-gates),
its getter reads +`0x1F4` at `0x0092BDDB -> 0x00931E40` and serializes
a nonnull object as pointer text. The setter at `0x0093075B -> 0x009320B0`
passes that text through `0x00916BF0`. The pointer arm `0x009190F0` requires
the current object lookup and Anchor RTTI cast. The admitted inherited
write at `0x009C3820` can preserve the parent's choice on BulletControl.
The GotAnchor selection therefore reads the effective BulletControl
holder, which can carry the inherited arrow. A null effective holder
leaves the visual child empty without closing the visibility gate.

MARKUP. ArrowLeftSide uses `CursorPoint=40,22` in default.style lines 3477
to 3482. Its default.skin sequence at lines 2321 to 2330 loops five 44 by
44 cells, each for 100 ms (atlas rectangles at lines 6 to 20). When the
retained inherited pointer resolves and selection succeeds, the separately
retained arrow can use this stock art. Input slot `0x01083ECC -> 0x0092B070`
can supply BulletControl's clipped left-midpoint plus visual offsets to
the position update at `0x0091B709..0x0091B72A`. The full cursor adjustment,
current pointer map, final animation phase and pixels remain open.

STATIC. With the anchor gate open, `0x0092C920` searches ancestor child
vectors using the original source's geometry. The BulletControl, Grid,
BulletDecorator and RadioButton primary +`0xB4` cells select constant-false
`0x0092A0F0`, so those slots alone do not stop the search. An ineligible
non-tab-stop RadioButton can supply an eligible BulletControl descendant
through `0x0092C837..0x0092C869`. The
[directional scorer](sqwt-pointer-route.md#directional-search)
requires current eligibility and positive candidate geometry after clipping
on its ordinary rectangle branch. Cycle is tested only after a search miss
at the current level.

INFERRED sufficient witness. The authored radios share a column, written
16 by 16 dimensions and the same margin, in successive Auto rows. This
does not establish their arranged rectangles. For a group with the stock
attachments, require the ordinary rectangle path, an arranged height of
16 for each peer and its template search path, a common converted left X,
and unclipped tops Y, Y+22 and Y+44. Require no earlier eligible candidate,
no eligible descendants beyond the three peer BulletControls, and open
focus request gates.
For Down from A, the source sample is Y+12 and the forward candidates are
Y+26 and Y+48, giving scores 12 and 81. B is the strict winner. For
Up from B on the same geometry, A is on the accepted side and C is not.
These example coordinates bound two adjacent movements. No actual retail
row pitch, endpoint wrap, cross-group movement or initial recipient was
measured. The move changes focus. Decide separately submits the selection.

Reproduce the Window template and default skin reads with the SQWT
extraction and replay above. Decode the ConfigTarget and shared widget
LPBs using the script contract's decoder. Compare the cited focus, anchor
and geometry instructions and table cells against the pinned PE.

### Target Settings focus on fresh Show

STATIC for the script requests. Decode these carriers from
`client/script/n1635q` with the script contract's decoder. PCs and prototype
indices are zero based.

| LPB | Raw bytes and SHA-256 | Decoded bytes and SHA-256 |
| --- | --- | --- |
| `7vw413n1635q.le.lpb`, ConfigWidget | 2719, `390ff909c274696fb28d623b59a50659a1e18886922c33775267e55cdd3eb392` | 2706, `2665f1e053d3c3dd3dc3c6d23d92386430d2571f615b3c4cd4c2eb4515eef77e` |
| `7vw413q9s35qn1635q.le.lpb`, ConfigTargetWidget | 3696, `83af3c1cdb51e5643b1f46ca2c332ab4a8048ace53e0a0df4a8410e48464a954` | 3683, `5793aacf72d088d83913583a52f265401bdb2a2aae7532fdecadbdc2910743f7` |
| `65rzqvun1635q_7vww57qvs.le.lpb`, Desktop connector | 213487, `0f8ca1585bb97c40d36cbf120dd3f6fa6351927c4530e3fad76a71582af95425` | 213474, `685a0a6dda2d4ae6fe06a9c684e57efd7e819938e145cb1a4a65df56555bd621` |
| `n1635q89r57y9rr.le.lpb`, WidgetBase | 4080, `aad807a42296e93301582defc8f15e4003b8093af672794282cd54950cc556ad` | 4067, `11e5bab509c4dbbd7e2767d35cdf132a59b5c510c32c2e215f83cac713115140` |
| `n1635q89r57y9rr_7vxxvw.le.lpb`, WidgetBase common | 32996, `c549f746370366f9827570ee22201516e07a05d91829ca643a2e2ec0c73bcf3c` | 32983, `7c45426b1a9f168557d84e420c5767c6fdea4abf90b976b276546af4e6a5de5f` |

ConfigWidget `root/proto2` PC 61 compares the sender to `Button_LockOn`.
PC 68 (decoded byte 1673, CALL A=6 B=5 C=1) requests
`openChildWidget("ConfigTargetWidget",self,true)` with no extra focus
operand. Connector `root/proto536` PCs 0 to 9 copy the parent's widget
index and forward the arguments to `openWidget`. The
[common creation gates](https://github.com/XIVLegacy/xivl-client-scripts/blob/0b934d86878c20ca8dcf8539d90bb54f2046999c/docs/content-director-ui-contracts.md#openwidgetlocal-creation-request)
still apply. ConfigTargetWidget `root/proto0` PCs 49 to 51 request
`setModal(true)` during init. For the admitted new child, connector
`processWidgetCreated` at `root/proto532` PCs 59 to 60 calls its `show()`.
WidgetBase common `root/proto40` PCs 34 to 37 request `Anime=Show` after
enabling input and before the inherited AfterShow method. The installed
form and inherited hooks supply no named first recipient.

STATIC. An admitted Anime request takes the ordinary
[ShowInactive branch](../resource/sqwt-anime-property.md#show-and-hide-routines).
It requests Visibility at `0x00925B17`, calls Window selection and focus
at `0x00925B23`, then can raise the native Shown event at `0x00925B85`.
The selected WINBasis template starts its OpeningAnimation on Shown.
The later `UILuaCommands.Shown` completion (template lines 9 to 21) has a
separate clock and delivery gate.

STATIC. ConfigWidget and ConfigTargetWidget `root` PCs 3 to 6 declare
`WidgetBaseClass` as the base. The inherited `_onInit` at WidgetBase
`root/proto0` PCs 83 to 86 calls `initCommon` before subclass init at PCs
90 to 95. The common `getWindowName` at `root/proto4` PCs 3 to 24 splits
the retained two-part `Window_` names and returns the second part. Both
stock roots take the non-Desktop arm of `initCommon` at `root/proto0`
PCs 71 to 77, requesting `setModalGroup(1)`. `root/proto75` PCs 0 to 3
forward that value to `setProperty("SqwtModalGroup", value)`. The separate
draw priority request at PCs 78 to 80 writes `SqwtDrawOrder` through
`root/proto147` PCs 0 to 3. See the [same inherited group writer on Main
Menu](sqwt-pointer-route.md#stock-main-menu-and-actionmenu-group).

STATIC for the native registration and scan. The Window constructor
supplies modal group 0 and order 0 at `0x00924A75..0x00924A8C` and
`0x0092499F..0x009249BB`. The Target Settings form and template omit both
overrides. After the inherited write succeeds, the current group of the
child is 1 and its modal order stays 0. With activation admitted and
focus outside, Show registers under that current group at
`0x009237E6..0x0092380D` through `0x009231F0` with byte 1. An equal-order
insertion goes after the other equals. The [reverse modal
scan](sqwt-pointer-route.md#consulted-modals) tries group 0 before the
child's registered group 1. If group 0 has no eligible blocker, the child
can precede an already registered equal-order parent in group 1. The
selected Focusable Window can issue the focus request at `0x00923889`.

STATIC for the constructor and traversal rules. Window clears IsTabStop
at `0x00924B5A..0x00924B60`, so its mode-0x0F helper descends at
`0x0092E635` with the constructed value retained. The outer focus request
checks for a remembered recipient at `0x0091E50C..0x0091E5F9`. With no
usable recipient, `0x0092E020` scans the current logical children. Its sort reads
the primary +`0xE8` key through `0x0092D8A5..0x0092D8AB`. Grid, StackPanel,
ContentPresenter, Border, BulletDecorator and BulletControl use
`0x00929EB0`, which returns 1. RadioButton and TextBlock read their Control
holder through `0x00936F60`, with the default 1 supplied at
`0x00938DD1..0x00938DE8`. The installed declarations retain those defaults.
These sibling sets are within the 2-to-32-item `0x00932640` sort arm, which
preserves equal-key insertion order. Mode 0x0F keeps that order while the
focus-within rotation condition at `0x0092E0B1` is clear.

INFERRED for the retained stock tree. WINBasis lines 2 to 5 put the form
Content under the template's sole Grid_Content and ContentPresenter.
The [logical attachment rules](#attach-rules-by-child-kind) join that
presenter to the form Grid at line 12. The header Grid at lines 19 to 27
has only two Borders and a TextBlock, each with Focusable false. Next the
StackPanel at line 28 supplies the first group Grid at line 29. Its
leading Border and TextBlock (lines 40 to 41) have no eligible descendant
and fail their own focus gates. The
[constructed exclusions](../resource/sqwt-commonask-initial-focus.md#current-traversal-order-and-predicates)
also apply to the intervening panels and presenters. At line 42 the first
RadioButton, `RadioButton_OperationType_A`, fails IsTabStop, so the search
descends through its BulletDecorator and Grid to its Focusable, tab-stop
BulletControl. With the graph and visibility and enable gates retained,
that leaf precedes the other radios, toggles and footer. The search does
not consult its checked value.

STATIC. The Show requester is the Window. A different candidate returned
in `0x0091E60B..0x0091E62F` receives its own focus request. When the
Window's retained logical parent is the registered Desktop,
`0x0091C370` derives the Window input as the scope key. A successful leaf
request gives the scope pair the BulletControl
recipient and publishes its input interface at `0x0091E75C`. The
[focus scope route](sqwt-button-focus-recipient.md#selection-rule) then
uses the retained pair for a later untargeted key command. A remembered
recipient on reopen, a failed preview gate or a later focus transfer can
produce a different result. The commit establishes the anchor recipient
but does not set AnchorElement Visibility. The opener's input binding
or another prior visibility request can affect the first direction key.
Live focus, anchor visibility and later key admission remain unobserved.

Reproduce the LPB instructions with the decoded carriers and the stock
graph with the form and template extraction above. Compare the candidate
dispatch, order and focus publication in the pinned PE before applying the
fresh-scope premises.

## Strict link count

For a header press, from the press to the script seeing `ItemListWidget` hold
keyboard focus, three links are unproved:

1. **L**: the live templates on the header chain are the ones read, and its
   elements keep the listed focus values.
2. **H**: each header presenter shows the member ContentLabel.
3. **J7**: nothing moves the script visible recipient out of the widget before
   the TabChanged callback reads it.

Two additional premises are assumed and are not among the three:

- The ancestor search `0x0092B150` accepts no element above the Window, since
  the parents above it were not read.
- The widget's `_onInit` operand names `ItemListWidget`, so that its form is the
  [script form load](#load-scope-identity) of `ItemListWidget.form`.

The other case conditions are not counted. A client that moves item list keyboard
focus on this press follows an INFERRED rule and not a retail observation. This
chain does not name the receiving element.

## Open items

| Item | Tier | Missing step |
| --- | --- | --- |
| Live templates and focus values on the header chain (L) | INFERRED | Template property and resource lookup, replacement templates, the viewer placement calls and runtime focus flag writes |
| Header content element (H) | INFERRED | Markup application of the `Header` attribute, later `@` resolution and runtime Header writes |
| No focus move before the callback (J7) | INFERRED | The [J7 contents](#j7-contents) |
| First recipient after show | INFERRED | The `LogicalFocus` name lookup during initialization |
| Element that holds focus after a press or a show | UNKNOWN | Live route pair, row materialization and descendant order |

A live walk that would test the chain is to focus another widget, press an item
tab header and observe whether the list contents follow. The script requests
the new list only when its focus query does not return exactly false.

## Reproduction

1. Check the executable and markup digests.
2. Disassemble `0x0091E3E0..0x0091E89E`, `0x0091B890..0x0091B9C6`,
   `0x0092EB90`, `0x0092EA10`, `0x0092E650`, `0x0092B150`, `0x00923D10`,
   `0x009237D0`, `0x00925AA0`, `0x0092E880`, `0x00930E60` and `0x0093FD70`.
3. List cross references to `0x01356FCC`, `0x01357020`, `0x01359450`,
   `0x013596E0`, `0x013595B4`, `0x0091B890` and `0x00538760`.
4. Decompile `0x005359D0`, `0x005358C0`, `0x00535780`, `0x00535700`,
   `0x008CF900`, `0x0096E580`, `0x00947040`, `0x00538760`, `0x005387F0`,
   `0x0096BA70` and `0x00538B70`. Disassemble `0x005377C0..0x005378E1`,
   `0x0096A50D..0x0096A518`, `0x0096A889..0x0096A8A2` and
   `0x0053894C..0x00538963`. List the direct calls of `0x0096E580`,
   `0x00538760` and `0x00542410`.
5. Read the focus writes at the addresses in the
   [constructed values](#constructed-focus-values-on-the-header-chain) table,
   including the register value pushed at each call.
6. Decompile `0x0096A580`, `0x0096A4C0`, `0x009467D0`, `0x009472C0`,
   `0x00946940`, `0x00946830`, `0x009313C0`, `0x0099D830`, `0x00995650`,
   `0x00935160`, `0x00935980`, `0x009349B0`, `0x00934A50`, `0x0092B340`,
   `0x00960870`, `0x009BB450`, `0x009C3FE0`, `0x009C3BD0`, `0x009BC1A0`,
   `0x0096CA50`, `0x0096D140` and `0x00971EF0`. Disassemble
   `0x009955B0..0x009955F5`, `0x0099D0A0..0x0099D117` and
   `0x0096DB8E..0x0096DB9D`.
7. Disassemble `0x0096CB59..0x0096CB67`, `0x0096CCA8..0x0096CDCA`,
   `0x0096C710..0x0096C85D`, `0x0096C960..0x0096C987`,
   `0x0096CEA0..0x0096CF4B` and `0x009162D0..0x0091630A`. Decompile
   `0x00936700`, `0x0096C390`, `0x0096C4F0`, `0x009354E0`, `0x00935D40`,
   `0x00935810` and `0x00934DD0`. Compare the ContentLabel and Control tables.
8. Decode the three markup files and check the cited nesting and attributes.
9. Decode the script resources with
   `xivl-client-scripts:tools/retail_script.py:decode_lpb` and check the
   [script load](#load-scope-identity) prototypes. Disassemble
   `0x00537D50..0x00537DDB`.

Retail bytes, decoded markup and decompiled bodies stay outside the
repository.
