# Sqwt binding core

A Sqwt binding copies text between two dependency properties. The source
property prints itself to text and the target property parses that text. There
is no typed conversion step between them, so the coercion rules are the
printers and parsers of the property types. This page gives the mode names and
default, source resolution, the first transfer, the transfer rule for each
later property change, what ends a TwoWay echo, the behaviour of missing
sources and paths, the converter classes, and the text table for each type.

The main rules are:

- A binding without a recognized `Mode` behaves as `TwoWay`.
- The first transfer happens when the target element is activated, not when
  the markup is read.
- Every delivered change transfers at once. No update trigger, fallback value,
  string format key or one-time mode exists in the binding text reader.
- A read that fails leaves the target unchanged. A text that does not parse
  gives the default of the parser, not an error.
- The class spelled `DefalutConverter` adds no conversion.

## Input and method

| Item | Identity |
|---|---|
| Executable | `ffxivgame.exe` |
| Retail build | FINAL FANTASY XIV 1.23b, `2012.09.19.0001` |
| Size | `15996808` bytes |
| SHA-256 | `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9` |
| Image base | VA `0x00400000` |
| Instruments | Capstone x86-32 disassembly of the file-backed PE sections, dword and string reads, a raw dword and direct call search, `ghidra-cli` names for the C runtime helpers |

All addresses are VA. The work is static. Nothing here was observed in a
running client.

- STATIC: read from instructions or data at the cited address.
- INFERRED: joined from static facts. The join is stated.
- MEASURED: a lexical count over the installed `client/sqwt` markup.
- UNKNOWN: not established.

`B` is the complete binding object. `W` is the working text of one transfer.

## Classes and tables

| Table | Class | Position | Role |
|---|---|---|---|
| `0x01079C88` | `BindingBase` | `B` | primary, slot 2 is the pure virtual stub `0x009D364D` |
| `0x01079C4C` | `BindingBase` | `B+0x18` | dependency object part |
| `0x01079CD8` | `Binding` | `B` | primary, holds the behaviour below |
| `0x01079C9C` | `Binding` | `B+0x18` | dependency object part |
| `0x0107A1BC` | `IValueConverter` | object | slots 14 to 17 are the pure virtual stub |
| `0x0107A164` | `DefalutConverter` | object | the RTTI spelling |

The primary `Binding` table has these slots. STATIC.

