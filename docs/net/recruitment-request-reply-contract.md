# Recruitment requests and replies

Map `0x01C3` through `0x01C8` are the six recruitment operations of the
native module that drives the `PcMatching` widgets. This page records each
payload, the send gates, what the client does with every reply field, and the
values the retail scripts put on the wire.

## Inputs and tiers

Retail `ffxivgame.exe` 1.23b, 15996808 bytes, image base `0x00400000`,
SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Addresses are VAs, read with Ghidra CLI decompilation and disassembly.

| Script or resource | SHA-256 |
| --- | --- |
| `widget/pcmatchingeditwidget.lua` | `6944f874d7d4caa57c8b50d48512041c649d33ba1f27f04a6353c5c2ddb8e07f` |
| `widget/pcmatchingfindwidget.lua` | `972e7bbd07c221af78243631c6d88e801a7a5ecd856f3c9f2672a858461c0b8c` |
| `widget/pcmatchingviewwidget.lua` | `29e75206c8e4de071b6a66bf69c779846e9153d0d19315c2c1685ca32e44cced` |
| `widget/partyrootwidget.lua` | `c946473b4adac714203f7d5cb171d1d353ff4fb48e8c912a24527fd9b7e1a72f` |
| `client/sqwt/widget/PcMatchingEditWidget.form` | `ef305640e52cacb342613e419f9231ba0d8297553c2c655429952b0b563c54cb` |
| `client/sqwt/widget/PcMatchingFindWidget.form` | `3863f79890fc2a012a6d6c330a1ca74c72daac8f571fc7f1c98b261e601fd89d` |
| `csv/xtx__text_ui.csv` | `23762a422118d99c4144a48b3495c52511b1b1b865e4fc50fdc61a973e3c6ece` |

The script digests match `xivl-client-scripts:manifests/scripts.json`. The
forms were decoded with `xivl extract-resource --as sqwt` from `xivl-tools`.
The CSV digest is the one pinned by `xivl-client-data:manifests/tables.json`.

STATIC means instructions or data, SCRIPT means recovered Lua, MEASURED means
decoded resource bytes, INFERRED and UNKNOWN as usual. Offsets are application
offsets, which start at IPC `+0x10`. Integers are little-endian. No client ran,
and no capture of these six opcodes is cited.

The framing, dispatcher `0x004CE190` and several field locators are also in
`xivl-client-structs:docs/search-recruitment-wire-contract.md`. The `0x01C3`
application layout is also struct `BCS-S-0356` in
`xivl-client-structs:manifests/structs.json`. Script behavior is also covered by
`xivl-client-scripts:docs/party-recruitment-edit-flow.md` and
`xivl-client-scripts:docs/party-recruitment-search-filters.md`. Related pages
are [PartyRootWidget edit-state entry](party-root-edit-state-entry.md),
[current recruitment member counts](current-recruitment-member-count.md) and
[Map 0x01C8 caller inputs](recruitment-1c8-caller-inputs.md).

## One operation word

STATIC. All six operations share the dword at `A+0x10` of the operation
object A. The word is not private to them. For example, the consumer at
`0x004B6030`, reached through the same dispatcher and object, stores `0x1C`
there. A builder sends only while it is 0, and sets its request value only
after `0x004E0240` returns true. Each builder also needs a nonzero pointer
from `0x004D7460`. Each consumer writes its reply value without reading the
old one.

| Opcode | Builder | IPC length | Application bytes | Sent sets | Consumer | Reply sets |
| --- | --- | ---: | ---: | ---: | --- | ---: |
| `0x01C5` | `0x004B7990` | `0x18` | 8 | 1 | `0x004B5EF0` | 2 |
| `0x01C3` | `0x004B7A20`, `0x004CFD10` | `0x1D0` | 448 | 3 | `0x004C9B20` | 4 |
| `0x01C4` | `0x004B7AD0` | `0x18` | 8 | 5 | `0x004C9B70` | 6 |
| `0x01C8` | `0x004B7B60` | `0x18` | 8 | 7 | `0x004C9BB0` | 8 |
| `0x01C7` | `0x004B7C10`, `0x004CFDA0` | `0x48` | 56 | 9 | `0x004B5F50` | 10 |
| `0x01C6` | `0x004B7CC0` | `0x28` | 24 | 11 | `0x004C9D60` | 12 |

