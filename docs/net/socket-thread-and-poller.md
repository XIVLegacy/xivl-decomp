# 1.23b socket thread and poller

Retail FINAL FANTASY XIV 1.23b `ffxivgame.exe`, 15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, PE32
image base `0x00400000`. All addresses are VAs.

## What this page covers

This page records how the zone link's socket is polled, which code calls
`recv` and `send`, how received bytes cross from the socket thread to the
network tick, how queued output reaches `send`, how close and timeout cross
the thread boundary, and how the thread is stopped. It also records what the
chat and lobby links do instead of running a socket thread.

The zone link timers and their consequences are in
[zone-link-keepalive.md](zone-link-keepalive.md). The callback registration
table is in [zone-link-loss-error.md](zone-link-loss-error.md). The record
parser reached after the handoff is in
[stream-record-parser-pair.md](stream-record-parser-pair.md). The chat and
lobby pump bodies are in [stream-receive-entry.md](stream-receive-entry.md),
[stream-pump-and-state.md](stream-pump-and-state.md) and
[chat-connection-lifecycle.md](chat-connection-lifecycle.md). The byte
counters written on both sides are in
[system-tray-connection-label.md](../resource/system-tray-connection-label.md).

## Method

The reads are static: the Ghidra 12.1.4 decompiler and disassembly listing,
a Capstone 5.0.7 decode of the pinned file for the cited instructions, a
rel32 `E8`/`E9` target scan over the code section, raw 4-byte pointer scans
over the whole file, and the tracked RTTI and vtable catalogs
(`config/ffxivgame.rtti.json`, `config/ffxivgame.vtable_slots.jsonl`).
Decompiler output oriented the reads and each cited fact was checked against
instructions or data. No client was run.

Caller sets are direct references only. A computed or virtual reference is
not covered, so every absence statement below is a static lower bound.
Winsock imports are identified by import slot: `select` at `0x00F3E578`,
`recv` at `0x00F3E5B4`, `send` at `0x00F3E5B8`.

## Static evidence

### Thread base class

The socket thread derives from a thread base with this object layout.

| Offset | Content | Locator |
|---|---|---|
| `+0x00` | vtable | |
| `+0x0C` | thread handle | stored by `0x00D356A0` |
| `+0x10` | state dword, interlocked | `0x00D355B0`, `0x00D357D0` |
| `+0x14` | loop yield byte | constructor `0x00D35760`, first argument |
| `+0x18` | stack size argument | stored by `0x00D356A0` |
| `+0x1C` | name | constructor `0x00D35760`, second argument |

Start, `0x00D356A0`, passes the procedure `0x00D355B0` and the object to the
CRT thread helper `0x00DC424F` (call at `0x00D356B7`), which reaches
`CreateThread` at `0x00DC42CE`.

The procedure `0x00D355B0` does this in order:

1. Calls `SetThreadAffinityMask(GetCurrentThread(), 0xFFFFFFFF)`
   (`0x00D355B9..0x00D355C2`) and the thread naming helper `0x00D354D0`.
   Neither `0x00D355B0` nor `0x00D356A0` calls `SetThreadPriority`.
2. Reads the state. A nonzero state at entry ends the thread with state 3.
3. Calls vtable slot 1. A false return ends the thread.
4. `InterlockedCompareExchange(state, 1, 0)` at `0x00D35615`.
5. While the state is 1, calls vtable slot 2 (`0x00D35630..0x00D35637`). A
   nonzero return ends the loop. When byte `+0x14` is nonzero, each iteration
   is followed by `SwitchToThread` (`0x00D3563F`) and, only when that returns
   0, `Sleep(1)` (`0x00D35649..0x00D3564B`).
6. Calls vtable slot 3 (`0x00D35683`) and sets state 3 by
   `InterlockedExchange` (`0x00D35688`).

Stop and join, `0x00D357D0`, writes state 2 when the state is 1 or lower
(`0x00D357D5..0x00D357EF`), then calls `WaitForSingleObject(handle,
INFINITE)` (`0x00D357F8..0x00D357FB`) and `CloseHandle`. The base destructor
`0x00D35560` calls `TerminateThread` only when the handle is still set.

### Zone socket thread

`Application::Network::ZoneProtoChannel::SocketThread` has vtable
`0x01129710`.

