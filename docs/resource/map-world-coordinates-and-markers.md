# Map world coordinates and marker positions

This page states how a world position becomes a map position and which input
places each marker list. It joins the arithmetic of
[MiniMap base tiles](minimap-base-tiles.md),
[MiniMap marker entries](minimap-marker-entries.md) and the
[s2c 0x018D consumer](../net/s2c-018d-client-consumer.md).

## Input and method

The executable is retail 1.23b `ffxivgame.exe`, image base `0x00400000`,
15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Instructions were read with capstone from the file through its PE section
table. No target process ran.

## Sheet inputs

`mapNavi_data` supplies one record per shown map. `2Dmap_piece` supplies the
piece that column 6 selects. The row choice from layout and page is in
"Native piece producer" of the base tiles page.

| Name here | Source | Control field |
| --- | --- | --- |
| `n3`, `n4` | `mapNavi_data` columns 3 and 4 | `Ox = -n3` at `+0x638`, `Oy = -n4` at `+0x63C` |
| `r` | `_layout` column 1 byte, or `mapNavi_data` column 5 when nonzero, truncated to an integer | `+0x614` |
| `n10`, `n11` | `mapNavi_data` columns 10 and 11 | `+0x664`, `+0x668` |
| `p2`, `p3` | `2Dmap_piece` columns 2 and 3 | tile rectangle origin, before `Ox`, `Oy` |

Materialization `0x006780D0` copies the reader values to the control at
`0x0067812B..0x00678161`. The piece constructor `0x00680270` receives the
integers of `2Dmap_piece` columns 2 to 5 as f32 (`0x0067825F..0x0067826E`)
and adds `Ox`, `Oy` to the origin (`0x006802A9..0x006802F2`). STATIC.

## World position to map position

For every navigation row other than row 1, a world position `(x, z)`, the
lanes that the actor position getter returns, has these positions. STATIC for
the operations, INFERRED for the combined algebra, which ignores f32
rounding.

| Space | Formula |
| --- | --- |
| Map space, the units of `2Dmap_marker` columns `X` and `Z` and of piece columns 2 to 5 | `((x + n3) * r, (z + n4) * r)` |
| Pixel inside the stitched piece | `((x + n3) * r - p2, (z + n4) * r - p3)` |
| Control position | `(W/2 + (x - Px) * k, H/2 + (z - Pz) * k)` with `k = f32(+0x610) * f32(+0x60C) * r` |

`(Px, Pz)` is the retained world centre at `+0x640/+0x644` and `W`, `H` the
control size. The draw centre is `(P - O) * r + O`
(`0x00676D7B..0x00676DF3`), the map marker parser forms `X / r + Ox`
(`0x0067C074..0x0067C086`) and the arrange routine scales the difference from
`P` by `k` (`0x0067D055..0x0067D0E8`). World `+x` goes right and world `+z`
goes down on the unrotated map. The rotation that the minimap applies when
its north flag is off is on the
[direction page](minimap-direction-and-view-cone.md).

The retained map midpoint at `+0x620/+0x624` is
`(f32(n10 / r * 0.5 + Ox), f32(n11 / r * 0.5 + Oy))`
(`0x0067833C..0x006783C8`). STATIC.

### Check against tracked rows

