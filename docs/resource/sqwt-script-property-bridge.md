# Sqwt script property bridge

A widget script reaches Sqwt through three processor interfaces: one that sets
a property, one that gets a property and one that sends a storyboard command.
All three run on the caller's stack. No queue, lock or thread switch lies
between the Lua native and the property engine, so sets, gets and commands
from one script take effect in call order. One value kind is an exception. A
control passed as the value resolves its text first and can be written frames
later.

Failures are not uniform. A set to a missing scope, part or property does
nothing. A get of the same names pushes no result, and the native return check
then raises a Lua error instead of returning nil. A command to a missing
element or scope still runs, with no target. None of the three tests the form
object itself.

`SetListPropertyProcessor` has no caller in this executable. The list natives
use the ordinary set processor.

`STATIC` is read from the cited instructions or data. `INFERRED` is a role or
a run-time result that the bytes do not state. `UNKNOWN` was not traced.
Everything here is static. Nothing was observed in a running client.

## Input and method

The input is retail 1.23b `ffxivgame.exe`, 15996808 bytes, PE32 image base
`0x00400000`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Addresses are VAs. Python 3.11.15 and Capstone 5.0.7 x86-32 decoded the
selected bodies from the raw PE bytes through the section table. Callers were
found by a scan of `.text` for `rel32` calls and jumps and of the file for
little-endian dwords. Class names come from the RTTI catalog
`config/ffxivgame.rtti.json`.

| Body, half-open | Bytes | SHA-256 |
| --- | ---: | --- |
| `[0x006F03C0,0x006F0838)` float set arm | 1144 | `e02c2a7db16a2eba42434f2fcfd826ad9c389669e7cb675f395f5b1237f06e52` |
| `[0x006E9AC0,0x006E9B78)` scope routing | 184 | `668c91b2b0805229ec46a063b94d64f4b19ae19bbb50863ebdbf20f6eabe2dbd` |
| `[0x005353E0,0x00535444)` scope lookup | 100 | `82425f2fea799654091420e6d3d90867f9e1cf9c994166792e0be066ef6c8bdd` |
| `[0x00538130,0x005384C2)` typed get | 914 | `d2aee6cec66aba6cfc34037f096b3120e52f401592657374b09ca2e06b1f94b7` |
| `[0x00537FA0,0x005380A9)` text read | 265 | `5d8363274f5260d778724d45f1a7ca7123ed126acff9befc72791df32f91b937` |
| `[0x00537AF0,0x00537C06)` kind read | 278 | `60dbcdfc91dd58b226db1424b6c6f25b1983b10a05cf8ee66b714cc16dbb7ace` |
| `[0x006EBA80,0x006EBC07)` `_getProperty` | 391 | `9ecc1a07f69ee61973ef9eb6b2b3d2ef37923e9e808f58afca421bbd0fca9cfd` |
| `[0x006EBF30,0x006EC22C)` command native | 764 | `0a19739c8211fc2f9edb88cd5700372d1f8014e5c6dc94a2574127e0b1c05378` |
| `[0x005355C0,0x00535666)` command builder | 166 | `89951f4432ef7c131c4122fe8f71a8be9344bbea79f781bd43e2d3d74ec08d1d` |
| `[0x00538AF0,0x00538B66)` command execute | 118 | `c4fba841baf7ee4d4bb0ffa609e40dd585380767114e30d36a92bfd1946fef35` |
| `[0x00539140,0x005391C1)` unused list builder | 129 | `cfed3f280a9b21b175ae85dbb0936bb30f1e4b96d91a5fa8e4088dbf2abff36c` |
| `[0x0071C830,0x0071C928)` text listener | 248 | `89b14731b352247443e7538d1b4b7722aece5338d679948c68b8f969c6f747d9` |
| `[0x00578970,0x00578AA2)` Lua side update | 306 | `5abc10fae17a2f6436798e4932e68070c5ac463f8f60ee84000b9e26bb32b7f8` |
| `[0x004DAA10,0x004DAB46)` container update | 310 | `5a214cb6f84214a0e94b395f321846f61a66701673a450ed6263fa934b6fbf26` |

