# Scripted camera control and restore

How events, script natives and cutscenes take the gameplay camera, and what
gives it back. This page also lists two camera settings that reach
`CameraActor` as commands. The [camera input chain](camera-input-chain.md) owns
the context keys and the command receiver. The
[follow and lock page](gameplay-camera-follow-and-lock.md) owns where the
follow and lock cameras place the eye.

Binary: `ffxivgame.exe`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VA. Instructions and constants were decoded with
Capstone over the section mapped file bytes. Script lines are lines of the
canonical decompile whose hashes are pinned in
`xivl-client-scripts:manifests/scripts.json`. `+0xNNN` on its own is a
`CameraActor` offset. No process ran.

## Verdict

| Claim | Tier | Section |
|---|---|---|
| A talk or emote hook locks the camera onto the NPC when `npc_lock` is set, and unlocks it after the server call returns or in the event cancel hook | STATIC for the script, the camera join INFERRED | [Conversation camera](#conversation-camera) |
| `_forceCameraTPSMode(true)` sends command 45, which removes first person. A false or nil argument sends command 16 with key 0 and does not clear that flag | STATIC, the element to `CameraActor` hop INFERRED | [Force third person](#force-third-person) |
| `_aimCameraChocobo` saves the context key and selects key 10. `_cancelAimCameraChocobo` restores the saved key | STATIC, the same hop INFERRED | [Chocobo aim](#chocobo-aim) |
| Player camera input does not leave a key of 8 or above | STATIC | [Chocobo aim](#chocobo-aim) |
| Cut begin saves the eye and focus and stops the context updates. Cut end restores both and keeps the context key | STATIC | [Cutscene takeover](#cutscene-takeover) |
| `cam_tp_turn` and `cam_tplock_limit` reach `CameraActor` as commands 5 and 48 | STATIC for the sends | [Camera settings](#camera-settings) |
| A fade of world geometry between the eye and the character | NOT FOUND | [Obstacles](#obstacles) |

## Command path

The records below are sent by `CameraElement` through `0x004D7980`. The record
number equals the case of the command receiver `0x0061A6C0`
([receiver](camera-input-chain.md#update-pipeline-and-command-receiver)).
INFERRED, as on the [pointer path](camera-input-chain.md#pointer-path): the
record reaches the `CameraActor`. STATIC. Besides the cases on that page, the
receiver table at `0x0061AE48` holds these.

| Command | Effect |
|---:|---|
| 0 | Stores a vector as eye `+0x330` and `+0x310` |
| 8 | Stores a view actor identity at `+0x440` |
| 9 | Passes an identity and four words to the key 10 context |
| 11 | Stores a vector as focus `+0x340` and `+0x320`, then calls slot `+0x08` of the current context |

## Conversation camera

STATIC. `NpcBaseClass._onTalkEvent` calls
`player:_setLockonTarget(self)` when
`desktopWidget:isEventLockonCameraEnable()` is true and
`_setLockonTarget(nil)` otherwise. It then calls `_callServerOnTalk`, and after
that call returns it calls `_setLockonTarget(nil)` and `cancelAllTarget`
([script lines](../net/target-lock-decide-senders.md#the-threads-the-locks-run-on)).
`_onEmoteEvent` does the same around `_callServerOnEmote`
([emote hooks](../event/npc-emote-condition-wire.md#lua-callbacks)).

STATIC. `NpcBaseClass._onEventCancel` also calls `_setLockonTarget(nil)`
(`npcbaseclass.lua:585`) and `cancelAllTarget`, whatever event name it is
given. Which cancel reaches that hook depends on the event record, see
[cancel routes](../event/event-cancel-routes.md#the-cancel-boolean).

STATIC. `isEventLockonCameraEnable` returns `getConfigFlag(5)`
(`widget/desktopwidget_connector.lua:2988-2996`). Work index 5 is Lua group 1
key 5 ([index map](../script/desktop-user-config-reads.md#work-index-map)),
which is `npc_lock`, range 0 to 1, default 1
(`xivl-client-structs:docs/user-config-store-contract.md`, "Group 0, Lua
group 1"). The camera settings widget binds it to `ToggleButton_Camera5`.

INFERRED. There is no separate conversation context. The lock identity turns
key 0 into key 4, or key 2 into key 6, through the
[lock predicate](camera-held-keys-and-lock-aim.md#camera-predicate). The unlock
turns them back. Each change runs the [blend](camera-input-chain.md#blend),
nominally one second. The camera therefore stays on the NPC for as long as the
client waits in the server call, unless the cancel hook or the target element's
[distance unlock](../net/target-lock-decide-senders.md#other-lock-and-select-callers)
releases it first.

With `npc_lock` clear the hook still calls `_setLockonTarget(nil)`, which
removes a lock the player made before talking.

## Force third person

STATIC. `_forceCameraTPSMode` reads one bool and calls `0x0075C740`
(`xivl-client-structs:docs/tutorial-control-native-contract.md`, "Camera
mode").

| Argument | Record | Receiver effect |
|---|---|---|
| true | 45 with 1 (`0x0055C560`) | Sets `+0x448` bit `0x10` (`0x0061AD72..0x0061AD83`) |
| false or nil | 16 with 0 (`0x0055F230`) | Requests context key 0 through `0x00618650` |

STATIC. While bit `0x10` is set, the setter refuses keys 1, 3, 5 and 7
(`0x00618653..0x0061867F`) and the update moves a current first-person key to
third person (`0x00619B8E..0x00619BB3`). The false arm sends no command 45.

STATIC. The other senders of record 45 to the camera are `0x0055EF80` and
`0x0055EFB0`, both with 0. Their only rel32 callers are `0x006A67D4`, in the
`Phase::PhaseGame` constructor `0x006A6770`, and `0x006A6E81`, in its destructor
`0x006A6E10`. The rel32 calls to `0x004D7980` also include `0x005854D6`, which
pushes 45 with no payload. The camera case reads a payload word, so that call is
taken to address another element (INFERRED). The constructor clears the bit at
`0x0061B754`. A scan for the displacement `0x448` in
`0x0060C000..0x00624000` and `0x007F0000..0x007FA000` found no other writer of
bit `0x10`.

STATIC. The inn bed script `ObjectBed.askLogout` calls the native with no
argument before its question (`objectbed.lua:77-78`) and with true when the
answer is 2 or 3 (`objectbed.lua:89-91`). The script holds no later call
(`xivl-client-scripts:lua/scripts/chara/npc/object/objectbed.calls.json`).

INFERRED. After that answer first person stays unavailable until `PhaseGame` is
destroyed or built again, or the `CameraActor` is rebuilt. When the
`CameraActor` is rebuilt was not traced.

## Chocobo aim

STATIC. `_aimCameraChocobo` reaches `0x0055F2B0` with the identity of the named
chara (`xivl-client-structs:docs/tutorial-control-native-contract.md`, "Chocobo
camera"). It sends two records.

1. Record 9 with the identity, the integer 2 and the floats 70.0
   (`0x00FA47DC`), 3.2 (`0x00FA47D8`) and 0.0. The receiver stores them at
   context `+0x04`, `+0x50`, `+0x54`, `+0x58` and `+0x5C` of key 10,
   `CameraActorContextCharaFocus` (`0x0061A938..0x0061A9AA`, `0x007F16F0`,
   `0x007F1700`). The meaning of the four words was not traced.
2. Record 18 with 10.

`_cancelAimCameraChocobo` sends record 18 with 11 (`0x0055F320`).

STATIC. Command 18 is `0x00619EF0`.

| Payload | Effect |
|---|---|
| Any key but 11 | Saves the current key in `+0x438`, then requests the payload key |
| 11 | Writes the saved key straight to `+0x434`, writes 11 to `+0x438`, then calls the setter with the saved key |

The restore writes `+0x434` before the setter compares it. A restored key that
the lock rule does not move therefore starts no blend and runs no entry call.

STATIC. Commands 1, 40, 41, 42 and the family toggle change the key only while
it is below 8 (`0x0061A7E8`, `0x00618BFC`, `0x00618C59`, `0x00618CD8`,
`0x006187FA`). Held camera keys, drags and the wheel leave key 10 in place.

STATIC. There is one saved slot and no guard. A second aim saves 10, so the
next cancel returns to key 10. A cancel with no earlier aim writes 11, as does a
second cancel after one aim. No context is registered under 11. INFERRED: the next update then loads a vtable
from an empty registry entry (`0x006198DE..0x006198EB`) and faults.

STATIC. `PopulaceChocoboLender.visibleChocobo` aims or cancels by its fourth
argument after `self`. The naming pair spans server calls:

| Method | Call |
|---|---|
| `eventTalkMyChocobo` (lines 563-630) | aims |
| `eventAfterChocoboName` (lines 653-719) | cancels |
| `eventCancelChocoboName` (lines 722-750) | cancels |

The barding previews `eventLookChocoboWare` and `eventSelectChocoboWare` aim and
cancel inside one method (lines 848 and 896, and lines 1027, 1075 and 1134).

## Tutorial aim and control locks

The [tutorial aim pair](camera-held-keys-and-lock-aim.md#_aimcameratutorial)
uses the lock record. The camera control lock is a counter that the pointer
handlers test, see
[control count readers](camera-held-keys-and-lock-aim.md#control-count-readers).
Neither one selects a context of its own.

## Cutscene takeover

STATIC. The [cut begin and end routines](../resource/cut-begin-viewport-and-clock.md)
call `0x0060E690` on the camera at container `+0x64`, with 1 from `0x00611D1F`
and with 0 from `0x00611EE8`.

With 1 the routine copies working eye `+0x310` and focus `+0x320` to `+0x350`
and `+0x360`, calls methods of the object at `+0x13C` and sets `+0x448` bit 0. While the bit
is set, the update copies `+0x330` and `+0x340` to the working pair, clears
`+0x460` to `+0x468`, builds the view and jumps past the whole context update
(`0x0061964C..0x00619707`).

With 0 it copies `+0x350` back to `+0x330` and `+0x310`, and `+0x360` back to
`+0x340` and `+0x320`, then clears the bit. It does not write the context key.

INFERRED. After a cutscene the follow camera resumes from the saved eye with
the key and context state it had. The restore is local to the client. When the
character was moved during the cut, the saved pair is at the old place and the
[key 0 focus jump rule](camera-held-keys-and-lock-aim.md#key-0-update) applies.
The [cut camera](../resource/cut-camera-ccb.md) owns what is drawn during the
cut.

## Camera settings

STATIC. `CameraElement` slot 6 `0x005624D0` reads the config store and sends a
record when a computed value differs from the stored one. `v` is the config
value.

| Config read | Sent | Value |
|---|---|---|
| `cam_tp_turn` (`0x004B5190`) | Command 5, rate `+0x1D8` | `v / 100` |
| `cam_tplock_limit` (`0x004B51A0`) | Command 48, first float | `v * 0.5` degrees in radians |
| `cam_tplock_limit` | Command 48, second float | `v * 0.06 + 3.0` |

The two command 48 floats are the key 4 and 6
[dead band and height limit](gameplay-camera-follow-and-lock.md#entry-and-setters)
(send at `0x0056278B..0x005627B2`). The registered default 0 of
`cam_tplock_limit` gives a dead band of 0 and a height limit of 3.0. INFERRED:
these are the live values once the element has sent its first pair.

## Obstacles

The camera moves its eye on a query hit. The
[transform input page](camera-transform-inputs.md) owns the queries and the
[query filter page](camera-collision-query-filter.md) the geometry they admit.
Characters fade by [distance from the camera](actor-visibility.md#camera-distance).

NOT FOUND: a fade of world geometry that hides the character. The camera line
and radius workers `0x00610D60` and `0x00613710` each have one rel32 caller,
on the eye placement path. A string search found `CrossFadeCamera` as a data
table name, which was not traced, and `ObstacleFac`, which is a field of the
[layout sound objects](../resource/layout-sound-objects.md). The render side was
not searched, so this is not proof of absence.

## Server contract

- End every talk and emote event the client starts. The NPC lock otherwise ends
  only through the cancel hook or the distance unlock.
- Talk and cutscenes need no camera packet. The client selects and restores the
  camera itself.
- Run `eventAfterChocoboName` or `eventCancelChocoboName` once after each
  `eventTalkMyChocobo`. Do not run either one without it.

## Open

- The meaning of the key 10 words and how that context frames the actor.
- When the `CameraActor` is rebuilt.
- Whether the cut camera draws through `CameraActor` while bit 0 is set.
- Live retail behavior.
