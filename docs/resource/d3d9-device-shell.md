# 1.23b Direct3D 9 device shell

Retail 1.23b `ffxivgame.exe` (15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, PE32
image base `0x00400000`) creates one Direct3D 9 interface and one device.
This page records how the client creates them, which present parameters it
writes, how it reacts to a failed call, and what its present, reset and window
mode paths do. All addresses are VAs.

The evidence is static. It comes from the Ghidra 12.1.4 decompiler and
disassembly listing, checked against a Capstone decode of the same
instructions, relative call and jump scans of `.text`, raw dword scans of
every section, and a parse of the PE import directory. Nothing here was checked
in a running client.

## What this page covers

- the `Direct3DCreate9` call site and the display creation call chain
- the checks made before device creation
- the `D3DPRESENT_PARAMETERS` block as written, and the `CreateDevice`
  arguments
- the handling of a failed call
- the frame-end present, the device status arm and the reset routine
- the window mode request path and the dialog box mode calls

The renderer passes are out of scope. The gamma blit at present time is in
[present-gamma-blit.md](present-gamma-blit.md). The startup order around these
calls is in [process-startup-order.md](process-startup-order.md). The config
fields that feed the startup object are in
[system-configuration-consumers.md](../input/system-configuration-consumers.md).

Interface method names on this page follow the `d3d9.h` vtable order applied
to the observed slot offset. Field names in the present-parameter block follow
the standard `D3DPRESENT_PARAMETERS` layout applied to the observed offsets.
Format, flag and error names are by value. None of these names is a symbol in
the binary.

## Static evidence

### Globals

Each row is taken from the instructions cited in the sections below.

| VA | Content |
|---|---|
| `0x01329830` | `IDirect3D9` pointer |
| `0x01329834` | `IDirect3DDevice9` pointer |
| `0x01329838` | present-parameter block, `0x38` bytes |
| `0x01329428` | renderer object pointer, object size `0x1BC` |
| `0x0132987C` | manager object pointer |
| `0x01329894` | adapter monitor handle |
| `0x012660E0` | current Windowed value, 1 in `.data` |
| `0x012660E4` | requested Windowed value, 1 in `.data` |
| `0x01329890` | pending window mode latch |
| `0x0132989C` | byte that selects the device status arm at frame end |
| `0x01329880` | byte latch for the private message `0xE01` |
| `0x01328ED0` | set to the renderer pointer once the device exists |

Renderer object fields used below: `+0x10` caps block, `+0x140` display record
list, `+0x150` primary display record, `+0x154` display mode, `+0x164`,
`+0x168` and `+0x16C` format, depth and multisample indices, `+0x170` and
`+0x174` texture memory values, `+0x1A8` an object notified around a reset.

A display record is `0x24` bytes: `+0x04` width, `+0x08` height, `+0x0C`
height divided by width as a float, `+0x10` window handle, `+0x18` swap chain,
`+0x1C` back buffer wrapper, `+0x20` depth target wrapper.

### Interface creation

`0x0041FED0` has one relative caller, `0x0041885F`. At `0x0041FEF3` it tests
`[0x01329428]` and returns with AL = 1 at `0x0041FEFC` when it is already
nonzero. Otherwise it allocates the `0x1BC`-byte renderer object (allocator
`0x00419C40`, tag string `CDev.Engine.Dw.RenderInterface` at `0x00F58A8C`,
constructor `0x00421E90`) and stores it to `0x01329428` at `0x0041FF4D`.

`0x0041FF4B` pushes `0x20`, which is `D3D_SDK_VERSION` 32 by value.
`0x0041FF52` calls the thunk `0x009FC756`, a `jmp [0x00F3E5F8]` whose import
is `d3d9.dll!Direct3DCreate9`. `0x0041FF57` stores EAX to `0x01329830` with no
null check. `0x0041FF61` then calls `0x0041B820`.

The call at `0x0041FF52` is the only relative transfer to the thunk in
`.text`. A raw dword scan of every section finds `0x00F3E5F8` only as the
thunk operand at `0x009FC758`. The system information routine in
[config-system-information.md](../input/config-system-information.md) resolves
`Direct3DCreate9` on its own and does not use this global.

### Display creation call

The function whose assert strings name it
`SQEX::CDev::Engine::Fw::Framework::Graphics::GraphicsManager::innerConstruct`
(string at `0x0109AE10`, file `.\Graphics\GraphicsManager.cpp`) calls the thunk
`0x0041EF90` at `0x00A476BC`. The thunk jumps to `0x0041EA30`. With
`fixed = [0x01323914]` loaded at `0x00A47624`, the arguments are:

