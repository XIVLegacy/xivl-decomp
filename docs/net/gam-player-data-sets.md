# GAM Player, PlayerPlayer and ZoneInitData data sets

`Application::Network::GameAttributeManager::Data` holds six parameter sets.
This page covers `Player`, `PlayerPlayer` and `ZoneInitData`: the metadata
provider of each set, the id to name pairing the provider returns, the object
layout, the serialized form, and which code constructs or reads each set.

`ZoneInitData` is built and encoded by the two lobby login senders. `Player`
and `PlayerPlayer` are compiled into the image, but no function outside their
own vtables constructs, encodes or decodes them.

The `ClientSelectDataN` set and its decoder are on
[lobby character appearance string](lobby-character-appearance-string.md). The
two senders that carry `ZoneInitData` and the fields around it are on
[resolved payload fields](resolved-payload-fields.md). The RTTI inventory of
the six sets is in [wire protocol](wire-protocol.md) and
[`ffxivgame.gam_types_rtti.json`](../../config/ffxivgame.gam_types_rtti.json).

## Input and method

The input is retail `ffxivgame.exe` 1.23b `2012.09.19.0001`, `15996808`
bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs. No client ran.

- `llvm-objdump -d` supplied the disassembly.
- `python3` with the capstone bindings read file bytes through the PE section
  table: vtable words, jump tables, strings, and constructor chains.
- Class names for vtable VAs come from
  [`ffxivgame.rtti.json`](../../config/ffxivgame.rtti.json) and
  [`ffxivgame.vtable_slots.jsonl`](../../config/ffxivgame.vtable_slots.jsonl).
- A cross reference set on this page is a byte scan of the whole file for the
  four-byte VA, plus a scan of `.text` for every `E8` and `E9` rel32 whose
  target is the function. Such a scan finds direct calls, tail jumps, vtable
  words and immediates. It does not find a computed address.
- A function start is the first byte after `CC` padding on a 16-byte boundary.
- The call order of a group writer or reader was read by following its direct
  calls and its virtual calls, resolving each virtual call through the vtable
  that the constructor chain writes at that member offset.

Tiers are STATIC (read from instructions or data), INFERRED (a stated join)
and UNPROVED.

## Verdict

| Claim | Tier |
| --- | --- |
| Each set has a six-slot `MetadataProvider` that maps id to name, index to name, name to id and name to index | STATIC for slots 2 and 4 and for every `ZoneInitData` slot, INFERRED for slots 1, 3 and 5 of the other two |
| The provider tables are `switch` code and two lazily filled maps, not a static descriptor array | STATIC for `ZoneInitData`, INFERRED for the map fill of the other two |
| The index order of a set is its member nesting order and its serialized order | STATIC |
| The id to name pairing of all 132 parameters is the one in the tables below | STATIC |
| The pairing differs from `gam_registry.h` for 70 `Player` ids, 9 `PlayerPlayer` ids and 2 `ZoneInitData` ids | STATIC |
| The serialized form is a collection id word, then per group a tag word and its values in index order | STATIC for `ZoneInitData` and for the call order of the other two, INFERRED for the tag position in their group writers that were not read |
| A group tag is one type nibble per parameter, first parameter in the low nibble | INFERRED |
| The collection reader and the group readers never compare the collection id word or a group tag | STATIC |
| `ZoneInitData` is constructed at three sites and encoded only by the senders `0x004E2850` and `0x00DA9880` | STATIC |
| The encoded `ZoneInitData` text is URL-safe base64 with `=` padding over the serialized bytes plus 12 zero bytes | STATIC for the sizes, INFERRED for the join |
| No direct caller decodes a `ZoneInitData` | STATIC within the scan limits |
| No code path decodes a `ZoneInitData` | INFERRED |
| `Player` and `PlayerPlayer` have no constructor caller outside their own vtable slots | STATIC within the scan limits |
| No packet or file in this build carries `Player` or `PlayerPlayer` | INFERRED |
| What the 132 parameters mean to a server | UNPROVED |

## The three classes of a set

STATIC. Each set is three objects.

| Part | `Player` | `PlayerPlayer` | `ZoneInitData` |
| --- | --- | --- | --- |
| Data object vtable (8-byte object) | `0x00FAB90C` | `0x00FAB98C` | `0x00FABA0C` |
| Data object constructor | `0x005ACB70` | `0x005AC830` | `0x005A5650` |
| Data object copy constructor | `0x005ACD10` | `0x005ACA10` | `0x005A5E10` |
| Data object destructor | `0x005A0FF0` | `0x005A1650` | `0x005A1C30` |
| Collection vtable | `0x00FB5A3C` | `0x00FB407C` | `0x00FAF3F4` |
| Collection constructor | `0x00608730` | `0x005FB740` | `0x005C9260` |
| Collection allocation size | `0x748` | `0x1F4` | `0x74` |
| Collection id (template argument) | 1043, `0x413` | 1046, `0x416` | 1063, `0x427` |
| `MetadataProvider` vtable | `0x00FAB8EC` | `0x00FAB96C` | `0x00FAB9EC` |
| Provider instance | `0x0133DCD4` | `0x0133DCDC` | `0x0133DCE4` |
| Provider getter | `0x005A7370` | `0x005A7510` | `0x005A76B0` |

The data object is `{vtable, collection pointer}`. Its constructor allocates
the collection with `operator new` and stores the pointer at `+0x04`
(`0x005A5687..0x005A56B4` for `ZoneInitData`, the same shape at `0x005ACBA7`
and `0x005AC867`). Most data object slots forward to the same slot of the
collection (`0x005A1CB0..0x005A1D58`).

