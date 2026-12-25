# 1.23b thread inventory and render worker pool

Retail FINAL FANTASY XIV 1.23b `ffxivgame.exe`, 15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, PE32
image base `0x00400000`. All addresses are VAs.

The findings come from static analysis with the Ghidra 12.1.4 decompiler and
disassembly listing. Cited instructions were decoded again with Capstone 5.0.7
after mapping each VA through the PE section table. Import cells were resolved
through the PE import table. Reference counts come from a 4-byte scan of the
whole file for each cell or pointer value and from a scan of `.text` for
`E8` and `E9` rel32 targets. Nothing here was checked in a running client.

Every absence statement is a static lower bound. A call through a copied
pointer or a computed target is not covered by these scans.

## What this page covers

This page lists the places where the game executable creates an operating
system thread, the procedure each thread runs, the owning class, and the
priority, ideal processor and affinity calls made for it. It also describes
the object behind global `0x0132987C`, which is the D3D9 render interface
manager, and the worker pool that one of its three implementations owns.

The socket thread is described in
[socket-thread-and-poller.md](../net/socket-thread-and-poller.md). The start
helper and procedure of `Sqex::Thread::Thread` are described in
[scene-thread-world-lifetime.md](scene-thread-world-lifetime.md). The file
thread's queues are in [resource-load-queue.md](resource-load-queue.md). The
process-wide affinity calls at startup are in
[process-startup-order.md](process-startup-order.md).

## Static evidence

### Import cells

| Import | Cell | Referencing instructions |
| --- | --- | --- |
| `CreateThread` | `0x00F3E0F4` | `0x00DC42CE`, `0x00E1404C` |
| `ExitThread` | `0x00F3E0F8` | `0x00DC4187`, `0x00DC41FF` |
| `SetThreadPriority` | `0x00F3E1FC` | `0x009FC9CB`, `0x00E14058`, `0x00E3B41F` |
| `SetThreadIdealProcessor` | `0x00F3E200` | `0x009FC9E5`, `0x00D356F0` |
| `SetThreadAffinityMask` | `0x00F3E1B0` | `0x004036B0`, `0x0043BC1F`, `0x00D355C2`, `0x00D35701`, and `0x0043C561`, which loads the cell into `ESI` for the calls at `0x0043C568` and `0x0043C57C` |
| `SetProcessAffinityMask` | `0x00F3E1A8` | `0x004036A1` |
| `SetPriorityClass` | `0x00F3E1D0` | `0x00401D6F` |
| `timeSetEvent` | `0x00F3E550` | `0x00DE70E3` |

The import table holds no `QueueUserWorkItem`, `CreateTimerQueueTimer`,
`CreateIoCompletionPort`, `_beginthread` or `_beginthreadex` entry.

### Creation wrappers

`CreateThread` is called inside helper `0x00DC424F` and inside `0x00E14000`.
The helper takes six arguments in the order security, stack size, start
address, argument, creation flags and thread id pointer. It has four rel32
references, all `CALL`. With the direct call there are five start sites and
four thread procedures.

| Start routine | Call site | Thread procedure | Stack size source | Priority call |
| --- | --- | --- | --- | --- |
| `0x00D356A0` (`Sqex::Thread::Thread`) | `0x00D356B7` | `0x00D355B0` | caller argument | none |
| `0x00D35840` (`Sqex::Thread::Thread`) | `0x00D3586B` | `0x00D355B0` | stored size | none |
| `0x009FC950` (engine thread) | `0x009FC9AE` | `0x009FC920` | descriptor `+4` | `0x009FC9CB` |
| `0x00E3B340` (`Vfx::Common::Thread::BaseThread`) | `0x00E3B3AF` | `0x00E3B1C0` | `[this+0x18]` | `0x00E3B41F` |
| `0x00E14000` (direct `CreateThread`) | `0x00E1404C` | `0x00E13F20` | caller argument | `0x00E14058` |

