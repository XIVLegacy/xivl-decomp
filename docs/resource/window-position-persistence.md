# Window position persistence

The client keeps saved window positions in the UI store, in memory, and writes
them to the per-character `ui` file later. This page records the writer, the
events that call it, the gate byte and the off-screen test.
[Log widget window placement](log-widget-window-placement.md) owns the name
lookup, the instance suffix and the default layout. The
[user config store contract](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/user-config-store-contract.md)
owns the records and the file format.

## Input and method

Retail `ffxivgame.exe` 1.23b, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs. LLVM objdump 23 disassembled the cited ranges.
A byte scan of the PE found `rel32` calls and jumps and little-endian dword
references. RTTI names were read through the complete-object locators. zword
gave the first index; its function boundaries merge in these ranges, so every
claim below rests on the objdump listing. No client ran.

## Records and owner

STATIC. `0x004D73D0` returns `container + 0x174C8`, the
`Application::Misc::UserConfig` store (the UI store). Each
`WindowPositionConfig` (FormElement `+0x250`) keeps that pointer at `+0x0C`
(`0x0066EEA7..0x0066EEAF`).

| Config offset | Content |
| ---: | --- |
| `+0x04` | First init argument, the dword at FormElement `+0x7C` |
| `+0x08` | The form's root window |
| `+0x0C` | The UI store |
| `+0x10` | Slot index in the name table, or -1 |
| `+0x14` | LogWidget instance number, or -1 |
| `+0x18`, `+0x19` | Cached startup alignments |
| `+0x1C`, `+0x20`, `+0x24`, `+0x28` | Cached Top, Left, Width, Height |

STATIC. Slot s uses records `ui_<s/8+1>_<s%8+1>_` with suffixes `x`, `y`, `w`,
`h` (`0x004B6EC0` reads, `0x004B6E60` writes). The name table at `0x012BA870`
is matched on the window name in table order. The name is first suffixed with
the instance number when it is exactly `Window_LogWidget` (see
[log widget window placement](log-widget-window-placement.md)).

| Slot | Window name | Slot | Window name |
| ---: | --- | ---: | --- |
| 0 | `Window_LogWidget0` | 14 | `Window_LogWidget2` |
| 1 | `Window_CombinationWidget` | 15 | `Window_LogWidget3` |
| 2 | `Window_PlayerParameterWidget` | 16 | `Window_StatusWidget` |
| 3 | `Window_TargetParameterWidget` | 17 | `Window_PlayerProfileWidget` |
| 4 | `Window_PartyParameterWidget` | 18 | `Window_CraftProgressWidget` |
| 5 | `Window_MiniMapWidget` | 19 | `Window_FellingInputWidget` |
| 6 | `Window_SystemTrayWidget` | 20 | `Window_FishingInputWidget` |
| 7 | `Window_ActionGaugeWidget` | 21 | `Window_MiningInputWidget` |
| 8 | `Window_ActionMenuWidget` | 22 | `Window_SubTargetGuideWidget` |
| 9 | `Window_ConsoleIconTrayWidget` | 23 | `Window_TargetSelectModeWidget` |
| 10 | `Window_CombinationWidget` (never matched, slot 1 wins) | 24 | `Window_RaidDungeonExecutionWidget` |
| 11 | `Window_GuildleveExecutionWidget` | 25 | `Window_ChocoboCaravanWidget` |
| 12 | `Window_StatusEffectWidget` | 26 | `Window_ChocoboRentalTimerWidget` |
| 13 | `Window_LogWidget1` | 27 | `Window_HamletDefenseWidget` |

A window whose name is not in the table is neither saved nor restored by this
class.

## Writer

STATIC. `0x0066F240` is the save routine. It returns when `+0x04`, `+0x08` or
`+0x0C` is null or `+0x10` is negative. It does not test the store gate byte.
It calls `0x004B6E60(slot, x, y, w, h)`, which calls the int setter
`0x00443DD0` four times.

| Record | Value written |
| --- | --- |
| `x` | Window Top (`+0x384`), truncated toward zero, low 16 bits |
| `y` | Window Left (`+0x37C`), the same conversion |
| `w` | Width (`+0x1C4`), or 0 when Width equals -2e7 (`0x00FC17A0`) |
| `h` | Height (`+0x1BC`), or 0 when Height equals -2e7 |

`x` holds Top and `y` holds Left. The load routine uses the same swap, so the
pair is consistent. `0x004B6E60` sign-extends each 16-bit value. The record
range -10000 to 10000 is not applied.

## When the records are written

STATIC. `0x0066F240` has two `rel32` references: the call at `0x005364D9` and
the jump in thunk `0x00533F10`, which has no direct call and no dword
reference. `0x005364D9` sits in `0x00536280`, which the FormElement constructor
registers as a delegate at FormElement `+0xA0` (`0x0053AFAF`).

