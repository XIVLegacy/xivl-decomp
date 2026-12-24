# Character creation Appearance menu

This page records how the Appearance step of character creation opens its
windows, when a pick reaches the draft, and what the description panel writes.
[Creation menu pointer](../input/sqwt-creation-menu-pointer.md) owns the
Button subscriptions and the phase destinations.

## Binary and method

`ffxivgame.exe` 1.23b, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs. Instructions come from GNU objdump (`-d -M
intel`). Table cells, strings and RTTI names come from direct reads of the
mapped PE. Call censuses scan `.text` for `E8` and `E9` targets or for call
lines of a full objdump listing. zword supplied decompiled views of
`0x00884430` and `0x008844E0`. All statements are STATIC unless labelled
INFERRED or UNKNOWN. No live client was run.

B is the BootupManager. A phase holds B at `+0x224`.

## Appearance menu

### Menu Button to window join

The base binder gives `Button_MenuBig_N` the tag N-1 and `Button_MenuSmall_N`
the tag -N ([menu subscriptions](../input/sqwt-creation-menu-pointer.md#menu-subscriptions)).
AppearancePhase slot 20 (`0x0085E8B0`) stores at `+0x2D8` the tag plus one for
a row tag, or the tag itself when negative.

AppearancePhase constructor `0x00869260` builds six objects at `+0x3D0`
onward.

| Row tag | Offset | Object | Window id | Form (`AppearancePhase..Win.form`) |
| ---: | ---: | --- | ---: | --- |
| 0 | `+0x3D0` | CommonListMenu | 0 | `Size` |
| 1 | `+0x3D4` | CommonListMenu | 1 | `Voice` |
| 2 | `+0x3D8` | CommonCollorPallet | 2 | `SkinColor` |
| 3 | `+0x3DC` | AppearancePhaseHair (`0x008684D0`) | - | sub menu |
| 4 | `+0x3E0` | AppearancePhaseFace (`0x00867E60`) | - | sub menu |
| 5 | `+0x3E4` | AppearancePhaseFeature (`0x00868190`) | - | sub menu |

Two routes open them.

- Tags 0, 1 and 2 restart the timeline group at `+0x1D8` (`0x0085E910..0x0085E91E`).
  The update `0x00867AA0` then shows the window at `+0x3D0 + 4 * tag`
  (`0x00867D16..0x00867D62`). The menu does not close.
- Tags 3, 4 and 5 close the menu (`0x008D5E70`) and send `MenuClose_Title`
  (`0x0085E931..0x0085E956`). Slot 8 (`0x00867D90`) shows the object at
  `+0x3D0 + 4 * tag` on `BootupMenu.MenuClose_Small_Slow_Completed`.
- A row tag 6 stores 7 and neither route acts on it.

The update does nothing for rows until the three windows 0 to 2 are loaded and
filled. It latches this in byte `+0x444` (`0x00867CD5..0x00867D0E`).

Window ids of the sub menus, from the constructor arguments:

| Sub menu | Child count | Child order (id and form stem) |
| --- | ---: | --- |
| Hair | 4 | 3 HairStyle, 6 HairVa, 4 HairColor, 5 HairMColor |
| Face | 8 | 8 FaceType, 9 FaceEyebro, 10 FaceEye, 11 FacePupil, 7 FacePColor, 12 FaceNose, 13 FaceMouth, 15 FaceCont |
| Feature | 3 | 17 FColor, 14 Feature, 17 FTColor |

### Draft lanes written by a window

The draft holds one dword per window id at `+0x30 + 4 * id`, ids 0 to 17
(`0x00862420` read, `0x00862440` write). `0x006AF160(B, pairs, count)` takes
`(window id, value)` pairs. It keeps the block in the list at B `+0x3C` and
queues command `0x20` with `0x94` bytes. The handler (`0x006B14A6`, then
`0x006AE910`) applies each pair through `0x006AA470`. That routine writes the
draft dword and the matching lane of the actor. So a preview writes the draft.
There is no staged copy. `0x006AC770(B, id)` returns a pending value from
that list for an id, else the draft dword.

### Single window rules

The classes are CommonListMenu (table `0x0104C514`) and CommonCollorPallet
(table `0x0104C4C4`). Their Button events bind as follows (`0x0086A510`).

| Events | Thunk | Slot |
| --- | --- | --- |
| Click | `0x0085EE90` | 15 (`+0x3C`), commit |
| GotAnchor, GotFocus, MouseMove | `0x0085EE70` | 14 (`+0x38`), preview |
| MouseLeave, AnchorVisibleChanged | `0x0085EEB0` | 16 (`+0x40`) |

`Button_CharaMake_WindowClose` carries tag -1. The `UILuaCommands.Cancel`
command also calls slot 15 with -1 (`0x0085E730`, `0x0085E680`).

Open (slot 6, `0x00867900` list, `0x0085E640` pallet). The Show helper
`0x006A4D60` calls slot 6 (`0x006A4D96`), and so does load completion with a
pending Show (`0x006A50B8`). The window stores the
current value at `+0x1C4` (original) and `+0x1C8` (last preview). The list
also makes one Button visible per list entry and calls input interface slot
`+0x38` on the Button whose value equals the current one (`0x0086799A..0x008679AB`).
INFERRED: that call anchors or focuses the Button. Byte `+0x3E1` is zero from
construction (`0x0085ED35`). Open sets it to 1 as its last write, after the
`+0x38` calls (`0x008679B9`).

Preview (slot 14, `0x00863A50` list, `0x00863920` pallet).

- It does nothing while byte `+0x1B8` is set (set by a commit or cancel) or
  byte `+0x3E1` is zero.
- A tag of -1 changes nothing on the pallet. The list only stores -1 at
  `+0x3F0`. The close Button is bound to the same events.
- When the tag differs from `+0x1C8`, it sends `(id, tag)`.
- Window 3 (HairStyle) sends two pairs, `(3, tag)` and `(6, v)`. v is 0, or
  the remembered variation when the tag equals the original.
- Window 1 (Voice) sends no pair. It plays the sample (`0x006AC310`) when the
  tag differs from `+0x3F0`, then stores the tag there. See
  [voice sample row choice](sound-effect-triggers.md#voice-sample-row-choice).

Commit with a row tag (slot 15, `0x00869080` list, `0x00867830` pallet).

- Window 1 sends `(1, tag)` and sets B `+0x3F00`. A later state of the
  command `0x20` handler tests that byte and calls `0x006AD410` when actor
  dword `+0xB28` is neither -1 nor 1 (`0x006AEB0B..0x006AEB25`).
- Window 6 (HairVa) stores the tag, or the original on cancel, as the
  remembered variation (`0x00869113..0x00869135`).
- Every other window sends nothing. The draft keeps the last preview value.
- The window writes the value label of its row. It then hides itself.
- Window 3 with a tag other than the original also resets the variation label
  and the remembered variation to 0.

Cancel (slot 15 with -1).

- It sends `(id, original)` and hides. Window 3 sends `(3, original)` and
  `(6, remembered variation)`.

Voice preview timing. At open, the list sets `+0x3F0` to -1 for window 1.
On the first open `+0x3E1` is still zero during the slot `+0x38` call, so a
preview raised inside that call returns early. UNKNOWN: whether the anchor
event is delivered inside the call or later, and so whether opening the window
plays the current sample. Slot 16 (`0x0085E760`) sets
`+0x3F0` to -1 again for window 1 only. So MouseLeave or
AnchorVisibleChanged makes the next preview of the same voice play again.

### Sub menu rules

Hair, Face and Feature share slot 6 base `0x00864920` and slot 15 base
`0x0085F1C0`. Each has its own slot 6 (`0x008686B0`, `0x00868120`,
`0x00868330`) that calls the base. Hair and Face slot 15 jump to the base.
Feature slot 15 (`0x00864390`) does extra work and then calls it. Hair slot 6
also loads the remembered variation (parent `+0x448`) from draft `+0x48`, the
lane of window 6 (`0x0086870E..0x0086871F`). n is the child count at `+0x52C`. The row Buttons are
`Button_MenuBig_N` with tag N-1.

- Open copies all 18 draft dwords to `+0x530`.
- A tag below n shows child window `tag`.
- Tag n queues command `0x21`, which calls `0x006AD410`. It restores nothing.
  This is Accept.
- Tag n+1 sends the 18 saved `(id, value)` pairs. This is Cancel. It undoes
  every child commit made since the sub menu opened.
- For tags n and n+1 the clicked row Button receives `MenuClose_Slow` and the
  other row Buttons receive `MenuClose_Fast`.
- Slot 8 (`0x0085F150`) returns to the main menu on `BootupMenu.Finished`.
- Feature slot 15 also sends camera request 4 for tag 1 when dword `+4` of
  the race record is 12 or 13, else request 3 (`0x006AAC60`). On Accept or
  Cancel it also sends close commands to its checkboxes and labels.

| Sub menu | Accept tag | Cancel tag |
| --- | ---: | ---: |
| Hair | 4 | 5 |
| Face | 8 | 9 |
| Feature | 3 | 4 |

### Main menu footer

AppearancePhase enter (`0x00863E20`) saves the 18 template values of the
chosen template at `+0x3FC` (`0x006ABFA0`, template index at draft `+0x7E`).
The update `0x00867AA0` handles the small rows.

| Tag | Caption row | Effect |
| ---: | ---: | --- |
| -1 | 100209 | Forward selector `0x11` (ClassType). The draft is kept. |
| -2 | 100208 (Previous) | Close type 1. Sends the 18 template values, so every Appearance edit is discarded. |
| -3 | 100274 (Exit) | Close type 2. |

### Characteristics checkboxes (window 16)

The Feature sub menu (AppearancePhaseFeature) holds five CheckBoxes at
`+0x57C..+0x58C`. Its slot 4 (`0x0086B540`) binds `CheckBox_APF_Feature1` to
`CheckBox_APF_Feature5` to them in that order (`0x0086B5E5..0x0086B716`). The
two handlers bound there, `0x00868450` and `0x00868490`, call `0x008644D0`
once the menu is open. `0x008644D0`
builds a 5 bit mask, `+0x57C` as bit 4 down to `+0x58C` as bit 0. It searches
the 32 dwords at `0x012D18A8` for the mask and sends `(16, index)`, or
`(16, 0)` on a miss. The draft therefore holds the table index and not the
mask. The table is:

`0 1 2 4 8 16 3 6 12 24 5 10 20 9 18 17 7 14 28 13 26 21 25 11 22 19 15 30 29 27 23 31`

Open (`0x00868330`) reads draft `+0x70` and checks the boxes from the same
table. A change is sent at once. The sub menu Cancel restores it with the
other lanes.

## Description panel

### Object

`0x006A9E70(head, body, banner)` passes its three arguments and a flag 1 to
`0x00884430` on the object at B `+0x608`. That object is
`Application::Main::Menu::Bootup::DescriptionLoader` (table `0x0105245C`,
constructed at `0x006B3312`). It loads `system/bootup/Description.form`.
`0x00884550` binds these.

| Field | Element |
| ---: | --- |
| `+0x1C0` | `Label_Menu_Exp` |
| `+0x1C4` | `TextBlock_Exp_Head` |
| `+0x1C8` | `TextBlock_Exp_Body` |
| `+0x1CC..+0x1D4` | `Label_LIMSA`, `Label_GRIDANIA`, `Label_ULDAH` (table `0x012D692C`) |

`0x00884430` stores head at `+0x1E0`, body at `+0x1E4` and banner at `+0x1E8`.
The texts are written as `@<id>` references (`0x006A4760`). Banner -1 means no
banner.

`0x006A9E90` hides it through `0x008844E0`. The Hide helper `0x006A4DB0`
calls form slot 7 (`0x006A4DCA`). The shared phase slot 7 `0x008D5CF0` calls
`0x006A9E90`. RacePhase, TemplatePhase, AppearancePhase, ClassTypePhase,
ClassIdPhase and BirthdayPhase use it directly. LocationPhase (`0x008600F0`),
NamePhase (`0x00860480`) and DecisionPhase (`0x0085FEB0`) call it from their
own slot 7. TribePhase slot 7 (`0x00863120`) jumps to a bare `ret`
(`0x006A9820`), so hiding TribePhase does not hide the panel. INFERRED: the
tribe text can stay up on TemplatePhase until that phase hides.

### Show, change and hide

The panel has a state at `+0x1DC` (0 text in, 1 shown, 2 text out, 3 idle,
initially 3) and a pending command at `+0x1D8` (1 show text, 2 remove text).
`0x00883EC0` runs them.

- A show while the panel is hidden shows the form and sends `MenuExpOpen`.
- An unchanged triple on a shown panel does nothing more.
- A changed triple issues command 2 and then command 1. In state 1 this sends
  `MenuExpTextOut` (and `MenuExpBannerOut` with a banner). After
  `Description.MenuExpTextOut_Completed` the new text is written with
  `MenuExpTextIn`. The banner test there reads the new banner value. In state 0 command 1 restarts `MenuExpTextIn` with the new
  text at once. In state 3 it starts at once.
- With a banner, the text-in path sets `VisualOpacity` of banner Labels to
  `0`, sets `StringData.Value0` of `Label_Menu_Exp` to the banner Label name
  and sends `MenuExpBannerIn`. In states 1 and 3 the Label of the selected
  index is left out of the opacity write.
- Hide sends `MenuExpClose` and resets banner to -1. The form is hidden on
  `Description.MenuExpClose_Completed` (`0x008843B0`), unless a new show has
  set `+0x1EC` again.

### Callers and rows

A scan finds these callers: the previews or picks of RacePhase, TribePhase,
ClassTypePhase, ClassIdPhase, LocationPhase and BirthdayPhase. TemplatePhase,
AppearancePhase, WorldSelection, NamePhase and DecisionPhase have none. Only
LocationPhase passes a banner (the row tag). All others pass -1. Rows are
`xtx/_text_ui` references.

| Caller | Table | Head | Body |
| --- | --- | --- | --- |
| Race (`0x008609A0`) | `0x012BE6A0`, stride `0xDC`, `+0xD0` and `+0xD4` | 100601..100605 | 101002..101006 |
| Tribe (`0x00863130`) | `0x012BEAF0`, stride `0x2C`, `+0x20` and `+0x24` | 100606..100620 | 101102..101116 |
| ClassType (`0x008656A0`, `0x00865860`, `0x0085FBB0`) | `0x012BE0D8`, stride `0x20`, `+0x10` and `+0x14` | 100701..100704 | 101201..101204 |
| ClassId (`0x0085F9B0`) | same records, `+0x18` and `+0x1C` | 100722..100739 | 101301..101318 |
| Location (`0x00860110`) | `0x012BEFBC`, stride `0x14`, `+4` and `+8` | 100621..100623 | 101501..101503 |
| Birthday month (`0x00864FE0`, `0x0085F520`, `0x00865060`, `0x008651B0`) | `0x012BF0E0`, stride 8, index 1..12 | 100838..100849 | 101401..101412 |

No direct call or stored pointer to `0x0085FBB0` was found, so its reach is
UNKNOWN. ClassTypePhase slots 20 and 21 are the other two.

The tribe lookup keys are `(race, tribe)` with 3, 4, 4, 2 and 2 tribes for
races 0 to 4. The ClassId head and body ids follow the record order of the
table, which is not ascending: for class row 0 they are 100723 and 101302.

## Open

- The meaning of command `0x21` and of `0x006AD410`. Its arm `0x006B14E7`
  calls `0x006AD410`. INFERRED from the builder's other use: it rebuilds the
  preview actor.
- What a main menu row 6 is.
- What camera requests 3 and 4 look like.
- Whether `0x0085FBB0` is reached.
- The description rows' text was not read.
