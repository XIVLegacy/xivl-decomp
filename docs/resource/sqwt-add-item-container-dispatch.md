# Sqwt `_addItem` container dispatch

`_addItem` adds its new item to the named container by a class test, not by
the container's name. The routine tries ContentControl, then ItemsControl, then
Panel, and acts on the first match. A `StackPanel` is a Panel, so an item reaches
its child collection. The Journal detail window adds all of its leve rows this
way, from templates that target `Label`. No runtime outcome is recorded here.

## Input and method

| Field | Value |
|---|---|
| Binary | `ffxivgame.exe` |
| Client | FINAL FANTASY XIV 1.23b, build `2012.09.19.0001` |
| Size | `15996808` bytes |
| SHA-256 | `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9` |
| PE image base | `0x00400000` |
| Tool | Ghidra through `ghidra-cli 0.2.2`, with RTTI read from the PE sections |

Addresses are VA. STATIC labels instruction and data observations. INFERRED
labels an interpretation. UNKNOWN labels an unresolved boundary. Decompilation
supplied leads only. The class tests, the three type descriptor operands and the
call sites below were read from the disassembly of the identified PE. Each
RTTI chain was read by walking type descriptor, complete-object locator and class
hierarchy descriptor in the PE data.

The [widget item consumer](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/widget-item-consumer-contract.md)
owns the registration of `_addItem`, the construction of the item and the
name map. The [Fade, actor and group contract](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/fade-actor-group-native-contract.md#widget-item)
lists `0x00539010` as untraced. This page traces it.

## Container dispatch

`0x0053AA10` takes the context name, the container name, the template key and the
item name. After it builds the item (`0x00538B70`) and maps its name
(`0x00537C60`), it calls `0x00539010` at `0x0053AB4E` with the container name,
the resolved context index, the item name and the index of the new item context.
The stack slot that held the context name carries the index at that point
(`0x0053AA4B`). STATIC. The routine ignores the result of the call
(`0x0053AB53..0x0053AB5A`). STATIC.

`0x00539010` resolves two elements through `0x00537950`, once for the container
name under the context index (`0x00539020`) and once for the item name under the
new index (`0x00539052`). It casts each result with `0x009DA6CC` from
`.?AVDependencyObject@Sqwt@@` (`0x01269EF0`) to `.?AVFrameworkElement@Sqwt@@`
(`0x01269E8C`) and returns 0 when either cast gives null
(`0x00539040`, `0x00539072`). STATIC.

It then casts the container to three classes in order and acts on the first
cast that is not null:

| Order | Class (type descriptor) | Action | Return |
|---:|---|---|---:|
| 1 | `.?AVContentControl@Controls@Sqwt@@` (`0x01269E3C`) | `0x00934F40` on the control with the item, 0 and 1 (`0x0053909A`). This is the Content write | 1 |
| 2 | `.?AVItemsControl@Controls@Sqwt@@` (`0x0126D6EC`) | `0x009606C0` on the sub object at `+0x3A0` with the item (`0x005390C2..0x005390C8`) | 1 |
| 3 | `.?AVPanel@Controls@Sqwt@@` (`0x0126D330`) | `0x00530FA0` on the sub object at `+0x2A8` with the item (`0x005390F0..0x005390F6`) | 1 |
| none | | no call | 0 |

STATIC. A container name that resolves to no element, and a container of none of
the three classes, add nothing and raise no error.

The 1 means that a class matched, not that the item was added. Each arm sets it
after its call without reading the result (`0x005390A0`, `0x005390CE`,
`0x005390FC`). The ItemsControl arm therefore returns 1 even when `0x009606C0`
refuses the item with -1 (`0x009606F1`). STATIC. The refusals, a set
`ItemsSource` among them, are in
[items without a source](sqwt-virtualizing-items.md#items-without-a-source).

## Panel add

`0x00530FA0` runs `0x0052E2B0` with the item, then `0x00813050`, then a
notification, and returns the new count minus one. STATIC.

- `0x0052E2B0` scans the vector for the item pointer and erases the first match.
  The vector holds its begin at collection `+0x0C` and its end at `+0x10`. After
  an erase it calls the callback at `+0x28` when the cell at `+0x18` and the
  callback are nonzero.
- `0x00813050` runs on collection `+0x08` (`0x00530FB3`) and appends the item
  pointer to the vector. It stores it at the current end when the capacity allows
  and grows the vector through `0x008CFC80` otherwise.
- The routine then calls the callback at `+0x30` with the item only when the
  cells at `+0x18` and `+0x30` are both nonzero (`0x00530FBE..0x00530FD2`). It returns `-1` for a vector that
  holds no storage and `(end - begin) / 4 - 1` otherwise.

So the new item is last in the vector, and an item already present moves to the
end. INFERRED: the vector is the Panel's child collection and its order is the
arrange order. The collection's name and its consumers were not traced.

## Class chains

The chains below come from the class hierarchy descriptors of the RTTI. STATIC.

| Class | Complete-object locator | Chain after the class |
|---|---|---|
| `.?AVStackPanel@Controls@Sqwt@@` | `0x01181594` | Panel, FrameworkElement, UIElement, Visual, DependencyObject, DependencyObjectBase, Object, AllocatorBase, InputElement, IInputElement, `IAddChild`, `IScrollInfo` |
| `.?AVLabel@Controls@Sqwt@@` | `0x0117D410` | ContentControl, Control, FrameworkElement, UIElement, Visual, DependencyObject, DependencyObjectBase, Object, AllocatorBase, InputElement, IInputElement, `IAddChild` |

StackPanel is not a ContentControl and not an ItemsControl, so it reaches the
third arm. Label is a ContentControl and a FrameworkElement, so it passes the item
cast.

The item root takes its content through the `IAddChild` sub object at `+0x194`
(complete-object locator `0x0117D438`). Its vftable is `0x01073774` and its slot
`+4` holds `0x00935160`, the same routine the ListBoxItem sub object holds at
`0x0107AE74`. That routine skips a receiver whose `+0x1C0` is nonzero and
otherwise calls `0x00934F40` on the receiver less `0x194`, with the supplied
object, 0 and 1. STATIC. The Content write of a Label item is therefore the one a
ListBoxItem item takes. The item root class comes from the template's
`TargetType` token (`0x00538B70`, parse `0x009480E0`), not from the container.
INFERRED for the Label case, since the consumer page traced the ListBoxItem and
Button case only.

## Default orientation

A StackPanel markup that omits `Orientation` stacks vertically. The constructor
installs the orientation default 1 and the measure override takes the vertical
branch for a nonzero value. The
[number input row measure](sqwt-number-input-row-measure.md) records the
addresses.

## Journal detail window

The installed `client/sqwt/widget/JournalDetailWidget.form` (14710 bytes, SHA-256
`426eae8b1ee410d5b58f1932d0a3d70935d3416a8e281b6c1610e119a1915a4e`, decoded
14702 bytes, `ae4464bf399e43c9af8c8fe537060eb66bd9cc025aa54cb3075d373addb91e6c`)
declares `StackPanel_Guildeleve` as a StackPanel with `SqwtStyle=NULL`,
`IsHitTestVisible=False` and no `Orientation`. It sits in `Grid_Condition`,
column 0 of width `*`, beside the card at column 1. The `Grid_Condition` is in
`Grid_GuildeleveArea` under `ScrollViewer_GuildeleveArea`. STATIC.

The `widget_c` and `.sd` variants of these files differ from the `widget` ones
and were not compared.

The installed `client/sqwt/widget/JournalDetailWidget.tpl` (7875 bytes, SHA-256
`7068d1218ebbe7c3e979277b55a567dca81bd127b0aacd85cf0e4073e2043e2c`, decoded 7867
bytes, `b8cbd7377e43da1b1fed2e416e306f90ff966396eda0cf43a98a6e461a1131eb`)
holds 11 `ControlTemplate` entries. Each has `TargetType` `{x:Type Label}`, a
first child `Setter` with `IsHitTestVisible` `False`, and one visual child.
STATIC. The keys the regional leve path uses are
`ControlTemplate_Label_GuildleveItemTitle`, `ControlTemplate_Label_GuildeleveItem`,
`ControlTemplate_Label_GuildeleveBonus` and
`ControlTemplate_Label_GuildleveEmployers`. The visuals are a Grid, a TextBlock,
a TextBlock and a Grid in that order, with the part names `TextBlock_ItemTitle`,
`Border_Title1`, `Border_Title2`, `TextBlock_ItemText` and
`TextBlock_EmployersText_1` and `_2`. No template holds a trigger.

`client/script/n1635q/9rz/0vpsw9y65q91yn1635q.le.lpb` (13782 bytes, SHA-256
`0eb5c1f6b56af27ae5ce02de116a69602a6a60a009fcc92d3dde3938cea3eb2f`, decoded
13769 bytes, `15e38590aa448b15055c6df3452464e96695f6310c6faa53aeeeadbeb65fda32`)
holds the only `_addItem` call of `JournalDetailWidget`. Its helper
`addGuildleveTemplate` calls `_addItem(nil, "StackPanel_Guildeleve", template,
name)` and, when it has a part and help number, `setItemHelpParameter` on the
item. `initTemplate` runs for journal type 1 in this order, each name added once.
STATIC from the decoded chunk.

| Names | Template key |
|---|---|
| `Item_RewardTitle`, `Item_MemberTitle`, `Item_TownTitle`, `Item_LimitTitle`, `Item_PlaceTitle`, `Item_DetailTitle`, `Item_EvaluateTitle`, `Item_BoostTitle` | `ControlTemplate_Label_GuildleveItemTitle` |
| `Item_RewardText` and `Item_RewardText2` | `ControlTemplate_Label_GuildeleveBonus` when the fourth formal of `initAsk` is true, `ControlTemplate_Label_GuildeleveItem` otherwise |
| `Item_MemberText` | `ControlTemplate_Label_GuildleveEmployers` |
| `Item_TownText`, `Item_LimitText`, `Item_PlaceText`, `Item_DetailText`, `Item_EvaluateText`, `Item_BoosttText` | `ControlTemplate_Label_GuildeleveItem` |

The call order is reward title, reward texts, member title and text, then the
town, limit, place, detail, evaluate and boost pairs, a title before its text.
`setDetailData` of type 1 later writes each part through `setItemText` and
`setItemVisibility`, which the base class turns into
`_setProperty(item, part, "Text", ...)` and `_setProperty(item, part,
"Visibility", ...)` (`widgetbaseclass_common` chunk,
`n1635q/n1635q89r57y9rr_7vxxvw.le.lpb`, SHA-256
`c549f746370366f9827570ee22201516e07a05d91829ca643a2e2ec0c73bcf3c`).

The description row 4192 reads `xtx/guildleveText` cells that pass 256 bytes. See
[leve detail text cells](sqwt-leve-detail-text-cells.md).

## Focus request on a hidden row

The mode 1 `MapNavigationWidget` that a leve detail opens collapses its menu rows
and then calls `_setKeyboardFocusedControl` on `Item_Menu_1`
(`xivl-client-scripts:docs/map-navigation-widget-contract.md`, "Top menu"). The
native request reaches the focus routine `0x0091E3E0` on the input interface at
element `+0xB4` (`0x005386D0` calls slot `+0x38`, which the Button table
`0x01073B84` binds to it). STATIC.

The routine returns 0 before any commit when slot 1 or slot 23 of that interface
answers false (`0x0091E41A`, `0x0091E42D`). Slot 1 is `0x0091C3D0`, bit 0 of the
byte at interface `+0x70`. Slot 23 is `0x00939AA0` for a Button. It reads the
Visibility byte at element `+0x158` and then those of each logical parent, and
answers false when any holds a value other than 2, up to the element at
`0x013597F8`. Visibility 0 is Collapsed and 2 is Visible
([LogWidget placement](log-widget-window-placement.md#collapsed-size-branch)).
STATIC. A Button inside a Collapsed item therefore takes no focus from that
request, whatever its own Visibility.

Where the focus rests after that refusal, which row a Cancel then reaches and the
focus start of the new modal window are not traced here.

## Open

- Whether a Label with no `SqwtStyle`, as the composed item root is, draws a
  frame is not traced. The composed markup names only the type and the item name.
- Whether the item root takes the template's `Setter` is not traced.
- The consumers of the Panel child vector, and so the arrange order, are not
  traced beyond the measure override named above.
- Whether the marshaller admits a Nil context cell is open in the earlier
  contracts and still is.
- The initial focus of the map window, the Up and Down moves between rows and
  the sender of a Cancel under that window are not traced.
- Nothing here establishes a drawn pixel or a runtime run.

## Reproduction

Authenticate the program with the
[program authentication route](https://github.com/XIVLegacy/xivl-client-structs/blob/main/ghidra/README.md#verifyprogramfilebytesjava). List
`0x00539010` and `0x0053AA10` with the read-only listing route of the
[registration record](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/fade-actor-group-native-contract.md#reproduction).
Check the three `PUSH` operands before each `0x009DA6CC` call against the type
descriptor names above, and the `+0x3A0` and `+0x2A8` receiver offsets at
`0x005390C2` and `0x005390F0`. Walk the StackPanel and Label RTTI as described in
[class metadata](class-metadata.md#method). Decode the form and the template with
`xivl extract-resource --as sqwt` and the script with
`xivl-client-scripts:tools/retail_script.py`, then compare the sizes and hashes
above.
