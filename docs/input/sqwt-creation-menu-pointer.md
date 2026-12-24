# Character creation menu pointer route

This page traces which form the character creation menu phases load, how
those phases and the world rows subscribe to pointer events, and what a pick
does. It continues
[Character creation forms](sqwt-pointer-route.md#character-creation-forms).
No client ran.

## Input and method

The input is retail `ffxivgame.exe` 1.23b `2012.09.19.0001`, `15996808`
bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs. The `ghidra` CLI on Ghidra 12.1.4 supplied
decompilation, disassembly and cross references. Capstone 5.0.7 over file
backed PE sections read the descriptor initializers and the world row fill.
Byte scans of the file found string literals, dword references and `E8` and
`E9` targets. Class tables come from `config/ffxivgame.vtable_slots.jsonl`
(RVA plus base). Installed form names come from a directory listing of an
installed client whose `game.ver` reads `2012.09.19.0001`.

Tiers are STATIC (read from instructions or data), MEASURED (a byte scan or
an installed client file listing), INFERRED (a stated join) and UNKNOWN.

The phase classes are in namespace
`Application::Main::Menu::Bootup::CharacterCreation`.

## Desktop join

The handlers below are STATIC. The
[standard WorldSelection completion](sqwt-creation-pointer-joins.md#standard-worldselection-completion)
connects its ordinary asynchronous loader to Show and row fill. The
[ordinary world-row pointer source](sqwt-creation-pointer-joins.md#ordinary-world-row-pointer-source)
joins a conditional physical hit and both preview events to the row
Click. Actual hit and pick admission remain INFERRED. The
[shared main phase path](sqwt-creation-pointer-joins.md#main-phase-windows)
describes the broader window calls. The [standard DecisionPhase confirmation and summary](#standard-decisionphase-confirmation-and-summary)
share the conditional Show helpers. The show and attach chains for the remaining
[other creation windows](sqwt-creation-pointer-joins.md#windows-outside-the-main-phase-result)
remain open, as do the chains from their elements up to their Windows.

## Menu phase forms

STATIC. Each of these constructors calls the base constructor `0x0085F620`,
which stores its last two arguments at phase `+0x370` and `+0x374`. Each
pushes the literal `\system\bootup\BootupMenu.form`. The factory call site is
the only `E8` or `E9` that targets the constructor.

| Phase | Constructor | Factory call | `+0x370` / `+0x374` | `+0x2D0` / `+0x2D4` stored by the constructor |
| --- | --- | --- | --- | --- |
| RacePhase | `0x00860760` | `0x006AF9DE` | `0x05` / `0x0D` | 5 / 1 |
| TribePhase | `0x00862F20` | `0x006AFA8C` | `0x0C` / `0x0E` | 4 / 2 |
| TemplatePhase | `0x00862D30` | `0x006AFB2D` | `0x0D` / `0x0F` | 4 / 2 |
| ClassTypePhase | `0x0085FA00` | `0x006AFCBE` | `0x0F` / `0x12` | not stored / 2 |
| ClassIdPhase | `0x0085F7D0` | `0x006AFD47` | `0x11` / `0x13` | not stored / 2 |
| LocationPhase | `0x0085FED0` | `0x006AFF35` | `0x15` / `0x17` | 3 / 2 |

STATIC. `0x008D6170` writes through the
[Visibility setter](../resource/sqwt-tab-scroll-text-parts.md) `0x0093C2A0`.
With a nonzero `+0x2D0` it gives value 2 to the bound MenuBig elements below
that count and 0 to the rest of nine. In the same branch it treats five
MenuSmall Buttons the same way against `+0x2D4`. With a zero `+0x2D0` it
writes no Visibility. [Menu open names](#menu-open-names) gives what runs
before either branch. TribePhase routine `0x00863050` replaces `+0x2D0`
with the dword `+0xD8` of the record that `0x006A9880` returns before it
calls `0x008D6170`.

STATIC. `0x00865340`, slot 8 of the base phase table `0x0104C024`, queues
[BootupCommand](#pick-effects) `0x1E` when its event name is
`BootupMenu.Finished`, with `+0x374` as the first payload dword. For
`BootupMenu.MenuClose_Small_Slow_Completed` it queues `0x1E` with `+0x370`
when the close type at `+0x378` is 1, and with 5 when the type is 2. The
Finished arm can also queue command `0x22`. The
[standard TribePhase small Buttons](#standard-tribephase-small-buttons)
show two admitted destination paths.

MEASURED. A scan of the executable for ASCII and UTF-16LE text finds
`BootupMenu.form` 9 times in ASCII. It finds no `RacePhase.form`,
`TribePhase.form`, `TemplatePhase.form`, `ClassPhase.form`,
`LocationPhase.form`, `DecisionPhase.form`, `MenuBigButton.form` or
`SkillPhase.form` in either encoding. An installed client holds all of those
under `client/sqwt/system/bootup/charactercreation/` except
`TribePhase.form`.

STATIC. The format string `\system\bootup\%s` at `0x0105650C` composes a form
path at run time. Its only reference, by cross reference and by dword scan,
is in `0x0088D860`. That routine replaces a signed argument of 6 or more with
0, without testing for a negative one, and takes the name from the 8 byte
entries at `0x010565A4`. Entries 0 to 5 all name `BootupDialog_*.form` or
`BootupAlertDialog_*.form` files.

INFERRED: retail 1.23b does not load the installed RacePhase, TemplatePhase,
ClassPhase and LocationPhase forms. Unproved link: no path composed at run
time or read from data names them. The composed path above does not, and
other ways of building a path were not exhausted.

## Standard RacePhase carrier and captions

STATIC. The RacePhase constructor `0x00860760` loads the
`\system\bootup\BootupMenu.form` literal at `0x0104B70C` through
`0x008607E5 -> 0x006A52D0`. It stores five large and one small entry
at `0x008607B0..0x008607C3`. Its initialization cell `0x0104C294`
selects `0x00860880`, which calls the shared initializer `0x008D6610`
at `0x00860889` before assigning the large Button captions.

The switch at `0x0086089E..0x008608A3`, with table `0x0086093C`,
selects the following calls to `0x006A4400`. That writer requests
Button Content through the [plain reference path](#standard-tribephase-row-captions).
The [menu subscriptions](#menu-subscriptions) assign the listed tags.
The [English caption values](https://github.com/XIVLegacy/xivl-client-data/blob/e0d0530107ddf0603319355a8d2f131acc8138d5/docs/boot-select-and-error-rows.md#status-block-rows)
identify these rows as Hyur, Elezen, Lalafell, Miqo'te and Roegadyn.

| Large Button | Phase pointer | Tag | Text row | Caption call |
| --- | --- | ---: | ---: | --- |
| `Button_MenuBig_1` | `+0x260` | 0 | 100601 | `0x008608B8` |
| `Button_MenuBig_2` | `+0x264` | 1 | 100602 | `0x008608CD` |
| `Button_MenuBig_3` | `+0x268` | 2 | 100603 | `0x008608E2` |
| `Button_MenuBig_4` | `+0x26C` | 3 | 100604 | `0x008608F7` |
| `Button_MenuBig_5` | `+0x270` | 4 | 100605 | `0x0086090C` |

STATIC. The loop tests each bound Label at phase `+0x23C + 4 * index`
at `0x00860890..0x00860898`. Indices five and above request Visibility
0 at `0x0086091A..0x00860924`. After-Show cell `0x0104C29C` selects
`0x00860950`, which calls the shared opener at `0x00860954`. For the
constructor's count five, that opener requests Visibility 2 for the
first five bound large Labels, Buttons and not-selected Borders, and 0
for the rest. The [standard carrier](sqwt-creation-pointer-joins.md#standard-tribephase-carrier)
has eight large rows. Its sixth through eighth rows therefore receive
the collapsed requests, and the ninth native lookup has no installed peer.

STATIC. At the end of shared initialization, virtual `+0x30` at
`0x008D6DF2` reaches Race cell `0x0104C2B4 -> 0x008D5C10`.
The [shared small Button writer](#standard-tribephase-small-buttons)
assigns `@100208` to regular `Button_MenuSmall_1` and `@100274` to
regular `Button_MenuSmall_2`. The first receives tag -1. Count one keeps
the second inactive. Shared initialization requests Visibility 1 for
the first disabled alternative at `0x008D6C65..0x008D6C6E` and 0 for
the out-of-count regular and disabled alternatives. The opener requests
Visibility 2 and derived IsVisible 1 for the first regular small Button,
then Visibility 0 and IsVisible 0 for the remaining regular slots.
The derived setter at `0x008D6294 -> 0x0093A3B0` is distinct from
IsEnabled. The admitted Race tag -1 pick stores close type 2 at
`0x00866920` and calls `0x008D5E70` with small index 0 at `0x0086696F`.

STATIC. After the opener, `0x0086095F -> 0x006A9BE0` reads the current
manager selector. Selector `0x19` skips the remaining title and Progress
requests. Ordinary Race selector `0x0C` reaches `0x006A9BF0` at
`0x0086097E`. The first matching pair at `0x012BF150` supplies title row
100302 from record `+0x04`. The call at `0x00860989` passes that row to
`0x008D6050`, using phase `+0x238`. Shared initialization binds that
pointer to `TextBlock_MenuTitle` at `0x008D67A0..0x008D67DB`.
`0x006A4760` formats `@%d` from `0x00FCFC94` and requests Text through
`0x006A47D6 -> 0x009556A0`, with mode 0 and notification 1.

MEASURED in the authenticated standard pair identified under the
[carrier](sqwt-creation-pointer-joins.md#standard-tribephase-carrier).
The first five large Buttons all select `Style_Sound` and
`SqwtStyle=menu_big_button`, with no Content or Template override.
The first regular small Button selects `Style_Sound`,
`SqwtStyle=menu_small_button` and `ControlTemplate_MenuSmallButton_Anime`.
The title uses `TBL_MenuTitle` under `Label_MenuTitle`. Neither title
element nor its ancestors declares Visibility or an opacity override.
The containing Grid declares Width 420 and Right alignment.
`Label_MenuTitle` starts at Canvas.Left 500 and Canvas.Top 80.
The selected `MenuOpen` moves Canvas.Left from 560 to 20 over one second.
The already identified `bootup.style` gives `TBL_MenuTitle` a null normal
Frame skin and white normal FontColor.

These are caption, visibility and animation requests on the selected
standard carrier. The selector guard, current form ownership, reference
resolution, effective enable, layout and clock remain conditions.
Initial focus, actual title bounds, physical input and the first visible
frame remain UNKNOWN. The existing [pick effects](#pick-effects) and
close completion contracts retain their own admission limits.

Reproduce with LLVM objdump 21.0.0 over
`0x00860760..0x008609F0`, `0x008D5C10..0x008D5C43`,
`0x008D6170..0x008D62A8` and `0x008D6610..0x008D6E10`.
Read the named table cells and `0x012BF150` from the file-backed PE.
Decode the standard form, template and style with
`xivl extract-resource --as sqwt` and inspect the selected named controls.

## Standard LocationPhase row captions and installed icon cells

STATIC. The LocationPhase constructor passes the
`\system\bootup\BootupMenu.form` literal at `0x0104B1B8` to the loader
at `0x0085FF62`. It stores three large and two small entries at
`0x0085FF75..0x0085FF88`. Initialization `0x00865C00` calls the common
form initializer `0x008D6610` before visiting the three large Buttons at
phase `+0x260 + 4 * index`. At `0x00865C30..0x00865C53`, it uses the
[town record](../resource/character-select-status-block.md#static-tables)
returned by `0x006A9A90(index)`. The call at `0x00865C45` gives that
Button and the record's dword `+0x04` to `0x006A4400`, which formats
`@%d` and requests Button Content at `0x006A4476 -> 0x009350A0`.
The three records at `0x012BEFBC` supply text rows `100621`, `100622`
and `100623` in Limsa Lominsa, Gridania and Ul'dah order. The separate
[Bootup background](../resource/character-select-status-block.md#bootup-background)
receives the city preview fades from `0x00860110`.

STATIC. After-Show cell `0x0104C204` selects `0x00860080`. It calls
the shared opener at `0x00860084` and then reads the retained manager
selector through `0x006A9BE0`. The title path skips selector `0x19`
at `0x00860096..0x00860099`. For the ordinary Location selector `0x16`,
`0x006A9BF0` scans the pairs at `0x012BF148` in ascending address order.
The first matching pair at `0x012BF190` supplies row `100308`. The later
pair at `0x012BF1A8` also has selector `0x16`. The call at `0x008600B9`
requests `@100308` through `0x008D6050` on the retained
`TextBlock_MenuTitle` at phase `+0x238`.

STATIC. Footer caption cell `0x0104C21C` selects the
[shared small Button writer](#standard-tribephase-small-buttons).
It requests Previous (`@100208`) for `Button_MenuSmall_1`, tag -1,
and Exit (`@100274`) for `Button_MenuSmall_2`, tag -2. When the pick
passes the phase input guard, Previous passes small index 0 at
`0x00865D6F` and Exit passes small index 1 at `0x00865DAB` to the
close helper `0x008D5E70` at `0x00865DB3`. These select the respective
slow close slots. First painted text and physical input timing remain
UNKNOWN.

MEASURED. In the standard installed `system/bootup/BootupMenu.form`,
`Label_menu` selects `ControlTemplate_Label_Menu` from `BootupMenu.tpl`.
The first three Buttons in that template (`Button_MenuBig_1` through
`Button_MenuBig_3`, lines 102, 111 and 120) use `menu_big_button`.
The selected style's only part is Frame (`bootup.style` lines 125 to 136,
pinned in [Appearance footer opening](#standard-appearancephase-footer-opening)).
The template declares no IconControl.

MEASURED. The installed `system/bootup/charactercreation/LocationPhase.form`
has a different subtree. Its three `Button_Location_1` through
`Button_Location_3` controls (lines 22 to 24) share
`ControlTemplate_LocationButton` in the adjacent `LocationPhase.tpl`.
Each has the same 64 by 64 `IconControl_LocationIcon`, with one declared
IconData of ID 0 (template lines 10 to 12). The
[generic numeric icon route](../resource/sqwt-icon-control-textures.md#observed-numeric-input-and-resource-resolution)
maps 0 to `0x1C590000`. The installed `data/1C/59/00/00.DAT` is a
10944-byte GTEX with SHA-256
`cca17192728876b95650497ed4e98dada34e223b0aeb37781d8af14f49d7abce`.

INFERRED. The traced phase uses town text on the shared menu and the
separate background for city previews. The standalone template's one
shared literal icon ID supplies no per-city mapping. Any separate
load of that standalone form and the shared menu's final attachment
remain UNKNOWN.

Verify the constructor, initialization and caption helper with LLVM
objdump 21.0.0 over `0x0085FED0..0x0085FF88`,
`0x00865C00..0x00865C58` and `0x006A4400..0x006A4480`. Read
`0x012BEFBC` as three file-backed records of size `0x14` and decode
the four standard SQEX form and template carriers with the basename
Blowfish reader in `xivl-tools:tools/research/census_sqwt.py`.

| Installed carrier under `client/sqwt/system/bootup` | Bytes | SHA-256 |
| --- | ---: | --- |
| `BootupMenu.form` | 994 | `03a7ed41fd94e9f2477e7110214d04dfcbecdba20dc2e65808e11896371a4cf8` |
| `BootupMenu.tpl` | 31789 | `9b0c107a80592f34ce282b7001798c05a98ea1d98cf77015339a860f77516777` |
| `charactercreation/LocationPhase.form` | 2328 | `8bb4e1e57c73e2fd9d7fe3ad5e2c9109d99f41e09f2c3d453e6554b91b5d8c93` |
| `charactercreation/LocationPhase.tpl` | 1068 | `302d4005efbdba3915bcf9937a0b4125d60339c7c2a9132aaabf5e48d17e2f20` |

## Standard TribePhase row captions

STATIC. In the [standard TribePhase opening](sqwt-creation-pointer-joins.md#standard-tribephase-carrier),
`0x006A9FD0` reads BootupManager `+0x1C8` as the race key. At
`0x006A9888..0x006A98B4`, the race lookup compares that key with the
first dword of the five `0xDC`-byte records at `0x012BE6A0` and
returns their first record on a miss. `0x00863076..0x0086307C` copies
the selected record's dword `+0xD8` to the phase's `+0x2D0` count.
The opening visits zero-based indices 0 through 8. A bound Label
below the count selects a row record and receives a Visibility 2
request. A bound Label at or above the count receives 0
(`0x0086308A..0x008630D9`). The standard template supplies eight
large pairs.

STATIC. `0x006A99C0` searches fifteen `0x2C`-byte records at
`0x012BEAF0` by the original race key at record `+0x10` and the
within-race row index at `+0x18`. The comparisons are at
`0x006A99D0..0x006A99DE`. A miss returns the first tribe record at
`0x006A99EE`. The race-count fallback and the tribe-row fallback
are independent. The five matched cases read as follows from the
file-backed PE section, with the displayed order set by `+0x18`.

| Race key | `+0xD8` count | Tribe key `+0x04` in menu order | Caption row `+0x20` in menu order |
| ---: | ---: | --- | --- |
| 0 | 3 | 1, 2, 3 | 100606, 100607, 100608 |
| 1 | 4 | 4, 5, 6, 7 | 100609, 100610, 100611, 100612 |
| 2 | 4 | 8, 9, 10, 11 | 100613, 100614, 100615, 100616 |
| 3 | 2 | 12, 13 | 100617, 100618 |
| 4 | 2 | 14, 15 | 100619, 100620 |

STATIC. The opener uses record `+0x20` and the Button at phase
`+0x260 + 4 * index` for `0x006A4400` at `0x008630A4..0x008630AE`.
The Button name format at `0x010628FC` is `Button_MenuBig_%d`.
`0x008D687B..0x008D68DF` binds one-based names into that Button
array. The adjacent Visibility request targets the Label array at
phase `+0x23C + 4 * index`. The caption writer formats `@%d`
from `0x00FCFC70` and sends the resulting string to Button Content
through `0x009350A0` at `0x006A4476`, with mode 0 and notify 1.

MEASURED. `Button_MenuBig_1` through `Button_MenuBig_8` at template
lines 102 to 165 select `Style_Sound` and `SqwtStyle=menu_big_button`.
They declare no Content or Template override. The selected skin in
`client/sqwt/system/bootup/bootup.style` likewise declares neither.
The style carrier SHA-256 is
`ce35e150d45eb7d2ce3a49314dd4f0b38ddabd10c917b8e6562693813eea5ba3`.

STATIC. The [generated ContentLabel path](../resource/sqwt-timer-label.md#generated-contentlabel)
can allocate the caption peer through `0x00935A1B..0x00935A93`
for a changed string Content request with a null existing payload.
The callback passes the retained text to `0x00935200` at
`0x00935ACE`. The peer's Text descriptor `0x01358F70` comes from
initializer `0x00F222A0..0x00F222B9`. Its holder is peer `+0x33C`,
with preprocessing enabled by constructor and descriptor
(`0x00935514..0x00935556`, `0x00944C47..0x00944C5F`). Writer
`0x00935281 -> 0x009322D0` passes the caption reference to
`0x00916310` at `0x00932306` when that holder's `0x40` bit is set.
The pending case marks holder `+4` bit `0x10` at `0x00932315`.
Under the [plain reference conditions](../resource/sqwt-plain-text-reference-lookup.md#conditional-reference-admission),
the default sheet is `xtx/_text_ui`, definition `0x0B450082`, using
the current language field. Its installed English block
`0x0B4502BB/BC/BD` has all fifteen caption keys enabled with one
nonempty plain string frame each. The
[English caption values](https://github.com/XIVLegacy/xivl-client-data/blob/e0d0530107ddf0603319355a8d2f131acc8138d5/docs/boot-select-and-error-rows.md#status-block-rows)
are already documented. With admitted Content attachment through the
Button's [default presenter](../resource/sqwt-timer-label.md#presenting-the-child),
the generated peer can display the completed reference. INFERRED for
the retained installed composition and rendering.

STATIC. The manager constructor zeros the race and tribe indices at
`0x006B36D5` and `0x006B36E9`. The previous phase's race preview
queues selector 2 at `0x008609AC..0x008609B5`. Tribe preview queues
selector 3 with its nonnegative row tag at `0x0086313C..0x00863145`.
The command-7 table cell `0x006B2604 -> 0x006B0BB1` passes the
selector and tag at `0x006B0BB4..0x006B0BC0`. An admitted actor
selection stores the tag in manager `+0x1C0 + 4 * selector`
at `0x006AAB6B`. Caption population reads the already stored race
key. The row loop reads neither manager `+0x1CC` nor the current
Sqwt anchor. Effective row visibility, current selected actor,
initial visual focus and caption completion remain separate gates.

To reproduce, compare the two record tables' selected dwords and the
caption format in the identified PE. Follow `0x00863050`, `0x006A4400`,
`0x00935200` and `0x009322D0` with `ghidra disasm`. Compare the named
standard Buttons after SQEX decode and confirm the fifteen keys against
the installed English block's enable ranges and row offsets.

### Standard TribePhase small Buttons

MEASURED. The two regular small Buttons at installed BootupMenu template
lines 333 and 337 each select `Style_Sound` and `menu_small_button`.
Their local Content is absent. The two separate disabled variants
declare Collapsed. See the [standard carrier identity](sqwt-creation-pointer-joins.md#standard-tribephase-carrier).

STATIC. The shared initializer `0x008D6610` binds regular small slots
from the array beginning at phase `+0x2A8` (`0x008D6AF6`). With the
two standard slots admitted, it gives them tags -1 and -2 through the
[menu subscriptions](#menu-subscriptions). After the loop it calls phase
virtual `+0x30` at `0x008D6DF2`. TribePhase cell `0x0104C3D4` selects
`0x008D5C10`. In the first two regular slots, it requests Button Content
through `0x006A4400` at `0x008D5C23` and `0x008D5C3A`. The literals
at `0x008D5C1D` and `0x008D5C32` supply rows 100208 and 100274,
respectively. Successful retained [text reference presentation](#standard-tribephase-row-captions)
is INFERRED for the standard rows.

#### Previous and Exit close

STATIC. Previous writes close type 1 at `0x008672F4` and calls
`0x008D5E70` with small index 0 at `0x00867373`. Exit writes type 2
at `0x0086738C` and calls the same helper with small index 1 at
`0x008673E0`. Both pass -1 in the large index lane. The helper sets
the phase input guard `+0x218` at `0x008D5EA0` before its first command.
It requests `MenuClose_Title` for `Label_MenuTitle` (lookup
`0x008D6749..0x008D6784`, send at `0x008D5EC9`),
`MenuClose_Fast` for the bound large rows (`0x008D5F1C..0x008D5F61`),
and `MenuClose_Small_Slow` for the selected regular small Button
(`0x008D5FF4..0x008D601C`). The remaining regular small Button and
its bound disabled alternative are sent `MenuClose_Small_Fast` at
`0x008D6008` and `0x008D601C`. The two small command literals are at
`0x010629A8` and `0x010629C0`. The pick returns after sending the
close commands. The phase still holds the loaded Window.

MEASURED. `BootupMenu.tpl` lines 248 to 262 select the regular small
Button's slow Storyboard. Its `Canvas.Left` moves to 500 over 1.4 seconds
after a 0.2-second BeginTime. With From omitted, the native
[DoubleAnimation setup](../resource/sqwt-double-animation-clock.md#setup-current-value-and-repeated-begin)
reads the current property. `VisualOpacity` runs from 1 to 0 over
1.4 seconds after a 0.4-second BeginTime. The same trigger requests local
hit and enable false at zero key time, disables `Grid_base` with a Setter
and requests StopStoryboard for `LostAnim_S`. Lines 264 to 272 give the
fast Storyboard a 0.6-second move from 100 to 500 after the row's
`StringData.Value0` and omit a CompletedCommand. The title move is at
lines 193 to 196. The large-row fast trigger is at lines 69 to 77.

INFERRED for admitted default clocks. The slow Storyboard takes the
[largest prepared child span](../resource/target-bar-enmity.md#conditional-loopanime-group-clock)
through `0x009CAB40`. The finite child setup at
`0x009AD169..0x009AD1E0` includes BeginTime and Duration. The longest
declared child is the fade, giving a nominal group span of 1.8 seconds.
The [timer epoch](../resource/sqwt-double-animation-clock.md#clock-source-units-and-epoch)
begins at the first admitted dispatcher visit.

MEASURED. Line 250 names `BootupMenu.MenuClose_Small_Slow_Completed`
without a separate CompletedCommandTarget or parameter. STATIC. The
markup loader seeds the [completion target](../resource/sqwt-keyframe-target-binding.md#observed-page-storyboard-completion-target)
from the terminal markup owner at `0x00949D5C..0x00949D87`. For this
ControlTemplate the candidate is the same regular Button. On group
completion `0x009AD450` calls the Storyboard hook `0x009A6490`, which
uses the stored command and target at `0x009A649D..0x009A64C9`.
The [RoutedCommand path](../resource/sqwt-command-parameter-consumer.md#executed-event-delivery)
raises Executed when the preview is unhandled.

STATIC. Form completion `0x006A505A..0x006A5075` subscribes the retained
Window to Executed descriptor `0x01358738` using phase `+0x38`.
The delegate constructed at `0x006A526C..0x006A5283` calls `0x006A4D30`,
which extracts the command name and calls phase virtual `+0x20` at
`0x006A4D4A`. TribePhase cell `0x0104C3C4` selects `0x00865340`.
The matching name at `0x0104B000` takes `0x00865401..0x00865417`
to request Hide on the old Window through `0x006A4DB0 -> 0x0096DE70`.
The native [Window Hide](../resource/sqwt-anime-property.md#show-and-hide-routines)
has its own visibility and cancellation gates. Close type 1 or 2 then
selects the `0x1E` enqueue at `0x0086544D` or `0x00865483`.
TribePhase cells `0x0104C3EC` and `0x0104C3F0` return 1 from
`0x008D5D20` or 2 from `0x008D5D30`.

| Regular Button | Close type | Two payload dwords | Next retained phase |
| --- | ---: | --- | --- |
| `Button_MenuSmall_1` | 1 | `0x0C, 1` | RacePhase |
| `Button_MenuSmall_2` | 2 | `5, 2` | CharacterSelectionPhase |

The Bootup command dispatch at `0x006B0692` indexes the table by command
minus one. Cell `0x006B2660` selects `0x006B145A`, whose call
`0x006B1469` sends the two payload dwords to `0x006AF200`. That function's
phase table at `0x006AF24E` also indexes by phase minus one. Cell
`0x006B00C4 -> 0x006AF966` reuses the RacePhase at manager `+0x1C5C`
or constructs it via `0x006AF9DE -> 0x00860760`. It queues Show
command `0x18` at `0x006AFA16`. Cell `0x006B00A8 -> 0x006AF587`
reuses the CharacterSelectionPhase or constructs it via
`0x006AF76E -> 0x0088B070`, which supplies its class table. For
selector 5 its retained pointer is also addressed as
manager `+0x1C2C + 4 * 5`. It queues `0x18` at `0x006AF7AC`.

INFERRED for a currently shown and effectively enabled standard recipient.
After the admitted Click, the old attachment owns the closing animations
and its phase guard rejects another pick or preview. The destination
advances on the selected slow Storyboard's delivered completion. Exact
clock rounding, first and last painted frames, interruption of an in-flight
close and the manager's first subsequent command drain remain UNKNOWN.

To reproduce, decode the [standard pair](sqwt-creation-pointer-joins.md#standard-tribephase-carrier)
and inspect the named trigger ranges. Read the command strings and phase
cells from the executable in [Input and method](#input-and-method). Use LLVM
objdump 21.0.0 to disassemble
`0x008672C0..0x008673EC`, `0x008D5E70..0x008D6046`,
`0x009CAB40..0x009CABFE`, `0x006A4D30..0x006A4D50`,
`0x006A505A..0x006A5077`, `0x006A526C..0x006A5288` and
`0x00865401..0x00865497`.

## Standard TemplatePhase footer close

STATIC. The [standard TemplatePhase carrier](sqwt-creation-pointer-joins.md#standard-templatephase-carrier-and-captions)
retains both regular footer Buttons. `0x00867040` checks phase guard
`+0x218` before handling either tag. Previous tag -1 stores close type 1
at `0x00867083` and passes small index 0 from `0x008670F6` to
`0x008D5E70` at `0x008670FC`. Exit tag -2 stores type 2 at `0x00867116`
and passes index 1 from `0x00867162` at `0x0086716A`. The shared
[footer close loop](#previous-and-exit-close) compares that
index at `0x008D5F90`. The regular Button at that slot takes the slow
Storyboard and owns its completion.

TemplatePhase table cell `0x0104C35C` selects shared completion
`0x00865340`. The matching completion requests Hide at `0x00865417`
and queues `0x1E` at `0x0086544D` for type 1 or `0x00865483` for type 2.
Cells `0x0104C384` and `0x0104C388` select `0x008D5D20` and
`0x008D5D30`, which return 1 and 2 for the second payload dword.
The constructor passes selectors `0x0D` and `0x0F` at
`0x00862D5E..0x00862D63`. The base initializer stores the first selector
in `+0x370` at `0x0085F670`. Type 1 reads it at `0x00865430`. Type 2
uses selector 5 at `0x0086547B`.

| Regular Button | Close type | Two payload dwords | Next retained phase |
| --- | ---: | --- | --- |
| `Button_MenuSmall_1` | 1 | `0x0D, 1` | TribePhase |
| `Button_MenuSmall_2` | 2 | `5, 2` | CharacterSelectionPhase |

The first payload dword reaches the same manager dispatch as the Tribe
close. Cell `0x006B00C8` selects `0x006AFA24`, which reuses TribePhase
at manager `+0x1C60` or constructs it at `0x006AFA8C` through
`0x00862F20`. It queues Show `0x18` at `0x006AFAC4`. The roster
selector uses the same factory as for Tribe Exit.

The ordinary settled recipient is inferred from the shared attachment
and close contracts. The first and last painted samples and interruption
of an active close remain UNKNOWN. To reproduce, use LLVM objdump 21.0.0
on the identified executable at `0x00867040..0x00867178`,
`0x00862D30..0x00862D94`, `0x0085F620..0x0085F67C`,
`0x00865340..0x0086549F`, and `0x006AFA24..0x006AFADC`.
Resolve the phase and manager cells through the file-backed PE sections.

### Large-row forward close

STATIC. The [standard TemplatePhase carrier](sqwt-creation-pointer-joins.md#standard-templatephase-carrier-and-captions)
binds four large rows in `system/bootup/BootupMenu.form`. An admitted
large Button Click at `0x008D5D90` stores its tag `N-1` at phase
`+0x2D8` and calls `0x00867040`. After the selected template record
writes and the command `0x28` enqueue, `0x00867260` calls `0x008D62B0`.
The helper passes the two retained counts, the selected large tag and
small index -1 to `0x008D5E70` at `0x008D62C5`. The close guard at
phase `+0x218` is tested at `0x008D5E88` and set at `0x008D5EA0`,
before any close request. The Click and preview hooks read the same
guard at `0x008D5D90` and `0x008D5DC0`.

The helper sends `MenuClose_Title` to `Label_MenuTitle` at `0x008D5EC9`.
Its large-row loop prefers the bound Button at `+0x260` and falls back
to the corresponding Label (`0x008D5F1C..0x008D5F4D`). The selected
tag matches the loop index at `0x008D5F4F` and sends `MenuClose_Slow`
from literal `0x01062988` at `0x008D5F54..0x008D5F61`. The other
large rows receive `MenuClose_Fast` from literal `0x01062998`.
Small index -1 leaves every bound small row on the fast branch
(`0x008D5F90`, `0x008D5FFF..0x008D601C`).

MEASURED. In the authenticated [standard carrier pair](sqwt-creation-pointer-joins.md#standard-tribephase-carrier),
`Label_MenuBig_1` through `Label_MenuBig_4` select
`ControlTemplate_Label_Anime` in `BootupMenu.tpl` at lines 98, 107,
116 and 125. The `MenuClose_Slow` trigger at lines 52-68 belongs to
that Label template. Its Storyboard declares `BootupMenu.Finished`
at line 54 and omits a CompletedCommandTarget and parameter. The
`Canvas.Left` animation samples its current From value, moves to 500,
and uses SpeedUp and SlowDown with strength 0.5. It has a 0.2-second
BeginTime and 1.4-second Duration. `VisualOpacity` moves from 1 to 0
with a 0.4-second BeginTime and 1.4-second Duration. The trigger also
requests local IsHitTestVisible and IsEnabled false at zero key time,
plays sound 21, sets `Grid_base.IsEnabled` false and stops `LostAnim`.
The title and fast row Storyboards declare no completion command
(lines 69-81, 193-199 and 264-275). The footer slow command at line
250 belongs to a separate path.

INFERRED for the retained Button-to-Label route and ordinary clocks.
The [template attachment](../resource/sqwt-keyframe-target-binding.md#bootupmenu-pointer-and-anchor-trigger-delivery)
joins the selected Button to its row Label. The trigger can receive the
named command through that ancestry when routing admits it. The
[group span and timer](#previous-and-exit-close) take the longest
prepared child span, nominally 1.8 seconds here. The interval is from
the admitted clock epoch. It does not establish an observed wall time
or a particular presented terminal frame.

STATIC. The [completion loader](../resource/sqwt-keyframe-target-binding.md#observed-page-storyboard-completion-target)
seeds the target from the terminal markup owner at
`0x00949D5C..0x00949D87`. For this selected template the owner is the
row Label. `0x009AD450` disables the timer and clears the active byte
at `0x009AD471` before the virtual hook call at `0x009AD478`.
`0x009A6490` reads the command, target and parameter holders at
`+0x158`, `+0x160` and `+0x168`, and invokes the command at `0x009A64C9`.
On the admitted explicit-target route, Executed rises from the Label
to the same retained Window. The [Window subscription](#previous-and-exit-close)
calls `0x006A4D30`, which extracts the command name and invokes
TemplatePhase cell `0x0104C35C -> 0x00865340` at `0x006A4D4A`.

The first comparison at `0x0086534B..0x00865359` matches
`BootupMenu.Finished` from `0x0104AFEC`. The match requests Hide
at `0x00865361` and queues `0x1E` at `0x0086538C`. Its payload holds
the forward selector from phase `+0x374` and the value returned by
virtual `+0x44`. TemplatePhase's base constructor stores selector
`0x0F` at `0x0085F676`. Cell `0x0104C380 -> 0x00862E70` reads
phase `+0x394`, initialized to zero at `0x00862D94`. For the fresh
phase with that value retained, the payload is `(0x0F, 0)`.
`0x006A9350(0x0F)` returns 5 through `0x006A938A`, so the extra
`0x22` branch is skipped at `0x008653A3..0x008653A6`.
The command dispatcher `0x006B2660 -> 0x006B145A` calls `0x006AF200`
at `0x006B1469`. Phase cell `0x006B00D0 -> 0x006AFB73` reuses
AppearancePhase at manager `+0x1C68` or constructs it through
`0x006AFBFA -> 0x00869260`. The constructor requests
`system/bootup/charactercreation/AppearancePhase.form` from literal
`0x0104A2A0` at `0x008692F7`. At `0x006AFC32` the factory queues Show
`0x18` with the phase, the second dword and both flag bytes zero.

STATIC limits. The input guard stops a second pick or preview during
close. The normal clock clears its running state at completion. The
phase matching arm receives the command name and has no tag, source,
active-close or generation comparison. It calls the Hide helper and
enqueues the next phase without testing a Hide result. The enqueue
helper appends at `0x006AE596..0x006AE5BE` without searching for a
matching earlier entry. A second admitted handler call would queue
the transition again (INFERRED). Delivery of an old or repeated
command, cancellation, another dispatch visit during reentry, and the
first painted Appearance frame remain UNKNOWN.

To reproduce, decode `BootupMenu.form` and `BootupMenu.tpl` by
basename and verify the carrier hashes linked above. Check the
template names, trigger and action properties against the cited
lines. Read PE strings and table cells from the file-backed sections,
and disassemble the close, completion and manager ranges with LLVM
objdump 21.0.0 on the executable in [Input and method](#input-and-method).

### Selected actor on Previous

STATIC. Let B be the BootupManager. The standard Tribe forward
completion at `0x0086536D..0x0086538C` queues selector `0x0E` with
second dword zero. Tribe's slot `+0x44` at `0x0104C3E8` selects
`0x008D5D10`, which returns zero. The Template factory queues
command `0x27` with mode 4 and flag zero at `0x006AFAE3`, then
command 7 for mode 4, slot 0 at `0x006AFAF3`.

On Template Previous, `0x006A9350(0x0D)` returns 3 and `0x006A93F0`
adds one. The Click branch queues `0x28` with mode 4, slot 0 and
byte 1, then command 7 with mode 4 and slot 0
(`0x0086707C..0x008670E5`). Command `0x28` reaches `0x006AA8A0`
at `0x006B18C3`, which skips slot 0 in its actor loop at
`0x006AA8E0..0x006AA8E4`. The completion payload `(0x0D, 1)`
enters the Tribe factory. It queues `0x27` with mode 3 and flag 1
at `0x006AFA34`, command 7 for mode 3 and the retained slot
`B+0x1CC` at `0x006AFA4D..0x006AFA56`, then Show with the second
dword 1 and both flag bytes zero at `0x006AFAB8..0x006AFAC4`.

Command `0x27` reaches the actor builder at `0x006B18B0`. Its
mode 4 arm for flag zero bypasses the fresh look builder for slot 0
(`0x006ADB8C` and the predicate at `0x006AC503..0x006AC55F`). It
moves the actor from mode 3 slot `B+0x1CC` into mode 4 slot 0 at
`0x006ADB9C..0x006ADBB5`. The mode 3 arm on return bypasses the
fresh look builder only for `B+0x1CC` under flag 1
(`0x006ADAAA` and `0x006AC4E5..0x006AC4F5`). That slot takes the
mode 4 slot 0 actor at `0x006ADAF1..0x006ADAF8`. Both transfers use
`0x006A9400`, which copies the same pointer into the new bank and
clears the source slot at `0x006A941C..0x006A9427`. An admitted,
populated actor keeps its appearance through the transfer.

The [fresh actor look builder](../resource/character-select-status-block.md#tribe-preview-look-source)
supplies the initial appearance and gear. The first painted actor
sample and timing relative to the phase Show remain UNKNOWN. To
reproduce, disassemble the cited ranges with LLVM objdump 21.0.0,
including `0x006ADAA0..0x006ADBF7`. Read the command dispatch at
`0x006B2684..0x006B2688`, the actor-bank table at `0x006A8F18`,
the mode predicate table at `0x006AC5F0`, and the builder table at
`0x006AE45C` from the identified executable.

## Standard ClassTypePhase rows

STATIC. Manager selector `0x11` reaches `0x006AFC40` through
`0x006B00D8`. The call at `0x006AFCBE` constructs ClassTypePhase.
Selector `0x0F`, the TemplatePhase forward destination, reaches the
AppearancePhase factory through `0x006B00D0 -> 0x006AFB73`. The
constructing arm calls `0x00869260` at `0x006AFBFA`. Appearance supplies
the ClassType forward selector `0x11` at `0x00869290`.

ClassType loads the standard `BootupMenu.form` at `0x0085FA71`. The
factory queues Show with both flag bytes zero at `0x006AFCF2`.
Cell `0x0104C11C` selects shared Show `0x008D5BF0`. The after-Show
cell `0x0104C10C` selects
`0x0085FB30`. It stores 4 large rows at `0x0085FB35` and walks the
bound Button lane at `phase+0x260` in ascending tag order 0 through 3
(`0x0085FB41..0x0085FB6C`). For each tag it calls `0x006A9700(tag, 0)`
at `0x0085FB50` and takes the record's dword `+0x10` at `0x0085FB55`.
`0x006A4400` at `0x0085FB5E` writes the plain `@%d` caption to the
bound Button. The lookup walks 18 records of stride `0x20` from
`0x012BE0D8`, comparing keys at record `+0x08` and `+0x0C` at
`0x006A9711..0x006A9718`.

| Row tag | First matching record | Caption row |
| ---: | ---: | ---: |
| 0 | `0x012BE0D8` | 100701 |
| 1 | `0x012BE178` | 100702 |
| 2 | `0x012BE1B8` | 100703 |
| 3 | `0x012BE218` | 100704 |

The call at `0x0085FB70` then runs the shared menu opener `0x008D6170`.
With the retained selector `0x11`, the lookup at `0x0085FB9A` reads title
row 100306 from `0x012BF178`. The title writer at `0x0085FBA5` uses
that row. The constructor supplies two small rows. Table cell `0x0104C124`
selects `0x008D5C10`, the [shared footer caption writer](#standard-tribephase-small-buttons),
which supplies `@100208` and `@100274` to the first and second Buttons.

For the admitted Previous tag -1, `0x0086572F` stores close type 1.
For Exit tag -2, `0x0086578A` stores type 2. Both use small index 1
at `0x00865777` and `0x008657D6` for `0x008D5E70` at `0x008657DE`.
The close loop compares that index with the zero-based small slot
at `0x008D5F90`. With both stock Buttons retained, this selects the
second small slot for the slow close and its completion in either
case. ClassTypePhase cell `0x0104C114` selects `0x00865340` for the
completion event. Type 1 queues selector `0x0F` for Appearance and
type 2 queues 5 for the roster.

The table and calls come from LLVM objdump 21.0.0 and file-backed PE
section reads of the identified executable. Actual hit admission,
first focus and painted samples remain UNKNOWN.

## Standard ClassIdPhase rows

STATIC. The [standard ClassIdPhase constructor](#menu-phase-forms) loads
`BootupMenu.form` at `0x0085F841`. The manager queues Show at
`0x006AFD7F`. Phase table cell `0x0104C0B4` selects shared Show
`0x008D5BF0`. The after-Show cell `0x0104C0A4` selects `0x0085F900`.
That routine calls `0x006A9FF0` at `0x0085F90C`, which reads manager
`+0x1D8`. It passes this key to `0x006A9790` at `0x0085F91C` to count
matching `+0x08` dwords in the [class table](#standard-classtypephase-rows).
It retains the result as the large row count at `0x0085F927`.

The loop at `0x0085F940..0x0085F968` visits that many bound Buttons
at phase `+0x260`, in ascending row tag order. It calls
`0x006A9700(key, tag)` at `0x0085F94D` and takes the returned `+0x18`
dword as the caption row. `0x0085F95B` sends the row and zero-based tag
to `0x006A44B0`, which formats `@%d/i%d` from `0x00FCFC74` and passes
the result to the Button at `0x006A4533`. The shared menu opener runs
at `0x0085F96D`.

The ordinary `0x12` factory preserves its selector through
`0x006AFD84..0x006AFD88`. The manager stores it in `+0x1C98` at
`0x006B0079`. If the after-Show read through `0x006A9BE0` still finds
`0x12`, the lookup at `0x0085F997` selects record `0x012BF180` and
the writer `0x008D6050` receives title row 100306 at `0x0085F9A2`.

Each pair below is a caption row and a class ID from the matching record.
The caption uses the row and its tag. The pick reads the ID byte at
record `+0x04` at `0x00865644` and stores it in the creation draft at
`+0x78` at `0x00865653` when that draft is present.

| Key | Count | Caption row / class ID, ordered by tag |
| ---: | ---: | --- |
| 0 | 5 | 100723 / 3, 100724 / 4, 100722 / 2, 100725 / 7, 100726 / 8 |
| 1 | 2 | 100728 / 22, 100727 / 23 |
| 2 | 3 | 100731 / 41, 100730 / 40, 100729 / 39 |
| 3 | 8 | 100732 / 29, 100733 / 30, 100734 / 31, 100735 / 32, 100736 / 33, 100737 / 34, 100738 / 35, 100739 / 36 |

The constructor sets two footer Buttons at `0x0085F854`.
The footer caption cell `0x0104C0BC` selects the
[shared writer](#standard-tribephase-small-buttons). For Previous,
`0x0086554D` passes small index 0 to `0x008D5E70` at `0x008655B7`.
For Exit, `0x0086558C` sets 1 and `0x008655B0` passes it to the same
helper. The [shared footer loop](#previous-and-exit-close) selects the
slow close by that index. Phase cell `0x0104C0AC` selects the shared
completion `0x00865340`, whose Previous uses the retained selector
`0x11` and whose Exit uses the roster selector 5.

For reproduction, use LLVM objdump 21.0.0 on the identified executable
at `0x0085F7D0..0x0085F862`, `0x0085F900..0x0085F9AB`,
`0x006A9700..0x006A981C`, `0x006A44B0..0x006A456F` and
`0x008654A0..0x0086566E`. Read the phase cells, format string and 18
records through the file-backed PE sections. The first painted title,
actual focus and physical hit admission remain UNKNOWN.

## Standard creation phase destinations

STATIC. The [phase command consumer](#previous-and-exit-close)
passes command `0x1E` to manager `0x006AF200`. The switch at `0x006AF24E`
indexes `0x006B0098` by selector minus one. Constructor calls in these arms
identify the destinations of the admitted completion paths below. The base
constructor stores Previous at `+0x370` and forward at `+0x374` through
`0x0085F670..0x0085F676`.

| Phase | Selector and switch arm | Constructor call and target | Previous selector | Forward selector |
| --- | --- | --- | --- | --- |
| AppearancePhase | `0x0F` -> `0x006AFB73` | `0x006AFBFA` -> `0x00869260` | `0x0E` TemplatePhase | `0x11` ClassTypePhase |
| ClassTypePhase | `0x11` -> `0x006AFC40` | `0x006AFCBE` -> `0x0085FA00` | `0x0F` AppearancePhase | `0x12` ClassIdPhase |
| ClassIdPhase | `0x12` -> `0x006AFD00` | `0x006AFD47` -> `0x0085F7D0` | `0x11` ClassTypePhase | `0x13` BirthdayPhase |
| BirthdayPhase | `0x13` -> `0x006AFD8D` | `0x006AFDB7` -> `0x00864A70` | `0x12` ClassIdPhase | `0x14` WorldSelection or `0x15` NamePhase |
| WorldSelection | `0x14` -> `0x006AFDFD` | `0x006AFE27` -> `0x00863500` | `0x13` BirthdayPhase | `0x15` NamePhase |
| NamePhase | `0x15` -> `0x006AFE6D` | `0x006AFE97` -> `0x00865E00` | `0x14` WorldSelection or `0x13` BirthdayPhase | `0x16` LocationPhase |
| LocationPhase | `0x16` -> `0x006AFF0B` | `0x006AFF35` -> `0x0085FED0` | `0x15` NamePhase | `0x17` DecisionPhase |

Selector `0x17` reaches `0x006AFF7B` and constructs DecisionPhase at
`0x006AFFA5 -> 0x0085FD30`. For ClassTypePhase and ClassIdPhase the
`+0x20` cells `0x0104C114` and `0x0104C0AC` select the shared completion
handler `0x00865340`. WorldSelection and LocationPhase wrap it through
`0x008674D0` and `0x00865DF0`. In that handler,
`BootupMenu.Finished` enqueues forward at `0x0086538C`.
`BootupMenu.MenuClose_Small_Slow_Completed` enqueues Previous for
close type 1 at `0x0086544D`. NamePhase instead handles its forward
completion at `0x008667CE` with retained tag -1 and otherwise calls
the shared handler at `0x008667DF`. Its direct branch at
`0x00866733` also passes `(0x16, 0)` to `0x006AF200`.

AppearancePhase tag -1 arms byte `+0x445` at `0x0085E8F6`. Its secondary
interface at phase `+0x1B8` has cell `0x0104C564 -> 0x00867AA0`.
That routine checks and clears the byte at `0x00867AAA..0x00867AC2`.
For tag -1 it writes selector `0x11` at phase `+0x3F8` at
`0x00867AE2` and calls the close helper with small slot 0 at `0x00867B19`.
The completion handler `0x00867D90` takes the nonzero selector from
that field and enqueues it at `0x00867DFF`. After Show,
`0x00863F12` initializes that field to zero. Previous tag -2 stores
close type 1 at `0x00867B3F` and selects small slot 1 at `0x00867BDA`.
With the after-Show value still zero, its completion falls through to the
shared handler at `0x00867E1C`.

BirthdayPhase stores a small-row count of three at `0x00864B6B`.
Tag -1 checks `0x00864CF0` and queues a confirmation with callback
`0x0085F5C0` at
`0x008688E2` when that check returns nonzero. On a nonzero callback
result the close helper selects small slot 0 at `0x0085F616`.
With retained tag -1 and the slow-small completion name,
`0x00868960` enqueues `+0x374` at `0x008689AE`. Previous tag -2
sets close type 1 and selects small slot 1 at `0x00868904..0x00868934`.
For that tag the same completion handler delegates to `0x00865340`
at `0x008689BF`.

BirthdayPhase supplies `0x14` at `0x00864AA1` and replaces its forward
selector with `0x15` at `0x00864B23` when `0x006A8E10` returns true.
NamePhase uses the same predicate at `0x00865E7A` to replace its
Previous selector with `0x13` at `0x00865E83`. The predicate tests
BootupManager `+0x41E8` for zero.

Manager construction clears `+0x41E8` at `0x006B3686`. The admitted
lobby list request clears LobbyClient `+0x20` at `0x00DA5955`.
Opcode `0x0015` indexes the byte table at `0x00DAAC18`, reaches
`0x00DAAA9A` and calls `0x00DA6320` with the payload at `0x00DAAB00`.
When `(payload[8] & 0xFE) == 0`, that reader clears the world list
and sets LobbyClient `+0x20` to 1 at `0x00DA638D`.
The [lobby callback owner](../net/retainer-lobby-record-consumers.md#callback-owner-boundary)
joins the later list completion to slot `+0x1C`, which forwards
LobbyClient `+0x20` as its first argument at `0x00DA50D0`. The boot callback
`0x0088EAD0` copies it to manager `+0x41E8` at `0x0088EAF1`.

For reproduction, use LLVM objdump 21.0.0 on the executable identified in
[Input and method](#input-and-method) for the listed instructions and read
the switch and virtual table cells from its file-backed PE sections.
Physical input admission, confirmation response delivery and the value
retained by a particular lobby session remain UNKNOWN.

### Draft world and registration requests

STATIC. The manager constructs the holder at `+0x3D3C` through
`0x006B3575..0x006B357B`. The holder constructor stores the new draft at
`+0x0C` at `0x00866CA9`. The draft constructor calls `0x00860A70` at
`0x00866A62`, which clears the draft world word at `+0x80` at
`0x00860AEF`. The holder reset at `0x00862230` calls the same routine
when the draft exists. Admitted WorldSelection writes the selected
record's first word to that field at `0x0086757D..0x0086758C`.
`0x008625B0` reads the field or returns zero for an absent draft.
A fresh draft following the WorldSelection skip with this field unchanged
therefore supplies world zero.

Name confirmation passes callback `0x00866640` to the validator at
`0x00868EBB..0x00868ECE`. After the length checks at
`0x00866540..0x0086658B`, the admitted path queues command `0x0A` at
`0x008665DC..0x0086661F` with both mode bytes zero. Table cell
`0x006B2610` selects `0x006B0C90`. At substate `0x2D` with the first
mode byte zero, that arm reads the draft world at `0x006B0DA4` and calls
`0x004E09F0` at `0x006B0DB6`. The wrapper uses the supplied world at
`0x004E0A78`, sets character-modify action 1 (RESERVE)
at `0x004E0A82` and clears the character ID and adjacent dword at
`0x004E0A8E..0x004E0A96`. The arm later calls the stored callback with
zero at `0x006B0E25..0x006B0E35` for substate `0x14D`, or with bit 31
set at `0x006B0DE5..0x006B0E01` for substate `0x1BC`. The callback's
nonnegative branch at `0x00866694` advances to Location through the
direct or close-completion paths above.

Admitted Decision tag 0 queues command `0x0C` at `0x00865A91`. Table
cell `0x006B2618` selects `0x006B0EF5`, which calls `0x004DFBA0` at
`0x006B0F26` in substate zero. That wrapper sets action 2 (MAKE) at
`0x004DFC34` and explicitly clears the request world word at `0x004DFC48`.

Both wrappers install the operation parameter through `0x00DA4AE0` and
submit it through the shared [operation admission path](../net/retainer-lobby-record-consumers.md#snapshot-clone-and-command-construction).
The parameter constructor writes mode zero at `0x00DA86DA`. The copy at
`0x00DA821D..0x00DA8221` retains the world word. The mode-zero encoder
branch at `0x00DAA1FF` builds opcode `0x000B` at `0x00DAA2E4`. It writes
the request's world word at body `+0x12` at `0x00DAA4FC` for action 1
and `0x00DAA38E` for action 2.

The same LLVM objdump and PE table procedure above recovers these paths.
The server's interpretation of world zero, response delivery, and draft
state restored from other paths remain UNKNOWN.

## Menu open names

STATIC. `0x008D5DE0` copies the literals `MenuOpen` (`0x0106295C`) and
`MenuOpenSmall` (`0x01062968`) to its stack and has no branch between its two
calls of the native command helper
[`0x006A4ED0`](../resource/sqwt-command-parameter-grammar.md#delivery-to-the-command-dispatcher).
At `0x008D5E38` it passes the element at phase `+0x22C` with `MenuOpen`. At
`0x008D5E49` it passes the element at phase `+0x230` with `MenuOpenSmall`. It
tests neither element. The helper looks the name up through `0x00928280` and
calls slot 2 of the result with a target of element `+0xB4`, or null for a
null element. [Menu subscriptions](#menu-subscriptions) binds those two fields
to `Label_menu` and `Label_menu_Small`. Which command object each name
resolves to for these forms, and what it starts, were not read here.

MEASURED. An `E8` and `E9` target scan finds two transfers to `0x008D5DE0`, the
tail jump at `0x008D6195` and the call at `0x008D619A`. Both are in
`0x008D6170`. No dword in the file equals `0x008D5DE0`.

STATIC. `0x008D6170` first clears phase byte `+0x218` at `0x008D617C`. It
reaches neither transfer when `+0x22C` is zero (`0x008D6173..0x008D6183`). It
does not test `+0x230`. With `+0x22C` nonzero, a zero `+0x2D0` takes the tail
jump and a nonzero value takes the call. Both raise the two names. Only the
call returns to the Visibility writes described under
[Menu phase forms](#menu-phase-forms).

STATIC. `0x008D6170` is at `+0x18` of
`Application::Main::Menu::Bootup::PhaseBase` table `0x01062BCC`. These four
phase tables hold an override there that calls it directly. The conditions are
the branches from the override's entry to the call, taking the routines it
calls to return.

| Phase | Table | `+0x18` override | Direct call | Reached |
| --- | --- | --- | --- | --- |
| AppearancePhase | `0x0104C56C` | `0x00863E20` | `0x00863F1C` | On every branch |
| BirthdayPhase | `0x0104C654` | `0x00868750` | `0x008687C5` | On every branch |
| NamePhase | `0x0104C6BC` | `0x00866100` | `0x008662FF` | When `0x006AB1D0`, called at `0x008662B4`, returns zero in AL |
| WorldSelection | `0x0104C464` | `0x0086D1B0` | `0x0086D1BA` | When byte `+0x34` is nonzero (`0x0086D1B3..0x0086D1B7`) |

STATIC. When that NamePhase result is nonzero, the override skips its direct
call. It pushes the phase and the address `0x00860510`
(`0x008662D2..0x008662D3`) among the arguments of `0x0085E530` and queues
command `0x0F` through `0x006AE530`. The code at `0x00860510` tests its second
stack argument. When that is nonzero it calls `0x008D6170` on its first stack
argument at `0x0086053C`. When it is zero it makes no such call. That this code
is later invoked, and that its first argument is then the phase, were not
traced.

The [WorldSelection Show paths](sqwt-creation-pointer-joins.md#standard-worldselection-completion)
call its `+0x18` override after an admitted Show on either loaded or
pending completion. The timing and frequency of those paths in a live phase
remain open. `0x008D6170` has other direct callers outside the table above.

### Standard AppearancePhase footer opening

STATIC. AppearancePhase constructor `0x00869260` stores 7 large and
3 small slots at `0x008692C2` and `0x008692CC`. It supplies the standard
AppearancePhase form path from `0x0104A2A0` to the loader at `0x008692F7`.
Load-completion cell `0x0104C57C` selects `0x008695A0`, which calls the
shared binder at `0x008695CC`. The override then reads the three regular
small Buttons from `+0x2A8`, `+0x2AC` and `+0x2B0` and requests their
Content references through `0x006A4400`.

| Button | Row | Content helper call |
| --- | ---: | --- |
| `Button_MenuSmall_1` | 100209 | `0x00869637` |
| `Button_MenuSmall_2` | 100208 | `0x0086964A` |
| `Button_MenuSmall_3` | 100274 | `0x0086965D` |

On the [admitted Show path](sqwt-creation-pointer-joins.md#main-phase-windows),
cell `0x0104C584` selects `0x00863E20`. Its call at `0x00863F1C` reaches
the shared opener above. When the two Labels are retained,
`MenuOpen` targets `Label_menu` before `MenuOpenSmall` targets
`Label_menu_Small`. The count-based requests after those commands set
Visible and derived IsVisible for the three retained regular footer
Buttons (`0x008D6250..0x008D6294`).

MEASURED. The standard carriers are under `client/sqwt/system/bootup/`.

| Carrier path | Bytes | SHA-256 |
| --- | ---: | --- |
| `charactercreation/AppearancePhase.form` | 938 | `cf56b6190358c94b85d691cb9fcd8626663215cdd0ba89414e604f708ec1cf18` |
| `charactercreation/AppearancePhase.tpl` | 20829 | `0b3339f4c95dd7952b2c3e3d141d5147c7fa93863a33079d8b15416a6d3bdc3f` |
| `bootup.style` | 84445 | `ce35e150d45eb7d2ce3a49314dd4f0b38ddabd10c917b8e6562693813eea5ba3` |
| `bootup.skin` | 38751 | `a3fa56c092851203c4ae1884ddf53f588b69ae0ca1aed212c2b6e234bf3193f0` |

Form lines 1 and 5 select the style and template above. Lines 9 to 11 put
the two Labels directly under `Grid_base` in Window `CharaCustomMain`.
The template's `MenuOpen` at lines 266 to 284 addresses the title and
seven large Buttons and requests `Grid_base.IsEnabled=True`.
The `MenuOpenSmall` trigger at lines 100 to 111 starts its owner's
1-second delayed enable and sends `MenuOpen2_Small` to the three Buttons
through ElementName bindings, in order.

At template lines 85 to 98, the footer template has a right-aligned Grid
and a StackPanel of three separate Canvases. Each Button at lines 89, 92
and 95 has no local Content or dimensions and starts at `Canvas.Left=500`.
Its selected Button template handles `MenuOpen2_Small` at lines 37 to 52.
The unnamed movement targets the Button's own `Canvas.Left` from 500
to 100 over one second, with SpeedUp and SlowDown strengths both 0.5.
Its OneWay BeginTime binding reads the Button's `StringData.Value0` of
0.06, 0.12 or 0.18 seconds by slot. Opacity and local hit visibility
request 1 and true at child time zero. The Button enable uses BeginTime
zero and a one-second KeyTime. The outer Label instead delays BeginTime
by one second and omits KeyTime. Neither opening group has a completion
command.

STATIC and INFERRED for the retained composition. The
[bound command and timeline setup](../resource/sqwt-keyframe-target-binding.md#bootupmenu-opening-enable-writes)
joins the same ElementName action and nameless target rules. The
BeginTime parser's no-colon arm at `0x009152ED..0x00915319` selects the
seconds conversion at `0x0091534B..0x0091537C`. The movement endpoints
are nominally 1060, 1120 and 1180 ms from their own group origins.
The first elapsed-zero group visit skips its children. The 1000 ms
enable requests and movement spans describe admitted timeline writes.
Initial effective enable, fractional conversion rounding, which retained
window wins a hit, and contact with a specific painted frame remain UNKNOWN.

MEASURED. All three regular Buttons select `menu_small_button`. The
Button style at `bootup.style` lines 149 to 159 selects four non-null
Frame skins. Their single Stretch cells in `bootup.skin` at lines
115, 438, 444 and 590 each supply 423 by 38 with no HitMargin.
The [Button Frame measure path](../resource/sqwt-number-input-button-frames.md#layout-minimum)
therefore gives a 423 by 38 lower bound at layout scale one, INFERRED
for this installed composition under the
[creation scale assumptions](../resource/sqwt-layout-scale.md#conclusion-and-its-unproved-links).
The actual arranged and clipped Button boxes remain UNKNOWN.

Reproduce with LLVM objdump 21.0.0 at `0x00869260..0x00869304`,
`0x008695A0..0x00869662`, `0x00863E20..0x00863F21`, the shared opener
and the parser ranges above. Read the named table cells and path from the
file-backed PE sections. Use `xivl extract-resource --as sqwt` on the
four basename-keyed inputs and compare the cited declaration metadata.

## Menu subscriptions

STATIC. `0x008D6610` is the base menu initializer. Slot 4 of each of these
calls or jumps to it:

| Phase | Slot 4 |
| --- | --- |
| RacePhase | `0x00860880` |
| TribePhase | `0x00863040` |
| TemplatePhase | `0x00862E50` |
| ClassTypePhase | `0x0085FB10` |
| ClassIdPhase | `0x0085F8E0` |
| LocationPhase | `0x00865C00` |
| WorldSelection | `0x0086A110` |
| BirthdayPhase | `0x008697D0` |
| AppearancePhase | `0x008695A0` |
| NamePhase | `0x0086BE80` |
| DecisionPhase | `0x0086BC70` |

It looks up `Label_menu` (stored at `+0x22C`) and, when that is bound,
`Label_menu_Small` (`+0x230`). For N from 1 to 9 it binds
`Label_MenuBig_%d`, `Button_MenuBig_%d` and `Border_MenuBig_NotSelect_%d`.
For N from 1 to 5 it binds `Button_MenuSmall_%d` and
`Button_MenuSmall_Disable_%d`.

Each bound `Button_MenuBig_N` gets the tag N-1 at Button `+0x29C`, whatever
the value of `+0x2D0`. A bound `Button_MenuSmall_N` with N at or below
`+0x2D4` gets the tag -N. One above that count is given Visibility 0 and gets
no handler.

The initializer passes a descriptor and a delegate to slot `+0x28` of the
Button input interface (`+0xB4`), which is `0x0091F6D0`:

| Descriptor | Name | Event id | Name pushed at | Thunk |
| --- | --- | ---: | --- | --- |
| `0x0135E624` | Click | `0x38` | `0x00F25EB0` | `0x008D5D90` |
| `0x01356F5C` | GotAnchor | `0x4D` | `0x00F20940` | `0x008D5DC0` |
| `0x0135952C` | GotFocus | `0x05` | `0x00F23060` | `0x008D5DC0` |
| `0x013594CC` | MouseMove | `0x12` | `0x00F22E50` | `0x008D5DC0` |

All four descriptors are constructed with routing 0. The Button Click raise
uses `0x0135E624` (`0x0097EBD2`).

Both thunks do nothing while phase byte `+0x218` is nonzero. The close
routine `0x008D5E70` sets that byte and `0x008D6170` clears it. Each thunk
reads the tag of its first argument. `0x008D5D90` stores it at phase `+0x2D8`
and calls phase slot 20 (`+0x50`, pick). `0x008D5DC0` calls slot 21
(`+0x54`, preview).

| Phase | Slot 20 pick | Slot 21 preview |
| --- | --- | --- |
| RacePhase | `0x008668F0` | `0x008669D0`, then `0x008609A0` |
| TribePhase | `0x008672C0` | `0x00867480`, then `0x00863130` |
| TemplatePhase | `0x00867040` | `0x00867290` |
| ClassTypePhase | `0x008656A0` | `0x00865860` |
| ClassIdPhase | `0x008654A0` | `0x00865680`, then `0x0085F9B0` |
| LocationPhase | `0x00865C60` | `0x00860110` |
| WorldSelection | `0x008674E0` | `0x00863660` (returns at once) |
| BirthdayPhase | `0x00868810` | `0x0085F4A0` |
| AppearancePhase | `0x0085E8B0` | `0x00776340` (returns at once) |
| NamePhase | `0x00868DD0` | `0x00776340` |
| DecisionPhase | `0x00776340` | `0x00776340` |

STATIC. The previews of RacePhase, TribePhase, TemplatePhase,
ClassTypePhase and ClassIdPhase act only for a nonnegative tag. LocationPhase
`0x00860110` stores 0 at `+0x398` and returns while phase byte `+0x3A0` is
zero. Otherwise it also acts only for a nonnegative tag.

INFERRED: moving the pointer over a MenuBig Button previews its row. Unproved
link: the MouseMove descriptor is raised on a plain Button under the pointer.
The dispatch arm for id `0x12`, `0x0091D385`, calls interface slot `+0x7C`.
Its raiser was not traced.

## Pick effects

STATIC. `0x006AE530(command, data, size)` copies a block into a
`Application::Main::Menu::Bootup::BootupCommand` and inserts it into the list
at manager `+0x70`. `0x006AF0D0(selector, tag)` erases a listed command 7
with the same selector and queues command 7 with the dwords `(tag, selector)`.
Command `0x28` below carries the dwords `(selector, tag)` and the byte 1.
`0x008D62B0(tag)` is the forward close: it calls `0x008D5E70` with the two
counts, the tag and -1. S is the object at `[0x006AA1E0() + 0x0C]`.

Each pick in this table returns at once while `+0x218` is set. The negative
tags in the last column store the close type at `+0x378` and close the menu
through `0x008D5E70`.

| Phase | Effect for a row tag | Close type by tag |
| --- | --- | --- |
| RacePhase | Previews, queues `0x28` with selector 2, closes forward. | -1: 2 |
| TribePhase | Previews, queues `0x28` with selector 3, closes forward, then writes record byte `+4` to `S+0x2C`. | -1: 1, -2: 2 |
| TemplatePhase | Queues command 7 with selector 4, copies 18 template dwords to `S+0x30` onward and a template byte to `S+0x7E`, queues `0x28` with selector 4, closes forward. | -1: 1, -2: 2 |
| ClassTypePhase | Queues command 7 with selector 6, calls `0x006A9700(tag, 0)`, passes that record's dwords `+0x10` and `+0x14` to `0x006A9E70`, queues `0x28` with selector 6, closes forward. | -1: 1, -2: 2 |
| ClassIdPhase | Previews, queues `0x22` with the dwords `(2, 1)` and `0x28` with selector 7, closes forward, then writes class record byte `+4` to `S+0x78`. | -1: 1, -2: 2 |
| LocationPhase | Stores the tag at `+0x398`, writes a location record byte to `S+0x7D`, stores the tag at `+0x39C` and closes forward. | -1: 1, -2: 2 |
| WorldSelection | Writes the leading word of the world record to `S+0x80`, starts `MenuClose_Slow` and closes forward. | -2: 1, -3: 2 |

Row tags are the nonnegative ones. The five picks from RacePhase to
ClassIdPhase take the close type path only for the tags in the last column.
TemplatePhase
`0x00867040` queues command 7 only for a nonnegative tag. ClassTypePhase
`0x008656A0` gates command 7 and the `0x006A9700` and `0x006A9E70` calls the
same way. These calls repeat the body of its preview `0x00865860`. Otherwise,
any tag outside the last column runs the rest of the row path. RacePhase,
TribePhase and ClassIdPhase make the preview call for every tag, but its body
acts only on a nonnegative one. LocationPhase skips the `+0x398` and `S`
steps for a negative tag. WorldSelection does nothing for -1 or for a tag
below -3. The writes to S listed here also store a change code at `S+0x28`
and are skipped when S is null.

## World rows

The [ordinary world-row pointer source](sqwt-creation-pointer-joins.md#ordinary-world-row-pointer-source)
gives the conditional route from a physical hit to the registered Click.
The handler below applies its own pick gates.

STATIC. WorldSelection list fill `0x0086CA20` builds one
`Sqwt::Controls::ListBoxItem` per world (constructor `0x0099E140`) with the
template `ControlTemplate_ListBoxItem_WorldSelect`. It looks up
`TextBlock_WorldName`, `Border_WorldCrowded` and `Button_WorldSelect` through
the item. The tag and the handlers go on the item and not on
`Button_WorldSelect`: the row index is stored at ListBoxItem `+0x29C`
(`0x0086CD19`), and four delegates are passed to slot `+0x28` of the item
input interface (`0x0086CD5A..0x0086CE55`).

| Event | Handler |
| --- | --- |
| Click | `0x00867670` |
| GotAnchor, GotFocus and MouseMove | `0x00867740` |

STATIC. `0x00867670` reads the tag of its first argument and indexes the
world records, which are `0x50` bytes each. It returns without a pick when
record byte `+3` has a bit of mask byte `0x012D171B`, `0x012D171A` or
`0x012D171E`, or while phase `+0x218` is set. Otherwise it stores the tag at
`+0x2D8` and calls slot 20. These are the masks under which the
[row fill](../resource/character-creation-camera-elements.md#world-crowding-marks)
sets the disabled style, so a row with that style takes no pick from this
handler.

STATIC. `0x00867740` does not test `+0x218`. With one of those bits set it
passes a text row to `0x0088D9E0` and calls `0x006A4D60(1, 1, 0)`. The rows
are `0x18728` for mask `0x012D171B`, else `0x18729` for `0x012D171A`, else
`0x1872A` for `0x012D171E`. With none set it calls `0x006A4DB0`.

STATIC: when the row item's handler store runs the Click delegate,
`0x00867670` gets that item as its first argument, as traced under
[row delegate argument](sqwt-creation-pointer-joins.md#row-delegate-argument).

INFERRED. A Click raised by an enabled row `Button_WorldSelect` walks to its
row item and runs `0x00867670` given the measured template, its admitted style
value and unchanged route state. The [pointer joins](sqwt-creation-pointer-joins.md#world-row-button-walk)
page gives the form-scoped template lookup, root attachment and the enabled
fill's equal-style branch.

INFERRED: a pointer press and release on the Button raises that Click. This
rests on the [desktop join](#desktop-join), the retained logical attachments
and the live hit result. The handler gates above decide whether the Click
picks.

## Open items

- The non-footer picks of BirthdayPhase, the NamePhase validation result, and
  the BirthdayPhase preview. The AppearancePhase picks are on
  [character creation Appearance menu](../resource/character-creation-appearance-menu.md).
- Subscriptions that these phases or DecisionPhase add outside
  `0x008D6610`.
- The MouseMove and GotFocus raisers, and what sets the anchor.
- The Previous and forward selectors outside the
  [standard creation destinations](#standard-creation-phase-destinations).
- What calls phase `+0x18`, whether the `0x00860510` code runs, and the
  commands that [Menu open names](#menu-open-names) resolves.
- The [desktop join](sqwt-creation-pointer-joins.md#desktop-join).
- No live client behaviour was observed.

## Reproduction

1. Check the executable digest.
2. Decompile `0x00860760`, `0x00862F20`, `0x00862D30`, `0x0085FA00`,
   `0x0085F7D0`, `0x0085FED0`, `0x0085F620`, `0x00863050`, `0x008D6170` and
   `0x00865340`. Scan for `E8` and `E9` targets of the six phase
   constructors.
3. Scan the file for the form names in
   [Menu phase forms](#menu-phase-forms). Run
   `ghidra x-ref to 0x0105650C`, decompile `0x0088D860` and read 48 bytes at
   `0x010565A4`.
4. Read slots 4, 20 and 21 from the class tables.
5. Disassemble `0x008D5D90..0x008D5DE0`, `0x008D6610..0x008D6E1E`,
   `0x00F20940..0x00F2095B`, `0x00F22E50..0x00F22E6B`,
   `0x00F23060..0x00F2307B`, `0x00F25EB0..0x00F25ECB` and
   `0x0086CAFA..0x0086D095`.
6. Decompile the pick and preview bodies in the tables, `0x006AE530`,
   `0x006AF0D0`, `0x006A9350`, `0x006A93F0`, `0x008D62B0`, `0x0086CA20`,
   `0x00867670` and `0x00867740`.
7. List `client/sqwt/system/bootup/charactercreation/` in an installed client.
   Compare it with the form names in
   [Menu phase forms](#menu-phase-forms).
8. Disassemble `0x008D5DE0..0x008D5E61`, `0x008D6170..0x008D61A1`,
   `0x006A4F89..0x006A4FC4`, `0x00860510..0x00860541`,
   `0x00863E20..0x00863F21`, `0x00866100..0x00866304`,
   `0x00868750..0x008687CA` and `0x0086D1B0..0x0086D1BF`. Scan for `E8` and
   `E9` targets of `0x008D5DE0` and `0x008D6170`, and read `+0x18` of the five
   tables from the table catalog.

## Standard WorldSelection footer size carrier

MEASURED. The authenticated standard `WorldSelection.form` and
`WorldSelection.tpl` are identified on the
[selected-template page](sqwt-creation-pointer-joins.md#template-root).
Form line 11 selects `ControlTemplate_Button_Menu_Small` for
`Label_menu_Small`, with bottom alignment and bottom Margin 20.
The template at lines 175 to 184 contains a right-aligned Grid with top
Margin 20, a StackPanel, and separate Canvases `_4` and `_5` holding
`Button_MenuSmall_2` and `Button_MenuSmall_3`. Both Canvases omit local
Width and Height. Both Buttons select `menu_small_button`, have right
alignment and start at `Canvas.Left=500`. The selected opening animation
at line 127 requests `Canvas.Left` from 500 to 100.

The [Appearance footer Frame identity](#standard-appearancephase-footer-opening)
therefore applies to these selected WorldSelection Buttons too. Their
normal, hover, active and disabled Frame skins each have a 423-by-38
Stretch cell and no HitMargin. This is a skin size input, independent of
the current caption's measured text width.

STATIC. Canvas primary table `0x0107FFCC` has measure override
`0x0092A250` at `+0xDC`. It measures each logical child at `0x0092A2A2`
and takes the maximum child DesiredSize width and height at
`0x0092A2A7..0x0092A2D8`. It reads no Canvas position property.
The [Canvas measure contract](../resource/damage-plate-form-rules.md#canvas-measurement)
and [Button Frame lower bound](../resource/sqwt-number-input-button-frames.md#layout-minimum)
thus supply at least 423 by 38 to each selected non-Collapsed footer
Canvas measure override at scale one, with a selected non-null Frame skin.
Carrying that size through MeasureCore additionally requires no explicit
size replacement or smaller effective maximum on the Canvas. `Canvas.Left` is not added to that desired width. The
[creation scale qualifications](../resource/sqwt-layout-scale.md#conclusion-and-its-unproved-links)
remain necessary.

STATIC. Canvas arrange `0x009B94D0` uses the resolved attached position
for the child's rectangle origin. At `0x009B9825..0x009B9845` it supplies
`10000000.0` for both rectangle extents and calls child Arrange
`0x0093A870`. The Button's retained arrange core `0x009302F0` reaches
`0x0092FD20`. That helper recognizes the extent sentinel at
`0x0092FDA9..0x0092FDD5` and substitutes the child's current DesiredSize
for each matching extent before the remaining size and alignment rules.
The Canvas position, desired-size carrier and final aligned rectangle are
therefore separate inputs.

This identifies a selected WorldSelection sizing and arrange dependency.
It does not establish the Window or parent arrange rectangle, an absolute
footer center, the current animation sample, inherited transform or clip,
or any retail output at a particular resolution. Reproduce the cited native
intervals and table cells in the pinned executable and decode only the named
standard form, template, `bootup.style` and `bootup.skin` with basename keys.

## Standard BirthdayPhase footer size carrier

STATIC. BirthdayPhase constructor `0x00864A70` supplies the standard
`\system\bootup\charactercreation\BirthdayPhase.form` literal at
`0x0104AEF8` to its load request at `0x00864B4D`. It stores three small
slots at `0x00864B6B`. Its initializer `0x008697D0` calls the shared binder
at `0x008697FC`, then requests the footer Content rows below through
`0x006A4400`. These are caption requests, not localized text or click results.
The [form opener](../resource/sqwt-form-locale-resolution.md#the-opener)
retains its separate locale and fallback conditions.

MEASURED. The selected standard carriers are under
`client/sqwt/system/bootup/charactercreation/`. Each decodes after its
8-byte SQEX header with its full basename as the Blowfish key, and
re-encryption reproduces the encrypted body.

| Carrier | Bytes | SHA-256 |
| --- | ---: | --- |
| `BirthdayPhase.form` | 920 | `6a10d09d876365c3f9cc4299da88118ae4e5066179a25d988cfb1cc34092c472` |
| `BirthdayPhase.tpl` | 18396 | `739482b0885f5e8d07fbbd04b49e3964b2579cd1fd1c6e3f10b163025eb1d2b7` |

Form line 5 merges `BirthdayPhase.tpl`. Line 11 selects
`ControlTemplate_MenuSmall` for `Label_menu_Small`, with bottom alignment
and bottom Margin 20. The selected template at lines 85 to 98 contains a
right-aligned Grid with top Margin 20, StackPanel `_2`, and these separate
Canvas owners. Each Canvas has Margin 0 and omits local Width and Height.

| Button | Own Canvas | Template line | Declared Content | Native Content request |
| --- | --- | ---: | --- | --- |
| `Button_MenuSmall_1` | `_3` | 89 | `@100209` | `0x0086980F`, row 100209 |
| `Button_MenuSmall_2` | `_4` | 92 | `@100208` | `0x00869822`, row 100208 |
| `Button_MenuSmall_3` | `_5` | 95 | `@100274` | `0x00869835`, row 100274 |

All three Buttons select `menu_small_button` and
`ControlTemplate_MenuSmallButton_Anime`, have right/top alignment,
and declare `Canvas.Left=500`, `Canvas.Top=0`. Their StringData.Value0
values are `0.06`, `0.12` and `0.18` by slot. The declared movement
at template line 37 requests `Canvas.Left` from 500 to 100.

The [Appearance Frame identities](#standard-appearancephase-footer-opening)
and [Canvas measure and arrange dependency](#standard-worldselection-footer-size-carrier)
therefore apply to these selected BirthdayPhase Button/Canvas pairs under
the same retained-class, non-Collapsed, non-null Frame, effective-size and
[scale qualifications](../resource/sqwt-layout-scale.md#conclusion-and-its-unproved-links).
The four non-null normal, hover, active and disabled Frame skins each supply
a 423-by-38 Stretch cell with no HitMargin. The Canvas measure override
uses the child's DesiredSize independently of `Canvas.Left`, and its arrange
request uses the extent sentinel consumed by the child arrange helper.

This is a selected BirthdayPhase carrier and layout-input join. It does not
establish absolute placement, current animation samples, effective ancestor
rectangles, transform or clip, localized captions, physical Click delivery,
phase close completion or any NamePhase footer rule. Reproduce the cited
constructor and initializer intervals in the pinned executable and the named
standard form/template plus the already identified `bootup.style` and
`bootup.skin`. No retail process was executed.

## Standard NamePhase footer size carrier

STATIC. NamePhase constructor `0x00865E00` supplies the standard
`\system\bootup\charactercreation\NamePhase.form` literal at
`0x0104B1D8` to its load request at `0x00865EDB` and stores three small
slots at `0x00865EB1`. The [form opener](../resource/sqwt-form-locale-resolution.md#the-opener)
retains its separate locale and fallback conditions. Load-completion cell
`0x0104C6CC` selects `0x0086BE80`, which calls the common binder at
`0x0086BEAE`. The phase's footer-caption slot `+0x30`, cell `0x0104C6EC`,
selects `0x00860470`, whose `RET 4` makes no caption request on that hook.
This does not exclude other later Content writes.

MEASURED. The authenticated standard carriers are under
`client/sqwt/system/bootup/charactercreation/`. Each decodes after its
8-byte SQEX header with its full basename as the Blowfish key, and
re-encryption reproduces the encrypted body.

| Carrier | Bytes | SHA-256 |
| --- | ---: | --- |
| `NamePhase.form` | 1195 | `bac33ebf5c0506e56693337575f11dcc296b7493186b937bf4bdc3b5d57b1a6b` |
| `NamePhase.tpl` | 16255 | `74885fb996a8d41daa8b714c8ee02d7ab80c3f2f311313e3185d4c387d3c80a3` |

Form line 5 merges `NamePhase.tpl`. Its `Label_menu_Small` at line 14
selects `ControlTemplate_MenuSmall`, with bottom content/alignment,
bottom Margin 20 and local `IsHitTestVisible=False`. The selected template
at lines 85 to 98 contains a right-aligned Grid with `Margin=0`,
StackPanel `_2` and these separate Canvas owners. Each Canvas has Margin 0
and omits local Width and Height.

| Button | Own Canvas | Template line | Declared Content |
| --- | --- | ---: | --- |
| `Button_MenuSmall_1` | `_3` | 89 | `@100209` |
| `Button_MenuSmall_2` | `_4` | 92 | `@100208` |
| `Button_MenuSmall_3` | `_5` | 95 | `@100274` |

Each Button selects `menu_small_button` and
`ControlTemplate_MenuSmallButton_Anime`, has right/top alignment,
and declares `Canvas.Left=500`, `Canvas.Top=0`. Its StringData.Value0
is `0.06`, `0.12` or `0.18` by slot. The declared movement at template
line 37 requests `Canvas.Left` from 500 to 100. These are authored track
values, not an observed current or settled value.

Independent inspection of this pair and its selected `bootup.style` and
`bootup.skin` joins all three Buttons to the
[Appearance Frame identities](#standard-appearancephase-footer-opening).
Their four non-null normal, hover, active and disabled Frame skins each
supply a 423-by-38 Stretch cell without HitMargin. The
[Canvas measure and arrange dependency](#standard-worldselection-footer-size-carrier)
therefore applies under the same retained-class, non-Collapsed, non-null
Frame, effective-size and
[scale qualifications](../resource/sqwt-layout-scale.md#conclusion-and-its-unproved-links).
The Canvas measure override uses child DesiredSize independently of
`Canvas.Left`, and its arrange extent sentinel is handled by the child's
arrange helper. This join uses NamePhase's own selected declarations.

This establishes a selected footer carrier and layout dependency. It does
not establish absolute placement at any viewport, current ancestor rectangles,
resolved localized captions, actual screen endpoints, animation completion,
transform or clip, physical Click delivery or close timing. Name text entry
and registration are outside this finding. Reproduce the cited constructor,
completion-call and caption-hook intervals in the pinned executable and the
named standard form/template plus the already identified bootup style/skin.
No retail process was executed.

## Standard DecisionPhase confirmation and summary

STATIC. The [phase destination](#standard-creation-phase-destinations)
selector `0x17` reaches `0x006AFF7B`. This arm reuses manager `+0x1C88`
or constructs DecisionPhase through `0x006AFFA5 -> 0x0085FD30`, stores it
at `0x006AFFB6`, and queues command `0x18` with that phase at
`0x006AFFE1`. Both flag bytes are zero at `0x006AFFD9..0x006AFFDD`.
The constructor loads the literal at `0x0104B170`,
`\system\bootup\BootupDialog_Btn1Btn2.form`, at `0x0085FDAE`.
Its primary table `0x0104C184` selects `0x008D5BF0` for slot 10,
`0x0086BC70` for completion slot 4 and `0x0085FE70` for after-Show slot 6.
The [main phase Show route](sqwt-creation-pointer-joins.md#main-phase-windows)
therefore applies to this additional phase with the same retained-container,
nonnull Window and current Desktop conditions.

Completion `0x0086BC70` calls the shared binder at `0x0086BCB9`.
The loop at `0x0086BCC6..0x0086BDAC` resolves `Button_1` and `Button_2`
to phase `+0x374` and `+0x378`. For each nonnull result it requests a
Click subscription through virtual `+0x28` with descriptor `0x0135E624`
and a wrapper for `0x00865980` if allocated, then writes tag 0 or 1 at Button `+0x29C` and requests
IsEnabled and IsHitTestVisible true. It binds `TextBlock_Text` at
phase `+0x37C` and submits row 100218 through
`0x0086BDFF..0x0086BE07 -> 0x006A4760`. These are reference requests,
not decoded localized prose or first-paint observations.

MEASURED. The selected installed confirmation is
`client/sqwt/system/bootup/BootupDialog_Btn1Btn2.form`. The other three
carriers below are under its `charactercreation/` directory. Each decrypts
from offset 8 with its full basename as the Blowfish key, and re-encryption
reproduces the encrypted body.

| Carrier | Bytes | SHA-256 |
| --- | ---: | --- |
| `BootupDialog_Btn1Btn2.form` | 1839 | `95bb663b385d1c8898946b92ae331a5513446f4ea57d52ca706be07e0084d816` |
| `Decision_Confirm.form` | 1839 | `997372089502b5993ff1aca729b8252ca313bb22041cadb7a0bc689d778d4e1e` |
| `Decision.form` | 9146 | `116f489e48df4a0da5bc639d0717d7f3fd9b40d085185a937ce6be9c592c8cb0` |
| `Decision.tpl` | 1159 | `90aa015dedde27019163fe1d6db69f9d847a3d7cceec4a71f7dc70a22042cf8d` |

The two confirmation carriers have identical 1831-byte decrypted payloads,
SHA-256 `777e3ca4fb143a1a0def1bf222bc0d0d34b0330c81f1f59a813ebfc08e8c617b`.
Line 1 declares `Window_BootupDialog_Btn1Btn2`, IsModal true, NoDrag,
style `WIN_basis`, MinWidth 384 and MaxWidth 576. `TextBlock_Text` at
line 18 omits local Text and declares IsHitTestVisible false. Buttons
`Button_1` and `Button_2` at lines 21 and 22 declare Content `@100206`
and `@100207`. The pinned executable contains no ASCII or UTF-16LE literal
`Decision_Confirm.form`. That bounded scan does not exclude a computed path.
The positive native path above names `BootupDialog_Btn1Btn2.form`.

STATIC. The same main completion allocates DecisionPhaseSubForm at
`0x0086BE0C..0x0086BE45`, retaining it at phase `+0x370` on success.
Its constructor `0x0085FC00` retains the manager at subform `+0x1B8`,
installs table `0x0104C150`, and loads
`\system\bootup\charactercreation\Decision.form` at `0x0085FC6C`.
Completion cell `0x0104C160` selects `0x00869AD0`, which binds the
following names from that form. The destination offsets belong to the
subform object.

| Bound element | Destination |
| --- | --- |
| `Label_Menu_Exp` | `+0x1BC` |
| `TextBlock_Name` | `+0x1C4` |
| `TextBlock_Name_2` | `+0x1C0` |
| `TextBlock_RACE` | `+0x1C8` |
| `TextBlock_TRIBE` | `+0x1CC` |
| `TextBlock_CLASS` | `+0x1D0` |
| `TextBlock_BIRTHDAY` | `+0x1D4` |
| `TextBlock_RELIGIOUS` | `+0x1D8` |
| `TextBlock_City` | `+0x1DC` |
| `TextBlock_World` | `+0x1E0` |
| `Grid_World` | `+0x1E4` |

After binding, `0x00869DA8..0x00869DB0` itself requests Show through
`0x006A4D60(1, 1, 0)`. The main after-Show routine also requests Show
on its nonnull `+0x370` at `0x0085FE78..0x0085FE88`, after the shared
`0x008D6170` clears the main phase's answer guard `+0x218` at
`0x008D617C`. Neither request establishes a unique first Show or a first
paint order between the two Windows.

Subform after-Show cell `0x0104C168` selects `0x008689D0`. It gets the
current draft holder from the retained manager at
`0x00868A0C..0x00868A17`. With the corresponding bound elements nonnull,
it submits the two name Text values at `0x00868AAA` and `0x00868B15`,
then requests the race, tribe and class references at `0x00868B43`,
`0x00868B5D` and `0x00868B73`. The routine also contains the birthday,
guardian, city and conditional world presentation branches. Their resolved
values are outside this finding. It finally submits `MenuExpOpen` to the
retained `Label_Menu_Exp` at `0x00868D62..0x00868D6E`. These calls establish
native content ownership without fixing current draft values, localized
output, animation progress or painted summary contents.

STATIC. On delivered Click, `0x00865986..0x00865993` rejects a nonzero
main phase `+0x218` and otherwise sets it to 1 before hiding the main phase
through `0x006A4DB0` at `0x0086599A`. The hide helper requires a retained
container and nonnull Window, invokes `0x0096DE70`, then calls phase
virtual `+0x1C`. Decision cell `0x0104C1A0 -> 0x0085FEB0` requests Hide
on the nonnull summary at `0x0085FEB8..0x0085FEC3`. Summary after-Hide
cell `0x0104C16C -> 0x00865950` submits `MenuExpClose` to its bound Label
at `0x0086595E..0x0086596A`.

The Click handler retains the Button tag at phase `+0x2D8` at
`0x008659A3..0x008659A9`. Its nonzero arm queues command `0x1E` with
first payload dword `0x16` at `0x008659F2..0x00865A0D`, the already
identified LocationPhase selector. Its zero arm reaches the separately
recorded [registration request boundary](#draft-world-and-registration-requests)
at `0x00865A91`. This finding assigns those two answer paths. It does not
establish an Escape route, physical Click admission, hidden-window disposal,
registration success, a network response or server behavior.

Reproduce the cited intervals with LLVM objdump 21.0.0 and read the named
strings and virtual table cells from the pinned file-backed PE sections.
Decode only the four listed SQEX carriers by basename and compare their
metadata and hashes. No retail process was executed. Actual current Desktop
membership, lasting visibility, effective layout/style, first painted frame,
current draft and localized contents remain UNKNOWN.

### Decision affirmative request admission

STATIC. On the [standard DecisionPhase answer path](#standard-decisionphase-confirmation-and-summary),
Button_1 carries tag 0. After the phase guard admits its Click, the zero-tag
arm reaches `0x00865A25`. It gets the current draft holder through
`0x00865A61 -> 0x006AA1E0`, calls `0x00861210` only when holder `+0x0C`
is nonnull, then queues command `0x0C` at `0x00865A91`. The eight-byte
command payload is `{0, phase}` at `0x00865A85..0x00865A8D`.
The null draft test skips that earlier helper. It does not skip command
submission. This finding does not assign that helper a validation role.

Let M be the complete BootupManager, H=M+`0x3D3C` its draft holder,
D=[H+`0x0C`] the current draft and L=[M+`0x50`] the native lobby owner.
The manager constructor installs the command-consumer table `0x00FD25E0`
at M+`0x34` at `0x006B3266`. Its slot 2 is `0x006B0220`, so ESI in that
consumer is M+`0x34`. Table cell `0x006B2618` selects `0x006B0EF5` for
command `0x0C`. This arm tests current substate M+`0x1BAC` against zero at
`0x006B0EF5..0x006B0F06`. With zero it calls `0x004DFBA0` on L at
`0x006B0F26` with these four ordered arguments:

| Argument | Source in this arm |
| --- | --- |
| first scalar, consumed as a byte | low byte of `0x008627F0(H)`, which reads u16 D+`0x130`, or returns a zero word for D=0 |
| second scalar | `0x00862830(H)`, which reads u32 D+`0x134`, or returns zero for D=0 |
| draft handle | H+`0x04`, formed at `0x006B0F0F` |
| callback owner | [M+`0x1BDC`], read at `0x006B0F08` |

The getters are at `0x008627F0..0x00862802` and
`0x00862830..0x00862840`. Draft initialization clears both fields at
`0x00860AF6..0x00860AFD`. One independently checked writer path,
`0x0088B800..0x0088B869`, supplies the selected `0x2E0`-stride roster
record's byte `+8` and dword `+4` through setters `0x00862810` and
`0x00862850`. These facts do not identify either field as a reservation
success predicate. The command-zero arm adds no draft-presence, nonzero-field
or reservation-success test before the request wrapper.

`0x004DFBA0` first requires C=[L+`0x240`] nonnull at
`0x004DFBEA..0x004DFBF2`, then a true result from `0x00DA4660` at
`0x004DFBF8..0x004DFBFF`. That predicate requires [C+8] nonnull and its
`+0x8C` state equal to 3, 4 or 5 (`0x00DA4660..0x00DA4687`). Otherwise
the wrapper returns false without constructing the request. On the admitted
path it constructs the parameter, assigns action 2 (MAKE) at `0x004DFC34`,
the supplied byte at `0x004DFC3C` and dword at `0x004DFC27`, and clears
the world word at `0x004DFC48`. It passes the supplied draft handle through
`0x005AC3C0` at `0x004DFC5C`, installs the parameter through
`0x004DFC6C -> 0x00DA4AE0`, and submits the supplied callback owner through
`0x004DFC78 -> 0x00DA60C0`. The scalar-default paths alone do not establish
that an absent draft yields a usable request parameter.

The shared [operation admission](../net/retainer-lobby-record-consumers.md#snapshot-clone-and-command-construction)
remains conditional. `0x00DA60C0` rechecks current state at
`0x00DA6111..0x00DA6133`. Its direct arm calls `0x00DA5FD0` at
`0x00DA6304`, which repeats the state test and requires a false
`0x00DA5300` result at `0x00DA601C..0x00DA6023` before creating the
operation and installing `0x01127FD4` at `0x00DA605D`. A successful
wrapper call is therefore not proof of dispatch or transmission.

Immediately after `0x004DFBA0` returns, the manager increments substate
at `0x006B0F2B` without testing AL. A nonzero substate reaches no further
request call in this arm. At substate `0x14D`,
`0x006B0F42..0x006B0F4B` clears the current command and state lanes, and
`0x006B0F51..0x006B0F5F` invokes the first payload dword as a callback
only when it is nonzero. The actual Button_1 payload above has zero there.
This does not prove which response produces `0x14D`, that an operation
completes, or that this payload callback drives a visible continuation.

INFERRED under admitted answer delivery, current command selection,
substate zero, valid retained owners and successful native calls: the stock
Button_1 answer reaches the existing native MAKE request wrapper. Its local
command `0x0C` arm adds no name-reservation check. The
[existing mode-zero request construction](#draft-world-and-registration-requests)
remains the separate wire boundary. Actual current draft/slot/owner values,
provider state, queue timing, transmission, acknowledgements and server
creation outcome remain UNKNOWN. Reproduce the listed intervals with LLVM
objdump 21.0.0 and read the two dispatch cells from the pinned file-backed
PE sections. No retail process was executed.

### Decision confirmation keyboard boundary

MEASURED. The standard confirmation form above merges
`system/bootup/WINBasis.tpl` at line 5 and selects
`ControlTemplate_Window_WINBasis` at line 10. Its two regular Button
children share `StackPanel_Button` at lines 20 to 22. The form declares no
local InputBindings, no initial LogicalFocus or Focusable override for the
root or its Buttons, and no default or Cancel Button designation.

The selected bootup template carrier `client/sqwt/system/bootup/WINBasis.tpl`
is 4595 bytes, SHA-256
`ef7ac8e815b9ddc7bdb4313d9917fafe526a9962cdca7e0214a67eb7a10080b3`.
Full basename-keyed Blowfish decoding and re-encryption reproduce its
encrypted body. The 4587-byte decoded payload has SHA-256
`50451bb481edd11839756234589c604af1d383049b47793c9ad66ac8a274f11e`.
The selected template starts at line 2 and contains a ContentPresenter
at line 4. It supplies no local InputBindings or explicit named focus
target. Its `ApplicationCommands.Operate` and `UILuaCommands.Cancel`
CommandTriggers at lines 69 to 73 each contain only a SoundPlayerAction.
These actions supply no named answer target.

STATIC. The selected binding loop above requests the Click subscription
and the two eligibility properties through calls at
`0x0086BD80`, `0x0086BD92` and `0x0086BD9F`. It contains no named
keyboard focus request to either bound Button. The
[Window Show focus step](sqwt-press-focus-script-query.md#window-show-focus-step)
can request focus on the selected Window itself at `0x00923889`.
The [candidate search](../resource/sqwt-command-parameter-consumer.md#window-focus-candidate-search)
and earlier retained route-pair checks still govern the accepted recipient.
The main after-Show code can request the summary's Show separately at
`0x0085FE88`.

For an already admitted `ApplicationCommands.Operate` visit to one of
these retained regular Buttons, the [generic Button Executed route](sqwt-pointer-route.md#button-and-togglebutton)
uses Click descriptor `0x0135E624` at `0x0097EE4D`. Its delivery can reach
the same selected subscription and tag only under the existing Button and
callback gates. The [general Enter bindings](sqwt-pointer-route.md#enter-and-a-default-button)
do not establish which selected recipient receives Operate or MoveFocus.
The current accepted scope and its Button or other recipient across the two
Windows are UNKNOWN. No first selection, arrow destination, physical Enter
or Escape answer, or registration result is established.

Reproduce the two named SQEX carriers by basename and inspect only the
form and selected template declarations. Check the selected completion and
after-Show call sites and Button Executed descriptor in the pinned
executable. No retail process was executed.
