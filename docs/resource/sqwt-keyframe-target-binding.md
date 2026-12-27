# Sqwt bound targets for discrete property keyframes

An admitted `Storyboard.TargetName` change can resolve and cache a target
before Begin. The discrete property evaluator uses that target and passes
each due keyframe's retained text to the generic property setter.

## Inputs and method

The executable is FINAL FANTASY XIV 1.23b `ffxivgame.exe`, build
`2012.09.19.0001`, PE32 x86, 15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
All native addresses are VAs at image base `0x00400000`. Ghidra CLI
cross-references and LLVM objdump 21.0.0 identify the instructions. Original
PE section reads supply the strings, descriptor pointers and dispatch cells.

The standard `client/sqwt/widget/ActionMenuWidget.tpl` carrier is 47246
bytes, SHA-256 `18c4967b39ebce0c0b8a82d5d706b569bd538a2a5ea6b8c54bcb434612538be6`.
Its 47238-byte decoded document has SHA-256
`2c239989bd6bfc4022cd4a18499f78f9957b1791165f806644da4581698c4871`.
The `xivl-tools:tools/blowfish.py` SQEX method uses the original basename as
the key and decodes the body after the eight-byte header. Re-encryption
reproduces the carrier body. Python Expat gives the element locations.
See the [ActionMenu input record](action-menu-timer-icon-style.md#inputs-and-method)
for the same carrier and the CLI extraction route.

## OBSERVED ActionMenu declarations

The two selected `CommandTrigger` branches are under `ControlTemplate.Triggers`
at line 313 of `ControlTemplate_Label_MenuSlot` at line 311. Each selected
`PropertyAnimationUsingKeyFrames` declares `Storyboard.TargetProperty`
as `Visibility` and binds `Storyboard.TargetName` `OneWay` from
`RelativeSource` `TemplatedParent`.

| Command declaration | Animation line | Binding path | Discrete keyframe line | KeyTime | Value |
| --- | --- | --- | --- | --- | --- |
| `UILuaCommands.ChangePageNext`, 314 | 317 | `Name` | 318 | `0:0:0.2` | `Hidden` |
| `UILuaCommands.ChangePageNext`, 314 | 323 | `StringData.Value0` | 324 | `0:0:0` | `Visible` |
| `UILuaCommands.ChangePagePrev`, 333 | 336 | `Name` | 337 | `0:0:0.2` | `Hidden` |
| `UILuaCommands.ChangePagePrev`, 333 | 342 | `StringData.Value1` | 343 | `0:0:0` | `Visible` |

## ActionMenu creation and registration

STATIC. The [local DesktopWidget](../actor/actor-instantiation-and-self-player.md#local-desktopwidget)
requests ActionMenu during initialization. Authenticate the installed
DesktopWidget, connector, ActionMenuWidget, WidgetBaseClass and its common chunk with
the pinned [Lua coverage manifest](https://github.com/XIVLegacy/xivl-client-scripts/blob/8d2aa874ed4609c54f6e0d7a3330dadedb94878b/manifests/retail_lua_coverage.json).
The prototype numbers and PCs below are zero-based.

DesktopWidget calls its superclass with the desktop parameters at
`root/proto0` PCs 8-12. WidgetBaseClass invokes the common setup and the
selected `init` at `root/proto0` PCs 83-95. The Desktop connector's
`root/proto0` PCs 316-317 call `setDefaultWidgetLocation`. Its
`root/proto142` PCs 63-69 request slot 7, class `ActionMenuWidget`, a nil
name, widget index 2 and visible flag false. Earlier slot calls must return
for execution to reach slot 7. The selected call has no combat or menu
condition.

The connector's `root/proto518` substitutes the class name for nil,
calls `DesktopWidget.createWidget` and stores the returned instance in
slot 7. DesktopWidget `root/proto2` requires `/Widget/ActionMenuWidget`
at PC 15 and requests `_createActor` at PC 28 with the Desktop receiver
as owner. The native at `0x00709640` takes the create branch with reuse
false. WidgetBase's construction slot `0x006E3920` calls `0x0078BBB0` at
`0x006E39AA`, leading to `_onInit` submission.

The common widget initializer requests form loading before the selected
`init`. Its `root/proto0` PCs 46-58 request root Hidden for a non-Desktop
form. PCs 62-64 separately store the supplied false flag. ActionMenuWidget
`root/proto0` PCs 107-109 requests `UILuaCommands.FinishAnimation`.
The common wrapper at `root/proto54` PCs 0-4 supplies `_widget` and
numeric 5. In the native numeric branch, `0x006EB801` supplies the
condition to `0x007172A0`. The `_widget` arm requires a form record
and nonnull root at `0x0053ABA0..0x0053ABA9`, then uses the root name
at `+0x164` in the insertion at `0x0053ABE5`. The
[subscription gate](sqwt-command-parameter-consumer.md#subscription-gate)
describes the stored condition and priority.

The connector later calls `updateActionMenuWidget` with true, config
flag 1 and true at `root/proto143` PC 6. Its `root/proto168` reads the
existing slot 7. The show request at PC 34 requires the second argument
true and subtarget selection false. The third argument true exits the
show arm before its focus request. Queue admission, successful loading
and the first live show or completion remain unverified.

## OBSERVED page peer binding initialization

The checked `ActionMenuWidget.form` declares four page Labels under the
Canvas at line 43. Each Label at lines 44, 76, 108 and 140 sets
`StringData.Value0` and `StringData.Value1` through a peer `ElementName`
with `Path=Name` and `Mode=OneWay`. See the
[form input record](action-menu-timer-icon-style.md#inputs-and-method)
and [peer declaration table](https://github.com/XIVLegacy/xivl-client-scripts/blob/880a3e742f123b7e0e7c502c8ee1047eb8fed3dd/docs/action-menu-page-controls.md#L99-L119).

The qualified setter at `0x0095EDD4..0x0095EDF6` selects the attached
string provider for `0x0135FA28` or `0x0135FA70`. Its per-owner lookup
`0x009600E0` can create the setter proxy through `0x00993650`,
`0x009932A0` and `0x0095F990`. The constructor calls the DependencyObject
constructor at `0x0095F9BD`, sets proxy `+0x20` mask `0x02` at
`0x0095F9C2`, and stores the original Label at `+0x2C` at `0x0095FA16`.
The Binding constructor reads this flag and calls proxy virtual `+0x0C`
at `0x009123B9`. That slot selects `0x00657330` and returns the Label,
which is stored as the forward write receiver at Binding `+0x44`.

The [ElementName source arm](sqwt-binding-source-arms.md#what-the-constructor-reads)
supplies an initially null source. The parser copies `ElementName` into
Binding `+0x64` at `0x00912505`, stores mode 1 at `0x00912755`, and
appends the binding to the proxy's deferred list at `+0x14` through
`0x009127F3..0x0091282D`. The proxy enters the load context's activation
queue at `+0x20D8` through `0x00912E9F` during construction.

On the ordinary textual form path, the reader calls `0x0096A580` at
`0x0096A8A2` before load completion. The normal completion branch
`0x0096AC4E..0x0096AC59` merges the load context through `0x009925C0`
and drains activation through `0x00910CD0` before notifying form
completion listeners at `0x0096ACD3`. The merge appends the activation
queue at `0x00992AEA..0x00992AF0` and transfers per-owner attached
provider entries for matching registers through `0x00992EB8`,
`0x009911A0` and `0x0095F4D0`. Thus the normal drain follows form parsing
and makes the transferred proxies available to the receiving context.

Proxy activation cell `0x0106F4AC` selects `0x00912190`. Its deferred
walk calls `0x00911F50` at `0x00912252`. With a null source, this routine
reads Binding `+0x64`, parses the element name at `0x009120B3` and calls
`0x00910980` at `0x009120C5` with parent fallback enabled. The walk can
ascend from the proxy to its owning Label and from the Label to the
Canvas through Label slot `+0x0C` (`0x0092B5D0` reads `+0x240`).
Canvas child add at `0x00995676` calls `0x009313C0`, which can store the
logical parent at `0x0093145B` and append the child at `0x00931482`.
Canvas slot `+0x20` uses `0x00910A10`, which enumerates its logical
children and compares their name keys at `+0x1C` (`0x00910A4B..0x00910A50`).
The resolver can therefore select a peer declared later in the form
when the expected named siblings have been added before the drain. This
walk is separate from the [Lua FormElement cache](sqwt-name-lookup-cache.md#lookup-0x00537950).

On a hit, `0x009120CD` sets the source at Binding `+0x3C`.
The simple `Name` Path resolves descriptor `0x01356BC8` and stores it
at Binding `+0x5C` through `0x00912110..0x00912128`. Registration at
`0x0091213B` requests the source listener for `Name` and the target
listener on the proxy. The registration helper can skip insertion when
the container is unavailable (`0x00911E9A..0x00911E9F`). The attach
still returns true at `0x00912140` on that path. A successful deferred
attach invokes Binding activation at `0x0091229B`, which requests the
initial OneWay transfer. Later notifications require an inserted listener.
The forward arm reads the source name through `0x00911020` at
`0x00999466` and requests a flag-0 write on the owning Label at
`0x00999A07`. The qualified setter selects that Label's provider proxy
again. Both string descriptors use `0x0095F6B0` to write proxy `+0x24`
through `0x0095E830`. An admitted change can notify the owning Label
through `0x0095D890`. Label virtual `+0x18` selects `0x00934B60`,
which reaches the dependency listener path through `0x0092DF20` and
`0x0093BD80`. This supplies the owner-side notification for the
storyboards' `StringData` bindings described below when registered.

A missing source returns false at `0x00912144`. The deferred walk
then deletes that Binding at `0x00912280`, zeros its entry at
`0x0091228C` and releases the deferred list at `0x00912324..0x0091232C`.
This failed entry cannot wait for a later peer. On a successful attach,
the `Name` setter at `0x00912D20` can publish a changed value through
`0x009CB580` and `0x009CB460`. Its callback updates the name key at
`0x00912B5D` and requests listener delivery at `0x00912B69` when the
event flag is set. Mode 1 requires the retained source pointer and
`Name` descriptor to match at `0x00998A8A..0x00998A94`. It rereads
that source's current name without resolving the original `ElementName`
again on this notification path.

This establishes the conditional initialization and rename routes. Live
form selection, registration and write admission, replacement or removal
of a bound peer, and timing under reentry remain unresolved.

## OBSERVED ControlTemplate owner and binding

| Locator | Observation |
| --- | --- |
| `0x009386B6..0x009386DE`, `0x00936C0F..0x00936C14`, `0x0099B450` | Template property application constructs `ControlTemplate` with the requesting control. The base constructor retains the control at template `+0xC8`. The selected path materializes the resource before requesting Template assignment. |
| `0x0106D9D4`, `0x0094BE34..0x0094BE6E`, `0x0094E9FA` | The FrameworkTemplate markup child callback recognizes `.Triggers`. It passes the native template from markup `+0x124` to `0x0094E9A0`, which stores it at Triggers markup `+0x74`. |
| `0x0106D9F8`, `0x00949716..0x0094973F`, `0x009C2694..0x009C2697` | The `CommandTrigger` parser passes that template and its `+0xC8` owner to `0x009B1110`, then adds the trigger to the template collection at `+0x24`. The TriggerBase constructor stores the template and control at trigger `+0x3C` and `+0x40`. |
| `0x00949970`, `0x00949D8C..0x00949D93`, `0x00949F49..0x00949F93` | The parser adds BeginStoryboard to the trigger, Storyboard to the action, and the property animation to Storyboard before reading each one's contents. The collection callbacks preserve the parent links. See [the shared action and timeline construction](sqwt-style-reverse-binding.md#observed-templated-parent-for-a-style-animation). |

Attribute cell `0x0106DC8C` selects `0x00946C40`, which sends the property
animation's markup attributes through `0x00946A30` to `0x00912850`.
Initializer `0x00F27800` names attached descriptor `0x01360130`
`Storyboard.TargetName`. Registration at `0x00992020` constructs the string
provider with property info `0x01360154`. The qualified setter fallback at
`0x0095EDD4..0x0095EDF6` obtains its per-receiver proxy and calls `0x00912850`
on that proxy. The proxy constructor stores the original timeline at
`+0x2C` at `0x0095FA16`.

The binding parser calls receiver virtual `+0x24` for `TemplatedParent` at
`0x00911C19..0x00911C28`. The proxy's `+0x24` and `+0x0C` cells
`0x0106F4A8` and `0x0106F490` select `0x00910AB0` and `0x00657330`.
These forward the request through the proxy's original timeline. The
property animation's cell `0x0106D758` continues through Storyboard and
BeginStoryboard to the CommandTrigger subobject. CommandTrigger cell
`0x0107D2BC` selects `0x009C24E0`, which returns the control retained at
full trigger `+0x40`. On this construction path, the binding source is the
control requesting the ControlTemplate.

`OneWay` stores mode 1 at `0x00912755`. Activation at `0x009993A2` or a
matching source notification at `0x00998A96` calls Binding virtual `+0x10`
at cell `0x01079CE8`. Its body `0x009993C0` reads source object and
descriptor `+0x3C` and `+0x5C` without a converter at `0x00999458..0x00999466`.
On the direct text path it requests a flag-0 write to target object and
descriptor `+0x44` and `+0x60` at `0x009999F9..0x00999A07`.

The owner's `Name` descriptor `0x01356BC8` uses DependencyObject getter
`0x00910CB0`, which copies owner `+8`. The `StringData.Value0` and
`StringData.Value1` descriptors are `0x0135FA28` and `0x0135FA70`.
For those qualified names, `0x00910F60` keeps the owner in its object
output at `0x00910F70` and finds the descriptor through `0x0095EF70` at
`0x00910FF1`. The attached getter `0x0095EE10` resolves the corresponding
per-owner value. The [qualified property study](sqwt-qualified-property-lookup.md#qualified-generic-lookup)
records the provider lookup gates.

## OBSERVED target cache and Begin

The timeline markup constructor walks parent links at
`0x0094F0B0..0x0094F0B9`. It passes a non-null terminal markup `+0x10`
to `0x009A69E0` at `0x0094F0C2`, seeding the timeline's target pointer in
the thread-local map at context `+0x213C` before attributes are read.
The terminal markup holds the requesting control on this template path.
See the [template receiver record](sqwt-template-initial-enabled-receiver.md).

The attached string setter at `0x0095F6B0..0x0095F6D2` passes proxy
`+0x24` to `0x0095E830` with notification enabled. A changed admitted
value can notify the original timeline through `0x0095D890`.
Timeline virtual `+0x18` selects `0x009AC500` for this animation. On a
`TargetName` descriptor match, it reads the attached text at `0x009AC56D`,
parses the name path at `0x009AC582`, and calls `0x00910980` at
`0x009AC592` with parent fallback enabled. `0x009A69E0` at `0x009AC599`
stores the resulting pointer, including null, at map node `+0x24`.
On parent fallback, CommandTrigger cell `0x0107D2A4` selects `0x009C24D0`,
which returns the template from full trigger `+0x3C`. ControlTemplate cell
`0x00FCB0C8` selects `0x0099AF70`, which returns the requesting control.
The separate `TargetProperty` arm reads attached descriptor `0x01360178`
and stores its parsed property descriptor through `0x009A6990` at
`0x009AC5F4`.

Storyboard Begin `0x009AC4B4` and child preparation `0x009AC364` both
check the target before calling setup. Lookup `0x009A6B50` returns a
non-null cached pointer at `0x009A6BBF..0x009A6BC4`. A missing or null
entry retries the attached name through `0x009A6A20`. Thus an admitted
binding change can replace the seeded target before Begin, and Begin can
retry a failed lookup. A non-null cached pointer bypasses the retry.

## OBSERVED discrete keyframe writes

Markup callback `0x00949FF0` accepts `DiscreteValueKeyFrame` and creates
and appends a `StringKeyFrame` through `0x009AE680` at `0x0094A04D`.
Descriptor `0x01363840` selects `KeyTime` at frame `+0x28` and uses the
timespan parser `0x009152B0` through `0x009CB4F0`. Descriptor `0x01363864`
selects `Value` at frame `+0x38` through `0x009CB580`. The respective
setter calls are `0x009CB0DC` and `0x009CB0BA`.

Setup cell `0x0106D780` selects `0x009AE290`. Setup orders the frames,
supplies the final KeyTime to the Duration setter at `0x009AE35D`, and
copies KeyTime and Value text into the sample records at
`0x009AE3F3..0x009AE478`. It resets the cursor and timeline counters.
Evaluator cell `0x0106D784` selects `0x009ADDB0`. On each sample it checks
the target through `0x009A6B50` and the property through `0x009A66C0`
(`0x009ADDBA`, `0x009ADDC6`). With a non-null target and a nonempty
property descriptor, the forward arm compares sample record qword `+0`
against keyframe time. For each due record it passes the retained Value
text at record `+8` to `0x00912850` with flag 0 at
`0x009ADEB2..0x009ADEC1`, then advances the cursor by `0x60`.

An admitted zero-span callback can supply an elapsed-zero record at
`0x009ACAB2..0x009ACB68`, which can apply a due zero-time keyframe.
The keyframe setup copies the values and prepares the cursor before the
callback.

## Storyboard child order and zero-span writes

Each selected Storyboard has eight direct timeline children. In declaration
order, four outgoing children bind their target name to the owner's `Name`,
followed by four incoming children that bind to `StringData.Value0` for Next
or `StringData.Value1` for Prev.

| Children in order | Properties in order | Next declaration lines | Prev declaration lines |
| --- | --- | --- | --- |
| 1-4, outgoing | `Visibility`, `Canvas.Top`, `VisualOpacity`, `SqwtDrawOrder` | 317, 320, 321, 322 | 336, 339, 340, 341 |
| 5-8, incoming | `Visibility`, `Canvas.Top`, `VisualOpacity`, `SqwtDrawOrder` | 323, 326, 327, 328 | 342, 345, 346, 347 |

Both `Canvas.Top` and both `VisualOpacity` children in each Storyboard
declare `Duration="0:0:0.2"`. The outgoing and incoming `SqwtDrawOrder`
DoubleAnimations declare `From`/`To` of `0.5`/`0` and `0`/`0.5`,
respectively, and omit `Duration` and `Velocity`.

The DoubleAnimation and discrete markup arms at `0x00949EB9` and
`0x00949F5A` call `0x0094E2B0` before reading the child contents.
The call at `0x0094E2C8` appends at the collection end through `0x0096C140`
(`0x0096C169..0x0096C19C`). Storyboard setup cell `0x0107C378` selects
`0x009CAB40`. It walks child pointers from group `+0x138` to `+0x13C`
in increasing order, calls target-gated child preparation at `0x009CABA4`,
and passes the largest returned span to the group Duration setter at
`0x009CABE1` before resetting the group at `0x009CABF0`. Storyboard
evaluator cell `0x0107C37C` selects `0x009CAC70`. It walks the same
collection forward, passing its input record unchanged to each child
clock at `0x009CACB7` before advancing at `0x009CACC6`. On a normal
visit without reentry or collection changes, this preserves declaration
order for preparation and sampling.

For a freshly prepared, unpaused group with positive finite span, zero
BeginTime, SpeedRatio one, repeat count one and AutoReverse false, an
elapsed-zero input takes the below-span branch at
`0x009ACA7B..0x009ACAAC`. Its remainder is zero at
`0x009ACBE2..0x009ACBF1`, so control skips the group evaluator via
`0x009ACC88` and reaches the count check at `0x009ACECD`. With nondecreasing input
and no overflow, the children first receive the first admitted nonzero
group sample. That sample can already be the group's terminal sample.
An incoming zero-time `Visibility` keyframe can therefore be due on
that child visit even though the group skipped its elapsed-zero sample.

The Timeline constructor supplies the zero-filled qword at `0x013637C0`
to the Duration wrapper at `0x009AD637..0x009AD64D`. With retained
zero Duration and unset Velocity, DoubleAnimation setup still divides
by Duration at `0x009B49BF`. If setup returns normally and the freshly
prepared, unpaused child has zero span and the same forward, single-repeat
clock settings, its first admitted nonnegative input reaches the terminal
branch at `0x009ACAB2..0x009ACB68`. That branch supplies zero in sample
qwords `+0` and `+8` before advancing the count at `0x009ACB6A`.
DoubleAnimation evaluator cell `0x0107DD24` selects `0x009B4A70`.
With a resolved target and property, the sample at `+8` equals the
evaluator duration, so `0x009B4AE3..0x009B4B03` selects the retained
endpoint without using the setup rate. The evaluator formats the
result and calls `0x00912850` at `0x009B4CA0`. With the declared `To`
and default offset retained, the outgoing lane requests `0` and the
incoming lane requests `0.5` on their respective visits.

The zero-duration setup exception state, live binding activation,
namescope and target lifetime, setter admission, callback cadence, and
rendered order remain unresolved. See the
[bounded clock path](sqwt-double-animation-clock.md#bounded-nonrepeat-samples-and-completion)
for the shared sample and completion gates.

## OBSERVED mixed numeric target writes

The selected Next and Prev DoubleAnimations use the same outgoing Name and
incoming peer paths as the discrete tracks. Every numeric child binds
`Storyboard.TargetName` OneWay from TemplatedParent. The declared endpoints
and durations are as follows. Each arrow denotes the declared From and To.

| Track | Next outgoing / incoming | Prev outgoing / incoming | Duration |
| --- | --- | --- | --- |
| `Canvas.Top` | 0 -> -20 / 20 -> 0 (320, 326) | 0 -> 20 / -20 -> 0 (339, 345) | 0:0:0.2 |
| `VisualOpacity` | 1 -> 0 / 0 -> 1 (321, 327) | 1 -> 0 / 0 -> 1 (340, 346) | 0:0:0.2 |
| `SqwtDrawOrder` | 0.5 -> 0 / 0 -> 0.5 (322, 328) | 0.5 -> 0 / 0 -> 0.5 (341, 347) | Omitted |

The DoubleAnimation markup arm appends the timeline at `0x00949EB9`,
calls the shared target-seeding markup constructor `0x0094F030` at
`0x00949EC4` and then reads the contents at `0x00949EE9`. Attribute
cell `0x0106DC68` selects `0x00946C20`, which calls the same generic
attribute handler `0x00946A30` as the discrete lane. The native
DoubleAnimation and discrete timeline cells have the same functions
for these joins.

| Slot | DoubleAnimation cell | Discrete cell | Shared function |
| --- | --- | --- | --- |
| `+0x0C`, owner | `0x0107DCE0` | `0x0106D740` | `0x009AC410` |
| `+0x24`, TemplatedParent | `0x0107DCF8` | `0x0106D758` | `0x00910AB0` |
| `+0x18`, property change | `0x0107DCEC` | `0x0106D74C` | `0x009AC500` |

Thus the same attached string proxy, owner walk and timeline target cache
apply. The `Storyboard.TargetProperty` change reads the attached text,
constructs its generic property key at `0x009AC5E9` and caches it at
`0x009AC5F4`. The DoubleAnimation evaluator calls target lookup
`0x009A6B50` at `0x009B4AB2` and cached property lookup `0x009A66C0`
at `0x009B4ABE`. A nonnull target and nonempty property key are
required at `0x009B4AC8..0x009B4ADD`. The evaluator formats its
binary32 sample through `0x00988D50` at `0x009B4C88` and calls the
generic text setter on that target with flag 0 at `0x009B4CA0`.

For an admitted sample on a resolved page Label, the native sinks are as
follows.

- `Canvas.Top` takes the qualified setter's attached fallback at
  `0x009128F3`. Its descriptor `0x0135FEA8` registers a float provider
  at `0x009921C2..0x009921EA`. The provider's `+4` cell `0x01078594`
  selects the per-owner lookup `0x009600E0`. Its float setter
  `0x0095EAF0` passes proxy `+0x24` to `0x0095E7B0` at
  `0x0095EB10`. An admitted changed value can notify the Label through
  `0x0095D890`. Label virtual `+0x18` reaches `0x0093BD80` through
  `0x00934B60` and `0x0092DF20`. The event's `+0x78` mask `0x02`
  and the descriptor match at `0x0093C10C` admit the parent route.
  Label `+0x60` selects `0x0092AF60`, returning the logical parent at
  `+0x240`. With that parent present, `0x0093C20E` calls
  `0x0093B250` on the Canvas to queue arrange work. Canvas arrange
  checks the child property at `0x009B9712` and reads it at
  `0x009B973F`, with numeric conversion at `0x009B974E`. The
  resulting Y value enters the child arrange rectangle at
  `0x009B981D..0x009B9845` on the admitted path.
- `VisualOpacity` selects inherited Visual descriptor `0x0135988C`
  and index 4. Setter cell `0x009400EC` selects `0x0093FFC6`, which
  passes Label `+0x48` to the same float wrapper at `0x0093FFE0`.
  The `0x0093FE00` callback can send the four Visual opacity values
  through drawing context `+0x44` at `0x0093FEBF..0x0093FEE8` when
  `0x0135C2B0` is zero and the context is nonnull. DrawingToolContext
  cell `0x00FA2928` selects `0x0055A050`, which stores overall
  opacity first at tool state `+0x70` and sets dirty mask `0x08`.
  The [tool flush](npcsay-backdrop-draw.md#from-element-to-quad-code)
  supplies these 16 bytes as scene packet `0x15` (local command 0).
  On the [ordinary WindowActor route](sqwt-icon-control-textures.md#observed-ordinary-control-to-renderer),
  WindowContext cell `0x008CF3B8` selects `0x008CECCB`. It calls
  `0x008CC2A0`, which writes the four body values to WindowContext
  `+0x11C`, `+0x110`, `+0x114` and `+0x118`, in that order. The
  WindowContext draw path at `0x008CE83D..0x008CE8ED` copies those local
  lanes into effective state at `+0x100..+0x10C`. With a parent, it
  multiplies the four lanes by the parent's corresponding effective values.
- `SqwtDrawOrder` takes the inherited Visual index-11 path described
  under [local paint order](#observed-local-sqwtdraworder-paint-order).
  Both zero-span lanes still require normal setup return and a supplied
  terminal sample. With default Velocity retained, setup divides by
  the zero duration at `0x009B49BF`. An admitted Q=0, D=0 evaluator
  takes the endpoint copy at `0x009B4AF7..0x009B4AFD` and can request
  the outgoing 0 and incoming 0.5 writes, in group declaration order.
  The equal-value store gate and paint ordering conditions still apply.

The positive-duration lanes omit Velocity and acceleration controls. With
the default branches retained, setup forms the absolute endpoint difference
at `0x009B4947..0x009B4968`, then stores the binary32 rate after scaling
by 1000 and dividing by D at `0x009B4977..0x009B49C1`. The nonterminal
linear evaluator adds the rate contribution to the start for ascending
endpoints at `0x009B4C00..0x009B4C0A` or subtracts it for descending
endpoints at `0x009B4C54..0x009B4C5E`. The shared terminal branch
copies the retained To endpoint. See the [default clock arithmetic](sqwt-double-animation-clock.md#default-timericon-percent-evaluation)
for the separate binary32 stores and [bounded samples](sqwt-double-animation-clock.md#bounded-nonrepeat-samples-and-completion)
for the scheduler gates.

This joins the selected native write paths to the resolved Labels. Live
binding activation and property admission, runtime floating-point exception
state, later arrange and render scheduling, and the effect of WindowContext
opacity on final compositing remain unresolved.

## BootupMenu bound opacity targets

The standard carriers under `client/sqwt/system/bootup/` use the
[identified executable and SQEX method](#inputs-and-method). LLVM objdump
21.0.0 and original PE section reads verify the target and owner dispatch.

| Carrier | Bytes | SHA-256 | Decoded bytes | Decoded SHA-256 |
| --- | ---: | --- | ---: | --- |
| `BootupMenu.form` | 994 | `03a7ed41fd94e9f2477e7110214d04dfcbecdba20dc2e65808e11896371a4cf8` | 986 | `84a40ad3911dfbcde7a0150b88624f85021ece3f2d2a6de747c14ee58ee24c9f` |
| `BootupMenu.tpl` | 31789 | `9b0c107a80592f34ce282b7001798c05a98ea1d98cf77015339a860f77516777` | 31781 | `602513e54719c9c005e9e845abdc356aefb0e83cc33c3a27698d70a9d9320d64` |

MEASURED with Expat after SQEX decode and carrier body round-trip.
`BootupMenu.form` imports `BootupMenu.tpl` at line 5 and applies
`ControlTemplate_Label_Menu` to `Label_menu` at line 10. In the template,
`Label_MenuBig_1` through `Label_MenuBig_8` at lines 98, 107, 116, 125, 134,
143, 152 and 161 select `ControlTemplate_Label_Anime`. Each supplies its
corresponding `SparkleControl_1` through `SparkleControl_8` as literal
`SqwtDesignData.StringValue0`. The named SparkleControl is the first child
of the Label content Grid, two lines after each Label. The `Template`
attribute precedes the design-data attribute at all eight sites. Each
large Label declares `Canvas.Left=500` before its opening commands.

`ControlTemplate_Label_Anime` declares a ContentPresenter at line 83.
Each selected BeginStoryboard contains two DoubleAnimations in declaration
order. The first binds From OneWay from `TemplatedParent.Canvas.Left`
and targets `Canvas.Left` without a target name. Both endpoints select
SlowDown, with From strength 0.7 and To strength 0.5. The second binds
`Storyboard.TargetName` OneWay from `TemplatedParent.SqwtDesignData.StringValue0`
and targets `VisualOpacity`, with `BeginTime=0` and duration 0.4 seconds.
Neither binding declares a converter.

| EventTrigger and line | Motion line | Motion To / duration (seconds) | Opacity line | Opacity From / To |
| --- | ---: | --- | ---: | --- |
| `MouseEnter`, 4 | 7 | 10 / 0.6 | 8 | 0 / 1 |
| `MouseLeave`, 12 | 15 | 50 / 1 | 16 | 1 / 0 |
| `GotAnchor`, 20 | 23 | 10 / 0.6 | 24 | 0 / 1 |
| `LostAnchor`, 28 | 31 | 50 / 1 | 32 | 1 / 0 |

The `LostAnchor` BeginStoryboard at line 29 names `LostAnim`. The
`MenuClose_Slow` trigger declares a StopStoryboard for that name at
line 67. The other three BeginStoryboard declarations are unnamed.

STATIC. The [DoubleAnimation attached target path](#observed-mixed-numeric-target-writes)
uses the same proxy, forward transfer and cache as the page animation.
The EventTrigger parser supplies the template and its `+0xC8` owner at
`0x0094966F..0x0094967C`. The constructor calls TriggerBase at `0x009B1C06`
and installs the dependency-object table `0x0107D518` at `0x009B1C30`.
In the [attached proxy and timeline owner walk](#observed-controltemplate-owner-and-binding),
EventTrigger `+0x24` is cell `0x0107D53C -> 0x009C24E0`. It returns the
requesting control from full Trigger `+0x40`.

The Label supplies the qualified source descriptor `0x0135FB48` through
`0x00910F60` with the original owner retained. The
[attached design-data registration](sqwt-qualified-property-lookup.md#actionmenu-design-data-strings)
uses a per-owner proxy. An admitted markup write stores the literal through
`0x0095F6B0`. The forward read uses `0x0095EE10` and getter `0x0095E690`.
The mode-1 evaluator at `0x009993C0` requests the write to the timeline's
attached `TargetName` after a successful read.

STATIC. For a simple name, the target search `0x00910980` visits the current
receiver and can retry its parent with the previous branch excluded. The
EventTrigger dependency parent cell `0x0107D524 -> 0x009C24D0` returns the
template. Template cell `0x00FCB0C8 -> 0x0099AF70` returns the requesting
Label. The Label, ContentPresenter and Grid name-search cells `0x010738D4`,
`0x0107A9D4` and `0x01074574` select `0x00910A10`. This search compares name
keys and enumerates dependency children. The Label uses `0x00937140` and
`0x00937170` to include its template alongside its ordinary children.

INFERRED. With the ordinary [content and Panel attachments](../input/sqwt-press-focus-script-query.md#attach-rules-by-child-kind),
the Label's selected ContentPresenter can hold the content Grid and the Grid
can hold the named SparkleControl. The Label child-add cell `0x01073778`
selects `0x00935160`, and the [template root may attach](../input/sqwt-button-local-focus-flags.md#element-attachment)
through `0x00936DF0`. Given the retained attachments and registered names,
the dependency walk reaches the matching SparkleControl under its own Label.
The first lookup can fail before those children are present. Attribute
iteration at `0x009471EA..0x0094721D` precedes the child walk at
`0x0094722C..0x00947276`.

STATIC. An admitted changed `TargetName` notifies the timeline at
`0x009AC500`. After the attached text read succeeds, `0x009AC599` stores
its lookup result, including null. With a missing or null cache entry,
`0x009A6BC7` calls `0x009A6A20`. That retry checks `TargetName` at
`0x009A6A66`, searches again at `0x009A6AB8`, and caches a hit at `0x009A6AF1`.
An admitted replacement name can therefore replace the cached target or
leave it null until a matching name is reachable. Child preparation skips
setup on a null result at `0x009AC36C..0x009AC373`. The DoubleAnimation
sample at `0x009B4AB2..0x009B4ADD` skips its property write while the lookup
returns null. With a resolved target and a nonempty cached property key,
an admitted sample requests `VisualOpacity` through `0x00912850` at
`0x009B4CA0`.

An equal string write can bypass notification at `0x0095E54D`. A nonnull
cached target bypasses the name retry. A failed forward source read bypasses
the write. These branches preserve the distinction between a changed name
that misses and a name that never replaced the construction seed. The two
attached providers register the empty default object `0x01266B10` at
`0x00991F67` and `0x00992020`. Empty and missing source values are outside
the selected eight nonempty declarations. A target rename or replacement
without a changed `TargetName` is unresolved, as is cache lifetime after
object retirement.

The selected stock source is the markup literal. In the bounded TribePhase
opening loop, `0x008630AE` calls the caption writer `0x006A4400` and
`0x008630CB` requests Visibility before the base opening call at
`0x008630DD`. That loop supplies neither target name nor design-data text.
Other phase writers, live activation and event delivery, sample timing and
the resulting opacity are unresolved.

### Paired row motion

STATIC. With the Label supplying TemplatedParent through the EventTrigger
cells above, the forward binding reads qualified `Canvas.Left` descriptor
`0x0135FE60`. `0x009110A9` reaches `0x0095EE10`, which gets the per-element
proxy at `0x0095EEA8` and reads its suffix at `0x0095EEB6`. The registration
at `0x00992193..0x009921BB` supplies the full descriptor, float provider
`0x01078590` and suffix metadata `0x0135FE84`. Its initializer selects
getter `0x0095E630` at `0x00F27450`. The admitted getter formats the
float at proxy `+0x24` through `0x00988D50` at `0x0095E645`.

The ordinary OneWay transfer requests From descriptor `0x0136215C`,
named at `0x00F29890..0x00F2989F`. DoubleAnimation setter dispatch
`0x009B50D0` selects index zero at `0x009B50E5`. At `0x009B5106` it
supplies receiver `+0x130` to `0x0098A8B0`. On a successful conversion
through `0x00988CD0` at `0x0098A8FB`, the helper passes the numeric value
to the float holder writer `0x009B9320` at `0x0098A927`. Begin setup uses
a retained non-sentinel From at `0x009B48CB..0x009B48F6`. A successful
binding transfer before setup therefore supplies the owner's current
property as From. If From still has the sentinel, setup can read the
same target property through the [current-value path](sqwt-double-animation-clock.md#setup-current-value-and-repeated-begin).

STATIC. The timeline target seed for the nameless motion is the
requesting Label. Its evaluator requests a qualified `Canvas.Left`
write at `0x009B4CA0`. The Canvas arrange pass tests that child's
descriptor through `0x0095F020` at `0x009B9614` and reads and
converts it at `0x009B9641` and `0x009B9650`. The [nonlinear setup
and evaluator](damage-plate-numeric-presentation.md#conditional-native-doubleanimation-sample)
take the declared strengths and use the cubic Y coordinate directly.
Both tracks share the [group visit rule](#storyboard-child-order-and-zero-span-writes).
With admitted positive finite spans, normal defaults and completed setup,
the first elapsed-zero group callback does not write either track. Later
admitted visits sample in declaration order, and the opacity lane can
reach its own endpoint before the motion lane completes.

INFERRED for an isolated stock Begin whose bindings, current targets and
sample writes stay admitted. Capturing the retained current `Canvas.Left`
at setup preserves the relationship between the motion and attached
opacity target. Binding refresh order at a live event, timing quantization,
overlapping Begin or Stop, and the resulting row pixels remain UNKNOWN.

### BootupMenu opening enable writes

MEASURED. Standard `BootupMenu.form` starts the `Label_menu` at line
10 with `IsEnabled=False` and `IsHitTestVisible=False`. Its outer
`Grid_base` at line 9 has no initial IsEnabled override. The disabled
Canvas at template line 87 holds `Label_MenuTitle`. The eight large
rows are in the sibling branch at lines 95 to 169. Their Labels,
Buttons and intervening declared containers have no IsEnabled override.
The installed carrier and decoded identities are listed above.

STATIC. The [TribePhase opening](../input/sqwt-creation-pointer-joins.md#standard-tribephase-carrier)
reads the record's count at `0x00863076..0x0086307C`. It can request
Visibility 2 for the bound large Labels below the count and 0 for the
others at `0x008630CB`. With the retained `Label_menu` at phase
`+0x22C`, the [base open call](../input/sqwt-creation-menu-pointer.md#menu-open-names)
passes that control and the name `MenuOpen` at `0x008D5E38`.
The helper builds the argument from `1` at `0x006A4F1B..0x006A4F57`
and passes the selected control's input interface and a null source
event at `0x006A4FA9..0x006A4FC2`. The separate `MenuOpenSmall` call
uses phase `+0x230`. For an admitted lookup and routed command,
`0x00927FA0` sends `Executed` when preview leaves it unhandled.
The current Label template's `CommandTrigger` checks id `0x2A` and
the retained command identity at `0x009B11FF..0x009B120E`.
The explicit command route has separate admission from the physical
pointer's effective enabled test.

MEASURED. The `MenuOpen` trigger at template line 173 begins one
Storyboard. Its title movement is 1 second at line 176. Its nameless
`IsEnabled=True` animation has `BeginTime="0:0:1"` at lines 177 to 178.
The trigger then issues `MenuOpen2` with eight pathless ElementName
CommandTarget bindings to the large Labels, in index order (lines 182
to 189). Sound and the named `Grid_base.IsEnabled=True` Setter follow.
The row's `MenuOpen2` trigger at line 36 begins a separate Storyboard
with 1-second movement and nameless discrete `VisualOpacity=1`,
`IsHitTestVisible=True` and `IsEnabled=True` (lines 39 to 47). Only its
enable child declares a 1-second BeginTime. The opacity child declares
zero, and the hit-test child omits it. The small menu's outer
`IsEnabled=True` child at line 358 and its regular Button enable child
at line 239 also declare `BeginTime="0:0:1"`. The disabled Button
variant at line 289 uses the same delay with `IsEnabled=False`.
These discrete frames omit `KeyTime`.

STATIC. The ExecuteCommandAction markup arm constructs the action at
`0x00949BBC`, appends it at `0x00949BD9` and reads its attributes
through `0x00949A15`. Its attribute cell `0x0106DB2C -> 0x00946BA0`
passes the action's dependency subobject to the generic setter.
The deferred ElementName binding searches from that subobject through
action cell `0x0107D7C4 -> 0x009ADC90`, which returns the parent
CommandTrigger. Cell `0x0107D2A4 -> 0x009C24D0` returns the template.
The template's owner is the outer `Label_menu`. With retained names
and children, the [binding search](#observed-page-peer-binding-initialization)
can select the corresponding large Label. The
[pathless transfer](sqwt-qualified-property-lookup.md#actionmenu-stackpanel-focus-declarations)
formats that object as a handle. The action setter at
`0x009550D6 -> 0x00954480` decodes it and the admitted changed write
stores it in action `+0x4C` at `0x00999F8D`. Dispatch at
`0x009B2B40..0x009B2B7E` uses the retained explicit target when
nonnull. When no explicit target is retained, dispatch tries the
trigger's event source. The row's template receives the explicit
command only when that target resolves and the command route admits it.
INFERRED for the installed names and retained composition.

STATIC. The line-191 Setter is a trigger action, constructed at
`0x00949C32`, appended at `0x00949C4F` and invoked through
`0x0107D5F8 -> 0x009B22C0`. It looks up `Grid_base` from the current
event source with parent fallback at `0x009B2345`, then requests the
named IsEnabled write at `0x009B2395` on a hit. On this installed
open route the source is the outer Label and the named Grid is its
form parent, if retained. The action walk can request the write as
part of the command itself. There is no clock wait in this Setter.

STATIC. Each nameless property animation takes the template owner
through the [timeline seed](#observed-target-cache-and-begin). The
large menu enable targets are `Label_menu` and the individual row
Labels. The discrete frame constructor at `0x009AE6C5` calls
`0x009CB120`, which supplies the zero-fill qword at `0x013637C0`.
Helper `0x009CB330` copies it to frame `+0x28`. On the retained
path the omitted KeyTime is zero within its child timeline.

STATIC. BeginTime descriptor `0x01361850` (`0x00F290C0..0x00F290CF`)
routes through `0x009AD2A4..0x009AD2BB` to the timespan setter
`0x009BF130`. It calls `0x009152B0` at `0x009BF186`. The seconds
component is multiplied by 1000 at `0x00915351` and combined with the
other components at `0x00915381..0x009153C2`, so `0:0:1` is 1000 ms
on this path. Setup copies the holder `+0x58` to `+0x110` at
`0x009AD05D..0x009AD06D`. For each normal forward child visit with
nondecreasing input and retained default SpeedRatio, the comparisons at
`0x009AC990..0x009AC9A8` skip evaluation below BeginTime. The subtract
at `0x009AC9D5..0x009AC9D7` gives local child time on admission. The
first nonzero [group visit](#storyboard-child-order-and-zero-span-writes)
can apply the large row's zero-BeginTime opacity and hit-test frames.
The delayed enable frames reach their zero KeyTime only once their own
clocks admit the 1000 ms BeginTime. The Grid Setter directly targets
`Grid_base` independently of these delayed local requests.

STATIC. Effective enable at `0x00939E30` requires its input gates and
bit 0 of the complete element `+0x134` across the current parent walk.
Button, Grid, ContentPresenter and Label primary `+0x60` select
`0x0092AF60`, which reads logical parent `+0x240`. An admitted local
enable write can leave bit 0 clear when the other enable lane is clear.
See the [packed setter and child notification](sqwt-is-enabled-literal-setter.md).
The outer Label's local hit flag is separate from enable. A false
ancestor hit flag does not prune children on the checked
[ordinary hit query](sqwt-command-parameter-consumer.md#local-hit-flags-and-child-first-query).

STATIC and MEASURED for the close boundary. `0x008D5EA0` sets phase
`+0x218` before its row command loop. The selected row's slow branch
uses `MenuClose_Slow` at `0x008D5F54..0x008D5F61`, with Button
preferred over the row Label where present. The template's slow trigger
has the immediate `Grid_base.IsEnabled=False` Setter at line 66 and
zero-time row false requests for IsHitTestVisible and IsEnabled at
lines 57 to 61. The fast trigger carries the row requests at lines 73
to 77. These are conditional on the close command and write admission.
Phase `+0x218` separately guards the registered native pick and preview
thunks.

INFERRED. A visible large Button below the current row count can pass
the post-open enable barrier once admitted writes leave the outer Label,
the row Label and every other current ancestor enabled. This requires
admission of the relevant command, bindings, targets and clock visits,
plus retention through the next physical hit. The authored movement
span does not by itself locate the first enabled frame. Active count,
settled property bytes, clock scheduling and the first visible pointer
reaction remain UNKNOWN.

### BootupMenu pointer and anchor trigger delivery

MEASURED. Each large `Button_MenuBig_N` is in the content Grid of its
`Label_MenuBig_N` (template lines 98 to 165). The Button selects
`Style_Sound`. Its `MouseEnter` and `LostAnchor` EventTriggers each
select a SoundPlayerAction (lines 378 to 382). The four opacity
EventTriggers in the Label's `ControlTemplate_Label_Anime` have no
`SourceName` or `SourceType`. Each selects one BeginStoryboard. The
outer `Label_menu` starts with `IsEnabled=False` and
`IsHitTestVisible=False` (form line 10). The evidence below requires
that the current large Button pass the effective enabled test.

STATIC. The Label's child add through `0x01073778 -> 0x00935160`
requests the Grid as Content. The selected ContentPresenter template
root attaches to the Label through `0x00936ECF..0x00936ED7`. The
[content payload route](sqwt-timer-label.md#presenting-the-child)
attaches the Grid to the presenter at `0x0099D108..0x0099D110`.
The Grid's Button child adds through `0x01074418 -> 0x00995650`.
Grid, presenter and Label input cells `0x0107447C`, `0x0107A8DC`
and `0x010737DC` select `0x0091E180`, which stores the input parent
at `0x0091E1B2` on the admitted add. With these joins retained,
the Button's input `+0x60` path goes through the Grid and presenter
to the Label. INFERRED for the current installed composition.

STATIC. On a physical hit change, the
[enter and leave router](../input/sqwt-pointer-route.md#enter-and-leave)
compares old and new hits and takes their nearest common input ancestor
at `0x0091EA45`. It admits local hit-test-visible sources below that
ancestor. The Button and Label constructors both retain the base hit
bit set at `0x0093C8B3..0x0093C8BF`, absent later writes. The Grid
and presenter constructors request false at `0x00995CF5` and
`0x0099D7CB`. These local bits do not prune descendants from the hit
query. The leave pass supplies `MouseLeave` descriptor `0x01359704`
at `0x0091EB8D..0x0091EB94`. After the main event, the enter pass
supplies `MouseEnter` descriptor `0x01359520` at
`0x0091ED0E..0x0091ED43`. `0x0091E3AE..0x0091E3B9` assigns each
listed source and bubbles it along the current route. The retained
Button and Label bits can yield a Button-sourced visit and a separate
Label-sourced visit to the Label. The number of actions that execute
also depends on the event flags and route at each visit.

STATIC. Label input cell `0x010737C0` selects
`0x00935380 -> 0x00938BA0`. The
[current Template pass](sqwt-window-trigger-order.md#conditional-event-passes)
visits Template `+0x24` at `0x00938C5E`. EventTrigger cell
`0x0107D55C -> 0x009B1820` compares the descriptor at
`0x009B1865..0x009B186B`. Empty source-filter holders skip both
source tests at `0x009B1878` and `0x009B18F5`, so a matching event
can enter its action walk with a Button source. The global trigger
gate skips when both event bytes `+0x14` and `+0x15` equal 1.
On a cleared pair, the Button's admitted sound action has flags
`(0,1)`, so its normal walk can set event `+0x15` alone. The Label's
Begin action has flags `(1,0)` and still passes the selected walk.
See [action flag construction and dispatch](sound-effect-triggers.md#actionmenu-page-turns).
The call at `0x009B1996` selects BeginStoryboard cell
`0x0106D7DC -> 0x009AF6F0`, whose child begin call is at `0x009AF73F`.

#### Ordinary pointer crossings

STATIC. MouseMove dispatch calls the router for preview at `0x0091A952`
and passes its nonnull hit to ordinary dispatch at `0x0091A972`.
The null preview result bypasses the ordinary call at `0x0091A959`.
If the new hit published to `0x01357028` at `0x0091EA3F` stays current,
the comparisons at `0x0091EA59` and `0x0091EC04` bypass both transition
lists on ordinary dispatch. On the enabled paths, the leave encounter
clears event bytes `+0x19`, `+0x14` and `+0x15` at `0x0091EAFD..0x0091EB05` and the
enter encounter clears them at `0x0091ECDD..0x0091ECE5`. Each clear
precedes the preview list. The list reversals at `0x0091EB43`,
`0x0091EB82`, `0x0091ECC1` and `0x0091ED38` give outer-to-inner preview
visits and inner-to-outer ordinary visits. The same event is reused
across the listed sources. `0x0091E3AE..0x0091E3B9` replaces its source
fields before each bubble without clearing its handled bytes.

INFERRED. For a settled large Button crossing between that Button and
a hit outside its Label, both are below the common ancestor. With
ordinary routing retained and preview or other handlers leaving the
applicable flags clear, the Button-sourced enter runs the selected
sound and offers the Label its first BeginStoryboard. The Button
style declares no leave action. For either descriptor, a first Begin
from the Button bubble leaves event flags `(1,0)` at
`0x009B19CA..0x009B19CD`. The later Label-sourced visit still admits its
Begin. The event pair `(1,0)` passes the global gate, and the fallback
check at `0x009B197F..0x009B1996` skips dispatch only when both action
flags are set. This gives one selected sound on enter and two visits to the
same selected Begin on each crossing under those gates. If the common
ancestor is the Label, the source list excludes the Label and its
own-source visit is absent.

STATIC. For repeated Begin of the same action, `0x009C2505..0x009C2507`
skips stopping the action. The child Begin at `0x009AF73F` runs setup
again at `0x009AC4CD` when its target passes `0x009AC4B4`.
See [repeated begin](sqwt-double-animation-clock.md#setup-current-value-and-repeated-begin).
The child Begin calls `0x009871C0` at `0x009AC4EB` and clears the timer's
prior sample to the all-ones sentinel at `0x0098734B..0x0098734E`.
The subsequent registration call at `0x009AC4F3` enters `0x00987370`,
which calls `0x00986AD0` at
`0x00987376`. That helper marks the active entry for the same pointer
at `0x00986B55` and removes matching pending entries at
`0x00986BD4..0x00986C0C`. Registration appends at `0x009873A5`. For the
two admitted visits to a single Begin, the second visit rearms the same
clock, and its first admitted dispatch establishes the new epoch. Target
setup repeats when its target remains admitted.

#### Anchor delivery

STATIC. The anchor path is independent of the pointer source list.
At focus commit, `0x0091E762` calls `0x0091B890`. It routes
`LostAnchor` from the old recipient at `0x0091B925` and `GotAnchor`
from the new recipient at `0x0091B9AD`, when the respective recipient
exists and the current AnchorElement at `0x01356F34` has Visibility 2.
The new recipient store at `0x0091B949` has no such visibility gate.
If a large Button is the old or new event recipient, the ordinary
bubble can visit its Label's same collection. The Button's ordinary
GotAnchor subscription separately calls phase preview through
`0x008D5DC0`. See
[focus transfer](sqwt-window-trigger-order.md#focus-transfer-and-refresh)
and [menu subscriptions](../input/sqwt-creation-menu-pointer.md#menu-subscriptions).

An admitted [directional reveal](../input/sqwt-pointer-route.md#directional-movement-and-anchor-visibility)
can send GotAnchor to a retained row even though MoveFocus returns no
new candidate.
The shared phase helper `0x008D6170`, called at `0x008630DD` for Tribe
and `0x00862E8C` for Template, issues menu commands and lane visibility
requests. It makes no direct row focus or global AnchorElement visibility
request. The global anchor value and recipient at the first ordinary
stock phase focus remain UNKNOWN.

#### Overlapping row highlights

MEASURED. The identified `BootupMenu.tpl` has no attributes on the
`ControlTemplate_Label_Anime` Triggers element at line 3. The four
BeginStoryboard declarations target the same row's `Canvas.Left` and
named SparkleControl's `VisualOpacity` at lines 7 to 8, 15 to 16,
23 to 24 and 31 to 32. Only the LostAnchor Begin names `LostAnim`. The
separate `MenuClose_Slow` trigger names that action in its line 67 stop.

STATIC. The template's collection constructor clears `C+0x20` at
`0x009C27C9`. The attribute-free element supplies no write through the
[exclusive flag setter](action-menu-timer-icon-style.md#style-collection-flag).
At `0x009AF6FC`, the collection receives the Begin action pointer. The
replacement path at `0x009C24FA..0x009C2510` stops the previously held
action only when the flag is 1 and the nonnull pointers differ. Each
admitted child Begin registers its own Storyboard `+0xA0` timer at
`0x009AC4F3`. Registration marks the matching active entries at
`0x00986B47..0x00986B55` and erases matching pending entries at
`0x00986BD4..0x00986C0C`. With the constructor flag retained, this
replacement leaves the other actions' timers armed.

STATIC. The dispatcher inserts pending timers at the end of the active
range at `0x00986CE3` and `0x00986D14..0x00986D1C`. It visits that range
forward at `0x00986D27`, `0x00986E94` and `0x00986EA4`. An additional
pending wave appends after the surviving active entries at
`0x00987030..0x0098706F`. DoubleAnimation submits its formatted scalar
at `0x009B4CA0`. The `Canvas.Left` setter `0x0095EAF0` and
`VisualOpacity` setter `0x0093FFC6` both reach `0x0095E7B0`, then commit
the changed value at `0x009413BA` when admitted. Equal values bypass the
store. On one dispatch with both writes to the same property admitted,
and no reentry or intervening writer, the later active entry determines
its stored value.

The positive-span elapsed-zero bypass at `0x009ACBE2..0x009ACC88` can
leave the earlier value in place on a fresh callback. Completion and
target admission also limit which tracks write each property. The
dispatch rule covers shared property writes with stable targets and
route, while compositing and rendered samples remain UNKNOWN.

Actual hit geometry, initial hover, effective enable during opening,
and anchor visibility remain UNKNOWN for ordinary creation.

## Bound keyframe values in the gathering gauges

MARKUP. In the installed `MiningInputWidget.tpl`, `FellingInputWidget.tpl`
and `FishingInputWidget.tpl`, the `PrePowerCopyPowerScale` trigger of the
Label `TemplateLabel_PrePower` holds discrete keyframes with KeyTime 0 whose
`Value` is a OneWay `ElementName` binding on the peer `TemplateLabel_Power`.
Mining binds `RenderTransform.ScaleX` and `RenderTransform.ScaleY`. Felling
and Fishing bind `RenderTransform.AngleZ` and `VisualOpacity`. The peer is
declared after `TemplateLabel_PrePower` in the same Grid. The sweeps that move
it are in [Installed gathering gauges](sqwt-animation-timeline.md#installed-gathering-gauges).

STATIC. The binding belongs to the `StringKeyFrame` itself. Its attribute path
enters `0x00912850` with the frame as receiver (`0x00946C69..0x00946C6E`), and
the unresolved `ElementName` puts the binding on the frame's deferred list.
Activation (cell `0x01084E14`, `0x00912190`) searches from the frame with
parent fallback. Each parent comes from slot `+0x0C`:

| Object | Slot target | Parent field |
| --- | --- | --- |
| `StringKeyFrame` | `0x009CAED0` | `+0x40`, the animation |
| Animation, then Storyboard | `0x009AC410` | `+0xE0` |
| BeginStoryboard subobject | `0x009ADC90` | `+0x28` |
| CommandTrigger subobject | `0x009C24D0` | `+0x24`, the template |
| ControlTemplate | `0x0099AF70` | `+0xC8`, the requesting control |
| Label | `0x0092B5D0` | `+0x240`, the logical parent |

INFERRED. The search climbs to `TemplateLabel_PrePower` and its Grid and
finds the later peer among the Grid's children. The activation drain
`0x00910CD0` has six direct callers, and neither template application
`0x0099AF80` nor the resource reader `0x0096A610` calls it, so the drain runs
after the whole form is parsed. Indirect calls below the reader were not all
traced.

STATIC. A changed float write to an attached transform property notifies the
owning Label (`0x0095EAF0..0x0095EB10`, `0x0095D890`), whose slot `+0x18`
(`0x00934B60`) reaches listener delivery. `VisualOpacity` reaches the same
delivery through `0x0093FE00`. INFERRED: each changed gauge sample therefore
refreshes the frame's `Value` text.

STATIC. Setup `0x009AE290` copies that text into a sample record on each Begin
(`0x009AE3F1..0x009AE478`). The evaluator writes the record text and does not
read the frame (`0x009ADEB2..0x009ADEC1`).

INFERRED. A run writes the value its frame held at Begin. `Start_PowerGauge`
raises the copy command before `PowerStart`, and trigger actions run in order
in one call, so the copy takes the value that the last Stop left on
`TemplateLabel_Power`. On the first start after an initialization it copies
scale 0 or opacity 0 and shows nothing. The transfer is text printed with
`%f`. No client was run, and the resolved peer of these three templates was
not observed live.

## OBSERVED effective opacity at the selected skin quad

The checked form names `common/default.style` at line 1 and nests
`Label_CommandIcon_1` under `Label_MenuSlot_1` at lines 44 to 51.
The command Label selects `ControlTemplate_Label_MenuIcon`, whose
`Border_FocusEffect` at template line 154 declares style
`BOD_actionMenu_commandEffect` and local `VisualOpacity` 0. In the
default style, its Frame rows at lines 4041 to 4047 select the identically
named skin for Normal, Hover, Active, Disabled and Focused. The default
skin declares a `1,1` CellSkin at line 964 and a `Stretch` cell at line
965 with source rectangle `228,601,72,72` from `common/default.dds`.
The selected Border needs a positive effective alpha to enter the renderer.
When the declared zero is retained as local alpha, it fails that gate
under the finite parent-alpha path.

The [form and template input record](action-menu-timer-icon-style.md#inputs-and-method)
identifies those carriers. The same SQWT extraction and source replay
identify the two selected common resources. Python Expat supplies the
decoded line locations.

| Carrier under `client/sqwt` | Carrier bytes | Carrier SHA-256 | Decoded bytes | Decoded SHA-256 |
| --- | ---: | --- | ---: | --- |
| `common/default.style` | 353783 | `632b314cb2257fcbee42d4b002989a58dfeb42e64af864c1f5356336dc233dc0` | 353775 | `33bb178c3b172c62eeb65e8bcaf94f701a0ec3921564e27a619516900896d9f6` |
| `common/default.skin` | 141967 | `6788f2986d9cc8aeab83fcdbcf7a9115d3576ecfabf40529cc861f41f0df5640` | 141959 | `929e65e9d5f191292d9b044e3e659ba115f18f6b3d8a82894046a7c75cbcad5a` |

WindowContext draw requires the owner check at `0x008CE7D9..0x008CE7F9`,
byte `+0x128` equal to 3 and nonzero byte `+0x12B`. Its renderer loop
requires effective alpha `+0x10C` greater than the binary32 zero at
`0x00FB7A64`, nonzero extents at `+0xF8` and `+0xFC`, and a zero
result from `0x008CBED0`
(`0x008CE9F6..0x008CEA48`). The call at `0x008CEA77` passes the
effective color vector at context `+0x100` to `0x008CF4A0`, which puts
its pointer at draw argument `+0x10`. The loop calls virtual `+4` of
each nonnull renderer with nonzero byte `+4` at `0x008CEA87..0x008CEAA8`.

Before the loop, `0x008CE838` passes context `+0x58` to `0x008CBEF0`.
When context byte `+0x6D` is nonzero, `+0x6C` equal to 1 requests
scissor disable. Other `+0x6C` values reach `0x008CBF2C`, which requests a scissor
with the stored left and top and their sums with width and height.
With render global `0x013764A0` zero, `0x00CA3E30` selects
`0x00CA3C60`, which uses state `0xAE` and clamps the enabled rectangle
against the render target bounds before the device request through
`0x0041BD90`. A zero `+0x6D` leaves this helper's scissor state alone.
The page template's ContentPresenter at line 312 declares
`ClipToBounds` false. The actual scissor at the selected draw remains
a separate condition.

For a selected `RenderSkin`, virtual cell `0x01066938` leads through
`0x008E2670` to `0x008E2450`. That routine requires nonempty skin
records and a nonnull selected Frame record at `0x008E2456..0x008E24C5`.
With a nonnull Frame skin, it copies the effective vector to renderer
`+0x58..+0x64` at `0x008E25CF..0x008E25E4`. Enable byte `+0x115`
equal to 1 admits the `0x008E20F0` call at `0x008E261B` with zero
offsets. The CellSkin branch requires a resolved
texture at `0x008E2362..0x008E236B`. The `1,1` dimensions select
`0x008E0930` at `0x008E2427`, which passes the effective color pointer
at `0x008E09BA` to `0x008E00F0`.

The `Stretch` parser stores draw mode 0 at `0x009A84B9`. That mode
reaches `0x00CA58A0` at `0x008E01FD`. With zero offsets, the zero
render-global branch reaches `0x00CBC910` through `0x00CBCC50` at
`0x00CBCF02`. The other branch reaches `0x00CBAB20` through
`0x00CBB1E0` at `0x00CBB646`. Both quad builders call `0x00CB9640`
with the effective color. The packer clamps the fourth lane to `[0,1]`,
multiplies by 255 and truncates at `0x00CB964B..0x00CB968E`.

On an admitted descendant skin draw, the page Label's alpha can reach
the packed skin vertex through the WindowContext parent chain. Live
context ancestry, selected Frame and texture, frame delivery, and final
pixel compositing remain unresolved.

## OBSERVED page storyboard completion target

The Next and Prev Storyboards at template lines 316 and 335 both declare
`CompletedCommand` as `UILuaCommands.FinishAnimation`. Their
`CompletedCommandTarget` bindings specify `RelativeSource=TemplatedParent`
and omit both `Path` and `Mode`.

Storyboard construction initializes the pointer holder at `+0x160`
to null with descriptor `0x013616D0` at `0x009A68D0..0x009A68EC`. Before reading
the storyboard attributes and children at `0x00949DC3`, the common
markup handler walks parent `+0x0C` links at `0x00949D5C..0x00949D79`.
When terminal markup `+0x10` holds a nonnull owner, the handler passes it
to the holder setter `0x009A65A0` at `0x00949D87`. On the selected
ControlTemplate construction path that owner is the requesting outgoing
Label. The preseed precedes processing of the explicit binding.

Storyboard markup attribute cell `0x0106DC44` leads through `0x00946C00`
and `0x00946A30` to the generic property setter. The `CompletedCommandTarget`
descriptor selects the direct Storyboard setter arm at
`0x009A6C24..0x009A6C45`. It uses `+0x160`, separate from the attached
`TargetName` proxy and timeline target cache. TemplatedParent dispatch
at `0x00911C19..0x00911C28` starts at the Storyboard itself. Its cells
`0x0107C350` and `0x0107C338` select `0x00910AB0` and `0x009AC410`,
which follow timeline owner `+0xE0`. BeginStoryboard's `0x009ADC90`
continues to the CommandTrigger subobject, where `0x009C24E0` returns
the same Label from trigger `+0x40`.

Binding construction initializes mode 0 at `0x00999C85`. An omitted path
leaves the source descriptor null at `0x009120D7..0x009120E3`. Storyboard
activation cell `0x0107C354` selects the shared listener walk `0x00912190`.
The Label activation path through `0x00937CD0` and `0x0092A060` also calls
that walk at `0x0093CC5D`. On admitted activation, `0x00999350` retains
the source and target endpoints through
`0x00917220` and dispatches the mode-0 forward arm at `0x00999390` to
`0x009993C0`. The null source descriptor selects `0x00999A23`, which formats
the source pointer through `0x00915D00` and `0x00917FB0` and requests a
flag-0 target write at `0x00999A67`. The holder setter calls `0x00918760`
through `0x009169A0` at `0x009A5F20`. Its pointer decoder `0x00916860`
looks up the parsed pointer in the Sqwt thread-local map at context
`+0x2118`, and `0x009187AF` casts the result to `FrameworkElement`.
The holder helper `0x009C3820` skips pointer replacement on equality at
`0x009C3877..0x009C3879`. For an admitted changed value it retains the new
pointer, releases the old pointer, and stores the result at
`0x009C388F..0x009C38A2`.

In the forward single-repeat terminal branch described above, the group
evaluator call at `0x009ACB68` walks the child clocks at `0x009CACB7`.
With normal returns and no reentry or collection changes, the child
visits finish before the group completion call at `0x009ACEDD`.
Storyboard cell `0x0107C384` selects `0x009CAB00`, which checks for the
group's own completion and enters `0x009AD450`. That routine disables
the timer, clears running byte `+0x128` and calls `0x009A6490` through
cell `0x0107C380` at `0x009AD478`. With a command at `+0x158`, the
callback reads the retained target directly from `+0x160`. It adds
`0xB4` when nonnull and calls the command's `+8` slot at `0x009A64C9`.
The `CompletedCommand` setter at `0x009A6C4E..0x009A6CAE` uses name
lookup `0x00928280` and fallback `0x00928F90`. For a retained
`RoutedCommand` and nonnull Label target, the [explicit command route](sqwt-command-parameter-consumer.md#target-and-route)
raises `Executed` from the outgoing Label if `PreviewExecuted` allows it.

### Default completion record and Event arguments

Both Storyboards omit `CompletedCommandParameter`. The Storyboard
constructor passes descriptor `0x013616F4` and holder `+0x168` to
`0x00953B10` at `0x009A68F1..0x009A690B`. The helper sets the holder
to shared record `0x01361160` at `0x00953B1F`. The record's kind dword
at `+0x00` is in PE zero-fill. Startup `0x00F28730..0x00F28769`
initializes the string and clears the eight integer slots, leaving kind
0. See [command parameter storage](sqwt-command-parameter-grammar.md#callers-of-the-parser).

With that default still retained, the completion hook passes it at
`0x009A64C2..0x009A64C9`. The `RoutedCommand` event constructor copies
kind 0 to event `+0x24` at `0x0092916A..0x00929170`. If the route
reaches the ActionMenu Window's handler and its plain root subscription
matches, the handler uses the Window as its subscription sender. The
outgoing Label remains the routed source. A control name matching the root
becomes `_widget` at `0x005365B1`. A template key matching the root name at
`0x005365E2..0x005365F7` selects the kind-0 root adapter at `0x00536689`.
See [subscription keys](sqwt-command-parameter-consumer.md#subscription-gate)
and the [ActionMenu registration](https://github.com/XIVLegacy/xivl-client-scripts/blob/a99d17dc70e7017347c8ab2619537117ca0d9593/docs/action-menu-page-controls.md#L60-L88).

The root adapter supplies an empty template string at `0x006F5740`.
On the admitted Event path at `0x00896AF0`, the no-payload parameter
pushes `nil`, `"_widget"` and `"UILuaCommands.FinishAnimation"` at
`0x00749220..0x00749262`. The method call
through `0x00896CA0` supplies the resolved ActionMenu Lua instance as
`self`. The shared `_onUICommandEvent` wrapper forwards five argument
slots to that instance's `processUICommandEvent`, so its two payload
slots are nil. This argument shape depends on the route, subscription,
Event admission and Lua method invocation. See [native argument pushes](sqwt-command-parameter-consumer.md#script-entry)
and [Lua method frame](../script/delegate-command-producer.md#function-binding-value-and-supplied-frame).

### Interpretation and limits

The preseed supplies the outgoing Label. A successful forward transfer
of that same Label leaves the retained pointer in place. Completion
uses the pointer then held, with a null-target branch if the holder is
empty. The group order places any admitted writes from its terminal
child visits before this dispatch. The Lua `FinishAnimation` handler
clears `work.slotMoving` on delivery. See the
[page-control script record](https://github.com/XIVLegacy/xivl-client-scripts/blob/880a3e742f123b7e0e7c502c8ee1047eb8fed3dd/docs/action-menu-page-controls.md#L67-L97).
The trace does not establish live binding activation, child write
admission, behavior under reentry, or receipt of the completion by Lua.

## OBSERVED named StopStoryboard in the window template

The checked form assigns `ControlTemplate_Window_ActionMenu` to
`Window_ActionMenuWidget` at form line 10. The template declares that
key at line 2 and its trigger collection at line 7. The first three
actions in each selected EventTrigger are two `StopStoryboard` actions
followed by one `BeginStoryboard`.

| RoutedEvent and line | `BeginStoryboardName` in stop order | Begin `Name` | Child Storyboard completion |
| --- | --- | --- | --- |
| `Shown`, 8 | `ActionMenu_ClosingAnimation` (9), `ActionMenu_HidingAnimation` (10) | `ActionMenu_ShownAnimation` (11) | Omitted (12) |
| `Closing`, 22 | `ActionMenu_HidingAnimation` (23), `ActionMenu_ShownAnimation` (24) | `ActionMenu_ClosingAnimation` (25) | `ApplicationCommands.DestroyWindow` (26) |
| `Hiding`, 38 | `ActionMenu_ClosingAnimation` (39), `ActionMenu_ShownAnimation` (40) | `ActionMenu_HidingAnimation` (41) | `ApplicationCommands.InvisibleWindow` (42) |

The EventTrigger markup arm constructs the trigger at `0x0094967C` and
appends it to template `+0x24` at `0x0094968E..0x00949698`. The
`StopStoryboard` arm uses tag string `0x0106CB3C`, constructs the
action at `0x009499DB`, and appends it at `0x009499F8` before
reading its attributes at `0x00949A15`. The Stop and Begin markup
attribute callbacks `0x00946BA0` and `0x00946B60` pass action
`+0x18` to the generic setter. Stop's `BeginStoryboardName` descriptor
`0x013620B0` selects setter `0x009B42F0`, which uses the text
wrapper at action `+0x44`. The shared `Name` setter `0x00912D20`
uses dependency subobject `+8`, giving action `+0x20` for Begin's name.

The Control event route at `0x00938BE6..0x00938C5E` calls the base
route first. It visits the installed template's trigger collection if
event byte `+0x17` differs from 1, the descriptor is nonnull,
and the template exists. It passes the same collection to the selected
EventTrigger. On an admitted event, the EventTrigger compares its
descriptor at `0x009B1865..0x009B186B` and visits its actions in order,
passing the supplied collection to each action at `0x009B198B..0x009B1996`.

Stop action cell `0x0107DABC` selects `0x009B4270`. With an empty
cache at action `+0x4C`, it searches the supplied collection at
`0x009B4281`. Lookup `0x009C2530` walks trigger pointers at
`+8..+0x0C` forward and returns the first nonnull result from trigger
slot `+0x0C`. EventTrigger cell `0x0107D560` selects `0x009B1740`.
That routine walks its actions at `+0x64..+0x68` forward and returns
the first action whose name matches in the length and byte comparison
`0x00445D20`. The selected names each identify one Begin declaration
in the checked template. A miss leaves the cache null, returns without
stopping a timeline and allows a later search. A hit is stored at
`0x009B4286` and reused directly on a later call. The name's change
callback clears the cache at `0x009B425D` on descriptor index 0.
The constructor initializes the same slot to null at `0x009B43D2`.
This lookup has no second collection search or null collection guard.

At `0x009B4298` a hit calls action slot `+0x0C` with argument 0.
Begin cell `0x0106D7E0` selects `0x009AF760`. Begin previously
recorded its supplied collection at `+0x68` at `0x009AF701`.
When that pointer is nonnull, Stop passes null to `0x009C24F0`,
which clears the collection's current action slot `+0x1C` without
requiring the stopped Begin to be its current occupant. The helper
can also stop a nonnull prior occupant, including the same Begin,
when collection flag `+0x20` is 1 and the replacement is null
(`0x009C2505`). The constructor initializes that flag to 0 at
`0x009C27C9`. The selected Begin visits its timelines at
`0x009AF7BB` even when it has no recorded collection.

Storyboard Stop cell `0x0107C368` selects `0x009CACE0`. It walks
child timelines forward at `0x009CAD2B` and enters the base stop at
`0x009CAD42`. The selected discrete and DoubleAnimation child cells
`0x0106D770` and `0x0107DD10` also select that base stop,
`0x009AC3C0`. It disables the timer at `0x009AC3D1` and clears
active byte `+0x128` at `0x009AC3D6`. These stop bodies perform
no property write, final sample, or completion dispatch. Prior admitted
writes remain until another writer changes those values. See
[timer lifetime](sqwt-double-animation-clock.md#timer-dispatch-order-and-lifetime)
and the separate [terminal completion path](#observed-page-storyboard-completion-target).

On a normal Closing or Hiding visit, a selected Stop with constructor
flag `+0x3C=1` from `0x009B441D` can contribute to the EventTrigger's
handled byte even on a name miss. When event `+0x14` is zero, the
walker latches that flag before dispatch at `0x009B1957..0x009B1965`
and publishes it to event `+0x14` after the walk at `0x009B19CA`.
The Closing and Hiding producers initialize this byte to zero at
`0x00921B4A` and `0x00921F7A`. Their wrappers copy a final value
of 1 to cancel byte `+0x1C` at `0x00921DC4` and `0x00921DF4`.
The producers check that byte at `0x00921B84` and `0x00921FB2`
before their immediate close or hide paths.

A `BeginStoryboard` action carries the same flag, as the Anime page's
[Cancel byte](sqwt-anime-property.md#cancel-byte) section records.

The trace applies to the selected template with admitted actions and
normal returns. Live event delivery, cache validity under collection
mutation or target renaming, behavior under reentry, and later delivery
of either window completion command remain unresolved.

## OBSERVED local SqwtDrawOrder paint order

The checked form declares `Label_MenuSlot_1` through `Label_MenuSlot_4`
as direct children of the same Canvas at form line 43. None of the four
labels declares a local `SqwtDrawOrder` attribute. Canvas child-add cell
`0x0107FE90` selects `0x00995650`. With a nonnull child, it adjusts the
receiver from the `+0x194` subobject and calls `0x00940B30` at
`0x00995663`. That routine inserts the child and stores the parent
at child `+0xA4` (`0x00940B5D..0x00940B69`).

Visual descriptor `0x01359988` is named `SqwtDrawOrder` and has index
`0x0B` (`0x00F23390..0x00F2339F`). The Visual constructor initializes
its float at `+0x70` to zero at `0x00940701..0x0094071B`. The constructor
chain preserves the receiver for Label and Canvas. Label reaches
FrameworkElement through ContentControl and Control at `0x009742CA`,
`0x009361BC` and `0x00938CAC`. Canvas reaches FrameworkElement through
Panel at `0x009B98CA` and `0x00995B9D`. Both reach the Visual constructor
through UIElement at `0x0092F66D` and `0x0093C78C`. Visual property
info uses setter dispatch `0x0093FF90` (`0x00F233DA`), whose index-11
cell `0x00940108` selects `0x009400BA`. That arm parses the numeric text
through `0x0095E7B0`. On a changed admitted value, `0x009413B6..0x009413CF`
stores the binary32 value and requests notification. Callback `0x0093FE00`
selects the index-11 arm through cells `0x0093FF8B` and `0x0093FF78`, then
calls `0x0093FD70` at `0x0093FF35`. An equal finite value takes the skip
at `0x009413B4`.

### Empty literal on the dummy page Label

The authenticated ActionMenu form at line 174 declares an empty
`SqwtDrawOrder` on `Label_MenuSlot_Dummy`. Its parent is
`Grid_ActionCommands`, under the unnamed Grid below `Grid_Base` and
`Window_ActionMenuWidget`. The Label selects
`ControlTemplate_Label_MenuSlot`. The four numbered page Labels
sit inside the Canvas under sibling `Grid_MenuSlotCenter`.
These are separate authored parent sites.
[Authenticated form identity](action-menu-timer-icon-style.md#inputs-and-method).

The XML parser at
`0x00DC29D1..0x00DC29F9` skips value assignment for adjacent quotes
and still inserts the attribute at `0x00DC2A9D`. The attribute's
value wrapper starts with an empty string (`0x00DC349E..0x00DC34A5`).
The markup path forwards that wrapper at `0x009469D2..0x009469DF`.

On the admitted fresh Visual path, the empty string reaches the float
converter at `0x00988CD0`. Its fallback calls the CRT conversion at
`0x00988D3B`. The no-digit branch at `0x009EB9E3..0x009EB9EB` produces
positive zero, which the float converter stores as binary32 at
`0x00988D40`. The selected empty literal therefore requests zero.
The fresh Visual already holds zero, so `0x009413B4` skips the
value store and notification. An admitted write over a different finite
value takes the normal zero assignment path. STATIC. Live intervening
writes and the resulting paint remain UNKNOWN.

### Empty literal on the command Buttons

The authenticated form at lines 177-186 declares the same empty
`SqwtDrawOrder` on `Button_Command_1` through `Button_Command_10`.
The Buttons are children of `StackPanel_MainMenu` and select
`ControlTemplate_Button_MenuIcon` (OBSERVED).

The Button constructor path is
`0x00974410 -> 0x0097F200 -> 0x00954AB0 -> 0x00936190 -> 0x00938C80 ->
0x0092F640 -> 0x0093C750 -> 0x009405C0`. Visual construction passes
positive zero and complete-object `+0x70` to the initializer at
`0x00940701..0x0094071B`. The binary32 store is at `0x0095DA10`.
The Button primary table cell `0x01073CE0` selects the false-return
interceptor `0x00910B50`. The admitted generic Visual descriptor path
for `0x01359988` reaches `0x0095E7B0`, whose float conversion
call at `0x0095E7FB` selects `0x00988CD0` (STATIC).

The empty Button literal therefore requests the same positive zero.
When the owner still holds the fresh zero, the equality branch at
`0x009413B4` skips the value store and notification. Live intervening
writes and resulting paint remain UNKNOWN.

### Sibling order changes

With a parent present, `0x0093FD70` reads the child's old index, removes
it and reinserts it into that same parent's collection at `+0xAC`
(`0x0093FD73..0x0093FDAA`). Adding a second child promotes the single
slot to a list and sets parent `+0xB0` mask `0x01`
(`0x0093FC62..0x0093FCBB`). In the list case, `0x0093F560` searches
backward. The x87 comparison at `0x0093F5DC..0x0093F5EC` stops at the
last existing finite value less than or equal to the incoming value.
`0x0093FBE0` inserts after that entry, or at the front if there is no
match. Finite values therefore sort in ascending order. A new insertion
or reinsertion at an equal value follows the existing ties.

When the child index changes, global byte `0x0135C2B0` is zero, and
child `+0xA0` holds a drawing context, `0x0093FDD4..0x0093FDE6` passes
a predecessor to drawing-context virtual `+0x8C`. Helper `0x0093F730`
searches backward from the child for the preceding sibling with a
nonnull drawing context and can return null. DrawingToolContext cell
`0x00FA2970` selects `0x0054BB10`, which submits local operation
`0x0D` with the child and predecessor contexts when the command producer
is present. See the
[local command transport](sqwt-icon-control-textures.md#observed-ordinary-control-to-renderer).

WindowActor dispatch selects `0x007FA883` for `0x0D` and resolves the
child's renderer context through registry `0x0134E0A4`. A successful
lookup reaches WindowContext dispatch at `0x007FA8FF`. Cell `0x008CF3EC`
selects `0x008CF2E8`, which resolves a nonnull predecessor when supplied
and requires an existing renderer parent at child `+0x70`. The arm
removes and reinserts that child in the same parent at
`0x008CF34C..0x008CF35F`. Insertion `0x008CE440` puts it after a
predecessor found in that parent's child list, at the beginning for a
null predecessor, or at the end for a resolved predecessor absent from
the list (`0x008CE45A..0x008CE4F5`). Renderer creation and initial
parenting also request this list insertion through interface `+0x0C`
using the preceding drawing context (`0x0093F880`, `0x0054BBB0`,
`0x0093F9CD..0x0093F9F9`, `0x007FA504..0x007FA514`).

WindowContext draw `0x008CE7D0` requires state `+0x128` equal to 3 and
byte `+0x12B` nonzero, subject to the actor pass check at
`0x008CE7D9..0x008CE7F9`. When the child pass is admitted at
`0x008CEB47..0x008CEB58`, it visits the parent context's `+4/+8` child
vector forward and recursively calls draw at `0x008CEB85`. The
[renderer child order](#renderer-child-order) follows the visual sibling
order, so an admitted child at `0` is visited before a child at `0.5`
under the same parent. An unchanged visual index sends no reorder command.
The actual ActionMenu targets, visibility, resulting pixels and input
ordering remain unresolved.

### Renderer child order

STATIC. Take the visual children of one parent that hold a drawing context.
When the parent holds one too, the child vector of its renderer context keeps
them in visual order. The reading covers the direct references and table cells
named here, and a write that neither a `rel32` scan nor an address scan can
see is not excluded. No client ran.

The visual collection changes in two bodies, erase `0x0093F660` and sorted
insert `0x0093FBE0`. The erase is called only at `0x0093FD8D` and
`0x00940817`, the insert only at `0x0093FD99` and `0x00940B5D`. Those sites
are in reorder `0x0093FD70`, removal `0x00940800` and add `0x00940B30`.

Predecessor helper `0x0093F730` walks backward from the child and returns the
context of the nearest earlier sibling that has one, or null
(`0x0093F810..0x0093F86B`). Its five direct calls feed these requests:

| Case | Site | Request |
| --- | --- | --- |
| Add under a parent with a context | `0x0093FB41..0x0093FB70`, from the VisualParent arm at `0x0093FF29` | insert after the predecessor |
| Context created under a parent with a context | `0x0093F9CD..0x0093F9F9` | insert after the predecessor |
| Context created for a parent, each child with a context in index order | `0x0093FA14..0x0093FA93` | insert after the predecessor |
| Context created with E+`0x74` mask `0x04` set | `0x0093FA99..0x0093FACB` | move after the predecessor |
| Changed sibling index | `0x0093FDD4..0x0093FDE6` | move after the predecessor |

An insert is interface `+0x0C`, `0x0054BBB0`, operation `0x21` with parent,
child and predecessor. A move is context `+0x8C`, `0x0054BB10`, operation
`0x0D` with child and predecessor. The VisualParent arm makes its insert
request before it calls primary `+0x40` at `0x0093FB8E`, the slot through which
a Window [registers on the desktop](../input/sqwt-pointer-route.md#raise).

Removal reaches the same arm with no parent. It calls context `+0x2C` with 0
(`0x0093FB74..0x0093FB7B`) and sends no list change, so the renderer entry
stays until a later insert moves it or the context is destroyed. The helper
reads the visual collection only, so a removed child is never a predecessor.

The insert request is skipped when global byte `0x0135C2B0` is set, and the
move request is skipped on the same test. The only store to that byte is in
`0x00974230`, reached through `0x005483E0`, whose only call is `0x004DBE59` in
MainModule destructor `0x004DBE10`.

Each insert site also skips its request when producer pointer `0x0135C2AC` is
null (`0x0093F9EB`, `0x0093FA74`, `0x0093FB62`). The pointer is set by
`0x009741F0` from RaptureSqwtInterface constructor `0x0054E190`, whose table
`0x00FA2D8C` holds `0x0054BBB0` at `+0x0C`. Its other stores write null, at
`0x00974206` and `0x0097425E`, in the producer base destructors `0x00974200`
and `0x00974250`. The first is called from interface destructor `0x0054BFA0`
(`0x0054C138`) and from two unwind blocks. The second is the cell of base table
`0x01073574`. Both are teardown paths. The move sender also needs global
`0x01336BA8`, stored at `0x00553DDB` in DrawingToolContext constructor
`0x00553D90` with no other direct store.

Both operations pass sender `0x0054B0D0` into the one
[SceneModule queue](sqwt-text-colour-lanes.md#peer-record-and-message).
`0x004E8350` calls push `0x004E82A0` again after `SwitchToThread` until a slot
takes the message, so a full queue drops nothing.

WindowActor operation `0x21` resolves the three contexts in registry
`0x0134E0A4` and calls insert `0x008CE440` at `0x007FA514`. The insert first
erases the child from an old renderer parent (`0x008CE455`). Operation `0x24`
creates a context and `0x25` destroys it through `0x008CDF10`, which removes
it from the registry, its parent and its children. The renderer child vector
changes in insert `0x008CE440`, called at `0x007FA514` and `0x008CF35F`, and
erase `0x008CDDF0`, called at `0x008CDFC4`, `0x008CE455` and `0x008CF356`.
Vector insert `0x008CFC80` is a shared body with one call in
`0x008CD000..0x008D0400`, at `0x008CE4F5` inside insert `0x008CE440`. An inline
write to the vector by other code is not excluded.

A second sender of `0x0D` at `0x0054F0B0` in publisher `0x0054E890` requires
state byte `+0x5B` mask `0x04`. The writes found for states returned by
`0x00559DE0` set mask `0x01` (`0x0055A421`) or `0x02` (`0x0055A655`) or clear
bits (`0x0054D36E`, `0x0054F0B9`). None sets `0x04`. Method `0x00546CF0` does
set it (`0x00546CF4`), with dirty byte `+0x5C` and its argument at `+0x3C8`, the
field the sender reads at `0x0054F09B`. No `rel32` call or jump and no stored
address reaches that method.

Each request above places one child directly after the nearest earlier visual
sibling that has a context, or first. Applied in queue order, these keep the
current visual children in visual order. An entry left by a removed child can
lie between them and does not change their relative order.

To reproduce, scan the executable sections for `rel32` targets and all
sections for the addresses of `0x0093F660`, `0x0093FBE0`, `0x0093F730`,
`0x008CE440`, `0x008CDDF0` and `0x00546CF0`, list the `rel32` calls of
`0x008CFC80`, then scan all sections for the addresses `0x0135C2AC` and
`0x0135C2B0`. Disassemble the sites above with Capstone 5.0.7 over file backed
PE sections.
