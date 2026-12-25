# User data files: macros, creation saves and their encoding

The client keeps its per-user data in small files under one `user` directory.
Macros, settings and creation saves all use the same light byte encoding, with
no checksum. This page gives the full layout of the macro file, the two naming
rules and the field map of the `.cmb` creation saves, and the exact rules of
the two string codecs in the binary. `ShuffleString` protects no user file.

Three results matter most:

- `.cmb` files are character creation settings, not macros. Macros are in
  `mcr0`, which has no suffix.
- A macro file that fails to parse resets all 100 macros. A damaged settings
  or creation file loses only its damaged lines.
- The traced paths write these files on the local disk only. Creation values
  reach the server only after the player confirms a new character.

## Input and method

| Item | Identity |
|---|---|
| Executable | `ffxivgame.exe`, FINAL FANTASY XIV 1.23b, `2012.09.19.0001` |
| Size | 15996808 bytes |
| SHA-256 | `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9` |
| Image base | `0x00400000`, all addresses below are VAs |
| Tools | Capstone x86-32 disassembly, raw PE dword reads, `config/ffxivgame.rtti.json`, `config/ffxivgame.vtable_slots.jsonl` |
| File sample | User files written by a 1.23b client. Only names, sizes, line shapes and record names were used |

`STATIC` is read from instructions or data. `INFERRED` is a consequence of
static facts. `MEASURED` comes from the file sample. `UNKNOWN` was not settled.
The analysis did not observe a running client.

## Files

