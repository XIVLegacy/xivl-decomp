# Transmission Tower shutter clock

For an admitted, immediate `0x00D9` start of the selected Transmission Tower `isgrp_000012` TimeLine, the ordinary transform delta uses the scene group's current processed tick count and the retained rates. With the selected scene configuration still at 30.0, both multipliers still at their initialized 1.0, and the ordinary clock slot enabled, the exact step is `trunc_i32(10000 * f32(f32(X) / 10000))`. For example, X = 10000 gives 10000 ticks and X = 7000 gives 6999 ticks. The zero-phase start uses authored block origins of zero for both actions and bypasses the extra seek loop. Clip begin and the first update retain their separate elapsed rule.

## Selected item and rate writers

STATIC. The selected TimeLine initialization calls the Layout creation helper `0x00A784CA -> 0x00A02F20` on the CutScenePlayer J returned by `0x00A02360`. Its factory `0x00A78D80` constructs LayScheduler S through `0x00A84EE0` with table `0x010A0464`. The helper wraps S in a CutSceneObject W through `0x00A03098 -> 0x00A05000` with table `0x010942E4`, links S and W through S+0xB8/W+8, and inserts item K with K+4 = S and K+8 = W at `0x00A030D9..0x00A0311D`. H+8 retains the returned W at `0x00A784D5`. With the Layout constructor's clear S+0x91 mask 0x20 retained, K takes the direct common update branch at `0x00A026D0 -> 0x00A0280B`. See the selected queue realization in `xivl-decomp:docs/resource/transmission-tower-rendering.md#conditional-timeline-queue-realization-bypass` and item construction in `xivl-decomp:docs/resource/ferry-door-schedulers.md#timeline-queue-item-identity`.

STATIC. The ordinary `0x00D9` handler `0x00585320 -> 0x0059D590` packages action `0x7F` with phase zero and second argument -1. On the admitted path, `0x0080250B` resets the group TimeLines and `0x0080256B` invokes H slot 3. Slot 3, `0x0109F490 -> 0x00A77D10`, invokes the W phase/start methods with H+8 present. The phase lands at S+0x1CC through W slot 33 `0x00A03880 -> 0x00A1B8B0`. The direct start retains the current wrapper rate. The queued request branch can change phase if its timestamp at request +0x3C is nonzero. See `xivl-decomp:docs/resource/transmission-tower-rendering.md#repeated-manual-requests`.

| Current operand | Initial value | Reader or competing writer |
| --- | --- | --- |
| J+0x48 | f32 1.0 at `0x00F54F70` stored at `0x00A01B0A` | Read at `0x00A02652` |
| W+0x24 | f32 1.0 at `0x00FB7A60` stored at `0x00A0504F` | Common update calls W slot 25 `0x01094348 -> 0x00A03740` at `0x00A02823`. It reads W+0x24 with W+8 present and otherwise returns 1.0. |
| W+0x24, separate rate action | Caller f32 | Action `0x8B` reads request +0x30 and calls H slot 17 at `0x008025EA..0x008025F8`. H cell `0x0109F4C8 -> 0x00A77E70` forwards the float to W slot 24 `0x01094344 -> 0x00A03720`. The setter checks W+8 through W slot 14 `0x0109431C -> 0x00A03600`, then stores to W+0x24 at `0x00A03734`. |
| S+0xC8 | Zero at `0x00A1ED2A` | A nonzero value selects the common 128.0 override at `0x00A0283D..0x00A0284E`. Separate W methods `0x00A03A20`, `0x00A03A00` and `0x00A03A40` lead to conditional writes 1, 3 and 2 at `0x00A1C5E9`, `0x00A1C613` and `0x00A1C629`. |

INFERRED. A successfully initialized and retained item supplies both selected constructor multipliers to its ordinary update while those 1.0 values persist. A later admitted rate action can change W's multiplier independently of the start phase.

## Scene producer and ordinary update

STATIC. In the normal scene callback path `0x004E9320 -> 0x00A49B10`, group range 100..499 receives a pointer to the processed count at `0x00A4A109..0x00A4A118`. Group 130 (`UPDATE_CUT_SCHEDULER`) reaches `0x00A48970`, gets the same J through `0x00A02360` and forwards the pointer to `0x00A025C0` at `0x00A48977`. The alternate scene group walk covers 466..520. The normal selected initializer sets configuration +4 to f32 30.0 through slot 1 at `0x004E9F14`. Through J+0x74's selected world, RaptureWorld slot 4 `0x00FB6F54 -> 0x0060DE60` returns the shared ApplicationConfiguration. Its slot 2 `0x00A558C0` reads +4. See `xivl-decomp:docs/resource/action-queue-scheduler-handoff.md#framework-callback-entry`, `xivl-decomp:docs/resource/attribute-resource-and-scene-binding.md#character-factory-and-world-provider` and `xivl-decomp:docs/resource/ferry-door-schedulers.md#conditional-ordinary-clip-delta`.