MEASURED, from
[The Bridge map identity](https://github.com/XIVLegacy/xivl-client-data/blob/main/docs/bridge-map-identity.md).
`mapNavi_data` row 70 has `n3 = 512`, `n4 = 448`, column 5 `4`, columns 10 and
11 `1536` and `1024`, and columns 15 and 16 `768` and `512`. Its piece is
1536 by 1024 with origin 0, 0.

- The piece spans world `x` from -512 to -128 and `z` from -448 to -192.
- `quest_marker` row 11150405 at `(-333, -321)` lands on piece pixel
  `(716, 508)`.
- The focus pair of the full-map form's `FocusPointColumn="15"` is
  `(768 / 4 - 512, 512 / 4 - 448) = (-320, -320)`
  ([load centre](map-navigation-load-centre-and-scale.md#focus-pair-from-the-sheet)).
  That equals the X and Z of the translation that the Bridge identity page
  records for layout resource `0x72420007`.

INFERRED. The agreement supports reading the offsets and scale as above. No
tracked table joins that layout resource to the map row, and the identity page
calls its translation a layout-space value, not a server coordinate.

## Marker lists and their coordinate frame

The entry routine `0x0067BEC0` forms `X / divisor + offset`. Only the map pass
`0x00678FE0` supplies `r` and `Ox`, `Oy`. The SSD pass `0x00678C80`
(`0x00678EB8..0x00678F01`), the group pass `0x00679190`
(`0x00679216..0x0067925F`) and the GL pass `0x00679340`
(`0x006793E1..0x0067942A`) supply offset 0 and divisor 1. So their `X` and `Z`
are world coordinates. STATIC.

| List | Frame of `X`, `Z` | What fills it |
| --- | --- | --- |
| Map | map space | `2Dmap_marker` sheet rows |
| SSD, full map | world | `quest_marker` rows named by ID, see below |
| Group | world | s2c `0x018D`, [group rows](#party-rows) |
| GL | world, with `Radius` in world units (unit INFERRED) | script writes to `GLMakerData` |
| Actor | world, copied from the actor | the actor's [marker number](minimap-marker-entries.md#actor-entries) |

A case-insensitive byte scan of the whole file found no ASCII or UTF-16LE
`compass`. The direction display recorded here is the MiniMap's.

### Quest rows

The full-map form reads `quest_marker` for its SSD reader. The script takes
marker row IDs from a `requestedData` `qtmap` reply and, when its widget
guards pass, writes them to the reader's `Row` and writes the first to
`QuestMapIndex`
([script route](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/content-director-ui-contracts.md#requested-data-fixed-arguments)).
One retail exchange has request command 24211 with `110658, 2` and reply
`requestedData, qtmap, 110658, 11065801`
([capture study](https://github.com/XIVLegacy/xivl-captures/blob/main/studies/quest-journal-map-wire/derived/evidence-map.md)).
The reply carries no coordinates. That a retail session ran this script route
and drew the markers is UNPROVED.

The MiniMap form's SSD reader names `2Dmap_marker` instead, and no checked
MiniMap chunk writes its `Row`
([separate navigation SSD requests](sqwt-xpath-data-sources.md#separate-navigation-ssd-requests)).
NOT FOUND: a route that places `quest_marker` rows on the MiniMap. The search
covered that form declaration and its checked script chunks, not every native
writer.

### Leve and content markers

The guildleve script reads `guildleveWork.markerX/Y/Z`, three slots in the
`marker` work tag group, and passes them to the map widgets. Its map-open path
may add an extra marker when `signal` is positive. Its sizes `small` and
`normal` are codes 1 and 2, chosen from the retained `aetheryteLocation` (6
gives `normal`). The caravan director writes its retained `markerX/Y/Z` in
group 2 with size 1, during step 70 and only for entries whose
`chocoboStatus` is 4. The widgets floor each coordinate, and codes 1, 2 and 3
store `Radius` 32, 64 and 128
([script contracts](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/content-director-ui-contracts.md)).
The GL rebuild also requires the shown layout and page to match those of the
local actor
([unmasked GL area](minimap-base-tiles.md#unmasked-gl-area-on-the-player-page)).

The unmasked GL draw makes a square of side
`Width * (2 * Radius / Meter) * k`
([unmasked GL area](minimap-base-tiles.md#unmasked-gl-area-on-the-player-page)).
Both forms declare `PrivateAreaImageWidth` and `PrivateAreaImageMeter` as 64,
so the side is `2 * Radius * k`, a square quad whose half side spans `Radius`
world units.
INFERRED from the STATIC arithmetic. The painted extent inside the image and
the masked branch were not examined.

### Party rows

`0x018D` record `+0x14` and `+0x1C` are truncated toward zero into `X` and `Z`
([per-field contract](../net/s2c-018d-client-consumer.md#per-field-presentation-contract)).
With the group pass offset 0 and divisor 1, those two floats are world X and
Z. STATIC. Record `+0x18` is not read by that consumer. The consumer accepts
rows only while `PosVisibility` is 2
([position visibility](minimap-marker-entries.md#position-visibility)).

## Server contract

- Send world positions. No traced marker input takes map pixels from the
  server.
- Mark a quest target with `quest_marker` row IDs in the `qtmap` reply.
- Place leve and escort areas through the director work values the script
  reads. The script, not a sent radius, chooses the size code.
- Fill `0x018D` `+0x14` and `+0x1C` with the member's world X and Z.

## Open

- The values of `+0x610` other than its constructor value 1 were not traced.
  `0x00672000` stores its argument there. A scan of the file for direct calls,
  jumps and pointers to that address found none.
- Navigation row 1, the world map, uses a fixed draw centre. Its marker
  alignment was not combined with the algebra above.
- A live comparison of a known position with its drawn marker is UNPROVED.

## Reproduction

Disassemble the cited ranges from the file. For the check, compute the three
formulas from the rows on the Bridge identity page.
