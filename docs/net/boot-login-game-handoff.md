# Boot, updater, login and game process hand-off

The retail launcher programs pass control to each other with an encrypted
`sqex` command-line argument, three named mutexes and one `WM_COPYDATA`
message. This page gives every process-start call site found in
`ffxivboot.exe`, `ffxivupdater.exe` and `ffxivlogin.exe`, the argument each
child receives, the conditions that select each child and what the parent does
afterwards.

## Binaries and method

| Executable | Bytes | SHA-256 |
| --- | ---: | --- |
| `ffxivboot.exe` | 12961112 | `6a18533d4c3b296ccdedd84c81a3eb99ae5ddb47c3416de60e3414983783efef` |
| `ffxivupdater.exe` | 640344 | `2e83ae594382e49ec0d41748b6a000e5cd06b8f750bd33fbd7542a7c44b5d836` |
| `ffxivlogin.exe` | 403296 | `5ebcda2e6b2ce3911dbff67f361a27720162dac15aff01cefce814ce4e46a67a` |

All three are PE32 with image base `0x00400000`. Addresses are VAs in the
named executable. The files sit beside the FINAL FANTASY XIV 1.23b
`ffxivgame.exe` (15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image
base `0x00400000`) in one retail install. That the three belong to the 1.23b
set is assumed from that directory.

The observations come from direct PE parsing and Capstone 5.0.7 x86-32
disassembly, with each VA mapped to a file offset through the section table.
Import cells were located from the import directory. References to a cell were
found by a raw scan for its 4-byte address in every section. Direct callers
were found by a scan for `E8` and `E9` rel32 operands in the first section.
Calls through computed pointers are not covered, so every statement of absence
is a static lower bound. Statements are read from instructions or data unless
marked INFERRED or UNKNOWN. Nothing was executed for this page.

Three pages hold the detail of single steps, and this page links to them
instead of repeating it.

| Step | Page |
| --- | --- |
| The boot version check, the repository fields and the two boot `ShellExecuteExW` routines | [boot-version-check-and-patch-list.md](boot-version-check-and-patch-list.md) |
| The login program: argument decoder, keys, browser host and exit paths | [login-host-contract.md](login-host-contract.md) |
| The game: argument grammar, cipher, tick gate and session id (Ghidra 12.1.4 on `ffxivgame.exe`) | [lobby-launch-argument.md](lobby-launch-argument.md) |

## What the page covers

- the full set of process-start call sites of the three programs
- how `ffxivboot.exe` treats an `sqex` argument on its own command line
- the `9886CF73` mutex in all three programs
- the third boot site, which starts the login program with `HWND`
- `ffxivupdater.exe`: its argument, its mutexes and its restart of
  `RebootModule`
- the keys each child receives, in one table
- the order of the chain, as an inference from those sites

## Static evidence

### Process-start call sites

| Executable | Call | Site | Function | Child |
| --- | --- | --- | --- | --- |
| `ffxivboot.exe` | `ShellExecuteExW` (cell `0x00D173B0`) | `0x00402473` | `0x00401FA0` | `ffxivlogin.exe` |
| `ffxivboot.exe` | `ShellExecuteExW` | `0x00403115` | `0x00402660` | a copy of `ffxivupdater.exe` |
| `ffxivboot.exe` | `CreateProcessA` (cell `0x00D1721C`) | `0x00446D4D` | `0x00446760` | `ffxivlogin.exe` |
| `ffxivupdater.exe` | `ShellExecuteExW` (cell `0x0046B2AC`) | `0x004093E4` | `0x00409180` | the `RebootModule` path |
| `ffxivlogin.exe` | `CreateProcessW` (cell `0x004402D8`) | `0x00402EA3` | `0x00402820` | the `EXE_PATH` path |
| `ffxivlogin.exe` | `ShellExecuteW` (cell `0x0044032C`) | `0x00404ED4` | `0x00404EC0` | a caller-supplied file, verb `open` |

The cell scans return no other launcher-owned reference.

- `ffxivboot.exe` has three more `CreateProcessA` calls, at `0x00C06876`,
  `0x00C069E6` and `0x00C0B671`. INFERRED: statically linked C runtime spawn
  code. Their callers were not traced.
