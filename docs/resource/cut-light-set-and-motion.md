# Cut light sets and their motion

This page records the content of the light resource and light motion that a
[LightAddClip](cut-scheduler-light-shadow-clips.md#lightaddclip) pairs, how the
motion drives a light, how the lights join the draw-time light list, and what
the light byte `+0xF9` and the four counters of that clip do. The `LTCD` reader
is on [model resource light source](model-resource-light-source.md). The light
record and the shader rules are on
[zone lighting](zone-lighting-source-and-time-of-day.md).

## Artifact and method

Input: retail 1.23b `ffxivgame.exe`, 15,996,808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs. The observations use `ghidra` CLI disassembly,
decompilation and cross references, direct PE reads, and read-only parses of
the files of one install with the same executable. No client ran.

STATIC is read from instructions or file bytes. OBSERVED is a count or range
over that install. INFERRED joins such facts. UNKNOWN is not established.

The install counts cover the 53 schedulers that use the clip: 942 light and
motion pairs with 3,162 lights.

## Pair table

STATIC. The table is the `@CRES` chunk named `Light` (name at chunk `+0x10`).
At chunk `+0x20` = T it holds a u16 entry count and then one u16 per entry. The
data base is T + ((2 * count + 0x11) and not 0xF) (`0x00A22050`). Entry e starts
at base + 16 * u16(T + 2 + 2 * e) (`0x00A220A0`). An entry is a 16 byte name, a
u32 size at `+0x10` and the data at `+0x20`. Entry 2n is the light resource and
2n+1 its motion. The entry name is not the pair index.

## Light resource

OBSERVED on all 942. The resource is a `SEDBRES` of version 4000 with one
`SEDBwrb` of version 23 and two `SEDBSKL` skeletons. The `WRB` chunk starts at
wrb `+0x30`. Its children from `WRB +0x20` are `MDLC`, `LTCD` and `MICT`. A
chunk header is big-endian: tag, u32, size at `+8`, advance at `+0xC`, payload
at `+0x10`. The children of `LTCD` start at `LTCD +0x20`. The last child of a
chain can have advance 0, so the parent size ends the walk.

STATIC (`0x00C76A1C..0x00C76F71`). The `HEAD` payload is the BE32 `LIGT` count
and the BE32 `LSET` count. A light is a `LIGT` chunk found by ordinal, with
`NAME` and `DATA` children, so lights have no fixed stride. OBSERVED: each
resource has one `LSET`, named `LightSet`, that lists all its lights in order.

STATIC. The `DATA` payload is a run of big-endian 4 byte lanes
(`0x00C76B1E..0x00C76D25`):

| `DATA` | Light node | Value |
| ---: | ---: | --- |
| `+0x00` | `+0xDC` | type: 1 directional, 2 spot, 3 point, 4 ambient |
| `+0x04..+0x10` | `+0xC0..+0xCC` | colour r, g, b, a |
| `+0x14` | `+0xD0` | intensity |
| `+0x18` | `+0xE0` | decay rate |
| `+0x1C` | `+0xE8` | cone angle |
| `+0x20` | `+0xEC` | penumbra |
| `+0x24` | `+0xF0` | radius |
| `+0x28` | `+0xF4` | priority, an integer |
| `+0x2C` | `+0xE4` | at least 0.001 |

The names follow the linked light record. `DATA` holds no position, direction
or enable field. The constructor sets enable byte `+0xF8` to 1 (`0x00C2F690`),
and neither this reader nor the motion writes it.

OBSERVED:

- 1,973 lights are directional, 840 ambient, 349 point and none spot.
- Alpha and intensity are 1.0. The lanes `+0x18`, `+0x1C`, `+0x20` and `+0x2C`
  are 0.
- The colour is black for directional and ambient lights and white for point
  lights, so colour, intensity and point decay come from the motion.
- The radius is 0 to 3000 for point lights and 0 for the others. The priority
  is 10 to 999.

## Position and direction

STATIC. A skeleton joint of
[node type code](skeleton-record-and-cib-blocks.md) 4 (bits 10 to 14 of joint
`+0x14`) makes one light node when the drawable is built
(`0x00C4FCE6..0x00C4FD7D`). Joint `+0x14` shifted right by 15 is the `LIGT`
ordinal. The node takes the `LIGT` name, the joint at `+0xD4` and the drawable
at `+0xD8`.

The world position is row 3 of the joint matrix times the drawable matrix. The
direction is (0, 0, -1, 0) through the same product, normalized
(`0x00C2F450..0x00C2F4AC`, `0x00C2F8F0`). The clip sets the drawable transform.

## Motion

OBSERVED on all 942. The motion is a `SEDBmtb` of version 67 with one clip and
curve sections only: an empty `Root`, one section per joint and one per light,
such as `point02` and `point02_Shape`.

STATIC. A section binds to the node of the same name without regard to case
(`0x00A3B390`). The light nodes are in the drawable's node list
(`0x00C3BB80`). A section with no node is skipped.

STATIC. A curve on a light is matched on the first two characters of its
channel name (`0x00C2F4B0..0x00C2F5BA`):

| Channel | Target |
| --- | --- |
| `cR`, `cG`, `cB`, `cA` | colour `+0xC0`, `+0xC4`, `+0xC8`, `+0xCC` |
| `in` | intensity `+0xD0` |
| `dr` | decay rate `+0xE0` |
| `cn` | cone angle `+0xE8`, degrees to radians |
| `pa` | penumbra `+0xEC`, degrees to radians |

No channel writes the type, radius, `+0xE4`, priority or enable byte.

STATIC. The joint channels `rx`, `ry` and `rz` are degrees and give the
quaternion qZ * qY * qX, so x turns first (`0x00E0A260`, `0x00A70150`).

OBSERVED. Directional and ambient lights use `cR cG cB in`, point lights
`cR cG cB in dr`, and light joints `tx ty tz rx ry rz`. The curves are types 0
and 2, and type 4 in six joint curves of two motions of cut `man2u090`. One
light has a negative intensity value.

STATIC. The clip owns the time. It sets the playback rate and the time to 0.0
at start (`0x00A06B00`, `0x00A06AC0`) and writes elapsed ticks / ticks per frame
on each update, in frames of 1/30 second. Bit 1 of clip byte `+0x1A` is the loop
byte of the motion layer (`0x00A724B0`, `0x00E00E90`). OBSERVED: it is clear in
every record, so the time is clamped to the motion end and the last pose holds.
The clip is longer than its motion in 323 of 1,474 records.

## Joining the light list

STATIC. A light environment has six slots of stride `0x40` from `+8`. Attach
types 0 to 2 add the lights to slot 1 of the scene environment and type 3 to
slot 1 of the named actor's own (`0x00A06870`, `0x00662080`). They replace no
light.

STATIC. The list builder `0x00C31E30` visits slots 0 to 5 and fills up to a
total budget:

- Directional lights stay when abs(luma * intensity) is above 0.00001. Spot and
  point lights use luma * intensity / pow(d, decay), and 0 beyond the radius
  plus the object's bounds radius.
- Ambient lights skip the rank and add colour * intensity to the ambient sum.
- A slot reached with the light budget already used is skipped whole, ambient
  lights included (`0x00C31FE9`).
- The candidates of a slot are sorted only when they would pass the remaining
  budget or the slot cap (`0x00C322C7..0x00C322E2`). The caps at `0x013092DC`
  are 1, 4, 2, 3, 3 and 1.
- In that sort the smaller priority number comes first, and equal priorities
  put the larger signed rank first (`0x00C32332..0x00C32376`).

INFERRED. Cut ambient light is not halved. It reaches a draw only through the
[per-node block](chara-engine-samplers-and-light-inputs.md#per-node-light-list-and-ambient-seed-v),
because the cut light resources
[hold no mesh component](model-lightset-source.md#installed-census). That census
counts all light resources in the tree, 978 in 80 files, where this page counts
the pairs of the schedulers that use the clip. The two were not reconciled.

## Light byte +0xF9

STATIC. The byte is a filter on the owner of the drawn node. The list builder
skips a light when the byte is nonzero and callback `0x00614260` refuses the
node (`0x00C32046..0x00C3207C`, callback stored at `0x00619437`).

| Byte | Attach type | Admitted owners |
| ---: | --- | --- |
| 0 | 0 | all |
| 1 | 2, and 3 by default | kind `0x12`, and kind `0x11` when `0x0061D500` passes |
| 2 | 1, and 3 for the category below | kinds `0x14`, `0x15`, 2 and 3, kind `0x11` when `0x0061D520` passes, and a node with no owner whose group name passes a test against `WTR` |

The two kind `0x11` tests are opposites. The one for byte 2 needs bit 1 of
actor `+0x2B74` clear and `u32(u32(actor+0x2B5C)+0x54)` equal to 3, the
[bgobj category](../actor/appearance-path-decoder.md).

STATIC. Kind `0x14` is the constructor argument of BgObjActor (`0x006234F0`)
and MapLayoutActor (`0x0062D520`), and `0x15` of BgPlateActor (`0x006235D0`).
Kind `0x11` is
[CharaActor](attribute-resource-and-scene-binding.md) and `0x12`
[WeaponActor](floor-model-render-path.md).

INFERRED. Type 1 therefore lights scenery owned by an actor and characters of
category 3. Type 2 lights the other characters and every weapon, and no
scenery. A type 3 clip on a category 3 actor writes byte 2, which refuses the
weapons of that actor. What scenery keeps while its weather light is off is on
the [cut weather light override](cut-weather-light-override.md) page.

## The four counters

STATIC. The counters are suppression counts. `0x01374C60`, `0x01374C68` and
`0x01374C6C` are elements 2, 4 and 5 of a table with one dword per slot at
`0x01374C58`, and the list builder skips a slot with a nonzero count
(`0x00C31F83`). A nonzero `0x01374E74` skips the light set pass of `0x00C628F0`
(`0x00C629D1`). A clip with flag bit 0 clear raises all four at its start and
lowers them at its end, so slots 0, 1 and 3 stay. OBSERVED: 8 records do so, in
[6 cuts](cut-weather-light-override.md#second-route-lightaddclip-bit-0).

STATIC. `0x00A82020` puts the light sets of a layout DrawEnv in slot 2, or in
slot 5 when the DrawEnv virtual `+0x38` returns 1 (`0x00A82220..0x00A82236`).
No installed layout DrawEnv
[lists a light for it](zone-lighting-source-and-time-of-day.md#drawenv-node-references).
`0x00D6E110` uses slot 0 or 3 by a source byte (`0x00D6E204..0x00D6E214`).

## Open conditions

- What fills slot 4.
- The names of owner kinds 2 and 3, and the exact comparison of the `WTR` test
  (`0x007C4D30`).
- What reads the renderer count `+0x950D8`, which the same clip lowers.
- Whether the motion is sampled in the frame the clip starts.
- How the two environments of one draw combine when both are given
  (`0x00C31F93..0x00C31FA7`).
- Any live result.

## Reproduction

Check the digest. Disassemble the cited ranges. Walk the `Light` chunk of a cut
scheduler by the pair table rule, then the `WRB` chunks of entry 2n and the
sections of entry 2n+1.
