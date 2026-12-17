# Sqwt style animation reverse binding

A `OneWayToSource` binding can carry an animation property back to the
control that owns its style. The checked `TemplatedParent` chain for a
style's `DoubleAnimation` goes through its storyboard, action, and trigger.

## Input and method

The input is FINAL FANTASY XIV 1.23b `ffxivgame.exe`, build
`2012.09.19.0001`, PE32 x86 little endian, 15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Addresses are VAs at image base `0x00400000`. Ghidra CLI queries locate the
calls and tables. LLVM objdump 21.0.0 decodes the selected instructions,
and original PE section reads verify strings and dispatch cells. The
selected declaration is recorded in the
[ActionMenu TimerIcon style](action-menu-timer-icon-style.md#observed-form-and-style-declarations).

## OBSERVED templated parent for a style animation

For `TemplatedParent`, the generic binding parser calls the attribute
receiver's virtual `+0x24` and uses its return as the source object at
`0x00911C04..0x00911C28`. See the
[binding source arms](sqwt-binding-source-arms.md#pre-parser-arms).

| Locator | Observation |
| --- | --- |
| `0x00F21FE0..0x00F21FF9`, `0x00930463..0x00930475`, `0x00930A84` | `Style` descriptor `0x01358A30` has index 15. The FrameworkElement setter subtracts two from the index and selects `0x0093077B`. |
| `0x0093081A..0x00930833`, `0x0099B450` | The allocation path passes the control receiver to `0x009A6230`. Its base constructor stores that receiver at Style `+0xC8`. The materializer `0x0099AF80` passes the stored owner to `0x0096A610`. |
| `0x009497A7..0x009497B4`, `0x009C2694..0x009C2697` | The `Trigger` markup path passes the Style and its `+0xC8` owner to `0x009B0990`. The TriggerBase constructor reached through `0x009B1BD0` stores them at Trigger `+0x3C` and `+0x40`. |
| `0x00949970`, `0x0106DA5C`, `0x0094EB10..0x0094EB5A` | Before reading the `BeginStoryboard` contents at `0x0094998D`, the markup path adds the action to Trigger's collection at `+0x5C`. The collection holds Trigger's `+0x18` subobject at collection `+0x1C` (`0x009B1C8A`). Collection cell `0x0107D50C` selects `0x009B2170`, which copies this pointer to the action at `+0x40`. |
| `0x00949D8C..0x00949D93`, `0x00949EA4..0x00949EB9` | The markup path adds Storyboard to the action's collection at `+0x44`, and DoubleAnimation to Storyboard's collection at `+0x130`. Both call `0x0094E2B0` before loading the respective contents at `0x00949DC3` and `0x00949EE9`. |
| `0x0094D7A5`, `0x009CAEAD`, `0x0106D718` | The respective collections hold the BeginStoryboard `+0x18` subobject and the Storyboard pointer at collection `+0x20`. Collection `+0x0C` selects `0x009AC430`, which copies that owner into the added timeline at `+0xE0`. |

The DoubleAnimation markup attribute handler in cell `0x0106DC68` uses
the animation at markup `+0x74` at `0x00946C29`. Its helper `0x00946A30`
passes the attribute to the generic property setter `0x00912850` at
`0x00946A8B`.

The DoubleAnimation, Storyboard, and BeginStoryboard dependency-object
tables use `0x00910AB0` for virtual `+0x24` at `0x0107DCF8`,
`0x0107C350`, and `0x0106D7BC`. This method calls the receiver's virtual
`+0x0C`, then calls the returned parent's virtual `+0x24` if non-null.
For the two timelines, `+0x0C` is `0x009AC410`, which reads `+0xE0`.
For the action subobject it is `0x009ADC90` at cell `0x0106D7A4`, which
reads subobject `+0x28` and returns Trigger's `+0x18` subobject. Trigger
virtual `+0x24` at `0x0107D0C0` selects `0x009C24E0`, which reads
subobject `+0x28`, the owner stored at full Trigger `+0x40`.

The resulting source on this construction path is the style's control
receiver. For the checked ActionMenu declaration, that receiver is a
TimerIcon when its style is materialized through this path.

## OBSERVED listener and reverse transfer

The binding constructor `0x00912340` recognizes `OneWayToSource` at
`0x01068414` and writes mode 3 to Binding `+0xA4` at `0x00912733`.
The property receiving the binding is the target. Binding `+0x44` and
`+0x60` hold the target object and descriptor. `+0x3C` and `+0x5C`
hold the source object and descriptor.

On the immediate attach path at `0x009127D8..0x009127EC`, `0x00911F50`
resolves the source Path. For a simple name, `0x00910F60` keeps the supplied
source object in its object output and resolves the property descriptor.
`0x00911F50` stores that descriptor at Binding `+0x5C` (`0x00912128`).
`0x00911ED0` registers the binding for the target descriptor and for the
resolved source descriptor through `0x00911E40` and `0x00914250`. The latter
inserts a descriptor and binding pair through `0x00913C10` in the object's
listener container at `+0x18`.

| Locator | Observation |
| --- | --- |
| `0x00911525`, `0x01079CE0` | Property notification calls registered listeners through virtual `+8`. Binding uses `0x00998A40` there. |
| `0x00998A41..0x00998A6B`, `0x00998AC8`, `0x00998AA3..0x00998AB4` | With both object and descriptor pairs populated, mode 3 checks the changed descriptor against target `+0x60` and the sender against target `+0x44`. A match dispatches Binding `+0x14`. |
| `0x01079CEC`, `0x00998B40..0x00998B65` | Binding `+0x14` selects `0x00998AD0`. With converter `+0x4C` null, it reads the target through `0x00911020` with flag 0. On success it passes the returned text to source property setter `0x00912850` with flag 0. |

The deferred branch at `0x009127F7..0x0091282D` can retain a binding in the
target's `+0x14` list. The separate activation method `0x00912190` visits
registered bindings and attempts to attach deferred bindings. It calls
`+0x0C` for registered and successfully attached entries. For Binding,
`0x01079CE4` selects `0x00999350`. Its mode-3 cell `0x009993BC` selects the
branch that can request a reverse transfer at `0x009993A6..0x009993AC`.

## Boot progress template and style owners

The standard and .sd boot progress carriers declare separate TextBlock
and Label owners. The TextBlock selects a ControlTemplate with a
ContentPresenter. The Label selects the Style that holds the reverse
binding.

| SQWT file under `system/bootup` | Encoded bytes and SHA-256 | Decoded bytes and SHA-256 |
| --- | --- | --- |
| `Progress.form` | 4109, `05eb74b42abb67e598bcd30baa44219cda1377483703e5c933ba3d4cfc1c766c` | 4101, `0960cecf598d060fdaf6672a883c9ec5c4a488c598338de7c429bce9d37cd519` |
| `Progress.tpl` | 6541, `c9ceb3011f142d7605f8aaf38a80a02a4210cba848306acb1576f7b7ef8e8e7e` | 6533, `652e3831f3f609d91b79a50f7103f656354206ae9d8bdd7c7edced6bf84d4af7` |
| `Progress.sd.form` | 4116, `9bb774bbce6c0a6771647b985fc0686f393c46c460d568b087190b27f12f61bc` | 4108, `1aa5d04387a91e339f81b966af65ec75bc274a416b14e2804ec6c05eebf431b2` |
| `Progress.sd.tpl` | 6736, `4ea8ec9617bddc01da995e9e3f17f926691a5351a8a678f11d8184c4d688695a` | 6728, `1fe3dbe5b160c6a0662e11ff8c7c89789da770ff6fb81ff238199fce96284fa1` |

Decode each SQEX payload in memory with
`xivl-tools:tools/blowfish.py` using the exact basename, then enumerate
the ElementTree in zero-based preorder including the root. In each
template file, the TextBlock at node 47 selects the TextBlock-targeted
template at node 1. That template has command triggers and a
ContentPresenter at node 11. In each form, the Label at node 31 selects
the Label-targeted Style at node 48 of its template file. The Style's
`IntData.Value3` Trigger holds the DoubleAnimation at node 53. It declares
`Canvas.Left` as the animation target property and binds `To` in
`OneWayToSource` mode to the templated parent's `IntData.Value3`.
The Trigger declares `Property` with no `Value` attribute or child.

Original PE reads identify the animation's `To` literal at
`0x0107DC10` and its descriptor `0x01362180` at
`0x00F298B0..0x00F298C9`. The constructor associates it with the
endpoint initialized to the sentinel described in the
[DoubleAnimation clock contract](sqwt-double-animation-clock.md#setup-current-value-and-repeated-begin).
LLVM objdump and ghidra-cli agree that the setter arm at
`0x009B510F..0x009B5136` passes descriptor `0x01362180` and receiver
storage `+0x138` into the textual float setter `0x0098A8B0`.

On the checked Style ownership path, the reverse transfer therefore
requests the Label's `IntData.Value3` write from the animation's `To`
when its target getter returns a value. The selected TextBlock's
[measure and draw slots](sqwt-textblock-padding.md#textblock-measure-and-draw)
carry its own text-run work. The actual assignment and visual traversal
of the selected Progress template remain open.

### OBSERVED endpoint read and integer write request

`To` has descriptor index 1 at `0x00F298BF`. Getter registration at
`0x00F299C7..0x00F299E2` stores `0x009B4CE0` in metadata
`0x013622A0 + 0x20`. The metadata table's cell `0x0107DD40` selects
`0x009A71C0`, which calls that getter through `+0x20`. The getter's
index-1 cell at `0x009B4DE0` selects `0x009B4D0D`. The arm formats
animation `+0x138` with `0x00988D50` and reports success.

The constructor passes `10000000.0` from `0x0107DAD0` to that slot's
initializer at `0x009B54A9..0x009B54C9`. Reading the endpoint while that
value is retained yields the text `PositiveInfinity`.
[Special float values](sqwt-binding-converter-parameter.md#special-float-values).

With the source descriptor resolved and no converter, the reverse transfer
passes the successful getter's text to the source setter. The
`IntData.Value3` metadata initializer at `0x00F26DC0..0x00F26DD4` assigns
`0x0095EAC0` as the writer at `0x0135FA24`. That writer reaches the same
preprocessing, integer converter and changed-value gate as
[`IntData.Value1`](sqwt-qualified-property-lookup.md#a-concrete-attached-provider).
On an unchanged-wrapper pass, `PositiveInfinity` supplies no digit to the
signed converter, which returns zero.
[Signed numeric conversion](sqwt-markup-font-numeric-properties.md#fm-03-preprocessing-and-signed-numeric-conversion).

### OBSERVED qualified source and equal write

The qualified `IntData.Value3` path takes the global prefix probe at
`0x00912799..0x009127D4`, using the cleared auxiliary hash from the
[name constructor](sqwt-qualified-property-lookup.md#generic-descriptor-and-case-handling).
With a zero-key miss and a nonnull Label owner, the immediate attachment at
`0x009127E5..0x009127EC` reaches `0x00911F50`.

For the attached-register fallback, `0x00910F70` initializes the receiver
output with the Label. The miss arm at `0x00910FEA..0x00910FF6` calls
`0x0095EF70` with the descriptor output only. That helper selects a
context register by the full name key. Its recursive lookup at
`0x0095F009..0x0095F012` uses the attached property's receiver and the
register's suffix key, with no receiver output. Metadata `0x0135FA04`
registers one descriptor from array `0x012E6F48`. The array holds
`0x0135F9E0`, the full `IntData.Value3` descriptor. The selected lookup
at `0x00966044` compares the suffix hash for a qualified entry.
`0x00910B60` returns the full descriptor through its output argument.
The caller at `0x00912115..0x00912128` therefore retains the Label in
Binding `+0x3C` and the full descriptor in `+0x5C` on this path.

The first write on an otherwise unset Label slot can therefore reach its
attached holder with zero, if the endpoint is still unset and preprocessing
preserves the getter wrapper. The attached holder starts at integer zero.
[Attached integer defaults](sqwt-qualified-property-lookup.md#actionmenu-button-integer-data).
An admitted equal write at `0x0095E257..0x0095E259` skips the notification
at `0x0095E274`. A delivered matching property event with an empty
comparison wrapper skips the value comparison in the
[Trigger callback](sqwt-window-trigger-order.md#property-trigger-and-shared-event-flags).
This establishes a conditional attachment and notification result. The
concrete startup write order and subsequent trigger actions remain open.

### OBSERVED phase writer and endpoint setters

The Progress owner table at `0x010519A0` has complete-object locator
`0x011711DC` and type descriptor `0x012D6838`, with RTTI
`.?AVProgress@Bootup@Menu@Main@Application@@`. Its `+0x24` cell
`0x010519C4` selects `0x00882ED0`, which passes the Progress form path
to the loader at `0x00882F19`. Its `+0x10` cell selects `0x008834D0`.
That path looks up `Label_ProgressTitle` with output at owner `+0x1C4`
through `0x0088351E..0x00883543`. The name matches the Label at node 31
in both form carriers.

Phase update `0x008833B0` selects a record from the 23 triples at
`0x01051638..0x0105174B`. A selected record with a positive third dword
can reach `0x00883160` at `0x008834BB`. The writer's positive ordinal
branch formats record `+4` as decimal at `0x0088325E..0x0088326E`.
At `0x008832BB..0x008832CD` it requests a flag-0 `IntData.Value2` write
on the Label retained at owner `+0x1C4`. The selected records with positive
ordinals cover 1 through 10.

Both style carriers have ten `IntData.Value2` equality triggers at even
ordinals 54 through 72. Their child Setters target the named animation's
`To` property. This identifies a phase-driven producer of endpoint write
requests after form construction.

### OBSERVED named setter traversal

The Setter action table's `+8` cell `0x0107D5F8` selects `0x009B22C0`.
With a valid event source and a nonempty target name, it calls the
dependency name search at `0x009B2345` with parent fallback enabled.
A hit supplies the receiver of the flag-0 property write at `0x009B2395`.
[Setter action call contract](sqwt-is-enabled-literal-setter.md).

The name search from the Label can reach its installed Style's timelines.
Label child count and access helpers `0x00937170` and `0x00937140`
include the counts and children returned by `0x0092C2F0` and
`0x0092D680`. The latter pair reads the Style at Label `+0x1FC` and
enumerates the trigger list at Style `+0x2C/+0x30`, returning the matching
trigger's dependency subobject. The relevant child cells are:

| Owner | Child access | Child count |
| --- | --- | --- |
| Trigger | `0x0107D0AC -> 0x009B1A90` | `0x0107D0B0 -> 0x009B1570` |
| BeginStoryboard | `0x0106D7A8 -> 0x009AF8A0` | `0x0106D7AC -> 0x009AF6D0` |
| Storyboard | `0x0107C33C -> 0x009CAE30` | `0x0107C340 -> 0x009CAB20` |

Those visits expose the trigger's actions, a BeginStoryboard's storyboards,
and a Storyboard's timelines to `0x00910A10`. A retained timeline with the
requested name key can supply the receiver of the animation `To` setter.
That result requires the current Style and its children, a matching name,
and delivery to the Setter action. The first actual match, notification
ordering and animation start remain unobserved.

### OBSERVED changed endpoint notification

The named Setter's flag-0 request reaches the `To` arm at
`0x009B510F..0x009B5136` after property resolution. That arm supplies
descriptor `0x01362180`, callback `0x009B4E40`, zero receiver adjustment
and a final notification byte of one. Textual scalar setter `0x0098A8B0`
preprocesses and converts the text, then forwards the scalar and these
arguments to `0x009B9320` at `0x0098A927`.

After the holder admission branches, the comparison at
`0x009B9373..0x009B9384` takes the equal ordered branch to
`0x009B93B1`. This branch skips both the store and callback. A changed
finite value takes the store at `0x009B938A` before the final-byte check
and notification call `0x009B93A4 -> 0x00953BA0`. The notification helper
constructs the descriptor event at `0x00953C18`. Its constructor puts
`To` at event `+0x70` and the notification argument in event `+0x78`
mask `0x02` at `0x005903F8..0x00590413`.

The helper invokes the supplied callback at `0x00953C36`.
`0x009B4E40` first calls the current animation's virtual `+0x18` at
`0x009B4E4E`. Cell `0x0107DCEC` selects `0x009AC500`. The `To`
descriptor bypasses its two specialized arms and takes the generic event
handler at `0x009AC613`. The notification mask admits listener dispatch
at `0x00912B69`. A retained matching mode-3 entry then reads the already
stored endpoint and requests the owner's integer property write through
the reverse transfer described above.

The animation setter and the destination integer setter each have
their own equal-value gate. A changed float can reach the reverse
transfer without changing the destination integer after text conversion.
This is the direct notification route, conditional on the admitted
setter and retained binding. The first Progress activation and
BeginStoryboard delivery remain unobserved.

### OBSERVED phase presentation requests

A selected phase record with positive third dword takes the presentation
branch at `0x00883464`. If owner `+0x200` differs from one, the branch
stores one and calls `0x006A4D60(1, 1, 0)` at `0x00883483`. That
helper sets owner byte `+0x35` and checks its retained pointer
`+0x1B4` and that object's `+0x2C`. On the admitted path it calls
`0x0096DE30` with the last two arguments. A nonzero returned byte
selects the owner's virtual `+0x18` at `0x006A4D94`.

If the selected third dword differs from the previous record's, the
phase updater copies it to owner `+0x1F8`. It sets owner `+0x1F0` to
two and calls `0x00883050` at `0x008834A2`, then sets the field to one
and calls again at `0x008834B3`. These calls precede the ordinal
writer call at `0x008834BB`.

Initialization at `0x00883558..0x00883596` finds `TextBlock_Title`
for owner `+0x1C0`. When `+0x1F4` is zero and `+0x1F0` is one,
`0x00883119..0x00883143` passes that retained TextBlock and
`Text_FadeIn` from `0x0105192C` to `0x006A4ED0`, then sends
`+0x1F8` and the TextBlock to `0x006A4760`. The latter formats the
decimal reference with `@%d` from `0x00FCFC94` and passes the result
to the TextBlock setter at `0x006A47D6`. On the separate positive
ordinal branch, the transition of owner `+0x204` to one can send
`CreateNewChara` from `0x01051908` to the retained Label before the
ordinal property write.

These are the bounded requests and call order for the selected branches.
Their first live execution, successful window activation and draw
remain unobserved.

### OBSERVED phase indicator style requests

Progress initialization reads the ten name pointers at
`0x012D6808..0x012D682F`. It passes each name and its output slot
at owner `+0x1C8` plus four times the zero-based index to the Border
lookup at `0x008835D7`. The loop advances both pointers by four at
`0x008835E9..0x008835F5`.

For the checked positive ordinal range of one through ten, the loops
at `0x008831E6..0x00883253` request index 2 for earlier Borders, 1
for the selected Border, and 0 for later Borders. Each call uses its
retained Border and passes the index to `0x00882FD0`. The helper reads
the name pointer at `0x012D67FC + 4 * index` at `0x00882FFC` and passes the
resolved text with flags 0 and 1 to the Border setter at `0x00883023`.

| Index | Literal VA | SqwtStyle name |
| --- | --- | --- |
| 0 | `0x0105174C` | `Border_ProgresCheckNot` |
| 1 | `0x01051764` | `Border_ProgresCheckNow` |
| 2 | `0x0105161C` | `Border_ProgresCheckClear` |

The called wrapper `0x0092F4C0` supplies the SqwtStyle descriptor
`0x01358958` and holder `+0x228`. A changed admitted name can queue
style application through the shared
[style name request](sqwt-font-property-inheritance.md#style-name-request).
The ten Border lookups must succeed and their indicator parent must be
visible for these requests to affect a drawn indicator.

### OBSERVED standard creation selectors

Wrapper `0x006A9C20` adds `0x238` to its receiver and tail-calls
the Progress updater at `0x006A9C26`. The selected WorldSelection
after-Show path reaches the wrapper at `0x0086D1D8`, passing its
manager at phase `+0x224` and the selector read from manager
`+0x1C98` by `0x006A9BE0`. The comparison at `0x0086D1CC`
bypasses that call for selector `0x19`. A separate path with the
manager as receiver pushes `0x15` and calls the updater directly on
manager `+0x238` at `0x006AFED8..0x006AFEE0`.

The retained records at `0x01051638..0x0105174B` are triples of
selector, indicator ordinal and caption reference. Match the
[standard creation phase selectors](../input/sqwt-creation-menu-pointer.md#standard-creation-phase-destinations)
to the following rows. The phase updater reads the third dword for
the caption, and the ordinal writer reads the second for the
indicator.

| Selector | Standard phase | Indicator ordinal | Caption reference |
| --- | --- | --- | --- |
| `0x0C` | Race | 1 | 100502 |
| `0x0D` | Tribe | 2 | 100503 |
| `0x0E` | Template | 3 | 100515 |
| `0x0F` | Appearance | 4 | 100504 |
| `0x11` | Class type | 5 | 100506 |
| `0x12` | Class | 5 | 100506 |
| `0x13` | Birthday | 6 | 100505 |
| `0x14` | World selection | 7 | 100514 |
| `0x15` | Name | 8 | 100507 |
| `0x16` | Location | 9 | 100508 |
| `0x17` | Decision | 10 | 100516 |

The records determine requested values once the selector reaches the
updater. Completion timing and actual draw remain conditional on the
current loaded form and the admitted Show and storyboard paths.

### OBSERVED creation presentation carriers

The standard WorldSelection after-Show call at `0x0086D1D8` and the Name
admission at `0x006AFED3` followed by the Progress call at `0x006AFEE0`
reach the common Progress updater. Its separate state helpers request
Hide through `0x006A4DB0` when `0x00882F40` clears a nonzero `+0x200`,
and request Show through `0x006A4D60(1,1,0)` when `0x00882F60` changes
`+0x200` to one. These calls have the shared window admission guards.

Both decoded Progress form roots declare `IsEnabled=False`,
`IsTabStop=False`, `Focusable=False` and `IsHitTestVisible=False`.
The standard form's `Label_ProgressIcon` declares `VisualOpacity=0`.
Both templates supply `FadeIn_Icon` and `FadeOut_Icon` on
`ControlTemplate_ProgressIcon`. The separately retained
`Label_ProgressTitle` owns the ordinal style. The SD form collapses
that Label. Delivery of the icon commands in the native creation route
remains unobserved.

TribeStatus is a separate owner constructed at BootupManager `+0x9C0`
at `0x006B332E..0x006B3334`. Its constructor loads the path at
`0x0104BAA4` at `0x008631E2..0x008631FC`.
The installed `charactercreation/TribeStatus.form` is 10495 bytes,
SHA-256 `975d364b9d01b27ae56727f275fcc1dcaae9a5a69b82863310f6d1ea8a88a7c9`.
Its root `Window_CharacterStatus` declares top-left Margin
`30,120,0,0` and `IsHitTestVisible=False`. The owner binds parameter
and element-value TextBlocks through its
[text binding and update path](#observed-tribestatus-text-updates).
`0x006A9645..0x006A964C` requests Hide for that embedded receiver.

The installed `charactercreation/Status.form` is a distinct 5381-byte
carrier, SHA-256
`5ce6f958456d1fd6e064011283cfbaab324dcf5ec0bf4fb06468562fba0a79e4`.
Decoded in the same way, its `Window_Status` declares Margin
`5%,10%,0,0`. A case-insensitive scan of the pinned PE's file-backed
sections found no complete `charactercreation/Status.form` path in
ASCII or UTF-16LE with either slash convention. Its suffix occurs
inside the TribeStatus literal. This scan leaves constructed paths,
attachment and live visibility open. The adjacent CharacterStatusWindow
owner at BootupManager `+0xBC0` has a separate slot 9 target
`0x00884940`, which loads `CharacterSelection.form`.

### OBSERVED TribeStatus text updates

The owner constructor writes table `0x0104C400` at `0x008631D0`.
Its slot 4 cell `0x0104C410` selects `0x00869DD0` during shared
form completion at `0x006A5077..0x006A507F`. The binder requests
these names and clears two slots explicitly.

| Owner offsets | Binding names in ascending offset order | Binder range |
| --- | --- | --- |
| `+0x1C4..+0x1D8` | `TextBlock_Parameter_` with suffixes STR, VIT, DEX, INT, MND, PIE | `0x00869DF8..0x00869F71` |
| `+0x1DC` | Null slot | `0x00869F72` |
| `+0x1E0..+0x1F4` | `TextBlock_ElementValue_` with suffixes FIRE, ICE, WIND, EARTH, THUNDER, WATER | `0x00869F7C..0x0086A0EF` |
| `+0x1F8` | Null slot | `0x0086A0F0` |

The manager wrapper at `0x006A9810` adjusts the receiver by `+0x9C0`
and jumps to `0x00863280`. Ghidra xrefs and a direct call scan of
`.text` identify these two callers.

- Tribe preview `0x00863130` looks up the
  [tribe record](../input/sqwt-creation-menu-pointer.md#standard-tribephase-row-captions)
  from the current race key and row tag. At `0x00863179..0x00863182`,
  it passes that record's dword `+0x00` to the wrapper.
- Decision summary after-Show `0x008689D0` looks up its draft's tribe
  key at `0x00868A19..0x00868A36` through `0x006A9940`. At
  `0x00868D50..0x00868D5D`, it passes that record's dword `+0x00`
  to the wrapper, before its own `MenuExpOpen` request.

At `0x008632C4`, `0x006A97F0` returns `0x012BE318 + index * 0x3C`.
Reading the pinned executable's file-backed data at that address yields
fifteen consecutive records with indices 0 through 14 in dword `+0x00`.
The update loop at `0x008632C9..0x0086333F` walks fourteen dwords
starting at record `+0x04` and fourteen pointers at owner `+0x1C4`.
It skips a null pointer. Otherwise it formats the dword with `%d`
from `0x0104BAD8` and calls the text setter at `0x0086331D`.

The binder and updater establish the bound fields and value source.
Phase-specific Show, desktop attachment and live visibility remain open.

### STATIC TribeStatus value table

The record index passed to the wrapper is dword `+0x00` of the tribe
record. The fifteen `0x2C`-byte tribe records at `0x012BEAF0` carry
indices 0 through 14 in dword `+0x00` and tribe keys 1 through 15 in
dword `+0x04`, so the index is the tribe key minus one. The fifteen
`0x3C`-byte value records at `0x012BE318` read as follows from the
file-backed `.data` section. Dwords 0 through 5 of a record's fourteen
bind STR through PIE and dwords 7 through 12 bind FIRE through WATER.
Dwords 6 and 13 meet the two null owner slots and hold 90 in every
record.

| Index | STR | VIT | DEX | INT | MND | PIE | FIRE | ICE | WIND | EARTH | THUNDER | WATER |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 16 | 15 | 14 | 16 | 13 | 16 | 16 | 13 | 15 | 15 | 15 | 16 |
| 1 | 16 | 15 | 14 | 16 | 13 | 16 | 16 | 13 | 15 | 15 | 15 | 16 |
| 2 | 18 | 17 | 15 | 13 | 15 | 12 | 15 | 16 | 14 | 14 | 18 | 13 |
| 3 | 14 | 13 | 18 | 17 | 12 | 16 | 12 | 14 | 18 | 17 | 14 | 15 |
| 4 | 14 | 13 | 18 | 17 | 12 | 16 | 12 | 14 | 18 | 17 | 14 | 15 |
| 5 | 15 | 14 | 15 | 18 | 15 | 13 | 14 | 16 | 12 | 17 | 15 | 16 |
| 6 | 15 | 14 | 15 | 18 | 15 | 13 | 14 | 16 | 12 | 17 | 15 | 16 |
| 7 | 13 | 13 | 17 | 16 | 15 | 16 | 14 | 13 | 15 | 16 | 17 | 15 |
| 8 | 13 | 13 | 17 | 16 | 15 | 16 | 14 | 13 | 15 | 16 | 17 | 15 |
| 9 | 12 | 12 | 15 | 16 | 17 | 18 | 17 | 12 | 16 | 18 | 15 | 12 |
| 10 | 12 | 12 | 15 | 16 | 17 | 18 | 17 | 12 | 16 | 18 | 15 | 12 |
| 11 | 16 | 15 | 17 | 13 | 14 | 15 | 18 | 15 | 13 | 15 | 12 | 17 |
| 12 | 13 | 12 | 16 | 14 | 18 | 17 | 13 | 18 | 15 | 14 | 16 | 14 |
| 13 | 17 | 18 | 13 | 12 | 16 | 14 | 13 | 17 | 17 | 12 | 13 | 18 |
| 14 | 15 | 16 | 12 | 15 | 17 | 15 | 18 | 14 | 16 | 13 | 14 | 15 |

The updater formats each value with `%d`, so a panel shows the plain
decimal text of its cell. Reproduce the cells with LLVM objdump on the
executable identified above. No Show caller of the embedded form was
found, so the phases that display it remain open.

### OBSERVED indicator command sender and earlier phase requests

The authenticated standard and SD templates identified above supply the
indicator commands through `ControlTemplate_Progress`, selected by the form's
`Label_ProgressTitle`. In each template, zero-based preorder node 27 is the
`CreateNewChara` CommandTrigger. Its first action is BeginStoryboard at node 28.
Its second action, node 33, is ExecuteCommandAction with command `FadeIn_Icon`
and CommandTarget `{Binding ElementName=Label_ProgressIcon}`. The action is a
sibling of BeginStoryboard. It declares no completion or delayed dispatch.
The `CreateNewChara_Cancel` trigger at node 34 has the same action order,
with `FadeOut_Icon` at node 40 and the same target binding.

The receiving `ControlTemplate_ProgressIcon` owns the `FadeIn_Icon` and
`FadeOut_Icon` triggers at nodes 14 and 19. Each begins one Storyboard with
two DoubleAnimations and no completion command. The incoming animation moves
Canvas.Top from -5 to 0 and VisualOpacity from 0 to 1 in 0.2 s. The outgoing
animation reverses those endpoints in 0.2 s. The Canvas.Top lanes declare
SlowDown for both acceleration types. The native sentinel limits of the
[DoubleAnimation clock](sqwt-double-animation-clock.md#default-timericon-percent-evaluation)
remain applicable. The command does not change the SD title's Collapsed
Visibility declaration.

LLVM disassembly corroborates the native parent-command sender in
`0x00883160`. With record ordinal at `+4` positive and owner `+0x204` unequal
to one, `0x008831CC..0x008831DE` stores one and requests `CreateNewChara`
(literal `0x01051908`) on the retained Label at owner `+0x1C4`. With a
nonpositive ordinal and a nonzero `+0x204`, `0x008831A0..0x008831B2` clears
that state and requests `CreateNewChara_Cancel` (`0x010518F0`) on the same
Label. On the positive branch, `+0x204` equal to one skips
`CreateNewChara`. For example, selector 5's record at `0x01051650` has ordinal -1 and caption
100501. Its admitted updater path can therefore select the cancel branch.
A nonpositive caption instead reaches the separate root Hide branch at
`0x0088343D..0x00883458`. That branch does not call the ordinal writer.

RacePhase table cell `0x0104C29C` selects the after-Show override
`0x00860950`. It calls the common menu opener at `0x00860954`, reads its
manager at phase `+0x224`, obtains the current selector through
`0x006A9BE0` at `0x0086095F`, and excludes selector `0x19`. The remaining
branch calls `0x006A9C20` at `0x00860972`. BirthdayPhase reaches the same
join at `0x008687C5`, `0x008687D0` and `0x008687E3`, after restoring its
birth choices. The getter reads manager `+0x1C98`. The wrapper adds `+0x238`
and tail-calls the Progress updater. That embedded Progress is constructed
at `0x006B32DA..0x006B32F0`. Race and Birthday records are respectively
`0x010516A4` with selector `0x0C`, ordinal 1, caption 100502, and
`0x010516F8` with selector `0x13`, ordinal 6, caption 100505.

These instructions and declarations join the earlier phase requests to the
resource-owned indicator sender. Successful command resolution, the current
CommandTarget binding and an unhandled routed event remain conditions of the
[ExecuteCommandAction target route](sqwt-command-parameter-consumer.md#target-and-route).
The concrete binding-to-holder join retains the limitation recorded in
[binding source arms](sqwt-binding-source-arms.md#call-path). Static analysis
establishes neither a live command delivery nor a rendered icon frame.
An on-form clock and draw observation is required for that separate claim.

### OBSERVED Tribe, Template and Appearance requests

The three retained phase tables select these after-Show overrides. Each
calls the shared opener, reads the manager at phase `+0x224`, and asks
`0x006A9BE0` for that manager's active selector. Selector `0x19` skips the
Progress request. Otherwise the method passes the selector to the common
wrapper `0x006A9C20`. STATIC on the pinned executable.

| Phase | After-Show cell and method | Opener, selector read and Progress call | Record | Selector, ordinal, caption |
| --- | --- | --- | --- | --- |
| Tribe | `0x0104C3BC -> 0x00863050` | `0x008630DD`, `0x008630E8`, `0x008630FB` | `0x010516B0` | `0x0D`, 2, 100503 |
| Template | `0x0104C354 -> 0x00862E80` | `0x00862E8C`, `0x00862E97`, `0x00862EAA` | `0x010516BC` | `0x0E`, 3, 100515 |
| Appearance | `0x0104C584 -> 0x00863E20` | `0x00863F1C`, `0x00863F27`, `0x00863F3A` | `0x010516C8` | `0x0F`, 4, 100504 |

Each method then calls `0x006A9BF0` for a phase record and passes its
second dword to `0x008D6050`. Those calls are separate from the embedded
Progress request. Template also updates its four row controls after the
selector branch. The Tribe and Template methods and their menu owners
are traced in [creation pointer joins](../input/sqwt-creation-pointer-joins.md).
The Appearance method is the override reached by the
[standard footer opener](../input/sqwt-creation-menu-pointer.md#menu-open-names).

Read the table cells and records as little-endian dwords in the pinned PE
file. Disassemble `0x00863050..0x0086311B`, `0x00862E80..0x00862EF0` and
`0x00863E20..0x00863F56` with LLVM objdump 21.0.0 for the calls and
selector branches. These observations settle the requests for the three
standard selectors. Timing, alternate Show paths and live drawing remain
open.

### OBSERVED class, Location and Decision requests

The checked phase after-Show methods call the common opener `0x008D6170`,
read the manager pointer at phase `+0x224` and call `0x006A9BE0` for its
current selector. They pass that selector to the Progress wrapper
`0x006A9C20`. The wrapper adds `0x238` to the manager receiver before
dispatching the updater. The previously traced phase tables identify each
method below. STATIC on the pinned executable.

| Registered phase | After-Show cell and method | Opener, selector read and Progress call | Selector guard |
| --- | --- | --- | --- |
| ClassType | `0x0104C10C -> 0x0085FB30` | `0x0085FB70`, `0x0085FB7B`, `0x0085FB8E` | Skips `0x19` |
| ClassId | `0x0104C0A4 -> 0x0085F900` | `0x0085F96D`, `0x0085F978`, `0x0085F98B` | Skips `0x19` |
| Location | `0x0104C204 -> 0x00860080` | `0x00860084`, `0x0086008F`, `0x008600A2` | Skips `0x19` |
| Decision | `0x0104C19C -> 0x0085FE70` | `0x0085FE73`, `0x0085FE93`, `0x0085FE9F` | Reaches the call after the optional subform Show |

The ClassType and ClassId methods populate their bound rows before the
opener. Their selector records `0x010516E0` and `0x010516EC` both request
ordinal 5 and caption 100506. Location selector `0x16` reads ordinal 9
and caption 100508 at `0x0105171C`. Decision selector `0x17` reads ordinal
10 and caption 100516 at `0x01051728`. Decision tests phase `+0x370` and
optionally calls `0x006A4D60` at `0x0085FE88` before reading the selector.
That after-Show method is separate from the Decision completion slot.

With the ClassType record retained, the equal ClassId caption passes the
previous-record comparison at `0x00883488..0x008834B8` without requesting a
new caption. The updater still calls the ordinal writer at `0x008834BB`.
Both steps can therefore keep the caption through the menu transition.

The call and guard locators come from LLVM objdump 21.0.0 and the tables
from file-backed PE reads. These are requests conditional on the active
phase, shared opener and Progress admission. Their live delivery and
rendered result remain open.

### OBSERVED Progress caption completion

The decoded `Progress.tpl` and `Progress.sd.tpl` inputs identified above
both declare a `Text_FadeIn` and `Text_FadeOut` storyboard on the
TextBlock template. Their opacity animations declare a duration of 0.2 s.
Each storyboard names its corresponding
`Progress.Text_FadeIn_Completed` or `Progress.Text_FadeOut_Completed`
command. The separate `MoveAnime` DoubleAnimation on the indicator
Label declares a duration of 0.6 s and its Storyboard omits a completion
command. In both forms its Style owner is `Label_ProgressTitle`.
The animation writes that Label's `Canvas.Left`. Its `FromAccelType`
and `ToAccelType` are both `SlowDown` in each template. It omits
`FromAccelValue` and `ToAccelValue`. The constructor's sentinel stores
for the absent strengths are recorded with the
[native DoubleAnimation clock](sqwt-double-animation-clock.md#default-timericon-percent-evaluation).
`Label_ProgressIcon` owns the separate indicator row. Enumerate the
decoded elements with the same procedure as the template ownership
observation.

Ghidra cross-references and LLVM disassembly of `ffxivgame.exe` locate
the two caption command comparisons in the function at `0x00883350`.
It passes literals at `0x010518B0` and `0x010518D0` to the command-name
comparison at `0x0088335F` and `0x0088336F`. Either match enters the same
branch. Other names return at `0x008833A5`. The matching branch advances
owner `+0x1F4` from 0 to 1 or from 2 to 3 at
`0x00883378..0x0088339E`, then calls the caption update at `0x008833A0`.
The `Application::Main::Menu::Bootup::Progress` vtable at VA
`0x010519A0` stores this entry in slot 8 at `0x010519C0`.
The constructor at `0x00882DC0` assigns that table at `0x00882DF8`.

In the caption updater `0x00883050`, owner `+0x1F4` equal to 1 and
request `+0x1F0` equal to 2 sends `Text_FadeOut` to the retained
TextBlock at `+0x1C0` through `0x006A4ED0` at `0x008830F5`. It then
clears the request and stores 2 to `+0x1F4`. State 3 with request 1
sends `Text_FadeIn` at `0x0088308E`. It then clears `+0x1F4` and
requests the retained caption reference through `0x006A4760` at
`0x00883143`. That path clears the request at `0x00883148`.

Progress loads through the shared XamlMenuBase path. The slot 9 method
at `0x00882ED0` supplies the Progress form to `0x006A52D0`, whose load
delegate uses callback `0x006A5000`. That callback subscribes the
retained Window to the Executed descriptor `0x01358738` using the
owner's handler at `+0x38` at `0x006A505A..0x006A5075`. The handler
constructed at `0x006A526C..0x006A5283` extracts the command at event
`+0x1C` and calls owner virtual `+0x20` at `0x006A4D4A`. On
Progress this is the comparison entry above. See the
[shared XamlMenuBase registration](../input/sqwt-creation-menu-pointer.md#previous-and-exit-close).

The generic
[storyboard completion hook](sqwt-double-animation-clock.md#bounded-nonrepeat-samples-and-completion)
supplies the final sample before dispatching the retained command. If
the admitted command route reaches the subscribed Window, the owner
can receive it through the Executed handler. Its live delivery and the
timing of the rendered result remain unobserved.

## TimerIcon property join and limits

The `AnimeTime` declaration supplies no converter. With the checked owner
and binding admitted, the reverse route reads the animation's Timeline
`AnimeTime` and requests the TimerIcon `AnimeTime` write. See
[Timeline AnimeTime publication](sqwt-double-animation-clock.md#timeline-animetime-publication)
and the [TimerIcon property setter](action-menu-timer-icon-style.md#observed-form-and-style-declarations).

The same owner supplies the declaration's forward input properties.
TimerIcon `ToPercent` is descriptor `0x01362F94`, index 2, named at
`0x00F2A590..0x00F2A5A9`. Getter cell `0x009BF8C8` selects `0x009BF696`,
which passes control `+0x2CC` to float formatter `0x00988D50`.
`TimerDuration` is descriptor `0x01362FB8`, index 3, named at
`0x00F2A5B0..0x00F2A5D3`. Getter cell `0x009BF8CC` selects `0x009BF6AF`,
which passes control `+0x2D8` to timespan formatter `0x009153D0`.

## OBSERVED attachment, activation and retention

The ActionMenu template's line 563 supplies a simple `AnimeTime` Path,
`TemplatedParent` source and `OneWayToSource` mode, with no converter.
The attribute is applied while the style is materialized at `0x00930833`,
before the Style assignment request at `0x00930842`.

The binding constructor builds the Path key at `0x00912785..0x00912792`.
Key constructor `0x009108E0` clears the qualifier field at `0x009108EC`,
so the plain key skips the qualifier lookup at `0x00912799..0x009127A0`.
With the nonnull TimerIcon returned by the checked `TemplatedParent` route,
`0x009127D8..0x009127EC` calls `0x00911F50` during attribute handling.
The deferred target-list branch at `0x009127F3` is bypassed on these inputs.

With both property descriptors resolved, `0x00911ED0` stores the target
registration owner at Binding `+0x9C` and requests insertion on
DoubleAnimation at `0x00911F1A` and TimerIcon at `0x00911F30`. Both use the
endpoint's listener container at `+0x18`. A missing container is allocated
by `0x00911E40`, and a null result skips insertion at `0x00911E9A..0x00911E9F`.
Each successful insertion stores the descriptor and Binding pair, appends
the container to the Binding's list at `+0x04`, and increments the Binding's
word at `+0x14` (`0x00914274..0x00914296`). The virtual call at `0x009142A3`
uses listener-container cell `0x01068508`, which selects `0x00776340`,
a return with no transfer.

The built-in TimerIcon markup branch calls its constructor at `0x0094B8D8`
before reading its attributes at `0x0094B907`. The constructor calls at
`0x009C0DD3`, `0x0096A25B`, `0x0092F66D`, `0x0093C78C` and
`0x009405EB` preserve the control receiver through to DependencyObject
constructor `0x00912DB0`. DoubleAnimation reaches that constructor at
`0x009B546C` and `0x009AD5BD`. The constructor appends the receiver to
the current Sqwt context queue at `+0x20D8` through `0x0096C140` at
`0x00912E9F`. The drain `0x00910CD0` removes the oldest entry and calls its
virtual `+0x28` at `0x00910D89..0x00910DC9`. A TimerIcon constructed
before its style animation enters the queue first when both insertions
use the same context.

TimerIcon cell `0x010824DC` selects `0x009C1A20`, which reaches generic
activation `0x00912190` before its own `RunningValue` tests. DoubleAnimation
cell `0x0107DCFC` selects `0x00912190` directly. Activation sets receiver
`+0x20` mask 1 at `0x00912199` and calls each registered binding's virtual
`+0x0C` at `0x009121ED..0x009121F5`. Either endpoint's admitted
activation can therefore reach this binding. Binding's activation sets
`+0xA0` to 1 at `0x009992BF`, checks the target object, source object and
target descriptor at `0x00999358..0x00999369`, and dispatches mode 3 to
the reverse transfer at `0x009993A4..0x009993AC`. That transfer still
requires the source descriptor and a successful target getter.

A changed Timeline `AnimeTime` can separately use the registered
DoubleAnimation entry. The notification route through `0x00912B60..0x00912B69`,
`0x009114A0` and `0x00998A40` checks the event flag, listener entry and
matching endpoints. It has no separate test of the object's activation bit
or Binding `+0xA0`. See
[Timeline AnimeTime publication](sqwt-double-animation-clock.md#timeline-animetime-publication)
for the producer's changed-value gates.

## OBSERVED replacement and detach boundaries

The admitted Style assignment uses the control's pointer holder at
`+0x1FC` (`0x0092F23F..0x0092F245`). On a changed pointer,
`0x009C388F..0x009C38A2` retains the new pointer, releases the previous
pointer and stores the new pointer. The old pointer's deleting virtual
call follows through `0x00915680` at `0x009C38D4` when the holder's
mask `0x10` and prior mask `0x08` are set and the old pointer is nonnull.

DoubleAnimation's deleting entry `0x009B5860` calls the Timeline destructor
at `0x009B5870`. The latter reaches DependencyObject cleanup via
`0x009AD56D` and `0x00911710` when the thread has a Sqwt context.
On its registered-list path, `0x00911200` clears Binding `+0x9C` and calls
container removal at `0x0091142E..0x0091144E` when the registration owner
and its `+0x18` container are nonnull. It clears the source endpoint and
requests removal at `0x00911450..0x00911472` when that endpoint and its
`+0x18` container are nonnull. Container cell `0x01068500`
selects `0x00914100` for removal.

The static path establishes where the declared binding attaches and how
either endpoint's activation can request the first reverse transfer.
The concrete ActionMenu load pass, the first admitted property write and
the complete replacement path through every owned collection remain
unresolved.
