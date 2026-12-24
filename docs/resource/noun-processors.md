# Noun processors

The rich-text tokens `0x30` to `0x34` build a counted noun from a row of a
named sheet and a row of `xtx/attributive`. This page records the Japanese,
German, French and Chinese processors, the noun metadata they read and the
language rule of token `0x34`. The shared operand decode, the language
fallback, the processor class table and the English processor are in
[Battle log line path](battle-log-line-path.md#bl-08-token-0x31-the-english-actor-noun).

This page does not establish any rendered line, the text of any attributive
row or the behaviour on a Chinese client where a column is undeclared.

## Input and method

| Item | Identity |
|---|---|
| Executable | `ffxivgame.exe` |
| Retail build | FINAL FANTASY XIV 1.23b, `2012.09.19.0001` |
| Size | `15996808` bytes |
| SHA-256 | `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9` |
| Image base | VA `0x00400000` |
| Instruments | `objdump` disassembly and PE data reads, installed sheet definitions and a byte scan of the decoded CSV corpus |

All addresses are VA. This was static analysis, without client execution.
STATIC marks instruction and data reads, INFERRED marks a join and UNKNOWN
marks what is not established.

Below, `S` is the noun sheet, `A` the attributive row, `B` the noun row,
`C` the count, `D` the grammatical case and `E` the group of the noun
metadata. `attr[r][c]` is column `c` of attributive row `r`.

## NP-01: Operands and the 0x34 language rule

The operand order of tokens `0x30` to `0x33`, including the decrement of `D`
and `E`, is in
[BL-08](battle-log-line-path.md#bl-08-token-0x31-the-english-actor-noun).

Handler `0x00CA1400` (token `0x34`) passes the current language as the token
language when it is 4 or 5 and passes 4 otherwise. It decodes no `D`
(`0x00CA1400..0x00CA1467`). STATIC.

## NP-02: Noun metadata

Each processor reads the `NOUN` parameter of the sheet definition. The parser,
the key list and the two value forms, a constant or a column of row `B`, are in
BL-08.

Installed data observation: the definitions of the two sheets the noun tokens
mostly name give these columns.

| Sheet | ja | en | de | fr | chs |
| --- | --- | --- | --- | --- | --- |
| `xtx/displayName` | `SGL;0` | `SGL;1` `PLR;2` `VOW;3` `CNT;4` `DEF;5` | `SGL;6` `PLR;8` `SGG;7` `CNT;10` `DEF;12` `GEN;11` `PLG;9` | `SGL;13` `PLR;14` `VOW;15` `CNT;=1` `DEF;18` `GEN;17` | `SGL;19` `CNT;=1` |
| `xtx/itemName` | `SGL;4` | `SGL;6` `PLR;7` `VOW;8` `CNT;9` `DEF;10` | `SGL;12` `SGG;13` `PLR;14` `PLG;15` `CNT;17` `GEN;16` `DEF;18` | `SGL;20` `PLR;21` `VOW;22` `CNT;=1` `GEN;23` `DEF;24` | `SGL;131` `CNT;132` |

Other `xtx` sheets carry `NOUN` parameters too, and some of their values are
symbolic names. How those names resolve is UNKNOWN.

The group entries are laid out per class. `NounCh`, `NounFr` and `NounDe`
fill new entries with `0x0FFFFFFF`. `NounJa` writes no fill value to the
entries it allocates for the parameter. It stores only `SGL`
(`0x00CC44D2..0x00CC4525`), so an entry without that key is left unwritten.
Whether the allocator zeroes it was not checked. There is no bounds check on
`E`. STATIC.

| Class | Entry bytes | Fields by offset |
| --- | ---: | --- |
| `NounJa` | 4 | `SGL` 0 |
| `NounCh` | 8 | `SGL` 0, `CNT` 4 |
| `NounFr` | 24 | `SGL` 0, `PLR` 4, `VOW` 8, `GEN` 12, `CNT` 16, `DEF` 20 (jump table `0x00CC502C`) |
| `NounDe` | 28 | `SGL` 0, `PLR` 4, `GEN` 8, `SGG` 12, `PLG` 16, `CNT` 20, `DEF` 24 (jump table `0x00CC57EC`) |

## NP-03: Processors

Each processor is virtual `+4` of its class. It fails with no output when the
noun row or the needed attributive row is null. None changes letter case or
elides an article. Count tests are signed. STATIC. That the French `VOW`
column selects elided forms is INFERRED from its name and its use in the
column base.

### NounJa, `0x00CC41F0`

A count of 1 or less appends `attr[A][1]`. A larger count appends
`attr[A][2]` with every `[n]` replaced by the count. The `SGL` cell of row
`B` follows. A sheet without `NOUN` keys takes the sheet's default column,
virtual `+0x1C` (`0x00CC4553..0x00CC4559`).

### NounCh, `0x00CC4630`

`A` is not read. The `CNT` flag of row `B` selects the attributive row
`k` (`0x00CC46AF..0x00CC46B5`). The output is the count in decimal,
`attr[k][45]` (`0x00CC4733`) and the `SGL` cell. The count prints even when
it is 1, and there is no `[n]` step. The installed `chs` data of
`xtx/attributive` ends at column 44, so column 45 lies outside the installed
definition. The effect at run time is UNKNOWN.

### NounFr, `0x00CC4AA0`

The column base is `28 + 4*VOW + 8*GEN` (`0x00CC4B65..0x00CC4B72`). The first
matching line applies.

| Test | Output |
| --- | --- |
| `DEF` nonzero | `attr[A][base]` and `SGL` |
| `CNT` zero | `attr[A][base+3]` and `SGL` |
| Count 1 or less | `attr[A][base+1]` and `SGL` |
| Otherwise | `attr[A][base+2]` and `PLR` |

Every `[n]` is then replaced by the count.

### NounDe, `0x00CC5130`

A count of exactly 1 takes the `SGL` cell and `k` from the `SGG` flag. Any
other count, 0 included, takes the `PLR` cell, `k` from the `PLG` flag and
gender 3. Otherwise gender is the `GEN` flag. The column is
`11 + 4*D + gender` (`0x00CC51DD..0x00CC51E8`). `D` is not bounds checked.
`CNT` and `VOW` are not used.

1. Start with `attr[A][col]`, or nothing when `DEF` is nonzero, then the noun
   cell.
2. Replace every `[p]` with `attr[26+k][col]`. Without a `[p]`, append that
   cell at the end.
3. When attributive rows 24, 25 and 26 all exist, replace `[pa]` with
   `attr[24][col]` and `[a]` with `attr[25][col]` if `A` is 2 and
   `attr[26][col]` otherwise.
4. Replace every `[n]` with the count.

A missing row `26+k` skips steps 1 and 2. The success result depends only on
rows 24 to 26, so that case can still report success
(`0x00CC5226..0x00CC52EC`). The placeholders are the strings at `0x0110DCF4`,
`0x0110DCF8`, `0x0110DCFC` and `0x0110DD44`.

Installed data observation: many German noun cells of `xtx/displayName` and
`xtx/itemName` hold `[a]` or `[p]`.

## Installed token shapes

Installed data observation from one scan of the decoded CSV corpus. Every
decoded `0x31`, `0x32` and `0x33` token has `E` equal to 1 before the
decrement. Tokens `0x32` and `0x33` name only `xtx/displayName` or
`xtx/itemName`, and token `0x31` may also name `xtx/placeName`. No `0x30` or
`0x34` token was found. A few German `0x32` tokens give a `D` past the four
cases, which selects columns beyond the German range.

## Reproduction bounds

| Purpose | Ranges and data |
| --- | --- |
| Dispatch | `0x00CA1020..0x00CA133C`, `0x00CA1340..0x00CA1467` |
| Metadata | `0x00CC6910..0x00CC692D`, `0x00CC6930..0x00CC6CBD`, key array `0x01377B08` |
| Processors | `0x00CC41F0..0x00CC4372`, `0x00CC4380`, `0x00CC4630..0x00CC47A8`, `0x00CC47B0`, `0x00CC4AA0..0x00CC4CFC`, `0x00CC4D00`, `0x00CC5130..0x00CC53D8`, `0x00CC5460` |
| Placeholder initializers | `0x00F2CDB0..0x00F2CE5F` |
