# Sqwt markup element factors

The Sqwt markup reader has two separate maps from element name to factory.
XML markup uses a creator registry of 31 built-in names plus names added by the
application, followed by a fixed chain of string tests. Binary markup uses an
array of `Sqwt::Markup::*Factor` objects indexed by class number. The payload's
first word selects the reader. This page gives both registration tables, the
order in which objects are built and filled, and the result of a missing or
unknown name.

Two results matter most to an implementer. An XML element with no match is
skipped with its whole subtree and no error. The function that fills the binary
factor array has no static caller, so the XML map is the only one shown to be
populated.

## Input and method

The input is FINAL FANTASY XIV 1.23b `ffxivgame.exe`, build `2012.09.19.0001`,
PE32 x86, 15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Addresses are VAs at image base `0x00400000`.

Capstone x86-32 disassembly of the section-mapped PE gives the instructions,
strings and table cells. Class names come from PE RTTI, checked against
`config/ffxivgame.vtable_slots.jsonl`. Reference searches cover rel32 calls and
jumps in `.text` and every dword in the file.

Everything here is static. Nothing was observed in a running client. Statements
marked INFERRED combine several static facts. Offsets written M+ are in the
markup object and E+ in the created element.

## Reader selection

The loader and its XML arm are described in the
[loader section](../input/sqwt-press-focus-script-query.md#loader-and-dispatch).
The binary test is described with the
[dictionary providers][providers].

In short, `0x00981050` compares the first payload word with `0x70DD`. A match
goes to the binary reader at `0x0096A871`. Anything else goes to the XML arm at
`0x0096A8A2`. The first two payload bytes for a match would be `DD 70`.

[providers]: ../script/examine-equipment.md#binary-and-xml-provider-registration

## XML creator registry

### Rules

The registry is a map from name to `MarkupExtension` object. The map pointer is
`0x01359C70`, set by `0x00949200` to the static map `0x01359DF4`.

- **Register.** `0x0094AA00(name, overwrite)`. An existing name with overwrite
  0 is left alone. A new name, or overwrite 1, stores this creator.
- **Look up.** `0x009492A0(name)`. The match is exact and case-sensitive.
- **Remove.** The base destructor `0x0094AD00` calls `0x0094AAB0`, which takes
  the creator's names out of the map. It erases by name and does not test that
  the entry still holds this creator.
- **Create element.** Creator slot `+0x04`, arguments parent markup object, XML
  node and element name. It returns 1 when it handled the element.
- **Create resource provider.** Creator slot `+0x08`, used inside a Resources
  scope. The base version `0x00946B10` returns 0.

### Built-in names

The dispatch function `0x0094AD90` builds 31 function-local static creators the
first time it runs, before it looks at the element. The guard bits are the dword
`0x0135A0AC`. Each creator is a `MarkupExtensionTemplate<T>` whose constructor
registers one name with overwrite 0, for example `0x00950093` for `Button`.

| Element name | Creator constructor call | Creator table | Create function | Element size | Element constructor |
| --- | --- | --- | --- | --- | --- |
| `Button` | `0x0094AE0B` | `0x0106DE14` | `0x009500C0` | `0x3B4` | `0x00974410` |
| `ContentControl` | `0x0094AE49` | `0x0106DE24` | `0x00950270` | `0x36C` | `0x00936190` |
| `Border` | `0x0094AE87` | `0x0106DE34` | `0x00950420` | `0x2B0` | `0x009B58E0` |
| `Label` | `0x0094AEC5` | `0x0106DE44` | `0x009505D0` | `0x36C` | `0x009742A0` |
| `TextBox` | `0x0094AF03` | `0x0106DE54` | `0x00950780` | `0x1980` | `0x0095C300` |
| `TextBlock` | `0x0094AF41` | `0x0106DE64` | `0x00950930` | `0x354` | `0x00955800` |
| `ProgressBar` | `0x0094AF82` | `0x0106DE74` | `0x00950AE0` | `0x37C` | `0x009B6640` |
| `RadioButton` | `0x0094AFC3` | `0x0106DE84` | `0x00950C90` | `0x1050` | `0x009746F0` |
| `CheckBox` | `0x0094B004` | `0x0106DE94` | `0x00950E40` | `0x1048` | `0x009B6A40` |
| `ToggleButton` | `0x0094B045` | `0x0106DEA4` | `0x00950FF0` | `0x3B8` | `0x0095D620` |
| `RepeatButton` | `0x0094B086` | `0x0106DEB4` | `0x009511A0` | `0x3B4` | `0x009988C0` |
| `ComboBox` | `0x0094B0C7` | `0x0106DEC4` | `0x00951350` | `0x5D0` | `0x009695C0` |
| `ListBox` | `0x0094B108` | `0x0106DED4` | `0x00951500` | `0x15E0` | `0x0096D980` |
| `StackPanel` | `0x0094B149` | `0x0106DEE4` | `0x009516B0` | `0x320` | `0x009B75E0` |
| `VirtualizingStackPanel` | `0x0094B18A` | `0x0106DEF4` | `0x00951860` | `0x330` | `0x009B8660` |
| `WrapPanel` | `0x0094B1CB` | `0x0106DF04` | `0x00951A10` | `0x310` | `0x009B91A0` |
| `Popup` | `0x0094B20C` | `0x0106DF14` | `0x00951BC0` | `0x2D4` | `0x009A5B70` |
| `Canvas` | `0x0094B24D` | `0x0106DF24` | `0x00951D70` | `0x2F8` | `0x009B98A0` |
| `DockPanel` | `0x0094B28E` | `0x0106DF34` | `0x00951F20` | `0x300` | `0x0097E3C0` |
| `ScrollBar` | `0x0094B2CF` | `0x0106DF44` | `0x009520D0` | `0x390` | `0x0098A240` |
| `Slider` | `0x0094B310` | `0x0106DF54` | `0x00952280` | `0x410` | `0x009983A0` |
| `Image` | `0x0094B351` | `0x0106DF64` | `0x00952430` | `0x3BC` | `0x009BA170` |
| `ListBoxItem` | `0x0094B392` | `0x0106DF74` | `0x009525E0` | `0x36C` | `0x0099E140` |
| `ComboBoxItem` | `0x0094B3D3` | `0x0106DF84` | `0x00952790` | `0x36C` | `0x009BA8D0` |
| `ContentPresenter` | `0x0094B414` | `0x0106DF94` | `0x00952940` | `0x2C4` | `0x0099D650` |
| `HeaderedContentControl` | `0x0094B455` | `0x0106DFA4` | `0x00952AF0` | `0x10D8` | `0x0096CA50` |
| `TabItem` | `0x0094B496` | `0x0106DFB4` | `0x00952CA0` | `0x13A8` | `0x009BB0F0` |
| `TabControl` | `0x0094B4D7` | `0x0106DFC4` | `0x00952E50` | `0x2C88` | `0x009BC270` |
| `TabPanel` | `0x0094B518` | `0x0106DFD4` | `0x00953000` | `0x15E8` | `0x009BCFC0` |
| `SparkleControl` | `0x0094B559` | `0x0106DFE4` | `0x009531B0` | `0x2C8` | `0x00990560` |
| `ScrollViewer` | `0x0094B59A` | `0x0106DFF4` | `0x00953360` | `0xC90` | `0x00973190` |

`ToggleButton`, `RepeatButton`, `Popup`, `ScrollBar` and `TabPanel` are in the
`Sqwt::Controls::Primitives` namespace. `Slider` is `SliderTemplate<float>`. The
rest are in `Sqwt::Controls` under the element name.

All 31 create functions have one shape. They allocate the size above, run the
constructor, wrap the element in a plain markup object with the child add
interface at E+`0x194`, read attributes and children, destroy the wrapper and
return 1.

### Application names

These creators register with overwrite 1, so they replace a built-in of the same
name in either order of construction. The `LogControl` creator, the shared
creator of `CustomControl`, `TextBox` and `KeyConfigControl`, and the
`RaptureSsdDataReader` creator are built in the application's Sqwt interface
constructor `0x0054E190`, at `0x0054E24E`, `0x0054E260` and `0x0054E271`. The
`RaptureKeyConfig` creator is built in `0x0054CAF0` for the key configuration
parse.

| Element name | Register call | Creator table | Handler |
| --- | --- | --- | --- |
| `LogControl` | `0x00546E67` | `0x00FA2A40` | `0x00546EF0`, size `0x1F10`, constructor `0x00595A20` |
| `CustomControl` | `0x0054644D` | `0x00FA2808` | `0x00549330` |
| `TextBox` | `0x00546482` | `0x00FA2808` | `0x00549330`, replaces the built-in |
| `KeyConfigControl` | `0x005464B6` | `0x00FA2808` | `0x00549330` |
| `RaptureSsdDataReader` | `0x00548A67` | `0x00FA2BBC` | provider slot `0x00548AF0`. The element slot `0x00946B00` returns 0 |
| `RaptureKeyConfig` | `0x0054C84A` | `0x00FA2A98` | `0x0054A760`, markup object only |

The handler `0x00549330` reads the exact attribute `Type` and tests in this
order. All tests are exact and case-sensitive (`0x00445D60`).

1. Element name `KeyConfigControl`, or `Type` equal to `KeyConfigControl`.
2. Element name `TextBox`. If the attribute `Name` contains `_ChatInput`, the
   result is `RaptureTextBox`. Otherwise it is the plain Sqwt `TextBox`.
3. `Type` against the remaining rows, top to bottom.
4. No match returns 0 (`0x00549B94`).

| Selector | Size | Constructor |
| --- | --- | --- |
| `KeyConfigControl` | `0x3D4` | `0x00681CC0` |
| `TextBox` with `_ChatInput` in `Name` | `0x1AC8` | `0x0066C1A0` |
| `TextBox` otherwise | `0x1980` | `0x0095C300` |
| `MapScreenControl` | `0xA70` | `0x00679ED0` |
| `ConnectionLabel` | `0x3D0` | `0x0069AA50` |
| `ConnectionSparkle` | `0x328` | `0x0069AD20` |
| `TimerLabel` | `0x3E0` | `0x0069BB90` |
| `NumberInputBox` | `0x3B88` | `0x0069D140` |
| `ClockLabel` | `0x3B8` | `0x006A0AF0` |
| `DateLabel` | `0x3B8` | `0x006A0F20` |
| `WeatherIconControl` | `0x328` | `0x006A1370` |
| `MoonPhaseIconControl` | `0x320` | `0x006A1770` |
| `SupportModuleIconControl` | `0x328` | `0x006A1BD0` |
| `PSNIDNameLabel` | `0x358` | `0x006A25B0` |
| `PSNIDLabel` | `0x358` | `0x006A2490` |
| `PadHelpIconControl` | `0x2D0` | `0x006A1EC0` |
| `LanguageIconControl` | `0x2D0` | `0x006A2000` |
| `TimerTextBlock` | `0x428` | `0x006A2120` |

The classes are in `Application::Main::SqwtInterface::CustomControl` under the
selector name, except the plain `TextBox`. An unknown `Type` falls to the fixed
chain below, which has no `CustomControl` arm, so the element is ignored.

These handlers and `LogControl` pass a null child add interface. Child elements
are still built, but they are not added to the custom control.

## XML fixed name chain

`0x0094AD90` consults the registry first. When the name is absent, or the
creator returns 0, it runs these tests in order. It returns 1 in every case.

Exact and case-sensitive names:

| Element name | Result |
| --- | --- |
| `Window` | Size `0x448`, constructor `0x009246F0`, interface E+`0x194`. After its children, container `+0x2C` is set to it (`0x0094B69A`) |
| `DesktopWindow` | Nothing is allocated. Uses the object at global `0x01356E10`, which may be null. Shares the Window tail, so container `+0x2C` is set to it |
| `Mouse` | Uses the global object from `0x0090EDE0`. Skipped when that is null. No child add interface |
| `Grid` | Size `0x3A0`, constructor `0x009750D0`, wrapper `XamlGrid` (`0x0094E380`), interface E+`0x194` |
| `IconControl` | Size `0x2BC`, constructor `0x0096A230`, wrapper `XamlIconControl` (`0x0094E420`), no interface |
| `TimerIcon` | Size `0x3A8`, constructor `0x009C0DA0`, same wrapper |
| `HateIcon` | Size `0x360`, constructor `0x009BE700`, same wrapper |

The next tests look for a substring without regard to case (`0x0097FC70`). All
but `RoutedCommand` also need a current element at M+`0x10`.

| Name contains | Markup object |
| --- | --- |
| `.InputBindings` | `InputBindingsMarkupObject` (`0x00545E60`) |
| `.Resources` | `XamlResources` (`0x0094E770`) |
| `.Template` | `XamlTemplate` (`0x0094E660`), kind `ControlTemplate` |
| `.Style` | `XamlTemplate`, kind `Style` |
| `.RenderTransform` | `RenderTransformMarkupObject` (`0x0094F530`) |
| `Binding` | `XamlDataBinding` (`0x0094FAC0`) |
| `RoutedCommand` | `RoutedCommandMarkupObject` (`0x0094E300`) |

The last test is exact `Setter`, which builds `SetterMarkupObject`
(`0x0094F0E0`).

The part before the dot is not checked. `Border.Resources` and
`Window.Resources` take the same arm. There is no arm for other property
elements such as `Button.Content`.

## Names accepted inside nested scopes

Each wrapper replaces the element dispatch slot `+0x08`. Unless noted, names
here are compared whole and without regard to ASCII case (`0x009D244E`), and a
name that does not match is ignored with its subtree.

| Scope | Dispatch | Accepted child names | Otherwise |
| --- | --- | --- | --- |
| `Grid` | `0x0094BCC0` | `Grid.ColumnDefinitions`, `Grid.RowDefinitions` | General dispatch |
| Column definitions | `0x0094BED0` | `ColumnDefinition` | General dispatch |
| Row definitions | `0x0094C010` | `RowDefinition` | General dispatch |
| Icon controls | `0x00949410` | `IconControl.IconDatas` | Ignored |
| Icon data list | `0x009494E0` | `IconData` | Ignored |
| `.Resources` and merged dictionaries | `0x0094A330` | Registry provider slot first, then `ResourceDictionary`, `SqwtXmlDataMaker` | Ignored |
| `ResourceDictionary` | `0x0094A550` | `ResourceDictionary.MergedDictionaries`, `ControlTemplate`, `DataTemplate`, `Style` | Ignored |
| `StaticResource` lookup | `0x0094A190` | `ResourceDictionary` | Ignored |
| `.Template` and `.Style` | `0x0094A0C0` | `StaticResource` | Ignored |
| Template or style body | `0x0094BDF0` | Name containing `.Triggers` | General dispatch |
| Trigger list | `0x009495E0` | `EventTrigger`, `CommandTrigger`, `Trigger`, `MultiTrigger` | Ignored |
| Trigger body | `0x009498D0` | `BeginStoryboard`, `StopStoryboard`, `PauseStoryboard`, `ResumeStoryboard`, `SoundPlayerAction`, `ExecuteCommandAction`, `Setter` | Ignored |
| `MultiTrigger` | `0x0094FED0` | `MultiTrigger.Conditions` | Trigger body names |
| Conditions | `0x0094FDE0` | `Condition`, exact case | Ignored |
| `BeginStoryboard` | `0x00949CD0` | `Storyboard` | Ignored |
| `Storyboard` | `0x00949E10` | `DoubleAnimation`, `PropertyAnimationUsingKeyFrames` | Ignored |
| Key frames | `0x00949FF0` | `DiscreteValueKeyFrame` | Ignored |
| `Setter` | `0x0094F3E0` | `Setter.Value` | Ignored |
| `.InputBindings` | `0x0094A750` | `KeyBinding`, `MouseBinding`, `PadBinding`, `CharBinding` | Ignored |
| Key configuration bindings | `0x0054BE00` | `KeyAxisBinding`, `MouseAxisBinding`, `AxisBinding` | Input binding names |
| `RaptureKeyConfig` | `0x0054C8A0` | `RaptureKeyConfig.InputBindings` | Ignored |

`0x0094A550` makes one extra test. The three template names are considered only
when the element name equals the kind of the pending lookup (`0x0094A5F9`).

The render transform scope takes any child name. See
[Sqwt render transforms](sqwt-render-transform.md#markup-routes). Input binding,
data binding, icon data, routed command, trigger action, `DoubleAnimation`,
`SqwtXmlDataMaker` and `RaptureSsdDataReader` objects ignore all child elements.
`DiscreteValueKeyFrame` uses the general dispatch.

The `Setter.Value` scope also takes any child name. `0x0094F340` passes that
name as the property value to the element of the outermost markup object, if
there is one. It does not visit the child's own subtree.

## XML construction and apply order

### Attach first

The markup object constructor is `0x00946830(parent, element, interface, sink,
name)`. It copies the container at M+`0x04` from the parent. When container
`+0x30` is null and the element is nonnull, the element becomes the root there.
It then passes a nonnull element to the parent's slot `+0x10`, which calls slot
`+0x04` of the parent's child add interface at M+`0x14`. A null interface means
no add.

A control is therefore constructed, added to its parent, given its attributes,
and only then given its children. A `ColumnDefinition` or `RowDefinition` is the
exception. It is built on the stack, filled from its attributes, and then copied
into the collection (`0x0094BFA9`, `0x0094C0E9`).

### Read a node

`0x00947040` reads one node into its markup object.

1. If the element is nonnull and has no container at E+`0x298`, apply the exact
   attribute `Name`. Then register the element in the container under its name
   (`0x0096E580`). If the name is empty, the key is a per-thread counter in the
   format `%8d`. That key is not written to the element. The counter grows by
   one for every node read, named or not (`0x009471A0`).
2. If the node has attributes, call slot `+0x1C`, then every attribute through
   slot `+0x0C`, then the gate slot `+0x18`. The attributes come in document
   order of first appearance (`0x009471CC..0x0094721D`, see the
   [store rule](component-xml-parser.md#attributes)). The base gate always
   passes. A false attribute result or a false gate ends the read. With no
   attributes, slots `+0x1C` and `+0x18` are not called.
3. Visit the child node list from first to last. A false result ends the read.
4. Call the end hook, slot `+0x14`. A read that ended early does not reach it.

When a key is already in the container, the later element is registered under
the original name plus a suffix of the form `(%d)`. The number starts at 1 and
grows until the key is free. The first element keeps its key, and the later
element's own `Name` value is not changed.

When the outermost markup object is destroyed, `0x00947D90` resolves the pending
name references. It tries the container first and then the root element
(`0x00910980`). It stores the address E+`0xB4` of the element it finds in the
waiting reference (`0x00947FC2..0x00947FD9`). References that are still
unresolved are then dropped (`0x009480B6`).

### Node kinds

The visitor `0x00946940` switches on the kind at node `+0x04`.

| Kind | Action |
| --- | --- |
| 1, element | Dispatch slot `+0x08` with the node and its name |
| 2, attribute | Skip exact `xmlns` and `xmlns:x`, otherwise attribute slot `+0x0C` |
| 3, text | When not empty and the element is nonnull, set the element's content property to the text |
| Other | Ignored, return 1 |

The content property name comes from element virtual `+0xBC`.

### Child add and text property

| Elements | Child add function | Effect | Text property |
| --- | --- | --- | --- |
| `Button`, `ContentControl`, `Label`, `RadioButton`, `CheckBox`, `ToggleButton`, `RepeatButton`, `ListBoxItem`, `ComboBoxItem`, `HeaderedContentControl`, `TabItem`, `ScrollViewer`, `Window` | `0x00935160` | Writes Content, unless E+`0x354` is nonzero | `Content` |
| `ContentPresenter` | `0x0099CF40` | Writes the object property at E+`0x2B4` | `Content` |
| `Border` | `0x009C99A0` | Writes the object property at E+`0x2A4` | `LogicalChildren` |
| `Popup` | `0x009A5840` | Writes the object property at E+`0x2BC` | `Child` |
| `StackPanel`, `VirtualizingStackPanel`, `WrapPanel`, `Canvas`, `DockPanel`, `Grid` | `0x00995650` | Adds to the panel | `Children` |
| `ComboBox`, `ListBox`, `TabControl`, `TabPanel` | `0x00960870` | Adds an item | `Items` |
| `TextBlock`, `TextBox`, `LogControl` | `0x00776340` | Nothing, bare return | `Text` |
| `ProgressBar`, `ScrollBar`, `Slider`, `Image`, `SparkleControl`, `IconControl`, `TimerIcon`, `HateIcon` | `0x00776340` | Nothing, bare return | `LogicalChildren` |

The single-object writes replace the earlier value, so a second child element of
a `Border`, `Popup` or `ContentPresenter` takes the place of the first, unless
bit 1 of the property's state byte blocks the write. `LogicalChildren` is the
default name from `0x0092B210`. The effect of setting text through it was not
traced. The content, panel and item adds follow the
[attach rules][attach] on another page.

[attach]: ../input/sqwt-press-focus-script-query.md#attach-rules-by-child-kind

## XML attribute rules

`0x00948B60` handles one attribute. Names are compared without regard to ASCII
case.

1. `ContentTemplate`, `Template` and `Style` with a value of the form
   `{StaticResource key}` set that property to the key string. Any other value
   form continues to step 3.
2. `Grid.Column`, `Grid.Row`, `Grid.ColumnSpan`, `Grid.RowSpan` and
   `DockPanel.Dock` call their attached setters `0x00976C80`, `0x00976C40`,
   `0x00976D10`, `0x00976CC0` and `0x0097EA40`.
3. Every other name builds a property descriptor by name and calls
   `0x00912850(descriptor, value, 0)` through `0x00946A30`. See
   [qualified property lookup](sqwt-qualified-property-lookup.md).
4. After step 3, a nonnull sink at M+`0x18` also receives the name and value.

A null element makes steps 1 to 3 do nothing. The handler always returns 1, so a
bad attribute never stops the load.

## Missing and unknown names

| Case | XML result |
| --- | --- |
| Unknown element in the general dispatch | Ignored with its subtree. Siblings continue. No error value and no message |
| Unknown element in a nested scope | As above, unless the scope falls to the general dispatch |
| Creator returns 0 | The fixed chain runs, then the unknown rule applies |
| Unknown or absent `Type` on `CustomControl` | Creator returns 0, element ignored |
| Null document from the XML parser | No element is visited |
| Missing `Name` | Generated container key |

There is no default control. An unknown element is never replaced by a generic
one.

## Binary factor registration

`0x009C4B40` loads `/Data.win32.tbin` (`0x01083244`) and fills two name tables
from it through `0x00981C80`. `0x009816F0` then maps a fixed list of 74 class
names and 33 property names to indexes in that file. The compare is exact and
case-sensitive. A name absent from the file keeps index `0xFFFF`.

The factor array pointer is `0x0136358C`. It has one pointer per class in the
file, all zero at first. It is filled in two passes.

**Pass 1, by class flag.** Each class record has a flag byte. The first set flag
in this order chooses the factor. Bit 0 is the least significant. Bits 0 and 6
are unpacked but not tested here. A class with none of the five flags stays null
after this pass.

| Flag bit | Factor | Table |
| --- | --- | --- |
| 2 | `InputBindingsFactor` | `0x010832CC` |
| 3 | `ResourceFactor` | `0x010832F0` |
| 1 | `TemplateFactor` | `0x01084FD0` |
| 4 | `RenderTransformFactor` | `0x01083314` |
| 5 | `TriggersFactor` | `0x01083338` |

**Pass 2, by fixed name.** Each row with a factor overwrites the array entry of
its class. A row whose index is `0xFFFF` is skipped. "Default" means
`DefaultControlCreateFactor<T>`. The last column is the instruction that stores
the factor table.

| Id | Element name | Factor | Factor table | Installed at |
| --- | --- | --- | --- | --- |
| `00` | `ResourceDictionary` | `ResourceDictionaryFactor` | `0x00FA2BCC` | `0x009C57DA` |
| `01` | `ControlTemplate` | `CommonTemplateFactor` | `0x0108350C` | `0x009C5846` |
| `02` | `Setter` | `SetterFactor` | `0x010834C4` | `0x009C57A4` |
| `03` | `Grid` | default, `Grid` | `0x01083C1C` | `0x009C551C` |
| `04` | `Label` | default, `Label` | `0x01083834` | `0x009C4F6A` |
| `05` | `Grid.RowDefinitions` | `GridRowDefinitionsFactor` | `0x010833EC` | `0x009C55BE` |
| `06` | `RowDefinition` | `RowDefinitionFactor` | `0x01083410` | `0x009C55F4` |
| `07` | `TextBlock` | default, `TextBlock` | `0x0108385C` | `0x009C4FA0` |
| `08` | `EventTrigger` | `EventTriggerFactor` | `0x01083530` | `0x009C58E8` |
| `09` | `ExecuteCommandAction` | `ExecuteCommandActionFactor` | `0x010836E4` | `0x009C5B70` |
| `0A` | `CommandTrigger` | `CommandTriggerFactor` | `0x01083578` | `0x009C5954` |
| `0B` | `DockPanel` | default, `DockPanel` | `0x010839EC` | `0x009C51BC` |
| `0C` | `ToggleButton` | default, `ToggleButton` | `0x010838D4` | `0x009C5042` |
| `0D` | `Popup` | default, `Popup` | `0x0108399C` | `0x009C5150` |
| `0E` | `ListBox` | default, `ListBox` | `0x01083924` | `0x009C50AE` |
| `0F` | `Button` | default, `Button` | `0x010837BC` | `0x009C4EC8` |
| `10` | `ContentPresenter` | default, `ContentPresenter` | `0x01083ADC` | `0x009C5300` |
| `11` | `TextBox` | none | - | - |
| `12` | `StopStoryboard` | `StopStoryboardFactor` | `0x01083654` | `0x009C5A98` |
| `13` | `BeginStoryboard` | `BeginStoryboardFactor` | `0x01083630` | `0x009C5A62` |
| `14` | `Storyboard` | `StoryboardFactor` | `0x01083708` | `0x009C5BA6` |
| `15` | `PropertyAnimationUsingKeyFrames` | `PropertyAnimationUsingKeyFramesFactor` | `0x01083750` | `0x009C5C12` |
| `16` | `DiscreteValueKeyFrame` | `DiscreteValueKeyFrameFactor` | `0x01083774` | `0x009C5C48` |
| `17` | `DoubleAnimation` | `DoubleAnimationFactor` | `0x0108372C` | `0x009C5BDC` |
| `18` | `Grid.ColumnDefinitions` | `GridColumnDefinitionsFactor` | `0x010833A4` | `0x009C5552` |
| `19` | `ColumnDefinition` | `ColumnDefinitionFactor` | `0x010833C8` | `0x009C5588` |
| `1A` | `Style` | `CommonTemplateFactor` | `0x0108350C` | `0x009C58B2` |
| `1B` | `SoundPlayerAction` | `SoundPlayActionFactor` | `0x010836C0` | `0x009C5B3A` |
| `1C` | `ContentControl` | default, `ContentControl` | `0x010837E4` | `0x009C4EFE` |
| `1D` | `StackPanel` | default, `StackPanel` | `0x0108394C` | `0x009C50E4` |
| `1E` | `SparkleControl` | default, `SparkleControl` | `0x01083B54` | `0x009C53A2` |
| `1F` | `Border` | default, `Border` | `0x0108380C` | `0x009C4F34` |
| `20` | `ScaleTransform` | `ScaleTransformFactor` | `0x0108347C` | `0x009C5738` |
| `21` | `Canvas` | default, `Canvas` | `0x010839C4` | `0x009C5186` |
| `22` | `CheckBox` | default, `CheckBox` | `0x010838AC` | `0x009C500C` |
| `23` | `ListBoxItem` | default, `ListBoxItem` | `0x01083A8C` | `0x009C5294` |
| `24` | `IconControl` | default, `IconControl` | `0x01083BF4` | `0x009C547A` |
| `25` | `IconControl.IconDatas` | `IconControlIconDatasFactor` | `0x0108335C` | `0x009C54B0` |
| `26` | `IconData` | `IconDataFactor` | `0x01083380` | `0x009C54E6` |
| `27` | `Trigger` | `TriggerFactor` | `0x01083554` | `0x009C591E` |
| `28` | `DataTemplate` | `CommonTemplateFactor` | `0x0108350C` | `0x009C587C` |
| `29` | `RotateTransform` | `RotateTransformFactor` | `0x01083458` | `0x009C5702` |
| `2A` | `ProgressBar` | default, `ProgressBar` | `0x01083884` | `0x009C4FD6` |
| `2B` | `PauseStoryboard` | `PauseStoryboardFactor` | `0x01083678` | `0x009C5ACE` |
| `2C` | `ResumeStoryboard` | `ResumeStoryboardFactor` | `0x0108369C` | `0x009C5B04` |
| `2D` | `CustomControl` | none | - | - |
| `2E` | `MultiTrigger` | `MultiTriggerFactor` | `0x0108359C` | `0x009C598A` |
| `2F` | `MultiTrigger.Conditions` | `MultiTriggerConditionsFactor` | `0x010835C0` | `0x009C59C0` |
| `30` | `Condition` | `ConditionFactor` | `0x010835E4` | `0x009C59F6` |
| `31` | `WrapPanel` | default, `WrapPanel` | `0x01083974` | `0x009C511A` |
| `32` | `Window` | `WindowCreateFactor` | `0x01083BA4` | `0x009C540E` |
| `33` | `ResourceDictionary.MergedDictionaries` | `MergedDictionariesFactor` | `0x010834E8` | `0x009C5810` |
| `34` | `StaticResource` | `StaticResourceFactor` | `0x01083434` | `0x009C56CC` |
| `35` | `DesktopWindow` | `DesktopWindowCreateFactor` | `0x01083BCC` | `0x009C5444` |
| `36` | `Image` | default, `Image` | `0x01083A64` | `0x009C525E` |
| `37` | `TabControl` | default, `TabControl` | `0x01083B2C` | `0x009C536C` |
| `38` | `TabItem` | default, `TabItem` | `0x01083B04` | `0x009C5336` |
| `39` | `ScrollViewer` | default, `ScrollViewer` | `0x01083B7C` | `0x009C53D8` |
| `3A` | `ComboBox` | default, `ComboBox` | `0x010838FC` | `0x009C5078` |
| `3B` | `ScrollBar` | default, `ScrollBar` | `0x01083A14` | `0x009C51F2` |
| `3C` | `SqwtXmlDataMaker` | `XmlDataMakerFactor` | `0x01083608` | `0x009C5A2C` |
| `3D` | `ComboBoxItem` | default, `ComboBoxItem` | `0x01083AB4` | `0x009C52CA` |
| `3E` | `Slider` | default, `SliderTemplate<float>` | `0x01083A3C` | `0x009C5228` |
| `3F` | `LogControl` | none | - | - |
| `40` | `RaptureSsdDataReader` | none | - | - |
| `41` | `StyleResources` | none | - | - |
| `42` | `Widget` | none | - | - |
| `43` | `SqwtStyle` | none | - | - |
| `44` | `Parts` | none | - | - |
| `45` | `Property` | none | - | - |
| `46` | `Binding` | `BindingFactor` | `0x010834A0` | `0x009C576E` |
| `47` | `KeyBinding` | `KeyBindingFactor` | `0x01083C44` | `0x009C562A` |
| `48` | `MouseBinding` | `MouseBindingFactor` | `0x01083C6C` | `0x009C5660` |
| `49` | `PadBinding` | `PadBindingFactor` | `0x01083C94` | `0x009C5696` |

Nine names have an id and no factor in pass 2. A class flag could still give
their classes a factor in pass 1. The binary list has no id for these names that
the XML side accepts: `RadioButton`, `RepeatButton`, `VirtualizingStackPanel`,
`HeaderedContentControl`, `TabPanel`, `TimerIcon`, `HateIcon`, `Mouse`,
`CharBinding`, `RoutedCommand`, `Setter.Value`, `KeyConfigControl`,
`RaptureKeyConfig`, `RaptureKeyConfig.InputBindings`, `KeyAxisBinding`,
`MouseAxisBinding` and `AxisBinding`.

The property ids are:

| Id and name | Id and name | Id and name |
| --- | --- | --- |
| `00` `Type` | `01` `Name` | `02` `x:Key` |
| `03` `TargetType` | `04` `ContentTemplate` | `05` `Template` |
| `06` `Style` | `07` `Grid.Column` | `08` `Grid.Row` |
| `09` `Grid.ColumnSpan` | `0A` `Grid.RowSpan` | `0B` `DockPanel.Dock` |
| `0C` `SqwtStyleFile` | `0D` `IconID` | `0E` `SqwtShowAnchor` |
| `0F` `HandledEventsToo` | `10` `IsUp` | `11` `IsRepeat` |
| `12` `Modifiers` | `13` `Command` | `14` `CommandParameter` |
| `15` `CommandTarget` | `16` `Key` | `17` `MouseAction` |
| `18` `IsReleased` | `19` `PadAction` | `1A` `Source` |
| `1B` `IsExclisiveAnime` | `1C` `Property` | `1D` `Value` |
| `1E` `SqwtOperator` | `1F` `TargetName` | `20` `ResourceKey` |

`IsExclisiveAnime` is the client's spelling.

## Binary apply order

The factor slots are:

| Slot | Use |
| --- | --- |
| `+0x04` | Fixed object size |
| `+0x08` | Size for one record, used when slot `+0x04` returns -1 |
| `+0x0C` | Begin |
| `+0x10` | Skip test |
| `+0x14` | End |
| `+0x18` | One attribute |
| `+0x1C` | After attributes |

Traversal `0x009808C0` handles one record.

1. Take the factor for the record's class. There is no null test
   (`0x0098091C..0x00980921`).
2. Call the skip test. True suppresses the callbacks for this record and all its
   descendants. In the tables above only the four trigger factors can return
   true, and they do so when context `+0x14` is null (`0x00985A00`,
   `0x00985AF0`, `0x00985BE0`, `0x00985CD0`). The rest use `0x0080FA00`, which
   returns 0.
3. Call begin. If the record has attributes, call slot `+0x18` for each in
   recorded order, then slot `+0x1C` once.
4. Traverse the child records in order.
5. Call end.

The default control factor's begin function allocates and constructs the control
and then calls `0x00557600`. That sets the container root if empty, adds the
control to the control on top of the stack through its E+`0x194` interface,
applies `Name` or a generated `%8d` name, and registers the control. The control
is then pushed on the stack at context `+0x30`. End (`0x009C8330`) pops it. The
order is the same as in XML: attach, name, attributes, children. Unlike XML, the
generated name is written to the control's `Name`, and its counter is the
process-wide dword `0x0135E774`, which grows only when a name is generated.

`WindowCreateFactor` (`0x009C8DF0`, `0x009C83B0`) builds a new window.
`DesktopWindowCreateFactor` (`0x009C8E50`, `0x009C8430`) uses the global
`0x01356E10`, as in XML, but without a null test. Both set container `+0x2C` in
the end function.

The default control factors share the attribute handler `0x00980A50`. For
`ContentTemplate`, `Template` and `Style`, the value must split into at least
two tokens, and the first must be exactly `{StaticResource` with that case. Any
other value is dropped. XML ignores case in that test and passes a value that
fails it to the property setter. An attribute with no control on the stack is
ignored.

## Which map is populated

STATIC. No rel32 call or jump and no dword in the file refers to the
registration function `0x009C4B40`. The name table parser `0x00981C80` is called
only from inside it (`0x009C4BC4`). The array pointer `0x0136358C` and the array
entries are written only there, in the release function `0x009C4920` and in the
single-entry store `0x009C4AD0`. Neither of those two has a reference either.

The application has its own factors. The constructors of `CustomTextBoxFactor`
(`0x0054BA80`) and `SsdDataReaderFactor` (`0x0054B270`) have no static caller.
The `CustomControlFactor` constructor `0x0054BA10` is called only by the
`CustomTextBoxFactor` constructor (`0x0054BAAC`).

INFERRED. The binary reader itself is reachable from `0x0096A871`. With the
array never filled, a payload starting with `0x70DD` would read a null factor
array at `0x0098091C`. The binary map is most likely unused in this build. A
computed call to the registration function is not excluded.

MARKUP. An installed 1.23b `client/sqwt` tree was decoded with the method of
`xivl-tools:tools/research/census_sqwt.py`. It holds 1155 SQEX files, of which
620 are `.form` and 482 are `.tpl`. No decoded payload starts with `DD 70`, and
the whole install has no file named `*.tbin`. This agrees with the XML map being
the one in use.

MARKUP. The same tree declares `CustomControl` with `Type="CompassControl"`
twice, in `widget/CompassWidget.form` and `widget/CompassWidget.sd.form`, and
with `Type="2"` once, in `widget/NetConfitionWidget.form`. `0x00549330` tests
neither value, and the string `CompassControl` is not in the executable. By the
rule above those three elements are ignored.

## Open

- No caller of `0x009C4B40` was found. Whether a computed call reaches it was
  not settled.
- `Data.win32.tbin` was looked for only by file name in one installed tree. The
  class and flag values it would supply are unknown.
- The begin, attribute and end functions of the factors that are not controls
  were named but not traced, apart from the window factors and the skip tests.
- Where the application's own binary factors would be built was not found.
- The markup objects that supply a nonnull sink at M+`0x18` were not listed.
- The effect of text set through `LogicalChildren` was not traced.
- No running client was used. The silent skip of unknown elements was not
  observed live.
