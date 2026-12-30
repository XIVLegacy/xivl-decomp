# What SetMap selects: region rebuild and the character cap

SetMap `0x0005` carries a region, a zone and one more byte. The region picks
the [layout set](map-layout-selector.md). This page records when a repeated
region request rebuilds that set, which zones force a rebuild, and what the
third byte does. The byte caps how many characters near a reference actor get
their offered appearance. That the reference actor is the local player is
INFERRED.

## Evidence identity

- Binary: retail 1.23b `ffxivgame.exe`, 15996808 bytes, image base
  `0x00400000`, SHA-256
  `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
  Addresses are VAs.
- Tools: Capstone x86-32 disassembly of the file-backed PE. Table cells and
  constants were read from the image. No client execution was used.
- Tiers follow [evidence and claims](../ai_agents/evidence-and-claims.md).
- S is the MapLayoutActor. L is the MapLayoutElement.

## SetMap fields

STATIC. The `0x0005` arm of `0x0059CED0` reads three application fields.

| Offset | Width | Use |
| ---: | ---: | --- |
| `+0x00` | u32 | Region. Zero stages none, see [repeated SetMap](../net/seam-layout-staging.md#static-repeated-setmap) |
| `+0x04` | u32 | Zone, stored at L `+0x98` (`0x0059CF00`) |
| `+0x08` | u8 | [Character cap](#character-cap), raised to at least 1 (`0x0059CF0E..0x0059CF20`) |

The region and zone reach the scene only when an
[arrival consumes the staged region](../net/seam-layout-staging.md#arrival-consumes-the-staged-region).
The packet arm itself publishes the cap as a local record, before it tests the
region, so a SetMap that stages nothing still publishes it. The record takes
effect when the local transport delivers it.

## Region request results

STATIC. The scene request `0x0062D1C0` takes a region, a weather ID and a
[mode](cut-background-setup-inputs.md#queued-form). On its direct path
`0x006274A0` classifies the request, and table `0x0062D44C` selects the arm.
The ordinary SetMap request has mode 2. Mode 3 is the
[cut background setup](cut-background-setup-inputs.md#direct-form).

The conditions are tested in this order. "Same region" compares with S
`+0x190`. K is the object at S `+0x350`, which holds the vectors that a cut
setup fills.

| Condition | Result |
| --- | ---: |
| Previous mode at S `+0x1F0` is 0 | 1 |
| Neither the previous nor the new mode is 3, and byte S `+0x1FF` is set | 1 |
| Neither mode is 3, region differs | 1 |
| Neither mode is 3, same region | 0 |
| Either mode is 3, region differs | 7 |
| Both modes are 3, same region | 6 |
| One mode is 3, same region, and K vector `+0x28` or `+0x38` is not empty | 6 |
| Otherwise, K vector `+0x18` or `+0x08` is not empty | 5 |
| Otherwise, K vector `+0x48` is not empty | 4 |
| Otherwise, leaving mode 3 | 3 |
| Otherwise, entering mode 3 | 2 |

`0x006274A0` clears S `+0x1FF` on every call (`0x006274B8`).

Before the classification, every direct request with an accepted region sets
byte S `+0x1F9`, sends record `0x2C` with byte 1 (`0x0062D28B..0x0062D2A2`) and
clears the area records S `+0x164..+0x178`. Result 0 does this too, so a kept
owner does not mean that the request has no
[loading effect](layout-residency-and-seam-join.md#scene-bytes).

| Result | Arm | Effect on the held layout owner |
| ---: | --- | --- |
| 0 | `0x0062D3EA` | Kept. No region or weather ID is stored as pending |
| 1 | `0x0062D363` | [Released](seasonal-decoration-update-order.md#pending-region-and-owner-construction), then region and weather ID are pending. Also sets byte S `+0x36C` |
| 2 | `0x0062D387` | Kept. `0x00645CB0` sets byte `+0x1B0` on each manager |
| 3 | `0x0062D394` | Kept. `0x0064C7F0` runs `0x0064C0D0` on each manager, which calls `0x0064B820` on each non-resident block |
| 4, 5 | `0x0062D3A1` | Kept. All blocks are [released](layout-residency-and-seam-join.md#release) |
| 6 | `0x0062D3AB` | Released with bytes S `+0x1FA` and `+0x1B6` set, region and weather ID pending |
| 7 | `0x0062D3C3` | Released, region and weather ID pending |

Results 2 to 5 store only the pending weather ID. Outside mode 3 the only
results are 0 and 1.

## Zones that force a rebuild

STATIC. When the new mode is not 3, `0x0062D1C0` compares two zones with
239, 250 and 256 (`0x0062D20C..0x0062D247`). The previous zone is S `+0x194`.
The incoming zone is S `+0x198`, which the zone publication of the same
consumption wrote.

| Zone in the set | Bytes set |
| --- | --- |
| Previous | S `+0x1FF` |
| Incoming | S `+0x1FF`, and S `+0x1FE` ([low layout stays unloaded](layout-residency-and-seam-join.md#manager-readiness)) |

So a consumed SetMap whose previous or incoming zone is one of these rebuilds
the layout owner even when the region is unchanged, including a repeat within
the same zone. A repeated SetMap that takes the
[early return](../net/seam-layout-staging.md#static-repeated-setmap) stages
nothing, so it reaches no rebuild. No other zone comparison was found in
`0x0062D1C0` or `0x006274A0`. For an unchanged region in any other zone this
request keeps the owner and releases no block. Other
[release triggers](layout-residency-and-seam-join.md#release), including arrival
stage 8 with L `+0xBC` set, still apply.

## Character cap

STATIC. `0x00560FC0` publishes the clamped byte as record 23. Case 23 of the
`GameManagerActor` record handler `0x00613B10` (table `0x00614048`, case
`0x00614008`) stores the dword at global `0x012C5E50`. Its initial value in
the image is 40. The only direct reference that reads it is `0x007D209A`, in
the [appearance store scheduler](attribute-resource-and-scene-binding.md#container-command-39-and-non-cut-activation)
`0x007D1D10`.

Each pass the scheduler walks the 1024 store entries. It skips entries in
state 0 or 1 and clears an entry whose key no longer resolves. C is the
actor container that owns the store.

| Step | Rule |
| --- | --- |
| Linked actors | An actor whose dword `+0x2B98` names an actor that links back at `+0x2B94` is not counted. It takes the state of the counted entry whose key is that actor's |
| Reference point | The position of the actor at C `+0xD0`, or of the object at C `+0x64` when that is null, or the origin when both are null |
| Distance | `dx*dx + (2*dy)*(2*dy) + dz*dz`. The factor 2.0 is the double at `0x00F63028` |
| Within the cap | The first N counted actors are kept |
| Beyond the cap | A new actor replaces the farthest kept one when it is nearer. The C `+0xD0` actor is never replaced and is kept even beyond N |
| Kept | The entry moves to state 4 |
| Not kept | The entry moves to state 3 |

N is the stored cap. The result is the N nearest characters, with height
counted double.

Two gates replace the distance rule. When the object at C `+0x68` exists and
its byte `+0x180` is 1, only the C `+0xD0` actor and actors linked to it are
kept. Otherwise, when the object at C `+0x78` exists and its dword `+0x1F0` is
zero, no counted actor is kept.

STATIC. The consumer `0x007D1B30`, reached from `0x006667C1`, returns the
offered appearance only for state 4. For any other state, or an unknown key,
it returns one fallback record at store `+0x1F004`. The caller passes the
inverse of that result to slot `+0x2D8` of the `CharaActor` vtable
`0x00FC0D34` (`0x00669600`, bit 17 of actor `+0x2B70`) and loads the
returned record through `0x00665E40`.

### Fallback record

STATIC. The store constructor builds the fallback record at
`0x007D1AA2..0x007D1AC9`. It zeroes `0x74` bytes at store `+0x1F004`, stores
the result of `0x006B5520(999)`, which adds 10000, in dword 0 and stores 1 at
store `+0x1F03C`, which is dword 14. By the
[appearance path decoder](../actor/appearance-path-decoder.md#base-model-split)
dword 0 of 10999 is category 1, number 999, and dword 14 is the `top` gear
word. That word is nonzero with equipment number 0. The other five gear words,
the face and hair words and the accessory words are zero, and
[the model pass](../actor/appearance-path-decoder.md#face-hair-and-gear-model-paths)
does nothing for a zero word. The only body model path left is
`/client/chara/mon/m999/equ/e000/top_mdl/0001`.

OBSERVED: the installed `mon/m999/equ` holds `e001`, `e002` and `e003` and no
`e000`, and a failed lookup tries no substitute. INFERRED from that and from
the zero weapon words: no body or weapon mesh is drawn while an actor carries
this record. Weapon controller slots 7 and 8, which the record does not fill,
were not traced.

STATIC. Two sites read bit 17 through the actor virtual `+0x2DC`. The [refused insert](../actor/chara-scheduler-release.md#refused-insert)
test reads it at `0x0065DF35`, and the per-tick gate of the
[idle fidgets](../actor/idle-fidgets.md) reads it at `0x00668139`. While the
bit is set, that gate starts no idle fidget, and the action queue refuses an
insert whose selector fails `0x008440A0`. The search covered every `.text`
occurrence of the displacements `0x2DC` and `0x2B70` to `0x2B73`, so only
computed offsets and adjusted base pointers are not excluded. Neither site is
name plate or target pick code. Whether the name plate and the target box of
such a character stay is UNPROVED.

Two retail SetMap records carry 40 in the dword at application `+0x08`, one
for region 103 and zone 154 and one for region 103 and zone 206
(`xivl-captures:studies/music-000c-wire/derived/map-context.md`, the table of
nearest SetMap candidates). `xivl-client-structs:docs/map-layout-selector.md`
("Bounded owner-operated selection probe") names region 202, zone 134, mode 40
as a comparison lead.

## Open

- Whether a character outside the cap keeps its name plate and target box.
- The class of the objects at C `+0x68` and `+0x78`. A memory read settles
  whether `+0x78` is the MapLayoutActor.
- Values of this byte other than 40 in retail traffic. No survey of all
  retained SetMap records was run.

## Reproduction

Hash the executable. Disassemble `0x0059CEF9..0x0059CF25`,
`0x00560FC0`, `0x00614008`, `0x007D1D10..0x007D2333`, `0x007D1B30`,
`0x007D1AA2..0x007D1AD6`, `0x006B5520`, `0x0065DF30`, `0x00668127..0x00668145`,
`0x00666720`, `0x0062D1C0..0x0062D44B` and `0x006274A0..0x006275DA`. Read the
seven cells at `0x0062D44C`, the dword at `0x012C5E50` and the double at
`0x00F63028`. Search the image for the address `0x012C5E50` to repeat the
reader search, which does not cover computed access.
