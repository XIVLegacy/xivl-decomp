# Name plate element selection

The native name plate decides every tick which of its elements to show. The
choice of user switches comes from the actor's map marker number, which the
depiction judge script sets. The HP bar, level label and enmity label read
actor work values. This page records that selection and the party sign values
that reach plate icon slot 4.

[Layout and attachment](nameplate-layout-and-attachment.md) owns position,
hover size and offset. [Player nameplate icons](player-nameplate-icons.md)
owns the icon choices. Name colour is on
[friend and enemy classification](actor-friend-enemy-classification.md#name-color-is-a-separate-selector).

## Input and method

| Item | Identity |
|---|---|
| Executable | `ffxivgame.exe`, 1.23b `2012.09.19.0001`, 15996808 bytes, SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base `0x00400000` |
| Native method | Capstone x86-32 over section-mapped file bytes, with zword decompilation as a lead |
| Script method | `xivl-client-scripts:tools/retail_script.py` with its pinned unluac JAR over the installed resources |

| Script resource under `client/script/` | Logical script |
|---|---|
| `0p635/65u17q1vw0p635.le.lpb` | `judge/depictionjudge` |
| `729s9/729s989r57y9rr_u9s9x5q5s.le.lpb`, 14673 bytes, SHA-256 `e60a1ad866e4275e2f4e2e536697ac78a4926161820ade6ac07d939c6cf446bc` | `chara/charabaseclass_parameter` |
| `n1635q/65rzqvun1635q_7vww57qvs.le.lpb` | `widget/desktopwidget_connector` |

The identities of the first and third resources are in the cited
`xivl-client-scripts` pages and manifests. `NamePlate+0x04` is the owning
CharaElement, written `A` below. STATIC means read from instructions or data
at the cited addresses. INFERRED marks a reading of those observations.

## Category from the map marker number

STATIC. The selector `0x006A2E90` reads the low 6 bits of `A+0x270` through
`0x00585300`. That is the
[map marker number](chara-turn-and-field-consumers.md#map-marker) that
`_setMapMarker` writes. A nonzero number that differs from `NamePlate+0x08` is
stored there, and the cached element modes and icon caches are cleared. The
number 0 is not stored, so the plate keeps its previous category. The byte
table at `0x006A32B4` and the jump table at `0x006A32A0` select the arm. For
the local player actor (`0x005852C0`) the arm for number 0 is used whatever the
stored number is. The constructor stores -1 and the element's marker field
starts at `0x3F`. Both compare unsigned above 9.

Each arm reads two or more records of the game config store. The names and
defaults come from
[the user config store](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/user-config-store-contract.md).
All of the name and HP records default to 1.

| Stored number | Name switch (group 6) | HP switch (group 6) | Getters |
|---|---|---|---|
| Local player | key 4 `name_plate_player_name` | key 5 `name_plate_player_hp` | `0x004B5240`, `0x004B5260` |
| 1 | key 6 `name_plate_party_name` | key 7 `name_plate_party_hp` | `0x004B5280`, `0x004B52A0` |
| 2 | key 8 `name_plate_other_name` | key 9 `name_plate_other_hp` | `0x004B52C0`, `0x004B52E0` |
| 3 to 9 | key 11 `name_plate_enemy_name` | key 12 `name_plate_enemy_hp` | `0x004B5340`, `0x004B5360` |
| 10 and above, or -1 | key 10 `name_plate_npc_name` | key 15 `name_plate_npc_hp` | `0x004B5300`, `0x004B5320` |

### Numbers the judge assigns

The script arms are those of `DepictionJudge.judgeNameplate`. The monster and
NPC arms are owned by
[monster map marker selection](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/monster-map-marker-selection.md)
and
[NPC map marker selection](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/npc-map-marker-selection.md).

| Actor | Number | Switch group |
|---|---:|---|
| Player or non-player in the local player's party | 1 | party |
| Other player | 2 | other |
| Battle non-player in the content group (kind 30001 or 30006) | 3 | enemy |
| Ordinary monster | 4, 5, 7, 8 or 9 | enemy |
| Retainer | 4 or 6 | enemy |
| Talkable NPC with the `NpcBaseClass` default type | 6 | enemy |
| Mining point 1200057 ([table](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/gathering-marker-fishing-ui.md)) | 12 | npc |
| Dead non-player, hidden marker, plain actor | `nil`, stored as 0 | unchanged |

The same table maps mining points 1200053 and 1200055 to 10 and 11, but their
visibility method returns false, so the talkable arm passes `nil`.

INFERRED from the two tables. The NPC switches govern only actors that never
received a nonzero number, or one of 10 and above. A talkable NPC with the
default marker follows the enemy switches. An enemy that dies keeps the enemy
group, because its `nil` marker does not replace the stored number.

## Elements and their gates

STATIC. The constructor `0x006A3C00` binds the controls by name. A mode of 3
requests Visible, 2 Collapsed and 1 Hidden.

| Offset | Control | Shown when |
|---|---|---|
| `+0x10`, `+0x14` | `TextBlock_PrimaryLabel`, `TextBlock_SecondaryLabel` | Name switch on |
| `+0x20`, `+0x24`, `+0x28`, `+0x2C` | Icon slots 1 to 4 | Stored icon ID above 0, with the gates below |
| `+0xC8` | `ProgressBar_HP` | HP switch on and the HP reader returns 0 or more |
| `+0xDC` | `TextBlock_LebelText` | Enemy group, level reader not -1, `enemy_rank` on |
| `+0xE8` | `Label_HateSignal` | Enemy group and `hate_info` on |
| `+0x60`, `+0x64` | `Label_AutoAttack`, `IconControl_AutoAttack` | [Auto attack](#auto-attack-icon) |
| `+0x198` | `Grid_NamePlate` | Suppression byte zero, else Hidden |

`enemy_rank`, `active_icon` and `hate_info` are group 2 keys 15, 16 and 22,
read by `0x004B5100`, `0x004B5120` and `0x004B5170`.

Outside the enemy group, the name switch off also collapses icon slots 1 to 3.
In the enemy group it collapses only the two text blocks, and `active_icon`
off collapses icon slot 2, the slot of the aggro icons 517 and 518. No arm
gates icon slot 4. The level label and the enmity label are collapsed outside
the enemy group.

### Suppression byte

STATIC. `Grid_NamePlate` follows byte `NamePlate+0x190`, tested for zero by
vtable slot 8 (`0x006A29F0`). Bit 1 is the inverse of
`_setNameplateVisible`. Bit 2 is written by CharaElement virtual slot 6
(`0x0058DF90`). It calls `0x004B4EB0`, which reads group 2 key 6 `name_plate`,
forces its own flag argument to false when the key is off, and passes the flag
to NamePlate slot 19 (`0x006A2A60`) at `0x0058E082..0x0058E094`. A false flag
sets the bit. The same function then calls the plate tick at `0x0058E09E`.
Slots 14 (`0x006A2A00`) and 21 (`0x006A2A90`) write bits 0 and 3. A scan of
`.text` for the displacement `0xBA0` found no call to either slot through a
`CharaElement+0xBA0` address. A call through a stored NamePlate pointer is not
covered by that scan.

The box used for click picking and the model visibility are separate. See
[pick eligibility](../net/target-cycle-and-pick.md#nameplate-pick-eligibility-and-rectangle-reports)
and [actor visibility](actor-visibility.md). No distance test exists in the
NamePlate methods, as the
[layout page](nameplate-layout-and-attachment.md#what-the-nameplate-class-does-not-test)
records.

## Data the tick reads

The tick `0x006A3560` reads three virtuals of the actor's script control
through `0x00588B10`, `0x00588B20` and `0x00588B30`. These call slots `+0xAC`,
`+0xB0` and `+0xB4` of a holder object. The `LuaActorImpl` vtable
`0x00FDFB2C` forwards those slots to script control slots `+0x54`, `+0x58` and
`+0x5C` (`0x00759C90`, `0x00759CB0`, `0x00759CD0`).

| Read | CharaBase, PlayerBase, MyPlayer | NpcBase |
|---|---|---|
| HP | `0x006DC1B0` | `0x006DE510` |
| Maximum HP | `0x006DC270` | `0x006DC270` |
| Level | `0x0053C440`, always -1 | `0x006F8470` |

All readers except the constant one first test work key `0x0BBE` element 2,
Lua `charaWork.property[3]`, and return -1 when it is false.

### HP bar

STATIC. The HP reader returns work ID 1010 (`parameterSave.hp`) and the maximum
reader work ID 1011 (`parameterSave.hpMax`), per the
[work binder IDs](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/work-binder-native-contract.md).
The NpcBase HP reader first reads work ID 2002 (`battleSave.potencial`) as a
float and returns -1 when the value is strictly between the doubles
`-2.0099999` and `-1.99` (`0x00FD5668`, `0x00FD5660`). Potential -2 is
notorious rank 12, so such a monster has no HP bar.

A negative HP writes nothing and caches -100 at `+0xCC` and `+0xD0`. When the
maximum differs from the cache, the tick sets `Maximum` to the maximum HP
(`0x00967500`) and `Value` to the HP (`0x00966C00`). When the maximum or the HP
changed it also writes the decimal HP to `FloatData.Value0` (`0x00912850`).
`_setNameplateGauge` is not used by the shipped scripts
([client architecture](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/client-architecture.md)).

### Level label

STATIC. Of the readers above, only the NpcBase one returns a level. After the property test:

1. Return -2 when `potencial` is below 0.01 (`0x00FB7DEC`).
2. Call the script method `getBattalion`. Return -1 unless it yields exactly
   one value and that value is not 1.
3. Return work ID 1012 (`parameterSave.state_mainSkillLevel`).

The tick writes `??` (`0x00FCF750`) for -2 and the decimal value for 0 and
above. INFERRED. A notorious monster, whose potential is -1 to -4, shows `??`
wherever the label is shown. Player plates show no level.

### Enmity label

STATIC. The tick reads the packed NpcBase enmity value through `0x00588B40`
and passes it to the helper at `NamePlate+0xA8` (`0x0054B8E0`) with the config
store pointer as the option. The option is nonzero, so `hate_info` off forces
level 0 on the plate. The target bar passes 0 and is not gated. Levels and the
s2c `0x0195` source are on
[target-bar enmity](../resource/target-bar-enmity.md#npc-fields-and-level-selection).

### Auto attack icon

STATIC. `0x006A381A..0x006A38B7` shows the label and icon on the plate of one
actor when all of these hold.

| Condition | Read |
|---|---|
| The actor is the first target cursor's actor, and is not the local player | `0x004D86F0`, `0x00562B70` |
| The local player's [state dword](main-state-native-reads.md) `+0xF0` is 2 | `0x00585260` |
| The cursor's first target element yields a key other than `0xC0000000` | `0x00567870` |
| That actor's maximum HP is above 0 | `0x005678D0` |
| Work ID 1001 (`parameterSave.state_mainSkill`) of the local player is 1 to 28 | `0x004D8700` |
| The plate's level reader is not -1 | `0x00585380` |
| `name_plate_enemy_name` is on | `0x004B5340` |

## Party signs

STATIC. `DesktopWidget.executePlayerPartyTarget` sends command
12011 for both sign kinds, as
[the command tuples](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/linkshell-party-command-contracts.md)
record. `/marking` calls it with mode 2 on the current or named target.
`executePlayerSignal`, also reached by a chat token `<sign0>` to `<sign7>`,
calls it with mode 1 on the local player. A sign number from 1 to 8 is mapped
before it is sent, and no number sends 0.

| Sign number | Signal value, mode 1 | Marking value, mode 2 |
|---:|---:|---:|
| 1, 2, 3 | 1, 2, 3 | 100, 101, 102 |
| 4, 5, 6, 7 | 5, 6, 7, 8 | 104, 105, 106, 107 |
| 8 | 8 | 107 |

The comparison is in the bytecode (`3 < id` and `id < 8`), so 7 and 8 send the
same value.

The plate reads the signs from
`charaWork.parameterTemp.targetInformation` of the judged actor. The getters
take three decimal fields.

| Field | Getter | Plate icon in slot 4 | Gate |
|---|---|---|---|
| `v % 1000` | `getTargetInformationNumbering` | none found in the judge | |
| `floor(v / 1000) % 1000` | `getTargetInformationOpenThinking` (signal) | `304 + value - 1` | Battle actor in the local player's party |
| `floor(v / 1000000) % 1000` | `getTargetInformationPartyTarget` (marking) | `296 + value - 100` | Battle actor, no signal, member of the current content group of kind 30001 |

The `charaWork` sync tag `stateForAll`, declared with the number 1.5, lists
`state_mainSkill`, `state_mainSkillLevel` and `targetInformation`. The tag
`stateAtQuicklyForAll`, declared with 0.3, lists `hp`, `hpMax`, `mp`, `mpMax`
and `tp`. The icon images 296 to 311 were not
inspected. Each failed gate in the signal and marking arms sets slot 4 to 0.

## Targetability

The target predicate is owned by
[target cycle and click pick](../net/target-cycle-and-pick.md#candidate-tests).
It tests the drawn state, range, a native gate and
`DesktopWidget._onCheckTargetable`. Past its count check, the native gate
`0x006FE778..0x006FE795` rejects a candidate that has a key other than `0xC0000000` and either no script
control or a control byte `+0x5C` of 0.
That is the same byte that
[holds back a pending NPC marker](chara-turn-and-field-consumers.md#map-marker).
No name plate field takes part in the predicate. The plate rectangle only adds
a second click area.

## Server implications

These are INFERRED requirements from the client reads above.

- Set `charaWork.property[2]` (zero-based) and send `hp` and `hpMax` for any
  actor that should have a plate HP bar. Without the property the bar is
  collapsed.
- For an NPC level label, also send a `potencial` of 0.01 or more and
  `state_mainSkillLevel`. A smaller value shows `??`, and a value never sent
  is expected to read as 0. The label also needs the enemy switch group,
  `enemy_rank` on and a battalion other than 1.
- Send `potencial` -2 only for a rank 12 monster. It removes the HP bar.
- Send s2c `0x0195` for the plate and target bar enmity indicators. The plate
  label shows only in the enemy switch group.
- Handle command 12011 by writing the received value into the matching decimal
  field of `targetInformation` on the target actor (mode 1 is the thousands
  field, mode 2 the millions field), and clear that field for 0. Publish it to
  every viewer. A signal is drawn only for a member of the viewer's party. A
  marking is drawn only while the marked actor is a member of the viewer's kind
  30001 content group.

## Open

- The retail server policy for `targetInformation`, including how a repeated
  sign number is moved between actors.
- Writers of suppression byte bits 0 and 3.
- The consumer of the numbering field.
- Which `NpcBaseClass` subclasses override the default marker type 6, and so
  which talkable NPCs follow the NPC switches.
- No client was run, so the on-screen result of each mode is not observed.

## Reproduction

Disassemble `0x006A2E90..0x006A32BE` and `0x006A3560..0x006A3A60`, read the
tables at `0x006A32A0` and `0x006A32B4` and the getters from
`0x004B5100` to `0x004B5380`. Disassemble the auto attack helpers
`0x00562B70`, `0x00567870`, `0x005678D0` and `0x004D8700`. Read the cells `+0x54` to `+0x5C` of the script
control vtables `0x00FD5CAC`, `0x00FD5E04`, `0x00FD785C` and `0x00FD647C`, then the
readers they name. Decode the three resources and read `judgeNameplate`, the
`getTargetInformation` getters and `executePlayerPartyTarget`. Do not publish
decoded scripts or instruction listings.