| Slot | Target | Observed body |
|---:|---|---|
| 0 | `0x00DB8150` | scalar deleting destructor, calls base `0x00D35560` |
| 1 | `0x00DB70A0` | jumps to `0x00D35590`, returns 1 |
| 2 | `0x00DB70B0` | `Sleep(1)` (`0x00DB70B1..0x00DB70B5`), then `0x00D3D690` with `ECX = [this+0x38]` (`0x00DB70BB..0x00DB70BE`), returns 0 |
| 3 | `0x00DB70D0` | jumps to `0x00D355A0`, a bare return |

Slot 2 takes no lock. With the base loop, one iteration is `Sleep(1)`, one
poll pass, `SwitchToThread`, and a second `Sleep(1)` when `SwitchToThread`
returns 0.

The thread is created in `0x00DB7160`, a member of the zone connection
object. That function calls the socket connect wrapper `0x00D36660` on
connection `+0x58` (`0x00DB7196`) and ignores the result. Only when
connection `+0x84` is 0 (`0x00DB719B`) it allocates `0x3C` bytes
(`0x00DB71A4`), runs the thread base constructor with arguments `(1, 0)`
(`0x00DB71C0..0x00DB71C6`), stores the address connection `+0x4C` at thread
`+0x38` (`0x00DB71CB..0x00DB71CE`), writes the vtable (`0x00DB71D1`), stores
the thread pointer at connection `+0x84` (`0x00DB71E7`) and calls start with
stack size 0 (`0x00DB71DD`, `0x00DB71ED`). The stored pointer is null when
the allocation fails, and start is called without a null test.

`0x00DB7160` has two direct callers. `0x00DB764D` is in `0x00DB7640`, whose
one direct caller is `0x00DAE666`. `0x00DB7A0E` is in `0x00DB7980`, which
first allocates a new `0x10E0`-byte connection through constructor
`0x00DB76F0`. `0x00DB7980` has no direct caller and no raw pointer in the
file.

### Poll set and poller

The receiver of `0x00D3D690` is three pointers at connection `+0x4C`. Entry
0, when not null, goes to `0x00D4DC60`, which tail-jumps to `0x00D514F0`.
Entries 1 and 2, when not null, go to `0x00D4D1A0` and `0x00D4CF80`.

Entry 0 is built by `0x00D4DBD0`, which allocates `0x378` bytes and runs
`0x00D50DC0`. That constructor first runs the `Sqex::Socket::PollerWinsock`
constructor `0x00D57790`, which writes vtable `0x01117024`, and then writes
vtable `0x01114254`, `Sqex::Socket::PollerImpl` (`0x00D50DFE`). The raw
pointer scan finds `0x01117024` at three sites, `0x00D577B1`, `0x00D577C2`
and `0x00D57CD5`, all in constructor or destructor code. `PollerImpl`
overrides slots 0, 3 (`0x00D50E40`) and 4 (`0x00D51590`) and inherits the
rest, including slot 7, `0x00D57530`.

`0x00D57530` returns 0 at once when the peer count at poller `+0x0C` is 0.
Otherwise it rebuilds the read set at poller `+0x40` from the peer list with
a cap of `0x40` sockets (`0x00D575FA`), copies the write set (`+0x144`) and
the except set (`+0x248`), and calls `select` at `0x00D576A7`. Both dwords of
the timeout are zeroed at `0x00D5769F..0x00D576A3`. It then stores the
readable, writable and except results in peer bytes `+4`, `+5` and `+6`.
`0x00D576A7` is the only reference to the `select` import slot.

`0x00D514F0` branches on that result.

| `0x00D57530` result | Callee | Observed work |
|---|---|---|
| 0 | `0x00D51400` | per peer: periodic callback `0x00D43710`, then for sockets not in state 2 the timer check `0x00D43980`, closing through socket vtable `+0x0C` when it returns 1 |
| positive | `0x00D511C0` | per live peer: `0x00D44AE0(socket, readable, writable, except)` at `0x00D5127F` |
| negative | `0x00D51310`, when `0x00D57520` reports an error other than `0x2734` | per peer: socket vtable `+0x44`, closing through `+0x0C` when that is nonzero |

Every path then calls poller vtable `+0x0C`, `0x00D50E40`, which calls the
base body `0x00D515C0` and drains a pending list at poller `+0x350` under the
critical section at poller `+0x28`.

`0x00D44AE0` dispatches on socket state (`+0x98`) through the table at
`0x00D44B58`.

