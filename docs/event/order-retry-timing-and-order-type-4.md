# Order receiver retry timing and order type 4

The retry pass of the [order receiver queue](order-receiver-retry-queue.md)
has no clock of its own. It runs inside the Rapture update on the startup
thread, and that update ends in a limiter that sleeps toward 30 calls per
second. A queued receiver carries no attempt count and no age, so a front that
never becomes admissible stays until a reset or a teardown destroys the whole
queue. Condition kind 4 and its server-order type 54 are table slots that no
block class, no per-kind entry and no receive arm of this build fills.

This page closes the cells that the retry queue page marks NOT TRACED and the
kind 4 row of [Server-order event type values](server-order-type-values.md).
It does not restate the submitter, the queue identity or the pass body.

## Input and method

Retail Windows 1.23b `ffxivgame.exe`, PE32 x86, 15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. All addresses are VAs.

`llvm-objdump -d -M intel` disassembled every cited range. A Python read of
the file through the PE section table supplied byte cells, jump tables, the
import directory, two C++ unwind maps and three scans: one for the four
little-endian bytes of an address in every section, one for `rel32` calls and
jumps to a target in `.text`, and one for a `push imm32` of a handler stub.
None of the scans sees an address computed at run time or a call through a
register. Class names come from `config/ffxivgame.rtti.json` and
`config/ffxivgame.vtable_slots.jsonl` by vtable VA. zword supplied one cross
reference listing, which the address scan repeats. No client ran.

Tiers: STATIC is read from instructions or data at a cited address. INFERRED
is a join or a result that the bytes do not state. UNPROVED is a claim whose
evidence is a bounded scan or an absence.

## Verdict

| Claim | Tier |
| --- | --- |
| The pass body `0x005836D0` calls no time import and keeps no counter that survives the call. Its only count limit is `0x20` finished receivers per call | STATIC |
| One pass can run per Rapture update `0x004B3C50`, through `0x004DAA10 -> 0x004DA680 -> 0x00578970` | STATIC |
| `0x004B3C50` ends by calling the limiter `0x00CC6D00` with the literal rate `0x1E` on the `Sqex::CDev::CDevTimer` at interface `+0x33C` | STATIC |
| The limiter divides `0xF4240` by the rate, giving 33333 microseconds, subtracts the time since the update began and passes the rounded remainder in milliseconds to `Sleep` | STATIC |
| The clock is `QueryPerformanceCounter` scaled to microseconds by `0x004B3FC0` | STATIC |
| Passes are therefore at least about 33 ms apart and have no upper bound | INFERRED |
| The pass does not run while container byte `+0x504` or `+0x54B` is set, while the script error predicate is true, or while configuration value (2, 8) is 4, 5 or 6 | STATIC |
| No retry limit exists. Neither the pass, the dispatcher nor the append writes an attempt count or a time into a receiver or the queue | STATIC for the bodies read |
| A front that is never admitted is destroyed only with the whole queue, by `0x00578230` or `0x00578090` | STATIC for the paths found, UNPROVED as a closed set |
| Those two routines are called from the reset `0x004DAF00`, the s2c `0x0004` arm, the teardown `0x004D9BC0`, the container destructor `0x004DBAF0` and two unwind funclets registered by the container destructor and constructor | STATIC |
| The reset is the path of the s2c `0x000E` and `0x0011` arms and the error dialog Button handler, and the teardown is called from the Rapture cleanup slot, the container destructor and `0x004DBE10` | STATIC for the calls, arm identities from the linked pages |
| No instruction of the image names any of the five marker cells as a store destination and no section holds a pointer to one | STATIC for the scan, UNPROVED for computed addresses |
| The cell `0x012C3F83` (type 54) has one reference in the image, the read at `0x0078DE8C`. The kind cell `0x012C3F7D` (kind 4) has one, the read at `0x0078DF1F` | STATIC |
| Slots 5 and 6 of the ten `Client::Event` block vtables return and compare the kind cells for 0, 1, 2, 3 and 5. None uses the kind 4 cell | STATIC |
| No producer of kind 4 or type 54 exists in this build | UNPROVED, a kind byte written from a register or copied from the wire is not excluded |
| An s2c EndEvent of type 54 with selector 2 or 3 changes nothing when the pending block is one of those ten classes, because none answers kind 4 | STATIC for the calls, INFERRED for the result |
| A kick whose kind byte is 4 calls no lookup and no builder when its owner is ready. When it is not, it calls the `0x012D` builder `0x0075E3A0`, whose mapper gives type 79 for kind 4 | STATIC |

