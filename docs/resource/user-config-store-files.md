# User and system config store files

The client keeps its settings in three places on disk. The binary file
`config.sys` feeds the system store once at startup. Two encoded text files per
character, `game` and `ui`, feed the game store and the UI store at character
login and are written back at logout. A fourth store of the same family holds
character creation appearance slots in `.cmb` files. This page gives the
directories, the order, the encoding, the parser and serializer rules, the
failure arms and the save triggers.

The record model and the registered group, key, name, range and default lists are
on the
[user config store contract](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/user-config-store-contract.md).
The `config.sys` offset table is on
[config.sys consumers](../input/system-configuration-consumers.md).

## Input and method

Every address is a VA in retail `ffxivgame.exe` 1.23b, 15996808 bytes, image
base `0x00400000`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, except where
a row names `ffxivconfig.exe` (3471240 bytes, SHA-256
`e7646811abe7430471e8be2105b1a9da9c7596a62d43dc0f382eb3cb3ee2c977`).

Capstone decoded the cited ranges from the PE bytes. A byte scan of `.text`
found `rel32` calls and jumps, and a scan of all sections found absolute
references. An indirect or computed call would escape both scans. Class names
come from RTTI. The work is static and nothing was observed in a running client.

Labels: STATIC is read from instructions or data. INFERRED is a conclusion from
STATIC facts. UNKNOWN was not settled.

## Files

