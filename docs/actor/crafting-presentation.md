# Crafting presentation routing

The FFXIV 1.23b client owns class/tool-specific crafting motions, persistent
material and element effects, and transient result effects. These surfaces are
presentation consumers. They do not determine progress, durability, quality,
success, inventory changes, or recipe eligibility.

Native addresses refer to the pinned executable with image base `0x00400000`
and SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.

## Crafting corpus and motion banks

The decoded crafting inventory contains 875 files, 1,453 schedulers, 7,884
clips, and 864 motion headers, with no parse failures. Category 16 resolves its
character bank relative to the actor's equipped craft/tool directory:
`alc_alc`, `arm_arm`, `blk_blk`, `cok_cok`, `gld_gld`, `lth_lth`, `sew_sew`,
or `wod_wod`.

The packed selector retains the shared layout:

```text
(category << 24) | (characterBank << 12) | effectBank
```

The principal motion banks are:

| Presentation | Main-hand bank | Off-hand bank | MTB timing |
| --- | ---: | ---: | ---: |
| Rapid | 0001 | 0004 | 150 frames at 30 fps |
| Standard | 0002 | 0005 | 150 frames at 30 fps |
| Careful | 0003 | 0006 | 150 frames at 30 fps |
| Ability B | 0009 | 0010 | 80 frames at 30 fps |
| Completion joy | 0101 | 0101 | 135 frames at 30 fps |
| Completion upset | 0102 | 0102 | 240 frames at 30 fps |

The resource graph proves authored motion duration, not when the server accepts
another command or when the UI unlocks. Wait is supplied separately from the
main/off-hand motion selection. Ability B retains effect bank 2, while
completion joy/upset use their distinct completion banks.

## Craft posture transitions