| Argument | Value | Instruction VAs |
|---|---|---|
| a1 window handle | `[fixed+0x50]` | `0x00A476AE..0x00A476BB` |
| a2 colour format index | 3 | `0x00A476A8` |
| a3 depth format index | 0 | `0x00A476A3` |
| a4 multisample index | 0 | `0x00A4769B` |
| a5 adapter | `[fixed+0x40]` | `0x00A4767E`, `0x00A47690` |
| a6 fullscreen byte | byte `[fixed+0x4E]` | `0x00A47674`, `0x00A47681`, `0x00A4768B..0x00A4768F` |
| a7 | `[fixed+0x44]` | `0x00A4767B`, `0x00A4768A` |
| a8 | byte `[fixed+0x4F]` | `0x00A47671`, `0x00A47677`, `0x00A47685..0x00A47689` |

The return value is stored to `[edi+8]`. A zero return asserts
`this->displayHandle != NULL` at line `0xBF` (`0x00A476E5`).

The config page maps `fixed+0x40` to config field `C+0x0C` and `fixed+0x4E`
to config field `C+0x10`. That mapping was not re-derived for this page.

### Window size capture in 0x0041EA30

`0x0041EAA6` compares the fullscreen byte with 0.

- Nonzero: `0x0041EAB6` calls `[0x00F3E46C]`, `USER32!GetWindowRect`.
- Zero: `0x0041EAC4` calls `[0x00F3E484]`, `USER32!GetClientRect`.

Neither return value is checked. The function allocates and zeroes a display
record, stores the window handle at `+0x10`, stores
`max(right - left, 1)` at `+0x04` (`0x0041EB16..0x0041EB3D`, signed) and
`max(bottom - top, 1)` at `+0x08` (`0x0041EB40..0x0041EB68`), and stores
height divided by width as a float at `+0x0C` (`0x0041EB87`, `0x0041EBA5`).
It forwards the record and a2 through a8 to `0x0041DF20` at
`0x0041EB83..0x0041EBA8`.

This function reads no config value and compares the size with no mode list.
When a device already exists and the format, depth or multisample index
differs from renderer `+0x164`, `+0x168` or `+0x16C`, an assert fires at line
`0xA74` (`0x0041EA45..0x0041EAA3`).

### Checks before device creation

`0x0041DF20` is cdecl with the eight arguments above, a1 being the display
record (argument loads at `0x0041DF5B..0x0041DF7E`). It saves a2, a3 and a4 to
renderer `+0x164`, `+0x168` and `+0x16C` (`0x0041DF87..0x0041DF93`) and then
makes four calls through `[0x01329830]`.

| Call VA | Slot | Method | Arguments | Nonzero result |
|---|---|---|---|---|
| `0x0041DFAC` | `+0x20` | GetAdapterDisplayMode | a5, renderer `+0x154` | assert, line `0x987` |
| `0x0041E020` | `+0x24` | CheckDeviceType | a5, 1, `[renderer+0x160]`, `0x00F595E8[a2]`, (a6 == 0) | assert, line `0x98A` |
| `0x0041E07B` | `+0x28` | CheckDeviceFormat | a5, 1, `0x16`, 0, 1, `0x434F5441` (`ATOC`) | tries the next row |
| `0x0041E0A6` | `+0x28` | CheckDeviceFormat | a5, 1, `0x16`, 0, 1, `0x41415353` (`SSAA`) | no action |
| `0x0041E0CE` | `+0x38` | GetDeviceCaps | a5, 1, renderer `+0x10` | assert, line `0x99B` |

A zero result for `ATOC` stores 1 to `0x01329878`. A zero result for `SSAA`
stores 2. No field of the caps block is compared in `0x0041DF82..0x0041E110`,
and no depth format, multisample or display mode check is made there.

A raw dword scan of `.text` finds 16 references to `0x01329830`. Through that
global the client invokes only these slots:

| Slot | Method | Load instruction VAs |
|---|---|---|
| `+0x08` | Release | `0x00422081`, global cleared at `0x0042209A` |
| `+0x10` | GetAdapterCount | `0x0041E1E9`, `0x0041E270` |
| `+0x14` | GetAdapterIdentifier | `0x0041E200` |
| `+0x20` | GetAdapterDisplayMode | `0x0041DF99` |
| `+0x24` | CheckDeviceType | `0x0041DFEE` |
| `+0x28` | CheckDeviceFormat | `0x0041CB70`, `0x0041CB9F`, `0x0041CBC5`, `0x0041E062`, `0x0041E08D` |
| `+0x38` | GetDeviceCaps | `0x0041E0BC` |
| `+0x3C` | GetAdapterMonitor | `0x0041E35A` |
| `+0x40` | CreateDevice | `0x0041E2CC` |

