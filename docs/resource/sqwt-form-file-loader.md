# Sqwt UI file loading

[Documentation index](../README.md) |
[Path resolution](sqwt-form-locale-resolution.md) |
[Markup parser](component-xml-parser.md)

Every Sqwt document file (`.form`, `.tpl`, `.style`, `.skin`, `.sml`, `.xml`)
goes through one raw reader, `0x00910190`. It joins the UI root, reads the whole
file, and removes the SQEX container when the first four bytes say so. What
differs per kind is the caller: who adds a language token, who caches the
result, and what a missing file leaves behind. One other form route exists, the
[XAML loader](async-work-module.md#xaml-parse-tasks), and it has no static
construction site.

- Only the asynchronous form opener and the two SparkleControl readers add a
  language token. Dictionary, style, skin and SML sources never do.
- A form is read, decoded and parsed again on every load. Dictionaries, styles,
  skins and SPK packages are shared through reference-counted maps keyed by the
  exact path string.
- The container key is the file name as requested, byte for byte. A request
  that differs only in case opens on Windows and decodes to garbage.
- No reader here reports a parse error, and a missing file is silent. A missing
  skin is the one case that appears to read through a null pointer.
- No code adds an `sd` token, and no code names a `.css` file.

This is static work. Nothing was observed in a running client.

## Input and method

The input is FINAL FANTASY XIV 1.23b `ffxivgame.exe`, build `2012.09.19.0001`,
15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs. Instructions were read with Python Capstone
over the pinned file. Class names come from its RTTI.

| Label | Meaning |
| --- | --- |
| STATIC | Read from instructions, tables, strings or RTTI |
| MEASURED | Counted over the files of one installed `client/sqwt` tree |
| INFERRED | Bounded consequence of the above |

These pages own adjoining facts that are only linked here.

- [Path resolution](sqwt-form-locale-resolution.md): form name to path,
  directory modes, the language token, the UI root and the opener order.
- [Markup parser](component-xml-parser.md): the XML dialect, its errors and the
  tree a failed parse leaves.
- [Reader selection](sqwt-markup-factors.md#reader-selection): the `0x70DD`
  binary markup test.
- [Skin textures](sqwt-skin-texture-filename.md): the CellSkins suffix rule.

## Which reader serves which file

STATIC, except the file kinds with no reader, which are INFERRED from absent
strings and callers.

| File | Entry | Language token | Sharing |
| --- | --- | --- | --- |
| `.form` from a script or a C++ owner | Opener `0x0096BA70`, worker `0x0096A7A0` | yes, then plain | none |
| `.form`, synchronous load | `0x0096B8C0` | no | none |
| `.form` of the fixed in-game widgets | `0x009104A0` called directly | no | one parsed document per widget in a global |
| `.tpl` and any other dictionary `Source` | `0x00983BE0`, `0x00983290` | no | shared dictionary map |
| `<name>.win32.xbin` | `0x00985FA0`, then `0x00983BE0` | no | shared dictionary map |
| `.sml`, `.xml` data maker `Source` | `0x009836A2` | no | none, private to the owner |
| `.style` | `0x0099F8E0`, `0x0099F560` | no | style map |
| `.skin` | `0x009AACF0`, `0x009AABC0` | no | skin map |
| `.spk` | `0x009A2270`, `0x009A1DB0` | yes, then as written | per-thread SPK map |
| `.gtex` of a SparkleControl | `0x008E2F40` | yes, then `.win32.gtex` | texture manager |
| `.sd.form`, `.sd.tpl` | no path builder | | |
| `.css` | none found | | |

The callers of `0x0096B8C0` are `0x00534381`, `0x00552941`
(`\system\ime\CandidateList.form`), `0x006A6298`
(`\system\common\Staffroll.form`), `0x006A6399`
(`\system\common\StaffrollBase.form`) and `0x0092629A`. The fixed in-game
widgets are listed with their
[parser callsites](component-xml-parser.md#callers). Four more forms are read
once as raw bytes at `0x00564BF8`, `0x00564C0F`, `0x00564C26` and `0x00564C3D`:
`TargetCursor`, `TargetCursorNameplate`, `LockonImage` and
`LockonImageNameplate` below `\system\ingame`.

## Path join

STATIC. `0x0090F960(out, path)` turns a UI path into a disk path.

| Path | Alternate root `0x01356A30` | Result |
| --- | --- | --- |
| first character `\` or `/` | not tested | install root `0x0132CB98` + UI root `0x01356AE0` + path |
| any other | empty | absolute UI root `0x01356A88` + `\` + path |
| any other | nonempty | alternate root + `\` + path |

The first-character test is at `0x0090F9DE..0x0090F9F8`, the other arms at
`0x0090F9FE..0x0090FAE4`. Startup sets the absolute root to the install root
plus the same UI root (`0x004B31FA..0x004B32D8`, stored by `0x0090F840`), so the
first two rows name the same file. The only writer found for the alternate root
is `0x0090F890`, which has no static caller, so the third row is not reached by
any traced path.

The join changes neither separators nor case. `0x00452D50` changes separators
over a whole string:

| Call | Effect |
| --- | --- |
| `0x00452D50(s, 0x5C)` | every `/` becomes `\` (`0x00452E60..0x00452E6D`) |
| `0x00452D50(s, 0x2F)` | every `\` becomes `/` (`0x00452E7A`, loop `0x00452FA0`) |
| `0x00452D50(s, other)` | unchanged |

`0x00452F90` passes `0x5C`. It is called for the two UI roots (`0x0090F857`,
`0x0090F887`) and by the form opener (`0x0096BAE2`). The `0x2F` arm has three
direct callsites, `0x0057AA6C`, `0x00904B24` and `0x0090C6F2`. None of them is
in a routine described on this page.

The existence test `0x0090FBC0` is the join followed by `0x004531C0`, which
accepts any name whose attributes are readable and not a directory.

## Raw reader

STATIC. `0x00910190` is a method of a small reader object (table `0x010681BC`,
constructor `0x0090FF90`). `0x009104A0` is a jump to it. The object holds a byte
vector at `+0x04` and the payload size at `+0x14`.

1. Set the size to 0 (`0x009101E8`).
2. Test the path with `0x0090FBC0`. When the test fails, return null.
3. Join the path and open it in mode `rb` through `0x00453C00` with retry
   count 0 (`0x00910230`). When the open fails, return null.
4. Take the size from a seek to the end, resize the vector and read the whole
   file (`0x0091029A`). The number of bytes read is not compared with the size.
5. Decode the container with `0x0090FD10` (`0x009102BC`), store the returned
   size at `+0x14`, and return the start of the vector.

A caller sees a missing file as a null pointer and size 0. The vector itself
then holds one zero byte (`0x009101DA..0x009101E2`). An empty file is not a
handled case. The vector stays empty and the reader reaches the C runtime
invalid-argument call at `0x0091028C`.

## Container decode

STATIC. `0x0090FD10(path, vector)` decides by content, not by suffix.

| Offset | Size | Content |
| ---: | ---: | --- |
| `+0x00` | 4 | `SQEX` (compared at `0x0090FD7D` with `0x010681C0`) |
| `+0x04` | 4 | not read. Zero in every installed file (MEASURED) |
| `+0x08` | rest | enciphered payload |

1. When the first four bytes are not `SQEX`, leave the data unchanged and
   return its full size (`0x0090FD89`).
2. The key is the text after the last `\` or `/` of the joined path
   (`0x0090FDD0..0x0090FE2C`), or the whole path when it has no separator. It
   keeps its case and its full suffix, including a language token.
   `Name.en.form` is keyed `Name.en.form`, not `Name.form`.
3. The key length is the character count of the name (`0x0090FE5E`), without a
   terminator. For ASCII names this is the byte count.
4. Build a Blowfish context on the stack with `0x0045ABF0`. The initial tables
   are the standard ones, at `0x01267278` (P) and `0x012672C0` (S). Key bytes are
   sign-extended, which matters only for bytes of `0x80` and more.
5. Decipher the bytes from `+0x08` with `0x0045ABB0`. Blocks are 8 bytes, each
   half is a little-endian dword, and no value is chained between blocks. The
   last `(size - 8) mod 8` bytes are stored in the clear and copied as is.
6. Replace the vector with the result and return `size - 8`.

A container needs at least one byte of payload. With a size of exactly 8 the
routine reaches the invalid-argument call at `0x0090FEC1`.

There is no checksum and no version test, so a wrong key gives garbage without
an error. The block routine and its outer loop are described with the
[lobby cipher](../net/lobby-crypt-engine.md#cipher-outer-loops).

MEASURED. The rule was applied to the installed tree with an independent
Blowfish implementation. All 1155 SQEX files decode to UTF-8 text that starts
with `<`: 620 `.form`, 482 `.tpl`, 20 `.style`, 20 `.skin`, 12 `.sml` and one
`.xml`. None starts with the binary word `0x70DD`. The 160 `.spk` files start
with `SPKL`, the 207 `.gtex` files with `GTEX`, and the two `.css` files are
plain text. None of those three kinds is a container.

## Asynchronous form load

The candidate order is the [opener's](sqwt-form-locale-resolution.md#the-opener).
Thread hand-off and context merge are on the
[TimerLabel page](sqwt-timer-label.md#ordinary-asynchronous-form-completion).
This section gives the file side. STATIC.

1. The opener keeps the chosen path at reader `+0xEC` and queues the reader
   with `0x0096B4B0`. With the shared loader `0x0135B290` present the reader
   joins its queue. Without it the reader gets a thread of its own.
2. The worker loop `0x0096AA10` handles queued readers one at a time.
3. Worker `0x0096A7A0` returns at once when the shutdown byte `0x01356E14` is 1.
4. It opens the [resource scopes](#resource-scopes) with `0x00933770`.
5. It reads the path with the raw reader (`0x0096A7FF`) and keeps the pointer
   at `+0x140` and the size at `+0x144`. With a null pointer it skips to step 7.
6. It tests for binary markup with `0x00981050`. A match goes to the binary
   reader at `0x0096A871`, anything else to the XML arm `0x0096A580`.
7. It closes the scopes with `0x00933780`.

The parser result is ignored, so a malformed form is built from the part of the
tree that exists. The completion `0x0096AC90` does not test whether anything was
parsed. It returns early only for the shutdown byte or a request without a load
object (`0x0096AC96..0x0096ACA6`).

There is no form cache. Two requests for one form read and parse it twice.

| Failure | Result |
| --- | --- |
| No candidate file, Lua request `0x005377C0` | After the third directory the reader is deleted (`0x005378FE..0x0053790B`), its map record is erased by `0x0053EE00`, and the request returns `-1` |
| No candidate file, C++ owner `0x006A52D0` | The opener result is not used (`0x006A533E`). Nothing is queued and no completion follows |
| File removed between test and read | Null data, no markup built, completion still runs |

## Shared dictionaries

STATIC. `0x009464D0` reads the `Source` attribute. For a nonempty value it
builds `\` + value (`0x0094656C..0x0094657B`). When the alternate root is
nonempty it uses the bare value instead (`0x00946580..0x0094658E`).
`0x00983BE0` then creates a `Sqwt::ResourceDictionary` and calls `0x00983290`
with that path.

The cache is the singleton
`Sqwt::SharedItemContainer<Sqwt::ResourceDictionary, Sqwt::DependencyObject>`
at `0x0135E988`.

1. Take the container lock (`0x009832CD`).
2. Look up the path. The compare `0x00446EF0` is bytewise, so `/` against `\`
   or a change of case makes a separate entry.
3. On a hit, raise the count and use the stored document
   (`0x0098332B..0x0098334A`). No file is touched.
4. On a miss, insert an empty entry first, then read the file (`0x009834FC`).
5. With payload size 0 skip the parse (`0x00983501..0x00983506`). Otherwise use
   the binary reader for `0x70DD` and set entry byte `+0x10A`, or parse as XML
   (`0x00983573`).
6. Release the lock (`0x009835B2`).

Consequences:

- The lock covers the read and the parse, so two threads cannot load
  dictionaries at the same time, and one file is read once.
- A missing or malformed file is shared too. Its empty or partial entry answers
  every later request while any user holds it. What an element does without its
  dictionary is described under
  [missing dictionary and template key][missing-dictionary].
- Release `0x00982F90` lowers the count. At zero it erases the entry, and the
  next request reads the file again.

The binary element route `0x00985FA0` builds `/` + name + `.win32.xbin`
(`0x01077168`, `0x0107715C`) and uses the same cache. The installed tree holds
no `.xbin` file (MEASURED).

A dictionary whose flag `+0x64` bit `0x20` is clear reads its `Source` as a
private document instead. That is the
[external SML route](sqwt-xpath-data-sources.md#external-sml-documents), with no
cache.

[missing-dictionary]: ../script/examine-equipment.md#missing-dictionary-and-template-key

## Styles and skins

STATIC. The two maps have the same shape.

| | Style | Skin |
| --- | --- | --- |
| Get | `0x0099F8E0` | `0x009AACF0` |
| Map, lock | `0x01361218`, `0x012E7AFC` | `0x01361748`, `0x012E7E74` |
| Object size, count offset | `0x68`, `+0x64` | `0x84`, `+0x70` |
| Load | `0x0099F560` | `0x009AABC0` |
| Release | `0x0099F690` | `0x009A9600` |

The key is the path exactly as given. No separator is added, so a relative path
uses the second row of the [join table](#path-join). A style entry is stored
even when its file is missing (`0x0099F971..0x0099F9DC`).

A style file is parsed, the first element named `StyleResources` among the
document's children is found, its `Source` names the skin, and that skin is
loaded into style `+0x60` (`0x0099F5E8..0x0099F62E`). A null pointer or size 0
leaves an empty style with no skin (`0x0099F5B6..0x0099F5C0`).

The skin loader has no such test. It parses the null span, which gives a
document without children, and passes it to `0x009AA8D0`. That routine passes a
null first child to `0x009A76B0` (`0x009AA96A`), which copies the string at node
`+0x14` without a null test (`0x009A76E1..0x009A76E9`). INFERRED: a missing
`.skin` file faults on a read near address 0. The same read follows for a skin
or style with no matching element, because the sibling walks at `0x009A7710`
and `0x0099E3E0` do not test for the end of the list.

### Resource scopes

`0x00933770` opens and `0x00933780` closes one scope for styles, skins and SPK
packages. The pair brackets every asynchronous form load (`0x0096A7D3`,
`0x0096A8BA`). The other callsites are `0x004DC357` and `0x004EA158` for the
open, `0x004DBB61` and `0x004EA34B` for the close. The synchronous load
`0x0096B8C0` does not open a scope itself.

- The style and skin maps are process-wide. Each has a scope counter
  (`0x0136121C`, `0x0136174C`) and the map is freed when it returns to 0.
- The SPK map belongs to the calling thread (TLS index `0x01363F38`). Each scope
  end frees it, whatever the counts are.

## SPK packages

STATIC. `0x009A2270(path)` returns a pointer to the package bytes. It looks the
exact path up in the SPK map of the thread. A miss runs `0x009A1DB0` and stores
the result, including a null result for a missing file. Its callers are the
SparkleControl size read `0x0098FEFE`, the Image size read `0x009BFB2E` and the
renderer `0x008E2FEB`.

`0x009A1DB0` chooses the file:

1. `ext` is the text from the last `.`, for example `.spk`.
2. `stem` is the text before the first `.` of the path, plus the
   [language token](sqwt-form-locale-resolution.md#the-language-token)
   (`0x009A1F68`). `common/Name.le.spk` gives `common/Name.en`.
3. Join the stem and search the directory with `0x00D38E50` for
   `stem.*ext`, here `Name.en.*.spk` (`0x009A1FE1`).
4. When a file is found, use its name. Otherwise use the path exactly as
   written (`0x009A2012`). There is no search for other languages.
5. Read the file with `0x00910360` and copy the bytes to a block that the map
   record owns.

`0x00910360` can swap `.le.` for `.be.`. The swap depends on a byte order probe
at `0x012DFB10` and is never taken on this little-endian build.

MEASURED. Of 122 installed SparkleControl sources, 35 name a plain `.le.spk`
that does not exist and has `ja`, `en`, `de` and `fr` variants only. A loader
without step 2 cannot open them, and a client with the `chs` or `cht` token
finds no package for them.

### Directory search

STATIC. Both callers on this page pass flag 1 to `0x00D38E50`, which forces the
directory enumeration. The search skips directories and names containing `.etc.`
(`0x011107F8`), tags the rest with `0x0044C240` and keeps the best with
`0x0044ADA0`.

Each tag found in the name sets bits:

| Tag | Bits |
| --- | ---: |
| `.le.` | `0x06` |
| `.win32.` | `0x02` |
| `.win16.` | `0x04` |
| `.be.`, `.ps3.` | `0x20` |

`0x0044BFC0` gives the name a level. It is `0xFF` for a name with `.d.`.
Otherwise it comes from the first numeric part that is neither the first nor the
last part of the dotted name: 0 for a number below 10, else the number minus 9.
Without such a part it is 1. A name of three parts or fewer is always level 1.

The score is the first row that applies:

| Condition | Score |
| --- | ---: |
| level `0xFF`, or level above the byte `0x01266B65` | -100 |
| tag bits meet the platform mask `0x0132CB84` | 6 |
| tag bit `0x02` set | 3 |
| no tag bits | 0 |
| any other tag bits | -100 |

A name that holds the nonempty string at `0x0132CDA8` gains 9. A negative score
is rejected. The highest score wins, then the higher level, then the shorter
name. A full tie keeps the name found first (`0x0044AEA5..0x0044AEE7`).

`0x0044B690` stores the three settings at startup. Its one caller,
`0x004B3141`, takes the level from config group 2, key `0x12`, the mask from
group 3, key 0, and the string from group 2, key `0x1E`
(`0x004B3117..0x004B3141`). The level is stored as 0 below 10 and as the value
minus 9 otherwise. In the image the level byte is `0xFF`. With mask 0, `.le.`
and `.win32.` names beat an untagged one, and names tagged only `.be.`, `.ps3.`
or `.win16.` are rejected. The installed tree has one candidate per language and
kind, so the scoring does not choose between names there (MEASURED).

## SparkleControl texture

STATIC. `0x008E2F40(renderer, source)` loads the package first and the texture
second. Both start from the same `Source` value.

1. Release the old interned path and intern the new one (`0x007FA1F0`). An empty
   path ends the load. The value tested at `+0x14` is the string length.
2. Load the package with `0x009A2270` (`0x008E2FEB`). A null package ends the
   load, and no texture is requested.
3. Take the text before the first `.` of the source, qualify it with the UI root
   (`0x00933B80`) and append the language token (`0x008E310A`).
4. Search for `stem.token.*.gtex` with `0x00D39290` (`0x008E3179`).
5. When found, request that file. Otherwise request `stem.win32.gtex` without a
   token (`0x008E31A7..0x008E31E5`).
6. Request the texture through `0x00CA2590` (`0x008E323B`). The fallback name is
   not tested for existence first.

Package and texture fall back separately, so a localized package can pair with a
plain texture. The rest of the renderer is on the
[SparkleControl page](sparklecontrol-source-sequence.md).

## SD files

STATIC. The executable holds no string with `.sd.`. None of the readers above
adds such a token, and the directory search serves only `.spk` and `.gtex`. SD is
therefore not a fallback of any kind: no reader tries `.sd` before or after the
plain name.

MEASURED. The SD files form a closed set through their literal `Source` values.
Of 279 dictionary sources in `.sd` files, 277 name a `.sd.tpl` file and two name
a plain one (`common/WINBasisLight.tpl` in `LinkshellListSubWidget.sd.form`,
`common/Desktop.tpl` in `Desktop.sd.form`). None of the 582 dictionary sources
in other files names an SD file. An SD form that was opened would bring its SD
templates with it.

INFERRED. The opening request is what is missing. A script name such as
`Name.sd` would reach `Name.sd.form`, because the
[directory modes](sqwt-form-locale-resolution.md#directory-modes) keep inner
dots. The language test on that path would try `Name.sd.en.form`, while the
installed order is `Name.en.sd.form`.

## Rules for a loader

1. Join relative and rooted paths to the same UI root. Look names up without
   regard to case, but take the container key from the name as requested.
2. Test the content for `SQEX`. Do not decide by suffix.
3. Add the language token for `.form` requests that go through the opener, for
   `.spk` and for the SparkleControl `.gtex`. Never add it to a dictionary,
   style, skin or SML source. Localized forms name localized templates in full
   (MEASURED).
4. Fall back from the token to the name as written, once. For a SparkleControl
   texture fall back to `stem.win32.gtex`.
5. Treat a missing dictionary as an empty one and go on. Two dictionary sources
   in the installed tree have no file: `debug/DebugDispWidget.tpl` and
   `common_c/WINBasisWithTitle_noGrayout.tpl` (MEASURED).
6. Keep the partial tree of a malformed file.
7. Share dictionaries, styles and skins by path. Do not share forms.

MEASURED. Five style names in the installed markup also have no file:
`debug/ProtoUI.style`, `system/common/default2.style` and, below
`system/bootup`, `windows.style`, `LoginPhase.style` and `PatchPhase.style`.
Every other dictionary, style, skin and SML reference matches its file name in
exact case, relative to `client/sqwt` or, for the files below `boot`, to
`client/sqwt/boot`.

## Open

- The missing `.skin` fault follows from instructions. It was not run.
- Who would open an `.sd.form` file was not found. Script-supplied form names
  were not checked for an `sd` part.
- No reader of the two `.css` files was found. Another executable may own them.
- The setter of the alternate root, `0x0090F890`, has no direct caller and its
  address is stored nowhere in the file. A call through an address computed at
  run time cannot be excluded.
- The config values behind the three search settings were not traced. Other
  callers of the search were not read.
- A container of 4 to 7 bytes asks for a negative payload size. The resulting
  vector error was not followed.
- Allocation failure and a file that shrinks during the read were not traced.
- The `/Data.win32.tbin` read at `0x009C4BA6` belongs to the
  [binary factor registration](sqwt-markup-factors.md#binary-factor-registration)
  `0x009C4B40`, which has no direct caller or stored address either. The
  installed tree has no such file.