| State | Flag required | Callee |
|---:|---|---|
| 2 | readable | `0x00D44370` |
| 3 | writable or except | `0x00D438E0`, connect completion. Success sets state 4 and calls the `+0x2C` callback |
| 4 | readable | `0x00D447E0`, stream receive |
| 5 | readable | `0x00D44950` |

A writable flag in state 4 causes no call.

### recv and send sites

The `recv` import slot has one reference, `0x00D43150` in `0x00D43140`. That
wrapper has two direct callers: `0x00D4484C` in the poll-driven receive
`0x00D447E0`, and `0x00D446A0` in `0x00D44690`.

The `send` import slot has one reference, `0x00D430E0` in `0x00D430D0`. Its
one direct caller is `0x00D4463B` in `0x00D44610`, which requires socket
state 4. The wrapper `0x00D36020` leads there, and the zone connection calls
that wrapper at `0x00DB7D67` in its vtable slot 1, `0x00DB7D10`. The other
direct callers of `0x00D36020` are `0x00DA14C2`, `0x00DB2274` and
`0x008EB24D`.

`0x00D447E0` builds a temporary buffer of `[socket+0x9C] + 1` bytes and
makes one `recv` call for at most `[socket+0x9C]` bytes
(`0x00D44842..0x00D4484C`). The socket constructor sets `+0x9C` to `0x1000`
(`0x00D440C6`).

| `recv` wrapper result | Observed handling |
|---|---|
| -1 | closes through socket vtable `+0x0C` (`0x00D44140`) |
| -2 (`WSAEWOULDBLOCK`) | returns with no callback and no close |
| 0 or more | when context `[socket+0x90]` and callback `[socket+0x38]` are set, calls `callback(context, buffer, count)` at `0x00D44909`, including a count of 0 |
| 0, with `[socket+8]` equal to 0 | after the callback, closes through socket vtable `+0x0C` |

### Handoff of received bytes

The zone connection constructor `0x00DB76F0` registers `0x00DB7680` as the
receive callback (`0x00DB77E1..0x00DB77E8`). It forwards to `0x00DB7220` on
the connection.

`0x00DB7220` enters the critical section at connection `+0x10BC`. It adds
the count to the byte counter at `+0x10D8` and appends to a fixed
`0x1000`-byte staging area at connection `+0x88`. Bytes that do not fit go to
a heap overflow buffer. The first allocation is the larger of the count and
`0x1000` (`0x00DB7288..0x00DB729E`). Later growth reallocates to capacity
plus count (`0x00DB72E3..0x00DB72FA`). No upper bound is tested and the
allocation results are not tested for null. The critical section is left on
every path.

| Connection offset | Content |
|---|---|
| `+0x18` | out buffer guard word, interlocked |
| `+0x24` | assembly buffer pointer, allocated with `0x1000` bytes (`0x00DB771B`) |
| `+0x28` | u16 assembly fill |
| `+0x4C` | poll set, three pointers |
| `+0x58` | socket wrapper |
| `+0x80` | open flag, cleared on close |
| `+0x84` | socket thread pointer |
| `+0x88` | staging area, `0x1000` bytes |
| `+0x1088`, `+0x108C`, `+0x1090` | overflow buffer pointer, capacity, length |
| `+0x1094`, `+0x1098` | staging read index, write index |
| `+0x10B8` | lock object holding the critical section at `+0x10BC` |
| `+0x10D8` | received byte counter |

The consumer is the connection's vtable slot 2, `0x00DB7440` (cell
`0x01129744`). It enters the same critical section (`0x00DB7444..0x00DB744F`)
and returns without work when connection `+0x80` is 0 (`0x00DB7455`) or
nothing is staged. It copies up to `0x10` header bytes into the assembly
buffer (`0x00DB7476..0x00DB74AE`), then up to the u16 at assembly `+4` minus
the fill (`0x00DB74CF..0x00DB7504`). When staging empties it resets both
indices and refills up to `0x1000` bytes from the overflow buffer. One call
moves at most what is staged and never copies past the end of one container.

The u16 at assembly `+4` is compared only with the fill count
(`0x00DB74D3..0x00DB74DA`). `0x00DB7440` does not compare it with the
`0x1000`-byte allocation.

