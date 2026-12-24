# Player trade refusal texts and client gates

This page records what the stock client itself refuses in a player-to-player
trade, what it does not check, and which WorldMaster text rows describe the
trade refusals and outcomes. The window's local edit loop, reply strings,
item and gil editors and command operands are in
[xivl-client-scripts' player trade lifecycle](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/player-trade-lifecycle.md),
and item publication is in
[Player trade item publication](../net/player-trade-item-publication.md).

## WorldMaster rows

MEASURED. These are rows of `worldMaster.csv`. The meanings are paraphrased
from the English column.

| Row | Meaning | Substitutes |
| ---: | --- | --- |
| 25037 | Another character asks to trade with you | name |
| 25038 | Your trade request fails | none |
| 25039 | The trade is complete | none |
| 25040 | The trade has been canceled | none |
| 25041 | You cancel the trade | none |
| 25042 | Target too far away or unable to trade | none |
| 25043 | You cannot trade with yourself | none |
| 25044 | Target is unable to trade | none |
| 25045 | You may only trade with one person at a time | none |
| 25046 | You are unable to trade an item to a character | item, count, name |
| 25101 | You ask a character to trade | name |
| 25102 | Trade not completed: only one of a selected item can be held | none |
| 25199 | Damaged items cannot be traded | none |

Row 25102's English cell names the one-only case. Its Japanese cell says only
that an item cannot be received, and its French cell also names a full
inventory, so the row is not evidence that it is limited to unique items.

The parameter binding of the substituting rows is not decoded here. The rows'
wording gives their likely use (INFERRED): 25042-25045 and 25038 refuse an
offer, 25040 and 25041 are the two sides of a cancel, and 25102, 25199 and
25046 refuse an item or a settlement.

## The client does not raise these rows itself

STATIC. None of the thirteen IDs occurs as a number constant in any of the
2671 retail LPBs. A constant search of `ffxivgame.exe` finds no `.text`
immediate with any of these values. Some values, such as 25101 and 25199,
occur in data sections, where this page assigns them no meaning.

INFERRED: the server selects and sends each of these lines. An ID built by
arithmetic or read from a data table would not be seen by either search, so
this is not a complete negative.

## Offer gates

STATIC BYTECODE. Two `DesktopWidget` predicates in
`widget/desktopwidget_connector.lua` control which tray and menu entry a
selected target gets.

`isTargetTradeOffer` (offer is available) is true only when all of these hold:

1. `isOtherPlayer(target)` is not false: the target passes `checkActor`, is a
   player, and is not the local player.
2. The local player's `isActiveMode()` is falsy.
3. The local player's `hasRelationGroup(50002)` is falsy, so it is in no trade
   relation.

`isTargetDuringTradeOffer` (withdrawal is available) requires
`isOtherPlayer(target)` not false, then returns
`hasRelationGroup(50002, target)`.

Neither predicate reads the target's position, the target's active mode or any
relation the target has with a third character. `TradeOfferCommand.canFire`
adds only actor existence and living checks to the local active-mode test; see
[Invitation and confirmation](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/player-trade-lifecycle.md#invitation-and-confirmation).
These scripts apply no distance limit. A limit in the native target or command
path was not traced.

| Prototype (zero based) | Function | Payload offset |
| ---: | --- | ---: |
| 263 | `isTargetTradeOffer` | `0x1DCA8` |
| 264 | `isTargetDuringTradeOffer` | `0x1DDC5` |
| 267 | `isOtherPlayer` | `0x1E112` |

## Withdrawal stops at a fixed offer

STATIC BYTECODE. `TradeWidget.processUICommandCancel` (prototype 20) returns
early for a finished trade, a nonzero edit mode or a staged operation. Its
remaining branches depend on the local `sourceFix` flag.

| `sourceFix` | Cancel source | Effect | PCs |
| --- | --- | --- | --- |
| false | `Button_Cancel` | stages operation 11 unless a choice or clear is pending | 21-43 |
| false | other | moves focus to `Button_Cancel`, shows help rows 3311/3312 | 45-52 |
| true | `Button_Reedit` | stages operation 13 | 53-58 |
| true | other | moves focus to `Button_Reedit`, shows help rows 3314/3315 | 60-66 |

`processUICommandOperate` also refuses `Button_Cancel` while `sourceFix` is
true. So once the local offer is fixed, neither of these two handlers stages
operation 11. The player re-edits first, then cancels. A server can still
close the window at any time through `processTradeCommandCloseTray`.

`doesTradeFinish` (prototype 33) is true when `sourceFix` and `destinationFix`
are both true. Cancel does nothing from then on.

## Timeouts

STATIC. The decoded payloads of `TradeRelationGroup`, `TradeOfferCommand`,
`TradeOfferCancelCommand`, `ConfirmTradeCommand`, `TradeExecuteCommand`,
`TradeWidget` and `CommonAskWidget` name neither `setCommonTimer` nor
`processTimer`. `TradeEditWidget` uses a timer to delay its item-help refresh
after a pointer or anchor event. No script-side expiry of an invitation or an
open trade was found. Native expiry and any server timeout are UNKNOWN.

## What the item chooser does not check

STATIC BYTECODE. `TradeEditWidget`'s
[select gate](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/player-trade-lifecycle.md#select-one-inventory-unit)
rejects an equipped item, an exclusive item and a row already offered. The same
function (prototype 33, PCs 51-57) also leaves the button disabled for a list
number other than 1, 2 or 8, whose meaning is not decoded here. The gate does
not call the rare query, read a damage or spiritbond value, or look at the
receiving player's inventory. The widget does carry `rare`, `itemlife` and
`lifemax` as list properties, but this gate does not read them.

INFERRED: the refusals named by rows 25102 and 25199 are decided by the server.
A native check outside these scripts was not traced.

## Evidence

Retail 1.23b, `2012.09.19.0001`.

- `worldMaster.csv`, 1851138 bytes, SHA-256
  `2e2e2dd5cd9651388f6fa575b4229081ad0452165e78b725df0a5b5b7cf7c643`, the
  identity in `xivl-client-data:manifests/tables.json`.
- LPBs were decoded with `xivl-client-scripts:tools/retail_script.py` from the
  resources listed in its `manifests/retail_lua_coverage.json`. The number
  scan matched the Lua 5.1 constant encoding (type byte 3 followed by the
  little-endian double) in every decoded `.lpb` under `client/script`.
- Predicate and handler locators were read with the Lua 5.1 reader in
  `xivl-client-scripts:tools/build_quest_contracts.py`.
- The executable constant search used `zword search-const` on
  `ffxivgame.exe`, SHA-256
  `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
