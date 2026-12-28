# Actor visibility, reveal and hide

A CharaActor is drawn only while a byte of hide bits at actor `+0xE8` is zero.
The same byte decides whether the actor can be targeted. This page records who
writes those bits, what keeps a new actor hidden, the alpha ramps, the camera
distance limit, occlusion culling, a shade test and what a hidden actor still
does.

## Binary and method

`ffxivgame.exe`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VA. Instructions were decoded with Capstone from the
file bytes and callers were found by scanning for rel32 transfers and table
cells. RTTI names come from the complete object locators. Nothing here was
observed in a running client.

Names used below: `A` CharaElement, `C` CharaActor, `G` the visibility gate at
`C+0x2ACC`, `F` the fade object at `C+0x1530`.

## Verdict

| Claim | Tier | Section |
| --- | --- | --- |
| `C+0xE8` is a set of independent hide reasons. The actor is visible when the byte is 0 | STATIC | [Hide bits](#hide-bits) |
| A CharaElement with a key outside the client-local class starts its actor with the script hide bit set. Script control activation, `_setVisible(true)` or the native at `0x0075CE10` clears it | STATIC for both writes, INFERRED that no other route clears it | [Spawn](#spawn) |
| The model alpha starts at 0 and ramps up by the tick argument over 30 once a flag is set by a one-shot scheduler | STATIC for the ramp, INFERRED for what arms it on an ordinary spawn | [Spawn fade](#spawn-fade) |
| A character nearer to the camera than a small radius, or farther than 72 yalms times a draw scale, fades out over 10 and becomes hidden, unless a container byte bypasses the channel | STATIC | [Camera distance](#camera-distance) |
| A character whose occlusion query returns no pixels is hidden | STATIC | [Occlusion](#occlusion) |
| Removal by `0x00CB` has no fade | STATIC for the route read | [Removal](#removal) |
| A count limit on visible characters | NOT FOUND | [Limits](#limits) |

## Hide bits

The CharaActor base constructor stores 0 at `0x007CF09C`. Each setter takes a
"visible" Boolean, so a zero argument sets its bit. When the answer of virtual
slot 43 (`0x0061FF40`, byte equals 0) changes, the setter forwards the new
value to the model through `0x00A5FA10`, as the
[visibility section](chara-turn-and-field-consumers.md#visibility) describes.
The per-actor update `0x007CDE40` also forwards it when the model's saved value
differs.

| Bit | Setter | Writers read | Meaning |
| --- | --- | --- | --- |
| `0x01` | `0x007CCC50` | Virtual slot 42 of actor classes that do not override it, and `0x007F8C88` | Generic show or hide. CharaActor replaces slot 42 with a gate input |
| `0x02` | `0x007CCCC0` | Scene commands `0x10` and `0x11` only (`0x007C969A`, `0x007C96B8`) | Script visibility |
| `0x04` | `0x007CCD20` | Gate evaluation `0x008526F0` | Gate inputs or alpha below 0.01 |
| `0x08` | `0x007CCD80` | Gate evaluation | Occlusion |
| `0x10` | `0x007CCDF0` | `0x007CCEEA` in `0x007CCEC0` and `0x007D23CD` in `0x007D2370` | [Scene key mismatch](#scene-key) |
| `0x20` | `0x007CCE60` | Gate evaluation | Copy of a partner actor |

### Scene key

STATIC. `0x007CCDF0` shows an actor whose dword `C+0xE0` is 0, whatever its
argument. `0x007CCEC0` stores a key at `C+0xE0` and, for a nonzero key, shows
the actor only while the key equals the dword at container `+0xD4`. Its direct
callers are scene command `0x14` (`0x007C9624`), three sites that pass
`0x7FFFFFFF` (`0x0061A413`, `0x0061A483`, `0x0061C264`) and `0x007D242C`.
`0x007D2370` applies the same comparison to the listed actors when the
container dword changes, on scene command 9 (`0x007C95AB`) and at
`0x007C90B4`. The senders of commands 9 and `0x14` are
under [command 0x14 and command 9](../resource/world-draw-lists-and-scene-commands.md#command-0x14-and-command-9).

### Gate evaluation

`0x008526F0` runs at the end of the CharaActor tick `0x006679C0`
(`0x00668332`) and once at activation (`0x00664AE7`). It does nothing until
activation sets gate bit `0x01`. Teardown of a model clears that bit
(`0x00852610` from `0x00664749`), which freezes the actor byte.

| Gate bit | Setter | Written by | Constructor value |
| --- | --- | --- | --- |
| `0x04` | `0x00852640` | CharaActor slot 42 (`0x0065B7B0`), also reached by record `0x14 {0,value}` | 1 |
| `0x08` | `0x00852660` | CharaActor slot 89 (`0x0065B7C0`). Its callers were not resolved | 1 |
| `0x10` | `0x00852680` | A scheduler item, set at `0x007B8AAC` and cleared at `0x007ACC12` | 0 |
| `0x20` | `0x00852690` | Record `0x14 {1,value}` (`0x00663667`) | 1 |

With `show = bit04 and bit20 and (bit10 or bit08)`, the hide bit `0x04` is
cleared when `show` holds and the alpha of `F` is at least 0.01
(`0x00FB7DEC`). The hide bit `0x08` is cleared when the occlusion pixel count is
above 0. When the gate's actor has a partner from `0x0065E020`
(`+0x2B98`, the rider of a [mount](goobbue-mount-resolver.md)), the hide bit
`0x20` copies the partner's visibility and the partner's alpha replaces the
model alpha. The model alpha is set through Drawable slot `+0xD4`, clamped to 0
through 1 (`0x007CDA00`). The gate then tail-calls slot 3 of the
CharaWeaponController (`0x008463F0`), which shows each weapon actor only while
its entry flag `0x4000` is set and the owner is visible.

An actor whose `C+0xE0` is `0x7FFFFFFF`, the value the
[cut character request](../resource/attribute-resource-and-scene-binding.md#container-command-39-and-non-cut-activation)
stores, skips the occlusion bit and sends no target state.

### State index records

[Map `0x00E3`](../net/e3-state-index.md) posts record `0x14 {1,flag}`.
CharaActor record case `0x0066361E` reads the two bytes and passes `flag` to
gate bit `0x20`. State indices 1 and 3 have flag 0, so they hide the whole
actor. Indices 0, 2, 4 and 5 set the gate bit again and do not hide it.

## Spawn

The CharaElement constructor first zeroes the element's visible byte `A+0x91`
(`0x0058BA4E`). After queueing actor creation it calls `0x004D7890` with 1 for a
key in the client-local class `0xC0000000` and with 0 for every other key
(`0x0058BA91..0x0058BAB6`). `0x004D7890` stores the value at `A+0x90` and posts
command `0x10` or `0x11`. A server-keyed actor therefore exists with hide bit
`0x02` set.

Two routes post the show command for it:

- Lua control slot 11 (`0x006E17E0`), at script instance activation, sends it
  while control byte `+0xE0` is nonzero (`0x006E183C..0x006E1858`). The control
  constructor sets that byte to 1 (`0x006ECDF4`). The activation route for
  packet characters needs a `0x00CC` bind, as
  [packet character activation](../resource/attribute-resource-and-scene-binding.md#packet-character-activation-and-player-role)
  records.
- The script native `_setVisible` (`0x006E41E0`) sends its Boolean and then
  clears control byte `+0xE0` (`0x006E424D`), so a later activation no longer
  overrides the script.

Two further natives, registered near `0x0073BD68` and `0x0073BEB8`, also hide
and show through `0x004D7890` (`0x0075CDE0`, `0x0075CE10`).

The model load is separate. The
[activation routine](../resource/attribute-resource-and-scene-binding.md#container-command-39-and-non-cut-activation)
`0x00664890` runs only when every model batch has completed. It enables the
gate, the fade object and the occlusion query. Until then the body Drawable
keeps its [initial disabled state](body-resource-inputs.md#enable-and-pre-submission-admission).

The first drawn frame therefore needs all of these: activation, a clear script
bit, an alpha of at least 0.01 and an occlusion result above 0.

## Spawn fade

`F` holds two alphas at `+0x00` and `+0x04`. Their product (`0x00842140`) is the
gate alpha. The first is the product of a color channel, a distance channel, a
third channel at `+0xFC`, the ramp at `F+0x08` and `F+0x0C` (`0x00843435..0x0084349B`). The second
is the near-camera channel while flag bit `0x08` of `F+0x24` is set, else 1.

The constructor `0x008434C0` sets flag bits `0x77` and `0x00842B40` sets the
ramp to 0. Deactivation calls `0x00842B40` again. `0x00843390` advances the ramp:

| Condition | Ramp |
| --- | --- |
| Flag bit `0x02` clear | 1 |
| The container object at `+0x68` reports its byte `+0x180`, set at `0x00611C66`. This also replaces the distance and near-camera channels with 1 | 1 |
| Model applied (slot `0x254` bit, nibble of `C+0x2B70` zero) and bit `0x8000` of `C+0x2B70` | Adds tick argument over 30.0, up to 1 |
| Otherwise | Unchanged |

The set of bit `0x8000` read here is `0x0065AB90` through slot `0x2C8`
(`0x0065AC1F`). The tick calls it once the model is applied
(`0x0066811C..0x0066815E`). It acts only while bit `0x01000000` is pending and
after a countdown of 7 eligible calls in bits 26 to 28. It then plays the
scheduler named by `C+0x1178`, sets bit `0x8000` and records bank 201.

The pending bit is set by `0x0065FDA0` (`0x0065FF68`) when it serves a request
stored by `0x0065AA70`, and by `0x0065AB60`, for which no static reference was
found. The motion state routines around `0x007A3B10`, `0x007AC7F0` and
`0x007BC110` call `0x0065AA70` with per-state values. INFERRED: the first motion
state entry after activation is what arms the ramp for an ordinary spawn.
UNPROVED: the visible timing in a running client.

Record `0x17 {0}` clears flag bit `0x02` and removes the ramp. The client-local
creator `0x0075F3A0` and a title or lobby path (`0x006ACAAF`) post it. No post
for a packet character was found.

A model reload runs `0x00665E40`, which calls the deactivation `0x00664460`
first. That resets the ramp to 0 and, through `0x0065B0E0` (`0x0065B117`),
clears bit `0x8000`, so the replacement model ramps again once it is re-armed
(INFERRED for the re-arm).

The arrival color fade of `0x00CE` uses the separate color channel, as
[appearance on arrival](zone-arrival-and-loading-release.md#appearance) records.

## Camera distance

While flag bit `0x01` of `F+0x24` is set, `0x00842E20` runs on each fade tick.
The distance `d` runs from the camera position (`+0x330` of the object at
container `+0x64`) to the nearest point of the vertical segment from the actor
position to the position plus actor height `C+0x1950`. For a mounted rider the
mount (`0x00662880`, `+0x2B94`) supplies the position and height.

The near limit comes from `0x00665DD0`. It is the larger of 0.8
(`0x00F9D4B4`) and one radius, read from the object at `+0x2B10` of the actor,
or of the mount for a rider. The far limit is 72.0
(`0x0103DA38`) times the float at `+0x338` of the scene at container `+0x78`.

| Case | Effect on the distance channel |
| --- | --- |
| `d` below the near limit or above the far limit | Ramps to 0 over 10 |
| `d` back inside | Ramps to 1 over 10 |
| The actor at container `+0xD0` while camera dword `+0x434` is 1, 3, 5 or 7 | Set to 0 at once |

The scene float is the
[radius scale](../resource/layout-block-residency.md#radius-scale). The byte
`+0x180` case of [spawn fade](#spawn-fade) bypasses both channels. Config key
`map_seamless_scale` values 0 to 3 give 1.0, 0.6666667, 0.5 and 0.3333333, so
the character far limit is 72, 48, 36 or 24 yalms. A faded actor falls below
alpha 0.01 and takes hide bit `0x04`, which also removes it from targeting.

The same routine drives the near-camera channel to `d / 5.0`, held to 0.1
through 0.5. It also treats `d` as 0 for some ordinary server actors near
actors whose byte `+0x164` is 3, under mode dword `0x012D0E2C` (file value 1,
distance 5.0 at `0x012D0E30`). What byte value 3 means is UNKNOWN.

## Occlusion

`C+0x2A8C` owns an `OcclusionQueryHandle` and an `OcclusionBoundaryAABB`.
Activation enables it. Each tick, `0x008571E0` copies a finished pixel count,
then submits a new query over the model bounds, joined with a mount's bounds.
It does not resubmit while a result is pending. The collector `0x00633910`
writes each result to the handle. The queue has 256 slots.

The count starts at 0, so a new actor stays hidden until a query returns above
0. Activation clears the enable bit for the actor whose visual category word
`[C+0x2B5C]+0x54` is 3 and whose value at `+0x58` is 942
(`0x006650CA..0x006650F2`). Its count is then fixed at `0xFFFF`.

## Shade test

INFERRED: the client darkens a character that stands in an outdoor lane `00`
with geometry between it and the current sky light.

STATIC. Bit `0x10` of `F+0x24` admits a line query from the actor in
`0x008426A0`. The query also needs all of these:

- the caller has not forced it off
- the actor has a controller with a probed DrawEnv
- actor `+0x110` is nonnull
- the source name at controller `+0x64` contains `_00` (`0x00FEB188`)

The direction comes from the weather manager through `0x007E2140`. A hit gives
the colour (0.25, 0.25, 0.25, 0.25) and any other result gives white
(`0x0084270F..0x00842984`). Each query sets a step of one tenth of the
difference (10.0 at `0x00F67848`, `0x00842CF8..0x00842D40`). The fade tick
`0x00842A00` adds the step times its tick argument and stops at the result, so
the change is linear between queries. The eased colour goes to model slot
`+0xE4` or `+0xEC`, chosen by a flag from the direction, and the other slot gets
white (`0x00842DE4..0x00842E00`). One actor is served at a time, through the
global `0x0134E4C4`.

The constructor sets the bit. Actor setup clears it at `0x00664BC8` for an actor
that takes the
[plain light copies](../resource/chara-engine-samplers-and-light-inputs.md#which-actors-take-the-plain-copies),
so BG object models skip the test. No later instruction that sets it was found,
so it stays clear if the actor then loads a character model. The search covered
`+0x1554` displacements and the code at `0x00841F00..0x00843800`.

## What a hidden actor still does

| Behaviour | Result | Tier |
| --- | --- | --- |
| Targeting, click pick, hover | The gate posts record `0x56` with the slot 43 answer and the element stores it at `+0x91`. The [candidate tests](../net/target-cycle-and-pick.md#visible-byte) reject a hidden actor | STATIC |
| Action, voice and footstep sounds | `0x0065B1A0` and `0x0065B1E0` pass only when the byte ignoring bit `0x08` is 0, the actor is at container `+0xD0`, or `0x007A40C0` answers true. An occluded actor still sounds. See [chara action sound](../resource/chara-action-sound-clip.md#actor-entry-0x0065b1e0) | STATIC |
| Weapons | Hidden with the owner | STATIC |
| Nameplate | Not drawn. The draw walk `0x007CDEC0` returns when slot 43 is false, before it visits the child list that holds the plate. See [the plate as a child](nameplate-range-and-overlap.md#plate-as-a-child-of-the-character) | STATIC |
| Collision and movement | A byte scan of `0x007A0000..0x007C0000` for a vtable load at `+0xAC` and a byte compare at `+0xE8` found no visibility read. Other ranges and computed reads were not searched | NOT FOUND |

## Removal

The `0x00CB` route ends in actor teardown on the next scene dispatch, as
[release](client-actor-pools-and-release.md#release) records. Teardown
deactivates the model. No ramp or color fade is started on that route. A fade
on removal has to come from something shown before the `0x00CB`.

## Limits

The only distance limit found for characters is [above](#camera-distance).
Renderer `DrawableNode` derives from `CullingObject` (RTTI complete object
locator `0x01199A7C`). INFERRED: an engine culling pass exists. It was not
traced. No cap on the number of visible characters was found in the routines
read. The
[actor table](client-actor-pools-and-release.md#server-chosen-ids) at container
`+0xD8` has `0x400` records and the occlusion queue 256 slots. The
[scene actor ID pool](client-actor-pools-and-release.md#pools) limits weapons,
not visibility.

## Server consequences

- INFERRED: a packet character is not drawn until its script control activates
  or a script shows it. Send the `0x00CC` bind for every actor that should
  appear.
- `0x00E3` indices 1 and 3 hide the actor, in addition to releasing the lock.
- `0x00CB` removes at once.
- Actors farther than 72 yalms from the camera are not drawn at the default
  setting. The camera stands off the player, so a spawn radius must add that
  offset.

## Open

- The visible strength and timing of the [shade test](#shade-test), the shader
  inputs that model slots `+0xE4` and `+0xEC` feed, and whether the direction
  from `0x007E2140` is the sun or the moon.
- Which call arms bit `0x8000` on an ordinary spawn, and the tick argument's
  unit in a running client.
- The callers of CharaActor slot 89.
- Byte `+0x164` value 3 in the camera routine.
- Actor collision for hidden actors.

## Reproduction

`ghidra disasm` at `0x008526F0`, `0x007CCCC0`, `0x007CCDF0`, `0x007CCEC0`,
`0x0058BA91`, `0x006E183C`, `0x0066361E`, `0x00843390`, `0x00842E20`,
`0x0065AB90`, `0x008426A0`, `0x00842A00`, `0x00842CC0`, `0x008571E0` and
`0x00664460`.
