# Native action equip widget: cost point bars and the constance slot read

The retail 1.23b C++ `ActionEquipWidget` shows three cost point bars. Each bar
takes its maximum and its value from two `charaWork.parameterSave` fields
through a native work reader, without a Lua getter. The same widget reads the
constance command list.

[The action equip widget page](native-action-equip-widget.md) owns the widget's
list, filter and slot records. The matching script getters are described in
`xivl-client-scripts:docs/progression-parameter-getters.md`.

## Binary and method

`ffxivgame.exe`, image base `0x00400000`, SHA256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`. All
addresses are VA. Decompilation and cross references come from the Ghidra CLI.
Instruction bytes come from zword `instructions_at`. String literals were found
with zword `find_string` or read from the PE sections. Work IDs are matched to
field names through the `_bindWork` calls of the decoded
`chara/player/playerbaseclass` and
`xivl-client-structs:docs/work-binder-native-contract.md`. No live client was
observed.

## Work readers

Each reader takes a holder in `ECX`. It returns 0 when the dword at `+4` equals
the dword at `0x0130C778`. Otherwise it passes `ECX + 4`, a work ID and an
element index to `0x00CC7B90` and returns that result. `0x00CC7B90` also
returns 0 when its lookup through `0x00CD8160` fails or when the found object
has a zero byte at `+0x7D` or a zero dword at `+0x14`.

| Reader | Work ID | Element index | Script field |
| --- | ---: | --- | --- |
| `0x00573610` | 1002 | argument | `constanceCommandSlot_commandId` |
| `0x005736A0` | 1004 | -1 | `abilityCostPoint_used` |
| `0x005736C0` | 1005 | -1 | `abilityCostPoint_max` |
| `0x005736E0` | 1006 | -1 | `constanceCostPoint_used` |
| `0x00573700` | 1007 | -1 | `constanceCostPoint_max` |
| `0x00573720` | 1008 | -1 | `giftCostPoint_used` |
| `0x00573740` | 1009 | -1 | `giftCostPoint_max` |

The bytes at `0x005736F1` are `6A FF 68 EE 03 00 00`, pushing -1 and then
`0x3EE`. The other scalar readers have the same shape with their own ID.

## Bar writes

`0x004F5BC0` calls the six scalar readers. It converts each result from a
signed 32-bit integer to a float (`CVTSI2SS`) and passes it to one of two
property setters.

- `0x00967500` uses the property object at `0x0135ADC4`. Its static
  initializer at `0x00F23FD0` names it `Maximum` (literal `0x0106FDA0`).
- `0x00966C00` uses the property object at `0x0135ADF4`. Its static
  initializer at `0x00F24060` names it `Value` (literal `0x0106FDBC`).

The target elements are resolved by name in `0x005239C0` and stored on the
widget.

| Widget offset | Element name (literal VA) | `Maximum` | `Value` |
| --- | --- | --- | --- |
| `+0x758` | `ProgressBar_BattleAbilityCost` (`0x00F9364C`) | `abilityCostPoint_max` | `abilityCostPoint_used` |
| `+0x75C` | `ProgressBar_PropertyCost` (`0x00F9366C`) | `constanceCostPoint_max` | `constanceCostPoint_used` |
| `+0x760` | `ProgressBar_ProductionAbilityCost` (`0x00F93688`) | `giftCostPoint_max` | `giftCostPoint_used` |

For each bar `Maximum` is written before `Value`.

The one direct cross reference to `0x004F5BC0` is the call at `0x00524E0E` in
`0x005239C0`, `ActionEquipWidget` vtable `0x00F9D72C` slot 4.

INFERRED. The bars are filled when the widget is set up. No direct path that
refreshes them after a later work update was found.

## Constance command slots

`0x005239C0` calls `0x00500EE0` with `ECX` set to the pointer at widget `+0x2C`
plus `0x2B8`. `0x00500EE0` calls `0x00573610` with indices 0 through 9 and
updates one `0x24`-byte slot record per index. The flag byte of the first
constance record is at `+0x970` from that `ECX` value, not from the widget.

- A result below 1 clears bit 1 of the record flag byte.
- A positive result is stored as the pending command ID, zeroes the current
  command ID and sets bit 1. The record is left alone when bit 1 is already
  set, bit 0 is clear and the current ID is equal.

The constance value is used as returned. The battle slot reader `0x005737A0`
masks its value to the low 20 bits, and this reader applies no mask.

INFERRED. Native indices 0 through 9 are script elements 1 through 10.

## Not established

- The values a server sends for any of the six cost point fields, and how a
  used total is computed.
- Whether a mouse and keyboard session creates this widget.
- Whether an indirect path calls `0x004F5BC0`.
- The sign handling of the `integer8` fields between work storage and the
  reader result.
- Whether any client path refuses an equip request when a used total would
  exceed its maximum. The functions named here make no comparison.