The collection id is the immediate returned by collection slot 3
(`0x00608790`, `0x005FB7A0`, `0x005C92C0`) and by data object slot 3. Data
object slot 6 returns the class name string, `ZoneInitData` at `0x01272628`
(`0x005A1BC0`).

Data object slot 22 (`+0x58`) is a jump to the provider getter. The getter
constructs the provider once behind a guard bit, registers a cleanup function,
calls provider slot 1 and returns the instance address
(`0x005A76D0..0x005A7714`).

## Provider slots

STATIC. The base is `Component::GAM::InterfaceMetadataProvider`, vtable
`0x00FAB624`. The provider object is one vtable word.

| Slot | `Player` | `PlayerPlayer` | `ZoneInitData` | Behaviour |
| ---: | --- | --- | --- | --- |
| 0 | `0x005AED70` | `0x005AED70` | `0x005AED70` | destructor, shared by the three |
| 1 | `0x005D6E00` | `0x005DA320` | `0x005DB590` | one-time fill of the two name maps |
| 2 | `0x005ADD90` | `0x005AEE30` | `0x005AF640` | `(out string, id)` -> name of that id |
| 3 | `0x005C9B40` | `0x005C9C20` | `0x005C9D00` | `(name)` -> id, or `-1` |
| 4 | `0x005AE590` | `0x005AF270` | `0x005AF700` | `(out string, index)` -> name at that index |
| 5 | `0x005C9BB0` | `0x005C9C90` | `0x005C9D70` | `(name)` -> index, or `-1` |

Slots 2 and 4 are `switch` statements. Each case builds a client string from
one `.data` C string through `0x00447260`. An id or index outside the set
yields the empty string at `0x00F54D48`. The `Player` id switch subtracts 135
and indexes the jump table `0x005AE3F8`. The `PlayerPlayer` id switch handles
579 and above by compare and the range 203 to 345 through the byte table
`0x005AF1A0` and the jump table `0x005AF134`. The index switches use the jump
tables `0x005AEBF4` and `0x005AF540`.

Slot 1 for `ZoneInitData` tests the flag byte `0x0133D805`. When clear it
inserts the three names into the map at `0x0133DC9C` with values 100, 101 and
102 (`0x005DB5EF` writes `0x64`), inserts them into the map at `0x0133DCA8`
with values 0, 1 and 2, and sets the flag (`0x005DB73C`). Slots 3 and 5 look
the name up in those maps and return the dword at node `+0x60`.

The tables below were produced by following slots 2 and 4 for every id and
index in range and reading the string each case pushes.

INFERRED. Slots 1, 3 and 5 of `Player` and `PlayerPlayer` were not read case
by case. `Player` slot 3 (`0x005C9B40`) has the shape of the `ZoneInitData`
slot 3 with the map at `0x0133DB0C`.

## Member layout

STATIC. The collection is `{vtable, nested groups}`. The RTTI name of the
collection is a `ParameterCollection_N` chain that nests a group of at most
eight parameters inside the next group. The constructor chain was followed
from the collection constructor down to each
`Component::GAM::CompileTimeParameter` vtable write, recording the `this`
displacement at each step.

- A parameter object is `{vtable, value}`. It is `0x08` bytes for a scalar,
  `0x18` bytes for an `Array` or `Blob` and `0x58` bytes for a `Utf8String`.
  An `Array` or `Blob` value has its own vtable at parameter `+0x04`, and the
  writers read a begin pointer at `+0x0C` and an end pointer at `+0x10`. The
  remaining words of the value were not read.
- Ordering the parameters from the innermost group outward, and inside a group
  from its first template argument to its last, reproduces the provider index
  order for all 37 `PlayerPlayer` and all 92 `Player` parameters.
- The first parameter of each group sits directly after that group's vtable
  word, ahead of the nested inner groups. That is why the offsets below are
  not monotonic. The innermost group nests a `Component::GAM::NULL_PARAM`
  (vtable `0x00FAB704`) in that position.

The `Offset` column is the parameter object offset inside the collection. The
value type is the RTTI template argument of the parameter vtable.

## ZoneInitData

STATIC.

| Index | Id | Name | Name VA | RTTI value type | Parameter vtable | Offset | Size | Wire form |
| ---: | ---: | --- | --- | --- | --- | --- | --- | --- |
| 0 | 100 | `zoneId` | `0x01272638` | `int` | `0x00FAE40C` | `+0x08` | `0x08` | `i32` |
| 1 | 101 | `zoneName` | `0x01272640` | `Sqex::Misc::Utf8String` | `0x00FAE46C` | `+0x14` | `0x58` | string |
| 2 | 102 | `startCity` | `0x0127264C` | `signed char` | `0x00FAE4CC` | `+0x6C` | `0x08` | `i8` |

The single group has vtable `0x00FAEEDC` at collection `+0x04`.

### Serialized bytes

STATIC. Integers are little endian and unaligned.

| Order | Bytes | Source |
| ---: | --- | --- |
| 1 | `u32` `0x00000427` | collection writer `0x005FB820` stores the slot 3 result |
| 2 | `u32` `0x000002A4` | group writer `0x005C7C20` stores the group slot 23 result (`0x005C7B00`) |
| 3 | `i32` `zoneId` | `0x005BE670` |
| 4 | `u32` length that counts the NUL, then that many bytes of `zoneName` | `0x005BDCC0` |
| 5 | `i8` `startCity` | `0x005BD330` |

