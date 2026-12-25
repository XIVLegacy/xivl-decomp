# Lobby and chat slot-only opcodes

The executable is retail FINAL FANTASY XIV 1.23b `ffxivgame.exe`, 15996808
bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, PE32 image
base `0x00400000`. All addresses are VAs in that image.

The method was static analysis with the Ghidra 12.1.4 decompiler and
disassembly listing. Jump tables, vtables and reference scans were read from
the mapped PE and decoded with Capstone. Nothing here was checked in a running
client or against a capture.

## What this page covers

[Client opcode handling bounds](opcode-handling-bounds.md) lists five Down
opcodes that have a callback slot and no consumer: Lobby `0x0001` and
`0x01F4`, and Chat `0x0001`, `0x0064` and `0x0190`. This page follows each one
past its callback slot to the end of the receive path. It also bounds the Chat
Up accessor block at `0x00E40800..0x00E40960` and the Lobby accessor block at
`0x00DA42F0..0x00DA4490`.

Every "no reference" statement is a lower bound from static references. The
reference scan covers `E8` and `E9` rel32 targets in `.text` and raw 4-byte
values in every section. It does not see computed or register-loaded targets.

## Static evidence

### Lobby Down dispatcher

The dispatcher `0x00DA4160` loads the record pointer from `[[arg2+8]+0x24]` and
the opcode with `movzx esi, word [eax+2]` at `0x00DA416B`.

| Opcode | Path | Call |
|---|---|---|
| `0x01F4` | `cmp esi,0x1F4` at `0x00DA416F`, `je` at `0x00DA417B` to `0x00DA426D` | `[vtable+0x30]`, slot 12, loaded at `0x00DA4273` |
| `0x0001` | `sub esi,1` at `0x00DA4181`, byte table `0x00DA42CC` entry 0 is `0`, dword table `0x00DA42A0` entry 0 is `0x00DA419B` | `[vtable+0x08]`, slot 2, loaded at `0x00DA41A1` |

Both arms push the record address plus `0x10`, then the two dispatcher
arguments. The 23-byte table is `00 01`, nine bytes of `0A`, `02 03 04 05 06`,
four bytes of `0A`, `07 08 09`. Index 10 of the dword table is the default
`0x00DA429B`.

The type descriptor at `0x0131A0C8`, named `LobbyProtoDownCallbackInterface` in
the RTTI data, has two raw references, at `0x011A13C8` and `0x011A13EC`. Two
vtables carry it: the interface table `0x01127784` and the
`LobbyProtoDownDummyCallback` table `0x01128468`, 14 slots each. Both hold
`0x00DA4160` in slot 1 and `0x00DA2CE0..0x00DA2D90` at stride `0x10` in slots 2
through 13. Slot 2 (`0x00DA2CE0`) and slot 12 (`0x00DA2D80`) are the three bytes
`C2 0C 00`, `ret 0xC`. Only slot 0 differs (`0x00DA44B0` and `0x00DAB4C0`).

The dispatcher has one direct reference, the call at `0x00DAB241` in
`0x00DAB1F0`. Its two raw pointers are the slot 1 cells `0x01127788` and
`0x0112846C`. At the call, ECX is a stack object built by `0x00DA4150`
(`0x00DAB225`) whose vtable is then overwritten with `0x01128468` at
`0x00DAB22A`. Table `0x01128468` is referenced only at `0x00DAB22E`, and table
`0x01127784` only at `0x00DA4154`.

`0x00DAB1F0` is referenced by the calls at `0x004E2BC2` and `0x00DA69F1` and by
the jump at `0x004DF40A`. The thunk `0x004DF400` that holds that jump has no
static reference. After the call at `0x004E2BC2` the only opcode test is
`cmp word [edi+2],0x1F5` at `0x004E2BDE`.

### Lobby reply handler on a map miss

The reply handler reads the opcode with `movzx edx, word [edi+2]` at
`0x00DA6A71` and searches the map at `[this+0x1B4]` through `0x00A44B00` at
`0x00DA6A8F`.

The map keys come from `0x00DA9230`. It presets an output dword to `0x1F6`
(`0x00DA924E`, `0x00DA9256`), calls slot 0 of the operation, and skips the
insertion when the dword still equals `0x1F6` (`0x00DA9264`). The immediate
stores through a register pointer in the four slot 0 bodies are these.

