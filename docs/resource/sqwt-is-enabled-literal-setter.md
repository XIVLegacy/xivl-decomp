# Sqwt IsEnabled literal Setter contract

The identified ffxivgame.exe is 15996808 bytes with SHA-256 9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9, PE32 machine 0x014C, optional-header magic 0x010B and image base 0x00400000. All locators below are VAs. Direct PE mapping, LLVM disassembly, little-endian table reads and RTTI traversal establish static instructions and data. They do not observe execution.

Initializer 0x00F229D0..0x00F229F3 associates ASCII IsEnabled at 0x0106BF18 with descriptor 0x01359490, parser index 6 and metadata 0x30. RTTI identifies primary table 0x0106C3CC as Sqwt::UIElement. Its constructor supplies logical true to packed property E+0x134 through 0x0093DBD0 at 0x0093C7E2..0x0093C7F9. With that metadata unchanged, the immediate initialized packed byte is 0x63. Later state remains conditional.

The built-in Setter branch at 0x0094BC46 constructs 0x0094F0E0, whose table 0x0106DB68 is identified by RTTI as Sqwt::Markup::SetterMarkupObject. Attribute handler 0x0094F190 passes Property to wrapper M+0x74 and Value to wrapper M+0xC8. Value also sets M+0x170=1. Successful recursive parsing invokes table +0x14 at 0x00947283..0x0094728A, selecting 0x0094F220. That finalizer requires nonempty Property and the Value-present byte, walks ancestor +0x0C links, and takes terminal +0x10 as target. For empty TargetName and a non-null target it passes Property and Value to 0x00946A30, which calls generic property engine 0x00912850 with literal flag 0 after its namespace exclusions. Wrapper handling, parser selection and actual target admission remain conditions.

Unqualified lookup through 0x00910F60 and 0x00910B60 searches the registered info list. If lookup selects UIElement info 0x01359728 and descriptor 0x01359490, ordinary dispatch through info +0x0C=0x0091B440 selects parser 0x0093D090. Table 0x0093D320 ordinal 6 selects 0x0093D179, which passes E+0x134, incoming flag and notification flag 1 to 0x0093E350. Binding/interception branches must permit this route. The inspected UIElement +0x34 interceptor is false-returning 0x00910B50.

On the zero TLS +0x1C branch, preprocessing 0x00916310 preserves the original Value wrapper. Other preprocessing branches remain outside this ordinary-text contract. Caller 0x0093E350 handles sentinel 0x01356DA8 by setting packed bit 0x80 and returning AL=1 before conversion. An apparent success return is not proof of a Boolean store.

For non-sentinel text, 0x00988F90 compares against True at 0x010772F4 through 0x009D244E and returns normalized q=1 exactly when the comparator returns zero. With global 0x01363F24 zero and both pointers non-null, comparator 0x009D2346 folds ASCII letter case and compares through NUL. True and its ASCII case variants yield 1. False, 1, empty text, leading/trailing spaces and TrueX yield 0. There is no strict two-token validation, trimming or numeric Boolean conversion in that branch. Nonzero-global comparison behavior remains unknown.

Transition 0x0093E120 handles packed 0x80 cleanup before admission. It rejects flag 0 when bit 0x04 is set, and rejects flag 1 when bits 0x04 and 0x02 are both clear. On admission it sets 0x02. Flag 0 replaces bit 0x20 with q, and flag 1 replaces bit 0x40 with q. It compares current bit 0 with the conjunction of current bits 0x20 and 0x40. Only on mismatch does it set 0x08 and copy q into bit 0. The copy source is q, not the conjunction. Notification flag 1 calls 0x0093DF70 with that change result. These instructions do not support an unconditional Boolean assignment or precedence/inheritance names for the flags.

