# Chat display type map: colour, layout and tabs

This page gives the complete map from the 16-bit display type of a stored log
line to its text row, its colour and the log tabs that show it. It covers
display type `0x1D` and types with no row. It also covers the per-type queues of
the log module, the byte at `0x0132F818` and text id `0x0E98`.

- The type is added to a base row number. There is no colour table in the code.
- Only 12 of the 32 configurable log colours are used by a line row.
- A type with no row draws a blank line in a tab that admits it. No stock tab
  admits a type above 128.
- Type 0 passes the filter of every stock tab that has a nonempty list, because
  of how the category string is parsed.
- Type `0x1D` is the general information type. It is shown only in window 1
  tab 1, and the player cannot switch it off.

Everything here is static. Nothing was observed in a running client.

## Inputs

The binary is `ffxivgame.exe`, image base `0x00400000`, 15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`. Instructions
were read with capstone over the mapped PE file. The sheets are CSV extractions
of the same build. The scripts are decoded Lua chunks listed with unluac.

| Input | SHA-256 |
| --- | --- |
| `xtx/_text_ui` | `23762a422118d99c4144a48b3495c52511b1b1b865e4fc50fdc61a973e3c6ece` |
| `xtx/logCategory` | `28be159a4c2d4cf090d6494faa28026c0c081505933080dcc925636262f8f541` |
| `xtx/_fixedPhrase` | `a9ce38b0b4ca33e1c03bf22bc854e054bb46db1cef9edfb4e9c55c5d0516a16c` |
| `desktopwidget_connector.lua` listing | `9c33f21c1f70a0056147e716d53300634efabe5b744ef6e8690114db21613a01` |
| `logwidget.lua` listing | `5f4f8ebd8f0f4e043ab794420dace737a6be576667bd2d50f73d3cff63dbf6cb` |
| `logsettingwidget.lua` listing | `0e390f3d579294ab7ed6f0b732373f70f537f5fabc2ad08560504e7370aa461c` |
| `logcolorsettingwidget.lua` listing | `1aed86a8a6451010d0652c071917844e61a5a7fb06172c5595a4a5850f59f674` |
| `npcsaywidget.lua` listing | `5aeec54fff796037b4de900c3f8d751ba8655651022c9fdcd0fd1434a2dab425` |

Labels: STATIC is read from instructions, a sheet row or a script listing.
INFERRED is a conclusion from STATIC facts. UNKNOWN is not settled.

Related pages:

- [Chat clientbound records](../net/chat-clientbound-records.md) says how a
  record becomes a stored line.
- [LogControl line format](../resource/logcontrol-line-format.md) owns the row
  selection code and the installed control properties.
- [Chat display types](../resource/chat-display-types.md) owns the channel names
  and the settings list.
- [Rich text colour tokens](../resource/rich-text-colour-tokens.md) and
  [rich text global parameters](../resource/rich-text-global-parameters.md) own
  the token handlers and the colour elements.

## Row rule

STATIC. `0x005928E0` converts the format property to an integer and adds the
zero-extended type (`0x00592906`, `0x00592919..0x0059291F`). It passes the sum
to `0x00592760`, which looks the row up in `xtx/_text_ui`. There is no clamp, no
table and no list of allowed types on this path.

| Line | Base property | Base | Row | Row arguments |
| --- | --- | ---: | --- | --- |
| Formatted sender not empty (named) | `LogFormat` | 2400 | `2400 + type` | sender, text |
| Formatted sender empty (unnamed) | `LogFormat2` | 2600 | `2600 + type` | text |

The row itself carries the colour. It opens with a colour token and an edge
colour token. It ends by popping the edge and then the colour. A literal operand
is `0xAARRGGBB`.

A row can instead name a global colour element. Zero-based element `12 + i` is
colour slot `i`, with `i` from 0 to 31 (`0x0076A7C6`), and the slot holds game
config group 1 key `i`. The operand counts elements from 1, so its value is
`13 + i`. It is stored as `E9` and then the byte `0x0E + i`. A colour option
stores `0xRRGGBB`.

## Colour of a named line

STATIC, from rows 2400 to 2527. "Slot" is a configurable colour with its option
name and installed default. The layout is the English column. S is the sender
and T is the text.

| Type | Colour | Layout |
| --- | --- | --- |
| 0 | `99CCCCCC` | `S: T` |
| 1 | slot 0, `log_color01`, `FFFFFF` | `S: T` |
| 2 | slot 1, `log_color02`, `FFA666` | `S: T` |
| 3 | slot 2, `log_color03`, `FF8CC6` | `S >> T` |
| 4 | slot 3, `log_color04`, `66E6FF` | `(S) T` |
| 5 to 12 | slots 4 to 11, `log_color05` to `log_color12`, `D4FF7F` | `[n]<S> T`, n = type - 4 |
| 13 | slot 2 | `>> S: T` |
| 14 to 21 | slots 4 to 11 | icon, then `[n]<S> T`, n = type - 13 |
| 22 | slot 0 | `S : T` |
| 23 | slot 1 | `S : T` |
| 24 | slot 2 | `S >> T` |
| 25, 26 | `FFCCCCCC` | `S T` |
| 27 | `FFCCCCCC` | `S: T` |
| 28 | `FFFF7F7F` | `T` |
| 29 | `FFB38CFF` | `T` |
| 30, 31 | `FFAAAAAA` | `S: T` |
| 32, 33 | `99CCCCCC` | `S: T` |
| 34 to 38 | `FFFFFFFF` | `S: T` |
| 39 | `FFFF8CC6` | `S: T` |
| 40 to 127 | `99CCCCCC` | `S: T` |

The edge colour of every named row is `FF262626`. The icon of rows 2414 to 2421
is a `0x12` token. Rows 2428 and 2429 do not use the sender.

## Colour of an unnamed line

STATIC, from rows 2600 to 2727. The layout is always the text alone.

| Type | Colour | Type | Colour |
| --- | --- | --- | --- |
| 0 to 27 | `99CCCCCC` | 80 | `FFFFDE73` |
| 28 | `FFFF7F7F` | 81 | `FFFF7F7F` |
| 29 | `FFB38CFF` | 82 | `FFCCB25C` |
| 30, 31 | `99CCCCCC` | 83 to 85 | `FFCC6666` |
| 32, 33 | `FFBECDFF` | 86 to 91 | `99CCCCCC` |
| 34 to 37 | `99CCCCCC` | 92 | `FF80FF7F` |
| 38 | `FFFFFFFF` | 93 to 97 | `FF66CC66` |
| 39 | `99CCCCCC` | 98 | `FF80FF7F` |
| 40 | `FFBECDFF` | 99 to 103 | `FF66CC66` |
| 41 to 63 | `99CCCCCC` | 104 | `FFFFDE73` |
| 64, 65 | `FFBECDFF` | 105 | `FFFF7F7F` |
| 66 to 68 | `FFFFFFB2` | 106 | `FFCCB25C` |
| 69 | `FFCCCC8F` | 107 to 109 | `FFCC6666` |
| 70 to 73 | `FFBECDFF` | 110 to 127 | see below |
| 74 to 79 | `99CCCCCC` | | |

Types 110 to 127 have the colours of types 80 to 97 in the same order. So 110 is
`FFFFDE73`, 111 is `FFFF7F7F`, 112 is `FFCCB25C`, 113 to 115 are `FFCC6666`, 116
to 121 are `99CCCCCC`, 122 is `FF80FF7F` and 123 to 127 are `FF66CC66`.

The edge colour is `FF1B2B9E` for the `FFBECDFF` rows and `FF262626` for all
others.

The four columns `ja`, `en`, `de` and `fr` agree on every colour of both blocks.
The fifth column, which holds Chinese text, differs in unnamed rows 2699, 2700,
2710 to 2715 and 2722 to 2727.

Consequences:

- STATIC. No unnamed row uses a configurable slot. A say, shout, tell, party or
  linkshell line with an empty sender is drawn in `99CCCCCC`.
- STATIC. No named or unnamed row uses slots 12 to 31, so the options
  `logcolor13` to `logcolor32` colour no log line row.

`LogColorSettingWidget` has 12 list items. Item `i` edits colour id `i + 1`
through `_setUserConfig(2, id, 0xRRGGBB)` and then calls `updateLogColor`. This
matches the 12 slots that the rows use.

## Type names

STATIC, from `xtx/logCategory`. Types 1 to 12 and 22 to 27 are named on the
display types page. The rest are paraphrased here.

| Type | Meaning |
| --- | --- |
| 13 to 21 | no name (13 is the sent tell, 14 to 21 the current linkshell line) |
| 28 | urgent information |
| 29 | general information |
| 30, 31, 34 to 40 | no name |
| 32, 33 | system message, system error |
| 41 to 63, 74 to 79 | no row in the sheet |
| 64, 65 | item use, by the player and by others |
| 66, 67 | character growth, player and others |
| 68, 69 | other actions, player and others |
| 70, 71 | synthesis, player and others |
| 72, 73 | gathering, player and others |
| 80 to 85 | hostile action that succeeds |
| 86 to 91 | hostile action that fails |
| 92 to 97 | helpful action |
| 98 to 103 | enhancing status |
| 104 to 109 | enfeebling status |
| 110 to 127 | no name (aliases of 80 to 97) |

Each group of six has the order: by the player, on the player, by allies, on
allies, by or on enemies, by or on others. For 80 to 91 the last two are by
enemies and by others. The code that picks the member of a group is on the
[battle log line path](../resource/battle-log-line-path.md) page, BL-04.

## Tab filter

STATIC. The filter at `0x00591F80` reads the category vector of the LogControl
(`0x00591FF5..0x0059200D`). An empty vector shows no line. Otherwise it compares
the zero-extended type with each 32-bit entry and stops at the first match
(`0x0059208C..0x0059209A`). A match appends the line index once (`0x005920C0`).
A line with no match is skipped and stays in the line store.

STATIC. The converter `0x009170A0` splits the string at commas, or at spaces
when no comma is left, and reads at most 128 tokens. A token with no number
still takes a position (`0x00917107..0x0091710F`, `0x00917175`). When a later
number extends the vector, the skipped positions are filled with 0
(`0x0091711F..0x00917127`, fill value from `0x00594023`). So a leading comma or
a double comma adds category 0.

The vector is the parsed `Categories` property. The desktop script writes it for
the two tabs of each log window, so a type has no fixed tab.

### Stored lists

STATIC, from `DesktopWidget`. The index of a list is
`4 * (window - 1) + (tab - 1)`. The scripts use indices 0, 1, 4 and 5. The list
is a string of type numbers separated by `/`. The value `@` stands for a stored
empty list. A raw empty string means that nothing was stored, and the script
then writes the defaults.

| Window, tab | Default types |
| --- | --- |
| 1, 1 | 1 to 12, 25, 27, 32, 33, 40 to 66, 68, 70, 72, 74 to 79, 110 to 128 |
| 1, 2 | 68, 74 to 84, 86 to 90, 92 to 96, 98 to 102, 104 to 108 |
| 2, 1 | the same as 1, 2 |
| 2, 2 | none |

By default tab 1 is enabled and tab 2 is not.

### From stored list to filter

STATIC. `getConfigLogFlagTable` applies these steps in order.

1. Set flags 1 to 128 to false.
2. Set the flag of each stored number to true.
3. Overwrite 13 with 3, 67 with 66, and 14 to 21 with 5 to 12.
4. When config flag 19 (`log_weapon_skill`, default 1) is true, overwrite 110 to
   127 with 80 to 97. When it is false, set 110 to 127 to false.

`getConfigLogFilterData` writes a comma before each true number of 1 to 128.
`LogWidget.updateLogCategoryDisplayFromUserConfig` starts from the prefix
`28,29,30,31,34,35,36,37,38,39,40` for window 1 tab 1 and from an empty string
for the other tabs. If the filter data is not empty, it appends one more comma
and the data. It then sets `Categories`. So the string has a double comma after
the prefix, or two leading commas, and the parser adds category 0.

The result with the default lists is:

| Window, tab | Types shown |
| --- | --- |
| 1, 1 | 0 to 21, 25, 27 to 68, 70, 72, 74 to 79, 128 |
| 1, 2 and 2, 1 | 0, 68, 74 to 84, 86 to 90, 92 to 96, 98 to 102, 104 to 108, and with the toggle on also 110 to 114, 116 to 120 and 122 to 126 |
| 2, 2 | none |

INFERRED, from the steps above:

- The default 110 to 128 of window 1 tab 1 leaves only 128, because step 4
  copies the false flags 80 to 97 or writes false.
- Types 22, 23, 24, 26, 69, 71, 73, 85, 91, 97, 103, 109, 115, 121 and 127 are
  shown in no tab by default. The first four are the three spam types
  and the emote spam type.
- Types 28 to 31 and 34 to 39 can be shown only by window 1 tab 1. They have no
  entry in the settings list, so the player cannot remove or move them.
- Type 0 is shown in every tab whose filter data is not empty. With the default
  lists that is all but window 2 tab 2. The settings list has no entry for it.
- Every type above 128 is shown in no log tab.

The NPC say window is a separate LogControl whose `Categories` value is `38,40`.

## Types with no row

STATIC. In the extracted sheet the rows around the two blocks are 2400 to 2527
and 2600 to 2727. The next lower row is 2316 and the next higher row is 2901.

| Line | Type | Result |
| --- | --- | --- |
| Named | 128 to 199 | no row |
| Named | 200 to 327 | row of the unnamed block, as unnamed type - 200 |
| Named | 328 to 500 | no row |
| Unnamed | 128 to 300 | no row |

Larger types reach unrelated interface rows from 2901 up where such a row
exists.

STATIC. The sheet lookup `0x00CA0930` returns 0 for a missing row and leaves the
output string alone (`0x00CA0979`, `0x00CA0995`). `0x00592760` ignores that
result, and `0x005928E0` still returns 1 (`0x0059292A`). The caller starts with
an empty output string (`0x00592F7B..0x00592F7F`, cleared again at `0x005929A1`)
and appends a line feed.
INFERRED: such a type gives a blank line in a control that admits it. There is
no fallback colour and no error.

INFERRED: of the types a stock tab can admit, only 128 has no row. A type above
128 is stored and uses one of the retained lines, but no stock tab shows it.

## Display type 0x1D

STATIC. `0x1D` is 29. Its rows are 2429 and 2629. Both draw the text alone in
`FFB38CFF` with edge `FF262626`, so a sender never appears. It is in the fixed
prefix of window 1 tab 1.

STATIC. An empty text does not stop the pipeline. `0x00CB2760` returns 1 for an
empty string (`0x00CB27AF`), and `0x00CA1D40` passes that on as 1
(`0x00CA1D57..0x00CA1D5B`). INFERRED: a line of type `0x1D` with an empty sender
and an empty text takes row 2629 and draws as a blank line in window 1 tab 1.

## LogControl update 0x005954D0

The fields, the key wait and the scroll pacing are on the
[key wait page](../resource/logcontrol-key-wait.md). The order of the parts that
decide what is shown is as follows. STATIC.

1. Return when the gate `0x0093AAB0` gives false.
2. If bit 1 of `+0x1F0C` is set, copy the two indents `+0x19B0` and `+0x19B8` to
   document `+0x188` and `+0x18C`, rebuild with `0x00594800` and return.
3. If `+0x1B0C` is null, take the log module from `0x004D7590`, which returns
   `[container+0x660]` (`0x0059552D..0x0059553B`). Return if there is none, else
   bind it to the document through `0x00593950` (`0x00595554..0x0059555E`).
4. Run the document update `0x00594A20` with the start row and the visible line
   count. The filter runs under this step. It also runs in the bind of step 3.
5. On a change or a new bind, raise the text and log changed events and
   recompute the bottom row.
6. Continue the scroll toward the bottom.

The function never reads the display type. INFERRED: the type affects a line
only in the filter and in the row rule.

## Per-type queues

STATIC. The log module holds a vector at `+0x4C` (begin `+0x50`, end `+0x54`,
capacity `+0x58`). Each element is a `0x14`-byte queue of line indices for one
display type.

On each append `0x004CE760` does the following.

1. If the vector has `type` elements or fewer, `0x004D56F0` grows it to
   `type + 1` elements (`0x004CE8B5..0x004CE8BC`). This is the only call of that
   function.
2. It pushes the index of the new line on the queue of the type (`0x004CE902`).
3. It pops indices from the front while they are below the oldest retained line,
   which it reads through `0x00C9A8C0` (`0x004CE8C3`, `0x004CE944`).

STATIC. The users of the module pointer `[container+0x660]`, of the LogControl
copy at `+0x1B0C` and of the document copy at `+0xB0` were each listed over the
code section. They call the module's vtable slots or `0x004C3F10`. None of them
reads `+0x4C` to `+0x58`. The destructor `0x004DEF20` frees the vector.

INFERRED: the queues have no display reader. The log filters the common line
store, not a per-type list. The queues do not change what is drawn. The clear
slot `0x00C9AE50` resets the line store and does not touch them.

INFERRED: type `0xFFFF` makes the vector 65536 elements, or 1310720 bytes.

## Byte 0x0132F818

The byte is the completion category that collects the names of players whose
chat lines reached this client. It is not a display type and does not affect the
log.

STATIC. The byte is in the part of `.data` with no file bytes, so it starts at
0. `0x004DA680` passes its address as the fourth argument of `0x00C9D550`, with
the sheet name `xtx/_fixedPhrase` (`0x004DA75A..0x004DA793`). For each row, the
loader does this:

1. It takes the first field of the row, minus 1, as the category
   (`0x00C9D6E1..0x00C9D71A`).
2. If the row text starts with `#`, it reads the decimal number after it
   (`0x00C9D72A..0x00C9D74E`, `0x00C9D7B9`) and builds a list object from that
   number with `0x00CB4420`.