The remaining reference is the store at `0x0041FF57`. Slots `+0x18`
(GetAdapterModeCount), `+0x1C` (EnumAdapterModes), `+0x2C`
(CheckDeviceMultiSampleType) and `+0x30` (CheckDepthStencilMatch) are never
invoked through this global. This is a static lower bound. It covers loads of
`0x01329830` only. A copy of the pointer, or a pointer obtained from the
device, was not traced.

### Present parameters as written

`0x0041E110..0x0041E119` clear the `0x38` bytes at `0x01329838`. The writes
that follow are:

| Offset | Field | Value | Instruction VAs |
|---|---|---|---|
| `+0x00` | BackBufferWidth | record `+0x04` | `0x0041E154`, `0x0041E157` |
| `+0x04` | BackBufferHeight | record `+0x08` | `0x0041E15D`, `0x0041E17A` |
| `+0x08` | BackBufferFormat | `0x00F595E8[a2]` | `0x0041E122`, `0x0041E160` |
| `+0x0C` | BackBufferCount | 1 | `0x0041E190` |
| `+0x10` | MultiSampleType | `0x00F59678[a4]` | `0x0041E166`, `0x0041E16D` |
| `+0x14` | MultiSampleQuality | 0 | `0x0041E196` |
| `+0x18` | SwapEffect | 1 | `0x0041E13A` |
| `+0x1C` | hDeviceWindow | record `+0x10` | `0x0041E12F`, `0x0041E132` |
| `+0x20` | Windowed | (a6 == 0) | `0x0041DFF7..0x0041E004`, `0x0041E129` |
| `+0x24` | EnableAutoDepthStencil | 1 when a3 is nonzero, else 0 | `0x0041E1A5`, `0x0041E1BD` |
| `+0x28` | AutoDepthStencilFormat | `0x00F595E8[a3]` when a3 is nonzero, else 0 | `0x0041E19E`, `0x0041E1AB`, `0x0041E1C3` |
| `+0x2C` | Flags | 2 when a3 is nonzero, else 0 | `0x0041E1B1`, `0x0041E18A` |
| `+0x30` | FullScreen_RefreshRateInHz | 0 | `0x0041E14E` |
| `+0x34` | PresentationInterval | `0x80000000` | `0x0041E144` |

The Windowed value is mirrored to `0x012660E0` at `0x0041E1CF`. The
instruction at `0x0041E144` is the only `.text` reference to `0x0132986C`.

For the call from `GraphicsManager::innerConstruct` (indices 3, 0, 0) the
block holds format `0x16` (X8R8G8B8), one back buffer, multisample type 0,
swap effect 1 (discard), no automatic depth stencil, flags 0, refresh rate 0
and presentation interval `0x80000000` (immediate).

### Format and multisample tables

`0x00F595E8` holds 36 dwords up to the next table at `0x00F59678`:

| Index | Values |
|---|---|
| 0..8 | 0, `0x18`, `0x17`, `0x16`, `0x15`, `0x32`, 0, `0x71`, `0x74` |
| 9..17 | `0x72`, `0x21`, `0x20`, `0x50`, `0x50`, `0x4D`, `0x4B`, `0x53`, 0 |
| 18..26 | `0x70`, `0x22`, 0, `0x19`, `0x1A`, 0, `DXT1`, `DXT3`, `DXT5` |
| 27..35 | `0x33`, `0x23`, `0x23`, `0x21`, `0x20`, `0x1F`, `0x1F`, `INTZ`, `0x52` |

By value these are `D3DFORMAT` codes. Index 3 is X8R8G8B8, index 4 is
A8R8G8B8, indices 12 and 13 are D16, index 14 is D24X8, index 15 is D24S8 and
index 34 is the FOURCC `INTZ`. The table is referenced in `.text` at
`0x0041E006`, `0x0041E122` and `0x0041E19E`, and by three operands inside the
function at `0x0041CB70`.

`0x00F59678` holds 16 dwords: 0, then 2 through 16. Index 0 gives 0 and index
n gives n + 1. The value 1 is absent. It is referenced at `0x0041E166` and by
a 16-entry reverse search at `0x0041E7A0..0x0041E7AF`, and by operands near
`0x0041C522` and `0x0041C860`.

