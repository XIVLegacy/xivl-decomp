# BootupActor, BootupElement and the BootupManager form loaders

Retail 1.23b `ffxivgame.exe` has three separate objects on its boot path.
`Application::Scene::Actor::System::BootupActor` is a scene actor that owns no
loader. `Application::Main::Element::System::BootupElement` requests that actor
and forwards commands to it. `Application::Main::Menu::Bootup::BootupManager`
owns the form loaders and holds the title request back until they report
loaded. No path in the load arm raises an error dialog or exits.

Each fact carries a tier. `STATIC` is read from the cited instructions or
data. `INFERRED` is a role, name or run-time result that the bytes do not
state. `UNKNOWN` was not traced.

## Input and method

The input is retail 1.23b `ffxivgame.exe`, 15996808 bytes, PE32 image base
`0x00400000`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Addresses are VAs. Routines and branches were located with the Ghidra 12.1.4
decompiler and disassembly listing. Each cited instruction was then decoded
again with Capstone from the executable bytes, mapped through the PE section
table. RTTI names were read from the type descriptors that the complete-object
locators at `[vtable - 4]` cite, and the classes appear in
[`config/ffxivgame.rtti.json`](../../config/ffxivgame.rtti.json). Import names
come from the PE import table. Writer scans search the code section for a
32-bit displacement. All results are static. No client was executed.

## What this page covers

- The BootupActor constructor, its factory and two of its virtual slots.
- The BootupElement messages that create and command that actor.
- The BootupManager loader members, their construction order and the form
  each one opens.
- The command 1 arm that opens the forms, polls their loaded bytes and
  requests the title phase.
- The route from process start to that request, and what a failed open does.