| File | Directory | Format | Read by | Written by the game |
| --- | --- | --- | --- | --- |
| `config.sys` | client root | binary, magic first | `0x00405C90`, at startup | no |
| `game` | `<root>\user\<ID>` | encoded text | `0x004B71F0`, real character ID | `0x004C72F0` |
| `ui` | `<root>\user\<ID>` | encoded text | `0x004B67E0`, real character ID | `0x004C71A0` |
| `<slot>.cmb` | `<root>\user\00000000` | encoded text | `0x00866A90` | `0x00866B70` |
| `<name>.cmb` | `<root>\user\00000000` | encoded text | nothing found | `0x00866B70`, see [named files](user-data-files.md#named-files) |

`<ID>` and `<slot>` are eight uppercase and eight lowercase hexadecimal digits
(`\user\%08X\` at `0x00F672E8`, `%08x.cmb` at `0x0104B980`).

The same startup routine also reads `config.lng` ([language
order](sqwt-form-locale-resolution.md#the-language-token)), `config.rgn`
([region](../net/lobby-service-account-list.md)) and `config.pad` ([controller
startup](../input/game-controller-startup.md#startup-readers)). The user macro
bank keeps files named `mcr%d` in the character directory through the same
resource module (`0x004B55F0` reads, `0x004C7A80` writes). Its format is on
[user data files](user-data-files.md#macro-file).

## Directories

STATIC. `0x00405210(out, beta)` builds a client directory.

1. It fails when the module directory string at `0x01323898` is empty or when
   `0x00454750` cannot obtain the Personal folder (special folder 5).
2. It appends `\My Games\` (`0x00F54C74`).
3. With `beta` nonzero it appends `FINAL FANTASY XIV Beta Version`
   (`0x00F54BCC`).
4. Otherwise it appends `FINAL FANTASY XIV LATEST` (`0x00F54C0C`) when
   `latest.txt` lies beside the running module (`0x00405080`), and
   `FINAL FANTASY XIV` (`0x00F54C40`) when it does not.

Startup `0x00402B30` stores the results in the system store S, which is Main
`+0x3A0`.

| Field | Content | Stored at |
| --- | --- | --- |
| S `+0x198` | directory with `beta` 0 | `0x00402C68` |
| S `+0x1EC` | directory with `beta` 1 | `0x00402C9B` |
| S `+0x240`, S `+0x294` | `beta` 0 directory plus `\screenshots` | `0x00402D29`, `0x00402D38` |

STATIC. `0x004B2DF0` publishes the process strings. It tests system group 2 key
0, `number_file`, whose registered default is 1 (`0x004B90CE`, tested at
`0x004B2E69`).

| Process string | `number_file` nonzero | `number_file` zero |
| --- | --- | --- |
| `0x0132CC48`, the user root | S `+0x198` (`0x004B2E8F`) | group 2 key 1, `root_path` (`0x004B2F6A`) |
| `0x0132CCA0`, the second user root | S `+0x1EC` (`0x004B2EA1`) | the same `root_path` |
| `0x0132CCF8` | S `+0x240` (`0x004B2EB3`) | S `+0x240` |
| `0x0132CD50` | S `+0x294` (`0x004B2EC5`) | S `+0x294` |

The registered default of `root_path` is `/app_home/d:/rapture` (`0x004B9128`).
INFERRED. Nothing found changes key 0, so a normal run takes the nonzero column.

STATIC. The path builder `0x0044AC40(out, key, name, flag)` returns
`root + "\user\%08X\" + name`. Flag 0 selects `0x0132CC48` and any other value
selects `0x0132CCA0` (`0x0044AC6A..0x0044AC84`). It has two callers. The read
request at `0x00C994F3` passes its own flag through. The write request at
`0x00C98E9B` always passes 0. So the Beta Version directory can only be read.

## Startup order

STATIC. The system store is constructed with its registered defaults by
`0x004B8640` before `0x00402B30` runs. That routine then works in this order.

| Step | Action | Address |
| ---: | --- | --- |
| 1 | Module directory, `platform_install_path`, client directories | `0x00402C25..0x00402C9B` |
| 2 | Language from `0x004055D0` | `0x00402D3D` |
| 3 | Group 0 key `0x19` override of the language | `0x00402D4E` |
| 4 | Region from `0x00405870` | `0x00402DA4` |
| 5 | `config.pad` through `0x004053A0` | `0x00402E67` |
| 6 | `config.sys` through `0x00405C90` | `0x00402E86` |
| 7 | Group 9 writes from the `config.sys` block | `0x0040321F..0x004034CC` |

STATIC. `0x004B2DF0` runs after step 7, so a screenshot directory from
`config.sys` is the one that gets published. It has no direct call. It is slot 0
of the `Application::Rapture` vtable `0x00F8CC1C`, which the constructor
`0x004B3B50` puts at Main `+0x34` (`0x0040178E`, `0x004B3B9C`). Startup calls
that slot at `0x0040354B` with S as the second argument.

### Group 0 key 0x19

STATIC. The record is the int `debug_language`, range 0 to 10, default 0
(`0x004B8ECA`). Startup reads it once, at `0x00402D4E`. A nonzero value minus 1
replaces the language with no range test, and 0 keeps the result of
`0x004055D0`.

STATIC. No writer of this key in the system store was found. The int setter
`0x00443DD0` has no direct call that passes group 0 and key `0x19` on S. The
calls with computed keys address the game store through `0x004D73C0`, the UI
store through `0x004B6E60`, or the creation record described below, whose own
group 0 key `0x19` is `rsc_start_city`. INFERRED. The override is always 0 in
this build, because the only generic loaders that could fill it have no caller
(see [routines with no caller](#routines-with-no-caller)).

`0x004055D0` itself is a selector, not a store routine. It returns byte 4 of
`config.lng` when the file holds at least 5 bytes and the byte is below 6, then
a registry value, then a value derived from the user LANGID.

## config.sys

STATIC. `0x00405C90(C)` first writes the defaults into the caller's block C,
then opens `\config.sys` (`0x00F54CB0`) below the `beta` 0 directory for
reading.

| Case | Result |
| --- | --- |
| No client directory, or `CreateFileW` fails (`0x00405E12`) | Defaults stay, returns 0, no file is created |
| Magic `0x20100706` | Converted fields, listed below |
| Magic `0x20101020` | Dwords `+0x04..+0x5C` and the UTF-16 string at `+0x60` |
| Magic `0x20120419` | As above plus the UTF-16 string at `+0xA0` |
| Any other magic | Defaults stay, returns 0 |

The caller ignores the return value.

STATIC. The reader trusts the file.

- The heap buffer is `0x1000` bytes and is zeroed (`0x00405E1D..0x00405E2B`).
  The result of `GetFileSize` goes straight into `ReadFile` with no bound
  (`0x00405E3F..0x00405E48`). INFERRED. A file above 4096 bytes overruns the
  buffer.
- The `ReadFile` result and count are not tested. A short file reads as zeros
  after its end, and those zeros replace the defaults when the magic is known.
- String copies run to the first NUL with no bound.
- No version other than the three magics and no field range is checked here.

STATIC. The `0x20100706` conversion copies file `+0x04..+0x18` to the same
offsets, sets C `+0x1C` to entry `file[+0x24]` of the table 7, 9, 2, 0, 4, 1
with no index check, and moves the rest as follows.

| File | C | File | C | File | C |
| ---: | ---: | ---: | ---: | ---: | ---: |
| `+0x1C` | `+0x24` | `+0x30` | `+0x34` | `+0x40` | `+0x48` |
| `+0x20` | `+0x28` | `+0x34` | `+0x38` | `+0x44` | `+0x4C` |
| `+0x28` | `+0x2C` | `+0x38` | `+0x3C` | `+0x48` | `+0x50` |
| `+0x2C` | `+0x30` | `+0x3C` | `+0x40` | | |

C `+0x20`, `+0x44`, `+0x54`, `+0x58`, `+0x5C`, `+0x60` and `+0xA0` keep their
defaults.

`ffxivconfig.exe` accepts the same three magics and applies the same conversion.
It is the program that writes the file, as a block of `0x2AC` bytes ([utility
settings](../input/config-utility-settings.md#dialog-handlers-and-non-controller-settings)).

### Store keys fed by config.sys

STATIC. Only group 9 of the system store receives values. The names are the
registered record names.

| Group 9 key | Name | Source | Rule |
| ---: | --- | --- | --- |
| 0 | `ambient_occlusion` | C `+0x30` | direct |
| 1 | `depth_of_field` | C `+0x34` | direct |
| 2 | `depth_of_field_event` | C `+0x38` | direct |
| 3 | `system_font_face` | C `+0x60` | only when C `+0x54` is nonzero, else empty |
| 4 | `system_font_size` | C `+0x58` | only when C `+0x54` is nonzero, else 0 |
| 5 | `system_font_bold` | C `+0x5C` | only when C `+0x54` is nonzero, else 0 |
| 9 | `low_layout_quality` | C `+0x20` | index into 20, 40, 60, 80, 100 |
| 10 | `scene_frame_rate` | C `+0x44` | index into 60, 30, 20, 15, 10 |

STATIC. `RaptureWorld` copies keys 0, 1 and 2 into three bytes, each 1 when the
key is nonzero.
[Post effect chain](post-effect-chain.md#configuration-switch) owns the first
two. Key 2 is read at `0x0060CC05` and stored at `+0xBA` (`0x0060CC0F`). Its
reader is `0x00832AB0`, which returns 1 only when `+0xBA` is nonzero and the cut
manager byte `+0x180` is set (`0x00832ADA..0x00832AF0`). That byte is set by the
[cut begin](cut-begin-viewport-and-clock.md). The only direct caller is
`0x0063EC79` in slot 13 of `RaptureCutPostEffectListener`, the depth of field
slot. A result of 1 leaves that slot before it copies the clip values
(`0x0063EC80`), so a cutscene's own depth of field clip has no effect.
UNKNOWN. Whether another instruction reads this byte. Other reads at displacement
0xBA exist in the program and were not matched to their objects.

The two table indexes are not range checked (`0x00403402`, `0x00403441`). A
value above 4 reads other stack words.

The range `0x004031EC..0x00403296` is the font part: the test of C `+0x54`, the
string write to key 3 and the int writes to keys 4 and 5. Startup writes no
value to `system_font_scale` (6), `system_font_antialias` (7), `menu_bar` (11)
or `low_spec_mode` (12), so they keep their registered defaults on this path.

STATIC. A nonempty string at C `+0xA0` replaces S `+0x240` (`0x0040351E`), which
later becomes `0x0132CCF8`. S `+0x294` and `0x0132CD50` keep the default
`\screenshots` directory. The string is the screenshot directory of
`ffxivconfig.exe`, and
[screenshot capture](../input/screenshot-capture-route.md) covers its use.

STATIC. `config.sys` never reaches the text parser, and no text file loader is
called for the system store. The only reference to the literal `\config.sys` is
the one in the reader (`0x00405DBA`), so no writer was found in the game.

## Encoding of the per-character files

STATIC. `0x00D358D0` writes byte `0xFF` and then every text byte XOR `0x73`. The
text has no terminator and no header. The file is one byte longer than the text.
`0x00D35930` reverses it when the first byte is `0xFF`, and returns -1 without
touching the buffer otherwise.

STATIC. The load callback ignores that return value (`0x004B85AD..0x004B85C0`).
INFERRED. A plain text file with no `0xFF` prefix is parsed as it stands.

STATIC. The callback decodes in place and passes the full file size to the
parser, not the decoded size. The decoded text is one byte shorter, so the
parser also sees the last raw byte of the file.

INFERRED. A file that ends with an encoded line feed is unharmed, because the
extra byte `0x79` becomes a line of its own that names no record. In a file with
no final line feed the extra byte joins the last field and turns a final int
into 0 by the number rule below.

## Load at character login

STATIC. `0x004D9980(id)` changes the current character ID at container W
`+0x1783C`. The same ID returns at once. The caller side and the sentinel are on
[state ID transition](../net/state-id-transition-helper.md). A changed real ID
runs these steps.

| Step | Action | Address |
| ---: | --- | --- |
| 1 | Game store, W `+0x17430`, name `game`, flag 0 | `0x004D9AA3` |
| 2 | UI store, W `+0x174C8`, name `ui`, flag 0 | `0x004D9AE3` |
| 3 | Macro bank, W `+0x998` | `0x004D9B00` |
| 4 | Current ID becomes the new ID | `0x004D9B11` |

Each store holds these fields.

| Store field | Meaning |
| --- | --- |
| `+0x0C` | Dirty byte |
| `+0x10` | Callback object given to the resource module |
| `+0x14` | Read completed, with or without success |
| `+0x15` | Text was parsed |
| `+0x18` | Resource module |
| `+0x1C` | Handle of the read or write in flight, 0 when idle |
| `+0x20` | Listener |
| `+0x28`, `+0x30` | Game store only: ID and name for the next save |

STATIC. The request clears `+0x14` and `+0x15`, calls module slot 3
(`0x00C99480`) and stores the handle. When `+0x1C` is nonzero the request is
skipped. The game store has already replaced `+0x28` and `+0x30` by then
(`0x004B7203`, `0x004B720D`). The caller ignores both results. The read itself
is asynchronous and runs in the [file
thread](resource-load-queue.md#queues-and-the-file-thread).

### Completion, missing file and defaults

STATIC. `0x004B8540(success, resource, cookie)` is slot 1 of the callback
tables.

1. With success and a nonnull buffer it decodes, parses and sets `+0x15` to 1.
2. In every case it releases the resource and clears `+0x1C`.
3. In every case it calls slot 1 of the listener at `+0x20`, when one is set,
   with the store, -1, -1 and the success byte.
4. In every case it sets `+0x14` to 1.

A missing, unreadable or short read reaches the same callback with success 0
([failed loads](resource-load-queue.md#missing-or-unreadable-file)). The store
then keeps the values it already had. After construction or after the sentinel
branch those are the registered defaults. A direct change from one real ID to
another runs neither the saves nor the resets, so the values of the earlier
character would remain. There is no message, no retry and no file creation on
this path. The first file appears at a later save.

INFERRED. A file of length 0 completes as a success. The short read test
compares 0 with 0 (`0x00C962EC`) and the allocator `0x009D1B35` does not return
a null pointer. The parser gets size 0, so no record changes and `+0x15` becomes
1.

STATIC. The game store keeps a snapshot of its defaults. The constructor ends
with a serializer call into the vector at `+0x84` (`0x004C7116`), and
`0x004B7250` parses that text back. The UI store has no snapshot and is
registered again by `0x004B6C60`.

## Parser rules

STATIC, `0x004448E0(text, size)`.

- Lines are split at LF. Fields are split at comma, TAB and LF. A run of
  separators counts as one, so an empty field disappears.
- A line whose first byte is `#` is skipped.
- The first field is matched to a record by exact name over all groups
  (`0x00444090`). An unknown name is ignored.
- The field count decides the action, as listed below. The record type is not
  compared.
- Lines are applied from the last to the first. The first line of a repeated
  name therefore wins.
- A record that no line names keeps its value.
- Registered ranges are not applied and the dirty byte is not set.

| Fields | Action |
| ---: | --- |
| 1 | String value becomes empty |
| 2 | String value is field 2, with bytes `0x02`, `0x03`, `0x04` turned into comma, LF, CR |
| 4 | Int value is field 4 in base 10. Fields 2 and 3 are not read |
| other | Line ignored |

STATIC. The base 10 routine `0x004555A0` reads from the last character towards
the first and stops at the first character that is not a digit. A `-` there
negates the value. There is no overflow test and the result wraps at 32 bits.

INFERRED. `12abc` gives 0 and `abc12` gives 12. A file with CR LF line ends
gives 0 for every int, because CR is the last character of the field.

So a damaged file is never rejected as a whole. Each line stands alone.

## Serializer rules

STATIC. `0x00444730` walks all groups and keys in ascending order and skips
unregistered records.

| Record | Line |
| --- | --- |
| Int | `%s,\t%d,\t%d,\t%d\n` with name, minimum, maximum, value (`0x00F6726C`) |
| String | `%s,\t%s\n` with name, value (`0x00F6727C`) |

Comma, LF and CR in a string value become `0x02`, `0x03` and `0x04` on a copy.
The parser never reads the range words back. Every registered record is written,
changed or not.

INFERRED. TAB is not replaced, and the parser splits at it. A string value with
a TAB inside does not survive a save and load.

## Save

STATIC. `0x004C71A0(id, name)` saves a store.

1. It returns 0 when `+0x1C` is nonzero. A save requested while a read or write
   is in flight is dropped, with no later retry.
2. It serializes the store. It does not test the dirty byte, the loaded byte
   `+0x15` or the completed byte `+0x14`.
3. It asks module slot 5 (`0x00C98E40`) for a buffer of text length plus 1,
   encodes into it and submits it through slot 4 (`0x00C99600`).
4. The completion `0x004B67B0` clears `+0x1C` and releases the resource. It does
   not look at the success byte and reports nothing.

`0x004C72F0` is the game store form. It supplies `+0x28` and `+0x30`.

| Trigger | Store | Call |
| --- | --- | --- |
| Character ID becomes the sentinel `0xC0000000` | UI, name `ui`, old ID | `0x004D9A18` |
| The same event | Game | `0x004D9A44` |
| Lua native `_saveUserConfig`, through `0x0075CBA0` | Game | `0x0075CBA9` |
| `ConfigWidget` slot 13 (`0x00500B80`, vtable `0x00F9E1BC`) | Game | `0x00500B90` |
| `0x004F6940`, with no direct reference found | Game | `0x004F694D` |

The UI store is saved only in the sentinel branch. INFERRED. Window positions
and other UI records changed in a session that ends without that branch are
lost. [Logout and title return](../net/logout-and-title-return.md) lists the
paths that reach it.

STATIC. The sentinel branch does its saves and resets in this order.

1. Macro bank save, only when its dirty byte is set (`0x004D99D9`), then the
   bank is cleared (`0x004D99E3`).
2. UI save (`0x004D9A18`), then the UI records are registered again
   (`0x004D9A30`).
3. `0x004D7D50` rebuilds the string group 2 key 9 `acquaintance` when the byte
   at `0x0132F818` is nonzero.
4. Game save (`0x004D9A44`), then the game defaults are restored (`0x004D9A4B`).
5. `0x004D6A50` sets game group 3 keys 0, 1, 2, 5 and 4 to 100.

INFERRED. The save buffers are filled before the call returns, so restoring the
defaults does not change what is written. When a new real ID arrives while a
store still has its write in flight, that store skips its read and the character
starts with default settings.

### Write method

STATIC. The write batch `0x00C96850` opens each target with mode `wb` in a first
pass (`0x00C9697F`). A second pass calls `0x00C96380` for each file. That
routine takes the parent directory, creates it recursively when it is absent
(`0x00C963EA..0x00C963FB`), and writes only when the file had opened. The state
becomes 5 when the full count was written and 6 otherwise. The file is truncated
and rewritten in place. There is no temporary file, rename or backup copy.

INFERRED.

- The open comes before the directory creation and is not repeated. The first
  save into a missing directory fails and leaves only the directory. A later
  batch can then create the file.
- Chat log pages use the same routine for [files below the character
  directory](log-module-page-store.md#log-files). A page written during the
  session therefore creates that directory before the logout saves.
- A crash or a full disk during the write can leave a truncated file. The next
  load applies the complete lines that remain. A line cut inside its last int
  sets that int to 0, because the extra raw byte ends the field.

## Character creation slots

STATIC. `0x00860A70` does not construct a store. It registers the records of
`Application::Main::Menu::Bootup::CharacterCreation::RegisterDataParam` (vtable
`0x0104C2F0`), a `0x138` byte object of the same store family. Its constructor
`0x008669F0` creates one group and calls `0x00860A70` (`0x00866A62`). The slot
load `0x00866CD0` calls it again for every slot (`0x00866CF9`), and `0x00862230`
calls it for the working record.

All 28 records are ints in group 0. The maximum is `0x7FFFFFFF` and the default
is 0 unless the table says otherwise.

| Key | Name | Key | Name |
| ---: | --- | ---: | --- |
| 0 | `version` | 14 | `appearancetype_facenose` |
| 1 | `rsc_tribe`, max 255, default 1 | 15 | `appearancetype_facemouth` |
| 2 | `appearancetype_size` | 16 | `appearancetype_facejaw_special` |
| 3 | `appearancetype_voice` | 17 | `appearancetype_facecheek` |
| 4 | `appearancetype_skin` | 18 | `appearancetype_faceoption1` |
| 5 | `appearancetype_hairstyle` | 19 | `appearancetype_faceoption2` |
| 6 | `appearancetype_haircolor` | 20 | `main_skill`, max 255, default 3 |
| 7 | `appearancetype_mesh` | 21 | `equip_set`, max 255 |
| 8 | `appearancetype_hairoption2` | 22 | `guardian`, max 255, default 1 |
| 9 | `appearancetype_eyecolor` | 23 | `birth_month`, max 255, default 1 |
| 10 | `appearancetype_facetype` | 24 | `birth_day`, max 255, default 1 |
| 11 | `appearancetype_facebrow` | 25 | `rsc_start_city`, max 127, default 1 |
| 12 | `appearancetype_faceeye` | 26 | `world_id`, max 65535 |
| 13 | `appearancetype_faceiris` | 27 | `actual_template_index`, max 255 |

STATIC. The files use the same encoding, parser and serializer. The character
key is 0.

- `0x00866A90(slot, flag)` requests `%08x.cmb` through `0x004B67E0`. Flag 1
  reads the Beta Version directory.
- `0x00866B70(name)` sets the version to 1, copies the fields into the records
  and saves `<name>.cmb` through `0x004C71A0` (`0x00866BC7`). The name is a slot
  number as `%08x` (`0x00868F92`) or a name built from strings (`0x006AD8E6`).
- `0x00861740` copies a loaded slot into use only when its `version` record is
  nonzero. A missing file leaves 0 there, so the slot stays empty.
- The holder `0x00866BF0` owns eight slots, numbers 0 to 7, and one working
  record. The boot command `0x31` (`0x006B2005`) loads all eight slots from the
  main directory.
- The boot command `0x32` (`0x006B2069`) imports old slots. It loads all eight
  from the main directory, then requests the ones still empty from the Beta
  Version directory. The second request also registers the filled slots again,
  which sets their version field to 0 (`0x00866CEF..0x00866D00`). The command
  then saves the slots with a nonzero version (`0x00868FC0`). INFERRED. Only
  imported slots are written, and slots found in the main directory are empty in
  memory afterwards.

## Routines with no caller

STATIC. These three `Sqex::Misc::Config` routines have no `rel32` reference and
no absolute reference in the image.

| Routine | Behaviour |
| --- | --- |
| `0x00443ED0(path)` | Returns 1 with no file when the dirty byte is 0. Otherwise writes plain text with mode `wt`, two `#` header lines and one line per record, and clears the dirty byte. Returns 0 when the open fails. It replaces comma, LF and CR in the live string records, not in a copy |
| `0x00444230(tokens)` | Reads a vector of strings. A token that names a record takes the next token as its value and sets the dirty byte. A last name with no value is ignored |
| `0x00444390(path)` | Reads a plain text file with mode `rt`. Lines apply forward, so the last line of a name wins. The int field accepts `0x` hexadecimal, `0b` binary and leading 0 octal |

INFERRED. The dirty byte has no effect on any reachable save.

## Local file layout check

A set of files from an installed client agrees with the rules above. Only sizes,
magics, the first byte, the last byte and field counts were inspected.
`config.sys` holds 684 bytes, which is `0x2AC`, with magic `0x20120419`. Every
`game`, `ui` and `.cmb` file starts with `0xFF`, and its last byte decodes to
LF. Every decoded line has two or four fields.

## Open

- UNKNOWN. Whether anything reaches `0x004F6940`.
- UNKNOWN. What sets system group 2 key 0 to 0, if anything does.
- UNKNOWN. Whether some indirect call reaches the three routines with no caller.
- UNKNOWN. Whether a session changes directly from one real character ID to
  another. Ten of the eleven direct callers of `0x004D9980` pass the sentinel.
- The failed first save into a missing directory follows from the static order.
  It was not observed.