`<root>` is the client directory in the user's documents folder. Its rule and
the Beta Version root are under
[directories](user-config-store-files.md#directories). `<ID>` is the character
ID as eight upper case hex digits.

| File | Content | Encoded | Owner of the rules |
|---|---|---|---|
| `<root>\user\<ID>\game` | Game settings text | yes | [Config store files](user-config-store-files.md) |
| `<root>\user\<ID>\ui` | Window settings text | yes | [Config store files](user-config-store-files.md) |
| `<root>\user\<ID>\mcr0` | 100 macros | yes | [Macro file](#macro-file) |
| `<root>\user\<ID>\log\<page>.log` | Chat lines | no | [Log files](log-module-page-store.md#log-files) |
| `<root>\user\00000000\<slot>.cmb` | Creation save slot | yes | [Creation saves](#creation-saves) |
| `<root>\user\00000000\<world>_<surname>_<forename>.cmb` | Appearance of an existing character | yes | [Named files](#named-files) |

No file in the table has a magic, a size field for the whole file or a
checksum. Only the `.cmb` record set has a version value.

## Encoding

### SimpleString

STATIC. `Sqex::Crypt::SimpleString` has vtable `0x00F90A40`. Slot 1 encodes
(`0x00D358D0`) and slot 2 decodes (`0x00D35930`). The function `0x004D0850` is
only its constructor. Both routines take source, source length, destination and
destination capacity.

| Step | Encode | Decode |
|---|---|---|
| Refusal, returns -1 | Source is null, or its first byte is already `0xFF` | Source is null, or its first byte is not `0xFF` |
| Null destination | Returns length plus 1 | Returns length minus 1 |
| Work | Writes `0xFF`, then every source byte XOR `0x73` | Writes every byte after the first XOR `0x73` |
| Destination too small | Returns -2, with the part that fitted written | The same |
| Success | Returns length plus 1 | Returns length minus 1 |

A refused decode leaves the buffer unchanged. Decoding in place is safe because
the output runs one byte behind the input.

STATIC. These are all the direct uses found.

| Data | Encode call | Decode call |
|---|---|---|
| `game`, `ui` and `.cmb` text | `0x004C726C` | `0x004B85AD` |
| Macro file | `0x004C801C` | `0x004BBA7E` |
| Lua chunk with an `rle` header | none | `0x00CF4753` |
| [Static actor container](static-actor-registry.md) with the magic `sane` | none | `0x00792DB6` |
| Sheet string cells | none | `0x00C9A4F8`, `0x00C9A51E` |

The last three are installed game data and not user files. The Lua header is on
[LPB format](../script/lpb-format.md).

STATIC. The two user file readers ignore the decode result
(`0x004B85AD..0x004B85C0`, `0x004BBA7E..0x004BBA90`). INFERRED. A plain file
that does not start with `0xFF` is therefore accepted as it stands.

### ShuffleString

STATIC. `Sqex::Crypt::ShuffleString` has vtable `0x01108BE0`. Slot 1 encodes
(`0x00D40F30`) and slot 2 decodes (`0x00D41010`). The encoder has no direct
caller. The only direct decode call is `0x00C98B02`, in the resource callback
`0x00C98A90` of `Component::Excel::ExcelModule`. It decodes installed sheet
definitions ([class text source](../script/actor-base-text-source.md)). No traced
user file passes through this class.

STATIC. The encoded form is the body followed by the byte `0xF1`. With `n` the
body length, `0x00D40EF0` derives two 16-bit keys:

```text
k0 = (7 * n) mod 65536
k1 = NOT ((k0 + 1) >> ((k0 / 3) AND 3)), low 16 bits
```

The division drops the remainder. Decoding runs these steps.

1. Return -1 when the source is null or its last byte is not `0xF1`. Return `n`
   when the destination is null. Return -2 when `n` exceeds the capacity.
2. Copy the body when source and destination differ.
3. Exchange bytes `0` and `n-1`, then `2` and `n-3`, and so on, while the first
   index is below the second (`0x00D40EC0`).
4. XOR the little endian 16-bit words at offsets 0, 4, 8 and so on with `k0`,
   and the words at 2, 6, 10 and so on with `k1`.
5. When `n` is odd, XOR the last byte once more with the low byte of `k1`.

For an odd `n` the last word of step 4 starts at the last byte. That byte takes
the low byte of the key, and the byte after the body is touched as well.

INFERRED. For an odd `n` the last byte ends as follows. With `n mod 4` equal to
3 the two `k1` steps cancel and the byte is not changed. With `n mod 4` equal
to 1 it is changed by the low bytes of both keys.

STATIC. The encoder refuses a source whose last byte is `0xF1`. It applies the
word steps, then stores the last source byte XOR the low byte of `k1` when `n`
is odd, then the trailer, then the exchange. The output is `n + 1` bytes.

INFERRED. With an odd `n` the encoder matches the decoder only when it works in
place, because the last source byte then already holds the word XOR. With a
separate destination the last byte does not return to its value after a decode.
A model of both routines gave this result for every length from 1 to 199. A tool
that writes such data must invert the decode rule.

## Macro file

STATIC. The owner is `Application::Misc::RaptureMacroModule`, whose resource
callback table is `0x00F90A30`. It lies at offset `+0x998` of the element
container. The record fields and the script functions that edit them are on the
[desktop state contract](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/desktop-state-native-contract.md#user-macro-natives).

| Bank offset | Content |
|---:|---|
| `+0x04` | Resource module |
| `+0x08` | Text module |
| `+0x0C` | Load finished, with or without success |
| `+0x0D` | Dirty |
| `+0x0E` | File number |
| `+0x10` | Character ID for the path |
| `+0x14` | 100 records of `0x3A0` bytes, 5 books of 20 |

### Name

STATIC. The name is `mcr%d` with a decimal file number (`0x00F8D640` for
reading, `0x00F8D65C` for writing). The only load call passes 0 (`0x004D9B00`),
and the load callback stores that number at `+0x0E` for the next save. So the
name is always `mcr0`.

### Layout

STATIC, writer `0x004C7A80` and reader `0x004BB840`. After decoding, the file is
a stream of entries with no header, no count and no version.

| Entry offset | Size | Content |
|---:|---:|---|
| 0 | 1 | Tag, an ASCII letter |
| 1 | 2 | Payload length, unsigned, little endian |
| 3 | length | Payload, with its final zero byte counted |

Each macro is exactly 12 entries in this order:

| Entries | Tag | Payload |
|---:|---|---|
| 1 | `T` | Title, UTF-8 with a final zero |
| 1 | `I` | Icon number as `%07X` text with a final zero, length 8 |
| 10 | `L` | One macro line each, UTF-8 with a final zero |

The 100 macros follow in index order, book 1 first. An empty title or line is an
entry with length 1. Texts can hold the client's `0x02 .. 0x03` text tokens.

INFERRED. A file with every macro empty holds 100 times 55 bytes plus the lead
byte, 5501 bytes. The file size is always 1 plus the stream length.

MEASURED. The sample holds no macro file. This layout comes from the writer and
the reader alone.

### Save

STATIC. `0x004C7A80(force)` returns at once when the dirty byte and `force` are
both 0. Otherwise it writes the whole bank. It never clears the dirty byte, does
not test the load byte `+0x0C` and returns 1 in every case.

| Trigger | Call |
|---|---|
| Character ID becomes the sentinel `0xC0000000` | `0x004D99D9` |
| Script function `_saveUserMacro` | `0x0075CCDB` |
| `UserMacroEditWidget` slot 13, `0x004FFC00` | `0x004FFC12` |

All three pass `force` 0. The three script setters for title, icon and line set
the dirty byte. In the sentinel branch the bank is reset by `0x004B54C0` after
the save.

INFERRED. A session that never edits a macro writes no macro file. After the
first edit, every later trigger in that session writes the file again.

The write itself has the limits of the shared
[write method](user-config-store-files.md#write-method): it truncates in place,
keeps no backup and loses a first save when the directory does not exist.

### Load

STATIC. `0x004B55F0(number)` requests the file and `0x004BBA10` receives it.

1. On success with a buffer it decodes in place and parses the result.
2. When the parser returns false, `0x004B54C0` sets every icon to 0 and empties
   every title and line.
3. In every case, also after a failed read, it sets `+0x0C` to 1 and `+0x0D` to
   0 and stores the file number at `+0x0E`.

A missing file leaves the bank as it is, which is empty after the reset at the
sentinel. There is no message.

STATIC. The parser applies these rules.

| Case | Result |
|---|---|
| Tag is not `T` where a title is due, or not `I` where an icon is due | Returns false, so the whole bank is reset |
| Tag is not `L` where a line is due | That line is emptied and the read position stays |
| Text is not well formed (`0x00445070`), see below | That title or line is emptied |
| Title longer than 60 bytes, line longer than 300 bytes | Cut to the longest prefix of whole characters and tokens that fits |
| Icon | Read as base 16 text up to its zero byte |
| Next entry would start at or past the end | The read position stays |
| Data after macro 100 | Ignored |

Well formed means strict UTF-8, without overlong forms, surrogates or values
above `0x10FFFF`. A token is accepted only in the form `0x02 0x2E n .. 0x03`,
where `n` counts itself and the bytes before the final `0x03`. Any other token
type makes the whole text fail.

The limits are `0x3C` and `0x12C`, passed at `0x004BB8D4` and `0x004BB969`. The
cut is slot 7 of the text module table `0x01108F70` (`0x00C9EF40`). The length
field moves the read position only. Text is read up to its zero byte, not up to
the length.

INFERRED. These cases follow from the table.

- A file cut inside macros 1 to 99 fails at the next title tag and loses every
  macro.
- A file cut inside a line of macro 100 is accepted. The cut line is read again
  for each remaining line.
- A line text whose zero byte is missing is read past its entry.
- An empty bank is needed for a clean load, because the text copy appends to the
  target string (`0x00447950`). The sentinel branch supplies it. A change from
  one real character ID to another without the sentinel would join old and new
  texts.

## Creation saves

STATIC. A creation save is one
`Application::Main::Menu::Bootup::CharacterCreation::RegisterDataParam` object
(vtable `0x0104C2F0`). It is a config text store with one group of 28 int
records. The record names, ranges and defaults are under
[creation slots](user-config-store-files.md#character-creation-slots), and the
line format is under
[serializer rules](user-config-store-files.md#serializer-rules).

MEASURED. Every sampled `.cmb` file starts with `0xFF` and decodes to 28 lines of
four fields, each ended by LF, in the registered key order. Sizes were 1000 to
1003 bytes. The size varies only with the number of digits in the values.

### Fields

STATIC. `0x00861740` copies records to fields after a load and `0x00861910`
copies fields to records before a save. Neither tests a range.

| Record key | Field offset | Field type |
|---:|---:|---|
| 0 `version` | `+0x24` | u32 |
| 1 `rsc_tribe` | `+0x2C` | u8 |
| 2 to 19, the `appearancetype_` records | `+0x30..+0x74`, step 4 | u32 |
| 20 `main_skill` | `+0x78` | u8 |
| 21 `equip_set` | `+0x79` | u8 |
| 22 `guardian` | `+0x7A` | u8 |
| 23 `birth_month` | `+0x7B` | u8 |
| 24 `birth_day` | `+0x7C` | u8 |
| 25 `rsc_start_city` | `+0x7D` | i8 |
| 26 `world_id` | `+0x80` | u16 |
| 27 `actual_template_index` | `+0x7E` | i8 |

The dword at `+0x28` is set to 0 by every save (`0x00866B9D`) and is not in the
file. The owner object holds the working record at `+0x0C` and the eight slot
records at `+0x10..+0x2C`.

### Version rule

STATIC. Every save sets `version` to 1 (`0x00866B96`). A load accepts any nonzero
`version` and copies the fields. With 0 the slot stays empty (`0x00866D4C`). A
missing file, or a file without a readable `version` line, leaves the default 0.
There is no other check of the file.

INFERRED. Values out of range are accepted. A u8 field keeps the low 8 bits of
the number in the file.

### Slot files

STATIC. The slot name is the slot number, 0 to 7, as `%08x` (`0x0104B978`,
function `0x00861AD0`). `0x00861B90` appends the suffix through `%s.cmb`
(`0x0104B980`). The character ID of the path is always 0.

- `0x00866CD0(flag)` sets all eight slots back to the defaults and requests their
  files. With `flag` 1 it reads the Beta Version root and sends no request for a
  slot that was filled. The reset still clears that slot in memory.
- `0x00866D30` returns true once all eight reads have finished. A missing file
  counts as finished.
- `0x00868F50(slot)` saves the working record. The save command calls it at
  `0x006B1FF4` through `0x00868FF0`.
- `0x00868FC0` saves every filled slot. The import of slots from the Beta Version
  root (boot command `0x32`) makes this call after its reads (`0x006B20E2`).

INFERRED. Because of the reset, the import saves only the slots that came from the
Beta Version root. It does not write the older main files again. The one sender
found for command `0x32` (`0x0088BD1F`) sends command `0x31` next
(`0x0088BD3F`), which reads all eight main files again.

The save form that shows the slots is `CharacterSave.form`, loaded by
[SaveSelectionLoader](../input/sqwt-creation-pointer-joins.md).

### Named files

STATIC. The character select handler `0x006AD530` writes a second kind of file.
In the arm at `0x006AD6A9` it fills the working record from the selected list
entry (`0x00862370`, then `0x00861520`) and saves it under this name
(`0x006AD8E6`):

`<world name>_<surname>_<forename>.cmb`

The world name is the string at `+0x30` of the list entry. The character name at
`+0x10` is split at its first space (`0x006A9230`). The two separators are the
literals at `0x00FD2404` and `0x00FD2408`.

STATIC. The arm runs only when all of these hold.

- No read or write of the working record is in flight (`0x00862350`).
- The status word tested at `0x006AD6BC` is neither 1 nor 5.
- The byte at menu `+0x3DB4` plus the list index is nonzero.

INFERRED. Nothing reads these files back. `0x00861B90` has two callers, the slot
load and the save, and the load passes slot numbers only.

MEASURED. The sample holds slot files and named files side by side in
`user\00000000`. Both kinds have the same record names in the same order. Every
named file has three name parts. The sample cannot confirm the order of the two
character name parts, which is STATIC.

## Client data and server data

| Data | Leaves the client |
|---|---|
| Macros | Not by the traced file paths. The bank has no traced link to a packet |
| `game`, `ui` | Not as files. What single settings do is on the pages of their consumers |
| Named `.cmb` files | No. They are copies of data that the lobby sent |
| Slot `.cmb` files | Only after use, as described below |

STATIC. The decision step calls `0x00861210` at `0x00865A71`. That routine copies
the working record into `CharaMakeData`, and the
[make request](../net/lobby-chara-make-blob.md) carries it. The other call of
`0x00861210` is in `0x00862240`, which has no direct caller.

INFERRED. A server never receives a `.cmb` file. It receives values that may
have come from one, so it must check them itself. The client does not check
loaded values against the
[creation menus](character-creation-field-values.md).

## Reproduction

Read the vtables `0x00F90A40`, `0x01108BE0`, `0x00F90A30` and `0x0104C2F0`.
Disassemble the codecs `0x00D358D0`, `0x00D35930` and `0x00D40EC0..0x00D410BC`,
the macro functions `0x004B54C0..0x004B568B`, `0x004BB840`, `0x004BBA10` and
`0x004C7A80`, and the creation functions `0x00861740`, `0x00861910`,
`0x00861AD0`, `0x00861B90` and `0x00866B70..0x00866D70`. To check a creation file,
drop the first byte, XOR the rest with `0x73` and compare the 28 names.

## Open

- UNKNOWN. How a macro file from a client session looks. No sample was available
  to test the layout.
- UNKNOWN. Whether an indirect call reaches `0x00862240` or the `ShuffleString`
  encoder.
- UNKNOWN. The meaning of status values 1 and 5 in the named file arm, and which
  event sets the byte at menu `+0x3DB4`.
- UNKNOWN. Whether any path changes from one real character ID to another
  without the sentinel, which would join macro texts.
- UNKNOWN. Whether a macro load can start while the last macro save is still
  queued, and what it then reads.
- UNKNOWN. How the save form turns a chosen slot into the working record.
- The setters of the macro dirty byte were found by direct calls only.
