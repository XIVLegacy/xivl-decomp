# Font backend selection

The client has two text backends behind one interface. `BitmapFont` draws from
the packaged font containers. `OsFont` draws glyphs that Windows GDI rasterizes
into runtime atlas pages. One byte in the font module picks the backend for
every font the module creates. The byte is set once, when the module is
constructed, and is 1 exactly when the configured system font face is a
nonempty string. The static joins below make `OsFont` reachable in the retail
client through the Windows system font option of the config utility. The option
is off by default, so the default backend is `BitmapFont`.

FontSize never selects an asset in either backend. It is the numerator of a
scale ratio whose denominator is a property of the source: the container's FSIZ
value or the GDI font height. FontType selects a container in the bitmap
backend and is ignored by `OsFont`.

## Input and method

| Item | Identity |
|---|---|
| Executable | `ffxivgame.exe`, retail 1.23b, `2012.09.19.0001` |
| Size | `15996808` bytes |
| SHA-256 | `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9` |
| Image base | VA `0x00400000` |
| Instruments | Capstone x86 32-bit disassembly and PE32 section reads. Class names and vtables are from `config/ffxivgame.rtti.json` and `config/ffxivgame.vtable_slots.jsonl` |
| Install inputs | The seven font containers and 1154 `client/sqwt` documents of an install whose `game.ver` is `2012.09.19.0001`, decoded with `xivl-tools:docs/cli.md`, `extract-resource` |

All addresses are VA. This is static analysis. Nothing was observed in a running
client. `M` is the font module, `O` a complete OsFont, `A` the GDI atlas object
at `M+0x18` and `R` the FontSize value that reaches a font constructor.
Placeholder names do not recover source names. Statements marked INFERRED join
static facts without a trace of the whole path.

## Classes

| Class | Vtable | Object offset | Slots | Role |
|---|---|---:|---:|---|
| `Component::Font::FontModule` | `0x01108AEC` | 0 | 8 | Cache, creation, preload |
| `Application::Misc::RaptureFontModule` | `0x00F8CBD0` | 0 | 8 | The derived module that the client constructs |
| `Component::Font::BitmapFont` | `0x0110C194` | 0 | 19 | Metrics |
| `Component::Font::OsFont` | `0x0110C434` | 0 | 19 | Metrics |
| `Component::Font::OsFont` | `0x0110C408` | 4 | 9 | Draw interface |
| `Component::Font::OsFont` | `0x0110C400` | 8 | 1 | Reference count |
| `Component::Font::OsFont` | `0x0110C35C` | `0x10` | 40 | Embedded text processor |

The OsFont constructor `0x00CAE4C0` installs all four OsFont tables
(`0x00CAE4E6..0x00CAE4FA`). So `0x0110C434` and `0x0110C35C` belong to one
object and are not two variants. An image scan finds one direct call to the
constructor, `0x00C971A9` in the module's create function.

`0x004B2B80` constructs the RaptureFontModule through the base constructor
`0x00C97560`. It has one direct caller, `0x004B3509` in the client initializer.

## The selector

The initializer passes nine arguments to the module. None of them is a language.

| Argument | Source | Retained as |
|---:|---|---|
| 1 | The initializer's own first argument | `M+0x58`, and the window handle source of `A` |
| 2 | ResourceModule | `M+8` |
| 3 | Boot mode byte, from `gamemode` 4, 5 or 6 | Selects the source table |
| 4 | 1 when the system font face is nonempty | `M+4`, the backend byte |
| 5 | SystemConfig group 9 key 4, `system_font_size` | GDI height index |
| 6 | SystemConfig group 9 key 5, `system_font_bold` | GDI weight index |
| 7 | SystemConfig group 9 key 6, `system_font_scale`, divided by 100.0 | GDI glyph scale, `A+8` |
| 8 | SystemConfig group 9 key 3, `system_font_face` | GDI face name |
| 9 | 1 when group 9 key 7, `system_font_antialias`, is nonzero | GDI antialias byte, `A+0x41` |

