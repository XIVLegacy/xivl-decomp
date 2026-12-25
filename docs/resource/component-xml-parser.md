# Component::Xml DOM parser dialect

The client parses its own XML text with a small hand-written parser,
`Component::Xml::DOMParser`. It accepts a loose subset of XML. It takes UTF-8
only, has five named entities, knows nothing of namespaces, and keeps
attributes in document order. This page gives the full rule set, the tree it
builds, what a malformed document leaves behind, and who calls it.

Three results matter most to an implementer:

- Tab, CR and LF are deleted from text, comments and CDATA. They are not turned
  into spaces. Attribute values keep them.
- A document that fails to parse is not discarded. The tree built so far stays
  in the parser, and no caller tests the returned error.
- A `>` ends a tag in the outer scan even inside a quoted attribute value. The
  element is still built correctly, but the tail of the tag is read again as
  text.

## Input and method

The input is FINAL FANTASY XIV 1.23b `ffxivgame.exe`, build `2012.09.19.0001`,
PE32 x86, 15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Addresses are VAs at image base `0x00400000`.

Capstone x86-32 disassembly of the section-mapped PE gives the instructions and
tables. Class names come from the
[RTTI catalog](../../config/ffxivgame.rtti.json), which stores RVAs. Its
`0xc76eb8` for `DOM_Document` is VA `0x01076EB8`.

