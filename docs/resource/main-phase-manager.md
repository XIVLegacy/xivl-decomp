# Main phase manager and phase transitions

Retail 1.23b `ffxivgame.exe` runs one top-level phase at a time under the
`MainElement` object. The RTTI class named `PhaseManager` is the abstract base
of every phase, not the object that owns them. A phase does not return its
successor. It calls a request routine on `MainElement` with a phase id, and a
factory switch turns that id into a phase object.

This page covers the phase base class, the `MainElement` fields and routines
that switch phases, the id to class table, the startup selection, every
request site found statically, and the phases that other pages leave out:
`PhaseCISLogin`, `PhaseInstall`, `PhaseInstallMain`, `PhaseDemo` and
`PhaseAig`.

Each fact carries a tier. `STATIC` is read from the cited instructions or
data. `INFERRED` is a role, name or run-time result that the bytes do not
state. `UNKNOWN` was not traced.

## Input and method

The input is retail 1.23b `ffxivgame.exe`, 15996808 bytes, PE32 image base
`0x00400000`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Addresses are VAs.

Branches were located with the Ghidra 12.1.4 decompiler and disassembly
listing. Each cited instruction was then decoded with Capstone from the raw PE
bytes through the section table. Vtable slots, switch tables and strings were
read from the raw bytes. RTTI names were read from the type descriptors that
the complete-object locators at `[vtable - 4]` cite, and the classes appear in
[`config/ffxivgame.rtti.json`](../../config/ffxivgame.rtti.json). Caller sets
come from a scan of `.text` for `E8` and `E9` rel32 operands that resolve to
the target, and pointer checks from a scan of the whole file for the dword.
The results are static. No client was executed, and nothing here was checked
in a running client.

Related pages:

- [bootup-phase-owners.md](bootup-phase-owners.md) owns the logo and rating
  phases, the preload queue and the first five factory cases.
- [process-startup-order.md](process-startup-order.md) owns the `gamemode`
  registration and `PhaseExit`.
- [ingame-patch-version-check.md](../net/ingame-patch-version-check.md) owns
  `PhasePatchManager`.
- [title-version-labels.md](title-version-labels.md) covers the title screen
  labels.
- [zone-link-loss-error.md](../net/zone-link-loss-error.md) and
  [session-control-opcodes.md](../net/session-control-opcodes.md) own the
  in-game request sites.

## Static evidence

### Phase base class

STATIC. Vtable `0x00FA4474` has the complete-object locator `0x01146D00` at
`[vtable - 4]`, offset 0, with type descriptor `0x0126F128` and the name
`.?AVPhaseManager@MainElement@System@Element@Main@Application@@`. Every phase
constructor read here stores `0x00FA4474` at `[this]` and its owner argument
at `[this+4]`, then stores its own vtable (`PhaseExit` `0x006A5E6C` and
`0x006A5E7D`, `PhaseAig` `0x006A5AEB` and `0x006A5AFA`, `PhaseInstall`
`0x006A8680` and `0x006A8694`).

STATIC. A sweep of `.rdata` for complete-object locators whose class hierarchy
holds `0x0126F128` finds 15 derived classes. Fourteen are in namespace
`Application::Main::Element::System::Phase`. The fifteenth is
`Application::Main::Menu::Bootup::BootupManager`, whose phase subobject is at
`+0x34` with vtable `0x00FD25E0`.

The base vtable has six slots:

| Slot | Base target | Observed use |
| ---: | --- | --- |
| 0 | `0x005672B0` | Deleting destructor. The update calls it with 1 on a retired phase. |
| 1 | `0x006A7AC0` | Returns 3. `PhaseExit` overrides it with `0x00B8D680`, which returns 2. Read by the request routine (`0x00565AD9`, `test al, 2`) and the switch routine (`0x00565A89`, `test al, 1`). |
| 2 | `0x006CE2E0` | Bare `ret`. Called once per update on the current phase (`0x00565CCD`). |
| 3 | `0x006CE2E0` | Called on the current phase by three `MainElement` routines, see below. |
| 4 | `0x00776340` | Called with 0 when a phase is preloaded and with 1 when a preload is promoted (`0x00565C50`, `0x00565C7D`). |
| 5 | `0x006CE2E0` | Called on a phase that is being replaced (`0x005659F9`, `0x00565C01`). |