| Slot 0 body | Value | Store sites |
|---|---|---|
| `0x00DA9880` | `0x0C` | `0x00DA9A5C`, `0x00DA9BF6` |
| `0x00DA9880` | `0x1F5` | `0x00DA9CCC`, `0x00DA9E2C` |
| `0x00DAA070` | `0x0D` | `0x00DAA136` |
| `0x00DAA190` | `0x10` | `0x00DAA2C9` |
| `0x00DAA190` | `0x0E` | `0x00DAA48F`, `0x00DAA6EC` |
| `0x00DAA740` | `0x0F` | `0x00DAA80E` |

Neither `0x0001` nor `0x01F4` is stored. Only `mov dword [reg], imm` stores
were enumerated, so the key set is a lower bound.

On a miss, the code at `0x00DA6B54` walks the map nodes and calls
`0x00DAD8F0(opcode, record)` at `0x00DA6C65` on the operation at `[node+0x10]`.
That call is the only reference to `0x00DAD8F0`.

| Step in `0x00DAD8F0` | Locator |
|---|---|
| Returns 0 unless `[op+0x10]` equals 2 | `0x00DAD8F3` |
| Opcode 2 calls operation vtable `+8` | `sub eax,2` at `0x00DAD902`, `je` at `0x00DAD909`, call at `0x00DAD92A` |
| Any other opcode calls operation vtable `+4` | `0x00DAD90B`, call at `0x00DAD90E` |
| A nonzero AL from the virtual returns 0 | `0x00DAD912`, `0x00DAD92E` |
| A zero AL on the `+4` path changes state 2 to 3, leaves other states, and returns 1 | `0x00DAD914..0x00DAD924` |
| A zero AL on the `+8` path changes state 2 or 4 to 3 and returns 1 | `0x00DAD930..0x00DAD944` |

When `0x00DAD8F0` returns 0 the loop advances to the next node
(`0x00DA6C6C..0x00DA6C7F`). When it returns 1 the loop stops. Unless
`[op+0x10]` equals 2 at `0x00DA6C95`, the handler then logs the string at
`0x01127D68`, which reads `Remove Reply Handler [Notice/Abort]`, and erases
the node through `0x00927440` at `0x00DA6CD0`.

The four vtable `+4` bodies read `word [rec+2]` and no other record byte before
they branch. For `0x0001` and `0x01F4` each takes a default arm that writes 4
to `[op+0x10]` and returns AL 0.

| Body | Opcode tests | Default arm |
|---|---|---|
| `0x00DA9EC0` | `cmp eax,0xC` at `0x00DA9ECB`, `cmp eax,0x1F5` at `0x00DA9ED7` | `0x00DA9EDE..0x00DA9EEB`, store at `0x00DA9EE0` |
| `0x00DAA9F0` | `add ecx,-0xD`, `cmp ecx,0xA` at `0x00DAA9FF`, byte table `0x00DAAC18` | `0x00DAABF2`, store at `0x00DAABF3` |
| `0x00DAAC30` | `sub ecx,0xE`, `sub ecx,2`, `sub ecx,7` | `0x00DAAC54` |
| `0x00DAA950` | `cmp word [eax+2],0xF` at `0x00DAA954` | `0x00DAA95E` |

### Lobby Down 0x0002

The vtable `+8` body is `0x00DAD7B0`. Its field reads are documented on
[Lobby reply errors and the name confirmation screen](lobby-reply-error-classification.md).
The route into it is the opcode 2 branch of `0x00DAD8F0` shown above. The
payload address is formed by `lea esi,[eax+0x10]` at `0x00DAD7F1`, and the
dword at payload `+0` is compared with `[op+0xC]` at `0x00DAD7F8`. On a match
the body reads the dwords at payload `+8` (`0x00DAD824`) and `+0xC`
(`0x00DAD82C`) and the word at `+0x10` (`0x00DAD872`), calls slot 2 of the
object at `[op+0x34]` (`0x00DAD887..0x00DAD894`) and writes state 4. A mismatch
returns 1 and the loop moves to the next operation.

Raw pointers to `0x00DAD7B0` sit at `0x01127FAC`, `0x01127FC4`, `0x01127FDC`,
`0x01127FF4` and `0x01128A68`. The first four are slot 2 of the operation
tables named on the page linked above. The table that holds `0x01128A68` was
not identified.

