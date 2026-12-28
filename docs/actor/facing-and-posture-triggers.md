# Facing and posture triggers

This page says which input turns a head or body, seats an actor, draws a
weapon or hides an actor, and whether the server has to send a packet for it.
It records three native facts that the mechanism pages did not have: when a
target change turns the local head, which event end resets actors, and what
decides between a seat and the ground.

## Identity and method

Executable: retail FINAL FANTASY XIV 1.23b `ffxivgame.exe`, 15996808 bytes,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
image base `0x00400000`. Addresses are VAs. Instructions were decoded with
Capstone and zword over the file-backed sections. Direct callers were found by
scanning for rel32 `call` and `jmp` targets and for absolute dwords. Nothing
here was observed in a running client. STATIC means read from instructions or
data. INFERRED means concluded from a STATIC read and an untraced assumption.
UNPROVED means no evidence addresses it.

## Trigger table

| Effect | What triggers it | Server packet needed | Tier |
| --- | --- | --- | --- |
| Head look at the own target | A changed target. The client turns its own head only while the container override pointer is null ([target look-at](#target-look-at)) | Yes in an ordinary session, `0x00DB` or `0x00D3` with the player as source | STATIC for the branch, INFERRED for the session |
| Head look on another actor | s2c `0x00D3`, `0x00DB` to `0x00DF`, or a script native ([look-at records](chara-look-at-consumers.md#server-feed)) | Yes, or a script the server runs | STATIC |
| NPC turn and look on talk | The talk script ([talk turn](#talk-turn)) | No turn packet. The server runs the event function | STATIC for the natives, INFERRED for the full path |
| Turn motion in place | A turn start with mode 0 or 1 ([turn class states](chara-turn-chase.md#turn-class-motion-states)) | No | STATIC |
| Return to the authored facing | The turn back native, then the [idle facing correction](chara-turn-chase.md#idle-facing-correction) | No | STATIC, INFERRED for the outcome |
| Sit on the ground or a seat | Main state 13 or 11 ([sit](#sit)) | Yes, s2c `0x0134` | STATIC for the state routes, INFERRED for the packet |
| Stand from sitting | Main state 0. Local movement while seated requests it | Yes, s2c `0x0134` | INFERRED |
| Inn bed pose at a logout | The bed script ([sleep and rest](#sleep-and-rest)) | None identified, the inn script calls none | STATIC for the script calls |
| Lying pose at an inn login | A dream code of `0x15` or above ([inn login pose](inn-login-pose.md)) | Yes, s2c `0x01A7` before the bind | STATIC for the selector |
| Weapon draw and sheathe | A posture change between main states 0 and 2 ([weapon](#weapon-draw-and-sheathe)) | Yes, s2c `0x0134` | STATIC for the client chain, INFERRED for the packet |
| Actor fade and hide | Spawn, camera distance, occlusion, script and state inputs ([visibility](actor-visibility.md)) | Only for the inputs listed there | STATIC |

## Target look-at

STATIC. The `TargetElement` select routine `0x00562D30` returns early for an
unchanged target (`0x00562D9E`). Otherwise it calls `0x004D7430` on the
element container G (`0x00562DA7`), which returns true when the dword at
`G+0x17838` is nonzero. A true result jumps past the look-at call
(`0x00562DAE`). A false result casts the element at `G+0x17834` to
`CharaElement` and calls `0x00589290` with the new target identity, or
`0xC0000000` for no target, and weight 1.0 (`0x00562DC0..0x00562DEE`). That is
the entry the `0x00DB` receive case uses, so it writes look-at slot 1 at
priority `0x64` ([records](chara-look-at-consumers.md#look-at-records)).

The [state-ID setter](../net/state-id-transition-helper.md) fills
`G+0x17838` from the actor key of a container message of kind 2. INFERRED: that
is the own actor and the pointer is set in an ordinary connected session, so a
target change does not turn the local head by itself. The client sends c2s `0x00CD` on that change
([select](../net/target-lock-decide-senders.md#select-0x00562d30)), and the
head turns when the server answers with a look-at opcode. Which opcode retail
answered with, and when, was not established.

STATIC. A scan for direct `call` and `jmp` targets reaches the workers that
write or cancel a look-at record only from the script natives, the six server
opcodes, the call above and the
[event cancel reset](#reset-when-an-event-is-cancelled). No writer driven by
the distance to another actor was found in that set. Indirect calls and other
stores to the record memory were not scanned. Cut and scheduler clips
reach the actor controller by their own routes
([look-at clips](../resource/cut-scheduler-clip-payloads.md#mode-1-angle-vector)).

## Talk turn

The NPC event scripts turn the NPC themselves. The
[NMRush guide contract](https://github.com/XIVLegacy/xivl-client-scripts/blob/7faa100/docs/nmrush-guide-director-contract.md)
reads the inherited `startCliantTalkTurn(mode, partner)` helper:

| Mode | Look-at calls | Body turn |
| ---: | --- | --- |
| 1 | `_lookAtCharacter(partner, 1)` | `_turnDir` and `_waitForTurning`, only when the bearing is outside -1.047 to 1.047 radians |
| 2 | `_lookAtCharacter(partner, 1)`, then `(partner, 0.25)` | None recorded |

Mode 0 occurs at script call sites and was not read. `finishCliantTalkTurn`
calls `_turnBack` and `_cancelLookAt`. Some event methods return without
calling it, for example the numeric answer 1 of the
[Imperial Devices follow-up prompts](https://github.com/XIVLegacy/xivl-client-scripts/blob/7faa100/docs/grand-company-quest-step-contracts.md).

`_turnDir` reaches the CharaActor with the save flag set: record `0x32` passes
it to the turn start
([turn request](chara-turn-and-field-consumers.md#turn-request)). While the
saved heading flag is set the idle facing correction does not act. The turn
back clears the flag. INFERRED: an NPC whose script skips the finish call stays
turned until another turn, turn back or heading update reaches it.

The script look-at uses slot 0 at priority `0xC8`. A script cancel clears slot
0 only, so a server look-at in slot 1 shows again
([records](chara-look-at-consumers.md#look-at-records)).

### Reset when an event is cancelled

STATIC. `0x007640B0` walks the element map at container `+0x4E4`, skips the
entry whose key equals the dword at `+0x1783C` (the own actor identity), and
for every other entry calls the turn back routine `0x00585EC0`
(`0x0076411A`) and the script look-at cancel `0x00589240` (`0x0076412C`). Its
three direct callers are:

| Call | Routine |
| --- | --- |
| `0x00893CDB` | `ExecutionClientSideBlockEvent` slot 1, `0x00893C80`, under record byte `+0x21` |
| `0x00893E48` | `ExecutionServerSideBlockEvent` slot 1, `0x00893DE0`, under record byte `+0x21` |
| `0x00893C61` | The routine at `0x00893C10`, when its third stack argument byte is 0. No caller of that routine was found |

Both slot 1 routines are on the
[event cancel routes](../event/event-cancel-routes.md). The sibling routines
`0x00893D00` and `0x00893E70`, which also end with `0x00703970`, do not call
`0x007640B0`. So a cancelled block event releases scripted turns and look-ats
on its own, and an event that completes relies on its script.

## Sit

Command 24312 carries the sit request. The variation map is 10001 to main
state 13, 10002 to main state 11 and nil to 0
([catalog](emote-animation-ids.md#id-types)). The command chunk makes no engine
API call beyond its class definition
(`xivl-client-scripts:lua/scripts/command/system/emotesitcommand.calls.json`),
so the posture is INFERRED to change only when the server publishes the state
with `0x0134`. The element state setter `0x00588BA0` has three direct callers,
all server receive arms
([callers](main-state-native-reads.md)).

INFERRED. Local movement in state 11 or 13 runs `_onMoveAtSit`, whose extracted
script candidate requests command 24312 with a nil variation
([lookup and request](../input/chara-selection-producers.md#_onmoveatsit-lookup-and-conditional-command-request)).

State 13 selects idle kind 5, the `cmn/gid` bank. State 11 selects idle kind 4,
the `cmn/sid` bank with the `cbem_sit` motions
([idle kinds](idle-bank-selection.md#idle-kinds-slot-0x33),
[seat entries](locomotion-bank-census.md#seat-entries-and-nested-schedulers)).

### Seat probe

STATIC. For selected state 11, the phase 2 handler calls `0x0065B160` on the
actor (`0x007BC6DA`). A true result keeps 11 and saves the results of actor
virtual `+0x88` and `+0x94` (INFERRED: position and rotation). A false result rewrites the selected byte to 13 (`0x007BC731`).

`0x0065B160` takes the object from actor virtual `+0x130` and jumps to
`0x007D6E90`. The chain `0x007D6E90 -> 0x007D6E30 -> 0x007D6070` casts one
collision ray from the position that the ground queries use:

- the local end points are (0, 0.25, 0) and (0, 0.25, 1.0), from the floats at
  `0x00F63010` and `0x00F54F70`, turned by the actor heading
- the ray uses query word 1 and filter index `0x1E` through `0x007D4CD0`, the
  helper of the
  [ground queries](../resource/footstep-detector-and-ground-material.md#primary-query-inputs-and-scheduling-boundary)
- `0x007D4290` stores the low seven bits of the hit triangle's
  `RaptureAttribute` word, the
  [ground material](../resource/footstep-detector-and-ground-material.md#ground-material),
  and `0x007D6E90` returns true only for a hit with material 2

INFERRED: material 2 marks a seat surface and local +Z is the facing
direction. So state 11 is the seated pose and 13 the ground pose, and a
state 11 actor with no seat within one unit ahead takes the ground pose.

STATIC. The commit copies the selected byte to the committed byte
(`0x007BAC50..0x007BAC5A`). The desired byte stays 11 on the rewrite path, and
the [phase 0 table](locomotion-selection.md#guarded-posture-selection-and-commit)
sends a committed 13 with another desired value to a stand up. UNPROVED:
whether a running client then repeats the stand and sit.

An actor whose committed state is still `0xFF` with desired 11 first installs
state 0, then sits through the same probe.

## Sleep and rest

`ObjectBed.askLogout` moves the player with `_setPosDirInn`, fades in and runs
scheduler 83783680 (`0x04FE7000`)
([inn bed hook](https://github.com/XIVLegacy/xivl-client-scripts/blob/7faa100/docs/inn-bed-client-hook.md)).
OBSERVED: its c001 bank 4071 (`inn_in01`) plays `cbem_bed_in_1` and then loops
`cbem_bed_in_2` ([bank identity](chara-scheduler-release.md#installed-gesture-schedulers)).
The same position native also
[hides the sheathed weapon](../net/s2c-00e4-0135-0176.md#s2c-0x00e4).

No main state for a lying or sleeping pose was identified: the
[idle kind table](idle-bank-selection.md#writers) has none that loads one. The
[lying pose at a login](inn-login-pose.md) is a scheduler motion.

STATIC. The Sleep status uses neither. It replaces the standing idle with
`cbnm_wekid_2lp` or `cbbm_wekid_2lp` and requests the face `cfxf_die`
([status pose and face](status-pose-and-face.md)).

## Weapon draw and sheathe

The chain is: s2c `0x0134` state 2 or 0, the posture phases
[4 and 5](locomotion-selection.md#battle-activation-and-deactivation-phases),
and the weapon clips of the draw and sheathe motions, which write the
[sheathed flag](weapon-slot-attach-and-sheathe.md#flag-bit-13-and-its-writers).

A retail capture shows a forced command request for 21001 followed by
`0x0134` with state 2, and one for 21002 followed by state 0
([study](https://github.com/XIVLegacy/xivl-captures/blob/49e41749e693c6ed06b29b4694b4ddc3baad42a2/studies/c2s-012d-event-start/README.md#combat-stance-request-context)).
That study does not establish a causal pairing.

## Open

- Script talk mode 0, and the bodies of the talk turn helpers beyond the guide
  contract.
- Which packet retail sent back for `0x00CD`, and its weight.
- The meaning of collision material 2. The
  [installed census](../resource/footstep-detector-and-ground-material.md#ground-material)
  lists 2 among the stored values, and no triangle was located or tied to a
  seat.
- Whether the stand and sit repeat happens for state 11 with no seat.
