# Popup help type 2 (action bar slot help)

The [popup help positioning](../resource/sqwt-command-parameter-consumer.md#popup-help-positioning)
section records type 1 help. This page records the one writer of `Help.Type`
2, its native gate, the popup script arm it selects and the native placement
branch.

## Input and method

The input is retail 1.23b `ffxivgame.exe`, image base `0x00400000`, size
15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, and the
installed script tree under `client/script`. Native observations come from
Ghidra 12.1.4 through ghidra-cli. Script observations come from the decoded
Lua 5.1 chunks (`xivl-client-scripts:tools/retail_script.py` and unluac), read
for call sites and operands only.

| Resource below `client/script/n1635q` | Raw bytes / SHA-256 | Class |
| --- | --- | --- |
| `97q1vwx5wpn1635q.le.lpb` | 25126 / `bceeae7dc8ac024767ba65a7c1ecbf8682f7c4e89b5c4eb55310d4e00e58af31` | `ActionMenuWidget` |
| `uvupu25yun1635q.le.lpb` | 2490 / `a9171b9d4c89afa4f8c735fbe267788be68ae0f67e81f8bac4235d80ad2168c2` | `PopupHelpWidget` |
| `n1635q89r57y9rr_7vxxvw.le.lpb` | 32996 / `c549f746370366f9827570ee22201516e07a05d91829ca643a2e2ec0c73bcf3c` | `WidgetBaseClass` |

## Writer

MEASURED. `WidgetBaseClass.setItemHelpParameter` writes `Help.Type` from its
fourth argument and `Help.Value0` to `Help.Value3` from the next four, with
nil replaced by 0. `WidgetBaseClass.setHelpParameter(control, type, v0..v3)`
forwards to it. The string `Help.Type` occurs in no other chunk of the
install.

MEASURED. Across the 55 chunks that call a help writer, every call passes a
literal type of 0 or 1 except one. `ActionMenuWidget.updateActionHelp` loops
over the visible slot range from `getSlotIndex`. For each slot it asks
`desktopWidget:getPlayerEquippedCustomCommand(slot)` and tests its third
result against `true`. A true result calls
`setHelpParameter(getSlotButtonName(n), 2, slot)` with the 1-based button
position `n` and the slot value, so `Help.Value0` is the slot and the other
three words are 0. A result that is not true calls
`setHelpParameter(getSlotButtonName(n), 0)`. Its first statement writes type
1 with no value onto the button of `work.slotSelectIndex`. The callers in
`ActionMenuWidget` are `updateMainSlot` and `changeSlotPageDisplay`. The
`ConsoleIconTrayWidget` method of the same name only checks the
`ToggleButton_PopupHelp_ActionBar` box from `getConfigFlag(71)`.

The installed markup declares no literal `Help.Type="2"`
(`xivl-client-data:docs/sqwt-help-attribute-census.md`), so the script write is
the only source of type 2.

## Native gate

STATIC. The Desktop show handler `0x00536070` switches on the type dword at
event `+0x7C` (`0x005360E9..0x005360F7`). Type 1 calls `0x004B5150`
(`GameConfig` group 2, key `0x14`, `popup_help`). Type 2 calls `0x004B51D0`,
which reads `GameConfig` group 6, key 1 through `0x00443E40` and returns
whether it is nonzero. A false result exits without a popup
(`0x0053610B`). Any other type skips the gate.

INFERRED. The native group is the Lua group minus 1 and the native key is the
Lua key minus 1, as for `popup_help` (native 2, `0x14`, Lua 3, 21, in the
[desktop config reads](../script/desktop-user-config-reads.md#reads-at-desktop-init)).
Native 6, 1 is therefore Lua 7, 2, `action_help`, work index 71, the
`ToggleButton_PopupHelp_ActionBar` setting.

The equal-record early return at `0x00536111..0x00536134`, the saved state at
`0x01336638..0x01336650` and the `RaptureCommands.ShowHelp` raise at
`0x005361B3` are shared with type 1.

## Popup script arm

MEASURED. `PopupHelpWidget._onHoverHelp(type, v0, v1, v2, v3)` starts with
the grids hidden and the wait value 0.8. For type 2 it calls
`battleCommandHelp(v0)` and stores 0 as the wait value, so the opening wait
is 0. After the branches it writes the wait to window user work float 1,
shows `Grid_HelpType_1` only for type 1, and shows `Grid_HelpType_2` only
when `battleCommandHelp` returned true.

`battleCommandHelp(slot)` calls `desktopWidget:getPlayerEquippedCustomCommand(slot)`.
It returns false unless the first result is non-nil and the third is `true`.
Otherwise it reads `getPlayerEquippedCustomCommandCost(slot)` (three results),
`getCommandID(command)`, and `getPlayerActionCommandData(command, field)` for
fields 38, 76 and 79, then calls `setCommandInfo` and returns true.

`setCommandInfo(id, skill, cast, recast, hp, mp, tp)` writes
`TextBlock_CommandText` from text row 1104 with `id`, and
`TextBlock_AbilityHelp` from row 1105 with `id`. `TextBlock_SkillName` takes
row 10212 with `skill` and shows only when `skill` is above 0.
`TextBlock_CastTime` and `TextBlock_RecastTime` take row 10211 with their
string and show only when it is not `"0"`. `TextBlock_HPCost`,
`TextBlock_MpCost` and `TextBlock_TpCost` take `tostring` of their cost and
show only when it is non-nil. The popup `init` writes the five title labels
from row 10210 columns 10062, 10063, 10058, 10060 and 10059.

## Placement branch

STATIC. `0x00535D00` compares the saved type at `0x01336638` with 2
(`0x00535D70`). The type 2 branch (`0x00535D7D..0x00535E03`) takes the
containing Window of the retained help source through virtual slot `+0xB0` of
the source. It reads that Window's `SqwtLeftOffset` (`+0x38C`) and
`SqwtTopOffset` (`+0x394`)
([Window arrange](../resource/log-widget-window-placement.md#window-arrange)),
adds the `+0x24` and `+0x28` visual offsets of the Window and each parent
through `0x0053CA40`, then writes the popup:

| Axis | Value | Site |
| --- | --- | --- |
| X | accumulated X + `53.0` (`0x00FA0DF0`, binary64 `0x404A800000000000`) | `0x00535DD9..0x00535DF0` |
| Y | accumulated Y - popup `RenderSize.Height` (`+0x150`) + `25.0` (`0x00FA0DF8`, binary64 `0x4039000000000000`) | `0x00535DA5..0x00535E03` |

The branch reads no cursor position, source height or Desktop size, and has
no clamp. The popup is therefore placed from the Window origin and not from
the slot under the pointer.

INFERRED. The accumulated value equals the Window's drawn origin on the
Desktop when the Window's `SqwtLeftOffset` and `SqwtTopOffset` are 0. The
arrange routine adds both cells to the working rectangle, so a nonzero cell
could be counted twice.

## Not traced

- The body of `getPlayerEquippedCustomCommand`, `getPlayerEquippedCustomCommandCost`,
  `getCommandID` and `getPlayerActionCommandData` and the values they return
  for a server-sent slot.
- Which input event closes the type 2 popup, beyond the shared close helper
  callers in [popup-help-call-sites.md](popup-help-call-sites.md).
- Whether a Window with nonzero `SqwtLeftOffset` hosts a type 2 owner.

## Reproduction

```sh
ghidra disasm 0x00536070 -n 40
ghidra disasm 0x004B5150 -n 8
ghidra disasm 0x004B51D0 -n 8
ghidra disasm 0x00535D00 -n 70
ghidra disasm 0x0053CA40 -n 22
ghidra memory read 0x00FA0DF0 16
```

Decode the three scripts with the SQEX basename rule and read the call
operands named above.
