# Text macro encoder and placeholder replacement

`Component::Text::MacroEncoder` compiles a readable tag notation such as
`<icon2(450,50)>` into the `0x02 .. 0x03` tokens that `MacroDecoder` expands.
This page records its tag registry, its grammar, the operand encoding, the
error results and the callers that were found. It also records the string
replacement behind the Lua native `_replaceMacroCodeString`, which is a
separate routine and does not use the encoder.

Three results matter most:

- The encoder is a compiler for client-owned notation. The two traced callers
  compile three literals and one formatted notation. No path from typed chat
  text to it was found.
- `_replaceMacroCodeString` knows no placeholder names. Lua supplies each
  pattern and value.
- The replacement protects the inside of a token only in some positions.

The work is static. Nothing here was executed and no client was run.

## Input and method

| Item | Identity |
|---|---|
| Executable | `ffxivgame.exe` |
| Retail build | FINAL FANTASY XIV 1.23b, `2012.09.19.0001` |
| Size | `15996808` bytes |
| SHA-256 | `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9` |
| Image base | VA `0x00400000` |
| Instruments | Capstone x86-32 listings, table and literal reads and call scans |

All addresses are VA. STATIC marks instruction and data reads. INFERRED marks a
join or a conclusion worked out from the rules.

## ME-01: Object and entry points

The TextModule constructor `0x00CA0390` builds the encoder at TextModule
`+0x4C` through `0x00CB68A0` (`0x00CA03F3..0x00CA03FB`). STATIC.

| Encoder offset | Content |
|---|---|
| `+0x00` | Vtable `0x01108EC0`, one slot, the destructor `0x00CA1D20` |
| `+0x04` | Ordered map from tag name to descriptor |
| `+0x10` | Quote style, initialized to `-1` (`0x00CB691A`) |
| `+0x14` | String that holds the last error text |

The interface is two slots of the TextModule vtable `0x01108F70`. Each takes a
hidden result string and one input. STATIC.

| Slot | Function | Input | Behaviour |
|---|---|---|---|
| `+0x10` | `0x00C9EE30` | String object | Stores the language number from ExcelModule virtual `+0x18` as the quote style (`0x00C9EE7B..0x00C9EE9C`), then compiles a whole text through `0x00CB5410` and `0x00CB52C0` |
| `+0x14` | `0x00C9EEC0` | C string | Compiles one tag through `0x00CB6880` and `0x00CB6510` |

Both start with an empty result and ignore the return value of the compiler.
The `+0x14` form skips the first byte of its input without a test
(`0x00CB688D`), then compiles up to the end of one tag and ignores the rest.
STATIC.

## ME-02: Tag registry

The constructor `0x00CB68A0` inserts forty names. A descriptor holds the code
at `+0x00`, the operand type characters at `+0x01` and their count at `+0x44`.
The lookup `0x00CB8630` is exact and case sensitive. STATIC.

Type `n` accepts an integer operand, `s` a string operand and `.` either one.

| Name | Code | Types | Name | Code | Types |
|---|---|---|---|---|---|
| `settime` | `0x07` | `n` | `hex` | `0x21` | `n` |
| `if` | `0x08` | `...` | `kilo` | `0x22` | `.s` |
| `sw` | `0x09` | `...` | `byte` | `0x23` | `n` |
| `switch` | `0x09` | `...` | `sec` | `0x24` | `n` |
| `br` | `0x10` | none | `time` | `0x25` | `n` |
| `wait` | `0x11` | `n` | `float` | `0x26` | `nn` |
| `icon` | `0x12` | `n` | `sheet` | `0x28` | `s...` |
| `color` | `0x13` | `nn` | `string` | `0x29` | `s` |
| `edgecolor` | `0x14` | `nn` | `caps` | `0x2A` | `s` |
| `shadowcolor` | `0x15` | `nn` | `head` | `0x2B` | `s` |
| `-` | `0x16` | none | `split` | `0x2C` | `ssn` |
| `key` | `0x17` | none | `headall` | `0x2D` | `s` |
| `scale` | `0x18` | `n` | `fixed` | `0x2E` | `nn` |
| `bold` | `0x19` | `n` | `lower` | `0x2F` | `s` |
| `italic` | `0x1A` | `n` | `janoun` | `0x30` | `s..` |
| `edge` | `0x1B` | `nn` | `ennoun` | `0x31` | `s..` |
| `shadow` | `0x1C` | `nn` | `denoun` | `0x32` | `s..` |
| `nbsp` | `0x1D` | none | `frnoun` | `0x33` | `s..` |
| `icon2` | `0x1E` | `nn` | `chnoun` | `0x34` | `s..` |
| `--` | `0x1F` | none | `num` | `0x20` | `n` |

