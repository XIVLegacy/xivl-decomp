# Mounted movement, collision and camera

What changes for an actor in main state 15: the mount and dismount handlers,
movement and position reports, collision, the camera and a few per frame
consumers. The [mount message page](../net/mount-and-dream-state.md) owns the
wire messages. The [mount resolver page](goobbue-mount-resolver.md) owns the
carrier model, its constraint and the mounted motions.

Binary: retail 1.23b `ffxivgame.exe`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VA. Instructions, table cells and constants were
decoded with Capstone 5.0.7 from the section mapped file bytes. No process
ran.

`C` is a CharaActor, the rider unless a row names the carrier. `S = C+0x590`
is its [posture object](locomotion-selection.md#posture-inputs-and-selected-machine),
with desired state `S+0x5AA`, selected `S+0x5A8` and committed `S+0x5A9`
(`C+0xB39`). `H = C+0xBF0` is the movement helper and `cam` the `CameraActor`.

## Verdict

| Claim | Tier | Section |
|---|---|---|
| The key 0 and key 2 cameras raise their radius to at least 5.0 on mounting and restore the earlier value on dismounting. The key 4 and key 6 contexts do not | STATIC | [Camera radius](#camera-radius) |
| Entering desired state 15 or 0 changes the camera focus element at once and restarts a 60 unit focus height blend | STATIC | [Focus blend](#focus-blend) |
| First person stays available while the desired state is 15 | STATIC | [Camera radius](#camera-radius) |
| The local player cannot move and sends no periodic `0x00CA` while a mount or dismount transition runs | STATIC | [Transitions](#movement-and-reports-during-a-transition) |
| Neither handler body writes the rider's position | STATIC for the handler bodies and for the [scanned call depth](mount-rider-attachment.md#position-stores) | [Mount](#mount-handler), [Dismount](#dismount-handler) |
| On dismount the carrier is detached, sent 50 units along the rider's heading at 0.8 per unit, faded out and then released | STATIC, INFERRED that the fade reads as such on screen | [Dismount](#dismount-handler) |
| No mount specific capsule was found. The one direct capsule setup passes radius 0.5 and height 2.0 | STATIC for the caller, INFERRED that a mounted rider keeps it | [Collision](#collision-and-speeds) |
| Walk and run selection reads no mounted state | STATIC | [Collision](#collision-and-speeds) |
| The mounted rider's look-at controller is not updated | STATIC | [Other consumers](#other-mounted-consumers) |
| Footsteps of a rider or carrier do not raise the footstep camera quake | STATIC | [Other consumers](#other-mounted-consumers) |

## State predicates

STATIC. `0x007A40A0` returns 1 when committed state is 15 or 91. `0x0065A550`
is its actor thunk. `0x007A40C0` (thunk `0x0065A560`) tests committed state
92. The carrier creator `0x006667F0` sends the new carrier internal record
`0x3D` with value `0x5C` (`0x00666991..0x00666A28`), which is the
[desired state write](../resource/cut-status-and-parameter-clips.md#nominal-record-0x3d-writes).
INFERRED: state 92 is the posture of a carrier.

## Which handler runs

STATIC. The posture dispatch `0x007C0E10` picks a handler by committed state
and then by desired state
([guarded posture selection](locomotion-selection.md#guarded-posture-selection-and-commit)).
The phase byte is `S+0x5AD`.

| Committed and desired | Selected and phase | Handler |
|---|---|---|
| 0, desired 15 | 15, phase 8 (`0x007C0FE2`) | `0x007BDF80` |
| 15, any other desired | 0, phase 9 (`0x007C190B`) | `0x007BE450` |
| `0xFF`, desired 15 | 15, phase 1 (`0x007C0ECB`) | `0x007BC110` |

A rider whose first state is 15 takes the initial path. It creates the carrier
at `0x007BC44E` and does not run the mount handler. Committed 2 with desired 15
first runs the battle deactivation phase 5 with selected 0 (`0x007C1222`).

## Mount handler

STATIC, `0x007BDF80`, subphase byte `S+0x5AE`.

1. Subphase 1 waits for `H+4` bit 2 clear and `C+0xDA8` not 1. It writes
   requested level 0 under the SetLevel guards, runs `0x007AFD90`, installs
   the machine through `0x007AC5A0(0)` and sets `C+0x56B`.
2. Subphase 2 waits until one of `cbnm_ch_on`, `cbnm_ch_id0` or
   `cbnm_ch_02f_lp0` resolves after the
   [family name map](goobbue-mount-resolver.md#selected-idle-request-and-update-ownership).
   Load checks at `0x007BE050..0x007BE08C` come first. It requests bank 7
   through `0x00665140(7,1)`. When the request returns true it creates the
   carrier through `0x006667F0` and calls carrier slot `+0xA8` with 0
   (`0x007BE12F`).
3. Subphase 5 waits for the bank and, for state 15, for the carrier to be
   ready. It calls `0x0065AA70(C,0xD9)`.
4. Subphase 6 waits for `S+0x5B4` bit `0x2000`, calls carrier slot `+0xA8`
   with 1 (`0x007BE36E`) and commits through `0x007BA850`.

In the CharaActor table `0x00FC0D34`, slot `+0xA8` is `0x0065B7B0`, which
writes the argument to bit 2 of byte `+0x2ACC` (`0x00852640`). The gate
`0x008526F0` reads that bit and hides the carrier while it is clear, see
[reveal](mount-rider-attachment.md#reveal).

The creator places the new carrier at the rider's position and rotation and
copies the rider's family and grade (`0x00666906..0x00666A4A`). Later
placement comes from the
[hierarchy constraint](goobbue-mount-resolver.md#qualified-hierarchy-matrix-and-zero-local-placement).

## Dismount handler

STATIC, `0x007BE450`.

1. Subphase 1 sets a 4 bit counter, `S+0x5B4` bits 15 to 18, to 8, sets
   `C+0x56B` and calls the deactivation request `0x007AC400`.
2. Subphase 2 runs on each visit until the sum `C+0x464 + C+0x44C` is at most
   1. It then requests bank 0 through `0x00665140(0,1)`, sets the counter to 1
   and moves to subphase 5. A visit with the counter at 1 starts the carrier
   departure below. The counter then drops by 1 while it is not 0. The
   departure therefore starts on the first visit where the sum is at most 1,
   or on the eighth visit of subphase 2. In the second case the later visit
   that finds the sum at most 1 starts it again.
3. Subphase 5 waits for the bank and calls `0x0065AA70(C,0xCF)`.
4. Subphase 7 waits for `S+0x5B4` bit `0x1000`, releases the carrier through
   `0x00666040`, commits through `0x007BA850` and installs the field machine.

The departure (`0x007BE586..0x007BE6BB`) applies these to the carrier:

| Call | Effect |
|---|---|
| `0x00662900` | Calls carrier slot `+0xC4` and clears the back link `+0x2B98`, so the constraint ends. The rider keeps `+0x2B94` until the release |
| `0x007A76C0` | Sets the carrier move target to its position plus `(0, 0, 50.0)` rotated by the rider's yaw |
| `0x0065CD30(2)` | Auto-move level 2 |
| `0x007A4750(2, 0.8)` | Speed table slot 2 of 0.8 per clock unit, or 24 a second at 30 units a second |
| Slot `+0x1B8` with 1 | `0x0065BA40` sets [bit 3 of byte `+0x2AF0`](mount-rider-attachment.md#bit-3-of-0x2af0) |
| `0x00661BD0(20)` | Color lane 4 of `+0x1560`, mask 8, target zero, duration 20. Mask 8 is [alpha](model-state-color-transitions.md#shared-color-fade-storage) |
| `0x0065E100(0)` | A [table sound](../resource/sound-effect-triggers.md) chosen by the carrier's family |

The body of `0x007BE450` makes no position write to the rider. INFERRED: the
rider dismounts in place and the mount runs off ahead. This is client only work on a
client local actor.

## Movement and reports during a transition

STATIC. Committed state stays at its old value until the final `0x007BA850`,
so desired and committed differ through both handlers.
`0x007AA710` answers true for that difference except between states 0 and 2
(`0x007AA781..0x007AA7A5`). Two consumers follow:

- `0x007AFD90` writes requested level 0 for the selected actor
  (`0x007AFE8A..0x007AFEE9`)
- the periodic position report is suppressed
  ([actor gates](position-report-cadence.md#actor-gates))

The transition ends when assets and animation flags are ready, so its length
is not a client constant. Another actor's movement does not pass through
`0x007AA710` at that site.

## Camera radius

STATIC. The camera update reads the mounted predicate of its target actor
(`0x00619B79`) and passes the result to `0x00618B40`. When it differs from
`cam+0x448` bit 3, that routine calls slot `+0x18` of the current context with
the new value and stores the bit. Camera command 44 also reaches it
(`0x0061AD59`). The predicate reads committed state, so the change happens at
the end of the transition.

Only the key 0 and key 2 contexts implement the slot (`0x007F19F0` and
`0x007F2080`). The other six contexts below key 8 use `ret 8`. With `r[n]` the
[radius slots](indexed-float-clamp.md):

| Change | Key 0 and key 2 work |
|---|---|
| To mounted | `r[2] = r[0]`, then `r[0] = max(r[0], 5.0)` (float `0x00FA7B20`) |
| To dismounted | `r[0] = r[2]` |

Key 0 also copies the resulting `r[0]` to its level radius at context `+0x84`.
The writes use the clamp setter, so the range stays 1.5 to 10.0. No minimum is
held afterwards, so a mounted player can still zoom in.

`r[2]` starts at 4.5 (`0x0061BC49`), and the
[reset command](camera-input-chain.md#initial-state) 3 restores it to 4.5
along with `r[0]`. A reset while mounted therefore replaces the saved value.

The bit is updated even when the context does nothing. So a mount under key 4
does not raise `r[0]`, and a dismount under key 4 after a mount under key 0
does not restore it.

The first person remap predicate `0x007A3A60` answers false for desired states
0, 2, 15, 70, 81 and 91 (byte table `0x007A3A88`), so
[first person keys](camera-input-chain.md#context-keys) stay available while
mounted. A rel32 scan finds its direct callers only in the camera code at
`0x00616000..0x0061C000`, none in collision code.

## Focus blend

STATIC. `0x0065BBC0(C, state)` stores the state at `C+0x1350`, writes 60.0
(float `0x00FC0B74`) to `cam+0x1D4` and posts record `0x53`. The posture
dispatch calls it for desired states 0, 15 and 70 as soon as it admits the
change (`0x007C0E72..0x007C0E88`). The commit calls it again with the selected
state (`0x007BAC60`), then calls `0x0065BC00` (`0x007BAC6F`), which stores the
same two values and posts record `0x54`.

`C+0x1350` chooses the
[look-at element](../resource/character-creation-camera-elements.md#look-at-helpers).
The key 0 focus therefore aims at `EID_CAM_CHO` or `EID_CAM_GB` from the start
of a mount transition. While `cam+0x1D4` is positive, the
[key 0 focus height](gameplay-camera-follow-and-lock.md#key-0-focus) closes the
fraction `min(1.0, 0.15 * dt)` of its remaining gap per update. The countdown lasts 60 units of `dt`,
nominally 2 seconds. The camera radius changes later, at commit.

`0x0065BBC0` writes the shared camera for whichever actor it is called on. A
state change of another actor also restarts the countdown.

## Collision and speeds

STATIC. The capsule setter `0x00A681C0` has one direct call, `0x007D5BDF`, with
the [radius 0.5 and height 2.0](local-actor-collision-and-fall.md#capsule). Its
address also sits in two vtable cells, `0x00FEE180` (controller) and
`0x0109D928`. The mount and dismount handler bodies make no direct call of it.
INFERRED: a mounted rider is swept and settled with the on foot capsule. The
carrier is not the selected actor, so INFERRED its proxy has the sweep flag
clear and no query moves it. UNPROVED: a virtual call of the setter slot from
a site not traced.

The [locomotion selector](locomotion-selection.md#selector-0x00661270)
`0x00661270` does not call a mounted predicate. State 15 is not battle stance,
so a full input gives level 2 and a partial input or the walk toggle gives
level 1, as on foot. Speeds come from the rider's
[speed table](locomotion-selection.md#speed-table), which the server fills
with `0x00D0`. The captures show (0.0, 3.6, 9.0, 9.0) mounted
([wire census](locomotion-wire-move-states.md#census-all-54-captures)).

Position reports keep the [on foot content and pace](position-report-cadence.md).
The position is the rider actor's, the move state is the applied level and no
field marks a mount.

## Other mounted consumers

| Sites | Behaviour while committed 15 or 91 | Tier |
|---|---|---|
| `0x006646D6`, `0x0066822C` | The [look-at controller](chara-look-at-consumers.md) `C+0x2620` is not updated. Bit 0 of `C+0x2B78` skips it too | STATIC |
| `0x007D0716`, `0x007D0778`, `0x007D0D17`, `0x007D0DCF` | The footstep [camera quake](../resource/rotation-basis-and-camera-quake.md#camera-quake-clip) call is skipped, also for committed 92 | STATIC |
| `0x00667D9A` | Slot 142 leaves bits `0x02` and `0x04` of the record `0x60` [touch byte](mount-rider-attachment.md#touch-byte-while-mounted) clear | STATIC |

## Open

- The heights of `EID_CAM_CHO` and `EID_CAM_GB` for skeletons other than the
  [one recorded row](../resource/character-creation-camera-elements.md#installed-row-and-three-triples).
- Mounted turn and stop parameters outside the
  [recorded stop rows](goobbue-mount-resolver.md#qualified-mounted-stop-to-idle).
- The full duration of either transition. [Mount motion](mount-rider-attachment.md#mount-motion)
  records what plays `cbnm_ch_on` and its length in one installed bank.
- State 91. It shares the predicate, and no handler leaves it
  (`0x007C1CC7`).
- A retail observation of the camera radius, the departure or the report gap.

## Reproduction

Disassemble `0x007A40A0`, `0x007C0E72..0x007C1248`, `0x007BDF80..0x007BE450`,
`0x007BE450..0x007BE919`, `0x006667F0`, `0x00618B40`, `0x007F19F0`,
`0x007F2080`, `0x0065BBC0` and `0x007AFE7D..0x007AFEE9`. Read the handler
tables at `0x007C1D54/0x007C1D20`, `0x007C1DD0/0x007C1DB4`, `0x007BE38C`,
`0x007BE91C`, the contexts' slot `+0x18` cells and the floats at `0x00FA7B20`,
`0x00FC0B74`, `0x00FB6F34` (50.0) and `0x00F9D4B4` (0.8). Read the CharaActor
cells `0x00FC0D34 + 0xA8` and `+ 0x1B8`. A rel32 scan of the code section for
`0x007A40A0`, `0x0065A550`, `0x007A3A60`, `0x0065BBC0`, `0x0065BC00` and
`0x00A681C0` gives the caller lists. Inline state compares were not all
enumerated.
