# Achievement reward parents, category lists and step lists

The client redirects title and item rewards from listed achievements to unlisted rows, builds its category lists
from constants and holds every step list in executable switches. The `achievement` sheet supplies none of these
relations. Column meanings are in `xivl-client-data:docs/achievement-sheet-columns.md`.

## Evidence and method

The executable is retail 1.23b `ffxivgame.exe`, 15,996,808 bytes, image base `0x00400000`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`. The sheet is
`xivl-client-data:csv/achievement.csv`, SHA-256
`3aecdc3005619b76c813318b12ba7e9b38588d0e3007811d43668a307a68243f`.

STATIC results come from evaluating file-backed instructions and lookup tables with Capstone 5.0.7, without running
the executable. The helpers take their arguments on the stack and return in `eax`. They use instructions beyond the
set that the evaluator of `tools/build_achievement_title_map.py` accepts, so that tool does not regenerate these
tables. MEASURED marks counts that compare the results with the sheet.

| Helper | Entry VA | Arguments | Result |
| --- | --- | --- | --- |
| Item parent | `0x007101E0` | ID | Row that holds the item, or 0 |
| Title parent | `0x0070F910` | ID | Row that holds the title, or 0 |
| Category item count | `0x0070DBB0` | category | Count |
| Category item | `0x0070DC60` | category, zero based position, branch value | ID |
| Step count | `0x007107F0` | ID | Count |
| Step text row | `0x00710490` | ID | UI text row |
| Step parameter | `0x00710BB0` | ID, zero based step, Grand Company value | Text parameter |

Their native callers are recorded in `xivl-client-structs:docs/achievement-target-native-contract.md` and
`xivl-client-structs:docs/trophy-group-native-contract.md`.

## Reward parents

STATIC: `0x0070F910` is nonzero for 105 sheet IDs. For 103 of them both the ID and its result carry the same column 3
title, and those pairs are in [the title map](../../config/achievement_title_map.json). The other two are 905, whose
result 997 holds title 700, and 914, whose result 998 holds title 701.

STATIC: `0x007101E0` is nonzero for these 33 IDs. Each arrow runs from a listed ID to its item row.

| Item pairs |
| --- |
| 107 -> 199, 238 -> 394, 606 -> 691, 612 -> 692, 618 -> 693, 624 -> 694 |
| 630 -> 695, 636 -> 696, 642 -> 697, 648 -> 698, 719 -> 897, 756 -> 898 |
| 793 -> 899, 909 -> 999, 1009 -> 1195, 1020 -> 1196, 1027 -> 1197, 1031 -> 1198 |
| 1038 -> 1199, 1106 -> 1156, 1507 -> 1672, 1511 -> 1674, 1515 -> 1676, 1519 -> 1678 |
| 1523 -> 1680, 1527 -> 1682, 1531 -> 1684, 1535 -> 1686, 1539 -> 1688, 1543 -> 1690 |
| 1547 -> 1692, 1551 -> 1694, 1560 -> 1698 |

MEASURED: 24 pairs have the same nonzero column 5 item on both rows. Seven pairs have 0 on both rows: 1020, 1027,
1031, 1038, 1519, 1523 and 1527. Rows 719 and 756 have 0 while their item rows hold 7010017 and 7020016. All 105
title results have column 0 equal to 3, all 33 item results have 2 and all input IDs have 1.

## Category lists

STATIC: the lists of the categories 100, 200, 400, 500, 600, 700, 900, 1000, 1200, 1300, 1400 and 1500 have 18, 95,
12, 11, 48, 111, 14, 174, 25, 10, 6 and 31 positions, 555 in all. The branch value changes the IDs only for 1000 and
1500. Branch values 1, 2 and 3 give different lists, and 0 gives the same list as 3. `_getAchievementItemId`
supplies the initial town for 1000 and the Grand Company byte for 1500, as
`xivl-client-structs:docs/achievement-target-native-contract.md` records.

MEASURED: the union over all categories and branch values is 591 IDs. It is every row with column 0 equal to 1 other
than 1107, 1108, 1109, 1110 and 1221. Each listed ID has that category as its parent in
[the initializer rule](../../config/achievement_initializer_rule.json).

## Step lists

STATIC: 82 IDs have a step list, 548 steps in all. A step is drawn from a UI text row and one parameter. The third
value of `_getAchievementRateList` is the constant 1. Step `n` is marked done by bit `n - 1` of the cached mask, as in
`xivl-client-structs:docs/achievement-rate-consumer.md`. That record also covers the overall completion bit, which
marks every step done except on IDs 1010, 1011 and 1012.

STATIC: the text rows of `xtx__text_ui.csv` read the parameter as follows.

| Text row | Parameter | Sheet reference in the English field |
| ---: | --- | --- |
| 12015 | Achievement ID | `xtx/achievement` column 8 |
| 5001 | Quest ID | `xtx/quest` column 2 |
| 12017 | Display name ID | `xtx/displayName` column 1 |
| 211 | Aetheryte ID | `xtx/placeName` at column 0 of `aetheryte` |
| 3202 | Item ID | `itemData` and `xtx/itemName`, with the third value as the quality argument |
| 10051 | Raid dungeon ID | `xtx/raidDungeon` column 26 |

MEASURED: every parameter below exists as a row ID in the sheet that it indexes. Every 12015 parameter is a
row with column 0 equal to 1. That a step names a requirement of the achievement is INFERRED.

A range such as `601-605` is consecutive IDs in step order.

| Achievement IDs | Text row | Steps | Parameters in step order |
| --- | ---: | ---: | --- |
| 108 | 12017 | 7 | 3102720, 3104214, 3102012, 3101612, 3104323, 3107616, 3100801 |
| 109 | 12017 | 7 | 3102611, 3105915, 3100512, 3100311, 3101511, 3110312, 3100612 |
| 110 | 12017 | 7 | 3102311, 3100913, 3105515, 3106312, 3103009, 3101415, 3100117 |
| 111 | 12017 | 3 | 3100717, 3106209, 3106019 |
| 112 | 12017 | 1 | 3101710 |
| 113 | 12017 | 3 | 3107618, 3104513, 3103203 |
| 114 | 12017 | 3 | 3106433, 3106557, 3106628 |
| 226 | 12015 | 5 | 205, 210, 215, 220, 225 |
| 237 | 12015 | 2 | 231, 236 |
| 238 | 12015 | 2 | 226, 237 |
| 279 | 12015 | 8 | 243, 248, 253, 258, 263, 268, 273, 278 |
| 295 | 12015 | 3 | 284, 289, 294 |
| 511 | 3202 | 8 | 4030602, 4100810, 4020402, 4040502, 4080502, 4070402, 5030402, 5020402 |
| 606 | 12015 | 5 | 601-605 |
| 612 | 12015 | 5 | 607-611 |
| 618 | 12015 | 5 | 613-617 |
| 624 | 12015 | 5 | 619-623 |
| 630 | 12015 | 5 | 625-629 |
| 636 | 12015 | 5 | 631-635 |
| 642 | 12015 | 5 | 637-641 |
| 648 | 12015 | 5 | 643-647 |
| 706 | 12015 | 5 | 701-705 |
| 712 | 12015 | 5 | 707-711 |
| 718 | 12015 | 5 | 713-717 |
| 719 | 12015 | 3 | 706, 712, 718 |
| 725 | 12015 | 5 | 720-724 |
| 731 | 12015 | 5 | 726-730 |
| 737 | 12015 | 5 | 732-736 |
| 743 | 12015 | 5 | 738-742 |
| 749 | 12015 | 5 | 744-748 |
| 755 | 12015 | 5 | 750-754 |
| 756 | 12015 | 3 | 743, 749, 755 |
| 762 | 12015 | 5 | 757-761 |
| 768 | 12015 | 5 | 763-767 |
| 774 | 12015 | 5 | 769-773 |
| 780 | 12015 | 5 | 775-779 |
| 786 | 12015 | 5 | 781-785 |
| 792 | 12015 | 5 | 787-791 |
| 793 | 12015 | 3 | 780, 786, 792 |
| 799 | 12015 | 5 | 794-798 |
| 805 | 12015 | 5 | 800-804 |
| 811 | 12015 | 5 | 806-810 |
| 1005 | 5001 | 5 | 110082, 110102, 110162, 110062, 110182 |
| 1006 | 5001 | 2 | 110242, 110262 |
| 1007 | 5001 | 7 | 110302, 110322, 110362, 110382, 110402, 110422, 110442 |
| 1008 | 5001 | 3 | 110462, 110482, 110502 |
| 1009 | 12015 | 4 | 1005-1008 |
| 1010 | 5001 | 21 | 110633, 110634, 110636, 110638-110644, 110646, 110648, 110653, 110744-110746, 110771-110774, 110810 |
| 1011 | 5001 | 22 | 110654-110656, 110658-110660, 110662-110669, 110674, 110735-110737, 110762-110765 |
| 1012 | 5001 | 25 | 110675-110677, 110679-110687, 110690, 110695, 110726-110728, 110753-110756, 110811-110814 |
| 1013 | 12015 | 3 | 1010-1012 |
| 1039, 1065 | 211 | 21 | 1280002, 1280007, 1280003-1280005, 1280020, 1280006, 1280062, 1280067, 1280063, 1280064, 1280073, 1280082, 1280066, 1280032, 1280052, 1280033, 1280039, 1280034, 1280042, 1280036 |
| 1047 | 12015 | 7 | 1040-1046 |
| 1055 | 12015 | 7 | 1048-1054 |
| 1063 | 12015 | 7 | 1056-1062 |
| 1064 | 12015 | 3 | 1047, 1055, 1063 |
| 1073 | 12015 | 7 | 1066-1072 |
| 1081 | 12015 | 7 | 1074-1080 |
| 1089 | 12015 | 7 | 1082-1088 |
| 1090 | 12015 | 3 | 1073, 1081, 1089 |
| 1097 | 12015 | 3 | 1092, 1094, 1096 |
| 1098 | 5001 | 6 | 111281-111286 |
| 1099 | 5001 | 6 | 111221-111226 |
| 1100 | 5001 | 6 | 111201-111206 |
| 1101 | 5001 | 6 | 111321-111326 |
| 1102 | 5001 | 6 | 111301-111306 |
| 1103 | 5001 | 6 | 111241-111246 |
| 1104 | 5001 | 6 | 111261-111266 |
| 1105 | 12015 | 7 | 1098-1104 |
| 1206 | 12015 | 4 | 1202-1205 |
| 1210 | 12015 | 3 | 1207-1209 |
| 1217 | 12015 | 5 | 1212-1216 |
| 1225 | 12015 | 6 | 1218-1220, 1222-1224 |
| 1401 | 211 | 19 | 1280001, 1280002, 1280007-1280009, 1280003, 1280010, 1280004, 1280011, 1280018, 1280005, 1280012-1280014, 1280020, 1280006, 1280015-1280017 |
| 1402 | 211 | 23 | 1280061, 1280062, 1280067-1280069, 1280083, 1280063, 1280070-1280072, 1280064, 1280073, 1280082, 1280074, 1280075, 1280065, 1280076-1280078, 1280066, 1280079-1280081 |
| 1403 | 211 | 22 | 1280031, 1280032, 1280037, 1280038, 1280052, 1280033, 1280039-1280041, 1280034, 1280042-1280044, 1280054, 1280035, 1280045-1280047, 1280036, 1280048-1280050 |
| 1404 | 211 | 19 | 1280092, 1280097-1280099, 1280093, 1280100-1280102, 1280094, 1280103, 1280104, 1280095, 1280105-1280107, 1280096, 1280108-1280110 |
| 1405 | 211 | 4 | 1280121, 1280124, 1280122, 1280123 |
| 1406 | 12015 | 5 | 1401-1405 |
| 2082 | 10051 | 3 | 8-10 |
| 1565 | 3202 | 3 | Grand Company value 1: 2001017-2001019. Value 2: 2001020-2001022. Values 0 and 3: 2001023-2001025. |

Row 1565 is the only step list that depends on the Grand Company value.

## Not established

- Server rules for advancing a step, for setting a mask bit and for granting the reward of a parent row.
- Whether the parent row's completion bit is set when the listed row is earned.
- Whether retail awards followed the client step lists.
- Readers of the item, title and step helpers through indirect calls.
