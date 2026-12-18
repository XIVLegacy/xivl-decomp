# Self record control A on the recomp build

The self player record in s2c `0x00CC` carries five control bytes before its
values. Control A is the first. The
[self player record layout](actor-instantiation-and-self-player.md#stream-reads)
reads it as true only for the tag byte `0x03`, and passes it as the last
argument of the submission `0x00774530`. The retained retail captures contain
no record with control A true. This page records whether a true control A on
the self record changes anything a player can observe. The label for every
result is "runtime-confirmed, recomp build". It is not retail-captured
evidence.

## Build identity

| Item | Value |
|---|---|
| Executable recompiled | `ffxivgame.exe`, 15996808 bytes |
| Executable SHA-256 | `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9` |
| Recomp build commit | `77f6df6` in the `ffxiv-123b-macOS` repository |
| Instruments | the build's probe tool for state and input, its client net log |

The server was a local game server. Its self `0x00CC` builder wrote three
booleans after the script path. With no login director set, the first was true
by default. That first boolean is control A. One variant changed only that
boolean to false.

## Procedure

Three runs used the same character and the same sequence: log in, wait for
the world, walk to a point four units away, command a zone change to another
city zone, wait for loading to end, walk again, and capture the screen after
each step. Two baseline runs used control A true. They are called base and
base2 here. The third run used control A false and is called e1var.

## Observed

- All three runs reached the world, walked, changed zone and walked again.
  None raised a fatal state in the probe.
- The client net log of the zone-change slice of each run held the same
  inbound counts for `0x0137` (22), `0x0132` (8), `0x0146` (7), `0x0147` (7)
  and `0x017B` (5). The `0x018D` count was 3 in base and 4 in both base2
  and e1var. No other opcode count in the slice differed.
- The two control-A-true baselines differ from each other in the `0x018D`
  count, 3 against 4, so that difference is run-to-run variance and not an
  effect of control A.
- The whole-session client net log, which includes the login, held 92
  inbound `0x0137` records in base and 94 in base2. These whole-session
  counts are a different quantity from the zone-change slice counts of 22.
  The e1var session log held 73 and was not compared with the baselines.
- The screenshots of each run (login, first walk, zone arrival, second walk)
  showed the same scene, nameplates and UI.

## Interpretation and limits

On the recomp build, a true control A on the self record produced no
difference in login, walking or one zone change. The static reading says true
binds the actor at once when the submission queue is in state 10. This test
does not show whether the self record ever reaches that state, so it neither
confirms nor refutes the queue behavior. It supports sending false for the
self record, which matches every retail self record in the retained captures.

The client net log truncates each record to its first 24 bytes, so the changed
byte was not seen on the wire. That the login took the no-director branch was
inferred from the server code and was not logged.

Not tested: control A true on a non-self record, other zone-change kinds, the
effect on a failed or delayed bind, and any timing difference below the
resolution of the screenshots and the net log.
