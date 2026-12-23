# Lobby character appearance string

The C string at lobby `0x000D` record `+0x50` is URL-safe or standard base64.
It decodes to the serialized form of
`Application::Network::GameAttributeManager::Data::ClientSelectDataN`, GAM
ids 100 to 116. This page gives the decoder, the byte layout, what the select
screen does with a bad string, and the record bytes `+0x19..+0x4F` it reads.

The record route and the append to slot `+0x40` are in
`xivl-client-structs:manifests/lobby_character_list_projection.json`. The slot
flags are on [character select restrictions](../resource/character-select-restrictions.md)
and the panel writes on
[character select status block](../resource/character-select-status-block.md).
The parameter names and types are in
[`gam_registry.h`](../../include/net/gam_registry.h).

## Input and method

The input is retail `ffxivgame.exe` 1.23b `2012.09.19.0001`, `15996808`
bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs. The `ghidra` CLI supplied decompilation,
disassembly, memory reads and cross references. No client ran.

Tiers are STATIC (read from instructions or data), CAPTURE (read from one
retail capture), INFERRED (a stated join) and UNKNOWN.

## Text decoding

STATIC. `0x005A6A90(string)` takes a client string object. `0x0045A970`
passes its bytes, without the terminating NUL, to the decoder `0x0045A590`,
and `0x005A6A90` hands the result to the object through virtual `+0x50`.

- The values are `A-Z` 0 to 25, `a-z` 26 to 51 and `0-9` 52 to 61. `+` and
  `-` are both 62. `/` and `_` are both 63 (`0x00459E50`, tables
  `0x01267238` and `0x0126726C`).
- Decoding stops at the first `=`, or at the first byte that `isalnum`
  rejects and that is not `+`, `-`, `/` or `_`. Nothing after it is read.
- Each group of four characters yields three bytes. A final group of two or
  three characters yields one or two bytes, so `=` padding is not required. A
  final group of one character yields nothing.

INFERRED. The list parser appends the `+0x50` strings of records with the same
slot key. The text can therefore be split across records, and only the last
fragment can carry `=`, because decoding stops there.

## Byte layout

STATIC. All integers are little endian and unaligned. A string is a `u32`
length that counts the NUL, followed by that many bytes. An array is a `u32`
element count, a `u32` element size, and the elements.

| Order | GAM id | Name | Encoding |
| ---: | ---: | --- | --- |
| 1 | | size word, written as `0x000004C0` | `u32`, skipped by the reader |
| 2 | | group tag, written as `0x232327EA` | `u32`, skipped |
| 3 | 100 | `displayName` | string |
| 4 | 101 | `graphics` | array of 4-byte elements |
| 5 | 102 | `loginFlag` | `u64` |
| 6 | 103 | `mainSkill` | `i8` |
| 7 | 104 | `mainSkillLevel` | `i16` |
| 8 | 105 | `currentJob` | `i8` |
| 9 | 106 | `physicalLevel` | `i16` |
| 10 | 107 | `tribe` | `i8` |
| 11 | | group tag, written as `0xE22222AA` | `u32`, skipped |
| 12 | 108 | `zoneName` | string |
| 13 | 109 | `territoryName` | string |
| 14 | 110 | `guardian` | `i8` |
| 15 | 111 | `birthdayMonth` | `i8` |
| 16 | 112 | `birthdayDay` | `i8` |
| 17 | 113 | `initialMainSkill` | `i8` |
| 18 | 114 | `initialEquipSet` | `i8` |
| 19 | 115 | `initialBonusItem` | array of 4-byte elements |
| 20 | | group tag, written as `0x00000002` | `u32`, skipped |
| 21 | 116 | `initialTown` | `i8` |

The reader is positional. No id or name is on the wire. The four words at
orders 1, 2, 11 and 20 are added over and never compared.

### Reader and writer route

STATIC. The object vtable is `0x00FAB88C`. Its slot `+0x50` (`0x005A0C90`)
forwards to the collection with vtable `0x00FB34CC`, whose template argument
is 1216 (`0x4C0`).

| Step | Function | Effect on the read position |
| --- | --- | --- |
| Collection | `0x005F5B30` | adds 4 (order 1), ignores the length argument |
| Ids 100 to 107, vtable `0x00FB18F4` | `0x005E3630`, `0x005DFF50`, `0x005D0950` | `0x005D0950` adds 4 (order 2) |
| Ids 108 to 115, vtable `0x00FB2B3C` | `0x005F16E0`, `0x005EF540`, `0x005EB410` | `0x005EB410` adds 4 (order 11) |
| Id 116, vtable `0x00FB2D6C` | `0x005F25E0` | adds 4 (order 20) |

The parameter readers are `0x005C7D90` with `0x005BC4A0` (string),
`0x005E0550` with `0x005D4850` (array), `0x005C4CD0` (`u64`), `0x005BF000`
(`i8`) and `0x005BD5E0` (`i16`). The writers that store the four words are
`0x005F58F0`, `0x005D0810`, `0x005EB3A0` and `0x005F25A0`. The tag values come
from `0x005E36F0`, `0x005F1520` and `0x00B8D680`.

The array reader takes the count from the data for both ids, including the
fixed `int[4]` id 115. It does not use the element size word.

## Graphics array

STATIC. The roster actor builder `0x006ACC10` copies element `i` of id 101 to
actor appearance dword `i` through `0x00586870(i, value)`, for `i` from 0 to
the count. `0x00586870` writes `actor+0xAAC+4*i` and ignores an index of 28 or
more.

The 28 dwords are therefore in the same order as the live actor appearance.
The lane decoding is on the
[actor appearance path decoder](../actor/appearance-path-decoder.md). Index 0
is the base model and index 14 is the body gear.