`Sqex::Thread::Thread` has vtable `0x01110688`. Its procedure `0x00D355B0`
calls `SetThreadAffinityMask(GetCurrentThread(), 0xFFFFFFFF)` at `0x00D355C2`
before anything else. It calls virtual slot 1 once at `0x00D35603` and leaves
when that returns false. It then calls virtual slot 2 repeatedly while the
state at `this+0x10` reads 1 and slot 2 returns 0. When the byte at
`this+0x14` is nonzero, each pass is followed by `SwitchToThread`, and by
`Sleep(1)` when that returns 0 (`0x00D3563F..0x00D3564B`). When the byte is
zero the loop at `0x00D35664..0x00D3567A` has no yield call. `0x00D35050`
registers a thread object in a locked list and starts it through `0x00D356A0`
at `0x00D350E9`.

The engine thread start `0x009FC950(this, desc)` reads a descriptor with the
name pointer at `+0`, stack size at `+4`, priority at `+8` and an ideal
processor ordinal at `+0xC`. It waits for and closes an old handle when
`[this]` is not -1. It creates a start semaphore at `this+0x20` when a name is
given. After the helper call it calls `SetThreadPriority(handle, desc[8])` at
`0x009FC9CB`. When `desc[0xC]` is not negative it calls
`SetThreadIdealProcessor(handle, 0x009FC8C0(desc[0xC]))` at `0x009FC9E5`.
`0x009FC8C0(n)` reads the process affinity mask with `GetProcessAffinityMask`
and returns the bit position of the n-th set bit, counting n from 0, or
`0x20` when there is none. A named thread also raises exception `0x406D1388`
through `0x009FC7B0`. This start routine makes no affinity call.
`0x009FC890(tid)` opens the thread with access `0x40`, reads
`GetThreadPriority` and closes the handle. Procedure `0x009FC920` releases the
semaphore and runs the bound call stored at `this+8` through `0x009FCA20`. The
default name literal at `0x00F66494` is `CDevThread`.

`0x009FC950` has four rel32 callers: `0x0043BBA8`, `0x0043C51D`, `0x00B7B479`
and `0x00DE7242`.

`0x00DE71F0` builds a periodic timer thread on top of `0x009FC950`. It stores
the period, callback and context at `+8`, `+0xC` and `+0x10`. The thread body
`0x00DE7080` arms `timeSetEvent(period, 0, 0x00DE7060, &semaphore, 1)` at
`0x00DE70E3`. It then waits on the semaphore and calls the callback with the
context once per release, until the byte at `+0x40` is set. It ends with
`timeKillEvent` and `timeEndPeriod`. Its rel32 callers are `0x00A5015D`,
`0x00B9117A` and `0x00B9129A`.

`0x00E14000(idx, stackSize, runnable, name)` stores the runnable at `+0x64`,
calls `CreateThread(0, stackSize, 0x00E13F20, this, 0, &tid)` at `0x00E1404C`
and `SetThreadPriority(handle, 1)` at `0x00E14058`. Procedure `0x00E13F20`
calls virtual slot 1 of the runnable in a loop.

`0x00D356E0(n)` is a pinning helper. It calls
`SetThreadIdealProcessor(GetCurrentThread(), n)` at `0x00D356F0` and
`SetThreadAffinityMask(same handle, 1 << n)` at `0x00D35701`.

### Sqex::Thread::Thread subclasses

The base constructor `0x00D35760(this, yieldFlag, name)` has 18 rel32
callers, all `CALL`. Class names are RTTI names except where the table says
otherwise.

