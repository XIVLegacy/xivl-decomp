# Sqwt pad help, language and PSN custom controls

`PadHelpIconControl` and `LanguageIconControl` are ordinary `IconControl`s with
one extra input, `IntData.Value0`. Each changed value is turned into an icon ID
and written to `IconDatas`. The pad control adds 1. The language control adds
the client language number. There is no icon table, no pad model test and no
name lookup in either class. `PSNIDNameLabel` and `PSNIDLabel` are text blocks
that start Collapsed and ignore property change callbacks.

Three results are easy to get wrong. The inputs accumulate, so a second nonzero
value adds a second icon over the first one. A value of 0 empties the
accumulated list but does not remove the icons already shown. With four icons a
newly built renderer draws only the first three.

## Input and method

The input is FINAL FANTASY XIV 1.23b `ffxivgame.exe`, build `2012.09.19.0001`,
PE32 x86, 15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Addresses are VAs at image base `0x00400000`.

Capstone x86-32 disassembly of the section-mapped PE gives the instructions,
strings and table cells. Class names come from `config/ffxivgame.rtti.json` and
`config/ffxivgame.vtable_slots.jsonl`. The markup survey used
`xivl extract-resource --as sqwt` from `xivl-tools` on all 1122 `.form`, `.tpl`
and `.style` files below `client/sqwt` of an installation whose `game.ver` is
`2012.09.19.0001`.

Everything here is static. Nothing was observed in a running client. Statements
marked INFERRED combine several static facts.

## Type arms