The collection reader `0x005FB850` passes `buffer + 4` to the group reader
`0x005C7C70`, which starts at a further `+4` and calls the three parameter
readers `0x005BE350`, `0x005C7D90` and `0x005BF000` in the same order. Neither
skipped word is compared. Neither function holds a compare or a conditional
branch.

The group size function `0x005C7B60` returns the name length plus 14, which is
orders 2 to 5. The collection size function `0x005F6660` adds `0x10` to it,
while the collection writer adds only the 4 bytes of order 1. The reported
size is therefore 12 bytes larger than what is written.

### Text encoding

STATIC. `0x005A7730(out string)` is the encoder. It asks the data object for
its size (`+0x48`), builds a byte vector of that size filled with zero
(`0x005D1070`), has the object write into it (`+0x4C`), and passes the vector
to `0x0045A0F0`, which encodes `end - begin` bytes through `0x00459F00`. That
routine uses the alphabet at `0x01267238`, whose last two characters are `-`
and `_`, and pads with `=` (`0x0045A090`).

INFERRED. The encoded input is the serialized bytes followed by the 12 zero
bytes left by the size difference. For a name of `L` bytes that is `30 + L`
input bytes and `4 * ceil((30 + L) / 3)` characters. An empty name gives 40
characters.

INFERRED. Both senders copy the text into the 64-byte field at payload `+0x28`
with a bound of `0x40` (`0x004E2B32`, `0x00DA9D91`). A name of 16 to 18 bytes
gives exactly 64 characters, which leaves no terminator inside the field. A
longer name is cut.

### Consumers

STATIC. The data object vtable `0x00FABA0C` occurs three times in the file:
in the constructor, the copy constructor and the destructor.

| Site | Function | Use |
| --- | --- | --- |
| `0x004DF12C` | `0x004DF0A0` | constructs the member at object `+0x440`, then sets ids 100, 102 and 101 (`0x004DF17F`, `0x004DF195`, `0x004DF1BB`) |
| `0x004DF2C0` | same member | setter `(int, byte, string)` for ids 100, 102, 101. Its one caller is `0x004DF61C` |
| `0x004E2850` | same member | reads ids 100, 102 and 101 through `0x005A1E40`, `0x005A1E80` and `0x005A1E60`, and encodes through `0x005A7730` at `0x004E2AE5` |
| `0x00DA9D12` | `0x00DA9880` | constructs a local, sets id 100 from parameter `+0x0C`, id 102 from the byte at `+0x10` and id 101 from the string at `+0x14`, and encodes at `0x00DA9D57` |
| `0x004E382B` | `0x004E37D0` | constructs the member at `+0xC0` of an object whose `+0xB8` member is built by `0x005AC330`, the function that writes the `CharaMakeData` vtable `0x00FAB78C` |
| `0x00DA827A` | `0x00DA81E0` | copy constructs `+0xC0` from the same offset of another object |

The accessors are `0x005A3FB0` (set 100), `0x005A3FE0` (set 101), `0x005A4010`
(set 102), `0x005A1E40` (get 100), `0x005A1E60` (get 101) and `0x005A1E80`
(get 102). Each asks the collection for the parameter of that id through
`+0x40`. The functions listed above hold all of their callers. `0x004E2850`
also calls the id 101 setter at `0x004E2AC5` and `0x004E2B1C`, on either side
of the encode. That is the `_` substitution described on
[resolved payload fields](resolved-payload-fields.md).

The object and payload context of `0x004E2850` and `0x00DA9880`, and the rule
that selects `0x01F6`, are on
[resolved payload fields](resolved-payload-fields.md). The "integer", "flag"
and "string" of that page are ids 100, 102 and 101.

STATIC. `0x005A7730` has two callers, `0x004E2AE5` and `0x00DA9D57`. The
create slot `0x005A5710` (data object slot 12) and the clone slot `0x005A5EA0`
(slot 11) are referenced only from the vtable. The function `0x005A5820`,
which allocates a `ZoneInitData` and calls its `+0x50` reader, has no caller
and no address reference.

STATIC. Six functions call `0x0045A970`: `0x005A6890`, `0x005A6990`,
`0x005A6A90`, `0x005A6B90`, `0x005A6C90` and `0x005A6D90`. They are the only
callers. `0x005A6D90` hands the decoded bytes to its `this` object through
virtual `+0x50` and references no vtable of a set. The other five have the
same call sequence. `0x005A6D90` has no caller and no address reference.

INFERRED. `0x005A6D90` is the base64 decoder for this set. The six data object
vtables lie in the order `CharaMakeData`, `ClientSelectData`,
`ClientSelectDataN`, `Player`, `PlayerPlayer`, `ZoneInitData`, the six
functions lie in address order, and the third is the documented
`ClientSelectDataN` decoder. No decode of this set was found. A virtual call of
data object slot 20 (`+0x50`) through a base pointer is outside the scan, so
this stays an inference.

## PlayerPlayer

STATIC. The groups hold indexes 0 to 7, 8 to 15, 16 to 23, 24 to 31 and 32 to
36.