- `ffxivboot.exe` imports no `ShellExecuteW`, `WinExec` or `CreateProcessW`.
- `ffxivupdater.exe` has one more reference to its `ShellExecuteExW` cell, an
  import thunk at `0x00411AB4`. The scans find no rel32 caller and no stored
  pointer for that thunk.
- `ffxivupdater.exe` imports no `CreateProcess` function.
- `ffxivboot.exe` `0x00401FA0` and `0x00402660` have no rel32 caller. They are
  reached through callback objects, see
  [keys passed by ffxivboot.exe](#keys-passed-by-ffxivbootexe).

### Argument builder

All three programs hold the same argument class. Its constructor stores the
string `/a8h4mc9gf.x`, the tick key name made of a space and `T`, shown here as
`" T"`, and mode 2.

| Executable | Constructor | Builder | Decoder | Tick gate |
| --- | --- | --- | --- | --- |
| `ffxivboot.exe` | `0x00448E80` | `0x00449420` | `0x00449930` | `0x00448930` |
| `ffxivupdater.exe` | `0x0042DCB0` | `0x0042E250` | `0x0042E760` | `0x0042D760`, unreferenced |
| `ffxivlogin.exe` | `0x00406640` | `0x00406A10` | `0x00406EC0` | `0x004074A0` |

The boot builder, its key routine and its tables are described under
[child process parameter string](boot-version-check-and-patch-list.md#child-process-parameter-string).
The login codec is under
[launch argument](login-host-contract.md#launch-argument). Two facts tie the
copies together:

- The boot alphabet at `0x00FB9BF8` and dword table at `0x00FB9C38` are byte
  for byte equal to `ffxivlogin.exe` `0x00453BE0` and `0x00453C20` over
  `0x140` bytes. For index 0 through 15 they give `fX1pGtdS5CAP4_VL`, the
  sequence that
  [lobby-launch-argument.md](lobby-launch-argument.md#key-derivation-and-check-character)
  records for `ffxivgame.exe`.
- Every builder read in these three programs writes mode 2, so each emits the
  prefix `sqex0002`.

### ffxivboot.exe entry

The entry `0x00403D30` has the `WinMain` shape. It builds the argument object
and runs the decoder on its own command line (`0x00403DF2`).

| Decoder and gate result | Effect |
| --- | --- |
| not an `sqex` argument | start-up continues at `0x00403F7A` with the raw command line |
| decoded, tick gate fails | the entry returns `0x0B` (`0x00403E64`) before any window, mutex or call to the init routine |
| decoded, tick gate passes | `SESSION_ID` and `SERVER_UTC` are read, then the command line handed on is replaced by an empty string |

The tick gate (`0x00403E24`) reads `" T"` as an unsigned 64-bit number. It
fails when the value is empty, zero, has a high dword or exceeds
`GetTickCount()`. It passes only when the difference is at most `0xEA60`
(60000 ms).

On a pass the entry reads `SESSION_ID` (name pointer cell `0x00FB8318`) and
`SERVER_UTC` (`0x00FB831C`), parses `SERVER_UTC` to 64 bits (`0x00448760`) and
calls `0x00446730` (`0x00403F58`). It then loads the empty string `0x00D2C74A`
(`0x00403F67`) in place of the command line. The init routine `0x00403290` is
called at `0x00403FFF`. On shutdown the entry releases the mutex whose handle
is at `[app+0x7E8]` (`0x00404041`).

### ffxivboot.exe init and the 9886CF73 mutex

`0x00403290` splits its command-line string with `0x0044EFF0` (`0x004033C4`)
on the two delimiters at `0x00D2C92C`, a double quote and a space. The only
later accesses to the resulting vector inside `0x00403290` are destructor
sequences. The body of `0x0044EFF0` was not read.

The mutex name is `9886CF73-9024-494e-831C-6EC221E8A8DB`. `0x00403290` calls
`CreateMutexW(NULL, FALSE, name)` at `0x0040384B` (literal `0x00D2C948`) and
at `0x004038B7` (literal `0x00D2C998`), and stores the handle at
`[app+0x7E8]`.

- The config getter `0x00444F80` reads slot (1, `0x17`) at `0x0040380E` and
  slot (1, 8) at `0x0040381C`.
- The setter `0x00444F10` writes 4 to slot (1, 8) at `0x004037D1..0x004037E0`,
  on the same object, immediately before that read.
- The first create runs only when byte `0x01070334` is zero. That byte is set
  at `0x0040358B` when slot (4, 6) is non-zero.
- The second create sits in a retry loop for slot (1, 8) equal to 2. The loop
  closes the handle while `GetLastError` is `0xB7`, sleeps 100 ms and fails
  init after `0x2710` ms.
- When byte `0x01070334` is set and the slot is not 2, `GetLastError` of
  `0xB7` closes the handle and fails init.
- The initial owner argument is FALSE, and no wait on the mutex was seen.
- Release is `ReleaseMutex` plus `CloseHandle` at `0x004014A3` (method
  `0x00401480`) and at `0x00404041`.

Because slot (1, 8) is written 4 just before it is read, the retry loop and
the second create are not reached on this straight-line path.
Slot (1, 8) carries the registered name `gamemode`, see
[mode and bound routines](boot-version-check-and-patch-list.md#mode-and-bound-routines).

### Keys passed by ffxivboot.exe

The selection logic and both `ShellExecuteExW` routines are described under
[no patches](boot-version-check-and-patch-list.md#no-patches) and
[patches listed](boot-version-check-and-patch-list.md#patches-listed). In
short:

- `0x00403290` binds `0x00401FA0` (login) in the object at `0x0104F438` and
  `0x00402660` (updater) in the object at `0x0104F440`.
- `0x004B1E30` calls the login object only when the repository iterator
  reaches the vector end (`0x004B1E83`).
- `0x004B2230` calls the updater object with the current repository and the
  flag from `0x004B1A20` (`0x004B23F8..0x004B2414`). The flag is 1 when the
  current element is element 1 of the vector at `this+0x54`.
- A third reader of the updater object is `0x004B3A50` (`0x004B3AB9`). It
  runs from `0x00403290` (`0x004038DA`) when `0x004B38D0` reports true, and
  passes the first element of a vector built by `0x004B3680` with a zero flag
  (`0x004B3AC1`). `0x00403290` then returns `al` 0 whatever the result, so
  the entry skips its main loop.
- After a successful launch from `0x004B1E30` or `0x004B2230`, `0x004B17B0`
  sets the state at `[this+0x44]` to 8 (`0x004B17E0`).

| Child | Keys | `SHELLEXECUTEINFOW` |
| --- | --- | --- |
| `ffxivlogin.exe` (`0x00402473`) | `CIS_DIR`, `EXE_PATH`, `REGION`, `LANG`, `" T"` | `cbSize` `0x3C` (`0x0040243D`), `nShow` 1 (`0x00402445`), `lpFile`, `lpParameters` |
| copy of `ffxivupdater.exe` (`0x00403115`) | `InstallDir`, `Repository`, `PatchList`, `VersionFile`, `StoreDir`, `RebootModule`, `RebootArgs`, `" T"` | `cbSize` `0x3C` (`0x004030DF`), `nShow` 1 (`0x004030E7`), `lpFile`, `lpParameters` |

In both routines `fMask`, `hwnd`, `lpVerb` and `lpDirectory` are never
written after the structure is zeroed. No `HWND`, `SESSION_ID` or `SERVER`
key is added on either path.

`RebootModule` and `RebootArgs` depend on the flag tested at `0x004027EE`.

| Flag | `RebootModule` | `RebootArgs` |
| --- | --- | --- |
| 0 | full path of the running `ffxivboot.exe` | empty |
| non-zero | `ffxivlogin.exe` in the boot module directory | plain text from the format `%s "%s" %s "%s" %s %d %s %d` (`0x00D2CC5C`), filled with `CIS_DIR`, `EXE_PATH`, `REGION` and `LANG` names and values |

### The HWND launcher in ffxivboot.exe

`0x00446760` calls `CreateProcessA` at `0x00446D4D` with creation flags
`0x20`. The command line is `%s %s` of `ffxivlogin.exe` in the boot module
directory and an `sqex` argument that holds `HWND` (formatted `0x%p`),
`REGION`, `LANG` and an optional `SERVER`. Its only rel32 caller is
`0x00594806`. The same shape exists in `ffxivgame.exe` at `0x0044CB80`, see
[the client's own encoder](lobby-launch-argument.md#the-clients-own-encoder).

### ffxivupdater.exe

The entry `0x0040954E` stores the command line in the global wide string
`0x00483704` (`0x00409584`) and calls `0x00408DC8`.

`0x00408DC8` calls `CreateMutexW(NULL, FALSE, name)` at `0x00408DD7` with the
name `0D4BC2D8-B245-4e3a-BC65-566BE27B31A7` (`0x004756A0`) and stores the
handle at `0x00483700`. When `GetLastError` is `0xB7` it closes the handle and
returns 0. The entry then throws and the process returns 0 with no window.

`0x00408E8D` builds the argument object and calls the decoder (`0x00408EFC`).
A failed decode ends the process with return 0. The keys go to globals.

| Key | Global |
| --- | --- |
| `Repository` | `0x004834B4` |
| `InstallDir` | `0x00483508` |
| `PatchList` | `0x0048355C` |
| `VersionFile` | `0x004835B0` |
| `StoreDir` | `0x00483604` |
| `RebootModule` | `0x00483658` |
| `RebootArgs` | `0x004836AC` |

The tick gate routine exists at `0x0042D760` (`GetTickCount` call at
`0x0042D791`). The scans find no rel32 caller, and the value `0x0042D760`
occurs nowhere in the file. The mode 2 key still depends on the tick block of
65536 ms, with the same step back of one block as the other decoders.

The dialog procedure handles `WM_TIMER` (`0x113`) with id `0x14D`
(`0x00401306..0x0040131A`) in `0x004021AA`. In state 0 (`[this+0x44]`) it
calls `CreateMutexW(NULL, FALSE, name)` at `0x0040228F` with the name
`9886CF73-9024-494e-831C-6EC221E8A8DB` (`0x00474C38`) and stores the handle at
`[this+0x238]`.

- Already exists (`0x004022A1`): the handle is closed and `0x00401970` sets a
  window text from string resource `0xCB`. The state and the timer are left
  unchanged.
- Otherwise the patch worker (`0x00416040`) is created and started.
- The `WM_DESTROY` path kills timer `0x14D`, then calls `ReleaseMutex`
  (`0x004026BF`) and `CloseHandle` (`0x004026C7`).

After the dialog is created and shown, the entry runs the message loop
`0x0040BDC4`. Only after the loop returns does it compare the result with 1
(`0x00409622`) and call `0x00409180` (`0x00409627`). The timer step posts quit
code 1 when the worker reports finished and successful
(`0x00402279..0x0040227E`). The entry then releases the single-instance mutex
(`0x00408E69`) and returns 0 (`0x00409656`) on every path.

`0x00409180` returns without a launch when `RebootModule` is empty or fails
the check `0x00428610`. Otherwise:

1. `0x00431470` splits `RebootArgs` on the delimiters at `0x004756EC`, a
   double quote and a space.
2. For even `i` while `i < count - 1`, tokens `i` and `i + 1` become a key and
   value in a new argument object (`0x0042EA90`).
3. The builder makes a new `sqex0002` string with its own `" T"`.
4. `ShellExecuteExW` (`0x004093E4`) runs with `cbSize` `0x3C`, `nShow` 1
   (`0x0040939E`), `lpFile` `RebootModule` (`0x004093AB`), `lpParameters` the
   new string (`0x004093C3`) and `lpDirectory` from
   `0x0042B970(RebootModule)` (`0x004093DB`). `fMask`, `hwnd` and `lpVerb`
   are 0.

With an empty `RebootArgs` the new argument holds only the tick.

### ffxivlogin.exe

The login program is described in
[login-host-contract.md](login-host-contract.md). The points that matter for
the chain are:

- It takes the mutex `FFXIVLOGIN` with `CreateMutexA(NULL, TRUE, name)` at
  `0x00402482`. Any non-zero `GetLastError` ends the process silently.
- Only when `HWND` is 0 (`0x00402604`) it probes the `9886CF73` name through
  `0x00405570` every 100 ms for at most `0x2710` ms, then gives a time-out
  message.
- Dialog result 1 with `HWND` 0: `0x00402820` (`0x004027C2`) calls
  `CreateProcessW` at `0x00402EA3`. The command line is `EXE_PATH`, a space
  and `sqex0002` of `SESSION_ID`, `LANG`, `REGION`, `SERVER_UTC` and `" T"`.
  The application name, environment and current directory are null and the
  creation flags are `0x20`.
- Dialog result 1 with `HWND` set: `SendMessageW(HWND, 0x4A, 0, data)` at
  `0x004027AF` with `dwData` `0x53510001` and at most `0x1C` session bytes.
- Dialog result 2 with `HWND` set: the same call at `0x004027EA` with
  `dwData` `0x53510000` and no data.

Observations not on that page:

- `0x004055B0` calls the decoder at `0x00405681`. The instructions at
  `0x00405686..0x00405688` test and store `esi`, a copy of the input pointer,
  into `0x00454A58`. They do not use the decoder result. A failed decode is
  therefore caught by the tick gate (`0x004056EF`, result at `0x00454A54`)
  through the missing `" T"`.
- The in-memory scramble of the two paths uses seed constant `0x1E3F` for
  `CIS_DIR` (`0x00405B35`) and `0x174B` for `EXE_PATH` (`0x00405C2B`).
- The obfuscated key name records at `0x00453DC0..0x00453E1A` decode to
  `AcceptLanguage`, `TEST_LOGIN`, `REGION`, `LANG`, `POS`, `CIS_DIR`,
  `EXE_PATH`, `SESSION_ID`, `SERVER_UTC` and `HWND`, in that order at a
  stride of 10 bytes.
- `ffxivlogin.exe` imports no `SetCurrentDirectory` function.
- The cell scan finds one reference to `CreateProcessW` and one to
  `ShellExecuteW`. The latter, at `0x00404ED4`, passes the verb `open`
  (`0x004474B4`), a file from the fifth argument of `0x00404EC0` and show
  command 5.

### Imports that bear on state passing

Read from the import name tables:

- None of the three imports `CreateFileMapping`, `OpenFileMapping` or
  `FindWindow` in either character form.
- `ffxivlogin.exe` and `ffxivupdater.exe` import no `CreateEvent` function.
- `ffxivboot.exe` imports `CreateEventA`, `GetExitCodeProcess`,
  `WaitForSingleObject`, `RegCreateKeyExA`, `RegOpenKeyExW` and
  `RegQueryValueExW`.
- `ffxivupdater.exe` imports `WaitForSingleObject` and registry read and
  write functions.
- `ffxivlogin.exe` imports registry read and write functions.

Both `ShellExecuteExW` paths in `ffxivboot.exe` and the one in
`ffxivupdater.exe` leave `fMask` 0, so they request no process handle.
`ffxivlogin.exe` closes the process handle at once. No traced hand-off site
waits on a child or reads an exit code.

## Interpretation

Each item here is INFERRED.

- The end-to-end order is a synthesis of the separate sites above.
  - Patch path: `ffxivboot.exe` copies and starts `ffxivupdater.exe` with the
    seven keys. After a successful patch run the updater starts
    `RebootModule`. That is `ffxivboot.exe` again with only `" T"`, or
    `ffxivlogin.exe` with `CIS_DIR`, `EXE_PATH`, `REGION` and `LANG` sealed
    again with a fresh tick.
  - Direct path: when the boot entry list is exhausted, `ffxivboot.exe` starts
    `ffxivlogin.exe` with `CIS_DIR`, `EXE_PATH`, `REGION` and `LANG`.
  - Game start: `ffxivlogin.exe` starts `EXE_PATH`, which the boot program
    sets to `ffxivgame.exe`, with `SESSION_ID`, `LANG`, `REGION` and
    `SERVER_UTC`. The game reads that argument as described in
    [lobby-launch-argument.md](lobby-launch-argument.md#keys-read).
  - Window path: a launcher that passes `HWND` (`ffxivboot.exe` `0x00446760`,
    or `ffxivgame.exe` `0x0044CB80`) gets the result by `WM_COPYDATA` and no
    game process is created. The `0x53510001` message is the sender side of
    the
    [login result that ffxivgame.exe handles](lobby-launch-argument.md#to-the-lobby).
- The `9886CF73` mutex orders shutdown and start. The updater does not start
  patching, and the login program does not show its dialog, while another
  process holds that name. Since the updater branch for an existing mutex
  leaves state 0 and the timer running, each later timer tick repeats the
  attempt.
- `0D4BC2D8-B245-4e3a-BC65-566BE27B31A7` and `FFXIVLOGIN` are single-instance
  guards.
- The cipher is Blowfish in ECB shape with a base64-style encoding. The boot
  table start `0x243F6A88` matches the standard P array. The encoding alphabet
  in the three launcher programs was not confirmed.
- `LANG` 0 is Japanese, 1 and 2 are two English variants, 3 is French and 4 is
  German. This follows from the language ids `0x11`, `0x0C` and `0x07` in the
  login message table.
- The updater treats a quote and a space as equal delimiters, so a quoted
  `RebootArgs` path that contains a space would be split into several tokens.
  The splitter body was not read.
- The `ShellExecuteW` site in `ffxivlogin.exe` is the new-window event entry
  described in [login-host-contract.md](login-host-contract.md). It is not a
  launcher hand-off.

## Consequences for a server or client implementation

- A replacement launcher can start `ffxivlogin.exe` with only `CIS_DIR`,
  `EXE_PATH`, `REGION`, `LANG` and `" T"` in an `sqex0002` argument, or with
  `HWND` in place of `EXE_PATH`. `REGION` outside 1 through 3 and `LANG`
  outside 0 through 4 are ignored.
- `" T"` must come from the `GetTickCount` clock of the same machine and be no
  older than 60000 ms when `ffxivboot.exe` or `ffxivlogin.exe` reads it. The
  updater enforces no such window, but its key still depends on the tick
  block.
- The game receives `SESSION_ID` as text. The `WM_COPYDATA` form carries at
  most 28 bytes converted from hex, which matches the 56 hex characters the
  game stores. A session id of 56 hex characters survives both paths
  unchanged in length.
- The game inherits the current directory of `ffxivlogin.exe`, and the login
  program itself is started with no directory set by `ffxivboot.exe`. The
  updater sets the directory of `RebootModule` for its child.
- No parent consumes a child exit code, so the return values of the game
  (0, 11, 12) are not reported back through this chain.
- A launcher that replaces `ffxivboot.exe` does not need the `9886CF73` mutex.
  If it does create that name it must release it within 10 s of starting the
  login program without `HWND`.

## Unknowns and limits

- Which program starts `ffxivboot.exe` with `SESSION_ID` and `SERVER_UTC`.
- What boot state 8 does after a child is started.
- Which code writes config slot (4, 6), the switch that suppresses the first
  mutex create. Writers with a computed index were not resolved.
- When the boot `CreateProcessA` login launcher `0x00446760` runs, and where
  `ffxivboot.exe` handles `WM_COPYDATA`.
- The exact token rule of the updater splitter `0x00431470` and of the boot
  splitter `0x0044EFF0`. A side effect of the boot splitter on the hand-off is
  not excluded. No plain command-line switch was found that changes which
  executable is launched or its keys.
- Whether any registry key, the boot `CreateEventA` sites or the boot
  `WaitForSingleObject` and `GetExitCodeProcess` imports take part in the
  hand-off. None was traced to a hand-off site.
- Whether any retail program emits mode 1. `ffxivlogin.exe` and
  `ffxivgame.exe` accept it.
- The login tick gate has a bypass when byte 0 of the argument object is
  non-zero. The constructor clears it, and no writer was found on this path.
- Indirect calls through computed pointers are outside the scans, so each
  "no caller" and "no reference" statement is a lower bound.
