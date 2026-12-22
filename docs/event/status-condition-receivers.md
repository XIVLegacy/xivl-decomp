# Event status-condition receivers

This page maps slot 1, `Receive`, of the two-slot `SetEventStatusReceiver` and
`SetNoticeEventConditionReceiver` classes in the SEQ_005 cinematic-body opcode
set.

## TL;DR

Both `Receive` bodies cast the target actor with MSVC RTTI and then call one
apply routine.

- SetEventStatus casts to `NpcBase` and calls the apply without testing the
  cast result.
- SetNoticeEventCondition casts to `DirectorBase`. A successful cast takes the
  director routine and a failed cast takes a second routine on the original
  `ActorBase`.

`dispatch_ctx` is the receiver's first arg - the per-packet target
**actor object** (looked up by the IpcChannel dispatcher before invoking
Receive). The cast source type is shared across **all 32+ Network
namespace receivers**:

- **Source type** (`G1 = 0x1270964`, RTTI Type Descriptor in `.data`):
  `Application::Lua::Script::Client::Control::ActorBase` -
  the **Lua-side actor base class**. Same namespace as
  `DirectorBase` (cf. `docs/event/director-base-hooks.md`).

- **`SetEventStatusReceiver` target type** (`G2 = 0x12709e4`):
  `Application::Lua::Script::Client::Control::NpcBase`. Cast result is
  the NPC actor whose event-status table will be updated.

- **`SetNoticeEventConditionReceiver` target type** (`G2 = 0x12bf9c8`):
  `Application::Lua::Script::Client::Control::DirectorBase`. Cast
  result is the director whose notice-event registry will get a new
  entry.

**Neither `Receive` body tests a `+0x5c`-style actor flag** (unlike
KickReceiver). The gate is **implicit in the dynamic_cast**:
the target actor must already be of the right derived type when the
packet arrives. For SetNoticeEventCondition this is *soft* - the
fallback path runs unconditionally - so a "wrong type" target produces
**silent misplacement of the registration** (it lands in
`ActorBase[+0x118]` instead of `DirectorBase[+0x60]`), not a silent
drop.

### Implications for the SEQ_005 hang

SetEventStatus changes nothing when no condition with the packet's type and name
is registered. SetNoticeEventCondition registers an entry whether or not the
target is a director, in a different vector for each case.

## SetEventStatusReceiver - `FUN_0089d860` (RVA `0x0049d860`, 58 bytes)

### Vtable map (2 slots)

| Slot | rva | absolute | Size | Role |
|---|---|---|---|---|
| 0 | (dtor) | (dtor) | - | Scalar deleting destructor |
| 1 | `0x0049d860` | `0x0089d860` | **58 B** | **`Receive()` - entry from the IpcChannel dispatcher** |

### Receive body

The body casts the context from `ActorBase` (`0x01270964`) to `NpcBase`
(`0x012709E4`) at `0x0089D876`, then calls `0x006E67C0` at `0x0089D891` with
ECX set to the cast result. There is no null test between the two calls.

### Downstream - `NpcBase::setEventStatus` (`FUN_006e67c0`, 113 bytes)

`0x006E67C0` takes the context, the name (receiver `+0x04`), a pointer to the
type byte (receiver `+0x58`) and a pointer to the status byte (receiver
`+0x59`). The type byte selects the vector at `+0xE8`, `+0x108` or `+0xF8`,
`0x0071CA50` looks up the name in it, and condition slot 9 is called with the
context, the actor and the status pointer. An unknown type or a missing name
does nothing. [SetEventStatus and event condition status](../net/set-event-status.md)
owns the type values, slot 9 effects and the readers of the status byte.

A failed cast leaves a null actor. Types 1 to 3 then read a vector at a low
address and fault.

## SetNoticeEventConditionReceiver - `FUN_0089d980` (RVA `0x0049d980`, 83 bytes)

### Vtable map (2 slots)

| Slot | rva | absolute | Size | Role |
|---|---|---|---|---|
| 0 | (dtor) | (dtor) | - | Scalar deleting destructor |
| 1 | `0x0049d980` | `0x0089d980` | **83 B** | **`Receive()` - entry from the IpcChannel dispatcher** |

### Receive body

