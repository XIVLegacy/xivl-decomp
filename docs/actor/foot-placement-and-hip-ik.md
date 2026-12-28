# Foot fixation, foot placement and hip IK

The client contains three leg IK objects in
`SQEX::CDev::Engine::Phieg::IKDynamics`: `FootFixationIKObject`,
`FootPlacementIKObject` and `HipAdjustmentIKObject` (vtables `0x010A90C4`,
`0x010A9088` and `0x010A9230`). The skeleton file loader builds only the first
one. This page records that selection, what switches the
fixation on and off, how each object computes its result, and two related
points: additions to the
[look-at solver](look-at-ik-record-and-solver.md) and the reach of
`RagdollInstance`.

## Identity and method

Executable: retail FINAL FANTASY XIV 1.23b `ffxivgame.exe`, 15996808 bytes,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
PE32 image base `0x00400000`. Addresses are VAs. The instructions were read
with Capstone over the file-backed sections. The `ghidra` CLI `decompile` was
read for orientation only. Float constants were read from the file-backed
data. STATIC means read from instructions or data. INFERRED means concluded
from STATIC reads. All results are static. No client was run.

Call reach was tested with a scan for rel32 `call` and `jmp` operands in
`.text` and for the dword value of the address anywhere in the file. A target
computed at run time would escape that scan.

## Which IK objects a skeleton can create

STATIC. The `IKInstance` constructor `0x00ACC690` calls the member loader
`0x00ACC240` at `0x00ACC753`. The loader switches on the record type byte
`+0x08` through the byte table `0x00ACC5B0` and the jump table `0x00ACC598`:

| Type | Result |
| --- | --- |
| 2 | look-at loader `0x00AED060` |
| 4 | direction constraint loader `0x00AE33B0` |
| 7 | foot fixation loader `0x00AE1090` |
| 8 | joint fixation loader `0x00AE66D0` |
| 1, 6, 9, 10, 11 | skipped without a message |
| 3, 5 and all others | error message path `0x00ACC545` |

STATIC. The sizing pass `0x00ACC160` counts only types 2, 4, 7 and 8
through its table `0x00ACC21C`. It calls the pool resize `0x00ACC050` only
for a nonzero count (`0x00ACC1F4`). That is the only call of the resize.

STATIC. The foot placement loader `0x00ADE350` and the hip adjustment loader
`0x00AE4950` have no rel32 caller and no dword reference. The constructors
`0x00ADFDF0` and `0x00AE48E0` are called only from the pool resize and fill
code (`0x00AD09B5`, `0x00ACC934`, `0x00AD1A43` and `0x00ACC9A4`).

INFERRED. The retail skeleton loader never creates a foot placement or hip
adjustment object. The leg IK that can run is foot fixation, which holds a
captured pose and makes no ground query.

### File check

The installed `client/chara` files were scanned for `SEDBPHB` blocks with the
layout of `xivl-client-data:docs/skeleton-cib-and-ik-members.md`. There are 820
blocks in 689 files. The IK groups (kind 7) hold only
member types 2 (85), 4 (189), 7 (60) and 8 (15). No type 1, 6, 9, 10 or 11
record occurs. The foot fixation groups `y_asi_l`, `y_asi_r`, `y_ude_l` and
`y_ude_r` occur in 15 files, the player skeletons `pc/c001` to `pc/c010` and
`pc/c021` to `pc/c025`, and in no other scanned file. In all 15 files the
`y_asi_l` member names `j_asi_a_l`, `j_asi_c_l` and `j_asi_d_l`, and the
`y_ude_l` member names `j_ude_a_l`, `j_ude_b_l` and `j_te_l`. The right side
members use the `_r` names.

## When foot fixation runs

STATIC. The PHB loader `0x00AC0450` creates each group through `0x00ACA200`
and tests the group byte `+0x0C` at `0x00AC0641`. A zero byte deactivates the
group through `0x00AC95D0`. A nonzero byte activates it through `0x00ACA250`.
The byte is 0 in every `y_` group of the 15 skeletons, so these groups load
inactive.

STATIC. Slot 1 of `RaptureMccStopAndAutoWaveClip` (vtable `0x01036FFC`),
`0x008320D0`, holds all five calls of the activator `0x0065EC40`. Each call is
made when its clip payload dword is nonzero:

| Payload | Group |
| --- | --- |
| `+0x14` | `y_ude_l` |
| `+0x18` | `y_ude_r` |
| `+0x1C` | `y_hara` |
| `+0x20` | `y_asi_l` |
| `+0x24` | `y_asi_r` |

The clip first passes payload `+0x10` to the additive layer start, which the
[clip page](../resource/cut-actor-utility-clips.md#raptureautowavestartclip-and-raptureautowaveendclip)
records.

STATIC. The activator does nothing when the actor virtual `+0x268` returns
nonzero (`0x0065EC55`). It then calls `0x0065A6F0`, which requires:

- the actor byte `+0x568` in 1 to 4 (`0x0065A6F3`, `0x007A0D60`). This is the
  additive layer state `M+0xA8` of the clip page, with `M` at actor `+0x4C0`
- an object from actor virtual `+0x12C` and a controller from its virtual
  `+0x40`
- a group of that name, found by `0x00AC93A0`

It then activates the group with duration 0.0 through `0x00ACA250`.

STATIC. Slot 1 of `RaptureAutoWaveEndClip` (vtable `0x0101D714`),
`0x008256B0`, releases through `0x0065EBE0`, which has the same `+0x268`
test, and `0x0065A5E0`. That function deactivates all five names with duration
0.0 through `0x00AC95D0`.

STATIC. A second route takes the group name from clip data. The listener method
`0x00A08A80` finds the name through virtual `+0x0C` of the actor virtual
`+0x12C` object. It calls `0x00ACA250` when its enable byte is 1
(`0x00A08B22`) and `0x00AC95D0` otherwise (`0x00A08B34`). It is the
[PhysicsEnableClip](../resource/cut-actor-utility-clips.md#physicsenableclip)
route, and that page lists `y_asi_l`, `y_asi_r`, `y_ude_l` and `y_ude_r` among
the names in installed records. The Rapture override `0x00832420` acts only
when bit 1 of actor dword `+0x2830` is set (`0x0065BB20`). `0x00A088C0` also
activates a group by a name from its caller. The names it receives were not
traced.

INFERRED. On both traced routes foot fixation is a clip effect, not a
per-frame locomotion effect. Actors whose skeleton lacks the groups are
skipped, as are actors that fail the tests of the route.

STATIC. The `IKInstance` update `0x00ACBB30` returns early when bit 2 of dword
`+0xC0` of the object from `0x00AD6350` is set. Otherwise it advances the
instance weight, copies it to `+0x18` of every member through `0x00ADD670` and
runs the members through `0x00ADD4C0`. Activation `0x00ACAF50` restarts the
members through `0x00ADD520`, unless byte `+0xF2` and bit 0 of `+0x24` are both
set.

## Foot fixation

STATIC. The loader `0x00AE1090` resolves three joint names at record `+0x0C`,
`+0x10` and `+0x14` into object `+0x30`, `+0x34` and `+0x38`. It passes the
vector at record `+0x18` to `0x00AEE760`, which normalizes it into the hinge
axis at object `+0x40`.

STATIC. The object runs as a chain of steps stored at object `+0x28`:

1. After load the idle step `0x00AE1550` waits until none of the three joints
   is -1. Activation (slot 7, `0x00AE15A0`) installs the capture step
   directly. Deactivation (slot 2, `0x00AE0EA0`) installs an empty step.
2. The capture step `0x00AE14A0` reads the end joint matrix through virtual
   `+0x1C` of the skeleton interface. It stores the translation at `+0x50` and
   the three rotation rows at `+0x60`, `+0x70` and `+0x80`. The matrix is in
   [world space](../resource/cloth-chain-dynamics.md#space), because the factory
   `0x00ACA9C0` gives chain and IK groups the same interface, and `0x00ADD950`
   stores it at member `+0x20`. The capture step then runs the hold step in the
   same call.
3. The hold step `0x00AE11B0` calls the two-bone solver `0x00AEEC00` with the
   captured translation as target, the axis `+0x40` and the member weight
   `+0x18` as blend.

STATIC. When the solver sets its result byte, the hold step also writes the end
joint through interface virtual `+0x2C`. The rotation is the captured rotation
expressed in the parent joint space. The local translation of the joint is
kept. The member weight does not blend this rotation.

INFERRED. In the player skeletons the end joint of `y_asi_l` is `j_asi_d_l`.
The foot keeps the position and the rotation it had at activation. It is not
turned to a ground normal, and the target is not updated while the group
stays active.

## Two-bone solver

STATIC. `0x00AEEC00` reads the three joint positions and works as follows:

- The target distance is limited to the sum of the two bone lengths
  (`0x00AEEEF4..0x00AEEEFD`).
- The law of cosines gives the cosine at the first joint
  (`0x00AEEF00..0x00AEEF31`, divisor 2.0 at `0x00F62F64`). It is clamped to
  -1..1 (`0x00AEEF3D..0x00AEEF68`, `0x00AEF3FB`).
- The angle is the negated arc cosine (`0x00AEEF6F..0x00AEEF80`). A rotation
  by it about the given axis is combined with an aim rotation from the first
  bone to the target (`0x00AD30C0` at `0x00AEF267`). The product predicts the
  position of the second joint (`0x00AEF6CC`).
- The first joint then turns its bone toward the predicted position
  (`0x00AEF7F2`), and the second joint turns its bone toward the target
  (`0x00AEFC37`). Both rotations come from `0x00AD30C0`.
- A blend other than 1.0 mixes the original and the solved local matrix
  through `0x00AE05D0` (`0x00AEF87E`, `0x00AEFCC3`).
- The two local matrices are written through interface virtual `+0x2C`
  (`0x00AEF8CF`, `0x00AEFD15`).

The foot fixation and foot placement steps also pass 0.0 and 180.0
(`0x00FF0FBC`) in parameter fields `+0x30` and `+0x34`. The solver reads
neither field.

## Ray provider

STATIC. The provider is `DefaultIKRaycast` (vtable `0x010A940C`). Its
constructor `0x00AD4020` stores the group mask 6 at `+0x08` and clears the
optional filter flag at `+0x0C`. `0x00AD3FE0` can install an 8-byte optional
filter at `+0x10`. The query, slot 1 `0x00AD3FA0`, passes start, direction,
group mask, length and the optional filter to `0x00AF93D0`. That function
caps the length at 1e10 (`0x010A986C`) and calls `0x00B016E0` with the mask and
the exclusion value 2 (`0x00AF9410`). The
[query descriptor](../resource/attribute-resource-and-scene-binding.md#query-descriptor-construction)
takes the mask at `+0x2C`, so mask 6 admits shape groups 1 and 2. The
[shape tests](camera-collision-query-filter.md#shape-level-admission) are
recorded separately.

STATIC. Two query sites were found, foot placement `0x00ADE6D0` and hip
adjustment `0x00AE3B90`. Both belong to the objects the loader does not create.

## Foot placement code

This section describes code with no static path from the loader.

STATIC. The loader `0x00ADE350` fills these fields. "Scaled" means multiplied
by the loader scale argument.

| Record | Object | Use |
| --- | --- | --- |
| `+0x70` | `+0x64` | ray lift, scaled |
| `+0x78` | `+0x6C` | ray length, scaled |
| `+0x34..+0x3C` | `+0xF0` | first sole offset, scaled |
| `+0x40..+0x48` | `+0x100` | second sole offset, scaled |
| `+0x58..+0x60` | `+0xC0` | upper ankle limits |
| `+0x64..+0x6C` | `+0xD0` | lower ankle limits |
| `+0x7C` | `+0x0C` | blend time, its inverse goes to `+0x10`, or 0 when it is not above 0.00001 |
| `+0x94..+0x9C` | `+0x160` | ankle angle factors, read only when record byte `+0x09` is at least 1 |

The start step `0x00AE00C0` converts the ankle limits from degrees with
`0x010A90FC`.

STATIC. The query `0x00ADE6D0` casts one ray per foot. The direction is (0,
-1, 0) rotated by the root matrix (joint index -1) and normalized. The start is
the foot joint position moved back along the direction by `+0x64`. The length
is `+0x6C`.

- On a hit it forms two points. Each is the hit position plus a root-rotated
  unit sole offset times the smaller of `|v| / normal.y` and `2|v|`.
  With `normal.y` not above 0.00001 the factor is `|v|`.
- The first point becomes the goal `+0x110` only when it is higher than the
  foot (`0x00ADEBE2`). Otherwise the goal is the foot position.
- Byte `+0x42` is set when the second point is higher than the foot
  (`0x00ADEC28`).
- On a miss the goal is the foot position, and (0, 1, 0) is stored as the
  remembered normal `+0x90` (`0x00ADEC65`).

INFERRED. The code can raise a foot onto higher ground. It does not lower a
foot, because no branch selects a goal below the foot. The hip code below can
lower the whole leg.

STATIC. The step `0x00ADF1E0` passes the goal to the two-bone solver with
blend `+0x18 * +0x5C`, where `+0x5C` is 1.0. The goal height is stored without
a visible time filter: the factor `+0x58` is set to 1.0 on both branches
(`0x00ADF260`). When the end joint `+0x4C` is -1, the start step installs
`0x00ADF000` instead.

STATIC. The ankle part of `0x00ADF1E0` runs when byte `+0x40` is set:

- With `+0x42` clear it lowers the weight `+0x14` through slot 13 and blends
  the end joint toward the last solved ankle matrix `+0x170` by `+0x14 * +0x18`
  (`0x00ADFA63..0x00ADFB2C`).
- With `+0x42` set it raises the weight through slot 13 and solves the ankle
  with the remaining steps.
- It moves the hit normal into the end joint space with the inverse joint
  matrix and normalizes it (`0x00ADF381..0x00ADF537`).
- `0x00AE0410` compares the result with the reference vector `+0x150`. It
  returns two wrapped angle differences in x and z and 0 in y.
- The angles are multiplied by `+0x160`, then clamped to at least `+0xD0` and
  at most `+0xC0` (`0x00ADF554..0x00ADF56C`).
- The resulting rotation is blended by `+0x14` through `0x00AE05D0` and written
  to the end joint through interface virtual `+0x2C` (`0x00ADFA20`).

STATIC. Slot 13, `0x00ADDA40`, changes `+0x14` by `+0x10 * dt * +0x1C` and
clamps it to 0..1. A rate of 0 or of at least 100000 (`0x010A96F0`) counts as a
full step. The base constructor `0x00ADD970` sets `+0x1C` to 1.0. The instance
update replaces it with context float `+0x54` through `0x00ADD7D0`.

## Hip adjustment code

This section also describes code with no static path from the loader.

STATIC. The idle step `0x00AE4730` waits for a valid hip joint `+0x40` and at
least one foot entry in the vector `+0x70`. The ray pass `0x00AE3B90` casts one
ray for each foot whose byte `+0x80` has bit 0 set. The ray starts at the foot
joint position moved up by foot `+0x20` and runs along root down with length
foot `+0x24`. The ground point is the hit position plus the scaled sole offset
foot `+0x10`. With object byte `+0x45` set it is the hit position alone, and the
reference foot point is projected onto the root plane. The pass stores a signed
distance at foot `+0x0C`:

- not above 0 when the ground point is not above the reference foot point
- positive when it is above and object byte `+0x44` is set
- 0 when it is above and `+0x44` is clear, and 0 on a miss

STATIC. The step `0x00AE3FE0` chooses and applies the offset:

- It takes the smallest distance over the feet that are enabled and hit
  (`0x00AE4020..0x00AE4059`). With no such foot it keeps the last value `+0x50`
  and lowers the weight `+0x14`. Otherwise it stores the value and raises the
  weight.
- It subtracts 0.001 (`0x010A970C`).
- With byte `+0x54` set and a magnitude of at least `+0x48`, the value is
  multiplied by the weight `+0x14`. Otherwise it is used directly when a foot
  hit and is 0 when none did.
- While `+0x88` is below the duration `+0x84`, the value is a linear mix from
  `+0x80` to the new value, and `+0x88` grows by the frame time. Afterwards
  `+0x80` follows the value. The constructor clears all three fields
  (`0x00AE4560`). `0x00AE3B00` stores the duration and restarts the timer when
  it changes the enable byte of a named foot. It has no rel32 caller and no
  dword reference.
- The offset along root down is moved into the hip parent space, subtracted
  from the local translation of the hip joint, scaled by the member weight
  `+0x18` and written through interface virtual `+0x2C` (`0x00AE4389`).

INFERRED. The hip follows the foot with the smallest signed distance. A
negative distance lowers the hip, so that this foot can reach lower ground.

## Look-at additions

`0x007A4CD0` is not an entry of the look-at solver. It stores a turn, as the
[turn chase page](chara-turn-chase.md) records. The solver itself is recorded
on the [look-at page](look-at-ik-record-and-solver.md). These reads add to it:

- STATIC. `0x00AE99C0` is the dead zone test. It divides the length of the
  angle delta by the length of the vector (`h * cos a`, `v * sin a`). Here `a`
  is the direction of the delta, and `h` and `v` are the horizontal and vertical
  limits from `O+0x8C..O+0x98`, picked by the sign of each delta and scaled
  through `0x00AE98F0`. A ratio below 1.0 sets `O+0x33`. After a new goal is
  taken, that byte restores the old goal (`0x00AED6BB`).
- STATIC. `0x00AE9830` returns a scale factor, and `0x00AE98F0` returns the same
  factor times a limit. `O+0x9C` is the minimum of the first part, so record
  `+0x6C` has a reader. That part is
  `m + (1 - m) * clamp((L - x) / L, 0, 1)`, where `x` is the current angle and
  `L` is the range limit on the side opposite to the delta. It is smallest when
  the angle leaves a range limit.
- STATIC. `O+0xA0` is the minimum of a second part, `n + (1 - n) * clamp(x / L,
  0, 1)`. It multiplies the first only when the current angle and the goal have
  opposite signs or the current angle has the larger magnitude. The factor
  scales the slow zone in `0x00AEA570` (`0x00AEA812..0x00AEA88B`).
- STATIC. `0x00AECBB0` clamps the horizontal goal to `O+0xBC..O+0xC0` and the
  vertical goal to `O+0xB4..O+0xB8`.
- STATIC. `0x00AED520` keeps the last `O+0x4C` weight entries when that count is
  above 0. Each joint uses the entry that is its delay value in updates old. A
  joint is skipped until that entry exists.
- STATIC. `O+0x1C`, a factor of the solve speed, is copied from context float
  `+0x54` by `0x00ADD7D0` (called at `0x00ACBBA4`). The copy is made only when
  the update counter byte `+0xF1` is 0. Bit 2 of `IKInstance` byte
  `+0x24` forces it to 0 (`0x00ACBBC5`).
- STATIC. `0x00AE9420` advances each joint timer `+0x114` through `0x00AF52B0`
  until it reaches the duration `+0x110`. While the timer runs, `0x00AF75E0`
  writes the joint through the blend `0x00AF8270`. Otherwise it writes the
  result directly (`0x00AF7E5D..0x00AF8015`).

## Ragdoll

STATIC. The controller factory `0x00ACA9C0` switches on the group kind through
`0x00ACAC04`. Kinds 1, 2, 3, 6 and 9 all create the 0x28-byte base object with
constructor `0x00AC9240` (`BaseInstance`, vtable `0x010A8FF0`). Kind 7 creates
`IKInstance`.

STATIC. The `RagdollInstance` constructor `0x00AD7D50` has no rel32 caller and
no dword reference. It sets type code 3 and vtable `0x010A94FC`. That vtable is
referenced only there (`0x00AD7D9A`) and in the destructor (`0x00AD7DEE`).

INFERRED. No statically visible code constructs a `RagdollInstance`. A kind 3
group would receive the base object. The scanned files hold only group kinds 4
(700), 7 (255) and 8 (336).

## Open

- The meaning of actor virtual `+0x268`, of bit 1 of actor dword `+0x2830` and
  of bit 2 of the context dword `+0xC0`.
- The names that reach `0x00A088C0`.
- The Euler order in `0x00AF75E0` and the matrix order of the ankle rotation.

## Reproduction

```text
ghidra disasm 0x00ACC240 -n 260
ghidra disasm 0x00ACC160 -n 60
ghidra disasm 0x008320D0 -n 70
ghidra disasm 0x0065A6F0 -n 30
ghidra disasm 0x00A08A80 -n 70
ghidra disasm 0x00AE11B0 -n 160
ghidra disasm 0x00AE14A0 -n 50
ghidra disasm 0x00AEEC00 -n 900
ghidra disasm 0x00ADE6D0 -n 340
ghidra disasm 0x00ADF1E0 -n 480
ghidra disasm 0x00AE3B90 -n 260
ghidra disasm 0x00AE3FE0 -n 220
ghidra disasm 0x00AE99C0 -n 150
ghidra disasm 0x00AE9830 -n 60
ghidra x-ref to 0x00ADE350
ghidra x-ref to 0x00AE4950
ghidra x-ref to 0x00AD7D50
```
