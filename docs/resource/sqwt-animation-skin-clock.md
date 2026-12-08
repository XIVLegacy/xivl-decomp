# Sqwt AnimationSkin frame clock and minimum size

Sqwt compares a frame's `Time` with elapsed `timeGetTime` milliseconds.
The skin measurement path samples the same AnimationSkin worker as drawing
and can take a Border's minimum from the returned CellSkin.

## Inputs and method

The input is retail 1.23b build 2012.09.19.0001. The PE32 x86 executable
`ffxivgame.exe` is 15996808 bytes with image base `0x00400000` and SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Addresses are VAs. Ghidra 12.1.4 via ghidra-cli 0.2.2, LLVM disassembly
and direct PE section reads establish the executable observations.

## Sequence records and timing

The parser at `0x009A9680` allocates a skin record with kind 2 and appends
`0x1C`-byte sequence records through `0x009AC130` at `0x009A9EF6`. The
record vector starts at skin `+0x5C`. The parser tests `Operation` against
the `Label`, `Goto`, `Scroll` and `None` literals. Empty `Operation` follows
the `None` arm. STATIC.

| Operation | Parser observation |
| --- | --- |
| Frame, kind 0 | `0x009A9DD2..0x009A9EC9` reads `SkinElement` and `Time`. It resolves the named skin through `0x009347D0` and stores the pointer at record `+0x0C`. The `NULL` literal stores zero. It calls `_atol` on `Time` at `0x009A9EB6` and stores the result at `+0x10`. |
| Label, kind 1 | The parser initializes an ordinal at `0x009A988E`. It inserts that ordinal with the label at `0x009A99A4..0x009A9A0C`, copies it to the record's `+8` at `0x009A9A3D` and increments it at `0x009A9A41..0x009A9A4C`. The installed sequence has one label at ordinal 0, in its first record. |
| Goto, kind 2 | `0x009A9A55..0x009A9BDE` looks up the named `Parameter` in the already-populated label table. A miss stores zero at record `+8`. The optional second parameter is parsed with `_atol` into `+4`. A single parameter stores zero at `+4`. |

The runtime worker is `0x009A0FC0`. Its state lookup uses skin `+0x68`.
When the map has no state for that key, `0x009A1037..0x009A106C` passes a
`0x38` byte argument block to `0x009A19A0` after zeroing dwords in it,
including the one at `+4`. `0x009A1940` and `0x009A1CF0` then place the result
in the map. The insert goes through `0x009A1AF0` and the node builder
`0x009A1A50`, which copies the result with `0x009A1940`. The block dword at
`+4` becomes state `+0x1C`, so a new state starts at record 0.
`0x009A110B..0x009A1122` also zeroes state `+0x20`, `+0x24` and `+0x2C`.
On new state, `0x009A10F0` reads `WINMM.dll!timeGetTime` through IAT
`0x00F3E55C` and stores the result at state `+0x28`. The current step at
state `+0x1C` indexes the `0x1C`-byte records at `0x009A118B..0x009A119F`.
The Label arm advances this index at `0x009A11B0`. A Goto whose count
and saved counter are zero takes the jump to the record index in `+8`
at `0x009A13D9..0x009A142A`. STATIC.

The frame arm reads `timeGetTime` again at `0x009A1432` and subtracts
the saved epoch at `0x009A145C..0x009A1465`. For a positive `Time`, the
unsigned elapsed comparison at `0x009A14FB..0x009A1512` advances when
elapsed is at least `Time`. Otherwise `0x009A1532..0x009A153A` retains
the frame's skin pointer and returns it. A zero `Time` takes this same
retain branch. The advance arm resets the epoch from another `timeGetTime`
call at `0x009A1628..0x009A163F` and increments the step. STATIC.

On a loop whose frames all have a positive `Time`, one call advances at most
one frame. The advance arm ends with a jump at `0x009A169E` to the record loop
head `0x009A1133`. The Label arm (`0x009A11A6..0x009A11B4`) and a Goto without
a count read no clock. The next Frame arm reads `timeGetTime` at `0x009A1432`
and stores the time since the epoch just reset (`0x009A145C..0x009A1465`), so
it keeps that frame unless its whole `Time` passes between the two reads. A
delayed call therefore holds a frame longer than its declared time and skips
none. Summing durations and taking a remainder from the original epoch would
give a different result. STATIC. Counted Goto and Scroll behavior are outside
this trace.

## Border minimum and drawing

