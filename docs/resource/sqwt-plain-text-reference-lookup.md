# Sqwt plain text reference lookup

The constructor-selected Sqwt text-reference path can defer a digits-only
`@N` value, look up row `N` in `xtx/_text_ui`, select a field from the
configured language, and supply successful output to the original named
property. TextBlock.Text and inherited Label.Content reach this preprocessing
path through distinct property representations. Admission, loaded schema,
row readiness, selected tables and property-state conditions remain required.
The restricted parameterized forms below carry an ordered argument vector
into selected formatter handlers.

## Input and method

| Item | Identity |
| --- | --- |
| Executable | `ffxivgame.exe` |
| Retail build | FINAL FANTASY XIV 1.23b, `2012.09.19.0001` |
| Size | `15996808` bytes |
| SHA-256 | `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9` |
| PE32 identity | Machine `0x014C`, image base VA `0x00400000` |
| Instruments | Ghidra CLI `0.2.2`, Python `3.14.7`, Capstone `5.0.7`, x86 32-bit mode |
| Parameterized consumer decoding | LLVM objdump `21.0.0`, x86 COFF mode |

The original executable supplied bounded disassembly, decompilation and
file-backed data. Independent decoding checked PE raw-section bounds and
complete instruction-range coverage from instruction starts established by
Ghidra. This is static evidence. It does not establish a live instance,
resource delivery or rendered text.

All addresses are VA. Subtract `0x00400000` for RVA. `I` is the selected
RaptureSqwtInterface receiver, `S=I+0x3C`, and `U` is complete MainModule
plus `0x10`. `C` denotes a complete Control receiver. Placeholder names and
offsets are not original source signatures.

## Conditional reference admission

`xivl-decomp:docs/resource/sqwt-numeric-font-preprocessing.md`, FP-01..03,
owns the common `FUN_00916310` admission conditions. TLS, global-interface
and property-flag branches can retain an input wrapper without reference
lookup. The selected classifier counts encoded `0x02,0x2E` markers. Literal
ASCII `@` followed only by decimal digits therefore selects its `K=0` path.

The selected interface virtual `+0x1C` adjusts `I` to `S` and invokes
`FUN_004CF650`. Its immediate check at `0x004CF7B8..0x004CF7E2`
requires input byte 1 to be ASCII `0` through `9`. It does not validate the
whole remaining string. On admitted normal completion it constructs a
pending record and returns sentinel `0x01356DA8`.

`FUN_004CE9C0` scans the initial segment after `@` to `/` or NUL and
supplies that segment to `FUN_004B5850`. For digits-only input the latter
performs decimal accumulation using 32-bit arithmetic, including leading
zeroes. It does not use the numeric font converter's radix-zero CRT route.
Its backward scan and malformed/overflow cases do not establish a legal
reference domain. This finding restricts its plain form to digits-only `@N`.

The parameterized subset below retains these admission conditions. Other
forms and full encoded formatting retain separate boundaries. In particular,
`xivl-client-structs:docs/desktop-native-call-contract.md`, List text,
records native `@id/i.../s...` serialization. That producer spelling does not
make every arbitrary authored string beginning with `@` a typed pickup.

## Default table and named language fields

`FUN_004CF350` retains its provider at `S+0x268`, constructs the default
wrapper at `S+4` from literal `xtx/_text_ui` at `0x00F8D774`, and calls
its first explicit input's virtual `+0x18`. It dereferences the returned
pointer, indexes dword table `0x00F8D75C`, and stores the selected dword
at `S+0x288`. The exact table entries are `0,1,2,3,4,4`.

Instruction-level argument accounting through `0x0054E190..0x0054E238`
and `0x004DC574..0x004DC5A0` identifies the provider as TextModule at
complete MainModule `+0x564`, or `U+0x554`. The constructor call at
`0x004DC058..0x004DC074` supplies the same ExcelModule input used by the
interface's language getter. TextModule construction installs table
`0x01108F70` and retains that input at TextModule `+0x30`.

ExcelModule table `0x01108C00` has `FUN_00C98150` at virtual `+0x18`.
Its body returns ExcelModule `+0x14`. `FUN_00D34D20` maps the exact
language descriptor strings below to the numeric values in that same field.
The connection is visible at `0x00C98674..0x00C986A7`: a nonempty `lang`
attribute is parsed and compared to ExcelModule `+0x14`.

| Descriptor | Numeric value | Selected reference field |
| --- | --- | --- |
| `ja` | `0` | `0` |
| `en` | `1` | `1` |
| `de` | `2` | `2` |
| `fr` | `3` | `3` |
| `chs` | `4` | `4` |
| `cht` | `5` | `4` |

The descriptor parser returns `0xFFFFFFFF` for an unrecognized spelling.
The six-entry reference table provides no corresponding entry or default.
This mapping does not select a language for an unobserved instance.

On the constructor-selected DOM_Element path, a missing attribute makes
`FUN_0099ADB0` return empty wrapper `0x0137B248` instead of an attribute
value wrapper. The `lang` gate in `FUN_00C98580` compares the returned
wrapper with that empty wrapper through `FUN_00445DB0`. An absent or empty
`lang` therefore takes `0x00C98692 -> 0x00C986A7` without language parsing.
A nonempty value must pass `FUN_00D34D20` and equal ExcelModule `+0x14`.
The separate mode gate at `0x00C9863E..0x00C98674` rejects exact `server`
when module `+0x38` is zero, and exact `client` when it is one. Absent or
empty `mode` passes either gate. These conditions do not require invented
language tags or select a default locale. They also establish no preference
between two admitted definitions. Selected DOM tables, static wrapper
initialization, name lookup, loading and schema conditions remain required.

`xivl-client-data:manifests/sheet_inventory.csv`, `xtx/_text_ui` row,
identifies definition resource `0x0B450082`.
`xivl-client-data:manifests/local_guildleve_names.json`, source
`xtx__text_ui.csv`, pins SHA-256
`23762A422118D99C4144A48B3495C52511B1B1B865E4FC50FDC61A973E3C6ECE`,
`dataRowCount=4355` and `columnCount=5`. These catalog facts do not prove
a selected field's native type or actual resource loading.

## Concrete lookup and loaded-schema condition

`FUN_004CED30` mode zero selects a nonempty pending-record table override
or the default `S+4` wrapper. At `0x004CEE96..0x004CEEC7` it invokes
provider virtual `+0x0C` with the selected table wrapper, row dword,
`S+0x288` field selector, argument vector and output wrapper `S+0x58`.
The selected TextModule target is `FUN_00CA0930`.

That target obtains the table through TextModule `+0x30` virtual `+4`,
then the row through table virtual `+0x18`. Selected ExcelModule target
`FUN_00C981D0` searches its name map and returns a populated ExcelSheet
conditionally. ExcelSheet table `0x0110C6D4` selects `FUN_00CAF760` for
row lookup and `FUN_00CAF330` for field type. The row path delegates to
its backend and requires entry readiness before returning an entry.
The existing population and resource conditions are recorded in
`xivl-decomp:docs/input/player-movement-command-origin.md`, Named source
result and row blocks, and
`xivl-client-structs:docs/autotranslate-selection-contract.md`,
AT-COMP-011..016.

`FUN_00CAF330` loads an index-array pointer from sheet `+0x14` and reads
the mapped byte at that pointer plus the supplied field selector. It loads
a type-array pointer from sheet `+0x10` and returns the byte at that pointer
plus the mapped index. These arrays are reached through stored pointers.
They are not inline bytes at the two sheet member offsets.

The metadata type branch at `0x00CB06FF..0x00CB078C` converts each type
name through `FUN_00CAF390` and stores the result by physical ordinal.
The index branch at `0x00CB078C..0x00CB0824` stores that physical ordinal
`BL` at the parsed external field index in the array pointed to by sheet
`+0x14`. This constructs a logical-field-to-physical-ordinal map. The
source descriptor index sequence is not itself that lookup array.

`FUN_00CAF390` maps schema type-name `str` to native type code `10`.
In `FUN_00CA0930`, type `10` selects `0x00CA09EC`, obtains the row's
mapped field, and invokes TextModule virtual `+8` with its string wrapper,
argument vector and output. The selected continuation is
`FUN_00CA1D60 -> FUN_00CA1D40 -> FUN_00CB2760`.

The code paths alone do not establish a selected backing field. The static
English definition below identifies one schema's map and string type. A
plain-reference consumer must obtain its loaded schema and validate the mapped
field as `str`/type `10` before treating its bytes as the string path. A fixed type
vector, replacement dictionary or default locale is not supplied here.

### Plain record selection and normal drain

STATIC. For an admitted digits-only `@N`, `0x004CEA29..0x004CEA2F`
constructs the record's table wrapper at `+0xD4` through `0x00445CF0`.
The constructor writes a NUL at its initial string pointer at
`0x00445D13`. The final segment call `0x004CEB53` takes the
initial-segment branch of `0x004CE530`. The decimal call at `0x004CE59F`
and the store at `0x004CE5A4` put the row in record `+0x00`. The
table override write at `0x004CEB78..0x004CEB82` requires a slash
followed by `@`, so the plain record's wrapper stays empty.