3. It registers the list with `0x00C9D0D0` and stores the low byte of the
   category through the fourth argument, if that is not null
   (`0x00C9D805..0x00C9D814`).

STATIC. Two installed rows start with `#`, keys 2133 and 3025. Both hold the
text `#30` and a first field of 50. INFERRED: the byte becomes 49 (`0x31`) and
the list keeps 30 names.

The load is skipped when config group 2 key 8 of the object at container
`+0x4F4` is 4, 5 or 6 (`0x004DA73B..0x004DA74E`). The byte then stays 0.
INFERRED: that object is the system config, where the key is `gamemode` with a
default of 2
([user config store](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/user-config-store-contract.md)).

Every reader first tests the byte for 0 and does nothing when it is 0.

| Function | Test | Use |
| --- | --- | --- |
| World chat dispatcher | `0x004D8DBD`, `0x004D8E59` | after a stored `0x00C8` or `0x00CB` line, call `0x004D6B40` with the sender name |
| `0x004D7D50` | `0x004D7D81` | write each name of the list followed by `/`, last entry first, and store the string in game config group 2 key 9, `acquaintance` (`0x004D7E48..0x004D7E6A`) |
| `0x004DAD80` | `0x004DADAF` | split that option at `/` and add each name with `0x004D6B40` (`0x004DAE1C..0x004DAE81`) |