Slot 2 and slot 3 as read from each derived vtable:

| Class | Vtable | Slot 2 | Slot 3 |
| --- | --- | --- | --- |
| `PhaseShandaLogo` | `0x00FA4490` | base | base |
| `PhaseEsrb` | `0x00FA44AC` | base | base |
| `PhaseLogo` | `0x00FA44C8` | base | base |
| `PhaseAig` | `0x00FD0250` | `0x006A5B70` | base |
| `PhaseCISLogin` | `0x00FD0650` | base | base |
| `PhaseExit` | `0x00FD0A18` | base | base |
| `PhaseCredit` | `0x00FD0E54` | `0x006A61E0` | `0x006A5F30` |
| `PhaseGame` | `0x00FD12CC` | base | base |
| `PhaseOptimizeTest` | `0x00FD169C` | `0x006A7900` | base |
| `PhaseDemo` | `0x00FD1AA0` | `0x006A8250` | `0x006A7FE0` |
| `PhaseInstall` | `0x00FD1E8C` | `0x006A8790` | `0x006A8510` |
| `PhaseInstallMain` | `0x00FD1EA8` | base | base |
| `PhasePatchManager` | `0x00FD204C` | base | base |
| `PhasePsnWaiting` | `0x00FD29B8` | `0x006B5480`, a bare `ret` | base |
| `BootupManager` (`+0x34`) | `0x00FD25E0` | `0x006B0220` | base |

### MainElement

STATIC. The owner is `Application::Main::Element::System::MainElement`. Its
offset-0 vtable is `0x00FA4F18`, and slot 6 of that vtable is the update
`0x00565B70`. Its offset-8 vtable is `0x00FA4DF4`. The container reaches the
object through `0x004D7300`, which reads container `+0x4BC`.

Fields used by the routines below, relative to the receiver of `0x00565B70`:

| Offset | Content |
| --- | --- |
| `+0x7C` | Owning container. The factory passes it to each phase constructor. |
| `+0x94` | Current phase id. |
| `+0x98` | Pending phase id, 0 when none. |
| `+0x9C` | Byte that releases a queued preload. |
| `+0xA0` | Current phase pointer. |
| `+0xA4` | Preload queue of {id, phase, mode} entries, count at `+0xB4`. |
| `+0xB8` | Queue of retired phases, count at `+0xC8`. |

STATIC. Three functions of the offset-8 vtable call slot 3 of the current
phase: slot 27 `0x0055E570` (call at `0x0055E587`), slot 38 `0x0055E540`
(`0x0055E557`) and slot 47 `0x0055E5A0` (`0x0055E5B7`). Each tests
`[this+0x98]` for zero, calls `[[this+0x98]]+0xC` when it is not, then
forwards its stack argument to `0x0091F200`, `0x0091F440` or `0x0091F4B0`.
The receiver is `MainElement+8`, so `[this+0x98]` is the `+0xA0` field above.

### Request routine 0x00565AA0

STATIC. `0x00565AA0(id)` returns unchanged when `[this+0x94]` or `[this+0x98]`
equals the id (`0x00565AA8..0x00565AB6`). For id `0xA` it clears the global
byte `0x01338D28` (`0x00565ABD`). It writes the id to `[this+0x98]`
(`0x00565ACC`). Then:

- With no current phase it calls the switch routine `0x005659E0` at once
  (`0x00565B08`).
- With a current phase whose slot 1 result has bit value 2 clear
  (`0x00565ADB`), it also switches at once.
- With bit value 2 set, it calls `0x004D6F40([this+0x7C], 0)` (`0x00565AFC`)
  and leaves the id pending. The exception is id `0x15` when `0x005670B0`
  returns true (`0x00565ADF..0x00565AF5`), which switches at once.

### Switch routine 0x005659E0