The flag dword at `actor+0xB1C` does not come from the string. The builder
clears bit 1, takes bit 0 from `0x00443E40(7, 0x1E, 0)` and sets bit 2.

A count below 28 leaves the remaining actor dwords as they were.

## Which values the select screen uses

STATIC. These are the reads through the id getters that this page traced.

| Consumer | Ids |
| --- | --- |
| Slot flags `0x006AAF50` | 102 |
| Status writer `0x00884CB0` | 102 to 107, 110 to 112, 116 |
| Actor builder `0x006ACC10` | 100, 101, 102, 103, 104, 106, 107, 108, 109 |
| Record to draft copy `0x00861520` | 103, 107, 110, 111, 112, 114, 116 |
| Roster placement `0x006AD6E0..0x006AD6F2` | 107, to pick the tribe record |

The list consumer `0x0088E870` decodes each nonempty string into a per-slot
object at `B+0x3D74+8*key` (`0x0088E9A5..0x0088E9B8`), where `B` is the
BootupManager and `key` is slot `+8`. Roster placement reads that object. The
other rows decode the slot string again.

- The builder treats a zero `loginFlag` like an empty string. It stores `0xFF`
  at `B+0x3E98+slot` and builds no appearance.
- The draft copy takes the look fields from the actor dwords, so from id 101,
  and writes id 103 to draft `+0x78` and id 114 to draft `+0x79`. Roster
  placement calls it after the builder, at `0x006AD72A` through `0x00862370`.
- The displayed name, world and location come from the record, not from ids
  100, 108 and 109. The builder copies those three strings into locals. The
  use of the copies was not traced.
- No call to a getter for id 113 or 115 was identified.

## Empty, short and malformed strings

STATIC.

| Input | Behaviour |
| --- | --- |
| Empty string | Not decoded. `0x006AAF50` sets `0x80`, and `0x10` when slot `+4` is nonzero. The list consumer `0x0088E870` does not set `B+0x3DB4+key`, and while that byte is zero `0x00884CB0` returns without writing the panel. |
| Nonempty, decodes to no bytes | `0x005A6A90` throws a `char*` with the text `error`. |
| Decodes to fewer bytes than the layout | No length check. The readers continue past the decoded buffer. |
| Character outside the alphabet | Decoding ends there and the shorter result follows the rows above. |

The frames of `0x005A6A90`, `0x006AAF50`, `0x00884CB0`, `0x006ACC10`,
`0x0088E870` and `0x00861520` have no try block in their exception records.

A string length below 1 gives an empty string and moves the read position by
4 plus the signed length. A positive length copies one byte fewer and does not
check for the NUL. Neither reader compares a string length or an array count
with the data that is left.

The list parser also has no bound on the append. The slot vector starts at
slot `+0x2D0`, so text longer than `0x28F` characters overwrites it.

UNKNOWN. The visible result of an overread, of a negative array count and of
the uncaught throw.

## Record bytes +0x19 to +0x4F

The slot is a copy of the record from `+0x10`, so record `+0x19` is slot `+9`.

| Record | Slot | Width | Select screen use |
| --- | --- | ---: | --- |
| `+0x19` | `+0x09` | 1 | Bits `0x01`, `0x02` and `0x08` become [slot flags](../resource/character-select-restrictions.md#slot-flags). |
| `+0x1A` | `+0x0A` | 2 | No read identified. |
| `+0x1C` | `+0x0C` | 4 | Row key of the `_zoneParam` sheet, the source of the location line. |
| `+0x20` | `+0x10` | `0x20` | Character name, split at the first space. |
| `+0x40` | `+0x30` | `0x10` | World name, read as a NUL-terminated string (`0x00885164`, `0x006AD736`). |

The list parser also keys on record `+0x18`, and `+0x14` is the dword whose
zero value marks an empty slot
(INFERRED on the restrictions page).

STATIC. The world name has no bound other than its NUL. Without one inside 16
bytes the read continues into the appearance string.

### Location line

STATIC. In the BootupManager update, `0x006B1ECD..0x006B1EE5` registers the
`_zoneParam` holder `B+0x3CC4` and stores the result at `B+0x3D18`. For slot
`i`, `0x006B1EF0..0x006B1F7E` reads slot `+0x0C`, passes it to virtual `+0x3C`
and then `+0x18` of that object, calls virtual `+0x08` of the returned object,
reads column 0 of that result through `0x00C9A480` and stores the dword at
`B+0x3D1C+4*i`. A false result from `+0x3C` moves on to the next slot. A null
result from `+0x18` leaves the slot to be tried on a later update.
The status writer formats it as `@204/i{place}` when it is nonzero.

INFERRED. `+0x3C` tests that the sheet has the row key, and `+0x18` returns
the row once it is loaded.

## Retail capture check

CAPTURE. The one `0x000D` packet in `pcap-1.23b` `login.pcapng`, SHA-256
`28e06b54fe559870031f077f8549b9244caafa7e5177dbca08a7feae6c2b1b62`, was
decrypted with the functions in
`xivl-client-structs:tools/verify_lobby_character_list.py` and parsed with the
layout above. Its record shows:

- 328 characters in the URL-safe alphabet with one `=`, decoding to 245 bytes.
- The words `0x4C0`, `0x232327EA`, `0xE22222AA` and 2 at orders 1, 2, 11
  and 20.
- 233 bytes consumed by the layout, followed by 12 zero bytes.
- Array headers of 28 and 4 for id 101 and 4 and 4 for id 115.
- Zero bytes at record `+0x1A..+0x1B`, a nonzero dword at `+0x1C` and a NUL
  inside `+0x40..+0x4F`.

One record cannot show which bytes vary between characters or servers.
