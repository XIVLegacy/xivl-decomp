# Retainer menus, hire dialog and transfer gates

This page records what the retail 1.23b client scripts offer in the retainer
menus, what the hire NPC asks and expects back, the retainer name box limits,
and the client-side transfer predicate. These are script behaviours. What a
server accepts is UNKNOWN throughout.

## Inputs and method

The inputs are installed LPBs under `client/script/`, decoded with
`xivl-client-scripts:tools/retail_script.py`. The menu flags and the trade
result method were also checked in the `unluac --disassemble` listing. Each
SHA-256 matches `xivl-client-scripts:manifests/retail_lua_coverage.json`.

| Script below `lua/scripts/` | LPB SHA-256 |
|---|---|
| `chara/npc/retainer/ordinaryretainer` | `6a4f294b87800cc48ec153542735aa5be8db9db42f548dba7477a9bb974b5224` |
| `chara/npc/object/retainerfurniture` | `b68fd6cc4ff042037e74c061dd80c4d3b7456b4d8f851491bd3f2794c885bbff` |
| `chara/npc/object/retainermeetingspace` | `c0a354d84fe61d8de5400114131af691a20d3034624f0589d90cba1ad27e4c1f` |
| `chara/npc/populace/populaceretainermanager` | `633d55a1b31c92cff85d0948a2d08f23ee256b111088e781ae4dd974cf7b2d0a` |
| `widget/ask/retainernamingwidget` | `e3fe5db48c6eb5921681a0c86180e38bac19230157fce70711bd091b186bbf53` |
| `widget/retainertradewidget` | `991a6295b086edb1d661699fe47cdfabf23c7153bcf0b209e44847a1501b4648` |
| `widget/desktopwidget_connector` | `0f8ca1585bb97c40d36cbf120dd3f6fa6351927c4530e3fad76a71582af95425` |

English text comes from the client-data exports `xtx__text_ui.csv`
(1284564 bytes), `populaceRetainerManager.csv` and `worldMaster.csv`.

SHIPPED marks a script or sheet reading. INFERRED marks a stated join.

## Retainer menu

SHIPPED. The three `eventTalkRetainerMenu` methods call
`worldMaster:askRestrictChoices` with title row 6321 and one Boolean per
choice. A false flag hides the choice. The method maps the chosen position to
its own return code. Choice `n` uses row `6321 + n` (INFERRED from the row
text).

| Position | Row text | Return | Summoning bell | Ordinary, mode other than 2 | Ordinary, mode 2 | Meeting space |
|---:|---|---:|---|---|---|---|
| 1 | Exchange items. | 1 | yes | yes | yes | yes |
| 2 | View and manage bazaar contents. | 2 | yes | yes | yes | yes |
| 3 | Adjust bazaar modeling settings. | 7 | yes | yes | yes | yes |
| 4 | Set your retainer's wage. | 4 | no | no | no | no |
| 5 | Release your retainer from service. | 3 | yes | no | no | no |
| 6 | Dismiss your retainer for now. | 5 | yes | yes | no | yes |
| 7 | Dispatch your retainer to the market wards. | 8 | second argument | no | no | no |
| 8 | Finish managing your retainer. | 6 | absent | yes | yes | yes |

Signatures differ:

- `RetainerFurniture.eventTalkRetainerMenu(self, A1, A2)`: `A2` is the flag
  for position 7. `A1` goes to the release confirmation.
- `OrdinaryRetainer.eventTalkRetainerMenu(self, mode, A2)`: `mode == 2`
  selects the second ordinary column.
- `RetainerMeetingSpace.eventTalkRetainerMenu(self, A1)`.

A nil or non-positive selection returns 0. Code 3 is returned only when the
release confirmation returns true; otherwise the menu is shown again.

### Wage is not reachable

SHIPPED: all four columns hide position 4. `RetainerPaymentWidget` sets rows
6701, 6702, 6703 and 6401, which are empty in the Japanese, English, German
and French columns of the sheet; the Chinese column has text.
INFERRED: these menus do not offer retainer wages in the non-Chinese client.

### Release confirmation