`0x004D6B40` itself passes the sign-extended byte as the category
(`0x004D6BB0`) without a test.

## Text id 0x0E98

STATIC. `0x004C7710` queues a text id as a log line. Every direct call of it,
and the tail jump at `0x004C80BB`, passes a literal id. The set is `0x040F`,
`0x0B87` to `0x0B8D`, `0x0E91` to `0x0E97`, `0x0E99` to `0x0E9F` and `0x0F15` to
`0x0F17`. `0x0E98` is not in it.

STATIC. No instruction in `.text` has the immediate `0x0E98`, no zero-extended
dword with that value is in `.rdata` or `.data`, and no decoded client script
holds the number 3736. The friend list removal that is refused queues `0x0E95`
(`0x004CA710`). INFERRED: this build has no producer for `0x0E98` in the client,
and its text row is unused. The other rows of the block are on the
[friend and blacklist text rows](../net/friend-and-blacklist-text-rows.md) page.

## Channel manager byte +0x90

STATIC. The chat channel manager is a `0x94`-byte object built by `0x00DB4520`,
allocated at `0x004DEFE4` and kept at chat client `+0x70`. The constructor
writes 0 to its byte `+0x90` (`0x00DB4571`). The tick `0x00DB41E0` compares the
byte with a zero register (`0x00DB426C`) before the automatic call of
`0x00DB4020`.