## Classes

A set or a command uses two objects. The Lua side builds a pick-up object that
holds the value. The Sqwt side builds a processor that holds the target. The
Sqwt side calls pick-up slot 1 (`+0x04`) with the processor, and the pick-up
calls the processor slot for its type.

A get has no pick-up class. The Lua side passes in its own processor, and the
Sqwt side calls the slot for the type it found.

The processor classes (`STATIC`):

| Vtable | Class | Role |
| --- | --- | --- |
| `0x00FA0B74` | `InterfaceToSqwt::SetPropertyProcessorInterface` | Abstract, slots 1 to 6 pure |
| `0x00FA0BAC` | `Main::Element::SetPropertyProcessor` | The set processor in use |
| `0x00FA0BCC` | `Main::Element::SetListPropertyProcessor` | Not reached, see [below](#list-properties) |
| `0x00FD56C8` | `InterfaceToSqwt::GetPropertyProcessorInterface` | Abstract, slots 1 to 6 pure |
| `0x00FD5764` | anonymous `GetPropertyProcessor` | Result sink of `_getProperty` |
| `0x00FD56F4` | anonymous `s_GetListPropertyProcessor` | Result sink of `_getListProperty` |
| `0x00FA0B94` | `InterfaceToSqwt::SendStoryboardCommandProcessorInterface` | Abstract, slots 1 to 4 pure |
| `0x00FA0BEC` | `Main::Element::SendStoryboardCommandProcessor` | The command processor in use |

The six property slots have the same order in every set and get class:

| Slot | Offset | Value | Set pick-up vtable | Pick-up slot 1 |
| --- | --- | --- | --- | --- |
| 1 | `+0x04` | int | `0x00FD5680` | `0x007169B0` |
| 2 | `+0x08` | bool | `0x00FD568C` | `0x00716A30` |
| 3 | `+0x0C` | string | `0x00FD56A4` | `0x00716B30` |
| 4 | `+0x10` | one float | `0x00FD5698` | `0x00716AA0` |
| 5 | `+0x14` | two floats | `0x00FD56B0` | `0x00716BB0` |
| 6 | `+0x18` | four floats | `0x00FD56BC` | `0x00716BD0` |

The set pick-ups derive from `0x00FD5674`. The command pick-ups derive from
`0x00FD5720`:

| Slot | Offset | Parameters | Command pick-up vtable | Pick-up slot 1 |
| --- | --- | --- | --- | --- |
| 1 | `+0x04` | none | `0x00FD57A8` | `0x00717650` |
| 2 | `+0x08` | one int | `0x00FD572C` | `0x007170B0` |
| 3 | `+0x0C` | two ints | `0x00FD5738` | `0x00717190` |
| 4 | `+0x10` | string | `0x00FD5744` | `0x00717220` |

## Which native reaches what

| Native | Entry | Processor |
| --- | --- | --- |
| `_setProperty` | `0x006F4F70` | Set |
| `_setTextProperty` | `0x006F5010` | Set, string slot |
| `_setListProperty` | `0x006F3E70` | Set, one call per control property |
| `_addList`, `_removeList`, `_clearAllList`, `_updateList` | bodies `0x006EB070`, `0x006EB1F0`, `0x006EB370`, `0x006EB450` | Set |
| `_getProperty` | `0x006EBA80` | Get |
| `_getListProperty` | body `0x006EADA0` | Set for the selectors, then get |
| `_sendStoryboardCommand` | `0x006DED90` | Command, through WidgetBase slot `+0x94`, `0x006EBF30` |

The [property entry](../script/widget-property-entry.md) page covers the first
dispatch of `_setProperty`.
`xivl-client-structs:docs/widget-native-call-contract.md` lists the declared
arguments of the widget natives, and
`xivl-client-structs:docs/stub-overload-native-contract.md` lists the property
writes of the list natives.

## Names

Every call takes three names (`STATIC`):

| Name | Rule |
| --- | --- |
| Scope, cell 0 | Nil or the empty string selects the form's own load index at `FormElement +0x98`. Any other string is looked up in the map at `+0xEC` by `0x005353E0`. |
| Part, cell 1 | Found by `0x00537950` in the form record of the index. Case insensitive. The empty name finds nothing. |
| Property or command, cell 2 | A property name is case insensitive. A command name must match exactly, including case. |

The empty test is `0x00445D20` against the static empty string at
`0x01266B10`.

The scope key is case sensitive and must match in full. The map search
`0x00800EC0` uses the less test `0x00446EF0`. That test compares signed bytes up
to the smaller stored length, and the stored length counts the final NUL
(`0x00445CF0`, `0x00445D3D`). A name and a longer name that starts with it
therefore differ. Load completion adds entries through `0x00537C60`, called at
`0x005389AB` and, for `_addItem`, at `0x0053AA5E`.

The part rule is on the
[name lookup cache](sqwt-name-lookup-cache.md#lookup-0x00537950) page. A
property name with a dot goes through the owner class, as the
[qualified lookup](sqwt-qualified-property-lookup.md) page describes for
writes. The text read `0x00911020` splits it the same way and uses
`0x0095EE10` for the attached case. On both routes the property name `Anime`
is replaced by `UIElement.Execute`.

The command search `0x00928280` compares the whole registered name through
`0x00445D20`. An example is `UILuaCommands.Operate`.

## Set

### Value from Lua to text

The reader turns each trailing Lua value into a tagged cell, and `0x0073DF10`
branches on the tag of cell 3. Every arm ends in text (`STATIC`):

| Lua value | Tag | Arm | Text given to the setter |
| --- | --- | --- | --- |
| Number with no fraction | 0 | `0x006E9B80` | `%d` |
| Number with a fraction | 1 | `0x006F03C0` | See the float rule |
| Boolean | 2 | `0x006E9CF0` | `True` or `False` |
| String | 3 | `0x006E9E60` | Unchanged |
| Control | 4 | `0x006E9FD0` | Text of that control, see [below](#control-value) |
| Nil or anything else | | none | No write, no error |

The number split is the integral test of `0x00CF3670`, reached from the reader
at `0x00CF89B5`. The
[number conversion](../script/number-conversion-semantics.md) page gives its
range rules. So the Lua number 1.0 is written as `1`, not as `1.000000`.

The float rule of `0x006F03C0`:

1. Start a list with the float in cell 3.
2. Visit every later cell from index 4. Append it only when its tag is 1. Skip
   any other tag and keep going (`0x006F0472..0x006F04EC`).
3. One entry writes `%f`. Two write `%f,%f`. Four write `%f,%f,%f,%f`, but
   with the third value in the fourth field too, as described below.
4. Any other count writes nothing (`0x006F0594..0x006F05A9`).

The four float slot `0x005428F0` never reads its fourth argument. It loads the
third at `0x00542928` and stores it for both the third and the fourth field
(`0x00542937`, `0x00542940`). The pick-up `0x00716BD0` passes all four values
in order, so the loss is in the slot. The floats `0.5, 1.5, 2.5, 3.5` are
written as `0.500000,1.500000,2.500000,2.500000` (`STATIC`).

This makes the vector forms fragile. An integral component has tag 0 and is
dropped. The arguments `0.5, 1, 2.5, 3.5` leave three floats and write
nothing. The arguments `0.5, 1, 2, 3` leave one float and write only
`0.500000`. When the first component is integral, the int arm runs and the
rest are ignored. A string such as `1,2,3,4` avoids all of this.

### Delivery

1. `0x006E9AC0` sends a Nil scope to `0x0075B810` and any other scope to
   `0x0075B840`.
2. Both turn the widget identity into the `FormElement` through `0x004D9910`.
   Neither tests the result.
3. `0x005354D0` picks the load index. A named scope that is absent gives -1
   and ends the call before the pick-up runs (`0x00535534..0x00535536`). The
   default index is not tested.
4. It builds the processor on its stack and calls the pick-up at `0x0053555F`.
5. The slot formats the value and calls the setter `0x00537DE0`.

The [Anime page](sqwt-anime-property.md#route-to-the-setter) has the processor
layout, the format strings and the setter steps. The setter ignores the engine's
return value, and the native returns no Lua value. A script cannot tell a
failed set from a good one.

### Control value

A control value is the only set that can be late (`STATIC`):

- Cell 3 is the control, cell 4 a text row and cells 5 onward its arguments. A
  control that does not resolve writes nothing (`0x006EA0D5`).
- A heap `GetWidgetTextListener` (`0x00FD56E8`) copies the widget identity and
  the three names. It does not keep a form pointer.
- `0x00771C20` tries the lookup at once. A ready text is written before the
  native returns. An invalid record, a missing owner or an empty owner key
  writes the empty string.
- Text that is not ready is appended to a pending list. `0x0076F6F0` retries
  the list once per Lua side update, in insertion order, and writes each entry
  that resolves.
- The listener `0x0071C830` looks the widget up again and writes nothing if it
  is gone (`0x0071C874..0x0071C87B`).

A pending write does not notice later sets. If a script sets the same property
to a plain string while a control value is pending, the control text overwrites
that string when it arrives. The lookup itself is on the
[target caption](../script/target-caption-text.md#worldmaster-lookup-and-textblock-delivery)
page.

## Get

`_getProperty` passes a result sink to `0x00538130`, through `0x0075B870` for a
Nil scope and `0x0075B8A0` otherwise. The routine does this (`STATIC`):

1. Resolve the scope. A named scope that is absent returns with no slot call
   (`0x005381B4..0x005381B6`).
2. Read the property as text into an empty string through `0x00537FA0`. A
   missing part or property leaves it empty.
3. Read a kind byte through `0x00537AF0`. A missing part gives 1. A missing
   property gives `0xFF`.
4. Convert the text by kind and call one slot, or none.

| Kind | Property types | Conversion | Slot |
| --- | --- | --- | --- |
| `0x02`, `0x03` | int, unsigned char | `atoi` | int |
| `0x04` | float, `FontStretch` | `atof`, stored as single | float |
| `0x05` | double | none | none |
| `0x06` | bool | True only for the exact text `True` | bool |
| `0x07`, `0x08`, `0x09` | `Color`, `Rect`, `Thickness` | Split on `,`, `atof` each | four floats |
| `0x0A`, `0x0B` | `Vector`, `Size` | Split on `,`, `atof` each | two floats |
| `0x0C` | `Visibility` | none | string |
| `0x0D` to `0x13` | Pointers to `InputElement`, `FrameworkElement`, `Panel`, `Window`, `ItemContainerGenerator`, `Cursor`, `Anchor` | none | none |
| `0x14` | `Utf8String`, `ContentObject`, `RoutedCommand` pointer, `GridLength`, `FontColorBrush`, `FontStyle`, `FontWeight`, `Orientation`, `ScrollBarVisibility`, `HorizontalAlignment`, `VerticalAlignment`, `DragMode`, `ResizeMode`, `Dock`, `PlacementMode` | none | string |
| 1, `0xFF`, others | Any type not in the table, such as `TimeSpan` | none | none |

The jump tables are at `0x005384C4` and `0x005384E4`. The type table at
`0x013612D0` has 34 pairs, filled by `0x00F287E0..0x00F28BA4`. Kind 4 for
`FontStretch` is stored at `0x00F28A1C`.

The splitter `0x0044F770` joins runs of commas and drops empty fields. The
vector arms do not check the field count. An index past the end reaches the
invalid parameter routine `0x009D22B4` in `0x00444CB0`.

The sink always pushes four cells, which match the four declared results:

| Slot | Address | Lua results |
| --- | --- | --- |
| int, bool, string, float | `0x007494D0`, `0x00749530`, `0x00749590`, `0x007495F0` | value, nil, nil, nil |
| two floats | `0x00749650` | x, y, nil, nil |
| four floats | `0x007496B0` | four numbers in text order |

It then sets a byte at `+0x08`. `_getProperty` does not read that byte.

When no slot runs, no cell exists. The return check `0x00CF9630` then tests a
Nil cell, which the declared `Which` result refuses, and calls the diagnostic
`0x00CD3540`. On an ordinary call that raises a Lua error. The guards are on
the [TimerIcon page](sqwt-timer-icon-recast-inputs.md#timespan-return-selection).
So a get of a missing scope, part or property, or of a double, pointer or
unlisted type, is an error and not nil.

The result type follows the property and not the type that was set. A string
property set with the number 5 reads back as a string, and an int property set
with the string `5` reads back as a number (`INFERRED` from the two
conversions).

## Storyboard command

`0x006EBF30` reads the target name from cell 1, the command name from cell 2
and the parameters from cell 3 on (`STATIC`):

| Cell 3 | Cell 4 | Parameters sent |
| --- | --- | --- |
| Nil | ignored | none |
| int | absent or Nil | one int |
| int | int | two ints |
| int | any other tag | Nothing is sent |
| string | ignored | string |
| any other tag | ignored | Nothing is sent |

The parameter record has kind 0 for none, 1 for one int, 2 for two ints and 8
for a string. The builders are `0x0052D330`, `0x004DDCF0`, `0x0052D3A0` and
`0x0053C9C0`.

`0x005355C0` picks the index as the set builder does, but does not test for a
negative one (`0x00535605..0x0053560A`). The command slot then calls
`0x00538AF0`:

1. A nonempty target name is looked up and cast to `FrameworkElement`. An empty
   name, a missing scope, a missing part or a failed cast gives a null target.
2. The command name is looked up. An unknown name ends the call.
3. The command runs at once, through its slot `+0x08`. A found element is
   passed as its interface at `+0xB4`. Otherwise the target is null
   (`0x00538B50..0x00538B60`).

A null target falls back to the control that holds the keyboard focus, if there
is one, as [Target and route](sqwt-command-parameter-consumer.md#target-and-route)
describes. A misspelled target name can therefore act on an unrelated control.
The native ignores the result and returns nothing.

## List properties

`_setListProperty`, `_addList`, `_removeList` and `_getListProperty` write
through `0x0075BB80`. `_clearAllList` and `_updateList` write through
`0x0075B810` (`0x006EB416`, `0x006EB4F6`). Both reach the ordinary builder
`0x005354D0` with the default scope. Each control property is one separate,
immediate write, so the order of the writes matters.

`SetListPropertyProcessor` would write a row attribute directly. Its builder
`0x00539140` takes a list name, a row, an attribute name and a pick-up. No
`rel32` call or jump and no stored dword refers to that builder. The class
constructor `0x00542A00` has one caller, inside it at `0x00539177`
(`STATIC`). Its int, bool and string slots call the typed row setters
`0x00944DA0`, `0x00945CE0` and `0x00944ED0`. Its float slots do nothing. The
class is dead in this build unless something computes its address
(`INFERRED`).

## Threads and order

Both sides run on the thread that runs the Rapture update (`STATIC` for the
call chain). The
[startup thread](sqwt-timer-icon-recast-inputs.md#startup-device-and-timer-threads)
section joins that update to the client entry point. One update does this:

| Order | Address | Work |
| --- | --- | --- |
| 1 | `0x004DAA29..0x004DAB0D` | Drain queued element events |
| 2 | `0x004DAB33` | Sqwt update `0x005527A0`, which runs timers and then collects loaded forms |
| 3 | `0x004DAB41`, `0x004DA948` | Enter the Lua side update `0x00578970` |
| 4 | `0x005789D3` | Lua engine tick `0x00CC98A0`, which enters `0x00CDA330` |
| 5 | `0x005789E8` | Retry pending control texts |

These rules follow:

- Within a script, each set, get and command finishes before the next native
  starts. A get after a set reads the stored value.
- A set made in the Lua tick is in the property before the retry of step 5. The
  Sqwt timers see it in the next update.
- A command runs its handlers inside the native call, before the script
  continues (`INFERRED` from the direct call of the command slot).
- Form files are parsed on a worker, and the finished form is merged in the
  Sqwt update, as the [TimerLabel page](sqwt-timer-label.md) records. The bridge
  itself never runs on that worker.

Steps 3 to 5 are skipped while the container and Lua side gates are set
(`0x004DA6A9`, `0x004DA715`, `0x004DA72D`, `0x004DA93B`, `0x00578996`,
`0x005789A7`).

## Missing or unfinished form

`FormElement +0x98` starts at -1 (`0x0053AFCF`). `_loadForm` stores the load
index when the load is requested, and the first index is 0 (`0x0053AFC9`,
`0x005378D2`, `0x00537DB2`). If no form file opens, the index stays -1
(`0x0053791D`). The form record appears only when the load completes, through
`0x00538760`.

| State, default scope | Set | Get | Command |
| --- | --- | --- | --- |
| Before `_loadForm`, or no file opened | Nothing | Lua error | Runs with a null target |
| First load pending | Reads `+0x2C` of a null record at `0x00537E41` | Lua error | Runs with a null target |
| Loaded, part missing | Nothing | Lua error | Runs with a null target |
| Widget identity not registered | Reads through a null form pointer | Same | Same |

The null reads are `STATIC` as instructions. That they end in an access
violation is `INFERRED`. `_loadForm` makes its own coroutine
[wait for the load](log-widget-window-placement.md#the-shipped-form-and-script),
so only another coroutine or a handler can reach the second row (`INFERRED`).

The element destructor path `0x004DAC20` removes the identity from the map at
container `+0x17804`. During a walk of that map it stores null in the entry
instead (`0x004DACC9`). `0x004D9910` returns null in both cases. Only the
control text listener checks before use.

## Summary of failures

| Case | Set | Get | Command |
| --- | --- | --- | --- |
| Named scope absent | Nothing | Lua error | Runs with a null target |
| Part absent or name empty | Nothing | Lua error | Runs with a null target |
| Property absent | Nothing | Lua error | Does not apply |
| Command unknown | Does not apply | Does not apply | Nothing |
| Value or type unsupported | Nothing | Lua error | Nothing |

## Rule for a UI runtime

1. Apply sets, gets and commands at once, on the script thread, in call order.
2. Convert a set value to text by the table above, then parse that text by
   property type. Keep the integral number rule, the dropped components and the
   repeated third component of the four float form.
3. Build a get result from the property's text and kind, and always return four
   values. Raise an error when the kind has no slot.
4. Send a command with an unresolved target to the keyboard focus, if any.
5. Hold a control value that is not ready, retry it after each Lua tick, and
   check the widget again before the write.

## Open

- Whether the Lua side can call a native on a widget whose identity is already
  removed. No guard was found in the natives or in the wrappers, and the
  release order of the control and its form was not traced.
- Scripts that run outside the Lua tick, such as from an element event of step
  1 or a Sqwt event of step 2. Their place in the update was not traced.
- What the invalid parameter routine does after a short vector text in a get.
- The text that a read gives for each property type. Only the choice of slot
  was traced.
- What writes the gate bytes in [Threads and order](#threads-and-order).
- Whether any indirect reference reaches `0x00539140`.
