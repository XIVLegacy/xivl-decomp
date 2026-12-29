# Status movement flags and movement lock timers

This page records two things that stop a chara from moving on the client. One
is a byte of flags that the client derives from a 20-slot status id array on the
actor. The other is a pair of countdown timers in the movement helper. It also
records how a status message reaches the array.

Binary: `ffxivgame.exe`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VA. Instructions, table cells and constants were
read with Capstone from the file bytes. Zword and the Ghidra CLI served only as
leads.

`C` is the CharaActor, `H = C+0xBF0` its movement helper, `S = C+0x590` its
posture state and `A = C+0xB50` the status array object. A delta unit is the
unit of the [slot-142 timestep](chara-turn-chase.md#delta-unit).

## Verdict

| Claim | Tier | Section |
|---|---|---|
| Slot 142 rebuilds five flag bits in byte `C+0xB7D` from the 20 u16 ids at `C+0xB54` on each call that reaches `0x00667F59` | STATIC | [Flag bits](#flag-bits) |
| The ids are status wire ids. Petrification, Stun, Sleep, Flee, Bind, Stealth and four other ids or id blocks are tested | STATIC for the ids, names from `xivl-client-data` | [Ids and flags](#ids-and-flags) |
| Bit `0x04` stops local input movement and bit `0x08` stops the local turn | STATIC | [Flag readers](#flag-readers) |
| Bit `0x02` suppresses the periodic position report | STATIC | [Flag readers](#flag-readers) |
| Bit `0x10`, the Stealth ids, is the walk-only `lock` input of the locomotion selector | STATIC | [Flag readers](#flag-readers) |
| Each s2c `0x0177` and `0x0179` queues all 20 ids on the target actor, and a later drain copies them to the array | STATIC | [Array writers](#array-writers) |
| Sleep, Flee, Stun and Petrification stop the local player's movement, turning and position reports. Bind, Fixation and Spiritsong stop only the displacement | STATIC | [Effect on the local player](#effect-on-the-local-player) |
| `H+0x1CC` and `H+0x1D4` are movement lock timers in delta units that force the requested level to 0 | STATIC | [Lock timers](#lock-timers) |
| Entering main state 2 starts a 100 unit timer that holds a chasing remote actor at level 0, about 84 delta units at the raised time scale | STATIC for the path, INFERRED that `0x0134` supplies that state | [Lock timers](#lock-timers) |
| `RaptureClientMoveStopClip` writes `H+0x1CC` and `RaptureServerMoveStopClip` writes `H+0x1D4` | STATIC | [Lock timers](#lock-timers) |

## Flag bits

`0x007A3120` receives `A` at `0x00667F59`. It clears bits 0 to 4 of `A+0x2D`
(`0x007A3128`), walks the 20 u16 ids from `A+4`, and sets bits as it goes.
`A+0x2D` is `C+0xB7D`.

### Ids and flags

Names are the `status_names.csv` rows of
[xivl-client-data](https://github.com/XIVLegacy/xivl-client-data/blob/eeae68163efb2e91b37d6c84fcfa78c43ebcc3a3/derived/status_names.csv)
for the sheet key `200000 + id`, the
[wire translation](status-wire-translation.md) for ids at or below `0x8000`.

| Wire ids | Sheet keys | Named row in the block | Flag bits |
|---|---|---|---|
| `0x6D60` to `0x6D69` | 228000 to 228009 | Sleep (228001) | `0x01` `0x02` `0x04` `0x08` |
| `0x6D7E` to `0x6D87` | 228030 to 228039 | Charm (228031) | `0x01` |
| `0x6D88` to `0x6D91` | 228040 to 228049 | Flee (228041) | `0x02` `0x04` `0x08` |
| `0x59DC` | 223004 | Petrification | `0x02` `0x04` `0x08` |
| `0x59E7` | 223015 | Stun | `0x02` `0x04` `0x08` |
| `0x5A49` | 223113 | Spiritsong | `0x04` |
| `0x6D6A` to `0x6D73` | 228010 to 228019 | Bind (228011, 228013), Fixation (228012) | `0x04` unless `0x5A26` is present |
| `0x5A26` | 223078 | Enduring March | none, it cancels the Bind block |
| `0x5AA1` to `0x5AA4` | 223201 to 223204 | Stealth I to IV | `0x10` |

The Bind rule is evaluated once after the walk (`0x007A3242..0x007A3267`): bit
`0x04` is set when any of the other bit `0x04` ids was seen, or when a Bind id
was seen and Enduring March was not. Bit `0x08` is set inside the walk
(`0x007A320E..0x007A3227`) for Petrification, Stun, Sleep and Flee. Bits `0x01`,
`0x02` and `0x10` are set at `0x007A31B9`, `0x007A31D1` and `0x007A3232`.

## Flag readers

No reader of bit `0x01` was found. Its accessor `0x007A30D0` has no caller.

| Bit | Reader | Effect |
|---|---|---|
| `0x02` | `0x007AA778` in `0x007AA710` | The [position report](position-report-cadence.md#actor-gates) is suppressed, and `0x007AFD90` forces the local requested level to 0 |
| `0x04` | `0x007B6EFB` | The local player's input displacement is not added |
| `0x04` | `0x007A7944` in `0x007A78E0` | The local player's controller position is not stored to the actor |
| `0x04` | `0x007ABC62` | A movement component is zeroed |
| `0x08` | `0x007A7A60` | The local player's rotation is not stored |
| `0x08` | `0x007AAE55`, `0x007AA870`, `0x007B154C`, `0x007B1BFE` | Turn and target-facing updates are skipped |
| `0x10` | `0x007A3110`, called at `0x006612AC` and `0x00667F60` | The [selector](locomotion-selection.md#selector-0x00661270) holds the actor at walk or idle |

`0x00667F60` also copies bit `0x10` into bit 3 of byte `C+0x1554`.

`0x007BA190` keeps the two
[poison bits](status-pose-and-face.md#poison-effect) `0x20` and `0x40` in the same
byte.

### Effect on the local player

STATIC. Sleep, Flee, Stun and Petrification set `0x02`, `0x04` and `0x08`: the
requested level is 0, nothing is displaced or turned, and no position report is
sent. Bind and Fixation, unless Enduring March is present, and Spiritsong set
only `0x04`: the displacement is dropped while turning and reports continue.
Charm sets only `0x01`. Heavy and Doom set no flag. Stealth limits the actor to
walk or idle.

INFERRED: a bound player who holds a direction runs in place. A bound player on
auto-run can still turn and still release it, because the
[auto-run turn routine](auto-run-latch.md#per-frame-update) does not test these
flags.

## Array writers

STATIC. The live writers are the two drains of the
[state ring](part-break-state-drain.md#ring-layout-and-drain-rule) at `C+0x1110`,
`0x007BF2E0` and `0x007BF4D0`:

1. The map `0x0177` and `0x0179` status messages reach the element apply
   `0x00588D20`, which posts command `0x39` with a serial and command `0x3C`
   with all 20 ids ([status wire translation](status-wire-translation.md)).
2. Command arm `0x3C` (`0x006638E0`) calls `0x007B44C0`, which queues a type 5
   ring entry with the 20 ids. It never applies the ids at once.
3. A drain copies the ids to `C+0xB54` through a pointer
   (`0x007BF6B0..0x007BF6CF` in `0x007BF4D0`) and then calls `0x007BA190` once,
   which sets the [status pose and face](status-pose-and-face.md).

The route does not test whether the actor is the local player, another player or
a monster. Its early refusal is the
[actor virtual at `+0x268`](../net/part-break-drain-gates.md#the-actor-virtual-at-0x268).
The flags follow in the same update when the delay drain applies the entry,
because `0x00667F16` runs before `0x00667F59`. A queued entry can wait up to a
nominal 10 s after the last publication that armed the
[delay](part-break-state-drain.md#the-delay-drain). Until then the client does
not stop the actor.

The other writers are these.

- The constructor `0x007A60B0` (call `0x0065F2D9`), which zeroes the 20 ids.
- The actor command arms `0x43` (`0x006639A4`) and `0x44` (`0x006639CD`), which
  call `0x007A30A0` to copy 20 u16 values. Arm `0x43` then calls `0x007BA190`.
  No live sender of either command was found.

Commands `0x43` and `0x44` come from `0x005856C0` through `0x004D7980`. The other
direct calls of `0x004D7980` pass a constant command, or a register that holds
0, 1, 5, 6, 7 or 9, and the one jump thunk to it (`0x0059C8E0`) has no reference.
`0x005856C0` is called only from `0x00587130`. `0x00587130` has no call or jump
site and its address occurs nowhere as a dword, as the
[combat result element finding](../net/combat-result-element.md) records.

`0x007A3080` and `0x007A3090`, which also take `A`, are bare returns, and
`0x007BC100` jumps to `0x007BA190`.

Byte `C+0xB7C` (`A+0x2C`) gates the pose routine and not the flags. The
constructor sets it to 1. Command `0x45` (`0x006639EF`) also writes it. The
poster `0x00585740` has one call, at `0x006ACA52`, which passes 0 for each of a
pool of 15 actors that the client makes itself.

OBSERVED. `xivl-captures:derived/payload_samples.json` holds `0x0177` samples
with Stun `0x59E7`. The retained samples hold no Sleep or Bind id.

## Lock timers

The slot-142 timer `0x007A4B60` lowers `H+0x1CC` and `H+0x1D4` by the time scale
`H+0xF8` times the delta while each is positive. A value of -1.0 (`0x00F62F80`)
is off. `0x007AFD90` forces the requested level to 0 while the timer that
applies is positive:

- for the local player, when the report suppressor `0x007AA710` is true, which
  includes both timers
- for any other actor, `H+0x1D4` when bit 2 of `H+4` is set and `H+0x1CC`
  otherwise (`0x007AFE95..0x007AFEBF`)

The same test is offered as the accessor `0x007A45D0`. The routine `0x007A4900`
picks the timer the other way round (`H+0x1CC` for the local player) and has no
reference. Bit 2 of `H+4` is set at the end of each chase step when the mover
state `H+0x84` is not the hold state 3 (`0x007B63A9`), and the movement helper
reset clears it. No other traced instruction writes it, and the chase does not
run for the local player, so `H+0x1D4` does not suppress that player's reports.

| Writer | Value | Reached from |
|---|---|---|
| `0x007B0700` (`H+0x1CC`) | the integer argument, in delta units | `0x0065ED30`, called at `0x008284A9` by slot 1 of the `RaptureClientMoveStopClip` table (cell `0x01028CE0`) |
| `0x007B0720` (`H+0x1D4`) | the integer argument, in delta units | `0x0065ED60`, called at `0x00828775` by slot 1 of the `RaptureServerMoveStopClip` table `0x01029734` (cell `0x01029738`) |
| `0x007C11AE` (`H+0x1D4`) | 100.0 (`0x01042F88`) | the [posture update](locomotion-selection.md#posture-inputs-and-selected-machine) on entry to desired main state 2 |
| `0x007B149C`, `0x007B14B9` | -1.0 on both | posture routine `0x007B1420` (call `0x007C1BE3`) |
| `0x007A7570`, `0x007AB250` | 0 on both | movement helper reset |

Thunks at `0x0065D6F0` and `0x0065D700` also reach the two clip setters and
have no reference. The two clip classes split the work: the client clip writes
the timer that the local player and a remote actor that is not chasing test,
and the server clip writes the timer that a chasing remote actor tests. The
[cast selector schedulers](cast-selector-schedulers.md) hold both clips.

A remote actor whose chase runs while `H+0x1D4` is positive after it enters main
state 2 slows to a stop and keeps level 0 until the timer ends, then the chase
continues. The same entry commits the state right after the store
(`0x007C11BD`), and the commit opens a
[catch-up window](remote-actor-auto-move.md#catch-up-multiplier) of 150 units.
The lock timers fall by the time scale, which rises from 1.0 to 1.2 in the
first 2.5 units, so the 100 unit lock lasts about 84 delta units, about 2.8 s at
the [delta unit](chara-turn-chase.md#delta-unit). INFERRED: the server's
`0x0134` state byte is what supplies main state 2 to a remote actor, so a server
that engages a moving enemy and sends a new `0x00CF` target at once sees that
pause on the client.

## Open

- No live session was observed. The retail delay between a Sleep, Bind, Heavy,
  Charm, Flee or Doom status and its result record is not measured.
- The reader of bit `0x01`.
- Whether bit `0x08` changes the turning of remote actors. The target-facing gate
  `0x007AA850` tests it with no local player test of its own.

The durations of installed move stop clips and their scale factor are on the
[forced displacement page](forced-displacement.md#move-stop-durations).