`0x00DAFA30` calls slot 2 at `0x00DAFA7B..0x00DAFA88`, only when word
connection `+0x2A` is 0, and then calls the record parser `0x00DAF5B0`
(`0x00DAFAC4`). One call yields at most one record. `0x00DAFA30` has four
direct callers: `0x00DB0CDF`, `0x00DB0EA9`, `0x00DB108B` and `0x00DB7F59`.

The tick reaches it by this chain. `0x004E20A0` calls `0x00DAE520` at
`0x004E2168`. `0x00DAE520` calls `0x00DB1960` (`0x00DAE54B`), which pops the
front of the pending list at client `+0x38` when the count at client `+0x40`
is nonzero, and otherwise calls `0x00DB0D50` (`0x00DB19AF`), which calls
`0x00DAFA30` at `0x00DB0EA9`. `0x00DB0D50` has three more direct callers,
`0x00DB125C`, `0x00DB14F4` and `0x00DB1528`, which were not traced.

The loop at `0x004E2152..0x004E238A` jumps back unconditionally
(`0x004E238A`). It exits only on a null client pointer (`0x004E215D`) or when
`0x00DAE520` returns false (`0x004E216F`). The loop holds no record counter,
byte budget or time budget.

The zone manager pump `0x00DB7E50` also calls `0x00DAFA30` once per pass, at
`0x00DB7F59`, and releases a returned record through `0x004E5FF0`.

`0x00DAD2B0` is not on this path. Its one direct caller is `0x00DAB218` in
`0x00DAB1F0`, which builds a stack object with vtable `0x01128468`,
`Application::Network::LobbyClient::LobbyProtoDownDummyCallback` in the RTTI
catalog. It has the same shape as `0x00DB1960`, with fallback `0x00DAC750`.

### Output path

`0x004E20A0` calls the channel manager tick `0x00DAE3B0` at `0x004E20FE`,
and again at `0x004E2374` inside the record loop. `0x00DAE3B0` calls the
manager pump `0x00DB7E50`. The pump reaches connection slot 1, `0x00DB7D10`
(cell `0x01129740`), by two routes.

| Route | Call | Gate |
|---|---|---|
| timed | `0x00DB8430` at `0x00DB7ECD`, then slot 1 at `0x00DB84D8` | the 64-bit deadline at manager `+0xF8`/`+0xFC` is zero or reached. On success the deadline becomes now plus word manager `+0xE0` in milliseconds |
| every pass | `0x00DB3300` at `0x00DB7F1C`, then `0x00DB3020` per registered connection (`0x00DB32CC`) | out length word `+0x14` nonzero. Slot 4 is called first when nothing is partly sent (`0x00DB3092..0x00DB3099`), then slot 1 (`0x00DB30A5..0x00DB30AD`) |

`0x00DB3300` enters the manager critical sections at `+0x60` and `+0x44`. It
is also called by the lobby pump (`0x00DA1B38`) and the chat pump
(`0x00DB29CF`).

`0x00DB7D10` takes the out buffer guard through `0x00DB7FD0`:
`InterlockedCompareExchange(connection+0x18, 1, 0)`, retried with `Sleep(1)`
up to `0x14` times only while the previous value is 2. It requires connection
`+0x80` nonzero (`0x00DB7D35`) and a sent offset (`+0x16`) below the size
(`+0x14`). It sends the unsent remainder at `0x00DB7D67`. A positive result
advances the offset and releases the guard (`0x00DB7DF8`). A result of 0 or
less closes the socket wrapper through `0x00D35DE0` and zeroes connection
`+0x80`. It does not enter the receive critical section at `+0x10BC`.

### Close and timeout reporting

Socket close, `0x00D44140`, does nothing in state 0 or 7. Otherwise it closes
the socket, sets state 7 by `InterlockedExchange` (`0x00D44172..0x00D44175`)
and calls the close callback when context and callback are set
(`0x00D4418D`).

| Callback | Store | Locator |
|---|---|---|
| close, `0x00DB76C0` | connection `+0x80` = 0 | `0x00DB76C7` |
| close, `0x00DB76C0` | manager `+0x80` = 4, unless the manager is null or the value is 3 | `0x00DB76D8..0x00DB76E1` |
| timer, `0x00DB76A0` | manager `+0x80` = 3, when the manager is not null | `0x00DB76AE` |

All three are plain `mov` stores with no lock and no interlocked call.

