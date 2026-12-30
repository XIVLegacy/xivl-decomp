# Cut weather light override

While a cut's background light value is 0, scenery draws with an empty light
set. It loses the weather main, sub and ambient lights and the zone point
lights. It keeps its DrawEnv, and still takes the cut lights of
[LightAddClip](cut-scheduler-light-shadow-clips.md#lightaddclip) types 0 and 1
that its owner admits. The switch is immediate in both directions. The normal
cut end and a skip both set the value back to 1.

The value comes from `RaptureBgLightTargetClip`, whose record and character
half are under
[Cut overrides](chara-engine-samplers-and-light-inputs.md#cut-overrides).

## Artifact and method

Input: retail 1.23b `ffxivgame.exe`, 15,996,808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs read with `ghidra` CLI disassembly and
decompilation. The cut records are those of the `client/cut` tree of one
install, parsed with `tools/scb_clip_scheduler.py`. No client ran.

STATIC is read from instructions. MEASURED is a count over installed files.
INFERRED joins such facts. UNPROVED was not established. M is the cut manager
and W the weather manager. Times are seconds from the start of the block.

## Value 0

STATIC. The setter `0x0061B3D0` stores the value at M `+0x4C5`. For 0 it:

1. Calls `0x007E0790`, which only stores the value byte at W `+0x1A7` and the
   address of the LightSet at M `+0x490` at W `+0x1A8`. Construction sets the
   two to 1 and 0 (`0x007E8D71..0x007E8D85`).
2. Clears the light vector of that LightSet (`0x0061B411`). Its constructor
   leaves it empty (`0x00C30660`, called at `0x00619340`), and a displacement
   scan of `0x0060xxxx` and `0x0061xxxx` found no code that adds a light.
3. Installs the LightSet on every instance of every map layout manager through
   the walkers `0x00627BD0` and `0x00627F00`. Both visit scene vector `+0x144`,
   which holds the sky types 0 and 1, and `+0x134`, which holds the other types
   (`0x0062C550`).

| Walker | Instances | Install |
| --- | --- | --- |
| `0x00627BD0` | BGChip and BGParts, entry kinds 1 and 2 (`0x006467B0`, `0x00801610`) | `0x00807970` to model slot 46 `0x008DD570`, render node `+0xF0` |
| `0x00627F00` | Manager tree `+0x338`, no kind test (`0x006468A0`, `0x00801530`) | `0x00807880` to the VFX drawable `0x007FE0D0` |

INFERRED. The tree `+0x338` holds layout VFX, from the RTTI name
`RaptureDrawEnvVfx` of the interface (vtable `0x00FF3F40`). Water placements
are BG nodes and follow the BG row.

STATIC. The DrawEnv install slots `0x00807480` and `0x008078E0` are not called,
so node `+0xF4` keeps its DrawEnv. The setter then applies the value to the
category 3 (bgobj) actors in the cut vector M `+0x200`, except those with bit 1
of actor `+0x2B74` set.

## What the draw loses and keeps

STATIC. The [per-node list](chara-engine-samplers-and-light-inputs.md#per-node-light-list-and-ambient-seed-v)
takes the set at node `+0xF0` when it is nonnull. An empty set therefore gives
no main, sub, ambient or point light, and it also blocks the fallback to the
DrawEnv's own set. The ambient sum stays at its (0, 0, 0, 1) seed until a cut
light adds to it.

STATIC. [Zone point lights](zone-lighting-source-and-time-of-day.md#bg-models-0x007e6800-v)
go only to an instance in interface mode 1, which uses its own light set. An
instance under the override is not in that mode.

INFERRED. The LightEnv of a layout DrawEnv brings no weather light either. The
count that fills it is 0 in every
[installed DrawEnv node](zone-lighting-source-and-time-of-day.md#drawenv-node-references)
(MEASURED).

STATIC. LightEnv sources are still read (`0x00C62C41..0x00C62CAA`): the
environment at node `+0x290`, then those of the node's DrawEnv and of the
default DrawEnv. The [light byte](cut-light-set-and-motion.md#light-byte-0xf9)
decides which cut lights scenery takes:

| LightAddClip type | Scenery |
| ---: | --- |
| 0 | Every owner, because the byte stays 0 |
| 1 | Owner kinds `0x14`, `0x15`, 2 and 3, bgobj actors outside the character group, and an ownerless node whose group name passes the `WTR` test |
| 2 | None |
| 3 | None, because it joins only the named actor's own light list |

INFERRED. Fog, fog colour, the environment cube and unlit or emissive material
terms stay, so scenery is not simply black. The sun, moon, star and dome fog
programs [read no light constants](sky-celestial-layout-census.md#models-programs-pram-constants-v)
and do not change. The sky sphere keeps its gradient and loses its sun and moon
glow, and the [clouds](weather-layout-effects.md#model-textures-and-shader-inputs)
lose the weather part of their light and ambient inputs, unless a cut light
feeds them.

## Value 1

STATIC. The setter stores 1 and a null pointer through `0x007E0790` and calls
`0x007E0D20`, which refreshes every instance at once. With weather mode
W `+0x158` at 0 an instance returns to the layout's own DrawEnv. In modes 1 to
3 it takes the weather DrawEnv with the name of its layout DrawEnv, and its own
copy of that weather DrawEnv's light set (`0x00807B90`, `0x00807B40`), as in
[Scenery DrawEnv and light set](zone-lighting-source-and-time-of-day.md#scenery-drawenv-and-light-set).
Without a match it keeps the layout DrawEnv and its own copy stays empty
(`0x00807BDF`, `0x00807B51`). W `+0x1A6` then requests a point light refresh at
a later weather manager draw (`0x007E6DB0` to `0x007E6C00`). That refresh also
restarts the
[actor source fade](chara-engine-samplers-and-light-inputs.md#source-change-fade).
No step or fraction is read for scenery. There is no changed test, so each
record that applies the value 1 repeats all of this.

## Instances set up while the value is 0

STATIC. The map model initializer `0x00628B80` installs the pointer at
W `+0x1A8` on a new model (`0x00628F19..0x00628F22`), so the model starts with
the empty set. A later refresh through `0x00807B90` replaces it with null while
the byte at W `+0x1A7` is 0. The DrawEnv's own set then applies again, without
zone point lights. These paths reach it:

- Slot 4 of the same map model object, `0x0062CCA0`. INFERRED: it runs after
  the initializer, which is slot 1.
- The set-up of a layout VFX instance (`0x007FF07C`).
- The start of a layout VFX by [LayVFXClip](layout-scheduler-clips.md#effect-clip)
  (`0x00833579`).
- The [weather update](../net/weather-transition-runtime.md#resource-queue-behavior)
  `0x007E9290..0x007E931D`, with a pending weather.
- `0x007E0D20`, called from:
  - the weather manager draw `0x007E6DB0`, when W `+0x1A5` and `+0x1A6` are
    nonzero and `0x007E2020` returns false
  - the weather queue insert `0x007E80F0`, the erase `0x007E7770` and the mode
    setter `0x007E1580`, when the mode at W `+0x158` changes between zero and
    nonzero
  - `0x007E9160`, with a pending weather
  - `0x0083B1B0`, slot 20 of `MapLayoutWeather` (vtable `0x0103D0BC`)

The viewer's [lane query](weather-sky-fog-environment-path.md#lane-selection-by-spatial-drawenv-name)
`0x007DCDF0` and lane change `0x007E7480` contain no direct call to these
refreshes.

UNPROVED: whether any of these undoes the override during an installed cut.

## End and skip

STATIC. The cut begin saves W `+0x1A7` and `+0x1A8` (`0x0060FFC0`, called at
`0x00611CB4`). The normal arm of the end handler `0x0061C790`
([teardown](cutscene-runtime-owners.md#notification-word-and-teardown)) runs in
this order:

1. The character setter `0x00614490` and the background setter `0x0061B3D0`,
   both with 1 (`0x0061C7CA..0x0061C7D7`).
2. `0x006173B0`, which removes the cut's actors.
3. The close `0x00611D60`. When another cut is chained the close is deferred,
   but steps 1 and 2 still run.

The close writes the two saved words back (`0x00610054..0x00610068`) and
installs no light set with them. When M `+0x1E8` is 4 it passes 0 to
`0x00610040` and writes nothing back, so the values of step 1 stay. Skip raises
the same end word, M `+0x1E4` (`0x00611810`, `0x00611850`, `0x0060F3F0`), and
takes the same path.

With M `+0x1EC` nonzero the handler takes another arm that does not call the
setters (`0x0061C812`). `0x0060F0D0` and `0x006118B0` clear that byte and can
then raise the end word again, which leads to the normal arm. `0x0061C4B0` also
calls both setters with 1. No direct call or stored pointer to it was found.

STATIC. The DrawEnv values that the clip gives to actors have no restore. Their
setters `0x00614560` and `0x00614630` are called only by the clip and touch only
actors in M `+0x200`, which step 2 removes. The clip never changes the DrawEnv
of map scenery.

## Second route: LightAddClip bit 0

STATIC. A LightAddClip with flag bit 0 of record `+0x1A` clear raises the
[counter](cut-light-set-and-motion.md#the-four-counters) `0x01374E74` while it
runs. Every draw then skips its light set pass, characters and scenery alike.
This does not depend on the background light value.

MEASURED. 8 of the 1,474 records do so, in 6 cuts:

| Cut | Block (type) | Has a `RaptureBgLightTargetClip` |
| --- | --- | --- |
| `bcn0l020` | 41 (2) | yes |
| `exc40020` | 2 (0) | no |
| `gc010105` | 6 (0) | no |
| `gc010110` | 22 (1), 24 (0) | no |
| `gc010860` | 9 (1 and 2) | yes |
| `thm40020` | 3 (2) | no |

## Installed cuts that turn scenery light off

MEASURED. 77 `RaptureBgLightTargetClip` records are in 37 cuts, and 12 cuts hold
one with background value 0. The last column lists blocks in which the value is
0 for at least part of the block and no LightAddClip of type 0 or 1 starts. It
assumes that blocks play in index order.

| Cut | Off at block | On again at block | Blocks with no type 0 or 1 light |
| --- | --- | --- | --- |
| `bcn0l020` | 43 | none | 43 to 54 |
| `bsm30620` | 1 | none | 1 |
| `gc010860` | 6 | 10 | none |
| `man0l010` | 1 | none | 1, 6, 7, 9, 14 |
| `man0l020` | 1 | none | 1, 7, 10 |
| `man0u000` | 17 | 19 | none |
| `man2g000` | 1 | none | 1, 8, 10, 25, 29 |
| `man2g090` | 2, 17 | none | 4, 6, 7, 8 |
| `man2l030` | 6, 7, 10, 19, 23, 29, 38 | 8, 11, 20, 24, 30, 39 | none |
| `man2l090` | 2 | none | 2, 9 to 12 |
| `man2u090` | 4, 10, 16 | 7, 14, 17 | 12 |
| `wvr40025` | 1 | none | 1, 4 to 7, 9, 10 |

The records in block 1 start at 0.17 to 0.40 s, and the others at 0.00 s.
INFERRED: scenery in a listed block has no light term unless a cut light of an
earlier block is still alive. `bcn0l020` has no type 0 or 1 record in any block.

MEASURED. The three city opening cuts start with a record of flags `0x3D` in
block 1, which turns the characters' weather light and DrawEnv off and keeps
scenery light on:

| Cut | Start | Later records |
| --- | --- | --- |
| `man0g000` | 0.30 s, tick 90000 | none |
| `man0l000` | 0.17 s, tick 50000 | none |
| `man0u000` | 0.13 s, tick 40000 | scenery off at block 17 (`0x35`), on at block 19 (`0x3D`) |

Blocks 17 and 18 of `man0u000` each start one type 1 cut light with the block.

## Open conditions

- The rendered picture. The background material programs were not checked for
  what remains at zero light.
- Whether the scene environment that receives LightAddClip types 0 and 1 is the
  LightEnv of the default DrawEnv. It was not traced end to end.
- Whether cut lights outlive their block, and the block instance order of each
  cut.
- The purpose of the end arm with M `+0x1EC` nonzero, and what sends the mode 4
  at M `+0x1E8`.
- Whether M `+0x200` can hold an actor that the cut did not create. Its DrawEnv
  value would not be restored by the removal.
- How a character looks in the frames after its light value returns to 1.

## Reproduction

Check the digest and disassemble the cited ranges. Walk the `client/cut`
schedulers and read the flag byte at `+0x14` and key byte of each
`RaptureBgLightTargetClip`, and the type at `+0x14` and flag byte at `+0x1A` of
each `LightAddClip`.
