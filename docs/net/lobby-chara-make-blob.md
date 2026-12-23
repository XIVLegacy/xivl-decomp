# Character make request blob

This page records how the client turns `CharaMakeData` into the text field of
the character make request: the bytes, the field offsets and which character
operations carry it. Which values the menus put in each field is on
[character creation field values](../resource/character-creation-field-values.md).
The request is submitted as traced on the
[creation menu route](../input/sqwt-creation-menu-pointer.md#decision-affirmative-request-admission).

Executable: retail FINAL FANTASY XIV 1.23b `ffxivgame.exe`, build
`2012.09.19.0001`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. All addresses are VA. Listings and decompiler output come from the
`ghidra` CLI driving Ghidra `12.1.4`.

## Method

STATIC marks a reading of the listings. EMULATED marks output of the client's
own instructions run in Unicorn 2 with no process of the game. To reproduce it,
map the PE sections at the image base and map page zero for the exception chain
writes. Replace `0x009D1B35` (allocate) with a bump allocator and `0x009D4600`
(copy) with a memory copy. Then:

1. Call `0x005AC330` with `ECX` = an 8-byte object. This builds `CharaMakeData`.
2. Call `0x00861210` with `ECX` = a record whose byte at offset `i` is `i`, and
   the object as the stack argument.
3. Call vtable slot `+0x48` of the object for the size, then slot `+0x4C` with
   buffer, size and 0.

The text encoder was read, not emulated.

## Encoding path

STATIC.

1. `0x00865A71` calls `0x00861210`, which copies the working record into the
   draft `CharaMakeData` through one setter per id (`0x005A2AE0..0x005A2F60`).
2. `0x004DFBA0` copies that draft into the operation parameter at
   `0x004DFC5C` and sets action 2.
3. The request encoder `0x00DAA190` calls `0x005A6F10` at `0x00DAA30E` on the
   draft at parameter `+0xC0`.
4. `0x005A6F10` asks vtable slot `+0x48` for the size, allocates that many
   bytes filled with 0, serializes through slot `+0x4C`, and encodes the whole
   buffer with `0x0045A0F0` and `0x00459F00`.

`0x00459F00` is Base64 with the 64-character table at `0x01267238`, which is
`A-Z`, `a-z`, `0-9`, `-`, `_`. It pads with `=`.

The size function `0x005F6660` returns the inner collection size plus `0x10`.
EMULATED: it returns 85 and the serializer writes 73 bytes. The buffer is
therefore 73 bytes of data followed by 12 zero bytes, and its text form is 116
characters ending in `==`.

## Layout

The order and offsets are EMULATED and agree with the serializers `0x005FB820`,
`0x005F5FD0` and `0x005DC070`. Names and C types are from the
[GAM registry](../../include/net/gam_registry.h). Integers are little-endian.
`Record` is the working record offset that `0x00861210` reads (STATIC).

| Offset | Width | Id | Name | Record |
| ---: | ---: | ---: | --- | ---: |
| 0 | 4 | - | class id `0x000004AD` | - |
| 4 | 4 | - | type word `0x22222322` | - |
| 8 | 1 | 100 | `tribe` | `+0x2C` |
| 9 | 1 | 101 | `size` | `+0x30` |
| 10 | 2 | 102 | `hair` | `+0x3C` |
| 12 | 1 | 103 | `hairOption1` | `+0x44` |
| 13 | 1 | 104 | `hairOption2` | `+0x48` |
| 14 | 1 | 105 | `face` | `+0x50` |
| 15 | 1 | 106 | `faceOption1` | `+0x70` |
| 16 | 1 | 107 | `faceOption2` | `+0x74` |
| 17 | 4 | - | type word `0x32222222` | - |
| 21 | 1 | 108 | `faceBrow` | `+0x54` |
| 22 | 1 | 109 | `faceIris` | `+0x5C` |
| 23 | 1 | 110 | `faceEye` | `+0x58` |
| 24 | 1 | 111 | `faceNose` | `+0x60` |
| 25 | 1 | 112 | `faceCheek` | `+0x6C` |
| 26 | 1 | 113 | `faceMouth` | `+0x64` |
| 27 | 1 | 114 | `faceJaw` | `+0x68` |
| 28 | 2 | 115 | `haircolor` | `+0x40` |
| 30 | 4 | - | type word `0x22222233` | - |
| 34 | 2 | 116 | `skintone` | `+0x38` |
| 36 | 2 | 117 | `eyes` | `+0x4C` |
| 38 | 1 | 118 | `voice` | `+0x34` |
| 39 | 1 | 119 | `guardian` | `+0x7A` |
| 40 | 1 | 120 | `birthdayMonth` | `+0x7B` |
| 41 | 1 | 121 | `birthdayDay` | `+0x7C` |
| 42 | 1 | 122 | `initialMainSkill` | `+0x78` |
| 43 | 1 | 123 | `initialEquipSet` | `+0x79` |
| 44 | 4 | - | type word `0x0000002E` | - |
| 48 | 4 | 124 | `initialBonusItem` element count, 4 | - |
| 52 | 4 | 124 | `initialBonusItem` element size, 4 | - |
| 56 | 16 | 124 | `initialBonusItem`, four 32-bit values | not set |
| 72 | 1 | 125 | `initialTown` | `+0x7D` |
| 73 | 12 | - | zero | - |

Offsets 42 and 43 are two separate one-byte fields. No menu pick writes record
`+0x79`
([values without a menu pick](../resource/character-creation-field-values.md#values-that-do-not-come-from-a-menu-pick)).
EMULATED: a `CharaMakeData` on which no setter ran holds zero in the four
`initialBonusItem` values, and `0x00861210` calls no setter for id 124.

### Constant words

STATIC.

| Word | Returned by | Precedes |
| --- | --- | --- |
| `0x000004AD` | `0x005F65D0`, written by `0x005FB820` | the whole collection |
| `0x22222322` | `0x006021B0` | ids 100 to 107 |
| `0x32222222` | `0x005ED720` | ids 108 to 115 |
| `0x22222233` | `0x005F4310` | ids 116 to 123 |
| `0x0000002E` | `0x005F5F80`, written by `0x005F5FD0` | ids 124 and 125 |

`0x000004AD` is also the integer argument of the collection's RTTI template name
`CompileTimeParameterCollection<$0EKN@,...>`. It is a fixed class value, not a
counter.

INFERRED: each type word holds one hex digit per parameter of its group, with
the first parameter in the lowest digit, where 2 is `signed char`, 3 is `short`
and `E` is `int[4]`. All 26 digits agree with the registry types.

`0x005DC070` writes the array count from the vector bounds and then the literal
4 before the elements.

## Request record

STATIC. For action 2, `0x00DAA190` clears a `0x1D0` byte record and fills it.

| Record offset | Content |
| ---: | --- |
| `+0x00` | u32 operation counter |
| `+0x08`, `+0x0C` | parameter `+0x10` and `+0x14` |
| `+0x10` | byte at parameter `+0x0C` |
| `+0x11` | action |
| `+0x12` | u16 world |
| `+0x14` | name, 32 bytes with the last set to 0 |
| `+0x34` | blob text, copied up to 400 bytes, with `+0x1C3` set to 0 |

The encoder loops while blob text remains, sends 400 characters per record and
sets bit `0x80` of the action byte when more follows. INFERRED: the 116
character text fits in one record with the bit clear.

## Other operations

STATIC. `0x00DAA190` fills a request from `0x005A6F10` only on its action 2
branch, at `0x00DAA30E` for the length and `0x00DAA3B6` for each part. The call
sites `0x00DAA54F`, `0x00DAA590` and `0x00DAA5BE` sit behind a second action 2
test inside the branch for other actions, which that branch cannot pass.

| Action | Wrapper | Caller | `+0x34` | Other content |
| ---: | --- | --- | --- | --- |
| 1, reserve name | `0x004E09F0` | bootup command `0x0A` | second parameter string, `+0x6C` | name, world |
| 2, make | `0x004DFBA0` | bootup command `0x0C` | blob | empty name |
| 3, rename | `0x004DFDF0` | bootup command `0x0A` | zero | name |
| 4, delete | `0x004DFCD0` | bootup command 8 | zero | name |
| 6, retainer rename | `0x004DFF10` | bootup command `0x0A` | zero | name, byte at `+0x1C8` |

The make wrapper assigns an empty string to the name at `0x004DFC4F`. For
delete, `CharacterDeletingPhase` slot 6 `0x00888360` queues command 8 at
`0x00888492`, and the command table cell at `0x006B2608` selects
`0x006B0BD9`, which calls `0x004DFCD0`. The rename and retainer rename dialogs
are on [name entry](../input/character-name-entry.md#character-rename-dialog).

Records with parameter discriminant 1 take the separate `0x000F` branch, which
copies raw bytes and does not use `CharaMakeData`
([retainer record consumers](retainer-lobby-record-consumers.md)).

## Not established

- The text that action 1 places at `+0x34`. INFERRED: it is the string that
  `0x004E09F0` copies from LobbyClient `+0x180`. Its content was not traced.
- Which of these words a server must check. The client listings show only what
  is written.
- The meaning of the 12 trailing zero bytes beyond the size function's `0x10`
  allowance.
- A retail capture of this request. The lobby records in
  `xivl-captures:studies/lobby-handshake-triage` do not include one.
- The values `initialBonusItem` can take.