The shared creator `0x00549330` compares `Type` exactly and case-sensitively.
The full selector list with sizes and constructors is on the
[markup element factors](sqwt-markup-factors.md#application-names) page. The
arms outside this page are described here:

| `Type` | Page |
| --- | --- |
| `ConnectionLabel` | [connection label](system-tray-connection-label.md) |
| `ConnectionSparkle` | [connection light](system-tray-connection-light.md) |
| `ClockLabel`, `DateLabel` | [clock and date](system-tray-clock-and-date.md) |
| `WeatherIconControl` | [weather indicator](system-tray-weather-indicator.md) |
| `MoonPhaseIconControl` | [moon indicator](system-tray-moon-indicator.md) |
| `SupportModuleIconControl` | [support icon](system-tray-support-icon.md) |
| `TimerLabel` | [timer label](sqwt-timer-label.md) |
| `NumberInputBox` | [number input box](sqwt-number-input-box.md) |
| `TimerTextBlock` | [main menu command route](../script/main-menu-command-route.md) |
| `MapScreenControl` | [minimap base tiles](minimap-base-tiles.md) |
| `KeyConfigControl` | [key config substitution](../input/key-config-substitution.md) |

`AdjustIconControl` is not a `Type` name. It is the common base of the pad and
language controls. Its constructor `0x00874B70` has two callers, the two
derived constructors at `0x006A1EED` and `0x006A202D`.

## AdjustIconControl family

STATIC. Each derived constructor calls the base constructor and only replaces
the three tables.

| Class | Constructor | Primary table | Table at `+0xB4` | Table at `+0x194` |
| --- | --- | --- | --- | --- |
| `AdjustIconControl` | `0x00874B70` | `0x0104F6CC` | `0x0104F5A4` | `0x0104F590` |
| `PadHelpIconControl` | `0x006A1EC0` | `0x00FCDA54` | `0x00FCD92C` | `0x00FCD918` |
| `LanguageIconControl` | `0x006A2000` | `0x00FCE04C` | `0x00FCDF24` | `0x00FCDF10` |

`0x006A1F40` is the pad destructor. The object is `0x2D0` bytes:

| Offset | Content |
| --- | --- |
| `+0x000..+0x2BB` | `IconControl` base, constructor `0x0096A230` |
| `+0x2BC` | constructor argument, the application object from creator `+0x10` |
| `+0x2C0` | value list. Begin `+0x2C4`, end `+0x2C8`, capacity end `+0x2CC`, all 0 |

The constructor also sets `SqwtStyle` to `LAB_null` through `0x0092F4C0`
(`0x00874BE7..0x00874C05`).

The primary tables differ from the `IconControl` table `0x01070FCC` in three
slots only:

| Slot | `IconControl` | `AdjustIconControl` | Pad | Language |
| --- | --- | --- | --- | --- |
| `+0x00` destructor | `0x0096A390` | `0x00874FA0` | `0x006A1FC0` | `0x006A2100` |
| `+0x18` property change | `0x0092DF20` | `0x00874F50` | same | same |
| `+0x108` value to icon ID | absent | `0x00874AD0` | `0x006A1EB0` | `0x006A1FE0` |

### Value to icon ID

STATIC. With `V` the stored integer value:

| Class | Icon ID |
| --- | --- |
| `AdjustIconControl` | `V` |
| `PadHelpIconControl` | `V + 1` |
| `LanguageIconControl` | `V + L` |

The pad mapping reads only its argument. It has no pad type, button layout or
language input.

`L` comes from the application object at `+0x2BC` (`0x00874AC0`). `0x004D73B0`
returns its options object at `+0x4F4`. `0x004B68A0` returns the dword at
`+0x20` of that. This is the language number of the
[language token table](sqwt-form-locale-resolution.md#the-language-token),
which also describes where the number comes from:

| `L` | Language token | Icon for base `V` |
| ---: | --- | --- |
| 0 | `ja` | `V` |
| 1 | `en` | `V + 1` |
| 2 | `de` | `V + 2` |
| 3 | `fr` | `V + 3` |
| 4 | `chs` | `V + 4` |
| 5 | `cht` | `V + 5` |

The sum has no range check. A language number above 5 selects an ID past the
block of six.

The ID then follows the
[icon resource calculation](../actor/player-nameplate-icons.md#form-and-resource-evidence).
The texture is the whole image, not an atlas cell. Neither control selects a
resource by language in any other way.

### Input property and grammar

The control reads the attached property `IntData.Value0`, descriptor
`0x0135F908`. No other `IntData`, `StringData` or `Type` specific property is
read by the class. `IconDatas` is still the ordinary inherited property.

STATIC. The integer writer `0x009415B0` first runs the common value
preprocessor `0x00916310` and then parses the text through `0x00988A30`:

1. A leading `@` is skipped, then the rest is parsed.
2. Otherwise text that starts with exactly `0x` is parsed as it is.
3. Otherwise leading `0` characters are removed, so `010` is ten.
4. The rest goes to `strtol` with base 0. Text with no digits gives 0.

Rule 1 leaves leading zeros in place, so `@010` is octal 8. A sign before the
zeros also stops rule 3, so `-010` is octal -8. The `0x` test is case-sensitive,
so `0X10` loses its zero and gives 0.

Trailing text is ignored. The value reads back as `%d` text. A comma list in
`IntData.Value0` therefore yields only its first number. Several icons need
several writes.

### Update rule

STATIC. Slot `+0x18` (`0x00874F50`) first runs the inherited body
`0x0092DF20`. It then calls the update `0x00874C40` when bit 1 of the event
byte `+0x78` is set and the event descriptor `+0x70` is `0x0135F908`.

An equal value raises no event. The integer store compares at `0x0095E257` and
returns before the callback. See
[the changed integer write][int-write].

The update does this:

1. Read `IntData.Value0` as text through `0x0095EE10` and parse it with
   `0x00988A30` (`0x00874C98..0x00874CBA`).
2. If the value is 0, erase the whole value list (`0x00874CF5`). Otherwise
   append the value (`0x00874D03`). The list has no length limit.
3. Build a string of exactly four positions separated by three commas
   (`0x00874D1D..0x00874D85`). For position `i` from 0 to 3, write a comma
   first when `i` is not 0. If the list has entry `i` and that entry is not
   negative, write the result of slot `+0x108` in decimal. Otherwise leave the
   position empty.
4. Write the string to `IconDatas` through `0x0096A010`.

The sign test is on the stored value, before the class adds its offset. A
negative value still takes a place in the list. Entries after the fourth are
stored but not used.

[int-write]: sqwt-timer-label.md#changed-integer-write-and-the-property-hook

### What an empty position does

STATIC. The changed `IconDatas` text runs `0x0096A040`, which parses it into the
vector at `+0x2AC` through `0x009170A0`. For at most five positions the parser
calls `strtol` with base 0. When no digits were consumed
(`0x00917107..0x0091710F`) it neither grows the vector nor stores a value. It
never shrinks the vector. When a number lands past the current end, the vector
grows and the gap is filled with -1 (`0x00917116..0x00917127`). The property is
then rewritten from the vector.

INFERRED. Starting from a new control, with the language number 0:

| Write to `IntData.Value0` | Value list | Text sent to `IconDatas` | Icon vector |
| --- | --- | --- | --- |
| 568 | 568 | `568,,,` | 568 |
| 568 | no event | no write | 568 |
| 574 | 568, 574 | `568,574,,` | 568, 574 |
| 0 | empty | `,,,` | 568, 574 |
| 584 | 584 | `584,,,` | 584, 574 |

So 0 followed by a new value replaces the first icon and keeps later ones. A
caller that wants no image has to hide the control or write `IconDatas`
positions as `-1`, which the renderer skips.

### Draw and measure

STATIC. All layout slots are those of `IconControl`, which takes measure
`0x0092A250` and arrange `0x0092A300` from `FrameworkElement`. Measure starts
from the pair at `+0x288` and takes the largest child size. Arrange returns the
size it was given. Neither reads an icon ID or a texture size. Markup has to
supply Width and Height.

`IconControl` slot `+0x104` (`0x00969FA0`) sends the vector to the drawing
context. It runs after each changed `IconDatas` parse (`0x0096A0E0`) and again
at the start of each render slot call (`0x00969F60`). Its guards and the texture
path are on the [IconControl textures](sqwt-icon-control-textures.md) page. The
renderer command depends on the number of IDs:

| IDs | Local command | Renderer built when none is cached |
| ---: | --- | --- |
| 0 to 3 | `0x14` | `RenderIcon` (`0x008DF4A0`) |
| 4 or 5 | `0x15` | `RenderTimerIcon` (`0x008E48E0`) |

These controls send at most four IDs, because the update writes four positions.
Five IDs need a direct `IconDatas` write.

The split is the compare at `0x0054EEAE` on the count word plus the IDs. The
choice is at `0x008CC17C`, and both commands share the list arm `0x008CF25E`.

`RenderIcon` draws every resolved ID into the same rectangle in vector order
(`0x008E1CD0..0x008E1D4A`), so later icons cover earlier ones. It does not
place them side by side.

`RenderTimerIcon` treats the last ID differently. Its list slot `0x008E49B0`
stores all IDs and then sets the active count at `+0x0E` to the count minus one
(`0x008E49C8..0x008E49CE`). Its render slot `0x008E5090` calls the `RenderIcon`
routine at `0x008E515E`, which stops at that active count. The last ID is read
at `0x008E5183` for the timer overlay only. The constructor sets the overlay
percent at `+0x20` to 0, and at percent 0 the overlay is skipped
(`0x008E521F..0x008E5223`). The class sends no percent. The
[timer overlay ID](action-menu-timer-icon-style.md#observed-timericonid-handoff)
section describes the same rule with six IDs.

| Renderer in use | Four IDs, percent 0 |
| --- | --- |
| `RenderTimerIcon` | the first three are drawn, the fourth is not |
| `RenderIcon`, kept from an earlier shorter list | all four are drawn |

INFERRED from the reuse test at `0x008CC173`: which row applies depends on the
first list that reached the context. No shipped use that sends four different
values to one control was identified.

### Refresh triggers

STATIC. The icon ID is computed only in the update above. Its single caller is
the property slot at `0x00874F70`. A render resends the stored vector and does
not recompute it. The class registers no timer and no language or pad listener.
A language number that changed later would show only after the next changed
`IntData.Value0`.

## Shipped use

OBSERVED in the installed markup. No `.form`, `.tpl` or `.style` file names
`PadHelpIconControl` or `AdjustIconControl`. `LanguageIconControl` appears 30
times, all below `client/sqwt/widget`. No use carries `IconDatas`.

| `IntData.Value0` | Width x Height | Controls |
| ---: | --- | --- |
| 544 | 432 x 144 | `TutorialWidgetK1` |
| 550 | 432 x 144 | `TutorialWidgetK2`, `K17` |
| 556 | 432 x 96 | `TutorialWidgetK3`, `K4`, `K7`, `K8` |
| 562 | 180 x 136 | `TutorialWidgetK5`, `K6`, `K18` |
| 568 | 220 x 120 | `TutorialWidgetK9`, `K11`, `K13`, `P9`, `P11`, `P13` |
| 574 | 392 x 120 | `TutorialWidgetK10`, `P10` |
| 584 | 432 x 60 | `TutorialWidgetK12`, `P12` |
| 614 | 432 x 168 | `TutorialWidgetK15`, `P15` |
| 620 | 432 x 168 | `TutorialWidgetK16`, `P16` |
| 1085 | 480 x 248 | `HamletDefenseTutorialWidget`, `IconControl_DisciplesOfTheHand_2` |
| none | 480 x 152 | `HamletDefenseTutorialWidget`, five other controls |

Each tutorial form has one such control, named `CustomControl_1`. All six
textures `V` to `V + 5` of every listed base exist, and their GTEX headers give
exactly the declared Width and Height. Textures 568 to 573 show one scene with
the caption `HP`, `HP`, `LP`, `PV` and then a Chinese caption twice. This
is consistent with the language order above. The pixels
of 568 and 569 are identical, and so are those of 572 and 573.

The decoded scripts write the remaining values through `setControlUserWorkInt`
with index 1. `setUserWork` in `widget/widgetbaseclass_common.lua` (payload
SHA-256 `7c45426b1a9f168557d84e420c5767c6fdea4abf90b976b276546af4e6a5de5f`)
appends the index minus 1 to `IntData.Value`, which gives `IntData.Value0`. The
payloads are identified in
[`xivl-client-scripts:manifests/retail_lua_coverage.json`](https://github.com/XIVLegacy/xivl-client-scripts/blob/8d2aa874ed4609c54f6e0d7a3330dadedb94878b/manifests/retail_lua_coverage.json)
by the script path. The control flow below is a decompiler rendering.

| Script | Payload SHA-256 | Values |
| --- | --- | --- |
| `widget/ask/tutorialwidget.lua` | `4a86f0f7f6b71f8e6c8c010f9058fb153c7fa1595354ee212b7871fd2eb7e846` | Pages K16 and P16, by initial town: 1 gives 620, 2 gives 626, 3 gives 632, other gives 0 |
| `widget/ask/hamletdefensetutorialwidget.lua` | `a6d4da301af76a63a42052ceafe7daad918cab90351a5fbd21d30c42078dc1af` | 1065, 1071 or 1077 when the second guide argument is 1, 2 or 3, on some pages only |

The textures of 626, 632, 1065, 1071 and 1077 also form blocks of six with the
declared size.

INFERRED. On pages K16 and P16 the markup value 620 is already in the list when
the script writes. Town 1 writes an equal value and nothing happens. Towns 2 and
3 append, so the control holds two icons and the town image is drawn over the
620 image. Textures 620 and 626 are partly transparent. Over the six languages,
0.9 to 3.2 percent of the pixels differ between the 620 and 626 blocks, so the
doubled image is close to a single one but denser.

## PSN labels

### Classes

STATIC. `PSNIDLabelBase` derives from `TextBlock`. The object is `0x358` bytes.

| Class | Constructor | Primary table | `SqwtStyle` |
| --- | --- | --- | --- |
| `PSNIDLabelBase` | `0x006A23F0` | `0x00FCEC8C` | not set |
| `PSNIDLabel` | `0x006A2490` | `0x00FCEEEC` | `TBL_null` |
| `PSNIDNameLabel` | `0x006A25B0` | `0x00FCF14C` | `TBL_subheading` |

The base stores the application object at `+0x354` and sets Visibility to
Collapsed through `0x0093C2A0` (`0x006A2429..0x006A2459`).

Its primary table differs from the `TextBlock` table `0x0106E844` in three
slots:

| Slot | `TextBlock` | `PSNIDLabelBase` |
| --- | --- | --- |
| `+0x00` destructor | `0x00956290` | `0x006A23D0` |
| `+0x18` property change | `0x00955480` | `0x006A2480`, returns at once |
| `+0x118` label text | absent | pure call `0x009D364D` |

### Label text slot

STATIC. Slot `+0x118` takes an output string and a text pointer.

| Class | Slot | Result |
| --- | --- | --- |
| `PSNIDLabel` | `0x006A2540` | a copy of the supplied text |
| `PSNIDNameLabel` | `0x006A2660` | the fixed UTF-8 literal at `0x00FCEA04`, `PlayStation`, U+00AE, `Network ID`, with no space after the sign. The argument is ignored |

Each function is referenced only by its table cell, `0x00FCF004` and
`0x00FCF264`. `TextBlock` has no slot `+0x118`, so no inherited code can call it
as a text block. The classes add no method that calls it. No code address refers
to their type descriptors, so no dynamic cast to them was found.

### Effect of the empty property slot

STATIC. Every change callback of these objects that goes through slot `+0x18`
ends there. This drops:

- the attached properties, `IntData.Value0` included, because the attached
  holder callback `0x0095D890` is a jump to slot `+0x18`
- the three `TextBlock` holders built with callback `0x00955340`
  (`0x00955830..0x009558BD`), which is also a jump to slot `+0x18`
- the inherited work of `0x0093BD80`, which includes the calls for event bits 2,
  4 and 8 at `0x0093BE85..0x0093BEA9` and the event dispatch at `0x0093BED2`

The stored values still change. Visibility keeps its own work, because its
callback `0x0093B700` calls slot `+0x18` first and then runs its own arm
`0x0093B7E0`.

### Shipped result

OBSERVED. Four forms each declare one label of each type:
`PcProfileWidget.form`, `PcProfileWidget.sd.form` and
`RepairEquipmentWidget.form` below `client/sqwt/widget`, and
`PcProfileWidget.form` below `client/sqwt/widget_c`. None declares Visibility,
Text or `IntData`. The profile script
[writes `IntData.Value0` 1](../script/examine-equipment.md#windows-psn-label-initialization)
to both labels. `setPSNID` in `widget/repairequipmentwidget.lua` (payload SHA-256
`159e2e26ea2fed1693698fddd75a17f5911c22909f4d84727edd171f9e96cadb`) makes the
same two writes.

INFERRED. In this executable that write only changes the stored integer. No
text is built and the label stays Collapsed unless something else writes
Visibility.

## Open

- No caller of the label text slot was found. A computed call through another
  table was not excluded.
- The use the pad control was made for is not known. No shipped markup creates
  it, and no decoded client script contains its name. Markup text assembled
  from parts at run time was not excluded.
- The meaning of icons near `V + 1` for the pad control cannot be assigned,
  because no shipped `V` exists for it.
- When the renderer cache at context `+0xDC` is cleared was not traced, so the
  renderer used for a later list of four is known only for an unbroken context.
- Whether the doubled image on pages K16 and P16 appears in a running client was
  not observed.
- Other readers of `+0x354` in a PSN label were not searched for outside the
  class functions.