| Offset | Function | Role |
|---:|---|---|
| `+0x00` | `0x0099A310` | destructor |
| `+0x04` | `0x0094C3A0` | release of one registration, shared with `BindingBase`, see [Detach](#detach) |
| `+0x08` | `0x00998A40` | property change notification |
| `+0x0C` | `0x00999350` | activation |
| `+0x10` | `0x009993C0` | forward transfer, source to target |
| `+0x14` | `0x00998AD0` | back transfer, target to source |

The constructor `0x00999C70` runs the base constructor `0x00999AB0` and stores
mode 0 at `0x00999C85`. The fields up to `+0x78` are listed in
[XPath binding resolution](sqwt-xpath-data-sources.md#binding-resolution).
The others are below. STATIC.

| Field | Content |
|---|---|
| `B+0x14` | 16-bit count of registrations |
| `B+0x16` | flag byte, bit `0x01` set means the binding is deleted when the count reaches zero |
| `B+0x7C` | pending converter name, a string object |
| `B+0x9C` | object the binding is registered on |
| `B+0xA0` | activated byte, set to 1 at `0x009992BF` |
| `B+0xA4` | mode byte |

`BindingBase` also registers four dependency properties of its own, `Source`,
`Target`, `Converter` and `XPath`, at `0x00F28260..0x00F282E3`. Their setter
`0x00998D70` dispatches through `0x00998E24`. The binding text reader does not
use these descriptors.

## Binding text

The brace tokenizer and the source slot are in
[Sqwt binding source arms](sqwt-binding-source-arms.md). The constructor
`0x00912340` reads the eight keys listed there. Any other key is stored in the
key map and never read, so it has no effect and gives no error. `Converter` is
such a key. Its only literal, `0x01079B90`, is referenced once, by the property
initializer at `0x00F282A1`. STATIC.

Key names are compared exactly. Mode values are compared without regard to
ASCII case, through `__stricmp` at `0x009D244E`. STATIC.

| `Mode` text | Literal | Mode byte | Store |
|---|---|---:|---|
| `OneWayToSource` | `0x01068414` | 3 | `0x00912733` |
| `OneWay` | `0x01068424` | 1 | `0x00912755` |
| `TwoWay` | `0x0106842C` | 2 | `0x00912777` |
| absent or any other text | | 0 | constructor value |

Modes 0 and 2 select the same code in both mode tables, `0x00998ABC` for
notification and `0x009993B0` for activation. The default is therefore `TwoWay`
in effect. A mode byte above 3 does nothing. STATIC.

A string search of the whole executable finds none of `OneTime`,
`FallbackValue`, `TargetNullValue`, `StringFormat` or `UpdateSourceTrigger`.
`Mode=OneTime` therefore gives mode 0. `ConverterParameter` is the only format
carrier, and only the types marked in [Text coercion](#text-coercion) use it.

A positional path is not supported. In `{Binding Value}` the word is read as a
key with no path meaning, so the binding is pathless. INFERRED from the token
loop, which starts reading keys at token 1.

The element form `<Binding .../>` is rebuilt as brace text and passed to the
same setter `0x00912850`. The factory at table `0x010834A0` opens with
`{Binding ` (`0x009CCF50`), appends each attribute as `key=value,`
(`0x009CCDC0`) and closes and sets it (`0x009CCE60`). It has the same keys and
the same limits. STATIC.

## Source resolution

The resolver `0x00911F50` runs these steps in order. STATIC.

1. If `XPath` is nonempty, take the object that the target's table slot
   `+0x1C` returns for the `Source` key, or the target element when that key is
   empty. If the object is not null, pick `XPathNode` or `DataContext` as the
   source property, as in
   [XPath binding resolution](sqwt-xpath-data-sources.md#binding-resolution).
2. If the source is still null and `ElementName` is nonempty, search by name
   from the target element (`0x009120AF..0x009120CD`).
3. If the source is null, fail (`0x009120D5`).
4. If `Path` is nonempty, look it up on the source through `0x00910F60`. The
   source becomes the owner that the lookup returns, and `B+0x5C` becomes the
   descriptor, or zero on a miss. This replaces a property chosen in step 1.
5. If the target property is known, register the binding through `0x00911ED0`
   and succeed.

The source slot written by the pre-parser is the source before step 1. It
starts as the target element itself, so `{Binding Path=X}` reads property `X`
of the element that carries it. An `ElementName` is ignored while the slot is
nonzero, because step 2 requires a null source. STATIC.

The `Source` key is read only inside step 1. The pre-parser clears the slot for
a `Source` key, so a binding with `Source` and neither `XPath` nor
`ElementName` has no source and fails. INFERRED from the two routines.

### Element names

The name is split on `:` by `0x004EC300` into a list of name hashes. An empty
last segment is dropped, and an empty earlier one is kept. The hash
`0x00910640` folds each character to upper case first, so names match without
regard to ASCII case. The number of segments is not checked. The search
`0x00910980` finds the first segment, then finds each next segment below the
previous match. One segment search tests the start object, then its children
depth first in order (`0x00910A10`). STATIC.

On a miss the search moves to the logical parent, table slot `+0x0C`, and
starts again from the first segment, skipping the subtree already searched. It
stops at a null parent or at the object held by `0x01356B90`, which it does not
search on the way up. `0x00910A80` is the only direct writer of that dword
found, and its one direct caller is at `0x0091B2FF`, in the code that also
stores the desktop pointer `0x01356E10` at `0x0091B2F3`. STATIC.

### Missing source and missing path

| Case | Result |
|---|---|
| No source at activation | the binding is deleted at `0x0091225B..0x0091228C` and the target is not written |
| Source found, `Path` empty and no `XPath` | pathless binding |
| Source found, `Path` not a property of it | same state as a pathless binding |
| Source property found but its read returns false | the transfer ends and the target is not written |

A pathless binding has `B+0x5C` equal to zero. On activation in mode 0, 1 or 2
it writes the handle text of the source object to the target, at
`0x00999A23..0x00999A67`. The handle text is `0x%p` (`0x01068CE0`), or empty
for a null object. A pathless binding never refreshes, because the notification
routine requires a source property. In mode 3 it transfers nothing. A
misspelled path on a text property therefore shows a handle instead of nothing.
STATIC for the branches, INFERRED for the visible result.

## Attachment and first transfer

`0x00912340` creates the binding when the setter receives brace text. The
target is the receiver, or the result of its table slot `+0x0C` when bit `0x02`
of the byte at `+0x20` is set. The constructor transfers nothing. STATIC.

| Condition at construction | Attachment |
|---|---|
| Source slot nonzero and `Path` not in the global qualified registry | resolve at once, `0x009127EC`, result ignored |
| Source slot zero, or `Path` in that registry | append to the target's list at `+0x14`, `0x009127F3..0x0091282D` |

A binding that fails to resolve at once is neither registered nor put on the
list, so no retry was found. The registry probe is `0x00910ED0`. `ElementName`
and `Source` clear the slot when they come last, so those bindings wait for
activation. STATIC.

Registration `0x00911ED0` puts the binding in the listener container at `+0x18`
of the registering object, which carries the target property, and of the source.
It repeats the bit `0x02` redirect when it stores the target. A pathless
binding uses the placeholder descriptor `0x01356B98` on the source side.
Registration does nothing when `B+0x9C` already names a different object.
STATIC.

The activation walk `0x00912190` of an object does the following. STATIC.

1. Set bit `0x01` of the byte at `+0x20`.
2. Call slot `+0x0C` of every binding in the listener container.
3. For each binding in the waiting list, in order, resolve it. Delete it on
   failure, else call its slot `+0x0C`.
4. Free the waiting list.

Binding activation `0x00999350` sets the activated byte, applies a pending
converter name, and requires a target, a source and a target property. Mode 0,
1 and 2 then run the forward transfer. Mode 3 runs the back transfer. This is
the initial transfer. STATIC.

Neither routine tests whether it ran before, so a second walk repeats the
transfer. The container holds a binding at both ends, so activating the source
object also repeats it. A binding attached at construction can transfer on a
source change before activation, because the notification routine does not read
the activated byte. INFERRED from the absence of those tests.

## Transfer on a property change

The notification routine `0x00998A40` receives the changed descriptor and the
object that changed. It requires a target, a source and both descriptors. A
source match means the descriptor and the object both equal the source pair. A
target match is the same test on the target pair. STATIC.

| Mode | On a source match | On a target match |
|---|---|---|
| 0, default | forward | back |
| 1, `OneWay` | forward | nothing |
| 2, `TwoWay` | forward | back |
| 3, `OneWayToSource` | nothing | back |

The source match is tested first. In modes 0, 1 and 2 a binding whose two ends
are the same property of the same object always runs forward. No focus test,
delay or queue exists in the routine. A `LostFocus` literal exists at
`0x0106C168`. Its one direct reference is a static initializer at `0x00F23090`,
outside the binding routines. The delivery of a change to this routine is in
[style animation reverse binding][listener].

### Forward transfer

`0x009993C0` runs these steps. STATIC.

1. With no source property, write the source handle text and stop.
2. With a converter, call its slot `+0x38` with the source, the source
   property, the `ConverterParameter` text and an empty `W`.
3. With no converter, set `W` to the `ConverterParameter` text and read the
   source property into `W` through `0x00911020`.
4. If the result byte is not 1, stop. The target is not written.
5. If `XPath` is nonempty, apply the
   [XPath evaluation](sqwt-xpath-data-sources.md#evaluation).
6. Write `W` to the target property through `0x00912850`, at
   `0x009999F9..0x00999A07`. The result is ignored.

### Back transfer

`0x00998AD0` requires a source property. It sets `W` to the
`BackConverterParameter` text. With a converter it calls slot `+0x3C` with the
target, the target property, `W` as the parameter and `W` as the output. With
no converter it reads the target property into `W`. If the result byte is 1 it
writes `W` to the source property. It applies no `XPath`. STATIC.

Both directions write through the generic setter, which treats text that starts
with a `{Binding` token as a new binding. A transferred value of that form would
create a binding on the receiving property. INFERRED, no such value was seen.

## What ends an echo

The binding has no in-progress flag and no re-entry test. An echo ends in the
property holder, which stores and notifies only when the new value differs. It
stores before it notifies. STATIC.

| Holder | Function | Equal test | Store | Notify |
|---|---|---|---|---|
| bool | `0x0099C780` | `0x0099C7DD` | `0x0099C7F1` | `0x0099C806` |
| float | `0x009B9320` | `0x009B937B` | `0x009B938A` | `0x009B93A4` |
| string | `0x009B2F60` | `0x009B2F9B` | `0x009B2FBE` | `0x009B2FDB` |
| object | `0x00999F00` | `0x00999F62` | `0x00999F8D` | `0x00999FAA` |

These holders also gate the write on two state bits, `0x01` and `0x02`. The
binding passes flag 0. A flag 0 write is refused when bit `0x02` is set, and an
accepted one clears bit `0x01`. A flag 1 write is refused when both bits are
clear. The refusal ends the transfer without an error. STATIC.

Two results follow in mode 0 or 2. Both are INFERRED.

- A lossy format changes the source. A float source bound with
  `ConverterParameter=%.f` to a text property receives its own rounded value
  back. The next forward text is equal and the echo ends.
- `ConverterParameter=Not` between two bool properties without
  `BackConverterParameter=Not` has no stable pair of values. Each side inverts
  the other, and no guard was found in the binding.

## Detach

The destructor `0x00999060` calls `0x00910C20` when `B+0x9C` is nonzero. That
routine removes the binding from the containers of both ends and clears the
source. When either end object is destroyed, its teardown `0x00911200` detaches
the bindings in its container the same way. STATIC.

Each registration adds 1 to the count at `B+0x14` and copies its third argument
into bit `0x01` of `B+0x16` (`0x00914279..0x00914296`). Container removal
`0x00914100` calls slot `+0x04` of the binding, `0x0094C3A0`, which subtracts 1.
At zero it deletes the binding when that bit is set (`0x0094C422..0x0094C440`).
Both resolve calls for brace text pass 1 (`0x009127E9`, `0x0091224F`). STATIC.

The teardown of either end therefore deletes a markup binding. No write to the
surviving end was found on this path, so that end keeps its last value.
INFERRED from those calls. The wider path is in
[replacement and detach][detach].

## Converters

| Slot | `DefalutConverter` | Behaviour |
|---:|---|---|
| `+0x38` | `0x0099B5C0` | copy the parameter to a working text, read the property through `0x00911020`, copy the working text to the output, return the read result |
| `+0x3C` | `0x0099B680` | jump to slot `+0x38` |
| `+0x40` | `0x0099B690` | return the converter |
| `+0x44` | `0x0099B6A0` | do nothing |

Slot `+0x38` gives the same text and result as the path with no converter. The
class therefore changes nothing. Its constructor `0x0099B550` stores the name
`Sqwt.Data.DefalutConverter` (`0x0107A144`), and the only direct call to it is
at `0x0069EC58`, in the constructor of the digit converter. STATIC.

The digit converter, table `0x00FCB104`, is the one derived converter found. Its
forward slot `0x0069ECF0` is in
[digit controls](sqwt-number-input-digit-grid.md#digit-controls-and-value-binding).
Native code installs it at `0x0069E750`, the only direct call to the converter
setter `0x00998CE0`.

A converter name path also exists. `0x00998F00` stores a name in `B+0x7C`
before activation. After it, the routine resolves the text as an object handle
and then in the name map at `0x01360E5C` through `0x0099B770`. Its only direct
caller is the activation code at `0x009992F2`, which runs only when `B+0x7C` is
already nonempty. No markup route that fills the field was found. Markup alone
therefore selects no converter. INFERRED.

The `Converter` descriptor of `BindingBase` is a third way to set a converter. The descriptor
setter `0x00998D70` parses its text as an object handle and stores the result in
the converter holder (`0x00998DD3..0x00998DF1`). The binding text reader never
writes that descriptor. STATIC.

## Text coercion

The result of a binding is the source printer followed by the target parser.
Word compares ignore ASCII case unless noted. The `W` column says whether the
printer uses the preloaded parameter. Other printers overwrite it, so a
parameter has no effect on them. STATIC.

### Bool, integer and float

| Type | Printer | `W` | Printed text |
|---|---|---|---|
| bool | `0x00989060` | yes | `True` or `False`, see below |
| integer | `0x00988A90` | yes | nonempty `W` as the format, else `%d` |
| float | `0x00988D50` | yes | nonempty `W` as the format, else `%f`, see [special float values](sqwt-binding-converter-parameter.md#special-float-values) |

| Bool parameter | Result |
|---|---|
| exactly `Not` | `False` for true, `True` for false |
| starts with `?`, two or more tokens | first token for true, second for false |
| starts with `?`, fewer tokens | the parameter text itself |
| anything else | `True` or `False` |

The `?` form splits on space, `?` and `:` (`0x01077310`), so a result cannot
hold a space. The `Not` compare is exact. In the brace form a comma, space, `=`
or closing brace ends the parameter first.

| Type | Parser | Rule | Bad or empty text |
|---|---|---|---|
| bool | `0x00988F90` | `True` is true | false, also for `1` |
| integer | `0x00988A30` | see [numeric conversion](sqwt-markup-font-numeric-properties.md#fm-03-preprocessing-and-signed-numeric-conversion) | 0, or the leading digits |
| float | `0x00988CD0` | `Auto` and `NaN` give -20000000.0, `PositiveInfinity` gives 10000000.0, else `atof` | 0, or the leading number |

The integer parser drops leading zeros and then uses base 0. `3.7` gives 3,
`010` gives 10 and `0x10` gives 16. An `@` or a sign before a zero keeps the
octal reading, so `-012` gives -10. An upper case `0X10` loses its zero first
and gives 0. INFERRED from the instructions and the `strtol` rules.

### Colour and thickness

The colour parser is `0x00914D40` and the printer is `0x00914E10`. A colour is
four floats, in the order alpha, red, green, blue. STATIC for the lanes. The
lane names follow the text order and are INFERRED here.

| Colour text | Four floats |
|---|---|
| empty | all -20000000.0, the unset value |
| `#` and hex digits | the 32-bit value, high byte first, each byte divided by 255 |
| anything else | all 0 |

There are no colour names. A six digit colour leaves the high byte 0, so its
alpha is 0. Bad digits after `#` give the value of the digits before them. More
than 32 bits of digits saturate to `0xFFFFFFFF` by the `strtoul` rule. The
printer writes empty text when the first float is the unset value, else
`#%02x%02x%02x%02x` with each float times 255, truncated.

The thickness parser is `0x009158A0` and the printer is `0x009147F0`, which
writes `%f,%f,%f,%f` in the order left, top, right, bottom.

| Comma fields | Left | Top | Right | Bottom |
|---|---|---|---|---|
| one | 1st | 1st | 1st | 1st |
| two | 1st | 2nd | 1st | 2nd |
| three | 1st | 2nd | 3rd | 2nd |
| four or more | 1st | 2nd | 3rd | 4th |

Each field is read by the C number reader, and bad text gives 0. A `%` right
after the number scales it when the desktop object at `0x01356E10` exists. The
value is divided by 100 and multiplied by the desktop float at `+0x1C4` for
left and right, or at `+0x1BC` for top and bottom. Without a desktop the sign
is ignored.

### Words and lengths

| Type | Parser | Words and values | Other text |
|---|---|---|---|
| Visibility | `0x00914580` | see [the Visibility table](sqwt-tab-scroll-text-parts.md#scrollviewer-and-scrollcontentpresenter) | Visible |
| scroll bar visibility | `0x00914460` | see the same section | `Auto`, 0 |
| horizontal and vertical alignment | `0x00914670`, `0x00914730` | see [alignment text](sqwt-number-input-button-frames.md#alignment-text-with-no-matching-word) | `Stretch`, 3 |
| text wrapping | `0x00914350` | `Wrap` 1, `WrapWithOverflow` 1 | `NoWrap`, 0 |
| orientation | `0x009143E0` | `Horizontal` 0 | `Vertical`, 1 |
| side | `0x009150B0` | `Left` 0, `Top` 1, `Right` 2, `Bottom` 3 | 0 |
| resize | `0x00914C80` | `NoResize` 1 | `CanResize`, 0 |
| drag | `0x00914CE0` | `NoDrag` 1 | `CanDrag`, 0 |
| navigation | `0x00915570` | `Cycle` 1 | `Continue`, 0 |
| font style | `0x009151F0` | flags `Italic` 1, `Oblique` 2, `FixedPitch` 8, found anywhere in the text, case sensitive | 0, printed `Normal` |
| length with unit | `0x00914F60` | text with `*` is type 2, `auto` is type 0, else type 1 with the number | type 1 with 0 |

The type names in the first column describe the words and are INFERRED. In the
length parser a star with no digit has the value 1. The wrapping printer
`0x009143A0` can write `WrapWithOverflow` for value 2, but the parser never
gives 2.

A string prints as itself. An object prints as a handle and parses through the
thread-local handle table. Empty or unknown handles give null, and so does an
object of the wrong class (`0x00915D00`, `0x00916860`, `0x00918FD0`).

A text that starts with `@` can be replaced or deferred before these parsers
run. See
[wrapper retention](sqwt-numeric-font-preprocessing.md#fp-01-wrapper-retention-delegation-and-sentinel).

### Common pairs

INFERRED by joining the tables, with no parameter.

| Source and target | Result |
|---|---|
| bool to Visibility | true is Visible, false is Collapsed |
| bool with `Not` to Visibility | true is Collapsed, false is Visible |
| Visibility to bool | always false |
| bool to integer or float | always 0 |
| integer or float to bool | always false |
| integer to Visibility | always Visible, also for 0 |
| float to integer | the whole part of the printed number, 0 for the two special floats |
| string to any type | the parser rule of that type |

## Installed markup

MEASURED over the 1154 `form`, `tpl`, `style`, `skin` and `sml` files below
`client/sqwt`, decoded with `xivl-tools:tools/blowfish.py`, with comments
removed. The counts are lexical and do not show that a binding runs.

| Mode text | Brace form | Element form |
|---|---:|---:|
| `OneWay` | 1875 | 24 |
| absent | 1048 | 0 |
| `TwoWay` | 56 | 0 |
| `OneWayToSource` | 26 | 0 |

Of the 3005 brace bindings, 906 have neither `Path` nor `XPath`. All 479 that
name a `Source` also have an `XPath`. No binding has the key `Converter` or
`BackConverterParameter`, and no parameter other than `%.f` and `%.0f` occurs.
The bool parameter forms are therefore unused by this markup. Fourteen bindings
combine `ConverterParameter=%.f` with no `Mode`. Their sources are the `Value`
and `Maximum` of experience bars in the `PlayerProfileWidget` and `StatusWidget`
forms. They are candidates for the rounding result in
[What ends an echo](#what-ends-an-echo).

## Relation to the sibling pages

| Page | What this page adds or changes |
|---|---|
| [Converter parameter](sqwt-binding-converter-parameter.md) | the back transfer, the meaning of `:` in an element name, the bool parameter forms |
| [Source arms](sqwt-binding-source-arms.md) | the reader of `B+0x64`, the zero slot attachment, and a name beside a nonzero slot, which is ignored |
| [XPath data sources](sqwt-xpath-data-sources.md) | that page lists `Converter` among the keys read by `0x00912340`, and the constructor does not read it |
| [Desktop relative source](sqwt-desktop-relative-source.md) | a nonzero slot with no `Path` and no `XPath` attaches at once and writes the desktop handle text at activation, except in mode 3 |

[detach]: sqwt-style-reverse-binding.md#observed-replacement-and-detach-boundaries
[listener]: sqwt-style-reverse-binding.md#observed-listener-and-reverse-transfer

## Open

- No transfer, echo or rounding was observed in a running client.
- Whether the holders of the experience bar `Value` and `Maximum` accept the
  flag 0 write of the back transfer at run time.
- Holders other than the four listed were not checked for an equal test.
- Which objects enter the converter name map at `0x01360E5C`, and any indirect
  caller of `0x00998F00`.
- The meaning of bit `0x02` of the object byte `+0x20`, beyond the redirect.
- The names of the desktop floats at `+0x1C4` and `+0x1BC`.
- The property types that use the length parser `0x00914F60` were not listed,
  and its printer `0x00915010` has no direct caller.
- Formats that do not match the value type, such as `%s` for a float, reach the
  C runtime unchecked. Their result was not traced.
