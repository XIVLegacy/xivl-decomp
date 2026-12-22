# Character creation field values

This page records which creation step fills each `CharaMakeData` field and
which values the menus can put there. It states value domains, not a packet
layout. Name text is on [name entry](../input/character-name-entry.md).

Executable: retail FINAL FANTASY XIV 1.23b `ffxivgame.exe`, build
`2012.09.19.0001`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. All addresses are VA. The tool is the `ghidra` CLI driving
Ghidra `12.1.4`. Sheet values come from the `2012.09.19.0001` extraction with
the hashes in `xivl-client-data:manifests/tables.json`. Everything here is
static.

## Working record

STATIC. The phases write a working record, reached as `[0x006AA1E0()+0xC]`.
The accept path `0x00865980` of `DecisionPhase` calls `0x00861210` at
`0x00865A71`, which copies record fields into `CharaMakeData` through one
setter per id (`0x005A2AE0..0x005A2F60`). Field names and types are in the
[GAM registry](../../include/net/gam_registry.h).

The registry also lists `initialBonusItem` (id 124). `0x00861210` does not set
it.

## Fields chosen by a menu step

| Field | Id | Record | Writer | Values |
| --- | ---: | ---: | --- | --- |
| `tribe` | 100 | `+0x2C` | `TribePhase` `0x008672C0` | 1 to 15 |
| `initialMainSkill` | 122 | `+0x78` | `ClassIdPhase` `0x008654A0` | class table below |
| `guardian` | 119 | `+0x7A` | `BirthdayPhase` `0x00864FE0` | 1 to 12 |
| `birthdayMonth` | 120 | `+0x7B` | `BirthdayPhase` `0x00864E60` | 1 to 12 |
| `birthdayDay` | 121 | `+0x7C` | `BirthdayPhase` `0x00864F20` | 1 to 32 |
| `initialTown` | 125 | `+0x7D` | `LocationPhase` `0x00865C60` | 1 to 3 |

### Tribe

