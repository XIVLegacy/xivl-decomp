# Text command parser core

The chat line parser `0x0056E380` turns a submitted line into a command key,
up to three resolved numeric words and a list of text words. The Lua native
`_parseTextCommand` calls it and marshals the result, as recorded in
`xivl-client-structs:docs/desktop-state-native-contract.md`, "Text command and
countdown". That page names the call and the record fields and leaves the
grammar untraced. This page records the grammar that the instructions show.

## Input and method

The input is retail 1.23b `ffxivgame.exe`, image base `0x00400000`, size
15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`. The
observations come from disassembly and decompilation of the functions named
below with Ghidra 12.1.4 through ghidra-cli. Table and string reads were taken
from the section-mapped bytes of the same PE. The sheet cells come from the
[text command sheet rows](https://github.com/XIVLegacy/xivl-client-data/blob/main/docs/text-command-rows.md).
The [lookup sheet definitions](#lookup-sheet-definitions) and the
[item word sheet definition](#item-word-sheet-definition) come from decoded
definition documents of the installed client.

## Entry and result

`0x0056E380` is `__thiscall`. Its stack arguments are the line and the output
record, and it ends with `RET 8`. The output record holds a word at `+0x00`
(the command key), a word at `+0x02` (the numeric word count), three dwords
from `+0x04` and a vector of `Utf8String` values at `+0x10`. STATIC.

| Result | Locators |
| --- | --- |
| Returns 1 | `MOV AL,1` at `0x0056E5BD`, reached from `0x0056E592` |
| Returns 0 | `XOR AL,AL` at `0x0056E96D`, reached from `0x0056E942` |

The parser works on a copy of the line. It passes the line through the object at
`this+0xC` with the flags 1, 0 and 1 (`0x0056E429..0x0056E43B`) and replaces
each U+3000 in the copy with a space (`0x0056E454..0x0056E4A4`). STATIC.

The false answer is reached by three branches to `0x0056E942`:

- The pre-check object at `this+8` answers zero. The call is at
  `0x0056E3FE..0x0056E41F` through its vtable slots `+0x04` and `+0x08` and the
  test and branch are at `0x0056E421..0x0056E423`. What the object tests is
  untraced.
- The first byte of the working copy is `0x20` (`0x0056E5D1..0x0056E5D3`).
- The splitter `0x0044F840` yields no token, or the first token does not
  begin with `/` (`0x0056E64D..0x0056E687`, target `0x0056E931`).

Two true answers store `0xFFFF` in the word at `+0x00` and 0 in the word at
`+0x02`, so the script reads the key as -1:

- An empty working copy stores both words at `0x0056E54E..0x0056E553` and
  pushes one empty string at `0x0056E557..0x0056E57C`.
- A command lookup miss stores both words at `0x0056E90D..0x0056E912` and
  pushes the whole original line at `0x0056E916`.

## Sheet provider

`0x0075CCF0` loads a pointer from its receiver, passes it to `0x004D7520`,
which adds `0x8BC`, and tail-jumps to `0x0056E380` with the result. At
`0x004DC0AF..0x004DC0B7` the container constructor `0x004DBF40` builds an
object at its own `+0x8BC` through `0x0056D2C0`. The first stack argument is
stored at object `+4` (`0x0056D2ED..0x0056D300`). It is the register value
that `0x004DC065` passes to the `TextModule` constructor, which the
[installed provider finding](../resource/logcontrol-text-lookup.md#installed-provider)
identifies as the `ExcelModule`. STATIC.

The parser's receiver is that object. The chain that supplies it, to the one
construction path below, is STATIC:

- The `_parseTextCommand` callback `0x006FE2A0` and the `_loadWord` callback
  `0x006EC380` read the same chain. `0x00CC7510` runs on the apply argument's
  field `+4`, and the loads `[R]`, `[[R]+4]` and `[[[R]+4]]` follow
  (`0x006FE2F9..0x006FE308` and `0x006EC418..0x006EC427`). The middle value is
  the CoreWork of the
  [installed provider finding](../resource/logcontrol-text-lookup.md#installed-provider).
  The last load is CoreWork `+0`. The receiver of `0x0075CCF0` and of
  `0x0075CD00` is that value (`0x006FE32B..0x006FE32D`,
  `0x006EC465..0x006EC467`) and each loads the dword behind it.
- CoreWork `+0` is a four byte heap cell that the constructor `0x00773270`
  fills with its second stack argument (`0x007732A2..0x007732C7`, the argument
  read at `0x007732B7`). The only caller of `0x00773270` is `0x0057A3C0`
  (`0x0057A9E9`), and its second argument is `0x0057A3C0`'s own last stack
  argument. The only caller of the holder installer `0x007634B0` is
  `0x0057A3C0` (`0x0057AAB1`), which hands it the CoreWork it just built.
- Each of the three call sites of `0x0057A3C0` pushes the container as that
  last argument: `PUSH ESI` at `0x004D7ACA` in `0x004D7A60`, `PUSH EBX` at
  `0x004DB4D2` in `0x004DAF00` and `PUSH EDI` at `0x004DCF29` in a block
  with no function boundary. Each also pushes container `+0x554`, the
  `TextModule`, as the argument before it. The pointer behind CoreWork `+0` is
  therefore the container, and `0x0075CCF0` and `0x0075CD00` add `0x8BC` to it
  (`0x004D7520`).
- The wrapper `0x004DC3A0` calls the container
  constructor `0x004DBF40` with its receiver plus `0x10` (`0x004DC401..0x004DC414`).
  Its only caller is `0x004B3697` in `0x004B2DF0`, and the result is stored at
  controller `+0x64` (`0x004B36AD`). `0x004B2DF0` passes `[controller+0x64]` to
  `0x004D9260` (`0x004B371D..0x004B3720`), which adds `0x10` and calls
  `0x004D7A60` (`0x004D9272..0x004D9277`). The container the CoreWork receives
  is the one `0x004DBF40` constructs, and its `+0x8BC` object is the parser's
  receiver, for each construction. The vtable `0x00F8CC1C` lists both
  controller methods `0x004B2DF0` and `0x004B3C50` as adjacent slots.

The load call at `0x004DA7C1` uses the same object. `0x004DA680` is reached by
the tail jump at `0x004DAB41` from `0x004DAA10` with the receiver
`[controller+0x64] + 0x10` (`0x004DAB38`), and `0x004B3C50` passes
`[controller+0x64]` (`0x004B3DD1..0x004B3DD4`). The call adds `0x8BC`
(`0x004DA7BB`). So the load adds `0x8BC` to the same stored pointer that the
CoreWork hands the parser. STATIC.

INFERRED. The join is that the controller and container are constructed once
in a running client, and that nothing else rewrites the heap cell behind
CoreWork `+0` after `0x00773270` fills it. The page shows one constructor
call chain and one filling store, not the run-time instance count or every
writer of the cell. If a second container existed, the sheet pointers the load
opens could sit in a different object from the one the parser reads. Every
statement below that rests on the sheets the parser reads carries this link.

Not closed: what gates the load call. `0x004DA680` returns early on byte
`+0x504`, skips the sheet work on byte `+0x54B` or on a nonzero answer of
`0x00575740` for the object at `+0x510` (`0x004DA715..0x004DA72F`), and takes
the load when `result - 4`, an unsigned compare against 2 (`JA` at
`0x004DA74C`), exceeds 2 for `0x00443E40(2, 8, 0)` on the object at `+0x4F4`
(`0x004DA735..0x004DA74C`), so it loads for every result except 4, 5 and 6. That call reads one row of a
configuration table, and the identical call (`0x004D7AA5..0x004D7ABC`) skips
the CoreWork build in `0x004D7A60` for a result of 4, 5 or 6. The value a
running client holds is untraced. The writers of the two bytes and the predicate
behind `0x00575740` are in
[Rapture container walk gates](../net/rapture-walk-gate-state.md). A running client that parses a line has a CoreWork,
but it may come from either of the other two sites, which have their own
gates. Whether a keeper exists at the first item word load is not traced either.
The sheet pointers of `0x0056D890` are opened per call and a null one is
retried, so a late load is possible.

The [named source result](player-movement-command-origin.md#named-source-result-and-row-blocks)
owns that module's table. Slot `+4` (`0x00C981D0`) returns the `ExcelSheet`
registered under a name. Slot `+0x18` (`0x00C98150`) returns the address of
the module's language field at `+0x14`. The sheets use table `0x0110C6D4`.
The lookups on this page use the sheet slots below. STATIC for the table
targets.

| ExcelSheet slot | Target | Behaviour |
| ---: | --- | --- |
| `+0x10` | `0x00CAF170` | Row count from the cache when sheet `+0x3C` is zero |
| `+0x14` | `0x00CAF210` | `(column, text, key output)`. Walks rows in cache index order and returns the first ready row whose cell in that logical column equals the text. Returns null when `+0x3C` is nonzero |
| `+0x1C` | `0x00CAF300` | Returns the byte at sheet `+0x0B`, the [default logical column](../resource/logcontrol-text-lookup.md#default-column-configuration) |
| `+0x20` | `0x00CAF310` | `(n)` returns byte `n` of the array at sheet `+0x0C`, with no bounds check |
| `+0x30` | `0x00CAF2A0` | `(index, key output)` returns the ready row at a cache index |

The array behind slot `+0x20` comes from the `TABLE` entry of the sheet's
`param` attribute. The
[default column finding](../resource/logcontrol-text-lookup.md#default-column-configuration)
owns the split of that attribute into name and value pairs and the `SHEET`
query. The same override `0x00CAFA80` then queries the name `TABLE`
(`0x00CAFE53..0x00CAFEA5`, literals `0x0110C560` and `0x0110C55C`), splits its
value on `;`, allocates one byte for each part and stores that array at sheet
`+0x0C` (`0x00CAFEF5..0x00CAFF00`). Each part is converted in base 10 and its
low byte is stored in order (`0x00CAFF2D..0x00CAFF38`). The constructor first
clears `+0x0C` at `0x00CB0500`. STATIC.

## Command lookup

`0x0056D3C0` opens the sheet named by the literal `xtx/_textCommand`
(`0x00FA5D60`) through the provider's slot `+4`. It returns `0xFFFFFFFE` when
the sheet is absent or no row matches. It calls sheet slot `+0x14` up to three
times, each a complete walk of the rows. The first call uses the literal
logical column 5 (`0x0056D439`). After a miss it uses the column that slot
`+0x20` returns for 0 (`0x0056D443..0x0056D45A`), and after a second miss the
column for 1 (`0x0056D460..0x0056D477`). The cell compare at `0x004454E0` is
an exact comparison of length and bytes. The parser treats a returned value
that is negative as a 16-bit signed number as a miss
(`0x0056E6A4..0x0056E6AA`). A hit returns the row key. STATIC.

The two alternate columns are therefore `TABLE` entries 0 and 1 of the loaded
sheet. The [definitions](#lookup-sheet-definitions) give them for each
language.

## Row accessor

`0x00C9A480(n)` returns `*(object+8) + 4 * byte[*(*(object+0xC)+0x14) + n]`,
a cell pointer chosen through the row's column-to-cell byte table. The
[default column finding](../resource/logcontrol-text-lookup.md#default-column-configuration)
shows that this table maps each logical column of the definition's index list
to its position in that list. `n` is therefore a logical column. The parser
reads these columns of the matched row:

| Column `n` | Use | Locator |
| ---: | --- | --- |
| 0 | Token budget, a byte | `0x0056E77D..0x0056E788` |
| 1 | Numeric word count, a byte, stored as the word at output `+0x02` | `0x0056E6DE..0x0056E6EF` |
| `n+2` | Resolver kind of numeric word `n`, a signed byte | `0x0056E719..0x0056E72E` |

Every installed `xtx/_textCommand` definition lists columns 0 to 5 first and
in order. Column meaning in the installed sheet is in the
[text command sheet rows](https://github.com/XIVLegacy/xivl-client-data/blob/main/docs/text-command-rows.md).
STATIC.

## Numeric word loop

The loop at `0x0056E6F3..0x0056E77B` counts `n` from 0 while it is below 3
(`CMP EDI,3` at `0x0056E778`). Word `n` is resolved from token `n+1` through
`0x0056E040` when `n` is below the word count stored at output `+0x02` and the
token exists (`0x0056E70A..0x0056E717`). Otherwise the dword is `0xFFFFFFFF`
(`0x0056E769`). The loop stores each result at output `+0x04 + 4*n`.

Before each resolver call the loop stores `-1` in a local that it passes as the
third argument (`0x0056E721..0x0056E735`). When the local is not negative after
the call, the loop adds 1 to the word count at output `+0x02`, advances `n` and
the token index, and stores the local in the next dword
(`0x0056E74B..0x0056E765`). The common step then advances both again, so one
resolver call can fill two dwords. Only the [item name form](#item-name-form)
writes the local. STATIC.

## Text word loop

`0x0056E77D..0x0056E904` pushes the text words. The budget byte bounds the
loop. Token 0 is the command word and is not pushed. The loop advances an
offset by the tokenizer's consumed length, pushes tokens 1 up to the budget
less one, and spends one extra budget slot on a token whose first byte is `<`
(`0x0056E81C..0x0056E875`). When a token remains after the budget is spent,
the rest of the line from the consumed offset is pushed as one string through
`0x00447A40` (`0x0056E8B9..0x0056E904`).

A flag is set at `0x0056E6B0..0x0056E6D9` when the provider's language field,
read through slot `+0x18`, is 4 or 5 and the key is `0x67`, the `/tell` row of
the installed sheet. These are the codes of `chs` and `cht`. With the flag set
the loop pushes the literal `!!!` (`0x00FA5D90`) as an extra string after each
token that does not begin with `<` (`0x0056E835..0x0056E864`). STATIC for the
push. The meaning of the extra string is untraced.

The splitter `0x0044F840` is called with the separator literal `" ` (a quote
and a space, `0x00FA5D8C`) and fills a vector of 84-byte `Utf8String` tokens
(`0x0056E641`, the divide by `0x54` at `0x0056E65B`).

