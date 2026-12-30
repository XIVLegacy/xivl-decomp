# Sqwt draw command list

[Documentation index](../README.md) |
[Text colour lanes](sqwt-text-colour-lanes.md) |
[Render transform](sqwt-render-transform.md) |
[Text dispatch](bitmap-font-edge-text-dispatch.md) |
[Sibling order](sqwt-keyframe-target-binding.md#renderer-child-order)

Each Sqwt element that owns a drawing peer records its own small byte stream of
draw commands on the UI thread. The stream and the peer properties travel to
the scene thread as messages of at most 0x78 payload bytes. A WindowContext
keeps them there. The scene thread walks the context tree once to compute
matrices, clips and culling, and once more to draw. The draw is plain painter's
order: own background renderers, own command stream, then children.

Four results differ from what the class names suggest.

- No clip command exists. Clip is a property of the context.
- PushColor and PopColor have no effect when executed.
- The thickness of DrawLine is stored and never read by its execute function.
- Nothing is sorted by state, texture or depth.

All results are static. Nothing was observed in a running client.

## Identity and method

| Item | Identity |
|---|---|
| Executable | `ffxivgame.exe`, 1.23b, build `2012.09.19.0001` |
| Size | `15996808` bytes |
| SHA-256 | `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9` |
| Image base | `0x00400000` |
| Tools | Capstone x86-32 disassembly over a PE section map, `rel32` and raw dword reference scans, the tracked RTTI and vtable catalogs |

Addresses are VAs. STATIC marks instructions or original data that were read.
INFERRED marks an interpretation of them. UNKNOWN marks an open edge.

Names used below: R is the UI-thread peer record, W the scene-thread
WindowContext (0x134 bytes), P the draw state built for one stream pass. An
engine colour vector has lanes 0 to 3 that read as alpha, red, green, blue. A
record stores lanes 1, 2, 3, 0, which is red, green, blue, alpha.

## Command classes

STATIC. The classes sit in `Application::Scene::Command::Window::DrawParam`.
Slot 0 is the destructor. Slot 1 executes the record with the draw state and the
transform stack, and returns the record size. Slot 2 returns the size alone.

| Class | Vtable | Slot 1 | Slot 2 | Size |
|---|---|---|---|---|
| DrawingBase | `0x00FA288C` | pure call | pure call | none |
| DrawRectangle | `0x00FA29B0` | `0x00696C00` | `0x00696D30` | `0x24` |
| DrawLine | `0x00FA29C0` | `0x00696B10` | `0x00696BF0` | `0x28` |
| DrawText | `0x00FA29D0` | `0x00697580` | `0x00696D80` | `(length + 0x9B) & ~3` |
| PushTransform | `0x00FA29E0` | `0x00696E80` | `0x00696DE0` | `0x44` |
| PopTransform | `0x00FA29F0` | `0x00696DF0` | `0x00696DB0` | `4` |
| DrawImage | `0x00FA2A00` | `0x00696740` | `0x006968F0` | `0x40` |
| DrawImageWithMask | `0x00FA2A10` | `0x00696950` | `0x00696A50` | `0x50` |
| PushColor | `0x00FA2A20` | `0x00696DC0` | `0x00696DD0` | `0x14` |
| PopColor | `0x00FA2A30` | `0x00696D90` | `0x00696DA0` | `4` |
| DrawingCommand | `0x00FA2C8C` | `0x00696A60` | `0x00696B00` | payload length plus 8 |

`FontManagerInterface` (`0x0105E060`) is the twelfth class in the group. It is
an interface used by DrawText, not a stream record.

A record is appended as a raw copy that includes its vtable pointer at `+0x00`.
Both threads therefore share one process image and one record layout.

## Record fields

Positions and sizes are binary32 in the local pixel space of the element. The
matrix of the context maps them to the screen. Source rectangles are in texels.

### DrawRectangle

STATIC. Context slot `+0x08` (`0x00559EC0`), recorder `0x0054D640`, constructor
`0x00553E00`.

| Offset | Field |
|---|---|
| `+0x04..+0x10` | x, y, width, height |
| `+0x14..+0x20` | red, green, blue, alpha |

At execute (`0x00696C00`), each colour component that equals -20000000.0
(`0x00FC9608`) is replaced by the same component of the text Foreground at
`P+0xA0..+0xAC`. The test is per component. Each component is then multiplied
by the context colour at `P+0x90..+0x9C`. The quad is drawn with no texture
through `0x00CA5760`.

### DrawLine

STATIC. Context slot `+0x0C` (`0x00559ED0`), recorder `0x0054D6F0`, constructor
`0x00553EB0`.

| Offset | Field |
|---|---|
| `+0x04`, `+0x08` | first point x, y |
| `+0x0C`, `+0x10` | second point x, y |
| `+0x14..+0x20` | red, green, blue, alpha |
| `+0x24` | thickness |

Execute `0x00696B10` multiplies the colour by `P+0x90` and calls `0x00CA5710`
with the two points. It has no sentinel replacement. It does not read `+0x24`,
so the line has the width of the device line primitive. `0x00CA5710` returns
without drawing when `0x013764A0` is nonzero.

### DrawImage

STATIC. Context slot `+0x1C` (`0x00559F30`), recorder `0x0054DE10`, constructor
`0x00554190`.

| Offset | Field |
|---|---|
| `+0x04` | first image id |
| `+0x08` | fallback image id |
| `+0x0C` | flag |
| `+0x10..+0x1C` | destination x, y, width, height |
| `+0x20..+0x2C` | source x, y, width, height |
| `+0x30..+0x38` | red, green, blue, always 1.0 |
| `+0x3C` | opacity argument |

The two ids are the image name strings parsed as base 10 integers by
`0x009D6FCC`. Execute formats an id with `:%d` (`0x00F7FE64`, `0x00CA1EB0`) and
looks the string up in the texture map of the scene (`0x00CA2200`,
`0x00CA2190`).

1. Look up the first id. If it has no texture, look up the fallback id. If
   neither resolves, draw nothing and advance.
2. Flag 0 draws one quad that stretches the source to the destination
   (`0x00CA5760`).
3. A flag with bit `0x80` tiles (`0x00CA5970`, `0x00CA4640`). Tiles have the
   source size and start at the top left. The last column and row are cut to the
   remaining extent.
4. Any other nonzero flag draws nothing.

### DrawImageWithMask

STATIC. Context slot `+0x20` (`0x00559F60`), recorder `0x0054DF20`, constructor
`0x005542A0`.

| Offset | Field |
|---|---|
| `+0x04..+0x10` | destination x, y, width, height |
| `+0x14..+0x20` | source x, y, width, height |
| `+0x24..+0x30` | mask source x, y, width, height |
| `+0x34..+0x40` | red, green, blue, alpha |
| `+0x44` | image id |
| `+0x48` | mask id |
| `+0x4C` | flag |

Execute `0x00696950` draws only when the image texture resolves, the mask id is
nonzero and the flag is zero. The colour is multiplied by `P+0x90`. The draw is
`0x00CA4600`. A mask id with no loaded texture still draws, with a null mask
texture and mask coordinates that are not scaled.

### DrawText

STATIC. Context slot `+0x04` (`0x00559F00`), recorder `0x0054D7B0`, constructor
`0x00553F70`.

| Offset | Field |
|---|---|
| `+0x04..+0x10` | Foreground red, green, blue, alpha |
| `+0x14..+0x20` | edge red, green, blue, alpha |
| `+0x24..+0x53` | three four-float vectors, default 1.0 |
| `+0x54`, `+0x58` | position x, y |
| `+0x5C`, `+0x60` | second pair of the call |
| `+0x64` | text flags |
| `+0x68`, `+0x6C` | start time from the counter `0x00555B20` |
| `+0x70` | scale, default 1.0 |
| `+0x78`, `+0x7C` | two font selector bytes, widened |
| `+0x80` | text length in bytes |
| `+0x90` | number of supplied vectors, at most 3 |
| `+0x91` | 1 to use the record colours, 0 to use the context colours |
| `+0x92` | text bytes with a terminating zero |

The recorder clears `+0x91` when Foreground lane 0 equals -20000000.0
(`0x00FA2EE0`). The
[text dispatch page](bitmap-font-edge-text-dispatch.md#td-02-command-colors-and-cached-state)
owns the colour choice and the cached path that follow.

Execute `0x00697580` runs these arms in order.

1. A first text byte of `0x7F` clears the text cache byte `P+0xC1` and draws
   nothing.
2. The selector bytes resolve to no renderer, the text is empty, or slot
   `+0x04` of the renderer returns 0. Each of these draws nothing.
3. The filter is set to linear through `0x00CA4130`.
4. Position (0, 0) draws under the current matrix.
5. Any other position sets `T(position) * top`, draws at the origin and
   restores `top`. Each such text costs two matrix changes.

An arm that draws at an integer-truncated position exists for a stack whose
top entry is not a matrix. The stream loop always seeds the stack with a matrix,
so window streams do not reach it.

### PushTransform and PopTransform

STATIC. Context slots `+0x14` (`0x00559F10`) and `+0x18` (`0x00559F20`),
recorders `0x0054DC00` and `0x0054DDA0`. PushTransform holds a 4 by 4 matrix at
`+0x04..+0x43`. The recorder takes it from vtable slot 3 of the transform.

- Push (`0x00696E80`): `new = pushed * top` through `0x0042EDB0`. `new` becomes
  the device matrix and is pushed.
- Pop (`0x00696DF0`): removes the top entry. The entry below becomes the device
  matrix. If none is left, the device matrix becomes identity.

With the [row-vector convention](sqwt-render-transform.md#matrix), the last
pushed transform applies to a point first. The bottom entry is the accumulated
matrix of the context, so an extra pop loses the window position for the rest
of that stream. The next context sets its own matrix.

### PushColor and PopColor

STATIC. Context slots `+0x24` (`0x00559F70`) and `+0x28` (`0x00559F80`),
recorders `0x0054DC90` and `0x0054DD30`. PushColor holds a colour at
`+0x04..+0x10`.

Both execute functions only return the record size. They neither multiply nor
replace. The recorder does not apply the pushed colour to later records either.
The stream loop also rewrites `P+0x90` from the context colour before every
record (`0x008CE734..0x008CE755`).

### DrawingCommand

STATIC. Context slot `+0x38` (`0x0055A040`), recorder `0x0054E0D0`, constructor
`0x00555CE0`. `+0x04` is the payload length and `+0x08` the first payload
dword. Zero selects the timed hold described in the
[caret sequence](sqwt-tab-scroll-text-parts.md#plain-logwidget-caret-draw-sequence).
A nonzero value has no effect.

## Who records

STATIC. No recursive UI-thread walk records the tree. Redraw request
`0x0093B130` queues one element on a list of the client thread.

- An element whose `+0x135` bit 0 is clear is not queued. Bit `0x04` of `+0x190`
  is set instead.
- An element already queued is not queued twice.
- The element at global `0x01356E10` goes to the front. Any other goes to the
  back.

Drain `0x0093AEE0` copies the list, empties it, then visits the copy front to
back. An element whose `+0x135` bit 0 is clear and whose slot `+0x80` returns 0
is skipped and gets the same `+0x190` bit (`0x0093AFD9..0x0093AFF8`). For any
other element the drain takes the peer (`0x0093F880`), calls element slot
`+0x88` with it and ends with peer slot `+0x10`. A request made during the drain
waits for the next drain. An element without a peer is passed over
(`0x0093B003`). The order of this list does not affect the picture,
because each element fills only its own stream.

Slot `+0x88` of the primary element tables decides what is recorded.

| Function | Elements | Records |
|---|---|---|
| `0x00936DB0` | Control, ContentControl, Label, Window, TextBox and others | nothing. It sets the solid background property when a brush is present |
| `0x00776340` | FrameworkElement, icon controls and others | nothing |
| `0x009B9A60` | Image | one DrawImage or one DrawImageWithMask |
| `0x00955990` | TextBlock, ClockLabel, DateLabel, timer and PSN labels | one DrawText for each line |
| `0x00935D40` | ContentLabel | DrawText |
| `0x009BECD0` | HateIcon | one DrawText, x from `+0x150`, y at half the free height |
| `0x009C1C30` | TimerIcon | at most one DrawText, x and y at half the free width and height |
| `0x0097ABF0` | Caret | a PushColor, a PopColor, two rectangles and timed holds |
| `0x00974D90` | Grid and the Debug controls | DrawLine grid lines, only when byte `0x0135C3C8` is set |
| `0x00676B00` | MapScreenControl | nested transforms, images and text |

TextBlock and ContentLabel call `0x00936DB0` first (`0x009559D9`, `0x00935D89`).
TimerIcon records nothing when the 64-bit value at `+0x2E8` is zero or equals
the one at `+0x2D8` (`0x009C1CB1..0x009C1CD4`).

The background test in `0x00936DB0` compares brush lane 0 with the double at
`0x00FA2EE0`, which is -20000000.0. Equality skips the call.

STATIC. Image `0x009B9A60` records nothing when `+0x2AC` is negative. The
destination defaults to (0, 0, actual width `+0x1B4`, actual height `+0x1AC`).
The rectangle at `+0x2F0` replaces it when its width is positive. The source
has the same default and the rectangle at `+0x2C0` replaces it on the same test.
A nonnegative `+0x2B4` selects the masked command, with mask source `+0x2D8` and
a white colour. The plain command gets the same name twice, flag 0 and opacity
1.0.

STATIC. The Grid lines use a white pen of thickness 1. Byte `0x0135C3C8` lies in
zero-initialized data. Its one setter `0x00974B70` has no direct call and no raw
dword reference. INFERRED: ordinary play records no DrawLine through Grid. The
pen helper `0x0098B4B0` is called only by Grid.

STATIC. MapScreenControl pushes an outer translation (`0x00676D6D`), pushes a
second transform for its tiles (`0x00676F39`), pops it (`0x006770A5`), records
images and labels, then pops the outer one (`0x00677F04`).

### Brushes

STATIC. Rectangles, lines and brush text go through a brush table.

| Brush | Text | Rectangle | Line |
|---|---|---|---|
| SolidColorBrush `0x0106EC34` | `0x009A2E00` | `0x009A2E50` | `0x009A2E70` |
| FontColorBrush `0x01068D88` | `0x009A2EA0` | `0x009A2F60` | `0x009A2EE0` |

SolidColorBrush records one command with its colour and an all-zero edge colour.
FontColorBrush holds a Foreground at `+0x04` and an edge colour at `+0x14`. When
edge lane 0 is nonzero it records two rectangles: the full one in the edge
colour, then one inset by 1 pixel on each side in the Foreground. Its line does
the same only for a thickness of at least 3, with a second line 2 thinner. Both
text functions pass (10000.0, 10000.0) as the second pair of DrawText.

## Recorder

STATIC. Append `0x0054CCC0` copies the record to the staging vector at
R`+0x60`. Peer slot `+0x10` (`0x00559E60`) marks the end of a draw in bit `0x40`
of R`+0x5A`. The first append after that mark clears the staging vector, so a
redraw replaces the whole stream.

An empty redraw is marked for sending only if the previous stream was not empty.
One empty stream is then sent and removes the old picture. A new peer counts as
having an empty previous stream (`0x00553DC7`). The end mark itself does not
clear the staging vector. An empty redraw that follows a stream still waiting to
be sent therefore leaves that older stream in place, and it is sent.

The remaining peer slots set properties, not commands.

| Peer slot | Property | Operation |
|---|---|---|
| `+0x2C` | visible | `0x26` |
| `+0x30` | visual matrix | `0x03` |
| `+0x34` | local offset, truncated toward zero | `0x0E` |
| `+0x3C`, `+0x40` | texture reference add and remove | `0x0B` |
| `+0x44` | local colour | `0x00` |
| `+0x48` | solid background colour | `0x01` |
| `+0x4C` | clip, x and y truncated toward zero | `0x04` |
| `+0x50` | bounds, x and y truncated toward zero | `0x02` |
| `+0x8C` | move after a sibling | `0x0D` |
| `+0x9C` | Foreground and edge colour | `0x18` |
| `+0xA0` | peer to take text colours from | `0x28` |

Operation `0x01` with alpha 0 removes the background renderer. Any other alpha
installs one (`0x008CECDF..0x008CED98`).

## Hand-off between threads

STATIC. Interface update `0x005527A0` drains the redraw queue first
(`0x005527D1`), then flushes every peer in creation order through `0x0054E890`
(`0x00552841`). Flush sends the pending items of one peer in this order.

1. `0x22` selects the peer.
2. `0x26` with 0, if the peer is being hidden.
3. `0x27`.
4. The stream, in chunks of at most 0x78 bytes. `0x19` carries a chunk that is
   not the last. `0x1A` carries the last one. An empty stream sends one `0x1A`
   with no bytes.
5. Texture references `0x0B`, matrix `0x03`, clip `0x04`, six packet holders.
6. Text colour source `0x28`, local colour `0x00`, background `0x01`, bounds
   `0x02`.
7. `0x06`, `0x07`, `0x0A`, `0x05`, `0x0F`, `0x10`, `0x12`, `0x13`, then the
   global item `0x0C`, then `0x14` or `0x15`, `0x16`, `0x17`, text colours
   `0x18`, `0x1E`, `0x1F`, `0x20`.
8. Offset `0x0E`, `0x29`, move `0x0D`.
9. `0x26` with 1, if the peer is being shown.

A hidden peer is thus hidden before its other changes arrive and a shown peer
appears after them. A send that fails returns at once and leaves the remaining
items pending. Item `0x20` is the exception. Its failure keeps only its own bit
and the flush goes on (`0x0054F02E..0x0054F036`). A peer record with nothing
pending is freed on the second flush in a row that finds it idle
(`0x0054E8CA`, `0x00552846..0x00552861`). A record that has never had a pending
item takes one flush more, because its counter starts at 3 (`0x0054D585`).

STATIC. The [message route](sqwt-text-colour-lanes.md#peer-record-and-message)
ends in the ring named `scene packet` (`0x00F920E0`) at SceneThreadImpl
`+0x370`. The ring has these rules.

- A cell is 0xA0 bytes. A payload of at most 0x78 bytes is inline. A larger
  payload is a heap copy that the consumer frees (`0x004E9908`).
- Push `0x004E82A0` claims the tail with InterlockedCompareExchange. A cell state
  of 0 is free, 1 is full and 2 is being read.
- A full ring makes the sender loop on SwitchToThread (`0x004E8350`). Nothing is
  dropped.
- Consumer `0x004E9700` pops until the ring is empty, then runs the world update
  `0x0060C170`. The render entry `0x004E8900` runs the world draw `0x0060C1F0`.

STATIC. The stream has no second buffer on the scene side. The first chunk after
a completed stream clears W`+0x14` and W`+0x12E` (`0x008CEBE0`). Operation `0x1A`
resets the cursor W`+0x7C` and sets W`+0x12E` to 1. The draw skips a stream while
`+0x12E` is not 1. INFERRED: if a drain ends between two chunks of one stream,
that stream is missing from the next draw. The rest of the context still draws.

## Update pass

STATIC. `0x008CD700` runs on the tree before the draw. The desktop root is
updated by WindowActor slot 138 (`0x007F99B0`).

- Offset: with no matrix on the path, the accumulated offset W`+0x34` is the
  local offset W`+0x28` plus that of the parent.
- Matrix: otherwise W`+0x24` is `M_visual * T(offset) * M_parent`. The
  [render transform page](sqwt-render-transform.md#consoleicontray-push-icon-descendant-draw)
  owns this product.
- An identity visual matrix is ignored while the context holds no matrix
  (`0x008CD0B0`).

### Clip

STATIC. The local clip is at W`+0x40`, the computed clip at W`+0x58`. Each holds
integer x, y, width, height, an unbounded byte at `+0x14` and a set byte at
`+0x15`.

1. An all-zero clip is ignored until some other clip has been set
   (`0x008CD110`).
2. A negative width or height stores the rectangle (-10000, -10000, 10000,
   10000) as x, y, width, height (`0x008CF770`).
3. Any other clip is truncated to integers.
4. The computed clip starts as that of the parent (`0x008CD2B0`).
5. If a local clip is set, its four corners are transformed by the accumulated
   matrix or moved by the accumulated offset. Their axis-aligned bounding box is
   intersected with the clip of the parent (`0x008CC9F0`, `0x008CD260`,
   `0x008CF560`).
6. A negative result width sets x and width to 0. A negative height does the
   same for y and height.

A rotated element therefore clips to its bounding box. The root clip is the
viewport rectangle (`0x007F98D1..0x007F9973`). In the pass for windows attached
to actors, global `0x01355304` is 1 and every context gets an unbounded clip,
which disables the scissor.

INFERRED from rule 2: the rectangle ends at the origin of the element, so it
hides content at positive local positions.

### Cull

STATIC. `0x008CD430` runs only for a set, bounded clip outside the actor pass.
It joins the context bounds W`+0xF0..+0xFC` with the extents of the enabled
background renderers, transforms the box and intersects it with the computed
clip. A zero width or height sets W`+0x12F`.

A culled context skips its background, its stream and all its children, even
children that lie outside its bounds. The stream is not part of the test, so
text drawn outside the bounds does not keep a context alive. The join has one
quirk: it widens the box only when a renderer passes the right or bottom edge.
A renderer that reaches further left moves x without widening
(`0x008CD5A3..0x008CD5E7`).

## Draw pass

STATIC. `0x008CE7D0` draws one context and recurses. The whole subtree is
skipped unless W`+0x128` holds both of its bits and W`+0x12B` is nonzero. Bit
`0x02` is set by any received operation and bit `0x01` by the update pass.
W`+0x12B` is the visible byte. A context with an owner at W`+0x74` is also
skipped unless global `0x01355304` is 1 exactly when that owner is attached to
an actor (`0x008CE7D9..0x008CE7F9`).

1. Set the scissor from W`+0x58`.
2. Colour: W`+0x100` is the local colour W`+0x110` times that of the parent, per
   component and with no clamp. A root uses its local colour.
3. Text colours W`+0x80`: take those of the parent when the context has none of
   its own (W`+0x129` clear). If W`+0xE0` names a peer that is registered, take
   the colours of that context instead.
4. Set the device matrix from W`+0x24`, or from the accumulated offset.
5. Draw the enabled renderers at W`+0xC0`, `+0xC4` and `+0xC8` in that order.
   This needs alpha above 0, nonzero bounds and no cull.
6. If the context has its own text colours, copy them to W`+0x80`.
7. Run the command stream. This needs alpha above 0, a complete stream and no
   cull. Bounds of zero size do not stop it.
8. If W`+0x130` is set, project the corners of the bounds and pass two
   four-float vectors to an object of the nearest context in the parent chain
   that has an owner (`0x008CC430`, `0x0065DF00`). Operation `0x20` sets the
   byte (`0x008CF3A8`).
9. Draw the children in vector order, unless culled.

Step 5 comes before step 6, and step 3 does not take the parent colours when the
context has its own. A background renderer then sees the source colours of
W`+0xE0`, or else what the previous draw left in W`+0x80`. That is the own
colours of the previous draw, except in the first draw after they arrive. The
stream always sees the current own colours. Steps 5 and 7 test alpha but step 9
does not. Children of a transparent context are still visited, and their product
alpha is then 0 unless a component is not finite.

The stream loop `0x008CE530` starts at the cursor W`+0x7C` and advances by the
size each record returns. It ends at the end of the stream or when `P+0xC0` is
set by a timed hold. No record runs while the font manager global `0x0134E078`
is null (`0x008CE71B..0x008CE722`).

### Order of children and windows

STATIC. Child order is the vector order of the context. The
[sibling order rules](sqwt-keyframe-target-binding.md#renderer-child-order) give
it: ascending `SqwtDrawOrder`, and the latest last among equals. No z value takes
part in the draw.

Windows are children of the desktop context, so the same rule orders them. The
last child is drawn on top. This agrees with the
[hit order](../input/sqwt-pointer-route.md#hit-order-across-windows), which
starts at the highest draw order. A popup, tooltip or raised window is on top
only through its position in that vector.

STATIC. WindowActor has four frame methods.

| Slot | Function | Work |
|---|---|---|
| 135 | `0x007F9D00` | update windows attached to actors |
| 136 | `0x007F9D90`, a jump to `0x007F9740` | draw windows attached to actors |
| 138 | `0x007F99B0` | update the desktop tree at `+0x1A4`, no draw |
| 139 | `0x007F99D0` | draw the desktop tree, then the drag object |

STATIC. Slots 135 and 136 run in the actor walk of the priority 36 draw task,
through `0x007CDEC0`. The conditional
[second draw walk](world-draw-lists-and-scene-commands.md#the-second-world-draw-walk)
at priority 32 also reaches them. Slots 138 and 139 run in the walk of the
priority 73 task, through `0x007CDF10` (`0x004E8AB0 -> 0x0060C220 ->
0x007C9050 -> 0x007D3110`). Windows attached to actors are therefore drawn
before the desktop tree, with the
[plane fade](plane-fade-scene-record.md#draw-position) between them.

The drag object at `+0x1A8` is set by operation `0x23` (`0x007FA5C2`). Slot 139
draws its context once more after the whole tree, with no parent, at the given
position, with alpha 0.5 and the viewport as clip
(`0x007F9A5C..0x007F9BE7`). It is skipped when that context holds a matrix. Slot
139 does nothing unless the actor is the one at global `0x0134E06C` and has a
desktop tree (`0x007F99F7`, `0x007F9A1C`).

## Batching

STATIC. The 2D batcher keeps one mode at `0x01376490`.

| Mode | Primitive | Vertex stride |
|---|---|---|
| 0 | line | `0x1C` |
| 1 | screen quad | `0x14` |
| 2 | quad in the actor pass | `0x20` |
| 3 | masked quad | `0x1C` |
| 4 to 7 | glyphs | see the font pages |
| 8 | none | none |

`0x013764A0` is a pass mode, written through `0x00CA3DF0`. It is 0 for the
screen tree and 1 for windows attached to actors. Consecutive primitives share a
batch until one of these events.

- The mode changes.
- The texture changes (`0x00CBC6A0`). For masked quads, either texture changes
  (`0x00CBA210`).
- The batch would reach 0x30000 vertices.
- A matrix (`0x00CA3B20`) or a scissor (`0x00CA3C60`) is set, even to the same
  value.
- The filter (`0x00CA4130`) or the blend mode (`0x00CA4170`) changes.

Every context sets a matrix, so a batch never spans two contexts. A pushed or
popped transform and a text at a nonzero position also end a batch. The batcher
never reorders primitives.

STATIC. Screen quads (`0x00CBC910`) use the corners (x, y), (x + w, y),
(x, y + h) and (x + w, y + h) with no half-pixel offset. Texture coordinates are
the source texels divided by the texture size. Colour is packed by `0x00CB9640`.
The [quad programs and states](npcsay-backdrop-draw.md#states-and-programs) are
recorded elsewhere.

## Rules for a port

INFERRED. These rules follow from the sections above.

1. Keep a command list per element, not per window. A redraw replaces it whole.
2. Compose per context: `M = M_visual * T(trunc(offset)) * M_parent`, and
   `C = C_local * C_parent` per component without a clamp.
3. Clip with integer rectangles. Intersect the bounding box of the transformed
   local clip with the clip of the parent.
4. Drop a context with an empty visible box together with its subtree.
5. Draw background, then stream, then children in ascending draw order.
6. Within a stream use `M_push * M_top`, and ignore PushColor and PopColor.
7. Resolve the -20000000.0 colour sentinel at execute time, not at record time.

## Relation to other pages

- The [screenshot route](../input/screenshot-capture-route.md#the-2d-window-tree)
  records the byte that makes slots 136 and 139 skip their draw. Slot 138 does
  not test it, but it only updates.
- The [text colour page](sqwt-text-colour-lanes.md) owns the lane order of the
  text colours and the glyph backend that each pass mode selects.
- The [NpcSay page](npcsay-backdrop-draw.md#opacity-inputs) follows the Visual
  opacity into the local colour W`+0x110`, and owns the quad states.

## Open

- The second pair, the three vectors and the start time of DrawText were read
  as storage. Their use by the text renderer was not traced.
- The capacity of the message ring comes from a configuration lookup
  (`0x00443E40`, argument 5). The value was not read.
- Direct reference scans do not see a computed call to the setter of
  `0x0135C3C8`.
- Callers of PushColor other than Caret may exist, since peer slots are reached
  by indirect calls. The result at execute time does not depend on them.
- The six packet holders and the operations `0x27` and `0x29` were not followed
  to a visible effect. The use of the projected bounds of draw step 8 was not
  read.
- The relative timing of the UI flush, the scene drain and the draw in one
  displayed frame was not established.
- Shaders, gamma and final pixels are outside this page.