The `.?AVBorder@Controls@Sqwt@@` constructor `0x009B58E0` writes
primary vtable `0x0107E01C` at `0x009B5922`. The primary slot `+0xEC`
points to `0x00931720`, called with the resolved part inventory by
`0x0092A5F0`. The constructor it inherits, `0x0092F640`, sets bit `0x20`
of the byte at object `+0x250` at `0x0092FA04..0x0092FA0F`. The
installer tests that bit at `0x00931778` and visits 14 part cells,
calling `0x0092C360` for each populated skin at `0x0093184D`. It supplies
a temporary animation state map initialized at `0x00931771`. STATIC.

For AnimationSkin kind 2, `0x0092C360` samples `0x009A0FC0` at
`0x0092C383` and recurses on its non-null result. For a 1-by-1
CellSkin, `0x0092C4D7..0x0092C4F0` subtracts the corresponding rectangle
edge pairs. The update at `0x0092C51F` calls `0x009297C0`, which keeps
the componentwise maximum in the shared two-float accumulator. The
installer hands that accumulator to `0x00929C40` at `0x00931869`.
That setter stores the pair at object `+0x280` and `+0x284`, removes the
cached insets, applies the scale from vtable slot `+0xC8`, stores the
adjusted pair at `+0x288` and `+0x28C`, and invalidates layout. STATIC.

Border measure uses slot `+0x6C` at `0x0092B880`. Its minimum-size read
through slot `+0x9C`, `0x008E92C0`, returns the address of `+0x288`.
Its `+0xDC` dispatch runs `0x0092A250`, which initializes the result from
that same pair, then measures children and keeps their larger components.
The skin draw worker `0x008E20F0` calls `0x009A0FC0` at `0x008E21E7`
with the draw context's state map at `+0xD0`. It recurses on the returned
skin at `0x008E2205`. STATIC. The size installation uses its own map, so
its samples leave the drawing phase undetermined.

## Installed sub-target example