STATIC. When `[this+0xA0]` is not null, the routine calls slot 5 of that phase
(`0x005659F9`), pushes the pointer into the `+0xB8` queue through `0x005693E0`
(`0x00565A02`) and zeroes `[this+0xA0]`. It calls the factory `0x0055E010`
with `[this+0x98]` (`0x00565A61`), stores the result at `[this+0xA0]`, copies
the id to `[this+0x94]` and zeroes `[this+0x98]` (`0x00565A6E..0x00565A76`).
When the result is null, or slot 1 of the new phase has bit value 1 set
(`0x00565A89..0x00565A8D`), it calls `0x004D6F00([this+0x7C], 0)`
(`0x00565A94`).

STATIC. A separate arm handles pending id `0x15` when the config read
`0x00443E40(2, 9, 0)` is nonzero (`0x00565A0D..0x00565A2D`). It builds the
phase the same way (`0x00565A38`) and skips the slot 1 test and `0x004D6F00`.

### Update 0x00565B70

STATIC. The update runs these steps in order:

1. When `[this+0xC8]` is nonzero, it deletes the front of the `+0xB8` queue
   through slot 0 with argument 1 and pops it. One retired phase is deleted
   per pass.
2. When the preload count `[this+0xB4]` and byte `[this+0x9C]` are nonzero and
   `0x004D6F90` returns false, it retires the current phase (slot 5 at
   `0x00565C01`, push to `+0xB8`) and promotes the front preload entry. The
   entry phase goes to `[this+0xA0]`, the entry id to `[this+0x94]`, slot 4 is
   called with 1, byte `+0x9C` is cleared, and `[this+0x98]` is zeroed
   (`0x00565C94`).
3. When `[this+0x98]` is nonzero, the preload queue is empty and `0x004D6F90`
   returns false, it calls `0x005659E0` (`0x00565C9B..0x00565CB9`).
4. It calls slot 2 of the current phase (`0x00565CCD`).
5. When the preload queue is not empty, it tail-jumps to slot 2 of the queued
   phase (`0x00565CCF..0x00565D23`).

