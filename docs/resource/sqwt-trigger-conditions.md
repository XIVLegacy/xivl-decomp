# Sqwt trigger conditions and actions

A Sqwt trigger is a listener with no memory. It is tested only when an event
reaches the element that owns it. A property trigger or a MultiTrigger runs its
actions each time a watched property reports a change while the test holds. It
keeps no active state, has no exit arm and restores nothing. Inside one trigger
collection the first trigger that runs its actions ends the walk. This page
gives the condition grammar, the compare lanes, the action walk and the rules
for several triggers that write one property.

## Input and method

FINAL FANTASY XIV 1.23b `ffxivgame.exe`, build `2012.09.19.0001`, PE32 x86,
15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs. Capstone 5.0.9 disassembly, direct PE section
reads and the RTTI catalog produced the STATIC facts. MEASURED facts come from
the installed `.form` and `.tpl` files, decoded with
`xivl-tools:tools/blowfish.py` under the exact basename and read with Python
ElementTree. This is static work. Nothing was observed in a running client.

In the tables, T is a complete trigger, C a Condition, X an action, A the event
argument object and E the element that owns the Style or template.

## Trigger classes

STATIC. The binary has four concrete trigger classes. It has no `DataTrigger`
class or string, and no `EnterActions` or `ExitActions` string. The tag reader
`0x009495E0` compares the tag with `EventTrigger`, `CommandTrigger`, `Trigger`
and `MultiTrigger` in that order (`0x00949635`, `0x009496DD`, `0x0094976E`,
`0x009497F0`).

| Class | Constructor | Test cell and test | Default RoutedEvent |
| --- | --- | --- | --- |
| EventTrigger | `0x009B1BD0` | `0x0107D55C -> 0x009B1820` | none |
| Trigger | `0x009B0990` | `0x0107D0E0 -> 0x009B0620` | `0x01356D9C`, set at `0x009B0ABB` |
| MultiTrigger | `0x009AFE40` | `0x0107CE94 -> 0x009AFB20` | `0x01356D9C`, set at `0x009AFEF7` |
| CommandTrigger | `0x009B1110` | `0x0107D2DC -> 0x009B11F0` | `0x01358738`, set at `0x009B11A1` |

`0x01356D9C` is `DependencyPropertyChanged`, id `0x42`. `0x01358738` is
`Executed`, id `0x2A`. The other three constructors run the EventTrigger
constructor or its command source form, so every trigger carries these fields.

| Field | Meaning | Descriptor |
| --- | --- | --- |
| T `+0x44` | `RoutedEvent` descriptor | `0x01361C04` |
| T `+0x4C` | `SourceName` text | `0x01361C28` |
| T `+0x54` | `SourceType` text | `0x01361C4C` |
| T `+0x5C` | action collection, items at `+0x64..+0x68` | none |

## When a trigger is tested

STATIC. A trigger is tested through its primary slot `+8`, with E, A and the
collection as arguments. A linear sweep of `0x00910000..0x009D0000` looked for
an indirect call through slot `+8` whose result is compared with 1. The hits
that walk a collection are the three passes below. The other hits, at
`0x00920279..0x009213C3`, belong to command dispatch code.

| Order | Pass | Collection | Guard on A `+0x17` | Call |
| --- | --- | --- | --- | --- |
| 1 | Style | object at E `+0x1FC`, then `+0x24` | is 0 | `0x0092D142` |
| 2 | ControlTemplate | object at E `+0x318`, then `+0x24` | is not 1 | `0x00938C5E` |
| 3 | ContentTemplate | object at E `+0x354`, then `+0x24` | is 0 | `0x0093542B` |