The [TargetCursor form](target-cursor-visual-source.md#inputs-and-method)
uses `common/default.style` and the
[TargetCursor template](sqwt-double-animation-clock.md#forward-forever-sampling).
The style's `Border` group selects `Target_sub` for the Frame's normal,
hover, active, disabled and focused conditions. The template's three
sub-target Borders supply no explicit width or height. The
[style input identity](sqwt-render-transform.md#playerparameter-window-origin)
also applies to this lookup.

The installed `common/default.skin` has SHA-256
`6788f2986d9cc8aeab83fcdbcf7a9115d3576ecfabf40529cc861f41f0df5640`.
Decoded markup SHA-256 is
`929e65e9d5f191292d9b044e3e659ba115f18f6b3d8a82894046a7c75cbcad5a`.
`Target_sub` starts at label `start`, then visits four 1-by-1 CellSkins
with `Time` values 100, 100, 100 and 200. Every cell is 44 by 20 texels.
Its final `Goto` names `start` and supplies no count. This identifies
the same minimum extent at any of the four frame selections. INFERRED
from the installed rows and the size worker above. The native cache's
lifetime across show and hide, and its synchronization across different
widget owners, remain untraced.

## Frames without a skin

The Frame arm reads `SkinElement` (literal `0x0107C638`) through
[DOM_Element slot `+0x1C`](../script/logcontrol-player-producer.md), which
returns the empty string for an absent attribute. It stores zero for the
exact text `NULL` (literal `0x0107C64C`, `0x009A9E85..0x009A9E92`). Every
other text goes to `0x009347D0` at `0x009A9EA0`, which returns zero when
the skin set holds no entry of that name. Every skin definition of the
installed `common/default.skin` carries a nonempty name, so a Frame without
`SkinElement` holds a zero skin and keeps its `Time`. STATIC with the
installed data.

The draw worker's animation arm returns without drawing when
`0x009A0FC0` yields zero (`0x008E21E7..0x008E21EE`). It passes the state
map pointer at renderer `+0xD0` (`0x008E21DF`). STATIC.

The renderer is a `.?AVRenderSkin@Renderer@Window@Actor@Scene@Application@@`
object, primary vtable `0x01066934`. Its constructor `0x008E2940` allocates
the map through `0x009A0F90` and stores it at `+0xD0`, so sequence state
belongs to one RenderSkin. STATIC. The paths that create and release it are
in [RenderSkin lifetime](#renderskin-lifetime).

## RenderSkin lifetime

The factory `0x008CCF90` releases the window context's renderers at `+0xD0`
and `+0xD8`, constructs a RenderSkin only when `+0xD4` is zero
(`0x008CCFCE..0x008CD015`) and installs `+0xD4` as the main renderer at
`+0xC4`. Its direct callers are `0x008CEF1A` and `0x008CEFC8` in the context
operation dispatcher. A later call keeps the renderer and its state map.
STATIC.

The release `0x008CBFD0` reaches `+0xD4` from these places:

- the operation 7 arm when the style file does not resolve
  (`0x008CEF95..0x008CEF9E`),
- `0x008CC0B0`, whose only direct caller is the operation 15 arm
  (`0x008CF0F5`),
- `0x008CCE90`, for which a scan of relative CALL and JMP targets and of
  absolute dwords found no reference.

Context teardown also destroys it (`0x008CE03A..0x008CE0B4`). STATIC for
these paths. The scan does not exclude a computed call.

A renderer that survives is not thereby drawn. The context draw `0x008CE7D0`
returns early on a failed actor check when `+0x74` is set
(`0x008CE7D9..0x008CE7F9`) and unless byte `+0x128` is 3 and byte `+0x12B` is
nonzero (`0x008CE7FF..0x008CE813`). It reaches the renderers at
`+0xC0..+0xC8` only when the float at `+0x10C` exceeds the constant at
`0x00FB7A64`, the floats at `+0xF8` and `+0xFC` are nonzero and `0x008CBED0`
returns zero (`0x008CEA01..0x008CEA48`), and calls each one whose byte `+4` is
nonzero (`0x008CEA87..0x008CEAA8`). STATIC.

Two statements about one control stay separate. That its context takes no
release path while it is shown is INFERRED. That the frame's draw pass visits
it and passes those tests each frame is also INFERRED.

## Skin margin and gradient drawing

`0x008E20F0` reads the skin kind at record `+0x00` and, for every kind,
adds the record's SkinMargin left and top (`+0x24`, `+0x28`) to the
rectangle origin and subtracts the horizontal and vertical sums (`+0x2C`,
`+0x30`) from its size (`0x008E2151..0x008E21C3`). Kind 1 then recurses on
each reference in order, kind 2 samples the sequence and kind 4 calls
`0x008E1210`. Direct calls to `0x008E20F0` come from itself (`0x008E2205`,
`0x008E227B`) and from `0x008E261B` in the renderer draw `0x008E2450`, so
a referenced or sequenced skin draws inside the rectangle prepared for the
selected skin. STATIC.

`0x008E1210` multiplies the alpha of each of the four corner colours by
the opacity float and hands the rectangle, the four colours and the
pattern word at gradient `+0x10` to `0x00CA5800`. Its two submitters,
`0x00CBB010` and `0x00CBCB00`, use that word only to pick one of two
vertex orders over the same four corners and colours, which changes the
diagonal that splits the quad. Four equal corner colours therefore fill
the rectangle uniformly under either order. STATIC.

## Installed rested experience blink

In the same `common/default.skin`, `PRB_logoutBonus_blink_animeH` holds label
`start`, six Frames and a `Goto` to `start` without a count. Their `Time`
values and skins in order are 400 `PRB_logoutBonus_blinkImageH_3`, 100 with
no `SkinElement`, 100 `PRB_logoutBonus_blinkImageH_1`, 400
`PRB_logoutBonus_blinkImageH_2`, 100 `PRB_logoutBonus_blinkImageH_1` and 100
with no `SkinElement`. The three GradientSkins declare SkinMargin `1,0,1,0`.
`PRB_logoutBonus_blinkH` is a merged skin of the cell
`PRB_parameter_tp_frameH` and then the sequence. It is the only
AnimationSkin of the file whose labelled loop starts at a Frame with a skin
and holds a Frame without one.

The ProgressBar style `PRB_logoutBonus_blinkH` of `common/default.style`
selects `PRB_parameter_bgH` for `HorizontalBackground` and that merged skin
for `HorizontalIndicator`. The profile script's
[rested gauge](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/rested-experience-client-contract.md#getter-to-gauge)
writes it on `ProgressBar_SkillRankEXP`. STATIC with the installed data.

## Installed parameter signal

In the same `common/default.skin`, `PRB_parameter_large_signal_animeH`,
`PRB_parameter_middle_signal_animeH` and `PRB_parameter_signal_animeH`
each hold label `start`, a Frame with `Time` 150 and no `SkinElement`, a
Frame of a GradientSkin with `Time` 150 and a `Goto` to `start` without a
count. The three gradients carry `#4cb41a1a` at all four corners. A merged
background skin draws the ordinary cell background and then the sequence.

`PRB_parameter_large_bg_signalH` declares HitMargin 2 and
`PRB_parameter_large_signalImageH` declares SkinMargin `8,3,8,3`. With the
[HitMargin expansion](sqwt-number-input-button-frames.md#painted-dimensions-and-point-containment)
of the selected skin, the fill is the track Border rectangle less `6,1,6,1`.
`PRB_parameter_middle_bg_signalH` gives the same result with the middle
gradient. STATIC for the arithmetic.

The shipped PlayerParameterWidget and PartyParameterWidget bytecode name the
styles `PRB_parameter_hpLarge_signalH` and `PRB_parameter_hpMiddle_signalH`,
which select those backgrounds. The bars they are written on do not take the
default template themselves. PlayerParameterWidget `ProgressBar_Hp` declares
`Template={StaticResource ControlTemplate_ProgressBar}` and the
PartyParameterWidget row bar `TemplateProgressBar_HP` declares
`TemplateControl_ProgressBar`. The root of each declared template is a
ProgressBar named `StatusBar` with no `SqwtStyle` and no `Template`, so
`StatusBar` takes the
[default ProgressBar template](sqwt-progress-template-style.md#template-selection-and-parts),
whose track Border selects these skins through `HorizontalBackground`. A style
written on the named bar reaches `StatusBar` and then that Border through
[later style writes](sqwt-progress-template-style.md#later-style-writes). STATIC
with the installed markup. A declared Template that is null at initialization
would instead build the default template on the named bar, which the same write
reaches. No live instance was observed.

Each style has one write site, in that class's `changeHpVisual`. The method
divides the HP bar's `Value` by its `Maximum`. A ratio that is not 0 and is
below 0.25 selects the signal style. A ratio of 0 and a ratio of at least 0.25
select `PRB_parameter_hpLargeH` or `PRB_parameter_hpMiddleH`.
PlayerParameterWidget calls the method from `setParameter` and
PartyParameterWidget from `setHPMPValue`. Prototypes and PCs are zero-based,
and `root.N` is direct child N of the chunk root. STATIC.

| Class | `changeHpVisual` | Ratio tests | Signal style write | Caller |
|---|---|---|---|---|
| PlayerParameterWidget | `root.14` | PCs 16-17 and 32 | PCs 40-45 | `root.9` PCs 44-45 |
| PartyParameterWidget | `root.23` | PCs 19-20 and 35 | PCs 43-48 | `root.17` PCs 22-24 |

The inputs are `n1635q/uy9l5su9s9x5q5sn1635q.le.lpb` (5073 bytes, SHA-256
`bd2056e45a2119fcd7778e17f2ad6baa9647eadd72e0c1068e07bdeadccb5422`) and
`n1635q/u9sqlu9s9x5q5sn1635q.le.lpb` (10546 bytes, SHA-256
`a9acf65df2c4269fc46d742fb11f6b9bb6f547eea1eb6ad66842c88d8cec604c`) under
`client/script/`, decoded as the
[LPB format](https://github.com/XIVLegacy/xivl-tools/blob/main/docs/formats/lua-lpb.md)
describes and read as Lua 5.1 bytecode. No script ran.

Both controls above the track Border have zero BorderThickness and Padding. The
Control constructor `0x00938C80` stores four zeros in Padding `+0x2A4`
(`0x00938CD9..0x00938CFE`) and in BorderThickness `+0x2B8`
(`0x00938D17..0x00938D30`). The skin callback `0x00938740` at virtual `+0xEC`
can replace BorderThickness from a resolved skin. `0x0092A5F0` calls it only
when the loader returns 1 (`0x0092A666..0x0092A67A`), and the loader returns 0
for an empty SqwtStyleControlName with an empty SqwtSkinDirect
(`0x009342EF..0x009342F3`). The name setters `0x00930BA0` and `0x0092F460` have
no caller among the ProgressBar, RangeBase, Control and FrameworkElement
constructors (`0x009B6640`, `0x00967850`, `0x00938C80`, `0x0092F640`). A name
of `ProgressBar` would leave the thickness at zero too, because none of these
ProgressBar styles has a Frame part. The installed markup declares neither
property on these bars. The
[Control arrange](sqwt-tab-scroll-text-parts.md#layout-rules) `0x00937480`,
slot 54 of the ProgressBar vftable `0x0107E9D4`, therefore gives each template
child the whole box. STATIC.
