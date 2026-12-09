# Screenshot capture route

This page records the native screenshot route of the retail client: the two
engine key codes that start it, the request state on the screenshot element, the
actor that writes the file, the file name, the image format, the overlay text,
the chat line and the sound. It also records which joins between those parts
are unproved. No client ran and nothing here is a live observation.

## Input and method

Retail `ffxivgame.exe` 1.23b (`2012.09.19.0001`), `15996808` bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Ghidra CLI decompilation, disassembly and cross references, with
every instruction cited below read again with LLVM objdump 21.0.0 over the PE
(`llvm-objdump -d -M intel --start-address=... --stop-address=...`). Tables and
literals were read from the section-mapped bytes. The three `key_config` sheets
were read through the sheet reader of the client install and the text rows
through the `xtx/_text_ui` reader. The 1155 decoded `client/sqwt` files and the
2671 decoded Lua chunks were recovered as in
[Escape routing](escape-key-routing.md#input-and-method).

Tiers are STATIC (instructions or data), MEASURED (a read of the decoded
install), INFERRED and UNKNOWN.

Related pages:
[keyboard event fields](keyboard-movement-bindings.md#keyboard-event-fields),
[routed key down and up](keyboard-movement-bindings.md#routed-key-down-and-key-up),
[config utility settings](config-utility-settings.md) and the
[sound effect triggers](../resource/sound-effect-triggers.md) page, which holds
the sound row.

## Class identities

STATIC. RTTI names `Application::Main::Element::System::ScreenshotManagerElement`
(vtables `0x00FA4AE4` and `0x00FA4C08`, selector `0x0C` of the element
registry, see `xivl-client-structs:docs/client-architecture.md`),
`Application::Scene::Actor::System::ScreenshotManagerActor` (vtable
`0x00FB8B0C`, constructor `0x00616A70`) and
`Application::Scene::Command::System::ScreenshotManagerCommand`. The RTTI name
string of the command has no direct cross reference.

The element update is secondary vtable slot 6 (`0x005614B0`, cell
`0x00FA4C20`) and its event method is slot 8 (`0x00561440`). The actor
constructor zeroes bytes `+0x251` and `+0x252`, builds three empty strings at
`+0x140`, `+0x194` and `+0x1E8` and a `std::deque` of 32-bit values at
`+0x23C`. The frame loop `0x004E8D40` calls `0x0061C9A0` at `0x004E8FAA` with
`[[[this+0x428]+0x10]+0x80]`. That function reads the same offsets, so it is the
actor per-frame method (the identification rests on the four offset agreements
and not on a vtable cell).

## The command object

STATIC. Initializer `0x00F0EFD0` builds static object `0x0133B478` from name
literal `0x00FA85D8`, `RaptureCommands.ScreenShot`, through `0x00928C90`
(`0x00F0F014`). The object has two code references and one more data reference. One is that
initializer. The third is `0x00F2FF60`, the static destructor stub that the
initializer registers at `0x00F0F02F` (`0x00F0F034`), which has no consumer. The
other code reference is `0x004D9F90` in the container command handler `0x004D9D70`
(`RaptureElementContainer` vtable `0x00F911BC` slot 65): when event `+0x1C`
equals the object, `JZ 0x004DA0F1` jumps to the end without writing handled
byte `+0x19`.

A string search of the executable for the widget class name `ScreenShotWidget`
finds nothing. No other code references the command object, so no native code
compares the command for an action.

MEASURED. No row of `key_config` (310), `key_config2` (170) or `key_config3`
(310) names `RaptureCommands.ScreenShot` and none of the 790 rows binds a
gesture named `PrintScreen` or `Snapshot`. Of the 1155 markup files only
`widget/ScreenShotWidget.form` and `widget/ScreenShotWidget.sd.form` contain
`ScreenShot`. The form holds a Window, a text block on a `@1606` row and a
collapsed Button `Button_ScreenShot` whose markup Command is
`UILuaCommands.Oparate` (spelled so in the file). Of the
2671 chunks only `widget/screenshotwidget` contains `ScreenShot`. Its `init`
sets the Button Command property to `RaptureCommands.ScreenShot`, closes the
widget on `UILuaCommands.Cancel` and `UILuaCommands.WidgetClose` and answers
`UILuaCommands.Operate` with `_sendStoryboardCommand` for the same command.
No chunk and no markup file opens a widget by the name `ScreenShotWidget`.

## Native key route

STATIC. The key names `PrintScreen` and `Snapshot` are two entries of the
general key name table at `0x0106CEE4`. They are not specific to this feature.

The window procedure keyboard function `0x00D317E0` maps a virtual key below
`0xB0` through the byte table at `0x0130E1C8` (`0x00D315D0`). The table maps
`0x2C` to `0x2C` and `0x91` (Scroll Lock) to `0x81`. On `WM_KEYUP` and
`WM_SYSKEYUP` (`0x00D31947`) an engine key code `0x2C` first ORs bit 2 into
`0x013781F4` and posts a key down record, because Windows sends no key down for
the print screen key (`0x00D31961..0x00D31988`). It then posts the key up
record. Records go to `0x004B4590` with the engine code in the second byte, the
byte that the keyboard event constructor stores at event `+0x2C`
([keyboard event fields](keyboard-movement-bindings.md#keyboard-event-fields)).

The container preview key down method `0x004D8600` (vtable `0x00F911BC` slot 37,
[routed key down and up](keyboard-movement-bindings.md#routed-key-down-and-key-up))
runs after the window helper `0x009221F0` and does nothing unless the byte at
`[event+0x10]` is zero and `[this+0x44C]` is zero (`0x004D860E..0x004D861D`).
Then:

| Event `+0x2C` | Condition | Call |
| --- | --- | --- |
| `0x2C` | `[this+0x420]` nonzero | `0x0055E630` on that object with `[[this+0x17438]+0x30C]` and 1 |
| `0x81` | `[this+0x420]` nonzero | `0x0055E5D0` on that object |

The element registry table lists the screenshot element at container `+0x4D4`
(getter `0x004D7360`), not `+0x420`. The object at `+0x420` is called the
screenshot element below because the three callees use the offsets of
`0x005614B0` (an INFERRED join, see the list at the end).

## Element request state

STATIC. Bytes of the element, all in the callees named:

| Offset | Writers | Meaning by use |
| --- | --- | --- |
| `+0x1B0` | `0x0055E5D0` sets, `0x005614B0` clears | Enter request |
| `+0x1B1` | `0x0055E600` sets, `0x005614B0` clears | Exit request |
| `+0x1B2` | `0x0055E630` sets, `0x005614B0` clears | Capture request |
| `+0x1B3` | `0x005614B0` | Mode active, set when the enter request is served |
| `+0x1B4` | `0x005614B0` | Blocked |
| `+0x1A0` | `0x0055E630` | Stamp, the first argument |
| `+0x1A4`, `+0x1A8` | `0x0055E630` | Remaining count and count, the second argument |
| `+0x1AC` | `0x005614B0` | Stamp of the last capture sent |
| `+0x198`, `+0x19C` | `0x0055E630`, `0x005614B0` | Remaining wait as a 64-bit value in milliseconds, 1000 after a counted shot |
| `+0x190`, `+0x194` | `0x0055E630`, `0x005614B0` | Last tick, `[o+0x30C]*1000+[o+0x310]` of the object at `[container+0x174EC]` |

Both mode methods and the capture request return without effect while `+0x1B4`
is 1 or `+0x1A4` is nonzero (`0x0055E5D2..0x0055E5E1`, `0x0055E602..0x0055E612`,
`0x0055E635..0x0055E645`). Enter also clears a pending exit request. Exit
clears a pending enter request.

The update `0x005614B0` marks the element blocked when any of these holds
(`0x0056164E..0x00561698`): `0x004D7430` is false (`[container+0x17838]` is
null), `0x004D6FB0` is true, `0x004D85D0` is true, byte `[[container+0x4CC]+0x244]`
is 1, float `[[container+0x4CC]+0x23C]` exceeds `[0x00FA4460]` or
`[[container+0x4C8]+0x98]` is nonzero. Container `+0x4C8` and `+0x4CC` are the
Cut manager and Game manager elements of the registry table. Blocking from the
unblocked state clears `+0x1B0` and `+0x1B2` and sets `+0x1B1`. The update
clears `+0x1B4` when none holds.

Served requests, in the order of the update:

1. Exit request (`0x005616BD..0x0056170D`). `0x0090ED80(1)` runs. When the mode
   was active, `+0x1B3` is cleared and a 0x68 byte zeroed payload goes to
   `0x004D7980` with command 0. `+0x1B1` is cleared.
2. Enter request (`0x00561748..0x005618DE`). `0x0090ED80(0)` runs. When the mode
   was not active, the update builds the overlay text and sends the payload
   described below, sets `+0x1B3` and clears `+0x1B0`.
3. Capture request (`0x005618E5..0x00561AF8`). While the wait is nonzero it
   counts down. At zero, when `+0x1B3` is 1 and `+0x1AC` differs from `+0x1A0`,
   the shot is sent (next section). A nonzero count then decrements `+0x1A4` and
   sets the wait to 1000. When the new count is zero, or `0x004D8F70` returns 1,
   it copies `+0x1A0` to `+0x1AC`, clears `+0x1A0`, `+0x1A4` and `+0x1B2` and
   calls `0x0055E600`, which requests the exit. Otherwise the request stays for
   the next shot. The key passes a count of 1, so its request ends at the first
   pass. A request in which the mode is not active sends nothing and ends the
   same way.

`0x0090ED80` stores its argument in byte `0x012DFA64` and calls `0x0090EBC0` and
`0x0093C2A0`. Its consumers were not traced.

The event method `0x00561440` handles only event 2 and sets `+0x1B0` for a true byte or `+0x1B1` for
a false byte under the same two gates. Its producers are untraced ([async
producers](https://github.com/XIVLegacy/xivl-client-structs/blob/main/manifests/async_producers_catalog.json),
`opcode_to_element_class_map_summary`).

## Overlay payload

STATIC. For the enter request the update reads the local time of `[o+0x30C]`
seconds through `0x009D967C` (a `localtime` conversion) and picks a year string
from literals: `" 2010 "` (`0x00FA3468`) for a year of 2010 or less,
`" 2010, 2011 "` (`0x00FA3470`) for 2011 and the format `" 2010-%d "`
(`0x00FA3480`) for a later year. Three `xtx/_text_ui` cells are loaded on the
first update (`0x00561542..0x0056162B`): row `0x1870D` (100109) at `+0x94`, row
`0x1870E` (100110) at `+0xE8` and row `0x647` (1607) at `+0x13C`. The overlay
string is the `+0x94` cell, the year string and the `+0xE8` cell joined in that
order (`0x00561807..0x0056183D`), copied into the payload. The cells of rows
100109 and 100110 are a copyright sign and a company rights notice in the
English and Japanese tables. Row 1607 is the chat lead below. The payload
reaches actor method `0x00610620` (command 0), which stores its flag byte at
actor `+0x251` and its string at `+0x1E8`. Where the actor draws that string is
untraced.

## Shot send, chat line and sound

STATIC. At the shot (`0x005619A9..0x00561A89`) the element sends command 1 with a 4 byte payload,
`+0x1A0 + (+0x1A8 - +0x1A4)`, through `0x004D7980`. It plays resource `0x035B0031` through
`0x004D7500` and `0x00567070` (`ScreenshotManagerElement` slot 6 in the [sound effect
triggers](../resource/sound-effect-triggers.md) page, category 0 index 49, which holds the play
parameters). It then writes one chat log line through `0x004D6D90` with category argument `0x20` and
the object at `0x01266B10`. The text is row 1607 followed by the string object at `0x0132CCF8`. In
the English table row 1607 is a lead in that ends with a colon and a space.

`0x0132CCF8` and `0x0132CD50` are written by the configuration loader `0x004B2DF0`
from the getters `0x004B6BE0` and `0x004B6C10` (`0x004B2EAE`, `0x004B300C`,
`0x004B3085`). The actor initializer `0x006103D0` copies them into `+0x140` and
`+0x194`, passing each through `0x00D375D0` and, when that returns false,
`0x00D37ED0`, and sets state 1.
[Config utility settings](config-utility-settings.md#remaining-settings-captions-options-and-timing)
records the Screenshot Directory edit and its default
`<Personal>\My Games\FINAL FANTASY XIV[ LATEST]\screenshots`. The join from that
edit to these two strings is INFERRED.

## Actor and the file

STATIC. The actor vtable cell `0x00FB8D80` (slot 157 of vtable `0x00FB8B0C`) is `0x0061B550`.
Command 0 calls `0x00610620`. Command 1 pushes the 32-bit payload onto the deque at `+0x23C`
(`0x005692F0` is `push_back`, `0x00621640` is `front` and `0x00C9AEA0` is `pop_front`).

`0x0061C9A0` is a state machine on `+0x13C`. State 1 waits for the child at
`+0x138` to answer true to its slot 1 call and moves to 2. When the deque is empty and `+0x251`
differs from `+0x252`, the byte is copied. A set byte at state 2 calls
`0x007F8CB0(1)`, writes bit and byte fields of the object at `[[this+0x118]+0x6C]`
(`+0x1F8`, `+0x1FC`) and moves to state 3. A clear byte at states 3 to 5 calls
`0x007F8CB0` with that byte, writes the same fields and returns to state 2.
States 3 and 4 advance one per call. At state 2 and at any state outside 1 to 5
a nonempty deque is drained without a write (`0x0061CD02..0x0061CD56`).

In state 5 with a nonempty deque (`0x0061CA3A..0x0061CD00`) the file path is built by appending, in
order, the string at `+0x140`, the literal `\FFXIV_` (`0x00FB7150`, a narrow literal that the code
passes through `0x00447260` with `DAT_00f67298`, a narrow to wide conversion), the front deque value
as an unsigned decimal (`0x004E75F0`) and the literal `.jpg` (`0x00FB7148`). The path goes to
`0x004180F0` (thunk to `0x0041BB60`) with selector 2. Then `0x004531C0` (`GetFileAttributesW`) tests
the path. When it is not an existing file the same construction runs with the string at `+0x194` and
the literals at `0x00FB7160` and `0x00FB7158`, and the second path is saved the same way. The front
value is popped (`0x0061CCC4`).

`0x0041BB60` calls vtable `+0x48` of the device at `[0x01329834]`, which is
`IDirect3DDevice9::GetBackBuffer(0, 0, MONO)`. Selector 0 saves with format
4 (DDS), 1 with format 0 (BMP) and 2 with format 1 (JPG) through
`D3DXSaveSurfaceToFileW` (`0x009FC768`, whole surface, no palette, no rectangle).
Its only caller passes 2. The file is a JPEG of the whole back buffer.

## Unproved links

INFERRED or UNKNOWN. No client ran. A faithful key to file route holds all of
these.

1. UNKNOWN. Whether event `+0x10` points at a clear byte when `0x004D8600` runs.
   The helper `0x009221F0` sets the handled byte when the root window byte
   `+0x32C` lacks bit `0x20`
   ([routed key down and up](keyboard-movement-bindings.md#routed-key-down-and-key-up)).
   The value of that bit on the desktop root is untraced, and with it clear the
   two keys never reach their cases.
2. UNKNOWN. What `[container+0x44C]` is and its value in ordinary play.
3. INFERRED. That `[container+0x420]` is the screenshot element and is nonnull in
   play, since the element registry table gives `+0x4D4` for it.
4. UNKNOWN. What the object at `[container+0x17438]` is, so what number the
   file name carries. The element time object at `[container+0x174EC]` is a
   different pointer, and the overlay year converts its seconds with a local
   time call.
5. UNKNOWN. The consumers of byte `0x012DFA64` and byte `0x0134E069` (the flag
   written by `0x007F8CB0`) and of the object bytes `+0x1F8` and `+0x1FC`, so
   what the mode hides and where the actor draws its overlay string.
6. INFERRED. That element commands 0 and 1 through `0x004D7980` reach actor slot
   157 as commands 0 and 1.
7. INFERRED. That `0x0132CCF8` and `0x0132CD50` are the configured screenshot
   directory and its fallback.
8. UNKNOWN. What opens `ScreenShotWidget` and what answers its Button command,
   since the container handler skips the command object and no other native
   reference exists.
9. UNKNOWN. What `0x0041BB60` captures on the shipped renderer when the UI is
   hidden, and whether the back buffer holds the overlay string.

Nothing records a second key bound to the command, a chat command or a menu row
for the screenshot. The window menu bar builder `0x004023F0` fills a menu item
with the literal `Screenshot` (`0x004029BB`), and the window procedure
`0x00401C20` answers value `0x4001` by calling `ShellExecuteW` with the verb
`open` and the string at `0x0132CCF8` (`0x004020B3..0x00402121`). The join
between the item and that value was not traced.

## Reproduction

Verify the pinned executable and read each cited range with LLVM objdump. Read
the table at `0x0130E1C8` for entries `0x2C` and `0x91`, the literals at
`0x00FB7148..0x00FB7168` and `0x00FA3468..0x00FA3490`, and the vtable cells
`0x00FA4C20`, `0x00FB8D80` and `0x00F911BC` slots 35 to 37 and 65. Count the
`key_config` rows and search their command cells and gesture cells for the names
above. The checks are static.
