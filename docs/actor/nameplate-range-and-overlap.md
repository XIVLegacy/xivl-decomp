# Name plate range, overlap and draw order

This page follows the retail 1.23b name plate past the `NamePlate` class, into
the scene actor that draws it. It settles these points:

- A plate has no distance limit of its own. It is a scene child of its
  character, is drawn only while the character is drawn, and copies the
  character's fade alpha.
- No count cap, plate list, stacking rule or overlap test was found.
- Overlapping plates blend in actor order. The order key is view depth, farthest
  first, but the list is sorted again only after an actor is inserted.
- Plates are depth tested against the scene and do not write depth.
- A positive `name_plate_offset` moves the plate up on the screen. The unit is
  hundredths of a world unit.
- State value 91 selects the same attachment as the mounted state 15.

This is static work. Nothing was observed in a running client. STATIC means
read from instructions or data at the cited addresses. INFERRED means a reading
or arithmetic built on them. UNKNOWN marks what was not settled.

## Input and method

| Item | Identity |
| --- | --- |
| Executable | `ffxivgame.exe`, 1.23b `2012.09.19.0001`, 15996808 bytes, SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base `0x00400000` |
| Tools | Capstone disassembly and raw reads over the PE sections, immediate and call scans of `.text`, and `tools/d3d9_shader_decode.py` |
| Addresses | Absolute VAs at the image base |

Names used below:

| Name | Object |
| --- | --- |
| Plate | The `WindowActor` (vtable `0x00FF1CC4`) that draws one name plate |
| Character | The `CharaActor` (vtable `0x00FC0D34`) that owns the plate |
| Container | The scene container at actor `+0x118` |
| Camera | The `CameraActor` (vtable `0x00FB906C`) at container `+0x64` |

Related pages: [layout and attachment](nameplate-layout-and-attachment.md),
[anchor producer](window-actor-anchor-producer.md),
[mode selection](nameplate-mode-selection.md) and
[actor visibility](actor-visibility.md).

## Plate as a child of the character

STATIC. `NamePlate` slot 11 (`0x006A28F0`) creates the plate window through
`0x0054AF00` with the actor key and option mask `0x51`. It then calls
`0x0054AFA0`, whose only caller is `0x006A2920`. That helper posts scene command
`0x12` with the actor key (`0x0054AFED`).