The tick side reads them here. `0x00DAE3B0` reads manager `+0x80` at
`0x00DAE456` and maps 4 to client `+0x8C` = 5 and 3 to client `+0x8C` = 4.
Connection `+0x80` is read in slot 2 (`0x00DB7455`), slot 1 (`0x00DB7D35`)
and slot 3, `0x00DB7420`, which reports closed when `+0x80` is 0 or the
socket state is 7.

### Shutdown

The connection destructor body `0x00DB7860` enters the critical section at
connection `+0x10BC` (`0x00DB7899..0x00DB78AD`). When connection `+0x84` is
not null it calls the join `0x00D357D0` (`0x00DB78C2`), deletes the thread
through vtable slot 0 (`0x00DB78D1..0x00DB78D7`) and zeroes `+0x84`. Still
inside the critical section it closes the socket wrapper (`0x00D35DE0`),
tears down the poll set (`0x00D3D670`), frees the overflow buffer and clears
manager `+0xF4`. It leaves the critical section at `0x00DB7926`.

### Inline poll fallback, chat and lobby

At the end of `0x00DB7E50`, when manager `+0xF4` is not null, the pump calls
`0x00DB75D0` (`0x00DB7F8C..0x00DB7F96`). `0x00DB75D0` returns at once when
connection `+0x84` is nonzero (`0x00DB75F5..0x00DB75FC`). Otherwise it enters
the critical section at connection `+0x10BC`, runs one poll pass
(`0x00DB761D`) and leaves.

`Application::Network::ChatProtoChannel::SocketThread` has vtable
`0x011291E0` = {`0x00DB2F00`, `0x00DB1CE0`, `0x00DB1CF0`, `0x00DB1D10`}. The
raw pointer scan finds that vtable address at two sites, `0x00DB1CD2` and
`0x00DB2F05`, both on destructor paths. The thread base constructor
`0x00D35760` has 18 direct callers and no raw pointer reference. The only one
in network channel code is `0x00DB71C6`, the zone site. The chat pump
`0x00DB28E0` tests connection `+0x84` at `0x00DB2A49` and, when it is 0,
polls inline under the critical section at connection `+0x10A0`
(`0x00DB2A51..0x00DB2A61`).

The RTTI catalog lists `SocketThread` classes only under `ZoneProtoChannel`
and `ChatProtoChannel`. The lobby pump `0x00DA1AB0` calls `0x00D3D690` on
connection `+0x4C` at `0x00DA1BC6` with no thread pointer test and no
critical section.

### Socket kind and receive size

The zone connection constructor zeroes the three poll set pointers through
`0x00D3D4F0` (`0x00DB7742`). Entry 0 is allocated only by `0x00D3D500`,
reached from the attach wrapper `0x00D361C0`, which the constructor calls at
`0x00DB781E`. Entry 1 is allocated only by `0x00D3D580`, with direct callers
`0x00D48705`, `0x00D48860`, `0x00D48913`, `0x00D496FC` and `0x00D4A833`.
Entry 2 is allocated only by `0x00D3D5F0`, with direct callers `0x00D459B5`,
`0x00D47B12` and `0x00D47E84`.

The socket factory `0x00D36960` switches on the kind at wrapper `+4`. Kinds 0
and 1 create the `0xD8`-byte socket built by `0x00D43FF0`. `0x004E1600` sets
the kind from a configuration string: `TCP` gives 0 (`0x004E1708`), `RUDP`
gives 2 (`0x004E175B`), `RUDP2` gives 3 (`0x004E17AA`). The settings default
is 0 (`0x00DB7A66`).

The setter for socket `+0x9C`, `0x00D43A80`, has four call sites:
`0x00D36249`, `0x00D43B1C`, `0x00D44212` and `0x00D44458`. None is in the
zone connection constructor or `0x00DB7160`.

### Tick caller chain

`0x004E20A0` has two direct callers, `0x004E3304` and `0x004E3391`, both in
`0x004E30A0`. That function has one direct caller, `0x004B3CCC` in
`0x004B3C50`. The only reference to `0x004B3C50` is vtable cell
`0x00F8CC20`, which the vtable catalog lists as `Application::Rapture`
(vtable `0x00F8CC1C`) slot 1.

## Interpretation

Each item here is an inference from the observations above.

- The zone link uses a dedicated thread that sleeps 1 ms and then runs one
  non-blocking `select` pass. No blocking wait, `WSAPoll` or event object is
  on the path.
