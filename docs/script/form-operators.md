# Form operators

Seven widget forms have a native object beside their Lua class. The client
calls it a widget operator. It is created by form name, sees the events of its
form before Lua does, and writes a small set of controls itself. This page gives
the creation rule, the base contract, the event routing and the control writes
of the operators for the player bar, the own profile window, the selector child
and the player detail window.

| Finding | Label |
| --- | --- |
| Only a form whose root name matches one of seven table names gets an operator | STATIC |
| The per-frame slot is empty in every class except the target bar operator | STATIC |
| The player bar and target bar operators are inactive, so they never take an event | STATIC |
| The player bar operator writes one icon only. It writes no HP, MP, TP, level or name | STATIC |
| Every close command of the own profile operator saves: Close, Cancel and the close button | STATIC |
| Selector trees have three check modes: many, one or none, exactly one | STATIC |
| No server reply, saved setting or packet handler that fills the own profile was found | STATIC |

## Identity and method

Retail `ffxivgame.exe` 1.23b (`2012.09.19.0001`), 15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. All addresses are VAs. Tools were Capstone disassembly, section
mapped data reads and a rel32 call index. This work is static. Nothing here was
observed in a running client. Every statement is STATIC unless it carries
another label. Slot offsets are byte offsets in the vtable.

## Manager

The manager is one object of `0x24` bytes at `0x01336A90`, vtable `0x00FC8888`.
Accessor `0x0053CAA0` builds it on first use through constructor `0x00694C30`,
which clears eight pointers at `+0x04..+0x20`, one for each kind 0 to 7.

| Entry | Rule |
| --- | --- |
| Create `0x00694C70(form)` | Calls factory `0x008748E0`. A null result is returned and nothing is stored. Otherwise the pointer goes to `+4 + 4*kind`. A pointer already there is overwritten and not deleted |
| Lookup `0x00694CD0(kind)` | Returns the pointer of that kind, or null |
| Release `0x00694CA0(operator)` | Reads the kind of the argument, deletes the object held in that kind's slot, clears the slot |

Release deletes what the slot holds, not the argument. With two live forms of
one name, the slot holds the later operator, and closing the earlier form
deletes the later form's operator (`0x00694CAF..0x00694CBF`). INFERRED from the
two rules. A second form of one name is not shown to occur.