The logo, rating and title phases are on
[bootup phase owners](bootup-phase-owners.md). The other BootupManager
commands are on
[logout and title return](../net/logout-and-title-return.md#bootupmanager-command-numbers).

Below, B is the BootupManager and S is B `+0x34`, the receiver of its update.
A field at S `+n` is the same field as B `+n+0x34`.

## Static evidence

### BootupActor

STATIC. The vtable `0x00FB86C4` is named by
`.?AVBootupActor@System@Actor@Scene@Application@@`. The constructor
`0x00613530` installs it at `0x0061357C`. The one rel32 caller of the
constructor is `0x0079FA34` in the factory `0x0079F9E0`, which allocates
`0x2D0` bytes (push at `0x0079FA01`). The factory is stored at offset `+0x10`
of the actor factory vector, index 4, at `0x007A058D`.

STATIC. The constructor passes its four arguments and the literal `0x0F`
(push at `0x0061356C`) to the base constructor `0x006329C0` at `0x00613571`.
That base installs the vtable `0x00FBC03C`, named
`Application::Scene::Actor::CDevActor`. The constructor then clears byte
`+0x138`, dwords `+0x13C` and `+0x140` and byte `+0x240`. It copies a
`0x74`-byte record from `0x012B67D8` to `+0x144` through `0x0061FD20`, a
`0x68`-byte record from `0x012B6850` to `+0x1B8` through `0x0061FDD0`, and 20
bytes from `0x0133DD38` to `+0x220`. The body `0x00613530..0x0061360B` holds
no allocator call and constructs no member that has a vtable. Allocations
inside the base constructor were not examined.

STATIC. Slot 157, the cell `0x00FB8938`, is `0x00617070`. It subtracts 3 from
its selector, bounds the result at `0x18` and jumps through the 25-entry table
at `0x00617280` (`0x00617074..0x00617080`). It therefore handles selectors 3
to 27. An out-of-range selector reaches the bare return at `0x0061727A`.

| Selector | Arm | Effect |
| ---: | --- | --- |
| 3 | `0x00617087` | Passes the first payload byte to `0x0060E030`, which stores it at actor `+0x138` and, when `[[actor+0x118]+0x64]` is not null, at `+0x480` of that object |
| 4 | `0x00617097` | Stores the payload byte at `+0x139` and sets byte `+0x240` to 1 |
| 9 | `0x0061727A` | Bare return |

The arms for selectors 5 to 8 and 10 to 27 were read once and not checked a
second time. They are left out of this table.

STATIC. Slot 141, the cell `0x00FB88F8`, is `0x006177D0`. It returns when
byte `+0x138` is 0 (`0x006177D3`). Otherwise it calls `0x00616BD0` with its
argument, then `0x00616780`, `0x006167E0`, `0x00614E00` and `0x006140C0`.

STATIC. The destructor body `0x00614D80` installs `0x00FB86C4` again. When
byte `+0x240` equals 1 it clears that byte and calls `0x006140C0`
(`0x00614DB6..0x00614DC6`). It writes 0 to byte `+0x480` of
`[[actor+0x118]+0x64]` when that pointer is not null
(`0x00614DCB..0x00614DD8`), then calls the base destructor `0x006325E0` at
`0x00614DE9`. It frees nothing itself.

### BootupElement and the actor request

STATIC. The element factory `0x005333C0` allocates `0x130` bytes (push at
`0x005333E1`) and calls the constructor `0x0055EB70` at `0x00533414`. After
the base constructor `0x004DAB50` it installs the vtables `0x00FA4640` at `+0`
and `0x00FA451C` at `+8`, both named
`Application::Main::Element::System::BootupElement`, and clears byte `+0xA0`.

STATIC. The constructor builds a message through `0x004EC130` from the element
id at `+0x88`, type `0x0D` and the dword `0x0F` (pushes at `0x0055EBD5` and
`0x0055EBD7`). The message holds the id at `+0x90`, the word `0x0D` at
`+0x94`, the word 4 at `+0x96` and the dword `0x0F` at `+0x10`. The
constructor submits it through `0x004D6780`, virtual `+0x0C` of the object at
element `+0x84`. The destructor body `0x0055EC70` submits a type `0x0E`
message built by `0x004EC080` the same way (`0x0055ECCC..0x0055ECD0`) and
then calls the base destructor `0x004DB6A0`.

STATIC. The scene dispatch `0x007C93C0` compares the message type with `0x0D`
at `0x007C94A5`. With length 4 and no actor under the message key it calls
`0x007C9110` with the payload dword at `0x007C94CF`. That routine calls the
factory dispatch `0x007A02D0` at `0x007C9181`. The dispatch indexes its
factory vector with the type minus `0x0B` (`0x007A02E2`,
`0x007A030E..0x007A0315`). Payload `0x0F` selects index 4, the BootupActor
factory. The byte table `0x007A043C` and dword table `0x007A040C` at
`0x007A031F..0x007A032F` belong to a second switch on the same value that
runs after the factory returns. The same dispatch is described for other
types on
[attribute resource and scene binding](attribute-resource-and-scene-binding.md).

STATIC. The element's command wrappers go through `0x004D7980`, which adds
`0x15` to the command (`0x004D79D2`) and submits under the element id. For
message types `0x15` to `0x115` the scene dispatch calls actor virtual
`+0x274`, slot 157, with the type minus `0x15`, the payload and the length
(`0x007C95D3..0x007C95F2`). A wrapper command N therefore arrives as selector
N of slot 157. The wrappers at `0x0055C260..0x0055C336` send commands 9, 8, 3
with one byte, 4 with one byte, 5, 6, 7 and `0x0C`. Command 9 reaches the bare
return in the BootupActor table.

### BootupManager loader members

STATIC. The phase factory case at `0x0055E217` allocates `0x41F0` bytes, calls
the BootupManager constructor `0x006B3210` with mode 0 and returns B `+0x34`
(`0x0055E255`). The constructor builds these members in this order. All
classes are in `Application::Main::Menu::Bootup`.

| Order | Call site | Constructor | Member at B | Class | Vtable |
| ---: | --- | --- | --- | --- | --- |
| 1 | `0x006B32F0` | `0x00882DC0` | `+0x238` | `Progress` | `0x010519A0` |
| 2 | `0x006B3301` | `0x00883670` | `+0x440` | `ExtraIcon` | `0x01051E44` |
| 3 | `0x006B3312` | `0x00883D10` | `+0x608` | `DescriptionLoader` | `0x0105245C` |
| 4 | `0x006B3323` | `0x00884700` | `+0x7F8` | `HelpBarLoader` | `0x01052634` |
| 5 | `0x006B3334` | `0x00863190` | `+0x9C0` | `CharacterCreation::TribeStatus` | `0x0104C400` |
| 6 | `0x006B3345` | `0x00884B00` | `+0xBC0` | `CharacterStatusWindow` | `0x01052DE4`, secondary `0x01052DD8` |
| 7 to 12 | `0x006B3356..0x006B33AB` | `0x0088D790` | `+0xE60`, `+0x1038`, `+0x1210`, `+0x13E8`, `+0x15C0`, `+0x1798` | `BootupDialog` | `0x0105657C` |
| 13 | `0x006B33BC` | `0x0088D310` | `+0x1970` | `Waiting` | `0x010562E8`, secondary `0x010562DC` |

Each constructor first calls the `LoaderBase` constructor `0x008D7740`. Only
the `TribeStatus` constructor opens its form itself. It opens
`\system\bootup\charactercreation\TribeStatus.form` through the call at
`0x008631FC`.

### Loader base and the loaded byte

STATIC. `0x008D7740` calls `0x006A5230`, installs the vtable `0x01062DE4`
(`LoaderBase`) and clears byte `+0x1B8`. `0x006A5230` calls `0x006A51C0`,
which installs `0x00FCFE58` (`ErrorBase`). It then installs `0x00FCFE68`
(`XamlMenuBase`), clears bytes `+0x34` and `+0x35`, and builds a routed event
handler at `+0x38` with the callback `0x006A4D30`, a reader at `+0x68` through
`0x0096B120` and a holder at `+0x1B0`.

STATIC. The form opener `0x006A52D0(path)` allocates `0x20` bytes for an
`AsyncCompletedEventHandler<XamlMenuBase>` (vtable `0x00FCFE90`) with the
menu as owner and `0x006A5000` as the routine (push at `0x006A530E`). It
registers the handler through `0x0096BE00` and makes `0x0096BA70(path, 0)` on
the reader at `+0x68` its last call (`0x006A533E`). It returns that call's
`AL`.

STATIC. In `0x0096BA70`, `AL` is 0 at `0x0096BB71` when both probes through
`0x0090FBC0` fail (`0x0096BB0F`, `0x0096BB2D`) or when reader dword `+0xE8` is
already nonzero (`0x0096BB78`). `AL` is 1 at `0x0096BC75` after the routine
fills reader `+0xE4`, `+0xEC` and `+0xE8` and calls `0x0096B4B0`. The path
resolution inside this opener is on
[Sqwt form locale resolution](sqwt-form-locale-resolution.md).

STATIC. The completion `0x006A5000` stores the loaded root in the holder at
`+0x1B0`, writes 1 to byte `+0x34` at `0x006A5056` and calls the menu's own
virtuals `+0x10` and `+0x14`. When byte `+0x35` is nonzero it clears that
byte and, if `0x0096DE30(1, 0)` returns true, calls own virtual `+0x18`.

### Command 1, first pass

STATIC. The update arm for command 1 is `0x006B0699`. When the predicate
`0x004D75B0` returns true and dword S `+0x1B78`, the substate, is 0, the arm
stores the results of `0x004D7390`, `0x004D7320` and `0x004D7330` at S
`+0x24`, S `+0x30` and S `+0x1FC`. It then opens the forms in this order.
Paths are under `\system\bootup\`.

| Order | Call site | Member at S | Class | Routine | Form |
| ---: | --- | --- | --- | --- | --- |
| 1 | `0x006B06E8` | `+0x204` | `Progress` | slot 9, `0x00882ED0` | `Progress.form` |
| 2 | `0x006B06F9` | `+0x40C` | `ExtraIcon` | slot 9, `0x00883740` | `LegacyIconWidget.form` |
| 3 | `0x006B070A` | `+0x5D4` | `DescriptionLoader` | slot 9, `0x00883E10` | `Description.form` |
| 4 | `0x006B071B` | `+0x7C4` | `HelpBarLoader` | slot 9, `0x008847B0` | `HelpBar.form` |
| 5 | `0x006B072C` | `+0xB8C` | `CharacterStatusWindow` | slot 9, `0x00884940` | `CharacterSelection.form` |
| 6 to 11 | `0x006B0735..0x006B0776` | `+0xE2C`, `+0x1004`, `+0x11DC`, `+0x13B4`, `+0x158C`, `+0x1764` | `BootupDialog` | `0x0088D860` with index 0 to 5 | see the next table |
| 12 | `0x006B078A` | `+0x193C` | `Waiting` | slot 9, `0x0088D0D0` | `Waiting.form` |

Slot 9 is virtual `+0x24`. Each slot 9 body builds its path string and calls
`0x006A52D0`. `TribeStatus` at S `+0x98C` is not opened here.

STATIC. `0x0088D860` replaces an index of 6 or more with 0 after a signed
compare (`0x0088D89F..0x0088D8A6`). A negative index is not clamped. It reads
the 8-byte entry of the table at `0x010565A4`, a name pointer at `+0` and a
byte at `+4`. It copies the byte to object `+0x1D2` (`0x0088D8AF`), formats
the name with `\system\bootup\%s` (`0x0105650C`) into a `0x100`-byte stack
buffer and calls `0x006A52D0` at `0x0088D8FB`.

| Index | Form | Byte |
| ---: | --- | ---: |
| 0 | `BootupDialog_NoBtn.form` | 1 |
| 1 | `BootupDialog_Btn1.form` | 1 |
| 2 | `BootupDialog_Btn1Btn2.form` | 1 |
| 3 | `BootupDialog_NoBtn.form` | 0 |
| 4 | `BootupAlertDialog_Btn1.form` | 1 |
| 5 | `BootupAlertDialog_Btn1Btn2.form` | 1 |

STATIC. After the `Waiting` call the arm calls `GetTickCount` through the
import cell `0x00F3E1BC` at `0x006B078C` and stores the result at S `+0x1C68`
(`0x006B079A`). It then builds three phase menus. Each constructor opens its
form through `0x006A52D0`.

| Field at S | Size | Constructor | Class | Form | Open call | Prior value |
| --- | ---: | --- | --- | --- | --- | --- |
| `+0x1BFC` | `0x3C0` | `0x00885DC0` | `TitlePhase` | `TitlePhase.form` | `0x00885E5C` | deleted through slot 0 with argument 1 |
| `+0x1C08` | `0x3D0` | `0x0088C810` | `AccountSelectionPhase` | `AccountSelectionPhase.form` | `0x0088C87D` | deleted the same way |
| `+0x1C0C` | `0x860` | `0x0088B070` | `CharacterSelectionPhase` | `BootupMenu.form` | `0x0088B123` | not deleted |

The arm increments the substate at `0x006B0876`, stores the
`CharacterSelectionPhase` pointer at `0x006B087D` and jumps to `0x006B25A2`
without clearing the command. A failed allocation stores null.

STATIC. None of the slot 9 bodies, `0x0088D860`, the three phase constructors
or the `TribeStatus` constructor tests the `AL` that `0x006A52D0` returns. The
arm discards every result.

### Command 1, later passes

STATIC. With a nonzero substate the arm runs the tests below in order. Every
failed test jumps to `0x006B25A2`, which leaves command 1 in S `+0x44`. The
update `0x006B0220` takes a new command only when S `+0x44` is 0
(`0x006B0296..0x006B029B`).

| Order | Site | Test |
| ---: | --- | --- |
| 1 to 3 | `0x006B0888..0x006B08A6` | bytes S `+0xE60`, `+0x1038`, `+0x1210` nonzero, the `+0x34` byte of `BootupDialog` 0, 1 and 2 |
| 4 | `0x006B08AC` | byte S `+0x608`, `DescriptionLoader` |
| 5 | `0x006B08B8` | byte S `+0x7F8`, `HelpBarLoader` |
| 6 | `0x006B08C4` | byte S `+0x238`, `Progress` |
| 7 | `0x006B08D0` | byte S `+0xBC0`, `CharacterStatusWindow` |
| 8 | `0x006B08DC` | byte S `+0x1970`, `Waiting` |
| 9 to 11 | `0x006B08E8..0x006B0906` | bytes S `+0x13E8`, `+0x15C0`, `+0x1798`, `BootupDialog` 3, 4 and 5 |
| 12 | `0x006B090C` | byte S `+0x9C0`, `TribeStatus` |
| 13 | `0x006B0918`, `0x006B0926` | the `TitlePhase` pointer at S `+0x1BFC` is not null and its byte `+0x34` is nonzero |
| 14 | `0x006B092F..0x006B0940` | `GetTickCount` less the stamp at S `+0x1C68` is above `0x5DC`, an unsigned `jbe` |
| 15 | `0x006B0946` | byte S `+0x3E5C` nonzero |

Each tested member byte is the member's own `+0x34`. `ExtraIcon`, the
`AccountSelectionPhase` at S `+0x1C08` and the `CharacterSelectionPhase` at S
`+0x1C0C` are not tested.

STATIC. `0x006B0952` then compares dword S `+0x414C` with 1. This is B
`+0x4180`, where the constructor stores its mode at `0x006B3661`. When equal
the arm jumps to `0x006B2593`. Otherwise it calls `0x006AF200(1, 0)` on B
(`0x006B095F..0x006B0965`) and then reaches `0x006B2593`, which zeroes S
`+0x1B7C`, S `+0x1B78` and S `+0x44`.

STATIC. `0x006AF200` jumps through the table at `0x006B0098` by its first
argument minus 1 (`0x006AF242..0x006AF24E`). Value 1 selects `0x006AF34C`.
That arm queues command `0x3A` through `0x006AE490` (`0x006AF41F`). It
allocates `0x3C0` bytes and constructs a `TitlePhase` at B `+0x1C30` only
when that field is null (`0x006AF432..0x006AF467`). It posts
`0x006AE530(0x18, record, 0x0C)` at `0x006AF492`, where the record holds that
pointer and the second argument. It allocates `0x1D0` bytes for the object
that `0x008838A0` builds at B `+0x1BA8` when that field is null, and stores
the first argument at B `+0x1C98` (`0x006B0079`). B `+0x1C30` is S `+0x1BFC`,
the field that the command 1 arm filled and tested. The B `+0x1BA8` object is
identified as `BootupBg` on
[character select status block](character-select-status-block.md).

### The scene predicate

STATIC. `0x004D75B0` loads the pointer at receiver `+0x174F0` and tail-jumps
to its virtual `+0x10`, slot 4. A displacement scan of the code section finds
one write of `+0x174F0`, at `0x004DC175` in the constructor `0x004DBF40`,
which stores its second argument. The wrapper constructor `0x004DC3A0`
forwards its fifth argument there. Its caller at `0x004B3697` passes
`[edi+0x5C]`, which `0x004B3585` stored from the result of the constructor
`0x004E81A0` (call `0x004B356E`). `0x004E81A0` installs the vtable
`0x00F91DE8`, named `Application::Scene::SceneModule`, over `0x00F91DCC`,
`SceneModuleInterface`.

STATIC. `SceneModule` slot 4 is `0x004E8250`. It reads two counters with
`InterlockedExchangeAdd(address, 0)` through the import cell `0x00F3E1A4`. It
returns 1 only when the counter at `[module+0x3C]+0x38C` is nonzero and the
counter at module `+0x14` is at most 1 (signed `jg` at `0x004E8276`).
Otherwise it returns 0. Other callers of `0x004DBF40` were not searched.

This is the same predicate that gates the logo and rating updates on
[bootup phase owners](bootup-phase-owners.md#logo-screen).

### The S +0x3E5C byte

STATIC. A displacement scan of the code section for `0x3E5C` and `0x3E90`
finds three instructions on this field. The read is at `0x006B0946`. One
write is `mov byte [ebp+0x3E90], 1` at `0x006B35BA` in the BootupManager
constructor. The other is at `0x006B5374` in `0x006B5370`, which stores its
byte argument and returns with `ret 4`. `0x006B5370` is the cell `0x00FD25F0`,
slot 4 of the S-side BootupManager vtable `0x00FD25E0`. The scan is a lower
bound. A write through another base pointer or a block copy is not excluded.

STATIC. The preload routine `0x00565B20` calls the phase factory `0x0055E010`,
then slot 4 of the returned phase with 0 (`0x00565B39..0x00565B3D`), and
queues the phase at element `+0xA4`. For factory argument `0x0A` the returned
pointer is S, so that call is `0x006B5370` and the byte becomes 0. The element
update `0x00565B70` calls slot 4 with 1 on the queue head at `0x00565C50` and
at `0x00565C7D`, and clears element byte `+0x9C`. `0x005647F0` sets that
element byte.

### Constructor tail and modes

STATIC. All modes first call `0x004D7400(0, 0)` (`0x006B3A84`). The mode is
compared with 1 at `0x006B3A8D` and with 2 at `0x006B3B50`.

| Mode | Steps |
| ---: | --- |
| 0 | Queues command 1 (`0x006B3B66..0x006B3B6A`) |
| 2 | Calls `0x00565AA0(0x18)` on the element that `0x004D7300` returns (`0x006B3B58..0x006B3B61`), then queues command 1 at the same site |
| 1 | Calls `0x005606B0` with four zero floats and `0x1E`, `0x00886000(1.0, 0x7D0)` whose result goes to `0x004B7650`, and `0x0093C3C0` with pushes 1, 0, 0. Queues command `0x15` (`0x006B3AEB`), calls `0x004D6F00(0)`, queues command 1 (`0x006B3AFD`). Calls `0x004E1EB0` at `0x006B3B34` and, on a zero return, `0x006A43A0(0x3A99, 0x3F2)` (`0x006B3B3D..0x006B3B49`) |

The `0x004E1EB0` call and the `0x3A99`, `0x3F2` pair are the lobby dial and
error 15001 with detail 1010 on
[lobby dial refusal and error text suffix](../net/lobby-dial-refusal-and-error-text-suffix.md).
The `0x00886000` request is listed on
[client-initiated music](client-music-initiators.md#title-and-login). The
roles of `0x005606B0` and `0x0093C3C0` are `UNKNOWN`.

### Startup selector and logo end

STATIC. `0x004D7EA0` reads config group 2 key 8 (`0x004D7F3B..0x004D7F42`),
the `gamemode` value on
[in-game patch version check](../net/ingame-patch-version-check.md). Values
4, 6 and 7 return `0x0D`, `0x0E` and `0x14`. Any other value first requests
phase 1 through `0x00565AA0` when `0x004B68B0` is true, or phase 2 when
`0x004B6900` returns 2 and the parsed integer is at least `0x7D0`
(`0x004D7F5E..0x004D7F90`). It then returns 4, and the caller requests phase
4 at `0x004D9248`. `0x00565AA0` stores the request at element `+0x98` and
builds it at once through `0x005659E0` unless the current phase at `+0xA0`
reports bit 2 from slot 1.

STATIC. The logo menu show slot calls `0x00565B20(0x0A, 0)` when `0x004D7200`
returns 2 (`0x0056B80E..0x0056B828`). `0x004D7200` returns the same config
value.

STATIC. The logo end routine `0x0056A040` reads that value, subtracts 2,
bounds the result at 4 and jumps through the table at `0x0056A0A4`.

| Value | Target | Action |
| ---: | --- | --- |
| 2 | `0x0056A05A` | Tail-jumps to `0x005647F0` on the element that `0x004D7300` returns |
| 3 | `0x0056A06A` | `0x00565AA0(0x13)` |
| 4, 6 | `0x0056A090` | `0x00565AA0(0x0A)` |
| 5 | `0x0056A07D` | `0x00565AA0(0x10)` |
| other | none | Returns with no call |

`0x005647F0` sets element byte `+0x9C` when it is clear and the queue count at
`+0xB4` is nonzero, and calls `0x004D6F40(0)` when the queue head's mode is 0
or 1.

## Interpretation

Each item here is INFERRED.

- BootupActor is a scene-side controller that takes selectors from
  BootupElement. It is not part of the load sequence.
- The queue object at element `+0x84` delivers a submitted message to the
  scene dispatch `0x007C93C0`. The transport between the two was not traced.
- Byte `+0x34` of a form menu is its loaded flag. Byte `+0x35` is a pending
  show flag.
- `0x0090FBC0` is the file test described on
  [Sqwt form locale resolution](sqwt-form-locale-resolution.md). A nonzero
  reader `+0xE8` means a load in progress. `0x0096B4B0` queues an asynchronous read. The
  loads are therefore asynchronous, and a 0 return from the opener means a
  missing file or a busy reader.
- On the logo preload route, test 15 of the command 1 arm waits for the
  manager to be promoted from the preload queue to the current phase. The
  forms can load behind the logo, and the title request cannot fire before
  the logo ends. A manager requested directly keeps the constructor value 1.
- The boot order for `gamemode` 2 joins the observed steps as follows.
  1. `0x004D7EA0` returns 4 and the logo phase is requested.
  2. The logo show slot preloads factory argument `0x0A`. The BootupManager
     constructor runs in mode 0 and queues command 1. Slot 4 with 0 clears S
     `+0x3E5C`.
  3. Command 1 opens the forms once the scene predicate is true.
  4. At logo end `0x005647F0` sets element byte `+0x9C`.
  5. The element update calls slot 4 with 1 on the queued manager.
  6. Command 1 passes its tests and calls `0x006AF200(1, 0)`, which reuses
     the loaded `TitlePhase` and posts command `0x18` for it.
- If one of the thirteen tested forms cannot be opened, its `+0x34` byte
  stays 0 and command 1 stays pending with no error dialog and no exit on
  that path. The arm `0x006B0699..0x006B096A` holds no call to `0x006A43A0`,
  no dialog id and no exit call. Its only time test is the 1500 millisecond
  minimum. The only write of a form menu's `+0x34` byte found is the
  completion at `0x006A5056`. A failed open of the `ExtraIcon`,
  `AccountSelectionPhase` or `CharacterSelectionPhase` form does not block
  the arm.

## Consequences for a server or client implementation

- No server traffic takes part in the mode 0 and mode 2 load sequence. The
  first network step on this page is the lobby dial of mode 1.
- A client implementation needs twelve loader forms and the `TitlePhase`
  form loaded before it shows the title. The `ExtraIcon` form and the two
  selection phase forms are opened in the same pass and are not waited on.
- The title request follows the form opens by more than 1500 milliseconds of
  `GetTickCount` time. The stamp is taken after the `Waiting` open call and
  before the three phase menus are built.
- On the logo preload route the title request also waits for the manager to
  become the current phase.
- In mode 1 the manager does not request the title phase from command 1.
  A dial refusal in that mode raises error 15001 with detail 1010.
- A reimplementation that wants retail behaviour on a missing boot form has
  no retail error path to copy. The observed arm waits without a timeout.

## Unknowns and limits

- What the two `SceneModule` counters count.
- Whether a reader that starts and then fails still raises the completion
  event, and whether code outside the command 1 arm intervenes when a form
  never loads. Writers of the `+0x34` byte through other paths were not
  searched.
- Whether phase 1 or 2 shows before the logo on the default route.
- The run-time ordering and per-frame cadence of the joined boot steps.
- The BootupActor arms for selectors 5 to 8 and 10 to 27, and any allocation
  inside the `CDevActor` constructor.
- The stack depth at `0x004DC154` is taken to equal the depth after the
  prologue of `0x004DBF40`.
- The displacement scans do not see a write through a different base
  pointer, a register-indirect write or a block copy.
- All results are static. Nothing here was checked in a running client.

## Reproduction

Check the executable size and SHA-256, map VAs to file offsets through the
section table, and disassemble each cited routine from its entry. Read the
vtable cells `0x00FB8938`, `0x00FB88F8` and `0x00FD25F0`, the jump tables at
`0x00617280`, `0x0056A0A4` and `0x006B0098`, the dialog table at `0x010565A4`
with its name strings, and the locators at `[vtable - 4]` for each cited
vtable. Scan the code section for rel32 calls to `0x00613530` and for the
displacements `0x174F0`, `0x3E5C` and `0x3E90`. No decompiled body or ignored
export is a tracked evidence dependency.
