# Character creation pointer joins

This page traces three links of the
[character creation menu pointer route](sqwt-creation-menu-pointer.md): how a
Click from a world row Button reaches the row handler, what that handler gets
as its first argument, and how far the creation forms are tied to the traced
desktop. No client ran.

## Input and method

The input is retail `ffxivgame.exe` 1.23b `2012.09.19.0001`, `15996808`
bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs. The `ghidra` CLI on Ghidra 12.1.4 supplied
decompilation and cross references. Capstone 5.0.7 over file backed PE
sections read instructions and tables. Byte scans found direct callers. Class
tables come from RTTI in the file and from
`config/ffxivgame.vtable_slots.jsonl` (RVA plus base). Markup is from an
installed client whose `game.ver` reads `2012.09.19.0001`, under
`client/sqwt/`, decoded with `xivl-tools:tools/blowfish.py`.

Tiers are STATIC (read from instructions or data), MEASURED (decoded markup or
a byte scan), INFERRED (a stated join) and UNKNOWN. A bounded search is one
that did not exhaust the ways the thing could happen. E is a complete element
and I = E+`0xB4` is its input interface. D is the object held at global
`0x01356E10`.

## Results

| Link | Result |
| --- | --- |
| When the row item's handler store runs the row delegate, its first argument is that ListBoxItem | STATIC |
| A Click raised by the enabled `Button_WorldSelect` walks to its row item and runs `0x00867670` given the measured template, the unchanged style value and the retained state below | INFERRED |
| The creation forms are windows under the traced desktop, and the traced pointer rules apply to elements on them | INFERRED |
| Five shown main phase windows are in D+`0x490` with parent D | INFERRED |

The STATIC result holds on the traced construction paths while the state those
paths write stays unchanged. Writes by native code outside those paths were
not exhausted. No chain from a pointer to a world pick is STATIC from end to
end.

## Row delegate argument

STATIC, for a run of R by the row item's own handler store.

1. World row fill `0x0086CA20` constructs the ListBoxItem (`0x0099E140`,
   input table `0x0107AE8C`) and stores the row index at item+`0x29C`
   (`0x0086CD19`).
2. `0x0086CD5A..0x0086CD71` calls slot `+0x28` of item+`0xB4`, which is
   `0x0091F6D0`, with descriptor `0x0135E624` (Click) and a delegate R. R is
   built by `0x0086E710 -> 0x0086E0F0` with the phase at R+`0x20`, target
   `0x00867670` at R+`0x28` and adjustment 0 at R+`0x2C`. Its table is
   `0x0104C910`, a `RoutedEventHandler` over WorldSelection, whose slot 2 is
   `0x0088AB00`.
3. Item input slot 13 is `0x00935380`. It reaches the handler store through
   `0x00938BA0`, `0x0092D060`, `0x00939800` and `0x0091D320` with the item
   interface as receiver. Event id `0x38` selects arm `0x0091D73A`.
4. That arm passes the dword at I+`0x64` as sender to store routine
   `0x00571520`. `0x005715FD..0x0057160A` calls R slot 2 with the sender and
   the event. `0x0088AB00` loads the phase receiver and jumps to the target
   with both stack arguments unchanged.
5. `0x00867683` loads the first argument of `0x00867670` and `0x00867687`
   reads its `+0x29C`. The call to `0x006A9F90` before them takes no stack
   argument.
6. The dword at I+`0x64` is the complete element. UIElement constructor
   `0x0093C750` passes E at `0x0093C791..0x0093C7A2` into `0x0091E090`,
   which stores it at `0x0091E11A`.

The handler therefore reads the tag of the ListBoxItem whose store holds R,
and not a value at `+0x29C` of the Button.

Bounded: later writers of I+`0x64` were not exhaustively excluded. One later
zeroing on this class chain is `0x0093A502` in `0x0093A4F0`. The cross
references to that routine are `0x0091AEE0` in desktop teardown and
`0x0093AC62` in the UIElement destructor.