SHIPPED. The bell opens `Ask/RetainerDismissalWidget` and returns true only
for result 1. The ordinary and meeting-space methods ask row 6334 ("Your
retainer still has some of your possessions. All items and gil will be
lost. ...") when their argument is true and row 6331 otherwise, with two
answers. Their menus hide release, so those two prompts are not reached from
these methods.

### Modeling toggle

SHIPPED. `eventTalkRetainerMannequin(mode)` asks row 6345, "Disable bazaar
modeling?", when `mode == 1` and returns 2 on Yes. For any other mode it asks
row 6342, "Enable bazaar modeling?", and returns 1 on Yes. Any other answer
returns `mode` unchanged. INFERRED: 1 means enabled, and the result is the
requested new state.

### Calling a retainer with an open bazaar

SHIPPED. `RetainerFurniture.eventPushRetainerCallCaution` asks `worldMaster`
row 49066, "Summoning a retainer with an open bazaar will close that bazaar
and end any remaining stand lease. Summon this retainer?". It returns 1 on
the first answer and 0 otherwise.

## Hire dialog

SHIPPED. Methods of `PopulaceRetainerManager`. Row numbers are in
`populaceRetainerManager`. Actor class 1001184 uses a second set of rows for
some lines.

| Method | Prompt | Result |
|---|---|---|
| `newEventTalkStep1(flag)`, greeting line only when `flag == false` | Row 154 menu; row 155 explains, row 156 hires | 1 for hire. Any other exit plays the break line and returns -1. |
| `eventTalkStep2()` | Row 36: choose yourself, any one, or think longer | 1 to 15 for a chosen clan (row 124 list), 0 for any one, -1 after the break line |
| `eventTalkStep22()` | Row 124 clan list only | The list selection |
| `eventTaklSelectCutSeane(cutscene, c1, c2, c3, c4, c5)` | Fades, plays the cutscene with the five candidates | The cutscene's second result. A negative result ends the talk turn. |
| `eventTalkStep4(candidate)` | `Ask/RetainerNamingWidget` | The name string, or `""` when the result is not a string |
| `eventTalkStepFinalAnswer(candidate)` | Row 48 with Yes (row 49), Start again (51), Think a little longer (52) | 1, 3 or 4. Nil becomes 3. On 4 the method plays the break line itself. |
| `eventTalkStepFinish()` | Row 55 or 115 | None |
| `eventTalkStepBreak()` | Row 56 or 116 | None |
| `eventTalkStepError(mode)` | Mode 1: row 57 or 117. Mode 2: row 58 or 118. Else the break line | None |

Row 57 reads "Oh, I'm afraid I cannot allow you to hire any more retainers. I
have other clients to consider, you see?". Row 58 asks the player to come
back when the NPC is less busy. So mode 1 is the hire-limit refusal and mode 2
is a busy refusal. The scripts do not state the limit.

## Retainer name box

SHIPPED. `RetainerNamingWidget` serves retainers (second argument to
`initAsk` present, prompt row 6601) and companions (absent, row 6610).

| Case | `MaxLength` | Accepted input | Decide enabled when |
|---|---|---|---|
| Retainer, not Chinese | `24b` | `A-Z a-z` | Lua byte length is at least 3 |
| Retainer, Chinese | `24b` | Alphabet and numbers, with the text box's accept list | Width 3 to 16 (ASCII 1, three-byte character 2) and `IsValidFirst` not false |
| Companion, not Chinese | `18b` | `A-Z a-z` | Byte length at least 3 |
| Companion, Chinese | `18b` | As the Chinese retainer case | Width 3 to 12 and `IsValidFirst` not false |

The table gives the properties the script sets on the text box. How the native
control parses or enforces the accept list was not traced.

Decide asks row 6606, "Accept X? You will not be able to change this later.".
The returned string passes through `DesktopWidget.convertNameText`: outside
Chinese it uppercases the first letter and lowercases the rest. Cancel
returns -3, which the hire method turns into `""`. The lobby rename dialog is
a different path, described in
[name entry](../input/character-name-entry.md#retainer-name-dialog).

## Exchange window gates

SHIPPED. `RetainerTradeWidget` lists 1 to 3 are the retainer's ordinary,
crystal and money tabs; 4 to 6 are the player's.

A row is not selectable (`canTrade` 0) when the item is dealing
(`_isDealing`), attached to a deal (`_isAttached`), equipped
(`_isEquipping`), or a guild point. Money tabs show only gil and guild
points; the other tabs hide both. These refusals show no message.

`canTransfer(package, slot, count, owner)` with owner 4 means retrieve and
owner 1 means entrust.

| Case | True when |
|---|---|
| Retrieve, package 1 | Player package 1 free space is not 0 |
| Entrust, package 1 | The retainer slot at the retainer bag capacity is nil |
| Retrieve or entrust, package 100 | `count <= stackMax - n`, where `n` is the destination stack of the same catalog id, or 0 |

Both package 1 tests ignore room left in partial stacks.

`getAskResult` returns `(31 or 32, package, slot, count)` whether
`canTransfer` is true or false. The predicate only decides whether the widget
sets `waitplayerupdate` and `waitretainerupdate` (prototype `main/f50`).
The selection therefore reaches the caller even when the client predicted
failure, and a server has to apply its own checks. The publication that
releases the waits is in
[retainer item storage](../net/retainer-item-storage.md#refresh-and-packet-ordering).

## Open items

- Server limits: retainers per character, bag and bazaar capacity, name
  uniqueness and reserved words.
- The text shown by the `Ask/RetainerDismissalWidget` form.
- Which event drives ordinary mode 2.
