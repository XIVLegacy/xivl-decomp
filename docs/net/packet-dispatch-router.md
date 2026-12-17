# Packet dispatch router at `FUN_004e20a0`

This page identifies `FUN_004e20a0` as the outer per-packet dispatch loop and
connects it to `FUN_00dae520` and the LuaActorImpl and NullActorImpl receiver
fanout described in `docs/net/network-dispatch-paths.md` and
`docs/net/actorimpl-receiver-dispatch.md`.

## TL;DR

`FUN_004e20a0` (1442 B, RVA `0x000e20a0`) is the **outer per-packet
loop** in the network receive pipeline. It dequeues a packet via
`FUN_00dae520` (the dummy-callback wrapper) and calls the zone consumer
`FUN_004dc690` at `0x004e221d` for every packet, before its own control
switch. The control switch is a small jump table at VA `0x004e2644`
that special-cases opcodes `1`, `2`, `0xe` and `0x11`. Every packet then
reaches **`FUN_004e5ff0`** through the default path at `0x004e237d`.

`FUN_004e5ff0` is not an opcode bridge. It compares the size word at
packet offset `+0x1c` with `0x1c10` and either inserts the buffer into a
tree keyed by that size or invokes virtual slot 0 on the packet with
argument `1`. The role as a size-keyed buffer recycle is INFERRED from
the instruction shape. Opcode-to-handler routing happens in
`FUN_004dc690`, see [Receive dispatcher ranges](receive-dispatch-ranges.md)
and [Client opcode handling bounds](opcode-handling-bounds.md).

## The dispatch table

After dequeuing a packet via `FUN_00dae520`, `FUN_004e20a0` reads the
opcode as a u16 at `packet[+0x24][+2]`, subtracts 1, and either falls
to a default case (opcode > 0x11) or indexes a jump table:

```asm
;; FUN_004e20a0 + 0xc8
MOV EDI, [ESP+0x2c]                  ; load packet ptr
TEST EDI, EDI; JZ default
MOV EAX, [EDI+0x24]                  ; packet header struct
MOVZX EAX, word [EAX+2]              ; opcode (u16)
ADD EAX, -1                          ; opcode - 1
CMP EAX, 0x10; JA <default_case>     ; > 16? -> default (case 3)
MOVZX EAX, byte [0x4e2654 + EAX]     ; byte_table[opcode-1]
JMP [0x4e2644 + EAX*4]               ; dword_table[case_idx]
```

| Opcode | byte_table[op-1] | Case body VA | Behaviour |
|---:|---:|---|---|
| `0x01` | 0 | `0x004e2251` | `CALL [0x00f3e55c]` - single IAT-style call. Probably **session ping / keepalive** ack. |
| `0x02` | 1 | `0x004e22bf` | Builds a 6-byte struct on stack (constants `0x06`, `0x18`), calls `FUN_00dae010` with two struct ptrs. Then continues. - looks like **"client info" or "session resume" handshake**. |
| `0x03` .. `0x0d` | 3 | `0x004e237d` | Default - forwards to `FUN_004e5ff0` (see section "default case"). |
| `0x0e` | 2 | `0x004e2311` | Sets `[ESI+0x3b0] = 1`, calls `FUN_00dae010` with a `0x4`/`0x18` struct. Then forwards to `FUN_004e5ff0`. - looks like a **"disconnect / reset" trigger**. |
| `0x0f` .. `0x10` | 3 | `0x004e237d` | Default forwarding. |
| `0x11` | 2 | `0x004e2311` | Same as 0x0e - sets reset flag + forwards. |
| `> 0x11` | (skipped jump) | `0x004e237d` | Default forwarding via the `JA <default>` branch above. |

So FUN_004e20a0 itself only specially handles **4 control opcodes**:
- `0x01` ping/keepalive
- `0x02` info/handshake
- `0x0e` reset/disconnect
- `0x11` reset/disconnect (duplicate? maybe per-channel variant)

Opcodes outside those four reach the default path. The control switch
does not route them to a handler. Per-opcode handling has already run in
`FUN_004dc690`, called at `0x004e221d` before the control switch. Opcodes
`2`, `0xe` and `0x11` therefore receive both treatments.