The configuration reads are at `0x004B3422..0x004B34B4` and the argument pushes
at `0x004B34DB..0x004B3504`. The division constant is at `0x00F55AD0`. The key
names come from `xivl-client-structs:manifests/user_config_store.json`,
`systemConfig`. The
[configuration inputs](bitmap-font-source-request.md#application-configuration-inputs)
own the boot test and the string reads.

Argument 4 is a character count test. `0x00445E50` counts the UTF-8 characters
of the face string, and a nonzero count sets the byte
(`0x004B34EC..0x004B34FA`). The base constructor stores it at `M+4`
(`0x00C9759B`). The rules are:

1. `M+4` zero: every create call builds a BitmapFont.
2. `M+4` nonzero: every create call builds an OsFont.
3. The size index, weight index, scale and antialias values do not take part in
   the choice. Neither do FontType, FontSize, the language or the text.
4. There is no fallback from one backend to the other. If the allocation of
   either font object fails, the create function writes through the null result
   (`0x00C971C2`, `0x00C972A8`).

The constructor builds `A` only when `M+4` is nonzero
(`0x00C97632..0x00C97682`).

## Reachability of OsFont

The game's own `config.sys` reader feeds the selector. The
[direct startup joins](../input/system-configuration-consumers.md#direct-startup-joins)
own the field offsets.

| `config.sys` state | Face written to group 9 key 3 | Backend |
|---|---|---|
| `+0x54` is 0 | Empty string (`0x00403255..0x0040326D`) | BitmapFont |
| `+0x54` nonzero, `+0x60` nonempty | The face name (`0x004031F5..0x0040321F`) | OsFont |
| `+0x54` nonzero, `+0x60` empty | Empty string | BitmapFont |
| File absent | Reader default `+0x54` is 0, so empty | BitmapFont |

The utility writes `+0x54` from its checkbox "Use Windows system font". Its
quality, thickness and face controls write `+0x58`, `+0x5C` and `+0x60`
([config utility settings](../input/config-utility-settings.md)). With the
checkbox set, the reader copies `+0x58` and `+0x5C` to keys 4 and 5
(`0x00403238..0x00403296`). INFERRED: `OsFont` is therefore a shipped user
option and not dead code. No `config.sys` field is documented for keys 6 and 7,
so those keep their registered defaults, scale 100 and antialias 1, unless
another writer exists.

## Module slots

| Slot | RaptureFontModule | Behavior |
|---:|---|---|
| 0 | `0x004B2C30` | Destructor |
| 1 | `0x004B2C90` | Get a font. Returns the metrics interface |
| 2 | `0x004B2CB0` | Get a font. Returns the same object plus 4, the draw interface, or zero |
| 3 | `0x00C96FA0` | Store a value at `M+0xC` and at `+0x68` of every cached font |
| 4 | `0x00C96E90` | Delete the texture objects of every FontData and, with `M+4` set, free the GDI atlas pages and set `A+0x40`, which makes the page allocator do nothing |
| 5 | `0x00C96D80` | Exchange counter `0x013764EC` with 0 and return whether it was nonzero |
| 6 | `0x004B5470` | Preload every source table entry except index 3 |
| 7 | `0x00C96D50` | No effect in either backend. The OsFont target `0x00CA9050` is a plain return |

Slots 1 and 2 take FontSize first and FontType second. The Rapture versions
change FontType 3 to 0 and then enter the base versions `0x00C97390` and
`0x00C973C0`. Base slot 6, `0x00C96ED0`, preloads every entry. Rapture skips
index 3 because that table entry is 0 (`0x004B5480..0x004B5483`). The preload
does not test `M+4`, so a preload call creates the FontData entries in either
backend. The module update then requests their containers.

### Lookup and create

Lookup `0x00C96F00` takes a shared lock at `M+0x30` and searches the map at
`M+0x24`. A hit increments the font's count at `+0xC` and returns the object.
Create `0x00C97150` runs after a miss.

| Backend | Cache key | Object bytes | Constructor inputs |
|---|---|---:|---|
| BitmapFont | FontType shifted left 16, plus FontSize | `0x22C` | FontData for FontType, `R` |
| OsFont | FontSize only | `0x228` | `A`, `R` |

The keys are formed at `0x00C96F16..0x00C96F2D` for lookup and at
`0x00C971CE..0x00C971E1` and `0x00C972B4..0x00C972C7` for create. In the OsFont
arm the FontType argument is never read. All FontType values therefore share one
OsFont per size.

Create searches the map again under an exclusive lock. If another caller
inserted the key first, the new object is destroyed and the existing one is
counted and returned (`0x00C97301..0x00C97329`).

The module update `0x00C97030` has one direct caller, `0x004B3CC4`. Each call
removes at most one cached font whose count is 0. It then issues the resource
request for each FontData entry and deletes entries whose count is 0.

### Scene cache

Draw commands use a second cache in front of module slot 2,
`Application::Scene::Actor::Window::WindowActorFontManager`, vtable
`0x0105E06C`. Its get function `0x008D0160` keys on FontSize and FontType
together. A new entry starts with a 64-bit counter of 10 and each hit sets the
counter to 30 (`0x008D01C8`, `0x008D021E`). The pass function `0x008D00B0`
decrements every counter. When a counter reaches zero, the pass releases the
font through draw slot 8 and erases the entry (`0x008D00F3..0x008D0130`). The
[text dispatch finding](bitmap-font-edge-text-dispatch.md#td-03-scene-manager-and-conditional-bitmap-selection)
owns the route into this cache.

## Bitmap backend: FontType to container

Resolver `0x00C96D90` indexes the source table with the FontType value.

| FontType | Normal table `0x00F8D61C`, 5 entries | Boot table `0x00F8D630`, 1 entry | FSIZ |
|---:|---|---|---:|
| 0 | `0x000C0002` | `0x27950001` | 36 |
| 1 | `0x000C0003` | outside the table | 36 |
| 2 | `0x000C0000` | outside the table | 36 |
| 3 | read as 0 | read as 0 | 36 |
| 4 | `0x000C0004`, digits only | outside the table | 36 |

The resolver does not compare the index with the entry count. A FontType above
4, or above 0 in boot mode, reads past the source table and the pointer array.
There is no default for a bad value. The widget corpus uses only 0, 1 and 4,
and its one boot document with a FontType uses 0.

An alternate FontData factory at global `0x0137603C` is tested before the normal
constructor. The image holds two direct references to that global: this read and
a store of zero at `0x004E93E7`. The candidate product class,
`Application::Scene::RaptureFontData`, has vtables `0x00F931A0`, `0x00F93194`
and `0x00F93184`. Each has one reference in the image, and all three are in the
destructor `0x004E9190` (`0x004E91BD..0x004E91C9`). INFERRED: no retained code
constructs that class and the normal `Component::Font::FontData` path is always
taken. A write through a computed address is not excluded.

## FontSize to scale

Both constructors keep `R` as an integer and compute one float32 ratio. There is
no table of sizes, no rounding of `R` to an available size and no clamp. A size
that no asset was made for is not an error. It is only another ratio.

| Backend | Ratio | Locator |
|---|---|---|
| BitmapFont | `R / FSIZ` | `0x00CAC2FD..0x00CAC31A` |
| OsFont | `R / h`, where `h` is the GDI height `A+0xC` | `0x00CAE507..0x00CAE51F`, `0x00CAD6E0..0x00CAD703` |

The atlas cell, offsets and advance of a glyph are multiplied by this ratio and
by the caller's own scale arguments. One FontSize unit is thus one pixel of the
source em at ratio 1, before the caller's layout scale. On the Sqwt property
path `R` is the low byte of the property, 0 to 255. FontSize 0 gives ratio 0.

Every container that the module tables reference has FSIZ 36, so FontSize 36
draws those atlases at source scale. The formulas in
[metric consumers](bitmap-font-metric-consumers.md) give these results for
`0x000C0002`, with FSMX 49, BSLN 38 and HMGN 0:

| FontSize | Ratio | Line extent, slot 2 | Baseline value, slot 3 |
|---:|---:|---:|---:|
| 11 | 11/36 | 14 | 12 |
| 12 | 12/36 | 16 | 13 |
| 13 | 13/36 | 17 | 14 |
| 14 | 14/36 | 19 | 15 |
| 16 | 16/36 | 21 | 17 |
| 18 | 18/36 | 24 | 19 |
| 24 | 24/36 | 32 | 25 |

The Sqwt Control constructor passes 24 as the initial FontSize and 0 as the
initial FontType (`0x00938D55..0x00938D8E`, with EBX zeroed at `0x00938CB3`).
Those are the property values of a control that no markup, style or parent
changes. [Property inheritance](sqwt-font-property-inheritance.md) owns the
parent step.

## OsFont backend

### GDI font

`0x00CA9A10` builds `A`. It creates one GDI font for the whole module. FontSize
does not take part, so text of every size is the same rasterization rescaled.

| Input index | Height at `0x0110BC54` | Weight at `0x0110BC68` |
|---:|---:|---:|
| 0 | 24 | 300 |
| 1 | 21 | 400 |
| 2 | 18 | 700 |
| 3 | 15 | 900 |
| 4 | 12 | none |

Registered defaults are height index 2 and weight index 1, which is 18 and 400.
Neither index is range checked. The registered ranges are 0 to 4 and 0 to 3, but
the integer setter `0x00443DD0` stores without a clamp. The tables are adjacent,
so height index 5 would read the first weight.

The face string is converted to UTF-16 and passed to `CreateFontW` at
`0x00CA9B5C`. The arguments are:

| Argument | Value |
|---|---|
| Height | The table height, positive |
| Width, escapement, orientation | 0 |
| Weight | The table weight |
| Italic, underline, strikeout | 0 |
| Character set | 1, `DEFAULT_CHARSET` |
| Output precision | 4, `OUT_TT_PRECIS` |
| Clip precision | 1 |
| Quality | 0, `DEFAULT_QUALITY` |
| Pitch and family | 2, variable pitch |

The result is stored at `A+4` without a test. The constructor then rasterizes
the 94 characters of the string at `0x0110BC78`, which are the graphic ASCII
characters `0x21` to `0x7E`, each once (`0x00CA9B65..0x00CA9B9A`). All other
characters are rasterized on first use.

### Glyph entry

`0x00CA9920` looks up a character in the map at `A+0x34` and calls `0x00CA95A0`
on a miss. That function calls `GetGlyphOutlineW` twice, for size and then data.

- Format is 4, `GGO_GRAY2_BITMAP`, with antialias on and 1, `GGO_BITMAP`, with
  it off (`0x00CA9620..0x00CA9640`).
- The 2x2 matrix has the scale value on its diagonal and 0 elsewhere.
- A gray value `v` from 0 to 4 becomes `(v * 15) >> 2`, so 0, 3, 7, 11 or 15.
- If the size call returns 0 or -1, the box width is set to `h / 3`.
- Box width and height are each limited to `h + 2`.

| Entry offset | Value |
|---:|---|
| `+0x00` | Atlas page index |
| `+0x04` | Channel, 0 to 3 |
| `+0x08` | x offset, always 0 |
| `+0x0C` | y offset, `tmAscent` minus the glyph origin y |
| `+0x10` | Advance, box width plus 4 |
| `+0x14` | `h + 2` |
| `+0x18`, `+0x1C` | Cell width and height, box plus 4 |
| `+0x20`, `+0x24` | Cell origin in the page |

The advance is the black box width plus 4. The GDI cell increment and the left
side bearing are not used.

### Atlas pages

Pages are 512 by 512, 16 bits per texel, with two buffers per page
(`0x00CA9530`, `0x00CA9400`). A glyph writes 4 bits, so four glyph sets share
one page, one per channel. The cell pitch is `h + 6`. The cells per row are
`512 / (h + 6)`, less 1 when the division has a remainder
(`0x00CA9A7D..0x00CA9AA7`).

| Height | Cell | Cells per row | Glyphs per page, four channels |
|---:|---:|---:|---:|
| 24 | 30 | 16 | 1024 |
| 21 | 27 | 17 | 1156 |
| 18 | 24 | 20 | 1600 |
| 15 | 21 | 23 | 2116 |
| 12 | 18 | 27 | 2916 |

Cells fill left to right, then down, then to the next channel, then to a new
page (`0x00CA9830..0x00CA985B`). This path has no eviction.

### Metrics

`Q` is the float32 ratio, and conversions to integer truncate.

| Slot | Function | Result |
|---:|---|---|
| 1 | `0x00CAD6E0` | Recomputes `Q` and always returns true |
| 2 | `0x00CAD4C0` | `Q * h + 2.0` |
| 3 | `0x00CAD510` | `floor(4 * h / 5) * Q + 0.5` |
| 16 | `0x00CAD600` | `advance * Q * argument 4 * argument 5` |
| 17 | `0x00CAD560` | 0 |

Slot 2 is nominally `R + 2`, but float32 rounding of `Q` can lower it by 1. For
height 18 and `R` from 8 to 24, the values 11, 13, 15, 17, 21 and 22 give
`R + 1`.

## Missing glyphs

| Backend | Rule |
|---|---|
| BitmapFont draw | Retry with key `0x3013`. If that also fails, skip the character with no advance (`0x00CAC4AB..0x00CAC4CC`). A value of `0x10000` or more goes to `0x3013` at once (`0x00CAC68A..0x00CAC69A`) |
| BitmapFont width | Retry with key `0x3013`. The second result is not tested (`0x00CAC1C5..0x00CAC1DB`) |
| OsFont draw | Characters `0x20`, `0x1D` and `0x3000` draw nothing and advance by the glyph of `0x20` (`0x00CAD8C4..0x00CAD8DB`). Tab `0x09` takes the tab stop rule (`0x00CAD8AC`). Every other character uses what GDI returns |
| OsFont width | `0x3000` is measured as `0x20` (`0x00CAD607..0x00CAD611`) |

Neither backend tries another FontType or container. The key `0x3013` is mapped
in `0x000C0002`, `0x27950001` and the unreferenced `0x000C0001`. It is not
mapped in `0x000C0000`, `0x000C0003`, `0x000C0004` or `0x27950002`. So with
FontType 0 a missing character shows the `U+3013` glyph. With FontType 1, 2 or 4
it draws nothing, and its measured width comes from an unwritten local.
`0x00CA9920` has no failure return, so `OsFont` never reaches a replacement key.

## FontSize references

An attribute such as `FontSize="@3610"` is a text reference. It is not a named
size in a font table. The
[plain text reference lookup](sqwt-plain-text-reference-lookup.md#deferred-numeric-font-properties)
owns the mechanism: row N of `xtx/_text_ui`, the field for the client language,
then the signed numeric converter. This page adds the values and their use. The
values were read from the `xtx/_text_ui` data, enable and offset resources of
the install, which the definition resource `0x0B450082` lists per language.

| Reference | ja | en | de | fr | chs | Documents that use it |
|---|---:|---:|---:|---:|---:|---|
| `@226` | 30 | 24 | 24 | 24 | 30 | `CaptionWidget.form`, `CaptionWidget.sd.form` |
| `@1332` | 13 | 12 | 12 | 12 | none | `LogSettingWidget.form` |
| `@3610` | 12 | 11 | 11 | 11 | 12 | 19 plain forms and `ItemSearchWidget.sd.form` |
| `@3615` | text | text | text | text | 15 | Five `.sd.form` files only |
| `@3616` | 13 | 12 | 12 | 12 | 13 | `CraftProgressWidget`, `CraftStartWidget`, `JournalDetailWidget` |

The `chs` enable list has no row 1332. For `@3615` the first four language
fields hold an ordinary UI label, which has no leading digit. The converter
returns 0 for such text. The pinned client does not open `.sd.form` files by name
([form path resolution](sqwt-form-locale-resolution.md#verdict)), so this
reference has no use in a normal form.

The complete list of literal FontSize attribute values in the corpus is 3, 8, 9,
10, 11, 12, 13, 14, 15, 16, 17, 18, 20, 24, 36, 42 and 90.

## Language dependence

Language reaches fonts through the `@N` size values above and through language
variants of a form. No language value reaches the module constructor, the
FontType table, the cache keys or the `CreateFontW` call. The same container
serves every language, and `OsFont` relies on GDI for characters that the chosen
face lacks.

## Implementation rule

1. At startup read the system font face. Empty selects the bitmap backend for
   the process. Nonempty selects the system backend for the process.
2. Bitmap backend: change FontType 3 to 0, select the container by FontType and
   scale its metrics by FontSize divided by FSIZ. HMGN is added unscaled and is
   0 in every retail container.
3. System backend: ignore FontType, rasterize one font at the configured height
   and scale its metrics by FontSize divided by that height. The 2.0 in the line
   extent is not scaled.
4. Resolve an `@N` FontSize through the UI text table before the numeric parse.
5. Use FontSize 24 and FontType 0 when nothing supplies a value.

## Open

- The virtual call site that runs preload slot 6 was not located, so the time of
  the first container request is unknown.
- Writers of SystemConfig group 9 keys 6 and 7, and any later writer of key 3,
  were not searched exhaustively. A later write would not change the backend,
  because the module copies the choice at construction.
- `0x000C0001` and `0x27950002` have no reference in either source table. No
  loader for them was found.
- The missing `chs` row of `@1332` was not followed through deferred completion.
- The kernel that fills the second OsFont page buffer, and the OsFont wrapped
  draw function `0x00CADB50`, were not described.
- The value that slot 3 stores at font `+0x68` was not identified.
- Which documents rely on the constructor defaults was not counted.
- No system font session, resource load or drawn text was observed.