| Index | Id | Name | Name VA | RTTI value type | Parameter vtable | Offset | Size | Wire form |
| ---: | ---: | --- | --- | --- | --- | --- | --- | --- |
| 0 | 203 | `tribe` | `0x01272414` | `signed char` | `0x00FADB0C` | `+0x058` | `0x08` | `i8` |
| 1 | 321 | `size` | `0x0127241C` | `signed char` | `0x00FADB6C` | `+0x064` | `0x08` | `i8` |
| 2 | 322 | `hair` | `0x01272424` | `short` | `0x00FADBCC` | `+0x06C` | `0x08` | `i16` |
| 3 | 323 | `hairOption1` | `0x0127242C` | `signed char` | `0x00FADC2C` | `+0x074` | `0x08` | `i8` |
| 4 | 324 | `hairOption2` | `0x01272438` | `signed char` | `0x00FADC8C` | `+0x07C` | `0x08` | `i8` |
| 5 | 325 | `face` | `0x01272444` | `signed char` | `0x00FADCEC` | `+0x084` | `0x08` | `i8` |
| 6 | 326 | `faceOption1` | `0x0127244C` | `signed char` | `0x00FADD4C` | `+0x08C` | `0x08` | `i8` |
| 7 | 327 | `faceOption2` | `0x01272458` | `signed char` | `0x00FADDAC` | `+0x094` | `0x08` | `i8` |
| 8 | 328 | `faceBrow` | `0x01272464` | `signed char` | `0x00FADAAC` | `+0x04C` | `0x08` | `i8` |
| 9 | 329 | `faceIris` | `0x01272470` | `signed char` | `0x00FADE0C` | `+0x09C` | `0x08` | `i8` |
| 10 | 330 | `faceEye` | `0x0127247C` | `signed char` | `0x00FADE6C` | `+0x0A4` | `0x08` | `i8` |
| 11 | 331 | `faceNose` | `0x01272484` | `signed char` | `0x00FADECC` | `+0x0AC` | `0x08` | `i8` |
| 12 | 332 | `faceCheek` | `0x01272490` | `signed char` | `0x00FADF2C` | `+0x0B4` | `0x08` | `i8` |
| 13 | 333 | `faceMouth` | `0x0127249C` | `signed char` | `0x00FADF8C` | `+0x0BC` | `0x08` | `i8` |
| 14 | 334 | `faceJaw` | `0x012724A8` | `signed char` | `0x00FADFEC` | `+0x0C4` | `0x08` | `i8` |
| 15 | 335 | `haircolor` | `0x012724B0` | `short` | `0x00FAE04C` | `+0x0CC` | `0x08` | `i16` |
| 16 | 336 | `skintone` | `0x012724BC` | `short` | `0x00FADA4C` | `+0x040` | `0x08` | `i16` |
| 17 | 337 | `eyes` | `0x012724C8` | `short` | `0x00FAE0AC` | `+0x0D4` | `0x08` | `i16` |
| 18 | 338 | `voice` | `0x012724D0` | `signed char` | `0x00FAE10C` | `+0x0DC` | `0x08` | `i8` |
| 19 | 583 | `guardian` | `0x012724D8` | `signed char` | `0x00FAE16C` | `+0x0E4` | `0x08` | `i8` |
| 20 | 584 | `birthdayMonth` | `0x012724E4` | `signed char` | `0x00FAE1CC` | `+0x0EC` | `0x08` | `i8` |
| 21 | 585 | `birthdayDay` | `0x012724F4` | `signed char` | `0x00FAE22C` | `+0x0F4` | `0x08` | `i8` |
| 22 | 586 | `initialMainSkill` | `0x01272500` | `signed char` | `0x00FAE28C` | `+0x0FC` | `0x08` | `i8` |
| 23 | 587 | `initialEquipSet` | `0x01272514` | `signed char` | `0x00FAE2EC` | `+0x104` | `0x08` | `i8` |
| 24 | 588 | `initialBonusItem` | `0x01272524` | `Array<int,4>` | `0x00FB005C` | `+0x024` | `0x18` | array |
| 25 | 589 | `initialTown` | `0x01272538` | `signed char` | `0x00FAE34C` | `+0x10C` | `0x08` | `i8` |
| 26 | 339 | `loginCount` | `0x01272544` | `int` | `0x00FAE3AC` | `+0x114` | `0x08` | `i32` |
| 27 | 340 | `questScenario` | `0x01272550` | `Array<unsigned int,16>` | `0x00FB0BF4` | `+0x11C` | `0x18` | array |
| 28 | 341 | `questScenarioSavework` | `0x01272560` | `Array<Blob<128>,16>` | `0x00FB10C4` | `+0x134` | `0x18` | array |
| 29 | 342 | `questScenarioComplete` | `0x01272578` | `Array<bool,2048>` | `0x00FAEE0C` | `+0x14C` | `0x18` | array |
| 30 | 343 | `questGuildleve` | `0x01272590` | `Array<unsigned int,8>` | `0x00FB0134` | `+0x164` | `0x18` | array |
| 31 | 344 | `questGuildleveSavework` | `0x012725A0` | `Array<Blob<128>,8>` | `0x00FB1124` | `+0x17C` | `0x18` | array |
| 32 | 345 | `questGuildleveComplete` | `0x012725B8` | `Array<bool,2048>` | `0x00FAF264` | `+0x008` | `0x18` | array |
| 33 | 579 | `npcLinkshellChatErrand` | `0x012725D0` | `Array<unsigned int,16>` | `0x00FB0194` | `+0x194` | `0x18` | array |
| 34 | 580 | `npcLinkshellChatCalling` | `0x012725E8` | `Array<bool,64>` | `0x00FAF334` | `+0x1AC` | `0x18` | array |
| 35 | 581 | `npcLinkshellChatExtra` | `0x01272600` | `Array<bool,64>` | `0x00FAEE74` | `+0x1C4` | `0x18` | array |
| 36 | 595 | `actionSaveWork` | `0x01272618` | `Blob<2500>` | `0x00FAF394` | `+0x1DC` | `0x18` | blob |