## Default case - handoff to FUN_004e5ff0

```asm
;; 0x004e237d (the default case body)
MOV ECX, [EDI+8]                  ; ECX = packet[+8] = channel ptr
PUSH EDI                          ; pass the packet
CALL 0x004e5ff0                   ; dispatch
MOV [ESP+0x2c], EBX               ; clear the local packet ptr (EBX=0)
JMP 0x004e2152                    ; loop to next packet
```

So **`FUN_004e5ff0` is called with `ECX = channel`** and the packet on
the stack. The channel object is `packet[+8]` (per the
analysis of the dummy-callback dispatcher prologue:
`mov eax, [edx+8]; mov eax, [eax+0x24]; movzx esi, word [eax+2]`).

## FUN_004e5ff0 - size-gated packet handoff (132 B)

Observed instruction sequence, all at the pinned `ffxivgame.exe`
(SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`):

| VA | Observation |
|---:|---|
| `0x004e5ff8..0x004e5ffe` | `call` through `[[ecx]+4]`, the owner vtable entry at `+4` |
| `0x004e600c..0x004e6012` | `owner+0x14` formed, `call 0x0071d420` with `&pkt[+4]` |
| `0x004e6028` | `call 0x008a87f0` with the results of the previous call |
| `0x004e602d` | `cmp dword ptr [edi+0x1c], 0x1c10` |
| `0x004e6034` | `jbe 0x004e6042`, the small path |
| `0x004e6036..0x004e603e` | Larger values call the first vtable entry of the packet with argument `1` |
| `0x004e6042..` | Small path calls `0x004e5ca0` on `owner+8`, a u32-keyed lookup or insert |
| `0x004e605f..0x004e606b` | Both paths call through `[[esi]+8]`, then return with `al` set to 1 |

The same shape appears in siblings at `0x004e6080` (threshold `0x238`) and
`0x00da2230` (threshold `0x3c0`, with `0x00927440` in place of
`0x008a87f0`). The channel each sibling serves is INFERRED from its
location and not traced. The tree contents and the application-level role of
the whole sequence are INFERRED. The mechanics are in
[Staged result ownership](staged-result-ownership.md) and
[Network u32 tree and RTTI census](channel-dispatch-tree.md).

What this does not show: the page earlier assumed that `FUN_004e5ca0`
resolves a per-opcode handler. The cited instructions show a size comparison
and a u32-keyed tree on `owner+8`. The key is the dword at `[pkt+4]`, which
no cited instruction ties to an opcode. The opcode word at `[pkt+2]` is not
read in this body.

## Where opcode dispatch happens

```
network packet
   down
FUN_00dae520 (dequeue)
   down
FUN_004e20a0 (outer loop)
   down
FUN_004dc690 (zone consumer, called at 0x004e221d)
   down
direct switch targets, or 0x004dcfff -> actor lookup 0x004d9910
   down
actor vtable slot +0x24
```

The shared receiver path at `0x004dcfff` calls an actor-owned virtual
slot. That is a direct C++ virtual call and not a Lua closure call. Opcodes
`0x0157..0x016a` also appear in a second switch at `0x0089f66c`, see
[Client opcode handling bounds](opcode-handling-bounds.md#a-second-consumer-switch).
The bodies behind the switch targets and the actor receivers are covered by
[ActorImpl receiver dispatch](actorimpl-receiver-dispatch.md).

## Cross-references

- [`opcode-handling-bounds.md`](opcode-handling-bounds.md) - bounds and
  consumers for all three channels
- `docs/net/network-dispatch-paths.md` - FUN_00dae520
  dummy-callback dispatch - the input to FUN_004e20a0)
- `docs/net/actorimpl-receiver-dispatch.md` - the
  35-slot map from LuaActorImpl/NullActorImpl down to Receiver
  invocation)
- `docs/script/lua-class-registry.md` - FUN_0078e3a0, the
  single Lua-class registration function - strong candidate for the
  per-opcode binding's sibling location)
- `docs/event/kick-order-event-receiver.md` - the Receiver
  decomp the full dispatch chain ultimately bottoms out in for
  KickEvent)
- `docs/script/lpb-format.md` - `.le.lpb` bytecode format for the
  script-side dispatch path