The body at `0x0089D980` casts the context from `ActorBase` (`0x01270964`) to
`DirectorBase` (`0x012BF9C8`). It passes receiver `+0x04`, `+0x58` and `+0x59`
to `0x006F1380` with the director as ECX, or, when the cast fails, to
`0x006F2E80` with the original actor as ECX.

### Downstream - both add-condition methods (208/211 bytes each)

The two routines differ in the vector they append to: `+0x60` for
`0x006F1380` and `+0x118` for `0x006F2E80`. Each allocates `0x60` bytes and
calls constructor `0x00892770` with receiver `+0x04` and `+0x58`, or allocates
`0x5C` bytes and calls `0x008927F0` with `+0x04` only. A non-null object is
appended through `0x00725ED0`.

The 0x60/0x5c sizes correspond to two ConditionEntry subclasses. The
third supplied pointer, receiver `+0x59`, supplies the byte compared with
mutable cell `0x0134c3fe`. Equality selects the 0x60-byte constructor and
forwards the second pointer, receiver `+0x58`; inequality selects the
0x5c-byte constructor. This does not assign a Boolean or priority meaning
to the second argument.

Native argument inspection used retail 1.23b `ffxivgame.exe`, 15,996,808 bytes,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
image base `0x00400000`. pefile 2024.8.26 mapped original file-backed bytes;
Capstone 5.0.7 decoded complete x86-32 bodies `[0x006F1380,0x006F1450)`,
`[0x006F2E80,0x006F2F53)` and `[0x0089D980,0x0089D9D3)`.
Their original span SHA-256 values are, respectively,
`c67090ae87cc67275efa46fec4d7be4cc062c2fa66f2ec186384de806e291c2a`,
`ec2fb2ba743d61cefa292215478e5b785d6aec6d349d9c741070a8277e1369da`
and `0a485a929fdb1edfb7f205db7b7bca01b81194942e403fbd9abfc991b97806ca`.
At `0x006F13AF` and `0x006F2EAF`, current stack `+0x28` loads the third
original argument: seven four-byte prologue pushes displaced entry stack
`+0x0C` by `0x1C`. The comparisons are at `0x006F13B5/0x006F2EB5`.
The receiver pushes `+0x59`, `+0x58` and `+0x04` right to left at
`0x0089D9A3..0x0089D9B1` and `0x0089D9BB..0x0089D9C9`.
These are static argument and constructor observations, not runtime values
of the mutable comparison cell or proof that a particular condition fired.

### Gates summary

1. `dynamic_cast<DirectorBase>(dispatch_ctx)` - **soft gate**. If it
   fails, the fallback path runs on the original ActorBase. **Silent
   divergence**: registration lands in `ActorBase[+0x118]` instead of
   `DirectorBase[+0x60]`. Whether anything still works depends on
   whether the cinematic's notice-event evaluator looks in both fields
   or only one.
2. `operator new` - silent no-op on OOM (extremely rare).
3. The byte at the third argument (`*cond_flag`, receiver `+0x59`) selects
   the Block or NonBlock constructor by comparison with mutable cell
   `0x0134c3fe`; either normal allocation branch registers an entry.

The fallback divergence is the **interesting one for SEQ_005 debugging**.

## Why this matters for SEQ_005

The receiver-class system is **statically typed against the Lua actor
class hierarchy**:

```
Application::Lua::Script::Client::Control::ActorBase   (base, ~32 receivers)
+-- NpcBase                                              (used by SetEventStatus, mounts, etc.)
+-- DirectorBase                                         (used by SetNoticeEventCondition)
+-- (other *Base classes - not established)
```

When a packet like `SetEventStatus` arrives, the IpcChannel dispatcher
looks up the target actor by id, **fetches its Lua actor object**, and
passes that to the receiver as `dispatch_ctx`. The receiver casts to
its own expected type and runs.

For SEQ_005's flow:

1. **Step 1 - `AddActor`** creates the actor in the registry. **What
   Lua-side class** is allocated at this point? If it's just bare
   `ActorBase`, then steps 2+ that need a derived type will fall back
   or crash.
2. **Step 2 - `SetNoticeEventCondition x3`** (targets the director).
   If the actor isn't yet `DirectorBase`, fallback path B runs.
   Registrations land in `ActorBase[+0x118]`.