Getter table 0x0093A350 ordinal 6 selects 0x0093A29A -> 0x0093E100, which reads bit 0. Callback case 0x0093B987 also reads current bit 0 and requests notification using descriptor 0x0135956C, named IsEnabledChangedEvent by 0x00F22810. Its callback prelude invokes virtual +0x18 before checking context change state. No actual event delivery or downstream effect is established.

This contract is conditional on the built-in empty-TargetName route, selected registration and lookup, ordinary preprocessing and comparator branch, and admitted packed transition. It establishes no asset use, actual instance state, named-target resolution, style/trigger/template application, inheritance, disabled appearance, physical input acceptance or rendering effect.

## ItemEditWidget agreement setter

MEASURED. The standard `client/sqwt/widget/ItemEditWidget.form` is
5604 bytes with SHA-256
`7c99d56569a299c58ea9492b48a8b52e55d3e54ad37dccbc44e568c2d45c8770`.
Lines 60 and 66 place `CheckBox_TrashAgree` under `Grid_TrashAgree`
and select `Style_CheckBox`. Line 75 declares `Button_OK.IsEnabled`
as False. In the selected `ItemEditWidget.tpl` (584 bytes, SHA-256
`dca03d8a2b620e287a8a272131daf3ea12fce5d96cf202f67667cc5e05c8c5eb`),
lines 4 to 9 bind the two IsChecked trigger values to matching
IsEnabled Setter values with TargetName `Button_OK`.
[The Lua initialization and item predicates](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/item-sub-menu-and-discard-flow.md#discard-confirmation-gating)
are separate from the native property write.

STATIC. The
[retained Style Trigger action](sqwt-icon-control-textures.md#consoleicontray-styled-togglebutton-setter)
calls name lookup `0x00910980` at `0x009B2345` with parent fallback
enabled, then returns on a miss. On a hit, `0x009B238B` pushes zero
as the incoming property-write flag before the generic setter call
at `0x009B2395`. The Setter key and literal follow the same
IsEnabled descriptor route as the built-in literal Setter above
when that descriptor wins lookup. Ghidra instructions from
`0x009B2335..0x009B2395` match the section-mapped PE bytes.

### Agreement Setter target lookup

STATIC. Setter action `0x009B22C0` casts event `+0x08` to
DependencyObject at `0x009B2314`. Its nonempty TargetName arm builds a
name path at `0x009B2335 -> 0x0052D420`. The path parser `0x004EC300`
separates components on byte `0x3A` and retains their count at path
`+0x28`. `Button_OK` is one component. The caller passes the event
receiver, that path, parent fallback 1 and an initially null excluded
child to `0x00910980` at `0x009B2345`.

Lookup uses the receiver's primary `+0x20` at `0x009109AF`. On a miss
with fallback 1, call `0x009109D5` uses primary `+0x0C` to get its parent.
A null parent or global `0x01356B90` stops the search. Otherwise the
lookup retries the whole path at the parent and excludes the previous
receiver's subtree at `0x009109F0`.

RTTI identifies primary tables `0x0107EE5C`, `0x01074554` and
`0x01073CAC` as `.?AVCheckBox@Controls@Sqwt@@`,
`.?AVGrid@Controls@Sqwt@@` and `.?AVButton@Controls@Sqwt@@`.
Their `+0x0C` cells select `0x0092B5D0`, which reads receiver `+0x240`.
Their `+0x20` cells select `0x00910A10`. It first compares the requested
interned name with receiver `+0x1C`, then uses primary `+0x14/+0x10` to
visit children in ascending index, skipping the excluded child. It
recurses through each child's `+0x20` and returns the first match.

MEASURED. `Grid_EditArea` contains sibling `Grid_TrashAgree` and
`Grid_BottomButtonArea`. The first contains `CheckBox_TrashAgree`.
The second contains the only `Button_OK` in the standard form. This
topology was read from the decoded `ItemEditWidget.form` whose carrier
identity is above. Its decoded 5596 bytes have SHA-256
`fa1caa953560beae77641785deb6410075030df59d2fcd00e76d31b03e050781`.

INFERRED. With those controls, names and parent links retained, a
lookup from the CheckBox can miss its own subtree and `Grid_TrashAgree`,
then find `Button_OK` from `Grid_EditArea` below the form root. Native
materialization, traversal admission, an earlier same-name match in a
modified tree and the actual target of a live action remain conditions.

### Agreement checked notifications

STATIC. The selected Style route builds and assigns the Style inline at
`0x0093081E`, `0x00930833` and `0x00930842`. Generic reader `0x00947040`
visits its represented attribute vector before its child vector and end
hook. The form declares the CheckBox before `Button_OK`. The markup
order does not establish native attribute-vector order or a materialized
sibling when this inline Style assignment runs.

The IsChecked registration `0x00F23C70` uses descriptor `0x0135A79C`.
The ordinal 0 parser `0x0095D4F0` reaches `0x009321D0` at `0x0095D519`
with notify 1 and the incoming write flag. Its ordinary text branch
converts through `0x00988F90` and calls `0x0099C780`. Setter
`0x0095D440` reaches the same helper at `0x0095D465`. These paths use
descriptor `0x0135A79C` and callback `0x0095D2F0`. On the admitted
branch, equality with checked bit `0x20` at `0x0099C7DD` skips the
store and notification. A changed value stores at `0x0099C7F1` and
calls `0x0099C680` at `0x0099C806` when notify is 1.

Callback `0x0095D2F0` calls primary `+0x18` before the checked image
changes. The CheckBox's cell selects `0x00934B60 -> 0x0092DF20 ->
0x0093BD80`. Its admitted tail supplies the owner in event
`+0x08/+0x0C`, requests current text at `0x0093BEBD` and dispatches
through input `+0x34` at `0x0093BED2`. The
[property Trigger gates](sqwt-window-trigger-order.md#property-trigger-and-shared-event-flags)
include a descriptor comparison at `0x009B063F`. The changed Style
notification carries Style descriptor `0x01358A30`, which fails that
IsChecked comparison.

INFERRED. If the constructor's False checked seed remains, the script's
admitted True request for an item with neither materia nor the exclusive
flag can supply the first matching notification after the Style and
Button are materialized. On the retained False path the Button already
declares False. First automatic Style predicate evaluation and actual
notification delivery remain UNKNOWN.

### Agreement Setter and local value order

STATIC. The named action and the Button's literal both request flag 0
through the same property engine. If descriptor lookup and the packed
gate admit both, a later named write can replace the literal's flag-0
contribution. The False literal does not set packed bit `0x04`, which
would refuse another flag-0 write. The earlier packed transition also
depends on bit `0x40`. The metadata-selected path at `0x00912BC8` can
write that contribution with flag 1. A True local request therefore
leaves the other contribution and the effective-state comparison as
conditions. Reentry, later writes and actual enabled state remain
UNKNOWN.

These lookups and notifications were checked with Ghidra cross-references,
LLVM 21.0.0 x86-32 disassembly, PE section mapping and RTTI table reads.
Reproduce the asset reads with `xivl-cli extract-resource --as sqwt`
and `verify-extraction --source`, then compare the decoded ancestry and
the Setter's exact TargetName with the listed lookup callers.

### CheckBox template and agreement frame

STATIC. CheckBox constructor `0x009B6A40` calls ToggleButton
`0x0095D620` at `0x009B6A6D` and installs primary table
`0x0107EE5C` at `0x009B6A82`. It constructs the BulletDecorator
at CheckBox `+0x3B8` through `0x009C9C60` and passes it as
the template root at `0x009B6AB0 -> 0x0099B2B0`. The
BulletDecorator constructor installs its embedded BulletControl
primary table `0x01083F94` at `0x009C9CC1`, and constructs a
Grid and ContentPresenter at calls `0x009C9CE6/0x009C9CF8`.
The CheckBox requests its embedded ControlTemplate at `0x009B6B94`.

STATIC. The key writer at `0x009B6B29` requests
`CheckBox:UncheckedButton:Frame,CheckedButton:Frame` on
the embedded BulletControl at CheckBox `+0x668`. The separate
writer at `0x009B6B7B` requests
`CheckBox:UncheckedBackground:Frame,CheckedBackground:Frame` on
the CheckBox itself. CheckBox primary cells `0x0107EF80/0x0107EF84`
select the jumps `0x009B6A20/0x009B6A30`, forwarding to the same
[image-index handlers](../input/game-controller-startup.md#checked-state-callback-changes-the-image-part-index)
that write index 1 when checked and 0 when unchecked.
Ghidra instructions in these constructors and jumps match the
section-mapped executable.

MEASURED. In the selected `common/default.style` (353783 bytes,
SHA-256 `632b314cb2257fcbee42d4b002989a58dfeb42e64af864c1f5356336dc233dc0`),
lines 2612 to 2615 define `CHB_basis` with only
`CheckedButton` and `UncheckedButton`, redirecting to
`CHB_basis_checked` and `CHB_basis_unChecked` Button styles.
The selected Frame rows name four Stretch 1-by-1 cells in
`common/default.skin` lines 439 to 450 (141967 bytes, SHA-256
`6788f2986d9cc8aeab83fcdbcf7a9115d3576ecfabf40529cc861f41f0df5640`).
Each cell is 20 by 20 with HitMargin 2 on all sides.

STATIC. BulletControl slot `+0xEC` selects the
[skin size installer](sqwt-animation-skin-clock.md#border-minimum-and-drawing)
`0x00931720`; slots `+0x9C` and `+0xDC` select
`0x008E92C0` and `0x0092A250`. The latter seeds its desired
size from the installed skin minimum before taking larger child
dimensions. On a retained Frame skin and unit scale the
[minimum calculation](sqwt-number-input-button-frames.md#layout-minimum)
supplies 16 by 16 for this bullet. The scale method from slot
`+0xC8` is `0x0092B600`.

INFERRED. The agreeing style keys can select those stock bullet
frames in the respective retained checked states. The minimum
depends on successful style installation and effective scale. The
arranged size, condition writers, clipping, physical hit location
and outcome of any agreement input remain UNKNOWN.

### Primary agreement click

STATIC. The CheckBox constructor installs input table `0x0107ED34` at
complete receiver+0xB4 at `0x009B6A88`. Its `+0x58` cell selects the
[child-first point query](sqwt-command-parameter-consumer.md#local-hit-flags-and-child-first-query)
`0x00939B10`. The CheckBox primary `+0x38` cell selects the ordinary
self test `0x0092B640`. The point walk can return a child before
evaluating the parent's local hit flag.

STATIC. CheckBox input cells `0x0107EDE0`, `0x0107EDE4` and
`0x0107EE30` select the
[ButtonBase press, release and leave handlers](../input/sqwt-pointer-route.md#button-and-togglebutton)
`0x0097EFF0`, `0x0097F080` and `0x0097F130`. A qualifying primary
preview press arms IsPressed, a delivered leave clears it, and an
admitted preview release with ClickMode 2 uses the arm to raise Click.
CheckBox input cell `0x0107ED68` takes the Click through
`0x0097ECE0`. The primary call at `0x0097ED20` precedes the command
check and selects `0x0095D2B0` through cell `0x0107EF78`. The latter
calls primary `+0x12C` at `0x0095D2BB`, selecting `0x0095D470`.
On its admitted changed-value branch this stores the complement of
the checked bit at `0x0095D4D6` and requests notification through
`0x0099C680` with descriptor `0x0135A79C`. The local mask 2 test
at `0x0095D4A6` can skip the store.

MEASURED. The installed standard `Grid_TrashAgree` declares its own
IsHitTestVisible False at form line 60 and holds the agreement CheckBox
at line 66. The CheckBox declaration supplies no Command. INFERRED.
If the settled stock agreement area takes the primary gesture and
admits the retained button route, the Click can change its IsChecked
value before any command check. The exact first hit at the edge of
the arranged bullet, event delivery and subsequent named Setter
outcome remain unmeasured. The table cells and instruction listings
were checked against the section-mapped PE.

## Conditional Window notification path

Direct PE table reads and LLVM 21.0.0 disassembly of the identified
ffxivgame.exe establish a concrete Window notification path. Offset-zero
RTTI .?AVWindow@Sqwt@@ anchors primary table 0x0106A0BC. Its slots
+0x18, +0x14 and +0x10 select 0x00934B60, 0x00937170 and 0x00937140.

Callback 0x0093B700 invokes +0x18 at 0x0093B732 before testing the
context change bit at 0x0093B739. The Window prelude calls
0x0092DF20 -> 0x0093BD80 -> 0x00912AC0. At 0x00912B6E, the last
function tests context metadata bit 0x10 independently of the change bit.
With context metadata still 0x30, a successful owner-property read at
0x00912B95 reaches +0x14 and +0x10. Each selected non-null receiver is
passed to generic property engine 0x00912850 at 0x00912BC8 with incoming
flag 1. Count helper 0x00937170 adds one to 0x0092C2F0's result when
E+0x318 is non-null. Index helper 0x00937140 delegates an index below that
base count to 0x0092D680 and otherwise returns the pointer stored at E+0x318. Read success,
actual counts, selected pointers and downstream effects remain conditions.

Thus change=0 does not bypass this Window prelude or its metadata test.
After its notification call at 0x0093E1EB, raw helper 0x0093E120 returns
without restoring the packed byte. These observations establish neither a
callback mutation nor post-notification preservation. The completed Window
construction byte and the effects of prior attributes, earlier Setters and
reached callbacks remain unresolved. No event delivery, input acceptance or
rendering effect follows.

## Join agreement Setter

MEASURED. The standard `client/sqwt/widget/RetainerDismissalWidget.form`,
the form `Ask/GrandCompanyOfficialJoinWidget` loads through `getFormName`, is
2684 bytes with SHA-256
`5cb51130f58d67faacaf3e8ed8a25b83a7266ceb7caa56086615e4b2adb78f99`. Its
decoded 2676 bytes have SHA-256
`b2d1b17c5611f6ed830d1c94fe9ee0c952183030c7802d6d11326dae061c2961`. Line 13
opens an unnamed Grid with `Margin` 2 and `IsHitTestVisible` False directly
under the root Window. Line 23 places `Grid_DismissalAgree` under it, and line
28 places `CheckBox_DismissalAgree` in that grid with `Style_CheckBox`. Line
32 places `Grid_Button` under the same unnamed Grid, and line 37 declares the
only `Button_Yes` with `IsEnabled` False.

MEASURED. The selected `RetainerDismissalWidget.tpl` is 586 bytes with
SHA-256 `133bcabf4dd769099262bec1a5144421dd700ee467d0bf06c3b6d7f222ea923f`.
Its decoded 578 bytes have SHA-256
`c76aad368469c861fe42d5e63d3162b7daac46c7e6835d3794e00ece7a32764c`.
Lines 4 to 9 bind the two IsChecked trigger values to matching IsEnabled
Setter values with TargetName `Button_Yes`.

INFERRED. The topology matches the ItemEdit one: the checkbox grid and the
button grid are siblings under one grid below the form root. The lookup rule
and the CheckBox constructor, frame and click routes above name no form, so
the same inference applies. A lookup from the CheckBox misses its own subtree
and `Grid_DismissalAgree`, then finds `Button_Yes` from the unnamed Grid.
Native materialization, an earlier same-name match in a modified tree and the
actual target of a live action remain conditions. The keyboard focus order and
the physical gesture on the form are not recovered.