No bounds check on either index is visible in `0x0041DF20`.

### Device creation

The checks and the present-parameter fill run on every call of `0x0041DF20`.
`0x0041E1C9..0x0041E1D5` then test `[0x01328ED0]` and branch to `0x0041E69D`
when it is nonzero.

First call, `0x0041E1DB..0x0041E698`:

1. Adapter scan. `0x0041E1DB` compares byte `0x01329881` with 0 and skips to
   `0x0041E290` when it is zero. When nonzero, the code walks the adapters
   with GetAdapterCount (`0x0041E1F6`) and GetAdapterIdentifier
   (`0x0041E216`, assert line `0x9C0`) and calls `0x009D6090` at `0x0041E264`
   with the identifier field at `+0x200` and the string `PerfHUD`
   (`0x00F58DA4`). A nonzero return sets the adapter to the matching index and
   the device type to 2 at `0x0041E289..0x0041E28B`. The byte has one writer,
   `0x0041BC90` (store at `0x0041BC94`), reached through the thunk
   `0x00418160` from `0x00402ED0` after `push ebx` at `0x00402ECF`.
2. `0x00420010`, then the NVAPI calls described below.
3. CreateDevice at `0x0041E2E6` (slot `+0x40`, pushes at
   `0x0041E2D3..0x0041E2E2`):

   | Parameter | Value |
   |---|---|
   | Adapter | a5, or the scan index |
   | DeviceType | 1 (`0x0041E185`, `0x0041E1E1`), or 2 after a scan match |
   | hFocusWindow | record `+0x10` (`0x0041E2C9`) |
   | BehaviorFlags | `0x54` |
   | pPresentationParameters | `0x01329838` |
   | ppReturnedDeviceInterface | `0x01329834` |

   `0x54` is `0x40 | 0x10 | 0x04`, by value
   `D3DCREATE_HARDWARE_VERTEXPROCESSING | D3DCREATE_PUREDEVICE |
   D3DCREATE_MULTITHREADED`. A nonzero result asserts at line `0x9D7` with the
   function string
   `SQEX::CDev::Engine::Dw::RenderInterface::GRC::CreateBackAndDepthBuff_`
   (`0x00F58DD0`) and file `...\renderinterface\d3d9\d3d9ricore.cpp`
   (`0x00F58E18`), then falls through to `0x0041E32A`.
4. `0x004200A0`, whose result goes to byte `0x012660E8`.
5. GetAdapterMonitor into `0x01329894` (`0x0041E366`).
6. Device slot `+0x10` (GetAvailableTextureMem) twice, into renderer `+0x170`
   and a difference at `+0x174`.
7. An 8-byte manager object from constructor `0x00423480(device, a7, a8)`
   (`0x0041E3C0..0x0041E3D9`), stored to `0x0132987C`.
8. `[0x01328ED0]` = renderer pointer at `0x0041E3F2`.
9. GetSwapChain(0) at `0x0041E41A`, a back buffer fetch (assert line `0x9F4`)
   wrapped into record `+0x1C`, and SetRenderTarget at `0x0041E4E1`.
10. Two Clear calls (`0x0041E516`, `0x0041E599`, assert lines `0x9FB` and
    `0x9FE`), each followed by a swap chain Present (`0x0041E569`,
    `0x0041E5EC`).
11. A swap chain present-parameter read at `0x0041E614`, and
    GetDepthStencilSurface at `0x0041E632` when EnableAutoDepthStencil is 1.
12. `0x0041D9E0`.

Later calls, `0x0041E69D..0x0041E7FA`, run no device-level step:

- `0x0041E6B1` calls device slot `+0x34`, CreateAdditionalSwapChain, with
  `0x01329838` and record `+0x18`. The result is not checked.
- `0x0041E6C8` calls swap chain slot `+0x14`, GetBackBuffer. A nonzero result
  asserts at line `0xA23`. A `0x3C`-byte wrapper (constructor `0x00430C90`)
  goes to record `+0x1C`.
- When `[0x0132985C]` (EnableAutoDepthStencil) is nonzero, the back buffer's
  multisample value is reverse-searched in `0x00F59678`
  (`0x0041E7A0..0x0041E7AF`) and `0x0041E7CB` calls `0x00418B30` to build
  record `+0x20`.

### NVAPI shim

