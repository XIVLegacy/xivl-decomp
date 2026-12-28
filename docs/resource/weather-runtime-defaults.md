# Weather runtime operands and defaults

Which operand of the retail 1.23b weather blends is the old weather, which
objects receive the blended values, what applies before the first weather
packet, and what is known about the frame clear colour. Binary:
`ffxivgame.exe` (SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`, all locators VA), disassembled with Capstone from the file bytes.
The file census reads an installed client and records names and sizes only.

Owners of the neighboring facts:

- [Weather transition runtime](../net/weather-transition-runtime.md) for the
  packet path, the queue and the fraction.
- [Weather, sky and fog environment path](weather-sky-fog-environment-path.md)
  for the position query and lane names.
- [Limsa rain presentation](limsa-rain-presentation.md) for the DrawEnv blend
  callsites.
- [Projection shadow map](projection-shadow-map.md) for the ScreenEnv Shadow
  fields.

## Verdict

| Claim | Tier | Section |
|---|---|---|
| Every traced weather blend of continuous values is `old + (new - old) * t`, with `t` the packet weather fraction, old the first queue record and new the last | STATIC | [Operands](#operands) |
| Light colour, intensity, ScreenEnv floats and Shadow floats all use that fraction, not the 60 frame spatial fraction | STATIC | [Operands](#operands) |
| Discrete DrawEnv and Shadow fields switch to the new value when `t` reaches 0.5 | STATIC | [Operands](#operands) |
| Wind directions blend with `t`, while wind power curves switch when the wind clock wraps | STATIC | [Wind during a fade](#wind-during-a-fade) |
| The ScreenEnv blend writes into the same-named object of the Sky layout, and that object replaces the queried one in the position holder | STATIC | [ScreenEnv override map](#screenenv-override-map) |
| Without a same-named Sky object the holder keeps an unblended ScreenEnv of the oldest weather | INFERRED | [ScreenEnv override map](#screenenv-override-map) |
| A load through the pending-region path with ID 0 queues the region's first nonzero type 0 weather ID, unless a type 0 child has ID 0 | STATIC for the path, INFERRED that login takes it | [Before the first packet](#before-the-first-packet) |
| A single queued weather is applied at full strength with no fade | STATIC | [Before the first packet](#before-the-first-packet) |
| The target duration starts at 15 seconds | STATIC | [Before the first packet](#before-the-first-packet) |
| `0x0041DDE0` clears the device to opaque black | STATIC | [Clear colour](#clear-colour) |
| The producer of the play-view frame clear colour | NOT FOUND | [Clear colour](#clear-colour) |

## Operands

`0x007E78D0` passes the last queue record's resource as the first argument of
`0x007E6690` and the first record's as the second
(`0x007E79F9..0x007E7A25`). The fraction is the `0x007E2330` result
(`0x007E9332..0x007E933D`). `0x007E6690` hands each pair of trees on as
(new, old, fraction). When the new resource is not ready it uses the old one
twice with fraction 0, as on the
[runtime page](../net/weather-transition-runtime.md#layout-providers-and-environment-receivers).

| Resource tree | Destination on the manager | Blend | Lerp evidence |
|---|---|---|---|
| `+0x3D0` DrawEnv | `+0x20` | `0x007E65A0`, `0x007EB8A0`, `0x008CB080` | `0x007E9E40` computes `B + (A - B) * t` from (out, A, B, t). See the [DrawEnv callsites](limsa-rain-presentation.md) |
| `+0x3F4` lights | `+0x08` | `0x007EB680`, `0x008CAC10` | Colour `+0xC0` through `0x007E9E40` (`0x008CAC45..0x008CAC5C`), intensity `+0xD0` as `old + (new - old) * t` (`0x008CAC7D..0x008CACB5`) |
| `+0x3DC` ScreenEnv | `+0x38` | `0x007E56B0`, `0x007E2AF0`, `0x007E2550` | `0x007E2B6A..0x007E2BCF` |

`0x007EB680` blends three node pointers per name (tree node `+0x60`, `+0x64`,
`+0x68`). They are the base, character and effect copies of one named light, see
[light copies](weather-light-curve-container-shape.md#character-and-effect-light-copies-v).

The fraction that reaches the ScreenEnv blend, and through it the Shadow copy
`0x007E2550`, is the same stack value `0x007E6690` gives the other blends
(`0x007E67CD..0x007E67E7`). `0x007E2AF0` admits each ScreenEnv field group only
when the destination, new and old objects all return true from that group's
virtual predicate, `+0x9C` for the first group and `+0xB4` for the next.

For discrete DrawEnv state, `0x008CB09E..0x008CB0CC` reads the enable byte of
both operands and keeps the old one while the float `0.5` at `0x00F62F60` is
greater than `t`. The Shadow bytes follow the same rule. The wind power curves
do not, see [wind during a fade](#wind-during-a-fade).

`0x007E5160` (`+0x42C`, destination `+0x2C`), `0x007E41D0` (`+0x410`),
`0x007E5550` (`+0x414`) and `0x007E5C00` (`+0x420`) receive the same
(new, old, fraction) from `0x007E6690`. The arithmetic of `0x007E5160` is under
[cube fade](zone-lighting-source-and-time-of-day.md#cube-fade). That of the
other three was not read.

After its own blends, `0x007E65A0` calls `0x007E6460`, which also runs the
[spatial fade](../net/weather-transition-runtime.md#independent-spatial-fade).

### Wind during a fade

STATIC. `0x008CB080` passes the wind objects of the DrawEnvs to `0x008DF380`
(`0x008CB228`). The wind base vector and each set direction blend as
`old + (new - old) * t` through `0x007E9E40`.

The power curves do not blend (`0x008DF210`). At `t` 0 the old curves play and
at `t` 1 the new ones. In between, the destination takes the new curves on the
update where its clock wraps, which is when the previous time is greater than
the current one (`0x008DF2A6..0x008DF2C0`), and keeps them. The clock is on the
[wind page](wind-sway.md#clock).

## ScreenEnv override map

The [runtime page](../net/weather-transition-runtime.md#layout-providers-and-environment-receivers)
owns how `+0x68` and the Sky layout at `+0x7C` are retained. `0x007E90F0`
builds the blend destinations from the resource at manager `+0x68`. For `+0x38` it calls `0x007E7D90` with that resource's `+0x3DC` tree
(`0x007E9143..0x007E9152`). The map keys are the ScreenEnv names of that tree.

For each name, `0x007E7D90` looks the same name up in the Sky layout and stores the result, or null, in tree node `+0x64`
(`0x007E7DDA..0x007E7E29`). `0x007E56B0` blends into node `+0x64` and skips a
name whose pointer is null (`0x007E5816..0x007E581B`). It also skips a name
missing from the new or old tree (`0x007E57EA..0x007E5802`).

The position query reads the same map. `0x007DCEF5` calls `0x007E4630`, which
returns node `+0x64`, and `0x007DCF0D` replaces the holder's `+0x1C` object
only when that value is nonzero. So the blended values and the selected object
are the same Sky layout instance.

Installed Sky layout `0x29B0000E` (25,536 bytes, SHA-256
`d28e924b0863107258c46f868096e696324f8a528bdfdaf113639a747941ce88`) holds the
names `scev_0000`, `scev_00`, `scev_01`, `scev_10`, `scev_11`, `scev_12`, `scev_20`,
`scev_21` and `scev_22`. INFERRED: they are ScreenEnv objects, so a region that
uses this Sky layout takes the blended tone and shadow of its lane from it.

Census of the installed layouts that the `sky*` rows of the region table name
(structure-only read): 21 of the 30 distinct keys have a file, and each holds 8
to 10 `ScreenEnvBaseObject` nodes named `scev_*`. INFERRED: every installed Sky
layout can supply override targets. The names differ between layouts, for example
`scev_01` is present in some and absent in others.

INFERRED for a region with no such object: the queried object is the ScreenEnv
referenced by the DrawEnv that `0x007D3A90` swaps in, and that lookup
(`0x007E45B0`) searches the first queue record only. The values then change
when the old record retires and do not fade.

The DrawEnv that draws is a separate lookup by name. The position holder
supplies the lane name (see
[lane selection](weather-sky-fog-environment-path.md#lane-selection-by-spatial-drawenv-name)),
and the blended work copies live in map `+0x20`.

The global light array at `0x0136E908`, which the draw-time light list applies
first, is written by the timed sequence `0x0060B8D0` (called at `0x0060C196`).
It sets the count to 1 at `0x0060BB0A` and to 0 at `0x0060B919`. The sequence
state is the dword at `+0xBC` of its object. `0x0060B5D0` sets state 1, and its
two callsites `0x00844533` and `0x0084488A` are in `0x00844330`, slot 8 of
`CharaActionQue` (vftable `0x0103E428`). `0x0060B2F0`, called at `0x007BFC19`,
moves a running sequence with the matching id at `+0xC4` to state 4. INFERRED:
the array is a character action light effect. It takes no input from the
weather queue in the windows read, and no path from a weather or zone packet to
it is known.

## Before the first packet

The ID setter `0x00624180` rejects an incoming ID equal to the current one only
when the current one is nonzero (`0x00624196..0x006241A1`). With ID 0,
`0x0079B190` returns the first nonzero type 0 child ID of the region unless a
type 0 child has ID 0. The setter then exits if that result equals the current ID (`0x006241D7`).

- The pending-region arm calls the setter even with ID 0
  (`0x0062AB29` through `0x00626E1E`). The ID-only arm skips a zero
  (`0x0062AB4C..0x0062AB4E`).
- A type 0 child whose ID is 0 matches the request exactly and returns 0, so
  nothing is queued. The same holds for a region with no nonzero type 0 ID.
  The region table census is on the
  [environment path page](weather-sky-fog-environment-path.md#rows-are-consumed-by-weathermanager-not-by-the-layout-submit-loop).
- With an empty queue `0x007E78D0` returns without blending
  (`0x007E7921..0x007E793F`).
- With one record both operands are that record
  (`0x007E7967..0x007E796A`), so it appears at full strength once ready.
- The manager constructor sets the target counter `+0x148` to 15
  (`0x007E8CC9`). Packet durations replace it.

INFERRED for a server, assuming the login takes the pending-region path: a
zone that never sends `0x000D` shows the region's fallback weather. A first `0x000D` with a different ID then
fades from that fallback over the packet duration. A packet naming the fallback
ID changes nothing visible.

## Clear colour

The D3D9 clear task and its factories are described under
[clear colour](weather-fog-parameters.md#clear-colour). The factory argument
order is flags, colour, z, stencil (`0x00434136..0x00434157`).

`0x0041DDE0`, which also tests the device cooperative level (`0x0041DE12`),
calls device `Clear` directly twice (`0x0041E516`, `0x0041E599`) with flags 1 and the colour `0xFF000000` (`0xFF` byte-swapped at
`0x0041E4F0`).

No virtual call that passes four factory arguments through slot `+0x54` was
identified by a linear instruction search for that call shape. The search
does not cover other call shapes. No weather blend traced above writes a clear
colour.

## Open

- The producer of the play-view clear colour and the reader of
  `view_clear_color`.
- Field meanings in the `+0x3E8`, `+0x410`, `+0x414`, `+0x420` and `+0x42C`
  trees.
- The values the holder uses while no Sky layout is loaded.
- Which path a login takes into the first region, and whether a `0x000D`
  packet can arrive before it.
- Which character actions start the global light sequence `0x0060B8D0`.
