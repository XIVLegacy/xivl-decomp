# Battle result visibility

This page joins the routes that decide when a battle result is seen: what a
damage number waits for, what ends a queued result or cast entry before it
shows, how a cast is released, and what a knockout suppresses. The
[combat result element](../net/combat-result-element.md), the
[action queue](action-queue.md),
[chara scheduler release](chara-scheduler-release.md),
[cast selector schedulers](cast-selector-schedulers.md) and
[hit damage schedulers](hit-damage-schedulers.md) own the routes themselves.

## Identity and method

Executable: retail FINAL FANTASY XIV 1.23b `ffxivgame.exe`, build
`2012.09.19.0001`, 15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image
base `0x00400000`. All native addresses are VA. Capstone x86-32 disassembly of
the file-backed PE sections and caller scans for `E8` and `E9` `rel32` targets.
The caller scans do not cover indirect calls. Install counts parse each
`SEDBSCB` with `tools/scb_clip_scheduler.py` under the RES directories of
`tools/vfx_qix_resource.py`. No client ran.

A lane below is one of the 26 action controller buckets of an actor, numbered by
[action class](chara-scheduler-release.md#classes-and-replacement).

## What a damage number waits for

The result names no HP value. Its
[rows](../net/combat-result-element.md#staging) carry a target, a numeric value,
an effect ID and a text ID, and the plate and log line are made by the
[row pass](../net/combat-result-element.md#row-trigger), which staging and the
drain do not start.

| Step | Wait | Tier |
| --- | --- | --- |
| Element ring | One record per per-frame drain pass | STATIC |
| Source actor's lane | The entry must start. Lane 6 runs one entry at a time | STATIC |
| Bank load and scheduler | The entry's scheduler must reach its damage clip, log clip or `cft` select clip | STATIC |
| Receiver update | A `0x11` or `0x19` record counts `10.0 / f` of the update argument down, others drain in the next update ([result drain](hit-damage-schedulers.md#result-drain-0x007c21b0)) | STATIC, unit UNPROVED |
| Actor event queue | Event `0x59` reaches the source element when the queue drains | STATIC |

A property update takes another route. The `0x0137`
[SyncMemory route](../net/actorimpl-receiver-dispatch.md#native-0x0137-syncmemory-route)
hands the payload to the actor's Lua implementation inside the receive call,
with no element ring or scheduler between. INFERRED: an HP value sent with a
result reaches the client's work fields before the damage number of that result
appears. When a gauge widget redraws from those fields is UNPROVED.

## One lane 6 entry per source

STATIC. A packet result classifies with fallback 6, so its action class is 6
unless the effect ID has one of the
[reserved types](../net/combat-result-element.md#classifier). The entry goes to
the source actor. Lane 6 has a
[limit of 1](chara-scheduler-release.md#limits-and-tick-order): on the next
limit pass after a second entry arrives, the older running entry is marked
ended and stopped. The limit pass is skipped while the actor float `+0xB30`,
the [posture timer](locomotion-selection.md#guarded-posture-selection-and-commit),
is above 0.

INFERRED. A second class 6 result from one source ends the animation of the
first. An ended entry is released by event `0x58`, which runs the
[header without rows](../net/combat-result-element.md#row-trigger). The plates
and log lines of the first result are therefore lost when its clips had not yet
posted event `0x59`.

## What ends a queued result or cast entry

STATIC. `0x00844C40(lane)` writes state 2 to every entry of a lane that is not
already in state 2 or 3, pending entries included. A state 2 entry is stopped
and deleted, and a pending one never starts. Its direct callers are
`0x0065C470` (lane 6), `0x0065AF10` (lanes 8 and 9, the two cast lanes),
`0x00665140` (both), the thunk `0x0065B030` (lane 6, no direct caller) and the
arm at `0x00663025..0x00663036` of the actor scene receiver `0x00662D30` (both).

| Trigger | Route | Lanes |
| --- | --- | --- |
| Position record `0x25` (warp, forced placement) | arm `0x00663017`, see [arrival position](zone-arrival-and-loading-release.md#position-and-heading) | 6, 8, 9 |
| Posture phases 1 to 11 of dispatch table `0x007C1CDC` | each handler calls `0x0065C470` and `0x0065C360` (`0x0065AF10`) | 6, 8, 9 |
| Death updater `0x007BADE0` | `0x007BAEA3`, `0x007BAEAC` | 6, 8, 9 |
| Idle bank kind request `0x00665140` from posture handlers | [idle bank selection](idle-bank-selection.md) | 6, 8, 9 |
| [Idle bank per-tick apply](idle-bank-selection.md#writers) `0x006B9600`, requested kind 0 not yet applied while lane 6, 8 or 9 holds an entry | `0x006B9647`, `0x006B9650` | 6, 8, 9 |
| Cast lane watchdog of `0x00845430`, over 900 ticks | `0x00845D50` | 8, 9 |

The posture phases include first selection (1), leaving the field state for
states 11 or 13 and back (2, 3), battle engage and disengage (4, 5), the craft
posture (6, 7) and mounting and dismounting (8, 9). The handlers of phases 10
and 11 were not named.

STATIC. The per-tick apply takes that arm when `0x00660510` returns false, which
happens only for requested kind 0 with a nonempty lane. It then keeps the old
kind for another countdown, so a later pass ends new entries too.

NOT FOUND: a client route that ends a cast lane because the actor moves. The
direct caller scans above show no movement routine. Indirect calls and indirect
writers of the entry state were not searched.

INFERRED. A main state change on the source of a result ends that result, with
the same loss of plates and log lines as above. The
[engage handler](locomotion-selection.md#battle-activation-and-deactivation-phases)
repeats the two calls on each visit of subphase 2, and the disengage handler on
each visit of subphase 1, so a result that arrives while the transition waits
there is ended too. Neither handler waits for lane 6 to drain before ending it.

## Cast start, completion and interrupt

OBSERVED.
`xivl-captures:studies/battle-result-backfit/derived/battle-result-rows.csv`
holds 22 rows with selector high byte `0x6F`. Each is followed, later in the
same capture, by a result of the same source:

| Start selector | Next selector | Rows |
| --- | --- | ---: |
| `0x6F000003` (`cast_gen_1`) | `0x01...` (`mgc`) | 5 |
| `0x6F00000B`, `0x6F00000C` (`cast_mon_11`, `cast_mon_12`) | `0x21...` (`wss`) | 13 |
| `0x6F000003` | `0x7F000002` (`cast_stop_1`) | 1 |
| `0x6F00000B` | `0x7F000063` (`stop_mcast`) | 3 |

The four `0x7F` rows have effect ID 0 and numeric value 0. The
[name tables](cast-selector-schedulers.md#name-dispatch) give the scheduler
names.

The start selector enters lane 8 and holds at its
[chant wait](cast-selector-schedulers.md#chant-wait-and-release). The completion
and interrupt selectors enter lane 6.

### Monster completion

MEASURED. 594 of the 601 files matching
`client/chara/mon/*/act/*/wss/base/*` hold a `main` scheduler with 18
RaptureCancelChantSyncClip records at frame 0, each with `D+0x10` = 1, naming
`cast_mon_11` to `cast_mon_19` and `cast_mon_21` to `cast_mon_29`. All 188
`cast_mon_` schedulers of `client/chara/mon/*/act/emp_emp/bid/base/*` hold a
RaptureChantSyncClip. The seven files without the records are m050 `2sw_emp`
0001 to 0003, m505 `emp_emp` 0004 and 0005, m851 `emp_emp` 0010 and m911
`swd_sld` 0010.

INFERRED. A monster's completion result releases its own chant with value 1
when its weaponskill `main` starts, so the server needs no separate release.

### Player completion

MEASURED. No file of `client/chara/pc/*/act/*/mgc/base/*` (720),
`client/chara/pc/*/act/*/wsc/base/*` (585), `client/vfx/mgc/*` (181) or
`client/vfx/wsc/*` (137) holds the class name `RaptureCancelChantSyncClip`.

STATIC. The [queue join](cast-selector-schedulers.md#queue-join) acts inside one
lane, and a class 6 completion entry does not share a lane with a class 8 chant.
A RaptureActionSelectClip named `mag_r<N>` or `mag_l<N>` in the completion's own
scheduler releases the chant instead. It inserts a class 8 or 9 entry on the
caster, and the join writes N into the held chant.

MEASURED. 711 of the 720 `mgc/base` files and 85 of the 137 `client/vfx/wsc`
files hold such a clip. The
[completion release](cast-selector-schedulers.md#completion-release) section owns
the route, the refusal cases and the clip names.

## Knockout

STATIC. The actor bytes `+0xB3C`, `+0xB3D` and `+0xB39` are the death phase
`S+0x5AC`, the posture phase `S+0x5AD` and the committed state `S+0x5A9` of the
posture object at actor `+0x590`.

- A nonzero death phase, or a posture phase from 1 to 13, makes the
  [motion start](hit-damage-schedulers.md#guard-and-brace-motion-0x007bb990)
  `0x007BA0E0` return false, so the actor plays no damage, guard or brace
  motion.
- A nonzero death phase makes the
  [result drain](hit-damage-schedulers.md#result-drain-0x007c21b0) skip the row
  packing of its auto attack container.
- The death updater ends the knocked out actor's own lanes 6, 8 and 9. It does
  not end entries on the attacker's lanes.

INFERRED. A knockout ends the target's own casts and results in flight. The
death motion waits on the target's motion list and cast lanes
([death gate](locomotion-selection.md#ko-pose-request)), and no
term of that gate waits for an attacker's hit frame. A knockout state sent at
once after the killing result can start the fall before the hit lands. The
number still shows if the attacker's entry survives.

[Fall progression](locomotion-selection.md#fall-progression-and-return-to-field)
owns the death poses and the return to the field.

## Server guidance

These follow from the sections above. None was executed against a client.

- Send one class 6 result per source for one action, with all targets as rows.
- Leave the first result's clips time to run before another class 6 result from
  the same source. The needed time depends on the bank and is not a constant.
- Do not change the source's main state, or place it, while its result still has
  to show. This covers disengaging right after a killing blow.
- Start a cast with a `0x6F` selector and end an interrupted one with
  `0x7F000002` (players) or `0x7F000063` (monsters).
- An HP value sent by property packet is not held back for the damage number.
  Time that packet if the two should agree.

## Open

- What releases a cast whose completion bank names `Empty` or `mag_gm` or holds
  no select clip.
- Whether a stopped entry's scheduler can still fire a clip that had not begun.
- The time between a result and its hit frame for player banks.
- The handlers of posture phases 10 and 11.

## Reproduction

Disassemble `0x00844C40`, `0x0065C470`, `0x00665140`, `0x0065AF10`,
`0x00663017..0x00663063`, `0x006B9600..0x006B966A`, `0x00660510..0x0066056C`,
`0x007BA0E0..0x007BA138`, `0x007A4100`, `0x00845470..0x00845D5E`, and scan `.text` for calls to
`0x00844C40`, `0x0065C470`, `0x0065C360` and `0x00665140`. Read the dwords at
`0x007C1CDC`. For the captured pairs, sort the rows of the named CSV by capture,
wire index, subevent index and row index, and take the next row of the same
source after each `0x6F` row. For the install counts, search each file for the
class name, then parse the matching weaponskill banks.