3. **Step 8 - `ActorInstantiate` (ScriptBind)** is when the actor's
   Lua-side derived class is presumably instantiated (per the
   `+0x7d` finding - `StartServerOrderEventFunctionReceiver` is the
   handler).
4. **Step 10 - `SetEventStatus x3`** runs AFTER ScriptBind, so the
   cast to NpcBase should succeed.

It remains unknown whether the post-`ScriptBind` `DirectorBase` instance
inherit the conditions from `ActorBase[+0x118]` that were registered
pre-`ScriptBind`? Or are they orphaned in `ActorBase[+0x118]` while
`DirectorBase[+0x60]` is empty?

If orphaned, that's a real bug - the cinematic's notice-condition
evaluator wouldn't find them, and the kick that would normally fire
based on a satisfied notice condition would never trigger.

## The shared `__RTDynamicCast` helper (`FUN_009da6cc`)

Confirmed via the surrounding RTTI helpers in the asm tree:
`FindSITargetTypeInstance` (`FUN_009da3e2`), `FindMITargetTypeInstance`
(`FUN_009da476`), `FindVITargetTypeInstance` (`FUN_009da578`),
`PMDtoOffset` (`FUN_009da457`), `__RTtypeid` (`FUN_009da34f`). The
function signature is the standard MSVC pattern:

```c
PVOID __RTDynamicCast(
    PVOID inptr,        // [EBP+0x08]
    LONG  vfDelta,      // [EBP+0x0C]
    PVOID SrcType,      // [EBP+0x10] - &TypeDescriptor
    PVOID TargetType,   // [EBP+0x14] - &TypeDescriptor
    BOOL  isReference   // [EBP+0x18] - non-zero throws bad_cast
);
```

Early null-return guard: if `inptr == NULL`, returns NULL immediately
without throwing (regardless of `isReference`). All callers in the
receiver inventory pass `isReference = 0`, so failed casts return
NULL.

## RTTI Type Descriptors

| RTTI addr | TypeInfo vtable | Mangled name | Demangled |
|---|---|---|---|
| `0x01270964` | `0x01085d0c` | `.?AVActorBase@Control@Client@Script@Lua@Application@@` | `Application::Lua::Script::Client::Control::ActorBase` |
| `0x012709e4` | `0x01085d0c` | `.?AVNpcBase@Control@Client@Script@Lua@Application@@` | `Application::Lua::Script::Client::Control::NpcBase` |
| `0x012bf9c8` | `0x01085d0c` | `.?AVDirectorBase@Control@Client@Script@Lua@Application@@` | `Application::Lua::Script::Client::Control::DirectorBase` |

The vtable pointer is shared (`0x01085d0c`) - that's the global
`type_info` vftable used by all MSVC RTTI Type Descriptors in this
binary.

The `.data` section spans `[0xe65000, 0xf7c940]` raw and these
descriptors all sit within it. There are **45 other receiver Receive
bodies** that all push `0x1270964` (G1=`ActorBase`) - direct evidence
this is the common source-type for the entire Network namespace
receiver fan-out. The per-receiver target type G2 varies across the 45 globals
and supplies the "receiver -> target subclass" map in the receiver inventory.

## Cross-references

- `docs/event/kick-order-event-receiver.md` - KickReceiver decomp
  (the `+0x5c` actor gate finding; addressing convention)
- `docs/event/start-event-fn-receiver.md` -
  StartServerOrderEventFunctionReceiver (the `+0x7d` gate; presumed
  `ScriptBind` handler)
- `docs/event/end-order-event-receiver.md` - EndClientOrderEvent
- `docs/net/kick-receiver-offset-map.md` - KickReceiver
  instance layout (the `receiver[+0x80]` flag mystery)
- `docs/net/receiver-class-inventory.md` - inventory of all
  43 receivers
- `docs/net/seq005-receiver-gates.md` - SEQ_005-specific
  cross-reference (the audit that prioritized this decomp)
- `docs/event/director-base-hooks.md` - DirectorBase 34-slot
  vtable (the engine-side `DirectorBase`, where the Lua-side
  `DirectorBase` decomp'd here ultimately delegates)