`0x0043299E` returns 0 when `[0x01266118]` is nonzero. Otherwise it calls
`LoadLibraryA` on `nvapi.dll` (`0x00F639C0`, call at `0x004329B0`) and
`GetProcAddress` for `nvapi_QueryInterface` (`0x00F639CA`, call at
`0x004329CC`). It queries id `0x0150E828` at `0x004329DD` and calls the result
at `0x004329E4`. On success it walks a table of pointer and id pairs from
`0x01266124` until an id of 0, replacing each pointer for which the query
returns non-null.

Every table pointer starts as the stub `0x00432998`, which returns
`[0x01266120]` (initial value `0xFFFFFFFC`) and writes nothing.

| Thunk | Table slot | Interface id | Call site in `0x0041DF20` |
|---|---|---|---|
| `0x00432F24` | `[0x012667B4]` | `0x348FF8E1` | `0x0041E29F`, argument: address of byte `0x01329882` |
| `0x00432F18` | `[0x012667A4]` | `0x239C4545` | `0x0041E2B9`, when bytes `0x01329882` and `0x01329883` are nonzero |
| `0x00432F1E` | `[0x012667AC]` | `0x2EC50C2B` | `0x0041E2C0`, when byte `0x01329882` is nonzero and `0x01329883` is zero |
| `0x00432F2A` | `[0x012667BC]` | `0xAC7E37F4` | `0x0041E348`, after device creation when both bytes are nonzero, arguments `[0x01329834]` and `0x01329898` |

Byte `0x01329883` is written only at `0x0041BC74`, reached from `0x00402ECA`
after `push 1` at `0x00402EBF`. Byte `0x01329882` has three `.text`
references, all in `0x0041DF20`, and no direct writer. It lies in
zero-initialised data.

### Failure handling

Each checked failure in `0x0041DF20` does the same thing. When bit 0 of
`0x01323910` is clear it stores `0x0041D3A0` into the shared pointer
`0x0132390C`. It then calls `[0x0132390C]` with the expression string, a
message, the file, the line and the function name, and falls through.

There is one CreateDevice call. No loop, second call, alternate behaviour
flags, alternate device type, alternate format or alternate adapter follows a
failure.

`0x0041D3A0` formats the assert text into a `0x800`-byte buffer with
`0x009D4F9F`. The format is `%s(%d):[%s] <assert> (%s) %s\n` (`0x00F59800`)
when the function name is present and `%s(%d): <assert> (%s) %s\n`
(`0x00F59820`) otherwise. `0x0041D42B` calls `[0x012651B4]` with the buffer
and 6. The `.data` initial value of that pointer is `0x00406330`. `0x0041D43E`
executes `mov dword ptr [0], 0`. The handler contains no message box call and
no process exit call.

A raw scan of `.text` for the dword `0x0132390C` gives 982 indirect calls, 920
immediate stores naming 237 distinct handler addresses, 64 stores from a
register, one `mov [0x0132390C], eax` at `0x00A4A360` and one
`mov eax, 0x0132390C` at `0x0040653D`. All 237 immediate-installed handlers
contain `mov dword ptr [0], 0` before their first `ret`.

`0x00A4A340` is the one routine that can install a different handler. It
stores its byte argument to `[ecx+0x39]`, selects `0x00A48B30` (which contains
the null write) when the byte is nonzero and `0x00A49380` otherwise, and
stores the choice at `0x00A4A360`. `0x00A49380` formats and calls
`[0x012651B4]` only when its function-name argument is nonzero, and returns at
`0x00A493DD` with no null write. `0x00A4A340` has no relative caller and its
address does not occur as a raw dword in any section.

### Frame-end present and device status

`0x0041DDE0` has two relative callers, `0x00A4FC38` and `0x00BA0855`. At
`0x0041DDF5` it calls `0x00423380` on `[0x0132987C]` with the primary
record's swap chain, `[[renderer+0x150]+0x18]`.

`0x00423380` is three instructions: load `[ecx]`, load its vtable, and jump
through slot `+0x90`. Three vtables supply that slot.

| Vtable | Slot `+0x90` | Name in the assert string | Swap chain call |
|---|---|---|---|
| `0x00F65650` | `0x00434650` | `...D3d9::Rapture::ManagerManyCoreParallelImpl::Present` (`0x00F64778`) | `0x004346CF` |
| `0x00F65B60` | `0x00437A20` | `...ManagerTwoCoreParallelImpl::Present` (`0x00F659D8`) | `0x00437A9F` |
| `0x00F660F8` | `0x00438C40` | `...ManagerSerialImpl::Present` (`0x00F65F80`) | `0x00438CB7` |

