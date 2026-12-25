# Async work module and its task queues

`Application::Misc::AsyncWorkModule` is a one-thread job runner with three
bounded queues. It is compiled into the retail client, but nothing in the
image was found to construct it, post to it, drain it or destroy it. Its only
two concrete task classes belong to
`Application::Main::SqwtInterface::RaptureXamlLoader`, which has no static
construction site either. The markup that windows use is parsed by a different
worker, described under
[ordinary asynchronous form completion](sqwt-timer-label.md#ordinary-asynchronous-form-completion).

All addresses are VA in retail 1.23b `ffxivgame.exe`, 15,996,808 bytes, image
base `0x00400000`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Instructions were decoded with Capstone in x86-32 mode from the original file.
RTTI was walked from the file, and Ghidra and zword references were used as a
second check. No client was run. `STATIC` is read from the cited instructions
or data. `INFERRED` is a consequence or role that the bytes do not state.

## Reachability

STATIC. The original file was scanned at every byte offset. The scan looked for
a dword equal to each entry address in any section, and for an `E8`, `E9` or
`0F 80..8F` instruction in `.text` whose relative target is that address. None
of the entries below has a hit. Ghidra also lists no reference to any of them.

| Entry | Role |
|---|---|
| `0x004BB450` | Module constructor |
| `0x004BB550` | Post, completion on the main queue |
| `0x004BB5D0` | Post, completion on the scene queue |
| `0x004B6F30` | Drain the main completion queue |
| `0x004B7010` | Drain the scene completion queue |
| `0x004B4DB0` | Stop, a jump to `0x00D357D0` |
| `0x004C3830` | Module destructor |
| `0x00548E40` | `RaptureXamlLoader` constructor |
| `0x00548F90` | `RaptureXamlLoader` load request |
| `0x00549220` | `AsyncParseFromResourceTask` constructor |

STATIC. The thread vtable `0x00F909A8` is stored at `0x004B4CD0` by the thread
constructor `0x004B4C90` and at three destructor sites. That constructor has
one direct caller, `0x004BB47B` in the module constructor. The three calls to
the queue constructor `0x004D0CD0` are all in the module constructor too.

STATIC. A walk of the RTTI base-class arrays of the cataloged vtables finds two
classes derived from `AsyncWorkTaskInterface`: `AsyncParseTask` (`0x00FA2C2C`)
and `AsyncParseFromResourceTask` (`0x00FA2C4C`). The first has one direct
constructor call, `0x0054926D`, inside the constructor of the second. The
interface constructor `0x005549D0` has one, `0x00549138`.

INFERRED. No subsystem posts work in this build, and an implementation can
leave the module out without losing behavior. The bound on this statement is
an address computed at run time, which a file scan cannot exclude. The rules
below describe what the code would do if it were used.

## Module layout

STATIC. The module has no vtable of its own. Its thread object is embedded at
offset 0, and the thread stores the module pointer passed to it
(`0x004BB47A`, `0x004B4CD6`).

| Offset | Content |
|---:|---|
| `+0x00` | `AsyncWorkThread`, whose base `Sqex::Thread::Thread` fields end at `+0x37` |
| `+0x38` | Back pointer to the module |
| `+0x3C` | Work queue, constructed with the name `process` |
| `+0x58` | Completion queue, name `comp_main` |
| `+0x74` | Completion queue, name `comp_scene` |

STATIC. Each queue is `0x1C` bytes and holds 100 entries
(`0x004BB4A6`, `0x004BB4DD`, `0x004BB514`). The queue constructor does not read
its name argument. It sets the indices, the count and all slot states to 0
(`0x004D0D07..0x004D0D56`).

## Thread

STATIC. The module constructor starts exactly one thread at `0x004BB530`,
through the start helper `0x00D356A0` with stack size 0. The name passed to the
base constructor is `AsyncWorkThread` (`0x00F909B8`). The constructor does not
test the start result, so a failed start is not reported to the caller. The
general start, stop and restart rules are in
[start, completion and restart](scene-thread-world-lifetime.md#start-completion-and-restart).

STATIC. The thread procedure `0x00D355B0` sets the affinity mask of the current
thread to `0xFFFFFFFF` and publishes the name with exception `0x406D1388`. No
priority call is on this path. The three code references to the
`SetThreadPriority` import, `0x009FC9CD`, `0x00E1405A` and `0x00E3B421`, are
outside the module and the base thread code. The thread therefore keeps the
priority that `CreateThread` gives it.

| Thread slot | Address | Behavior |
|---:|---|---|
| 0 | `0x004B4D50` | Deleting destructor |
| 1 | `0x00D35590` | Start gate, called once. Returns 1, so the run proceeds |
| 2 | `0x004D16D0` | Loads the module pointer and enters the worker `0x004BB650` |
| 3 | `0x00D355A0` | Called once after the run. Empty |

STATIC. The procedure calls slot 2 again while it returns 0 and the thread
state is 1. Base byte `+0x14` selects how it repeats (`0x00D3561F`). A nonzero
byte calls `SwitchToThread` between calls, then `Sleep(1)` if no switch took
place. A zero byte repeats at once (`0x00D35664..0x00D3567A`). This thread
passes 0 (`0x004B4CBD`).

INFERRED. There is no event, semaphore or sleep, so an idle worker would poll
continuously and occupy one logical processor. A post does not wake anything.
The next poll finds the entry.

## Queue discipline

STATIC. `Sqex::Thread::Queue` is a ring of pointers with a state word per slot.

| Offset | Content |
|---:|---|
| `+0x04` | Capacity |
| `+0x08` | Head index, next slot to take |
| `+0x0C` | Tail index, next slot to fill |
| `+0x10` | Entry count |
| `+0x14` | Pointer to the slot states |
| `+0x18` | Pointer to the slot values |

Slot state 0 is free, 1 is filled and 2 is taken but still in use.

STATIC. Push (`0x008EDBF0`) and pop (`0x004D05A0`) are single attempts that
return a byte.

1. Push reads the tail and requires state 0 there. Pop reads the head and
   requires state 1 there. Otherwise the attempt returns 0.
2. The index advances by one and wraps to 0 at the capacity, through
   `InterlockedCompareExchange`. A lost race returns 0.
3. Push stores the value, sets state 1 and increments the count. Pop reads the
   value, sets state 0 and decrements the count.

The queue is first in, first out. Neither end takes a lock or tests the count.

STATIC. The worker and the two completion drains use an inlined variant. They
set state 2 instead of 0, use the entry in place, and set state 0 only after
the entry has been handled.

INFERRED. A task that is running still occupies its work slot. All 100 slots
of a queue are usable, and the 101st pending or running entry has to wait.

## Task interface

STATIC. `AsyncWorkTaskInterface` (`0x00FA2C1C`) has three slots. Its
constructor `0x005549D0` sets the fields shown here.

| Offset | Initial value | Meaning |
|---:|---|---|
| `+0x04` | `Sqex::Thread::Mutex`, critical section at `+0x08`, spin count 5 | Task lock |
| `+0x20` | 0 | Completion route. 1 is main, any other value is scene |
| `+0x21` | 1 | Enabled. 0 means canceled |

| Slot | Signature by use | Called by |
|---:|---|---|
| 0 | Deleting destructor | The drains and module teardown, with argument 1 |
| 1 | Execute, no arguments, result ignored | The worker thread |
| 2 | Complete, one byte argument | The thread that calls a drain |

Slots 1 and 2 are pure virtual in the interface.

## Lifecycle of a task

1. STATIC. Post `0x004BB550` writes 1 to task `+0x20`. Post `0x004BB5D0`
   writes 0. Both push the task on the work queue and return no result.
2. STATIC. If the push fails, the caller loops on `SwitchToThread` and tries
   again until it succeeds. A full queue blocks the caller without a limit.
3. STATIC. The worker takes the head entry, enters the task lock, and calls
   slot 1 only if `+0x21` is 1 (`0x004BB6C7`). It then leaves the lock.
4. STATIC. The worker pushes the task on `comp_main` or `comp_scene` by
   `+0x20`, with the same retry loop. A canceled task is pushed as well.
5. STATIC. The worker frees the work slot and continues with the next entry
   without returning to the thread procedure. It returns 0 when the head slot
   is not filled or when it loses the head race.
6. STATIC. A drain takes entries until one of the same two conditions holds,
   which normally means that its queue is empty. For each entry it
   enters the task lock, calls slot 2 with the byte at `+0x21`, leaves the
   lock, and then deletes the task through slot 0
   (`0x004B6FA3..0x004B6FCA`, `0x004B708C..0x004B70B3`).

STATIC. Completion runs on whichever thread calls the drain, never on the
worker. The module owns a posted task and deletes it.

INFERRED. The queue names suggest that the main thread was meant to call
`0x004B6F30` and the scene thread `0x004B7010`. No caller was found to confirm
it.

## Cancel

STATIC. The module has no cancel entry. The only cancel found is inlined in the
loader destructor (`0x00548F20..0x00548F3B`). It enters the task lock,
clears `+0x21`, leaves the lock, and drops its pointer to the task.

INFERRED. The lock gives these outcomes.

| Task position at cancel | Result |
|---|---|
| Waiting in the work queue | Execute is skipped. Complete receives 0 |
| Executing | The canceling thread waits for Execute to finish. Complete receives 0 |
| Waiting in a completion queue | Complete receives 0 |

In each case the task still passes through the drain, which deletes it.

INFERRED. The destructor reads the task pointer before it enters the lock
(`0x00548F20`, `0x00548F2B`). The pointer is safe only if Complete cannot run
on another thread at that moment, because the drain deletes the task as soon as
it has left the lock.

## Shutdown

STATIC. The destructor `0x004C3830` works in this order.

1. It calls `0x00D357D0`, which requests stop and waits for the thread with no
   timeout.
2. It calls `0x004BB770`, which pops each of the three queues in turn and
   deletes the tasks through slot 0. Slot 2 is not called.
3. It frees the queue arrays in reverse order.
4. It runs the base thread destructor `0x00D35560`. If a handle is still
   stored, that calls `TerminateThread` with exit code 0 and closes the handle.

STATIC. The worker does not read the thread state. Only the thread procedure
does, between calls to slot 2.

INFERRED. Once the worker is running, a stop request therefore takes effect
after the work queue has been emptied, not after the current task. If the stop
arrives before the thread procedure first reads its state, the procedure skips
slots 1 to 3 (`0x00D355EE`) and no queued task is executed. If a completion
queue is full and its drain runs on the thread that waits for the stop, neither
side can proceed.

STATIC. The teardown loop `0x004BB770` leaves a queue only when it pops a null
pointer. When a pop fails, it calls `SwitchToThread` and tries again
(`0x004BB796..0x004BB7A6`, and the same shape for the other two queues). An
empty queue makes every pop fail.

INFERRED. No code was found that pushes a null entry, and both posts write
through the task pointer before pushing it. The destructor would never return,
even for a module that had done no work.

## XAML parse tasks

### Loader

STATIC. `RaptureXamlLoader` (`0x00FA2C3C`) derives from
`Component::Resource::ResourceEvent`. Its constructor sets these fields.

| Offset | Content |
|---:|---|
| `+0x04` | Pending task pointer, initially 0 |
| `+0x08` | Constructor argument, an owner object. Its `+0x174F4` pointer issues the request |
| `+0x0C` | Resource request, initially 0 |
| `+0x10` | `Component::Xml::DOMParser`, whose document pointer is at loader `+0x14` |
| `+0x20` | State: 0 idle, 1 loading, 2 loaded |

STATIC. The load request `0x00548F90` takes a path and a nonzero second
argument. It returns 0 if that argument is zero or if the state is not 0. It
moves the state from 0 to 1 and appends the path to a copy of the global string
at `0x01356AE0`. It then calls slot 2 of the object from owner `+0x174F4` with
the joined path, itself as listener and the second argument as cookie. The
result is stored at `+0x0C` untested, and the request returns 1. The
[resource request rules](resource-load-queue.md#request) describe the matching
nine-argument call.

STATIC. The loader destructor `0x00548ED0` first calls slot 5 of a nonnull
request at `+0x0C` with four zeros, then cancels a nonnull task at `+0x04`.

STATIC. The resource listener slot 1 (`0x005490F0`) only returns its first
argument byte. Slot 2 (`0x00549100`) returns 1. Neither creates a parse task.
The getters `0x00549070`, `0x00549090` and `0x005490B0` test for a nonzero
state, state 2 and state 1.

INFERRED. Even if the loader were created and asked to load, this build would
read the file and stay in state 1. The step from the finished read to
`AsyncParseFromResourceTask` is absent.

### Tasks

STATIC. `AsyncParseTask` adds four fields to the interface.

| Offset | Content |
|---:|---|
| `+0x24` | Loader |
| `+0x28` | Result listener, may be null |
| `+0x2C` | Text pointer |
| `+0x30` | Text length |

STATIC. `AsyncParseFromResourceTask` takes a loader, a listener and a Resource.
It reads the text pointer from Resource slot 6 and the length from slot 10 in
its constructor, and stores the Resource at `+0x34`.

| Task | Execute | Complete |
|---|---|---|
| `AsyncParseTask` | `0x00549190`: parse the text into the loader document with `0x00DC2C60` | `0x005491B0` |
| `AsyncParseFromResourceTask` | `0x005492B0`: the same parse, then Resource slot 7 and slot 5 with four zeros | `0x005491B0`, shared |

STATIC. Complete does nothing when its argument is 0. Otherwise it clears
loader `+0x04`, sets the state to 2 and, with a nonnull listener, calls
listener slot 1. The argument is the document pointer if the state still reads
2, otherwise 0. The parser result is not stored or tested.

INFERRED. A parse error would be reported as a loaded document. A resource
task canceled before Execute would not release its Resource, because the
release is part of Execute and the destructor `0x00554B70` does not touch
`+0x34`.

STATIC. The parser `0x00DC2C60` is shared. It has direct callers outside these
tasks, `0x0096A5C7` among them, so an unused loader does not mean an unused
parser.

## Open

- An address formed at run time could reach the entries above. A break on
  `0x004BB450` or a thread named `AsyncWorkThread` in a running client would
  settle it.
- The three functions `0x00548F70`, `0x00548F80` and `0x00549060` sit beside
  the loader methods, return 0 and have no references. Whether they are loader
  entry points with their bodies compiled out is not established.
- The class of the result listener at task `+0x28` is unknown.
- No reader of the queue count at `+0x10` was searched for outside the routines
  described here.
- The allocation sizes of the module and the tasks are unknown, because no
  allocation site exists.