The rules were also checked by emulation. Unicorn 2.1.4 ran the bytes of the
entity table initializer `0x00F2DDA0`, the constructor `0x00DC2250` and the
parser `0x00DC2C60`. Only the allocator, the free routines, the exit handler
registration and the checked iterator failure handler were replaced. A separate
model written from the rules below gave the same return value, tree and name of
the final current node for more than 10000 generated inputs and for the 1157
decoded files described under [Installed markup](#installed-markup). Inputs for
which the model predicts a read past the end or an endless loop were not
compared.

STATIC marks instructions or data. EMULATED marks a result also seen in that
run. MEASURED marks the installed files. INFERRED marks a conclusion. Nothing
was observed in a running client.

## Objects

### Parser

STATIC. The parser object is 16 bytes. Its vtable is `0x01129BB4`.

| Offset | Content |
|---:|---|
| `+0x00` | Vtable. Slot 0 is the destructor `0x00DC2E20`, slot 1 the element factory |
| `+0x04` | Document |
| `+0x08` | Constructor argument, a document supplied by the caller or 0 |
| `+0x0C` | Current node, the open element or the document |

The constructor `0x00DC2250` allocates a `DOM_Document` when its argument is 0.
Otherwise it uses the supplied one. The current node starts at the document.
The destructor deletes the document only when `+0x08` is 0. A supplied document
belongs to the caller.

`0x00DC2C60` resets neither the document nor the current node. A second call on
the same parser adds to the first tree at the node where the first call stopped
(EMULATED).

| Factory | Parser class | Element built |
|---|---|---|
| `0x00DC21E0` | `DOMParser` | `DOM_Element`, `0xDC` bytes |
| `0x009828E0` | `SqwtDOMParser`, vtable `0x01076F08` | `Sqwt::Xml::XmlElement`, `0xF4` bytes, whose `DOM_Element` part is at `+0x08` |

Only elements go through the factory. The other node types are always the
`Component::Xml` classes.

### Nodes

STATIC. The base constructor is `0x00DC3450`. The type at `+0x04` uses the W3C
node type numbers.

| Class | Vtable | Type | Name string |
|---|---|---:|---|
| `DOM_Node` | `0x01076F3C` | from the caller | from the caller |
| `DOM_Element` | `0x01129BF0` | 1 | tag name |
| `DOM_Attr` | `0x0106C8A0` | 2 | attribute name |
| `DOM_Text` | `0x01129C1C` | 3 | `#text` |
| `DOM_CDATASection` | `0x01129C48` | 4 | `#cdata-section` |
| `DOM_Comment` | `0x01129C74` | 8 | `#comment` |
| `DOM_Document` | `0x01076EB8` | 9 | `#document` |

| Offset | Content |
|---:|---|
| `+0x04` | Type |
| `+0x08` | Parent |
| `+0x0C` | Next sibling |
| `+0x10` | Previous sibling |
| `+0x14` | Name, a `0x54` byte string object |
| `+0x68` | Value, a `0x54` byte string object |
| `+0xBC` | Child vector, begin at `+0xC0`, end at `+0xC4` |
| `+0xCC` | Element only: attribute vector, begin at `+0xD0`, end at `+0xD4` |

Append child `0x00DC34E0` sets the parent and both sibling links and pushes the
node at the end of the child vector. Attributes are not children. Their parent
and sibling fields stay 0.

| Slot | Base result | Element result |
|---:|---|---|
| 1 | false, `0x005C5C80` | true when the attribute vector is not empty, `0x0099AE70` |
| 2 | set name | same |
| 3 | set value | same |
| 4, 5 | static empty vector `0x0137B238` | attribute vector |
| 6 | static empty string `0x0137B248` | value of the attribute node passed in, `0x0099ADE0` |
| 7 | static empty string `0x0137B248` | value of the attribute with the name passed in, `0x0099ADB0` |
| 8, 9 | child vector | child vector |

Slot 7 returns the static empty string for a missing attribute. A caller can
tell a missing attribute from an empty one only by that address, as
`0x00DC2F3E` does. The name search `0x00DC2E60` compares length and bytes, so it
is case sensitive.

## Outer scan

STATIC and EMULATED. The entry takes a byte pointer and a length.

1. A negative length means the length up to the first NUL (`0x00DC2C81`). Any
   other length is used as given, and a NUL does not end the scan.
2. A UTF-8 byte order mark at offset 0 is skipped (`0x00DC2C99`). No other mark
   is recognised.
3. The scan then runs byte by byte through four states. The state table is at
   `0x00DC2E10`.

| State | Ends at | Action |
|---|---|---|
| 0, text | `<` | Hand the text since the last tag to the text rule. Go to state 1 |
| 1, tag | `>` | Hand the bytes between `<` and `>` to the tag rule. Go to state 0 |
| 2, comment | `-->` | Step to the final `>` and go to state 1, which ends the tag there |
| 3, CDATA | `]]>` | Same as state 2 |

Only the byte directly after `<` can select state 2 or 3. It selects state 2 for
`!--` and state 3 for `![CDATA[`. The match is case sensitive. The search for
the end starts after the opener, so `<!-->` and `<!--->` do not close
themselves.

At the end of the input the function returns 0. Text after the last tag, an
unfinished tag, an unfinished comment and an unfinished CDATA section are all
dropped without an error. Elements that are still open are not an error either.

## Text

STATIC and EMULATED, `0x00DC2AF0`. For each run between tags:

1. An empty run gives no node. A NUL ends the run early.
2. Every tab, LF and CR is deleted (`0x00DC3AA0`). Words separated only by a
   line break are joined.
3. If nothing is left, or only spaces (`0x20`), no node is made.
4. The remainder is decoded from UTF-8, its entities are replaced, and it is
   encoded again.
5. A `DOM_Text` child is added to the current node. Leading, trailing and
   repeated spaces are kept.

Because step 3 comes before step 4, `&#32;` alone makes a text node with one
space, and `&#10;` gives a real line feed. Text outside the root element
follows the same rule and becomes a child of the document. A comment between
two runs leaves two text nodes. They are never merged.

## Tags

STATIC and EMULATED, `0x00DC2560`. It returns 0 for success and 1 for an error.
Whitespace here means space, tab, LF and CR.

An empty span (`<>`) is an error. Leading whitespace is skipped. The next byte
selects the arm.

| Byte | Arm |
|---|---|
| `?` | Ignored. This covers the XML declaration, so its `encoding` has no effect |
| `!` | Comment, CDATA or ignored |
| `/` | End tag |
| other | Start tag |

The `?` and ignored `!` arms end at the first `>`. A processing instruction with
a `>` in it leaves its tail as text. So does a `DOCTYPE` with an internal
subset. Its declarations are not read, and custom entities do not exist.

### Names

`0x00DC2110` takes the longest run of ASCII letters, digits, `-`, `.`, `:` and
`_`. Any of them may come first. A name of length 0 is an error. A byte of
`0x80` or more ends a name, so names are ASCII only.

A colon is an ordinary name byte. There is no namespace table and no prefix
check. `x:Key` is the literal attribute name, bound or not. `xmlns` and
`xmlns:x` are stored like any other attribute. The
[markup visitor](sqwt-markup-factors.md) `0x00946940` skips those two names by
string compare at `0x009469B9` and `0x009469C9`.

### Comments and CDATA

| Kind | Needs | Value |
|---|---|---|
| Comment | span of at least 5 bytes, `!--` at the start and `--` at the end | the bytes between them |
| CDATA | span of at least 10 bytes, `![CDATA[` at the start and `]]` at the end | the bytes between them |

Both delete tab, LF and CR from the value. Neither replaces entities nor checks
UTF-8. Both add a child to the current node, even with an empty value. A comment
is therefore visible to code that walks children by index. Any other `!` tag is
ignored with result 0.

### Start tags

1. Read the name.
2. Build the element with the factory, set its name, and add it to the current
   node. This happens before any attribute is read.
3. Skip whitespace. A `/` ends the tag as an empty element. The current node does
   not change, and everything between `/` and `>` is ignored.
4. A `>` ends the tag. The element becomes the current node.
5. Otherwise read an attribute and return to step 3.

### Attributes

1. Read a name. The next byte must be `=`. Whitespace before `=` is an error,
   and so is a name without a value.
2. Whitespace after `=` is skipped.
3. A value opens with `"` or `'` and runs to the next byte equal to the opening
   quote. The other quote, `<`, `>` and line breaks are allowed inside.
4. A quoted value that is not empty is decoded, its entities are replaced, and
   it is encoded again. A NUL ends the stored value. Tab, LF and CR stay.
5. A value that does not open with a quote is stored as empty, and nothing is
   skipped. The parser then reads those bytes as the next attribute name.
   `x=1/>` is an error, `x=/>` gives an empty value, and `x=y="2"` gives an empty
   `x` and `y` with the value `2`.
6. No whitespace is needed between a closing quote and the next name.

Store rule `0x00DC33B0`: a new name is pushed at the end of the vector. A name
that is already present is not an error. The new attribute node replaces the old
one in the old position, and the old node is deleted. Vector order is therefore
document order of first appearance, with the last value. The markup visitor walks
the vector forward from index 0 (`0x009471CC..0x0094721D`), so it sees the same
order.

### A `>` inside a value

The outer scan does not track quotes. The tag rule does, and it reads past the
span it was given. For `<a x="1>2" y="3">`, the tag rule stores `x` as `1>2` and
`y` as `3`, and opens `a`. The outer scan resumes after the first `>`, so
`2" y="3">` becomes a text child of `a`. For an empty element the leftover
becomes text of the parent. Writing `&gt;` avoids this.

The value scan has no length limit. A missing closing quote makes it read on
through the buffer, and past its end when no such quote follows.

### End tags

The name directly after `/` is compared with the name of the current node. On a
match the parent becomes current, and the rest of the tag is ignored. A
mismatch, whitespace after `/`, or an end tag with no open element is an error.
There is no recovery to an outer element.

## Entities

STATIC and EMULATED, `0x00DC22D0`. It works on 32-bit characters and serves both
text and attribute values. The initializer `0x00F2DDA0` fills the table at
`0x0137B028`, with a stride of `0x58` and the character at `+0x54`.

| Name | Character |
|---|---|
| `quot` | `0x22` |
| `apos` | `0x27` |
| `amp` | `0x26` |
| `lt` | `0x3C` |
| `gt` | `0x3E` |

A sixth entry with an empty name ends the table. At each `&`:

1. Find the next `;` in the rest of the string, across spaces and other `&`
   bytes. With none, the `&` is literal.
2. `#x` starts a hexadecimal number with digits of either case. `#` starts a
   decimal one. An uppercase `#X` is read as decimal and is therefore invalid.
3. An invalid digit makes the whole number 0. So does an empty number. The
   reference is consumed up to `;`.
4. Numbers wrap at 32 bits. There is no range check, so a surrogate value is
   encoded as three bytes. A value of `0x80000000` or more adds no bytes.
5. Another name is compared with the table, case sensitive. A match is replaced.
   An unknown name leaves the `&` literal, and scanning goes on with the next
   character, so `&nbsp;` stays as written.

Character 0 ends the re-encoded string. A bad or zero number such as `&#zz;` or
`&#0;` therefore cuts off the rest of that text run or attribute value.
Replacement is one pass. `&amp;lt;` gives `&lt;`.

## Encoding

STATIC and EMULATED. Text and attribute values pass through the decoder
`0x00445850` and the encoder `0x00445670`. Lead bytes up to the old six byte
form are accepted. Continuation bytes are masked and not checked, so a malformed
sequence is rewritten rather than refused.

The character count `0x00445E50` runs first. It advances by 0 for a byte
`0x80..0xBF`, `0xFE` or `0xFF` in lead position, and then never ends. One stray
byte of that kind in text or in an attribute value hangs the parser. Names,
comments and CDATA do not reach that code. UTF-16 text with a byte order mark
hangs in the same way, because `0xFF` or `0xFE` is its first text byte.

A lead byte cut off at the end of the string makes both the count and the
decoder step over the NUL and read beyond the string.

## Errors

STATIC and EMULATED. The return value is 0 or 1. There is no message, position
or error field. On 1 the parser stops at once and ignores the rest of the input.

| Input | State left behind |
|---|---|
| `<>`, or a tag with no name | Earlier tree only |
| Wrong end tag | Earlier tree. The open element stays current |
| Bad attribute | The element exists with the attributes read before the bad one. It is not current |

Not errors: several root elements, text outside the root, no root, unclosed
elements, repeated attributes, unknown entities, undeclared prefixes, a bare
`&`, `--` inside a comment, and `]]>` in text.

## Callers

STATIC. `0x00DC2C60` has 14 direct callsites and no data reference. None tests
the result. The callsite `0x0054919E` ends its function, so the value reaches
the async worker, which calls it at `0x004BB6D4` and does not use the result. A
failed form is used as far as it was built.

| Callsite | Use |
|---|---|
| `0x0054919E`, `0x005492C1` | [Async parse tasks](async-work-module.md#xaml-parse-tasks) |
| `0x006A3DDD` | `\system\ingame\NamePlateWidget.form` |
| `0x007951D0` | `\system\ingame\DamagePlateWidget.form` |
| `0x00796999` | `\system\ingame\LevelUpWidget.form` |
| `0x00796F0F` | `\system\ingame\LinkPopupWidget.form` and `LinkCountPopupWidget.form` |
| `0x00797564` | `\system\ingame\EXPPopupWidget.form` |
| `0x00797C08` | `\system\ingame\CountdownPopupWidget.form` |
| `0x0096A5C7` | Markup text arm `0x0096A580`, the [form loader](../input/sqwt-press-focus-script-query.md#loader-and-dispatch) and five other callers |
| `0x00983573` | Shared document arm `0x00983290` of a resource dictionary |
| `0x00983783` | [External SML document](sqwt-xpath-data-sources.md#external-sml-documents) |
| `0x0099F5DF` | Style reader `0x0099F560`. `0x0099E360` walks the document children from the first until one is named `StyleResources`, with no end test. Its `Source` is then read |
| `0x009AACA4` | [Skin reader](sqwt-skin-texture-filename.md), then `0x009AA8D0` |
| `0x00C98B24` | `Component::Excel::ExcelModule` slot 1, then every `sheet` element |

The six in-game widgets build one parser per form on first use and keep it in a
global. The link popup keeps two, at `0x0134CCA0` and `0x0134CCA4`. The two
resource dictionary arms supply a `Sqwt::Xml::XmlDocument` that outlives the
parser. Only `0x00983783` runs under the `SqwtDOMParser` vtable. The
construction at `0x00983553` leaves the base vtable in place, so that arm builds
plain `DOM_Element` nodes. The others use a parser on the stack, or the one
inside the loader object.

`0x00DC36F0` is the by-name collector that the Excel module uses. It empties the
output vector, then adds every descendant with the given name in document order.
The start node is not tested.

## Installed markup

MEASURED. The input is every `.form`, `.tpl`, `.style`, `.skin`, `.sml`, `.css`
and `.xml` file under `client/sqwt` of one installed tree, 1157 files. Each was
decoded with the SQEX basename rule of `xivl-tools:tools/blowfish.py`.

- All 1157 return 0 and end with the document as current node (EMULATED).
- No file has text nodes, CDATA, a processing instruction or a `DOCTYPE`.
- All 12 `.sml` files have comments. 11 of them and both `.css` files start with
  a UTF-8 byte order mark.
- No file repeats an attribute or has a raw `>` in a value.
- Four forms use `&#xD;&#xA;` in an attribute, which gives CR LF in the value.
- `system/common/Staffroll.form` uses `x:Key` without a declaration, and
  `system/common/stafflist.xml` has a bare `&` on line 143. The Expat parser
  rejects both. This parser accepts both, and the `&` stays literal.
- The two `.css` files are not XML and give an empty document.
- For the other 1153 files, Expat gives the same local element names in the same
  order with the same attribute counts, `xmlns` declarations left out.

## Open

- The five direct callers of `0x0096A580` other than the form loader
  (`0x005180CE`, `0x00538F32`, `0x006964F8`, `0x0096B2EC`, `0x0096B73E`) were
  not traced for the text they supply.
- Which consumers besides the markup visitor walk children without testing the
  node type was not listed. A comment or text child could shift an index there.
- The document classes `Sqwt::Xml::XmlDocument` and `XmlElement` were read only
  for the factory and their base offsets.
- Allocation failure was not traced.
- A running client was not used. The hang on a stray byte and the read past an
  open quote were not observed live.
