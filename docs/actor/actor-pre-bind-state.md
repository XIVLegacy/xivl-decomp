# Actor pre-bind state

An actor exists in the client before its `0x00CC` record has bound a Lua
instance. In that interval its implementation object is `NullActorImpl`, and a
server packet for the actor is collected, queued or dropped. Which one depends
on its opcode and on whether the `0x00CC` record has already been applied. This
page records both. The
[actor instantiation](actor-instantiation-and-self-player.md) page owns the
record, the creation order and the binding gates, and
[receiver dispatch](../net/actorimpl-receiver-dispatch.md) owns the dispatch
patterns, the queue and the slot names.

## Binary and method

The executable is `ffxivgame.exe`, 15,996,808 bytes, image base `0x00400000`,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
All addresses are VAs, decoded with Capstone as x86-32. Each row was read from
the slot cell of the two vtables, `NullActorImpl` `0x00FE02AC` and
`LuaActorImpl` `0x00FDFB2C` (both named by RTTI). Opcode to slot was read from
the switch at `0x004D8860`, byte table `0x004D8C24` and target table
`0x004D8BC0` with base opcode `0xCC`, from the CharaElement switch
`0x0058CCA0`, tables `0x0058D994` and `0x0058D930` with base `0x135`, and from
the wrappers `0x00574FB0..0x005752B0`. Opcode names are those of
`xivl-opcodes:opcodes.json`. All statements are STATIC unless marked. No live
client was observed.

## The initialize parameter object

`NullActorImpl+0x48` holds an `ActorInitializeParameter`, called `O` here,
`0xCC` bytes, constructor `0x00767730`, created on first use through
`0x0076A3F0`. The apply function `0x00774AD0` moves it into the waiting
descriptor, and it is applied to the control at bind (`0x00781750` and
`0x00781850` reach CharaBase slot 30, and `0x006F3420` serves MyPlayer). A
packet folded into that `O` therefore takes effect without any later resend.

## Before and after the record is applied

The interval before bind has two phases, separated by the apply of the actor's
`0x00CC`. `NullActorImpl+0x50` marks the second one. STATIC.

- The constructor `0x00769FD0` clears `+0x50`.
- The apply function constructs a guard through `0x005745F0` (call
  `0x00775032`). The guard sets `+0x50` to 1 through `0x0075AB70` (call
  `0x00574658`) and travels with the waiting descriptor at `+0x130`.
- The guard destructor `0x00574680` clears the byte through `0x0075AB80`. The
  descriptor destructor `0x00766390` and the commit pass `0x00766F00` call it.

So `+0x50` is nonzero while a record waits in the queue. The guard is also
constructed at `0x00774833` and `0x00774A39`, whose paths were not read. The
apply function also moves `O` out of `+0x48` (`0x00775048`).

## Folded into the initialize parameter

This table applies to a packet that arrives before the actor's `0x00CC` is
applied.