The record copy calls the string copy at `0x004CECF2..0x004CECFF`,
preserving that empty wrapper. The [node copy](#sqtp-02-pending-node-argument-identity)
puts record `+0xD4` at node `+0xE4`. In mode zero, the first-byte test
at `0x004CEE56..0x004CEE5F` finds NUL and selects the constructor's
default wrapper at `S+4` through `0x004CEE61..0x004CEE6C`. At
`0x004CEEBE` the lookup receives that wrapper, the copied row and the
field at `S+0x288`.

The reference entry retains the queue pointer `S+0x270` at
`0x004CF68D..0x004CF6A7`. The plain branch inserts the record through
`0x004CF834..0x004CF845`. On the normal
[Sqwt update](sqwt-double-animation-clock.md#timer-dispatch-order-and-lifetime),
`0x0093D6E7` obtains the current interface and
`0x0093D735..0x0093D740` calls virtual `+0x40` on the nonnull
interface. The RaptureSqwtInterface table cell `0x00FA2DCC` selects
`0x00548430`, which adds `0x3C` to the receiver and jumps to
`0x004CF060`. At `0x004CF063..0x004CF075`, that receiver brings the
same `S+0x270` queue to `0x004CED30` with mode zero. The
constructor-selected interface, normal update and record admission remain
conditions.

## Plain and empty output

For NUL-terminated string input without byte `0x02`,
`0x00CB27A4..0x00CB27D5` selects the plain formatter path.
`0x00CB29B7..0x00CB2A12` copies bytes unchanged to a temporary buffer,
including the allocation-growth path, until NUL. The following path appends
NUL and calls `FUN_00447CF0` with the supplied output wrapper. That helper
appends the byte run including its NUL at the output's prior length minus
one. Normal helper and allocation completion remain conditions.

Initially empty input branches directly to the formatter's success exit
without appending. That exit writes `AL=1`. `FUN_00CA1D40` normalizes the
low-byte result into dword Boolean `1`. The formatter alone therefore leaves
an existing output unchanged for empty input. On this pending-reference
path, `0x004CEDDA..0x004CEDE8` has first cleared `S+0x58` through
`FUN_00445530`, so successful empty lookup leaves empty output.

A missing table or row returns zero at the lookup boundary. The pending
consumer advances without erasing or applying that record, preserving its
retry path. A field type outside `1..10` returns `0xFFFFFFFF`, which the
consumer treats as nonzero. Unsupported field type must not be described as
the same failure as a missing row. Encoded byte `0x02` dispatches token
handlers and is outside the plain-copy result.

On nonzero lookup, the consumer assembles any prefix/output/suffix and erases
the pending node. At `0x004CEFBC..0x004CEFD6`, a zero owner copies output
to the saved wrapper from node `+0x138`. Only a nonzero owner reaches generic
property assignment through `FUN_00912850` at
`0x004CEFDB..0x004CEFED`. That property path can conditionally re-enter
preprocessing for returned `@` text. Recursion, cycles and termination are
not established.

## Named text properties

Initializer `0x00F23800..0x00F23824` names Text descriptor `0x0135A300`
and assigns index zero. TextBlock parser `0x009556D0..0x00955764` routes
that index to property `+0x33C` and `FUN_009BA4E0`. Its bit `0x40`
gate controls preprocessing. On a sentinel result it sets bit `0x10` and
returns true in its low byte. Other wrappers reach the conditional string
store through `FUN_00983FE0`.

Initializer `0x00F221E0..0x00F221FA` names Content descriptor `0x01358F94`
and assigns index zero. ContentControl parser `FUN_00936320` routes it to
`FUN_0096CEA0`, which calls the same common preprocessing and marks its
sentinel result. Label constructor `FUN_009742A0` invokes the ContentControl
constructor at `0x009742CA` before installing Label's table. ContentObject
storage remains distinct from TextBlock's string property storage.

Registration precedence, selected runtime objects/tables, allocation/copy
success, property admission, callbacks and rendering remain conditions.
These paths do not prove an external HUD markup occurrence or a particular
binding result.

## Parameterized text references

### SQTP-01: Restricted descriptor subset

On the nonliteral branch of `FUN_004CE9C0`, the supported subset here is a
NUL-terminated `@N` followed by zero or more `/iV` or `/sV` segments. `N`
contains decimal digits without overflow. An `i` payload is a canonical
signed decimal value in the signed 32-bit range. An `s` payload contains zero
or more printable ASCII bytes other than `/`. This is a restricted subset,
not a complete accepted-input grammar or a legal row-ID domain.

At `0x004CEA90..0x004CEB53`, every `/` flushes the preceding segment through
`FUN_004CE530`. Lowercase `i` selects kind 1 and lowercase `s` selects kind
2. Both skip their marker before the next payload. NUL flushes the final
segment. The scanner has no escape or quoted-string branch, so a `/` inside
a string payload starts another segment. Other markers, malformed numbers,
overflow and encoded payloads retain separate boundaries.

The first segment is stored as the row dword at record `+0x00`. Kind 1 uses
`FUN_004B5850`, then `FUN_004D3390` to construct variant tag 0. Kind 2 copies
its exact bounded payload through `FUN_00447260`, then `FUN_004D3420` to
construct tag 1. That branch supports an empty string and does not perform
an integer conversion or table lookup. Both append through `FUN_004D50D0`
to the heterogeneous vector at record `+0x18`, preserving segment order.
Normal allocation, copy and helper completion remain conditions.

### SQTP-02: Pending-node argument identity

The admitted path at `0x004CF7E2..0x004CF845` constructs the record through
`FUN_004CE9C0`, wraps it through `FUN_004D5E70`, copies the pair through
`FUN_004D5ED0` and inserts through `FUN_004D6470`. Insertion reaches
`FUN_004D63F0 -> FUN_004D61D0 -> FUN_004D60D0 -> FUN_004D5F70`.
The node constructor supplies node `+0x0C` to `FUN_004D5ED0`, which supplies
destination `+4` to record copy `FUN_004CEC30`. The record therefore begins
at node `+0x10`, making record `+0x18` exactly node `+0x28`.

`FUN_004CEC30` initializes a fresh vector and calls `FUN_004D5900` with
source and destination `+0x18`. The nonempty-source path reaches the loop
at `0x004D5520..0x004D5548`, which dereferences the source iterator, appends
through `FUN_004D50D0` and advances the iterator by one. Empty source takes
the clear path. Variant copy preserves tag 0 through `FUN_004D3390` and tag
1 through `FUN_004D34B0`. The latter retains the same string holder and
increments its reference count. It does not reparse the argument string.
The observed normal copy path preserves values, types and order, subject to
allocation, iterator invariants and helper completion.

At `0x004CEE96..0x004CEEBE`, pending lookup passes node `+0x28` to provider
virtual `+0x0C` with the selected table, row, field and output. The native
string-field branch of `FUN_00CA0930` forwards that vector and output to
virtual `+8`. The constructor-selected route is
`FUN_00CA1D60 -> FUN_00CA1D40 -> FUN_00CB2760`, with MacroDecoder receiver
TextModule `+4`. This carries the copied vector into formatting. Loaded
schema, row readiness, mapped field type `10` and the selected tables remain
required. Default table and language selection retain the conditions above.

### SQTP-03: Conditional native TextBlock route

`xivl-client-structs:docs/widget-native-call-contract.md`, Property access,
owns `_setTextProperty` identity and serialization.
`xivl-client-structs:docs/desktop-native-call-contract.md`, List text,
owns `_setListTextProperty` serialization. Producer spelling alone does not
prove that a particular call reaches reference parsing.

At handler level, a non-Nil text identifier and a leading argument cell tagged
Nil select `FUN_006F4910 -> FUN_006E9AC0 -> FUN_0075B810 -> FUN_005355A0 -> FUN_005354D0`.
A Nil identifier cell selects static pickup `0x0134BAA8` on a separate branch.
These branch observations do not establish Nil admission through the declared
argument marshaller for a particular Lua invocation.
The string pickup constructed by `FUN_00716AC0` uses table `0x00FD56A4`.
Its virtual `+4`, `FUN_00716B30`, supplies pickup `+4` to processor virtual
`+0x0C`. The selected processor table `0x00FA0BAC` dispatches that slot to
`FUN_00542710 -> FUN_00537DE0`. On successful part lookup and an admitted
visibility gate, `0x00537F63` calls generic property engine `FUN_00912850`
with the supplied string wrapper.

For a selected TextBlock.Text property, initializer `FUN_00F23880` installs
info table `0x0106E960`, callback `FUN_009556D0` at info `+0x28` and zero
receiver displacement at `+0x2C`. If name lookup returns that info and owner
virtual `+0x34` returns false, generic processing dispatches info virtual
`+0x0C` through `FUN_0091B440` to the stored callback. The index-zero Text
branch supplies the wrapper and descriptor `0x0135A300` to `FUN_009BA4E0`
with property receiver control `+0x33C`.

A set property bit `0x40` admits its `FUN_00916310` preprocessing call.
On the constructor-selected interface route, the owner `+0x20` bit `0x01` gate
and admitted preprocessing path reach virtual `+0x1C` at `0x0091640A`.
Slot `0x00FA2DA8` selects `FUN_00548400`, which adjusts by `+0x3C` and
jumps to `FUN_004CF650`. Its admitted `K=0`, `@`, first-digit path reaches
`FUN_004CE9C0`. This establishes a conditional static join, not a selected
runtime receiver or an unconditional native-call result.

The TLS, interface, classifier, mutable-table, property-state and preliminary
`FUN_004CF0A0` helper conditions remain required. Its
[direct footprint](sqwt-numeric-font-preprocessing.md#preliminary-helper-direct-footprint)
and [selected callee effects](sqwt-numeric-font-preprocessing.md#selected-callee-effects)
identify conditional flag, pair, link and scalar stores, plus further effect
boundaries. This path does not establish preservation of aliased input.
Other context overloads, Label.Content route equivalence, list `ValueType`
and `Action` pickups, runtime resource delivery and rendering are outside
this native join.

### SQTP-04: Supplied argument selectors and output handlers

`FUN_00CB2D50` recognizes expression byte `0xE8` and recursively decodes the
following index with the supplied vector. It subtracts one, compares unsigned
against vector `+0x10` count, and indexes through `FUN_008A68A0`.
`FUN_00778D50` requires variant tag 0 and supplies its dword. An out-of-range
index produces zero. An index decoding to zero underflows and fails the
unsigned count check.

`FUN_00CB2AE0` recognizes expression byte `0xEA` and decodes its index with
the supplied vector. It applies the same one-based indexing and count check,
then `FUN_00779BC0` requires tag 1 and supplies the held string wrapper.
The decoder copies that wrapper to its output. An out-of-range index assigns
an empty wrapper. Both typed accessors throw `std::bad_cast` on a mismatched
tag. These selected branches perform no int/string coercion before the
check. An outer exception handler is not established here. Other decoder
paths can perform conversions. Selectors `0xE9` and `0xEB` use the decoder's
own vector at receiver `+0x14`, not this supplied vector.

For a `0x02` input byte, `FUN_00CB2760` uses the next byte to select a
handler and supplies decoded content, length, vector and output. TextModule
construction installs handler `0x20` as thunk `0x00A4B0F0` and handler
`0x29` as thunk `0x00CA15B0`. These dispatch MacroDecoder virtual `+0x50`
and `+0x70`. Constructor-selected table `0x01108ECC` resolves them to
`FUN_00C9F350` and `FUN_00C9FAB0`. Runtime table preservation remains a
condition.

Handler `0x20` calls `FUN_00CB2D50`, passes the decoded dword and constants
`10` and `0` to `FUN_00454ED0`, then appends the resulting wrapper through
`FUN_00447C80`. Handler `0x29` calls `FUN_00CB2AE0` and appends its result
on a nonzero consumed-length return. That selected string path copies and
appends the supplied argument without a table lookup or recursive formatter
call. Later property reprocessing remains separate.

The resulting bounded interpretation is one-based selection across the
original heterogeneous `/i` and `/s` order: `0xE8` under handler `0x20`
selects an integer argument, and `0xEA` under handler `0x29` selects a string
argument. This does not define all expression forms, payload framing,
termination validity, recursive limits or a complete substitution grammar.
SQTP-05 bounds a frame/reference subset separately from native rejection
behavior. SQTP-06 follows the selected numeric call into decimal conversion.

### SQTP-05: Bounded framing and reference encoding

The separate [entry-count control finding](rich-string-entry-counts.md)
qualifies constructor-selected `08`/`09` handlers and literal `E2`/`E5`
comparisons for two original Gcl107 count tokens.

Observed with Ghidra CLI and independent LLVM decoding of the identified
executable: `FUN_00CB2760` selects the handler after `0x02`, then calls
`FUN_00CB2D50` for the declared payload length with final mode 1. At
`0x00CB2933..0x00CB294C`, it advances past the length expression, calls the
selected nonnull handler, rejects a zero return, and advances by the declared
payload length. It does not advance by the handler's returned width. The tail
at `0x00CB2A7E..0x00CB2A86` skips one byte and resumes after it or completes
on the following NUL, without comparing the skipped byte to `0x03`.
The selected `0x20` and `0x29` handlers return their decoder widths at
`0x00C9F40E` and `0x00C9FB3D` without requiring payload exhaustion.
No explicit source byte count or end pointer bounds this selected walk.

`FUN_00CB2D50` accepts literal leads `0x01..0xD7` as lead minus one,
consuming one byte at `0x00CB314B..0x00CB3157`. It delegates leads
`0xF0..0xFE` to `FUN_00CB2020`, whose case table is at `0x00CB21C8`.
For prefix `p`, let `m=p-0xEF`. For each set mask bit from 3 down to 0,
consume one byte and place it at bit position `8*bit`. Unselected positions
are zero. The result is unsigned 32-bit and the width is `1+popcount(m)`.
These packed cases contain no test rejecting selected zero bytes. Lead `0xFF` and other
expression kinds are outside this subset. `FUN_00CB2210` uses a separate
short-producer threshold of `0xCF`, so the wider accepted literal range does
not establish canonical producer output or rejection of packed aliases.

The following strict subset is an interpretation of these selected paths,
not a claim that native code rejects every input outside it:

- `E(n)` is a literal or fully present packed number above. Each selected
  packed byte is nonzero in this subset.
- An integer reference is `0xE8 E(k)` and a string reference is `0xEA E(k)`,
  with `1 <= k <= vector count` and the matching heterogeneous variant tag.
  Index expressions contain no globals, comparisons, nested parameters or
  fallback conversions. SQTP-04 owns the native out-of-range and type cases.
- A frame is `0x02`, handler `0x20` for the integer reference or `0x29` for
  the string reference, one short length byte `L+1`, that reference, and
  closing `0x03`. `L` is the full reference width, from 2 through 6.
- Every declared byte and closing byte must be present in the source span.
  The reference must consume exactly `L`. A full native formatter source
  string also has a terminal NUL. These span, closing-byte and exhaustion
  constraints are strict-subset policy, not observed native rejection checks.

On successful macro lookup and argument construction, `FUN_00CB6510`
appends `0x02`, its selected code byte, encoded length, payload and `0x03`
at `0x00CB6638`, `0x00CB665B`, `0x00CB67C1`, `0x00CB67CD` and
`0x00CB67D6`. This supports the normal framing convention. It does not prove
that a retail row contains either selected handler. The adjacent TextCleaner
closing-byte checks in
`xivl-client-structs:docs/autotranslate-selection-contract.md`, Adjacent
control parser, do not supply a rejection contract for this MacroDecoder.

### SQTP-06: Selected signed decimal conversion

For the selected constants `10` and `0`, `FUN_00454ED0` takes the default
format branch at `0x00454EF6..0x00454F38` and `0x004552A6..0x004552B4`.
It passes the unchanged decoded dword and the NUL-terminated `%d` literal
at `0x00F677E0` to `FUN_009D4F08`. That helper supplies the format and
vararg address to `FUN_009E51C4` at `0x009D4F5B` and NUL-terminates the
normal memory-stream result. The conclusion uses instructions, not only
Ghidra's `_sprintf` identification.

The fixed CRT state cells select `0x009E536D` and `0x009E5548` for this
literal. The selected path sets signed conversion and radix 10, loads and
sign-extends one dword at `0x009E58C7..0x009E58D4`, obtains unsigned
magnitude at `0x009E58D7..0x009E58ED`, and emits decimal digits through
`FUN_009D9970` at `0x009E5931..0x009E5963`. Default precision is one,
width is zero, and the negative flag selects a minus at `0x009E59DF`.
The normal result is copied through `FUN_00447260` at
`0x0045534F..0x00455361` using the NUL-length sentinel at `0x00F67298`.

Inference under normal CRT, locale initialization, memory and wrapper-helper
completion: this selected call interprets the dword as signed 32-bit two's
complement and produces minimal decimal ASCII. Zero is one zero digit,
nonnegative values have no sign, and negative values have one leading minus.
There are no grouping separators or leading zeroes. The sign-extension and
negate path yields unsigned magnitude `2147483648` for `INT32_MIN` before
decimal division. Other format constants and styles are outside this claim.

Ghidra decompilation supplied the CRT control-flow lead, but its listing API
had no instruction/code units for several interior conversion blocks and
`0x009E5C18`. Those instructions were decoded continuously from the original
PE with LLVM, starting at `0x009E51C4` and the writer entry `0x009E5BC1`,
and checked against file-backed bytes. They do not have a second Ghidra
instruction listing. No CRT invocation or rendered-text result is asserted.

### SQTP-07: Conditional native route to ContentControl.Content

Observed with Ghidra CLI `0.2.2` disassembly and decompilation of the
identified executable, with the instruction ranges read from section-mapped
bytes. SQTP-03 joins a native `_setTextProperty` write to the TextBlock.Text
callback. This section records the setter entry that the native handler and the
markup attribute setter share, the per-object list that entry searches, and the
constructor chains that put the ContentControl info into the list of a Button
or a Label.

Both entries call `FUN_00912850` with the same argument roles. Native handler
`FUN_00537DE0` builds name descriptor D from its name argument through
`FUN_00445210` and `FUN_009108E0` at `0x00537E97..0x00537EA1`, builds a local
wrapper from its text argument through `FUN_00447200` at
`0x00537EAA..0x00537EAF`, and at `0x00537F55..0x00537F63` pushes zero, the
wrapper address and D, then calls `FUN_00912850` with ECX the resolved part. The
branch at `0x00537F3B..0x00537F53` that gates the call is the visibility gate of
SQTP-03. Markup attribute setter `FUN_00946A30` builds D through the same two
helpers at `0x00946A6A..0x00946A76`, pushes zero, its value wrapper and D at
`0x00946A7F..0x00946A86`, and calls `FUN_00912850` with ECX the target object
at `0x00946A8B`. The pushed zero is the setter's flag argument in both. STATIC.

For a name with no qualifier (`D+4` zero, `0x0091287D..0x00912881`),
`FUN_00912850` calls `FUN_00910F60` with ECX the receiver at
`0x00912900..0x00912912`. Its unqualified branch at `0x00910F76..0x00910F7A`
continues at `0x00911003..0x00911009` to `FUN_00910B60` with ECX the receiver.
`FUN_00910B60` reads a list pointer at receiver `+0x10`, whose vector of info
pointers begins at list `+4` and ends at list `+8`. From the last info to the
first, `0x00910B7C..0x00910BB9` calls the info's virtual `+4` with D and stops at
the first nonnegative result. It returns that info and stores the descriptor
at `[[info+8]+4*result]` through its output pointer (`0x00910BC4..0x00910BEF`).
After the owner gate of SQTP-03, the setter dispatches the returned info's
virtual `+0x0C` with the receiver, the descriptor's index at descriptor `+0x14`,
the value wrapper and the flag at `0x00912A3F..0x00912A55`. For both the
TextBlock info vtable `0x0106E960` and the ContentControl info vtable
`0x0106B4C0`, virtual `+4` is `FUN_00965FF0` and virtual `+0x0C` is
`FUN_0091B440`. `FUN_00965FF0` returns the index of the first descriptor in the
info whose complete-name hash equals `D+8`, reading the hash at descriptor `+8`
for an unqualified descriptor, and `-1` when none does. STATIC.

Registration helper `FUN_0098B400` takes an object and an info. Under critical
section `0x012E6304` it assigns the object's current list to the info's own list
when that list is empty (`FUN_0098AFD0` at `0x0098B42D..0x0098B437`), appends the
info (`FUN_0096C140` at `0x0098B43C..0x0098B447`), and stores the info's list
pointer at object `+0x10` at `0x0098B45A`. A constructor that calls it after its
base constructor therefore leaves a list that holds the base list followed by its
own info. STATIC for the calls and stores, with the assign and append roles of
the two helpers read from their bodies.

`FUN_00936190` is the ContentControl constructor
(`xivl-client-structs:docs/native-input-ui-boundaries.md`, ContentControl
constructor). It calls `FUN_00938C80` at `0x009361BC`, constructs the Content
holder with descriptor `0x01358F94` at `+0x33C` at `0x009361C1..0x009361F8`, and
registers info `0x01358FB8` through `FUN_0098B400` at `0x0093628C..0x0093629D`.
Initializer `FUN_00F22240` constructs that info with count 3 at `0x00F22249` and
`0x00F2225E`, stores vtable `0x0106B4C0` at `0x00F22268` and stores callback
`FUN_00936320` at info `+0x28` at `0x00F2227E`. Initializers `0x00F221E0`,
`0x00F22200` and `0x00F22220` name `Content` (descriptor `0x01358F94`, index
zero), `ContentTemplate` and `ContentTextUI`. STATIC.

The Button constructor `0x00974410` calls ButtonBase `0x0097F200` at
`0x0097443A`. ButtonBase calls the ICommandSource<ContentControl> constructor
`0x00954AB0` at `0x0097F22B`, which calls `FUN_00936190` at `0x00954ADA`. After
their base calls, `0x00954AB0`, `0x0097F200` and `0x00974410` register infos
`0x0135A1C8`, `0x0135E658` and `0x0135C398` at `0x00954BCD..0x00954BDE`,
`0x0097F311..0x0097F322` and `0x009747CC..0x009747DD`. The Label constructor
`0x009742A0` calls `FUN_00936190` at `0x009742CA`. The only other initializer
that names a descriptor `Content` is `0x00F28600` (descriptor `0x0136106C`),
which the ContentPresenter constructor `FUN_0099D650` uses at `0x0099D6E7`.
STATIC.

Interpretation, INFERRED. `FUN_00936190` runs `FUN_0099D650` on a separate
object that it allocates at `0x009362BE..0x009362DA`, so that registration
stores to the new object's list and not to the receiver's. The list of a Button
or Label receiver then holds the ContentControl info and no ContentPresenter
info. A lookup of the name `Content` reaches descriptor `0x01358F94` with index
zero and callback `FUN_00936320`, the callback that SQTP, Named text properties,
routes to the common preprocessing. Under the conditions of SQTP-03 a native
`@N` write to Button.Content or Label.Content then takes the same preprocessing
as the markup attribute `Content="@N"` of the same control. The infos
registered by ICommandSource, ButtonBase and Button are not enumerated here, so
a descriptor of theirs with the hash of `Content` is excluded only by the
initializer search above.

UNKNOWN. The write of a prior non-string ContentObject, the `HeaderTextUI`
parser, other controls, and every condition SQTP-03 leaves open. A row whose
bytes contain `0x02` reaches the token handlers. SQTP-04 holds handlers
`0x20` and `0x29`, the
[entry count page](rich-string-entry-counts.md) holds `0x08` and `0x09`, the
[sheet and case page](rich-text-sheet-and-case-handlers.md) holds `0x28`, `0x2B`
and `0x2D`, and the [colour page](rich-text-colour-tokens.md) holds `0x13` and
`0x14`.

### ContentTextUI forwarding to Content

STATIC. Initializer `0x00F22220..0x00F22239` associates `ContentTextUI`
with descriptor `0x01358F28` and ordinal 2. On ContentControl's named
property callback `0x00936320`, the ordinal-2 arm `0x00936360..0x00936383`
supplies that descriptor to the common string parser `0x009BA4E0` and
retains `0x00935980` as the change callback.

The change callback's ordinal-2 arm reads the string at owner `+0x35C`
at `0x009359CE` and calls `0x009350A0` at `0x009359DA`. That routine
builds a string-only ContentObject, copies the string at `0x009350F8`,
and requests ordinary Content descriptor `0x01358F94` through
`0x009367B0` at `0x0093511E`. The Content property's existing store and
notification rules then apply. This path has no `TextUI`-style empty reset.
It does not establish that an earlier content object always accepts the
new string or that a named lookup completes.

The installed Log Settings script requests tab captions through
`setMacroContent`, and the title editor through `setMacroText`.
[Log settings title callers](https://github.com/XIVLegacy/xivl-client-scripts/blob/c1ec92fef5bc00b77242b736a2be85ea85eb5251/docs/log-setting-widget-contract.md#filter-list-tab-and-slider-helpers).

## Deferred numeric font properties

An admitted deferred FontSize or FontType reference can complete through the
ordinary numeric property path. The pending record preserves the first five
dwords of the original name descriptor, including its qualification and lookup
key. Nonzero-owner completion supplies that saved descriptor and the resolved
wrapper to `FUN_00912850` with mode zero. It re-resolves the registered
property instead of reusing a saved parser index. If the same Control info
object and canonical named descriptor are selected, the returned nonempty
value bypasses the first-byte `{` binding branch, and owner virtual `+0x34`
returns false, FontSize and FontType reach `FUN_0095CB50` at
`C+0x2E0` and `C+0x2D8`. For a returned plain non-`@` wrapper classified
as zero, the constructor-selected preprocessing path can return that wrapper
even while property bit `0x10` is set, provided its post-helper tests still
see the plain input. It then reaches the existing signed converter.
`FUN_00926E80` performs deferred cleanup and clears bit `0x10` before its
state gates. With mode zero, a clear post-cleanup bit `0x02` admits the
ordinary value comparison. An admitted changed value stores the complete
converter dword at `0x00926EE4`. Equal values skip the store. Lookup success
therefore does not guarantee a changed property. Loaded source, name lookup,
helper completion, selected tables, property admission and later callback/font
resource conditions remain required.

The converter remains described by
[signed numeric conversion](sqwt-markup-font-numeric-properties.md#fm-03-preprocessing-and-signed-numeric-conversion).
The later [FontSize bridge](sqwt-font-size-property-bridge.md) retains its
callback, copy, cache, allocation and bitmap-branch conditions.

## Static English definition

For the identified retail build, master resource `0x01030000` names
`xtx/_text_ui` through definition resource `0x0B450082`. The latter has one
explicit `lang="en"`, `mode="client"` definition, at zero-based sheet ordinal
`1`. Its sole physical column is `str`, and its source index sequence is
`[1]`. The native index construction therefore maps logical field `1` to
physical ordinal `0`. Together with the named-language mapping and `str`
conversion above, the explicitly selected English field reaches native string
type `10`. This establishes a concrete static schema input. It does not select a
runtime locale or mode, prove that a running instance loaded these resources,
or establish the contents or rendering of a selected row.

The original master is 7044 bytes, SHA-256
`860023878f9ad1e98fd1baa3e3380f971f86bf1f7747043cf0c3c7459cee2eb4`.
The definition is 3099 bytes, SHA-256
`27e50caf3d258e8eed2d9e70bc8355e2ab67f54f2dc8bf54e6cfcdf604e5e492`.
Decoded master span `[1706,1755)` selects the reference at ordinal 32.
Decoded definition span `[670,1272)` selects the English sheet at ordinal 1.

Python 3.14.7 and `xivl-tools:tools/research/census_sheet_stack.py`,
`decode_document`, recovered the two XML documents in memory. Independent
byte-position decoding, exact re-encoding and Expat span checks agreed.
The decoded master SHA-256 is
`508ae64ce9d60c18241dba3200ba317157f086e201fe0b0fce3aeb807c9ec113`.
The decoded definition SHA-256 is
`2763f4ae79453b368b74f844f9a53647c6788e1c37a327258fd297327f799bac`.
No string row content was decoded for this schema observation.

### UISTR-01: Selected English backing strings

The identified master and definition above select four English backing blocks.
Python standard-library decoding of their explicitly named resources finds
3973 enabled rows. Each row occupies exactly one complete `str` frame, and
none has a decoded zero-length value. This observation covers this exact
`lang="en"`, `mode="client"` sheet at ordinal `1`, physical column `0`.
It does not extend to other definitions or languages.

| Block ordinal | Begin | Slots | Data | Enable | Row offsets | Enabled string frames | Decoded zero-length values |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 13020 | `0x0B4502B5` | `0x0B4502B6` | `0x0B4502B7` | 2243 | 0 |
| 1 | 70000 | 9641 | `0x0B4508B1` | `0x0B4508B2` | `0x0B4508B3` | 1171 | 0 |
| 2 | 90000 | 162 | `0x0B45095A` | `0x0B45095B` | `0x0B45095C` | 41 | 0 |
| 3 | 100000 | 1916 | `0x0B4502BB` | `0x0B4502BC` | `0x0B4502BD` | 518 | 0 |

Each enable range agrees with the slots whose row-offset entry advances.
A repeated offset denotes a sparse slot with no stored row span. It does
not provide an actual empty string frame. The zero-length count above is
computed from the decoded contents of enabled frames, excluding their
marker and terminator. It does not count absent slots as empty values.

The master and definition identities above and these backing identities pin
the complete input set. A resource ID written as big-endian bytes `AA BB CC DD`
resolves to `data/AA/BB/CC/DD.DAT` under the supplied install root. All path
components are uppercase hexadecimal. The definition explicitly supplies
each resource ID, so adjacent files are not inferred.

| Backing resource ID | Bytes | SHA-256 |
| --- | --- | --- |
| `0x0B4502B5` | 71588 | `f99e738cf8762e0831f9675f37ddfea7b6072d475b3d4b0c9edeadb67bb013e0` |
| `0x0B4502B6` | 1552 | `3f7c0b8461cfd18a336fb9bb72dbcd5439e65106eea8ea85a6ab731894866183` |
| `0x0B4502B7` | 52080 | `c027d8115b2d9f7a67b0d1f1ec2b6623bdf214defd83f255a00dc96922ff2804` |
| `0x0B4508B1` | 60684 | `7c5b9ec6886e99c98fef2c0d058ca3937100a2bd8f5a2f0c840ba44a452302fd` |
| `0x0B4508B2` | 904 | `5f3f54fd919a36fdb43cea534322a5536f296937c848afc69364eacaf09d23f3` |
| `0x0B4508B3` | 38564 | `7ff2b3f9473199e2c25c79578fbc074a9e0cf4de3e337b8b6b1f4c453cdd914a` |
| `0x0B45095A` | 318 | `bc574f4411fdd2191e2126e432767a28d0a716b6b979022dcf68c4cbc3741599` |
| `0x0B45095B` | 56 | `764f180841fc1a05b8062606c45b01ef0ca52565611ef24a085cb3a4d649c6e8` |
| `0x0B45095C` | 648 | `37e3cd47f01952ef294644601d2d03bf456e9d1d5c53bae156f9e3adb61ff2df` |
| `0x0B4502BB` | 47069 | `227323bf982c2301c0bb062ec1698f1c226deec5f57c6c7515dd546ff20f1433` |
| `0x0B4502BC` | 200 | `faf3548c975f603821159b4b20d5e1ad842b68ada0faf0377b14fc170faacc9f` |
| `0x0B4502BD` | 7664 | `307b518a17271e6515541335285f583a212f5263dbe32c1da9dc85ca9da544dc` |

Reproduce with bounded reads of only the identified master, definition and
backing triples. Use the document transform described by
`xivl-tools:tools/research/census_sheet_stack.py`, `decode_document`, and
confirm both decoded-document hashes above before selecting the sheet.
The row and string framing contract is
`xivl-tools:docs/formats/ssd-sheet.md`, The enable file and the row-offset
array, Rows and columns, and The sheet string and its obfuscation. The public
readers are `xivl-tools:src/formats/src/sheet.rs`, `parse_enable_file`,
`parse_row_offsets` and `parse_sheet_string`.

Require monotonic little-endian 32-bit row ends, exactly the declared slot
count, and a final end equal to the data length. Require the enabled row set
to equal the slots with nonzero spans. Decode each enabled span as one
little-endian 16-bit-length string frame and require exact span exhaustion.
A plain body ends in NUL. A body starting with `0xFF` ends in `0x73` and
its bytes between marker and terminator decode by XOR with `0x73`. Count
zero-length values after removing that framing. Independently walk each data
resource sequentially and require its frame boundaries to reproduce all
nonempty row-offset spans. Both readings yield the block counts above.

This is a static observation of resource framing. It does not establish a loaded
locale, lookup result for a sparse slot, native callback activation or
rendered output. Token validity and payload semantics are outside this
count of string frames. Reproduction retains counts and resource identities.

### UISTR-02: Selected English Tell editor prefill

The installed
[detail Tell request](https://github.com/XIVLegacy/xivl-client-scripts/blob/b9818af777c286b4105ee454934b521b2b50684b/docs/search-recruitment-native-boundaries.md#selected-player-detail-tell-and-invite-buttons)
selects TextBox_ChatInput.TextUI with numeric identifier 2256 and the ordered
arguments integer 103, then the retained selected-profile name. The same
WidgetBaseClass and LogWidget call path supplies this order. This section
qualifies its English lookup and TextBox application. It does not select a
runtime locale or admit a detached or unfocused caller.

INSTALLED-DATA. In the selected `lang="en"`, `mode="client"` UI definition
above, row 2256 uses physical column 0 / logical field 1. Its framed row is
`[0x2F4F,0x2F74)` in data `0x0B4502B5`, SHA-256
`7d17bd9f2067fad566bdfad245a2a5c431731677527341330dce0c1a2d0bae99`.
Its decoded content is 33 bytes, SHA-256
`b4a3a2bc99d5e044c9f8eaedce3638533f27b81ee287ae9b3b16eaabd840e308`.
The row has this syntax structure, not a copied row body:

1. Handler `0x28` with literal sheet xtx/_textCommand, row from supplied
   integer argument 1, literal logical field 9 and no further arguments.
2. One ASCII space.
3. Handler `0x29` with supplied string argument 2.
4. One trailing ASCII space.

[RT-03](rich-text-sheet-and-case-handlers.md#rt-03-handler-0x28-named-sheet-text)
owns the named-sheet lookup and failure contract. SQTP-04 above owns the
one-based typed argument selectors and the nonrecursive string append.
The nested command cell receives an empty argument vector. It does not
inherit the selected-name argument of row 2256.

INSTALLED-DATA. Master `0x01030000` also names xtx/_textCommand through
definition `0x0B4508F3`. Its English client definition is sheet ordinal 1,
with physical types `u8,u8,s8,s8,s8,str,str,str` and logical indices
`0,1,2,3,4,5,9,10`. Field 9 therefore maps to physical column 6, a string.
Its explicit block begins at row 100 with 250 slots and names data
`0x0B4508F7`, enable `0x0B4508F8` and offsets `0x0B4508F9`. Enabled row
103 occupies slot 3 and data span `[0x3B,0x58)`. That row's SHA-256 is
`cd12c07201651ad7541836b5911c913759509ab91cd11a24cc46c932a069b591`.
The selected field 9 is the long command syntax `/tell`. Field 10 holds the
distinct short syntax `/t` and is not selected by row 2256. Neither command
cell contains a further rich token. Under successful lookup and formatting,
the resulting command buffer is `/tell ` + selectedName + ` `, without
added quotes and without concatenating prior editor contents. The spaces
are part of the selected row's syntax.

| Additional named input | Bytes | SHA-256 |
| --- | ---: | --- |
| Definition `0x0B4508F3` | 3367 | `ed438fe3babe55d5f9e57ac00a7e3ccb72f3453f1b49d658a0d51928f7f131d2` |
| Decoded definition | 3366 | `0faab144d8250b32fa377b8aff31a0541c0e677c535719d4686965ab0416e12d` |
| Data `0x0B4508F7` | 4760 | `1d646ee9b79a01440ee993f99e7fe92b17a80f5bbce67dbc44372e14e7118de9` |
| Enable `0x0B4508F8` | 128 | `8364792725b60b89b01e10a60580ca447fa9758b983931e2ca15e9a8a265b471` |
| Offsets `0x0B4508F9` | 1000 | `465322be6b9f67fa13756768bbc3b4c1b187389f332d672ce71f0f7ab3106543` |

STATIC. Initializer `0x00F23AB0..0x00F23AC9` names TextUI descriptor
`0x0135A5D0` from literal `0x0106EB98` and assigns ordinal 13. TextBox's
named-property parser cell is initialized to `0x009591F0` at `0x00F23B5E`.
Its ordinal-13 branch is `0x009593D6`, selected by cell `0x00959488`.
The branch supplies control `+0x1788` to `0x00932610 -> 0x009322D0`,
which conditionally invokes the same preprocessing at `0x00932306`.
Construction sets the string cell's preprocessing bits `0x60` at
`0x0095C48A..0x0095C4AE`.
A pending lookup marks property bit `0x10` and defers its store. This
preserves the existing interface, schema, resource, locale and property gates.

On effective TextUI notification, callback `0x00958ED0` uses descriptor
ordinal 13, table cell `0x009591EC`, to enter `0x00959186`. It forwards
TextUI's current string through Text setter `0x00958A10` at `0x0095919E`,
then requests empty TextUI through `0x00958A50` at `0x009591AE`.
The Text setter supplies descriptor `0x0135A660` and callback `0x00958ED0`.
The normal admitted string store compares the new string before notification
(`0x00936850`). Equal Text is not proof of a repeated replacement callback.

STATIC. Changed Text reaches callback ordinal 3 (`0x00958EF6`). Its
control `+0x20` bit-0-set branch calls `0x00958800` at `0x00958F09`.
With ordinary writable selection/caret cells, this clears SelectionStart to
-1, SelectionLength to 0, rebuilds the document from Text and assigns
CaretIndex from the insertion result (`0x00958829..0x00958953`,
`0x009589CD..0x009589EE`). The
[whole-Text replacement contract](sqwt-number-input-pointer-edit.md#ordinary-ascii-text-after-the-first-digit)
records the shared insertion path. For a changed short ASCII buffer this
puts the caret after the trailing space. Bound, intercepted, unchanged or
otherwise unadmitted property cells retain their separate conditions.

Reproduce with the pinned master, UI definition and backing resources above,
then only the explicit command definition and backing triple. Verify row
enablement, schema mapping, exact row-span consumption and both selected
operand references. A synthetic selected name Example Person yields a
21-character `/tell Example Person ` buffer. With a distinct prior Text
and writable cells, its replacement leaves no selected range and caret 21.
These are static interpretation and replay expectations, not original runtime
observations. `setMacroText("TextBox_ChatInput",2256,103,name)` and the
published focused LogWidget helper are the actual script entry points. The
shown path does not invoke PressEnter, text-command execution or a chat-send
helper. Message submission, OS focus success, IME, arbitrary name escaping,
other locales and live rendering remain outside this contract. No client ran.

## Reproduction bounds

Verify the executable identity, PE32 base and section raw-file bounds.
Read selected table slots as little-endian dwords. Track each push, receiver
adjustment and callee cleanup. Inferred constructor parameter lists alone
misidentify the provider. Keep executable bytes, generated listings and
function bodies outside published artifacts.

| Purpose | Instruction ranges or exact data reads |
| --- | --- |
| Admission and initial decimal parse | `0x004CF7B8..0x004CF7E2`, `0x004CEA5E..0x004CEB58`, `0x004CE582..0x004CE5B6`, `0x004B5850..0x004B58AF` |
| Plain table override and ordinary drain | `0x00445CF0..0x00445D16`, `0x004CEA29..0x004CEA2F`, `0x004CEB78..0x004CEB82`, `0x004CECF2..0x004CECFF`, `0x004CF68D..0x004CF6A7`, `0x004CF834..0x004CF845`, `0x0093D6E7`, `0x0093D735..0x0093D740`, `0x00FA2DCC` plus 4 bytes, `0x00548430..0x00548437`, `0x004CF063..0x004CF075` |
| Table/provider construction | `0x004CF350..0x004CF44C`, `0x0054E190..0x0054E238`, `0x004DC574..0x004DC5A0`, `0x004DC058..0x004DC074`, `0x00CA03DF..0x00CA03EE` |
| ExcelModule and language | `0x004B33E6..0x004B33FF`, `0x004B367E..0x004B369C`, `0x004DC3A0..0x004DC419`, `0x00C98150..0x00C98154`, `0x00D34D20..0x00D34DB9`, `0x00C98674..0x00C986A7` |
| Language initializers | `0x00F2D560..0x00F2D581`, `0x00F2D590..0x00F2D5B1`, `0x00F2D5C0..0x00F2D5E1`, `0x00F2D5F0..0x00F2D611`, `0x00F2D620..0x00F2D641`, `0x00F2D650..0x00F2D671`, `0x00F2C6D0..0x00F2C6E5` |
| Lookup and completion | `0x004CEE4C..0x004CEEC7`, `0x004CEF48..0x004CF006`, `0x00C981D0`, `0x00CAF330..0x00CAF345`, `0x00CAF760..0x00CAF7AE`, `0x00CA0930..0x00CA0A25`, `0x00CA0D79..0x00CA0DF6`, `0x00CA1D40..0x00CA1D86` |
| Schema type mapping and field map | `0x00CB06FF..0x00CB078C`, `0x00CB078C..0x00CB0824`, `0x00CAF390`, especially `0x00CAF4D2..0x00CAF540`. Type-name base `0x01376E98`, stride `0x54`, `str` wrapper `0x013771E0`, literal `0x0110C56C` plus 4 bytes |
| Plain/empty formatting | `0x00CB2760..0x00CB27B5`, `0x00CB27CC..0x00CB27D5`, `0x00CB2951..0x00CB2AB4`, `0x00447CF0..0x00447D38`, `0x00445530..0x00445548`, `0x004CEDDA..0x004CEDE8` |
| Saved name and numeric re-selection | `0x00910750..0x00910775`, `0x004CE9EB..0x004CE9F8`, `0x004CECA7..0x004CECCC`, `0x004CEF5D..0x004CEF7F`, `0x0091293E..0x0091297D`, `0x00912A2B..0x00912A57`, `0x0091B440..0x0091B460`, `0x009382F8..0x0093836E` |
| Deferred numeric preprocessing and store | `0x0095CB50..0x0095CBC7`, `0x00916374..0x0091640C`, `0x00916420..0x00916461`, `0x004CF6C7..0x004CF6ED`, `0x00988A30..0x00988A8A`, `0x00926E80..0x00926F06` |
| Byte-buffer growth | `0x008CFB00..0x008CFB82`, `0x00444E80..0x00444F9C`, `0x006D1920..0x006D194E` |
| Text/Content consumers | `0x00F23800..0x00F23824`, `0x009556D0..0x00955764`, `0x009BA4E0..0x009BA531`, `0x00F221E0..0x00F221FA`, `0x00936320..0x00936352`, `0x0093648C..0x009364B2`, `0x0096CEC6..0x0096CF06`, `0x009742C4..0x009742F8` |
| Descriptor arguments and variant construction | `0x004CEA90..0x004CEB53`, `0x004CE582..0x004CE6C9`, `0x004D33EC..0x004D3403`, `0x004D347C..0x004D3497`, `0x004472AD..0x004472C8`, `0x004D50D0..0x004D5128` |
| Pending-node copy and argument order | `0x004CF7E2..0x004CF845`, `0x004D5E98..0x004D5EA8`, `0x004D5EF8..0x004D5F07`, `0x004D6470..0x004D647D`, `0x004D63F0..0x004D6440`, `0x004D6254`, `0x004D60D0..0x004D613C`, `0x004D5F98..0x004D5FB4`, `0x004CEC65..0x004CECCF`, `0x004D5900..0x004D5A1D`, `0x004D57F0..0x004D5840`, `0x004D5250..0x004D5548`, `0x004B4040..0x004B4068`, `0x004B3EC0..0x004B3EE8`, `0x0058F2E0..0x0058F322`, `0x004D4700..0x004D4748`, `0x004D350C..0x004D3523` |
| Selected native string-property join | `0x006F4BA5..0x006F4BD8`, `0x006E9AC0..0x006E9B1A`, `0x0075B810..0x0075B82F`, `0x005355A0..0x005355B4`, `0x005354D0..0x0053555F`, `0x0053BC30..0x0053BC87`, `0x00716AC0..0x00716B23`, `0x00716B30..0x00716B42`, `0x00542710..0x00542729`, `0x00537F63`, `0x00F23880..0x00F238C4`, `0x00912A2B..0x00912A55`, `0x0091B440..0x0091B45D`, `0x00955738..0x0095575B`, `0x009BA4E0..0x009BA52E`, `0x009163E4..0x0091640A`, `0x00548400..0x00548403` |
| Shared setter entry and name search | `0x00537E97..0x00537EAF`, `0x00537F55..0x00537F63`, `0x00946A6A..0x00946A8B`, `0x0091287D..0x00912881`, `0x00912900..0x00912912`, `0x00910F76..0x00910F7A`, `0x00911003..0x00911009`, `0x00910B7C..0x00910BEF`, `0x00912A3F..0x00912A55`, `0x00965FF0`, vtables `0x0106B4C0` plus 24 bytes and `0x0106E960` plus 24 bytes |
| Info registration and ContentControl info | `0x0098B400..0x0098B45F`, `0x0098AFD0`, `0x0096C140`, `0x00F22240..0x00F22293`, `0x00F221E0..0x00F22229`, `0x0093628C..0x0093629D` |
| Button and Label constructor chains | `0x0097443A`, `0x0097F22B`, `0x00954ADA`, `0x009361BC..0x009361F8`, `0x009742CA`, `0x00954BCD..0x00954BDE`, `0x0097F311..0x0097F322`, `0x009747CC..0x009747DD` |
| Other Content descriptor | `0x00F28600..0x00F28619`, `0x0099D6E7`, `0x009362BE..0x009362DA` |
| Supplied argument selection | `0x00CB2DCE..0x00CB2E81`, `0x00CB2B9F..0x00CB2C86`, `0x008A68A0`, `0x00778D50`, `0x00779BC0..0x00779C08` |
| Selected formatter handlers | `0x00CA03C0..0x00CA03EB`, `0x00CA0598..0x00CA059B`, `0x00CA06C8..0x00CA06CB`, `0x00A4B0F0..0x00A4B0F2`, `0x00CA15B0..0x00CA15B2`, `0x00CB291B..0x00CB294C`, `0x00C9F389..0x00C9F40E`, `0x00C9FAE2..0x00C9FB5D`, `0x00447C80` |
| Selected frame walk and number encoding | `0x00CB27CC..0x00CB2813`, `0x00CB291B..0x00CB294C`, `0x00CB2A7E..0x00CB2A86`, `0x00CB2D95..0x00CB2DC9`, `0x00CB30A4`, `0x00CB314B..0x00CB3157`, `0x00CB2020..0x00CB21C2`, case table `0x00CB21C8` plus 60 bytes, `0x00CB2210` |
| Normal frame producer | `0x00CB6638`, `0x00CB665B`, `0x00CB67C1..0x00CB67D6`, `0x00CB4CD0..0x00CB4CEF` |
| Selected decimal call and output | `0x00C9F3C0..0x00C9F3D5`, `0x00454EF6..0x00454F38`, `0x004552A6..0x004552B4`, `0x009D4F08..0x009D4F6D`, `0x0045534F..0x00455361`, literal `0x00F677E0` plus 3 bytes, sentinel `0x00F67298` plus 4 bytes |
| Selected CRT conversion | `0x009E536D`, `0x009E5548`, `0x009E5745..0x009E5749`, `0x009E58C7..0x009E58ED`, `0x009E5908`, `0x009E5931..0x009E5963`, `0x009D9970..0x009D99FD`, `0x009E59DF`, `0x009E5BC1..0x009E5C5F` |
| Selected CRT state data | One byte each at `0x01087E05`, `0x01087E08`, `0x01087E44`, `0x01087E41`. Four bytes each at `0x009E5B3C`, `0x009E5B54` |
| Selected consumer table reads | `0x00FD56A8` plus 4 bytes, `0x00FA0BB8` plus 4 bytes, `0x0106E96C` plus 4 bytes, `0x00FA2DA8` plus 4 bytes, `0x01108F1C` plus 4 bytes, `0x01108F3C` plus 4 bytes |
| Exact tables and literals | `0x00F8D75C` plus 24 bytes, `0x00F8D774` plus 13 bytes, `0x01108C00` plus 28 bytes, `0x0110C6D4` plus 28 bytes, `0x01108F70` plus 40 bytes, `0x01110654` plus 24 bytes, `0x00CA0DF8` plus 40 bytes |

The surviving gaps are actual runtime-selected schema and row content,
resource delivery, full encoded formatting and substitution beyond the selected
handlers, malformed-reference behavior, returned-reference recursion, other
native pickup routes, callback activation and final rendered output. Passing
static checks does not settle those separate conditions.

## Uppercase D prefix and native key labels

STATIC. The admitted digit-reference parser `0x004CE9C0` recognizes an
uppercase `D` immediately after `/` at `0x004CEB0B..0x004CEB1A`, selects
kind 4 and starts its component after that letter. Component finalizer
`0x004CE530` copies that component into its second string output at
`0x004CE6F5..0x004CE724`. The parser supplies descriptor `N+0x80` for
that output at `0x004CEA98..0x004CEAB2` and `0x004CEB39..0x004CEB53`.
An empty component supplies an empty string. This paragraph restricts the
form to `@N/Dp`, where N is decimal and p is empty or printable ASCII
containing no `/`. It does not admit arbitrary descriptor syntax.

The normal pending-node constructor `0x004D5F70` places its owner/value
pair at node `+0x0C` (`0x004D5FA6..0x004D5FB4`). Pair copy
`0x004D5ED0` places the descriptor after the owner dword. Descriptor copy
`0x004CEC30` preserves the strings at `+0x2C` and `+0x80` at
`0x004CECD4..0x004CECED`. The completed node therefore carries the
uppercase-D string at node `+0x90` and the separate lowercase-d string at
node `+0x3C`.

On the already admitted mode-zero lookup path, `0x004CEED1..0x004CEEE5`
concatenates the uppercase-D string with the fetched output, in that order.
`0x004CEEFE..0x004CEF1B` then appends the lowercase-d string and assigns
the result to the output wrapper. Helper `0x00447490` copies its receiver
before its second input at `0x00447504..0x00447524`, replacing only the
intermediate NUL. Thus uppercase `/D` provides a prefix, while lowercase
`/d` provides a suffix. The restricted `@N/Dp` result is p followed by
the fetched row. Lookup failure retains the existing retry behavior.
The pending owner, saved named property and subsequent property-state gates
remain as described above.

STATIC. LLVM objdump 21.0.0 of the pinned i386 `ffxivgame.exe` shows that
formatter `0x00683110` checks key zero at `0x006832A5..0x006832AE` and
formats only the three modifier strings on that arm. The unsigned range
check at `0x00683308..0x0068330E` selects a literal character for
keys `0x30..0x5A`. The remaining nonzero keys add 90000 at
`0x00683369` and use the format at VA `0x00FC3B08` with an output count of
128 bytes at `0x00683379`. The file-backed format is `@%d/D%s%s%s`.
The string arguments take Alt, Control and Shift in order at
`0x00683250..0x006832A5`. Unset flags select empty strings from
`0x00FC3803`, `0x00FC381A` and `0x00FC381B`. The formatter adds no
separator between those strings. The zero-key and literal-character
formats at `0x00FC3AF4` and `0x00FC3AFC` use the same order.

Each arm supplies its result to the `KeyName` descriptor `0x01340F08`
through the holder at complete KeyConfigControl `C+0x378` at
`0x006833C0..0x006833C6`. The ordinary initial holder flags `0x60`
admit preprocessing under the existing state and interface conditions.
The named current control and successful effective property write remain
conditions.

### Selected English key-label row

MEASURED. The [static English definition](#static-english-definition)
and [backing identities](#uistr-01-selected-english-backing-strings) above
select logical field 1 as physical `str` column 0. The selected first
Window tab's seven distinct nonzero key codes address enabled rows in
block 2, begin 90000, with data, enable and offset resources `0x0B45095A`,
`0x0B45095B` and `0x0B45095C`. Each span holds one complete obfuscated
string frame. All seven decoded bodies are nonempty, valid UTF-8, and free of
an interior NUL or rich-string control byte. Rows 90037 through 90040 each
hold one Unicode arrow, encoded in three bytes. The plain-copy path preserves
those UTF-8 bytes.

| Key code | Row | Data span | Text bytes excluding NUL | SHA-256 of text bytes |
| ---: | ---: | --- | ---: | --- |
| 9 | 90009 | `[14,21)` | 3 | `90ddf1963abb36c9921ce7f1ac9cbd94c9176d13e57c418d3d3c20ce44291c1c` |
| 13 | 90013 | `[21,30)` | 5 | `dc8659db6d416dc32fcad510cc921af3c7eaf1176ddedfbe050ecf708fbac087` |
| 27 | 90027 | `[30,37)` | 3 | `52f878edb34fa14fa5597bf7dc55b084cd69c03df673f913988a79b1600148d3` |
| 37 | 90037 | `[85,92)` | 3 | `774f1d6b2910de200115afec1bd87fe1ea6b0bc2142ac729e121e10a45df4b5d` |
| 38 | 90038 | `[92,99)` | 3 | `d2e966bf8db856200749fe11997efcfd1ba3117f6a18cbd7d98846ee9939beda` |
| 39 | 90039 | `[99,106)` | 3 | `161660030aa6c9e32470cc1c023dab32dc748d80b0e61882b368cb775d12638e` |
| 40 | 90040 | `[106,113)` | 3 | `07a2abcd3189716d1244a78a540ed819ae1f8704fabfcb8b0aacef2f9a115070` |

STATIC. The modifier formatter requests rows 1498, 1499 and 1500 for Shift,
Control and Alt respectively. Helper `0x00683040` caches the interface
returned by `0x00974220` and its `+0x3C` text object at
`0x0068307A..0x006830B0`. At `0x006830E7` it calls `0x004B58B0`,
which supplies that text object's default table and selected field to its
provider virtual `+0x0C` (`0x004B58BD..0x004B58D8`). This is the same
constructor profile described by [Default table and named language fields](#default-table-and-named-language-fields),
conditional on the cached interface retaining that profile and lifetime.
MEASURED. The English modifier rows are enabled in block 0, with data,
enable and offset resources `0x0B4502B5`, `0x0B4502B6` and `0x0B4502B7`.

| Row | Meaning in the formatter | Data span | Text bytes excluding NUL | SHA-256 of text bytes |
| --- | --- | --- | ---: | --- |
| 1498 | Shift | `[8215,8225)` | 6 | `d2823951be23c2338233706ecbec8baf7bba3a4d9254cafdfafcdf07da39b299` |
| 1499 | Control | `[8225,8234)` | 5 | `b075c3a04ee0daeef942f221c50517870d331f143e2419e4aa88acc05e05f6a2` |
| 1500 | Alt | `[8234,8242)` | 4 | `841e9e5a55d88f245027779a2bcfc7a75771a36510b05c9d7b696922e67d9b05` |

Each is a complete obfuscated string frame with printable ASCII output,
no interior NUL, `/` or rich-string control byte, and a trailing ASCII
plus sign. The stored sign supplies the separator. Current cached locale,
interface lifetime and successful lookup remain conditions.

INFERRED. Under the [fresh English profile 0 default map replay](https://github.com/XIVLegacy/xivl-decomp/blob/4324271ff1c94119ea1ffc2bca06be48f478ed39/docs/input/key-config-substitution.md#fresh-map-replay)
and the [selected KeyInfoSource and KeyName call chain](../input/player-movement-command-origin.md#selected-configkeyboardwidget-key-labels),
next and previous tab both use row 90009. Previous tab alone supplies the
resolved 1498 text as the uppercase-D prefix. Each secondary alias has an
empty value with key zero and clear modifier flags, so its formatter output
is empty. Row 90000 is sparse in the installed block and outside that
formatter arm.

MEASURED. The selected `configtemplate1` TextBlock has no local FontType.
The standard form's root declares FontSize 13, FontStyle Normal, FontEdge
True and `SqwtStyleFile="common/default.style"`, with no FontType.
The TextBlock's named style `TBL_keyConfigControl` at decoded line 3186 of
`common/default.style` gives frame conditions, skin and font colors, with
no FontType. The style carrier is 353783 bytes, SHA-256
`632b314cb2257fcbee42d4b002989a58dfeb42e64af864c1f5356336dc233dc0`.
After the same basename decode as the form, it is 353775 bytes, SHA-256
`33bb178c3b172c62eeb65e8bcaf94f701a0ec3921564e27a619516900896d9f6`.

MEASURED. If the selected font is type 0 under the
[constructor-zero numeric source table](bitmap-font-source-request.md#table-entries-and-paths),
the [identified bitmap resource](bitmap-font-container.md#retail-resources)
`0x000C0002` has a non-missing, positive-width, positive-height glyph
record for each scalar of the seven key rows and three modifier rows.
For rows 90037 through 90040 in order, `HTBL` and `LTBL` select `GLYP`
records 255 through 258. This check does not select a runtime FontType
or establish an actual draw.

The selected output depends on the completed profile and map, admitted
preprocessing and current owner, loaded type-10 schema, successful lookups,
callbacks and effective KeyName write. Current label drawing, native focus,
capture, rebinding and save remain unobserved.

Reproduce the native intervals with LLVM i386 disassembly and the format
strings with the section table of the pinned PE. Authenticate the master,
definition and two named backing triples above. Check each enable pair
against cumulative offsets and decode each selected span to exhaustion
using the `xivl-tools:docs/formats/ssd-sheet.md` string framing and XOR
transform. For the font check, walk the `HTBL`, `LTBL` and `GLYP` chunks
of the authenticated bitmap resource, using the [16-bit glyph lookup](bitmap-font-glyph-consumers.md)
and the decoded string scalars as keys. No retail process was executed.

### Selected English Type B Cancel captions

STATIC. In the [native key parser](../input/key-config-substitution.md#duplicate-keys),
the first pointer-and-code pair in `ffxivgame.exe` at VA `0x012E2D68`
gives `Back` code 8. Pair 54 at VA `0x012E2F18` gives `Decimal` code 110. The
[KeyName formatter](#uppercase-d-prefix-and-native-key-labels) adds 90000
for both codes. The [Type B map replay](../input/key-config-substitution.md#type-b-refill-refresh-and-save-replay)
sets the Window Cancel aliases `KeyCancel1` and `KeyCancel2` to those keys
with empty modifier prefixes, yielding `@90008/D` and `@90110/D` when
their attached controls refresh.

MEASURED. Both rows are enabled in the authenticated
[English block 2](#uistr-01-selected-english-backing-strings) and each
span contains one complete string frame. Both bodies contain printable
ASCII with no slash, interior NUL or rich-string control byte. Hash the
decoded body without its terminator.

| Key | Row | Data span | Text bytes | SHA-256 |
| --- | ---: | --- | ---: | --- |
| Back | 90008 | `[0,14)` | 10 | `107f3a706f79c1b06933da59f0429aa46c58f55f2c069c1382e1aea66a7eaee4` |
| Decimal | 90110 | `[227,235)` | 4 | `8c6484e26f2e7ae5b67bf5880ea9c5d957f9473c18c4145d0fd5a8bd16a7d8ce` |

The [type-0 font resource](bitmap-font-container.md#retail-resources)
`0x000C0002` has positive-width and positive-height glyph records for all
11 distinct non-space scalars across the two captions.

To reproduce, map the two pairs through the section table of the pinned
PE. Use the English master and definition with the block 2 enable and
cumulative offset files to select each row span. Read each span with the
existing sheet string reader. Walk the
[16-bit glyph lookup](bitmap-font-glyph-consumers.md#lookup-and-normalized-output)
on the decoded scalars and the pinned font. This establishes the
selected input rows and font coverage. Native Yes dispatch, attachment,
focus, and actual presentation remain unobserved.

### Selected English Camera tab captions

MEASURED. The [standard Camera tab](../input/key-config-substitution.md#camera-activation-and-return-to-window)
uses ten rows from authenticated `common/configkeyCamera.sml`. Each
supplies `text`, `remark`, `info1` and `info2`, with no row template or
visibility override. Each pair selects consecutive `info` children of
the same authenticated `common/configkeyinfo.sml`, ordinals 0 through
19 in row order, counting from zero. All twenty info records omit
`table`. The first pair selects `MoveCameraUp1` and `MoveCameraUp2`.
Only the primary's exact info object supplies the shared ranges.
The [KeyConfigControl declarations and setter](../input/player-movement-command-origin.md#selected-configkeyboardwidget-key-labels)
qualify the resulting group 0 lookup when KeyTable retains its constructor
default and the effective binding resolves.

INFERRED. Replay the completed [fresh English profile 0 map](../input/key-config-substitution.md#fresh-map-replay)
with an empty saved string and use the names from those twenty records.
All twenty aliases exist. The table gives the formatter operands after
that replay. A literal column entry gives the direct ASCII key character.
A decimal reference gives the `@N/Dp` branch with the indicated modifier
prefix. An empty alias has key zero and no modifiers.

| Camera index | Title row | Primary alias | Secondary alias | Primary operand | Secondary operand | Source sheet rows |
| ---: | ---: | --- | --- | --- | --- | --- |
| 0 | 1415 | `MoveCameraUp1` | `MoveCameraUp2` | `I` | Empty | 2 |
| 1 | 1416 | `MoveCameraDown1` | `MoveCameraDown2` | `K` | Empty | 2 |
| 2 | 1417 | `MoveCameraLeft1` | `MoveCameraLeft2` | `J` | Empty | 2 |
| 3 | 1418 | `MoveCameraRight1` | `MoveCameraRight2` | `L` | Empty | 2 |
| 4 | 1422 | `ChangeCameraView1` | `ChangeCameraView2` | `V` | 90101 | 59, 60 |
| 5 | 1419 | `MoveCameraFront1` | `MoveCameraFront2` | `O` | 90105 | 1 |
| 6 | 1420 | `MoveCameraBack1` | `MoveCameraBack2` | `P` | 90099 | 1 |
| 7 | 1421 | `ChangeCameraReset1` | `ChangeCameraReset2` | 90035 | Empty | 61, 62 |
| 8 | 1541 | `ChangeCameraPositionSet1` | `ChangeCameraPositionSet2` | 1499 then 90035 | Empty | 63, 64 |
| 9 | 1542 | `ChangeCameraPositionReset1` | `ChangeCameraPositionReset2` | 1499, 1498, then 90035 | Empty | 65, 66 |

There are seven literal characters, six reference outputs and seven
empty outputs. Only the last two primary slots have modifier prefixes.
The [formatter](#uppercase-d-prefix-and-native-key-labels) takes Control
then Shift from block 0 rows 1499 and 1498 and inserts no extra separator.
Successful lookup retains each prefix's installed trailing plus sign.

MEASURED. The four distinct reference keys use the same authenticated
English block 2 data, enable and offset resources `0x0B45095A`,
`0x0B45095B` and `0x0B45095C` as the Window keys above. Every listed row
is enabled and contains one complete obfuscated string frame. Each
decoded text body is nonempty printable ASCII with no interior NUL,
slash or rich-string control byte.

| Key code | Row | Data span | Text bytes excluding NUL | SHA-256 of text bytes |
| ---: | ---: | --- | ---: | --- |
| 35 | 90035 | `[70,77)` | 3 | `f4db1e48476f60753980b10d66219042b3a3d9c65c9cc77a53d81b88fd869c64` |
| 99 | 90099 | `[147,155)` | 4 | `3c8251a9e6666f6f6d9b195f8c68eb60d2da16100fba14c4b784f5acc82ff8a7` |
| 101 | 90101 | `[163,171)` | 4 | `717cef38ce2f7375218c09b0999348fdd64baad4a95a1151cdc1c1215f8f2a4d` |
| 105 | 90105 | `[195,203)` | 4 | `c7ce89e2769b4cdb4764bbb9aa4b1b2194e977198c38483ee272e3fe6b18f545` |

MEASURED. Block 0 supplies ten nonempty plain ASCII title strings and
the two modifier strings. Block 0 row 3610, used by `ListBox_Camera`
as `FontSize=@3610`, decodes to numeric text 11. Its complete frame
spans `[32211,32217)`. The `listitem1` template declares a 20-high
background and selection label at lines 30-31. The `configtemplate1`
key TextBlock declares top and bottom padding 2 at line 11. In bitmap
resource `0x000C0002` all 25 distinct non-space scalars used by the key
operands and all 28 used by the titles have positive-width,
positive-height glyph records. This establishes available glyphs
under the same conditional type-0 source choice. Actual row extents,
clipping and native draw remain unknown.

To reproduce, basename-decode the named Camera and info SML carriers and
resolve the two `@replace` predicates per row. Replay the authenticated
sheet row tokens with the cited profile, read normalized key codes through
the pinned PE key-name table, then apply the literal or reference rule.
Check the selected English block spans, frame lengths and body hashes
as above. Exclude spaces from the positive-bound assertion and walk the
authenticated bitmap's 16-bit lookup for each remaining scalar. This
does not establish selection, a live key-map write or retained range state.

### Selected English Type B Camera captions

INFERRED. The [Type B refill](../input/key-config-substitution.md#type-b-refill-refresh-and-save-replay)
takes English column 12 of `key_config3`. Row 1 supplies PageUp to
`MoveCameraFront1` and PageDown to `MoveCameraBack1`. Row 59 supplies Home
to `ChangeCameraView1`. The installed [Camera KeyInfoSource](#selected-english-camera-tab-captions)
uses these aliases on its primary controls.

STATIC. In the pinned 1.23b `ffxivgame.exe`
[key table](../input/key-config-substitution.md#duplicate-keys), pair 21
at VA `0x012E2E10` holds the name at VA `0x0106CF48` and code 33 for
PageUp. Pair 22 at VA `0x012E2E18` holds the name at VA `0x0106CF3C` and
code 34 for PageDown. Both aliases have empty modifier prefixes. The
[KeyName formatter](#uppercase-d-prefix-and-native-key-labels) adds 90000
and supplies the references `@90033/D` and `@90034/D` when those controls
refresh.

MEASURED. Both rows are enabled in the authenticated
[English block 2](#uistr-01-selected-english-backing-strings).
Each span contains one complete string frame. Each body is printable
ASCII with no slash, interior NUL or rich-string control byte.

| Alias key | Row | Data span | Text bytes | SHA-256 |
| --- | ---: | --- | ---: | --- |
| PageUp | 90033 | `[46,57)` | 7 | `6412aa4504ecb1579d91da329b573bf376c9a0028ac779e2a146d837d289f55f` |
| PageDown | 90034 | `[57,70)` | 9 | `a80390cb496911cb9df102333c266d436eafda4e88bd4c98daed335a28a3901e` |

The pinned [type-0 font resource](bitmap-font-container.md#retail-resources)
`0x000C0002` has positive-width and positive-height glyph records for all
ten distinct non-space scalars across the two bodies. This uses the
[16-bit glyph lookup](bitmap-font-glyph-consumers.md#lookup-and-normalized-output)
on the decoded body. Raster ink and presentation remain unobserved.

Home uses the [Main Menu caption row](#selected-english-main-menu-tab-captions)
90036. The four Type B Camera direction aliases use already pinned
[arrow rows](#selected-english-key-label-row) 90037 through 90040. The
Type B Targeting NumPad1, NumPad4, NumPad6 and NumPad7 captions reuse the
[Movement rows](#selected-english-movement-tab-captions) 90097, 90100,
90102 and 90103. The Type B Main Menu Escape and Control+Escape use the
[Escape and Control rows](#selected-english-key-label-row) 90027 and 1499.
The Type B Chat Enter caption uses [row 90013](#selected-english-key-label-row).

### Selected English Movement tab captions

MEASURED. The [authenticated standard Keyboard form](../input/player-movement-command-origin.md#selected-configkeyboardwidget-key-labels)
declares `TabItem_Character` at zero-based index 1 (decoded line 80),
with header `@1423`. Line 9 declares `configChara_data` from
`common/configkeyChara.sml`. `ListBox_Character_2` at line 82 binds
that maker's `/root/config` result and selects `listitem1` through the
same default template selector as the Camera list. It declares
`LIB_basis`, height 260, `FontSize=@3610` and local
`IsHitTestVisible=False`.

`common/configkeyChara.sml` has 2316 bytes, SHA-256
`c59747900a8b4fc2d84409564e18ba99ccb6f0d51c2a3a03f7bc8ff1cf380e50`.
The basename decode retains 2308 bytes, SHA-256
`3b5bc5bddaf89fb0fc68d7320b0f9083a6f756b026fd838dccd3a43a5bcf0c72`.
The eight ordered rows supply only `text`, `remark`, `info1` and
`info2`. Every remark is empty. The sixteen predicates resolve to
consecutive zero-based ordinals 20-35 of the shared authenticated
`common/configkeyinfo.sml`. Every selected info record has only its
`replace` attribute, so it supplies neither shared range attribute.
With the [retained KeyTable constructor value](../input/player-movement-command-origin.md#selected-configkeyboardwidget-key-labels)
these controls use group 0.

INFERRED. Replaying the completed [fresh English profile 0 map](../input/key-config-substitution.md#fresh-map-replay)
with an empty saved string yields these formatter operands. Sheet rows
refer to Layout0, column 12. All sixteen slots are present. The eight
primaries use the literal branch, six secondaries use the `@N/D`
reference branch with an empty prefix, and two secondaries use the empty
key branch. No selected value supplies a modifier.

| Movement index | Title row | Primary alias | Secondary alias | Primary operand | Secondary operand | Source sheet rows |
| ---: | ---: | --- | --- | --- | --- | --- |
| 0 | 1424 | `MoveCharaForward1` | `MoveCharaForward2` | `W` | 90104 | 4 |
| 1 | 1425 | `MoveCharaBack1` | `MoveCharaBack2` | `S` | 90098 | 4 |
| 2 | 1426 | `MoveCharaLeft1` | `MoveCharaLeft2` | `A` | 90100 | 4 |
| 3 | 1427 | `MoveCharaRight1` | `MoveCharaRight2` | `D` | 90102 | 4 |
| 4 | 1430 | `MoveCharaHorizonL1` | `MoveCharaHorizonL2` | `Q` | Empty | 5 |
| 5 | 1431 | `MoveCharaHorizonR1` | `MoveCharaHorizonR2` | `E` | Empty | 5 |
| 6 | 1428 | `ChangeCharaSpeed1` | `ChangeCharaSpeed2` | `X` | 90097 | 6, 7 |
| 7 | 1429 | `ChangeCharaAutoMove1` | `ChangeCharaAutoMove2` | `R` | 90103 | 8, 9 |

MEASURED. The six secondary reference rows are enabled in the same
[authenticated English block 2](#uistr-01-selected-english-backing-strings)
as the Camera key labels. Each span holds one complete obfuscated
string frame whose decoded body is four printable ASCII bytes.

| Key code | Row | Data span | SHA-256 of text bytes |
| ---: | ---: | --- | --- |
| 97 | 90097 | `[131,139)` | `2fd1cfec5cd44a76bac607c7bb136115384b869377ec76386ec00fdce54b495b` |
| 98 | 90098 | `[139,147)` | `d04ca8c5a57b85d41ea8adbcca94aa3900cd5f462f38a6257bb99a4a55b4ee6e` |
| 100 | 90100 | `[155,163)` | `a2acd38558bd97a5ef2dfac60e1a9f24647869362ef762c9a1838a2b6566f831` |
| 102 | 90102 | `[171,179)` | `024080dea38fde8db9f14ac7a6926dec5c00a0960049d8f3082d48c719c2ee46` |
| 103 | 90103 | `[179,187)` | `0919d91e976db329d6dae005138df98f90ce1b13b3db2b58eddb8e2920270d54` |
| 104 | 90104 | `[187,195)` | `3f5e41d71cc64724ea56cf4601834bbfec438fc8fb90a86e2d5f3737785b851c` |

MEASURED. English block 0 rows 1423-1431 supply the header and eight
titles as nonempty printable ASCII frames. The list's row 3610 uses the
same font size as the Camera list. The authenticated bitmap resource
`0x000C0002` has positive-width, positive-height glyphs for all 17
distinct non-space scalars from the key captions and all 26 from the
titles and header together, under the same conditional type-0 source.

Reproduce with the basename decode, profile replay, frame checks and
16-bit bitmap lookup used for the Camera tab above, substituting the
Movement maker, info ordinals and text rows listed here. The surviving
conditions are current tab and row realization, effective caption
writes, clipping and rendering. Original-client drawing, focus and
edits remain unobserved.

### Selected English Targeting tab captions

MEASURED. The [authenticated standard Keyboard form](../input/player-movement-command-origin.md#selected-configkeyboardwidget-key-labels)
declares `TabItem_Target` at zero-based index 3, header `@1481` and
`TBI_basis` (decoded line 90). Line 11 declares `configTarget_data` from
`common/configkeyTarget.sml`. `ListBox_Character` at line 92 binds the
maker's `/root/config` result and uses `listitem1` with
`SqwtDefaultTemplateSelector`. It declares `LIB_basis`, height 260,
`FontSize=@3610`, horizontal scrolling Disabled and local
`IsHitTestVisible=False`. It omits a local vertical visibility override.

`common/configkeyTarget.sml` has 7559 bytes, SHA-256
`80db79856592254b066d84ebb85743021696c0a6be24c8a88b3ebd51bc3003d2`.
The basename decode retains 7551 bytes, SHA-256
`a7e803141d6dfc9d4e6ce1f99611e0e4d79823c5cdbb4db0f0db88f37a38ca6c`.
Its 24 rows supply only `text`, `remark`, `info1` and `info2`, and
every remark is empty. The 48 predicates resolve to zero-based ordinals
36-83 of the shared authenticated `common/configkeyinfo.sml`. Each record
contains only `replace`, so the retained constructor table selects
group 0. These records supply neither shared range attribute.

INFERRED. The completed [fresh English profile 0 map](../input/key-config-substitution.md#fresh-map-replay)
with an empty saved string supplies the operands below. Sheet rows use
Layout0, column 12. All 48 slots exist. The four literal captions include
one with a prefix, and the 20 reference captions include one with a prefix.
The other 24 slots are empty. The
[formatter](#uppercase-d-prefix-and-native-key-labels) puts the Shift
label from row 1498 before both the localized Tab reference and the
literal T, with its installed trailing plus sign. No selected value uses
Control or Alt. See also [target shortcut bindings](../input/target-shortcut-routing.md#default-keys).

| Targeting index | Title row | Info ordinals | Primary alias | Secondary alias | Primary operand | Secondary operand | Sheet rows |
| ---: | ---: | --- | --- | --- | --- | --- | --- |
| 0 | 1434 | 36, 37 | `KeyNextTarget1` | `KeyNextTarget2` | 90009 | 90096 | 67, 68 |
| 1 | 1543 | 38, 39 | `KeyPrevTarget1` | `KeyPrevTarget2` | 1498 then 90009 | Empty | 69, 70 |
| 2 | 1528 | 40, 41 | `KeyRightTarget1` | `KeyRightTarget2` | 90039 | Empty | 71, 72 |
| 3 | 1527 | 42, 43 | `KeyLeftTarget1` | `KeyLeftTarget2` | 90037 | Empty | 73, 74 |
| 4 | 1497 | 44, 45 | `KeyNextEnemyTarget1` | `KeyNextEnemyTarget2` | `T` | Empty | 75, 76 |
| 5 | 1544 | 46, 47 | `KeyPrevEnemyTarget1` | `KeyPrevEnemyTarget2` | 1498 then `T` | Empty | 77, 78 |
| 6 | 1540 | 48, 49 | `KeyNextBattleTarget1` | `KeyNextBattleTarget2` | Empty | Empty | 79, 80 |
| 7 | 1545 | 50, 51 | `KeyPrevBattleTarget1` | `KeyPrevBattleTarget2` | Empty | Empty | 81, 82 |
| 8 | 1529 | 54, 55 | `KeyChangeNextTargetCircle1` | `KeyChangeNextTargetCircle2` | 90040 | Empty | 85, 86 |
| 9 | 1533 | 56, 57 | `KeyChangePrevTargetCircle1` | `KeyChangePrevTargetCircle2` | 90038 | Empty | 87, 88 |
| 10 | 1438 | 52, 53 | `KeyTargetLockOn1` | `KeyTargetLockOn2` | `C` | 90106 | 83, 84 |
| 11 | 1489 | 58, 59 | `KeyFaceTowardTarget1` | `KeyFaceTowardTarget2` | `H` | Empty | 89, 90 |
| 12 | 1435 | 60, 61 | `KeyMyselfLockOn1` | `KeyMyselfLockOn2` | 90112 | Empty | 91, 92 |
| 13 | 1467 | 62, 63 | `KeyPartyMemberLockOn1` | `KeyPartyMemberLockOn1_2` | 90113 | Empty | 93, 94 |
| 14 | 1468 | 64, 65 | `KeyPartyMemberLockOn2` | `KeyPartyMemberLockOn2_2` | 90114 | Empty | 95, 96 |
| 15 | 1469 | 66, 67 | `KeyPartyMemberLockOn3` | `KeyPartyMemberLockOn3_2` | 90115 | Empty | 97, 98 |
| 16 | 1470 | 68, 69 | `KeyPartyMemberLockOn4` | `KeyPartyMemberLockOn4_2` | 90116 | Empty | 99, 100 |
| 17 | 1471 | 70, 71 | `KeyPartyMemberLockOn5` | `KeyPartyMemberLockOn5_2` | 90117 | Empty | 101, 102 |
| 18 | 1472 | 72, 73 | `KeyPartyMemberLockOn6` | `KeyPartyMemberLockOn6_2` | 90118 | Empty | 103, 104 |
| 19 | 1473 | 74, 75 | `KeyPartyMemberLockOn7` | `KeyPartyMemberLockOn7_2` | 90119 | Empty | 105, 106 |
| 20 | 1490 | 76, 77 | `KeyLastAttackerLockOn1` | `KeyLastAttackerLockOn2` | 90120 | Empty | 107, 108 |
| 21 | 1501 | 78, 79 | `KeyNearestEnemyLockOn1` | `KeyNearestEnemyLockOn2` | 90121 | Empty | 109, 110 |
| 22 | 1466 | 80, 81 | `KeyNearestPCLockOn1` | `KeyNearestPCLockOn2` | 90122 | Empty | 111, 112 |
| 23 | 1465 | 82, 83 | `KeyNearestNPCLockOn1` | `KeyNearestNPCLockOn2` | 90123 | Empty | 113, 114 |

MEASURED. The 14 references below join the five Tab and arrow references
already described for the Window tab. Their rows are enabled in
[authenticated English block 2](#uistr-01-selected-english-backing-strings).
Each span contains one complete obfuscated frame. Each decoded body
contains printable ASCII without a slash.

| Key code | Row | Data span | Text bytes excluding NUL | SHA-256 of text bytes |
| ---: | ---: | --- | ---: | --- |
| 96 | 90096 | `[123,131)` | 4 | `8f3f80c3653b548a1196233796a0eedb85100941c381739b7ecb5e87eb944267` |
| 106 | 90106 | `[203,211)` | 4 | `c28ecbfc0665d4c42390c2d2cbb082905c465a6afaef1a5a3f2d32a49f99fb33` |
| 112 | 90112 | `[243,249)` | 2 | `deae2d4d75857c1081f113bcfc950dca567dd5a2e14e6ac8fb8e5785ff4dd5ec` |
| 113 | 90113 | `[249,255)` | 2 | `8e2de3335023201ffa4d803767bdf12790c58f4f241554c544bde8bf7b8455a4` |
| 114 | 90114 | `[255,261)` | 2 | `7c96eb02cc9750d69a916f29575b273c86ce9518d958d287c9731997c4a6aaea` |
| 115 | 90115 | `[261,267)` | 2 | `015b7913470194d2a46ead719afc7768a3c4e8af770766cfe7898d7d834c0362` |
| 116 | 90116 | `[267,273)` | 2 | `6cd28ed32abf73d0d64218a8ce983fd5e460ac662b660a556b8939d9d6ae37a3` |
| 117 | 90117 | `[273,279)` | 2 | `1c003eb26aa006fbb940e7ce2b87dd72b24af2ed825b8859cc35f6807c06cc46` |
| 118 | 90118 | `[279,285)` | 2 | `d96b6ec75f4e3593b03024bae3146186e9a2fe18c5447874c39d533b2ebcd744` |
| 119 | 90119 | `[285,291)` | 2 | `a39b6e5111fac52a197813638d2dc58070694e6d83a624e2915c3e2589acab8e` |
| 120 | 90120 | `[291,297)` | 2 | `6d39eec870a24effe4bccfca294fe13412450f8dc626c7f079ce0e7fdf9751f3` |
| 121 | 90121 | `[297,304)` | 3 | `fd6991f3e34a6f39c0b50675c4d02483d55dbfb3d2152e1e654f3c458f0644dd` |
| 122 | 90122 | `[304,311)` | 3 | `e26fb6fa7b9fa285b15bfd3a2272d0c5c56b33bb5ae91b23cb412014ec697fa7` |
| 123 | 90123 | `[311,318)` | 3 | `e3df0d3c1eac97d9103bd7ca27c1d02df29d3687a4850044ff975bc2424fbf50` |

English block 0 supplies the 24 title rows and header as nonempty
printable ASCII. In authored row order, prefix each decoded title body
with its little-endian 16-bit byte length and exclude the string
terminator. The resulting 480 framed bytes have SHA-256
`c181279124d2f408ed1f3e58eaee3aacce5a600603b9ceec471875b0bd5499c9`.
The separate header row 1481 spans `[7888,7901)` and gives
9 text bytes with SHA-256
`dfa4ae555e8f2e612d0d9be6cfe2f8b2b17be0fd10699f83ee5b9ac57cc34af5`.
The authenticated bitmap `0x000C0002` has positive-width, positive-height
glyphs for all 41 distinct non-space title and header scalars and all
30 key-caption scalars, under the same conditional type-0 source.

INFERRED. The declared 20-high backgrounds in `listitem1` would occupy
480 units for the full list at that row height, against the local height
of 260. The embedded ListBox viewer's vertical
[Auto mode and bar factory](sqwt-listbox-constructed-parts.md#offset-application-and-scrollbar-geometry)
qualify scrolling when the arranged extent exceeds its viewport.

MEASURED. The list's local `IsHitTestVisible=False` coexists with local
`IsHitTestVisible=True` on the two key caption leaves selected through
`configtemplate1` (template lines 10-11, 46 and 56).

INFERRED. The
[child-first query](sqwt-command-parameter-consumer.md#local-hit-flags-and-child-first-query)
tests a descendant before its ancestor's self hit. With the measured
values retained and ordinary selection, an admitted in-clip key
TextBlock can be the original source.

STATIC. In the pinned PE, LLVM objdump 21.0.0 identifies the TextBlock
input table `0x0106E71C` from constructor store `0x00955857`. Reading
the table and the retained KeyConfigControl input table puts the two
MouseWheel cells `0x0106E790` and `0x00FC3D18` at the generic dispatcher
`0x0091F270`. Their preview cells `0x0106E78C` and `0x00FC3D14` both
select `0x0091C660`. The logical attachment call at `0x00931405`
can reach `0x0091E180`, which writes the input parent at
`0x0091E1B2`. The [route walker](../input/sqwt-pointer-route.md#dispatch-tables)
collects those `+0x60` parents at `0x0091E2A6`. The authenticated
Keyboard form and template, `common/WINBasis.tpl` and
`common/default.style` supply no named wheel or VerticalOffset declarations.

STATIC. The fresh bound-row arm at `0x00964DC2..0x00964DD8` calls
ListBox generator cell `0x01071E20 -> 0x0096D0A0`. The new
ListBoxItem reaches `0x009C3FE0` at `0x0096D126`. With the
[retained panel host](../input/sqwt-creation-pointer-joins.md#resource-scope-at-the-row-write),
that helper adds the row at `0x009C4028`. The panel callback attaches it
logically at `0x009955EC -> 0x009313C0`.

INFERRED. With an admitted key caption hit and its fresh row retained
through the [constructed presenter and panel](sqwt-listbox-constructed-parts.md#constructed-item-viewport),
the bubble collects the embedded viewer. The
[ordinary wheel binding](sqwt-listbox-constructed-parts.md#ordinary-wheel-admission-and-step)
requires an unhandled event, a visible target, a nonzero unmodified
wheel gesture and admitted LineUpCommand execution. With panel
`+0x32C` mask `0x04` clear, the signed step is 24 layout units.
The realized hit, retained ancestry at the input tick, native viewport
and draw remain unobserved.

Reproduce by basename-decoding the named maker and shared info source.
Resolve each pair in authored row order and replay the pinned sheet
tokens. Check the enabled text spans, XOR string framing and hashes
using the [backing recipe](#uistr-01-selected-english-backing-strings).
Walk the authenticated bitmap's 16-bit lookup for the decoded scalars.

### Selected English Chat tab captions

MEASURED. Standard `ConfigKeyboardWidget.form` line 100 declares
`TabItem_Chat`, index 5 of eight tabs in zero-based order. The header is
`@1534` and uses `TBI_basis`, `MinWidth=64` and `Focusable=False`.
Line 102 binds `ListBox_Chat` to `configChat_data` at `/root/config`.
The list uses `listitem1`, `SqwtDefaultTemplateSelector`, `LIB_basis`,
`Height=260`, `FontSize=@3610` and `IsHitTestVisible=False`.
Line 13 declares the maker `configkeyChat`, source
`client/sqwt/common/configkeyChat.sml`. Its carrier is 2176 bytes,
SHA-256 `76e17af5df2cccf2705646c98d0bd6a1fe018d4dc88b7543d2a9218a68c31820`.
The basename decode yields 2168 bytes, SHA-256
`eb90cb904f600d7a972deb9efa9068906216f75cae5bb1dd7b0a3ca99dba1c71`.
The [standard form and info source identities](../input/player-movement-command-origin.md#selected-configkeyboardwidget-key-labels)
and [shared template identity](../input/key-config-substitution.md#stock-keyboard-preset-confirmation-and-reset)
also apply to this list.

MEASURED. The maker supplies seven sibling rows in authored order.
Each has `text`, an empty `remark`, `info1` and `info2`, with no
`template` or `visibility` override. Each info pair selects consecutive
`configkeyinfo.sml` records at zero-based ordinals 124 through 137.
Every selected record has only `replace`. The two stock slots thus use
group 0 when KeyTable retains its constructor value and the effective
KeyInfoSource resolves. The selected records supply no local key or
character range and no shared range update.

MEASURED. The authenticated English profile-0 column 12 of `key_config`
supplies the selected aliases through the source rows below. Their
separate modifier cells are `**`. Control for the six letter primaries
comes from the alias value.

INFERRED. The [fresh two-group replay](../input/key-config-substitution.md#fresh-map-replay)
resolves the listed caption operands with the completed English profile
and the two default maps.

| Chat index | Title row | Primary alias | Secondary alias | Sheet rows | Primary operand |
| ---: | ---: | --- | --- | --- | --- |
| 0 | 1433 | `KeyStartChat1` | `KeyStartChat2` | 24, 25 | Space, code 32 |
| 1 | 1524 | `KeyChatModeSay1` | `KeyChatModeSay2` | 27, 28 | Control+S |
| 2 | 1525 | `KeyChatModeShout1` | `KeyChatModeShout2` | 29, 30 | Control+H |
| 3 | 1523 | `KeyChatModePartySay1` | `KeyChatModePartySay2` | 31, 32 | Control+P |
| 4 | 1522 | `KeyChatModeLinkShell1` | `KeyChatModeLinkShell2` | 33, 34 | Control+L |
| 5 | 1539 | `KeyChatModeTell1` | `KeyChatModeTell2` | 35, 36 | Control+T |
| 6 | 1526 | `KeyResponseTell1` | `KeyResponseTell2` | 37, 38 | Control+R |

INFERRED. The [native KeyName formatter](#uppercase-d-prefix-and-native-key-labels)
passes code 32 through its nonzero reference arm (`0x00683369`) and
requests `@90032/D` with an empty prefix. The six letters take the
literal-character arm at `0x00683308..0x0068330E`, with the cached
Control prefix from UI row 1499 (`0x00683221..0x0068322B`). The Control
flag selects that cache at `0x0068326D..0x00683281`. The installed prefix
supplies its own trailing plus sign. Each secondary alias is
present-empty, with key and all three modifier flags zero, so the
zero-key arm at `0x006832A5..0x006832AE` produces an empty body.

MEASURED. In [authenticated English block 2](#uistr-01-selected-english-backing-strings),
absolute row 90032 belongs to enabled range `[90032,90041)`.
Use block-relative offset index 32 to take span `[37,46)` from
`0x0B45095A`. One complete obfuscated `str` frame gives a five-byte
printable ASCII body, excluding its terminator, with SHA-256
`20eac5aae274985fd88629d19eddccbbec21dacd82a8c7a7dd99661f2135be02`.
[English block 0](#uistr-01-selected-english-backing-strings) supplies
the [Control prefix 1499](#selected-english-key-label-row), the seven
titles, and the header. The header spans `[8958,8966)` and decodes to
four printable ASCII bytes with SHA-256
`460b3a7da007b7af9d35bca54181dc91382263b2bf133ca214871ca1fed1fc1c`.
Each title is one enabled, nonempty printable ASCII body. Six include a
literal slash in the resolved text. The seven titles in authored row
order, each prefixed with its little-endian 16-bit body length and
excluding its terminator, yield 151 bytes with SHA-256
`25cd22a2e4304f1ff2a945babc4635a2cf4316b8d0a5ee6a22073b3dd594d8ed`.
Apply the same framing to the fourteen effective caption bodies in
row order, primary then secondary, including a zero length for every
empty secondary. The result is 69 bytes with SHA-256
`29deac9e0d408c11bd5327e42c47f04749a8c0e132cbb9f06fafe9c3a9234a2c`.

MEASURED. Under the [conditional type-0 font source](bitmap-font-source-request.md#table-entries-and-paths),
the [authenticated bitmap `0x000C0002`](bitmap-font-container.md#retail-resources)
contains positive-width, positive-height records for all 22 distinct
non-space title and header scalars and all 15 non-space caption scalars.
The shared numeric text row 3610 supplies font size 11 as in the
[Movement list](#selected-english-movement-tab-captions).
The 20-unit background in `listitem1` is declared once and gives 140
units over seven instances against the local list height of 260. The
[list realization gates](sqwt-listbox-constructed-parts.md#finite-visible-range-predicate-and-search-qualification),
effective viewport, and actual native drawing remain separate conditions.
The evidence covers the stock read-only caption path. Focused input,
caption editing and alternate profiles remain unobserved.

Reproduce by basename-decoding the named SQWT carriers, resolving each
row's two predicates, and replaying the cited sheet rows in group 0.
Check English enable ranges and cumulative offsets before decoding each
string frame to exhaustion. Apply the literal-character and reference
arms observed with LLVM objdump 21.0.0 on the pinned PE. Hash the framed
outputs and resolve their non-space scalars through the bitmap's
[16-bit lookup](bitmap-font-glyph-consumers.md#lookup-and-normalized-output).

### Selected English Main Menu tab captions

MEASURED. The [authenticated standard Keyboard form](../input/player-movement-command-origin.md#selected-configkeyboardwidget-key-labels)
declares `TabItem_Mainmenu` at zero-based index 4, header `@1537` and
`TBI_basis` (decoded line 95). Line 12 declares `configMainmenu_data`,
maker `configkeyMainmenu`, from `common/configkeyMainmenu.sml`. Its 5764-byte
carrier has SHA-256 `75b2bf4063d90db93d914779e72602512a8e6c272b9bdc422ada798c58b0dbbb`.
The basename decode retains 5756 bytes with SHA-256
`74e11b443e80cadab35b9a85c47a0d8c0d3f8c6a19904df4e6491ec5ef932b16`.
`ListBox_Others_2` at line 97 binds the maker's `/root/config` result.
It uses `listitem1`, `SqwtDefaultTemplateSelector`, `LIB_basis`, height 260,
`FontSize=@3610`, horizontal scroll visibility Disabled and local
`IsHitTestVisible=False`. It omits a local vertical visibility override.

MEASURED. The 20 maker rows have `text`, `remark`, `info1` and `info2`,
with an empty remark and no visibility or template override. Each row's
predicates select the two aliases formed by appending `1` and `2` to the
listed stem. The 40 selected records of the shared authenticated
`common/configkeyinfo.sml` each contain only `replace`. The selected records
omit both shared-range attributes. The two stock slots use group 0 when
`KeyTable` retains its constructor value and the predicates resolve.

| Main Menu index | Title row | Info ordinals | Alias stem | English profile-0 sheet rows |
| ---: | ---: | --- | --- | --- |
| 0 | 1444 | 84, 85 | `KeyMainMenu` | 115, 116 |
| 1 | 1456 | 86, 87 | `KeyStatusMenu` | 117, 118 |
| 2 | 1457 | 88, 89 | `KeyEquipMenu` | 119, 120 |
| 3 | 1442 | 92, 93 | `KeyActionMenu` | 121, 122 |
| 4 | 1458 | 90, 91 | `KeyBonusMenu` | 123, 124 |
| 5 | 1459 | 94, 95 | `KeyItemMenu` | 125, 126 |
| 6 | 1461 | 96, 97 | `KeyJournalMenu` | 127, 128 |
| 7 | 1550 | 98, 99 | `KeyAchievementMenu` | 129, 130 |
| 8 | 1549 | 100, 101 | `KeySearchMenu` | 131, 132 |
| 9 | 1512 | 102, 103 | `KeyPartyMenu` | 133, 134 |
| 10 | 1513 | 104, 105 | `KeyCommunicationMenu` | 135, 136 |
| 11 | 1514 | 106, 107 | `KeyLinkshellMenu` | 137, 138 |
| 12 | 1515 | 108, 109 | `KeyRetainerMenu` | 139, 140 |
| 13 | 1441 | 110, 111 | `Key2DMap` | 141, 142 |
| 14 | 1538 | 112, 113 | `KeyQuestLSMenu` | 143, 144 |
| 15 | 1516 | 114, 115 | `KeyTeleportMenu` | 145, 146 |
| 16 | 1517 | 116, 117 | `KeyReturnMenu` | 147, 148 |
| 17 | 1518 | 118, 119 | `KeySupportMenu` | 149, 150 |
| 18 | 1519 | 120, 121 | `KeyConfigMenu` | 151, 152 |
| 19 | 1520 | 122, 123 | `KeyLogoutMenu` | 153, 154 |

The 40 indicated sheet rows have type 0, separate modifier cell `**`,
and parameter flag 0.

INFERRED. The [fresh English profile 0 replay](../input/key-config-substitution.md#fresh-map-replay)
with an empty saved string resolves all 40 slots from column 12. The two
keys of row 0 are Home, code 36, and NumPad Subtract, code 109. The primary
of row 13 is `M`, code 77. These three bindings have no modifier. The other
37 aliases are present-empty. The [formatter](#uppercase-d-prefix-and-native-key-labels)
selects `@90036/D` and `@90109/D` with empty prefixes, the literal `M`,
and the empty body for each key-zero slot.

MEASURED. Both key references are enabled in
[English block 2](#uistr-01-selected-english-backing-strings). Their spans
each contain one complete obfuscated string frame and give four printable
ASCII bytes without an interior NUL or slash.

| Row | Data span | SHA-256 of text bytes excluding NUL |
| ---: | --- | --- |
| 90036 | `[77,85)` | `3a78695388b38b5cceefaf6796b0137877514593543b91af2752d5a17e3d736c` |
| 90109 | `[219,227)` | `f508f3432b57ac30f4ad6d7bb5445c8ff99b4c694c1aa09dbbebcbf4f27ade83` |

English block 0 supplies the titles and header as nonempty printable ASCII.
Header row 1537 spans `[9023,9036)` and gives nine text bytes, SHA-256
`35f9896e9461c34ecced23977e78fc90b58447df64c5d30eeb4dadfd4bf44805`.
Prefix each title body with its little-endian 16-bit byte length, exclude
the terminator and concatenate in authored row order. The 233 framed bytes
have SHA-256 `be554ea3ff9ae77c9d076bf6a391363ad197e5a52b7f2b6dd815a0d54f877dd9`.
With the same framing for the 40 effective caption bodies, primary then
secondary for each row and zero length for empty bodies, the 89 bytes
have SHA-256 `8af8c8eed2dcc4d110e9bd7ade005dc12df30ac7107fc607c076b0072498b29b`.
The [authenticated type-0 bitmap `0x000C0002`](bitmap-font-container.md#retail-resources)
has positive-width, positive-height records for all 36 distinct non-space
title and header scalars and all eight non-space key-caption scalars.

INFERRED. The shared template declares 20-high row backgrounds, or 400
layout units for the full list at that height against the local height of
260. The [constructed viewport and wheel route](#selected-english-targeting-tab-captions)
apply conditionally to the same ordinary holder template and its input parent
chain. Both `configtemplate1` key `TextBlock` leaves set `Focusable=True`,
`IsHitTestVisible=True` and padding `4,2,4,2`. The
[native TextBlock measure](sqwt-textblock-padding.md#textblock-measure-and-draw)
adds these insets after measurement. An empty caption still supplies local
padding. A wheel step requires a visible, enabled and actually arranged
key leaf hit within the active clip, retained route ancestry, a nonzero
unmodified wheel event, admitted LineUpCommand and a clear panel step flag.
The empty rows establish neither a hit on the whole column nor coverage of
any particular pointer position. Native realization, wheel delivery, bar
clicks and drags, focused editing and actual drawing remain unobserved.

Reproduce by authenticating the form, template, maker and shared info
source. Basename-decode the SQWT carriers, resolve both predicates for each
maker row and replay the listed column-12 rows in group 0. Check the
English enable, offset and XOR frame receipts with the
[backing recipe](#uistr-01-selected-english-backing-strings), then walk
the bitmap's [16-bit lookup](bitmap-font-glyph-consumers.md#lookup-and-normalized-output).

### Selected English Other tab captions

MEASURED. The [authenticated standard Keyboard form](../input/player-movement-command-origin.md#selected-configkeyboardwidget-key-labels)
declares `TabItem_Others` at zero-based index 6, header `@1432` and
`TBI_basis` (decoded line 105). Line 14 declares `configOther_data`,
maker `configkeyOther`, from `common/configkeyOther.sml`. Its 8103-byte
carrier has SHA-256 `265fee9d06ed39aed22534f97a01b40b24a803732aecd2e3209d7ec104ae9b92`.
The basename decode retains 8095 bytes with SHA-256
`a77b447162ac9175cec2c9600e23485835fcab3b5079eb60fa7c382d226cad1a`.
`ListBox_Others` at line 107 binds the maker's `/root/config` result.
It uses `listitem1`, `SqwtDefaultTemplateSelector`, `LIB_basis`, height 260,
`FontSize=@3610`, horizontal scroll visibility Disabled and local
`IsHitTestVisible=False`. It omits a local vertical visibility override.

MEASURED. Each of the 26 maker rows has `text`, an empty `remark`, `info1`
and `info2`. The predicates select the aliases formed by appending `1`
and `2` to each listed stem. The 52 selected records of the shared
authenticated `common/configkeyinfo.sml` contain only `replace`. The two
slots therefore use group 0 when `KeyTable` retains its constructor value
and the predicates resolve. The selected records omit both shared-range
attributes. The indicated column-12 sheet rows have type 0 and separate
modifier cell `**`.

| Other index | Title row | Info ordinals | Alias stem | English profile-0 sheet rows |
| ---: | ---: | --- | --- | --- |
| 0 | 1453 | 158, 159 | `KeyActionBarSlotNext` | 171, 172 |
| 1 | 1452 | 160, 161 | `KeyActionBarSlotPrev` | 173, 174 |
| 2 | 1551 | 162, 163 | `KeyConsoleTray` | 185, 186 |
| 3 | 1464 | 138, 139 | `KeyCraftMenu` | 155, 156 |
| 4 | 1463 | 140, 141 | `KeyBazaarMenu` | 157, 158 |
| 5 | 1462 | 142, 143 | `KeyCheckMenu` | 159, 160 |
| 6 | 1460 | 144, 145 | `KeyLootMenu` | 161, 162 |
| 7 | 1439 | 146, 147 | `ChangeActionMode` | 163, 164 |
| 8 | 1443 | 148, 149 | `KeyEmoteList` | 165, 166 |
| 9 | 1491 | 150, 151 | `KeyUseItem` | 167, 168 |
| 10 | 1445 | 152, 153 | `KeyStatusEffect` | 169, 170 |
| 11 | 1546 | 154, 155 | `KeyCallChocobo` | 175, 176 |
| 12 | 1552 | 156, 157 | `KeyCallGoobbue` | 177, 178 |
| 13 | 1547 | 164, 165 | `KeyWidgetLock` | 179, 180 |
| 14 | 1548 | 166, 167 | `KeyPopupHelp` | 181, 182 |
| 15 | 1711 | 168, 169 | `KeyPopupActionHelp` | 183, 184 |
| 16 | 1701 | 170, 171 | `KeyChangeCurrentLinkshell` | 39, 40 |
| 17 | 1702 | 172, 173 | `KeySetCurrentLinkshell1_` | 41, 42 |
| 18 | 1703 | 174, 175 | `KeySetCurrentLinkshell2_` | 43, 44 |
| 19 | 1704 | 176, 177 | `KeySetCurrentLinkshell3_` | 45, 46 |
| 20 | 1705 | 178, 179 | `KeySetCurrentLinkshell4_` | 47, 48 |
| 21 | 1706 | 180, 181 | `KeySetCurrentLinkshell5_` | 49, 50 |
| 22 | 1707 | 182, 183 | `KeySetCurrentLinkshell6_` | 51, 52 |
| 23 | 1708 | 184, 185 | `KeySetCurrentLinkshell7_` | 53, 54 |
| 24 | 1709 | 186, 187 | `KeySetCurrentLinkshell8_` | 55, 56 |
| 25 | 1710 | 188, 189 | `KeyRemoveCurrentLinkshell` | 57, 58 |

INFERRED. The [fresh English profile 0 replay](../input/key-config-substitution.md#fresh-map-replay)
with an empty saved string resolves all 52 slots. The primary aliases of
rows 0 and 1 hold Shift+Down and Shift+Up, with Shift in the alias values.
The primaries of rows 7-10 hold `F`, `N`, `U` and `B` in that order.
The remaining 46 aliases are present-empty. The
[formatter](#uppercase-d-prefix-and-native-key-labels) prefixes reference
rows 90040 and 90038 with the resolved Shift string at row 1498, uses the
literal-character arm for the four unmodified letter keys, and gives the
empty body for each key-zero slot. The
[enabled reference spans](#selected-english-key-label-row) also supply
these two arrow captions and the Shift prefix for the Window tab.

MEASURED. [English block 0](#uistr-01-selected-english-backing-strings)
supplies the header and all 26 titles. Header row 1432 spans `[6973,6982)`
and gives five text bytes excluding NUL, SHA-256
`f97e9da0e3b879f0a9df979ae260a5f7e1371edb127c1862d4f861981166cdc1`.
Prefix each title body with its little-endian 16-bit byte length, exclude
the terminator and concatenate in authored order. The 517 framed bytes
have SHA-256 `0eb23fbfcf64a11074850fb7a341295da84c6e0ad35da955dd3e07ec7847e88d`.
Apply the same framing to the 52 effective captions, primary then secondary
for each row and zero length for empty bodies. The 126 bytes have SHA-256
`48c1511d33d0c20b174aa7d8cb9173485a234d69c5612e60ba77a837cc0b2182`.
The [authenticated type-0 bitmap `0x000C0002`](bitmap-font-container.md#retail-resources)
has positive-width, positive-height records for all 53 distinct non-space
title and header scalars and all 12 non-space key-caption scalars.

INFERRED. The shared template declares 20-high backgrounds, or 520 layout
units for all 26 rows at that height against the local height of 260.
The [clipped wheel route](#selected-english-targeting-tab-captions) applies
if the selected page retains the constructed viewer and the hit reaches an
arranged, visible and enabled `configtemplate1` key leaf inside its clip.
The same padded key leaf can qualify with an empty caption under the
[Main Menu conditions](#selected-english-main-menu-tab-captions). A nonzero
unmodified wheel event still needs an unhandled route, admitted
`LineUpCommand` and clear panel step flag for the 24-unit step. Native row
realization, actual clipping, wheel delivery, bar input and key edits remain
unobserved.

Reproduce by authenticating and basename-decoding the form, template and
two SML carriers. Resolve each pair of predicates in authored order and
replay the cited column-12 rows in group 0. Check the enabled rows,
cumulative offsets, XOR string frames and glyph records with the
[English backing recipe](#uistr-01-selected-english-backing-strings) and
the bitmap's [16-bit lookup](bitmap-font-glyph-consumers.md#lookup-and-normalized-output).

### Selected English Fixed Keys tab captions

MEASURED. The standard `widget/ConfigKeyboardWidget.form` is 12617 bytes,
SHA-256 `bd003d64d8c135063bfc19e01986f8bdb82328bf8590ff46c1c15eda1fb660b5`.
Its matching `widget/ConfigKeyboardWidget.tpl` is 8557 bytes, SHA-256
`5d5fcca1c4df415c4efbfbe25d84548d055384d267c5827179a40980ce123bc9`.
The basename decodes retain 12609 and 8549 bytes, respectively. The form
declares `TabItem_Fixation` at zero-based index 7, header `@1401` and
`TBI_basis` (decoded line 110). Its `ListBox_Fixation` at line 112 uses
`LIB_basis`, height 260, `FontSize=@3610`, horizontal scroll visibility
Disabled and local `IsHitTestVisible=False`. The ListBox omits `ItemsSource`
and `ItemTemplate`.

MEASURED. Form lines 113-117 supply five authored `ListBoxItem` children.
Each declares `ContentTemplate` for the static resource `listitem2` and
two local string references. The selected template occupies lines 63-114.
Three `TBL_null` TextBlocks bind OneWay from their `TemplatedParent` to
`StringData.Value0`, `StringData.Value1` and `StringData.Value2` at lines
94, 101 and 109. The second and third leaves declare `Focusable=False`.
The authored items leave `Value2` and `Value3` unset. This template uses
neither a `KeyConfigControl` nor a profile-specific key alias.

MEASURED. The following order comes from the authored children. Each
reference is enabled in [English block 0](#uistr-01-selected-english-backing-strings).
Each data span in `0x0B4502B5` contains one complete obfuscated string
frame. Lengths count decoded text bytes and exclude the terminating NUL.

| Fixed Keys index | `StringData.Value0` row | Title span | Title bytes | `StringData.Value1` row | Value span | Value bytes |
| ---: | ---: | --- | ---: | ---: | --- | ---: |
| 0 | 1408 | `[6622,6642)` | 16 | 1411 | `[6685,6692)` | 3 |
| 1 | 1409 | `[6642,6664)` | 18 | 1412 | `[6692,6706)` | 10 |
| 2 | 1410 | `[6664,6685)` | 17 | 1413 | `[6706,6719)` | 9 |
| 3 | 1553 | `[9354,9373)` | 15 | 1554 | `[9373,9399)` | 22 |
| 4 | 1555 | `[9399,9426)` | 23 | 1556 | `[9426,9436)` | 6 |

Header row 1401 spans `[6523,6537)` and gives ten text bytes with SHA-256
`422489eadf742624c4f22114b73fabf16cb3315d65af82559b4b5051e73e05ff`.
Prefix each title and value body with its little-endian 16-bit byte
length, exclude the terminator and concatenate title then value for each
item in authored order. The 159 framed bytes have SHA-256
`93a446b3bef7b565106f02bd013c40d219a71dc983befbebdc097f8a2a4804eb`.
The [authenticated type-0 bitmap `0x000C0002`](bitmap-font-container.md#retail-resources)
has positive-width, positive-height records for all 27 distinct non-space
title and header scalars and all 19 non-space value scalars.

STATIC. The [qualified StringData registrations](sqwt-qualified-property-lookup.md#finite-context-constructor-registrations)
identify the four property descriptors independently of the markup. The
[TemplatedParent parser arm](sqwt-binding-source-arms.md#pre-parser-arms)
calls the receiver's virtual `+0x24` slot at `0x00911C19..0x00911C28`.
The [named DataTemplate application](sqwt-qualified-property-lookup.md#actionmenu-macro-contenttemplate-literals)
supplies the current owner to resource lookup at `0x0099AFDE..0x0099B04A`.
The [ListBoxItem ContentControl chain](sqwt-listbox-constructed-parts.md#emote-list-row-press-and-the-next-vertical-key)
uses constructor call `0x0099E16A` and hook `0x0107B0C0 -> 0x00934A50`.
A changed, admitted ContentTemplate with a nonnull root can request
that root as Content at `0x009359E4..0x009359FF`, followed by the ordinary
presenter callback at `0x00935AEF -> 0x009349B0`. These are generic joins.
The selected `listitem2` resource, its attachment on the five authored
items and successful effective caption reads remain conditions.

INFERRED. With those current rows retained, the declared 20-high backgrounds
give a 100-unit row extent at that height against the local height of 260.
That simple extent fits before any scroll. The
[constructed viewer](sqwt-listbox-constructed-parts.md#constructed-item-viewport)
applies the actual clip separately. The arranged extent, effective viewport
and live drawing remain unobserved.

MEASURED. `listitem2` declares its help separately at template lines 65-82.
`MouseEnter` and `GotAnchor` request `KeyConfig.Message2`. Its setter reads
`StringData.Value3` on the templated owner and targets `TextBlock_HelpText`.
`MouseLeave` and `LostAnchor` request `KeyConfig.MessageClear`, whose setter
supplies no `Text` value. The template's direct `Focusable=False` setter is
at line 84. This source establishes the declared help and focus operands.
Native event delivery, actual focus, later `Value3` writes and the effective
help text remain unobserved.

Reproduce by authenticating and basename-decoding the two carriers, checking
the five local reference pairs against the selected template, and verifying
the enabled rows, cumulative offsets, XOR frames and bitmap records with the
[English backing recipe](#uistr-01-selected-english-backing-strings) and
the bitmap's [16-bit lookup](bitmap-font-glyph-consumers.md#lookup-and-normalized-output).
