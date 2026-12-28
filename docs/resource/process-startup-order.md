# 1.23b process startup, main loop and shutdown order

Retail 1.23b `ffxivgame.exe` (SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, 15996808
bytes, PE32, image base `0x00400000`). All addresses are VAs.

The observations come from static analysis with the Ghidra 12.1.4 decompiler
and its disassembly listing, plus direct reads of the PE import table, jump
tables and string literals through the section table. Decompiler output was
used as a lead and each statement below was read from the instructions or the
data at the cited address. Nothing here was checked in a running client.

## What this page covers

The page follows one process from the PE entry point to its exit code:

- the CRT entry and the `WinMain` arguments
- the `WinMain` prologue and the launch gate
- the named memory spaces and the `Main` object
- the user path strings, the single-instance mutex and the main window
- the order in which the top-level modules are built and started
- the message pump and how it interleaves with the frame update
- the window procedure and the one Windows hook
- the frame update order and the in-game quit latch
- the teardown order and the possible exit codes

The launch argument format is on
[lobby launch argument](../net/lobby-launch-argument.md). The phases that run
after the first frame are on [bootup phase owners](bootup-phase-owners.md).
The section layout is on [PE layout](pe-layout.md).

Labels: OBSERVED is an instruction or data read at the cited address. INFERRED
is an interpretation. UNKNOWN is an open question.

## Static evidence

### CRT entry

OBSERVED. `AddressOfEntryPoint` is `0x009D4BAA`. It calls `0x009E4E6C` and
jumps to the startup body at `0x009D49CA`. The body calls `GetStartupInfoA`
(`0x009D49DE`) and `GetCommandLineA`, whose result is stored at `0x0137C924`.
`0x009E4966` returns the command line with the program name and the blanks
after it skipped.

The call to `WinMain` (`0x00403640`) is at `0x009D4B3C`.

| Argument | Value | Push site |
| --- | --- | --- |
| hInstance | `0x00400000` | `0x009D4B37` |
| hPrevInstance | 0 | `0x009D4B35` |
| lpCmdLine | the tail from `0x009E4966` | `0x009D4B34` |
| nShowCmd | `wShowWindow` when bit 0 of `dwFlags` is set, else 10 | `0x009D4B33` |

The return value is stored at `[ebp-0x1C]` (`0x009D4B41`). When the flag at
`[ebp-0x20]`, the result of `0x009D4989`, is zero, the value is pushed to
`0x009D910E`, which wraps `0x009D902C(code, 0, 0)`. Otherwise `0x009D9130`
runs and the value is returned in EAX at `0x009D4B8C`.

### WinMain prologue

OBSERVED, in order:

| Site | Call |
| --- | --- |
| `0x00403666..0x0040366F` | `0x009D3677(0x00401290)` |
| `0x00403688` | `SystemParametersInfoA(0x10, 0, &local, 0)` |
| `0x0040368F` | `SystemParametersInfoA(0x11, 0, 0, 0)` |
| `0x00403692` | `CoInitialize(NULL)` |
| `0x004036A1` | `SetProcessAffinityMask(GetCurrentProcess(), 0xFFFFFFFF)` |
| `0x004036B0` | `SetThreadAffinityMask(GetCurrentThread(), 0xFFFFFFFF)` |
| `0x004036B8` | `timeBeginPeriod(1)` |
| `0x004036C5` | launch argument object constructor `0x00450210` |

`0x009D3677` swaps an encoded pointer in global `0x01364654`, whose only
consumer is `0x009D364D`. The handler `0x00401290` writes 0 to address 0 and
returns. A scan of every section finds one reference to `0x00401290`, the push
operand at `0x00403667`.

### Launch gate and return values

OBSERVED. Three values reach the `WinMain` epilogue at `0x004039FF`.

| Value | Site | Condition |
| ---: | --- | --- |
| 12 | `0x004039FA` | the byte tested at `0x00403733` is zero |
| 11 | `0x00403784` | `0x0044FCC0`, called at `0x00403744`, returns AL = 0 |
| 0 | `0x004039BF` | every other path |

