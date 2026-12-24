# Push condition containment and enter and leave edges

The client itself tests the local player against circle (s2c `0x016F`) and fan
(s2c `0x0170`) push conditions. The test lives in the CharaElement of the actor
that owns the condition. Each element update compares positions, and a change of
the result calls the Lua actor, which raises the gate byte and starts the push
event. Trigger box conditions (s2c `0x0175`) take their geometry from a layout
object and arrive through a map object listener instead.

Binary: `ffxivgame.exe`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VA. Instructions, vtable cells and constants were
decoded with Capstone from the file bytes. Zword lookups served only as leads.

Field layouts of the receivers are on
[Push condition receivers](push-condition-receivers.md). The condition object,
status apply and reaction matching are on
[Trigger-box reactions](trigger-box-reactions.md).

## Verdict

| Claim | Tier | Section |
|---|---|---|
| Circle containment is a 3D distance not above the radius and a vertical difference not above the height. No body radius is added | STATIC | [Circle test](#circle-test) |
| A fan adds a strict angle test about the owner heading plus an offset. Both fan floats are radians and the second is a half angle | STATIC | [Fan test](#fan-test) |
| The tested actor is the element at `P+0x17838`, else `P+0x17834` | STATIC for the slots, INFERRED that they hold the local player or its stand-in (the setters' callers were not traced) | [Evaluation](#evaluation) |
| The test runs on every CharaElement update with no timer. Enter and leave fire on changes only | STATIC, INFERRED that one update is one frame | [Evaluation](#evaluation) |
| Destroying the owner element clears the inside bits and runs the edge pass, which reports a leave for each reported shape | STATIC for the calls, UNPROVED that a Lua actor still receives it | [Edge pass](#edge-pass) |
| One actor element holds at most two named circle or fan shapes | STATIC | [Shape slots](#shape-slots) |
| The element edge writes the first circle or fan gate byte `+0x62`, 1 for inside and 0 for outside | STATIC | [From edge to event](#from-edge-to-event) |
| Outwards is payload flag bit 4 (value `0x10`). It moves the start request from enter to leave | STATIC | [From edge to event](#from-edge-to-event) |
| Names beginning `_!` or `_@` start no event. `_@` also moves the player back out | STATIC for the calls, INFERRED that event `0x37` relocates | [Reserved name prefixes](#reserved-name-prefixes) |
| Trigger box enter and leave come from MapObjectForChara slot 5 | STATIC for the chain, INFERRED that layout trigger volumes feed it | [Trigger box](#trigger-box) |
| The start request reaches the server as `0x012D` through the Lua push callback | INFERRED, the script step is not native | [What is sent](#what-is-sent) |
| `MapObjectManager` posts the map object command with box name and actor key | STATIC, INFERRED that it crosses the queue unchanged | [Trigger box producer](trigger-box-volume-and-producer.md#the-listener-that-posts-the-map-command) |

## Shape slots

The circle handler `0x006F2B70` adds the condition and then calls the element
setter at `0x006F2BFF` (`0x0075C4A0` to `0x0058B110`). The fan handler
`0x006F2C30` does the same at `0x006F2CCF` (`0x0075C4E0` to `0x0058B180` and
`0x0058AD10`). The element is the one of the condition owner.

The element keeps two slots of `0x54` bytes at `+0x3B0`, found by
`0x00586810`.

| Slot offset | Content | Circle payload | Fan payload |
| ---: | --- | ---: | ---: |
| `+0x00` | bit 0 active, bit 1 fan, bit 2 inside, bit 3 reported inside | | |
| `+0x04` | name, `0x20` bytes | `+0x13` | `+0x1B` |
| `+0x24` | radius, f32 | `+0x00` | `+0x00` |
| `+0x28` | height, f32 | `+0x08` | `+0x10` |
| `+0x2C` | heading offset, f32 | | `+0x04` |
| `+0x30` | half angle, f32 | | `+0x08` |

A setter reuses the slot with the same name, else takes an empty one. With both
slots holding other names the call stores nothing, so a third shape on one
actor is never tested. Re-registering a name replaces the geometry. The
condition vector still appends a new object, and the name lookups return the
first match, so the flags of the first registration stay in force.

The circle handler reads no payload `+0x04` and, of the flag byte, only bit 4.
The fan handler likewise uses bit 4 and not bits 0 to 3.

The [fan factory layout](push-condition-receivers.md#fan-factory-payload-layout)
maps payload `+0x00`, `+0x04` and `+0x08` to receiver `+0x68`, `+0x6C` and
`+0x70`.

## Evaluation

CharaElement vtable slot 6 (`0x0058DF90`) calls the containment pass
`0x0058B1B0` at `0x0058DFD3` and the edge pass `0x0058AEF0` at `0x0058DFDA`.
Neither pass has a timer, accumulator or movement gate.

For each active slot the containment pass takes the element returned by
`0x004D86B0`, which is `[P+0x17838]` or, when null, `[P+0x17834]`, where `P` is
the element container at `+0x7C`. It casts it to CharaElement, skips the owner
itself, and stores the result in bit 2. An inactive slot or a missing element
stores 0. [Target lock and decide senders](../net/target-lock-decide-senders.md)
reads the same two offsets as the player character (`+0x17838`) and the
controlled player element (`+0x17834`), as an inference. The status byte of the condition is not read, so shapes of disabled
conditions are tested too.

Both positions come from `0x004CFE30`: element `+0x9C`, plus the position of a
parent at `+0x98` when present. The parent rotation is not applied by this
routine. No radius of either actor enters any compare.

## Circle test

`0x005898E0` returns inside when both hold:

| Test | Compare | Locator |
| --- | --- | --- |
| `abs(player.y - owner.y) <= height` | absolute mask at `0x00F62F50` | `0x005899A5` |
| `sqrt(dx*dx + dy*dy + dz*dz) <= radius` | `dy` is included | `0x005899E9` |

The volume is a sphere cut by a horizontal slab.

## Fan test

`0x00589A00` applies the two circle tests first, then:

| Step | Value |
| --- | --- |
| Heading `h` | owner element `+0xAC`, or the parent sum wrapped to pi by `0x004DD8B0` |
| Angle `A` | `h + offset` |
| Forward | `(sin A, 0, cos A)`, from `0x009D63B0` (`fsin`) and `0x009D6280` (`fcos`) |
| Direction | player minus owner with y zeroed, normalized by `0x0058EA30` |
| Inside | `acos(dot(forward, direction)) < half angle` (`0x009DADA0`, compare `0x00589CF2`) |

Heading 0 points along positive z. The total opening is twice the half angle.
The compare is strict. A player exactly above or below the owner gives a zero
direction and an angle of pi / 2.

## Edge pass

`0x0058AEF0` walks both named slots and compares bit 2 with bit 3.

| Bit 3 | Bit 2 | Action |
| --- | --- | --- |
| 0 | 1 | set bit 3, call holder `+0x80` implementation slot 17 (`0x00574C30`) with the name |
| 1 | 0 | clear bit 3, call implementation slot 18 (`0x00574C40`) with the name |
| equal | | nothing |

A player already inside when the shape is stored therefore produces one enter on
the next update, given that new slots start with both bits 0 (INFERRED).

The CharaElement destructor `0x0058E860` (it stores vtable `0x00FA7C50`, and the
deleting destructor `0x00590360` in slot 0 calls it at `0x00590363`) clears bit 2
of both slots at `0x0058E8AD..0x0058E8B8` and calls the edge pass at
`0x0058E8C0`. A shape last reported inside therefore gets a leave call when its
owner element is destroyed. The call goes to the implementation the holder has
at that moment, and a NullActorImpl ignores it.

## From edge to event

LuaActorImpl slot 17 is `0x007596C0` and slot 18 is `0x007596F0` (vtable
`0x00FDFB2C`). The NullActorImpl slots (`0x0075AC30`, `0x0075AC40`) only
return. They call `0x008A4150` and `0x008A41E0`, which reach `0x006ED2D0` and
`0x006ED560` on the self actor with the owner handle and the name.

Both end in `0x006ED140` unless the name is reserved. It does two things:

1. `0x0071D840` writes gate byte `+0x62` of the first non box condition with the
   name: 1 from the enter side (`0x006ED526`), 0 from the leave side
   (`0x006ED686`). No status test applies.
2. `0x0071CA50` takes the first condition with the name. `0x00892900` requires
   its status `+0x58` equal to 1, a non box condition, and flag `+0x60`
   different from the passed value. A match calls the start request
   `0x00898680`.

Flag `+0x60` is payload bit 4 of `+0x10` (circle) or `+0x18` (fan). Clear, it
starts on enter. Set, it starts on leave.

For circle and fan conditions the gate byte is thus the last reported inside
state. The [status apply](trigger-box-reactions.md#status-apply-and-the-transitions-that-fire)
uses it when a status changes:

| Change | Gate 1 | Result |
| --- | --- | --- |
| not 1 to 1 | enter path, after the status write | an inwards condition starts at once |
| 1 to not 1 | leave path, before the status write (`0x00894DD1`) | an outwards condition starts, then the gate is set to 1 again (`0x00894DD6`) |

With gate 0 a status change starts nothing. A new condition takes its status
from a zero filled cell
([status byte](npc-emote-condition-wire.md#s2c-0x0136-status)), so it needs s2c
`0x0136` status 1 before it can start (INFERRED for the run time value).

The Lua native `_isPushing` (`0x00706BA0`, registered at `0x00750957`) returns
slot bit 2 for a circle or fan condition and gate byte `+0x62` for a trigger box.

## Reserved name prefixes

| Prefix | Enter | Leave |
| --- | --- | --- |
| `_!` | When `0x0075C1B0` returns `0x0F` for self, sends message `0x6595`, or `0x65A6` if self byte `+0x15F` is set, through `0x00772650`. Otherwise sets self byte `+0x164` | clears byte `+0x164` |
| `_@` | sends message `0xEA61` | nothing |

Neither prefix writes the gate or starts an event.

The edge pass also pushes the player back on enter for `_@`, and for `_!` when
tested element `+0xF0` is `0x0F` or `0x5B`. This does not depend on condition
status. The tested element keeps a ring of 64 positions at `+0x464`. The element
update writes the current position through `0x005886B0` (call `0x0058E003`) and
advances the index only after a move of more than 0.05 (`0x00FA7AE0`).
`0x00588860` searches the 63 entries before the index, newest first, for one
whose flat distance from the owner exceeds radius + 1.0. Failing that it takes
the farthest one beyond the radius, else the current position. The result is posted to the tested element as internal
event `0x37` (`0x0058B095`). The fan angle is not used here.

## Trigger box

The handler `0x006F2D00` passes no extent to the client test. It creates a
MapObjectForChara at element `+0xB2C` (`0x0075C7D0`, `0x0058BF60`,
`0x00590230`), when none exists, from two values that
[Trigger-box reactions](trigger-box-reactions.md#the-push-condition-behind-the-receivers)
reads as layout selector and instance (INFERRED there). The vtable is
`0x00FA7C8C` and its base is `MapObjectListener`. The volume is therefore
expected to come from that layout instance. The volume and the contact test are
on [trigger box volume and producer](trigger-box-volume-and-producer.md#volume).

Slot 5 of that vtable, `0x007949D0`, takes a kind, an actor key and a name
pointer. A map command arm (`0x0059D543..0x0059D559`) supplies them from
command `+0x04`, `+0x2C` and `+0x0C`.

| Kind | Action |
| ---: | --- |
| 1, 3 | `0x00794880` inserts the actor key. If it was absent, enter |
| 2 | If the key was present, remove it and leave |
| 4 | enter, then leave, without the key set |

Enter runs `0x00588AC0` and `0x00574C50`, which call implementation slot 19.
Leave runs `0x00588AE0` and `0x00574CD0`, which call slot 20. The tag argument
is the first dword of the name. These slots build the
[enter and leave receivers](trigger-box-reactions.md#enter-and-leave-receivers),
which fire `_onReaction` and, for the self actor, write the trigger box gate and
request the start. This is the producer of the slot 19 and 20 calls, and so of
the first trigger box gate write.

The key set is per map object and keyed by actor, not by box name.

## What is sent

The containment code sends nothing itself. `0x00898680` hands the condition to
the Block or NonBlock
[manager](event-base-callback-arguments.md#manager-admission-and-replacement),
which admits it and calls `_onPushEvent` or `_onPushRequest`. A rejected Block
condition is not queued. The script `_onPushEvent` calls `_callServerOnPush`
(`xivl-client-scripts:docs/keyed-treasure-box-registration.md`, generic NPC
behaviour). That native is `0x006E9660`: it looks the name up in actor
`+0x108` and goes through `0x006E5C00` to the
[request builder](npc-emote-event-dispatch.md#native-request-entry) that emits
`0x012D`. No position is added by the containment path.

## Open

- Which actor bodies contact a trigger box. The volume, the meaning of kinds 1
  to 4 and the sender of the map command are on
  [trigger box volume and producer](trigger-box-volume-and-producer.md).
- The path from `_onPushRequest` to a sent message.
- When the element update is skipped.
- Whether the holder still has a LuaActorImpl when the destructor edge pass
  runs.
- Whether any route empties a single shape slot. The clear routine
  `0x005896A0` and its copies `0x0058AC20` and `0x00588440` have no direct call
  and no pointer in the image.
- The meaning of element state values `0x0F` and `0x5B`, and of the message ids.
- No live retail session was observed.