Ids 203 and 321 are adjacent in index order. The id sequence 583 to 589 sits
between 338 and 339 in index order, and ids 582 and 590 to 594 do not exist.

## Player

STATIC. The groups hold eight indexes each, and the last group holds indexes
88 to 91. Parameter vtables are in
[`ffxivgame.rtti.json`](../../config/ffxivgame.rtti.json) under the same id.

| Index | Id | Name | Name VA | RTTI value type | Offset |
| ---: | ---: | --- | --- | --- | --- |
| 0 | 135 | `craft_assist_buff_type` | `0x01271C18` | `signed char` | `+0x0FC` |
| 1 | 136 | `craft_assist_buff_level` | `0x01271C30` | `signed char` | `+0x108` |
| 2 | 137 | `craftPointDeliverTotal` | `0x01271C48` | `Array<int,10>` | `+0x110` |
| 3 | 138 | `craftPointCollaborationTotal` | `0x01271C60` | `Array<int,10>` | `+0x128` |
| 4 | 139 | `craftDeliverQuantity` | `0x01271C80` | `Array<short,40>` | `+0x140` |
| 5 | 140 | `craftCollaborationEntrySkill` | `0x01271C98` | `signed char` | `+0x158` |
| 6 | 141 | `craftCollaborationEntryID` | `0x01271CB8` | `Array<short,10>` | `+0x160` |
| 7 | 142 | `craftCollaborationQuantity` | `0x01271CD4` | `Array<short,300>` | `+0x178` |
| 8 | 143 | `craftPointCollaborationNow` | `0x01271CF0` | `Array<int,300>` | `+0x0E0` |
| 9 | 144 | `guildleveId` | `0x01271D0C` | `Array<short,16>` | `+0x190` |
| 10 | 145 | `guildleveDone` | `0x01271D18` | `Array<bool,16>` | `+0x1A8` |
| 11 | 146 | `guildleveChecked` | `0x01271D28` | `Array<bool,16>` | `+0x1C0` |
| 12 | 147 | `guildleveStopRetry` | `0x01271D3C` | `Array<bool,16>` | `+0x1D8` |
| 13 | 148 | `guildleveBoostPoint` | `0x01271D50` | `Array<signed char,16>` | `+0x1F0` |
| 14 | 149 | `guildleveMark` | `0x01271D64` | `Array<signed char,16>` | `+0x208` |
| 15 | 150 | `guildleveRewardItem` | `0x01271D74` | `Array<int,16>` | `+0x220` |
| 16 | 222 | `guildleveRewardMainNumber` | `0x01271D88` | `Array<int,16>` | `+0x0C4` |
| 17 | 152 | `guildleveRewardSubItem` | `0x01271DA4` | `Array<int,16>` | `+0x238` |
| 18 | 153 | `guildleveRewardSubNumber` | `0x01271DBC` | `Array<signed char,16>` | `+0x250` |
| 19 | 223 | `guildleveBonusRewardStock` | `0x01271DD8` | `int` | `+0x268` |
| 20 | 155 | `guildleveTerm` | `0x01271DF4` | `int` | `+0x270` |
| 21 | 156 | `guildleveSeed` | `0x01271E04` | `short` | `+0x278` |
| 22 | 157 | `guildleveFaction` | `0x01271E14` | `Array<short,8>` | `+0x280` |
| 23 | 159 | `guildleveComplete` | `0x01271E28` | `Array<bool,4096>` | `+0x298` |
| 24 | 217 | `guildleveClearCount` | `0x01271E3C` | `int` | `+0x0B8` |
| 25 | 218 | `guildlevePassiveClearCount` | `0x01271E50` | `int` | `+0x2B0` |
| 26 | 224 | `guildleveMaxRewardMoney` | `0x01271E6C` | `int` | `+0x2B8` |
| 27 | 160 | `passiveGuildleveStopRetry` | `0x01271E84` | `Array<int,8>` | `+0x2C0` |
| 28 | 161 | `event_achieve_aetheryte` | `0x01271EA0` | `Array<bool,512>` | `+0x2D8` |
| 29 | 162 | `profile_item_know` | `0x01271EB8` | `Array<bool,1024>` | `+0x2F0` |
| 30 | 163 | `profile_item_get` | `0x01271ECC` | `Array<bool,1024>` | `+0x308` |
| 31 | 164 | `profile_item_experience` | `0x01271EE0` | `Array<bool,1024>` | `+0x320` |
| 32 | 165 | `profile_monster_encount` | `0x01271EF8` | `Array<bool,16384>` | `+0x09C` |
| 33 | 166 | `profile_monster_kill` | `0x01271F10` | `Array<bool,16384>` | `+0x338` |
| 34 | 167 | `profile_monster_new` | `0x01271F28` | `Array<bool,512>` | `+0x350` |
| 35 | 168 | `profile_raremonster_encount` | `0x01271F3C` | `Array<bool,256>` | `+0x368` |
| 36 | 169 | `profile_raremonster_new` | `0x01271F58` | `Array<bool,256>` | `+0x380` |
| 37 | 170 | `craft_learning_recipe` | `0x01271F70` | `Array<bool,2560>` | `+0x398` |
| 38 | 227 | `tutorial_done` | `0x01271F88` | `Array<bool,16>` | `+0x3B0` |
| 39 | 172 | `raremonster_notorious` | `0x01271F98` | `int` | `+0x3C8` |
| 40 | 173 | `raremonster_guild` | `0x01271FB0` | `int` | `+0x090` |
| 41 | 174 | `harvest_history` | `0x01271FC4` | `Array<short,8>` | `+0x3D0` |
| 42 | 175 | `harvest_history_support` | `0x01271FD4` | `Array<signed char,8>` | `+0x3E8` |
| 43 | 176 | `harvest_latest_time` | `0x01271FEC` | `int` | `+0x400` |
| 44 | 177 | `harvest_latest_count` | `0x01272000` | `signed char` | `+0x408` |
| 45 | 225 | `harvest_limit_rate_array` | `0x01272018` | `Array<short,4>` | `+0x410` |
| 46 | 226 | `harvest_limit_term_array` | `0x01272034` | `Array<int,4>` | `+0x428` |
| 47 | 178 | `event_boost_point` | `0x01272050` | `signed char` | `+0x440` |
| 48 | 179 | `event_rave_etc` | `0x01272064` | `Array<signed char,8>` | `+0x074` |
| 49 | 180 | `event_colosseum_etc` | `0x01272074` | `Array<bool,256>` | `+0x448` |
| 50 | 181 | `event_guild_battle` | `0x01272088` | `Array<signed char,16>` | `+0x460` |
| 51 | 182 | `event_special_etc` | `0x0127209C` | `Array<signed char,32>` | `+0x478` |
| 52 | 183 | `latest_aetheryte` | `0x012720B0` | `int` | `+0x490` |
| 53 | 184 | `npcLinkshellBlob` | `0x012720C4` | `Array<signed char,64>` | `+0x498` |
| 54 | 185 | `npcLinkshellBlobCount` | `0x012720D8` | `signed char` | `+0x4B0` |
| 55 | 186 | `snpcNickname` | `0x012720F0` | `Sqex::Misc::Utf8String` | `+0x4B8` |
| 56 | 187 | `snpcSkin` | `0x01272100` | `signed char` | `+0x068` |
| 57 | 188 | `snpcSexual` | `0x0127210C` | `signed char` | `+0x510` |
| 58 | 189 | `snpcCoordinate` | `0x01272118` | `short` | `+0x518` |
| 59 | 190 | `snpcMainSkillType` | `0x01272128` | `signed char` | `+0x520` |
| 60 | 191 | `snpcSubSkillType` | `0x0127213C` | `signed char` | `+0x528` |
| 61 | 192 | `snpcPersonality` | `0x01272150` | `signed char` | `+0x530` |
| 62 | 193 | `gnpcType` | `0x01272160` | `signed char` | `+0x538` |
| 63 | 194 | `anima` | `0x0127216C` | `signed char` | `+0x540` |
| 64 | 195 | `animaTerm` | `0x01272174` | `int` | `+0x05C` |
| 65 | 196 | `betacheck` | `0x01272180` | `bool` | `+0x548` |
| 66 | 197 | `postItemCageNo` | `0x0127218C` | `Array<short,10>` | `+0x550` |
| 67 | 198 | `postItemStacks` | `0x0127219C` | `Array<signed char,10>` | `+0x568` |
| 68 | 199 | `postFromActorId` | `0x012721AC` | `Array<unsigned int,10>` | `+0x580` |
| 69 | 200 | `postArrivalTime` | `0x012721BC` | `Array<float,10>` | `+0x598` |
| 70 | 201 | `postDeliveryStatus` | `0x012721CC` | `Array<signed char,10>` | `+0x5B0` |
| 71 | 202 | `postAppendix` | `0x012721E0` | `Array<int,20>` | `+0x5C8` |
| 72 | 203 | `companyId` | `0x012721F0` | `Array<int,16>` | `+0x040` |
| 73 | 204 | `companyMemberRank` | `0x012721FC` | `Array<signed char,8>` | `+0x5E0` |
| 74 | 205 | `companyAdmissionDate` | `0x01272210` | `Array<float,8>` | `+0x5F8` |
| 75 | 206 | `company_last_access_date` | `0x01272228` | `Array<float,8>` | `+0x610` |
| 76 | 207 | `companyCurrentMemberPoint` | `0x01272244` | `Array<int,8>` | `+0x628` |
| 77 | 208 | `companyTotalMemberPoint` | `0x01272260` | `Array<int,8>` | `+0x640` |
| 78 | 209 | `companyTotalContributionCurrentLevel` | `0x01272278` | `Array<short,8>` | `+0x658` |
| 79 | 210 | `companyTotalContributionCurrentOnWeek` | `0x012722A0` | `Array<short,8>` | `+0x670` |
| 80 | 211 | `companyTotalContributionTotal` | `0x012722C8` | `Array<int,8>` | `+0x024` |
| 81 | 212 | `companySelfContributionTotal` | `0x012722E8` | `Array<int,8>` | `+0x688` |
| 82 | 213 | `companyPupilContributionTotal` | `0x01272308` | `Array<int,8>` | `+0x6A0` |
| 83 | 214 | `companyInvitedPlayer` | `0x01272328` | `Array<unsigned int,8>` | `+0x6B8` |
| 84 | 215 | `companyInvitingCharacter` | `0x01272340` | `Array<unsigned int,64>` | `+0x6D0` |
| 85 | 216 | `companyInvitingCharacterRank` | `0x0127235C` | `Array<signed char,64>` | `+0x6E8` |
| 86 | 228 | `craftMakingRecipeHistory` | `0x0127237C` | `Array<int,8>` | `+0x700` |
| 87 | 229 | `craftRewardRecipeHistory` | `0x01272398` | `Array<int,8>` | `+0x718` |
| 88 | 230 | `favoriteAetheryte` | `0x012723B4` | `Array<int,4>` | `+0x008` |
| 89 | 231 | `specialEventNumber` | `0x012723C8` | `short` | `+0x730` |
| 90 | 232 | `specialEventCounter` | `0x012723DC` | `short` | `+0x738` |
| 91 | 233 | `guildleveOfferLimit` | `0x012723F0` | `signed char` | `+0x740` |