### Lobby accessor block

The block `0x00DA42F0..0x00DA4490` holds 14 functions at stride `0x20`. Each
loads `[ecx+0xC]`, then `[+0x24]`, compares `word [rec+2]` with an immediate at
function `+0x0E`, and returns the record address plus `0x10` on a match.

| Function | Immediate | Direct callers |
|---|---|---|
| `0x00DA42F0` | `0x0001` | none |
| `0x00DA4310` | `0x0002` | none |
| `0x00DA4330` | `0x0005` | `0x00DA992B` |
| `0x00DA4350` | `0x0006` | `0x00DA9AB8` |
| `0x00DA4370` | `0x0003` | `0x00DAA0CB` |
| `0x00DA4390` | `0x0004` | `0x00DAA79B` |
| `0x00DA43B0` | `0x000B` | `0x00DAA351`, `0x00DAA4BF` |
| `0x00DA43D0` | `0x000C` | none |
| `0x00DA43F0` | `0x000D` | none |
| `0x00DA4410` | `0x000E` | none |
| `0x00DA4430` | `0x000F` | `0x00DAA24F` |
| `0x00DA4450` | `0x01F4` | none |
| `0x00DA4470` | `0x01F5` | `0x004E2965`, `0x00DA9C4E` |
| `0x00DA4490` | `0x01F6` | `0x004E2A16`, `0x00DA9D68` |

None of the 14 has a raw pointer in the image.

A byte scan of `.text` for `66 83 [78..7F] 02 imm8` and
`66 81 [78..7F] 02 imm16` finds a compare of `word [reg+2]` with `0x1F4` at
`0x00DA445E` and `0x00DC1B3E`, and with `1` at `0x00DA42FE`, `0x00DC147E` and
`0x00E4080E`. All five sit in accessor functions of this shape. Subtract
chains and register compares after `movzx` are outside that scan.

### Chat Down dispatcher

The dispatcher `0x00E40630` loads the opcode with `movzx esi, word [eax+2]` at
`0x00E4063B`.

| Opcode | Path | Call |
|---|---|---|
| `0x0001` | `sub esi,1` at `0x00E40649`, `je` at `0x00E4064C` to `0x00E40686` | `[vtable+0x08]`, slot 2 |
| `0x0064` | two `sub esi,1` steps, then `sub esi,0x62` at `0x00E40653`, fall through to `0x00E4065C` | `[vtable+0x10]`, slot 4 |
| `0x0190` | `sub esi,0xC9`, `cmp esi,0xC7` at `0x00E406B6`, byte table `0x00E40734` entry `0xC7` is `3`, dword table `0x00E40720` entry 3 is `0x00E4070B` | `[vtable+0x24]`, slot 9 |

The byte table is 200 bytes: `00 01 02`, then 196 bytes of `04`, then `03`.
The dword table is `0x00E406CC`, `0x00E406E1`, `0x00E406F6`, `0x00E4070B` and
the default `0x00E4071C`.

The type descriptor at `0x0131C0D8`, named `ChatProtoDownCallbackInterface`,
has two raw references, at `0x011A2840` and `0x011A8AB4`. Two vtables carry it:
the interface table `0x0113E878` and the `ChatProtoDownDummyCallback` table
`0x01129360`, 10 slots each. Both hold `0x00E40630` in slot 1 and
`0x00E3FE10..0x00E3FE80` at stride `0x10` in slots 2 through 9. Slot 2
(`0x00E3FE10`), slot 4 (`0x00E3FE30`) and slot 9 (`0x00E3FE80`) are `C2 0C 00`.
Slot 0 differs (`0x00E40980` and `0x00DB4640`).

### Chat Down after the dispatcher

The pump `0x00DB4460` fetches a record through `0x00DB6D20` (`0x00DB448B`),
builds a stack callback through `0x00E40620`, overwrites its vtable with
`0x01129360` at `0x00DB449D`, and calls the dispatcher at `0x00DB44B4`. That
call is the only direct reference to `0x00E40630`. The pump's one opcode test
is `cmp word [esi+2],2` at `0x00DB44C7`, which guards the store of 3 to
`[this+0x8C]` at `0x00DB44CE`.