STATIC. The stored value is the key at `+0x04` of the tribe record at
`0x012BEAF0`. No field stores sex or race separately. The race step only
selects which tribe keys the tribe step offers, listed under
[tribe row captions](../input/sqwt-creation-menu-pointer.md#standard-tribephase-row-captions).
Sex per key is in `xivl-client-data:docs/tribe-row-domains.md`.

### Class

STATIC. `0x006A9700(category, index)` reads 18 records of `0x20` bytes at
`0x012BE0D8`. `0x008654A0` stores the byte at record `+0x04`.

| Category | Caption row | Class ids in button order |
| ---: | ---: | --- |
| 0 | 100701 | 3, 4, 2, 7, 8 |
| 1 | 100702 | 22, 23 |
| 2 | 100703 | 41, 40, 39 |
| 3 | 100704 | 29, 30, 31, 32, 33, 34, 35, 36 |

The category captions in `xtx/_text_ui` read Disciples of War, Magic, the Land
and the Hand. No tribe or town input enters this lookup.

### Nameday and guardian

STATIC. Three pallets are built from the descriptors at `0x012D1938` for
`BirthdayPhaseMonthWin.form`, `BirthdayPhaseDayWin.form` and
`BirthdayPhaseGuardianWin.form`. Their second words read 12, 32 and 12. The
pick handler `0x008651B0` stores the pick index plus 1.

STATIC. A month pick also stores the same number as the guardian, until a
guardian has been picked from its own pallet (`0x008651B0`).

STATIC. The month does not change the day range in that handler.

STATIC. The forward check `0x00864CF0` requires month, day and guardian to be
nonzero. A zero month or day shows row 100270 and a zero guardian row 100271.
Guardian `g` uses caption row `100837 + g`, from Halone (1) to Althyk (12).

### Town

STATIC. `0x00865C60` stores the key of the town record at `0x012BEFBC`. Keys
1, 2 and 3 carry the captions Limsa Lominsa, Gridania and Ul'dah
([town records](character-select-status-block.md#static-tables)).

## Appearance fields

STATIC. `TemplatePhase` pick `0x00867040` copies 18 cells of the previewed
`boot_charaLook` row into record `+0x30 + 4 * w` for window numbers `w` from 0
to 17. The cell index for `w` is the second dword of the
[appearance window table](character-select-status-block.md#appearance-window-table)
entry. `0x008641A0` reads the current value of window `w` from the same
offset. Each tribe offers four templates, from the first four pairs of its
`boot_charaTemp` row
([tribe preview look source](character-select-status-block.md#tribe-preview-look-source)).

The window to sheet cell pairs are in
`xivl-client-data:docs/character-creation-sheet-shapes.md`, "Window table
join". The table below joins them to the field names through the record
offsets. `Parts` is the `boot_charaParts` cell that lists the window's values
for the tribe.

| Field | Id | `w` | Look cell | Parts | Values listed for a tribe |
| --- | ---: | ---: | ---: | ---: | --- |
| `size` | 101 | 0 | 1 | 9 | 0 to 4 |
| `voice` | 118 | 1 | 18 | 10 | three numbers from 1 to 18 |
| `skintone` | 116 | 2 | 16 | 0 | 1 to 16, or 51 to 66 |
| `hair` | 102 | 3 | 2 | 1 | 1 to 4, 1 to 8 or 1 to 9 |
| `haircolor` | 115 | 4 | 15 | 3 | 1 to 32, or 51 to 82 |
| `hairOption1` | 103 | 5 | 3 | 8 | 0 to 31 |
| `hairOption2` | 104 | 6 | 4 | 2 | an index, see below |
| `eyes` | 117 | 7 | 17 | 4 | 1 to 16, or 51 to 66 |
| `face` | 105 | 8 | 5 | 5 | four numbers from 1 to 8 |
| `faceBrow` | 108 | 9 | 8 | 13 | 0 to 3, 0 to 4 or 0 to 5 |
| `faceEye` | 110 | 10 | 10 | 12 | 0 to 4, or 0 to 6 |
| `faceIris` | 109 | 11 | 9 | 11 | 0 or 1 |
| `faceNose` | 111 | 12 | 11 | 14 | 0 to 4, or 0 to 6 |
| `faceMouth` | 113 | 13 | 13 | 15 | 0 to 3 |
| `faceJaw` | 114 | 14 | 14 | 17 | 0 only, or 0 to 3 |
| `faceCheek` | 112 | 15 | 12 | 16 | 0 to 2, or 0 to 3 |
| `faceOption1` | 106 | 16 | 6 | 21 | from the template, see below |
| `faceOption2` | 107 | 17 | 7 | 22 | index 0 to 3 |

Where a row gives alternatives, the list depends on the tribe. The sheet is
keyed by tribe 1 to 15, so read the tribe's own row to validate a value.

STATIC. For `hairOption2` the window offers indices below a count. The count
comes from the `boot_charaParts` cell 2 entry at the position of the chosen
hair style (`0x00863CF0`). A `/` entry counts as its last number plus 1, and
the entry `0` as a count of 0.

INFERRED. With a count of 0 the only value is the template's 0.

STATIC. Window 16 has no form. Its field takes the template's look cell 6,
which holds 0 to 9, 11, 12, 18 and 22 across the 60 `boot_charaLook` rows. The
`Window table join` text of the client data page states a range of 0 to 12 for
this cell, which the extraction above does not match.

INFERRED. A client that creates from a template and window picks alone sends
appearance values inside these lists, provided a window pick stores the value
that `0x00864120` puts on its Button. That write was not traced.

## Values that do not come from a menu pick

STATIC. None of the pick handlers above writes record `+0x79`
(`initialEquipSet`, id 123).

STATIC. `0x00861740` fills offsets `+0x24..+0x80` of its own object from group
0 of the getter `0x00443E40`, without range tests. The offsets for the fields
above, and `+0x79`, match the working record. Its callers are `0x00866B40` and
`0x00866D30`. The latter walks eight object slots.

INFERRED. This is the load of a saved creation. Values loaded this way are not
bound to the lists above by this loader.

## Not established

- The initial values of the record, including `initialEquipSet` and
  `initialBonusItem`.
- The write of a single appearance window pick into the record. Its window
  numbering is taken from the template copy and the read path.
- How a loaded saved creation reaches the working record, and whether a later
  step range checks it.
- The number of Buttons in the three birthday forms. The counts above are the
  descriptor words.
- What the lobby accepts, and the meaning of each appearance value.