Ids 151, 154, 158, 171 and 219 to 221 do not exist. Ids 217, 218 and 222 to
227 sit among the lower ids in index order.

## Conflict with the generated header

STATIC. [`gam_registry.h`](../../include/net/gam_registry.h) lists the same
ids, the same value types and the same set of names. For the rows counted
below it attaches a name to a different id than provider slot 2 returns.

| Set | Ids whose header name differs | Example |
| --- | ---: | --- |
| `Player` | 70 | id 186, `Utf8String`: header `event_boost_point`, provider `snpcNickname` |
| `PlayerPlayer` | 9 | id 588, `int[4]`: header `npcLinkshellChatCalling`, provider `initialBonusItem` |
| `ZoneInitData` | 2 | id 100, `int`: header `startCity`, provider `zoneId` |

The provider pairing is the client's own. The header pairing is not supported
by the binary.

## Serialized form of the larger sets

STATIC. `Player` and `PlayerPlayer` use the same collection writer
`0x005FB820`, reader `0x005FB850` and size function `0x005F6660` as
`ZoneInitData`, so the stream opens with the collection id word. Each group
vtable has a slot 23 that returns a constant.

STATIC. A group writer (slot 24, `+0x60`) first calls slot 24 of the group
nested inside it, then calls its own slot 23, then calls slot 19 (`+0x4C`) of
its own parameters. Followed from the outermost group, the calls for both sets
come out as one slot 23 call per group, innermost group first, each followed
by that group's parameter writers, and the parameter ids are in provider index
order. The store of the slot 23 result at the running buffer pointer, ahead of
the first parameter, was read in `0x005C8750` (innermost `PlayerPlayer` group)
and `0x005FA590` (outermost `PlayerPlayer` group). The group readers (slot 25,
`+0x64`) call slot 20 (`+0x50`) of the parameters in the same order and never
call slot 23. No group reader of either set, and no function one calls
directly, holds a compare or a conditional branch.

