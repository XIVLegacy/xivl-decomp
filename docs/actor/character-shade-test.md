# Character shade test

INFERRED: the client dims one directional light on a character that stands in
lane `dwev_00` with collision geometry close above it on the sun's or moon's
side. By day that is the main light, by night the sub light. The ambient term,
the other directional light, point lights, the cube terms and fog keep their
own values.

## Binary and method

`ffxivgame.exe`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VA. Instructions were decoded with Capstone and
Ghidra. MEASURED marks values from a structure-only read of installed layout,
timeline and skeleton files. Nothing here was observed in a running client.

`F` is the fade object at CharaActor `+0x1530`, which also holds the
[visibility alphas](actor-visibility.md#spawn-fade).

## Verdict

| Claim | Tier | Section |
| --- | --- | --- |
| Only actors with character light copies in a lane whose name contains `_00` are tested, and not during a cut | STATIC | [Gates](#gates) |
| The line is 5.0 long and starts at the `EID_HEIGHT` element. It aims at the sun object, or at the opposite point when the sun is below the start | STATIC | [Line](#line) |
| A hit scales DirLight slot 0 or slot 1 to 0.25 | STATIC | [Tint](#tint) |
| Slot 0 is the main light, dimmed by day, and slot 1 the sub light, dimmed by night | INFERRED | [Tint](#tint) |
| One actor is served at a time, and a change served once fades over a nominal 0.333 s | STATIC | [Service and fade](#service-and-fade) |

## Gates

STATIC. CharaActor slot 142 (`0x006679C0`) calls `0x00843680` at `0x006682F5`.
While bit `0x01` of `F+0x1C` is set, that routine runs the fade tick
`0x00842A00`, then `0x00842D90`, which reaches the line query `0x008426A0`
through `0x00842CC0`. The query needs all of these
(`0x0084270F..0x00842775`):

- bit `0x10` of `F+0x24`
- no active cut. The caller forces the test off while the cut manager byte
  `+0x180` of [spawn fade](actor-visibility.md#spawn-fade) is set
  (`0x00667A8D..0x00667AA4`)
- a controller with a probed DrawEnv
- a nonnull actor `+0x110`
- a source name at controller `+0x64` that contains `_00` (`0x00FEB188`)

If one fails, the result is white, as for a miss in daylight. MEASURED: of the
`dwev_` names in the installed files up to 40 MB under `data/28`, `29`, `61`,
`92` and `AB`, only `dwev_00` contains `_00`.

The constructor sets bit `0x10`. Actor setup clears it at `0x00664BC8` for an
actor that takes the
[plain light copies](../resource/chara-engine-samplers-and-light-inputs.md#which-actors-take-the-plain-copies),
so BG object models skip the test. No later instruction that sets it was found,
so it stays clear if the actor then loads a character model. The search covered
`+0x1554` displacements and the code at `0x00841F00..0x00843800`.

STATIC. This path has no test for the player's own actor, a rider or a mount.
Each CharaActor tests from its own position. Weapons run no query. The weapon
controller copies the owner's two tints to each weapon model
(`0x0084841E..0x00848449`).

## Line

| Part | Rule | Tier |
| --- | --- | --- |
| Start | Actor position plus the translation of the `EID_HEIGHT` element matrix (`0x00842030`). The matrix is in root space, so no actor heading or scale is added. Without the element, the actor position plus 1.0 in y | STATIC |
| Aim point | Position of the object `sdw0_sun` in the first queued weather layout that holds one, else of `sky0_sun` in the sky layout at weather manager `+0x7C` (`0x007E2140`) | STATIC |
| Direction | Aim point minus start, normalized, y times 4.0 (`0x00FEE2A0`), normalized again. When y is below 0 the whole vector is negated (`0x008427EA..0x008428E3`). Without a weather manager it is straight up | STATIC |
| Length | 5.0 (`0x012D0E28`) | STATIC |
| Filter | Group mask `0x00010006`, exclusion byte 3 and surface mask 1, the values of the [camera line](camera-collision-query-filter.md#filter-inputs) | STATIC |

MEASURED. The 15 installed `client/chara/pc` skeletons that carry `EID_HEIGHT`
bind it to `n_root` at `(0, y, 0)`. The y value runs from 0.936 (`c005`,
`c006`) to 2.25 (`c007`) and is 1.77 on `c001`.

INFERRED. With the sun 45 degrees up, the line rises about 4.85 and runs about
1.21 sideways. The test therefore finds cover near the character, mostly
overhead. It reads collision shapes, not drawn models.

INFERRED. At night the line points away from the sun, which is the moon's side
of the [orbit](../resource/zone-lighting-source-and-time-of-day.md#lane-light-orbits).
The test never reads the moon object.

## Tint

STATIC. A hit gives 0.25 on all lanes (`0x0134E4D0`) and a miss gives 1.0. Bit
`0x20` of `F+0x24` records whether the direction was kept (1) or negated (0). A
failed gate records 1. The eased value goes to one model slot and white to the
other (`0x00842DE4..0x00842E00`):

| Bit `0x20` | Eased value | White | Light dimmed (INFERRED) |
| --- | --- | --- | --- |
| 1 | `+0xE4`, DirLight slot 0 | `+0xEC`, DirLight slot 1 | Main |
| 0 | `+0xEC`, DirLight slot 1 | `+0xE4`, DirLight slot 0 | Sub |

The [character lighting page](../resource/chara-lighting-model.md#light-inputs)
owns the path from the model slots to the shader. The light names assume the
[usual light order](../resource/zone-lighting-source-and-time-of-day.md#draw-time-light-list-and-rules).
A lane that lists one directional light has no slot 1 light, so the test dims
nothing there at night (INFERRED).

INFERRED. Shaded over lit value of a white surface that faces the dimmed light,
from the character light copies in lane `00` of `data/29/B0/00/0F.DAT`, with
only that light and the ambient, before the tone step:

| Time | Red | Green | Blue |
| --- | --- | --- | --- |
| 09:00 | 0.29 | 0.35 | 0.37 |
| Noon | 0.30 | 0.36 | 0.34 |
| Midnight | 0.53 | 0.47 | 0.40 |

`17.DAT` gives 0.25 at noon, because its ambient is about 0.001. Any other light
or cube term on the surface raises these ratios.

## Service and fade

STATIC. The global `0x0134E4C4` holds the one actor being served. An actor that
finds it 0 stores itself. On its next update it runs the query and stores 0
(`0x00842CD7..0x00842D60`). The claim precedes the gates, so actors that fail
them also take turns. The only other clear found is in the CharaActor
destructor, for its own claim (`0x00841F90` from `0x00666362`). The deactivation
reset `0x00842B40` clears bit `0x01` of `F+0x1C` without releasing a claim.

INFERRED. With N actors updating in a fixed order, each is served once every
N + 1 frames. A claimed actor that stops updating, or is deactivated, blocks the
test for all until it is served or destroyed.

STATIC. Each service writes bit `0x20` and sets the step to a tenth of the
remaining difference (10.0 at `0x00F67848`, `0x00842CF8..0x00842D40`). The tick
adds the step times the [frame delta](chara-turn-chase.md#delta-unit) and stops
at the target, so a change served once takes 10 units, a nominal 0.333 s.

INFERRED. A sooner service shortens the step and stretches the tail. That
happens with fewer than 9 actors at 30 frames per second, or fewer than 19 at
60. With one actor, 50 percent of the change takes about 0.23 s, 90 percent
about 0.7 s and 99 percent 1.4 to 1.5 s. The wait for the first service comes on
top.

The main to sub switch also waits for a service, while the value keeps fading.
INFERRED: a gate that fails at night moves the remaining dim value from slot 1
to slot 0 at once, where it fades out.

STATIC. Only the fade object constructor was found to set the shade value
(`F+0x90`) to 1.0 at once. The deactivation reset `0x00842B40` leaves it alone,
and the path tests no position change. INFERRED: a warp or model reload that
keeps the actor object keeps the old value until a later service. A new actor
starts at white.

## Open

- Whether the sky layout, and so `sky0_sun`, follows the camera. If it stays at
  the world origin, the direction shifts across a field.
- Where `sdw0_sun` stands in the weather layouts that hold it, and which places
  use them. A fixed object would not follow the clock.
- Whether an actor in lane `00` is given the one point light of smaller sort
  value that puts sub before main. The test would then dim sub by day and main
  by night.
- Whether a computed write sets bit `0x10` of `F+0x24` or the shade value.
- How often a claimed actor stops updating, and the actor update order.
- The look on screen, and how the tint overlaps with the shadow map, which
  darkens the whole colour through its own factor.

## Reproduction

`ghidra disasm` at `0x00843680`, `0x00842D90`, `0x00842CC0`, `0x008426A0`,
`0x00842030`, `0x007E2140`, `0x00842A00`, `0x00843330`, `0x00842B40`,
`0x008DDFE0` and `0x008DE030`.
