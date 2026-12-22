# SetEventStatus and event condition status

s2c `0x0136` writes one byte into one event condition of one actor. Value 1
enables a talk, push or emote condition. Every other value disables it. The
packet cannot address notice or command conditions.

The [payload table](../event/npc-emote-condition-wire.md#s2c-0x0136-status)
and the [arrival order](../event/npc-emote-condition-wire.md#apply-and-arrival-window)
against condition packets have their own page. This page covers the apply step,
the stored byte and the code that reads it.

## Input and method

Retail `ffxivgame.exe` 1.23b, `15996808` bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs. Observations come from `ghidra disasm` and
`ghidra x-ref` on the analyzed program, RTTI class reads with zword, and direct
reads of the PE section data. No client ran. Claims are STATIC unless marked
otherwise.

## Decode

The application payload of the tracked samples is 40 bytes. LuaActorImpl slot
48 (`0x00759D20`) applies it at once. NullActorImpl slot 48 (`0x00761A80`)
builds the same receiver and queues it.

- Status `+0x00` and type `+0x04` are copied unchanged (`0x0078DDC0`,
  `0x0078DE00`) to receiver `+0x59` and `+0x58`.
- The name at `+0x05` is read as a C string. The constructor `0x0089D770`
  passes length `0xFFFFFFFF` (`dword[0x00F67298]`) to `0x00447260`, which then
  scans for NUL. Neither step bounds the scan to the payload, so a sender must
  terminate the name.
- Neither decoder reads `+0x01..+0x03`.

Name comparison (`0x00445D20`) requires equal lengths and equal bytes. It is
case sensitive.

## Apply

Receive `0x0089D860` casts the target from `ActorBase` to `NpcBase` and passes
the result to `0x006E67C0` without a null test.

| Type byte | Vector | Condition class family |
| ---: | --- | --- |
| 1 (`byte[0x012C3F7A]`) | actor `+0xE8` | Talk |
| 2 (`byte[0x012C3F7B]`) | actor `+0x108` | Push |
| 3 (`byte[0x012C3F7C]`) | actor `+0xF8` | Emote |
| any other | none | no effect |

The test order is 1, 3, 2. None of the three vectors holds notice or command
conditions.

- Notice conditions are registered at actor `+0x60` on a `DirectorBase` and at
  `+0x118` otherwise ([receivers](../event/status-condition-receivers.md)).
- `SetCommandEventConditionReceiver` (receive `0x0089D4F0`) casts its target to
  `MyPlayer`, and its apply `0x006F1C20` appends at `+0xFC` (`0x006F1CC8`).
  `MyPlayer` does not derive from `NpcBase`, so types 1 to 3 cannot reach it.

- `0x0071CA50` walks from the start of the vector and returns the first name
  match. Later conditions with the same name are not updated.
- A name with no match has no effect. Nothing stores the status for a condition
  registered later.
- For types 1 to 3 on an actor that fails the cast, the lookup reads through a
  vector at address `0xE8`, `0xF8` or `0x108`. That is a read of unmapped low
  memory, so it faults. Other types return first.

The apply is condition virtual slot 9 (`+0x24`), called with the context, the
actor and a pointer to the status byte.

| Leaf vtables | Slot 9 | Effect |
| --- | --- | --- |
| TalkBlock `0x01056F44`, TalkNonBlock `0x01056F78`, EmoteBlock `0x01056D60`, EmoteNonBlock `0x01056D94` | `0x00899050` | Stores the byte at `+0x58`. Nothing else. |
| PushBlock `0x01056EDC`, PushNonBlock `0x01056F10` | `0x00894D30` | Stores the byte and, when it changes to or from enabled, can apply enter or leave work. |

The push edge rules and their gate byte `+0x62` are in
[trigger box reactions](../event/trigger-box-reactions.md#status-apply-and-the-transitions-that-fire).

## Stored state

The base condition constructor `0x00891FB0` copies `byte[0x0134C3FD]` to
`+0x58` (`0x00891FF3`). Direct calls to it come from the Command, Emote,
Notice, Talk and Push constructors (`0x0089908D`, `0x0089925D`, `0x0089959D`,
`0x0089976D`, `0x008928AD`). The OwnerAbsence constructor also calls it
(`0x00899BCD`) and repeats the copy (`0x00899C01`). The cell is in the part of
`.data` with no file bytes, and the two references to its address are those
reads.

INFERRED from that: a newly registered condition holds 0 and is disabled.

Every status matcher traced compares `+0x58` with `byte[0x012C3F77]`, whose
image value is 1. No traced reader distinguishes 0 from 2 or any other value.

## Readers

| Reader | Condition chosen | Status test |
| --- | --- | --- |
| `_executeTalk`, `_canExecuteTalk` through `0x00720730` and `0x0071DF30` | newest enabled talk condition, name ignored | required |
| `_executeEmote`, `_canExecuteEmote` through `0x00720810` and `0x0071D1D0` | newest enabled emote condition with id equal or `0x0FFF` | required |
| `_isTalkable` `0x00706AA0`, `_isEmotable` `0x00706AE0`, `_isPushable` `0x00706B20`, through `0x0071DE70` and `0x0071DA00` | any enabled condition in the talk, emote or push vector, name and id ignored | required |
| Push start request matchers `0x00892900` (circle, fan) and `0x00892930` (trigger box) | see [trigger box reactions](../event/trigger-box-reactions.md) | required |
| Kick apply `0x006EE680`, type 1 | newest enabled talk condition (`0x006EE868`), name ignored | required |
| Kick apply `0x006EE680`, types 2, 3 and 5 | first name match (`0x0071CA50`) | not tested by `0x006EE680` |

The three `_is` natives search the actor they are called on (`this`). Each
returns false when its first argument does not have variant tag 4
(`0x0071DEAB`). Their names come from the registration functions `0x007503E0`,
`0x00750530` and `0x00750680`.

A Kick of type 1 on an actor with no enabled talk condition gets a null result
from `0x00720730`. The call at `0x006EE8F7` passes it to `0x00895D20`, which reads
through it at `0x00895D25` with no null test. This applies when the path reaches the
lookup: the cast of the actor succeeds and its byte `+0x5C` is nonzero
(`0x006EE842..0x006EE84C`). No client run exercised it.

The [ferry kick crash page](recomp-ferry-kick-crash.md) records a type 5 Kick
that faulted the same way through a name miss. A `0x0136` with type 5 cannot
repair such a miss, because `0x006E67C0` returns on that type.

## `_canExecuteTalk` and `_canExecuteEmote`

Both names are registered next to thunks `0x006DE6B0` and `0x006DE6C0`
(`0x00730D87`/`0x00730E39` and `0x00730ED7`/`0x00730F89`), which jump to player
virtual `+0xC0` and `+0xC4`. The MyPlayer cells `0x00FD791C` and `0x00FD7920`
hold `0x00704B60` and `0x00704C80`.

Each returns false unless all of these hold:

- the player byte `+0x5C` is nonzero
- the target byte `+0x5C` is nonzero and target byte `+0x5D` is zero
- the matching rule in the table above finds an enabled condition

For a NonBlock condition (slot 7 returns 0) the result is then true. For a
Block condition it is the result of `0x00893320` on the manager at player
`+0xF8` with the byte from condition slot 8. That function returns false when
manager byte `+0x1E` is nonzero. Otherwise it returns true when the manager has
no current record at `+0x08`, or when the new byte is greater than the byte
`0x00892530` returns for that record.

Unlike [`_executeTalk` and `_executeEmote`](../event/npc-emote-condition-wire.md#native-match),
the two predicates do not test player `+0x128` and `+0x12C`. Neither predicate
sends anything.

## Capture corroboration

`xivl-captures:derived/payload_samples.json` holds s2c `0x0136` samples with
types 1 and 2 and statuses 0 and 1. Most names in that file are zero filled by
the [sampler scrub](https://github.com/XIVLegacy/xivl-captures/blob/main/docs/pcap-decoding.md#payload-sample-scrubbing),
so those zeros do not show that retail sent empty names. Bytes `+0x25..+0x27`
vary between samples. The client's C string read stops before them when the
name is shorter.

[Guildleve search point actor](https://github.com/XIVLegacy/xivl-captures/blob/main/docs/guildleve-search-point-actor.md)
records a retail spawn in which the conditions arrived first and `0x0136`
records then enabled `talkDefault`, `pushCommandIn` and `pushCommandOut`.

## Implementation requirements

- Register talk and emote conditions before the actor's Lua implementation is
  bound. Later registrations are
  [dropped](../event/npc-emote-condition-wire.md#apply-and-arrival-window).
- A status sent to a bound actor without a matching condition is lost. Before
  binding, queued conditions apply ahead of queued statuses.
- Send status 1 for each talk, push or emote condition that should work.
- Keep condition names unique per actor and type.
- Do not send types 1 to 3 to an actor that is not an `NpcBase`.

## Not established

- Writes to `byte[0x0134C3FD]` or to condition `+0x58` through computed
  pointers were not excluded.
- What target selection, the cursor or interaction markers read from these
  vectors was not traced.
- No s2c removal of a single condition was found or exhaustively excluded.
- The server's reasons for choosing a status value are not client facts.