| Set | Group tags in index order |
| --- | --- |
| `PlayerPlayer` | `0x22222322`, `0x32222222`, `0x22222233`, `0xEEEEE42E`, `0x000DEEEE` |
| `Player` | `0xEE2EEE22`, `0xEEEEEEEE`, `0xEE344EEE`, `0xEEEEE444`, `0x4EEEEEEE`, `0x2EE24EE4`, `0xA2E4EEEE`, `0x22222322`, `0xEEEEEE94`, `0xEEEEEEEE`, `0xEEEEEEEE`, `0x0000233E` |

INFERRED. A tag carries one nibble per parameter of its group, the first
parameter in the low nibble. Matching the nibbles against the value types
above gives `2` `signed char`, `3` `short`, `4` `int`, `9` `bool`, `A`
`Utf8String`, `D` `Blob` and `E` `Array`. `0x000002A4` for `ZoneInitData` and
the three tags on the
[lobby character appearance string](lobby-character-appearance-string.md) page
fit the same rule, with `7` for its 64-bit id 102.

STATIC. The parameter writers found in the two sets:

| Value type | Writer | Bytes |
| --- | --- | --- |
| `signed char`, `bool` | `0x005BD330` | one byte |
| `short` | `0x005BD010` | two bytes |
| `int` | `0x005BE670` | four bytes |
| `Utf8String` | `0x005BDCC0` | `u32` length that counts the NUL, then the bytes |
| `Array<bool,N>` | `0x005DC010` | `u32` count, `u32` 9, then packed data from `0x005D1D50` |
| `Array<signed char,N>` | `0x005DC040` | `u32` count, `u32` 2, elements |
| `Array<short,N>` | `0x005DC190` | `u32` count, `u32` 3, elements |
| `Array<int,N>` | `0x005DC070` | `u32` count, `u32` 4, elements |
| `Array<unsigned int,N>` | `0x005DC350` | `u32` count, `u32` 6, elements |
| `Array<float,N>` | `0x005DC240` | `u32` count, `u32` 8, elements |
| `Array<Blob<128>,N>` | `0x005DC530` | `u32` count, `u32` `0xD`, then each blob from `0x005D22B0` |
| `Blob<2500>` | `0x005DC5E0` | `u32` byte length, then the bytes |

The second word of an array is the element type code, the same value as the
tag nibble of that element type. It equals the element size only for `int`.
The count is the current length of the in-memory vector, not the template
argument. The size function of a `bool` array, `0x005C61C0`, returns
`8 + ceil(count / 8)`, so the elements are packed eight to a byte.

INFERRED. Every group writer of the two larger sets stores its tag ahead of
its first parameter, as the two that were read do. The pointer arithmetic of
the other group writers and of the group readers was not read one by one.

## Reachability of Player and PlayerPlayer

STATIC. Every reference found by the scan:

| Target | References |
| --- | --- |
| `Player` data vtable `0x00FAB90C` | `0x005A101A` (destructor), `0x005ACBAE` (constructor), `0x005ACD4E` (copy constructor) |
| `Player` constructor `0x005ACB70` | `0x005ACC3D` in `0x005ACC00`, `0x005ACCA6` and `0x005ACCE9` in `0x005ACC60` |
| `0x005ACC00` | vtable word `0x00FAB93C`, `Player` slot 12, only |
| `0x005ACC60` | none |
| `Player` copy constructor `0x005ACD10` | `0x005ACDE1` in `0x005ACDA0`, which is vtable word `0x00FAB938`, slot 11, only |
| `Player` destructor `0x005A0FF0` | `0x005B8C63` in `0x005B8C60`, which is slot 0 only |
| `Player` collection vtable `0x00FB5A3C` | `0x0060876A`, `0x0060885A`, `0x00608A72`, all inside the collection's own constructor, copy and destructor |
| `Player` collection constructor `0x00608730` | `0x005ACBC9` (the data constructor) and `0x00608900` in `0x006088C0`, which is collection vtable word `0x00FB5A6C` only |
| `Player` provider vtable `0x00FAB8EC` | `0x005ADD67` in the provider constructor `0x005ADD30` |
| `Player` provider constructor `0x005ADD30` | `0x005A73B0` in the getter `0x005A7370` |
| `Player` getter `0x005A7370` | the jump at `0x005A7500`, which is vtable word `0x00FAB964`, slot 22, only |
| `Player` provider instance `0x0133DCD4` | the getter, and the cleanup stubs at `0x00E815F1` and `0x00F3067A` |
| `PlayerPlayer` data vtable `0x00FAB98C` | `0x005A167A` (destructor), `0x005AC86E` (constructor), `0x005ACA4E` (copy constructor) |
| `PlayerPlayer` constructor `0x005AC830` | `0x005AC91D` in `0x005AC8E0`, `0x005AC9A6` and `0x005AC9E9` in `0x005AC960` |
| `0x005AC8E0` | vtable word `0x00FAB9BC`, `PlayerPlayer` slot 12, only |
| `0x005AC960` | none |
| `PlayerPlayer` copy constructor `0x005ACA10` | `0x005ACAE1` in `0x005ACAA0`, which is vtable word `0x00FAB9B8`, slot 11, only |
| `PlayerPlayer` collection vtable `0x00FB407C` | `0x005FB77A`, `0x005FB8AA`, `0x005FBE92`, all inside the collection's own constructor, copy and destructor |
| `PlayerPlayer` collection constructor `0x005FB740` | `0x005AC889` (the data constructor) and `0x005FB980` in `0x005FB940`, which is collection vtable word `0x00FB40AC` only |
| `PlayerPlayer` provider vtable `0x00FAB96C` | `0x005AEE07` in the provider constructor `0x005AEDD0` |
| `PlayerPlayer` provider constructor `0x005AEDD0` | `0x005A7550` in the getter `0x005A7510` |
| `PlayerPlayer` getter `0x005A7510` | the jump at `0x005A76A0`, which is vtable word `0x00FAB9E4`, slot 22, only |
| `PlayerPlayer` provider instance `0x0133DCDC` | the getter, and the cleanup stubs at `0x00E81621` and `0x00F306CA` |

Every path to a `Player` or `PlayerPlayer` constructor starts at a virtual
slot of an object of that same class or its collection. The two functions
that would create a first instance from a buffer, `0x005ACC60` and
`0x005AC960`, have no caller and no address reference. They mirror the
unreferenced `ZoneInitData` function `0x005A5820`.

INFERRED. The base64 encoders that follow the two getters in the image,
`0x005A73F0` and `0x005A7590`, and the decoders `0x005A6B90` and `0x005A6C90`,
belong to these two sets by position. None of the four has a caller or an
address reference. By contrast the `ZoneInitData` encoder `0x005A7730` has
two callers and the `ClientSelectDataN` decoder `0x005A6A90` has five.

INFERRED. No constructor call that starts outside the class was found, so no
instance of either class is created in this build and no packet handler or
file reader fills one. The RTTI type string at `0x01276B08`
(`PARAMNAME_203@PlayerPlayer`) is type information of a parameter vtable, not
a use site.

## Open

- The scan cannot see a function address computed at run time. No such
  construct was looked for beyond the vtable and immediate scan.
- The meaning of each `Player` and `PlayerPlayer` parameter, and whether any
  server message of this protocol revision once carried them, is not
  established by the client.
- The bit order inside a packed `bool` array (`0x005D1D50`) and the per-element
  framing of a `Blob<128>` array (`0x005D22B0`) were not read.
- The pointer arithmetic of the group readers of the larger sets, and provider
  slots 1, 3 and 5 of those sets, were not read case by case.
- Whether generic code calls data object slot 20 (`+0x50`) on one of the
  `ZoneInitData` members (`+0x440` of the `0x004DF0A0` object, `+0xC0` of the
  `0x004E37D0` object) through a base pointer was not established.
- The object built by `0x004E37D0` (members `+0xB8` and `+0xC0`) was not
  identified, and no reader of its `+0xC0` `ZoneInitData` was traced. Its five
  constructing callers are `0x004DFBA0`, `0x004DFCD0`, `0x004DFDF0`,
  `0x004DFF10` and `0x004E09F0`.
- Generic code that calls data object slot 22 and then a provider slot, that
  is access to a parameter by name, was not located.
- Whether a lobby server rejects, ignores or uses the 12 trailing zero bytes
  of the encoded `ZoneInitData` is outside the client.
