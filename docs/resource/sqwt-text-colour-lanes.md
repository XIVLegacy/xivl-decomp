# Sqwt text colour lanes

[Documentation index](../README.md) |
[TimerLabel colours](sqwt-timer-label.md#appearance) |
[Text dispatch](bitmap-font-edge-text-dispatch.md) |
[Plain shader](bitmap-font-shader-consumers.md) |
[Edge shader](bitmap-font-edge-shader-consumers.md)

A Control Foreground or FontEdgeColor vector has four binary32 lanes. STATIC,
under the [conditions](#conditions-and-limits): on the DrawingToolContext route
to the bitmap font shaders, lane 0 moves to shader colour component 3 and lanes
1, 2 and 3 move to components 0, 1 and 2. On the edge branch, output component
3 comes from the Foreground vector. INFERRED, from the Direct3D 9 contracts:
component 3 is alpha and components 0, 1 and 2 are red, green and blue. The
[TimerLabel draw join](sqwt-timer-label.md#draw-join) follows the inherited
vectors through a generated ContentLabel's brush on the admitted path.

## Identity and method

The input is retail FINAL FANTASY XIV 1.23b `ffxivgame.exe`, build
`2012.09.19.0001`, PE32 x86, size `15996808` bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
image base `0x00400000`. Addresses are VAs. The observations use LLVM objdump
for instructions, ghidra-cli with Ghidra for cross-references and data reads,
direct PE data reads and a bounded shader-model-2 token reader for vertex entry
3. Decompiler renderings supplied leads. STATIC identifies instructions,
original data and decoded shader tokens. INFERRED identifies a bounded
interpretation. UNKNOWN retains an unresolved edge. No client execution or
visible frame was observed.

## Peer record and message

STATIC. DrawingToolContext table `0x00FA28E4` slot `+0x9C` is `0x0055A4E0`.
`0x009370B0` calls it with the Foreground and edge colour vectors supplied from
Control `+0x300` and `+0x308`. The
[peer push finding](damage-plate-form-rules.md#foreground-to-the-drawing-peer)
owns the gates on that call. The slot stores each vector in source order
1, 2, 3, 0. The Foreground copy is at cached record `+0xAC..+0xB8` and the edge copy at `+0xBC..+0xC8`.

Flush `0x0054E890`, called at `0x00552841`, receives record `[peer+8]`. It
first sends item `0x22` with the peer pointer. For dirty colours it sends item
`0x18`, the 32 bytes at record `+0xAC` (`0x0054EF89..0x0054EFA2`). Sender
`0x0054B0D0` adds `0x15` to the item number and calls slot `+0x0C` of the object
at interface `+0x20`.

That object is `Application::Scene::SceneModule`, constructed at `0x004B356E`
through `0x004E81A0` with table `0x00F91DE8`. It is stored at owner `+0x5C` and
reaches the interface through `0x004B3697`, MainModule `+0x17918`,
`0x004DC59B` and `0x0054E207`. Slot `+0x0C` is `0x004E8390`, which queues the
message through `0x004E8350` and `0x004E82A0` at thread object `+0x370`. In
consumer `0x004E97CE..0x004E9960`, the default branch `0x004E98D1` calls
`0x0060C140` and `0x007C93C0`. The latter finds the target actor and, for
message types `0x15..0x115`, calls actor slot `+0x274` with type minus `0x15`,
data and size.

## Window context

STATIC. Interface `+0x38` holds the DesktopWindow proxy actor
(`0x005522F9..0x00552382`). Proxy factory `0x0F`
(`0x005336C0 -> 0x0066EB80`) requests render class `0x19`. The render factory
(`0x0079FD60`) selects constructor `0x007F95A0` with table `0x00FF1CC4`,
`Application::Scene::Actor::Window::WindowActor`. Its slot `+0x274` is
`0x007FA2B0`.

General peer factory `0x005522D0` sends item `0x24` with an actor ID and the
peer (`0x005523CF`). The actor ID is nonzero only for the desktop. WindowActor
creates a `0x134`-byte WindowContext keyed by the peer (`0x007FA6CA`,
constructor `0x008CE1D0`). Item `0x22` makes the matching context current at
actor `+0x1A0` (`0x007FA54C..0x007FA59F`). Item `0x18` reaches `0x007FA8EA`
and `0x008CEC60`. Its case at `0x008CF298` copies the 32 bytes without
reordering to context `+0xA0..+0xBF` and sets flag `+0x129`.

At draw, body `0x008CE7D0` fills `+0x80..+0x9F` in this order.

1. With that flag clear, copy the parent's `+0x80..+0x9F`
   (`0x008CE8F2..0x008CE932`).
2. If context `+0xE0` names a registered peer, copy `+0x80..+0x9F` of that
   peer's context instead (`0x008CE93A..0x008CE9BC`). Operation `0x28` stores
   the name (`0x008CF394`).
3. Draw the background renderers, which receive a pointer to `+0x80`.
4. With the flag set, copy the own colours from `+0xA0..+0xBF`
   (`0x008CEAB2..0x008CEAF3`).

The stream therefore uses the own colours when there are any. The background
renderers run before that copy. `0x008CE530` then passes context `+0x80` to
`0x008CF9B0`, which places it at draw state `P+0xA0..+0xBF`
(`0x008CFA98..0x008CFAC3`). The [draw pass](sqwt-draw-commands.md#draw-pass)
section owns the whole sequence.

## DrawText source

STATIC. [Text dispatch](bitmap-font-edge-text-dispatch.md#td-02-command-colors-and-cached-state)
owns DrawText `0x00697170`, its two colour sources and the component
multiplication. Command producer `0x0054D7B0` stores source order 1, 2, 3, 0 at
`Q+4`. The `P+0xA0` source carries the peer record's same order. Either source
therefore gives output component 3 from engine lane 0 and output components
0 to 2 from engine lanes 1 to 3. The same order applies to the edge vector.
Colour multipliers on the route change values and do not move lanes.

### Font module owner

STATIC. For this route, the
[conditional font selection](bitmap-font-edge-text-dispatch.md#td-03-scene-manager-and-conditional-bitmap-selection)
has its owner join. Owner `+0x54`, the RaptureFontModule, is SceneModule
constructor argument 5 (`0x004B3550`). It reaches thread object `+0x418`
(`0x004EA950`), RaptureWorld constructor argument 3 (`0x004E85B4`) and world
`+0x54` (`0x0060C311`). The world pointer itself reaches actor manager `+0xA0`
(`0x0060CAE3`, `0x007C98AB`, with the store in `0x007C9850`), the actor factory
(`0x007C9173..0x007C9181`), actor `+0x114` (`0x007CF090`) and WindowContext
`+0x78` (`0x007FA6E7`). Getter `0x0060B260` then reads world `+0x54`.

## Glyph backends and vertex colour

STATIC. `0x00CA59E0` selects `0x00CA55A0` when global `0x013764A0` is nonzero and
`0x00CA54D0` when it is zero. The global is a
[pass mode](sqwt-draw-commands.md#batching). It is 0 for the screen tree and 1
for windows attached to actors, so screen text uses `0x00CA54D0`.
The [edge shader finding](bitmap-font-edge-shader-consumers.md)
owns the first. The second takes the same first colour argument. It selects the
same pixel entries 3 or 4 with vertex entry 3. Its edge branch also replaces the
second colour's fourth component with the first colour's fourth component
(`0x00CA5500`).

On that second backend, `0x00CB9BB0` packs the first colour through
[packer `0x00CB9640`](bitmap-font-texture-consumers.md#selector-packing-and-vertex-delivery)
(`0x00CB9C6E..0x00CB9C9D`) at vertex `+0x08`. Component 0 is the low byte.
Declaration data `0x0130C268`, used to create batch object `0x013777F0`,
declares `UBYTE4N` TEXCOORD0 at vertex `+0x08` and TEXCOORD1 at `+0x0C`. Vertex
entry 3, a `444`-byte payload at VA `0x01109900`, copies TEXCOORD0 to texture
coordinate output 0 and TEXCOORD1 to output 1 with identity swizzles.

## Shader result

STATIC for the lane movement, using the linked decoded pixel programs. Let `C`
be the packed first colour and `D` the packed second colour.

In the table, `.rgb` and `.a` are shader swizzle notation for components 0 to 2
and component 3.

| Pixel entry | Output `.rgb` | Output `.a` |
|---|---|---|
| 3 | `C.rgb` | `C.a` times coverage |
| 4 | interpolation from `D.rgb` to `C.rgb` | `D.a` times a second sample, with `D.a` replaced by `C.a` |

Output component 3 therefore comes from Foreground lane 0 on both entries.
Output components 0 to 2 take Foreground lanes 1, 2 and 3, and on entry 4 also
edge lanes 1, 2 and 3. FontEdgeColor lane 0 is discarded on entry 4.

INFERRED. Naming component 3 alpha and components 0, 1 and 2 red, green and blue
follows the Direct3D 9 `UBYTE4N` memory order and colour output register
contracts. The channel names therefore read the engine lanes as alpha, red,
green, blue.

## Conditions and limits

The lane route and the channel reading assume:

- for the channel names, the Direct3D 9 contracts named above
- successful shader creation and binding, including paths where cached state
  skips setup
- nonzero global `0x0134E06C`
- the DrawingToolContext override branch at `0x0054D981` is not selected. It
  replaces both vectors, and its component order was not walked
- DrawText takes its non-cached path. The cached path reuses values from an
  earlier command

UNKNOWN. Which draw takes a particular control's vectors or peer record is
outside this route. The linked TD-01 and TD-02 findings cover TextBlock draws
that use that object's Control `+0x300` and `+0x308`.

This is a lane order result. Blending, render targets, final pixels and other
text drawing routes are not established.