The types limit the kind of each operand and not the number of operands. An
operand past the end of the type list is treated as `.`
(`0x00CB66D0..0x00CB66E2`) and a missing operand is not noticed. STATIC. For
what each code does, see
[Rich-text sheet and case handlers](rich-text-sheet-and-case-handlers.md) and
[Text processor tokens](text-processor-tokens.md).

## ME-03: Tag grammar

`0x00CB6270` splits one tag, without its leading `<`, into a name and a list of
operand strings. STATIC.

1. The name runs to the first `>`, `(` or `=`. A name that ends in `>` has no
   operands. `(` and `=` have the same effect, so `<wait(5)>` and `<wait=5>`
   are equal. Input that ends before one of the three gives no name.
2. After `(` or `=`, each of `,` and `)` ends an operand and stores it, even
   when it is empty. `>` ends the tag and stores a pending operand only when it
   is not empty. Input that ends without `>` drops the pending operand, and the
   tag is compiled from the operands stored so far.
3. A backslash and the byte after it are both kept in the operand. The byte
   has no syntactic meaning at this level.
4. `<` starts a nested tag. `0x00CB4D30` copies it unchanged up to the matching
   `>`. It counts `<` and `>`, ignores both between `[` and `]`, and does not
   treat a backslash as an escape.
5. `[` starts a condition, which `0x00CB5FA0` reads up to `]`. The byte after
   `]` is then skipped without a test (`0x00CB6393`), which is where the `,` or
   `)` belongs. Operand bytes read before `[` are not stored at that point and
   run on into the operand after the condition.
6. Any other byte is part of the operand. Spaces are not trimmed.

INFERRED from step 5: a condition that is not closed by `]` moves the cursor
one byte past the terminating NUL, and the parser reads on from there.

### Conditions

A condition is a left operand, one operator and a right operand. The parser
stores three operands: the operator, the left side and the right side. A
backslash is removed and the next byte is kept as text. A single `=` and a `!`
that is not followed by `=` are ordinary bytes. STATIC.

| Operator | Stored word | Lead |
|---|---|---|
| `>=` | `[gteq]` | `0xE0` |
| `>` | `[gt]` | `0xE1` |
| `<=` | `[lteq]` | `0xE2` |
| `<` | `[lt]` | `0xE3` |
| `==` | `[eq]` | `0xE4` |
| `!=` | `[neq]` | `0xE5` |