The third pass sits in the ContentControl wrapper `0x00935380`. Its pointer is
the `ContentTemplate` holder, because the setter `0x00935C50` stores through
E `+0x354` with descriptor `0x01358F4C`. The first two passes and their guards
are on the [event order page](sqwt-window-trigger-order.md#conditional-event-passes).

Each pass walks forward from the first item and stops at the first trigger that
returns 1 (`0x0092D144`, `0x00938C60`, `0x0093542D`). The stop ends that pass
only.

INFERRED from the sweep. Loading a Style or template does not test its
triggers. A condition that already holds when the trigger is installed runs
nothing until a watched property next reports a change. An equal write does not
notify, so it does not cause a test. The route from a write to the three passes
is on the [change delivery page](sqwt-property-change-delivery.md).

## Property Trigger

STATIC, `0x009B0620`. The test returns 0 at the first failed step.

1. A `+4` is not null and its id byte is `0x42`.
2. T `+0x7C` is not null and its `+8` descriptor equals A `+0x70`. The parser
   resolved that descriptor once, on E, when `Property` was read
   ([reference producer](sqwt-window-trigger-order.md#tested-property-reference-producer)).
   A name that did not resolve leaves 0 there and never matches.
3. If the `Value` text at T `+0x84` is not empty, it is compared with the text
   at A `+0x1C` under the operator at T `+0x8C`. An empty `Value` skips this.
4. The action walk runs and its result is returned.

The compared text is not read by the trigger. The notifier `0x0093BD80` stored
E's current value text at A `+0x1C` before dispatch (`0x0093BEB0..0x0093BEBD`).
The call to `0x00911180` at `0x009B0651` returns only a type code for the
descriptor. It reads no value.

## MultiTrigger

### Conditions markup

STATIC. The MultiTrigger reader `0x0094FED0` accepts the child
`MultiTrigger.Conditions` without regard to case. Every other child goes to the
shared action reader `0x009498D0`. Inside it, `0x0094FDE0` accepts only the
exact tag `Condition` and skips any other child without an error.

| Attribute | Stored at | Default |
| --- | --- | --- |
| `Property` | C `+0x3C`, as text | empty |
| `Value` | C `+0x44`, as text | empty |
| `SqwtOperator` | C `+0x4C`, one byte | 0 (`0x0094EC41`) |

The attribute names are matched exactly (`0x0094EC70`). Unknown attributes are
ignored. The end hook `0x0094ED50` drops a Condition whose `Property` is empty
(`0x0094ED82`). Otherwise it builds the Condition and appends it to the
collection at T `+0x7C`, so file order is test order.

### Evaluation

STATIC, `0x009AFB20`. The conditions are joined with AND.

1. A `+4` must be present with id byte `0x42`.
2. Start with `matched = 0` and walk the conditions forward.
3. For each condition, read the property named by its text from E with
   `0x00911020` (`0x009AFC17`). A failed read returns 0 at once.
4. If the condition `Value` is not empty, compare it with the text just read. A
   failed compare returns 0 at once, and later conditions are not read.
5. If the name string of the changed descriptor at A `+0x70` equals the
   condition `Property` text, set `matched = 1` (`0x009AFC60..0x009AFC9A`).
6. After the last condition, run the action walk only when `matched` is 1
   (`0x009AFD05`). Otherwise return 0.

An empty collection never sets `matched`, so a MultiTrigger with no conditions
never runs. A condition with no `Value` always passes and still serves as a
change source.

The two uses of the name differ. The read in step 3 finds the property through
a [hash that folds ASCII case](sqwt-qualified-property-lookup.md#generic-descriptor-and-case-handling).
Step 5 compares bytes and does not fold case. A condition spelled in another
case can pass and still never start the trigger.

The trigger stores no result between calls. While all conditions hold, each
change of any watched property runs the actions again. The
[Talker trigger](logcontrol-talker-name.md#receivetell-on-a-processed-logwidget-row)
is a shipped example.

## Comparing a value

STATIC. Trigger and Condition use one compare helper, `0x009AF8D0`. Its inputs
are the type code, the current text, the `Value` text and the operator.

### Operator

`0x00915F50` turns the attribute text into a code through the table at
`0x012DFEE0`. Any other text gives 0. A Trigger or Condition with no
`SqwtOperator` also has code 0 (`0x009B0A22`, `0x0094EC41`).

| Text | Code | Passes when |
| --- | ---: | --- |
| `==` | 0 | current equals Value |
| `!=` | 1 | current differs from Value |
| `>` | 2 | current is greater than Value |
| `>=` | 3 | current is greater or equal |
| `<` | 4 | current is less than Value |
| `<=` | 5 | current is less or equal |

### Type code and lane

`0x00911180` resolves the property on E and returns the code of its descriptor.
A failed lookup returns `0xFF` (`0x009111EE`). A descriptor with no type key at
`+0x1C` returns 1 (`0x009111E3`). A key missing from the 34 row table at
`0x013612D0` also returns 1 (`0x009A2D67`). The result is cached at descriptor
`+0x20`. The table is filled at `0x00F287E0..0x00F28BA4`.

| Code | Type keys | Lane | Uses the operator |
| ---: | --- | --- | --- |
| 2 | `int` (`.H`) | integer, `0x009B0000` | yes |
| 4 | `float` (`.M`), `FontStretch` | float, `0x009B0090` | yes |
| any other | `bool` is 6, `unsigned char` is 3, `double` is 5, Visibility is 12, strings and most enumerations are 20 | text, `0x00445D20` | no |

- **Text lane.** The lengths and all bytes must be equal. There is no case
  folding and no trimming. The operator is never read, so `!=` on a Boolean or
  a string behaves as `==`. The plain Boolean printer `0x00989060` writes
  `True` and `False`, so `true` does not match.
- **Integer lane.** Both texts pass through `0x00988A30`, the
  [signed conversion](sqwt-markup-font-numeric-properties.md#fm-03-preprocessing-and-signed-numeric-conversion),
  and are compared as signed dwords. Text with no digit is 0.
- **Float lane.** Both texts pass through `0x00988CD0`. `Auto` and `NaN` give
  `-20000000.0`, `PositiveInfinity` gives `10000000.0` and other text goes to
  the runtime float parser at `0x009DAB73`. The three words match without
  regard to ASCII case. The compare is exact with no
  tolerance, so `1` matches the printed `1.000000`. If either side is an actual
  NaN, only `!=` passes.

The jump tables are `0x009B007C` and `0x009B0154`. Both send code 0, and any
code above 5, to the equality arm.

## CommandTrigger

STATIC, `0x009B11F0`. The event id must be `0x2A` and the command pointer at
A `+0x1C` must equal the one at T `+0x80`. If the parameter record at T `+0x90`
has a nonzero kind, `0x0099DC60` must find it equal to the record at A `+0x24`.
Kind 0 means no filter. Then the event record is copied into
`RoutedCommandParameter` at T `+0xBC` with notification on (`0x009B1244`), and
the action walk runs. The copy comes before the source tests of the walk, so it
happens even when `SourceName` or `SourceType` then rejects the event.

## Action walk

STATIC. All four classes end in `0x009B1820`.

1. If A `+0x14` and A `+0x15` are both 1, return 1 and run nothing.
2. The descriptor at A `+4` must equal T `+0x44`, else return 0.
3. A `SourceType` that is not empty must name the class of the source at
   A `+8` or one of its bases, else return 0. The test searches for the name
   between dots in the class path (`0x00933400`).
4. A `SourceName` that is not empty must equal the source's name, else
   return 0 (`0x009B1907`).
5. Run every action in collection order through slot `+8`.
6. Store the two latches and the handled byte as described below. Return 1.

Step 1 comes before the event test. For an EventTrigger the walk is the whole
test. Once both bytes are 1, the first EventTrigger in a later collection ends
that collection's pass, even if it listens for another event.

A trigger with no actions still returns 1 when it matches, so it also ends the
pass. An action's failure is not reported to the walk.

### Latches

Each action has two fixed bytes, set by its constructor. The page on the
[Anime property](sqwt-anime-property.md#cancel-byte) covers Begin and Setter.
The table completes the set of callers of the base constructor `0x009ADCA0`.

| Action | Constructor | X `+0x3C` | X `+0x3D` |
| --- | --- | ---: | ---: |
| BeginStoryboard | `0x0094D740` | 1 | 0 |
| StopStoryboard | `0x009B4360` | 1 | 0 |
| PauseStoryboard | `0x009B3FC0` | 1 | 0 |
| ResumeStoryboard | `0x009B3C20` | 1 | 0 |
| SoundPlayerAction | `0x009B33F0` | 0 | 1 |
| ExecuteCommandAction | `0x009B2D00` | 0 | 0 |
| Setter | `0x009B25E0` | 0 | 0 |

The first latch is set by an action with X `+0x3C` of 1 while A `+0x14` is 0.
The second is set by an action with X `+0x3D` of 1 while A `+0x15` is 0. After
the last action both latches overwrite A `+0x14` and A `+0x15`
(`0x009B19CA`, `0x009B19CD`). A value of 1 from an earlier trigger is therefore
cleared by a later completed walk.

The walk skips an action only when both of its bytes are 1 and both event bytes
were already set. No constructor sets both bytes, so with these constructor
values every action runs.

One trigger that holds both a storyboard action and a sound action leaves both
event bytes at 1 when they started at 0. If it is a Style trigger, triggers in
the ControlTemplate and ContentTemplate passes run nothing for that event
object unless a byte is cleared in between.

### Handled byte

If no action raised A `+0x16`, the walk sets the handled byte A `+0x19` to 1
(`0x009B19D2`). ExecuteCommandAction raises A `+0x16` after it sends a command
(`0x009B2B80`), but not when its command pointer at X `+0x44` is null. The walk
then clears both A `+0x16` and A `+0x19` at once (`0x009B19A3..0x009B19A7`). So
a matched trigger marks the event handled, unless it sends a command. In that
case the walk itself leaves the byte at 0, even if it was 1 before.

## Setter apply and restore

STATIC. The Setter action `0x009B22C0` takes the event source at A `+8` as its
target. A `TargetName` replaces it through the
[name search](sqwt-is-enabled-literal-setter.md#agreement-setter-target-lookup),
and a miss ends the action. It then calls the property engine `0x00912850` with
the property name, the value text and flag 0 (`0x009B238B..0x009B2395`). The
result is ignored.

- Flag 0 is the same write that a literal attribute and a markup Setter make.
  There is no separate trigger layer above the local value.
- The action does not read or save the old value. Its stop, pause and resume
  slots are bare returns (`0x009B2260`, `0x009B2270`, `0x009B2280`).
- No trigger class has a path that runs when the test becomes false. A failed
  test only returns 0.

To undo a Setter, the markup needs a second trigger for the opposite value.
Replacing a Style stores the new pointer (`0x009C3820`). That routine makes no
property write itself. It then calls the change callback `0x0092DAB0`, which
has no arm of its own for the Style ordinal. No undo of earlier Setters was
found on that route.

A changed write notifies before the property engine returns. The nested change
runs the passes of the element that was written before the next action of the
outer trigger starts.
This nesting uses a new event object, so the latches are not shared.

## Several triggers and one property

INFERRED from the rules above, for one event object and no replaced templates.
A trigger whose `SourceName` or `SourceType` rejects the event does not match,
so the walk goes on to the next trigger.

| Case | Result |
| --- | --- |
| Two matching triggers in one collection | Only the first in file order runs. |
| A Trigger with no `Value` before one with a `Value`, same property | The second never runs. |
| Matching triggers in Style and ControlTemplate | Both run, Style first. If both set one property, the ControlTemplate write is last and stays. |
| The same with ContentTemplate | It runs third, so its write stays. |
| Two Setters for one property in one trigger | Both write in order. The last stays. |
| Two triggers for different properties, both conditions true | The trigger whose property changed last wrote last. There is no rank. |
| A direct write after a trigger | The direct write replaces the Setter value when the property accepts flag 0. |

Per property admission still applies. A holder can refuse a flag 0 write, for
example in the
[IsEnabled transition](sqwt-is-enabled-literal-setter.md).

## Shipped markup

MEASURED over the 1102 installed `.form` and `.tpl` files under `client/sqwt`.
ElementTree rejects `system/common/Staffroll.form` for an unbound prefix. The
client parser has no prefix check and
[accepts the file](component-xml-parser.md#installed-markup). It holds no
trigger text.

- `EventTrigger` occurs 1669 times, `CommandTrigger` 1133, `MultiTrigger` 82 and
  `Trigger` 77. There is no `DataTrigger`, `EnterActions` or `ExitActions`.
- `SqwtOperator` occurs twice, both `!=` with `Value="0"` in
  `widget/LogWidget.tpl`, on `IntData.Value1` and `IntData.Value0`. Their
  holder installs the `int` type key (`0x0095D9B0`), so the operator is
  honoured. No Trigger uses it.
- Every nonempty Boolean `Value` is spelled `True` or `False`. All other values
  are decimal integers.
- Conditions name `IsMouseOver`, `IsKeyboardFocusWithin`, `IsAnchorWithin`,
  `VisualOpacity`, `Talker`, `LastCategory` and `IntData` or `FloatData` values.
- No collection has two Triggers with the same property and value.

`widget/LogWidget.tpl` (21543 bytes as installed, before decoding, SHA-256
`1db2198b63cc37f8bbd6131e8029153a5a57bb529803bb865549f9e8a078c112`) depends on
first match. The first two entries of its ControlTemplate collection are plain
Triggers for `IsKeyboardFocusWithin` equal to `True` and to `False`. One of
them always takes a focus change. The later MultiTriggers in the same
collection that also name `IsKeyboardFocusWithin` can then start only from
their other conditions, such as `IntData.Value3` and `VisualOpacity`.

## Rule for a UI runtime

1. Test triggers only from a delivered event, never on load.
2. For each event, run Style, ControlTemplate, then ContentTemplate triggers.
   In each, stop after the first trigger that runs.
3. Join conditions with AND in file order. Require that one condition names the
   changed property. Treat no conditions as no match.
4. Compare as integer for `int`, as float for `float` and `FontStretch`, and as
   exact text for the rest. Apply the operator only in the first two.
5. Run all actions in file order. Let each Setter overwrite the live value, and
   never restore it.

## Reproduction

1. Check the executable digest.
2. Read the tables `0x0107CE8C`, `0x0107D0D8`, `0x0107D2D4`, `0x0107D554` and
   `0x0107D5F0`, slot `+8` each, and the operator table `0x012DFEE0`.
3. Disassemble `0x009AFB20`, `0x009B0620`, `0x009B11F0`, `0x009B1820`,
   `0x009AF8D0`, `0x009B0000`, `0x009B0090`, `0x00911180`, `0x009A2C90` and
   `0x009B22C0` to their last return.
4. Disassemble the markup routines `0x0094FED0`, `0x0094FDE0`, `0x0094EC70` and
   `0x0094ED50`.
5. Decode the `.form` and `.tpl` files and count the trigger, condition and
   action elements.

## Open

- Whether another code path calls slot `+8` of a trigger without testing the
  result. The sweep covers the listed range and one call shape.
- Replacement of a Style, template or collection by an action while that
  collection is being walked.
- A `{Binding}` in a Setter or Trigger `Value`. The markup path can attach a
  binding to the action or trigger itself. When the retained text is refreshed
  was not traced. Condition `Value` is copied without that parser.
- Values that start with `@`. Trigger and Condition values pass the reference
  preprocessor `0x00916310`, whose deferred arm was not followed here.
- The formatted Boolean getter arms of `0x00989060`, `Not` and `?`, were not
  tied to a trigger read.
- The meaning of A `+0x14` and A `+0x15` beyond the walk and the window
  [cancel byte](sqwt-anime-property.md#cancel-byte).
- The compiled markup factories, including MultiTriggerFactor `0x0108359C`,
  MultiTriggerConditionsFactor `0x010835C0` and CommandTriggerFactor
  `0x01083578`. No installed file uses the
  [compiled form](sqwt-input-bindings.md).
- The locale branches of the text and number converters.