Each body asserts when its pending command vector is not empty. The first two
then call `0x0043BF50`. Each calls slot `+0x0C` of the passed swap chain with
five zero arguments, which is Present(NULL, NULL, NULL, NULL, 0). Each passes
the result to its own slot `+0xA0`, a plain setter, and returns the stored
field. So `0x00423380` returns the HRESULT of the swap chain Present.

`0x0041DDFA` compares byte `0x0132989C` with 0.

- Byte nonzero and result nonzero: `0x0041DE12` calls device slot `+0x0C`,
  TestCooperativeLevel.
  - `0x88760827` (`0x0041DE14`): `SendMessageA(primary window, 0x10, 0, 0)` at
    `0x0041DE3E`, then return. `0x10` is `WM_CLOSE`.
  - `0x88760869` (`0x0041DE1B`): call the reset routine `0x0041D6A0` at
    `0x0041DE22`.
  - Any other value, including `0x88760868`: continue at `0x0041DE77` with no
    action.
- Byte zero (`0x0041DE45`): a nonzero result with byte `0x01329880` equal to 0
  calls `PostMessageA(primary window, 0xE01, 0, 0)` at `0x0041DE6A` and sets
  that byte to 1.

By value `0x88760827` is `D3DERR_DRIVERINTERNALERROR`, `0x88760868` is
`D3DERR_DEVICELOST` and `0x88760869` is `D3DERR_DEVICENOTRESET`.

Byte `0x0132989C` is referenced at three places: the store at `0x0041BA14` in
`0x0041BA10`, a getter at `0x0041BA20`, and the compare at `0x0041DDFA`.
`0x0041BA10` has one relative caller, `0x004034D5`, which pushes EBX at
`0x004034D1`. In the containing function (start `0x00402B30`) `xor ebx, ebx`
is at `0x00402B79`. A linear decode of `0x00402B30..0x004034DA` with register
write tracking finds no other write to EBX, BX, BL or BH. The same register
supplies the `push ebx` at `0x00402ECF` for the adapter scan byte.

### Reset routine 0x0041D6A0

The routine has exactly two relative callers, `0x0041DE22` and `0x0041DEA2`,
and its address does not occur as a raw dword in any section.

Before the Reset call:

1. `0x0041D6DE`: device slot `+0x9C`, SetDepthStencilSurface(NULL).
2. With n = min(`[renderer+0x100]`, 4), for i from 1 to n - 1: `0x0041D720`
   device slot `+0x94`, SetRenderTarget(i, NULL). Renderer `+0x100` lies in
   the caps block at the offset of `NumSimultaneousRTs`.
3. `0x0041D742`: swap chain slot `+0x24`, GetPresentParameters, on the primary
   record's swap chain into a local block.
4. `0x0041D744..0x0041D74F`: the local block's Windowed field is replaced by
   `[0x012660E0]`. `[renderer+0x168]` is saved.
5. `0x0041D780..0x0041D7F7`: for every record in the list at renderer
   `+0x140`, Release the swap chain at `+0x18`, then delete and clear the
   wrappers at `+0x1C` and `+0x20`.
6. `0x0041D805` calls `0x00432780` on `[renderer+0x1A8]`. `0x0041D810` calls
   `0x00423460` on the manager.

`0x0041D825` calls device slot `+0x40`, Reset, with the local block. Every
field except Windowed is what the primary swap chain reported.

On a nonzero result (`0x0041D827..0x0041D84D`) the routine calls
`SendMessageA(block hDeviceWindow, 0x10, 0, 0)` and returns. There is no retry
and nothing is recreated.

On a zero result the loop `0x0041D84E..0x0041D9B0` walks the record list:

- First record: `0x0041D8DC` device slot `+0x38`, GetSwapChain(0), into record
  `+0x18`.
- Later records: `0x0041D8E9` device slot `+0x34`, CreateAdditionalSwapChain,
  with the same local block that was passed to Reset.
- `0x0041D900`: swap chain slot `+0x14`, GetBackBuffer(0, 0), result
  unchecked. A `0x3C`-byte wrapper (allocator `0x0042F4C0`, constructor
  `0x00430C90`, vtable `0x0113C388`) goes to record `+0x1C`.
- When the block's EnableAutoDepthStencil is nonzero, `0x0041D97E` calls
  `0x00418B30` with the wrapper's fields and the saved depth index, and the
  result goes to record `+0x20`.

After the loop `0x0041D9C1` calls `0x00432710` on `[renderer+0x1A8]`.

### Window mode request