## Time source of the pass

STATIC. The pass `0x005836D0` takes one stack argument and forwards it
unread to the dispatcher `0x00794250` at `0x0058375D..0x00583770`. The
dispatcher forwards it to receiver slot 2 and slot 3 (`0x0079425D`,
`0x00794276`). The pass body `0x005836D0..0x0058393C` contains no call to a
time import and no read of a time field. The counter it compares with `0x20`
at `0x0058386E` is the stack local `[ESP+0x18]`, zeroed at `0x0058371A`.

STATIC. The call chain is recorded in
[Thread of the Lua frame tick](../script/number-conversion-semantics.md#thread-of-the-lua-frame-tick)
and [Selected update sampling and event order](../input/sqwt-rapture-mouse-device.md#selected-update-sampling-and-event-order):
the entry loop calls `0x004014B0`, which calls the Rapture interface slot 1
`0x004B3C50` when no window message is pending or on the eighth consecutive
call. `0x004B3C50` calls `0x004DAA10` at `0x004B3DD4`. That body has no return
instruction of its own and ends in the tail jump `0x004DAB41` to `0x004DA680`.
The scans find one caller each for `0x004DAA10`, `0x00578970` and
`0x005836D0`.

No row of the [frame task phase table](../script/frame-task-phase-table.md)
is on this path. The pass is not a registered frame task.

## The limiter

Let S be the interface receiver of `0x004B3C50` and T the object at S
`+0x33C`. The Rapture constructor builds T through `0x00CC6CD0` at
`0x004B3C0A..0x004B3C10`, which installs vtable `0x0110DD74`. The RTTI catalog
names that table `Sqex::CDev::CDevTimer`. The constructor addresses T as
`[ESI+0x340]` because its ESI is S minus 4: it stores the interface vtable
`0x00F8CC1C` at `[ESI+4]` (`0x004B3B9C`).

STATIC, in the order of one update call:

1. `0x004B3CA6` calls the clock `0x004B3FC0` and stores the 64-bit result at
   T `+0x08` and `+0x0C` (`0x004B3CAB`, `0x004B3CAE`).
2. The input copies, the MainModule input call `0x004B3DCC` and the container
   step `0x004B3DD4` run.
3. `0x004B3E39` pushes `0x1E` and `0x004B3E3D` calls `0x00CC6D00` with ECX T.
   The scan finds no other caller of `0x00CC6D00`.

STATIC. The clock `0x004B3FC0` calls the import at `0x00F3E158`, which the
import directory names `KERNEL32.dll!QueryPerformanceCounter`. It multiplies
the counter by `0xF4240` through `0x009D5840` and divides through
`0x009D5880` by the 64-bit value that `0x004B3F20` caches at `0x0132EF98`
(`0x004B3FCC..0x004B3FFF`). `0x004B3F20` fills that cell once from the import
at `0x00F3E15C`, `KERNEL32.dll!QueryPerformanceFrequency`
(`0x004B3F63..0x004B3F7B`). A failed counter call yields zero.

STATIC. `0x00CC6D00`:

| Site | Step |
| --- | --- |
| `0x00CC6D08..0x00CC6D15` | Reads the clock, sets `elapsed` to the low dword minus the dword at T `+0x08`, then stores the new time at T `+0x08` and `+0x0C` |
| `0x00CC6D1A..0x00CC6D25` | `period = 0xF4240 / rate`, unsigned. For `0x1E` the quotient is 33333 |
| `0x00CC6D27..0x00CC6D29` | Skips the wait when `period <= elapsed` |
| `0x00CC6D2B..0x00CC6D3D` | `ms = (period - elapsed + 0x1F4) / 1000`, by multiplying with `0x10624DD3` and shifting the high dword right by 6 |
| `0x00CC6D40..0x00CC6D55` | `ms >= 1`: calls the import at `0x00F3E1C8`, `KERNEL32.dll!Sleep`, with `ms` and adds `ms * 0x3E8` to the 64-bit sum at T `+0x20` |
| `0x00CC6D5A..0x00CC6D5C` | `ms == 0`: calls `Sleep(1)` |
| `0x00CC6D63..0x00CC6D73` | Adds `elapsed` to the sum and 1 to the 64-bit count at T `+0x18` |
| `0x00CC6D76..0x00CC6DEE` | When the sum reaches `0xF4240`, stores count times the double at `0x00F909C8` (1000000.0) divided by the sum as a float at T `+0x10` and zeroes the count and the sum |

The dword at T `+0x08` that step 1 of the limiter reads is the one the update
stored at `0x004B3CAB`, so `elapsed` is the duration of that update call up to
the limiter. Time spent in the window message branch of `0x004014B0` between
two updates is not measured.

INFERRED. Two consecutive passes are separated by the update's own duration
or by about 33 ms, whichever is longer, plus the time of at most seven
dispatched window messages. The rate is the literal `0x1E`, not the
`draw_frame_rate` value that the
[scene frame-rate setting](../resource/scene-frame-rate-setting.md) applies
on the scene thread. With `0x20` finished receivers per pass, the queue
drains at no more than 32 receivers per pass. The actual `Sleep` resolution is
a property of the host and was not measured.

## Gates that skip a pass

STATIC. Each gate below skips the pass for that update call and leaves the
queue untouched.

| Gate | Site | Recorded in |
| --- | --- | --- |
| Container byte `+0x504` nonzero | `0x004DA6A9` | [Gate in the step](../net/rapture-walk-gate-state.md#gate-in-the-step) |
| Container byte `+0x54B` nonzero | `0x004DA715` | same |
| `0x00575740` on container `+0x510` nonzero | `0x004DA728` | same |
| `0x00443E40(2, 8, 0)` on the object at container `+0x4F4` returns 4, 5 or 6. The body stores 1 at `[ESP+0x17]` (`0x004DA735..0x004DA74E`) and the test at `0x004DA93B` then jumps over the call `0x004DA948` | `0x004DA93B..0x004DA940` | [Text command parser core](../input/text-command-parser.md#sheet-provider) for the same value at the sheet load. [In-game patch version check](../net/ingame-patch-version-check.md) names the value `gamemode` |
| Byte `+0x3B` of the route state, the same byte as container `+0x54B` | `0x00578996` | [Byte +0x54B](../net/rapture-walk-gate-state.md#byte-0x54b) |
| `0x00CC9890` on the engine nonzero | `0x005789A2..0x005789A9` | [Predicate 0x00575740](../net/rapture-walk-gate-state.md#predicate-0x00575740) |

## Retry limit and the order that never runs

STATIC. A queue element is one receiver pointer. The refusal branch of the
pass at `0x0058377F` jumps to `0x00583881` with no store. The dispatcher's
refusal arm `0x0079428C..0x0079429A` writes only the caller's result byte. The
append `0x007238B0` and the queue header built by `0x00581E30` hold a block
map, a start index and a count. None of these bodies writes a time, an attempt
count or an expiry.

STATIC. The address scan gives every direct reference to the marker cells.
The two bytes ahead of each reference are an opcode and a ModRM byte.

| Cell | References | Instruction forms |
| --- | --- | --- |
| `0x012C3120` | 9 | `cmp r8, m8` and `mov r8, m8` |
| `0x012C3121` | 3 | `cmp al, m8` at `0x005834F5` and `0x00583785`, `mov cl, m8` at `0x00774018` |
| `0x012C41AF` | 17 | `cmp al, m8`, `mov r8, m8` and one `mov al, moffs8` at `0x0089E450` |
| `0x0134C560` | 7 | `mov r8, m8` and one `mov al, moffs8` at `0x0089E3A6` |
| `0x0134BB04` | 3 | `mov cl, m8` at `0x007741F1` and `0x0079427F`, `cmp dl, m8` at `0x007744B8` |

Every reference is a load or a compare, and no section other than `.text`
contains any of the five addresses. The values the retry queue page lists
are therefore the values every direct reader sees. The `0x012C3121` result
that takes the set-aside branch of the pass is loaded for return only at
`0x00774018`, inside the sibling dispatcher `0x00773F10` that the other
consumer `0x00583440` uses.

STATIC. The whole-queue destroyers and what reaches them:

| Destroyer call | Containing routine | Reached from |
| --- | --- | --- |
| `0x004DB0B5`, `0x00578230` | Reset `0x004DAF00` | The s2c `0x000E` and `0x0011` arms and the error dialog Button handler. See [Reset 0x004DAF00](../net/logout-and-title-return.md#reset-0x004daf00) and [zone link loss](../net/zone-link-loss-error.md#button-handler-and-the-screen-after-it) |
| `0x004DCE82`, `0x00578230` | The s2c `0x0004` arm, first record | [Clientbound 0x0004](../net/session-control-opcodes.md#clientbound-0x0004) |
| `0x004D9C4E`, `0x00578230` | Container teardown `0x004D9BC0` | Three calls. `0x004DA626` in `0x004DA620`, whose one caller `0x004B38BB` is in the Rapture cleanup slot `0x004B3830` (interface vtable cell `0x00F8CC24`). `0x004DBB5C` in the container destructor `0x004DBAF0`. `0x004DBE4E` in `0x004DBE10`, whose one caller is `0x004DEE73` |
| `0x004DBDA3`, `0x00578090` | Container destructor `0x004DBAF0` | Calls at `0x004DBF1A` and `0x004DEE53`, and two unwind jumps at `0x00E5DA45` and `0x00E5DC6C` |
| `0x00E5D8DD`, jump to `0x00578090` | Unwind funclet `0x00E5D8D4` | Entry of the unwind map `0x011B1C50` of the function record `0x011B1C2C`. The handler stub `0x00E5DA24` loads that record, and `0x004DBAF2` in the destructor `0x004DBAF0` pushes the stub |
| `0x00E5DB04`, jump to `0x00578090` | Unwind funclet `0x00E5DAFB` | Entry of the unwind map `0x011B1DC8` of the function record `0x011B1DA4`. The handler stub `0x00E5DC4B` loads it, and `0x004DBF42` in the container constructor `0x004DBF40` pushes the stub |

The container and its owner are identified in
[Vector owner](../net/low-opcode-pair-staging.md#vector-owner). The two
funclets add `0x510` to a frame-saved pointer before the jump
(`0x00E5D8D4..0x00E5D8D7`, `0x00E5DAFB..0x00E5DAFE`).

INFERRED. Each funclet runs only when an exception unwinds the destructor or
the constructor through that state, so neither is a normal play path.

INFERRED. An order whose receive step never admits it is never dropped on
its own. It stays at the front, each later order of the five receiver
families queues behind it, and the next event that removes it is one of the
rows above: a logout record, the `0x0004` pair, the error dialog or shutdown.
No row above is tied to a zone change or to the removal of one actor. For a
kick the refusal conditions and the two clearers of the staged target are in
[When the kick receive step refuses](order-receiver-retry-queue.md#when-the-kick-receive-step-refuses)
and [Clearers in the Lua-actor area](context-root-priming.md#clearers-in-the-lua-actor-area).

## Kind 4 and type 54

STATIC. The seventeen bytes at `0x012C3F7A..0x012C3F8A` are
`01 02 03 04 05`, `32 33 34 35 36 37` and `4B 4C 4D 4E 4F 50`. Three mappers
index them by jump table.

| Mapper | Callers found | Input | Kind 4 case |
| --- | --- | --- | --- |
| `0x0078DE50`, table `0x0078DEBC` | `0x0075E5C4` | kind 0..5 | `0x0078DE8C` loads `byte[0x012C3F83]`, value `0x36`, type 54 |
| `0x0078DEE0`, table `0x0078DF4C` | `0x008A064C`, `0x008A066C` | type 50..55 | `0x0078DF1F` loads `byte[0x012C3F7D]`, value 4 |
| `0x0078DF70`, table `0x0078DFDC` | `0x0075E46B` | kind 0..5 | `0x0078DFAC` loads `byte[0x012C3F89]`, value `0x4F`, type 79 |

STATIC. The address scan over every section finds one occurrence of
`0x012C3F83`, at `0x0078DE8E`, and one of `0x012C3F7D`, at `0x0078DF21`. Both
are the operand of a `mov cl, m8`. No scanned instruction stores to either
cell and no data word points at either. The neighbouring kind cells have
between 8 and 19 references each. The single `0x012C3F7D` reference is also
recorded in
[Wire type to condition](event-type-executor-classes.md#wire-type-to-condition).

### No block class for kind 4

STATIC. The catalog lists ten vtables under
`Application::Lua::Script::Client::Event` whose class name ends in `Block`.
Slot 5 returns the address of a kind cell and slot 6 compares the argument
byte with the same cell.

| Classes | Vtables | Slot 5 | Slot 6 | Cell | Image value |
| --- | --- | --- | --- | --- | --- |
| `CommandBlock`, `CommandNonBlock` | `0x01056CC4`, `0x01056CF8` | `0x00899120` | `0x00899130` | `0x0134C3FF` | zero fill |
| `TalkBlock`, `TalkNonBlock` | `0x01056F44`, `0x01056F78` | `0x00899800` | `0x00899810` | `0x012C3F7A` | 1 |
| `PushBlock`, `PushNonBlock` | `0x01056EDC`, `0x01056F10` | `0x008998B0` | `0x008998C0` | `0x012C3F7B` | 2 |
| `EmoteBlock`, `EmoteNonBlock` | `0x01056D60`, `0x01056D94` | `0x00899300` | `0x00899310` | `0x012C3F7C` | 3 |
| `NoticeBlock`, `NoticeNonBlock` | `0x01056E0C`, `0x01056E40` | `0x00899630` | `0x00899640` | `0x012C3F7E` | 5 |

The catalog holds no sixth `Block` or `NonBlock` pair in that namespace. The
"Not identified" cells of the kind 4 row in the type values page stand for a
class that this image does not contain.

STATIC. The per-kind entries at `0x006E1320`, `0x006E1340`, `0x006E1360` and
`0x006E1380` push the cells for kinds 1, 3, 2 and 5 and call `0x006E12A0`.
`0x006E1262` pushes the kind 0 cell for the same callee `0x00894520`. No
entry pushes `0x012C3F7D`.

### Where an outgoing type could come from

STATIC. The type 54 cell is read only in `0x0078DE50`, and the one routine
that calls `0x0078DE50` is `0x0075E510`. Its two callers pass the result of
slot 5 of an object as the kind pointer (`0x00895CD9..0x00895CF3`,
`0x008974D1..0x008974EB`). The type 79 cell is read only in `0x0078DF70`, and
the one routine that calls it is `0x0075E3A0`. Three of its six callers pass a
slot 5 result, directly at `0x00895AF9..0x00895B13` and through the copy
helper `0x00892550` at `0x00895C65` and `0x0089745A`. The other three are in
the kick apply routine `0x006EE680` and pass the kind pointer of the received
kick (`0x006EE748`, `0x006EE7E3`, `0x006EE969`). Both routines are `0x012D`
builders in [Callers and buffers](../net/lua-parameter-packers.md#callers-and-buffers).
A type byte of 54 or 79 written as an immediate was not searched for.

UNPROVED. With slot 5 of the ten block vtables limited to five cells, no
client-side path traced here builds kind 4. The class of the object whose
slot 5 those call sites use was not established here, and a kind byte produced
by a routine not read here is not excluded.

### What the client does when the wire supplies the value

STATIC. EndEvent. `0x008A13A0` reads the byte table `0x008A149C`, whose entry
for type 54 is `0x0A`, and jumps through `0x008A1464` to `0x008A144A`. That
case calls `0x008A10C0`, the routine the type 51 case calls. Selector 2
reaches `0x00893660` and selector 3 reaches `0x008937A0`, each with kind 4
from `0x0078DEE0`. `0x00893660` calls slot 6 of the pending block at
`0x0089369B..0x008936A1` and leaves through `0x0089377E` when it returns
false. `0x008937A0` calls slot 6 at `0x008937CA..0x008937CE` and returns at
`0x008937F2` when it returns false.

INFERRED. Every slot 6 in the table above compares with a cell whose image
value is not 4. For a pending block of one of those ten classes, an EndEvent
of type 54 therefore leaves the pending block as it is for every selector. The
class of the pending block was not established here.

STATIC. Kick. The compare order of `0x006EE680` and its last row, the jump
from `0x006EE8D3` to the epilogue `0x006EE98D` for a kind that matches no
cell, are recorded in
[Wire type to condition](event-type-executor-classes.md#wire-type-to-condition).
Kind 4 with a resolved owner whose byte `+0x5C` is set takes that row, so no
lookup runs and `0x00895D20` is not called. With an unresolved or unready
owner the body takes `0x006EE901` and calls `0x0075E3A0` at `0x006EE969` with
the received kind pointer as its third argument, and `0x0078DF70` maps kind 4
to type 79 at `0x0078DFAC`.

## Reproduction

```text
llvm-objdump -d -M intel --no-show-raw-insn --start-address=0x4B3C50 --stop-address=0x4B3E68 ffxivgame.exe
llvm-objdump -d -M intel --no-show-raw-insn --start-address=0xCC6CD0 --stop-address=0xCC6DFA ffxivgame.exe
llvm-objdump -d -M intel --no-show-raw-insn --start-address=0x4B3F20 --stop-address=0x4B400C ffxivgame.exe
llvm-objdump -d -M intel --no-show-raw-insn --start-address=0x5836D0 --stop-address=0x583940 ffxivgame.exe
llvm-objdump -d -M intel --no-show-raw-insn --start-address=0x78DE50 --stop-address=0x78DFF4 ffxivgame.exe
llvm-objdump -d -M intel --no-show-raw-insn --start-address=0x6EE680 --stop-address=0x6EE9A3 ffxivgame.exe
llvm-objdump -d -M intel --no-show-raw-insn --start-address=0x8A13A0 --stop-address=0x8A1464 ffxivgame.exe
```

Read the import names for `0x00F3E158` and `0x00F3E1C8` from the import
directory, the bytes at `0x012C3F7A` plus 17, the table words at `0x0078DEBC`,
`0x0078DF4C`, `0x0078DFDC` and `0x008A1464`, the byte table at `0x008A149C`
and the unwind maps at `0x011B1C50` and `0x011B1DC8`. Scan every section for
the little-endian address of each cell named above.

## Open

- The measured interval between two passes in a running client. The `Sleep`
  resolution, the update's own duration and the window message load are not
  static facts.
- Whether the update is ever entered by a path other than `0x004014B0`. The
  scans see `rel32` calls and one vtable cell only.
- A removal of one queued receiver by owner, by target or by age through a
  pointer chain other than the ones read. None was found.
- Which caller reaches `0x004DBE10` through `0x004DEE73` and `0x004DBAF0`
  through `0x004DBF1A` and `0x004DEE53`, beyond their place in destruction.
- A store to a marker cell or to the kind 4 and type 54 cells through a
  computed address.
- A source of a kind byte with value 4 outside the slot 5 and wire paths read
  here, and whether any retail capture carries kind 4, type 54 or type 79.
- The class of the object whose slot 5 feeds `0x0075E510` and `0x0075E3A0`,
  and the class of the pending block whose slot 6 `0x00893660` and
  `0x008937A0` call.
- A type byte of 54 or 79 written as an immediate instead of through the
  cells `0x012C3F83` and `0x012C3F89`.
- What the direct type arms of `0x008A13A0`, cases 0 to 5 at `0x008A09E0`,
  do with a raw type byte of 4.
- What a server does with a `0x012D` record of type 79, and whether the
  owner of such a kick can be unready in play.
- The role of the float rate at timer `+0x10` and its readers.