The pump is called at `0x004E26D5` in `0x004E2670`. Its other reference is the
jump at `0x004DF057` in thunk `0x004DF050`, which has no static reference.
`0x004E2670` passes the record to the router `0x004D8D10` at `0x004E26F4` and
releases it through `0x004E6080` at `0x004E2701`. The router does
`movzx eax, word [esi+2]`, `add eax,-0xC8`, `cmp eax,3` and `ja 0x004D8F2C`
(`0x004D8D51..0x004D8D5F`). `0x004D8F2C` is its epilogue. The table at
`0x004D8F58` holds `0x004D8D6C`, `0x004D8E7B`, `0x004D8EE9` and `0x004D8DF7`.
The call at `0x004E26F4` is the router's only call reference. The raw 4-byte
match at `.text` `0x004A50F2` lies inside instruction bytes.

### Chat Up accessor block

The 12 functions at `0x00E40800 + 0x20 * n` share one body with the lobby
accessors: `[ecx+0xC]`, then `[+0x24]`, a compare of `word [rec+2]` at function
`+0x0E`, and a return of the record address plus `0x10` on a match. The
immediates in address order are `0x0001`, `0x0002`, `0x0064`, `0x0065`,
`0x0066`, `0x0067`, `0x0068`, `0x00C8`, `0x00C9`, `0x012C`, `0x012D` and
`0x0190`.

Only `0x00E40820` (opcode `0x0002`) has a direct reference, the call at
`0x00DB40C8` in `0x00DB4020`. That call follows the constructor call at
`0x00DB40A7`, whose arguments are `push 0x38` and `push 2` (`0x00DB409F`,
`0x00DB40A1`). One raw 4-byte match exists for the other 11, the value
`0x00E40900` at `.rdata` `0x01113924`. Its neighbours are `0x00A40900`,
`0x00020800`, `0x00820800` and `0x00420800` before it and `0x00070710`,
`0x005A0800` and `0x001A0800` after it. None of those is a code address.

The byte scan described above finds compares against `0x64..0x68` only at
`0x00E4084E`, `0x00E4086E`, `0x00E4088E`, `0x00E408AE` and `0x00E408CE`,
against `0x190` only at `0x00E4096E`, and against `0x12D` at `0x00E4094E` and
`0x00DC165E`. The last is in the accessor `0x00DC1650` of a different block,
which has no reference.

### Chat Up senders

The sender `0x00DB3E30` reads an opcode at `[desc+0]` and a size at `[desc+4]`
(`0x00DB3EB1`, `0x00DB3EB4`) and passes them with a zero to the constructor
`0x00E40A60`.

| Reference to `0x00DB3E30` | In function | Opcode | Size |
|---|---|---|---|
| call `0x004DF7B8` | `0x004DF6D0` | `0xC9`, stored at `0x004DF77D` | `0x218` |
| call `0x004DF942` | `0x004DF810` | `0xC8`, stored by `0x004E3750` at `0x004E3756` | `0x230`, stored at `0x004E375C` |
| call `0x004DFA69` | `0x004DF9A0` | `2`, stored at `0x004DFA41` | `0x38`, stored at `0x004DFA48` |
| call `0x004DFA69` | `0x004DF9A0` | `0x12C`, stored at `0x004DF9DD` | `0x18`, stored at `0x004DF9E8` |
| jmp `0x004DF077` | thunk `0x004DF070` | caller's descriptor | caller's descriptor |

The size `0x218` was not re-read for this page. The builder header these
sends share is on [Chat outbound header](chat-outbound-header.md).

The constructor `0x00E40A60` is called at `0x00DB3EBE` and `0x00DB3F14` in the
sender and at `0x00DB40A7` in `0x00DB4020`. Neither the sender nor the
constructor has a raw pointer in the image. The Chat Up vtable `0x0113E8D0` is
referenced only at `0x00E40AB8`.

Direct reference chains reach a stored pointer for three opcodes.

| Opcode | Chain, callee first |
|---|---|
| `0x00C9` | `0x004DF6D0`, call `0x004D8384`, jmp `0x0075C1A2`, call `0x006E93ED`, pointer at `.rdata` `0x00FD7968` |
| `0x00C8` | `0x004DF810`, call `0x004D84EB`, jmp `0x0075C192`, call `0x006E938E`, the same pointer |
| `0x0002` | `0x00DB4020`, call `0x00DB428C`, call `0x004E26AD`, call `0x004E33B7`, call `0x004B3CCC`, pointer at `.rdata` `0x00F8CC20` |