`0x0041BCA0` takes a byte flag. It calls `InterlockedExchange(0x01329890, 1)`
at `0x0041BCAE` and `InterlockedExchange(0x012660E4, flag != 0)` at
`0x0041BCBF`.

In `0x0041DDE0`, `0x0041DE85` calls `InterlockedExchange(0x01329890, 0)`. When
the old value is nonzero, `0x0041DE96` exchanges `[0x012660E4]` into
`0x012660E0`. When the previous value of `0x012660E0` differs from the
request (`0x0041DE9E`), `0x0041DEA2` calls the reset routine, which copies
`0x012660E0` into Windowed. Only Windowed changes on this path.

The only relative transfer to `0x0041BCA0` is the `jmp` at `0x00418180`.
`0x00418180` has no relative caller. Neither address occurs as a raw dword in
any section. `0x01329890` is referenced only at `0x0041BCA9` and `0x0041DE80`.
`0x012660E4` is referenced only in `0x0041BCA0` and in
`0x0041DE8B..0x0041DE98`.

### Dialog box mode

`0x0041BD30` loads `[0x01329834]` and returns when it is null. Otherwise
`0x0041BD39..0x0041BD45` push the zero-extended byte argument and call device
slot `+0x50`, SetDialogBoxMode. The result is ignored.

Its only route is the thunk `0x00418210`, which has six relative callers:
`0x004015F7`, `0x00401612`, `0x00401BAE`, `0x00401C09`, `0x0040228C` and
`0x004022A5`. The first pair passes 1 before and 0 after
`USER32!MessageBoxW` at `0x0040160A`. `0x00401BAE` and `0x00401C09` push 1
and 0. The `0xE01` handler in
[process-startup-order.md](process-startup-order.md) uses the same thunk
around its message box.

### Callers of the display routines

| Routine | Reached from |
|---|---|
| `0x0041EA30` | thunk `0x0041EF90`, called at `0x00A476BC` (`GraphicsManager::innerConstruct`, function start `0x00A475A0`) and at `0x00BA092C` in `0x00BA0910` |
| `0x0041E830` | thunk `0x0041EFA0`, called at `0x00BA0904` in `0x00BA08F0` |
| `0x0041DDE0` | `0x00A4FC38` in `0x00A4FC30` (relative callers `0x00A4A29D`, `0x00A4A31C`) and `0x00BA0855` in `0x00BA0850` |
| destroy routine `0x0041EC20` | `0x0041FFB5` directly, and thunk `0x0041EFB0` from `0x00418254`, `0x00A473E9` and `0x00B9FA85` |

`0x0041E830` calls `0x0041D4D0` at `0x0041E980` and `0x0041DF20` at
`0x0041E9BA`. `0x00BA0910` forwards four stack arguments and pushes a5 through
a8 as 0, 0, 1, 0.

`0x00BA0850`, `0x00BA0910` and `0x00BA08F0` have no relative caller. Their
only raw pointers are at `0x010B5AA0`, `0x010B5AD0` and `0x010B5AD4`. Those
are slots 101, 113 and 114 of the vtable at `0x010B590C`, which the vtable
slot catalog (`config/ffxivgame.vtable_slots.jsonl`) names `SQEX::CDev::Engine::CDevVfx::RenderInterface::Core`.

## Interpretation

Each item here is an inference from the observations above.

- INFERENCE: the adapter scan is disabled in this build. Its gate byte
  `0x01329881` receives EBX, which the linear decode shows as 0. The device
  type then stays 1 (`D3DDEVTYPE_HAL`) and the adapter stays a5. The scan
  target field at `+0x200` is `D3DADAPTER_IDENTIFIER9.Description`, device
  type 2 is `D3DDEVTYPE_REF`, and `0x009D6090` is a substring search. This is
  the usual NVIDIA PerfHUD adapter selection.
- INFERENCE: the NVAPI path is inert when `nvapi.dll` is absent. The stub
  writes nothing, so byte `0x01329882` stays 0 and none of the three
  conditional calls runs.
- INFERENCE, from the public NVAPI interface id list and not from the binary:
  `0x0150E828` is NvAPI_Initialize, `0x348FF8E1` is NvAPI_Stereo_IsEnabled,
  `0x239C4545` is NvAPI_Stereo_Enable, `0x2EC50C2B` is NvAPI_Stereo_Disable
  and `0xAC7E37F4` is NvAPI_Stereo_CreateHandleFromIUnknown.