## Tokenizer

`0x0056DAA0` returns the consumed length and builds one token. STATIC:

- A byte `0x02` begins a marked payload. The tokenizer copies `2 + byte[2]`
  bytes and continues (`0x0056DAC8..0x0056DAD6`).
- A space ends the token when the token is non-empty. A leading space is
  skipped (`0x0056DADE..0x0056DAEB`).
- A `"` opens a quoted span only when the token is still empty. The span runs
  to the next `"` or to the end of the text, and the closing quote is consumed
  (`0x0056DB06..0x0056DB43`). A `"` after a non-empty token ends that token.

## Resolver

`0x0056E040(token, kind, error)` dispatches on the signed kind byte (`CMP
EDI,0` and `CMP EDI,1` at `0x0056E092` and `0x0056E0C2`):

| Kind | Route |
| --- | --- |
| 0 | Number: `0x004553A0` then `0x004555A0` with base 10 (`0x0056E09E..0x0056E0B5`) |
| 1 | Command word: a token that lacks a leading `/` is joined to the literal `/` (`0x00FA5D74`) and looked up through `0x0056D3C0` (`0x0056E0C5..0x0056E14B`) |
| 2 and above | Table lookup `0x0056D6E0(token, kind - 2)`, which calls `0x0056D4D0` (`0x0056E2CC..0x0056E2D1`) |
| -1 | [Item name form](#item-name-form) (`0x0056E15D..0x0056E267`) |
| below -1 | [Item word lookup](#item-word-lookup) `0x0056D720(token, -1 - kind)` (`0x0056E2BC..0x0056E2C5`) |

The installed rows use kinds -1, 0, 1, 2 and 3. The number rule of kind 0
beyond the base, and any case change made to a token before a compare of kinds
1 to 3, are untraced.

## Item name form

The resolver splits the token on the literal `+` (`0x00FA5D78`) through
`0x0044F840`, which yields the nonempty runs between separators
(`0x0056E192..0x0056E1C1`). With at least one run it writes the third argument
and looks up the first run:

- With two or more runs the value is the base 10 conversion of the second run
  through `0x004555A0`. With one run the value is 0 (`0x0056E1EB..0x0056E212`).
- `0x0056E9C0` removes the characters of the literal at `0x00FA5D7C` (space,
  tab and line feed) from the end of the first run (`0x0056E214..0x0056E240`).
- The trimmed run goes to the [item word lookup](#item-word-lookup) with sheet
  index 0 (`0x0056E259..0x0056E267`).

With no run the whole token goes to the lookup with sheet index 0 and the third
argument is not written (`0x0056E297..0x0056E2C5`). The value is written before
the lookup, so a name that matches nothing still adds a dword. STATIC.

For base 10, `0x004555A0` adds digits from the last character toward the first,
stops at the first character that is not `0` to `9`, and negates the sum when
that character is `-` (`0x004556C9..0x0045574D`). STATIC.

## Item word lookup

`0x0056D720(token, index)` reads the `ExcelSheetKeeper` pointer at receiver
`+0x60 + 4*index` and returns `0xFFFFFFFE` when it is null or no row matches
(`0x0056D76B..0x0056D82C`). It walks the keeper through `0x00CA6FA0` and
`0x00CA7020`, an ordered map traversal by row key, and ends at a null row
pointer. For each row it:

- Reads the cell of the column in byte `index` of the array at `0x01337CF0`
  (`0x0056D7A2..0x0056D7AC`).
- Passes a copy through the [text cleaner](#text-cleaner)
  (`0x0056D791..0x0056D7D3`).
- Compares the result with the token through `0x0044F710` with a last argument
  of 1 (`0x0056D7DC..0x0056D7E4`).

The first equal row returns its key. STATIC.

### Word compare

`0x0044F710` calls `0x0044F680`, which walks both strings one unit at a time
through `0x0044F4B0` and selects the 64-byte table `0x00F67648` for a nonzero
last argument. A unit is:

| Bytes | Value |
| --- | --- |
| ASCII `A` to `Z` or `a` to `z` | The table entry of the letter plus `0x40` |
| `C3` then `80` to `BF` | The table entry at 32 plus the low five bits of the second byte, plus `0x40` |
| Another UTF-8 sequence | Its bytes |

The table maps each ASCII letter to its upper case form. Its entries 32 to 63
give these base letters for U+00C0 to U+00DF in order, and again for U+00E0 to
U+00FF: seven of `A`, then `C`, four of `E`, four of `I`, then `D`, `N`, five
of `O`, the value of `[`, then `O`, four of `U` and three of `S`. The strings
are equal when their units are equal to the end of both. STATIC.

### Text cleaner

`0x00C99F40` with a zero argument constructs a
`Component::Text::TextCleaner` with no handler for any string token type.
`0x00C99E80` takes a string and three flags (`RET 0x10`). It forwards the
caller's first two flags to `0x00C99B80` and passes a literal 1 as the third
(`0x00C99EC7..0x00C99EE2`). It never reads the caller's third flag. The lookups
on this page pass 1, 0 and 1 (`0x0056D7C5..0x0056D7D3` and
`0x0056D62C..0x0056D63E`). With the first flag set, a token without a handler is
skipped whole (`0x00C99C55..0x00C99C6B`). Each U+3000 in a text run
(`0x01108C6C`) is replaced by a space (`0x01108C68`)
(`0x00C99D38..0x00C99D8C`), whatever the caller's third flag is. Other text is
copied. STATIC.

`0x00C99B80` fails on a token type above `0x36` (`0x00C99C00..0x00C99C02`), a
malformed token length (`0x00C99C33..0x00C99C4B` and
`0x00C99C70..0x00C99C7A`) or a text run that `0x00445C70` rejects
(`0x00C99D15..0x00C99D1C`). `0x00C99E80` then leaves the input string unchanged
(`0x00C99EE7..0x00C99EE9`). STATIC.

## Item word sheets

`0x0056D890` also walks three names at `0x01338158`, `0x54` bytes apart. The
static initializer `0x00F0CA30` sets them to `xtx/itemName` (`0x00FA5D50`),
`xtx/quest` (`0x00FA5D44`) and `xtx/guildleve` (`0x00FA5D34`). For a null
keeper pointer it opens the sheet through the provider's slot `+4`, stores the
byte from sheet slot `+0x1C` in `0x01337CF0` at the sheet's index and
constructs the keeper with `0x00CA72D0`. For a keeper that exists it calls
`0x00CA6E20`. STATIC.

A keeper starts empty. A row enters it through `0x0056D990`, which reaches
`0x00CA71A0` and counts a repeated key, and leaves through `0x0056D9F0`, which
reaches `0x00CA7120` and removes the key when its count ends. `0x0056D990`
selects the keeper by comparing the sheet name it receives with the three names
at `0x01338158` (`0x0056D998..0x0056D9C4`). The only callers
of the two are the wrappers `0x0075CD00` and `0x0075CD40`. Those are called by
the natives `_loadWord` (`0x006EC380`) and `_unloadWord` (`0x006EC4B0`) and by
`0x006F1D00`. The lookups therefore search loaded words only. STATIC.

`_loadWord` prepends the literal `xtx/` (`0x00FD4E28`) to the script's sheet
word (`0x006EC429..0x006EC467`), so `itemName` selects the `xtx/itemName`
keeper. `0x006F1D00` loads and unloads `xtx/guildleve` words only: both of its
calls (`0x006F2084` and `0x006F20F5`) pass the name built from the literal
`0x00FD4B9C` (`0x006F2011..0x006F201A`). STATIC.

### Item word sheet definition

The game master names definition resource `189071399` for `xtx/itemName`. The
document decodes with the same `decode_document`.

| Definition | Carrier bytes | Carrier SHA-256 | Decoded bytes | Decoded SHA-256 |
| --- | ---: | --- | ---: | --- |
| `189071399` | 26125 | 15a3ddf5259b62dc706d914618c39415167c77c5cc408cefcb365caec2200ab6 | 26124 | 068b70081b1627ebfef92badc237708b561e933a7021d6716f5c5771b1b0e9af |

Each language entry has a `SHEET|DEF` pair: `ja` 4, `en` 5, `de` 11, `fr` 19
and `chs` 131. The [default column
finding](../resource/logcontrol-text-lookup.md#default-column-configuration)
shows the override that stores the pair's value at `ExcelSheet +0x0B`. That the
byte still holds it when `0x0056D890` reads it is the same unproved link as for
[sub-command words](#lookup-sheet-definitions). STATIC for the definition
values.

### Loaded item words

The shipped `ItemBaseClass._onInit` calls `_loadWord("itemName", catalog)` for
an item that has an owner, and `_onFinalize` unloads it
([text command clause census](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/text-command-clause-census.md#item-words)).
After the native held item callback stores an item in its package slot, it runs
the item's `_onInit` when a virtual test answers 1
([held item script class](../script/virtual-item-creation.md#held-item-script-class)).

STATIC. The native dispatch of `_onInit` to an item control is `0x006F7000`
(literal `0x00FD4984`, `0x006F70EF`). Its callers are `0x006F7800`
(`0x006F7820`) and `0x006F7340` (`0x006F7349`), `0x006F7340` has the one caller
`0x006F7800` (`0x006F7875`), and `0x006F7800` has two callers, both in the held
callback `0x006F7A60` (`0x006F7BCC` in the arm for package key `0xFC` and
`0x006F7C78` in the other arm), each after the package slot setter `0x006EE0F0`.
The held callback is the only route to an item's `_onInit` traced here. The literal
`0x00FD48B8` in `0x006F6D60` dispatches `_onInit` through a control that
`0x006E2510` builds and not through the item init control `0x006E2970`. Its one
caller is `0x006C8CF0`, which builds the control of a group inserted into the
[group store](../net/group-store-transaction.md#apply-rule), so this dispatch
does not reach an item's `_onInit`.

STATIC. `MoneyItemBaseClass._onInit` is one `_callSuperClassFunc("_onInit")`
call and its parent is `ItemBaseClass`
([native class registration parents](../script/native-class-registration-parents.md),
[text command clause census](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/text-command-clause-census.md#item-words)).
A `Money` item that the held callback initializes and that has an owner loads
its item word like a `Normal` or `Important` one. `ItemBaseClass._onInit` loads
a word only when `_getOwner` is not nil. The init control `0x006E2970` stores
the package owner at `+0x64` and the package key at `+0x68`
(`0x006E2A66..0x006E2AA6`), and `_getOwner` pushes nil for key `0xFF` and
otherwise a control
([item native contract](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/item-native-contract.md#owner)).

STATIC. The held callback passes `0x006F7800` its third argument in `EBX`. In
the arm for package key `0xFC` it is the result of `0x006EE640`
(`0x006F7BAD`, `0x006F7BB6`, push at `0x006F7BC5`). That function returns zero
when the package pointer at `+0x14` is null or the package lookup `0x0052F7F0`
over `+0x10` finds no record, and otherwise the dword at record `+8`
(`0x006EE640..0x006EE65F`). In the other arm `EBX` is zeroed at `0x006F7BFB`
and replaced by the dword at record `+8` of the same lookup when it finds one
(`0x006F7C44..0x006F7C5D`, push at `0x006F7C71`). So the third argument is
zero when no package record is found and the record's `+8` dword otherwise.
For family 2, a zero argument calls `0x006F7000` with no predicate. A nonzero
one is pushed as the argument of the virtual `+0x08` of the item (`PUSH EAX` at
`0x006F784E`, call at `0x006F7852`), and the item is initialized only when that
virtual answers 0 (`0x006F7810..0x006F786C`). What the record `+8` dword holds
for a held package, and what virtual `+0x08` of a `Money` item answers for it,
are not read.

INFERRED. At the time of a typed line every item of the three families in a held
package is a loaded word. The unproved links are four, besides the provider join above. For `Normal` and
`Important` items the initialization test (virtual `+0x0C`) answers 1 and the
queued script load has finished. For `Money` items the record `+8` dword that
the held callback passes is zero or the virtual `+0x08` answers 0, and the load
has finished. The owner is not nil, which fails for a held package whose key
is `0xFF` and when the control stored at `+0x64` reaches Lua as nil. Each item
that leaves a package or a slot has run `_onFinalize` (`0x006F71A0`, called
from `0x006F7380`, `0x006F7530`, `0x006F75D0` and `0x006F76C0`, whose own
callers are not read). None was observed in a running client. The
no-other-source claim is closed except for `0x006F6D60` above and for a script
that calls `_onInit` on an item. The decoded item scripts make no such call.

### Duplicate names

MEASURED, from the installed `xtx/itemName` sheet of extraction
`2012.09.19.0001` (merged CSV of `xivl extract`, 4428170 bytes, SHA-256
`917c34eb0621b7d7a8261145023d0bb95cd8ca9eb52288ceb66e80d08f0d78c2`). The 8403
data rows have the same keys as the `_item` rows, of which 8288 are `Normal`,
68 `Important` and 47 `Money`. The default column of each language is the
`SHEET|DEF` pair of its definition (`ja` 4, `en` 5, `de` 11, `fr` 19 and
`chs` 131). A name here is the cell with each `[@` to `]` token dropped,
U+3000 replaced by a space, and two names are equal when their compare forms
of the [word compare](#word-compare) are. The placeholder cells read `\[en]`,
`\[de]`, `\[fr]` and `\[chs]` in the file (a backslash before the bracket)
and are listed by that cell text. Whether the client decodes the backslash is
not traced, and no count here depends on it.

| Language | Rows with an empty name | Rows sharing the placeholder name | Other shared names | Rows in them |
| --- | ---: | --- | ---: | ---: |
| `ja` | 105 | 711 as `****` | 7 | 15 |
| `en` | 105 | 934 as `\[en]` | 8 | 18 |
| `de` | 107 | 907 as `\[de]` | 31 | 67 |
| `fr` | 107 | 930 as `\[fr]` | 4 | 10 |
| `chs` | 1490 | 1261 as `\[chs]` | 11 | 22 |

Every other shared name is shared by two to four `Normal` rows, and no shared
name differs in case or accent alone. The `en` shared names have the key sets
3011005 and 12000122, 8010475 to 8010477, 10009505 and 12000015, 10009506 and
12000016, 11000421 and 11000423, 11000425 to 11000427, 12000032 and 12000042,
and 12000106 and 12000107. The `fr` shared names have the key sets 10303203 to
10303205, 11000421 and 11000423, 11000425 to 11000427, and 12000032 and
12000042. The name text is in the sheet and is not repeated here. The walk
returns the lowest loaded key of a shared name, so the loaded set decides which
of these keys a typed name finds.

To reproduce the table, read `xtx_itemName.csv` and `_item.csv` of the merged
extraction with a CSV reader and skip the first two rows. Take field 5, 6, 12,
20 or 132 of each `xtx_itemName` row (the default column plus one, because field
0 is the key). Apply the name rule above, group the rows by compare form and
count the groups of two or more rows. The family of a row is the text before
the first `/` in field 1 of the `_item` row with the same key.

## Lookup tables

The static initializer `0x00F0C930` binds two sheet readers, `0x70` bytes
apart. It stores the literal `xtx/command` (`0x00FA5D28`) at `0x01338078`
with the key ranges `0x69DC..0x6B08`, `0x733C..0x74CB` and `0x5661..0x5662`
as six dword stores at `0x013380CC..0x013380DC`. It stores the literal
`xtx/_subCommand` (`0x00FA5D18`) at `0x013380E8` with six zero dwords at
`0x0133813C..0x0133814C`. For both readers it stores 0 in the column byte at
reader `+0x6C` and 1 in the byte at reader `+0x6D`
(`0x00F0C9A8..0x00F0C9AE` and `0x00F0C9FC..0x00F0CA02`). STATIC.

`0x0056E2CC..0x0056E2D1` passes the kind minus 2 to `0x0056D6E0`. That
function uses the value as an index into the sheet pointers at `0x01337CF4`
and, times `0x70`, into the readers. Kind 2 selects `xtx/command` and kind 3
selects `xtx/_subCommand`. It calls `0x0056D4D0` once with that sheet, reader
and token. It returns the matched row's key, or `0xFFFFFFFE` when the sheet
pointer is null or no row matches. STATIC.

## Lookup column

The zero in the column byte is not the final value. `0x0056D890` walks the two
slots. For each null sheet pointer it opens the sheet by the reader's name
through the provider's slot `+4` (`0x0056D8CC..0x0056D8DC`). When the sheet is
nonnull it calls sheet slot `+0x1C` and stores `AL` in that reader's `+0x6C`
(`0x0056D8E0..0x0056D8E9`). The store address is the register that starts at
`0x013380E4` (`0x0056D8BD`) and advances by `0x70` (`0x0056D8EE`), so a
direct reference search for the second byte at `0x01338154` shows only the
static write. The call at `0x004DA7C1` passes its receiver plus `0x8BC`, which
is the object the parser runs on under the INFERRED join of [sheet
provider](#sheet-provider), where what gates that call is bounded. STATIC for
the store.

## Table lookup compare

`0x0056D4D0` walks row indices from 0 to the sheet's row count and returns the
first match. STATIC:

- It fetches each row and its key through sheet slot `+0x30`
  (`0x0056D576..0x0056D57F`).
- It applies the three key ranges at reader `+0x54..+0x68`, each a begin and
  end pair with an inclusive match (`0x0056D58B..0x0056D5C3`). A zero end in
  the first pair admits the row. A zero end in the second pair skips to the
  third pair. A zero end in the third pair, when reached, rejects the row. A
  nonzero pair that does not contain the key falls through to the next pair,
  and a miss on the third rejects the row. All of the `xtx/_subCommand` ends
  are zero, so its first pair admits every row.
- It requires a ready row entry (`0x0056D5DF..0x0056D5E6`).
- It reads one cell, the column in the byte at reader `+0x6C`. Each row has
  one `0x00C9A480` call and one compare on either branch. It has no retry on
  another column and does not use sheet slot `+0x20`.
- When reader `+0x6D` is 1, it copies the cell string, passes the copy through
  the [text cleaner](#text-cleaner) and compares the result with the token
  through `0x00445D20` (`0x0056D5F6..0x0056D653`). Otherwise it compares the
  cell with the token through `0x004454E0` (`0x0056D67B..0x0056D695`). Both
  compares require equal length and equal bytes.

## Lookup sheet definitions

The [named source result](player-movement-command-origin.md#named-source-result-and-row-blocks)
owns the master selection. The game master `0x01030000` names the definition
resources of these sheets through `infofile`: `189073651` for
`xtx/_textCommand`, `189071383` for `xtx/command` and `189071519` for
`xtx/_subCommand`. The documents decode with `decode_document` from
[xivl-tools at fd4c97d](https://github.com/XIVLegacy/xivl-tools/blob/fd4c97d89eab3bbbf657021297e3d78156c63319/tools/research/census_sheet_stack.py).

| Definition | Carrier bytes | Carrier SHA-256 | Decoded bytes | Decoded SHA-256 |
| --- | ---: | --- | ---: | --- |
| `189073651` | 3367 | ed438fe3babe55d5f9e57ac00a7e3ccb72f3453f1b49d658a0d51928f7f131d2 | 3366 | 0faab144d8250b32fa377b8aff31a0541c0e677c535719d4686965ab0416e12d |
| `189071383` | 12993 | 99762442c38144d8ae82c83b24265c4b1afe3050aab769dc7ae2caddeb12b3e5 | 12992 | 46140f26d544e2302cee5a3e2bf2a2a1825f5bba1c1ec729726e0c34047011ca |
| `189071519` | 2321 | 2a87b4280103bc26fe9ecb0eccd830cb0571c956e2e308afe36cb2b4f1638bbc | 2320 | 7269c7902e0b292a149427679b7eb32f5ef0011bb130509197fa210dc64588ff |

Each document holds one `client` sheet for each of five languages. The
registration `0x00C98580` admits a sheet with a nonempty `lang` only when the
code that `0x00D34D20` returns for it equals the module's language field
(`0x00C98684..0x00C986A1`). The codes are `ja` 0, `en` 1, `de` 2, `fr` 3,
`chs` 4 and `cht` 5, with `-1` for another string. STATIC.

Every `xtx/_textCommand` entry has a `param` with a `TABLE` pair and no `SHEET`
pair. Every `xtx/_subCommand` entry has one `str` column, one declared logical
index and a `param` with neither a `TABLE` nor a `SHEET` pair. STATIC.

| `lang` | `_textCommand` `TABLE` columns | Command word columns in lookup order | `_subCommand` declared and compared column |
| --- | --- | --- | ---: |
| `ja` | 6, 7 | 5, 6, 7 | 0 |
| `en` | 9, 10 | 5, 9, 10 | 1 |
| `de` | 12, 13 | 5, 12, 13 | 2 |
| `fr` | 15, 16 | 5, 15, 16 | 3 |
| `chs` | 18, 19 | 5, 18, 19 | 4 |

The `TABLE` columns are STATIC from the definitions and the override above.

The declared index in the last column is STATIC. That it is also the compared
column is INFERRED. The constructor stores the one declared index at
`ExcelSheet +0x0B` (`0x00CB0811`). The override changes that byte only for a
`SHEET` pair named `DEF`, which these entries lack. `0x0056D890` copies the
byte into the reader. A scan of the disassembly at `0x00CAF000..0x00CB1279`
and `0x00CC2000..0x00CC420F` for byte stores at register offset `+0x0B` found
only `0x00CAFE14`, `0x00CB04FC` and `0x00CB0811`. The unproved link is that
`+0x0B` still holds the stored index when `0x0056D890` reads it. The scan
excludes neither wider or computed stores nor code outside those spans, and
the [callback paths during sheet
construction](../script/logcontrol-player-producer.md#native-default-and-execution-boundary)
are not closed. With that link and the [provider join](#sheet-provider), a
sub-command word is compared with the cell in the loaded language's column.
That each row is compared on one cell only is STATIC in [table lookup
compare](#table-lookup-compare) and does not depend on either link.

### Action name columns

STATIC. Each `xtx/command` language entry has an explicit `SHEET|DEF`
value. The selected logical column is declared as `str` and is first in
that entry's index order.

| Language | Action name column |
| --- | ---: |
| `ja` | 1 |
| `en` | 2 |
| `de` | 8 |
| `fr` | 16 |
| `chs` | 131 |

The [default column setter](../resource/logcontrol-text-lookup.md#default-column-configuration)
stores that value at `ExcelSheet +0x0B`. The [lookup column](#lookup-column)
copies the byte into the reader. INFERRED. With the same provider and
retention links as the sub-command reader, kind 2 reads the declared action
name cell of the loaded locale, cleans it and compares one cell per row.
Logical column 0 is outside every `xtx/command` entry's declared index list.

The language that a running client selects is UNKNOWN. Module initialization
`0x00C97FC0` copies the dword behind its third stack argument into the language
field (`0x00C97FDB..0x00C97FF2`). The startup call at `0x004B358F` passes the
address of startup receiver `+0x38` (`0x004B351F` and `0x004B3584`). The
producer of that value is untraced. No definition response or sheet admission
was observed in a running client.

## Reproduction

Locate the literals with `ghidra strings list -f 'value~Command'` and walk the
cross-references. Disassemble `0x0056E380`, `0x0056E040`, `0x0056DAA0`,
`0x0056D3C0`, `0x0056D4D0`, `0x0056D6E0`, `0x0056D890`, `0x00F0C930`,
`0x0056D2C0` and `0x0075CCF0` and match each locator above. Read the container
site at `0x004DC058..0x004DC0B7` and the load call at `0x004DA7C1`. Read the
`ExcelSheet` table at `0x0110C6D4` and its slot targets, then follow the
override `0x00CAFA80`, the registration `0x00C98580`, the language code
function `0x00D34D20` with its literals at `0x01110654..0x01110668`, and the
module initialization and startup call. Decode the definition resources from
an installed client, compare their hashes and read the `lang`, `param` and
index values. Read the sheet cells from an extraction of the installed client
with the recipe of the linked sheet page.

For the item form, disassemble `0x0056E040`, `0x0056E9C0`, `0x0056D720`,
`0x00C99B80`, `0x00C99E80`, `0x0044F4B0`, `0x004555A0`, `0x0056D990`,
`0x006EC380` and `0x006F1D00`, decompile `0x00C99F40`,
`0x0056D890` and `0x0044F680`, read the 64 bytes at `0x00F67648` and the
literals named above, and list the callers of `0x0056D990`, `0x0056D9F0`,
`0x0075CD00` and `0x0075CD40`.

## Boundary

The pre-check object, the `/tell` extra string, the trailing cut of the working
copy near `0x0056E4F0`, the number rule of kind 0 and any case change made to a
token before a compare of kinds 1 to 3 are open. The
[provider join](#sheet-provider) is INFERRED, and the gates of the sheet load
are bounded there. The retention of the default column byte and the runtime
language are bounded in [lookup sheet definitions](#lookup-sheet-definitions).
The loaded item word set is bounded in
[loaded item words](#loaded-item-words). No packet capture exercises a text
command.
