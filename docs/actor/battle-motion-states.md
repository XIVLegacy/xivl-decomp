# Battle motion states, stance speed factor and stop foot

This page records the state numbers of the battle motion machine, the states
that movement and turns select, a movement speed factor that the machine
writes each update, and the source of the foot flag used by stop motions.

## Verdict

| Claim | Tier | Where |
|---|---|---|
| Battle turns select `cbbm_trn_*` for turn mode 0 and `cbbm_hitrn_*` for mode 1 | STATIC | [turn listener](#turn-listener) |
| The battle update writes a movement factor of 1.0, 0.75 or 0.5 by motion state | STATIC | [speed factor](#movement-speed-factor) |
| A locked target selects side and back states, so sideways movement runs at 0.75 and backward at 0.5 | INFERRED from the two rows above and the selection | [movement states](#movement-states) |
| The full-body gate is true for idle, turns, hit turns, activation and deactivation | STATIC | [full-body gate](#full-body-gate) |
| The stop foot flag is computed from the two foot locators on each member update | STATIC | [stop foot flag](#stop-foot-flag) |
| No player bank names the side starts, the side and back stops or the hit turns, so those states play the row's second name | MEASURED for the names, INFERRED for the play | [installed rows and names](#installed-battle-rows-and-names) |

## Input and method

Retail 1.23b `ffxivgame.exe`, image base `0x00400000`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`. The
observations are GNU objdump disassembly of the cited ranges and reads of the
cited tables, strings and constants through the PE section table, with Python
standard library reads. The install census reads the files under
`client/chara/pc` of game version `2012.09.19.0001`. No live retail session was
observed.

## State numbers

STATIC. The battle name builder `0x008A8DD0` indexes its names by the state
dword at machine `+0x2C`. The names are listed under
[motion state tables](locomotion-selection.md#motion-state-tables). `NN` is the
two digit number that the builder substitutes.

| State | Name | State | Name |
|---:|---|---:|---|
| 1 | `cbbm_id0` | 14, 15, 16 | `cbbm_NNl_l`, `NNr_r`, `NNb_b` |
| 2, 3 | `cbbm_hitrn_l`, `_r` | 17, 18, 19, 20 | `cbbm_NNf_lp0`, `NNl_lp0`, `NNr_lp0`, `NNb_lp0` |
| 4, 5 | `cbbm_trn_l`, `_r` | 21, 22 | `cbbm_NNf_stp_ls`, `_rs` |
| 6, 7 | `cbbm_trn_bl`, `_br` | 23, 24 | `cbbm_NNl_stp_ls`, `_rs` |
| 8, 9 | `cbbm_NNf_f_ls`, `_f_rs` | 25, 26 | `cbbm_NNr_stp_ls`, `_rs` |
| 10, 11 | `cbbm_NNf_l`, `_r` | 27, 28 | `cbbm_NNb_stp_ls`, `_rs` |
| 12, 13 | `cbbm_NNf_bl`, `_br` | 29, 30 | `cbbm_activ`, `cbbm_deact` |

The [end-of-clip callback](battle-state-machine.md#end-of-clip-callback-0x008ab8b0)
sends 2 to 7 and 21 to 28 to state 1, 8 to 13 to state 17, 14 to 18, 15 to 19
and 16 to 20.

## Turn listener

STATIC. The battle installer `0x008C03C0` supplies `0x008AFD20` to the turn
listener setter `0x007A7FB0` (`0x008C049A..0x008C04C2`). It receives the turn
class and mode of the [turn start](chara-turn-and-field-consumers.md) and
calls the battle setter `0x008ACB90(state, 1, 10, 0, 0)`: force 1, blend 10,
no phase. It tests no current state. The clip end returns to state 1.

| Class | Mode 0 | Mode 1 |
|---:|---|---|
| -3 | 6 `trn_bl` | 2 `hitrn_l` |
| -2 | 4 `trn_l` | 2 `hitrn_l` |
| -1 | 4 `trn_l` | 2 `hitrn_l` |
| 1, 2 | 5 `trn_r` | 3 `hitrn_r` |
| 3 | 7 `trn_br` | 3 `hitrn_r` |

Class 0 and modes other than 0 and 1 request nothing. The byte map is at
`0x008AFDDC`, the tables at `0x008AFDD0` and `0x008AFDE4`. The mode comes from
the record word through `0x00FC0B78`: words 0 and 1 give mode 0, word 2 gives
mode 1, word 3 gives mode 2 and word 4 gives mode 3. A mode 2 turn, which the
[player turn request](chara-turn-and-field-consumers.md#player-turn-request)
posts for a target other than the anchor, therefore plays no motion in the
battle stance either. The producer of word 2 was not traced.

The other listeners the installers supply:

The posture dispatch of `0x007AC5A0` (byte table `0x007AC78C`, jump table
`0x007AC75C`) reaches each installer.

| Posture | Listener | Installer call | Setter | Mapping |
|---|---|---|---|---|
| `0x5B` | `0x008B1F70` | `0x008C0739` | `0x008AFE00` | as the battle listener |
| `0x0F` | `0x008BB9B0` | `0x008C0BA9` | `0x008B5840` | states 2 to 5 as the [field listener](chara-turn-chase.md#turn-class-motion-states), modes 0 and 1 alike |
| `0x5C` | `0x008BE880` | `0x008C0DA9` | `0x008BBA40` | as `0x008BB9B0` |

The setter `0x008ACB90` loads the Cibm row of the turn name through
`0x007B1D40` (`0x008ACCA1`, `0x008ACCD3`), and the field setter `0x008B2610`
does the same (`0x008B2715`). The turn start calls the listener at
`0x007B0607` before `0x007A4CD0` reads the
[turn duration](locomotion-timing-and-turn-rate.md#cibm-row) at `0x007B0631`.
INFERRED: a mode 0 turn with a listener takes its duration from row byte
`+0x13` of the turn motion it selects, when that row exists.

## Movement speed factor

STATIC. The battle machine update `0x008A8CB0`, bound at `0x007BAAB0`, writes
a float to controller `+0x1E8` on every call through `0x007A49F0`
(`0x008A8CB3..0x008A8CEA`). The byte map `0x008A8D48`, indexed by state minus
14, and the table `0x008A8D3C` select it.

| State | Factor |
|---|---:|
| 14, 15, 18, 19, 23 to 26 | 0.75 (`0x00F5988C`) |
| 16, 20, 27, 28 | 0.5 (`0x00F62F60`) |
| every other state, including 0 to 13, 17, 21, 22, 29 and 30 | 1.0 |

The update `0x008A95B0` of the posture `0x5B` machine, bound at `0x007BAB56`,
writes the same factors through the byte map `0x008A9648`. These two are the
only direct callers of `0x007A49F0`. The field update `0x008AA030` does not
write `+0x1E8`. `0x007A762A`, in the reset `0x007A7570`, and `0x007AB2E1` also
store 1.0 there.

`+0x1E8` is one of the multipliers of the
[ordinary displacement](character-movement-displacement.md) through
`0x007A7E50`, and of the remote
[chase step](remote-actor-auto-move.md).

## Movement states

STATIC. The battle motion callback `0x008BF0A0` runs the stop handler
`0x008AD070` for level 0. For another level it runs the locked routine
`0x008AF060` when a target is resolved, else the unlocked routine
`0x008ADEA0` (`0x008BF102..0x008BF142`). Requests below use blend 10.

### Locked target

The class is the [locked-on class](locomotion-timing-and-turn-rate.md#locked-on-facing)
of target heading minus movement heading: 0 within 45 degrees of forward, 1
backward, 2 and 3 the two sides.

| Current state | Class 0 | Class 1 | Class 2 | Class 3 |
|---|---:|---:|---:|---:|
| 1 to 16, 21 to 28 | 10 | 16 | 14 | 15 |
| 17 to 20 | 17 | 20 | 18 | 19 |

The routine picks the row by the current state (byte map `0x008AFCDC`, tables
`0x008AFCF8` and `0x008AFD08`) and skips a request for the current state (for
example `0x008AF10D`). It requests nothing from state 0, 29 or 30.

### No target

- From states 1 to 7 and 21 to 28 the class against the current facing picks a
  start as in the field machine: -1 to 8, 1 to 9, -2 to 10, 2 to 11, -3 to 12,
  3 to 13 (class table `0x008AF040`).
- From 18, 19 or 20 the routine requests 17. From 17 it requests nothing.
  Starts 8 to 16 continue.
- Before that dispatch, when the oldest retained history state at `+0x54` is 8
  to 13 or 17 to 28 and the class against the history facing is -3 or 3, it
  requests 12 or 13 (`0x008ADED4..0x008AE15D`, history map `0x008AF004`).

### Stop

`0x008AD070` first tests the [stop window](locomotion-timing-and-turn-rate.md#stop-window)
`0x007A4950` and the predicates `0x007A52E0` and `0x007A5300` on owner
`+0xB80`. Any true result requests state 1 unless it is current
(`0x008AD0B8..0x008AD0E2`, `0x008ADC43`). Otherwise the foot flag picks the
stop (byte map `0x008ADE88`, table `0x008ADE78`), all with blend 10:

| Current state | Flag clear | Flag set |
|---|---:|---:|
| 8 to 13, 17 | 21 | 22 |
| 14, 18 | 23 | 24 |
| 15, 19 | 25 | 26 |
| 16, 20 | 27 | 28 |

Other states request nothing on this arm.

INFERRED. With a target locked, forward movement uses 10 and 17 at factor 1.0,
sideways movement 14, 15, 18 and 19 at 0.75, and backward movement 16 and 20
at 0.5. Without a target the selected states keep 1.0.

## Installed battle rows and names

MEASURED. The `cibm` tables were parsed from the `SEDB` `RES` directories of
the files under `client/chara/pc` as rows of stride `0x2E`. The
[row layout](locomotion-timing-and-turn-rate.md#cibm-row) gives the columns.

| Rows | Byte `+0x13`, turn duration | Byte `+0x29`, stop window | Second name, usual value |
|---|---|---|---|
| `cbbm_trn_l`, `_r` | 20, 25 or 30 | `0xFF` | `cbbm_id0` |
| `cbbm_trn_bl`, `_br` | 20 to 47 | `0xFF` | `cbbm_id0` |
| `cbbm_hitrn_l`, `_r` | 20 | `0xFF` | `cbbm_id0` |
| `cbbm_03f_f_ls`, `_l`, `_r`, `_bl`, `_br` | | 10 or 20 | `cbbm_id0` for `f_ls`, `cbbm_03f_f_ls` for the others |
| `cbbm_03l_l`, `03r_r`, `03b_b` | `0xFF` | `0xFF` | `cbbm_03l_lp0`, `03r_lp0`, `03b_lp0` |
| `cbbm_03l_lp0`, `03r_lp0` | `0xFF` | `0xFF` | `cbbm_03f_lp0` |
| side and back `_stp_` | `0xFF` | `0xFF` | `cbbm_id0` |

MEASURED. No file under `client/chara/pc` holds the NUL terminated name
`cbbm_03l_l`, `cbbm_03r_r`, `cbbm_03b_b`, any side or back `cbbm_03?_stp_*`,
`cbbm_hitrn_l` or `cbbm_hitrn_r`, the form a bank name table uses. The
[bank census](locomotion-bank-census.md) lists the `03f` and `lp0` entries and
the `trn` entries.

INFERRED. The live actor plays the second name for those states through the
[clip fallback](locomotion-timing-and-turn-rate.md#clip-fallback). The state
number, and so the speed factor and the next state, stay those of the request.
A locked sidestep therefore shows the side loop clip, a side or back stop the
battle idle, and only the `03f` rows give a stop window.

## Full-body gate

STATIC. The [gate](effect-caster-and-damage-side.md#full-body-gate-0x007a3ee0)
reads `0x008A8C50` for states `0x02` and `0x51`. With the numbers above it is
true for none (0), idle (1), hit turns, turns, `activ` and `deact`, and false
for every start, loop and stop.

## Stop foot flag

STATIC. `0x007A4A10` returns bit 1 of byte `+0x68` of the member at
`C+0x2130` (`0x007D0B70` masks `0x02`). That member is the one the
[footstep detector](../resource/footstep-detector-and-ground-material.md) uses.
Its resolver `0x007D0560` stores the indices of `EID_MOT_FOOT_R` at `+0x58`
and `EID_MOT_FOOT_L` at `+0x5C`. The member update `0x007D0FF0` calls
`0x007D0EE0` (`0x007D11D5`), which does nothing while either index is
negative. It reads the third translation component, matrix offset `+0x38`, of
both locators, called `l` and `r` here, and compares each with the value kept
from the previous call at `+0x60` (left) and `+0x64` (right).

| Left rose | Right rose | Bit 1 |
|---|---|---|
| no | yes | set (right) |
| yes | no | clear (left) |
| equal answers | equal answers | set when `r > l`, else clear |

Both compares are strict. Bit 2 of the same byte is set when `r > l`. The new
values are then stored. The flag is therefore a property of the current pose
and not an alternating counter.

INFERRED. The component is the forward axis in the model's own space. The
[footstep detector](../resource/footstep-detector-and-ground-material.md#detector-0x007d0ab0)
compares the `+0x34` float of the same slot's matrices with 0, the actor
origin. The space that owner slot `+0x60` returns was not traced.

## Open

- The producer of turn record word 2, which selects the hit turns.
- The predicates `0x007A52E0` and `0x007A5300`.
- Which `H+0x08` target a remote actor holds, and so which routine it runs.
- The movement routines of the posture `0x5B` machine.
- Whether a stance change can leave a factor below 1.0 in `+0x1E8` without
  passing state 30, whose update writes 1.0.