Ordering requirements that follow (STATIC for the instructions, INFERRED for
the consequences):

- An unsolicited reply overwrites the word. A value that no visible window
  waits for blocks every later send until a reset.
- The per-frame step `0x004CDE10` resets the word to 0 when a window in the
  module's entry table is found, is not visible and has an entry state other
  than 1. The table also holds non-recruitment windows
  ([entry table](party-root-edit-state-entry.md#entry-table)). A reply that
  arrives after that reset still writes its storage and its reply value.
- No timeout for a pending value was found in the step or the handlers.
- A handled `0x01C3` or `0x01C4` reply, whatever its byte, and a `0x01C6`
  reply of 1 re-arm the PartyRoot entry, which sends `0x01C5` again while the
  window is visible. INFERRED: that answer should already reflect the change.

## Result bytes and text ids

STATIC for the branch, MEASURED for the English column of the text row.
`0x004C7710` emits the row from `xtx/_text_ui`. Where it renders is UNKNOWN.

| Reply | Byte | Value 1 | Any other value |
| --- | --- | --- | --- |
| `0x01C3` | `+0x00` | 2951 (`0xB87`), "Now recruiting..." | 2952 (`0xB88`), "Unable to accept recruitment." |
| `0x01C4` | `+0x00` | 2953 (`0xB89`), "Recruitment ended." | 2954 (`0xB8A`), "Unable to end recruitment." |
| `0x01C8` | `+0x1E0` | no text, details stored | 2955 (`0xB8B`), "Unable to retrieve recruitment details." |
| `0x01C6` | `+0x00` | no text | only 0 emits 2957 (`0xB8D`), "Unable to accept recruitment." |

Text 2956 (`0xB8C`), "Recruitment has already ended.", has no result byte. It
follows a `0x01C5` reply whose key pair is zero. The View window's own path
emits it every time. The PartyRoot path emits it only while the byte `A+0x80`
is 1, which the `0x01C3` consumer stored, and then clears that byte.

The window handlers do not branch on the `0x01C3` or `0x01C4` byte. After
either reply they write operation signal 4 (success), clear `A+0x10` and
re-arm PartyRoot, whatever the byte was. Only the text differs.

## `0x01C5` own-recruitment query

STATIC. The request holds a zero u32 at `+0x00`. `+0x04..+0x07` have no local
write.

The consumer reads these reply fields:

| Offset | Type | Use |
| ---: | --- | --- |
| `+0x00` | u32 | `A+0x88`, first word of the `0x01C8` key |
| `+0x04` | u32 | `A+0x8C`, second word of the key |
| `+0x08` | u32 | `A+0x90`. No reader was found in the handlers named here |
| `+0x0C` | u8 | `A+0x94`, mode selector |
| `+0x0D` | u8 | Must equal 1, else the four stores above are zeroed |

PartyRoot turns this into `Button_PcMatching_Edit.IntData.Value3`: 0 when the
key pair is zero, 2 when the mode byte equals 1, else 1. SCRIPT:
`PartyRootWidget` opens the Edit window for 0, the View window in mode 1 for 1
and in mode 2 for 2. Mode 1 offers Close (text 2932). Mode 2 offers End
Recruitment (2930), which leads to `0x01C4`. INFERRED: byte `+0x0C` is 1 when
the player is the recruiter.

## `0x01C3` posting

STATIC. `0x004BBEA0` zero-fills a `0x1C0`-byte source record and fills it from
the editor controls when `A+0x10` is 0 and `Button_Operate.IntData.Value2` is
3. The builder `0x004CFD10` copies the first `0x1BC` bytes of it into the
application data.

| Offset | Type | Source |
| ---: | --- | --- |
| `+0x000` | u32 | purpose, `ComboBox_Purpose.IntData.Value2` |
| `+0x004` | u32 | place, `ComboBox_Place.IntData.Value2` |
| `+0x008` | u32 | `ComboBox_GLName.IntData.Value2` |
| `+0x00C + 0x0C*i` | u32 | group i skill category, `ComboBox_Skill_N.IntData.Value2` |
| `+0x010 + 0x0C*i` | u32 | group i class or job, same control, `Value3` |
| `+0x014 + 0x0C*i` | u8 | group i rank from, `CustomControl_RankFrom_N.Value` |
| `+0x015 + 0x0C*i` | u8 | group i rank to |
| `+0x016 + 0x0C*i` | u8 | group i requested people, `CustomControl_NumberOfPeople_N.Value` |
| `+0x017 + 0x0C*i` | u8 | zero |
| `+0x03C` | 384 bytes | comment |
| `+0x1BC` | 4 bytes | no write by the builder |

Groups i are 0 through 3, so `N = i + 1`, and all four are always sent. Byte
fields are the low byte of a base-10 parse.

### Comment length

MEASURED. `TextBox_Comment` declares `MaxLength="360b"`, so the editor limit
is 360 (`0x168`) bytes. STATIC. The wire field is `0x180` bytes. `0x004BC365`
converts the text through `0x00C99E40`, and the copy at `0x004BC3A3` runs only
when that succeeds and the converted length, without its terminator, is below
`0x180`. It copies that many bytes. Otherwise the whole field stays zero. So `0x168` is the input limit and `0x180` is the field
and copy bound. Whether conversion can grow a 360-byte input past `0x17F` is
UNKNOWN, as is the converted encoding.

### Purpose 99

SCRIPT. Purpose 99 is "Seek Invite". The editor writes the main-skill category
in groups 0 and 1, the current main skill in group 0, the main class or job in
group 1, rank from = level + 100, rank to = 200 and one person in each of
those two groups. Groups 2 and 3 have zero people. See
`xivl-client-scripts:docs/party-recruitment-edit-flow.md`. For other purposes
the script turns unselected purpose, place, GL name and skill controls into 0.
When `work.view` is 30 it then moves the GL name value into the purpose
control and writes 0 to the GL name.

## `0x01C4` withdraw

STATIC. A zero u32 at `+0x00`, `+0x04..+0x07` unwritten. It is sent from the
View window's own-recruitment path when `Button_Operate.IntData.Value2` is 3.
The reply is one result byte at `+0x00`.

## `0x01C7` search

STATIC. `0x004BD170` zero-fills a `0x38`-byte record.

| Offset | Type | Source |
| ---: | --- | --- |
| `+0x00` | u32 | `ComboBox_Purpose.IntData.Value2` |
| `+0x04` | u32 | `ComboBox_Place.IntData.Value2` |
| `+0x08` | u32 | skill category, `Label_Rank.IntData.Value0` |
| `+0x0C` | u32 | class or job, `Label_Rank.IntData.Value1` |
| `+0x10` | u8 | level, `Label_Rank.IntData.Value2` |
| `+0x11` | u8 | skill selector mode, `ComboBox_Skill.IntData.Value2` |
| `+0x12` | 32 bytes | recruiter name filter |
| `+0x32` | 6 bytes | no write by the builder |

The reader switches on the mode byte. Modes 0, 1 and 2 all read the same two
`Label_Rank` values. Any other mode leaves `+0x08` and `+0x0C` zero. The words
at `+0x08` and `+0x0C` are therefore a category and a class selector, not a
pair of ranks.

The name is converted like the comment and copied only when its length is
below `0x20`. MEASURED: `TextBox_PersonName` declares `MaxLength="31"`. SCRIPT:
one language branch replaces it with `24b`.

### Selector values

SCRIPT, `PcMatchingFindWidget`. Purpose 0 and place 0 mean none. On window
initialization the script fills `Label_Rank` with the player's main-skill
category, main class or job and main-skill level. Choosing a skill row with a
zero-based index of 1 or more replaces them with that row's category and class,
and the player's level in that class, or 0 for class 0. On Search it writes
mode 2, except as follows for purpose 99, where it writes level 200:

| Purpose 99 selection | `+0x08` | `+0x0C` | `+0x10` | `+0x11` |
| --- | --- | --- | ---: | ---: |
| Row with a class | row category | row class | 200 | 2 |
| Row with a category and class 0 | category | the same category | 200 | 1 |
| Row with category 0 and class 0 | 11 | 11 | 200 | 1 |

The last two rows of that table need a hidden or disabled list row, so the
recovered list offers no control path to them. The script disables the
discipline rows (class 0, categories 1, 21, 29 and 39) for every purpose and
hides the category 0 row. An untouched purpose 99 list sends category 1, class
3, level 200 and mode 2.

INFERRED: category 11 with class 11 means "Any" (`getSocietyText` maps 11 to
text 2923), a class equal to its category means a whole discipline, and level
200 means any level. How a server matches these values is UNKNOWN.

## `0x01C7` result list

STATIC.

| Offset | Type | Use |
| ---: | --- | --- |
| `+0x000 + 0x50*i` | row | result rows |
| `+0x960` | u32 | returned row count, to `A+0x9F8` |
| `+0x964` | u32 | total count, to `A+0x9FC` |

Row layout, offsets within a row:

| Offset | Type | Use |
| ---: | --- | --- |
| `+0x00` | u32 | `0x01C8` key word 1, echoed at `0x01C6 +0x00` |
| `+0x04` | u32 | `0x01C8` key word 2, echoed at `0x01C6 +0x04` |
| `+0x08` | u32 | echoed at `0x01C6 +0x08` |
| `+0x0C` | 4 bytes | not copied |
| `+0x10` | u32[2] | echoed at `0x01C6 +0x10` and `+0x14` |
| `+0x18` | u32 | `purposeInt` |
| `+0x1C` | u32 | `placeInt` |
| `+0x20` | u32 | `socialInt`, skill category |
| `+0x24` | u32 | `skillInt`, class or job |
| `+0x28` | u8 | `demandInt`, requested people |
| `+0x29` | u8 | `currentInt`, current people |
| `+0x2A` | 32 bytes | `name`, read as a C string. The cache bytes after it are zero |
| `+0x4A` | 6 bytes | not copied |

### Where the count is bounded

It is not bounded in the native path. `0x004B5F50` loops while the unsigned
index is below the source dword `+0x960`, and `0x004BD170` projects the same
number of rows. The cache holds 30 rows from `A+0x98` to `A+0x9F8`. A 31st row
would be read from body `+0x960` and written over the two counts and the
following details cache. Its first eight bytes are the two source counts
themselves. Later rows write further past that. A reply must not exceed 30
rows.

The displayed count is -1 when total is greater than returned (unsigned),
else returned. SCRIPT: for -1 the Find script shows text 2939 and iterates 30
rows, for 0 it shows 2940, else 2938. INFERRED: total may exceed returned only
when 30 rows are returned, since the script would otherwise read rows that the
native code never added.

SCRIPT display rules: place 0 uses text 2921, "Location: none", values above
1280000 use text 211 and others 204. Category 0 is "Any". Class 0 shows the discipline name. Purpose
99 blanks the current/requested counts. An unlisted purpose gets no label. A
row whose name equals the player's own name opens the View window in mode 2,
which ignores the row and uses the `0x01C5` path.

## `0x01C8` details

### Request

STATIC. Two u32 words at `+0x00` and `+0x04`. Nothing is sent when both are 0.
They come from the selected row (`+0x00`, `+0x04`) or from the `0x01C5` pair.
The View window picks the path from `Button_Operate.IntData.Value3`: negative
means own recruitment, otherwise it is a row index. An index not below the
signed returned count sends nothing.

### Reply

STATIC. The consumer clears `0x1E8` bytes at `A+0xA00`, then stores the status
byte. With status other than 1 it reads no other field.

| Offset | Type | Use |
| ---: | --- | --- |
| `+0x000` | u32 | purpose |
| `+0x004` | u32 | place |
| `+0x008` | u32 | GL name |
| `+0x00C` | u32 | remaining seconds (INFERRED, see below) |
| `+0x010 + 0x0C*i` | u32 | group i category |
| `+0x014 + 0x0C*i` | u32 | group i class or job |
| `+0x018 + 0x0C*i` | u8 | group i rank from |
| `+0x019 + 0x0C*i` | u8 | group i rank to |
| `+0x01A + 0x0C*i` | u8 | group i requested people |
| `+0x01B + 0x0C*i` | u8 | group i current people |
| `+0x040` | 384 bytes | comment |
| `+0x1C0` | 32 bytes | recruiter name |
| `+0x1E0` | u8 | status |

Group bytes are zero-extended. The window shows
`(3600 - value) / 60`, signed and truncated toward zero, from `+0x00C`
(`0x004C95D6..0x004C95F2`). SCRIPT: it renders that with text 2934,
"Recruiting since N minutes ago". The field therefore behaves as the seconds
left of a one-hour posting. A value above 3600 gives zero or negative minutes.

The comment is read from `+0x040` as a C string with no length limit (the
constructor argument at `0x00F67298` is -1). It is passed to `0x00445BB0` when
`0x00443E40` returns nonzero, and the resulting string bytes, without the
terminator, are copied to `A+0xA40`. It must be NUL-terminated within
`0x180` bytes. Without one the string runs into the name field. Past `0x1A0`
bytes the copy also overwrites the stored status. The name is copied as 32
bytes, and the status byte follows it in the cache, so a name with no NUL
displays with that byte appended.

### What the View window shows

SCRIPT. A group with requested people 0 is hidden. Category 0 shows "Any".
Class 0 shows the discipline name for categories 1, 21, 29 and 39. A rank of
0 hides that bound, and two zero ranks show "1". The fixed-slot mark appears
when current equals requested. An empty comment shows text 2917. For purpose
99 only the first group is shown, its class text comes from group 1 (`+0x020`)
and its level is group 0 rank from minus 100.

## `0x01C6` accept

STATIC. Sent from the View window when `Button_Operate.IntData.Value2` is 3,
with the row index saved by the details request.

| Offset | Type | Source |
| ---: | --- | --- |
| `+0x00` | u32[3] | row `+0x00`, `+0x04`, `+0x08` |
| `+0x0C` | 4 bytes | unwritten |
| `+0x10` | u32[2] | row `+0x10`, `+0x14` |

The reply is one byte. Value 1 writes signal 4 and re-arms PartyRoot. Any
other value writes signal 5. SCRIPT: after signal 4, a solo player viewing a
purpose other than 99 calls `executePlayerPartyJoin` with the recruiter name.
Signal 5 closes back to the list. For purpose 99 the script invites by name
and sends no `0x01C6`.

## Not established

- Server rules: who may post, lifetime, matching, paging and capacity.
- The meaning of the key words and of row bytes `+0x08` and `+0x10..+0x17`.
- The transformation in `0x00C99E40` and `0x00445BB0`.
- Minimum reply lengths as enforced on the wire. No consumer checks a length.
- Live behavior. No recruitment exchange was observed.

## Reproduction

1. Check the executable digest.
2. Decompile the builders and consumers in the operation table, then the
   handlers `0x004C80C0`, `0x004BBEA0`, `0x004BD170`, `0x004C8390`,
   `0x004BF4F0`, the View selector `0x004CAFC0` and the step `0x004CDE10`.
3. Read the View state table at `0x004C98F0`.
4. Decode the two forms and check the script digests.
5. Read text rows 2930 through 2957 from the pinned CSV.
