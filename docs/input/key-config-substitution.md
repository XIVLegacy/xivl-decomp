# Saved key text and slot substitution

The retail client keeps the player's key changes in one game store string and
resolves it against the `[@name=default]` slots of the `key_config` sheet while
it builds the binding document. This page records the text format, group
substitution, the focused control's capture write and the later save.

## Input and method

Retail `ffxivgame.exe` 1.23b (`2012.09.19.0001`), `15996808` bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs. Ghidra CLI decompilation and disassembly gave
the control flow, and the literals were read from the PE file bytes through
the section table. Tiers are STATIC (instructions or data), INFERRED and
UNKNOWN. Related pages are the
[movement command origin](player-movement-command-origin.md#configuration-text-and-substitutions),
the [sheet selector and reselect](escape-key-routing.md#sheet-selector) and the
client structs
[user config store](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/user-config-store-contract.md).

## Literals

STATIC. The scan and replace code compare against these strings.

| VA | Bytes | Use |
|---|---|---|
| `0x00FC3A48`, `0x00FC3A58` | `"[@` (quote, bracket, at) | Token opening |
| `0x00FC3A4C`, `0x00FC3A5C` | `=` | Name and value separator |
| `0x00FC3A50`, `0x00FC3A60` | `]"` (bracket, quote) | Token closing |
| `0x00FC3A54`, `0x00FC3A64` | `$` | Name marker |
| `0x00FC3944` | `"[@@]"` (six bytes) | Group marker |
| `0x00FC3A68`, `0x00FC3A6C`, `0x00FC3A70` | Three save path pieces, the token opening, `=` and the closing | Writer |

The quote characters belong to the token. A generated attribute reads
`Key="[@KeyMainMenu1$=Home]"`, so the quote before the bracket is the attribute
quote, and the same quoted form is what a saved text must hold.

## Where the text lives

STATIC. `0x00682A20` reads the string through `0x00443E70` with indices
`[2,8]` on the game store receiver, the record named `keyconfig` (Lua group 3
key 9), as the
[user config store contract](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/user-config-store-contract.md)
lists it. It is a string record with an empty default.

## Reading a group

STATIC. For group `j`, `0x00682A20` finds the start of the text, runs the scan
`0x006822E0` over it and then replaces tokens in the generated document.

- Start. `j = 0` starts at offset 0. For `j > 0` the loop at
  `0x00682B14..0x00682B9C` finds the group marker from the previous position
  `j` times and steps over its six bytes each time. When a marker is missing
  the start is the end of the text, so the group is empty.
- Scan `0x006822E0`. It finds the token opening from position 0 (`0x006823D0`).
  When the byte three after the opening is `@` the scan stops
  (`0x006823F3..0x006823FB`), which ends the group at the next marker. It finds
  `=` from that byte (`0x00682406..0x0068240C`), takes the name as the text in
  between (`0x0068242F`), finds the closing from the byte after `=`
  (`0x0068248B`) and takes the value as the text in between (`0x006824FC`). A
  token with no `=` or no closing is skipped. Every path resumes the search
  for the next opening from the first byte of the name (`0x00682830..0x0068284A`).
- Name key. When the name holds a `$` anywhere (`0x006824A0`, a last-position
  search of the one byte), its last character is erased (`0x006824BD..0x006824E0`).
  A name with no `$` is used as written. Names compare as exact strings in a
  `std::map` per group (`0x01340FC8 + 12 * j`).
- Default pass. `0x00682930` clears the map for a profile other than 1 (profile 1
  fills only an empty map) and runs the scan over the generated text with the
  insert flag. A name the map holds is replaced in token order, and a new
  name is inserted (`0x00682703..0x006827CE`). A later token can also clear
  an earlier entry through the [duplicate rule](#duplicate-keys).
  When `0x00682A20` receives param_4 0 and param_5 1 it first makes an extra
  `0x00682930` call with insert flag 1 and replace flag 0, before the call
  described here.
- Saved pass. `0x00682A20` then runs the scan over the saved text with both flags
  clear (`FUN_006822E0(j, text, 0, 0)`). A name the map holds takes the saved
  value (`0x00682587..0x006826DE`, erase then insert) and a name it does not
  hold is ignored (`0x0068270B` tests the insert flag).
- Replacement `0x006814B0`, run when the caller's replacement flag is set. It
  finds each opening, takes the name to `=`, drops a `$` the same way and
  replaces the span from the bracket to the closing bracket with the map value
  (`0x00681583..0x00681710`). The quotes stay, so a value lands as `Key="Home"`.
  There is no attribute escaping.

## Duplicate keys

STATIC. In the found-name branch, `0x006825B0` calls `0x00685BB0` to erase
the existing map node. The following length check at
`0x006825B5..0x006825BC` skips duplicate handling for an empty incoming
value. Otherwise `0x006825E6` parses the incoming value and `0x00682612`
calls `0x00681AD0` before inserting the replacement. The default and saved
passes take the same found-name path. An absent name takes the separate
insert-flag check at `0x00682703..0x0068270B` and does not search for a
duplicate.

The duplicate helper walks the remaining entries of the current group in
name order and parses each value with `0x00946CD0`. It tests key-code equality
at `0x00681B7D..0x00681B81`. Matching codes qualify when the three modifier
flags match or either name occurs in the set at `0x01340FE0`
(`0x00681B83..0x00681BDD`). The default pass adds names without a `$` to
that set at `0x00682811..0x00682823`. The helper clears the first qualifying
entry's value at `0x00681C0A..0x00681C14` and returns without scanning the
rest of the map.

The key parser checks the first space-delimited word against the 90
pointer-and-code pairs at `0x012E2D68` in file order
(`0x00946D43..0x00946D92`). The ordinary compare folds ASCII case
(`0x009D244E -> 0x009D2346`). `Return` and `Enter` both supply code 13.
The reverse lookup starts at ordinal 0 and stops on the first code match
(`0x00946F03..0x00946F14`). Code 13 first occurs at ordinal 4
(`Return`) and then at ordinal 5 (`Enter`). A capture of code 13
using that branch writes `Return`. The unmatched forward branch can
read a hex code or the first UTF-8 code point.
The modifier checks at `0x00946E1C..0x00946E66` read the incoming key text.

## What the save path writes

STATIC. `KeyConfig.Save` reaches `0x006819C0`
([command contract](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/keyconfig-save-command-contract.md)).
For `j = 0` and `1` it calls `0x006817F0`, which walks every entry of the map
in name order and appends the token opening, the entry's name (the key, with
its `$` already removed), `=`, the entry's value and the closing
(`0x00681878..0x00681910`). The caller appends a group marker after each
group at `0x00681A15..0x00681A1E`. A nonempty result goes to the string
setter `0x00443E00` with `[2,8]`, and the two documents are generated,
replaced from the map and parsed again (`0x006819C0`, loop over `0x0054F340`,
`0x006814B0` and `0x0054CAF0`). The text a retail save writes therefore holds
every name of both groups, including entries cleared by a steal. A token's
value can equal the value of an entry that a later token has yet to replace,
and the step clears at that moment. The fresh English profile-0 case has a
separate [write and replay check](#fresh-save-text).

### Stock Keyboard footer Save and Close

MEASURED. The [standard Keyboard form](player-movement-command-origin.md#selected-configkeyboardwidget-key-labels)
names its root `Window_ConfigKeyboardWidget` and selects
`ControlTemplate_Window_WINBasis` at decoded lines 18-20. Its unnamed
footer Button at line 128 sets `Command=UILuaCommands.Cancel`,
`Content=@1318` and `SqwtStyle=BTN_basis`. It supplies no local
`CommandTarget`, `CommandParameter` or `ClickMode`. The sibling at line
127 is the collapsed `KeyConfig_Saver` of type `KeyConfigControl`.

STATIC. The [ordinary Button Click](../resource/sqwt-command-parameter-consumer.md#button-mouse-source)
uses the declared command. The [root subscription](../resource/sqwt-command-parameter-consumer.md#subscription-gate)
can dispatch it after the native route reaches the owning widget. The
Keyboard LPB's `init` calls inherited `setCancelCondition()` with no
control name. Common `main/f58` subscribes `_widget` to
`UILuaCommands.Cancel` with argument 5. The Keyboard LPB's admitted
`processUICommandCancel` calls `sendControlCommand("KeyConfig_Saver",
"KeyConfig.Save")` before `closeWidgetDirect(self)`. The [LPB identities and
requests](https://github.com/XIVLegacy/xivl-client-scripts/blob/6647c2dcc07655ae3aeb0e7064c6105e19757e7d/docs/config-keyboard-widget-contract.md#cancel-and-toggle)
and [common wrapper](../resource/sqwt-command-parameter-consumer.md#desktop-reissue-and-actionmenu-subscriber)
pin the two explicit nil parameters and the leading nil context in
`widgetbaseclass_common` `main/f53` PCs 0-6.

STATIC. The nil-parameter path of the [WithNone pickup](../actor/auto-run-latch.md#typed-auto-run-ingress)
joins the leading-nil arm at `0x006EBEB4` and reaches `0x005355C0`
through `0x0075BAD0 -> 0x00535670`. The empty context uses the
receiver's current load index
at `[owner+0x98]` (`0x005355FA`). `0x00717650` calls processor slot `+4`,
cell `0x00FA0BF0 -> 0x00543700`, which builds the kind-0 record and
calls `0x00538AF0` at `0x0054374D`. The supplied name is nonempty.
The [name lookup](../resource/sqwt-name-lookup-cache.md#lookup-0x00537950)
at `0x00538B04` can take the current load's form name map
(`0x0053E480`) without a visibility test. `0x00538B16` casts the result
to `FrameworkElement`, and `0x00538B25` looks up the registered
command. On a successful cast and command lookup, `0x00538B4A`
invokes the command on `element+0xB4`. The alternate null target at
`0x00538B60` does not give that named receiver.

STATIC. [Explicit routed execution](../resource/sqwt-command-parameter-consumer.md#target-and-route)
checks the target's owner and gives the preview route first refusal.
It passes `(1,1,1)` to `0x0091E1C0` and applies no visibility filter
to the named target. The unhandled `Executed` event can reach
`0x00683E80` on the Saver. If that handler still sees the unhandled
event and exact command object `0x01340A98`, `0x00683ED4` sets handled
and `0x00683EDF` calls `0x006819C0` with the control's stored owner.

INFERRED. An admitted footer Click on the current Keyboard form can
reach Cancel and synchronously run the Saver before Lua requests the
owner close. It requires the current root subscription, the current
form name-map entry and the corresponding live control with its
stored owner. The common [close request and owner checks](../script/main-menu-command-route.md#community-menu-close)
still apply. The [authenticated `common/WINBasis.tpl`](../resource/sqwt-window-trigger-order.md#mainmenu-commonask-modal-show)
declares a Closing storyboard with `ApplicationCommands.DestroyWindow`
as its completion command at decoded lines 23-35 and a separate Cancel
sound at lines 69-71.
UNKNOWN. Actual native delivery, disk persistence, delivery of a
Closing event and finalizer timing remain open.

To reproduce, decode the two SQEX carriers with their basenames,
compare the decoded nodes and attributes, and replay the pinned
LPB calls. Use Ghidra CLI and LLVM objdump 21.0.0 on the pinned PE
to verify the pickup, processor and name-map gates above. Read the
dispatch table cells through the PE section table.

### Stock Keyboard preset confirmation and reset

MEASURED. These are the standard SQEX carriers under `client/sqwt`.
Decode each with its basename and compare the resulting markup. The parent
form's decoded identity is in the [selected Keyboard form contract](player-movement-command-origin.md#selected-configkeyboardwidget-key-labels).

| Relative path | Bytes | SHA-256 |
| --- | ---: | --- |
| `widget/ConfigKeyboardWidget.form` | 12617 | `bd003d64d8c135063bfc19e01986f8bdb82328bf8590ff46c1c15eda1fb660b5` |
| `widget/ConfigKeyboardAskWidget.form` | 2355 | `071b4a7312a8fbdef4693232ae8a1175be4cb2beaa6c70764f597ad124740b87` |
| `widget/ConfigKeyboardWidget.tpl` | 8557 | `5d5fcca1c4df415c4efbfbe25d84548d055384d267c5827179a40980ce123bc9` |

The Ask form decodes to 2347 bytes, SHA-256
`b5aecd362cb23aa3a98bcd301a93077d1881697445c95b17d57f3a05e5de9a7b`.
The shared template decodes to 8549 bytes, SHA-256
`6a10fb14936d5f8e3624bd3c79c2de6f05e6a20fc87522be12ba78122e9c8aaa`.
In the parent, `Button_TypeA` and `Button_TypeB` at lines 70-71 use
`BTN_basis`, `UILuaCommands.Operate`, and labels `@1495` and `@1496`.
Neither declares a local command target or parameter. The Ask form is a
separate `WIN_basis` modal in group 1, with `ControlTemplate_Window_WINBasis`
and the shared Keyboard template (lines 1, 5-6 and 11). Its `TextBlock_Text`
has placeholder `@1451` at line 20. At lines 28-30, the left Yes button
`Button_1` uses `@1007` and sends `Default` explicitly to the collapsed
`KeyConfig_Default`. The right No button `Button_2` uses `@1008` and sends
`UILuaCommands.Cancel` without an explicit target. Both use `BTN_basis`.
The collapsed control selects
`configtemplate_ask`.

STATIC. Decode the two LPBs from the [pinned script identities](https://github.com/XIVLegacy/xivl-client-scripts/blob/6647c2dcc07655ae3aeb0e7064c6105e19757e7d/docs/config-keyboard-widget-contract.md#resource-identities)
and read their 0-based `main/fN` PCs. Parent `main/f0` PCs 9-14 request
confirm conditions for the two names. `main/f1` PCs 1-8 select integer 0
for A and 1 for B. PCs 14-20 request
`openChildWidget("ConfigKeyboardAskWidget", self, true, choice)` on the
Desktop. Desktop connector `main/f536` PCs 0-9 gets this Keyboard's widget
index and forwards `openWidget(index, alias, nil, parent, true, choice)`.
The request requires the [current Desktop owner and load admission](https://github.com/XIVLegacy/xivl-client-scripts/blob/6647c2dcc07655ae3aeb0e7064c6105e19757e7d/docs/content-director-ui-contracts.md#openwidgetlocal-creation-request).
The connector is `client/script/n1635q/65rzqvun1635q_7vww57qvs.le.lpb`,
213487 bytes, SHA-256
`0f8ca1585bb97c40d36cbf120dd3f6fa6351927c4530e3fad76a71582af95425`.

STATIC. Ask `main/f0` PCs 0-8 register root Cancel, request logical focus
on `Button_2`, and set `Button_1`'s command parameter to `choice`.
PCs 9-16 request `@1494` for numeric 1 and `@1493` otherwise.
The [Window logical-focus callback](../resource/sqwt-window-trigger-order.md#itemselectwidget-modal-show-and-cancel)
at `0x00922B04 -> 0x0091DDC0` can retain the named input route before
Show. `0x0091E574..0x0091E5F9` can consult that route on a later root
focus request. Actual `Button_2` focus requires a current route and the
recipient's visibility and eligibility. The inherited Cancel path
(`widgetbaseclass_common` `main/f13` PCs 21-28, `main/f16` PCs 0-5,
`main/f17` PCs 0-3) requests `closeWidgetDirect(self)` on this child.
This LPB supplies no override of that path. The parent's footer has its
own [Cancel-to-Save path](#stock-keyboard-footer-save-and-close).

MEASURED. In [authenticated English block 0](../resource/sqwt-plain-text-reference-lookup.md#uistr-01-selected-english-backing-strings),
the resolved parent, question, and response references below are enabled.
Use cumulative row offsets in `0x0B4502B7` to extract one complete
obfuscated `str` frame per row from `0x0B4502B5`. Hash the decoded printable
ASCII body excluding its terminator.

| Row | Frame span | Body bytes | Body SHA-256 |
| --- | --- | ---: | --- |
| 1007 | `[1146,1153)` | 3 | `85a39ab345d672ff8ca9b9c6876f3adcacf45ee7c1e2dbd2408fd338bd55e07e` |
| 1008 | `[1153,1159)` | 2 | `1ea442a134b2a184bd5d40104401f2a37fbc09ccf3f4bc9da161c6099be3691d` |
| 1493 | `[8100,8136)` | 32 | `166d2a91d0b86d570dc8b60835ecd70bcb33ab15f44e55d6ab5e7e4c9e38ff1c` |
| 1494 | `[8136,8172)` | 32 | `28d7a22d5aaa9e64f83169477d9a086ad260e33e2474d738beae3a9f3600aba9` |
| 1495 | `[8172,8182)` | 6 | `4ab02626c2c724b96d3cc9029add8de15d835941075ebdc8652779824c9f81d7` |
| 1496 | `[8182,8192)` | 6 | `2c8e5c83aa8005df8e9ef4d34a25ea6cab72db8c88ad815312377eaad500664e` |

STATIC. Template lines 4-6 declare `TriggerDefault` for `Default`, then
`KeyConfig.Default` targeting the same `KeyConfig_Default` with parameter
bound OneWay to `TriggerDefault.RoutedCommandParameter`, then
`UILuaCommands.Cancel` with implicit target. In the pinned PE, the
matching command trigger at `0x009B11F0..0x009B1260` passes the incoming
record at event `+0x24` to property `0x01361AF4` (`RoutedCommandParameter`)
before calling the action pass. `0x009B1914..0x009B19B8` iterates the
eligible actions in storage order without testing the previous action's
success. `0x009B2B40..0x009B2B7E` uses an explicit action target when
present, else the original event source cast to `FrameworkElement`.
With the current name-bound target and a successful parameter write,
an admitted `Button_1` route can therefore reset and then issue Cancel
from the Ask. `Button_2` issues Cancel directly. The exact live event
source, binding settlement, first focus and physical key reach remain
conditional.

STATIC. The [reset receiver and profile selection](escape-key-routing.md#type-a-and-type-b)
require the unhandled `KeyConfig.Default` event and a nonnull Desktop
at `0x00683EFB`. `0x00683F0A` reads the first integer at event `+0x7C`.
`0x00683F14..0x00683F32` calls `0x00682930` with forced refill for groups
0 and 1: Type A supplies profile 0 (`key_config`), Type B profile 2
(`key_config3`). The receiver leaves the active sheet selector and
`input_mode` as they were. `0x00683F35 -> 0x00683DB0` walks the current
Desktop descendants. A matching `KeyConfigControl` cast at `0x00683E2C`
takes the refresh at `0x00683B40` and ends the walk down that branch.
A control with a retained alias and a matching map
entry calls `0x00682C40` at `0x00683BFA` before formatting KeyName.
That writer erases the old entry at `0x00682CFC` and can serialize and
reinsert it at `0x00682E37` or `0x00682FBE`. The Default receiver itself
does not run the Save writer.

INFERRED. Replaying only the Type A refill for the selected English
column over the [paired Window Y and Movement Z payload](#first-movement-forward-edit-save-text)
restores every alias and the shared no-modifier set at `0x01340FE0` to the
[fresh map](#fresh-map-replay). The two changed values are `KeyOperate2`
back to empty and `MoveCharaForward1` back to W. Applying the ordered
writer directly to that pre-refresh map produces the exact
[5128-byte fresh output](#fresh-save-text), SHA-256
`92ca738bdcf69bc0df56c0a2f05bc1e44cdf8b3763e7f917884cb032d192c075`,
including its retained modifier order. This replay clears both maps and
clears the shared no-modifier set as part of the group 0 refill before
consuming English profile 0 with flag 1. It
checks all aliases and compares the complete serialized output. The
[descendant refresh replay](#type-a-refresh-and-save-replay) covers later
rewrites for specified attached control sets.

Reproduce the form and text observations by decoding the named carriers
and exact enabled spans. Read the selected LPBs with the script decoder
and verify the typed event, action iterator, and reset and refresh
branches with LLVM objdump on the pinned PE. For the isolated refill
replay, use the English source and [ordered writer](#what-the-save-path-writes)
without taking the descendant refresh call.

### Type A refresh and Save replay

STATIC. The cursor at `0x00683DDD -> 0x00686800 -> 0x009952F0` takes
the owner's FrameworkElement child vector at `+0x260`
(`0x009952F8 -> 0x009298F0`) and copies it through
`0x009953A0 -> 0x00995320`. The embedded cursor table at `0x00FC3C58`
selects `0x00685150` and `0x00685180` for the read and advance slots.
Advance checks each snapshot entry against the current owner vector at
`0x006851CD..0x00685238`. It skips snapshot pointers absent from that
vector without checking visibility. `0x00683E0F..0x00683E34` refreshes
cast hits and walks the descendants of other children.

MEASURED. Decode the standard Keyboard form and its seven list makers
under `client/sqwt/common` with basename-keyed Blowfish. Form lines
77, 82, 87, 92, 97, 102 and 107 select these lists in declared tab order.
Each uses `listitem1` and resolves two `info1` and `info2` predicates per
row into the [authenticated `configkeyinfo.sml`](player-movement-command-origin.md#selected-configkeyboardwidget-key-labels).
None of the rows overrides `template` or `visibility`.

| Maker file | Carrier bytes | Carrier SHA-256 | Row count |
| --- | ---: | --- | ---: |
| `configkeyWindow.sml` | 2261 | `e904f3a14b12b70f3ca9bf70b328fa5fb19a0071bc680b6d548e7c8c39edc070` | 8 |
| `configkeyChara.sml` | 2316 | `c59747900a8b4fc2d84409564e18ba99ccb6f0d51c2a3a03f7bc8ff1cf380e50` | 8 |
| `configkeyCamera.sml` | 2989 | `319f16347ac7db9c4b7742a3c7175e3bd4a5adb7e1dbe31822213a7c0c7de10c` | 10 |
| `configkeyTarget.sml` | 7559 | `80db79856592254b066d84ebb85743021696c0a6be24c8a88b3ebd51bc3003d2` | 24 |
| `configkeyMainmenu.sml` | 5764 | `75b2bf4063d90db93d914779e72602512a8e6c272b9bdc422ada798c58b0dbbb` | 20 |
| `configkeyChat.sml` | 2176 | `76e17af5df2cccf2705646c98d0bd6a1fe018d4dc88b7543d2a9218a68c31820` | 7 |
| `configkeyOther.sml` | 8103 | `265fee9d06ed39aed22534f97a01b40b24a803732aecd2e3209d7ec104ae9b92` | 26 |

All 206 resolved predicates name distinct records and aliases. The final
six Window rows declare `table=1` in both info records. The remaining
records omit `table` and use constructor group 0 in the replay. The
resulting 194 group 0 and 12 group 1 names equal the sets in the fresh
English profile 0 maps. All the applicable info records omit `key` and `char`.
The first Camera primary supplies the two distinct shared ranges.

STATIC. `0x00683BDE` parses the currently found alias value before the
refresh invokes `0x00682C40`. The `char` attribute reads at
`0x006841CB..0x0068420D` require a nonempty attribute to populate the
local vector at control `+0x3A4`. The writer tests that vector at
`0x00682D10 -> 0x0097FD60`. An empty local vector sends the rewrite
through `0x00682E74 -> 0x00946EA0` and the `0x00682FBE` insertion,
independent of the shared Camera ranges. The reverse lookup picks the
first table spelling, or formats the key as a character if the table has
no match. For a nonzero key the writer appends active `Alt`, `Control`
and `Shift` suffixes in that order (`0x00682EA8..0x00682EFE`). The
zero-key branch at `0x00682EA4..0x00682EA6` leaves the value empty.

INFERRED. Replay the [forced Type A refill](#stock-keyboard-preset-confirmation-and-reset)
over the paired Window Y and Movement Z map, then visit only the named
controls in each case below. Each visited control must be attached, hold
its current stock group and resolved alias, and use an empty local
`char` range. Each matching row is rewritten once using the key parser
and name table above. The collapsed `KeyConfig_Default` and
`KeyConfig_Saver` have no alias to rewrite when their retained alias
length is zero (`0x00683B46..0x00683B4D`).

| Refreshed aliases | Text changes relative to the refilled map | Bytes | Ordered Save SHA-256 |
| --- | --- | ---: | --- |
| First Window row's two aliases | `KeyOperate1` uses `Return` | 5129 | `310196a221bc236d75ba02c94881e00ae103fbde3668edcc2b581e4fafb3d37a` |
| All sixteen Window aliases | Also `KeyUpFocus1` uses `Up` | 5129 | `c5a7770e45b9bebdaccb3c3d23e7313cb273232a971478ff1ee4b8fb0bccd0e0` |
| All 206 aliases | Also `ChangeCameraPositionReset1` uses `End Control Shift` | 5129 | `7ad43658be88fb04a88e8ee0d27f50e970c7f15b481d9dbb151dab8bf66bee80` |

The `Return` and `Up` substitutions preserve codes 13 and 38, and the
Camera substitution preserves code 35 with the same Control and Shift
flags. The refill has already restored W and the empty `KeyOperate2`.
Each complete two-group Save string preserves the 194/12 alias counts
and the 125/6 empty counts. A second replay against a fresh map checks
the saved replacement rules, clears zero duplicates, recovers every
serialized value and preserves all fresh gestures.

To reproduce, authenticate the maker carriers, resolve the 206 predicates
in row and slot order, and compare their group and alias identity with
the completed English column-12 maps. Use LLVM objdump 21.0.0 and the
PE section table to check the walker, writer and name table. Model each
named subset of attached controls over the refilled maps, emit the two
[ordered groups](#what-the-save-path-writes), and compare the complete
hashes and reparse results.

UNKNOWN. The actual attached set and effective info owners at native
Yes dispatch remain unobserved. Tab selection alone does not establish
that set. The [hidden-tab sample and queued activation](#shared-key-readiness-and-one-window-example)
can occur separately from visible realization. These outputs require
the named refreshed sets to remain the only sources of changes until
Save. Original-client caption delivery, file persistence and reopened
input behavior remain unobserved.

### Type B refill, refresh and Save replay

STATIC. The [same Default receiver](#stock-keyboard-preset-confirmation-and-reset)
uses profile 2 for the stock Type B question's parameter `1`. It calls
`0x00682930` for group 0 and then group 1 with force-refill set before
`0x00683F35` walks the current Desktop descendants. The refill uses
`key_config3`, and the walk uses the [same refresh writer](#type-a-refresh-and-save-replay).
The receiver leaves the selected sheet and `input_mode` unchanged. The
Ask action requests Cancel after Default. The separate stock Keyboard
footer requests [Save](#what-the-save-path-writes) and Close. For a
session already in mode 0, its Save substitutes the current alias values
into the selected profile-0 documents. It keeps profile-0 literal cells,
including rows 187 and 188, even when Type B supplies the aliases.

MEASURED. Authenticate `key_config3` from the installed retail resources
listed under [Retained source definitions](https://github.com/XIVLegacy/xivl-client-data/blob/0afc501eb939bdcd3a1ed2fa78ffb53ea492bb2e/docs/movement-binding-rows.md#retained-source-definitions).
Read English column 12 for each of the two enabled ranges, `(1, 262)`
and `(1001, 48)`. The selected cells yield 204 and 40 alias tokens in
generator order. The check uses these four resource pins.

| Resource | Bytes | SHA-256 |
| --- | ---: | --- |
| `0x01030559` | 1057 | `33a24238b929ae5f8ef8361e13c8a42775b3baff91ef95ac383b4506ef7a1f66` |
| `0x0103055A` | 67536 | `8f94c591f27de6e4fb4d420809d2c345e64b2af776ec9327e1047aaf0257fd5a` |
| `0x0103055B` | 16 | `c37ffebbfa8953dace4b22f6718212f2bca5b627b9f9fea32c130f45ee21733b` |
| `0x0103055C` | 4200 | `b24dca19775be26346abf1489cf991bb4e457065e092f8f8fc118b19244b1368` |

INFERRED. The forced Type B refill with an empty shared no-modifier set
produces 194 and 12 aliases, with 127 and 6 empty values. It clears zero
duplicate holders and leaves ten shared no-modifier names, equal to the
Type A set. The name inventories equal Type A's in each group. Before
descendant refresh, 45 group-0 and four group-1 alias values differ from
the Type A refill. Both resets restore `MoveCharaForward1` to W and empty
`KeyOperate2` from the paired edit case. Type B fills `KeyOperate1` with
`NumPad0`, `KeyCancel1` with `Back`, and `KeyCancel2` with `Decimal`.
The group-1 Left, Up, Right and Down focus primaries use `NumPad4`,
`NumPad8`, `NumPad6` and `NumPad2`, respectively.

INFERRED. Of the 206 stock alias controls, only two can change the
Type B refill's spelling when an attached control refreshes through
the observed empty local `char` range: Camera's
`ChangeCameraPositionReset1` writes `End Control Shift` in place of
`End Shift Control`, and Chat's `KeyStartChat1` writes `Return` in
place of `Enter`. Those replacements preserve code and modifiers.
Refreshing the sixteen Window aliases leaves the Type B Save bytes
identical to the refill.

| Spelling-changing stock aliases refreshed | Bytes | Ordered two-group Save SHA-256 |
| --- | ---: | --- |
| Neither | 5128 | `7ebd564db6e9e3882d3a1f662b3e641b83610bb4a72bb667800e94ac25141498` |
| Camera reset only | 5128 | `af96785da1b2b69351709be214bf2a2d9ee78d06418d4427078a188fc6bf56d3` |
| Start Chat only | 5129 | `b8a985b402e0be5d633182013e343cfe820da713fc89d7f938a4d41e4448a596` |
| Both | 5129 | `a4236ab7e9d2afae1803d4511623922b79e370ba1ede4c6a6fd47523cd926d76` |

INFERRED. Every row of this table replays against the fresh English
profile-0 maps with eleven transient first-duplicate clears in group 0
and zero in group 1. For example, inserting `ChangeCameraView1=Home`
first empties `KeyMainMenu1`. Its own later token restores it as
`Escape`. The replay reaches the exact saved value for every alias in
both groups. The duplicate checks run during ordered replacement even
though the final reconstructed maps contain the complete saved values.

To reproduce, use LLVM objdump 21.0.0 and the PE section table for the
reset and name table. Decode the pinned four `key_config3` resources and the
profile-0 resources in the [same definition census](https://github.com/XIVLegacy/xivl-client-data/blob/0afc501eb939bdcd3a1ed2fa78ffb53ea492bb2e/docs/movement-binding-rows.md#retained-source-definitions).
Replay source alias tokens in enabled row and slot order. Compare
inventory, empty count and the shared no-modifier set, then run the
first-name reverse lookup at `0x012E2D68` for each tested refresh scope.
The [stock maker join](#type-a-refresh-and-save-replay) places the two
spelling-changing controls in Camera and Chat. Serialize every alias in
name order with a marker after each group. Replay that text from the
profile-0 maps, count transient clears, and verify every final value.

UNKNOWN. The actual aliases attached at original-client Yes dispatch,
including hidden descendants, remain unobserved. The table conditions
apply to the retained alias controls and their local range state at
dispatch. A selected tab, tab visit, or visible caption cannot alone
establish those conditions. Physical Yes input, original on-screen
caption refresh, character file persistence and live routed input were
not observed by this replay.

## Group index

STATIC. `0x00553340` stores a group list at `P + 0x5C + 12 * P[0x78]` and
advances `P[0x78]` by one and the range vector position by two at
`0x00553A8C` and `0x00553A90` for each pair of the enabled-row range vector. The
generator `0x0054F340` selects the same list by `j`. So group `j` is the `j`th
pair of that vector. The
[first window alias defaults](player-movement-command-origin.md#first-window-alias-defaults-and-readiness)
and the [main menu route](../script/main-menu-command-route.md#decide-and-chat-input)
place the first pair, rows 1 to 262, in group 0.

STATIC. The [ExcelSubSheet request](player-movement-command-origin.md#named-source-result-and-row-blocks)
joins the block's enable key to parser `0x00CC3590`. LLVM objdump 21.0.0 of
the pinned PE shows the parser reading the response size in dwords at
`0x00CC35A8..0x00CC35B6`. It appends one dword to the sheet's `+0x44`
vector (`0x00CC35D0..0x00CC362A`) and advances the input offset by four
(`0x00CC368F..0x00CC36A4`). It also appends that dword to the subsheet
vector. The [Excel enable parser](https://github.com/XIVLegacy/xivl-client-structs/blob/d56c320b7eafb6347cc24070d747122260def59a/docs/achievement-sheet-loader.md#installed-definition-and-rows)
records the same ordered append on a different sheet.

MEASURED. The authenticated GameMaster `key_config` has one block whose
enable key is `0x0103016B`. Its sixteen bytes decode to ordered
little-endian dword pairs `(1, 262)` and `(1001, 48)`. Thus for this
completed source the vector assigns rows 1 through 262 to group 0 and
1001 through 1048 to group 1. This joins the order for that single block.
The [retained source definitions](https://github.com/XIVLegacy/xivl-client-data/blob/0954bdf30d5216855e5db35bd3b620934e6547dc/docs/movement-binding-rows.md#retained-source-definitions)
give the resource identity.

## When it runs

STATIC. A character game file load calls the store listener with group -1 and
key -1, which rereads the profile and parses the sheets again
([reselect](escape-key-routing.md#reselect)). The Lua string setter calls the
listener with its own group, and the listener acts only for group -1 or 0, so a
write to `keyconfig` alone does not parse again. `KeyConfig.Save` parses again
as described above.

## English profile 0 forward slot

STATIC. The character game file reselect applies here after the game master
has supplied the completed, admitted `key_config` result and the
`input_mode=0` selector has taken effect. Excel language 1 selects column
12 at `0x00553B79..0x00553B85`. The loader can fall back to column 3 for
an empty selected cell. The alternate master has a separate selector and
a different definition.
[Sheet selector](escape-key-routing.md#sheet-selector) and
[source readiness](player-movement-command-origin.md#first-window-alias-defaults-and-readiness).

MEASURED. Read the authenticated `key_config` definition `0x01030169` and
data, enable and offset resources `0x0103016A/0x0103016B/0x0103016C`. The
[retained source definitions](https://github.com/XIVLegacy/xivl-client-data/blob/0954bdf30d5216855e5db35bd3b620934e6547dc/docs/movement-binding-rows.md#retained-source-definitions)
give the paths, sizes, hashes and column framing. Read every row in group 0
(`[1,263)`) using the first enable pair and the consecutive cumulative ends
in the offset file. Decode all 16 fields in definition order using
little-endian signed dwords, one-byte Booleans and the length-framed
strings. Select field 12, using field 3 when field 12 is empty. Row 4
(data span `[1908,3061)`) has binding type 2, modifier field `**` and command
`RaptureCommands.MoveCharacter`. Both fields 3 and 12 put
`[@MoveCharaForward1$=W]` at comma position 2, counting from zero. This is
the only occurrence of that alias in the selected group. Type 2 emits
that position as `UpKey1` in the [axis binding](player-movement-command-origin.md#configuration-text-and-substitutions).

STATIC. LLVM objdump 21.0.0 of the pinned PE shows key parser
`0x00946CD0` looking up the text before the first space at
`0x00946D70..0x00946D92`. Read all 90 eight-byte pointer/code pairs from
`0x012E2D68` through the PE section table. No named entry returns code
`0x59` or `0x57`. If no name matches, the parser checks the `0x` string at
`0x0106D028` for a hex code, then reads the first UTF-8 code point at
`0x00946DE3..0x00946E0A` through `0x004461D0` and `0x00445850`.
This gives uppercase `Y` code `0x59` and uppercase `W` code `0x57`. The
three modifier outputs start clear and are set by matches for ` Alt`,
` Control` and ` Shift` at `0x00946E1C..0x00946E66`. Both letters alone
leave them clear. The case matters because lowercase `y` takes the same
fallback to code `0x79`, which is the table code for `F10`.

MEASURED. Split the selected binding cells into slots. Examine literal
slots and defaults from the right-hand side of `[@name=default]`,
including the key preceding any modifier text, the separate row modifier
field and hex key literals. No candidate in the enabled group supplies
code `0x59`, including modified key candidates. The sole type-1 text
binding is row 26's slash (`/`).
[Character binding route](../script/main-menu-command-route.md#decide-and-chat-input).

INFERRED. With the selected group available and no other saved override in
that group, a `keyconfig` string containing the single token
`"[@MoveCharaForward1=Y]"` replaces the row 4 default in `UpKey1`. The
group-0 scan admits the existing name after removing the definition's
`$`, and duplicate handling has no default `Y` holder to clear. The token
illustrates the reader input. The writer emits both groups as described
under [What the save path writes](#what-the-save-path-writes). This
reconstruction covers the selected source, one slot and one replacement.
Physical input, other saved entries, later groups and other profiles
remain outside the observation.

## English profile 0 Window tab defaults

MEASURED. With the standard Keyboard Settings resources, the Window tab is
the first declared tab (form line 75), without local Visibility or
SelectedIndex overrides. Its selected ListBox supplies eight ordered rows.
The first two rows' info objects omit `table` and retain constructor table
0 in the absence of a later table write. The last six info pairs declare
`table=1`. Reproduce by walking `common/configkeyWindow.sml` in source
order and resolving each `info1` and `info2` predicate against
`common/configkeyinfo.sml`.
[Authenticated SML carriers](player-movement-command-origin.md#selected-configkeyboardwidget-key-labels).

STATIC. The TabItem constructor at `0x009BB0F0` reaches the UIElement
constructor through `0x0096CA50 -> 0x00936190 -> 0x00938C80 -> 0x0092F640`.
The UIElement constructor supplies byte 2 at `0x0093C8AA` for Visibility
at `+0x158`. Helper `0x00973EF0` copies the byte at `0x00973F11`.
Thus this Window item takes the generic first-added Visible branch on a
fresh tab control when the constructor value survives to the items
callback. Focus and later visibility or selection writes remain separate.
[First visible tab](../resource/sqwt-tab-scroll-text-parts.md#tabcontrol).

### Generated token order

STATIC. Ghidra CLI and LLVM objdump 21.0.0 of the pinned executable show
`0x00553340` walking each enabled range in ascending row order
(`0x00553442..0x00553455`, `0x00553A71..0x00553A82`). A column-0 value
other than `**` appends a list node at `0x005534C7..0x005534DF`.
A selected binding cell other than `**` appends an entry to the current
node at `0x00553621..0x0055363D`. Generator `0x0054F340` starts at the
heads of those lists for group j (`0x0054F38D..0x0054F3F2`) and follows
their forward links at `0x00551E82` and `0x00551E98`.

Type 0 enters `0x0054F4BA`. The no-hyphen single-key branch emits the
selected cell as a verbatim quoted `Key` value at `0x0054F7E4`.
A cell holding `[@Name=]` is nonempty and emits a token with an empty
default. Type 2 enters `0x0054FC07` and emits nonempty comma slots in order
as separate quoted attributes. The row modifier field has its own
`Modifiers` attribute and stays outside the token value.
[Axis attribute order](player-movement-command-origin.md#configuration-text-and-substitutions).

MEASURED. In the authenticated standard `key_config`, all 310 enabled
rows have a nonempty column 12. No column-0 or selected binding cell is
`**`, so every row creates its own entry. Group 0 has 180 type-0 cells
consisting of one alias token and four type-2 cells with alias slots.
Rows 1, 2, 4 and 5 contribute 4, 8, 8 and 4 tokens respectively. Each
has eleven comma slots. Group 1 has 40 type-0 alias cells followed by
eight literal pad cells. No other selected cells or nonbinding fields
contain an alias token. Literal keys therefore contribute no map entry.

### Fresh map replay

INFERRED. A completed standard GameMaster source with English column 12,
profile 0 and an empty saved `keyconfig` string yields the values below
when the client gathers both default maps. The replay uses 204 tokens
and produces 194 names in group 0. The only repeated names there are
`KeyOperate1` and `KeyOperate2` (five tokens each) and `KeyCancel1` and
`KeyCancel2` (two each). Across all group 0 aliases, code 13 occurs only
in `KeyOperate1` and code 27 only in `KeyCancel1`. Group 1 has 40 tokens
and 12 names. Each repeated direction alias holds its own key code.
`KeyNextTab1` and `KeyPrevTab1` share code 9, but each occurs once and
takes the absent-name insertion path. The replay clears no other
holders in either group.

| Window row | Group | Primary alias | Secondary alias | Source rows | Final primary value | Key code |
| ---: | ---: | --- | --- | --- | --- | ---: |
| 1 | 0 | `KeyOperate1` | `KeyOperate2` | 10-19 | `Enter` | 13 |
| 2 | 0 | `KeyCancel1` | `KeyCancel2` | 20-23 | `Escape` | 27 |
| 3 | 1 | `KeyLeftFocus1` | `KeyLeftFocus2` | 1001-1006 | `Left` | 37 |
| 4 | 1 | `KeyUpFocus1` | `KeyUpFocus2` | 1007-1018 | `UP` | 38 |
| 5 | 1 | `KeyRightFocus1` | `KeyRightFocus2` | 1019-1024 | `Right` | 39 |
| 6 | 1 | `KeyDownFocus1` | `KeyDownFocus2` | 1025-1036 | `Down` | 40 |
| 7 | 1 | `KeyNextTab1` | `KeyNextTab2` | 1039-1040 | `Tab` | 9 |
| 8 | 1 | `KeyPrevTab1` | `KeyPrevTab2` | 1037-1038 | `Tab Shift` | 9 |

All eight secondary entries are present with an empty value and key
code 0. Only `KeyPrevTab1` supplies a modifier flag, Shift, in its
alias value. The other row modifier fields do not enter the map.

To reproduce, check the [source definitions and hashes](https://github.com/XIVLegacy/xivl-client-data/blob/0954bdf30d5216855e5db35bd3b620934e6547dc/docs/movement-binding-rows.md#retained-source-definitions)
for the definition `0x01030169` and its data, enable and offset files.
Walk both enable pairs and decode each row from its cumulative offsets
in definition order. For each group, walk the selected column in
row order and keep only the quoted tokens emitted by the two generator
arms above. Replay the [default and duplicate branches](#duplicate-keys)
from an empty map, retaining empty values. Compare key codes against the
PE name table and fallback rules, and keep the separate group maps
through the empty saved pass. This replay establishes the map contents
after the stated gather. The source completion order at first control
use, later writes and label rendering remain separate.
[Native label producer](player-movement-command-origin.md#selected-configkeyboardwidget-key-labels)
and [localized caption reader](../resource/sqwt-plain-text-reference-lookup.md#uppercase-d-prefix-and-native-key-labels).

### Fresh save text

INFERRED. Serializing the two [fresh maps](#fresh-map-replay) emits 194
tokens in group 0 and 12 in group 1, including 125 and 6 empty values
respectively. Both groups use exact ascending name order and each ends
with the six-byte group marker. The complete string is 5128 bytes,
SHA-256 `92ca738bdcf69bc0df56c0a2f05bc1e44cdf8b3763e7f917884cb032d192c075`.
All selected names and values are ASCII. The writer carries existing
values verbatim. In the selected column, row 65 supplies
`ChangeCameraPositionReset1$` with `End Shift Control`. Its saved text
retains that suffix order. The capture writer separately writes
`Alt`, `Control` and `Shift` in that order when each flag is set.

A file-backed replay decoded the authenticated data, enable and offset
resources and the PE's 90 name/code pairs. It checked complete type-0
alias cells and individual type-2 comma slots, then reapplied the
[default and duplicate rules](#duplicate-keys). A second pass read the
serialized bytes from their two group scopes and replayed the saved
replacement branch over the fresh maps with the same no-modifier name
set. It cleared no other holder and reproduced every fresh map value.
This result covers the stated completed source and the exact fresh payload.

### First Window secondary edit save text

MEASURED. In the authenticated English Layout0 column 12, rows 15-19
carry the empty unmarked alias `KeyOperate2`. Row 15 binds
`RaptureCommands.LogControlPressKey`, row 16 binds
`ApplicationCommands.Operate`, and row 17 binds
`ApplicationCommands.MoveFocus` with integer argument 9. Rows 15-17
use `**` in modifier column 4. Rows 18 and 19 also bind
`ApplicationCommands.Operate`, with Control and Alt in those cells
respectively. [Main Menu key bindings](../script/main-menu-command-route.md#key-bindings).

INFERRED. With the [fresh English profile 0 map](#fresh-map-replay), the
shared ranges populated and the first Window row's secondary TextBlock
holding focus, model an admitted unmodified Y KeyDown through the
[capture writer](#admission-conflict-and-write) at `0x00682C40`.
Group 0 has no other holder of code `0x59`. LLVM objdump 21.0.0 shows
the writer calling reverse lookup `0x00946EA0` at `0x00682E7D`. Its
90-entry scan reads codes from `0x012E2D6C` with stride 8, and has no
match for `0x59`. The lookup takes the character fallback. Only
`KeyOperate2` changes, from empty to Y.

The independent file-backed replay modeled the
[Save writer](#what-the-save-path-writes) at `0x006819C0` and
`0x006817F0`. The ordered two-group output is 5129 bytes, SHA-256
`3c950ffb5299fd71d282ad1b1732de643e0357973d691556f32f24180205acdb`.
Group 0 contains 194 aliases, including 124 empty values. Group 1
contains 12 aliases, including 6 empty values. Replaying the complete
output over the fresh maps using the native saved replacement rules
clears zero duplicate holders in either group and reproduces the
edited maps. The primary `KeyOperate1` value stays Enter.

To reproduce, decode the pinned data, enable and offset files through
the [fresh map recipe](#fresh-map-replay). Check code `0x59` against the
PE name table and all group 0 values before applying the single change.
Emit both groups in ascending name order, retaining empty values and
each group marker. Read the full output back in group order over a
fresh copy, using the same no-modifier name set and checking each
duplicate branch and final alias value.

UNKNOWN. Original-client input and focus settlement, Save and close
delivery, persistence, and reopening or dispatch with the edited map
remain unobserved.

### First Movement forward edit save text

MEASURED. The [first Movement row](../resource/sqwt-plain-text-reference-lookup.md#selected-english-movement-tab-captions)
selects `MoveCharaForward1` through `info1` at zero-based
`configkeyinfo.sml` ordinal 20. Its remark is empty. With the retained
constructor table, the primary uses group 0. In the authenticated
English Layout0 [forward binding](#english-profile-0-forward-slot),
`key_config` row 4, column 12, supplies it at zero-based comma slot 2
as `UpKey1` for `RaptureCommands.MoveCharacter`. The same row supplies
`MoveCharaForward2` as `UpKey2` with NumPad8.

MEASURED. The pinned PE name table has no entry for code `0x5A`.
No group 0 keyboard slot in the selected column supplies that code,
including literal keys and modified alias defaults. Neither the
[fresh group](#fresh-map-replay) nor the
[group with the Window secondary Y edit](#first-window-secondary-edit-save-text)
holds Z. In the selected column, code `0x57` occurs only at
`MoveCharaForward1`. Code `0x5A` is the inclusive upper endpoint of
the `0x41..0x5A` interval of the [Camera-supplied default range](#shared-key-readiness-and-one-window-example)
and is outside the shared `configkey` range.

INFERRED. With the ranges populated and retained, the current first
Movement primary TextBlock holding focus, and an admitted unmodified Z
KeyDown, the [capture writer](#admission-conflict-and-write) can replace
W with Z at `MoveCharaForward1`. The reverse name lookup at
`0x00682E7D -> 0x00946EA0` takes the character fallback. The Movement
info record supplies no local key or character range.

The independent replay modeled the [ordered Save writer](#what-the-save-path-writes)
and applied the native saved replacement rules over fresh maps in both
cases. Each complete output retained 194 group 0 aliases and 12 group 1
aliases, with zero duplicate clears on replay.

| Starting map | Bytes | SHA-256 |
| --- | ---: | --- |
| Fresh English profile 0 | 5128 | `2cfe10c664c58148f71b61836f768055dc683f159220d5886824b1bc9b9efbe9` |
| English profile 0 with Window `KeyOperate2=Y` | 5129 | `5c4da003b21e3b74e20beff3badc7dee78c46a1345f788c6a869d5e3f6fbcbcc` |

In each case only `MoveCharaForward1` changes from its starting map.
NumPad8 stays in `MoveCharaForward2`, the second run retains Y in
`KeyOperate2`, and group 0 has no W holder after the edit. The implied
row 4 substitution makes Z the primary forward key and keeps NumPad8
as secondary.

To reproduce, verify both starting maps and scan group 0's selected
keyboard slots using the [forward binding recipe](#english-profile-0-forward-slot).
Check the endpoint and PE name table, apply just the primary edit to
each starting map, and emit both ordered groups. Replay each complete
output against a fresh copy and compare every alias, the duplicate
clear count and both output hashes.

UNKNOWN. Original-client pointer focus, shared-range readiness at input
time, Save delivery, persistence and live movement after substitution
remain unobserved.

## Capture into the current alias map

MEASURED. The [standard Keyboard form and template](player-movement-command-origin.md#selected-configkeyboardwidget-key-labels)
give `ListBox_Window` a local `IsHitTestVisible=False`. The two
`KeyConfigControl` instances in each `listitem1` row declare
`Focusable=False`. Each selects `configtemplate1`, whose TextBlock at
template line 11 declares `Focusable=True` and `IsHitTestVisible=True`.
In the [child-first point query](../resource/sqwt-command-parameter-consumer.md#local-hit-flags-and-child-first-query),
the list's local hit flag applies to its own candidate after its children.

STATIC. The TextBlock input cell `0x0106E7C8` selects `0x0092EB90`,
the [press focus arm](sqwt-pointer-route.md#focus-on-press). Its primary
cell `0x0106E928` selects the IsTabStop getter `0x00936F50`. The TextBlock
constructor calls Control at `0x0095582B`, retaining that base's true
IsTabStop value. Its two local defaults at `0x00955964/0x00955971` set hit
visibility and focusability false before the markup writes. Template root
attachment `0x00936DF0 -> 0x009313C0` supplies the owning control as the
logical parent. INFERRED. A press hitting this TextBlock can focus that
leaf and put its KeyConfigControl on the ordinary [focused route](sqwt-button-local-focus-flags.md#null-route-and-the-stores-it-visits).
Current hit, geometry, enabled state, attachment and focus commit are required.

STATIC. The ordinary [KeyDown dispatch](keyboard-movement-bindings.md#routed-key-down-and-key-up)
at `0x0091D400` takes slot 38, cell `0x00FC3D3C -> 0x006838C0` on
the KeyConfigControl input interface at C `+0xB4`. After base handler
`0x0091F440`, `0x0068390A..0x0068391A` require clear handled and repeat
bytes through event `+0x10` and at event `+0x29`. The handler takes the
key from event `+0x2C` and Alt, Control and Shift from bits 0, 1 and 2 of
`[event+0x34]+8`. A hit in the name set at `0x01340FE0` clears all three
flags (`0x0068395E..0x00683986`). Keys `0x12/0x11/0x10` can preview a
modifier prefix with key zero at `0x00683A8A`. Ordinary KeyUp on cell
`0x00FC3D34 -> 0x00683840` restores the caption from retained key and
modifier fields. Neither modifier preview nor that restore writes the map.

### Admission, conflict and write

STATIC. The non-modifier arm calls `0x006834B0` at `0x006839BE`.
Normalizer `0x00680CF0` tests the local `key` vector at C `+0x394` when
nonempty, otherwise the shared `default_key` vector at `0x01340A74`.
On a miss it tests the local `char` vector at C `+0x3A4`. The range
matcher `0x0097FD60` returns the supplied code on a hit, or zero on a
miss. The capture arm admits a zero result only for raw Delete or
Backspace (`0x006834F4..0x00683508`). These keys reach the empty-value
write when their normalized code is zero.

STATIC. `0x00683410` calls the [duplicate matcher](#duplicate-keys) for a
nonzero code, with the control's `KeyTable`, current `replace` name and
three effective flags. Its final flag is 0 at `0x0068342E`. A matched
different name returns false at `0x00683475`. The caller issues
`KeyConfig.Duplicate` (object `0x01340B38`) at `0x00683573`. Cleanup
returns success to the event handler at `0x00683814`, so
`0x006839C5 -> 0x00683A8F` consumes the press by setting the byte at
event `+0x19`. The duplicate arm leaves the map, retained key and caption
unchanged. A rejected normalization issues `KeyConfig.InvalidKey`
(`0x01340BD8`) at `0x00683A11/0x00683A59`. A raw key in the shared
`configkey` vector at `0x01340A84` takes the branch that leaves the
event's handled byte as it was. A miss writes handled at `0x00683A16`.
The triggers at template lines 13-17 write help rows 1532 and 1531 on
the respective commands.

STATIC. The accepted branch calls writer `0x00682C40` at `0x00683489`
and formatter `0x00683110` at `0x00683498`. The writer requires a
nonempty retained `replace` name at C `+0x3B4` and a corresponding
entry in `0x01340FC8 + 12 * KeyTable`. It erases that entry at
`0x00682CFC` and inserts its replacement at `0x00682E37/0x00682FBE`.
Code zero writes an empty value. A code in the local `char` vector
uses `0x%02x` spelling. Other codes use the first reverse name-table match
or a character fallback through `0x00946EA0`. A nonzero value appends
the selected ` Alt`, ` Control` and ` Shift` suffixes in that order.
The map write is synchronous before the separate [save](#what-the-save-path-writes).
The [Type A and Type B Ask](escape-key-routing.md#type-a-and-type-b) refills
defaults. The [parent Cancel script](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/config-keyboard-widget-contract.md#cancel-and-toggle)
requests Save on the collapsed `KeyConfig_Saver` (standard form line
127) and then requests closure. Escape is a permitted default-key
operand for a focused capture.

### First Window secondary leaf and capture feedback

MEASURED. The standard `listitem1` template puts its secondary
`KeyConfigControl` in the third row column, whose width is `0.25*`.
That column's Grid uses an Auto column for a separator and a star
column for the Border containing the control (template lines 49-57).
The control declares `VerticalAlignment=Center` and `Focusable=False`.
Its `configtemplate1` TextBlock declares `Padding=4,2,4,2`, hit
visibility and focusability, with no explicit Width, Height or alignment
(lines 10-11). `TBL_keyConfigControl` has a `NULL` normal Frame in the
selected `common/default.style` at decoded line 3188. In the fresh map,
the secondary alias `KeyOperate2` has an empty `KeyName`.

STATIC. The [TextBlock measure override](../resource/sqwt-textblock-padding.md#textblock-measure-and-draw)
adds the Control insets after measuring the text. For the leaf hit,
primary cell `0x0106E87C` selects `0x0092B640`. It tests the actual size
at `+0x1B4/+0x1AC` and the applicable Visual clip from `+0x68`
(`0x0092B70A..0x0092B79A`). Its finite [point predicate](../resource/sqwt-number-input-button-frames.md#painted-dimensions-and-point-containment)
includes the left and top edges and excludes the right and bottom.
The full cell and the arranged leaf rectangle are separate. The
left press requires the admitted leaf as original source before
requesting focus. Its actual arrangement, hit and committed focus
remain conditions on the first key.

STATIC. `0x00F12629..0x00F12649` registers `KeyConfig.Message` from
literal `0x00FC39A0` on object `0x01340D18`. The accepted KeyDown uses
the map writer and caption formatter above, then the changed-key arm
can store the key code at C `+0x370` (`0x006835C7`). It clears earlier
modifier states as needed before the kind-0 `KeyConfig.Message` call
at `0x006836E5`, which uses the control's input interface C `+0xB4` as
the explicit target. The final modifier-property updates follow at
`0x00683700..0x006837FB`. The outer handler marks the press handled at
`0x00683A8F`. An admitted ordinary KeyUp formats the caption from the
retained fields at `0x00683892` or emits the zero-key caption at
`0x006838AE`. Its branches mark handled and issue no help command.

MEASURED. The selected `configtemplate1` command triggers issue Setter
requests on the Window's `TextBlock_HelpText`, declared at form line 123.
Duplicate supplies `@1532` and InvalidKey supplies `@1531` (template
lines 13-17). `KeyConfig.Message` binds `Text` to the parent control's
`KeyRemarks` (lines 19-21). The first Window data row's `remark` is
empty. `KeyConfig.ClearMess` omits the Text value (lines 22-24).

STATIC. The [named Setter search](../resource/sqwt-is-enabled-literal-setter.md#agreement-setter-target-lookup)
can reach the current help control through its parent fallback. Hover
and anchor routes can issue Message or ClearMess separately from
KeyDown (`0x00680DB9`, `0x00680E6E`, `0x00680F22`, `0x00680FDE`).

MEASURED. The [authenticated English text block 0](../resource/sqwt-plain-text-reference-lookup.md#uistr-01-selected-english-backing-strings)
holds both error rows as complete obfuscated frames with nonempty
printable ASCII output.

| Row | Data span | Text bytes excluding NUL | SHA-256 of text bytes |
| ---: | --- | ---: | --- |
| 1531 | `[8854,8882)` | 24 | `82b1d356540bc500313c9b74f08451c74a2f0fde1080bb8aba54ece3ab3dd0fe` |
| 1532 | `[8882,8932)` | 46 | `66ee5b5b3e5438a79d13d8df80e23c087c240b29c89cf4229fc8b89325fba993` |

INFERRED. With the fresh English map, current ranges and focused
secondary leaf, `W` is a duplicate of `MoveCharaForward1`. It consumes
the press, preserves both values and requests row 1532. `Y` has no
other holder in group 0, so it replaces `KeyOperate2`, writes the
literal caption and requests the empty remark. Unmodified top-row `1`
misses the default range and hits `configkey`. It requests row 1531
without setting the handled byte in this branch. Actual presentation
requires the current help target and an effective Text write.
Propagation beyond this control remains unknown. The accepted alias
and caption writes precede the separate Save and binding reparse.

### Shared key readiness and one Window example

MEASURED. In authenticated `common/configkeyinfo.sml`, only info ordinal
0, `MoveCameraUp1`, supplies `default_key` and `configkey`. The former
includes the inclusive range A through Z and Escape. The Window tab's
info pairs omit the local `key` and `char` attributes. The first Camera
row's `info1` resolves to that header, with neither a row visibility
override nor a template override. Its carrier `common/configkeyCamera.sml`
is 2989 bytes, SHA-256
`319f16347ac7db9c4b7742a3c7175e3bd4a5adb7e1dbe31822213a7c0c7de10c`.
The basename decode yields 2981 bytes, SHA-256
`c3ecc2e44626f34b0b0c847a73a95a8ba279fa4b37f2f5e24edc5b265ac1e79d`.
Standard form line 87 binds its maker to `ListBox_Camera`.

STATIC. After resolution of that KeyInfoSource, `0x00683F70` reads the
two nonempty attributes and calls the key-range parser `0x0097FE70`
at `0x0068416D/0x006841BC` to populate the shared vectors.
The parser clears the prior vector at `0x0097FEDE`. It splits on spaces
and hyphens from `0x010762D8/0x010762DC`, reads key names through
`0x00946CD0` at `0x00980010/0x0098005B`, and encodes finite range
endpoints with a `-1` separator at `0x009800B3..0x009800CF`.
The matcher admits both endpoints at `0x0097FE2D..0x0097FE3B`.

MEASURED. Replaying the installed tokens with the PE name table gives
67 distinct default codes from 17 tokens. They are `0x08`, `0x09`,
`0x0D`, `0x1B`, `0x2D` and the inclusive intervals `0x20..0x28`,
`0x41..0x5A`, `0x60..0x6E` and `0x70..0x7B`. The three `configkey`
tokens cover 23 distinct codes, `0x30..0x39`, `0x6F` and `0x7C..0x87`.
Code `0x59` (`Y`) belongs to the default vector only.

STATIC. The [hidden-tab ItemsSource queue](../resource/sqwt-listbox-constructed-parts.md#emote-list-initial-focus)
can run refresh `0x00964580` even before the usual nonzero viewport check
at `0x00964986`. The first eligible row's measurement path
`0x00964796 -> 0x009620C0` sets a sample container's DataContext and
template at `0x0096222A/0x00962233`. UNKNOWN. Whether that Camera sample
materializes the control, resolves its KeyInfoSource and calls
`0x00683F70` before the first Window-tab key press remains open.

STATIC. KeyConfigControl construction reaches DependencyObject
`0x00912DB0` through `0x009405EB`, requesting an [activation vector](../resource/sqwt-window-trigger-order.md#registration-and-queued-activation)
append at TLS context `+0x20D8` (`0x00912E95..0x00912E9F`). Primary
slot `+0x28` (`0x00FC3DF4 -> 0x00684400`) calls `0x00683F70` at
`0x006844B4`. The KeyInfoSource setter can also call it at `0x00684371`
when the control's activation bit (`+0x20` mask 1) is already set.
In the [regular update](../resource/sqwt-double-animation-clock.md#timer-dispatch-order-and-lifetime),
`0x004B3DCC` enters keyboard dispatch before `0x004B3DD4` enters
the SQWT update. Within `0x0093D6C0`,
`0x0093D730` drains activation through `0x00910CD0` before
`0x0093D853` drains list work through `0x009654D0`. The late exit
at `0x0093D9D1..0x0093D9D8` can return without rechecking the
activation vector after list work. Thus a list sample built in that
pass may enqueue its controls after the activation pass. Neither
initial load nor the first Window paint establishes that the Camera
row's effective KeyInfoSource has populated both shared ranges.

INFERRED. Given the [fresh English profile 0 map](#fresh-map-replay),
the shared key range already populated, and the first Window row's
secondary TextBlock owning focus, an admitted unmodified `Y` KeyDown
replaces the existing empty `KeyOperate2` value with `Y`. Rows 15-19
omit the name's `$` marker, so the default scan adds the alias to the
no-modifier set. Code `0x59` is in the allowed range and has no holder
in that [selected group](#english-profile-0-forward-slot). The unmodified
primary `KeyOperate1` entry is preserved. No current focus, key press,
effective caption draw, file save or live binding substitution was observed.

Reproduce the native intervals with Ghidra CLI and LLVM objdump 21.0.0 on
the pinned PE. Decode the named SQWT carriers with their basenames and
replay the selected token framing using the source definition above.

### Camera activation and return to Window

MEASURED. The same standard form's `TabControl_ItemList` (decoded line 74)
has eight direct XML tabs. `TabItem_Window` is index 0 (line 75) and
`TabItem_Camera` is index 2 (line 85). Both use `TBI_basis`, declare
`Focusable=False` and `MinWidth=64`, and omit a local template or hit
margin. The form and its two template imports declare no
`UILuaCommands.TabChanged` or `SelectionChanged` trigger. `ListBox_Camera`
at line 87 declares Height 260, `LIB_basis`, the Camera maker's
`/root/config` binding, `ItemTemplate=listitem1` and
`SqwtDefaultTemplateSelector`.
[Selected Camera captions and info rows](../resource/sqwt-plain-text-reference-lookup.md#selected-english-camera-tab-captions).

INFERRED. An unhandled left release routed from the arranged Camera or
Window header can select its index through the [ordinary tab route](sqwt-tab-header-selection.md#release-to-selectedindex).
Effective enable, current attachment, modality and the hit still qualify
that route. The [content swap](sqwt-tab-header-selection.md#write-order-and-content-swap)
calls the visibility setter at `0x009BBC89` with Visible for the added
tab content and at `0x009BBCF9` with Hidden for the removed content.
No matching press, focus or Lua selection callback is needed for this
selection write. The visibility change alone does not realize a row.

STATIC. With nonzero viewport height and a generator, the [realized list
pass](../resource/sqwt-listbox-constructed-parts.md#finite-visible-range-predicate-and-search-qualification)
admits a nonnull first row when the pass visits index zero, even with
the range filter enabled (`0x00964C9C..0x00964C9E`). The new container gets the row DataContext
through `0x00964E91/0x00964E9D` and the template through
`0x00964EAA -> 0x00960570`. The latter takes the [row selector's default
template branch](../resource/sqwt-xpath-data-sources.md#items-controls)
when there is no row override. INFERRED. On the populated Camera list,
`listitem1` can then bind the primary control's effective KeyInfoSource
to the exact `MoveCameraUp1` record through `info1`. The source and
template lookup must succeed on the realized container.

STATIC. `0x00683F70` requires a nonnull holder at control `+0x380`
(`0x00683F99..0x00683FA1`). With that exact info record, the shared
range calls above follow the caption request at `0x006840BA`. The
current info record and callback completion qualify range readiness.
A selected header or a caption alone does not establish that completion.
The return selection hides the Camera content through `0x009BBCF9`.
The KeyConfigControl destructor decrements a positive count at
`0x013406F8`, and a resulting zero clears the shared default range
(`0x006820B1..0x0068210F`). Continued membership of `Y` in that range
after return is a premise for the Window capture above. No ordinary UI
readiness query was identified. A scan of file-backed `.text` for the
two range-vector addresses and their begin and end fields found direct
references in the range parser callers, key admission, invalid-key
handling and teardown. Indirect references were not excluded.

UNKNOWN. The first settled viewport, effective binding and callback
delivery for an actual Camera click, and which controls survive the
return to Window before its focused key input.

## Open

- UNKNOWN. Whether another path writes the persisted text.
- UNKNOWN. Whether a missing character game file calls the listener.
