# Status pose and face

This page records how the status ids that an actor holds change its standing
idle and its face, and which two ids start a poison effect. The movement effect
of the same ids is on
[status movement flags](status-movement-flags.md), which also owns the
[route](status-movement-flags.md#array-writers) that fills the id array. The
delay before a new id array applies is on
[state ring serials](part-break-state-drain.md#the-delay-drain).

## Identity and method

Executable: retail FINAL FANTASY XIV 1.23b `ffxivgame.exe`, 15996808 bytes,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
image base `0x00400000`. Addresses are VAs. Instructions were read with Capstone
and the `ghidra` CLI. STATIC means read from instructions or data. MEASURED
means read from installed 1.23b resources. INFERRED means concluded from those
reads. UNPROVED means no evidence settles it. No client ran, and the look of the
clips was not checked.

`C` is the CharaActor, `S = C+0x590` its posture state and `A = C+0xB50` the
status array object, with 20 u16 ids at `A+4`.

## Id table

STATIC. `0x007BA190` receives `A` and reads all 20 slots
(`0x007BA1E0..0x007BA263`). Names are the `status_names.csv` rows cited on the
[flags page](status-movement-flags.md#ids-and-flags).

| Wire ids | Named row in the block | Case |
| --- | --- | --- |
| `0x6D60` to `0x6D69` | Sleep | sleep |
| `0x6D6A` to `0x6D73` | Bind, Fixation | weak |
| `0x6D74` to `0x6D7D` | Heavy (228021) | weak |
| `0x6D7E` to `0x6D87` | Charm | weak |
| `0x6D88` to `0x6D91` | Flee | weak |
| `0x6D92` to `0x6D9B` | Doom (228051) | weak |
| `0x5ADA` | Gold Lung | poison bit `0x40` |
| `0x5ADB` | Goldbile | poison bit `0x20` |

`weak` is a label of this page. The sleep case is tested first
(`0x007BA269`), then the weak case (`0x007BA2FA`), then the default, so slot
order does not matter. Stun `0x59E7`, Petrification `0x59DC` and every other id
are not tested and take the default.

| Case | Face | `cbnm_id0` becomes | `cbbm_id0` becomes |
| --- | --- | --- | --- |
| sleep | `cfxf_die` | `cbnm_wekid_2lp` | `cbbm_wekid_2lp` |
| weak | `cfxf_ouch` | `cbnm_wekid_2lp` | `cbbm_wekid_2lp` |
| default | `cfxf_default` | not replaced | not replaced |

The strings are at `0x00FE6E54`, `0x00FE6E98`, `0x00FE6F00`, `0x00FE6E60`,
`0x00FE6EA4`, `0x00FE6E7C` and `0x00FE6EC0`.

A zero byte `A+0x2C` selects the default for every id (`0x007BA1BE`). The
[flags page](status-movement-flags.md#array-writers) lists its writers.

## Idle replacement

STATIC. `0x007B9420(map, from, to)` adds a name pair to one of two maps at
`S+0x320`, stride `0x0C`, and `0x007B49A0(map, from)` removes it. The status
pose uses map 1. Map 0 has two users:

- the [chant loop pose](cast-selector-schedulers.md#cast-loop-pose), whose
  routine also sets a guard idle there
- the idle set routine `0x0065C4C0(name)`, which maps both idle names to one
  given name, or removes both for a null name. Actor commands `0x29`
  (`0x00663093`) and `0x2A` (`0x006630B0`, null name) call it, and so does the
  [RaptureNqIdleSetClip](../resource/cut-scheduler-clip-payloads-ranks-14-22.md#rapturenqidlesetclip)
  route.

The lookup `0x007B1960` searches map 0 first. A chant pose or a set idle
therefore hides the status idle while it is present, and the status idle returns
when it is removed.

The only keys that the calls of `0x007B9420` pass are `cbnm_id0` and
`cbbm_id0`, so only a request for one
of those standing idles changes. Walk, run, turn, stop, draw, sheathe, cast and
hit motions keep their names. An actor that walks takes the replacement at its
next idle selection.

### Restart

STATIC. After the map writes, `0x007BA190` requests the idle again when the
posture phase `C+0xB3D` is not 1 to 13 and `0x007A3EE0` is true. That predicate
tests the idle sub-states of the installed machine, which are 0 and 1 for the
field machine. A failed test skips only the restart. The face and the map writes
have already happened.

The desired state `C+0xB3A` selects the restart call, each with blend count 10:

| Desired state | Call |
| --- | --- |
| 0 | `0x008BF770` |
| 2, `0x51` | `0x008BF020` |
| `0x0F` | `0x008BF960` |
| `0x5B` | `0x008BF240` |
| `0x5C` | `0x008BFB90` |

A [CIBT record](../resource/motion-resource-request.md#installed-cibt-records) of
the new clip replaces the count. No old and new status are compared, so every
applied status entry restarts a standing idle, also one with no id of the table.

### Missing clip

STATIC. `0x007B9030` retries a `cbnm_` name as `cbbm_`, and the setter then tries
the second name of the motion row (`0x007B1AA0`). When both fail no request is
made. INFERRED: the motion that was playing continues.

## State gate

STATIC. The committed state `C+0xB39` must be 0, 2, `0x0F` or `0x5B`
(`0x007BA19A..0x007BA1B1`, byte map `0x007BA60C`). In any other state, KO and
sitting among them, the routine takes `0x007BA4F4`. That arm pushes the default
face, removes both map 1 entries and leaves the poison bits alone.

The mounted state `0x0F` passes the gate and gets the face. Its idle name is
`cbnm_ch_id0`, which is not a key, so its pose does not change. State `0x5B` uses
`cbbm_id0` and does change.

Casting is not a main state here. The map 1 entries stay set under a cast.

## Callers

STATIC. The direct callers of `0x007BA190` are:

| Call | When |
| --- | --- |
| `0x007BF4A8`, `0x007BF70F` | once after a [ring drain](part-break-state-drain.md#ring-layout-and-drain-rule) that applied a status entry |
| `0x007BACBA` | each posture commit |
| `0x007BAF33` | the death updater, in death phase 1 |
| `0x007BC100`, called at `0x00664CF6` | model activation |
| `0x006639B4` | actor command `0x43`, which has [no live sender](status-movement-flags.md#array-writers) |

An admitted posture change first runs `0x007B69D0` (`0x007C0E95`), which pushes
the default face and removes both map 1 entries. The commit then calls
`0x007BA190` on the retained ids, so the pose returns after a draw, a sheathe, a
stand up, a dismount or a revive. The posture constructor and the release that
precedes a model load [reset the committed state](crafting-presentation.md#limits-of-the-wait) to
`0xFF`, so the call at activation takes the default arm and the pose comes with
the first commit.

## Face request

STATIC. The sleep and weak cases call `0x007A9CE0` with the face name
(`0x007BA27C`, `0x007BA30D`). It stages a request with fade 10 and hold -1, which
the actor update pushes with the lock bit set. The default face is pushed
directly with fade 10 and the lock bit clear (`0x007BA3D5`, `0x007BA53E`). The
[expression stack](expression-stack-and-lip-object.md#expression-request) owns
both routes.

- While the last stack entry holds the lock bit, a request with a hold above 0
  is refused. The face clips inside body motions pass a hold of their end
  plus 1, so the status face outlasts hit reactions.
- Both status names are in the blink hold list and neither is in the lip hold
  list, so with hold -1 the blink stays held until the next push.
- An actor without the face motion shows no status face, because the request
  returns when a resource of the name does not resolve. Which monsters hold the
  two motions was not measured.

The face of a knocked out actor does not come from this routine. MEASURED: in
c001 the motions `cbnm_dedpose`, `cbbm_dedpose`, `cbnm_ded` and `cbbm_ded` carry
`cfxf_die` themselves. In m021 `cbbm_dedpose` and `cbbm_ded` carry it and
`cbnm_dedpose` does not.

## Poison effect

STATIC. A poison bit of byte `C+0xB7D` that turns on calls
`0x0065AFA0(0x39C, 0)` (`0x007BA480..0x007BA4E8`). That routine queues an entry
of category `0x7F` and request type 6 with the actor as source and target. Its
name row, 900 plus 24, is `dmst_pois`. A bit that turns off starts and stops
nothing, and an id that stays present does not start it again.

MEASURED. `dmst_pois` is in the RES `chr\sch\pc\cmn\btlcmn` of resource
`0x15D90000`, `data/15/D9/00/00.DAT`, 4973264 bytes, SHA-256
`10b8d7dc501a14a640e8338b0e17d2cc521756583fe4ed68859071d004b453e6`. A frame is
[10000 ticks](../resource/cut-scheduler-clip-timing.md#time-unit) at the 30.0
rate, so the ActionClip spans 38 frames:

| Clip | Start tick | Content |
| --- | ---: | --- |
| sound clip | 0 | one sound |
| ActionClip | 0 | ACB `dmst_poi`, to tick 380000 |
| colour fade | 30000 | 1, 1, 1, 1 to 1.3, 1.6, 1, 1 |
| colour fade | 60000 | back to 1, 1, 1, 1 |

The duration fields of the two fades are 2 and 5. STATIC: the clip update
`0x008262A0` treats that field as a frame count. It multiplies it by 300000 and
divides by 30 (`0x00826336..0x0082634F`), and turns the ticks back into frames
for `0x008422E0`, which divides the colour change by the count.

## Installed clips

MEASURED over `client/chara`.

| Tree | Bank of the clip | Models with a clip | Models with body banks and neither clip |
| --- | --- | --- | --- |
| `pc`, `cbnm_wekid_2lp` | `act/cmn/fid/base/0001`, 100 to 180 frames | 11, each with both clips | c010, c021, c024, c025 |
| `pc`, `cbbm_wekid_2lp` | `act/<set>/bid/base/0001`, 79 to 180 frames | the same 11 | the same four |
| `mon` | mostly `act/emp_emp/bid/base/0000`, 24 to 200 frames | 72, of which 70 hold both. m051 holds only `cbbm`, m910 only `cbnm` | m036, m056, m091, m524, m704, m708, m709, m854, m909, m999 |

Frames are at 30 a second. For c001 the `cbnm` clip has 100 frames, and the
`cbbm` clip has 100 in `emp_emp`, 90 in `clw_clw` and 140 in `2bw_emp`.

The CIBT record `all` of these clips has count 10, curve 2 and flag 0. The record
`out` has count 15 for `cbbm` and 20 for `cbnm` in the pc banks and part of the
monster banks. In 31 `cbbm` and 30 `cbnm` monster records `all` has 20 and `out`
has 40.

STATIC. The `out` record does not act on the status idle. Its lookup
`0x00851D80` has [one direct caller](../resource/motion-resource-request.md#cibt-blend-records),
in `0x007B8720`. The restart runs `0x008BF770`, `0x008B2610` (calls `0x008B27E0`
and `0x008B2832`), `0x007B9030` and `0x007B7700` (call `0x007B9396`), which reads
only `0x00851E00` (`0x007B7978`). A status idle therefore ends by the record of
the incoming motion.

In c001 and m021 the `cbnm_wekid_2lp` motion carries its own face clip
`cfxf_ouch` with fade 10, and the `cbbm_wekid_2lp` motion carries none.

## Open

- What the clips look like. That `wekid` is a weakened stance is INFERRED from
  the name.
- UNPROVED: which face a sleeping actor shows when `cbnm_wekid_2lp` starts in the
  frame of the status request. The refusal tests the pushed stack only and one
  pending request is held, so a clip request staged later in that frame would
  replace `cfxf_die`. Once the locked entry is on the stack the clip request is
  refused.
- UNPROVED: what an actor shows when no clip name resolves.
- UNPROVED: whether the restart of an unchanged idle is visible.
- The meaning of request type 6 and whether another route ends the poison effect
  early.