STATIC. States `0x1E`, `0x1F` and `0x20` run through the guarded posture
selection of the
[posture producer](locomotion-selection.md#guarded-posture-selection-and-commit).
`S` is `actor+0x590`, `u32[S]` is the actor, `S+0x5A9` is the committed byte,
`S+0x5A8` the selected byte, `S+0x5AA` the desired byte and `S+0x5AD` the
phase. The phase-0 committed tables `0x007C1D54/0x007C1D20` send committed
`0x1E` to `0x007C127F` and committed `0x1F` or `0x20` to `0x007C15AD`.
Committed 0 sends desired `0x1E`, `0x1F` and `0x20` to `0x007C105D` through
`0x007C1DD0/0x007C1DB4`.

"Post" below is the call `0x0065AA70(actor, id)` of the
[controller state writer](weapon-slot-attach-and-sheathe.md#controller-state-writer).

| Committed, desired | Arm | Work and commit |
| --- | --- | --- |
| 0, `0x1E` to `0x20` | `0x007C105D..0x007C10A1` | Selected `0x1E` for each of the three values (`0x007C106B` for `0x1F` and `0x20`), phase 6 |
| `0x1E`, `0x1F` | `0x007C12F8` | Selected `0x1F`, installer `0x008BF550(R,holder,0)` (`0x007C1323`), post `0xDD` (`0x007C146D`), commit in the same visit (`0x007C147B`) |
| `0x1E`, `0x20` | `0x007C12A3` | Selected `0x20`, installer `0x008BF640(R,holder,0)` (`0x007C12C2`), post `0xDF` (`0x007C1495`), commit in the same visit (`0x007C14A3`) |
| `0x1E`, any other value | `0x007C1137` | Selected 0, phase 7, subphase 1 |
| `0x1F` or `0x20`, any admitted value | `0x007C15AD` | Selected `0x1E` without a test of the desired byte, installer `0x008BF450(R,holder,0)` (`0x007C15DB`), post `0xDB` (`0x007C1729`), phase 12 |

The arms for committed `0x1F` and `0x20` therefore reach `0x1E` before any
other state, and so does a change from committed 0 to `0x1F` or `0x20`. This
includes a desired value 1 or 3. The `0x1E` row sends 1 and 3 to the exit
like any other value that is not `0x1F` or `0x20`. Commit is
`0x007BA850`, which copies selected to committed.

Phase 12 (`0x007C1A93`) waits for bit `0x2000` of `S+0x5B4`, then commits and
clears the phase (`0x007C1CB9..0x007C1CC0`). Phase 0 clears mask `0x3400`
of that dword before it dispatches (`0x007C0EA1`).

Phase 6 is `0x007BD660`. Subphase 1 passes its owner gates and calls the
installer `0x007AC5A0(S,0)` at `0x007BD6FD`, which reaches `0x008BF450` for
selected `0x1E`, then sets bit 31 of `actor+0x474`. Subphase 2 waits for
`0x007AC240` to accept `cblm_id0_p_1` or `cblm_id0_p_2lp`, or `cblm_id0_1` or
`cblm_id0_2lp` (`0x007BD772..0x007BD7D9`), and requests idle kind 2 through
`0x00665140`. Subphase 5 waits for bit `0x400` clear, clears bit 31 of
`actor+0x474` and posts `0xDB`. Subphase 6 waits for bit `0x2000`, commits
and clears the phase (`0x007BD9DE..0x007BD9F6`).

The first publication from committed `0xFF` runs the tracked phase 1,
`0x007BC110`. It posts `0xDC`, `0xDE` or `0xE0` for selected `0x1E`, `0x1F`
or `0x20` and calls `0x007AC5A0(S,1)` at `0x007BC241`.

## Craft body motion machine

STATIC. The machine `R` is `S+0xC0`. The constructor of `S` calls the
constructor of `R`, `0x008ABC80`, with the actor (`0x007B72F0..0x007B72F7`).
It stores the actor at `R+0` and zero at `R+0x2C`, the current motion index.
The installer `0x007AC5A0` calls `0x008BF450`, `0x008BF550` and `0x008BF640`
for selected `0x1E`, `0x1F` and `0x20`.

`0x008A9DC0` copies packed strings from `0x01059AD8..0x01059B50` into 16-byte
stack slots and returns the slot of an index:

| Index | Name | Index | Name | Index | Name |
| ---: | --- | ---: | --- | ---: | --- |
| 1 | `cblm_id0_1` | 4 | `cblm_id1_m_1` | 7 | `cblm_id1_s_1` |
| 2 | `cblm_id0_2lp` | 5 | `cblm_id1_m_2lp` | 8 | `cblm_id1_s_2lp` |
| 3 | `cblm_id0_3` | 6 | `cblm_id1_m_3` | 9 | `cblm_id1_s_3` |

Each installer takes a flag as its second explicit argument. A nonzero flag
requests the loop (2, 5 or 8) with blend count 0 and invokes the retained
readiness holder at once. A zero flag requests a transition motion with blend
count 10 and then calls `0x007A3010`:

| Installer, flag 0 | Motion index |
| --- | --- |
| `0x008BF550` | 4 |
| `0x008BF640` | 7 |
| `0x008BF450` | 6 when `R+0x2C` is 5, 9 when it is 8, otherwise 1 |

The exit `0x008BF730` requests index 3 with blend count 10 and calls
`0x007A3010`.

All requests go through `0x008B2050(R,index,force,blend)`. It acts when the
index differs from `R+0x2C` or `force` is nonzero. It stores the index, binds
the completion `0x008B2180` and calls `0x007B9030` on `actor+0x438` with the
name, `1.0`, curve value 1, the blend count, phase 0, a byte that is 1 only
for indices 2, 5 and 8, two zero bytes, the completion holder, the index and
zero. When that call returns zero in AL, `0x008B2050` invokes the holder at
once (`0x008B2135`). `0x007B9030` returns zero only through `0x007B93E3`,
which the name and MCB checks reach from `0x007B90F5`, `0x007B9142` and
`0x007B9160`.

Its other exits return 1 through `0x007B93DF`. Among them are these refusals,
which store no new holder and do not complete the request:

- Actor virtual `+0x268` is nonzero (`0x007B907B`).
- The pending count below is positive (`0x007B9088`).
- The accepted name equals the stored name and the first dword of the holder
  argument is zero (`0x007B919F`). `0x008B2050` binds its holder first.
- `0x007B7700` returns zero (`0x007B939D`). Its one zero return is for a
  nonzero actor virtual `+0x268` (`0x007B774F..0x007B7757`).

Its seven direct calls, at `0x008BF4E8`, `0x008BF52B`, `0x008BF5E8`,
`0x008BF614`, `0x008BF6D8`, `0x008BF704` and `0x008BF758`, all pass `force`
1. The byte for indices 2, 5 and 8 sets request bit 28, so those requests
retain no completion holder. The
[playback argument contract](locomotion-selection.md#playback-arguments-0x007b9030)
owns the packed fields and the CIBT record that can replace the blend count.

The completion switches on the stored index, its second stack argument
(`0x008B21B1`, table `0x008B25E0`):

| Completed index | Work |
| --- | --- |
| 1, 6, 9 | Calls `0x007A3040`, invokes the holder at `R+4`, then requests loop 2 with blend count 10 unless `R+0x2C` is already 2 |
| 4 | The same, with loop 5 |
| 7 | The same, with loop 8 |
| 3 | Calls `0x007A3040`, invokes the holder at `R+0x18`, then calls `0x007A4120` on `S`, which reaches `0x008BF770(S+4,0)` on the field machine and its transition `0x008B2610` with state 1, force 1 and blend count 0 |
| 2, 5, 8 | No work |

The holder at `R+4` is the one the posture arm built over `0x007A3D80`, which
sets bit `0x2000` of `S+0x5B4`. The holder at `R+0x18` is built over
`0x007A3D70` at `0x007AC426..0x007AC431` and sets bit `0x1000`. The chains
are therefore 1 to 2, 4 to 5, 6 to 2, 7 to 8 and 9 to 2, with 2, 5 and 8 as
loops.

### Exit motion reachability

STATIC. The `0x1E` row to phase 7 is the craft route to motion 3. Phase table
`0x007C1CDC` entry 7 reaches `0x007BDAE0`. Its subphase 1 passes the owner
gates and calls `0x007AC400` at `0x007BDB6E`. That routine dispatches on
committed `S+0x5A9` through `0x007AC544/0x007AC520`. Committed `0x1E` reaches
`0x007AC489`, which calls `0x008BF730` when selected is not `0x1F` or `0x20`
(`0x007AC489..0x007AC4A2`). Committed `0x1F` and `0x20` take the default.
`0x007AC4A2` is the one direct call of `0x008BF730`.

Phase 7 then waits for the signed sum `actor+0x464 + actor+0x44C` to be at
most 1, requests idle kind 0, waits for bit `0x400` clear and posts `0xCF`.
Subphase 7 waits for bit `0x1000`, which the completion of motion 3 sets,
then commits, installs the field machine and clears the phase
(`0x007BDE58..0x007BDE9F`).

## Desired state during a craft transition

STATIC, for an accepted transition request, under the conditions of
[Limits of the wait](#limits-of-the-wait). A desired byte written while that
craft transition motion plays is not applied by the posture selection until
the completion of that motion has run.
No queue of intermediate craft states exists in `S`. `S+0x5AA` is one byte,
and the next admitted phase-0 visit compares its value at that time with the
committed byte. How a received `0x0134` reaches that byte, including the
delayed component queue that can retain a later value for a while, is on the
[posture inputs section](locomotion-selection.md#posture-inputs-and-selected-machine).

Two things hold a new desired byte:

1. Phases 6, 7 and 12 do not run the phase-0 predicate, and the checked
   craft work of those phases does not read `S+0x5AA`. Phases 12 and 6 end
   only after bit `0x2000`, and phase 7 only after bit `0x1000`. On the
   transition path these bits come from the completion above.
2. The arms from `0x1E` to `0x1F` or `0x20` commit at once and leave the
   phase at 0. The
   [phase-0 predicate](locomotion-selection.md#guarded-posture-selection-and-commit)
   `0x007A7220` then returns false while twice the dword at `actor+0x474` is
   signed-positive, which means while its low 31 bits hold a positive count.

The count is the pending transition count:

- The actor constructor builds the sub-object at `actor+0x438` through
  `0x0065F297..0x0065F29D` and `0x007B2240`, which stores the actor at its
  `+0`. Its initializer `0x007B21E0` zeroes `+0x3C`, which is `actor+0x474`.
- `0x007A3010` adds 1 to the low 31 bits and keeps bit 31. `0x007A3040`
  subtracts 1 in the same way. Both receive `actor+0x438` from the craft
  installers, the exit and the completion. Both do nothing when
  `0x0065C1C0`, which returns bit 0 of the byte at `[actor+0x2B5C]+0x40`,
  returns nonzero.
- The zero-flag installer paths and the exit add 1 after the request. The
  completion cases 1, 3, 4, 6, 7 and 9 subtract 1 before they invoke their
  holder or request a loop. For a refusal that returns zero in AL, the
  completion runs inside `0x008B2050`, before the matching addition, so the
  pair still sums to zero. A refusal that returns 1 runs no completion there
  and stores no new holder, while the installer or exit still adds 1.
- The predicate admits a phase-0 arm only while the count is not positive,
  and a craft installer adds to it only after its own request. The request of
  a phase-0 arm therefore does not meet the positive count refusal. The count
  at the later submissions of phases 6 and 7 was not traced.
- `0x007B9030` itself returns 1 without submitting a request while the same
  count is positive (`0x007B9081..0x007B9088`). Its `this` is `actor+0x438`.
  A later request through this routine therefore does not replace the playing
  transition motion or its completion holder.

Other posture machines call the same two helpers, so the count is not
specific to craft.

The other conditions of the predicate, a positive timer at `S+0x5A0`, a death
phase 1 to 5 at `S+0x5AC` and the object test at actor `+0x118`, can extend
the wait.

### Limits of the wait

STATIC. These paths bound the statements above:

- `0x007A3040` has 21 direct calls, among them the craft completion calls.
  The calls of other machines were not traced against a pending craft
  transition.
- With bit 0 of the `+0x40` byte set, no craft call changes the count. The
  reset `0x006B5530` clears the bit. A linear sweep of
  `0x006B3000..0x006C1000` found it set only inside the routine at
  `0x006B5950`, for which no relative call or branch and no data pointer was
  found in the image. That sweep does not cover every possible writer, and no
  runtime value was observed.
- `0x007B6A60` writes selected and committed `0xFF` and phase 0
  (`0x007B6BB0..0x007B6BCD`). Its direct calls are `0x006645A6` and
  `0x007B74D0`. The actor routine `0x00664460`, which holds the first, also
  calls `0x007B21E0` at `0x00664609`, which zeroes the count and the holder.
  The next admitted publication then takes the committed `0xFF` row to the
  forced-loop phase 1 path.
- A second submission wrapper, `0x007B8D40`, calls `0x007B7700` at
  `0x007B8FC3` with no pending count test. Its request has bit 28 set
  (`0x007B8F81`), so an accepted request leaves the holder at `actor+0x4A8`
  and the index at `actor+0x4BC` clear. Its seven direct calls are
  `0x007BC275`, `0x007BC2B9`, `0x007BC2EF`, `0x007BC323`, `0x007BC355`,
  `0x007BC67E` and `0x007C18F1`, in posture code. Whether any of them can
  run while a craft transition is pending was not searched exhaustively.

### Completion delivery

STATIC. An accepted request clears the holder at `actor+0x4A8` and the index
at `actor+0x4BC` (`0x007B7700`). When request bit 28 is clear,
`0x007B9030` then stores the new holder and index there
(`0x007B939F..0x007B93BC`). The actor update calls `0x007B4820` with
`actor+0x438` at `0x0066805A`, which calls `0x007AFA90` while the motion
layer stack holds an item. `0x007AFA90` takes the first of the five motion
objects of the newest layer. It reads one value through that object's virtual
`+0x10` and one through `+0x14`, converts each by `30 / 300000` with
truncation, and invokes the holder with the name, the index and an overshoot
when the first is at least the second minus 1. It then clears the holder. An
earlier delivery needs layer flag `0x40000000`, which comes from request bit
31, and bit 31 of `actor+0x474` clear. The craft requests pass zero for the
byte that sets request bit 31.

STATIC. The five objects of a layer record come from the actor.
`0x007B7700` calls `0x0065DB60` five times, at `0x007B77D9`, `0x007B77EB`,
`0x007B77FB`, `0x007B780B` and `0x007B781B`, with the first five dwords of
the request. For a nonzero argument and a nonzero actor virtual `+0x134`
result, that routine calls slot `+0x0C` of the returned object. `0x007B7700`
pushes the five results, as the first five dwords of a record, through
`0x007C7A80` onto the container at `actor+0x43C` (`0x007B803C` or
`0x007B823C`). `0x007AFA90` reads the newest record of the same container
through `0x007C5600`.

The next three subsections trace the two compared values. Addresses are from
`ghidra` CLI disassembly and cross references and from Capstone decoding, with
`pefile`, of the pinned image. RTTI names and vftable cells come from the image
and the [RTTI catalog](../../config/ffxivgame.rtti.json). No client ran.

#### Layer motion objects

STATIC. `0x007C7A80`, which pushes the layer records, has two direct calls,
the two in `0x007B7700` above. Other writes into stored records were not
swept.

The CharaActor virtual `+0x134`, `0x007CD4F0`, returns `u32(actor+0x1C)`, and
virtual `+0x114`, `0x007CD450`, stores a new `RaptureScheduleController`
there (constructor `0x007D4690`). Among the cataloged vftables only
`0x00FC0D34` has `CharaActor` in its class hierarchy.

A writer sweep of `+0x1C` took as roots the executable slots of the primary
vftables of `CharaActor` (`0x00FC0D34`), `CDevActor` (`0x00FBC03C`),
`RaptureActor` (`0x00FEA50C`) and the engine `Actor` (`0x0109CA94`), and the
routines `0x0065F180`, `0x00666130`, `0x006325E0`, `0x006329C0`, `0x007CED70`,
`0x007CEF80`, `0x00A60B80` and `0x00A60F30`, which hold those addresses. It
followed direct calls and tail jumps that receive the incoming object in ECX,
through register and stack copies, over 280 routines. It found these writes
through that object and no address-of:

| Write | Value |
| --- | --- |
| `0x007CD4B4` in `0x007CD450` | New `RaptureScheduleController`, or zero when allocation fails |
| `0x00A5FCB3`, `0x00A5FCC8` in `0x00A5FC50`, the engine `Actor` slot `+0x114` | New engine `ScheduleController` (constructor `0x00A66C10`), or zero |
| `0x00A60C38`, constructor | Zero |
| `0x00A60FD7`, destructor | Zero, after the deleting call on the old value |

The sweep covers only that closure of rooted routines and the direct calls and
tail jumps that keep the object in ECX. It does not cover any other direct
code. Examples are an actor method outside the rooted vftables that only other
classes call, even by a direct call, and a routine that loads an actor pointer
from a field or global and then writes the field or calls such a method. It
also does not cover a write through a pointer passed in another register or on
the stack, through an adjusted sub-object pointer, by a block copy, or in a
callee reached only through an indirect call. It visits each instruction at
most four times and is a static approximation of copies.

The catalog has two concrete classes with `IScheduleController` in their
hierarchy, `ScheduleController` (`0x0109D61C`) and `RaptureScheduleController`
(`0x00FEE23C`). Slot `+0x0C` of both is `0x00A66F80`, which returns a new
`MccObject` (vftable `0x0109D4BC`) or zero. So, within the sweep limits, each
nonnull object of a layer record that `0x007B7700` pushes is an `MccObject`,
including the first one, which `0x007AFA90` reads.

#### Scheduler time and its step

STATIC. `MccObject` slot `+0x10`, `0x00A70C80`, reads the 64-bit time at
`+0xD0+8` of the scheduler at `+0x08`. Slot `+0x0C`, `0x00A70C50`, writes the
same time. `0x007B7700` calls that write with the request phase multiplied by
`300000 / 30`, and the craft requests pass phase 0. `0x00A66F80` builds the
scheduler through an `MccSchedulerFactory`, whose build `0x00A1B570` calls
`0x00A18CB0`. That constructor installs the `MccScheduler` vftable
`0x0109715C`.

The time advances by the
[clock advance](../resource/cut-scheduler-clip-timing.md#time-unit)
`0x00A204D0`. One call adds the truncation of the dword at `0x012ED240` times
the clock rate, plus a nonzero pending delta once, and takes no time delta.
The step `0x00A1F3C0` calls it at `0x00A1F4BA`. That is not one advance for
each step. While byte `+0x90` bit 2 (mask 4) of the scheduler is clear, a step
that reaches this test sets the bit and skips the call. With bit `0x10` of that
byte set, the step also calls `0x00A1E540` at `0x00A1F4E7`, which calls
`0x00A204D0` itself in its loops (`0x00A1E5E4` or `0x00A1E69A`). Its arm for a
nonzero scheduler dword `+0x1CC` first sets the clock rate from the float at
`0x012EC3C4` (`0x00A1E59B..0x00A1E5AD`).

`MccObject` slot `+0x50`, `0x00A71160`, calls scheduler virtual `+0x34` with
its float `+0x1C` multiplied by the call argument, and every normal path then
calls the step on the same scheduler at `0x00A71305`. The schedule controller
calls this slot:

1. `0x00A66F80` appends each new `MccObject` to the vector at controller
   `+0x80` (`0x00A671D2..0x00A671E1`) and sets byte `+0xD0`.
2. The controller constructor `0x00A66C10`, which the Rapture constructor
   calls, builds a framework update record at controller `+0xD8`: adapter
   `0x00A68EF0`, receiver the controller, function `0x00CA1600`
   (`MOV EAX,[ECX]; JMP [EAX+0x18]`), group 158 from cell `0x010935A0`, and the
   name `UPDATE_SCHEDULE_CONTROLLER` from cell `0x010935A4`. It links the
   record at `0x00A66D11..0x00A66D38` into the group heads of the
   [framework record table](../resource/action-queue-scheduler-handoff.md#constructed-record-and-group-membership).
3. The [group walk](../resource/action-queue-scheduler-handoff.md#dispatch-and-argument-cleanup)
   covers groups 100 to 499 from `0x00A4A118` in the SceneThread update, on the
   zero-AL branch described on that page. Slot `+0x18` of both controller
   vftables is `0x00A65BA0`.
4. `0x00A65BA0` requires a nonzero byte `+0xD0`, a nonzero dword behind its
   argument, a nonzero byte `+5`, which the constructor sets to 1, and a
   nonempty vector. It divides that dword by the truncated value of 300000
   over the float that a global object returns. For each object in the vector
   whose virtual `+0x34` returns 1 it calls virtual `+0x50` with the quotient
   (`0x00A65CBC..0x00A65CE3`).

`MccObject` slot `+0x34`, `0x00A70BB0`, returns `+0x10`, the value that slot
`+0x30` stores. Both push paths of `0x007B7700` call slot `+0x30` with 1 on
each new object (`0x007B7D3D`, `0x007B81B6`). So each walk on that branch
calls the step for the objects of a new layer while they keep value 1 and the
gates hold. The step's own
[state gates](locomotion-selection.md#motion-object-state) still apply. Whether
one SceneThread update equals one rendered frame was not traced.

#### Motion length

STATIC. `MccObject` slot `+0x14`, `0x00A70C20`, returns `+0x24`.
`0x00A71080` fills `+0x24` from virtual `+0x10` of the motion at scheduler
`+0x1D4`, truncated and then converted by `300000 / 30`. `0x00A18D40` stores
that motion at `0x00A18F31`. The other writes of `+0x1D4` found in a linear
read of `0x00A17000..0x00A21000` store zero. The motion resolves as follows:

- `0x00A18D40` takes the owner that `0x00A66F80` passes, controller `+0x10`.
  Its vftable `0x01098A2C` is installed by `0x00A29D30`, and its slot `+0x5C`
  returns controller `+0x70`, the actor. CharaActor virtual `+0x11C`,
  `0x00CB1C80`, returns `actor+0x0C`.
- The engine `Actor` constructor stores `actor+0x0C` at `0x00A60CB2` from a
  factory argument. The `RaptureActor` constructor `0x007CEF80` always passes
  the static `RaptureModelObjectFactory` from `0x007CFAC0`, whose slot `+0x04`,
  `0x008C7F70`, builds a `RaptureModelObject` (vftable `0x010653A4`) or returns
  zero. The same actor sweep, run for `+0x0C`, found only this write and the
  destructor's zero, within the limits of that sweep.
- Slot `+0x150` of that object, `0x008DDA10`, returns `+0xF0`. A like sweep
  from the `RaptureModelObject` and `ModelObject` vftables and their holders,
  over 106 routines, found only zero or a new `MotionController` (constructor
  `0x00A6FA00`, vftable `0x0109E464`) written at `+0xF0`. Both sweeps have every
  limit stated under [layer motion objects](#layer-motion-objects), including
  the direct code outside the closure.
- `0x00A18D40` calls controller slot `+0x04`, `CreateMotion` `0x00A6FF00`, and
  then slot `+0x28`, `0x00A70440`, which returns that index of the vector at
  `+0x68`. `0x00A6FC50` fills the vector with a 12-byte
  `MotionLayerController` (vftable `0x0109E2DC`) that holds at `+0x04` the
  `MotionControlLayer` (vftable `0x0113B2B4`) returned by `0x00DFC9F0`.
- Slot `+0x10` of the wrapper, `0x00A726E0`, calls layer virtual `+0x18`,
  `0x00E00E70`. That returns type 0 and the float at layer `+0x08`. The wrapper
  multiplies by 30.0 only for type 1, so it returns the float unchanged.
- Layer `+0x08` is the second value of the range at layer `+0x04`. The
  constructor sets the range to `(0, 0, 30, 30)`. The
  [header scalar consumer](../resource/mtb-header-scalar-consumer.md)
  `0x00DFCA80` replaces it with `(0, v, 30, 30)`, where `v` comes from virtual
  `+0x08` of the parsed container. `ParseMTB_` stores a `MotionCurveContainer`
  at resource `+0x54` at `0x00A30A5A`, `0x00A30BE5` and `0x00A30F73`. The last
  two use constructor `0x00A31A90` with
  [Header `+0x04`](../resource/mtb-container-framing.md#header-payload). The
  first stores 1.0 on the arm that logs a failed version test. Writers of
  resource `+0x54` outside that parser and the accessor's clear were not swept.

The length is therefore Header `+0x04` of the motion's MTB, under these
conditions. The type guard at `0x00A6FED8` passes, so that `0x00DFCA80` runs.
The layer's `+0x78` is zero at that call. The count from container virtual
`+0x0C` (`0x00E09050`) is positive, since the range is written inside that
loop. The parse passes its version test. When the range is not written the
returned length is 0.

#### When the completion runs

STATIC, within the sweep limits and under the conditions above. `0x007AFA90`
compares the scheduler time of the first motion object of the newest layer, in
truncated frames at 30, with the truncated Header `+0x04` of its motion. The
completion runs on the first actor update that finds the time at or above that
length minus 1. The next craft state then takes the latest desired byte.

STATIC. `MccScheduler` slot `+0x34`, `0x00A18950`, sets the scheduler clock rate
through `0x00A1B810` and passes the same float to motion virtual `+0x20`.
`MccObject` slot `+0x50` supplies that float as object float `+0x1C` times its
call argument (`0x00A71182`). On the controller walk the argument is the walk
dword divided by the truncated value of 300000 over f, the global float
(`0x00A65C5B..0x00A65C90`). The clock setter `0x00A20390` stores zero for a
negative value. The motion wrapper slot `0x00A72490` stores the float at layer
`+0x94` through layer virtual `+0x64`. The `MotionController` update
`0x00A6EF50` advances the time of an eligible layer by its own call delta times
30 / 300000, times that value (`0x00A6F12A..0x00A6F172`).

STATIC. The CutScenePlayer update `0x00A025C0` stores the global before its
skip guards (`0x00A025F8`), and at the selected 30.0 configuration rate it
replaces the image value 10010 with 10000
([ordinary clip delta](../resource/ferry-door-schedulers.md#conditional-ordinary-clip-delta)).
INFERRED: 10000 is in effect when the craft scheduler advances. The order of the
two in a frame was not traced. One scheduler clock advance is then the rate in frames at 30, apart from
truncation and a pending delta. One layer update is its call delta in frames at
30 times the same rate.

INFERRED, with two unproved links: the transition motion is drawn at its last
frame when the completion runs, so the next craft state starts when the drawn
motion ends.

1. The scheduler time and the layer time have advanced equally from equal
   starts. The controller call delta, the number of advances of each clock for
   each update, their order against the actor update and their start times were
   not traced.
2. The pose drawn at that update is sampled from this motion layer at its layer
   time with nonzero weight. The sample frame and the layer weight on this path,
   including the effect of the
   [budget pass](../resource/mtb-fixed-motion-calculator.md#layer-walks-to-calculate),
   were not traced.

## Craft idle and one-shot banks

The loader sends postures `0x1E` to `0x20` to posture class 2 and category 16
to `<cid name>/cft/base/<NNNN>`, as the
[weapon set finding](weapon-set-directories-and-battle-banks.md#posture-classes)
records. The eight craft sets under `client/chara/pc/c001/act` were read with
the directory framing of
`xivl-client-data:docs/weapon-class-index-and-attach-table.md`, "Method", and
schedulers with `tools/scb_clip_scheduler.py`. The install is build
`2012.09.19.0001`. Only c001 was read.

MEASURED. `cid/base/0000` is the same file in all eight sets, 271600 bytes,
SHA-256
`9fd9a649943c07c2c1de451e086521bc6fc383e4f9d139040af268812c6f251a`. Its craft
motion entries are `cblm_id0_1`, `cblm_id0_2lp`, `cblm_id0_3` and
`cblm_id0_3sd`. `cid/base/0001` holds the six `cblm_id1_*` motions of the
machine table and no scheduler. `cid/base/0000` is load record `0x28` and
`0001` is idle kind 2 on the
[idle bank page](idle-bank-selection.md#bank-slots-and-paths). The string
`cblm_id0_3sd` does not occur in the executable image, and no requester of
that motion was traced. Weapon records of these motions are in
`xivl-client-data:docs/motion-control-block-weapon-clips.md`.

MEASURED. The twelve `cft/base` banks have the same motion names, scheduler
names, clip classes, start frames and scheduler names in caster clips in all
eight sets:

| Bank | Motion | Schedulers |
| --- | --- | --- |
| `0001` to `0006` | `cblm_act_m_l`, `m_n`, `m_s`, `s_l`, `s_n`, `s_s` in bank order | `main` and `action_main` |
| `0007` to `0010` | `cblm_abl_m_a`, `s_a`, `m_b`, `s_b` in bank order | `sht00` only |
| `0101`, `0102` | `cbem_c_joy`, `cbem_c_upset` | `main` and `action_main` |

In `0001` to `0006`, `0101` and `0102`, `main` holds BindActorClip, a
RaptureCasterSchClip naming `action_main` and a RaptureActionSelectClip at
frame 0 and a ClipSyncClip at frame 50. In `0001` to `0006`, `action_main`
holds two BindActorClips, RaptureSoundClip, MotionClip,
RaptureServerMoveStopClip and RaptureClientMoveStopClip at frame 0,
RaptureActionSelectDamageMccClip and a RaptureCasterManagedSchClip naming
`cft_ex01` at one shared frame, and ClipSyncClip at 149. The shared frames of
`0001` to `0006` are 120, 130, 110, 120, 120 and 124. `action_main` of `0101`
holds BindActorClip and MotionClip, and that of `0102` adds the two movement
stop clips. `sht00` holds BindActorClip, the two movement stop clips and
MotionClip. The banks `0007` to `0010`, `0101` and `0102` hold no
RaptureActionSelectDamageMccClip.

STATIC. The caster clip starts a scheduler from the name that its record holds.
The
[caster clip child start](effect-caster-and-damage-side.md#caster-clip-child-start)
reads the name and creates a scheduler from the `scb` resource that the name
lookup returns, on the effect controller of each listed actor, under the
conditions there.

INFERRED, with three unproved links: playing `main` plays the MotionClip of the
same bank's `action_main` on the crafting actor.

1. The `scb` lookup of the name `action_main`, through the source actor or on a
   miss through the resource manager, returns the `action_main` of that bank.
   The name alone does not select it, since `0001` to `0006`, `0101` and `0102`
   each hold a scheduler of that name and their motions differ.
2. The actor that the caster clip lists is the crafting actor. The list comes
   from the run-time parameter of `main`: its own list, its result rows, or its
   source when it has no rows. The parameter and rows with which a craft `main`
   runs were not traced.
3. The two BindActorClips of `action_main` map the child's source and listed
   actor so that its MotionClip binds that listed actor. This mapping was not
   traced.

### Ability effect banks

MEASURED. The ability banks `0007` to `0010` hold `sht00` and no `main`.
`client/vfx/cft/0001` and `client/vfx/cft/0002` were read with the same method
as the banks above, on the install of build `2012.09.19.0001`.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `client/vfx/cft/0001` | 96016 | `bfe9dcbb608c36256a279c1068394612f655d71c862e3c2fc0cded986f3a15ce` |
| `client/vfx/cft/0002` | 93760 | `e01105e33d3483c2bfed5487657ee4422801fe702bd6098b5cfe366edc7b2827` |

Each holds two schedulers, `main` and the one that its second caster clip
names. `main` holds a BindActorClip at frame 0, a RaptureCasterSchClip naming
`sht00` at frame 0, a second RaptureCasterSchClip and a ClipSyncClip.

| File | Second caster clip | ClipSyncClip frame |
| --- | --- | ---: |
| `0001` | `m_abi_at` at frame 48 | 67 |
| `0002` | `m_abi_bt` at frame 44 | 68 |

The second scheduler holds a BindActorClip, a RaptureSoundClip and an
ActionClip at frame 0 and a RaptureActionSelectDamageMccClip at frame 10, and
no MotionClip. Neither effect bank holds a scheduler named `sht00`, while each
ability character bank does.

INFERRED, with one unproved link beyond the three above: the `main` of a run
with an ability bank comes from the effect bank of its selector, and the lookup
of the name `sht00` from that `main` returns the `sht00` of the loaded ability
character bank, so that its MotionClip plays on the crafting actor.

## Persistent material and element state

Opcode `0x0144` supplies the packed crafting state in its first dword. The
client queues it through `0x007BF270` and applies it through `0x007BB740`.
Byte 1 is the server-authored `SubState.chantId` field.

Native functions `0x0065FFB0` and `0x0065AC70` decode three independent
groups:

| Packed bits | Effect IDs | Names |
| --- | --- | --- |
| `(value >> 14) & 3` | 902-905 | `cft_base`, `cft_base_md`, `cft_base_lg`, `cft_base_ch` |
| `(value >> 12) & 3` | 900 or 906-908 | clear, `gkrs_md`, `gkrs_bg`, `gkrs_gg` |
| `(value >> 8) & 15` | 900 or 909-924 | clear or `gkab_*` element effects |

The first six named element entries are `gkab_fire`, `gkab_ice`, `gkab_wind`,
`gkab_eart`, `gkab_thun`, and `gkab_wate`. The client updates actor fields
`+0x117C`, `+0x1180`, and `+0x1184` with associated dirty bits.

The consumer at `0x0065AD20` packs internal category 127 with the selected
effect ID and queues request types 22, 23, and 24 through `0x00846080`.
Resolver `0x00798470` sends categories at or above 111 through the loaded
scheduler's name-based entry point. This is why category-16 character motion
files alone do not contain the persistent material, spark, and elemental
effects.

## Resident effect banks

The shared resource banks are hash-identified:

| Resource | Bytes | Resources | Craft paths | SHA-256 |
| --- | ---: | ---: | ---: | --- |
| `data/15/D9/00/00.DAT` | 4,973,264 | 1,177 | 159 | `10b8d7dc501a14a640e8338b0e17d2cc521756583fe4ed68859071d004b453e6` |
| `data/15/D9/00/01.DAT` | 1,189,004 | 279 | 31 | `9b1fca85933590e6e4d66a1b670408383519ef70b788a5118c3d61cc3c1df891` |

Both contain scheduler labels for all four material variants. Their authored
VEFF labels are:

| Variant | Scheduler | Authored layer label |
| ---: | --- | --- |
| 0 | `cft_base` | `cft_base1` |
| 1 | `cft_base_md` | `cft_orange1` |
| 2 | `cft_base_lg` | `cft_red1` |
| 3 | `cft_base_ch` | `cft_rainbow1` |

Red and rainbow are explicit asset names. The base color, the gameplay meaning
of the orange-authored layer, and which packed resource bank is resident in a
given session remain unresolved. Asset labels do not prove a white/yellow/red/
prismatic gameplay mapping.

The native owner route reaches `0x00798470`, then queue parent
`0x00844660`, which constructs a 16-byte resource key through `0x0062E2D0`
and looks up resource type `scb` in the actor's resident bank. This proves
name-based scheduler ownership but not the active DAT bank.

## Transient result effects

`0x007A1810` decodes crafting effect type 12, encoded with high value
`0x60000000`, from `CommandResult.effectId`. Its independent fields map as:

| Field | Value | Scheduler |
| --- | ---: | --- |
| Bits 8-13 | 1 | `gkra_succ` |
| Bits 8-13 | 2 | `gkra_grea` |
| Bits 8-13 | 3 | `gkra_faul` |
| Bits 5-7 equal 1, low bits | 1 | `gkac_nq` |
| Bits 5-7 equal 1, low bits | 2 | `gkac_hq1` |
| Bits 5-7 equal 1, low bits | 5 | `gkac_cf` |

These result selectors are separate from combat hit flags and from the
persistent `SubState.chantId` groups. Other variants are capabilities
only until a native result mapping selects them.

## Evidence boundary

The evidence establishes category-16 bank routing, class/tool-relative motion
families, exact MTB timings, the native craft posture transitions and body
motion machine, persistent state decoding, resident scheduler names, and
transient result selectors. The craft posture statements are static reads and
installed-file measurements, and no live synthesis was observed. The evidence
does not establish retail command
cadence, action success formulas, quality or durability changes, material-color
semantics, server publish frequency, active resident-bank choice, or transaction
authority. Those behaviors must not be inferred from motion duration, effect
names, or resource availability.