The measured scene producer converts elapsed through the QPC path to 300000 units per second at `0x00A4FDD0`, with signed carry quantization at `0x00A49EE1..0x00A49F23`. Mode, cap, clear, configured add/scale and intervening callbacks can affect the delivered signed dword X. The clock update uses the current value through the shared pointer. See the [scene clock](../actor/character-movement-displacement.md#selected-scene-clock-input)
and its [selected initialization](../actor/character-movement-displacement.md#selected-scene-clock-initialization)
for the measured input, zero carry and default count modifiers.

For finite, in-range inputs under normal rounding, define R1 as the configuration rate read at `0x00A025F2`, R2 as its separate reread at `0x00A0261F`, j as J+0x48, w as W slot 25's result and clipFactor as the clock getter result. Use positive R1 and R2 and a nonzero d:

```text
g = trunc_i32(300000.0 / R1)
d = trunc_i32(300000.0 / R2)
q = f32(f32(X) / f32(d))
p = f32(q * j)
rate = 128.0 if S+0xC8 is nonzero, otherwise f32(p * w)
clipFactor = S+0xE4 if S+0xE8 is nonzero, otherwise 1.0
delta = trunc_i32(f64(f32(g)) * f64(clipFactor))
```

`0x00A025F8 -> 0x00A20490` stores g at `0x00A204A9` in `0x012ED240` before the J+0x20 disabled and X-zero guards. `0x00A02625..0x00A0266E` computes d, q and p. `0x00A02823..0x00A02871` computes and passes rate to LayScheduler slot 13 `0x010A0498 -> 0x00A1B810 -> 0x00A20390`, which stores S+0xE4 and clamps a finite negative rate to zero. The same item S enters `0x00A1F3C0` at `0x00A02883`. The regular clip delta uses the current g and clock getter `0x00A203B0`, with the final multiply in f64 and signed conversion at `0x00A20FCA..0x00A20FDC`. A zero S+0xE8 selects the getter's 1.0 branch. The scheduler can clear that byte at `0x00A1F522` when S+0xC8 is 2, S+0x91 mask 1 is set and signed S+0x4C is positive, and writes 1 on the other branch at `0x00A1F52B`. This getter branch carries its own clip admission conditions. X comes from the current callback input. The authored extent and image default g = 10010 have separate roles.

## Immediate start and competing seek

STATIC. With S+0x90 mask 0x10 set after construction/reset, `0x00A1F4E7` invokes `0x00A1E540`. The selected BlockInstance points to template 1. The ordinary `@CBKT` builder `0x00A2A334..0x00A2A355` retains the header+0x10 body through `0x00A2AE70 -> 0x00A2AD90 -> 0x00A2B0D0` in Block+4. Block slot 1 `0x01098ACC -> 0x00A2B100` reads u32 at body+0x10. The selected installed `open` and `clos` template 1 reads are zero.

| Alias | Template 1 header | Body | Slot 1 file field and value |
| --- | --- | --- | --- |
| `open` | `0x4E20` | `0x4E30` | `0x4E40`, 0 |
| `clos` | `0x5410` | `0x5420` | `0x5430`, 0 |

INFERRED. On the immediate phase-zero path, the comparison at `0x00A1E648..0x00A1E673` uses this zero plus phase against the difference between the saved and current S+0xA0/+0xA4. With the same times retained across the checked getters, the difference is zero and `0x00A1E673` branches directly to `0x00A1E6DF`, bypassing the additional update loop. A nonzero S+0x1CC can instead take `0x00A1E59B..0x00A1E5AD` and write 128.0 to S+0xE4 before its timed loop, independently of S+0xC8. The common-block override and this start-phase override are distinct.

The clip's begin stores overshoot and its first update preserves that elapsed value and zeros delta. Later eligible running updates use delta. The selected transforms begin at tick zero and their ends are 1000000 (`open`) and 250000 (`clos`). The admitted threshold update can supply the endpoint before ordinary cleanup. See `xivl-decomp:docs/resource/transmission-tower-rendering.md#start-template-and-terminal-sample` and `xivl-decomp:docs/resource/ferry-door-schedulers.md#conditional-ordinary-clip-delta`.

## Portable acceptance and evidence

Use the finite ordinary arithmetic above with admitted same-item updates. For equal retained 30.0 config reads, unit multipliers, S+0xC8 zero, S+0xE8 enabled and X = 10000, expect 10000. At X = 7000 expect 6999, and at X = 30000 expect 30000. If the first clip update starts with zero overshoot, 100 and 25 subsequent admitted steps of 10000 respectively first reach the two authored ends. With the same inputs except j = 0.5 and w = 1.5, expect 7500 at X = 10000. With R1 = 60.0 and R2 = 30.0, expect 5000 at X = 10000 with unit multipliers. With a retained nonzero S+0xC8 and enabled clock getter, the common factor at X = 10000 is 128.0 and the arithmetic gives 1280000. With the getter disabled it gives 10000. X = 0 skips regular item iteration after the global divisor write. These are arithmetic checks over conditional inputs.

Source identity is 1.23b `ffxivgame.exe`, 15996808 bytes, SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base `0x00400000`. Reproduce with a PE section reader and LLVM i386 disassembly at the listed address spans. Check f64 300000.0 at `0x00F67020`, f32 128.0 at `0x012EC3C4`, and the two 1.0 literals listed above. Walk the two embedded SCBs from the authenticated original `data/03/E7/00/0B.DAT`, 22512 bytes, SHA-256 `b7598ff9aedc1af4cda3cefb3372cc83e49e51445b2eb04ba77905d250827088`. SCB starts are `0x4C50` and `0x5240`. Read the `@CBKT` child through the `@CRST` directory and follow its first header's chunk length to template 1. Read the field at template header+0x20.

UNKNOWN. Live rate retention, earlier callback writes to X, dispatch delays, first observed overshoot, frame cadence, operation context admission, sample visibility and wall-clock playback remain unobserved.
