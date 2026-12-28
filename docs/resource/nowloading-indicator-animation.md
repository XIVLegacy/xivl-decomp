# NowLoading indicator animation

The standard NowLoading form selects a six-cell AnimationSkin for its icon.
Each cell holds for 100 ms under the shared skin clock. The native loading
object's separate 33-ms timer requests root opacity and can finish a loading
wait. Neither the icon's frame nor a visible form proves arrival readiness.

## Sources and method

The executable is retail 1.23b `ffxivgame.exe`, build
`2012.09.19.0001`, PE32 x86, image base `0x00400000`, size `15996808`,
SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Native locators are VAs. Ghidra CLI located the selected constructor and
callbacks. LLVM objdump and PE section mapping checked their instructions.
The shared skin parser, clock, renderer and lifetime rules below are existing
tracked observations from the same executable.

The installed files are relative to `client/sqwt/`. The four SQEX carriers
were decoded in memory with `xivl-tools:tools/blowfish.py` using the original
basename key. Re-encryption and hashes qualify the selected documents.
GTEX header fields were read with the
[native loader's big-endian widths](gtex-pwib-loader.md#gtex).
No retail process or captured visible frame supplied these observations.

| File | Stored bytes | Stored SHA-256 | Decoded bytes | Decoded SHA-256 |
|---|---:|---|---:|---|
| `system/common/NowLoading.form` | 1630 | `0e1bba165eff32acaf301e224b750ce2647e5c8f119594338b70621b77a2cafb` | 1622 | `bb4a0d5b9fe91f4ddaf3c2a4e9049a1e2aa2f4541156fca3c94a51063752ba3c` |
| `system/common/NowLoading.tpl` | 453 | `a0bbf99ae51062dbd2aafb840a6dc0e9da1e3e1ec01dd58e5c6d69178d8f67f9` | 445 | `14054864424eb0c7053fcb65239d707b2ab409bc6abb6d47d702373ecce20319` |
| `system/common/default.style` | 36125 | `a81675ab482b8db70619745f796d7dadc21099b9347c6660f2593bc90b42545b` | 36117 | `d4da6f66c10ac56b280aee36d51d83def52a5db39885b99ab670f264c18745f0` |
| `system/common/default.skin` | 19165 | `38cce8fbb6a56e5e15c57d1fdbda0589f0ab270ea4c8ed349112c1e209d1f00e` | 19157 | `a2e3d97183c4aaddc0b7103337a54cdf2b6c31721925b3a4ccf779235d94ba9a` |

## Selected standard Label and Frame

OBSERVED. `Window_NowLoading` selects
`system/common/default.style`, style `WIN_null`, Background
`#ff000000`, Focusable `False` and DragMode `NoDrag`. It merges
`system/common/NowLoading.tpl`. `Grid_1` declares Margin `5%`.
Its child `Grid_NowLoading` aligns Right and Bottom and has three Auto
columns.

`Label_NowLoading_Icon` occupies column 1. It declares
Template `ControlTemplate_Label_NowLoading`, SqwtStyle `LAB_nowLoading`,
Margin `0,0,6,0`, HorizontalAlignment `Left`, VerticalAlignment `Center`
and IsHitTestVisible `False`. Neither this Label nor its selected template
declares a Width, Height or local Visibility value.

The selected ControlTemplate targets Label and contains only three Setters:
RenderTransform `ScaleTransform`, RenderTransform.ScaleX `1.001` and
RenderTransform.ScaleY `1.001`. It adds no visual child, ContentPresenter,
trigger or animation. These are declarations of the Label's transform,
not a second animated object. The
[ScaleTransform route](sqwt-render-transform.md#scaletransform-object)
qualifies the native matrix and its independent center/origin inputs.

The same form's column-2 `Label_NowLoading_Text` supplies Content
`@100230`, FontSize 14, FontStyle Italic, FontType 0 and style `LAB_null`.
Column 0 contains the initially empty `TextBlock_Debug`, with right Margin
8 and no hit test. The icon is distinct from both text controls.

OBSERVED. `system/common/default.style` names
`system/common/default.skin` as its Source. In its Label group,
`LAB_nowLoading` has one Frame part. SkinNormal, SkinHover, SkinActive,
SkinDisabled and SkinFocused all select skin `LAB_nowLoading`.
SkinAnchored and SkinReserved select `NULL`.

The [Label Frame condition path](sqwt-number-input-button-frames.md#explicit-label-frame-condition)
records the Label table, retained condition, drawing-peer forwarding and
RenderSkin condition store. It links the
[renderer row selection](action-menu-timer-icon-style.md#conditional-initial-toggle-skin),
where style group and condition are separate indices. These shared rules
qualify a selected Label Frame. They do not establish this form's actual
current condition or attachment. All five ordinary non-NULL conditions in
the selected style lead to the same animation.

## Six-cell loop and installed atlas

OBSERVED. AnimationSkin `LAB_nowLoading` declares HitMargin 2. Its sequence
starts with Label `Start`, visits `LAB_nowLoading_1` through
`LAB_nowLoading_6` in that order, each with Time 100, then has an uncounted
Goto `Start`. It declares no Scroll, blank Frame or counted Goto.
Every selected CellSkin declares Cells `1,1` and HitMargin 2 and contains
one Stretch cell. Their rectangles are source `(x,y,width,height)` values:

| Frame | CellSkin | Source rectangle | Time |
|---:|---|---|---:|
| 1 | `LAB_nowLoading_1` | `(194,166,32,28)` | 100 ms |
| 2 | `LAB_nowLoading_2` | `(126,166,32,28)` | 100 ms |
| 3 | `LAB_nowLoading_3` | `(160,166,32,28)` | 100 ms |
| 4 | `LAB_nowLoading_4` | `(478,112,32,28)` | 100 ms |
| 5 | `LAB_nowLoading_5` | `(228,166,32,28)` | 100 ms |
| 6 | `LAB_nowLoading_6` | `(472,180,32,28)` | 100 ms |

The CellSkins group names `system/common/default.dds` as Source.
The [skin texture filename route](sqwt-skin-texture-filename.md) owns
the separate platform filename and texture-resolution conditions.
Installed sibling `system/common/default.win32.gtex` is `1048608` bytes,
SHA-256
`24b2314ef0a13e3717dd3d582a604a94e36fd42a3c4e76bbd72cb8150d02f20c`.
Its GTEX header declares format index 4, one mip, flags 0, width and
height 512, depth 1, surface-table base 24 and source-data base 32.
The single surface has relative offset 0 and encoded size 1048576.
Every selected crop fits that surface.

STATIC with the installed declarations. The
[AnimationSkin parser and clock](sqwt-animation-skin-clock.md#sequence-records-and-timing)
parse Frame Time through `_atol`, select the named CellSkin and use
`timeGetTime` milliseconds. An uncounted Goto returns to the stored Label
ordinal. The selected six holds have a nominal duration sum of 600 ms.
This is not a guaranteed visible 600-ms cycle. On the tracked positive-Time
path, an expired sample advances one frame and resets the epoch from the
current clock. A delayed visit holds the previous frame longer and does
not skip frames to match a modulo-600 timeline. The next Frame is held
unless its whole 100 ms passes between the worker's subsequent clock reads.

The [draw worker and minimum](sqwt-animation-skin-clock.md#border-minimum-and-drawing)
sample the shared AnimationSkin worker. Measurement has its own temporary
state map, so measuring the first CellSkin does not seed the drawing epoch.
The [RenderSkin lifetime](sqwt-animation-skin-clock.md#renderskin-lifetime)
owns the draw state map per renderer. A retained renderer may retain its
phase. Show/Hide alone does not prove creation of a fresh renderer or a
reset to frame 1.

INFERRED, conditional on the matched Label Frame and current texture being
admitted. The sequence can draw each installed crop without changing the
Label's source-cell dimensions. The template requests the small 1.001 scale
on both axes. Final destination bounds still depend on arrangement,
HitMargin, effective transform origin, ancestor transforms, clipping and
viewport scale. This page does not equate the declared source rectangle
with a 32-by-28 physical-pixel draw.

## Separate native opacity timer

The [NowLoading current-form and timer contract](../net/seam-layout-staging.md#loading-timer-or-fade-completion)
owns N at the container's current `+0x175A4`, its form-completion byte
`N+0x34`, loading count `N+0x21C`, retained tick pair `N+0x220/+0x224`
and separate wait byte `N+0x228`. Completion is not proof of attachment,
Shown delivery, a draw or arrival stage 6.

STATIC. On the admitted positive-count, nonzero request arm,
`0x0056A5F0` records `GetTickCount`, resets its TimerEx to due 0 and
period 33 ms, calls shared Show and requests root VisualOpacity zero.
It does not request an icon frame. Its reused-positive-count/second-argument-1
arm skips new setup, as the linked contract records.

Timer callback `0x0056A850` receives T=`N+0x1B8`. After its form-completion
gate and elapsed calculation, the positive-count arm at
`0x0056A873..0x0056A8D9` derives elapsed seconds and requests a value
clamped to 1 only after the result exceeds 1. It also stops the timer and
clears `N+0x228` there. The nonpositive-count arm at
`0x0056A8DE..0x0056A948` derives `1 - elapsedSeconds`. A result below zero
becomes zero, stops the timer, clears `N+0x228` and calls `0x00921F30`
on the retained Window at `0x0056A943`.

Both arms converge at `0x0056A94B..0x0056A95C` and request the float
through `0x009402C0`, with trailing operands `0,1`, on the current
Window from `[N+0x1B4]+0x2C`. That setter's descriptor `0x0135988C`
is [VisualOpacity](character-creation-camera-elements.md#world-crowding-marks).
These native writes affect the loading surface, not the six-frame skin's
sequence index or epoch. GetTickCount opacity timing and timeGetTime skin
timing use separate retained state and callback paths.

The form-completion handler `0x0056A7F0` also requests
IsHitTestVisible false at `0x0056A803` and SqwtDrawOrder 1.0 at
`0x0056A81C`. The
[draw-order setter](../input/sqwt-pointer-route.md#plain-window-draw-order-writes)
owns that separate Visual property. A selected draw-order request does not
prove that this Window is attached or topmost in a current Desktop.

STATIC. Native code requests higher orders on other elements. The software mouse
cursor and the `Sqwt::Input::AnchorElement` get
[200.0](plane-fade-scene-record.md#draw-position) (`0x004DC35C..0x004DC374`).
Order 1.1 (`0x00FEB19C`) is requested at `0x0086C941`, `0x0087A00A`,
`0x0088D463` and `0x0088DB6E`, for the world selection help, patch dialog base,
waiting window and boot dialog. Order 1.5 (`0x00FA2CB4`) is requested at `0x0054A55F` for the
candidate list. This list is not complete, and orders set by scripts were not
surveyed in full.

INFERRED, for an attached form. It is drawn over the
[plane fade](plane-fade-scene-record.md#draw-position) and over windows that
keep the initial draw order 0, and under the software mouse cursor.

## Reproduction and visible boundary

Verify the five installed file identities and decode the four SQEX documents
using their original basenames. Match the form's Label, its typed template,
Label style Frame and six referenced CellSkins. Check the label/Goto order,
each Time, HitMargin, Stretch mode and crop bounds. Read the native selected
opacity and setup intervals above against mapped PE bytes. Reuse the shared
skin parser, clock, minimum, draw and renderer-lifetime locators for the
conditional playback interpretation.

The closed visible scope is the selected icon's six-cell playback in a
current admitted NowLoading form, with independently supplied drawing visits
and current renderer lifetime. Actual initial phase, timer cadence, texture
residency, inherited opacity, physical dimensions, ordering against other
surfaces and delivered native Show/Hide remain conditions. An animated icon
does not establish a completed loading wait, current layout publication,
server acknowledgement or arrival-stage advancement.
