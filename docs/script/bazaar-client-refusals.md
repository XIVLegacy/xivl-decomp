# Bazaar client refusals and input limits

This page records the checks the stock Bazaar widgets apply before they open
a purchase editor or issue a command: the refusal text IDs, the fulfillment
test for a wanted-item (kind `20`) row, and the editor limits. The command
operands are in
[xivl-client-scripts' Bazaar command contract](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/bazaar-retainer-client-contracts.md),
and price modes `11`, `12` and `13` are in its
[sale price modes](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/bazaar-price-modes.md).

All statements are STATIC BYTECODE observations of the retail scripts. They are
client admission only. They do not establish what a server accepts, refuses or
sends.

## Row selection

`BazaarListWidget.processUICommandSelection` first returns without a message
while an update counter is positive, an edit child is open, the Desktop focus
check is exactly false, or `waitupdate` is true. It closes the list instead
when `desktopWidget.isValidBazaarActor()` is false. After further existence and
index checks it reads the selected row's `bazaarkind`.

| Selected row | Test | Failing result |
| --- | --- | --- |
| Kind `11`, `12` or `13` (priced sale) | `getMoneyOnHand()` is not below the row's `rewardprice` | Notice `25065` |
| Requested row whose reward row has kind `20` (wanted item) | `checkMyPackage` on the requested item returns `1` | Notice `25099` |
| Any other requested row (the repair branch) | The item's `getItemRepairSkill()` equals the player's `getStateMainSkill()` | Notice `40222`, with the required skill as its argument |

A priced-sale row is compared with `rewardprice` alone. For kind `12` that is
the unit price, so money for one unit passes this step.

On the kind `11`/`12`/`13` money failure, the handler also opens the materia
list when the item is equipment with materia attached. No purchase editor
opens on that path.

A requested row points at its reward row through list properties
`rewardpackage` and `rewarditem`. The reward row is read at index
`rewarditem - 1`.

`isOperateButtonEnable` applies the money test to kinds `11`, `12` and `13`,
and the `checkMyPackage` test to a kind `20` request. It applies no repair
skill test.

## Wanted-item fulfillment test

`checkMyPackage(item)` chooses the player's package from
`item:getItemProperPackage()`. It scans slots `1` through the capacity of
package `1`, or of package `100` when the proper package is `100`.

`canItemSell(package, slot, item)` admits a held item only when all of these
hold, in this order:

1. The slot holds a live item.
2. `_getCatalogID()` equals the requested item's.
3. `_getNameIndex()` equals the requested item's.
4. `isExclusiveItem()` is false.
5. `_isEquipping()` is false.
6. `_countStack()` is at least the requested item's stack count.

It returns true and the held stack when all six hold. When only the last one
fails, it returns false and the held stack, which the caller sums.

| `checkMyPackage` result | Meaning | Selection outcome |
| ---: | --- | --- |
| `1`, package, slot | One stack satisfies the request | Opens the item selector |
| `3` | No single stack does, but the matching stacks together reach the count | Notice `25099` |
| `0` | Not enough matching items | Notice `25099` |

The stock client therefore offers fulfillment only from a single stack. The
item selector that follows is in
[the order-item selection flow](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/bazaar-order-item-selection-flow.md).

## Repair fulfillment

`BazaarListWidget.operateBazaarRepair` proceeds in this order.

1. It returns false when `desktopWidget.cannotExecuteWithErrorMessage()` is
   true.
2. It returns false without a message when the listed item is nil or
   `isRepairable()` is false.
3. It counts the item's `getItemRepairItem()` over the occupied slot count of
   package `1` (capacity minus free space). Below `getItemRepairItemNum()` it
   raises alert `40241` and returns false. The same
   alert on the self-repair path is in [repair eligibility](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/item-repair-eligibility-contract.md).
4. It calls `executeRepairBazaarItem`.

`cannotExecuteWithErrorMessage` refuses two states:

| State | Alert |
| --- | --- |
| Riding, as reported by `isRiding` on static actor `320013` | The ID returned by that actor's `getRidingErrorTextId` |
| Current area master `_isInn()` | `60012` |

The sale and wanted-item paths of `BazaarListWidget` do not call it.

## Editor limits

For the sale editor (widget mode `1`), `BazaarEditWidget.setInitialData` gives
both gil inputs the range `0` through `999999999`. The limits of the reward
inputs in other widget modes are not recorded here.

In the sale editor (widget mode `1`), `updateNumber` keeps quantity times unit
price at or below `999999999`:

| Edited control | When the product exceeds the cap |
| --- | --- |
| Quantity | Quantity becomes `floor(999999999 / price)`. If that is below the control's minimum, quantity takes the minimum and the unit price is reduced to the cap |
| Unit price | Unit price becomes `floor(999999999 / quantity)` |

In the sale editor, `displayPrice` disables `Button_Done` while the price
control that the selected presentation uses is `0`, unless the extra button
state set by `extraButtonIsDraw` (which itself disables the button) is active.
A stackable item with no presentation chosen (`IntData.Value2 == -1`) also
disables it. With widget mode `2` or `3` and a numeric reward, a total of `0`
disables it.

In the buyer dialog (widget mode `6`), a quantity edit sets the total to
quantity times price and disables `Button_Done` when the player's money is
below that total.

Listing capacity is not a constant in these widgets. The list reads
`_getItemPackageCapacity(8)` from the Bazaar actor.

## Evidence

Retail 1.23b, `2012.09.19.0001`. LPBs were authenticated against
`xivl-client-scripts:manifests/retail_lua_coverage.json`, decoded with that
repository's `tools/retail_script.py:decode_lpb`, disassembled with its pinned
unluac, and checked with its Lua 5.1 chunk reader. Decompiler control flow was
not relied on for the selection branches or `updateNumber`.

| Decoded script | Decoded payload SHA-256 |
| --- | --- |
| `widget/bazaarlistwidget.lua` | `ca5cbcbeca34331a7e1c9ef411d7dca5ebe75c0d13c91dcbeaec9a7921571ce7` |
| `widget/bazaareditwidget.lua` | `083f7cfea5a479cb882d6315cdcc4738996b23de82a161de5c0b55ae03161ac8` |
| `widget/desktopwidget_connector.lua` | `685a0a6dda2d4ae6fe06a9c684e57efd7e819938e145cb1a4a65df56555bd621` |

Prototype numbers are zero-based root children. PCs are zero-based and offsets
are bytes in the decoded payload.

| Script and method | Prototype | Locators |
| --- | ---: | --- |
| List, `processUICommandSelection` | 46 | `25065` at PC 114 (`0x7AE6`), `40222` at PC 223 (`0x7C9A`), `25099` at PC 230 (`0x7CB6`) |
| List, `isOperateButtonEnable` | 42 | `checkMyPackage` at PC 84 (`0x7503`) |
| List, `checkMyPackage` | 30 | Whole prototype |
| List, `canItemSell` | 31 | Name index at PC 25 (`0x5353`), exclusive at PC 34 (`0x5377`), equipped at PC 41 (`0x5393`) |
| List, `operateBazaarRepair` | 53 | State gate at PC 1 (`0x8AC9`), `40241` at PC 76 (`0x8BF5`) |
| Edit, `setInitialData` | 1 | Cap at PCs 509 and 515 (`0x1298`, `0x12B0`) |
| Edit, `updateNumber` | 11 | Cap at PCs 79 and 205 (`0x4A50`, `0x4C48`) |
| Connector, `cannotExecuteByRidingWithErrorMessage` | 513 | Static actor at PC 4 (`0x31789`) |
| Connector, `cannotExecuteWithErrorMessage` | 514 | `60012` at PC 15 (`0x318AD`) |

## Not established

- Rendered wording of the notices for a given language member.
- Whether a server repeats any of these checks, or which message it returns.
- Behavior when a command is issued without passing through these widgets.