The container handles commands `0x0E` to `0x14` through the table at
`0x007C9720`, listed in full under
[scene commands](../resource/world-draw-lists-and-scene-commands.md#scene-commands-0x0e-to-0x14). The three that matter here:

| Command | Arm | Effect |
| --- | --- | --- |
| `0x12` | `0x007C96D2` | Looks up the actor (`0x007D2A50`) and sets it as parent (`0x007CE620`). The parent goes to window `+0xEC` and the window joins the parent's child list at `+0xF0` |
| `0x13` | `0x007C963E` | Writes the sort key at `+0xE4` through `0x007CE000`. No sender was found |
| `0x14` | `0x007C961C` | Scene key, see [actor visibility](actor-visibility.md) |

If the actor lookup fails, the parent is null.

STATIC. The draw walk is `0x004E8900`, `0x0060C1F0`
(`RaptureWorld::DrawCDev`), `0x007C9040`, `0x007D3190`. It visits the container
actors whose parent `+0xEC` is null and calls `0x007CDEC0` for each:

1. Ask actor slot 43 whether the actor is visible. If not, return.
2. Call slot 135, then slot 136, the actor's own draw.
3. Visit the child list through `0x007D30A0`. Each child enters `0x007CDEC0`.
4. Call slot 137.

For a character, slots 135 and 137 are empty (`0x006CE2E0`) and slot 136 is
`0x006605E0`. For a plate:

| Slot | Target | Work |
| ---: | --- | --- |
| 135 | `0x007F9D00` | [Anchor producer](window-actor-anchor-producer.md) `0x007F8D20`, then the matrix step `0x007F9890` |
| 136 | `0x007F9D90`, a jump to `0x007F9740` | The gates below, then the window tree |
| 137 | `0x007F9840` | Flushes the pending batch (`0x007F9863`) and ends the world draw state |

Both classes use `0x0061FF40` as slot 43, so step 1 also tests the hide byte
`+0xE8` of the plate itself.

So a hidden character returns at step 1 and its plate is never visited. Every
[hide bit](actor-visibility.md) of the character hides the plate too: script
hide, alpha below 0.01, an occlusion count of 0, scene key and partner. The
plate has no separate occlusion query.

## Range and fade

STATIC. The matrix helper `0x007F9210` has an arm for option bit `0x40`, which
mask `0x51` contains. It runs from plate slot 135, so on each visit of the draw
walk. There `0x007F94C5..0x007F94FC` resolves the character, reads the float at
character `+0x1530` through `0x0065BE20`, and stores it at `+0x11C` of the plate
root context. That is the local color alpha of the plate.

The float at `+0x1530` is the first of the character's two
[fade alphas](actor-visibility.md#spawn-fade). It carries the spawn ramp and the
[camera distance channel](actor-visibility.md#camera-distance). The second
alpha, the near-camera fade at `+0x1534`, is not copied.

| Situation | Plate |
| --- | --- |
| Character beyond its far limit, 72 yalms from the camera at the default setting | Fades with the character over the same ramp, then is not drawn |
| Character nearer than its near limit | Same ramp |
| Spawn ramp running | Same alpha as the ramp |
| Character dimmed by the near-camera channel | The plate alpha is not dimmed |
| Alpha product below 0.01 | The character takes a hide bit, and the plate is not visited |

INFERRED consequence. The plate range is the character draw range. A port needs
no second distance constant. The distance is measured from the camera, not from
the player.

## Draw gates of the plate

STATIC. Plate slot 136 (body `0x007F9740`) runs these tests in order. Any
failure skips the draw.

| # | Test | Address |
| ---: | --- | --- |
| 1 | The primary actor key at `+0x1AC` resolves | `0x007F9758` |
| 2 | Global byte `0x0134E068` is 0. Its one writer, `0x007F8CA0`, has no caller found | `0x007F9761` |
| 3 | If option bit `0x80` is set, the actor's slot 43 is true. Mask `0x51` leaves it clear | `0x007F9785` |
| 4 | The activation counter has run out, see below | `0x007F979E` |
| 5 | Not both: the camera is in a first-person key and the actor is the one at container `+0xD0` | `0x007F97D9` |
| 6 | The root context at `+0x1A4` exists and its byte `+0x12B` is nonzero | `0x007F97EA` |
| 7 | If screenshot byte `0x0134E069` is set, option bit `0x10` is set. Mask `0x51` has it | `0x007F9802` |

Test 4 uses the counter at `+0x1B4`. While character `+0x2B70` bit `0x200`
(activation) is clear, the counter is set to 10. A counter above 0 is lowered by
one and the draw is skipped. After an inactive pass, nine active passes are
skipped and the tenth draws. The constructor stores 0 (`0x007F96B6`), so a plate
whose first visit finds the bit set draws at once. Only passes that reach test 4
count. They are passes, not seconds.

Test 5 reads camera dword `+0x434` in `0x0061F990`. Keys 1, 3, 5 and 7 are first
person. The player's own plate is therefore not drawn in first person.

Test 7 means that name plates pass the
[screenshot mode](../input/screenshot-capture-route.md) check that stops the
screen interface.

None of the tests reads a distance, a count or another plate.

## Count cap

No count cap was found. The evidence is structural:

- STATIC. Each plate object is inline in its `CharaElement` at `+0xBA0`. The
  RTTI names one interface, `NamePlateInterface` (vtable `0x00FCF924`), and one
  implementer, `NamePlate` (vtable `0x00FCF98C`). The only other class with the
  name is the script binding `SetNameplateMessageListener`. No manager class is
  named.
- STATIC. The child list and the container list are walked to the end
  (`0x007D30A0`, `0x007D3190`) with no limit.
- The number of plates follows the number of characters that are drawn. The
  pools that bound characters are on
  [client actor pools](client-actor-pools-and-release.md).

## Draw order

STATIC. Both the container list and each child list are sorted by the float at
actor `+0xE4`, ascending (comparator `0x007D2340`, merge sort `0x007D3530`).
Equal keys keep insertion order.

The key has these writers:

| Actor | Key |
| --- | --- |
| New scene actor | 0.0, from the constructor (`0x007CF06E`) |
| Character | View-space z of its position, written in slot 136 at `0x006606C5..0x00660755` |
| Weapon | Key of its parent plus an index (`0x00846460`) |

The character write transforms the position (slot 34, w = 1) by the camera
matrix at `+0x250`, then divides z by w. That matrix is the
[view matrix](camera-transform-inputs.md#view-basis-and-packed-matrix), whose
third axis points from the target back to the eye. Points in front of the camera
have negative z. Ascending order is therefore farthest first and nearest last.

The key is written during the draw of the character, after the sort of that
pass. It is not written in three cases: the character is hidden and slot 136 is
not reached, slot 154 (`+0x268`) returns nonzero (`0x00660604`), or the camera
is null.

STATIC. A list is sorted only when its byte at `+0x1C` is set (`0x007D3194`,
cleared at `0x007D31A8`). The one place found that sets it is the insert
`0x007D2B10` (`0x007D2B6C`). Writing a key does not set it. The scene actor base
constructor inserts every new actor into the container list (`0x007CF0BC`), so
a new window, weapon or character each causes one sort.

INFERRED consequences:

1. Plate order is the order of the keys at the last sort, that is the depths of
   the pass before it. When characters or the camera move without a new scene
   actor of any class, the order stays as it was.
2. A new character enters with key 0.0. Characters in front of the camera have
   negative keys, so the new one sorts last and draws over the others until the
   next sort.
3. The order is per character. A plate is drawn with its owner, not in a
   separate plate pass.

STATIC. Plate slot 136 runs in the actor pass, so a plate that it draws comes
before the [plane fade](../resource/plane-fade-scene-record.md#draw-position) and
before the desktop window tree. The fade covers it, and desktop windows lie over
it.

Inside one plate, the order is that of the
[window tree](../resource/sqwt-draw-commands.md#order-of-children-and-windows).

## Overlap and depth test

STATIC. No code on this path compares the rectangles or positions of two plates.
There is no push apart, stacking or priority rule. Two overlapping plates are
both drawn, and the later one blends over the earlier one.

STATIC. The depth state comes from these steps, in order:

| Step | Effect | Address |
| --- | --- | --- |
| End of the anchor producer | Passes option bit `0x01` to `0x00CA4150` as the depth test request. Mask `0x51` has it | `0x007F91DB..0x007F91E8` |
| Slot 136, before the draw | `0x007F8B70` sets depth write off, depth test on, compare index 3, which table `0x00F596C0` maps to 4, less or equal | `0x007F97FD` |
| Batch flush `0x00CA3890`, at a batch change and in plate slot 137 | Applies the request to the depth test and sets depth write to 0. Table `0x00CA3A60` forces the test off for batch modes 0, 1, 3, 4 and 6 | `0x00CA3890` |

Batch modes 2, 5 and 7 keep the request. With the world draw state on
(`0x013764A0`, set by the producer at `0x007F9131`), quads use mode 2
(`0x00CA56C5`) and labels use modes 5 and 7 (`0x00CA5606`, `0x00CA55E2`).

So scene geometry nearer than the plate anchor covers the plate, and a plate
never covers another through depth. The result is a painter's order only.

## Size on the screen

The matrix scale is on the
[anchor producer page](window-actor-anchor-producer.md#context-parent-scale).
For mask `0x51`, with d the view depth of the plate point:

```text
s = 0.0075 * g(d) * tan(fov) / 1.016795039176941
g(d) = d / 10     for 0 < d < 10
g(d) = 1          for 10 <= d <= 17.5
g(d) = d / 17.5   for d > 17.5
```

`fov` is the camera float `+0x40C`. That is the
[lens target](camera-input-chain.md#lens), a full vertical angle. The projection
uses the smoothed value at `+0x408`, so the two differ while the lens moves.

STATIC. The label vertex program is selector 6 at `0x01109E80` (552 bytes). It
multiplies the local corner by the world matrix, turns the result with the
inverse view rows, adds the anchor and applies the view projection. It has no
further distance term. A glyph always faces the camera. This is the calculation
already recorded for
[world icons](../resource/sqwt-icon-control-textures.md#world-iconcontrol-projection).

INFERRED. The projection divides by d, so the screen size goes as g(d) / d:

| View depth | Screen size relative to d <= 10 |
| --- | --- |
| Up to 10 | 1, constant |
| 10 to 17.5 | 10 / d, shrinking |
| 17.5 and more | 10 / 17.5 = 0.571, constant |

With the default lens (focal 18, `fov` = 2 * atan(15.0876 / 36), about 45.48
degrees) the lens factor is 1. A local length L then covers about 0.000895 * L *
H pixels up to depth 10 and 0.000511 * L * H from depth 17.5 on, where H is the
viewport height in pixels. The lens factor uses `tan(fov)` and the projection
uses `tan(fov / 2)`, so the size is not exactly constant when the lens changes.

## Offset setting

The path from `name_plate_offset` to lane `+0x158` is on the
[layout page](nameplate-layout-and-attachment.md#offset-setting). The lane holds
the setting divided by 100.0. The producer uses it as follows.

STATIC, `0x007F8F7C..0x007F9128`:

1. Read the camera eye through camera slot 34 (`0x0060E7B0`, which returns
   `+0x310`).
2. D = plate anchor (`+0x190`) minus eye.
3. R = normalize(D x U) with U = (0, 1, 0). Before normalizing this is
   (-D.z, 0, D.x), the screen right direction.
4. N = normalize(D x R). Unless D is vertical, N has a negative Y part, so it
   points down on the screen.
5. `+0x164` = R * lane `+0x154` - N * lane `+0x158`.
6. `0x007F9136..0x007F917A` adds `+0x164` to the anchor.

Each normalize is `rsqrtps` with one Newton step. With a null camera
(`0x007F8F85`) the old `+0x164` stays in use. When D is vertical, R has zero
length and the step has no guard.

| Property | Result |
| --- | --- |
| Sign | Positive raises the plate, negative lowers it |
| Direction | Perpendicular to the line from the eye to the anchor, in the vertical plane that holds it. It is world up only when that line is level |
| Unit | World units. Setting 1 is 0.01, and the range -30 to 30 is -0.30 to +0.30 |
| Sideways lane | `+0x154` is 0 for the setting |
| Order | Applied after the retention filters, so a change is not smoothed. It is part of the point whose depth sets the scale |

INFERRED. The offset is not multiplied by the scale s. Its size on the screen
goes as 1 / d at every depth, while the plate stops shrinking at 17.5. The same
setting looks smaller, relative to the text, on a distant plate. At the default
lens an offset o covers about 1.193 * o * H / d pixels.

## State value 91

STATIC. The selector `0x005854E0` puts states 15 and 91 in one class. Both
attach at `EID_NAME_GB` when `CharaElement` byte `+0x269` is nonzero, else at
`EID_NAME_CHO`. That byte is the
[mount family](../net/mount-and-dream-state.md), copied from `+0x26A` in
`0x00588ED0`.

The selector has two callers:

| Caller | When |
| --- | --- |
| `0x00588BD9` | The first state value of the element |
| `0x0058E395` | Local event `0x53`, with the event byte as the state |

Event `0x53` is posted by `0x0065BBC0` (`0x0065BBF0`), which also stores the
byte at character `+0x1350`. It has four callers:

| Caller | Byte |
| --- | --- |
| `0x007C0E88`, dispatcher, before a change starts | The wished state, for 0, 15 and 70 only |
| `0x007BB5E6`, motion setup | The selected state `+0x5A8` |
| `0x007BAC60`, posture commit `0x007BA850` | The selected state, directly before event `0x54` (`0x007BAC6F`) |
| `0x00829A2F`, cut clip `RaptureActionMainStatusDummyClip` slot 1 | One of the constants 0, 30, 1, 13, 11, 30, by clip index 0 to 5 |

The plate therefore moves to the new attachment before the committed state event
`0x54`. For states 0, 15 and 70 it moves when the change is admitted. State 91
is not in that early group.

STATIC facts on the value in the posture code:

- `0x007A40A0`, `0x007A40D0`, `0x0078E0C0`, `0x00585760` and `0x007C2B90` accept
  15 and 91 alike. `0x007B6D98` accepts both before the carrier lookup
  `0x00662880`.
- In the dispatcher `0x007C0E10`, a wish for 91 from committed state 0 passes
  `0x007C105D` and reaches `0x007C1094`. That arm stores the wished value at
  `+0x5A8`, 6 at `+0x5AD` and 1 at `+0x5AE`.
- With 91 committed, the first table (`0x007C1D54`, `0x007C1D20`) goes to the
  common exit `0x007C1CC7`. That table offers no way out of 91. Committed 15 has
  one, at `0x007C190B`.

INFERRED. 91 is a second mounted posture. Posture `0x5B` runs the
[battle motion machine](battle-motion-states.md), which reads as fighting while
mounted. No producer that makes a live character use 91 was identified.

## Rules for a port

1. Draw a plate only when its character is drawn, with the character's fade
   alpha and without the near-camera dimming.
2. Skip the player's own plate in first person.
3. Do not cap, stack or move plates.
4. Draw characters' plates farthest first, blended, with depth test less or
   equal and no depth write. The retail order can be stale between insertions.
5. Scale with the depth rule above, facing the camera.
6. Add the offset along the camera-relative up direction, in world units.

## Open

- Whether a running client shows the stale order described above, and how often
  a new scene actor refreshes it. It rests on the one setter found for the sort
  byte.
- How often a running client meets the conditions of the
  [second draw walk](../resource/world-draw-lists-and-scene-commands.md#the-second-world-draw-walk).
  It enters the same slot 136, so it would lower the activation counter too.
- Who would send scene command `0x13`, and who would set byte `0x0134E068`.
- What produces state 91 for a character. The table `0x007C1E70` does not leave
  it, see [posture tables](mount-rider-attachment.md#posture-tables).
- The unit of one activation counter pass in time.
- Whether an engine culling pass drops a character, and so its plate, in cases
  that the hide bits do not cover.
