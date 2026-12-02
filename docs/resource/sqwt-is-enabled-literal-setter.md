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

INFERRED. If the event source is the retained agreement CheckBox
and its parent walk finds the form's Button, the trigger can
request a flag-0 True or False write over the earlier flag-0
markup value while the target's packed gate admits it.
The built-in false literal alone does not set packed bit `0x04`.
Actual attachment, trigger delivery, subsequent writes, the Button's
effective state and any physical input remain UNKNOWN.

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