- For the zone link, `recv` runs on the socket thread, through
  `0x00DB70B0`, `0x00D3D690`, `0x00D514F0`, `0x00D511C0`, `0x00D44AE0` and
  `0x00D447E0`. The receive, close and timer callbacks run on that thread
  too, because they are reached from the poll pass.
- `send` for the zone link runs on the thread that runs the
  `Application::Rapture` slot 1 update, through `0x004B3C50`, `0x004E30A0`,
  `0x004E20A0`, `0x00DAE3B0` and `0x00DB7E50`. Slot 1 of the connection is
  reached only virtually, and both located virtual call sites (`0x00DB30AD`,
  `0x00DB84D8`) are under the manager pump. Queued output therefore leaves on
  a pump pass, not at queue time and not from the socket thread.
- The record consumer and the reader of the close and timeout dwords run on
  that same update thread. The only state shared across the boundary is the
  staging and overflow buffers under the critical section at `+0x10BC`, the
  two unlocked dwords at connection `+0x80` and manager `+0x80`, and the
  interlocked socket state.
- No error code is carried across. The tick sees value 3 or 4 at manager
  `+0x80` and nothing more specific.
- A zone socket of kind 0 keeps poll set entries 1 and 2 null and keeps the
  constructor's `0x1000` receive size. Both follow from the direct caller
  sets, which do not cover virtual calls. It was not shown that the callers
  of `0x00D3D580` and `0x00D3D5F0` all belong to the `RUDP` and `RUDP2`
  socket implementations.
- The helpers `0x00DB8090` and `0x00DA1D70` called by `0x00DB3020` when the
  out length is 0 refill the out buffer. Their bodies were not read. The role
  is taken from their position before the length test.
- A container header that declares more than `0x1000` bytes would be copied
  past the assembly buffer by `0x00DB7440`, unless another stage rejects it
  first.
- The join in `0x00DB7860` is made while holding the critical section that
  the receive callback enters on the socket thread. A receive callback
  waiting on that critical section at teardown would block the join. No
  ordering that excludes this was found.
- The chat link has no socket thread in this build. Its socket is polled,
  and `recv` is called, on the thread that runs the chat manager pump. The
  chat `SocketThread` class is present but no constructor site was found.
- The lobby link has no socket thread. Its socket is polled inline by the
  caller of the lobby pump.
- The zone inline fallback `0x00DB75D0` serves only the interval before the
  first `0x00DB7160` call and the case where the thread allocation failed.

## Consequences for a server or client implementation

- A server cannot rely on the client draining the stream at a fixed rate
  per frame. The socket thread reads at most `0x1000` bytes per pass and
  buffers without bound. The tick then consumes records until none is left.
  A burst is absorbed by client memory, not by TCP back pressure, as long as
  the socket thread keeps running.
- A server that keeps each container at or below `0x1000` bytes, header
  included, stays inside the client assembly buffer. Whether a larger
  container is rejected or overruns is open, so the conservative bound is
  `0x1000`.
- Client output is batched by the pump. A server sees client records leave
  on tick passes, and a partly accepted `send` is continued on a later pass
  from the stored offset.
- A close by the server reaches the client tick only as manager `+0x80` = 4,
  and a timer expiry only as 3. The client cannot tell a reset from an
  orderly close through this path. A `recv` of 0 bytes still delivers a
  zero-length callback before the close.
- A client implementation that reproduces this model needs one lock around
  the received byte store, an output buffer owned by the tick side, and two
  word-sized status cells. It does not need a cross-thread error queue.
- A client implementation may poll the chat and lobby sockets from the
  thread that runs their pumps. The retail build does so.

## Unknowns and limits

- The caller of `0x00DB7980`, the function that deletes and rebuilds the zone
  connection, was not found by direct call or raw pointer scan.
- Whether the parser `0x00DAF5B0` or another stage rejects a container size
  above `0x1000` before `0x00DB7440` copies it.
- What the pump does with the record returned at `0x00DB7F59` beyond
  releasing it.
- The bodies of `0x00DB8090` and `0x00DA1D70`.
- The poll entries `0x00D4D1A0` and `0x00D4CF80` used by the `RUDP` and
  `RUDP2` socket kinds.
- The virtual caller of `Application::Rapture` slot 1 and the OS thread it
  runs on. Calling the consumer side the game thread is an inference.
- The three untraced callers of `0x00DB0D50`.
- All findings are static. Thread timing, the real sleep granularity and the
  behaviour under load were not measured in a running client.