The table of names, kinds and object sizes is on the
[command page](../resource/sqwt-command-parameter-consumer.md#form-gate-object).
The name is the root element name of form entry 0 without its first seven
characters. The factory does not check that those characters are `Window_`. The
compare at `0x00445D20` needs equal length and equal bytes, so case matters. A
miss gives index 0, which has no class.

| Kind | Form name | Constructor | Vtable |
| ---: | --- | --- | --- |
| 1 | `Test` | `0x008D9C80` | `0x010644E4` |
| 2 | `PcSearchWidget` | `0x00693500` | `0x00FC8424` |
| 3 | `PcSearchSelectWidget` | `0x0086F290` | `0x0104D184` |
| 4 | `PlayerInformationWidget` | `0x0068F200` | `0x00FC772C` |
| 5 | `PcInformationWidget` | `0x008D9050` | `0x010642B4` |
| 6 | `TargetParameterWidget` | `0x008D8BA0` | `0x0106376C` |
| 7 | `PlayerParameterWidget` | `0x0079A100` | `0x00FE4974` |

The form handler `0x005387F0` creates the operator only while form `+0x27C` is
null (`0x00538A6F`). The form destructor `0x0053AC10` releases it before the
other teardown and clears `+0x27C` (`0x0053AC52..0x0053AC6B`).

## Base object

Base constructor `0x00694F50`, vtable `0x00FC941C`, 44 slots.

| Offset | Content |
| ---: | --- |
| `+0x04` | manager |
| `+0x08` | active byte, 1 from the base constructor |
| `+0x0C` | form |
| `+0x10` | form entry 0 |
| `+0x14` | root Window element, from entry `+0x2C` |
| `+0x18` | kind |
| `+0x1C` | flags, `0x10000000` at construction |

Flag `0x20000000` asks for a close on the next frame. Setter `0x00694FC0` has no
direct caller. Flag `0x40000000` means that the close was requested.

Named controls are found through `0x00696030`, which searches from the root.
The base class also has three request helpers. Each sends a routed command to
the root, and Lua handles it:

| Helper | Command |
| --- | --- |
| `0x006959F0()` | Calls slot 7, sets flag `0x40000000`, sends `UIOperatorCommands.Close` |
| `0x00695AD0(index)` | `UIOperatorCommands.OpenChild` with the name at that index of the kind table |
| `0x00695B80(value)` | `UIOperatorCommands.Request` with that value |

### Slots

| Slot | Offset | Base body | Called for |
| ---: | ---: | --- | --- |
| 0 | `+0x00` | `0x006966B0` | delete |
| 1 | `+0x04` | `0x00695320` returns 0 | once after creation. A return of 1 shows the root through `0x00694FD0` |
| 2 | `+0x08` | empty | each frame |
| 3 | `+0x0C` | empty | after show helper `0x00694FD0` |
| 4 | `+0x10` | empty | after hide helper `0x00694FF0`, which has no direct caller |
| 5 | `+0x14` | empty | Shown event |
| 6 | `+0x18` | empty | Hiding event |
| 7 | `+0x1C` | empty | before the close request, to save |
| 8 to 31 | `+0x20..+0x7C` | see routing | one command each |
| 32 | `+0x80` | `0x0068FA70` returns 0 | commands without their own slot |
| 33 to 39 | `+0x84..+0x9C` | empty | not traced |
| 40 | `+0xA0` | `0x00695C00` | form update |
| 41 | `+0xA4` | `0x00695330` returns 1 | not traced |
| 42 | `+0xA8` | `0x00695C20` | command dispatch |
| 43 | `+0xAC` | `0x00695340` | event dispatch |

No class overrides slot 1, so the show helper never runs for these seven forms.
Their windows are shown by the ordinary widget route.

The slots that each class replaces, other than the destructor:

| Class | Slots |
| --- | --- |
| Test, PlayerParameter | none |
| PcSearch | 2 (empty), 7, 8, 9, 11, 25, 27, 29, 31 (empty) |
| PcSearchSelect | 7, 8, 9 |
| PlayerInformation | 8, 9, 10 |
| PcInformation | 8 |
| TargetParameter | 40 |

## Per-frame update

Form update `0x005399C0` calls slot 40 before its own work whenever form
`+0x27C` is not null (`0x005399FD..0x00539A15`). It does not test the active
byte. The base slot 40 tests flag `0x20000000`. When set it runs the close
helper, otherwise it calls slot 2. The close helper does not clear that flag.

Slot 2 is empty in all seven classes. TargetParameter replaces slot 40 with
`0x008D8A20`, so it is the only operator with frame work, and it never takes the
deferred close arm. Its reads and writes are on
[target-bar enmity](../resource/target-bar-enmity.md#target-name-foreground).
The other operators write controls in their constructor and on events only.

## Event routing

The [form handler](../resource/sqwt-command-parameter-consumer.md#form-gate-object)
asks the operator first, only when the active byte is nonzero. A return of 1
marks the event handled and Lua does not see it. A return of 0 lets it go on to
Lua. PlayerParameter and TargetParameter clear the active byte in their
constructors (`0x0079A14E`, `0x008D8C1F`), so all their events go to Lua.

Slot 43 takes events other than `Executed`:

1. With flag `0x40000000` set, return 0.
2. Event `0x47` (Shown) calls slot 5 and returns 1.
3. Event `0x49` (Hiding) calls slot 6 and returns 1.
4. Any other event returns 0.

Slot 42 takes commands, by the command id at command `+0x78`. An id of 0 skips
the operator. The six `UICommands` rows 1 to 6 first pass the one-shot of the
linked section, which can drop a repeat before slot 42 runs
(`0x0053632D..0x005363FB`). In slot 42:

1. With flag `0x40000000` set, return 0.
2. With root `+0x3E0` mask `0x20` clear, return 1. The command is dropped.
3. Otherwise use the table. Ids outside 1 to 27 go to slot 32.

| Id | Command | Slot | Extra argument |
| ---: | --- | ---: | --- |
| 1 | `UICommands.Operate` | 8 | |
| 2 | `UICommands.Cancel` | 9 | |
| 3 | `UICommands.Close` | 10 | |
| 4 | `UICommands.Selection` | 11 | index at source `+0x480` |
| 5, 6 | `UICommands.SelectionChanged`, `SelectionChangedOnce` | 12 | index at source `+0x480` |
| 7, 8 | `UICommands.EnterMouseFocus`, `LeaveMouseFocus` | 13, 14 | |
| 9, 10 | `UICommands.EnterKeyboardFocus`, `LeaveKeyboardFocus` | 15, 16 | |
| 11 | `UICommands.EnterSelectorMouseFocus` | 19 | index at source `+0x490` |
| 12 | `UICommands.EnterSelectorKeyboardFocus` | 20 | index at source `+0x498` |
| 13, 14 | `UICommands.Function1`, `Function2` | 22, 23 | |
| 15 | `UICommands.Dropped` | 24 | dwords `+0x1C`, `+0x20`, `+0x24` of the object at event `+0x9C` |
| 16 | `NumberInputBox.ValueChanged` | 25 | |
| 17 | `UILuaCommands.PressEnter` | 26 | |
| 18, 19 | `UILuaCommands.MainMenu`, `Function1` | 32 | |
| 20, 21, 22 | `UIOperatorCommands.Close`, `OpenChild`, `Request` | none | returns 0 |
| 23 | `UIOperatorCommands.Reply` | 27 | |
| 24, 25 | `UIOperatorCommands.BeforeLuaInit`, `AfterLuaInit` | 28, 29 | |
| 26, 27 | `UIOperatorCommands.BeforeLuaShow`, `AfterLuaShow` | 30, 31 | |

The jump table is at `0x00695EC8`. Commands 4, 5, 6, 11 and 12 with a negative
index return 1 without a slot call. Every arm returns 1 after its slot call,
except that slot 32 supplies its own return value. The base body returns 0, so
unknown commands reach Lua. `UILuaCommands.Operate`, `Cancel`, `WidgetClose`,
`Selection`, `SelectionChanged` and `SelectionChangedOnce` carry ids 1 to 6 too
(`0x00F0F28F..0x00F0F50F`).

INFERRED. An active operator hides ids 1 to 17 from the Lua class of its form,
even when the slot body is empty. The operator speaks to Lua only through ids
20, 21 and 22, and Lua speaks back through ids 23 to 27.

Base bodies with an effect: slot 9 calls slot 10, and slot 10 (`0x00695F40`)
runs the close helper. Slots 13 and 15 forward to slot 17, 14 and 16 to slot 18,
19 and 20 to slot 21. Those three targets are empty.

## PlayerParameterWidget

Constructor `0x0079A100` keeps one control, `IconControl_MoveMode`, at `+0x20`.
It requests Visibility Visible and IconDatas 946. The class has no frame, event
or command work. The bars and numbers of this form are not written here.

Setter `0x0079A0A0(code)` is the only other entry:

- Code 5 requests Collapsed and leaves IconDatas alone.
- Any other code requests Visible, then IconDatas `946 + code` as decimal text
  (format `%d` at `0x00FC928C`).

Its only caller is `0x0058E29E`, in the position report case of the element slot
`0x0058E0C0`. The [report page](../actor/position-report-cadence.md#second-byte)
owns the two inputs, move state and second byte. The result is:

| Move state | Second byte | Code | IconDatas |
| ---: | ---: | ---: | ---: |
| 0 | 0 | 0 | 946 |
| 0 | not 0 | 1 | 947 |
| 1 | 0 | 2 | 948 |
| 1 | not 0 | 3 | 949 |
| 2 or 3 | any | 4 | 950 |
| other | any | 5 | unchanged, icon Collapsed |

Order and gates in `0x0058E1E9..0x0058E2AA`:

1. Four element gates must pass, else neither icon nor packet is handled.
2. If `0x005857A0` is true for the element, both inputs become 0.
3. The move state dword and the second byte as 0 or 1 are compared with the
   cache bytes at element `+0x212` and `+0x213`. No change means no icon write.
   A change first stores the low byte of the state and the second byte. The code
   is chosen from that low byte.
4. The operator is looked up as kind 7. Null skips the write.
5. The suppression bit, element `+0x26D` mask 1, is tested after the icon write.
   So the icon still follows the state while that bit stops the packet.

The cache belongs to the element and not to the form. The cache is updated even
when the operator is missing. INFERRED: a form that is created again shows 946
until the next change of state, whatever the current state is.

## PlayerInformationWidget

This is the own profile window. The operator has a second vtable `0x00FC7700` at
`+0x20`, the callback that the selector child uses.

| Offset | Content |
| ---: | --- |
| `+0x24` | PcSearch operator, from manager kind 2 |
| `+0x28` | `Button_Close` |
| `+0x2C`, `+0x30`, `+0x34` | `Button_SearchSetting` under `Label_Status`, `Label_Class`, `Label_Region` |
| `+0x38` | `TextBox_Comment` |
| `+0x3C` | selector mode: 5 status, 6 class, 7 region |

The PcSearch pointer is used without a null test. The Search window must
therefore exist when this window is built.

### Opening writes

Constructor `0x0068F200` reads the static own profile at `0x013430F8` and
writes, in this order:

| Control | Source and rule |
| --- | --- |
| `TextBlock_PlayerName` | profile name |
| `TextBlock_LocationName_2` | `@11023/i<place>`, see [location names](#location-names) |
| `TextBlock_LocationName_1` | `@11022/i<region>` |
| `TextBlock_Region_1` to `_4` | VisualOpacity 1.0 or 0.2 from bits 0, 1, 3, 2 of profile `+0xD0` |
| `TextBox_Comment` | profile text `+0x54` |
| `Label_Status:TextBlock_ButtonText` | caption by effective status, below |
| `Label_Class:TextBlock_ButtonText`, `TextBlock_ThreePoint` | saved class caption and its marker |

Effective status (`0x0086F6E0`) is 2 when profile byte `+0xDC` is nonzero, else
dword `+0xA8`:

| Status | Caption | Extra |
| ---: | --- | --- |
| 1 | `@11003` | |
| 2 | `@11004` | the status button gets IsEnabled false |
| 3 | `@11002` | |
| 4 | `@11005` | |
| other | saved caption, `@11003` at first | |

Routine `0x0068E910` sets the saved status caption to `@11003` and the saved
class caption to `@11057`, both with no marker. The first form constructed after
start runs it (guard at `0x0053B169`). The PhaseGame constructor runs it again
through `0x0055DFB0` and `0x00533B80`, so a new game phase resets both captions.

After the label writes the operator constructor copies eight selector vectors
from the PcSearch operator into its own working vectors at
`0x01342B70 + 16*mode`. Last, it stores the status button as the
[route recipient](../input/player-movement-command-origin.md#route-entry-construction-and-lifetime)
of the window through `0x0091DDC0`.

### Commands

| Command | Source | Action |
| --- | --- | --- |
| Operate | `Button_Close` | slot 10 |
| Operate | status, class or region button | set mode 5, 6 or 7, register the callback at `0x0134F550`, open child index 3 (`PcSearchSelectWidget`) |
| Cancel | `TextBox_Comment` | request focus on `Border_Comment`. The window stays open |
| Cancel | any other | slot 10 |

The installed form gives `TextBox_Comment` a MaxLength of `384b` and no
`AcceptsReturn`, so
[Enter adds no line](../input/text-input-services.md#enter-and-line-breaks).

Slot 10 (`0x0068F780`) saves and closes. No command of this operator discards.
The deferred close arm of the base slot 40 would close without a save, because
it skips slot 10 and this class has no slot 7. No setter call for it was found.
Slot 10 does this:

1. Copy the eight working vectors back to the PcSearch operator.
2. Pass the text at `TextBox_Comment` `+0x1758`, or an empty string when that
   pointer is null, to `0x00693290`.
3. Copy the live captions and markers to the saved ones.
4. Run the close helper.

`0x00693290` builds the new profile from a copy of the own profile:

- Raw status starts at 0. Each checked status row with a selector other than -1
  sets it, so the last one wins.
- Preferred classes are cleared. Each checked class row appends its selector, in
  row order. With none checked, the current class at profile `+0xBC` is used.
- Each region row with a selector other than -1 sets or clears its bit. The bit
  of the primary region cannot be cleared (`0x0086F770`).
- The comment is replaced.

The profile then goes out as map request `0x01DC` through `0x00874570`. The send
is attempted on every save, with no comparison against the old values. The copy
replaces the own profile only when that call returns nonzero
(`0x00693473..0x0069347F`). A nonzero return means local admission and not proof
that bytes left the client. The packet is on the
[wire contract page](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/search-recruitment-wire-contract.md)
and the send gate on
[player search requests](../net/player-search-request-lifetime.md#admission-of-a-new-request).
The window closes in either case.

### Own profile object

The own profile is one static object of `0xE0` bytes at `0x013430F8`. The row in
the Search window, this window and the `0x01DC` request all use it.

| Offset | Content | Writers besides the reset |
| ---: | --- | --- |
| `+0x00` | name | Search setup, from the name plate label of the element `0x004D86D0` returns. INFERRED: the own player |
| `+0x54` | comment | save |
| `+0xA8` | raw status | save |
| `+0xAC` | preferred class vector | save |
| `+0xBC` | current class | class Reply `0x00691540` |
| `+0xC0` | class level map | class Reply |
| `+0xCC` | primary region | none |
| `+0xD0` | region mask, bits 0 to 3 | save |
| `+0xD4` | location | Search setup, from the application `+0x04` dword of [SetMap `0x0005`](../net/seam-layout-staging.md) |
| `+0xD8` | grand company | none |
| `+0xDC` | party byte | Search setup, 1 when the group list `0x00578540` has another member. INFERRED: the party |

Search setup is `0x00691F30`, which runs at each open of the Search window. The
location value is for display and is not part of the request.

Reset `0x00691E80` empties the name and comment and sets raw status 1. It zeroes
current class, location, grand company and the party byte. The primary region
becomes dword `+0x20` of the options object and the mask becomes its bit alone.
INFERRED: that dword is the client language, 0 Japanese, 1 English, 2 German and
3 French. The class vector and the level map are not cleared. The reset runs
only inside Search setup, in two cases:

- Byte `0x01342BF9` is 0. `0x00690410` clears it for the first form constructed
  and in the PhaseGame constructor, so the first Search open of a game phase
  resets the profile.
- The [deferred `+0x798` gate](../net/s2c-018d-client-consumer.md#deferred-0x798-gate)
  of `0x018D` holds.

An ordinary second open keeps the comment, status, classes and regions.

The `0x01DE` consumer `0x004D0DA0` copies its record to `+0x2170` of another
object and not here. The accessor of that copy and the matching `0x01DB` sender
have no caller and no stored pointer. No path was found that asks a server for
the own profile. The first save of a game phase therefore starts from the reset
values and not from a stored profile.

With the reset values untouched the request carries an empty comment, the mask
bit of the primary region for values 0 to 3, status 1 and the current class as
the only preferred class. The class is 0 before the first class Reply. A nonzero
party byte makes the status 2 (`0x0086F833..0x0086F84A`). The own status rows
offer only 1 and 3.

### Own row of the Search window

Row 0 of `XmlDataMaker_PcSearchListPlayer` shows the own profile. Writer
`0x00690900` sets every attribute except the comment and `0x00691270` sets the
comment. The result rows use the same two functions with another data maker.

| Write site | When | Comment written |
| --- | --- | --- |
| `0x0069313B..0x0069316B` | every Search setup, before any search reply | yes |
| `0x0069168D..0x006916A8` | every class Reply | no |
| `0x00693484..0x006934B4` | save, when `0x00874570` returns nonzero | yes |

INFERRED: a change of zone or party while the Search window stays open does not
change the row, because the location and party writers run only in setup. The
grand company group of the own row is always Hidden, because nothing found
writes that field.

Selection on `ListBox_PlayerInformation` opens child index 4, this window. The
handler `0x006904D0` tests no readiness byte and no reply state.

## PcSearchSelectWidget

The selector child holds no choice data itself. It drives a callback object with
nine entries through the global pointer `0x0134F550`. The pointer is not tested
for null. The opener registers it before the child is built.

| Callback offset | Use | PlayerInformation answer by mode |
| ---: | --- | --- |
| `+0x00` | record vector | working vector of the mode |
| `+0x04` | reset | mode 6 only: catalog rows again, saved class caption `@11057`, saved marker 0 |
| `+0x08` | tree check mode | 2 for mode 5, else 0 |
| `+0x0C` | default caption, argument is the all-checked byte | below |
| `+0x10` | title | `@11042`, `@11043`, `@11032` for 5, 6, 7 |
| `+0x14` | reset allowed | 1 for mode 6 only |
| `+0x18` | caption and marker result | modes 5 and 6 write their label. Mode 7 writes nothing |
| `+0x1C` | child opened | mode 7: check the row of the primary region |
| `+0x20` | child closing | mode 7: repaint the four region opacities |

Default captions: mode 5 `@11003`. Mode 6 `@11006` when all rows are checked,
else `@11057`. Mode 7 by primary region 0 to 3 `@11069`, `@11070`, `@11072`,
`@11071`, and `none` above 3. The marker shows or collapses the
`TextBlock_ThreePoint` of the label. In mode 5 it always collapses.

The mode 7 repaint (`0x0068F840`) works on a copy of the own profile. It sets the
region mask to the primary region alone (`0x0086F970`), adds the bit of each
checked row and paints 1.0 or 0.2 from the result (`0x0068F8AE..0x0068F905`). The
label of the primary region therefore stays at 1.0 when its row is unchecked.

The PcSearch operator answers the same callback for its own selectors. That side
is on
[search native boundaries](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/search-recruitment-native-boundaries.md).

### Child life

- Constructor `0x0086F290` builds the tree, writes `TextBlock_SettingTitle`,
  calls callback `+0x1C`, sets `Button_Reset` to Hidden when `+0x14` returns 0,
  and stores `Button_Close` as the route recipient.
- Operate on `Button_Reset` calls callback `+0x04` and rebuilds the tree. Every
  Operate is then also given to the tree handler `0x00873760`.
- Slot 7 (`0x0086F1A0`) saves the row flags to the record vector and folds a
  caption: the text of the first checked row, plus a marker when more than one
  choice is checked. When all rows are checked, or none is, it uses callback
  `+0x0C` and marker 0. It then calls `+0x18` and `+0x20` and clears the global.
- Cancel is slot 10, so Cancel keeps the changed checks.

### Tree check modes

The tree handler accepts a source named `ToggleButton_TreeViewExpand` or
`ToggleButton_TreeViewChecked`. `IntData.Value0` is the row and `IntData.Value1`
the role: 0 expand, 1 checked. For role 1:

| Mode | Rule | Locator |
| ---: | --- | --- |
| 0 | Negate the row, copy to deeper rows below it, recompute the parent | `0x00873A6A..0x00873CBD` |
| 1 | Rows with children are ignored. Negate the row, clear every other row | `0x008738EA..0x00873A65` |
| 2 | As mode 1, but the row is always set, so a second press does not clear it | `0x0087398F..0x00873995` |

In modes 1 and 2 a row with children gets `visibility_checked` Collapsed and a
leaf gets `visibility_expand` Collapsed. In mode 0 a leaf gets
`visibility_expand` Hidden and rows with children keep both controls
(`0x008733EC..0x0087350C`). Of the two callbacks, only the status selector of
the own profile window uses mode 2. Neither uses mode 1.

That status selector has the rows at `0x0104DF70`: header `@11001`, `@11002`
with selector 3, and `@11003` with selector 1. The last is checked by default.
Statuses 2 and 4 cannot be chosen there.

## PcInformationWidget

This window shows another player from a search result. Name, region, status,
preferred class, Tell and Invite are on
[search native boundaries](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/search-recruitment-native-boundaries.md#selected-player-detail-region-status-and-preferred-class).
Constructor `0x008D9050` also writes:

- `TextBlock_LocationName_2` and `_1` by the [location rule](#location-names)
  (`0x008D93B4..0x008D9521`).
- `TextBlock_Comment` from profile text `+0x54`. When the config predicate
  `0x004B4ED0` is true, the text first goes through filter `0x00445BB0`.
- One row for each class and job, below.

### Class rows

Helper `0x008D8D90(classId, levelText, border, grid)` runs once per row. The
level comes from the profile map at `+0xC0` (`0x0086FA40`). The call for
Gladiator at `0x008D97A3` passes `Border_Gladiator` (`0x01063C30`) third and
`Grid_Gladiator` (`0x01063C20`) last. The helper finds the opacity target by
the last argument (`0x008D8E6E`, `0x008D8F1A`) and the visibility target by the
third (`0x008D8F92`).

| Condition | `Grid_<X>` | `TextBlock_Level_<X>` |
| --- | --- | --- |
| level above 0 | VisualOpacity 1.0 | Visible, text `%d` of the level |
| level 0 or less | VisualOpacity 0.2 | Hidden, text not changed |

| Condition | `Border_<X>` | Level text style |
| --- | --- | --- |
| row is the current class, profile `+0xBC` | Visible | `TBL_equippedItem` |
| any other row | Collapsed | `TBL_null` |

Rows in call order (`0x008D9790..0x008D99C7`):

| Id | Name | Id | Name | Id | Name |
| ---: | --- | ---: | --- | ---: | --- |
| 3 | Gladiator | 30 | Blacksmith | 41 | Fisher |
| 2 | Pugilist | 31 | Armorer | 16 | Paladin |
| 4 | Marauder | 32 | Goldsmith | 15 | Monk |
| 8 | Lancer | 33 | Leatherworker | 17 | Warrior |
| 7 | Archer | 34 | Weaver | 19 | Dragoon |
| 23 | Conjurer | 35 | Alchemist | 18 | Bard |
| 22 | Thaumaturge | 36 | Culinarian | 27 | WhiteMage |
| 29 | Carpenter | 39 | Miner | 26 | BlackMage |
| | | 40 | Botanist | | |

Read each name column from top to bottom. The seven jobs, 15 to 19, 26 and 27,
have no level text. Only their border and grid are written.

## Location names

Both profile windows map the location value at profile `+0xD4` in two steps:

1. `0x0086FF30` finds the place whose list holds the value. A place above 0
   gives `TextBlock_LocationName_2` the text `@11023/i<place>`.
2. `0x0086FE80` finds the region whose list holds the place. A region above 0
   gives `TextBlock_LocationName_1` the text `@11022/i<region>`.

A value that is in no list gives 0. The control then gets the empty string at
`0x01343758`, which is initialized from an empty literal. Region records are at
`0x0104D890`, 6 records of stride `0x54`. Place records are at `0x0104DA88`, 42
records of stride `0x1C`. Lists end at a negative value.

| Region | Place: location values |
| ---: | --- |
| 1 | 101: 133, 230, 134, 232, 140. 102: 128, 141. 103: 129, 204, 248, 260, 261. 104: 130, 205. 105: 135. 106: 139. 107: 131. 108: 132. 109: 235. 110: 137. 111: 200. 112: 236, 269. 113: 237, 270 |
| 2 | 201: 155, 206, 160, 234, 161. 202: 150, 162. 203: 151. 204: 152, 207, 247, 258, 259. 205: 153, 238. 206: 154, 208. 207: 157. 208: 158. 209: 159 |
| 3 | 301: 175, 209, 180, 233, 181. 302: 170, 182. 303: 171, 210, 249, 262, 263. 304: 172, 211. 305: 173. 306: 174, 240, 265. 307: 176. 308: 178. 309: 246, 254, 255 |
| 4 | 401: 143. 402: 144, 239, 250, 256. 403: 145. 404: 147. 405: 148. 406: 231. 407: 245, 252, 253. 408: 257, 267, 268 |
| 5 | 501: 190, 266. 502: 251, 264 |
| 6 | 601: 244 |

INFERRED: the location values are zone ids and the two text keys select region
and place names. The client data itself only gives numbers here.

## Open

- UNKNOWN: the callers and purpose of slots 33 to 39 and 41.
- UNKNOWN: who sets flag `0x20000000`, and who reads flag `0x10000000`.
- UNKNOWN: whether two forms of one operator name can be live together.
- UNPROVED: a computed or indirect use of the own profile object, of the
  `0x01DB` sender `0x00874750` or of the `0x01DE` record accessor `0x004BBE90`.
  Direct calls, jumps and stored absolute addresses were searched.
- UNPROVED: how the original server treated a `0x01DC` record. No sample of that
  request exists in the capture set.
- UNKNOWN: the art of icons 946 to 950, and which physical state each move state
  value stands for. The report page owns the state values.
- The PcSearch command slots are covered on the search page and not repeated.
- No live client was run. Focus, input admission, localization of the text keys
  and drawing are not observed.
