# Position report 0x00CA cadence and gates

The client builds the map serverbound position report `0x00CA` in three places.
The periodic one starts in CharaActor slot 142 for the local player and is
finished by the CharaElement event handler. No compare against the last
position or heading gates it. A frame accumulator sets the pace, and a list of
actor and element states suppresses it. A gated send queue then keeps at most
two waiting reports, so the wire carries fewer than are built. The two other
places send one report
each. The count of three rests on a whole image scan for an immediate `0xCA`
at the sender `0x004E0240` and its thunks.

Binary: `ffxivgame.exe`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VA. Instructions, table cells and constants were
decoded with Capstone from the section mapped file bytes. Zword decompile and
function lookups served only as leads.

Names used below: `C` CharaActor, `H = C+0xBF0` movement helper,
`S = C+0x590` posture state, `E` CharaElement, `P` the element container at
`E+0x7C`, `D = [P+0x4CC]`.

## Verdict

| Claim | Tier | Section |
|---|---|---|
| Slot 142 adds its frame delta to `C+0x1954` and emits at most one report per call when the sum is at least 1.0, then subtracts 1.0. The unit is nominal 1/30 second | STATIC | [Pace](#pace) |
| The inspected send route has no position, heading or state change gate. An unchanged report is sent again | STATIC | [Element gates](#element-gates) |
| The compare of `E+0x212` and `E+0x213` gates a widget call, not the send | STATIC | [Second byte](#second-byte) |
| The second byte is the toggle `C+0x168`, forced to 0 in battle stance, and is not in the packet | STATIC | [Second byte](#second-byte) |
| Position comes from actor virtual `+0x88`, read before the movement input update of the same call, not from `H+0x10` | STATIC | [Values](#values) |
| Heading is the camera heading under camera keys 1, 3, 5 and 7, else the actor rotation | STATIC | [Values](#values) |
| While `H+0x100` is not below 0, an applied level of 0 is reported as the previous reported level | STATIC for the branch, INFERRED for `H+0x100` as an active speed ramp | [Values](#values) |
| Self `0x00E2` with a selector other than `0x15` or `0x16` stops the periodic report until a self `0x00CE` or `0x00CF` | STATIC | [Element gates](#element-gates) |
| An active arrival (`E+0xE4` not -1) and the initial load flag `D+0x248` stop it | STATIC | [Element gates](#element-gates) |
| A dead or dying actor sends no periodic report | STATIC | [Actor gates](#actor-gates) |
| Map `0x0007` sends one report with level 0, and so does the end of a local arrival while element state `+0xF0` is 1 or 3 | STATIC | [Single reports](#single-reports) |
| All three report sites queue with the replace key (`0xCA`, 0) | STATIC | [Send queue](#send-queue-and-flush-gate) |
| While the send gate is closed, the queue keeps the first waiting report and the latest one, and drops those between | STATIC | [Send queue](#send-queue-and-flush-gate) |
| The gate spaces flushes by at least the u16 at settings `+0x5E`, 333 ms at construction | STATIC | [Send queue](#send-queue-and-flush-gate) |
| This limit produces the retail capture rate and its two step length groups | INFERRED | [Capture comparison](#capture-comparison) |
| In the retail captures 8271 of 8414 report containers hold two reports, containers are never closer than 332 ms, and the server sent 333 in every clientbound `0x0001` | OBSERVED | [Capture comparison](#capture-comparison) |
| The recompiled client builds up to 30 reports per second and sends about 6 | runtime-confirmed, recomp build | [Runtime check](#runtime-check) |

## Route

Slot 142 is `0x006679C0` (cell `0x00FC0F6C`). It queues internal event `0x51`
through `0x007CE7B0` with a `0x1C` byte record. `0x00669090` fills the record:

| Offset | Content |
|---|---|
| `+0x00` | position, 4 floats |
| `+0x10` | heading float |
| `+0x14` | move state dword |
| `+0x18` | second byte |

The [event ring](chara-turn-and-field-consumers.md#turn-completion) delivers it
to element slot 8, `0x0058E0C0`, whose case is at `0x0058E157`. That case
builds the packet with `0x004DD620` and sends it through `0x004D6D10` and
`0x004E0240`.

## Pace

`0x00667BBC..0x00667C13` handles the local actor, the one equal to
`[C+0x118]+0xD0`:

- require `C+0x2B70` bits `0x200` and `0x80000`
  ([actor gates](#actor-gates)), else nothing is added
- add the delta argument to `C+0x1954`
- return to the frame work when the sum is below 1.0 (`0x00F54F70`)
- otherwise subtract 1.0 (`0x00F598A0`) and go on to the gates

The delta is the [scene clock input](character-movement-displacement.md#selected-scene-clock-input)
in nominal 1/30 second units, at most 30 per call. The subtraction comes before
the state gates of `0x007AA710`, so a suppressed call still consumes 1.0. Only
one report leaves per call, so below 30 calls per second every call passes the
test and the sum keeps growing. The surplus drains through later calls that
arrive faster than that.

A second emit site at `0x00667EDE` serves other actors with the same
accumulator, on a sum strictly above 1.0 and without the `0x007AA710` call. The
element drops those through its self key test.

## Values

The applied level is `H+0xE0` through `0x007A4E30`
([level enum](locomotion-selection.md#level-enum-and-where-it-lives)). One
exception follows at `0x00667CE8..0x00667CFB`. When the level is 0,
`H+0x100 >= 0` and `C+0x1958` is not `0x10`, the value in `C+0x1958` is sent
instead. `C+0x1958` holds the last value sent from this site and starts at
`0x10` (`0x0065F60A`). The [chase finding](remote-actor-auto-move.md) records
that `H+0x100` is -1.0 outside a ramp.

The position is the vector from actor virtual `+0x88` (`0x00667CFD`). The
report is queued before the
[movement input update](locomotion-selection.md#five-sample-facing-history-and-update-order)
at `0x00667D76`, so it does not include movement that runs later in the same
call.

The heading is the result of `0x0065B640`. With the camera at `[C+0x118]+0x64`
present and its key `+0x434` equal to 1, 3, 5 or 7, it returns camera float
`+0x420`. Those keys are the
[first person contexts](camera-input-chain.md). Otherwise it returns the second
component of actor virtual `+0x94`.

The element copies both into `E+0x9C` and `E+0xAC` (`0x0058EF40`,
`0x0058F060`) and builds the packet from those fields. With a parent object at
`E+0x98`, both routines store values relative to the parent.

When `0x007A3FB0` is true, committed or selected posture state `0x0B`, the site
at `0x00667CB0` sends instead: position `S+0x300`, heading `S+0x314`, level 0.
It also writes 0 to `C+0x1958`. These are the values the
[posture phase for state 11](locomotion-selection.md#guarded-posture-selection-and-commit)
saves.

### Payload

`0x004DD620` writes opcode `0xCA` and size `0x30`. The size counts a `0x10`
byte header, and `0x00DAE0A9..0x00DAE0B8` copies the other `0x20` bytes.
Offsets are application payload offsets.

| Offset | Content |
|---|---|
| 0 | low dword of the time value from `0x009D5725`, which is `GetSystemTimeAsFileTime` converted to whole Unix seconds |
| 4 | literal 0 |
| 8, 12, 16 | x, y, z f32 |
| 20 | heading f32 |
| 24 | move state u16, from record `+0x14` |
| 26 to 31 | not set from any report field |

## Second byte

At `0x00667C28..0x00667C43` the byte is `C+0x168`, replaced by 0 when
`0x007A74A0` finds committed state `0x02` or `0x51`. Actor command `0x21` flips
`C+0x168` ([command arms](auto-run-latch.md#command-arms)). It is the walk
toggle of the [selector](locomotion-selection.md#selector-0x00661270).

The element uses it only for an indicator. It takes the pair (state, byte),
both zeroed when element main state `+0xF4` is 1 or 3, and compares it with
`E+0x212` and `E+0x213`. On a change it stores the pair and passes a code to
`0x0079A0A0` on the object from `0x00694CD0(7)`:

| State | Code with byte 0 | Code with byte not 0 |
|---|---|---|
| 0 | 0 | 1 |
| 1 | 2 | 3 |
| 2 or 3 | 4 | 4 |
| other | 5 | 5 |

Both outcomes of the compare reach the send test at `0x0058E2A3`. The packet
word is read from the record again, so the zeroing does not change it. This
reading of the compare differs from the
[report paragraph of the selection finding](locomotion-selection.md#c2s-report-and-remote-actors).

## Actor gates

Slot 142 returns early, with no report, when `C+0x2B70` bit 6 is set, or when
`C+0xE0 == 0x7FFFFFFF` and bit 7 is clear
([admission](../resource/attribute-resource-and-scene-binding.md#container-command-39-and-non-cut-activation)).

The report block needs:

- `C+0x2B70` bit `0x200`, set by model activation and cleared by deactivation
  ([stores](ground-placement-acceptance.md))
- `C+0x2B70` bit `0x80000` (virtual `+0x2E4`). The arm at `0x00663017` of actor
  command `0x25` sets it. Command `0x25` as the first placement of the actor is
  INFERRED from the element routines that post it

`0x007AA710` then suppresses the report when any of these holds:

| Condition | Locator |
|---|---|
| `C+0x2B70` bit `0x200` clear | `0x007AA715` |
| virtual `+0x258` false: bit `0x20` clear or low nibble not 0 | `0x007AA727` |
| float `H+0x1CC`, or `H+0x1D4` when `H+4` bit 2 is set, above 0 ([lock timers](status-movement-flags.md#lock-timers)) | `0x007AA733..0x007AA752` |
| local actor and float `H+0x34` above 0 | `0x007AA756..0x007AA76B` |
| `H+0x1EC` not 0 | `0x007AA76D` |
| `C+0xB7D` bit `0x02` ([status flags](status-movement-flags.md#flag-bits), set by Sleep, Flee, Stun and Petrification) | `0x007AA778` |
| committed state differs from desired, except 0 to 2 and 2 to 0 | `0x007AA781..0x007AA7A5` |
| death phase `S+0x5AC` not 0, or committed or desired state 1 or 3 | `0x007A3EA0` |
| the object at `C+0x1030` [holds a motion](action-motion-movement.md#local-input) (`+0x0C` not -1) that is missing or has a layer time below 5.0 frames | `0x007A8170` |

A [mount or dismount transition](mounted-movement-and-camera.md#movement-and-reports-during-a-transition)
is one case of the committed and desired difference.

## Element gates

Case `0x51` sends only when all of these hold:

| Condition | Locator |
|---|---|
| the element key equals the self key of `P` | `0x0058E1AA..0x0058E1C1` |
| the holder at `E+0x80` answers true on implementation slot 1 | `0x0058E1C6` |
| `D` is not null and byte `D+0x248` is 0 | `0x0058E1D4..0x0058E1E6` |
| not (`E` is the self element and s16 `E+0xE4` is not -1) | `0x0058E166..0x0058E17B` |
| bit 0 of byte `E+0x26D` is clear | `0x0058E2A3` |

`D+0x248`. The PhaseGame constructor `0x006A6770` sets it through
`0x0055DFB0`. Arrival
stage 15 clears it for the local element (`0x0058A76F -> 0x0055DFE0`).

`E+0xE4` holds the arrival type during the
[arrival stages](animation-bank-routing.md#receive-case-immediate-arm-and-arrival-stages)
and -1 after them. While it is active the handler also skips writing the
record into the element.

`E+0x26D` bit 0. The only set found by a displacement scan of `0x00570000` to
`0x005A0000` is `0x0058CDA6`, the
self arm of [`0x00E2`](../net/e2-selector-state.md#conditional-effects). The
clears are `0x0058CE18`, the self arm of `0x00CE`, `0x0058CF0F`, the self
arm of `0x00CF`, and `0x0058B5BC` in the CharaElement constructor
`0x0058B4E0`. A server that sends a self `0x00E2` of that kind therefore
receives no periodic report from that element until it sends one of the two
messages.

No test in this list or in the actor gates reads an event or fade state by
name. Whether an event or fade drives one of the flags above is open.

## Single reports

| Site | Trigger and gates | Content |
|---|---|---|
| `0x004DCB34..0x004DCBED` in `0x004DC690` | the [`0x0007` arm](current-area-master-list.md#trim-on-0x0007), after its delete loops, when the element at `P+0x17838` and the sender `P+0x174EC` are not null | `E+0x9C`, `E+0xAC`, level 0 |
| [`0x00589030`](../net/s2c-0193-native-state.md#warp-end-release), called at `0x0058A6BC` (arrival stage 13) and `0x0058A8C6` (early arrival end) | bit `0x40` of word `E+0xE8` set, which it clears, then element state `+0xF0` equal to 1 or 3 | `E+0x9C`, `E+0xAC`, level 0 |

Neither tests the actor gates, `E+0x26D` or `D+0x248`. The first is the emit
that `xivl-client-structs:manifests/symbols.json#BCS-Y-0321` places in
`0x004DC690`. It is not the periodic route. The second reaches the sender
thunk of `BCS-Y-0323` with a record it builds itself.

Bit `0x40` is set at `0x0058901F` in `0x00589000`, which
[arrival stage 1](animation-bank-routing.md#receive-case-immediate-arm-and-arrival-stages)
calls for the local element. The second report is therefore not tied to one
arrival type. States 1 and 3 are the
[KO states](locomotion-selection.md#player-ko-movement-and-committed-callback).

## Send queue and flush gate

All three sites pass two dwords, `0xCA` and 0, beside the record
(`0x0058E33A..0x0058E357`, `0x004DCBE4..0x004DCBED`,
`0x00589131..0x0058916F`). `0x004D6D10` jumps to `0x004E0240`, which passes
the pair by pointer to `0x00DAE010`. The pair is not in the payload. In state
3 the forwarder builds a queue node, copies the record and calls `0x00DB06A0`,
which copies the pair to node `+0x0C` and `+0x10` and calls `0x00DAF920`.

STATIC. `0x00DAF920` appends the node to a send queue and then drains the queue
from its head. `0x00DAF280` does the append. For a node whose `+0x0C` is not 0
it first searches the queue for entries with the same pair:

| Queued entries with the pair | Effect before the new node is appended |
|---:|---|
| 0 or 1 | none |
| 2 or more | the second match from the head is removed and released (`0x00DAF2FC..0x00DAF365`) |

The append is at the back. The queue therefore holds at most two records of one
pair, the oldest waiting one and the newest one.

STATIC. The drain passes the head to `0x00DB4B80`, which asks channel slot 4,
`0x00DB73C0`, before it copies a record into the channel buffer. A refused
record goes back to the head (`0x00DAF9AF..0x00DAF9B3`, `0x00DAF3F0`), so the
drain stops and order is kept. The channel manager tick `0x00DAE3B0` repeats
the drain for a queue that is not empty (`0x00DB1120`) and then runs the pump
that flushes the buffer through `0x00DB3020` and `0x00DB7D10`.

STATIC. The [gate](../net/zone-link-keepalive.md#clientbound-0x0001-pong-tail)
opens when the u16 at settings `+0x5E` is 0, or its pass flag is set, or that
many milliseconds have passed since the stamp of the last flush. Opening sets
the flag, so every queued record enters the buffer in one drain. A successful
send restamps the time and clears the flag. The value is `0x14D` at
construction, and the clientbound `0x0001` word can replace it with a value of
333 or more.

INFERRED. Under a steady supply of reports, with the pump sending the buffer
before the next report is built, each gate period sends two reports, the first
one built after the previous flush and the latest one. The limit of two is on
the waiting queue. Records that enter the channel buffer while the flag is set
are not replaced.

STATIC. Records with a zero `+0x0C` are not replaced. One queued between the two
reports leaves between them.

## Runtime check

Tier: runtime-confirmed, recomp build, with recomp build commit `77f6df6` and
the executable named in the
[recomp-observed pilot](../net/recomp-observed-pilot.md#build-identity). The
subject was a recompilation of this executable for macOS, run against a local
server. It is not the retail client and not a retail session.

Method: a TCP relay logged each serverbound container and its records with
arrival times. A breakpoint hit count on the recompiled `0x004DD620` gave the
build rate. Inputs were scripted idle, run and walk phases at a 60 fps cap and
at a 15 fps cap. The cap is a setting of the recompiled host, whose logic loop
runs at the frame rate on desktops by default. The server sent 333 in the clientbound `0x0001` word.

| Measure | 60 fps cap | 15 fps cap |
|---|---:|---:|
| reports built per second, under the debugger | 29.95 | 14.95 |
| reports on the wire per second, per phase | 5.66 to 6.00 | 5.80 to 6.00 |
| median time between report containers, per phase | 346 to 348 ms | 337 ms |
| report containers holding two reports, first to last input mark | 290 of 290 | 128 of 128 |

- An idle actor repeats the same position and heading. In each 20 s idle phase
  all reports but the first equal the one before.
- While running, the median step between the two reports of one container is
  1.500 units at 60 fps and 1.333 at 15 fps. The median step to the next
  container is 0.167 and 0.333, one build interval at 5 units per second.
  This matches the first and latest pair of the queue.
- Where a container holds two reports and one serverbound `0x0001`, the usual
  order is report, `0x0001`, report.
- A few containers outside the scripted phases held three reports, in sessions
  that also had a debugger attached. The send path was not traced for this
  case.
- Steady run speed was 4.99 to 5.02 units per second, forward and backward.
  Walk speed was 1.99 units per second, from one walk sample at 15 fps. The
  walk input at 60 fps did not move the actor.

Limits: the arrival times are those of a relay on the same host, so speeds
carry its jitter. Other frame rates and a gate value above 333 were not run.
The breakpoint counts come from separate windows of about 20 to 25 s. The
breakpoint slowed the client, and its log showed frame rates below the 60 fps
cap while the debugger was attached.

## Capture comparison

Two sources are compared. The tracked study
[`c2s-00ca-position-report`](https://github.com/XIVLegacy/xivl-captures/blob/main/studies/c2s-00ca-position-report/README.md)
covers two Gridania captures. In its `derived/accounting.json` they hold 4 to 7
reports in each interior second of their runs, mostly 6, step lengths fall in
two groups, under 0.5 and 1 to 2, and some reports repeat the previous position.

The container grouping below was counted over all 54 retail captures of the
`xivl-captures` pcap archive (the manifest hashes matched), walking each lane
with `reconstruct_lanes` and `parse_outer_frames` of
`xivl-captures:tools/extractors/extract_streams.py`. A container is one outer
frame. Only counts are recorded.

| Measure | Value |
|---|---:|
| serverbound containers holding a `0x00CA` | 8414 |
| reports in them | 16867 |
| containers with one, two, three or more reports | 73, 8271, 70 |
| intervals between successive report containers on a lane | 8360 |
| shortest interval | 332 ms |
| median interval | 365 ms |
| intervals of 330 to 340, 360 to 370, 392 to 402, 420 or more ms | 2320, 5229, 493, 125 |
| median horizontal step inside a container | 1.666 units (3663 steps) |
| median horizontal step to the next container | 0.167 units (3754 steps) |
| clientbound `0x0001` records, their second word | 3458, all 333 |

Steps use successive reports with the same nonzero move state.

INFERRED. These match the client rules. At 30 builds per second and a 333 ms
gate the first and latest waiting report are about ten build intervals apart
(1.667 units at 5 units per second) and the next pair is one interval (0.167)
after the latest. The interval clusters at 333, 365 and 397 ms fit a flush test
that runs once per frame of about 33 ms. The captured client therefore built at
about 30 reports per second and sent pairs at the gate the server set.

## Open

- What fills `H+0x34`, which also suppresses the local report.
- The meaning of the code passed to `0x0079A0A0`.
- The cause of the containers that hold three or more reports.
- Computed or bulk writes to `E+0x26D` and `D+0x248`, and callers of the setter
  `0x0055DFA0`, for which no direct call or pointer was found.
- No live retail session was observed.