No return value of a phase slot is read to choose the next phase. The phase
changes only through `0x00565AA0`, or through `0x005647F0`, which sets byte
`+0x9C` to release a preload. The preload routine `0x00565B20` is described in
[bootup-phase-owners.md](bootup-phase-owners.md#preload-queue).

### Factory table

STATIC. The factory `0x0055E010` subtracts 1 from its argument, compares with
`0x17` (`0x0055E03A`), returns null above that at `0x0055E4C7`, and jumps
through the 24-entry table at `0x0055E4DC`. Each arm passes `[this+0x7C]` as
the owner. Arguments 1 through 5 are tabulated in
[bootup-phase-owners.md](bootup-phase-owners.md#phase-factory) and repeated
here only as id and class.

| Id | Class | Alloc size | Constructor | Extra argument | Vtable |
| ---: | --- | ---: | --- | --- | --- |
| 1 | `PhaseShandaLogo` | | `0x005672D0` | none | `0x00FA4490` |
| 2 | `PhaseEsrb` | | `0x005673E0` | none | `0x00FA44AC` |
| 3 | `PhaseLogo` | | `0x00567500` | 0 | `0x00FA44C8` |
| 4 | `PhaseLogo` | | `0x005675A0` | 1 | `0x00FA44C8` |
| 5 to 9 | `PhasePsnWaiting` | | `0x006B53B0` | 2, 3, 4, `0xD`, `0xE` | `0x00FD29B8` |
| 10, 11, 12 | `Menu::Bootup::BootupManager` | `0x41F0` | `0x006B3210` | 0, 1, 2 | `0x00FD25FC` at `+0`, `0x00FD25E0` at `+0x34` |
| 13 | `PhasePatchManager` | `0x44` | `0x006A88C0` | none | `0x00FD204C` |
| 14 | `PhaseCISLogin` | `0x40` | `0x006A5CC0` | none | `0x00FD0650` |
| 15 | `PhaseAig` | `0xC` | `0x006A5AC0` | none | `0x00FD0250` |
| 16 | `PhaseInstall` | `0x14` | `0x006A8650` | none | `0x00FD1E8C` |
| 17 | `PhaseInstallMain` | `0xC` | `0x006A8550` | none | `0x00FD1EA8` |
| 18 | `PhaseDemo` | `0xF58` | `0x006A7B40` | `0x10` | `0x00FD1AA0` |
| 19 | none | | | | |
| 20 | `PhaseOptimizeTest` | `0x10` | `0x006A74C0` | none | `0x00FD169C` |
| 21 | `PhaseGame` | 8 | `0x006A6770` | none | `0x00FD12CC` |
| 22 | `PhaseDemo` | `0xF58` | `0x006A7B40` | `0xA` | `0x00FD1AA0` |
| 23 | `PhaseCredit` | `0x24` | `0x006A5F80` | none | `0x00FD0E54` |
| 24 | `PhaseExit` | 8 | `0x006A5E40` | none | `0x00FD0A18` |

The table entry for id 19 is `0x0055E4C7`, the same target as the out of range
path, so the factory returns null for it. The `BootupManager` arms return the
object pointer plus `0x34` (`0x0055E255`). The `PhasePsnWaiting` constructor
preloads its extra argument as a phase id (`0x006B5407`).

STATIC. The factory has three direct callers (`0x00565A38`, `0x00565A61`,
`0x00565B2D`). The preload routine `0x00565B20` has four (`0x0056B2E8`,
`0x0056B725`, `0x0056B828`, `0x006B5407`). The switch routine has two
(`0x00565B08`, `0x00565CB9`). The file holds no dword equal to `0x0055E010`,
`0x00565B20`, `0x005659E0` or `0x00565AA0`.

### Startup selection

STATIC. `0x004D9110` reads config group 2 key 8 at `0x004D9200`. Only for the
values 2 through 8 (`0x004D9205..0x004D9226`) does it call
`0x004D90C0(6, 0xC0000009)`, then `0x004D7EA0` (`0x004D9238`), and pass a
nonzero return to `0x00565AA0` (`0x004D9248`). Other values make no request.
Group 2 key 8 is registered with the name `gamemode` (`0x00F8FF08`) at
`0x004B9359..0x004B937B`. Its bounds and default are on
[process-startup-order.md](process-startup-order.md).

STATIC. `0x004D7EA0` reads the same key again at `0x004D7F42`:

| `gamemode` | Returned id | Branch |
| ---: | --- | --- |
| 4 | `0xD`, `PhasePatchManager` | `0x004D7F4A` |
| 6 | `0xE`, `PhaseCISLogin` | `0x004D7F53` |
| 7 | `0x14`, `PhaseOptimizeTest` | `0x004D7F5C` |
| any other | 4, `PhaseLogo` with extra 1 | `0x004D7FB9` |

STATIC. On the default arm only, `0x004D7EA0` may make one extra request
before it returns 4. It calls `0x004B68B0` on `[this+0x4F4]` (`0x004D7F64`).
When `al` is nonzero it pushes 1 and calls `0x00565AA0` (`0x004D7F6D`,
`0x004D7F90`). Otherwise it calls `0x004B6900` (`0x004D7F77`), and when the
result equals 2 (`0x004D7F7C`) and `edi` is at least `0x7D0` by a signed
compare (`0x004D7F81..0x004D7F87`), it pushes that 2 and makes the same call.
`edi` is the return of a conversion call made before `0x004D7F40` on the last
four characters of the string object at `[this+0x4F4]+0xF0`.

### Request sites

STATIC. The scan finds 22 direct calls to `0x00565AA0` and no jump. The
wrapper `0x006A9600` (call at `0x006A960F`) has two direct callers and no
pointer reference.

| From | Site | Condition | Requested id |
| --- | --- | --- | --- |
| Startup `0x004D7EA0` | `0x004D7F90` | default arm, see above | 1 or 2 |
| Startup `0x004D9110` | `0x004D9248` | `gamemode` 4, 6, 7, other in 2 to 8 | `0xD`, `0xE`, `0x14`, 4 |
| Logo end `0x0056A040` | `0x0056A076` | `gamemode` 3 | `0x13` |
| Logo end `0x0056A040` | `0x0056A089` | `gamemode` 5 | `0x10` |
| Logo end `0x0056A040` | `0x0056A09C` | `gamemode` 4 or 6 | `0xA` |
| `BootupManager` slot 2 | `0x006B2574` through the wrapper | command `0x39` | `0x15` |
| `BootupManager` slot 2 | `0x006B148D` through the wrapper | command `0x1F` | first dword of the command data |
| `BootupManager` | `0x006B3B61` | constructor mode 2 | `0x18` |
| `TitlePhase` slot 1 `0x00886050` | `0x008860FD` | field value 1, 2, 3 | `0x16`, `0x17`, `0x18` |
| `PhaseDemo` slot 2 | `0x006A82A9` | a player query returns false | `[this+8]` |
| `PhaseDemo` slot 3 | `0x006A7FEE` | none | `[this+8]` |
| `PhaseCredit` slot 3 | `0x006A5F3C` | none | `0xA` |
| `PhaseCredit` | `0x006A5F77` | | `0xA` |
| `PhaseAig` slot 2 | `0x006A5B98` | fourth update pass | `0xA` |
| `InstallTitleMenu` handler `0x00881430` | `0x0088144B` | `Button_Start` | `0x11` |
| `InstallTitleMenu` handler `0x008816F0` | `0x0088170B` | `Button_Movie` | `0x12` |
| `InstallTitleMenu` slot 1 `0x00881720` | `0x00881753` | idle for `0x1E` seconds | `0x12` |
| `0x00881460` | `0x0088147B` | no caller and no pointer found | `0x12` |
| `InstallMainMenu` slot 1 `0x00881300` | `0x0088135F` | code outside `0x4E23..0x4E27` | `0x10` |
| `RaptureElementContainer` slot 1 `0x004DB5B0` | `0x004DB688` | byte argument 0 | `0xB` |
| `RaptureElementContainer` slot 1 `0x004DB5B0` | `0x004DB5E7` | byte argument 1 or 2 | `0xA` or `0x18` |
| Container | `0x004DCC88` | | `0xB` |
| Container | `0x004DCCB5` | | `0xC` |

The last four rows are owned by
[zone-link-loss-error.md](../net/zone-link-loss-error.md) and
[session-control-opcodes.md](../net/session-control-opcodes.md). No site pushes
a literal 3, 5, 6, 7, 8, 9, 15 or 21.

STATIC. The logo end routine `0x0056A040` reads `gamemode` through
`0x004D7200`, subtracts 2, bounds the result at 4 and jumps through the table
at `0x0056A0A4`. Value 2 tail-jumps to `0x005647F0` on the `MainElement` and
makes no request (`0x0056A05A..0x0056A065`). Values outside 2 through 6
return with no request. Its direct callers are `0x0056AC6D` and `0x0056AE24`.

STATIC. Preload sites: `0x0056B2E8` and `0x0056B725` preload id 3.
`0x0056B828` preloads id 10 when `gamemode` is 2. The `PhasePsnWaiting`
constructor preloads its extra argument.

STATIC. `BootupManager` slot 2 `0x006B0220` dispatches a command id minus 1
through the table at `0x006B25EC`. Entry 30 is `0x006B1482`, which loads
`[[esi+0x48]]` and passes it to the wrapper. Entry 56 is `0x006B24CA`, which
pushes `0x15` at `0x006B2570`. The queue routines `0x006AE490` (39 direct
calls) and `0x006AE530` (146 direct calls) have no pointer reference, and the
last push before each call is an immediate. None of those immediates is
`0x1F`.

STATIC. `TitlePhase` slot 1 `0x00886050` (vtable `0x0105339C`, receiver at
object `+0x1B8`) reads dword `[this+0x200]` when byte `[this+0x204]` is 1. The
field is written with 3 at `0x008865DE` (function `0x008865B0`), with 1 at
`0x00886654` (`0x00886610`) and with 2 at `0x00886724` (`0x008866E0`). Those
three functions have no direct caller. Each is referenced once as an
immediate, at `0x008872AD`, `0x0088730C` and `0x0088736B`, and passed to
`0x00887580`. The same function resolves the names `Button_Start`,
`Button_Exit`, `Button_Movie` and `Button_Credit`.

### What the uncovered phases build

`PhaseCISLogin` (id 14, vtables `0x00FD0650` at `+0` and `0x00FD0640` at
`+8`). STATIC. The constructor `0x006A5CC0` builds a subobject at `+8`
through `0x006A51C0`, allocates `0x1C0` bytes and constructs
`Menu::Bootup::CISLoginPhase` (vtable `0x00FD0618`) through `0x006A5C30`,
stored at `+0x3C` (`0x006A5D46`). `0x006A5C30` calls `0x00875910`, which loads
`\system\bootup\patch\PatchPhaseBackground.form` (`0x010500B8`, referenced at
`0x0087593C`). The show slot `0x00878B80` of `CISLoginPhase` resolves
`Label_Logo` and calls `0x004B7650` with `0x07FE001C`. No caller of
`0x00565AA0` or `0x006A9600` lies in `0x006A5C30..0x006A5E3F`,
`0x00875910..0x0087597F` or `0x00878B80..0x00878C61`.

`PhaseInstall` (id 16, vtable `0x00FD1E8C`). STATIC. The constructor
`0x006A8650` allocates `0x238` bytes and builds
`Menu::Installer::InstallTitleMenu` (vtables `0x0105144C` at `+0` and
`0x01051440` at `+0x1B8`) through `0x008815A0`, stored at `+8`. The menu opens
`\system\installer\TitlePhase.form` (`0x01051238`, referenced at
`0x00881621`). Its show routine `0x00881AA0` looks up `Button_Start` and
`Button_Movie` and registers the handlers `0x00881430` (`0x00881B6E`) and
`0x008816F0` (`0x00881BB9`). Phase slot 3 `0x006A8510` rewrites the time
stamp at menu `+0x220` that the idle test reads. Phase slot 2 `0x006A8790`
applies `title_bg` once and requests no phase.

`PhaseInstallMain` (id 17, vtable `0x00FD1EA8`). STATIC. The constructor
`0x006A8550` allocates `0x2F8` bytes and builds
`Menu::Installer::InstallMainMenu` through `0x00881760` (vtables `0x01051418`
at `+0`, `0x0105140C` at `+0x1B8`, `0x01051400` at `+0x218`), stored at `+8`.
The menu embeds a component at `+0x228` whose vtable is set to `0x010513D4`
(`Component::Install::InstallModuleInterface`) and then `0x010513E4`
(`Component::Install::InstallModule`). It loads
`\system\installer\InstallPhase.form` (`0x010511AC`, referenced at
`0x0088184B`). Slot 1 of `0x01051400`, `0x00881300`, switches on its third
argument minus `0x4E23` through the table at `0x00881368`. `0x4E23` calls a
virtual at `+0x28`, `0x4E25` and `0x4E27` write byte `+0xC6`, `0x4E24` and
`0x4E26` return, and any other value requests `0x10`.

`PhaseDemo` (ids 18 and 22, vtable `0x00FD1AA0`). STATIC. The constructor
`0x006A7B40` stores its extra argument at `+8` (`0x006A7B9B`). It pushes
`0x8AD00000` and calls `0x0044B3A0` (`0x006A7C1F..0x006A7C25`), then passes
the resulting buffer with 1 to `0x00CC6E40` (`0x006A7C31`). It calls slot 3 of
the object that `0x004D74C0` returns for the owner, with `0x03A2000F`
(`0x006A7C3C..0x006A7C4D`). Slot 2 `0x006A8250` requests `[this+8]` unless
`0x00ABD040`, `0x00ABD0C0` and `0x00ABD1C0` all return true, then runs
`0x006A8000` and uses the sheet name `_movie` (`0x00FD1968`).

`PhaseAig` (id 15, vtable `0x00FD0250`). STATIC. The constructor `0x006A5AC0`
stores the owner at `+4` and zeroes byte `+8` (`0x006A5B00`). It builds no
menu, module or actor. Slot 2 `0x006A5B70` switches on byte `+8` through the
table at `0x006A5BA4`. Values 0, 1 and 2 add 1. Value 3 requests `0xA` and
adds 1. Values above 3 return.

## Interpretation

Each statement in this section is an inference.

- `0x004D6F40` starts a fade out and `0x004D6F00` starts a fade in. Under that
  reading, bit value 1 of slot 1 means fade in on entry and bit value 2 means
  fade out before leaving. The base value 3 does both. `PhaseExit` returns 2
  and so skips the fade in.
- Slot 3 is an input hook. The three forwarded-to routines look like input
  event dispatchers, and the overrides fit: `PhaseCredit` and `PhaseDemo`
  request their successor from it, and `PhaseInstall` resets its idle stamp.
- The `TitlePhase` handlers pair `0x008865B0` with `Button_Exit`, `0x00886610`
  with `Button_Movie` and `0x008866E0` with `Button_Credit`. Under that
  pairing Exit selects 24, Movie selects 22 and Credit selects 23.
- `0x004DB5B0` is a message dialog result callback, by slot shape only.
- In `PhaseDemo`, `0x8AD00000` is a file id that becomes a data path, the
  three `0x00ABD0xx` routines query a media player, and the phase plays a
  movie with timed captions from `_movie`. It returns to the id at `+8` when
  playback ends or on input.
- `0x004B7650` in the `CISLoginPhase` show slot starts a sound or music cue.
- When startup makes the extra request for 1 or 2, no phase exists yet, so
  that phase is built at once and the returned id 4 stays pending at `+0x98`.
- With the registered default `gamemode` 2 the first request is id 4, and the
  logo end releases a preloaded id 10. The default path assembled from the
  observed edges is: optional 1 or 2, then 4, then 10, then 21, then 11 or 12.
  From the title screen the edges are 10 to 22 and back, 10 to 23 and back,
  and 10 to 24.
- Arms 4 and 6 of the logo end routine are not reached from startup, because
  startup sends those `gamemode` values to ids 13 and 14. A logo phase started
  for `gamemode` 7 or 8 has no exit through that routine.

Reachability, as a static lower bound over direct calls and literal pushes:

| Ids | Reading |
| --- | --- |
| 16, 17, 18 | A closed installer group. Entry needs `gamemode` 5 at the logo end. Not entered in a default launch. |
| 14 | Requested only by startup for `gamemode` 6. |
| 13 | Requested only by startup for `gamemode` 4. |
| 15 | No request site. Not requested in a retail launch. |
| 5 to 9 | No request site. |
| 3 | Reached only as a preload. |
| 19 | Requested for `gamemode` 3. The factory returns null, which leaves `+0xA0` null with `0x13` at `+0x94`. |
| 22 | Reached in a default launch from the title screen. |

The bound excludes two sources: a `BootupManager` command `0x1F` whose data
holds the id, and any write to `MainElement+0x98` outside the routines read
here.

## Consequences for a server or client implementation

- The phase sequence is client local. No request site on this page reads a
  packet field, so a server does not select phases directly. The in-game
  sites that follow server traffic are on the two linked net pages.
- A client reimplementation can model the manager as one current phase, one
  pending id and one preload queue. A phase changes only through the request
  routine or a preload release, never through a return value of its update.
- A request for the current or pending id is a no-op. A reimplementation that
  re-enters the same phase on a repeated request departs from the client.
- A request is deferred while the current phase reports bit value 2 from
  slot 1, and is applied by a later update once `0x004D6F90` returns false.
- The default launch path needs ids 1, 2, 4, 10, 11, 12, 21, 22, 23 and 24.
  The installer, patch, CIS login and optimize test phases are selected only
  by a non-default `gamemode`.
- Id `0xA` clears the global byte `0x01338D28` on every request, including a
  return to the title from the movie or credits.

## Unknowns and limits

- What ends `PhaseCISLogin`. Its slots 2 and 3 are the base stubs, and
  neither it nor `CISLoginPhase` calls the request routine or the wrapper.
  Where the CIS login exchange is implemented was not found.
- Which three input events reach slot 3 through `0x0091F200`, `0x0091F440`
  and `0x0091F4B0`.
- The producer of `BootupManager` command `0x1F`. No enqueue with that
  literal was found among the direct calls of `0x006AE490` and `0x006AE530`.
  Two sibling enqueue routines, `0x006AE600` and `0x006AE6D0`, were not read.
- The meaning of the fields that `0x004B68B0` and `0x004B6900` read, and of
  the text at `[container+0x4F4]+0xF0`, which gate the requests for ids 1
  and 2.
- Whether a command line argument or a config file changes `gamemode` at run
  time.
- The exact meaning of each `PhaseDemo` player query and of `0x03A2000F`.
- The roles of `0x004D6F00`, `0x004D6F40` and `0x004D6F90` beyond the call
  sites above.
- Absence claims here cover direct rel32 calls, literal pushes and whole-file
  dword scans. They do not cover computed targets.