STATIC. A decode of every byte store to a `disp32 0x90` operand in `.text`
(move, `or`, `and`, `xor` and set-on-condition) with a base register other than
`ESP` gives 69 stores. Between `0x00DA0000` and `0x00DC0000` only two match:
`0x00DB4571` and `0x00DAE631`, the constructor of the zone twin. Apart from
stack operands, the only accesses to `+0x90` in `0x00DAF000..0x00DBA000` and
`0x004DE000..0x004E6000` are the constructor store and the tick read. The class
of each other store was not identified.

INFERRED: the byte is always 0 and the automatic send never runs. The zone twin
is on the [zone up send gate](../net/zone-up-send-gate.md) page.

## Implementation rules

1. Take the type as an unsigned 16-bit value and store the line for any value.
2. Format the sender. Use row base 2400 when the result is not empty, else 2600.
3. Take the colour and layout from the two tables. For slots 0 to 11 read the
   player's option.
4. Show the line in each tab whose expanded list holds the type. Expand the
   stored list with the four steps above and add the fixed prefix for window 1
   tab 1. Also show type 0 in each tab whose expanded list, before the prefix is
   added, is not empty.
5. For a type with no row, draw an empty line in a tab that admits it.
6. Give a line that must use a channel colour a nonempty sender. An empty sender
   loses the channel colour.
7. For a line that must be seen with the default lists, use a type from the
   table of shown types that also has a row, so not 128.

## Open

- What a retail server meant by a line of type `0x1D` with no sender and no
  text. The client draws it as blank.
- Whether the double comma that admits type 0 was intended.
- Which producer uses types 30, 31, 34, 36 and 37. They have rows and are shown
  in window 1 tab 1, but have no name in the sheet.
- Why the default list of window 1 tab 1 holds 41 to 63, 74 to 79 and 128. The
  name sheet has no row for them.
- Whether a write of another width, or a block copy, reaches the manager byte
  `+0x90`. Only byte stores with a constant offset were listed over the whole
  code section.
- Whether a computed pointer into the log module reads the per-type queues. The
  listing covers the three stored copies of the module pointer.
- Why the fifth language column has other colours in 14 unnamed rows.