The words are the literals at `0x0110C834..0x0110C861`. The leads agree with
the decoder table
([RT-02](rich-text-sheet-and-case-handlers.md#rt-02-integer-comparison-leads)).

## ME-04: Token output

`0x00CB6510` writes `0x02`, the code, the encoded payload length, the encoded
operands in order and `0x03` (`0x00CB6634..0x00CB67D6`). A tag without operands
has the length byte `0x01`. STATIC.

### Integer encoding

`0x00CB2210` encodes the length, integer operands and string lengths. STATIC.

- An unsigned value up to `0xCE` is one byte, the value plus 1.
- A larger value is a lead `0xEF + m` and the nonzero bytes of the 32-bit value
  from high to low. `m` has bit 3 set for the top byte, then bits 2, 1 and 0.
  The widths are 2 to 5 bytes.

A negative value is encoded as its unsigned 32-bit form. The limit `0xCE` keeps
literals away from the leads `0xD8` to `0xEF`. The decoder reads one byte
literals up to `0xD7`
([SQTP-05](sqwt-plain-text-reference-lookup.md#sqtp-05-bounded-framing-and-reference-encoding)).

### Operand encoding

`0x00CB5570` tests an operand string in this order. The first match wins.
STATIC.

| Order | Operand | Output | Type rule |
|---|---|---|---|
| 1 | A number by `0x004553A0` | The integer from `0x004555A0` with radix argument 0 | `n` or `.` |
| 2 | Three bytes, `'`, a byte and `'` | The sign-extended byte as an integer | Not tested |
| 3 | A condition word | Its lead `0xE0` to `0xE5` | Not tested |
| 4 | Starts with `gnum` | `0xE9` and an index byte | `n` or `.` |
| 5 | Starts with `lnum` | `0xE8` and an index byte | `n` or `.` |
| 6 | Starts with `gstr` | `0xEB` and an index byte | `s` or `.` |
| 7 | Starts with `lstr` | `0xEA` and an index byte | `s` or `.` |
| 8 | Starts with `stackcolor` | `0xEC` | `n` or `.` |
| 9 | Starts with `t_msec`, `t_sec`, `t_min`, `t_hour`, `t_day`, `t_wday`, `t_mon` or `t_year` | `0xD8` to `0xDF` in that order | `n` or `.` |
| 10 | Anything else | `0xFF`, the encoded byte length and the text compiled by ME-05 | `s` or `.` |

Details:

- A number holds only decimal digits, `a` to `f`, `A` to `F`, `x`, `X` and `-`.
  If it holds a letter it must be at least two characters long and start with
  `0x`, `0X`, `0b` or `0B`. An empty operand is not a number. STATIC.
- The radix follows the prefix
  ([RT-10](rich-text-sheet-and-case-handlers.md#rt-10-text-to-integer-conversion)).
  INFERRED: a leading zero selects octal, so `017` is 15.
- The index of orders 4 to 7 is the trailing decimal number of the operand. The
  output byte is the low byte of the index plus 1
  (`0x00CB57BB..0x00CB57E1`). It does not use the integer encoding, which
  differs from `0xCF` up. The decoder reads the index with its integer routine
  (`0x00CB2E0A`, `0x00CB2E50`), so INFERRED: an index of `0xD7` or more does
  not decode to itself.
- `lnum` and `lstr` select the supplied argument vector, `gnum` and `gstr` the
  [global vector](rich-text-global-parameters.md). Indices count from one.
- Orders 4 to 9 test a prefix only. INFERRED: a text operand that starts with
  one of these words cannot be written as plain text.

### Worked examples

INFERRED from the rules above.

| Notation | Bytes |
|---|---|
| `<key>` | `02 17 01 03` |
| `<icon2(450,50)>` | `02 1E 05 F2 01 C2 33 03` |
| `<icon2(451,50)>` | `02 1E 05 F2 01 C3 33 03` |
| `<fixed(0,101)>` | `02 2E 03 01 66 03` |
| `<num(lnum1)>` | `02 20 03 E8 02 03` |
| `<string(lstr2)>` | `02 29 03 EA 03 03` |
| `<if([lnum1==1],ab,cd)>` | `02 08 0D E4 E8 02 02 FF 03 61 62 FF 03 63 64 03` |

## ME-05: Text around tags

`0x00CB52C0` compiles a text that can hold tags. String operands use the same
routine through `0x00CB5430`, so tags nest without a fixed limit. STATIC.

- `<` compiles a tag and continues after it.
- A backslash is dropped and the next byte is copied as text.
- The bytes `0x0A` and `0x0D` are dropped. A line break has to be `<br>`.
- Every other byte is copied, a literal `>` included.

Before that pass, `0x00CB5070` rewrites quotes and spaces by the quote style.
The table is at `0x00CB52A0`. A style above 5, compared unsigned, skips the
rewrite. STATIC. The languages are those of the
[language index](sqwt-form-locale-resolution.md#the-language-token). INFERRED.

| Style | Double quote | Single quote | Space |
|---|---|---|---|
| 0, 4, 5 | U+201C and U+201D in turn | U+2018 and U+2019 in turn | Kept |
| 1, English | U+201C and U+201D in turn | Kept | `<nbsp>` before a `.` that is not followed by another `.` |
| 2, German | U+201E and U+201C in turn. `\"` gives a plain quote | Kept | As style 1 |
| 3, French | U+201C and U+201D in turn | Kept | `<nbsp>` before `;`, `:`, `!`, `?`, `.`, U+226B or U+00BB, and after U+226A or U+00AB |

The rewrite covers the whole input, the operands of tags included, and runs
again on each string operand because that operand goes through `0x00CB52C0`.
INFERRED: under styles 0, 4 and 5 the quotes of a `'x'` operand in a whole text
become curly, so order 2 of ME-04 does not match it.

The initial style is `-1` and the traced store is the one in slot `+0x10`. So
the slot `+0x14` form applies no rewrite before the first slot `+0x10` call.
INFERRED.

## ME-06: Errors

| Return | Cause | Message at encoder `+0x14` |
|---|---|---|
| `-1` | Unknown tag name | None. The output receives `<WARNING: unknown macro code ('%s')>` with the name, and compilation continues |
| `-4` | A condition with no operator or more than one | `ERROR: syntax error (no condition : '%s')` |
| `-5` | An empty right side | `ERROR: syntax error (no right param : '%s')` |
| `-6` | An empty left side | `ERROR: syntax error (no left param : '%s')` |
| `-7` | A nested tag that is not closed | `ERROR: syntax error (not closed : '%s')` |
| `-8` | An operand of the wrong kind | `ERROR: mismatch parameter type ('%s' is not numeric)` or `... is not string)` |

The return tests are at `0x00CB6410..0x00CB64AC` and `0x00CB4C40..0x00CB4CB8`,
the unknown name arm at `0x00CB67F1..0x00CB687B`. STATIC.

- In a whole text, a return below `-1` stops the compilation and replaces the
  output with the message (`0x00CB53E1..0x00CB53EB`). An error inside a nested
  string operand is passed up the same way.
- In the single tag form the message does not reach the output. A syntax error
  of the tag itself leaves the output empty. A type error, or an error inside a
  string operand, leaves `0x02` and the code without a payload, because both
  are written before the operands are encoded (`0x00CB6634..0x00CB665B`).
  STATIC.
- Without such an error a whole text returns -1 when one of its own tags has an
  unknown name (`0x00CB537A..0x00CB5380`). A tag keeps the highest operand
  result, starting from 0 (`0x00CB6745..0x00CB674B`), so an unknown name inside
  an operand is not reported. STATIC.
- A tag whose name is never ended writes nothing and reports nothing
  (`0x00CB65DD..0x00CB65E3`). STATIC.

## ME-07: Callers

A scan listed calls through a vtable cell at `+0x10` or `+0x14` with two
arguments and a string result. It found these uses of the encoder. STATIC for
each call.

| Call | Notation | Result goes to |
|---|---|---|
| `0x004DC2DA` | `<key>` (`0x00F90D48`) | UI container `+0x177B0` (`0x004DC2E2..0x004DC2E4`) |
| `0x004DC308` | `<icon2(450,50)>` (`0x00F90D50`) | UI container `+0x17860` |
| `0x004DC336` | `<icon2(451,50)>` (`0x00F90D60`) | UI container `+0x178B4` |
| `0x00C9BD25` | `<fixed(%d,%d)>` (`0x01108DB0`), formatted from a Completion record | The first output of `0x00C9BC40` |

The first three run once, in the container constructor `0x004DBF40`. The
receiver is the TextModule at container `+0x554` (`0x004DC05F..0x004DC068`).
STATIC.

- `+0x177B0` is the suffix that the log dispatcher `0x004D6D90` joins to a line
  whose flag byte is nonzero (`0x004D6DC0..0x004D6DF9`). Such a line ends in
  the page break token `02 17 01 03`
  ([TP-03](text-processor-tokens.md#tp-03-tokens-0x15-and-0x17)). The native
  `_appendMessagePool` sets that flag and `_appendLogPool` does not
  ([pool feed](logcontrol-pool-feed.md)). INFERRED for the joined bytes.
- `+0x17860` and `+0x178B4` are passed to the Completion setup `0x00C9D550`
  (`0x004DA775..0x004DA793`). They are the marker frames of an
  [auto-translate phrase](logcontrol-line-format.md).
- The `<fixed>` token is the form a selected phrase has in chat text. Record
  selection and the path to the message field are in
  `xivl-client-structs:docs/autotranslate-selection-contract.md`, AT-COMP-005,
  AT-COMP-007 and AT-CHAT-002. The two numbers are the low 7 bits of the record
  dword, sign-extended, and the dword shifted right by 7. A low part of -1 or
  -2 returns before the compile (`0x00C9BC9E..0x00C9BD05`). STATIC.

No caller of the whole text slot `+0x10` was found. The scan cannot exclude a
computed call or one with another shape. So the text form, its quote styles and
the names other than `key`, `icon2` and `fixed` have no traced use.

## ME-08: `_replaceMacroCodeString`

The callback `0x006FF600` takes a text, a pattern and a replacement and returns
the text. Registration and the argument cells are in
`xivl-client-structs:docs/global-native-contract.md`. When the third cell has
tag 6 the text is returned unchanged (`0x006FF6E4..0x006FF6E8`). STATIC.

`0x00445450` then looks for any byte from `0x01` to `0x1F` in the text and
selects one of two loops. Both compare bytes exactly, replace every accepted
hit from left to right and continue after the inserted value, so a value is
not searched again. STATIC.

### Text without control bytes

`0x0067AC00` works with UTF-8 character positions. It has no guard for an empty
pattern. The find `0x004465A0` answers position 0 for one
(`0x004465BD..0x004465CC`), so the loop does not end and the text grows.
INFERRED. The character counter has its own hang on malformed input
([wire text encoding](../net/wire-text-encoding.md#decoder-and-character-counter)).

### Text with control bytes

The loop at `0x006FF86B..0x006FF94C` works with byte positions and one tracked
span. `A` is the span start, `B` its end and `p` the search position. The start
byte is `0x02` (`0x012C3116`) and the end byte `0x03` (`0x012C3115`). A missing
position is `-1`, compared as an unsigned value. STATIC.

1. Set `A` to the first `0x02` and `B` to the first `0x02` at or after `A`,
   which is `A` itself (`0x006FF81D..0x006FF869`). Set `p` to 0.
2. Find the pattern from `p` as hit `h`. Stop when there is none.
3. If `h > B`, set `A` to the first `0x02` at or after the end of the hit and
   `B` to the first `0x03` at or after `A`. Without a further `0x02` both are
   `-1`.
4. If `h < A` or `A` is `-1`, replace the hit, set `p` after the inserted value
   and, unless `A` is `-1`, shift `A` and `B` by the length change. Go to
   step 2.
5. Otherwise set `p` to `B + 1` and go to step 2, unless `h > B`. In that case
   leave `p` and go to step 2.

INFERRED consequences, checked with a small model of these steps:

- A hit inside the first span of a text is replaced. Only a hit that starts at
  the first `0x02` itself is skipped.
- Protection covers only the first span after the latest hit that was found
  past the tracked span. A hit in a later span is replaced when no hit lies
  between the two spans.
- The end search does not read the token length. A payload byte `0x03`, which
  is the integer literal 2, ends the span early.
- When the tracked span has no `0x03` and a hit lies after its `0x02`, a value
  of the same length as the pattern makes the loop endless. A longer value lets
  that hit be replaced and a shorter one ends the search.

### Placeholder codes

The client's placeholder codes are Lua strings and not native data. The one
recorded user is `DesktopWidget.convertPronouns`, which calls the native once
per code through `replaceString`. It runs for the `/echo` command, before the
local line is written. The order, the source of each value and the conditions
are in
`xivl-client-scripts:docs/echo-pronoun-conversion.md`, "Ordered replacement
preparation", and the caller in
`xivl-client-scripts:docs/local-echo-client-request.md`.

| Codes, in replacement order | Value |
|---|---|
| `<me>`, `<p0>` | Player name |
| `<t>` | Main target name, only with a target |
| `<lastst>` | Last subtarget name, only when not empty |
| `<lastat>` | Last attacker name, only with an attacker |
| `<p1>` up to `<p8>` | Party member names without the player, numbered without gaps |
| `<hp>`, `<hpp>`, `<mp>`, `<mpp>`, `<tp>` | Current and maximum value, or percent |
| `<pos>` | Map position, only when both parts are at least 0 |

There is no failure text. A code whose value is missing stays in the line as
typed. INFERRED: a player name that contains a later code is replaced again by
that later call. `<t>` and `<me>` have a second, unrelated reader in the
[debug input callback](../script/state-callback-fire-contracts.md). The
command target argument `<t>` is resolved by the command clauses and not by
this replacement.

## ME-09: TextMacroParameterSetter

`TextModuleAdapter::TextMacroParameterSetter` does not search text. It fills
elements of the global vector that the `gnum` and `gstr` operands read, just
before a sheet row is formatted.

Its nested `TargetNameListener` (vtable `0x00FDFF98`) holds one record pointer
at `+0x04`. Slot 1 (`0x00778030`) does nothing when the pointer is null and
otherwise copies the delivered name into the record through `0x00777FE0`.
STATIC. The request that arms it, the wait for the name and the result for a
target that cannot be resolved are in
[BL-06](battle-log-line-path.md#bl-06-sink-resolver-and-the-parameter-record),
and the element numbers in
[BL-07](battle-log-line-path.md#bl-07-global-context-elements).

## Reproduction bounds

Ranges are half-open.

| Range | Purpose | SHA-256 |
|---|---|---|
| `[0x00CB2210,0x00CB23CC)` | Integer encoder | `92f2e63e7c1724e7e14e5c39d42564c7e503961c76fed1d9e7de6724400d846f` |
| `[0x00CB4D30,0x00CB4E26)` | Nested tag copy and its tables | `6ced3e540efe7543f544a84d0edc36c68095fd65584722da53f8dc25bb11094c` |
| `[0x00CB4E60,0x00CB5062)` | French quote style | `501ddf0ac537af7159b7df2d927f91c20b8bbea9bf5ccf7c230c6916938dc173` |
| `[0x00CB5070,0x00CB52B8)` | Quote styles and their table | `f4b8f11682d1f07e7dacf9b026470e12853ce20d65c1a559616e579b62def388` |
| `[0x00CB52C0,0x00CB5408)` | Text compiler | `95c59dac417b9dcd9ad67b73336ad4aa29164671bed3b0939ed2c6a948727fc7` |
| `[0x00CB5430,0x00CB5562)` | String operand | `d2dfa9fdec2587ab828889c95f8ca90f2ca611e29eb2d621b7ef5e44e14d947d` |
| `[0x00CB5570,0x00CB5F98)` | Operand encoder | `747461bf61c2b8b1f77b7048d9579de4ad5723488e4ef212dd72bacd2fd84b11` |
| `[0x00CB5FA0,0x00CB6269)` | Condition parser | `0102064a922daa16bc3db56d562b4b7d9bd1357a99d7acd1f9188526ac6deb45` |
| `[0x00CB6270,0x00CB6510)` | Tag parser | `6af636bd2c2e68ad6c2c398fa41c8c765ed7b9ac06adc51d1552b5372e8f1122` |
| `[0x00CB6510,0x00CB6880)` | Tag compiler | `3847aad824dff92c6309c5b077f3f6d285f352b71eaeb19134abd68a48414527` |
| `[0x00CB68A0,0x00CB840A)` | Constructor and registry | `1d7a811aa3bd2e9c6a1c758d8cfcc511b1af8b95e3a4c7d3d3b7a532cea985cd` |
| `[0x006FF600,0x006FFAB2)` | `_replaceMacroCodeString` | `e879f8f4bc46b1049071a2036821183359fe9284de562a6e5f5c7e6440040da8` |
| `[0x0067AC00,0x0067AC78)` | Plain replacement | `e640de9473e0a92a7b0d764df8e2e5ba63397f1d62df919c2751f9fbacf3a619` |

The tag names, type strings, condition words and messages are the literals in
`0x0110C834..0x0110CC14`. The quote pointers are at `0x0130C1D8..0x0130C1FF`.

## Open

- Whether anything calls the whole text slot `+0x10`, or reads the error text
  at encoder `+0x14`.
- What the bounded print `0x009D4F83` does when an error text is longer than
  its `0x100` byte buffer, or a warning longer than `0x80` bytes.
- Whether a player can type the control bytes that select the second
  replacement loop. A selected auto-translate phrase puts a token in the line.
- What an echo line looks like when its text holds several tokens.
- Which Lua values reach the replacement as tag 6.
- What the store of the page break token into container `+0x177B0` does to the
  hold of a message line. The release path was not followed here.
