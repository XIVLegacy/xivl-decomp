# Zone up send gate

Retail 1.23b `ffxivgame.exe`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
15996808 bytes, PE32 image base `0x00400000`. All addresses are VAs.

The observations come from static analysis with the Ghidra 12.1.4 decompiler
and disassembly listing. Each cited range was decoded again from the PE with
Capstone x86-32 through the section table. Reference counts come from a scan
of every byte offset of the file for each VA as a little-endian dword, and a
scan of every byte offset of `.text` for `E8`, `E9` and `0F 80..8F` rel32
targets. The results are static. Nothing here was checked in a running client.

## What this page covers

Every game message the client sends on the zone link passes through one
function of the ZoneClient channel manager, `0x00DAE010`. That function tests
a state word before it builds anything. This page records the state word, its
writers, what each state admits, what happens to a rejected record, and which
senders act on the result.

It builds on these pages and does not repeat them:

- [ZoneClient outbound packet forwarding](../arr-debug-comparison.md#zoneclient-outbound-packet-forwarding)
  for the builder, buffer and copy steps of `0x00DAE010`
- [Zone outbound opcode header binding](zone-outbound-header.md) for how the
  first dword of a native record becomes the opcode of the game message
- [Zone value-2 record construction](zone-value-two-record.md) for the body of
  `0x004E3910` and its caller
- [The dispatch wrapper](network-dispatch-paths.md#the-dispatch-wrapper---fun_00dae520)
  for the stack contract of `0x00DAE520`
- [Zone tick cases](zone-tick-cases.md) for the receive cases of `0x004E20A0`
- [Zone link keepalive and failure](zone-link-keepalive.md) for the connection
  manager pump, the error rows and the virtual call sites of slot 5

A "record" below is the native outbound record. Its first dword is the value
that becomes the serverbound opcode, and its second dword is the size.

## Static evidence

### The manager and its three fields

The manager class has vtable `0x01129094`. The RTTI name read through the
locator at `[0x01129090]` is
`.?AVRaptureChannelManager@ZoneClient@Network@Application@@`.

| Offset | Width | Role seen in the code |
| ---: | --- | --- |
| `+0x88` | dword | connection key |
| `+0x8C` | dword | state |
| `+0x90` | byte | flag read by the tick |

Constructor `0x00DAE5E0` zeroes `ebx` at `0x00DAE60D`, stores the key at
`0x00DAE616`, the vtable at `0x00DAE625`, the state at `0x00DAE62B` and the
byte at `0x00DAE631`. All three start at zero.

The key is written by `0x00DB1C20` at `0x00DB1C2D`, only while it is zero.
`0x00DB1C20` has two raw pointers in the image. One is `0x011290A0`, slot 3 of
vtable `0x01129094`. The other is `0x01129008`, slot 3 of the vtable at
`0x01128FFC`, whose RTTI name is
`ChannelManagerOnSingleConnectionTmpl<TZoneProtoUp,TZoneProtoDown>`.

### Writers of the state word

Every `disp32 0x8C` dword store in `.text` was decoded (opcodes `89 /r` and
`C7 /0`). These are the ones in the manager's code.

| Store | Value | Function | Condition |
| --- | ---: | --- | --- |
| `0x00DAE62B` | 0 | constructor `0x00DAE5E0` | always |
| `0x00DAE50D` | 1 | tick `0x00DAE3B0` | state 0, key set and resolving, see below |
| `0x00DAE17D` | 2 | sink `0x00DAE010` | after a value-2 record is submitted in state 1 or 2 |
| `0x00DAE2D3` | 2 | `0x00DAE1E0` | state 1, see below |
| `0x00DAE58E` | 3 | `0x00DAE520` | dequeued down message has header word `+2` equal to 2 |
| `0x00DAE472` | 4 | tick `0x00DAE3B0` | connection manager `+0x80` is 3 |
| `0x00DAE461` | 5 | tick `0x00DAE3B0` | connection manager `+0x80` is 4 |
| `0x00DB11A9` | 5 | vtable slot 5, `0x00DB11A0` | state is not 4 |
| `0x00DB11C0` | 4 | vtable slot 6, `0x00DB11C0` | always |
| `0x00DADF14` | argument | `0x00DADF10` | always, function has no reference |

Other `+0x8C` stores sit close by in other functions (`0x00DAB1DB`,
`0x00DAB2DF`, `0x00DAB431`, `0x00DB3D94`, `0x00DB3F69`, `0x00DB4113`,
`0x00DB42ED`, `0x00DB44CE`, `0x00DB456B`). They are not in this class's code.

The table is a static lower bound. A store through a computed pointer, another
addressing form or a bulk copy is not covered.

### State 0 to 1, in the tick

Tick `0x00DAE3B0` reloads the state at `0x00DAE47C`. State 0 goes to
`0x00DAE4E2` (`0x00DAE482`, `0x00DAE485`). Three tests must pass there:

- the key at `+0x88` is nonzero (`0x00DAE4E2`, `0x00DAE4EF`)
- `0x004E4B40` called with the key address returns nonzero (`0x00DAE4F4`,
  `0x00DAE4FB`)
- `0x004E4BA0` called with that result and the key returns nonzero
  (`0x00DAE502..0x00DAE50B`)

Only then is 1 stored at `0x00DAE50D`. The tick returns AL=1 on every path.

### States 4 and 5, in the tick

Before that reload the tick calls `0x009DA6CC` at `0x00DAE3F5` on `[esi+8]`
with type descriptors `0x0131B468`
(`ConnectionManagerTmpl<TZoneProtoUp,TZoneProtoDown>`) and `0x0131B4F8`
(the ZoneProtoChannel `ServiceConsumerConnectionManager`). A null result skips
the block (`0x00DAE401`).

The stores are reached only when the key is zero (`0x00DAE439`), or
`0x004E4B40` returns null (`0x00DAE445`), or `0x004E4BA0` returns null
(`0x00DAE454`). The tick then loads the connection manager's `+0x80`
(`0x00DAE456`). Value 4 stores state 5 (`0x00DAE45C`, `0x00DAE461`). Value 3
stores state 4 (`0x00DAE46D`, `0x00DAE472`). Any other value stores nothing.
The current state is not tested before either store.

### Vtable slots 5 and 6

`0x00DB11A0` compares the state with 4 and returns if equal. Otherwise it
stores 5 at `0x00DB11A9`. `0x00DB11C0` stores 4 with no test. Both ignore
their one stack argument and end in `ret 4`.

Each has exactly one reference in the image, a data pointer: `0x011290A8` and
`0x011290AC`, slots 5 and 6 of vtable `0x01129094`. No rel32 reference targets
either. Slots 0 through 4 of that vtable hold `0x00DB1C00`, `0x00DAE310`,
`0x00DAE340`, `0x00DB1C20` and `0x00776340`. In the base vtable at
`0x01128FFC`, slots 5 and 6 both hold `0x00776340`.

### State 3, on receive

`0x00DAE520` (thiscall, `ret 4`) calls `0x00DB1960` at `0x00DAE54B` and returns
AL=0 when that returns 0 (`0x00DAE552`). Otherwise it loads `[arg+8]`
(`0x00DAE579`), then that object's `+0x24` pointer (`0x00DAE580`), and tests
`word [esi+2]` against 2 at `0x00DAE587`. On equal it stores 3 at
`0x00DAE58E`. The current state is not tested. It returns AL=1 whenever an
item was dequeued.

It has two references. One is the call at `0x004E2168` in the pump
`0x004E20A0`, with `ecx = [[esi+0x234]+0x70]`. The other is a tail jump at
`0x004E0177` in the thunk `0x004E0170`, which has no reference itself.

The pump switches on the same word. It reads it at `0x004E2233`, subtracts 1,
and uses the byte table at `0x004E2654` and the jump table at `0x004E2644`.

| Header word `+2` | Target |
| --- | --- |
| 1 | `0x004E2251` |
| 2 | `0x004E22BF` |
| `0x0E`, `0x11` | `0x004E2311` |
| others | `0x004E237D` |

### The sink `0x00DAE010`

The sink is thiscall with two stack arguments, the record pointer and a
pointer to an 8-byte pair. All three epilogues end in `ret 8` (`0x00DAE0F3`,
`0x00DAE1A8`, `0x00DAE1D0`). The result is in AL only. The upper bytes of EAX
are not normalised.

The state is loaded at `0x00DAE038` with `ebx` as `this`.

| State | Branch | Result |
| --- | --- | --- |
| `<= 0`, signed | `test`/`jle` at `0x00DAE03E`/`0x00DAE040` | reject exit `0x00DAE1BC` |
| 1 or 2 | `cmp eax,2`/`jle` at `0x00DAE046`/`0x00DAE049` to `0x00DAE0FF` | `cmp dword [esi],2`/`jne` at `0x00DAE103`/`0x00DAE106` rejects every record whose first dword is not 2 |
| 3 | falls through `cmp eax,3`/`jne` at `0x00DAE04F`/`0x00DAE052` to `0x00DAE058` | every record is built and submitted |
| `> 3` | `jne` at `0x00DAE052` | reject exit `0x00DAE1BC` |

In state 3 the first dword is read at `0x00DAE072` and passed on. It is never
compared.

The state 1 and 2 path pushes 0, the record size `[esi+4]` and the record
first dword `[esi]` (`0x00DAE120..0x00DAE123`) and calls the three-argument
builder `0x00DC1CF0` at `0x00DAE128`. It acquires a buffer through
`0x00DAF850` (`0x00DAE13C`), copies the body (`0x00DAE163`), submits through
`0x00DB06A0` (`0x00DAE174`) and stores state 2 at `0x00DAE17D`. The submit
result is not tested. It returns AL=1 (`0x00DAE194`). The size is not checked
on this path.

The state 3 path calls the four-argument builder `0x00DC1C60` at `0x00DAE07D`
with the record's first dword, its size, the caller's pair pointer and 0. It
acquires at `0x00DAE091`, copies at `0x00DAE0B8`, submits at `0x00DAE0C9` and
returns AL=1 (`0x00DAE0DF`). It never writes the state.

The reject exit is also reached when `0x004E4C10` returns null
(`0x00DAE061`, `0x00DAE115`) and when `0x00DAF850` returns 0 (`0x00DAE098`,
`0x00DAE143`). The second case goes through `0x00DAE0F6` or `0x00DAE1AB` and
the builder destructor call at `0x00DAE1B7`.

### The reject exit stores nothing

The three gate branches into `0x00DAE1BC` (`0x00DAE040`, `0x00DAE052`,
`0x00DAE106`) have no call and no store between the state load at
`0x00DAE038` and the branch. `0x00DAE1BC..0x00DAE1D0` clears AL, restores
`fs:[0]`, pops registers and returns.

The only copies of record bytes in the sink are the two `0x009D4600` calls at
`0x00DAE0B8` and `0x00DAE163`. Both run after `0x00DAF850` returned nonzero.

Side effects of `0x00DAF850` when it returns 0 were not read.

### The common forwarder `0x004E0240`

`0x004E0240` loads `[ecx+0x234]` (`0x004E0240`, test at `0x004E0249`) and then
that object's `+0x70` (`0x004E024D`, test at `0x004E0250`). Either null
returns AL=0 (`0x004E0279`). Otherwise it stores stack argument 2 and stack
argument 3 as a local pair (`0x004E025C`, `0x004E0262`), pushes the pair
address (`0x004E026A`) and stack argument 1 unchanged as the record
(`0x004E026B`), and calls the sink at `0x004E026E` with ECX set to the `+0x70`
manager. It returns the sink's AL unchanged with `ret 0xC` (`0x004E0276`).

In the sink the pair is used only on the state 3 path, as the third argument
of `0x00DC1C60` (`0x00DAE06B..0x00DAE07D`).

The forwarders `0x004E0240`, `0x004E0190`, `0x004D6CF0`, `0x004D6D10`,
`0x004D6D30`, `0x004D6D50` and `0x004B6340` contain no store other than the
local pair. Each returns the sink's AL or AL=0.

### Builders and submit are private to two functions

| Function | References in the image |
| --- | --- |
| builder `0x00DC1CF0` | calls at `0x00DAE128`, `0x00DAE267` |
| builder `0x00DC1C60` | call at `0x00DAE07D` |
| acquire `0x00DAF850` | calls at `0x00DAE091`, `0x00DAE13C`, `0x00DAE27B` |
| submit `0x00DB06A0` | calls at `0x00DAE0C9`, `0x00DAE174`, `0x00DAE2A2` |

All of them are inside the sink and `0x00DAE1E0`. Indirect calls are not
covered by the scan.

### Producers of a value-2 record

Two were found.

`0x004E3910` writes dword 2 at record `+0` (`0x004E391D`) and `0x28` at `+4`
(`0x004E3923`). Its only caller is `0x004E3340`, in the case of `0x004E30A0`
selected by jump table `0x004E33E8` index 4 (target `0x004E32FD`). That case
first calls the pump `0x004E20A0` (`0x004E3304`), requires `0x004E11F0`
nonzero when `[esi+0x238]` is set (`0x004E3309..0x004E3320`) and requires
`[esi+0x234]` nonzero (`0x004E3322`). The record goes to `0x004DD660`, a
single jump to `0x004E0240`, at `0x004E3348`. The result is tested at
`0x004E334D`. On nonzero AL the case stores 5 at `[esi+0x250]` (`0x004E3351`).
On zero AL it changes nothing.

`0x00DAE1E0` returns AL=0 unless the state is 1 (`0x00DAE208..0x00DAE211`,
`ret 4`). It then needs a nonzero key (`0x00DAE228`) and nonzero results from
`0x004E4B40` (`0x00DAE243`) and `0x004E4BA0` (`0x00DAE257`). It builds through
`0x00DC1CF0` with (2, `0x28`, 0) at `0x00DAE25D..0x00DAE267`, acquires at
`0x00DAE27B` and takes the body pointer from `0x00DC1490` at `0x00DAE288`.
`0x00DC1490` returns header `+0x10` only when the header word at `+2` is 2.
It writes dword `0x3C6B` at body `+0` (`0x00DAE298`) and byte 0 at body `+4`
(`0x00DAE29E`), submits at `0x00DAE2A2`, logs with the string at `0x01128A84`
("Send Packet : ") and stores state 2 at `0x00DAE2D3`. It returns AL set by
`sete` at `0x00DAE2F7`, true when the state is 2. Its stack argument is not
read.

The only reference to `0x00DAE1E0` is the call at `0x00DAE4AC` in the tick.
That call is reached only when the state is 1 (`0x00DAE487`, `0x00DAE48A`) and
the byte at `+0x90` is nonzero (`0x00DAE48C`, `0x00DAE492`).

### The byte at `+0x90`

In the manager's code the only store to byte `+0x90` is `0x00DAE631` in the
constructor, which writes 0. The only other access there is the read at
`0x00DAE48C`. A decode of every `disp32 0x90` byte store in `.text` (opcodes
`88 /r` and `C6 /0`) finds no other store in `0x00DAD000..0x00DB2000`.

The nearest stores elsewhere are `0x00DB4571`, in another constructor that
also initialises its own `+0x8C` at `0x00DB456B`, and `0x004D78D5` in
`0x004D7890`. The object written at `0x004D78D5` is obtained by its callers
through `0x004D9970` or `0x004D72F0` (`0x0075C3C9`, `0x0075CE13`), not through
the `[x+0x234]+0x70` path that reaches the manager.

### Direct sink call sites and their records

The reference scan finds six calls to the sink: `0x004E01B2`, `0x004E026E`,
`0x004E02EC`, `0x004E048B`, `0x004E230A` and `0x004E235E`. The first two
forward a caller's record. The other four build their own.

| Call | First dword | Size | Pair | Context |
| --- | ---: | ---: | --- | --- |
| `0x004E02EC` | 6 (`0x004E02BB`) | `0x18` (`0x004E02C3`) | {0, 0} | function `0x004E0290` |
| `0x004E048B` | 3 (`0x004E042F`) | `0x230` (`0x004E043A`) | {0, 0} | copies a `0x200`-byte block (`0x004E0455..0x004E0468`), keeps the result in BL (`0x004E0490`) |
| `0x004E230A` | 6 (`0x004E22D1`) | `0x18` (`0x004E22D9`) | {0, 0} | pump case for received header word 2 |
| `0x004E235E` | 4 (`0x004E2319`, `0x004E2325`) | `0x18` (`0x004E232C`) | {4, 0} | pump case for received header words `0x0E` and `0x11`, after byte `[esi+0x3B0]` is set (`0x004E231E`) and before the tick call at `0x004E2374` |

The pair values in the pump come from `ebx`, zeroed at `0x004E2226`.

None of these first dwords is 2. The send at `0x004E230A` runs in the same
pump pass as, and after, the `0x00DAE520` call at `0x004E2168` that stores
state 3 for header word 2.

The pump also builds a (1, `0x28`) record at `0x004E24CD`/`0x004E24D5` and
sends it at `0x004E24E7` through `0x004DD660`.

### A caller that discards the result

`0x004C7150` (thiscall, `ret 8`) calls `0x004C45B0` on `this+0x2110` with its
second stack argument (`0x004C7157..0x004C715E`) and returns AL=0 if that
returns 0 (`0x004C7165`). Otherwise it calls `0x004D7460` (`0x004C7172`). If
that returns nonzero it calls `0x004E0240` at `0x004C7181` with the record,
the record's first dword and 0. The result is not read. `mov al,1` at
`0x004C7188` is returned whether the send was accepted, rejected or skipped.
Its callers are `0x004C7393`, `0x004C7456` and `0x004C751A`.

### Functions with no reference

The two scans find zero references to these.

| Function | Body |
| --- | --- |
| `0x004B6340` | `ecx = [ecx+8]`, calls `0x004D7460`, tail jump to `0x004E0240` at `0x004B634E` when nonzero, else AL=0 |
| `0x004D6D50` | `ecx = [ecx+0x174EC]`, jump to `0x004E0240` at `0x004D6D5A` when nonzero, else AL=0. Same instruction sequence as `0x004D6CF0`, `0x004D6D10` and `0x004D6D30` |
| `0x004E0190` | `ecx = [ecx+0x70]`, AL=0 when null, else stores stack arguments 2 and 3 as a pair (`0x004E01A2`, `0x004E01A8`) and calls the sink at `0x004E01B2`, `ret 0xC` |
| `0x0075BD40` | `ecx = [ecx]`, pushes 0, 0 and its second stack argument, calls `0x004D6D30` at `0x0075BD4B` |
| `0x0075BD60` | `ecx = [ecx]`, pushes 0, 0 and its first stack argument, calls `0x004D6D10` at `0x0075BD6B` |
| `0x00DADF10` | `mov eax,[esp+4]`, `mov [ecx+0x8C],eax` at `0x00DADF14`, `ret 4` |

The same scans find zero references to `0x004E0170`, `0x004E01D0` and
`0x004E0150`. None of the first five bodies holds an opcode immediate. Each
forwards a record supplied by its caller. `0x00DADF10` is not a slot of vtable
`0x01129094`.

As a check of the method, the same scans find the six sink calls above, 34
references to `0x004E0240`, 12 calls to `0x004D6D10`, 15 to `0x004D6D30`, 2 to
`0x004D6CF0` and the two vtable pointers to `0x00DB11A0` and `0x00DB11C0`. Two
of the references to `0x004E0240` and one each to `0x004D6D10` and
`0x004D6D30` come from the unreferenced functions themselves. The scans do not
cover rel8 jumps or targets computed at run time.

## Interpretation

Each item here is INFERRED from the observations above.

- State 1 means the key at `+0x88` is set and resolves to a live connection
  object. State 2 means a value-2 record has been submitted. State 3 means the
  reply has arrived.
- The down message whose header word at `+2` is 2 is the only event found
  that moves the state to 3. It acts as the reply that opens the gate. The pump
  selects its [receive cases](zone-tick-cases.md) on the same word, so this is
  clientbound opcode `0x0002`.
- While the state is 1 or 2 the only record that can be submitted through
  this manager is one whose first dword is 2. In states 0, 4 and 5 nothing is
  submitted. This follows from the builder and submit references all sitting
  behind the state test.
- The size `0x28` is a property of the two producers found. The gate does not
  enforce it.
- A record rejected by the gate is lost at this layer. Neither the sink nor
  the listed forwarders queue or replay it. Retry is the caller's job on AL=0.
  Callers above the forwarders were not enumerated.
- The send at `0x004E3348` is the session-begin request. Its caller advances
  its own step only on success, so the request is offered again on each pass
  through that case until the sink accepts it.
- No nonzero writer of the manager's byte `+0x90` was found, and the object
  written at `0x004D78D5` is a different class. The call to `0x00DAE1E0` in
  the tick is then statically unreachable, and the live producer is the
  `0x004E3348` send.
- States 4 and 5 are outcomes reported by the connection manager while no
  live connection resolves. Both close the gate.
  [Zone link keepalive and failure](zone-link-keepalive.md#how-the-two-rows-arise)
  holds the reading of those two states.
- The (6, `0x18`) record sent at `0x004E230A` passes the gate because the
  state is already 3 in that pump pass. The records sent at `0x004E02EC`,
  `0x004E048B`, `0x004E235E` and `0x004E24E7`, and all other traffic through
  `0x004E0240`, are rejected with AL=0 until state 3.
- A gate rejection on the `0x004C7150` route is silent to its callers.
  Whatever `0x004C45B0` committed is not rolled back.
- `0x004B6340`, `0x004D6D50`, `0x004E0190`, `0x0075BD40` and `0x0075BD60` are
  dead code as far as static references show. The value each would send is
  the first dword of whatever record a caller supplied, so it is not
  determinable statically.
- `0x00DADF10` is an unreferenced state setter of this manager. That rests
  only on its position before the class's code and the shared `+0x8C` offset.
- The other `+0x8C` stores listed under the writers table belong to sibling
  manager classes.

## Consequences for a server or client implementation

These follow from the observations and inferences above.

For a server:

- The first game message a client can send on the zone link is serverbound
  `0x0002`. A server cannot wait for any other serverbound opcode before it
  replies.
- Clientbound `0x0002` is what opens the client's send path. Until it is
  received the client submits no other game message. The (6, `0x18`) record,
  serverbound `0x0006`, is built in the same pump pass that handles the reply,
  so it is the first message that can follow.
- The gate does not resend. The caller at `0x004E3348` retries only while the
  sink rejects. Once the record is submitted the state is 2 and that caller's
  step has moved on. No resend of serverbound `0x0002` after a submitted one
  was found in the code read here.
- Requests issued by the client before state 3 are dropped inside the client
  and are not sent later by this layer. A server should not expect a backlog
  after it sends the reply.
- The gate itself does not validate the size of the value-2 record.

For a client implementation:

- Keep one state word with the transitions in the writers table. Admit only
  value 2 in states 1 and 2, everything in state 3, nothing otherwise.
- Return a boolean from the send entry and store nothing on rejection.
- Set state 2 after submitting the value-2 record without testing the submit
  result.
- Set state 3 on receipt of a down message with header word 2, with no test
  of the current state.
- Advance the session-begin step only when the send returns true.

## Unknowns and limits

- The meaning of the connection manager's `+0x80` values 3 and 4 was not read
  here.
- The virtual call sites of slots 5 and 6 were not traced here. The
  [keepalive page](zone-link-keepalive.md#how-the-two-rows-arise) lists call
  sites for slot 5 and reports none for slot 6.
- A computed-pointer or bulk write to the manager's byte `+0x90` or state word
  is not excluded.
- Other callers of `0x004E0240` were not all read. Whether any of them builds
  a record with first dword 2 is open.
- The meaning of the 8-byte pair passed to `0x00DC1C60` is open.
- The owning class of `0x00DADF10` is open.
- Indirect calls to the builders, the acquire function or the submit function
  are not covered.
- The body of `0x004C45B0` and the internals of `0x00DC1CF0` were not read.
- All of this is static. Timing, ordering on the wire and server replies were
  not observed.