`0x004DF9A0` is referenced only by the jump at `0x004D6D7A` in thunk
`0x004D6D70`. That thunk and the thunk `0x004DF070` have no direct reference
and no raw pointer. The function starts in the chains are heuristic.

## Interpretation

These statements are inferences from the observations above.

- Every call the Lobby Down and Chat Down dispatchers make lands in a
  `ret 0xC` stub, because the only caller of each installs the Dummy table.
  The dispatch step does nothing for any opcode.
- Lobby Down `0x0001` and `0x01F4` have no payload reader. They are not inert.
  Both miss the reply map and are offered to the registered operations. The
  first operation in map order whose state is 2 runs its default arm, ends in
  state 4, and has its map node erased. With no operation in state 2 the record
  passes through with no state change. The effect does not depend on the
  payload and is the same for both opcodes.
- State 4 reads as a failed or finished request, because `0x00DAD7B0` writes
  the same value after it delivers an error record. The meaning is not proven.
- Lobby Down `0x0002` has a consumer on the map-miss path. It is a reply
  matched to the pending request by the dword at payload `+0`. This corrects
  the "no consumer" entry for lobby `0x0002` on
  [Client opcode handling bounds](opcode-handling-bounds.md).
- Chat Down `0x0001`, `0x0064` and `0x0190` are inert on receive. Each reaches
  a `ret 0xC` stub, fails the opcode 2 compare in the pump, takes the router
  default and is released. No payload byte is read and no state changes.
- The two accessor blocks serve the Up builders. The `[this+0xC]` field is the
  packet member of the builder object, as the live Chat caller at `0x00DB40C8`
  follows a constructor call, and the live Lobby callers are the operation
  request builders.
- Chat Up `0x0002`, `0x00C8` and `0x00C9` have statically live senders. Chat Up
  `0x012C` has a sender body with no static caller chain.
- Chat Up `0x0001`, `0x0064..0x0068`, `0x012D` and `0x0190` have an accessor
  and no sender through any direct or stored-pointer call. The only opcode
  immediates supplied to the sender or the constructor are `0x02`, `0xC8`,
  `0xC9` and `0x12C`.

## Consequences for a server or client implementation

- A lobby server should not send `0x0001` or `0x01F4` while a client request is
  pending. Either one ends the first pending operation without delivering a
  result to it. Neither carries data the client reads.
- A lobby error reply is opcode `0x0002`. The client drops it unless the dword
  at payload `+0` equals the pending request's value at operation `+0xC`. The
  fields it then reads are the dwords at payload `+8` and `+0xC`, the word at
  `+0x10` and the string from `+0x14`.
- A chat server gains nothing by sending `0x0001`, `0x0064` or `0x0190`. The
  client releases each without reading it.
- A chat server needs handlers for client opcodes `0x0002`, `0x00C8` and
  `0x00C9`. `0x012C` has a builder but no static path that calls it.
- A client reimplementation can treat the Dummy callback dispatch as a no-op,
  but must keep the map-miss walk in the lobby reply handler, since that walk
  is where `0x0001`, `0x0002` and `0x01F4` take effect.

## Unknowns and limits

- What later code does with an operation left in state 4 was not traced. The
  user-visible result of a lobby `0x0001` or `0x01F4` during a pending request
  is not established.
- The lobby receive primitive `0x00DAD2B0`, the chat receive path under
  `0x00DB6D20` and the layers below them were not read. A lower-layer opcode
  check is not excluded.
- The start of the lobby reply handler and the record release after the
  map-miss walk were not re-read for this page.
- Whether registration always leaves an operation in state 2 was not read.
- A run-time computed call into the unreferenced thunks `0x004DF070` or
  `0x004D6D70` with a caller-built descriptor cannot be excluded statically.
  If one exists, a Chat Up opcode outside `0x0002`, `0x00C8`, `0x00C9` and
  `0x012C` could be sent.
- The channel that owns the accessor block around `0x00DC147E`, `0x00DC165E`
  and `0x00DC1B3E` is not established here.
- The value at `.rdata` `0x01113924` is read as data from its neighbours. The
  table it belongs to was not identified.
- The compare scan covers one instruction encoding. The key set of the reply
  map covers one store form.