## World row Button walk

INFERRED, taken as a whole. Three pieces are STATIC: the parent attach of a
loaded template root that has no logical parent, the store of the first
wrapped element as that root and the routed walker. Two conditions join them
to an enabled row `Button_WorldSelect`:

- The [selected template path](#template-root) creates the Button and
  the template assignment attaches it to the current row.
- The Button retains the measured template's admitted `SqwtStyle` value
  when the [enabled row fill](#enabled-row-style-write) requests it again.

The result also depends on the [retained state](#retained-state).

### Parent link

STATIC, for a loaded template root that has no logical parent.

1. The fill sets `Template` on the item to
   `ControlTemplate_ListBoxItem_WorldSelect` through `0x00912850`
   (`0x0086CB4B..0x0086CB72`). That reaches Control setter `0x009381D0`, case
   `0x11`, which is descriptor `0x01359118`.
2. When the element has no current template of that key, the case makes a new
   ControlTemplate T for the element (`0x00938699..0x009386BF`), loads it
   (`0x009386CF -> 0x0099AF80`) and assigns it (`0x009386DE -> 0x00938140`).
3. The assignment reaches `0x00926F10`, `0x00926DA0` and `0x00937A70`. Byte
   map `0x00937CB8` and table `0x00937C98` send ordinal `0x11` to arm
   `0x00937C3A`, whose branches reach the call of `0x00936DF0` at
   `0x00937C7F`.
4. With the root at T+`0xB0` loaded and without a logical parent,
   `0x00936DF0` attaches it visually through `0x00940B30` (`0x00936ECF`) and
   logically through `0x009313C0` (`0x00936ED7`). The latter calls item input
   slot `+0x50`, `0x0091E180`, which stores the item interface at root
   I+`0x60` (`0x0091E1B2`).

### Template root

STATIC. T+`0xB0` is field `+0x30` of the XamlControlContainer at T+`0x80`,
zeroed at `0x0096E53F`. `0x00946895..0x009468AA` stores the first element
wrapped while that field is zero. The registered creator for `Button` is
`0x009500C0`, which constructs through `0x00974410`.

MEASURED. In both installed forms, `Window.Resources` (line 2) holds a
`ResourceDictionary.MergedDictionaries` entry with one `Source` (line 5).
The source names the corresponding template. In each template,
`ControlTemplate_ListBoxItem_WorldSelect` is the first dictionary child
(line 2), has `TargetType` ListBoxItem and starts with
`Button_WorldSelect` (line 3). A scan of the decoded SQEX files under
`client/sqwt/` finds the key in these two templates only. The Button name
also occurs in `system/bootup/bootup.style`.

| Carrier under `client/sqwt/system/bootup/charactercreation/` | Bytes | SHA-256 |
| --- | ---: | --- |
| `WorldSelection.form` | 943 | `ab005ff3f58ec49424e5e3d50706736159af144a7fa5386fbcf0f7af1f6fce2d` |
| `WorldSelection.tpl` | 13303 | `3340e71e48c6eac051142603d3aaf1df0d6b2c2f4b66a436c4e786d7ed8318b4` |
| `WorldSelection.sd.form` | 946 | `0514ede4a37cf8deedef24be58c99329f328a9f0eef5b95e6be03c29c3188a72` |
| `WorldSelection.sd.tpl` | 13450 | `80949774edfb2a292dd1fd49b1d3d5aadbfe105995d73decc501b6643dbb2c33` |

STATIC. WorldSelection constructor `0x00863500` supplies the standard
form path at `0x00863577..0x00863591`. The
[opener](../resource/sqwt-form-locale-resolution.md#the-opener)
owns the actual lookup and its locale fallback. The SD declarations
establish their own asset pair, with SD selection outside this trace.

#### Resource scope at the row write

STATIC. `0x0086A110` looks up `ListBox_WorldList` in the loaded form
name map at `0x0086A1C5..0x0086A1EF`. Helper `0x0053E7C0` stores the
result of the FrameworkElement-to-ListBox cast at phase `+0x384`. The
fill inserts the fresh item into that list before its Template request
(`0x0086CB2E..0x0086CB72`). `0x009606C0` requires a null ItemsSource,
no current item logical parent and a generator. It jumps through
generator `+0x14` at `0x009606EF`.

The [constructed ListBox](../resource/sqwt-listbox-constructed-parts.md#constructed-item-viewport)
retains its embedded panel as ItemsPanel. Its constructor installs
generator table `0x01071E04` at `0x0096DA8D` and requests retention at
ListBox `+0x368` through `0x0096DCCD -> 0x009635D0`. The generator
notification arm (`0x009632AE..0x009632D6`) passes the retained ItemsPanel
to cell `0x01071E28 -> 0x009C3BD0`, which sets generator `+8`. With
that host, the add cell `0x01071E18 -> 0x009C3FE0` adds the row to
panel `+0x2A8` at `0x009C4028`. The collection callback at
`0x00530FD2` uses the panel constructor's `0x009955D0` callback
(`0x00995C38..0x00995C53`). That callback attaches the row visually
and logically at `0x009955DD` and `0x009955EC`. With no host, the
generator's `0x009C40D8` branch queues the row instead.

STATIC. The normal markup dispatcher recognizes the `.Resources`
property suffix and passes the current Window to `0x0094E770` at
`0x0094BA00`. Its XamlResources table `0x0106D980` handles the
dictionary child at `0x0094A330`. That child retains the Window at
wrapper `+0xD0` through `0x0094A40C -> 0x00545F20`. The
`ResourceDictionary.MergedDictionaries` arm at `0x0094A5BF` passes
the same Window to the nested XamlResources wrapper. Its nested
dictionary again reaches the XamlResourceDictionary table `0x00FA2680`.
Through its `+0x1C/+0x20` hooks, `0x00946660 -> 0x009465B0`
reads the Source attribute and passes a nonempty path to
`0x00983BE0` at `0x00946604`. The ordinary textual provider path
enters the DOM parser at `0x00983573` in `0x00983290`.
The [Source reader](../resource/sqwt-form-locale-resolution.md)
owns the separate file opening conditions.

With a nonnull provider and retained Window, `0x00946693` enters
`0x00930E90`. The latter allocates the Window's resource container
when needed at `0x00930EBC..0x00930EF6` and calls `0x009330D0` at
`0x00930F07`. Its call at `0x009330E4` appends the provider to the
container range at `+8/+0x0C`. The ordinary markup child walk
`0x0094722C..0x00947285` visits the represented children in order.
The resource declaration precedes the Grid in both forms.

INFERRED, with current ordinary template and ContentPresenter attachment.
The items panel can reach the list through the viewer's presenter and
grid. The measured list path in the selected Label template runs through
`Grid_WorldList`, `Label_WorldList`, the Canvas and the template root
Grid. Panel children attach to their panel. The inner Label's authored
content can attach through its default presenter. The template root
attaches to `Label_menu`. That Label is a child of `Grid_base`, which
can attach through the form Window's presenter. These are the
[ordinary content and panel attach rules](sqwt-press-focus-script-query.md#attach-rules-by-child-kind).
The join assumes that those presenters and items host stay current
through the row addition and that their parent stores succeed.

#### Lookup and materialization

STATIC. `0x0099AF80` supplies the requesting item from T `+0xC8` to
`0x0096A610` at `0x0099B04A`. This constructs a TemplateMarkupObject M
with M `+0x10` holding the item and M `+0x0C/+0x14` zero
(`0x00949356..0x0094935F`). XamlStaticResource wrapper X has M as its
markup parent and X `+0x10` zero. Its lookup call at `0x0094A2BD`
passes the key at X `+0x74`.

Lookup `0x00948EF0` checks the element at markup `+0x10`. It follows
markup `+0x0C` to the next context when present, then follows the last
element's logical parent `+0x240` (`0x00948F9D..0x00948FC2`). On
this request that starts the element walk at the row item in M. For
each element, getter `0x00929F80` retrieves `+0x294`. The lookup
walks its provider vector in ascending order and tests each provider's
nonnull `+0xBC` pointer and clear byte at that pointer `+0x10A`
(`0x00948F26..0x00948F84`). The matcher `0x009480E0` walks represented
children in order for the requested tag, then checks `x:Key` at
`0x00948224..0x00948274`. The first successful provider returns at
`0x00948FDB..0x00948FE4`.

INFERRED. With the admitted installed standard form, its loaded
textual dictionary, the retained parent chain above and no earlier
provider matching the key, this search selects the provider for
`WorldSelection.tpl` by way of the form Window. General dictionary precedence and live confirmation of the active
Window and row remain open.

STATIC. `0x0094A2C6..0x0094A2E0` passes the matched provider's
`+0xBC` pointer plus 8 to `0x0096A4C0`, supplying X as the markup
wrapper. That call takes the nonnull-wrapper branch at `0x0096A549`.
`0x009472C0` dispatches the ResourceDictionary node to X's
`+0x08 -> 0x0094A190`. It constructs the XamlResourceDictionary wrapper
through `0x0094A215 -> 0x00545F20`. Its ControlTemplate arm constructs
XamlFrameworkTemplate H via `0x0094A639 -> 0x0094E8E0`. Template
attributes are visited before the header guard at
`0x00947226 -> 0x00947300`, which checks the retained key and the
requested target type against the parsed type.

The admitted visual child reaches `0x0094BDF0 -> 0x0094AD90` at
`0x0094BE97`. The registered Button creator runs through
`0x0106DE18 -> 0x009500C0`. It calls the Button constructor at
`0x0095012B` and wraps the result at `0x0095017A`. With the
requested template container `+0x30` still empty, that wrap stores
the Button as its root at `0x009468AA`. The framework-template
wrapper inherits the null child-add interface from X
(`0x004EC4BF..0x004EC4CE`, `0x0094E910..0x0094E93A`).
The parent's slot `+0x10 -> 0x00946AB0` therefore skips adding the
Button before its attributes are visited. The fresh FrameworkElement
constructor passes a null parent to holder initialization
(`0x0092F996..0x0092F9B0 -> 0x0099D830`).

INFERRED. The first visual child on this admitted installed path is
the Button at T `+0xB0`. If it remains unparented through the rest
of the parse, the [template assignment](#parent-link) attaches it
to its row item. This establishes the attachment path separately
from a hit or a delivered Click.

### Click walk

STATIC. Button Click helper `0x0097EBA0` uses descriptor `0x0135E624`, with id
`0x38` and routing 0, and calls `0x0091E1C0` through `0x0091F1E0`. The three
walk flags are 1, so no ancestor is filtered out. `0x0091D210` calls input
slot 13 from the target outward for routing 0 and ends early only on the stop
byte at event `+0x17`.

STATIC. A Button receives first, through `0x0097ECE0`. Its primary slot 71
call is `0x0097EB60`, a bare return. With a null Command pointer, nothing else
is called between the flag clear at `0x0097ED1B` and the flag test at
`0x0097ED77`, so that routine does not take its own stop write at
`0x0097ED85`. It then forwards to `0x00935380`, which serves the Button's
handler store and triggers. At a row item, the store runs R while the handled
byte is 0.

MEASURED. In both templates the Button declares `SqwtStyle`
`Button_WorldSelect` and no Command, Template, Style or trigger. The
`bootup.style` entries `Button_WorldSelect` and `Button_WorldSelect_disable`
hold `Parts` rows only.

INFERRED: with both [conditions](#world-row-button-walk), the row item is the
second receiver and its store runs R.

### Enabled row style write

STATIC. The fill applies the template before the typed Button lookup
(`0x0086CB72`, `0x0086CC43..0x0086CC80`). At `0x0086CE72..0x0086CE7C`
it initializes key object `0x0134F1A8` from the unqualified `SqwtStyle`
name at `0x0104BDBC`. The enabled arm constructs `Button_WorldSelect`
from the string at `0x0104BDE4` and calls `0x00912850` with flag 0 at
`0x0086CFD8`. The other arm requests `Button_WorldSelect_disable` at
`0x0086D05A`.

The ordinary Button primary table `0x01073CAC` returns false from its
`+0x34` interceptor `0x00910B50`. FrameworkElement registration at
`0x0092FB6B..0x0092FB7C` supplies the info for descriptor `0x01358958`
at array cell `0x012E0BC8`. The initializer `0x00F220C0..0x00F220E3`
identifies name `SqwtStyle` and index `0x16`. Setter cell `0x00930AA0`
selects `0x00930962`, passing the Button's style holder at `+0x228`
through `0x009325E0` and `0x009BA4E0`. With the ordinary classifier and a
clear reference latch, the ASCII literal passes through preprocessing as
an ordinary string. See [font preprocessing](../resource/sqwt-numeric-font-preprocessing.md)
and [style requests](../resource/sqwt-font-property-inheritance.md#style-name-request).

On the admitted write path, flag 0 can clear precedence bit 0 at
`0x0098400D..0x00984010`. With equal retained bytes, the comparison
`0x00445DB0` at `0x0098401B` takes the branch at `0x00984022` to
`0x00984060`. The request skips replacement and the change notification
at `0x0098405B`. The equal request therefore does not enqueue a style
application or send a drawing peer update. An earlier markup change can
already have queued work. This equality result covers an enabled Button
with the template's style still admitted. The disabled value and any
changed style request take separate paths.

### Retained state

That the Button's handler store and trigger collections add nothing rests on
the measured declarations and the inspected fill. Indirect calls and native
writers outside the fill were not swept. The walk requires that any earlier
template application preserves the Button's parent, Command, handlers and
triggers. The Button's receipt and any earlier item handler must also leave
the stop and handled bytes clear.

## Desktop join

INFERRED, taken as a whole. Three parts are open:

- The [main phase window result](#main-phase-windows) is itself INFERRED and
  has unproved links.
- No show or attach chain is mapped for the
  [windows outside the main phase result](#windows-outside-the-main-phase-result).
  They include the three picker windows of BirthdayPhase and the many form
  instances of five Appearance classes.
- The [world-row parent chain](#resource-scope-at-the-row-write) is conditional
  on the retained attachments and loaded form. The path from
  `Button_MenuBig_N` to its Window remains open.

### Main phase windows

INFERRED, taken as a whole. When shown on the path below, the main phase
windows of this table are Sqwt Windows in D+`0x490` with parent D.
`BootupMenu.form` is covered here through RacePhase only. The numbered steps
are STATIC reads except for these unproved links:

- No link from the call of `0x0096BA70` in step 1 to the worker `0x0096A7A0`
  in step 2 was read.
- What invokes the completion `0x006A5000` was not traced. Steps 4 and 6 rest
  on it.

| Phase and form | Constructor | Command `0x18` queued | Zero for both flag bytes |
| --- | --- | --- | --- |
| RacePhase, `BootupMenu.form` | `0x00860760` | `0x006AFA16` | `0x006AF97B` |
| AppearancePhase | `0x00869260` | `0x006AFC32` | `0x006AFB9F` |
| BirthdayPhase | `0x00864A70` | `0x006AFDF3` | `0x006AFD8D` |
| WorldSelection | `0x00863500` | `0x006AFE63` | `0x006AFDFD` |
| NamePhase | `0x00865E00` | `0x006AFED3` | `0x006AFE6D` |

D is `Application::Main::RaptureElementContainer`, as recorded under
[desktop creation](chara-selection-producers.md#desktop-creation-and-lifetime).
Its input slot 22 is `0x0091AC40`, which reaches the query `0x0091A4E0` over
the container at D+`0x490`.

1. Each constructor calls `0x006A52D0` with its form path. That registers
   completion `0x006A5000` and calls `0x0096BA70`.
2. Worker `0x0096A7A0` reads the file. `0x0090FD10` tests the `SQEX` prefix
   and decrypts from offset 8. `0x00981050` selects a binary arm on first word
   `0x70DD`. Other input goes to the XML arm `0x0096A580`.
3. The XML arm reaches element dispatch `0x0094AD90`
   ([loader and dispatch](sqwt-press-focus-script-query.md#loader-and-dispatch)).
   The dispatch handles tag `Window` by constructing
   `0x009246F0` (`0x0094B61D`). `0x0094B693..0x0094B69A` stores the Window at
   container+`0x2C`. Bounded: the names registered by direct callers of
   `0x0094AA00` do not include `Window`.
4. Completion `0x006A5000` moves the container into the menu and reads the
   Window from it (`0x006A502B`).
5. The factory arm queues command `0x18` with the phase through `0x006AE530`.
   BootupManager slot 2, `0x006B0220`, takes commands from that list. Table
   `0x006B25EC` entry 23, counted from 0, is `0x006B11F0`. With payload byte 9
   zero it calls phase slot 10 (`0x006B121D`). The factory arm stores zero in
   both flag bytes.
6. The five phases hold `0x008D5BF0` in slot 10. It calls
   `0x006A4D60(1, 1, 0)`. A loaded menu reaches `0x0096DE30`. Otherwise
   completion calls it at `0x006A50A8`. `0x0096DE30` passes the Window at
   container+`0x2C` through `0x00925BB0` to `0x00925AA0`.
7. With D nonnull, `0x00925AFD` calls slot `+8` of D+`0x194`, `0x0091A270`.
   When the Window's `+0x78` is not D, it calls `0x00940B30`. The
   `VisualParent` notification goes through `0x0093FE00`, arm `0x0093FF1F` and
   `0x0093FAF0` to Window primary `+0x40`, `0x00923100`. With D as the new
   parent, that calls `0x0091AF80`, which inserts the Window interface into
   D+`0x490`.
8. When the Window has no logical parent, `0x0091A270` also calls
   `0x009313C0`. D input slot `+0x50` is `0x0091E180`, which stores D+`0xB4`
   at the Window's I+`0x60`.

MEASURED. The installed form of each `.form` file under
`system/bootup/charactercreation/`, including the locale and `.sd.` variants,
and of `BootupMenu.form` and `BootupMenu.sd.form` is XML with a `Window` root.
After the `SQEX` decryption none starts with the binary word `0x70DD`.

This result does not say that an element inside one of these windows is
attached, hit visible, enabled or returned by the hit walk.

### Windows outside the main phase result

The [main phase result](#main-phase-windows) covers one window of each listed
phase. It covers none of the windows in this section, including those that a
listed phase builds.

STATIC. The classes in these tables are in
`Application::Main::Menu::Bootup::CharacterCreation`. Each calls the loader
`0x006A52D0`, in slot 9 or in its constructor.

Picker and Appearance windows load in slot 9. Their slot 10 is not
`0x008D5BF0`.

| Class | Slot 9 | Slot 10 | Form |
| --- | --- | --- | --- |
| Common::Pallet | `0x008D7B30` | `0x008D7C30` | path at object `+0x364` |
| AppearancePhaseFace | `0x0085EF10` | `0x00AB7340` | `AppearancePhaseFace.form` |
| AppearancePhaseHair | `0x0085F0B0` | `0x00AB7340` | `AppearancePhaseHair.form` |
| AppearancePhaseFeature | `0x0085EFB0` | `0x00AB7340` | `AppearancePhaseFeature.form` |
| AppearanceCommonListMenu | `0x0085E6B0` | `0x0086D380` | path at object `+0x3E8` |
| AppearanceCommonCollorPallet | `0x0085E5C0` | `0x0086D380` | path at object `+0x3E8` |

BirthdayPhase constructor `0x00864A70` builds three Common::Pallet objects
through `0x008D7A40`, whose only `E8` or `E9` caller is `0x00864B9F`. It calls
slot 9 on each. The `0x10` byte entries at `0x012D1938` give the paths, at
entry `+8`:

- `BirthdayPhaseMonthWin.form`
- `BirthdayPhaseDayWin.form`
- `BirthdayPhaseGuardianWin.form`

AppearancePhase constructor `0x00869260` creates windows of the two common
classes and one object each of the Face, Hair and Feature classes, and calls
slot 9 on all six. The Face (`0x00867E60`), Hair (`0x008684D0`) and Feature
(`0x00868190`) constructors create more common class windows and call slot 9
on them. The common constructors are `0x00863970` (ListMenu) and `0x00863750`
(CollorPallet). Each stores its path argument at `+0x3E8`. Each name in this
table stands for `AppearancePhase<name>Win.form`.

| Built by | AppearanceCommonListMenu | AppearanceCommonCollorPallet |
| --- | --- | --- |
| AppearancePhase | Size, Voice | SkinColor |
| Face | FaceType, FaceEyebro, FaceEye, FacePupil, FaceNose, FaceMouth, FaceCont | FacePColor |
| Hair | HairStyle, HairVa | HairColor, HairMColor |
| Feature | Feature | FColor, FTColor |

These other phase classes load `BootupMenu.form` in their constructors. The
main phase result covers that form through RacePhase only, and their show and
attach chains were not read for it.

| Class | Constructor | Loader call |
| --- | --- | --- |
| ClassIdPhase | `0x0085F7D0` | `0x0085F841` |
| ClassTypePhase | `0x0085FA00` | `0x0085FA71` |
| LocationPhase | `0x0085FED0` | `0x0085FF62` |
| TemplatePhase | `0x00862D30` | `0x00862DBF` |
| TribePhase | `0x00862F20` | `0x00862FAF` |

These other objects load a form of their own:

| Class | Constructor | Built by | Form |
| --- | --- | --- | --- |
| WorldSelectionStartHelp, loads in slot 9 `0x00863480` | `0x00863390` | WorldSelection `0x00863500` | `HelpWorldSelect.form` |
| SaveSelectionLoader | `0x00862900` | BirthdayPhase `0x00864A70` | `CharacterSave.form` |
| NameSelectionLoader | `0x00860650` | NamePhase `0x00865E00` | `NameSelection.form` |
| DecisionPhaseSubForm | `0x0085FC00` | DecisionPhase slot 4 `0x0086BC70` | `Decision.form` |
| TribeStatus | `0x00863190` | BootupManager `0x006B3210` | `TribeStatus.form` |

DecisionPhase constructor `0x0085FD30` itself loads
`\system\bootup\BootupDialog_Btn1Btn2.form`.

UNKNOWN: how any window in this section is shown and attached. These tables
come from the traced constructors and from `E8` and `E9` callers of
`0x006A52D0`. Other ways of loading a form were not exhausted.

## Initial list index call

STATIC. For list index 0, `0x0086D072..0x0086D07D` calls slot `+0x38`,
`0x0091E3E0`, on the ListBoxItem input interface and not on the row Button.
The register that holds the receiver is set to item+`0xB4` at `0x0086CD60`
and is not written again before the call. Where that
[focus request](sqwt-button-focus-recipient.md) lands was not traced.

## Open items

- The open parts of the [desktop join](#desktop-join).
- The live hit result on a world row: geometry, clipping, hit flags, enabled
  state and the returned leaf.
- The [pick gates](sqwt-creation-menu-pointer.md#world-rows) in `0x00867670`
  decide whether a delivered Click picks.
- Retention of the current form, items host, logical parent chain and
  selected textual provider when the row's Template is requested.
- The current effective style at the fill write and the state after any
  earlier deferred style application. The enabled-row equality path is
  conditional. These conditions keep the [Button walk](#world-row-button-walk)
  INFERRED.

## Reproduction

1. Check the executable digest.
2. Row argument: disassemble `0x0086CAFA..0x0086CD71` and decompile
   `0x0086E0F0`, `0x0086E710`, `0x0088AB00`, `0x00571520`, `0x00935380`,
   `0x00938BA0`, `0x0092D060`, `0x00939800`, `0x0091D320`, `0x00867670`,
   `0x006A9F90`, `0x0093C750`, `0x0091E090` and `0x0093A4F0`.
3. Button walk: decompile `0x009381D0`, `0x00938140`, `0x00926F10`,
   `0x00926DA0`, `0x00937A70`, `0x00936DF0`, `0x009313C0`, `0x0091E180`,
   `0x0099AF80`, `0x0096E4D0`, `0x0096A610`, `0x00949330`, `0x004EC490`,
   `0x0094A270`, `0x00948EF0`, `0x0096A4C0`, `0x00946830`, `0x0094AD90`,
   `0x009500C0`, `0x0097EBA0`, `0x0091E1C0`, `0x0091D210` and `0x0097ECE0`.
   Disassemble `0x0086CE67..0x0086CE81`, `0x0086CFA0..0x0086D07F`,
   `0x00930962..0x00930983` and `0x0098400D..0x00984060`. Read
   `0x0104BDBC`, `0x0104BDE4`, `0x012E0BC8` and the Button primary table.
   Decode the four WorldSelection carriers and `bootup.style`.
   For the lookup, read `0x0086A1BF..0x0086A1EF`,
   `0x0086CB2E..0x0086CB72`, `0x00948EF0..0x00948FE6`,
   `0x009480E0..0x00948343`, `0x0094B9DA..0x0094BA15`,
   `0x0094A330..0x0094A651`, `0x009465B0..0x00946699`,
   `0x00983290..0x009835BC`, `0x00930E90..0x00930F1D`,
   `0x009330D0..0x00933116` and the wrapper and generator cells cited
   above. For the attachment, check `0x0094E8E0..0x0094E99D` and
   `0x00946895..0x009468BB` before the linked Template setter.
4. Desktop join: decompile `0x006A52D0`, `0x0096BA70`, `0x0096A7A0`,
   `0x0090FD10`, `0x00981050`, `0x0096A580`, `0x0094AD90`, `0x006A5000`,
   `0x008D5BF0`, `0x006A4D60`, `0x0096DE30`, `0x00925AA0`, `0x0091A270`,
   `0x00940B30`, `0x0093FE00`, `0x0093FAF0`, `0x00923100` and `0x0091AF80`.
   Disassemble the factory arms around the five command calls and
   `0x006B05F1..0x006B0692` and `0x006B11F0..0x006B121F`. Read table
   `0x006B25EC` and class slots 9 and 10. Decode the `.form` roots.
5. Other windows: decompile `0x00864A70`, `0x008D7A40`, `0x008D7B30`,
   `0x008D7C30`, `0x00869260`, `0x00867E60`, `0x008684D0`, `0x00868190`,
   `0x00863970`, `0x00863750`, `0x0085E6B0`, `0x0085E5C0`, `0x0085EF10`,
   `0x0085F0B0`, `0x0085EFB0`, `0x00863500`, `0x00863390`, `0x00863480`,
   `0x00862900`, `0x00860650`, `0x00865E00`, `0x0085FC00`, `0x0086BC70`,
   `0x00863190`, `0x006B3210`, `0x0085F7D0`, `0x0085FA00`, `0x0085FED0`,
   `0x00862D30` and `0x00862F20`. Disassemble `0x0085FD40..0x0085FDB3`. Read
   the three entries at `0x012D1938` and slots 9 and 10 of the class tables.
   Scan for `E8` and `E9` targets of `0x006A52D0` and `0x008D7A40`.
