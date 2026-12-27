# Layout residency modes, name pairs, radius and release

The mode word that picks how each layout manager chooses blocks, the name
pairs that make a layout resident next to another, the query radius with its
scale, the distance test and the release of blocks. This page completes the
branch conditions that
[Layout manager block selection](layout-block-streaming.md) left open. The
census of the manager radius over the installed layouts is at the end.

## Evidence identity

- Binary: retail 1.23b `ffxivgame.exe`, build `2012.09.19.0001`, PE32 x86,
  image base `0x00400000`, 15996808 bytes, SHA-256
  `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
  Addresses are VAs.
- Tools: ghidra-cli with Ghidra 12.1.4 for decompiler and instruction
  listings, with every branch and constant named below read from the
  instruction listing. Float constants were read from the image bytes. The
  census used the repository `xivl-tools` layout reader semantics over the
  installed `MapLayoutResourceData` files. No client execution was used.
- Tiers: STATIC is read from instructions or data. INFERRED needs the stated
  assumption. UNKNOWN is not established. Field names are descriptive labels.
- The scene object is the MapLayoutActor of
  [Layout manager block selection](layout-block-streaming.md#binary-and-method).
  Manager offsets below are those of the complete object unless a row says
  interface, which is the complete object plus 4.

## Mode choice

STATIC. `0x00629890` runs under the readiness test of the
[area resolution](layout-block-streaming.md#area-resolution). Its stores to
scene `+0x178` and the conditions that reach them:

| Order | Condition | Mode | Store |
|---|---|---|---|
| 1 | Scene byte `+0x1E8` nonzero | unchanged, the function returns | none |
| 2 | `+0x1E8` clear, byte `+0x1E9` clear and dword `+0x1F0` equal to 3 | 6, area slots `+0x170/+0x174` cleared first | `0x00629943` |
| 3 | `+0x1E9` clear otherwise | 4, after the area resolution | `0x00629BB6` |
| 4 | `+0x1E9` set, a nonempty group name was seen and no pair names the owner | 2 | `0x00629BDD` |
| 5 | `+0x1E9` set, the type `0x1000` pair flag nonzero | 1 | `0x00629BFF` |
| 6 | `+0x1E9` set otherwise | 4 minus the group flag, so 3 with a nonempty group name and 4 without | closing store |

Dword `+0x1F0` is the [region request mode](layout-residency-and-seam-join.md#scene-bytes).

Mode 5 is stored only by setter `0x00629760` (`0x006297B9`) when byte `+0x1E8`
changes to nonzero, with area slots `+0x168/+0x170/+0x174` cleared and the
block manager from `0x00645DF0` stored at `+0x16C`.

The pair walk of rows 4 to 6 reads the pairs of the serialized folder record at
`+0x170` (array `+0x58`, count `+0x5C`, stride 8, entry `{layout name, group
name}`). For each pair the first string is compared with the name of the
manager at `+0x168` (`0x00624550`, which returns that manager's string at
`+0x17C` or the empty string at `0x00FB97D0`). An empty or null first string
stands for that name. Equal strings set the "owner named" flag. For an unequal
pair, `0x0079A330` is called on the first string and a result of `0x1000` sets
the low flag to the first dword of the pair, read as a float (a nonzero
pointer value). Any other pair raises scene `+0x1CC` to the radius of the
named manager from `0x00626710` when that radius is larger. A nonempty second
string becomes the group name, the last nonempty one winning.

STATIC. Scene reset `0x0062B660` (callers `0x0062C778` in `0x0062C760` and
`0x0062D31D` in `0x0062D1C0`) clears `+0x1E8`, sets `+0x1E9` at `0x0062B6B2`
and copies `+0x1F4` to `+0x1F0`. The constructor leaves `+0x1E8` clear and
sets `+0x1E9` at `0x0062D737`. `0x00610200` stores its third argument to
`+0x1E9` at `0x00610235` and then calls `0x0062D1C0`, whose conditions were not
read. With `+0x1E8` clear and `+0x1E9` set the mode is 1 to 4 by the rows
above, and row 2 is not reached whatever `+0x1F0` holds.

STATIC. The only callers of the `+0x1E8` setter `0x00629760` are four camera
director routines whose last argument is the flag: `0x00612D00` (no caller
found), `0x00612D60` (called from `0x006143CA`, itself called at `0x00817725`
in `0x00817180`), `0x00612E80` (called from `0x00614405`, itself called at
`0x00816346` in `0x00815F00` and `0x00817589` in `0x00817180`) and
`0x00613A30` (called from `0x00614394`, itself called at `0x0081777F` in
`0x00817180`). The flag decides the load-all mode 5 for the duration of such a
camera.

INFERRED. These camera routines run for cut scene and scripted cameras and not
while a player walks a field. That is the link between the table above and
ordinary play.

STATIC. `0x00815F00` and `0x00817180` are
[cut clip methods](layout-residency-and-seam-join.md#mode-5).

## Name pairs and the dispatch

STATIC. The per-frame slot `0x00650A20` dispatches as the
[table](layout-block-streaming.md#per-frame-entry) lists. The three callees
differ in whether they consult the pairs:

| Callee | Pairs consulted | Blocks requested |
|---|---|---|
| `0x00650020` | No | Every block of this manager within the query radius of the point |
| `0x0064FE90` | Yes | The area folder's own block when this manager is the owner at `+0x168`, then for each pair of the area record whose first string equals this manager's name (empty standing for the owner name) the result of `0x0064E220` |
| `0x0064E220` | The group name | An empty group name runs the radius query of the manager. A nonempty group name fetches the group's block list through `0x006461E0` and requests each block when `0x0062E400` is false (manager types `0x1000`, 0 and 1) or when the block lies within the radius |

So a field or dungeon manager that is not the area owner is resident only
through a pair that names it. In mode 4 and in mode 2 for the manager that
equals the owner, `0x00650020` applies and the pairs are not consulted.

OBSERVED with a local probe over the installed layouts, not measured by a tracked
tool, so the counts below are not reproducible from this repository. The
layouts of region 103 hold, for `fst_f0_fld01`, 848 DivideMapFolder records and
all 848 carry name pairs, none with an empty first string. A sample of those
pairs names `fst_f0_fld02` to `fst_f0_fld05` with an empty group name,
`fst_f0_low` with the group `blnk_fld01` and `fst_f0_twn01` with a numbered
group. The other fields of regions 101, 102, 103 and 104 carry pairs the same
way. In region 108 (`sea_s1`) the field pairs name only the low layout. Region
105 holds one field layout with 903 folders and no pairs. The town and
industrial layouts carry pairs with empty first strings for most of their cells.

INFERRED from those pairs and the table above. In region 103 a player standing
in a `fst_f0_fld01` cell makes mode 2 (a group name and no pair naming
`fst_f0_fld01`), so `fst_f0_fld01` itself streams by radius and the managers
`fst_f0_fld02` to `fst_f0_fld05` are requested only through the pairs that name
them, each by radius. This assumes `0x00629890` finds a `fst_f0_fld01` cell as
the area, and the area winner is the open question below.

## Query point and distance test

STATIC. `0x006433D0` takes the focus position from `0x006243A0`, which calls
virtual `+0x88` of the object at scene `+0x164`, and converts it to layout
space through manager slot `+0x174` (`0x00A8BDF0`, world minus the settings
translation from slot `+0x16C`, `0x00A8BD40`, which reads the settings object
at `+0x7C` offsets `+0x40` to `+0x48`). Scene `0x00629C40` refreshes `+0x164`
through `0x00624950`. On the ordinary path (`+0x1F0` not 3) that routine takes
the camera at `[[scene+0x118]+0x64]`, calls `0x00616380` on it and returns the
result when its virtual `+0x2E4` is nonzero. `0x00616380` returns the explicit
camera subject at camera `+0x440` when that key resolves and otherwise the
default subject at `[[camera+0x118]+0xD0]`. A zero or refused result gives the
camera object itself only when scene `+0x190` is `0xCE`, and null otherwise
(`0x006249A2..0x006249B5`).

INFERRED. The default subject is the self actor. The
[position reporter page](attribute-resource-and-scene-binding.md) records that
the actor resolved by command 15 is the `+0xD0` subject. No explicit camera key
is set in ordinary walking.

STATIC. The query radius is the scene float `+0x1D0` plus the manager radius
from slot `+0x188` (`0x006576D0`, which reads manager interface `+0xF4`). The
only stores to scene `+0x1D0` found by an instruction scan are `0x00628404`
and `0x0062D6C8`, both of the float at `0x00FA2B8C`, 16.0 (`0x41800000`).

STATIC. `0x0064C580` calls `0x0064BF60`, which builds a cube of half extent
equal to the query radius around the point in the three position lanes, and
`0x0064AC60` in mode 0 over the block box vector at `+0x34`. A box is kept when
its flag byte `+0x12` has bit `0x08` clear, the cube overlaps it on x, y and
z, and `0x00640040` returns a distance not above the radius (x87 compare
`<=`, `0x0064AC60` mode 0 branch). `0x00640040` calls `0x00628170`, which
clamps the point to the box with `maxps` and `minps` and returns the square
root of the sum of the squared differences in the x, y and z lanes. The
distance is therefore three dimensional, with the box in layout space. Child
tree vectors at `+0x44` recurse with the same test. A box passes into `0x0064C200`,
which creates or refreshes the block (see
[Block request](layout-block-streaming.md#block-request)).

STATIC. The registration path expands each box endpoint by the binary64
0.009999999776482582 at `0x00FBF9D0`
([Transmission tower rendering](transmission-tower-rendering.md)), so a block
box is slightly larger than the serialized one.

## Re-evaluation snapshot

STATIC. `0x0064E320` (called with the manager as receiver) forms a record from
the three point lanes, each truncated to an integer with its low three bits
cleared and then OR-ed with the manager value at `+0x1AC` masked to 7, and
from the radius converted to an unsigned integer. The selector callees run the
whole pass only when that record differs from the previous one stored at
manager `+0x1BC`, when the changed flag argument is set, or when `0x0064E3E0`
finds a changed record for one of the extra focus points in scene vector
`+0x128`. A walking point reruns the pass when the integer part of a lane
crosses a multiple of 8. The manager value only tags the record.

## Release

STATIC. Every pass that proceeds first runs `0x00645660`, which sets the unload
byte (full object `+0x8D`) on each block of the manager's list whose folder
flag byte `[+0x84]+0x12` has bit 0 clear and whose state at `+0x7C` is neither
0 nor 7, and sets the priority word `+0x94` of such a block to `0x400`. A block
that the request step then touches in `0x0064C200` has its unload byte cleared
again. `0x0064DD30` runs last. For each block with folder flag bit 0 clear and
the unload byte set it calls `0x006449B0` and `0x0064C670` on the block (not
read). When the call argument is zero, scene bytes `+0x1FB` and `+0x1F9` are
clear and either the count at `+0x1A8` of the object at manager `+8` is below
5 or the priority word is above 10, the block is queued on the deferred set at
manager `+0x30` through `0x0062F320` and `0x00655D60`. Otherwise it is
released at once through the factory `0x01365788` slot `+0x38`. There is no
hysteresis and no distance margin in this code. A folder whose serialized byte
`+0x62` bit 0 is set is created at manager build and is not in the box vector.

Manager update drains the deferred set, see
[Deferred set](layout-residency-and-seam-join.md#deferred-set). The writers of
`+0x1F9` and `+0x1FB` are under
[Scene bytes](layout-residency-and-seam-join.md#scene-bytes).

## Radius scale

STATIC. The manager build `0x0064F430` stores its manager radius at complete
`+0xF8` (interface `+0xF4`) at `0x0064F66F`. The value is the float at
`+0x3C` of the settings object that the build stored at `+0x80` (read through
`0x00A8AFA0`) when the settings getter at slot `+0x180` is nonzero, and the
float at `0x00FB6E84` (128.0) otherwise. At `0x0064F68C..0x0064F6AC` it is then
multiplied by scene `+0x338`. A scale change or scene reset
[recomputes the radius](layout-residency-and-seam-join.md#radius-changes-by-the-same-routines) of built
managers.

STATIC. The settings object is the `MiscObjects/LaySettings/LaySettingsObject`
node that the build matches at `0x0064F4A9` and which the transform and DrawEnv
table slots read at `+0x40..+0x48`, `+0x54` and `+0x58`
([DrawEnv index lookup](weather-sky-fog-environment-path.md#drawenv-index-lookup),
[Manager settings and local point](minimap-base-tiles.md#manager-settings-and-local-point)).
Those offsets equal the file offsets of the same fields, so the float at
`+0x3C` is read from the file node at `+0x3C`.

STATIC. Scene `+0x338` is written by the constructor `0x0062D520` (1.0 at
`0x0062D7DC`) and by `0x006297F0`, whose only call is at `0x00613FEC`. That
call is case 22 of the record handler `0x00613B10` of the `GameManagerActor`
(jump table `0x00614048`, case address `0x00613FE0`). The case passes the
record's first dword. The store at `0x0062982D` takes

| Dword | Float | Bits |
|---|---|---|
| 1 | 0.6666667 | `0x3F2AAAAB` from `0x00FBAC4C` |
| 2 | 0.5 | `0x3F000000` from `0x00F62F60` |
| 3 | 0.3333333 | `0x3EAAAAAB` from `0x00FBAC48` |
| any other | 1.0 | `0x3F800000` from `0x00F54F70` |

It then calls `0x00626B60`, which
[recomputes each manager radius](layout-residency-and-seam-join.md#radius-changes-by-the-same-routines), and
`0x00627E40` and `0x00626BE0`, which were not read. The float at `0x00F62F80`
is -1.0.

STATIC. The sender is `0x00560FA0` (publisher `0x004D7980`, record 22, 4
bytes). Its only caller is the game store listener `0x004DB800` at
`0x004DBA4D`, which runs it for native group 4 or the all-group value when the
element at receiver `+0x28` is nonnull, with the value of native group 4 key 6
(`0x00443E40` with 4, 6, 0). Group 4 key 6 is `map_seamless_scale`, range 0 to
3, default 0 (`xivl-client-structs:docs/user-config-store-contract.md`, "Group
4, Lua group 5"). The default therefore leaves the scale at 1.0, as the
constructor does.

UNKNOWN. Whether a retained user config file of a retail install sets key 6,
and what in the Lua UI reads or writes it.

## Census of the manager radius

MEASURED, over the 287 installed layouts, each holding exactly one
LaySettingsObject. The float at node `+0x3C` takes these values:

| Value | Layouts |
|---:|---:|
| 128 | 219 |
| 192 | 34 |
| 96 | 16 |
| 320 | 8 |
| 290 | 6 |
| 64 | 2 |
| 256 | 1 |
| 160 | 1 |

By child type of the 127 layouts that the region table lists (the distinct
resource keys of all regions):

| Type | Layouts by radius |
|---|---|
| `0x1000` low | 192 (10), 128 (8) |
| `0x2000` field | 192 (17), 128 (6), 320 (4) |
| `0x2001` town | 96 (3), 128 (1) |
| `0x2002` dungeon | 128 (16), 290 (6), 320 (1), 256 (1), 160 (1) |
| `0x2003` industrial | 96 (3) |
| `0x3000` private | 128 (22), 96 (6), 320 (3), 64 (2), 192 (1) |
| `0x4000` air | 128 (6), 96 (3) |
| `0x4001` line | 192 (3), 96 (1) |
| `0x4002` | 192 (3) |

Region 103 lists five fields (`fst_f0_fld01` to `fst_f0_fld05`) at 128, six
dungeons at 128 except `fst_f0_dun03` at 160, the town and industrial layouts
at 96 and the low layout at 128. The fields of regions 101, 102 and 104 hold
192, and `sea_s1_fld02` to `fld05` hold 320. With the scale at 1.0 the query
radius is the value plus 16.0, so 144.0 for 128, 208.0 for 192 and 336.0 for
320.

## Unknowns

- The area winner at runtime. The containment and fallback rules are
  [recorded](minimap-base-tiles.md#finite-spatial-selection) for the initial
  region path. The readiness of each manager (the enable byte `+0xF4` from the
  settings byte `+0x2C` bit 0, and the load state) and the retained list state
  at the time of a pass are not.
- That the camera routines above do not run in ordinary field walking.
- Whether a retail install ever sets `map_seamless_scale`.
- The calls `0x00627E40` and `0x00626BE0` that `0x006297F0` makes after the
  store.

## Reproduction

Hash the executable. Run `ghidra decompile 0x00629890`, `0x00629760`,
`0x0062B660`, `0x0064FE90`, `0x0064E220`, `0x00650020`, `0x0064AC60`,
`0x00628170`, `0x0064E320`, `0x00645660`, `0x0064DD30`, `0x0064F430` and
`0x006297F0`, `ghidra disasm 0x0064F630 -n 40`, `ghidra disasm 0x00613B10 -n
20`, `ghidra x-ref to 0x006297F0`, `ghidra x-ref to 0x00560FA0` and `ghidra
memory read` of `0x00F54F70`, `0x00FBAC4C`, `0x00F62F60`, `0x00FBAC48`,
`0x00FA2B8C` and `0x00FB6E84`. For the census, parse each
`MapLayoutResourceData` file of the install, find its LaySettings node
(`xivl-tools:docs/formats/world-layout.md`) and read the f32 at node `+0x3C`.