| Constructor call | Vtable | Class | Name literal | Yield flag |
| --- | --- | --- | --- | --- |
| `0x004B4CBF` | `0x00F909A8` | `Application::Misc::AsyncWorkModule::AsyncWorkThread` | `AsyncWorkThread` | 0 |
| `0x004EACB2` | `0x00F93168` | `Application::Scene::SceneThread` | `SceneThread` | 0 |
| `0x008E7523` | `0x01066B8C` | no RTTI record | `TorrentClient` | 0 |
| `0x008EDCA1` | `0x01066CA4` | no RTTI record | `PieceIoThread` | 0 |
| `0x008F12DA` | `0x01066D60` | no RTTI record | `TorrentStartingThread` | not traced |
| `0x008F130D` | `0x01066D88` | no RTTI record | `TorrentStoppingThread` | not traced |
| `0x00902D01` | `0x010671F8` | `Component::Patch::VersionCheckImpl` | `VersionCheckImpl` | 1 |
| `0x009068F2` | `0x010673B0` | `Component::Patch::PatchInstallImpl` | `PatchInstallImpl` | 0 |
| `0x0090BE01` | `0x010678A4` | `Component::Patch::PatchDownloadImpl` | `PatchDownloadImpl` | 0 |
| `0x009C43AA`, `0x009C43EA` | `0x010830F8` | `Sqwt::Threading::Thread` | `SqwtThread` | 1 |
| `0x00C9661B` | `0x01108944` | `Component::Resource::FileThread` | `ResourceFileThread` | 0 |
| `0x00CA8B0C` | `0x0110BAAC` | `Component::Install::InstallModuleInterface::InstallerInterface` | none | 1 |
| `0x00CBE780` | `0x0110D4DC` | `Component::Install::InstallReader` | none | 1 |
| `0x00CBE97C` | `0x0110D53C` | `Component::Install::InstallUnpacker` | none | 1 |
| `0x00CBEC2E` | `0x0110D510` | `Component::Install::InstallWriter` | none | 1 |
| `0x00D3BBE0` | `0x01112880` | `Sqex::Upnp::UpnpPortMappingImpl` | none | 1 |
| `0x00DB71C6` | `0x01129710` | `Application::Network::ZoneProtoChannel::SocketThread` | none | 1 |

The four torrent vtables are named here only by the literal each constructor
passes. Each call pushes the name and then the yield flag. The flag is an
immediate, or a register cleared by an `xor` directly before the push, at
every site except `0x008F12DA` and `0x008F130D`, where it comes from a
register that was not traced.

Start sites, all with stack size 0 and none with a priority call:

| Thread | Constructed at | Started at |
| --- | --- | --- |
| `AsyncWorkThread` | constructor `0x004B4C90` called at `0x004BB47B` | `0x004BB530`, direct `0x00D356A0` |
| `ResourceFileThread` | constructor `0x00C965E0` called at `0x004B336D` | `0x004B3389`, through `0x00D35050` |
| `SceneThread` | constructor `0x004EAC80` called at `0x004E81F8` | `0x004E822A`, through `0x00D35050` |
| `Component::Install` set | `0x00CBE5B0`, called at `0x00CA8CBA` | see below |

`0x00CBE5B0` builds `InstallerInterface` (`0x00CBE5DB`), `InstallReader`
(`0x00CBE5F5`) and `InstallWriter` (`0x00CBE619`), and starts two threads at
`0x00CBE663` and `0x00CBE66C`. It then builds one `0xAC`-byte
`InstallUnpacker` (`0x00CBE69E`) per count in `[this+0x22B0]` and starts each
at `0x00CBE6C0`. Two more direct starts with stack size 0 are at `0x00CBE39B`
and `0x00CBF28C`. The unpacker class is described in
[install-unpacker.md](install-unpacker.md).

`0x00D356E0` has seven rel32 callers, all with n = 0:

| Call site | Containing virtual |
| --- | --- |
| `0x008E6335` | slot 1 of vtable `0x01066B8C` (`TorrentClient`) |
| `0x008EE282` | slot 1 shared by vtables `0x01066CA4` (`PieceIoThread`) and `0x01066D88` (`TorrentStoppingThread`) |
| `0x008EF8D5` | slot 1 of vtable `0x01066D60` (`TorrentStartingThread`) |
| `0x0090345F` | slot 1 of `Component::Patch::VersionCheckImpl` |
| `0x00906B46` | slot 1 of `Component::Patch::PatchInstallImpl` |
| `0x00908588` | slot 1 of `Component::Patch::TorrentDownloadImpl` (vtable `0x0106744C`) |
| `0x004E9EC9` | slot 7 of `Application::Scene::SceneThreadImpl` (`0x004E9E60`, vtable `0x00F931D4`) |

Slot 1 is the first virtual the thread procedure calls on the new thread,
after the procedure has set affinity `0xFFFFFFFF` on itself. The six slot 1
sites therefore narrow that thread to logical processor 0.

The `SceneThreadImpl` site is reached only when `0x00443E40(2, 8, 0) - 4`,
called on the config object at `[this+0x41C]`, is at most 2 as an unsigned
value (`0x004E9E88..0x004E9EA4`). Otherwise `0x00C97FC0` is called instead. Group 2
key 8 is the `gamemode` setting described in
[scene-frame-rate-setting.md](scene-frame-rate-setting.md#rate-selection-and-wait-period),
whose registered default 2 is outside 4 through 6.

### Engine threads built on 0x009FC950

| Name literal | Creator | Entry | Stack | Priority | Ideal processor |
| --- | --- | --- | --- | --- | --- |
| `CDevThread` (render command) | `0x0043C470`, call `0x0043C51D` | `0x0043C460 -> 0x0043C330` | `0x10000` | creator's priority through `0x009FC890` | none |
| `CDevThread` (render worker) | `0x0043BB00`, call `0x0043BBA8` | `0x0043B930 -> 0x0043B770` | `0x10000` | creator's priority through `0x009FC890` | none |
| `CDevFw SwapManager` (`0x0109B870`) | `0x00A500F0`, call `0x00A5015D` | timer callback `0x00A500E0 -> 0x00A4FF00`, period 1 ms | `0x10000` | `0xF` | ordinal 0 |
| `CDevSd StreamHandler` (`0x0113D46C`) | `0x00B7B3A0`, call `0x00B7B479` | `0x00B7ACF0` on the object at `[0x0136768C]` | `0x10000` | dword at sound config `+0x48` | none |
| `CDevSd MSECHandler` (`0x010B4A68`) | `0x00B91090`, call `0x00B9117A` | timer callback `0x00B91080 -> 0x00B8EE10`, period 16 ms | `0x10000` | 0 | none |
| `CDevSd VSYNCHandler` (`0x010B4A98`) | `0x00B911B0`, call `0x00B9129A` | timer callback `0x00B911A0 -> 0x00B8ED30` | | | |

`0x00A500F0` has one rel32 caller, `0x00A477E6`. `0x00B7B3A0` has one rel32
caller, `0x00E3929B` in `0x00E391C0`, and the thread is created only when
the byte at sound config `+0x174` is 0 (`0x00E3925B`). The sound config
constructor stores a register to `+0x48` at `0x00B68331` together with the
neighbouring zero fields. `0x00B91090` has two rel32 callers, `0x00A51E52`
and `0x00A51E6A`. Both push period `0x10` and priority `0xFFFF`, and the
creator maps `0xFFFF` to 0. The handler object is at `0x01367D9C`.

`0x00B911B0` has no rel32 reference and no 4-byte pointer anywhere in the
file. The `CDevSd VSYNCHandler` creator is statically unreferenced.

### Vfx effect threads

`0x00E3B340` creates a start semaphore, calls the helper with stack size
`[this+0x18]` and procedure `0x00E3B1C0` at `0x00E3B3AF`, calls
`SetThreadPriority(handle, [this+0x14])` at `0x00E3B41F`, and names the
thread from `this+0x1C`. It makes no affinity call. It is reached by a jump
from `0x00E3B450`, which itself has no rel32 or pointer reference, and from
the `Vfx::Common::Thread::WorkerThread` constructor `0x00E3FA20` (vtable
`0x0113E7E0`), whose only caller is `0x00BDCC71` in `0x00BDCC10`.

Slot 1 of the Qix `EffectThread` vtable `0x010C7F88`, `0x00BD6370`, formats
the name `vfx-qix-effect-thread-%d`, takes the priority from config `+0x90`
and the stack size from config `+0x98`, and starts the thread. The config
constructor writes `+0x90 = 1` at `0x00BABE16` and `+0x94 = 0xFFFFFFFF` at
`0x00BABE1C`.

Creator `0x00BB9500(mask)` counts the set bits of its mask, asserts when the
count reaches 16, and creates one `EffectThread` per set bit. It does so only
when the byte at manager `+0x81` is 0 and bit 0 of the byte at manager
`+0x3A` is set (`0x00BB95B6`). The mask is `[config+0x94] & [manager+0xC]`,
replaced by 1 when that is zero (`0x00BB973A..0x00BB9745`,
`0x00BB97F8..0x00BB9803`).

The byte at manager `+0x3A` is written at `0x00BB97E3` in `0x00BB9760`, which
is reached only through thunk `0x00BB9820`. The thunk maps index 1 to 1 and
indices 0, 2, 3 and 4 to 0. Its single rel32 caller `0x00A4AE9B` derives the
index by comparing the constant string `off` (`0x0109B238`) with `ultimate`,
`hyper`, `spu1` and `debug` (`0x00A4AE16..0x00A4AE98`). That comparison
yields index 0 and mode byte 0.

### Phieg physics threads

`0x00E14000` has one rel32 caller, `0x00B221D9` in `0x00B221C0`, which passes
stack size `0x20000` and the name `Phieg` (`0x010AA0B4`). The runnable is
`SQEX::CDev::Engine::Phieg::RigidDynamics::Detail::ChildThread` (vtable
`0x010AA0C8`). `0x00B221C0` has one rel32 caller, `0x00B06EF4` in
`0x00B06E60(world, count)`, which loops count times.

The count is `[world+0xE4]`, read at `0x00AFF296` before the call at
`0x00AFF2A0`. It is stored from the first argument of `0x00AFF0E0`
(`0x00AFF122..0x00AFF125`), whose single caller `0x00AF9330` passes
`[desc+0x10]`. Descriptor constructor `0x00AF8CE0` writes zero to `+0x10` at
`0x00AF8CED`. The single call of `0x00AF92D0`, at `0x00AC8E89`, directly
follows that constructor. With a count of 0 the `JLE` at `0x00B06EB4` skips
the loop.

The `ParentThread` vtable `0x010A9A70` is referenced only by operands at
`0x00B07300` and `0x00B07390`. Neither `CreateThread` site lies in
`ParentThread` code.

### Process priority class

The window procedure calls `SetPriorityClass(GetCurrentProcess(), value)` at
`0x00401D6F`. The value is `0x40` when the low word of the message parameter
in `EBX` is 0, and `0x20` otherwise (`0x00401D51..0x00401D66`). The zero
branch also calls `ClipCursor`.

### The object behind 0x0132987C

`0x00423480` has one rel32 caller, `0x0041E3D9`, and its result is stored to
`0x0132987C` at `0x0041E3E8`. It builds an 8-byte wrapper whose assert
literal names it
`SQEX::CDev::Engine::Dw::RenderInterface::D3d9::Rapture::Manager`. Wrapper
`+0` is the implementation. Wrapper `+4` is a `0x69C0`-byte state object
(constructor `0x00423E20`).

The implementation is chosen from a mode argument. Mode 0 calls `0x00423910`
and then reads the physical core count `[0x0132C9B4]` and the logical
processor count `[0x0132C9B0]`.

| Condition | Class (assert literal) | Size | Constructor | Vtable |
| --- | --- | --- | --- | --- |
| mode 0 and cores <= 1, or mode 1 | `ManagerSerialImpl` | `0x20` | `0x00438FE0` | `0x00F660F8` |
| mode 0 and cores == 2, or mode 2 | `ManagerTwoCoreParallelImpl` | `0x50` | `0x00438290(pDevice, flag)` | `0x00F65B60` |
| mode 0 and cores > 2, or mode > 2 | `ManagerManyCoreParallelImpl` | `0x58` | `0x00434EF0(pDevice, processors, 1, flag)` | `0x00F65650` |

In mode 0 the many-core constructor receives the logical processor count. In
a forced mode above 2 it receives the mode value as the processor count. The
three vtables have no RTTI record.

`0x00423910` runs under critical section `0x0132C9B8` and only while
`[0x0132C9B0]` is 0. It clears `0x100` bytes at `0x0132C8B0`, resolves
`GetLogicalProcessorInformation` through `GetProcAddress`, requires a result
length below `0x600` and walks `0x18`-byte records. For each record with
relationship 0 and each set bit c in 0 through 31 of its mask, it writes
`table[c] = coreIndex + 0x100 * (position within the core)`. The logical
count is the number of processors counted that way, or
`dwNumberOfProcessors` from `GetSystemInfo` when none was counted. The core
count is the number of records counted, or `dwNumberOfProcessors >> 1`. On
that fallback path the table stays all zero.

The three implementations differ in vtable offsets `+0xA4`, `+0xA8` and
`+0xAC`:

| Offset | Serial | Two-core | Many-core |
| --- | --- | --- | --- |
| `+0xA4` | `0x006CE2E0`, a bare `RET` | `0x006CE2E0` | `0x00434850` |
| `+0xA8` | `0x005C5C80`, returns false | `0x005C5C80` | `0x00B73290`, returns true |
| `+0xAC` | `0x00439110`, asserts | `0x00438470`, asserts | `0x00434870` |

The asserts at `+0xAC` carry the literals
`ManagerSerialImpl::PushWorkerTask` and
`ManagerTwoCoreParallelImpl::PushWorkerTask`. `0x00434870` is a tail jump to
the pool submit routine `0x00436070` on the pool at implementation `+0x10`.
`0x00434850` calls the pool flush routine `0x00435670` and then
`WaitForSingleObject(pool+0x18, INFINITE)`.

### Render command thread

`0x0043C470(cpuA, cpuB, flag)` is a member of a `0xC8`-byte object
(constructor `0x0043C1C0`) whose assert literal names it the Rapture
`RenderThread`. It has two rel32 callers, `0x0043513B` in the many-core
constructor and `0x00438442` in the two-core constructor. The serial class
does not call it.

When the flag byte is 1 (`0x0043C545`) it calls
`SetThreadAffinityMask(GetCurrentThread(), 1 << cpuA)` at `0x0043C568` and
`SetThreadAffinityMask(newThread, 1 << cpuB)` at `0x0043C57C`. Both results
are ignored. Both callers pass cpuA as the first index below the core count
`[0x0132C9B4]` whose table value is 1, and cpuB as the first such index whose
table value is 0. Each is -1 when the search fails. The masks are built with
`shl r32, cl` (`0x0043C558`, `0x0043C573`), so an index of -1 produces the
mask `0x80000000`.

### Worker pool

`0x00434EF0(pDevice, numberOfProcessor, numberOfUnuseProcessor, flag)`
asserts that the processor count is above 1 and above the unused count. The
parameter names come from its assert literals. It starts the render command
thread at `0x0043513B` and builds the pool with
`0x00436850(pDevice, numberOfProcessor - numberOfUnuseProcessor, flag)` at
`0x00435168`. The pool is stored at implementation `+0x10`. In mode 0 the
worker count is therefore the logical processor count minus 1.

`0x00436850` creates three manual-reset events at pool `+0x14`, `+0x18` and
`+0x1C`. The event at `+0x18` starts signalled. It allocates one `0x80`-byte
worker per count (constructor `0x0043BA20`) and starts each with
`0x0043BB00(cpu, ...)` at `0x00436A56`. The cpu argument counts up from 0 and
skips the first index below the core count whose table value is 0.
`0x0043BB00` starts the thread and, only when the flag byte is 1, calls
`SetThreadAffinityMask(handle, 1 << cpu)` at `0x0043BC1F`.

Submit, `0x00436070(task)`:

1. Calls virtual slot 0 of the task twice for a 32-bit id (`0x0043607F`,
   `0x00436089`).
2. When the id differs from `[pool+0x38]`, calls the flush routine and waits
   on the event at `pool+0x18` (`0x00436092..0x0043609D`). It then stores the
   id.
3. When `id & 0xFF000000` is zero, queues the task on worker 0 through
   `0x0043B720` (`0x004360CA`).
4. Otherwise queues it on worker `[pool+0x34]` and advances that index round
   robin.
5. Increments the queued task count at `pool+0x30`.

Flush, `0x00435670`, returns at once when `pool+0x30` is 0. Otherwise it
sets the byte at `+0x7C` on every worker (`0x004356B0`), exchanges the worker
count into the counters at `[pool+0x20]` and `[pool+0x28]` (`0x004356DA`,
`0x004356F2`), calls `ResetEvent(pool+0x1C)` (`0x004356FE`),
`ResetEvent(pool+0x18)` (`0x00435704`) and `SetEvent(pool+0x14)`
(`0x0043570A`), and zeroes `pool+0x30` (`0x00435710`).

### Factory arguments

The call at `0x0041E3D9` forwards two stack arguments of `0x0041DF20` as the
mode and the flag. `0x0041DF20` has two rel32 callers and no pointer
reference.

| Path | Mode | Flag |
| --- | --- | --- |
| `0x0041E9BA` in `0x0041E830` | constant 1 (`0x0041E98D`) | constant 0 (`0x0041E98F`) |
| `0x0041EBA8` in `0x0041EA30`, reached through thunk `0x0041EF90` from `0x00BA092C` | constant 1 | constant 0 |
| the same thunk from `0x00A476BC` | dword `[X+0x44]` | byte `[X+0x4F]` |

X is the pointer in global `0x01323914` (`0x00A47624`,
`0x00A47671..0x00A4768A`). The startup routine described in
[system-configuration-consumers.md](../input/system-configuration-consumers.md#fixed-object-dimension-continuation-and-display-frontier)
publishes its fixed startup object through that global. The same routine
writes `[edi+0x4F] = (0x00443E40(2, 0x1B, 0) != 0)` at `0x004031E1` and
`[edi+0x44] = 0x00443E40(2, 0x1A, 0)` at `0x004031E9`. The store to
`[edi+0x4E]` at `0x004031CD` sits between them and is the fixed object write
that page records.

The settings are registered through `0x00443CF0` in the same function that
registers `gamemode`:

| Group, key | Name literal | Registration | Minimum | Maximum | Default |
| --- | --- | --- | --- | --- | --- |
| 2, `0x1A` | `opt_thread_limit` (`0x00F90068`) | `0x004B97F6` | 0 | `0x80` | 0 |
| 2, `0x1B` | `opt_use_affinity` (`0x00F9007C`) | `0x004B9832` | 0 | 1 | 0 |

The zero operands are pushed from `EDI`. A linear decode from the function
entry `0x004B8640` shows one write to `EDI` before these calls, the
`xor edi, edi` at `0x004B8681`.

## Interpretation

These statements are inferences from the observations above.

- `0x00DC424F` has the argument shape of the C runtime `_beginthreadex`. The
  name is not anchored by a symbol.
- The yield flag of `Sqex::Thread::Thread` selects a cooperative loop that
  gives up the processor between passes. A flag of 0 leaves pacing to the
  slot 2 body.
- The three render manager virtuals read as a job interface. `+0xAC` is
  `PushWorkerTask`, by its assert literals. `+0xA8` reports whether worker
  tasks are available. `+0xA4` waits for all queued tasks. Only the many-core
  class supports worker tasks.
- The high byte of a task id separates tasks that must stay on worker 0 from
  tasks that may be spread across workers. A change of id acts as a batch
  boundary.
- The worker loop `0x0043B770` drains its own queue and other workers'
  queues, and the last worker to finish signals the event at `pool+0x18`.
  The loop was not read at instruction level for this page.
- With `opt_use_affinity` set, the thread that constructs the manager moves
  to the first logical processor of core 1, the render command thread to the
  first logical processor of core 0, and the workers to the remaining
  processors in index order.
- `opt_thread_limit` is the mode argument. Its registered default 0 selects
  the class from the detected core count. The registered default of
  `opt_use_affinity` is 0, so no render thread is pinned unless a stored
  setting replaces the default.
- The failed search that yields mask `0x80000000` occurs when the first
  logical processor of core 1 has an index at or above the core count, and
  always on the `GetLogicalProcessorInformation` fallback path where the
  table is all zero.
- On the statically found path this build creates no Qix effect thread,
  because the mode byte at manager `+0x3A` stays 0.
- On the only static creation path the Phieg child thread count is 0, so no
  `Phieg` thread is created. `ParentThread` is a runnable role executed on
  the thread that steps the physics world, not an operating system thread.
- The direct starts at `0x00CBE39B` and `0x00CBF28C` belong to the install
  decoder and encoder.
- The `SetPriorityClass` call lowers the process to the idle class while the
  window is inactive and restores the normal class when it is active.
- `winmm` runs the `timeSetEvent` callback `0x00DE7060` on a thread of its
  own. Each live timer thread therefore has one such source.

## Consequences for a server or client implementation

None of these threads changes a wire format, so the page places no
requirement on a server.

For a client implementation:

- Game work is split across at least the main thread, `SceneThread`,
  `ResourceFileThread`, `AsyncWorkThread`, the socket thread, the sound
  stream and 16 ms sound timer threads, and the 1 ms `CDevFw SwapManager`
  timer thread. Only the swap manager asks for a raised priority (`0xF`) and
  an ideal processor.
- Render command recording runs on the creating thread alone on one core. A
  separate render command thread exists from two cores up. Worker tasks
  exist only above two cores, with one worker per logical processor minus
  one in automatic mode.
- A caller of the render manager must test the `+0xA8` virtual before
  pushing a worker task, because the serial and two-core classes assert in
  `PushWorkerTask`.
- Submitting a task with a new id blocks until every task of the previous id
  has finished.
- Patch, version check and torrent threads confine themselves to logical
  processor 0. Every other `Sqex::Thread::Thread` runs with affinity
  `0xFFFFFFFF`.
- `SceneThreadImpl` slot 7 pins its calling thread to logical processor 0
  only for `gamemode` 4 through 6.

## Unknowns and limits

- Values of `opt_thread_limit`, `opt_use_affinity` and `gamemode` that a
  stored configuration supplies in place of the registered defaults.
- Which thread calls `0x0041DF20` and is pinned at `0x0043C568`.
- The run-time effect of the affinity mask `0x80000000`.
- Completion details of the worker loop `0x0043B770`.
- Whether the sound config dword at `+0x48` is replaced after construction.
- The source of the install unpacker count at `[this+0x22B0]`.
- Other writers of the Qix manager mode byte at `+0x3A`. They were not
  searched image-wide.
- Which thread runs `SceneThreadImpl` slot 7.
- The caller of the `ParentThread` run slot `0x00B07190`.
- The relation of the RTTI name
  `SQEX::CDev::Engine::Sd::Driver::StreamReadThread` (vtable `0x010B2E9C`) to
  the `CDevSd StreamHandler` entry.
- The message that reaches the `SetPriorityClass` site.
- Threads created inside imported libraries at run time.