| Slot | Opcode | Content | Destination in `O` |
| ---: | ---: | --- | --- |
| 49 | `0x0132` | Command request definitions | Name records at `+0x14` |
| 62 | `0x013D` | Actor name and display-name id | `+0x54`, see [owner readiness](actor-instantiation-and-self-player.md#owner-readiness) |
| 67 | `0x0197` | Current mount chocobo | `+0xB9`, `+0xBC`, `+0xC0` |
| 68 | `0x0199` | Has chocobo | `+0xB7` |
| 69 | `0x01A0` | Goobbue mount | `+0xC1` |
| 70 | `0x01A1` | Has goobbue | `+0xB8` |
| 71 | `0x0194` | Grand company | `+0xC2..+0xC5` |
| 72 | `0x019A` | Completed achievements | Vector `+0x24` |
| 73 | `0x019B` | Latest achievements | Vector `+0x34` |
| 74 | `0x019C` | Achievement points | `+0x44` |
| 75 | `0x019D` | Title | `+0x48` |
| 79 | `0x01A4` | Job | `+0xC6` |
| 81 | `0x01A7` | Player dream | `+0xC7`, `+0xC8` |
| 85 | `0x0145` | Icon and extra stat | `+0x50`, nonzero values only |
| 86 | `0x0144` | Substate byte, bits 20 to 23 of the first application dword | `+0xB5`, nonzero values only |
| 88 | `0x0177`, `0x0179` | Status change | Vector `+0x4`, which [owner readiness](actor-instantiation-and-self-player.md#owner-readiness) waits for |
| 89 | `0x017B` | Zoning and shadow flag | `+0xC9` |

The `0x00CC` apply function also writes its control C word to `O+0x4C` and the
low byte of its control D word to `O+0xB6`.

### While the record waits

The cells of slots 62, 67 to 71, 74, 75, 79, 85, 86, 88 and 89 test `+0x50`.
When it is nonzero they queue a receiver, which is replayed at bind, and leave
`O` alone. STATIC. A `0x013D` or a status change that arrives in this phase
therefore does not feed [owner readiness](actor-instantiation-and-self-player.md#owner-readiness).

The cells of slots 49, 72, 73 and 81 do not test `+0x50`. In this phase
`0x0076A3F0` creates a new `O` for them, because the apply function moved the
first one away. No code that applies the new object was found. The bind replay
`0x0076C8D0` does not read `+0x48`, and the destructor `0x00766BB0` releases
the object. Slots 21, 22, 46 and 47 (`0x00761A60`) return the pointer, and
their callers were not traced. That the new object has no effect on the actor
is INFERRED.

For slots 49, 72, 73 and 81 the `LuaActorImpl` cell is also a bare `ret 4`. Once
the actor is bound, `0x0132`, `0x019A`, `0x019B` and `0x01A7` reach no code
through this dispatch. A server has to send them before the actor's `0x00CC`
to have an effect.

## Queued and replayed

For these slots the `NullActorImpl` cell retains a receiver in both phases,
which is replayed
through the bound implementation at bind (`0x0076C8D0` to `0x00794480`, see
[receiver dispatch](../net/actorimpl-receiver-dispatch.md)).

| Slot | Opcode | Slot | Opcode |
| ---: | ---: | ---: | ---: |
| 48 | `0x0136` | 63 | `0x0157..0x016A` |
| 50 | `0x012E` | 64 | `0x018E` |
| 51 | `0x016B` | 65 | `0x0192` |
| 52 | `0x016C` | 66 | `0x0195` |
| 53 | `0x016F` | 76 | `0x019E` |
| 54 | `0x0170` | 78 | `0x01A2` |
| 55 | `0x0175` | 80 | `0x01A5` |
| 56 | `0x012F` | 82 | `0x01A6` |
| 59 | `0x0133` | 83 | `0x01A8` |
| 61 | `0x0138` | | |

Slot 60, `0x0137` SetActorProperty, has its own merging route at `0x00775BD0`.
The `LuaActorImpl` cells of slots 50 to 55 are bare `ret 4`, so the effect of
those six opcodes on a bound actor does not come through these cells.

## Dropped before bind

The `NullActorImpl` cell is a bare return, so the packet has no effect.

| Slot | Opcode |
| ---: | --- |
| 57 | `0x0130` RunEventFunction |
| 58 | `0x0131` EndEvent |
| 77 | `0x019F` achievement rate |
| 84 | `0x0134` SetActorState. The element keeps the state itself through `0x00588BA0` |
| 87 | The second call of `0x0144`, with the current and previous value of element `+0xFC` (`0x00588C97..0x00588CA6`). The slot 86 call of the same packet is kept |

## Gate bytes

`+0x50` is described under
[before and after the record](#before-and-after-the-record-is-applied).
`NullActorImpl+0x52` nonzero makes the slot 62 cell (`0x007719BE`) and the slot
88 cell (`0x0076D475`) return at once. Among slots 48 to 89, a disassembly of
each cell found no other test of it. The constructor `0x00769FD0` clears it.
The factory `0x0076A090` builds a NullActorImpl and sets it (`0x0076A0F0`). The
factory is called from `0x0076A155` and `0x0076C075`, in the slot 4 routines of
the two implementation tables, so the replacement object that those routines
return is inert. When the client calls them was not traced.

## Open

- When the slot 4 factory of the inert form runs.
- The guard paths at `0x00774833` and `0x00774A39`.
- How the six event condition opcodes of slots 50 to 55 take effect on a bound
  actor.
- The order of a replayed receiver against the `_onInit` call of the same actor
  is owned by receiver dispatch and was not traced further here.
