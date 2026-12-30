# 1.23b debug output and assert sinks

The input is retail 1.23b `ffxivgame.exe`, 15996808 bytes, PE32 image base
`0x00400000`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`. Every
address on this page is a VA in that file.

The observations come from static analysis with the Ghidra 12.1.4 decompiler
and disassembly listing, plus byte and dword scans of the file mapped through
the PE section table. Nothing here was checked in a running client.

## What this page covers

This page is a census of the places where the client formats diagnostic text
and hands it to an output: the engine print callback cells, the assert
handler, the patch-apply logger, the lobby trace stream, the message boxes,
the process exit calls and the debug file writers. For each sink it gives the
gate that decides whether text leaves the process, and where the text goes.

The result in one paragraph: no located sink is switched on by a
`SystemConfig` debug key. The engine print cells are replaced with empty
routines by the engine framework constructor. An assert formats a line, prints
it through one of those cells and then writes to address 0. The lobby trace
stream and the patch-apply logger write to the CRT standard output stream with
no gate of their own.

Related pages:

- [PE resource and directory census](pe-resource-and-directory-census.md)
  counts the `OutputDebugStringA` call sites and the stub copies.
- [Lobby crypt engine](../net/lobby-crypt-engine.md) describes the stream
  object at `0x01363D30` and its static initialiser.
- [Socket kind selection](../net/socket-kind-selection.md) lists the other
  `net_debug_` keys of group 4.
- [In-game patch phase and version check](../net/ingame-patch-version-check.md)
  covers the `gamemode` 4 patch phase.
- [Process startup order](process-startup-order.md) covers the three
  `MessageBoxW` sites in the process shell.

## Static evidence

### Print callback cells

Five `.data` cells hold a function pointer that is called as
`print(text, level)`. The call-site counts come from a dword scan of the file
for each cell address, keeping the hits preceded by `FF 15`.

| Cell | Link-time value | `FF 15` call sites |
| --- | --- | ---: |
| `0x012651B4` | `0x00406330` | 750 |
| `0x012651B0` | `0x00406330` | 11 |
| `0x012660D8` | `0x00418080` | 5 |
| `0x012EF7E8` | `0x00A48880` | 29 |
| `0x012EE6F8` | `0x00A2FF90` | 1 |

All four link-time targets begin with `cmp dword ptr [esp+8],1` and return
when the second argument is 1.

- `0x00406330` and `0x00A2FF90` call `0x009D4D67`, add `0x20` to the result,
  store it as the second argument and jump to `0x009D4C25` with (text,
  stream).
- `0x00418080` and `0x00A48880` push the first argument and call
  `OutputDebugStringA` through the import cell `0x00F3E164` (`0x0041808C`,
  `0x00A4888C`).

The formatting is compiled in. Sampled call sites build the text into a stack
buffer with `0x009D4F9F`, some appending with `0x009D4BB4`, then push a level
immediate and the buffer. A byte decode of the 750 sites on `0x012651B4` gives
these level immediates:

| Level | Sites |
| ---: | ---: |
| 6 | 359 |
| 2 | 226 |
| 3 | 139 |
| 4 | 8 |
| 5 | 4 |
| 1 | 3 |

The remaining 11 sites have an instruction between the two pushes and were not
decoded by that pattern.

### The routine that silences the cells

`0x00A49770` is a `thiscall` with one byte argument. It stores the argument at
`[ecx+0x38]` (`0x00A49776`) and rewrites all five cells.

| Argument | Value left in every cell | Store sites |
| --- | --- | --- |
| nonzero | `0x004E9310` | `0x00A49790`, `0x00A497A5`, `0x00A497B8`, `0x00A497CB`, `0x00A497D4` |
| zero | `0x006CE2E0` | `0x00A49779` and the block after `je 0x00A497DC` |

Both `0x004E9310` and `0x006CE2E0` are a single `ret`. The function reads no
configuration value.

The only rel32 caller is `0x00A4AC18` in `0x00A4A730`, after `push 1` at
`0x00A4ABF5`. No dword in the file equals `0x00A49770`. `0x00A4A730` writes
the string `CDev-FrameWork` (`0x0109B210`) to `[esi+8]` at `0x00A4ABFE`. The
RTTI catalog names it the constructor of
`SQEX::CDev::Engine::Fw::Framework::Framework` (vtable `0x0109B16C`).

The dword scan of the five cell addresses finds no absolute-address store to
any of them outside `0x00A49779..0x00A497FA`.

The constructor is reached by this chain of rel32 calls:

| Caller | Call site | Callee |
| --- | --- | --- |
| `0x004B2DF0` (`Application::Rapture` slot 0) | `0x004B356E` | `0x004E81A0` |
| `0x004E81A0` | `0x004E81F8` | `0x004EAC80` |
| `0x004EAC80` | `0x004EAD17` | `0x004EA870` |
| `0x004EA870` | `0x004EA89C` | `0x00A4A730` |

`0x004EAC80` calls `0x0040E110` at `0x004EACE9` before it reaches the
constructor.

### Assert handler

The assert handler is a function pointer at `0x0132390C`. Bit 0 of
`0x01323910` guards its lazy installation. Both cells are file-backed and
hold 0 at link time.

A dword scan finds 1968 references to `0x0132390C`:

| Reference kind | Count |
| --- | ---: |
| `FF 15` indirect call | 982 |
| `C7 05` immediate store | 920 |
| register store (`89 /r`) | 64 |
| `A3` store | 1 |
| address-of, `mov eax,0x0132390C` at `0x0040653D` | 1 |

The address-of is in the accessor `0x00406520`, which has 79 rel32 callers.
The 920 immediate stores name 237 distinct handler addresses. An example site
is `0x004064D4..0x00406507`. It installs `0x004063C0` and calls the pointer
with the expression text `inh->thistype<10000`, a message, the file name
`.\NodeTrait.cpp`, the line `0x24` and a function name.

The `Framework` constructor sets the guard bit and stores `0x00A48B30` in the
pointer at `0x00A4AC21..0x00A4AC49`. The store is unconditional because it
follows the `jne` target `0x00A4AC31`.

`0x004063C0` and `0x00A48B30` take five stack arguments. Their bytes differ
only in two rel32 operands. Each body does this:

1. When the fifth argument is nonzero it formats
   `%s(%d):[%s] <assert> (%s) %s\n` (`0x00F54D14`) with arguments 3, 4, 5, 1
   and 2 (`0x00406403`). Otherwise it formats `%s(%d): <assert> (%s) %s\n`
   (`0x00F54CF8`) with arguments 3, 4, 1 and 2 (`0x00406441`). Both use
   `0x009D4F9F` and a `0x800`-byte stack buffer.
2. It pushes 6 and the buffer and calls through `0x012651B4` (`0x0040644F`,
   `0x00A48BBF`).
3. It executes `mov dword ptr [0],0` (`0x00406455`, `0x00A48BC5`).
4. It releases the frame and returns.

Neither body calls `MessageBoxA`, `ExitProcess` or any other import. Each of
the 237 handler addresses has a call through `0x012651B4` and the byte
sequence of the store to address 0 within its first `0x200` bytes.

Many assert sites also carry the same code inline. Of the 750 call sites on
`0x012651B4`:

- 359 push level 6. Each of them pushes a string containing `<assert>` within
  the preceding `0x70` bytes. `.rdata` holds several copies of the format.
- 199 push `0x00F54CF8` (198) or `0x00F54D14` (1) within the preceding 60
  bytes.
- 197 of those 199 are followed at once by the store to address 0. The two
  without it are `0x00A493D1` and `0x00A49420`.

### Patch-apply logger

`0x0090C740` is a `cdecl` variadic logger with a `0x1004`-byte frame.

- Gate: `cmp byte ptr [0x01356980],0` at `0x0090C758`, then a `jne` to the
  epilogue at `0x0090C7E9`. It logs only while the byte is 0.
- The format string length plus 1 must not exceed `0x1000` (`0x0090C78E`,
  `0x0090C793`).
- It calls `0x009D5A38(buffer, 0x1000, format, va)` at `0x0090C7A8`.
- It calls `0x009D739A(buffer, length, 1, stream)` at `0x0090C7D5`. The
  stream is the result of `0x009D4D67` plus `0x20`.
- It calls `OutputDebugStringA(buffer)` through `0x00F3E164` at `0x0090C7E2`.

It opens no file.

A dword scan of the whole file finds `0x01356980` once, as the operand at
`0x0090C75A` of that compare. The `.data` section starts at `0x01265000` with
raw size `0xBF000` and virtual size `0x117940`. File backing ends at
`0x01324000`, so `0x01356980` lies in the zero-filled tail and starts as 0.

`0x0090C740` has 27 rel32 callers in `0x009094D4..0x0090B6F8` and no dword
reference. The strings they pass include:

| String | Example call site |
| --- | --- |
| `    MODIFY`, `    DELETE`, `    ADD`, `    ADD  SKIP\n` | |
| `  SUCCESS\n`, `  FAILED\n`, `  ERROR\n`, `    SUCCESS\n` | |
| `  Already file not exist\n`, `    Old file missing\n`, `    Already newest version\n` | |
| `    Old file invalid hash\n` | `0x00909C87`, `0x00909D40` |
| `%sADD DIRECTORY %s\n` | `0x0090A60C` |
| `%sDELETE DIRECTORY %s\n` | `0x0090A7CC` |
| `    Already directory exists\n`, `    Already directory not exists\n` | |
| `APPLY CHECK RESULT\n    Apply result: %s ...` | `0x0090AB62` |
| `ENTRY FILE %s\n` | `0x0090B672` |
| `CHECK ENTRY FILE %s\n` | `0x0090B6F8` |

The calling functions `0x0090B2A0`, `0x00909380`, `0x00909840`, `0x00909B20`,
`0x0090A590` and `0x0090A750` are bound by immediate address at
`0x0090BB4C..0x0090BBAB` in the constructor `0x0090BA70`.

`0x0090BA70` has one rel32 caller, `0x009064A5` in `0x00906390`. The vtable
catalog lists `0x00906390` as slot 2 of `Component::Patch::PatchInstallImpl`
(vtable `0x010673B0`). The constructors above it each have a single rel32
caller:

| Function | Called at | From |
| --- | --- | --- |
| `0x009068C0` | `0x00906E9A` | `0x00906D60` |
| `0x00906D60` | `0x008796D5` | `0x00879530` |
| `0x00879530` | `0x0087C42C` | `0x0087C3A0` |
| `0x0087C3A0` | `0x006A8966` | `0x006A88C0` (`Application::Main::Element::System::Phase::PhasePatchManager`) |
| `0x006A88C0` | `0x0055E2E7` | `0x0055E010` |

`0x0055E2E7` is in the case for phase id `0xD` of the phase factory
`0x0055E010`. The id minus 1 indexes the jump table at `0x0055E4DC`, and
entry 12 is `0x0055E2C3`.

`0x004D7EA0` reads `SystemConfig` group 2 key 8 through `0x00443E40` at
`0x004D7F42`. It returns `0xD` for the value 4, `0xE` for 6, `0x14` for 7 and
4 otherwise. `0x004D9110` passes the result to `0x00565AA0` at `0x004D9248`.
Group 2 key 8 is registered at `0x004B9359..0x004B937B` under the name
`gamemode` (`0x00F8FF08`) with the values 0, 8 and 2.

### Lobby trace stream

The stream object at `0x01363D30` has 151 dword references.

| Reference kind | Count |
| --- | ---: |
| `push 0x01363D30` | 138 |
| `mov ecx,0x01363D30` | 12 |
| `mov esi,0x01363D30` at `0x009D08D3` | 1 |

137 of the pushes directly follow the push of a string literal and feed
`0x004E7290`. The 12 `mov ecx` references are 10 uses, the static initialiser
at `0x00F2AF3B` and the exit-time thunk near `0x00F3B078`.

Three references lie in `0x004E2BF4..0x004E2C6E` and pass `SEQ:`,
`Frontend:` and `Ticket:`. 145 lie in the lobby client code from
`0x00DA176F` upward. The literals are 81 distinct strings, among them
`CloseLobbyConnection`, `doStartLobbyLogin`,
`LobbyClientMixin::onSuccessfulLobbyLogin:` and `Send Packet : `.

The site at `0x00DA4F33..0x00DA4F44` passes `CloseLobbyConnection`
(`0x01127918`). Its only guard is `cmp dword ptr [edi+8],0` with a `je` to
`0x00DA4F75`. That member is the object the function then deletes and zeroes.
The site reads no flag and no configuration value. Each use is followed by
`0x004E78D0(0x0A)` and `0x004E6110`.

The stream's buffer at `0x01363CE0` is constructed at
`0x00F2AF13..0x00F2AF21` from the result of `0x009D4D67` plus `0x20`. This is
the same stream expression used by the `0x00406330` and `0x00A2FF90` stubs
and by `0x0090C740`.

The PE optional header subsystem field is 2, Windows GUI.

### The net_debug_packet_fileout key

At `0x004B9E84..0x004B9EA8` the `SystemConfig` constructor builds the name
`net_debug_packet_fileout` (`0x00F90268`) and calls the integer registrar
`0x00443CF0`. The pushes are `edi`, 2, `edi`, `0xF`, 4 and the name, with
`edi` zeroed at `0x004B8681`. The key is group 4, key `0xF`, with the values
0, 2 and 0.

The byte pattern `6A 0F 6A 04` occurs once in `.text`, at `0x004B9EA1` in
that registration. The integer getter `0x00443E40` has 170 rel32 callers and
the string getter `0x00443E70` has 27. None was found to push key `0xF` with
group 4. The NetworkModule constructor `0x004E0DC0` reads group 4 keys 2 to 8
and `0xA` to `0xE`.

### Message boxes

The `MessageBoxW` import cell `0x00F3E478` has three references, the calls at
`0x0040160A`, `0x00401BE2` and `0x0040229D`. All three are in the process
shell at the start of `.text`.

The `MessageBoxA` import cell `0x00F3E440` has 11 references.

| Call site | Owner | Reachability |
| --- | --- | --- |
| `0x00465F32` | `0x00465E30`, the OpenSSL fatal printer | one rel32 caller, `0x00465F64` in `0x00465F50` |
| `0x00980385` | `0x00980170` | no rel32 caller, no dword reference |
| `0x00A654CC`, `0x00A6551D`, `0x00A65BCC`, `0x00A65D32`, `0x00A65E6D`, `0x00A65F21`, `0x00A66904`, `0x00A66F0B`, `0x00A671C1` | slots 2 to 10 of `SQEX::CDev::Engine::Fw::SceneObject::Controllers::ScheduleController` (vtable `0x0109D61C`) | virtual |

OpenSSL fatal printer `0x00465E30`:

- It calls `GetStdHandle(-12)` at `0x00465E4A`. When the handle is nonzero and
  `GetFileType` is nonzero it calls `0x009D8E26` with the stream at the result
  of `0x009D4D67` plus `0x40`, the format and the argument list, then
  returns.
- Otherwise it formats up to `0xFF` bytes with `0x009D8CBD`.
- When `GetVersion()` is below `0x80000000` and `0x00465D50()` is above 0 it
  calls `RegisterEventSourceA(0, "OPENSSL")`, `ReportEventA` with type 1 and
  one string, and `DeregisterEventSource` (`0x00465EDD..0x00465F08`).
- Otherwise it calls `MessageBoxA(0, text, "OpenSSL: FATAL", 0x10)`. The
  caption is at `0x00F78E30`.

Its caller `0x00465F50` passes
`%s(%d): OpenSSL internal error, assertion failed: %s\n`, then calls
`0x009D94CC(0x16)` and `0x009D911F(3)`. `0x00465F50` has 20 rel32 callers.

`0x00980170` formats its variable arguments with `0x009D5A38` into a
`0x2000`-byte buffer, builds a file, line and function text through a string
stream and calls `MessageBoxA`. Its sibling `0x00980410` formats the same way,
builds a `file(line)` prefix and calls `OutputDebugStringA` at `0x0098053B`.
Neither entry has a rel32 caller and neither address occurs as a dword in the
file.

The nine `ScheduleController` sites share one block. The same methods are
inherited unchanged by
`Application::Scene::Controllers::RaptureScheduleController` (vtable
`0x00FEE23C`). `0x00A654B0` is slot 8 in both vtables. Its block at
`0x00A654B3..0x00A654D7` does this:

1. `cmp byte ptr [this+4],0`. When the byte is 0 the block is skipped.
2. `MessageBoxA(GetActiveWindow(), 0x0109D440, "ERROR", 0x34)`. The window
   comes from the import cell `0x00F3E458` and the caption is at
   `0x00F78E00`.
3. `cmp eax,7`. A return of 7 executes `mov dword ptr [0],0`. Any other
   return continues.

The text at `0x0109D440` is Shift-JIS. It reports a bad access to the motion
container and asks whether to continue. In slot 6 (`0x00A65BA0`) the block is
also behind `cmp byte ptr [this+0xD0],0` at `0x00A65BA6`.

A linear sweep of `0x00A65000..0x00A68000` finds five byte writes to
`[reg+4]`:

| Site | Function | Value |
| --- | --- | --- |
| `0x00A66CE2` | constructor `0x00A66C10` | 0 |
| `0x00A65C00` | slot 6, `0x00A65BA0` | 1 |
| `0x00A65CF5` | slot 6 | 0 |
| `0x00A65D65` | slot 7, `0x00A65D10` | 1 |
| `0x00A65E44` | slot 7 | 0 |

The constructor also sets `[this+5]` to 1 at `0x00A66CE5`. It has two rel32
callers, `0x007D46BD` and `0x00A5FCAE`.

### Process exit calls

| Import | Cell | References |
| --- | --- | --- |
| `ExitProcess` | `0x00F3E34C` | one, the call at `0x009D8E9A` in the CRT helper `0x009D8E8C` |
| `TerminateProcess` | `0x00F3E2F8` | two, at `0x009D2274` and `0x009DF848` |

### File writers

| Path string | Address | User | Static reachability |
| --- | --- | --- | --- |
| `c:\CdevSoundDebugLog%d.txt` | `0x010B4AE0` | `0x00B8EAE0` | no rel32 caller, no dword reference |
| `/upnp_port_mapping.log` | | `0x008797C0` | one rel32 caller, `0x0087A26B` |
| `log/%08x.log` | `0x0110C7CC` | `0x00CB37C0` for `0x00CB3820` and `0x00CB39C0` | reached from `Component::Log::LogModule` and `Application::Misc::RaptureLogModule` slots 1, 2 and 7 |

`0x00B8EAE0` takes a text dump through a virtual call at offset `+0x128` on
the object at `[0x01367D74]`, or uses `Error:LostSoundDriver` when that
pointer is null. It probes numbered file names with mode `r` (`0x010B4AFC`)
until an open fails, then opens the name with mode `wb` (`0x010B4B00`) and
writes the buffer.

`0x008797C0` runs its body only when `[[this+0x6C]]+0xA8` is 0
(`0x0087981C..0x00879825`). It appends `/upnp_port_mapping.log` to the string
returned by `0x004B6B50` on `[this+0x44]` and calls
`0x00453C00(path, "wt", 0)` on the member at `this+0xE0` (`0x0087988D`). The
mode string is at `0x01050544`. Its caller `0x0087A26B` is the index 1 case of
the jump table at `0x0087A2E0`, taken after `0x00877200` returns nonzero. The
chain above it is `0x0087A1A0`, `0x0087C2D0` and slot 1 code of
`Application::Main::Menu::Bootup::Patch::PatchPhase`. The function reads no
debug flag and no configuration value.

## Interpretation

Each statement in this section is an inference.

- `0x009D4D67` returns the CRT stream table, so the result plus `0x20` is
  `stdout` and the result plus `0x40` is `stderr`. `0x009D4C25` is `fputs`,
  `0x009D739A` is `fwrite` and `0x009D8E26` is `vfprintf`.
- The five cells are the engine's debug print callbacks. Their link-time
  defaults print to `stdout` or to `OutputDebugStringA`. Level 1 is a
  suppressed level and level 6 is the assert level.
- Once the `Framework` constructor has run, every print through the five
  cells is discarded. No configuration value restores them, because the only
  located writer is called once with a constant argument.
- The five assert handler arguments are the expression, the message, the
  file, the line and an optional tag.
- The store to address 0 is the assert's termination mechanism. An assert
  ends the process through a deliberate access violation. After the
  `Framework` constructor has run, the assert text is discarded and only the
  fault remains.
- `0x01363D30` is an output stream over the CRT `stdout`, of the `std::cout`
  shape. The lobby code writes trace text to it whenever those paths run.
- The 27 callers of `0x0090C740` are the steps that apply a patch file. The
  logger's own gate is always open, because no writer of `0x01356980` was
  found. It executes only when the client builds its patch phase. On the
  traced path that needs `gamemode` 4, and the registered default is 2. The
  condition is sufficient on that path and was not proven necessary.
- The registered values of `net_debug_packet_fileout` are minimum 0, maximum
  2 and default 0. The key is registered and has no located consumer in this
  build.
- Because the image is a GUI subsystem program, `stdout` text is observable
  outside a debugger only when the process starts with a valid inherited or
  redirected standard output handle. The `OutputDebugStringA` half of
  `0x0090C740` needs a debugger or a debug string viewer.
- `0x00465F50` is the OpenSSL assertion failure routine. `0x009D94CC(0x16)`
  is `raise(SIGABRT)` and `0x009D911F(3)` is `_exit(3)`.
- `0x00980170`, `0x00980410` and `0x00B8EAE0` are unreferenced debug helpers
  left in the build.
- The byte at `ScheduleController+4` is an iteration-in-progress flag. The
  `ERROR` box is a re-entrancy detector for the container walks in slots 6
  and 7. It is not a debug switch.
- No game or engine code calls `ExitProcess` or `MessageBoxW` directly.
- `/upnp_port_mapping.log` is a UPnP status text log that is written only in
  the patch phase.
- `log/%08x.log` is the saved chat log page, written as a binary
  `Component::Log::LogPage` file through an abstract file interface. It is a
  functional file and not a debug sink. This reading of `0x00CB39C0` was not
  confirmed at instruction level.

## Consequences for a server or client implementation

Nothing on this page is visible to a server. No sink reads a value that a
server sends, and no located diagnostic is controlled by a `SystemConfig`
key. The consequences are for a launcher, a compatibility layer or a client
reimplementation.

- Setting `net_debug_packet_fileout` in a configuration file is not expected
  to produce a packet file, because no reader of the key was located.
- A launcher that wants the lobby trace text must start the client with a
  usable standard output handle. This follows from the inferences above and
  was not run.
- A debugger attached to a normal session should not expect engine print
  text through `OutputDebugStringA` after engine startup, because the cells
  then point at empty routines.
- A client assert appears as an access violation writing address 0, with no
  message box and no exit code chosen by the game. A crash at one of the
  handler addresses or inline sites above is an assert, and its text can be
  recovered from the stack buffer at the fault.
- A reimplementation that wants retail parity for diagnostics can omit the
  engine print output and keep only the fault on assert.
- The `ERROR` message box with Shift-JIS text is a `ScheduleController`
  re-entrancy report. Answering No (return 7) crashes the client by the same
  store to address 0.

## Unknowns and limits

- Whether any call through the five print cells happens before the
  `Framework` constructor silences them is open. A direct-call search from
  the start of the chain above found only conditional print sites before the
  constructor, and that search was not reproduced. Virtual and function
  pointer calls were not followed. A runtime trace is needed.
- How `gamemode` becomes 4 in this executable is not established here.
  `0x00565AA0` has 21 other rel32 callers, and whether one of them can
  request phase `0xD` was not checked.
- Buffering and flush timing of the CRT `stdout` stream were not examined.
- Whether the retail launcher supplies a standard output handle is unknown.
- The concrete file interface class behind `log/%08x.log` is unresolved.
- The absence of a writer for `0x01356980` and for the five cells is a
  static lower bound. A write through a computed pointer or a block fill
  would not be seen by a dword scan.
- The absence of a consumer for `net_debug_packet_fileout` is a lower bound.
  A caller that passes the group and key in registers, or that looks the key
  up by name, would not be seen.
- The zero-reference results for `0x00980170`, `0x00980410` and `0x00B8EAE0`
  cover rel32 transfers and stored dwords. A computed call would not be seen.
- The sweep for writers of `ScheduleController+4` covered
  `0x00A65000..0x00A68000`. Writes from outside that range through a typed
  pointer were not enumerated.
- The level histogram covers the cell `0x012651B4` only.
- The arguments of the three `MessageBoxW` calls were not re-read for this
  page.