- INFERENCE: every installed assert handler ends in a null write. The 64
  register-sourced stores to `0x0132390C` were paired with handler values by a
  backward scan, checked by hand at two sites. They carry 20 handler values:
  15 inside the immediate set and `0x00A3BE60`, `0x00B76930`, `0x00B9A3F0`,
  `0x00C2E300` and `0x00C8FCE0`, which also contain the null write. No static
  path installs the returning handler `0x00A49380`.
- INFERENCE: a failed check or a failed CreateDevice ends the process through
  the handler's write to address 0. If the handler did return after a failed
  CreateDevice, `0x0041E36D..0x0041E378` would call through the still-null
  device pointer.
- INFERENCE: `0x00406330`, the default assert sink, writes to a CRT stream
  unless its second argument is 1, and `0x009D4F9F` is a bounded CRT
  formatter.
- INFERENCE: the full-screen back buffer size is the size of the window that
  `0x00401820` placed, since `0x0041EA30` takes it from `GetWindowRect`.
- INFERENCE: byte `0x0132989C` is 0 in this build, so `0x0041DDE0` takes the
  `0xE01` arm. The TestCooperativeLevel, Reset and `WM_CLOSE` arm is not
  taken. With the `0xE01` handler recorded in
  [process-startup-order.md](process-startup-order.md) (message box, then the
  quit byte), a failed Present ends the session and is not recovered.
- INFERENCE: `0x00432780` and `0x00423460` are device-lost notifications,
  `0x00432710` is the device-reset notification, and `0x0043BF50` is a wait on
  a worker.
- INFERENCE: no static path reaches the window mode request or the reset
  routine in this build. The request setter has no caller, and the other
  caller of the reset routine sits behind byte `0x0132989C`. The window mode
  is then fixed at display creation by the startup fullscreen byte.
- INFERENCE: the 36-entry extent of the table at `0x00F595E8` rests on the
  adjacent table start only.

## Consequences for a server or client implementation

Nothing on this page bears on server behaviour. The device shell exchanges no
data with a server.

For running the retail client on a Direct3D 9 implementation such as Wine, the
observations give these requirements. Each follows from the inferences above
about which arms run.

- `Direct3DCreate9(32)` must return an interface. The result is not checked
  before use.
- For adapter `[fixed+0x40]`, GetAdapterDisplayMode, CheckDeviceType(HAL,
  current display format, X8R8G8B8, windowed flag) and GetDeviceCaps(HAL) must
  succeed. A failure reaches the assert handler's null write.
- CreateDevice must accept device type HAL with behaviour flags `0x54` and
  the block described above: X8R8G8B8, one back buffer, discard, no
  multisampling, no automatic depth stencil, refresh rate 0, immediate
  presentation interval. The back buffer size is the window rectangle in full
  screen and the client rectangle when windowed. There is no software vertex
  processing fallback and no alternate format.
- The `ATOC` and `SSAA` format probes may fail without consequence at this
  point.
- The swap chain Present must return 0 every frame. A nonzero result posts
  `0xE01` once, which leads to a message box and session end.
- Depth and multisampling are not on the primary swap chain. The game's own
  call passes depth index 0 and multisample index 0.

For a client reimplementation, the retail shell has no display mode
enumeration through its main interface pointer, no device loss recovery on the
reachable path and no runtime window mode switch on the reachable path. An
implementation that adds any of these is making its own choice (AUTHORED), not
reproducing retail.

## Unknowns and limits

- UNKNOWN: whether slots 101, 113 and 114 of the
  `SQEX::CDev::Engine::CDevVfx::RenderInterface::Core` vtable are invoked at
  run time. The own-window wrapper `0x0041E830` and the second frame-end
  caller have no statically proven path from the game flow.
- UNKNOWN: the bodies of `0x00420010` and `0x004200A0`.
- UNKNOWN: the meaning of a7 (`[fixed+0x44]`) and a8 (byte `[fixed+0x4F]`)
  inside the manager constructor `0x00423480`, and which of the three manager
  backends is selected.
- The EBX value at `0x004034D1` and `0x00402ECF` rests on a linear decode. It
  is not a control-flow proof.
- The NVAPI names come from a public id list. No header was checked.
- The Clear arguments and the argument list of `0x00418B30` were not confirmed
  from instructions and are left out.
- Every absence statement is a static lower bound over relative call and jump
  scans of `.text` and raw dword scans of all sections. A computed call target
  is not excluded.
- The slot statement for `0x01329830` covers loads of that global only.
- The mapping of the startup object fields to config fields is taken from
  [system-configuration-consumers.md](../input/system-configuration-consumers.md).
- Nothing here was observed in a running client or under Wine.