`0x00536280` returns early when any of these holds:

- byte `0x01356E14` is 1. `0x00919D60` sets it, called at `0x004D9BCF` in the
  container teardown `0x004D9BC0`.
- the routed event or the event source is null.
- the object at FormElement `+0x27C` consumes the event.

It reads the event id byte (event `+0x05`). For id `0x48` and id `0x4B` it walks
the form tree at `0x013369CC`. It saves each form whose loaded root window is
the event source. The routed event initializers give the names: `0x48` is
`LocationChanged` (object `0x013573BC`) and `0x4B` is `RenderSizeChanged`
(object `0x013594B4`). The ids are stored by the initializers at `0x00F20EA0`
and `0x00F227B0`.

`LocationChanged` is raised by `Sqwt::Window` vtable `0x0106A0BC` slot 76
(`0x00921E00`). The `Left` and `Top` setters (`0x00923F70`, `0x00923FE0`) pass
the change callback `0x009238A0` with descriptors `0x013570A0` and `0x013570C4`.
The initializers give those descriptors the property indexes 0 (`0x00F20ABF`)
and 1 (`0x00F20ADF`). Both indexes select arm `0x009238FB` of the callback,
which queues the window on the list at `0x013573E0`. `0x00922B30` (called at
`0x0093D747`) drains that list through slot 76 (`0x00922BDE`).

INFERRED. The index that the callback tests (`[[argument+0x70]+0x14]`) is the
descriptor index. So a move of a listed window updates its four records in
memory when the queue is drained. A resize does the same through id `0x4B`.

UNKNOWN. The raiser of `RenderSizeChanged` was not traced.

## Gate byte

STATIC. The load routine `0x0066EFD0` needs byte `+0x14` of the UI store to be
nonzero (`0x0066F000`).

| Writer | Value | Meaning |
| --- | --- | --- |
| Constructor `0x004B66F0` (`0x004B6749`) | 0 | Also zeroes `+0x15` |
| File load start `0x004B67E0` (`0x004B6800`) | 0 | Also zeroes `+0x15`; skipped when `+0x1C` is nonzero |
| Read completion `0x004B8540` (`0x004B8626`) | 1 | Set whether or not the read succeeded |
| Read completion, success path (`0x004B85D0`) | `+0x15` = 1 | Text was parsed |

`0x004B8540` is slot 1 of the `UserConfig` callback table `0x00F90A5C` (store
`+0x10`), so its `this + 4` is store `+0x14`.

INFERRED. The gate means "a read of the per-character `ui` file has completed".
No store to it was found in the registration `0x004B6C60`. Other writers were
not excluded. Whether a missing file still reaches the callback was not traced.

UNKNOWN. Nothing found reapplies saved positions when the read completes after
a form has loaded. `0x0066EFD0` is reached from the form load completion and
from an unreferenced thunk.

## Load and the off-screen reset

STATIC. A saved set is used only when `w >= 0` and `h >= 0`
(`0x0066F0A7..0x0066F0B9`). After applying it, `0x0066F17A..0x0066F229` reads the
window's accumulated offset (`0x0053CA40`) and two floats at `+0x470` and
`+0x474` of the object at config `+0x04`. It reapplies the cached default when
`offset_x + 5.0 >= [+0x470]` or `offset_y + 5.0 >= [+0x474]` (`5.0` is the double
at `0x00F886D8`). Only the upper left corner is tested. No negative bound is
tested.

INFERRED. The two floats are the desktop width and height.

## Persistence to disk

The
[user config store contract](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/user-config-store-contract.md#per-character-files)
records that the sentinel branch of
`0x004D9980` writes the UI store to the previous id's `ui` file and
re-registers the UI records, and that a switch to a real id reads it.

STATIC. The direct calls of the writer `0x004C71A0` are `0x004D9A18` (that
branch, UI store), `0x004C72F8` (game store writer) and `0x00866BC7` (a
different store). The load routine and the writer above touch memory only.

INFERRED. A moved window reaches disk when the client leaves the character, not
at the time of the move. Indirect writers were not excluded.

UNKNOWN. Which of the `0x004D9980` sentinel callers run on logout, on return to
title and on process exit.

## Reset

STATIC. `RaptureCommands.ResetWidgetPosition`
([window command effects](sqwt-window-command-effects.md)) reaches `0x005351B0`, which
re-registers the UI records and applies the cached default to each live matched
window. The registrar `0x00443CF0`
stores the default argument into the value field `+0x60` (`0x00443D32`), and
`0x004B6C60` passes -1, so the return to -1 is STATIC.