Both nonzero returns happen before any game object exists. The conditions
behind them are on
[lobby launch argument](../net/lobby-launch-argument.md#failures).

### Memory spaces and the Main object

OBSERVED. `0x00403895` calls `0x009D32C2(0x3F8)` and `0x0040389F` calls
`0x009D2A60(0x10000)`. `0x004038A9` then calls `0x00407260`, which pushes
these ANSI names in order:

| Name | First push | Note |
| --- | --- | --- |
| `DefaultSpace` | `0x00407306` | only when `0x01327A00` and `0x01327A04` are both nonzero |
| `ApplicationSpace` | `0x004073EE` | same guard shape on `0x01327A10` and `0x01327A14` |
| `VisualEffectsSpace` | `0x00407488` | |
| `DebugSpace` | `0x00407522` | |
| `ManagedSpace` | `0x00407582` | pushed three times |
| `AnimationWorkSpace` | `0x0040766A` | pushed three times |
| `VertexSpace` | `0x00407748` | pushed three times |
| `ShaderSpace` | `0x00407828` | pushed three times |
| `SoundWorkSpace` | `0x00407908` | pushed three times |
| `LayoutWorkSpace` | `0x004079E8` | pushed three times |
| `VisualEffectsWorkSpace` | `0x00407AC8` | pushed three times |
| `RemovableSpace` | `0x00407C7C` | argument to `0x0040E610` |
| `ReceivableSoundSpace` | `0x00407CAE` | argument to `0x0040E630` |
| `DetachableAnimationSpace` | `0x00407CE4` | argument to `0x0040E650` |
| `DetachableVisualEffectsSpace` | `0x00407D1C` | argument to `0x0040E650` |

The function ends with a call to `0x00409350` and a `ret` at `0x00407D78`.

`WinMain` then allocates `0x968` bytes (`0x004038AE`, operator new
`0x009D1B35`), constructs them with `0x00401750` and stores the pointer at
`0x013232B8` (`0x004038D1`). The constructor stores vtable `0x00F54A24`, whose
RTTI name is `.?AVMain@@`.

| `Main` offset | Content | Evidence |
| --- | --- | --- |
| `+0x08` | quit byte | zeroed by the constructor, tested by the pump at `0x004014E5` |
| `+0x09` | fullscreen byte | zeroed by the constructor, read by `0x00401820` and `0x004023F0` |
| `+0x0A` | modal timer byte | zeroed by the constructor, set with the 16 ms timer |
| `+0x0B` | pump counter | incremented in `0x004014B0` |
| `+0x0C`, `+0x10` | `0x500`, `0x2D0` | constructor, later overwritten by `0x00402A30` |
| `+0x14` | hInstance | read as the `WNDCLASSEXW` instance |
| `+0x18` | HWND | `CreateWindowExA` result |
| `+0x1C`, `+0x20` | two optional procedure slots | zeroed at `0x004017D7` and `0x004017DA` |
| `+0x30` | `Application::Rapture`, vtable `0x00F8CC30`, built by `0x004B3B50` | |
| `+0x34` | `IRapture` interface of the same object, vtable `0x00F8CC1C` | |
| `+0x3A0` | `Application::Misc::SystemConfig`, vtable `0x00F90A50`, built by `0x004B8640` | |
| `+0x880` | a string object, built by `0x00445CF0` | |
| `+0x8D8` | `Sqex::Login::SqexIdAuthentication`, vtable `0x00F6742C`, built by `0x0044C890(&Main+0x14, 0x9C40, 0)` | |
| `+0x960` | mutex handle | zeroed by the constructor |

The field roles in the first six rows and the last row are read from the later
uses cited in the sections below.

`WinMain` calls `0x00402B30` at `0x0040391E` as a thiscall on `Main` with
(hInstance, a pointer to a string object, nShowCmd). The routine returns with
`ret 0xC`. This page calls it the init routine.

### User path strings

OBSERVED. `0x00405380` and `0x00405390` wrap `0x00405210(out, 0)` and
`0x00405210(out, 1)`. `0x00405210` fills the root through `0x00454750`, which
calls `SHGetMalloc` and `SHGetSpecialFolderLocation` with CSIDL 5. It appends
`\My Games\` (`0x00F54C74`) and then one product folder name:

- `FINAL FANTASY XIV Beta Version` when the flag argument is 1
- `FINAL FANTASY XIV LATEST` when the flag is 0 and `0x00405080()` is true
- `FINAL FANTASY XIV` otherwise

The init routine stores these strings into `SystemConfig` (`Main+0x3A0`):

| Slot | Value | Setter |
| --- | --- | --- |
| `+0x198` | user directory | `0x004B6B60` |
| `+0x1EC` | Beta directory | `0x004B6B90` |
| `+0x240` | user directory plus `\screenshots` (`0x00F541DC`) | `0x004B6BC0` |
| `+0x294` | user directory plus `\screenshots` | `0x004B6BF0` |
| `+0x2E8` | user directory plus `\login` (`0x00F541EC`) | `0x004B6B00` |
| `+0x144` | user directory plus `\downloads` (`0x00F541F4`) | `0x004B6B30` |

Each setter assigns the string and then calls `0x00452D00`.

The import table holds `CreateDirectoryW` and `SHGetSpecialFolderLocation`. It
holds no `CreateDirectoryA`, no `SHCreateDirectory*` and no
`SHGetFolderPath*`. The `CreateDirectoryW` cell `0x00F3E108` is referenced
once, at `0x00D37F45` inside the recursive helper `0x00D37ED0`. The helper has
ten direct callers: `0x00610457`, `0x0061048B`, `0x0090240E`, `0x00904124`,
`0x009097CB`, `0x0090A6A3`, `0x00C963FB`, `0x00CC62B5`, `0x00D388D1` and
`0x00D3B185`. None lies in `0x00403640` or `0x00402B30`.

### Single-instance mutex

OBSERVED. `0x00443E40(group, key, default)` returns the dword at
`[this+8] + (group*32 + (key & 0x1F))*0xBC + 0x60`. The init routine calls it
on `Main+0x3A0` with (2, `0x17`, 0) at `0x00402F42` and with (2, 8, 0) at
`0x00402F50`. `0x004B8640` registers those two keys through
`0x00443CF0(name, group, key, min, max, default)`:

| Name | Group | Key | Min | Max | Default | Site |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| `enable_multiple_boot` | 2 | `0x17` | 0 | 1 | 0 | `0x004B971B..0x004B973C` |
| `gamemode` | 2 | 8 | 0 | 8 | 2 | `0x004B9359..0x004B937B` |

The mutex is created when `enable_multiple_boot` is 0, or when `gamemode` is
2, 3 or 4 (`0x00402F55..0x00402F6A`). Otherwise control jumps to `0x00402FFC`
and `Main+0x960` stays 0.

Both call sites (`0x00402F77`, `0x00402FE7`) are `CreateMutexW(NULL, FALSE,
L"9886CF73-9024-494e-831C-6EC221E8A8DB")`. The name literals are at
`0x00F54200` and `0x00F54250`. The name has no `Global\` or `Local\` prefix.
The handle is stored at `Main+0x960` (`0x00402F82`, `0x00402FED`). The import
cell `0x00F3E1B4` is referenced only at these two sites. The client never
waits on the mutex.

| `gamemode` | Behaviour when `GetLastError` is `0xB7` (already exists) |
| --- | --- |
| not 2 | closes the handle, zeroes `Main+0x960` and jumps to the failure epilogue `0x004030AB`, which returns AL = 0 at `0x00403136` |
| 2 | samples `GetTickCount`, then loops: close the handle, give up to the same epilogue once more than `0x2710` ms have passed, otherwise `Sleep(100)` and call `CreateMutexW` again |

Any other error continues at `0x00402FFC`. No message box call lies on the
already-exists path inside `0x00402B30`.

### Window class, menu and window creation

OBSERVED. `0x00402A30` first stores its two arguments at `Main+0x0C` and
`Main+0x10`. It then fills a `WNDCLASSEXW`:

| Field | Value |
| --- | --- |
| `cbSize` | `0x30` |
| `style` | `0xB` (`CS_VREDRAW`, `CS_HREDRAW`, `CS_DBLCLKS`) |
| `lpfnWndProc` | `0x00401C20` |
| `cbClsExtra`, `cbWndExtra` | 0 |
| `hInstance` | `[Main+0x14]` |
| `hIcon`, `hIconSm` | `LoadIconA(hInstance, 0x8D)` |
| `hCursor` | `LoadCursorA(NULL, 0x7F00)` |
| `hbrBackground` | `GetStockObject(4)` |
| `lpszMenuName` | NULL |
| `lpszClassName` | `L"RAPTURE"` (`0x00F541C0`) |

The `RegisterClassExW` result at `0x00402AD3` is not tested.

`CreateWindowExA` is called at `0x00402B0A`:

| Parameter | Value |
| --- | --- |
| `dwExStyle` | 0 |
| `lpClassName` | ANSI `"RAPTURE"` (`0x00F541D0`) |
| `lpWindowName` | the char buffer at `0x013232C0` |
| `dwStyle` | 0 |
| `X`, `Y`, `nWidth`, `nHeight` | `0x80000000` each |
| `hWndParent` | NULL |
| `hMenu` | the return value of `0x004023F0` |
| `hInstance` | `[Main+0x14]` |
| `lpParam` | NULL |

The HWND is stored at `Main+0x18` without a null check. The function returns
AL = 1 unconditionally at `0x00402B25`. The title buffer is filled at
`0x0040303D` by `0x009D29FB(0x013232C0, 0x100, ...)` from `0x004051E0(0)`.

`0x004023F0` builds a menu bar only when byte `Main+9` is 0 and `SystemConfig`
group 9 key `0xB` is nonzero (`0x00402434..0x00402453`). Otherwise it returns
`[0x01323290]`. That key is registered as `menu_bar`, min 0, max 1, default 0
(`0x004BAE80..0x004BAEA3`). When built, `CreateMenu` stores the handle at
`0x01323290` and items are added with `InsertMenuItemA`.

| Popup | Items | Command ids |
| --- | --- | --- |
| `Bookmark` | `The Lodestone` (URL `http://lodestone.finalfantasyxiv.com/`) and one item per entry of `\bookmark.txt` | `0x1000` plus the entry index, the fixed item takes `0x1000` plus the entry count |
| `Framerate` | `60`, `30`, `20`, `15`, `10`, `5`, `1` | `0x2000..0x2006` (`0x004028CC`) |
| `Tool` | `Bookmark Edit` | `0x3001` (`0x00402979`) |
| `Screenshot` | `Open Folder` | `0x4001` (`0x004029F9`) |

`0x00401820` then places the window.

| `Main+9` | Style | Position and size |
| --- | --- | --- |
| 0 | `0x90CA0000` | size through `AdjustWindowRect` with `bMenu` = `GetMenu() != 0`, centred with `GetSystemMetrics(0)` and `(1)`, clamped at 0 |
| nonzero | `0x90000000` | 0, 0 with the raw width and height |

It then calls, in order: `SetWindowLongA(hwnd, -16, style)`,
`SetWindowPos(hwnd, 0, x, y, w, h, 0)`, `SetForegroundWindow`,
`SetActiveWindow`, `SetCursor(LoadCursorA(0, IDC_ARROW))`,
`0x0090EC80(byte 0x013232B5 == 0, 0x004016D0)`, `AttachThreadInput` to the
foreground thread, `SystemParametersInfoA` `0x2000` and then `0x2001` with 0,
`SetForegroundWindow`, `GetWindowRect`, `SetWindowPos(..., 0x50)`, a restore
of the saved timeout, the detach, and `SetWindowTextW(hwnd, 0x004051E0(0))`.

`0x004051E0(0)` returns NULL when byte `[[0x01323898]]` is 0. Otherwise it
returns `L"FINAL FANTASY XIV LATEST"` (`0x00F54C0C`) when `0x00405080()` is
true and `L"FINAL FANTASY XIV"` (`0x00F54C40`) when it is not.

The init routine calls the `IRapture` slot 0 (`0x004B2DF0`) at `0x0040354B`.
Only when it returns nonzero does the routine call
`ShowWindow(hwnd, nShowCmd)` at `0x00403561` and return AL = 1.

### Module construction and start order

OBSERVED. `0x004B2DF0` first copies paths into `0x0132CC48`, `0x0132CCA0`,
`0x0132CCF8` and `0x0132CD50`. It then builds these heap objects in order.
Offsets are from the `IRapture` receiver, which is `Main+0x34`.

| Order | Size | Constructor | RTTI class | Stored at |
| ---: | ---: | --- | --- | --- |
| 1 | `0xB0` | `0x00C965E0` | `Component::Resource::FileThread` | `+0x4C` |
| 2 | `0x44` | `0x00C99090(fileThread, 0x3E8)` | `Component::Resource::ResourceModule` | `+0x50` |
| 3 | `0x44` | `0x00C98C30(resourceModule)` | `Component::Excel::ExcelModule` | `+0x58` |
| 4 | `0x5C` | `0x004B2B80` | `Application::Misc::RaptureFontModule` | `+0x54` |
| 5 | `0x40` | `0x004E81A0` | `Application::Scene::SceneModule` | `+0x5C` |
| 6 | `0x1D4` | `0x00D330C0` | `Sqex::Input::PadDevice` | `+0x40` |
| 7 | `0x18` | `0x00D31F10` | `Sqex::Input::MouseDevice` | `+0x44` |
| 8 | `0x18` | `0x00D31640` | `Sqex::Input::KeyboardDevice` | `+0x48` |
| 9 | `0x17D58` | `0x004DC3A0` | `Application::Main::MainModule` | `+0x64` |
| 10 | `0x3B8` | `0x004E0DC0(mainModule, cfg)` | `Application::Network::NetworkModule` | `+0x60` |

`0x00D35050` is called after the `FileThread` store. The font module's slot
`+0xC` is called after its store. Between rows 5 and 6 the `ExcelModule`
routine `0x00C97FC0` must return nonzero. After row 10 the routine calls
`0x004D7440` on `MainModule+0x10`.

The start calls follow in this order:

1. `ResourceModule` `0x00C97700`
2. `SceneModule` slot `+4`
3. `Sleep(100)`
4. `MainModule` `0x004D9260`
5. `NetworkModule` `0x004DF4F0`, then byte `+0x364` = 1
6. `RaptureFontModule` `0x00C96D60`
7. slot `+4` of the pad, mouse and keyboard devices, of which at least one
   must succeed

A failure in this sequence jumps to `0x004B3598`, which calls the receiver's
own slot `+8` (`0x004B35B6`, the cleanup `0x004B3830`) and returns AL = 0. One
earlier failure, after the call to `0x0044B690` at `0x004B3141`, branches at
`0x004B318B` straight to `0x004B35B8` and returns AL = 0 without the cleanup
call.

The pad start is covered on
[game controller startup](../input/game-controller-startup.md). The mouse
device is covered on
[SQWT Rapture mouse device](../input/sqwt-rapture-mouse-device.md).

### Message pump

OBSERVED. `WinMain` loops at `0x00403930..0x00403939` and calls the pump
`0x004014B0` until it returns 0. One pump call does the following.

1. It returns 0 at once when byte `Main+8` is 1 (`0x004014E5`).
2. It increments byte `Main+0x0B`. At 8 or more it skips the peeks and calls
   the frame update through `Main+0x34` slot `+4` (`0x004B3C50`) at
   `0x004015C5`. AL = 0 returns 0. Otherwise the counter is cleared and the
   call returns 1.
3. It calls `PeekMessageW(&msg, [Main+0x18], 0, 0, 1)` at `0x00401515`. When
   that is empty it calls `PeekMessageW(&msg, NULL, 0, 0, 1)` at `0x00401593`.
4. When both are empty it calls the frame update at `0x004015A2` and returns
   its boolean. The counter is not reset on this path.
5. For a window-filtered message `0x100` or `0x101` with wParam `0xE5` it
   calls `0x009D00A2(hwnd)`. It replaces wParam with the result when
   `0x004B3820` on `Main+0x30` returns nonzero, and otherwise only when the
   result is 9.
6. It calls `TranslateMessage` and `DispatchMessageW` and returns 1.

One call never handles a message and runs a frame together. After seven
consecutive message calls the eighth call runs a frame. The import table holds
no `GetMessageA` or `GetMessageW`, and the pump does not test for `WM_QUIT`.

FuncInfo `0x011A8D80` gives the pump one try block with a catch-all handler at
`0x004015E3`. The handler calls `0x00418210(1)`, shows
`MessageBoxW(hwnd, string 3, string 4, 0)`, calls `0x00418210(0)` and resumes
at `0x004015A8`, which returns 0.

### Window procedure

OBSERVED. `0x00401C20` loads `M = [0x013232B8]` without a null check. Before
the message switch it does three things.

- When `[M+0x1C]` is nonzero it calls it with (hwnd, msg, wParam, lParam, 0,
  0) at `0x00401C93`. It does the same for `[M+0x20]` at `0x00401CAC`.
  Neither return value is used.
- It calls `0x0044DB40(hwnd, msg, wParam, &lParamCopy, &handled)` at
  `0x00401CC0`, which forwards to `0x009D0260` with `[0x0132CF4C]`.
- When `handled` is set it returns 0 without the switch and without
  `DefWindowProcW` (`0x00401CC8..0x00401CCD`).

`0x009D0260` does nothing when `[0x0132CF4C]` is null. It sets `handled` for
messages `0x51`, `0x10D`, `0x10E`, `0x10F` and `0x282`. For `0x281` it only
masks `*lParam` with `0x3FFFFFF0`. It always returns 0.

| Message | Effect |
| --- | --- |
| `0x01` `WM_CREATE` | loads eight cursors with `LoadCursorA(hInstance, id)` for ids `0x82`, `0x83`, `0x85`, `0x86`, `0x87`, `0x88`, `0x89`, `0x84` into `0x013232B0` down to `0x01323294`, returns 0 |
| `0x06` `WM_ACTIVATE` | inactive: `ClipCursor(NULL)` and `SetPriorityClass(process, 0x40)`. Active: `SetPriorityClass(process, 0x20)`. Then, when byte `0x013232B4` is 0, inactive calls `0x004419F0(1)` and active with HIWORD(wParam) 0 calls `0x004419F0(0)`. Returns 0 (`0x00401D51..0x00401DA7`) |
| `0x10` `WM_CLOSE` | see below |
| `0x4A` `WM_COPYDATA` | `0x0044C910(lParam)` on `Main+0x8D8`, then `DefWindowProcW` |
| `0xA1` `WM_NCLBUTTONDOWN` | wParam 8 posts `WM_SYSCOMMAND` `0xF020`, wParam `0x14` posts `0xF060`, both with `PostMessageA`. Returns 0 |
| `0xA4` `WM_NCRBUTTONDOWN` | returns 0 |
| `0x111` `WM_COMMAND` | ids `0x1000..0x1FFF`: `ShellExecuteA` with `open`. Ids `0x2000..0x2FFF`: index the list 60, 30, 20, 15, 10, 5, 1 and pass the value to `0x004B39D0` on `Main+0x30`. Id `0x3001`: create or open `\bookmark.txt`. Id `0x4001`: `ShellExecuteW` on `0x0132CCF8` |
| `0x112` `WM_SYSCOMMAND` | see below |
| `0x200` `WM_MOUSEMOVE` | when `GetActiveWindow()` is hwnd: `0x004016D0(byte 0x013232B5)` if the point is inside the client size, otherwise `SetCursor(IDC_ARROW)`. When it is not hwnd, neither call runs (`0x0040220B`). Then `DefWindowProcW` |
| `0x201..0x209` | `0x004016D0`, then `DefWindowProcW` |
| `0x20A..0x210` | `DefWindowProcW` only |
| `0x211` `WM_ENTERMENULOOP`, `0x231` `WM_ENTERSIZEMOVE` | when `Main+0x0A` is not 1: `SetTimer(hwnd, 1, 0x10, 0x00401730)` and `Main+0x0A` = 1 |
| `0x212` `WM_EXITMENULOOP`, `0x232` `WM_EXITSIZEMOVE` | `KillTimer(hwnd, 1)` and clear the byte |
| `0xE01` (private) | `0x00418210(1)`, `MessageBoxW(hwnd, string id 1, empty caption at 0x00F540BC, 0)`, `0x00418210(0)`, `Main+8` = 1, returns 0 |

The timer callback `0x00401730` calls the pump, so frames keep running during
a menu or a move and size loop.

The switch for `0x201` and above uses the dword table at `0x004023C0`
(`0x00402203`, `0x004021EE`, `0x004022E1`, `0x00402309`) and the byte table at
`0x004023D0`. There is no arm for `WM_DESTROY` (2), `WM_SIZE` (5),
`WM_ACTIVATEAPP` (`0x1C`), `WM_INPUT` (`0xFF`), `WM_KEYDOWN` and `WM_KEYUP`
(`0x100`, `0x101`) or `WM_DEVICECHANGE` (`0x219`). Those reach
`DefWindowProcW` at `0x00402311`.

The `0x4001` arm is also described on
[screenshot capture route](../input/screenshot-capture-route.md). The frame
rate values are covered on
[scene frame rate setting](scene-frame-rate-setting.md).

#### WM_CLOSE

OBSERVED. The arm calls `ClipCursor(NULL)` at `0x00401D0E`.

- When byte `Main+9` is nonzero it sets byte `Main+8` = 1 (`0x00401D23`) and
  returns 0 with no prompt.
- Otherwise `0x00401B70(hwnd, 5, 4)` installs the hook described below, calls
  `0x00418210(1)`, starts the 16 ms timer when `Main+0x0A` is not 1, shows
  `MessageBoxW(hwnd, string 5, string 4, MB_YESNO)` at `0x00401BE2`, kills the
  timer and calls `0x00418210(0)`. A result of 6 (`IDYES`) sets `Main+8` = 1
  (`0x00401D46`).

The arm always returns 0. It does not reach `DefWindowProcW` and calls neither
`DestroyWindow` nor `PostQuitMessage`. The `DestroyWindow` import is
referenced at `0x00401474` and `0x0041ECD8`. The `PostQuitMessage` cell
`0x00F3E49C` is referenced once, by the call at `0x0041B814`, which is outside
this procedure.

#### WM_SYSCOMMAND

OBSERVED. The index is `(wParam & 0xFFF0) - 0xF100`, range-checked to
`0..0x70`. It selects through the byte table at `0x0040234C` (`0x71` bytes,
all 1 except 0 at indexes `0x00`, `0x40`, `0x50` and `0x70`) and the dword
table at `0x00402344` (`0x00401E5F`, `0x00402309`).

| wParam | Name | Effect |
| --- | --- | --- |
| `0xF100` | `SC_KEYMENU` | returns 0 |
| `0xF140` | `SC_SCREENSAVE` | returns 0 |
| `0xF150` | `SC_HOTKEY` | returns 0 |
| `0xF170` | `SC_MONITORPOWER` | returns 0 |
| any other value, including `0xF020` and `0xF060` | | `DefWindowProcW` |

### The Windows hook and the input subclass procedures

OBSERVED. The import table holds `SetWindowsHookExA` (cell `0x00F3E460`) and
no `SetWindowsHookExW`. The cell is referenced once, by the call at
`0x00401B82` in `0x00401B70`:
`SetWindowsHookExA(5, 0x00401350, NULL, GetCurrentThreadId())`. The handle is
stored at `0x01323288`. Hook id 5 is `WH_CBT`.

The hook procedure `0x00401350` acts only when nCode is 5 (`HCBT_ACTIVATE`).
It calls `SetDlgItemTextW` on the activated window for control ids 1, 2, 6
and 7 with string ids 9, `0xB`, 8 and `0xA`, then `UnhookWindowsHookEx`
(`0x004013AC`). It always ends in `CallNextHookEx` (`0x004013C1`). It
suppresses no key.

No direct import call site installs a hook with id 13 (`WH_KEYBOARD_LL`).

The keyboard device init `0x00D31BA0` tests `[info+8]` and the mouse device
init `0x00D32060` tests `[info+0xC]`, where `info = [device+0x14]`. When the
slot is null they call COMCTL32 ordinal 410 with (`[info+4]`, `0x00D31AC0` or
`0x00D31F80`, 0, 0) at `0x00D31BB6` and `0x00D32076`. Those two procedure
addresses appear in the image only as push immediates, at three sites each.

`0x0090F800` stores `&Main+0x14` at `0x012DFAEC`. The only reference to
`0x012DFAEC` in the image is that store (operand at `0x0090F805`). No static
write to `Main+0x1C` or `Main+0x20` was found other than the constructor
zeroing.

### The private message 0xE01

OBSERVED. The only `push 0xE01` in `.text` is at `0x0041DE64` in `0x0041DDE0`.
That function calls `0x00423380` on `[0x0132987C]` with
`[[[0x01329428]+0x150]+0x18]`.

- When byte `0x0132989C` is 0, the result is nonzero and the latch byte
  `0x01329880` is 0, it calls
  `PostMessageA([[[0x01329428]+0x150]+0x10], 0xE01, 0, 0)` at `0x0041DE6A` and
  sets the latch.
- When byte `0x0132989C` is nonzero and the result is nonzero, it calls slot
  `+0xC` of `[0x01329834]`. On `0x88760827` it sends `WM_CLOSE` with
  `SendMessageA` (`0x0041DE3E`). On `0x88760869` it calls `0x0041D6A0`.

Byte `0x0132989C` is written by `0x0041BA10`, which the init routine calls at
`0x004034D5` with the value of EBX. The call behind `0x00423380`, the EBX
value and the reset routine `0x0041D6A0` are in
[d3d9-device-shell.md](d3d9-device-shell.md).

### Frame update

OBSERVED. `0x004B3C50` runs these steps in order.

1. `0x00D35460(0)`, then a time stamp from `0x004B3FC0` into `+0x344` and
   `+0x348`
2. `ResourceModule` `0x00C99830`
3. `ExcelModule` `0x00C98160`
4. `RaptureFontModule` `0x00C97030`
5. `NetworkModule` `0x004E30A0`
6. pad device slot `+8` and two state copies
7. mouse device slots `+8`, `+0x10`, `+0x14`
8. keyboard device slots `+8`, `+0x10`, `+0x14`
9. `MainModule` `0x004D6570` with the three input snapshots
10. `MainModule` `0x004DAA10`, whose AL is saved in BL (`0x004B3DE5`)
11. a packet from `0x004EC080(0, 3, 0, 0)` passed to `SceneModule` slot `+0xC`
12. `0x00CC6D00(0x1E)` on `+0x33C`

The function returns AL = BL. `0x004DAA10` tail-jumps to `0x004DA680` with
ECX = `MainModule+0x10`. `0x004DA680` returns 0 when byte `[ecx+0x504]` is
nonzero (`0x004DA6A9`). Otherwise it returns 1, or the result of `sete al` on
the same byte (`0x004DA963`).

The setter `0x004D71F0` writes 1 to byte `[ecx+0x504]` and returns. Its
callers are `0x006A5E83`, `0x006B2760`, `0x006B281E` and `0x00875C7B`.
`0x006A5E83` lies in the constructor of
`Application::Main::Element::System::Phase::PhaseExit` (vtable `0x00FD0A18`).
`0x006B2710`, which holds the next two call sites, is slot 1 of
`Application::Main::Menu::Bootup::BootupManager` in the vtable catalog. The
`MainModule` constructor zeroes the byte at `0x004DC025`. No pointer to
`0x004D71F0` exists in the file. The writer scan covers byte stores with a
32-bit displacement only.

The same latch and its callers are listed on
[Rapture walk gate state](../net/rapture-walk-gate-state.md) and
[lobby reply error classification](../net/lobby-reply-error-classification.md).
The phase that builds `PhaseExit` is on
[session control opcodes](../net/session-control-opcodes.md).

### Shutdown

OBSERVED. When the pump returns 0, or when the init routine returned AL = 0
(`je 0x0040393B` at `0x00403925` skips only the loop), `WinMain` runs the same
teardown.

1. `0x00401460`, called at `0x00403941`:
   1. `Main+0x34` slot `+8`, the cleanup `0x004B3830`
   2. `DestroyWindow([Main+0x18])` at `0x00401472`
   3. when `Main+0x960` is nonzero: `ReleaseMutex`, `CloseHandle`, zero
2. `Main` slot 0 (`0x00403CB0`) with argument 1 (`0x00403950..0x00403956`).
   `0x004013D0` destroys `+0x8D8` (`0x0044C900`), the string at `+0x880`,
   `+0x3A0` (`0x00403A20`) and `+0x30` (`0x004B3AA0`, which calls
   `0x004B3830` again), then frees the block.
3. `0x013232B8` is zeroed (`0x00403958`).
4. `0x00407E50`
5. `SystemParametersInfoA(0x11, saved value, 0, 0)` at `0x0040396C`
6. `CoUninitialize`
7. `timeEndPeriod(1)`
8. local destructors, then `xor eax, eax` at `0x004039BF`

The cleanup `0x004B3830` destroys each object with a shutdown call, the
deleting destructor and a null store, in this order:

| Order | Object | Offset | Shutdown call |
| ---: | --- | --- | --- |
| 1 | `KeyboardDevice` | `+0x48` | |
| 2 | `MouseDevice` | `+0x44` | |
| 3 | `PadDevice` | `+0x40` | |
| 4 | `NetworkModule` | `+0x60` | `0x004E14B0` |
| 5 | `MainModule` | `+0x64` | `0x004DA620` |
| 6 | wait | | `Sleep(0)` until `InterlockedExchangeAdd([[+0x5C]+0x3C]+0x380, 0)` reads 0 |
| 7 | `SceneModule` | `+0x5C` | |
| 8 | `RaptureFontModule` | `+0x54` | `0x00C96D70` |
| 9 | `ExcelModule` | `+0x58` | `0x00C98340` |
| 10 | `ResourceModule` | `+0x50` | slot `+0x28` |
| 11 | `FileThread` | `+0x4C` | `0x00D34F50` |

The function ends with a tail jump to `0x0044B300`.

## Interpretation

Each item here is INFERRED.

- `0x009D910E` is the CRT `exit` and `0x009D9130` is `_cexit`. `0x009D4989`
  is the managed application check. The `WinMain` return value is therefore
  the process exit code.
- `0x009D3677` is `_set_purecall_handler` and `0x009D364D` is `_purecall`. A
  pure virtual call in this build faults on a null write.
- The two `SystemParametersInfoA` calls in the prologue save and disable the
  screen saver, and the call in the teardown restores it.
- `0x009D32C2` and `0x009D2A60` set CRT heap tunables.
- `0x00407260` creates named memory arenas before any game object exists, and
  `0x00407E50` tears them down.
- The My Games folders are created lazily by file writers and not by the
  startup routine. This rests on the `CreateDirectoryW` caller list above.
- `0x009D0260` is an IME message filter and `0x009D00A2` is
  `ImmGetVirtualKey`. The wParam `0xE5` fix-up in the pump recovers the real
  key behind `VK_PROCESSKEY`.
- `SC_CLOSE` (`0xF060`) becomes `WM_CLOSE` inside `DefWindowProcW` and lands
  in the confirmation arm. The title bar close button, Alt+F4 and the system
  menu therefore share one path.
- The `WH_CBT` hook exists only to relabel the buttons of the close
  confirmation box.
- COMCTL32 ordinals 410, 412 and 413 are `SetWindowSubclass`,
  `RemoveWindowSubclass` and `DefSubclassProc`. `Main+0x1C` and `Main+0x20`
  are optional keyboard and mouse procedure slots that stay NULL in this
  build. The window procedure then skips both calls and input reaches the
  devices through the subclass procedures `0x00D31AC0` and `0x00D31F80`.
- `0x0041DDE0` is a present or device status check and `0xE01` is its failure
  notice.
- Entering `PhaseExit` is the in-game quit trigger. Its constructor sets the
  byte that makes the next frame update return 0, which ends the loop.

## Consequences for a server or client implementation

- The process exit code carries little. It is 12 or 11 for a rejected launch
  argument and 0 for everything else. A mutex collision, a failed module
  start, a present failure, a caught exception in the pump and a normal quit
  all return 0. A launcher cannot tell these apart by exit code.
- A second instance does not show a message in the init routine. With
  `gamemode` 2 it waits up to 10000 ms in 100 ms steps for the mutex name to
  disappear and then exits. A launcher that restarts the client should allow
  for that wait.
- A wrapper or a compatibility layer that looks for the running client can use
  the window class `RAPTURE` or the mutex name
  `9886CF73-9024-494e-831C-6EC221E8A8DB`. Running two clients needs
  `enable_multiple_boot` set to 1 and a `gamemode` outside 2, 3 and 4.
- The quit is cooperative. `WM_CLOSE` only sets a byte, and the loop ends on
  the next pump call. The network module is shut down fourth in the cleanup,
  after the three input devices and before the main module. This page does
  not establish what the network shutdown `0x004E14B0` sends, so a server
  should treat a plain socket close as a normal end of session.
- A fullscreen client quits on `WM_CLOSE` with no prompt. A windowed client
  asks first.
- A reimplemented client should keep the pump shape: at most one message per
  call, a frame when the queue is empty, and a forced frame on the eighth call
  of a message burst. It should also run frames from a 16 ms timer during
  menu and move loops, since the network module is updated only from the frame
  update.
- The frame update calls the network module routine `0x004E30A0` before the
  input polls and before the main module update. A reimplemented client
  should keep that order. What the routine does with received data is not
  established on this page.
- The user folders may not exist after a first launch that fails early. Tools
  that read `My Games` paths should not assume the startup created them.

## Unknowns and limits

- UNKNOWN: the sizes and parent relations of the fifteen memory spaces.
- UNKNOWN: the encoding of the bytes copied into the ANSI title buffer
  `0x013232C0` at window creation.
- UNKNOWN: the trigger semantics of `0x00423380` and the text of string id 1
  shown by the `0xE01` arm.
- UNKNOWN: the second window class registered at `0x0041B881`. Its window
  procedure holds the only `PostQuitMessage` call.
- UNKNOWN: what `0x00418210` toggles around each message box.
- UNKNOWN: whether the setter `0x004D7630`, which writes 1 to byte
  `[ecx+0x514]` and is called from `0x004E9359` and `0x004E84AC`, addresses
  the same object as the quit latch. Its receiver type is not proven.
- UNKNOWN: the value of EBX passed to `0x0041BA10` at `0x004034D5`.
- The directory creation result is a static lower bound. Indirect calls, for
  example through the module start routines, and CRT `_mkdir` paths are not
  covered.
- The hook result is a scan of direct import references. A hook installed
  through `GetProcAddress` or by a loaded DLL is not excluded.
- Writes to `Main+0x1C` and `Main+0x20` through a register-held copy of the
  pointer stored at `0x012DFAEC` are not excluded.
- The bookmark file grammar and the content of the four path globals copied at
  the top of `0x004B2DF0` are not covered here.
- All results are static. No exit code, window state or teardown order was
  observed in a running client.
