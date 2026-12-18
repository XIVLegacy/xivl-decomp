# Target cursor visual source

Each TargetWidget allocates a cursor form and a nameplate form. Their
retained Window attachment requests use the actor identity and the
selector supplied by each form's StringData.Value0.

## Inputs and method

The input is retail 1.23b build 2012.09.19.0001. The PE32 x86 executable
`ffxivgame.exe` is 15996808 bytes with image base `0x00400000` and SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Addresses are VAs. Ghidra 12.1.4 via ghidra-cli 0.2.2, LLVM disassembly
and direct PE section reads establish the executable observations.
The installed `system/ingame/TargetCursor.form` has SHA-256
`fba765fc7e64521dde66c9a18b64f550d1b9e40fcb76241b8c16c728ce8ebf6a`.
The decoded markup has SHA-256
`d6483d86ced5748b394bf0f88fe3e3c21de05e8964edfa0ce3dc253b4e94dc39`.
Its root `Window_TargetCursor` supplies `EID_BODY_DYN` in StringData.Value0.
The installed `system/ingame/TargetCursorNameplate.form` is 1198 bytes,
SHA-256 `a902b51a9fd8ddb3ea172d6f15a52a69652b9d302f8838da1f5016c2d82e4904`.
The `xivl-tools` SQWT extractor yields 1190 bytes of markup, SHA-256
`a49c97694964704a5bc1e62c4d3df4f6218de28fa27e47dbe7f31f3f0587c6f5`.
Its root `Window_TargetCursorNamePlate` supplies `EID_NAME` in
StringData.Value0 and specifies a centered horizontal and bottom vertical
startup alignment for its 80 by 90 extent.
Its merged `system/ingame/TargetCursorNamePlate.tpl` decodes to 29720 bytes,
SHA-256 `7178fd90c2ad78eea63c2671ab00f687f263cf0aa1d193be8d9868939c64719d`.
It uses the `BOD_namePlate_target*` style family for its main, enemy,
party, sub and decided art.

## Forms and owner fields

| Locator | Static observation |
| --- | --- |
| `0x00F0C416..0x00F0C420` | Initializes `0x013376C0` from the form path at `0x00FA3494`, `system/ingame/TargetCursor.form`. |
| `0x00F0C476..0x00F0C480` | Initializes `0x01337770` from `0x00FA34D8`, `system/ingame/TargetCursorNameplate.form`. |
| `0x00564BEE..0x00564C0F` | Populates the corresponding loader handles at `0x0133781C` and `0x0133784C` when needed. |
| `0x00564C52..0x00564CBC` | Constructs the two 0xAC-byte children, stores them at cursor +0x18 and +0x1C, then calls `0x00564840` for each loader handle. The calls supply masks 2 and 8 respectively. |
| `0x00564CCD..0x00564D4B` | The shared pair instead uses the loader handles for LockonImage.form and LockonImageNameplate.form. |
| `0x00564840..0x005648FD` | Stores the mask at child +0xA0, constructs the form and retains its Window at child +0x6C. |
| `0x00564AAA..0x00564ACE` | Reads StringData.Value0 from that Window into child +0x18. |

## Attachment requests

The TargetWidget table at `0x00FA44EC` has slot 4
`0x00563BB0`. That function reads the current actor identity from cursor +4
and calls `0x00563AB0` for the children at +0x18 and +0x1C.
The child worker compares the new identity with its stored +0x0C and
returns on equality. Its changed, nonsentinel arm at
`0x00563B0D..0x00563B1F` passes the retained Window, actor identity,
selector at child +0x18, null optional offset and stored mask
to `0x0054AF00`. It then stores the identity and refreshes the child.

The DrawingToolContext cast in `0x0054AF00` conditionally calls
slots +0xB0 with the actor identity and optional offset, +0xBC with
the selector, and +0xB8 with the mask. The optional +0xC0 dispatch is
skipped for a null offset. For table `0x00FA28E4`, +0xBC selects
`0x0055A5A0` and stores the bounded selector at record +0x388.
The [ordinary peer route](damage-plate-numeric-presentation.md#conditional-root-and-scene-offset-consumer)
records the separate factory, queue and WindowActor association
conditions. On the active flush path, the selector dirty bit at
record +0x5A selects operation 0x1E with 16 bytes from +0x388.
Its handler at `0x007FA7F5..0x007FA831` can pass those bytes to
`0x0061F4F0` on WindowActor +0x140. The setter copies up to 15
characters and resets the cached selector index at +0x10 to -2.

## Cursor image and visibility options

The ordinary cursor child is constructed at `0x00564C5C..0x00564C62`
with flag `1` at child `+8`. The ordinary nameplate child at
`0x00564C9B..0x00564CA2` has flag `5`. The constructor `0x0055E910`
stores those flags at `0x0055E941`. It initializes `+0x8C` to zero,
`+0x8D` to one and `+0x94` to 0 for the cursor or 1 for the nameplate
at `0x0055E97B..0x0055E98E`. STATIC.

`_setTargetCursorImage` passes the requested image value to both
children through `0x005623E0`. The child entry `0x00561F10` returns
on an equal value and substitutes the prior `+0x9C` value for a zero
request (`0x00561F3F..0x00561F5F`). With child flag bit `1` set,
it writes visibility value `1` on five retained labels at
`0x00561F6A..0x00561F8F`. Image value 3 selects entry 2 in the table
at `0x0056226C`. The five-label lookup at `0x00564977..0x00564A19`
resolves the third UTF-16 entry at `0x0126EFA8` to
`Label_Target:Label_SubTargetScale` and stores it at child `+0x7C`.
The arm writes value `2` on that label at `0x0056205A..0x0056206B`,
then submits the command literal
`RaptureCommands.DisplaySubTarget` at `0x00562077..0x00562093`.
The command helper `0x00561E40` resolves the literal and submits it
with the child `+0x70` control's `+0xB4` subobject when present. The
setter stores the effective image at `0x00562242` and calls the child
refresh at `0x00562248`. The refresh has a second image-3 arm at
`0x00563048..0x00563080`. STATIC.

The refresh `0x00562E90` takes its show path when `+0x8D` is nonzero,
`+0x8C` is zero, the actor at `+0x0C` differs from `0xC0000000`, and
`+0x98` equals `+0x94` or is `2` (`0x00562EBF..0x00562F01`). Its
mask request at `0x00562F1D..0x00562F2D` ORs the child's base mask
with `0x200`. The refusal path at `0x00563300..0x00563313` calls the
alternate Window path and submits the base mask. `0x00563510` sets
`+0x8C` on the children and refreshes them. `0x005635F0` sets `+0x98`
on the ordinary pair and refreshes them. STATIC.

On the admitted DrawingToolContext route, `0x00548510` calls `+0xB8`,
which is `0x0055A580` in table `0x00FA28E4`. It stores the mask at
record `+0x35C`, sets the dirty byte at `+0x364` and marks the record
active. The [mask publication and handler](../actor/window-actor-anchor-producer.md#stock-nameplate-option-request)
can send operation `0x1B` to the selected WindowActor. For the ordinary
cursor the show path requests `0x202` and the refusal path requests `2`.
If delivered to that owner, both select the depth-linear scale family.
The floating nameplate's base mask is 8 (`0x00564CAF`). The shared OR at
`0x00562F23` requests `0x208` when that child takes the show arm.
Its bit `0x08` selects the `1.5 * P(d, 0.0075)` family and the same
camera tail as the centered child. The piecewise `P` and both scale
families are defined in [Context parent scale](../actor/window-actor-anchor-producer.md#context-parent-scale).
Both show masks select the [second retention stage](../actor/window-actor-anchor-producer.md#retention-filters-and-publication).
Delivery and actual viewport placement remain conditional. The show
comparison and the image value are separate inputs. STATIC.

## Active stance control

STATIC. The lookup at `0x00564A2E..0x00564A59` uses the ASCII
`IconControl_ActiveStance` at `0x00FA36C0` and retains the result at child
`+0x88`. In the refresh at `0x00563233..0x005632E1`, the stance update
requires that retained control and child flag bit 1. It passes visibility
value 2 only when `+0x90` is positive, the effective image at `+0x9C`
is 1 or 4 and the preceding actor predicate succeeds. Image 3 reaches
`0x005632D1`, which passes visibility value 0 to the same setter
`0x0093C2A0`. This is the stance control update for the ordinary cursor
child. The separate guide has its own producer.

## World Stretch cell submission

STATIC. After storing its anchor offset, the WindowActor producer loads
argument 1 at `0x007F8DD4` and passes it to `0x00CA3DF0` at
`0x007F9131`. The setter writes render-global `0x013764A0`. The
producer passes the [retained anchor and offset](../actor/window-actor-anchor-producer.md#retention-filters-and-publication)
to `0x00CA3E10` at `0x007F91CD`. That helper copies four float lanes
into `0x0130BBC4`.

The [selected 1-by-1 Stretch cell](sqwt-keyframe-target-binding.md#observed-effective-opacity-at-the-selected-skin-quad)
uses `0x00CA58A0`. With `0x013764A0` nonzero, the helper takes the
arm at `0x00CA5910`. A change to batch mode 2 requests vertex selector
5, pixel selector 1 and matrix selector 0 with the accumulated matrix
at `0x013764A8`. At `0x00CA5958..0x00CA595D` it submits the cell to
`0x00CBB1E0` with anchor `0x0130BBC4`. The position equations are shared
with the [world IconControl shader](sqwt-icon-control-textures.md#world-iconcontrol-projection).
This joins the retained WindowActor vector to the world cell input when
the cell draws under that context. Live context admission, placement at
the viewport edge and the final footprint remain open.

## Character attachment

When the associated WindowActor processes the selected actor as a
CharaActor, the [target producer](../actor/window-actor-anchor-producer.md#target-production)
passes the selector at WindowActor +0x140 to actor slot 91 through
`0x007CCAF0`. CharaActor slot 91 `0x007CCFC0` calls the guarded name
lookup at slot 21 and passes the returned index to slot 92
`0x007CCFF0`. A nonnegative index returns the selected attachment
matrix translation. A negative index requests the actor position
through slot 34. The same name resolver can also supply an ordinary
skeleton joint or the provider's CDevDefault before returning a
negative index.

### Installed standard player carriers

MEASURED. The carriers below are under `client/chara/pc/`. The model
scope is `c001` through `c010`, the same directory range as the
[standard player motion banks](../actor/locomotion-bank-census.md#ko-pose-entries).
The directory census does not establish character creation availability.

Use the [ElementId record layout and PWIB directory framing](../actor/nameplate-layout-and-attachment.md#installed-c001-example).
Read the first PWIB container and follow the physical RES slots.
For the model ElementId, use `[3,1,0]` for `c001` through `c009`
and `[0,1,0]` for `c010`. Each has member name `F00\elementId`.
The common bank uses `[3]` and member name
`template\elementid\template_pc`. Verify the little-endian
`0x00656C62` type word in the containing directory's RESOURCE_TYPE
member. Keep every nested view inside its parent and all record
arrays and names inside the typed member. The tables use absolute
file offsets and half-open payload ranges.

| Carrier | Bytes | Carrier SHA-256 | ElementId type cell | ElementId payload range |
| --- | ---: | --- | ---: | --- |
| `cmn/0001` | 113264 | `3f71c608e46d616e78883acd262190366085ef2bc587b8ae48cc4538f573c929` | `0x19C48` | `[0xD20,0x2AE7)` |
| `c001/skl/0001` | 54672 | `d90a756fc1cba6f03bb8dc102b367feb905b5e57a00d209ff4fccddaa17cd031` | `0xD2C0` | `[0x5B10,0x7D56)` |
| `c002/skl/0001` | 51280 | `527f5a0ef7453e1248ca2fd523fd5f6a1473ba23a3cf75800a073418fcfce599` | `0xC580` | `[0x5B10,0x6CD0)` |
| `c003/skl/0001` | 51824 | `c24dd9910fb054095e26e980732b601ad54d3a01cabb964ef349950e990e8ef2` | `0xC7A0` | `[0x5C80,0x6E40)` |
| `c004/skl/0001` | 51392 | `d297880a92ac6d137be12baa1eeb3ceb94060b105731f4376731799a8f4ab5e3` | `0xC5F0` | `[0x5C80,0x6E40)` |
| `c005/skl/0001` | 51424 | `04416e95fdec41ccb76ddf31f7b0dc598f44f53b9ccf0011033f669f73ef8793` | `0xC610` | `[0x5C80,0x6E40)` |
| `c006/skl/0001` | 51424 | `3cd2cc48950a021f2a76543b687c70d26570b5f4f79142af411e54a08b0c354e` | `0xC610` | `[0x5C80,0x6E40)` |
| `c007/skl/0001` | 51456 | `8558b8e65e778c6239146d78071fc847c0434b2f60ad8d88308bfbd87fccbf92` | `0xC630` | `[0x5B10,0x6CD0)` |
| `c008/skl/0001` | 53328 | `46d7a983e8be4215d2ea6d33cf7fa99d73ad61beda75df7c08a5c794d9826c06` | `0xCD80` | `[0x6310,0x74D0)` |
| `c009/skl/0001` | 50432 | `5a33c61b6acf8bb1ae54f2a5be2ff673e8f6c39965ce048fc86e6dcc6fb64e6f` | `0xC230` | `[0x5B10,0x6CD0)` |
| `c010/skl/0001` | 50064 | `633736c748e1c53ececef77f93306ec7ea7d93d1b9034de40f02b26022bab70c` | `0xB180` | `[0x4900,0x59C4)` |

A bounded Python 3 read of each fixed record and its two names yields
exactly one `EID_BODY_DYN` row at zero-based ordinal 6. Each row names
`n_hara` and has zero X translation and zero rotation on all axes.
The Y and Z columns are the IEEE 754 binary32 words from the
translation triple in local coordinate units.

| Carrier | Records | Record offset | Rotation offset | Translation Y | Translation Z |
| --- | ---: | ---: | ---: | ---: | ---: |
| `cmn/0001` | 121 | `0xE20` | `0x1CC8` | `0xBD03126F` | `0x3D23D70A` |
| `c001/skl/0001` | 139 | `0x5C10` | `0x6CF8` | `0xBD03126F` | `0x3D23D70A` |
| `c002/skl/0001` | 71 | `0x5C10` | `0x6478` | `0xBBA3D70A` | `0x3CE56042` |
| `c003/skl/0001` | 71 | `0x5D80` | `0x65E8` | `0x3CCCCCCD` | `0x3D1374BC` |
| `c004/skl/0001` | 71 | `0x5D80` | `0x65E8` | `0x3CF5C28F` | `0x3CF5C28F` |
| `c005/skl/0001` | 71 | `0x5D80` | `0x65E8` | `0x3D3020C5` | `0x3CCCCCCD` |
| `c006/skl/0001` | 71 | `0x5D80` | `0x65E8` | `0x3D3020C5` | `0x3CCCCCCD` |
| `c007/skl/0001` | 71 | `0x5C10` | `0x6478` | `0x3B83126F` | `0x3D656042` |
| `c008/skl/0001` | 71 | `0x6410` | `0x6C78` | `0x3C343958` | `0x3CFDF3B6` |
| `c009/skl/0001` | 71 | `0x5C10` | `0x6478` | `0xBD03126F` | `0x3D23D70A` |
| `c010/skl/0001` | 67 | `0x4A00` | `0x51E8` | `0x3CF5C28F` | `0x3CF5C28F` |

Each model carrier has one `SEDBSKL ` member in its first PWIB
container. Its physical path is `[3,0]` for `c001` through `c009`
and `[0,0]` for `c010`, with type word `0x00736B6C`. The SKL
record array and bounded name pool resolve one exact `n_hara`
at joint ordinal 1, with parent ordinal 0. That row begins at
`0x15B0` for `c001` through `c009` and `0x230` for `c010`.

| Model | SKL type cell | SKL payload range | SKL joints |
| --- | ---: | --- | ---: |
| `c001` | `0xD3E8` | `[0x14B0,0x5A44)` | 95 |
| `c002` | `0xC6A8` | `[0x14B0,0x5A44)` | 95 |
| `c003` | `0xC8C8` | `[0x14B0,0x5BB8)` | 97 |
| `c004` | `0xC718` | `[0x14B0,0x5BB8)` | 97 |
| `c005` | `0xC738` | `[0x14B0,0x5BB8)` | 97 |
| `c006` | `0xC738` | `[0x14B0,0x5BB8)` | 97 |
| `c007` | `0xC758` | `[0x14B0,0x5A44)` | 95 |
| `c008` | `0xCEA8` | `[0x14B0,0x6250)` | 106 |
| `c009` | `0xC358` | `[0x14B0,0x5A44)` | 95 |
| `c010` | `0xB2A8` | `[0x130,0x4838)` | 97 |

STATIC. The [ordinary provider ordering](../actor/nameplate-layout-and-attachment.md#installed-c001-example)
collects bank 0 before bank 1 and builds the provider list in reverse.
When the common and selected model tables are both admitted, the
model table's matching row precedes the common table's row. The
installed model offsets vary across the directory range. Other
model banks and auxiliary providers are outside this census.

These records supply local offsets to the [joint transform composition](../actor/nameplate-layout-and-attachment.md#from-joint-space-to-the-nameplate-input).
The active actor, winning provider, animated joint matrix, optional
second-actor contribution and final screen position remain runtime
conditions.

## Image arms and installed pieces

STATIC. The image setter `0x00561F10` and the refresh `0x00562E90` share one
arm per image value 1 through 7. Each child reads five retained labels from
the table at `0x0126EFA0` (five pointers to UTF-16 paths) into child `+0x74`
through `+0x84` at `0x00564977..0x00564A19`. The setter returns with no arm
when the request equals the stored `+0x9C` (`0x00561F4C`), and a zero request
takes the stored `+0x9C` (`0x00561F54..0x00561F58`), as in
[Cursor image and visibility options](#cursor-image-and-visibility-options).
An effective image outside 1 through 7 leaves the five labels at value 1 and
runs no arm. A zero request reaches that case only when the stored `+0x9C` is
itself outside 1 through 7, such as the constructor's `0xFFFFFFFF`. The equal
check runs against the raw request, so a repeat of the same nonzero image
replays no arm, while a zero request with a stored image 1 through 7 replays
that arm. The jump tables are
`0x0056226C` for the setter and `0x00563338` for the refresh, and their seven
entries agree.

| Image | Label path and child slot | Display command (ASCII, `RaptureCommands.`) |
| ---: | --- | --- |
| 1 | `Label_Target:Label_MainTargetScale` at `+0x74` (`0x00FA3530`) | `DisplayMainTarget` (`0x00FA36F0`) |
| 2 | `Label_Target:Label_MainTargetDecided` at `+0x78` (`0x00FA3578`) | `DisplayMainTargetDecided` (`0x00FA3714`) |
| 3 | `Label_Target:Label_SubTargetScale` at `+0x7C` (`0x00FA35C8`) | `DisplaySubTarget` (`0x00FA3740`) |
| 4 | `Label_Target:Label_EnemyTargetScale` at `+0x80` (`0x00FA3620`) | `DisplayEnemyTarget` (`0x00FA3764`) |
| 5 | the `+0x78` label | `DisplayEnemyTargetDecided` (`0x00FA3788`) |
| 6 | `Label_Target:Label_PartyTargetScale` at `+0x84` (`0x00FA3668`) | `DisplayPartyTarget` (`0x00FA37B4`) |
| 7 | the `+0x78` label | `DisplayPartyTargetDecided` (`0x00FA37D8`) |

Every arm writes visibility value 2 on its label and submits its command
through `0x00561E40`. A child with flag bit 1 clear and bit 2 set runs only
image 1, and its command is `RaptureCommands.DisplayLockonImage`
(`0x00FA3804`). The
setter and the refresh both end by storing the image at `+0x9C`, and the
refresh then re-enters `0x00562E90`.

The refresh runs the label and command arms only when the retained Window's
byte at `+0x158` is not 2 (`0x00562F0A..0x00562F15`, `0x00562F35`). INFERRED
from the [modal blocker scan](../input/sqwt-pointer-route.md#modal-block), which requires byte 2 at `+0x158`
for an eligible visible Window, that value 2 means the Window shows: a child whose Window already shows keeps its labels and
storyboard when its actor changes, and a child that was hidden replays the
command on its next show.

The show gate at `0x00562EBF..0x00562F01` needs all of the following.
`+0x98` equals `+0x94` or 2, `+0x8D` is nonzero, `+0x8C` is zero and the actor
at `+0x0C` differs from `0xC0000000`. The constructor `0x0055E910` stores
zero at `+0x8C`, one at `+0x8D`, the caller's 0 or 1 at `+0x94` and
`0xFFFFFFFF` at `+0x90`, `+0x98` and `+0x9C` (`0x0055E975..0x0055E99A`). A
fresh child therefore fails the gate until a store reaches `+0x98`. The only
store found on a cursor's own children is `0x005635F0` (slot 7 of the table
`0x00FA44EC`), which writes its argument to `+0x98` of both children of one
cursor and refreshes them. The sync below also stores it on the two shared
children.

The `+0x8C` writer `0x00563510` has one caller, `0x0075F070` at `0x0075F0CC`,
which walks the cursor vector at `+0xA8` of the desktop object and passes one
byte to each cursor. `0x0075F070` has three callers. `0x006E5340` is
registered in the native table builder `0x00739720` beside the string
`_setAllTargetCursorMask` (`0x00FD7080`) and passes its Lua boolean. `0x006E6F60`
passes 1 (`0x006E7018..0x006E701C`) and is registered in `0x0073B7F0` beside
`_aimCameraTutorial` (`0x00FD72C0`). `0x006E7050` passes 0 (`0x006E70EE..0x006E70F2`)
and is registered in `0x0073B940` beside `_cancelAimCameraTutorial`
(`0x00FD72D4`). The hold byte is therefore also set by the camera tutorial
pair, not only by the script mask.

### Display mode sync

STATIC. The per-frame `TargetElement` update `0x00563E60` (see the
[distance release](../net/target-lock-decide-senders.md#the-distance-release),
step 5) continues at `0x0056413E` with a display mode sync. It reads
`0x004B5140` on the object `0x004D73C0` returns for `+0x7C` (the container
base plus `0x17430`). `0x004B5140` calls `0x00443E40` with the constants 2,
`0x11` and a default of 2, so the mode is the stored value of that setting and
2 when none is stored. A value different from the one cached at `+0xBC` takes
the loop at `0x00564162..0x005641AD`, which calls slot 7 of each cursor in the
vector with the mode (`0x005641A2`, `+0x1C` of its vtable). Only when that loop
called slot 7 on at least one non-null cursor (flag set at `0x005641A8`, tested
at `0x005641B2`) it then stores the mode at `+0x98` of the two shared children
`0x0133728C` and `0x01337290`, each only when non-null, refreshes them with
`0x00562E90` and stores the mode at `+0xBC` (`0x005641B9..0x005641E5`). The constructor stores `0xFFFFFFFF` at `+0xBC` (`0x00566975`), so the first
frame applies the mode. Mode 0 passes the centered cursor child (`+0x94` 0),
mode 1 passes the floating nameplate child (`+0x94` 1), and mode 2 passes
both mode checks.

The [GameConfig registration](https://github.com/XIVLegacy/xivl-client-structs/blob/ca9e160327fda9f69b2da317650a683c166aadc3/docs/user-config-store-contract.md#group-2-lua-group-3)
identifies group 2/key `0x11` as the `target_cursor_type` record, with
registered default 0 and range 0 to 2. The getter's 2 is its fallback when
the record is unavailable. The shipped [Target Settings work mapping](https://github.com/XIVLegacy/xivl-client-scripts/blob/5597e3ace51e17e7d81c20741a594e45187012e4/docs/config-target-widget-contract.md#desktop-work-mapping)
writes the same record as Lua group 3/key 18 from work 32. A, B and C
request mode 0, 1 and 2 respectively.

The caller of slot 4 `0x00563BB0`, which
sets the child actor at `+0x0C` through `0x00563AB0`, is not in this routine
and is untraced.

### Installed pieces

MEASURED. The decoded `system/ingame/TargetCursor.tpl` (28826 bytes, SHA-256
`dc2334014ce3a4e2d9521d80c55b09d1be39fa5f4b7e6d5304042cd3ea6ee1e0`) defines
`Label_MainTargetScale`, `Label_EnemyTargetScale`, `Label_PartyTargetScale`,
`Label_SubTargetScale` (each 48 by 48 over a rotator `Label_MainTarget`,
`Label_EnemyTarget`, `Label_PartyTarget` or `Label_SubTarget` and two copies of
the Border at 120 and 240 degrees) and `Label_MainTargetDecided` (160 by 160
with three 20 by 80 Canvas copies of one Border at 0, 120 and 240 degrees,
Border `Top` 54). The Borders use the styles `Target_main`, `Target_enemy`,
`Target_party`, `Target_sub` and `Target_main_decided`.

The decoded `system/ingame/TargetCursor.sd.tpl` (13742 bytes, SHA-256
`349ba484f73fc1134d5b714120c962f64614c92c94ace506ebc5201a4281a3a2`) defines
only the main, sub and decided labels and has no enemy or party label, trigger
or style. It does carry 8 `CommandTrigger` rows and the styles `Target_main`,
`Target_sub` and `Target_main_decided`. A lookup of the enemy or party path in that template, and
what `0x0093C2A0` does with an absent label, is untraced. Which template the
loader selects for the cursor form is not established here.

The `CommandTrigger` rows of the HD template, for each Display command: the
scale label runs ScaleX and ScaleY from 2 to 1 and VisualOpacity from 0 to 1
over 0.15 s, and the rotator runs AngleZ from 0 to 360 over 1 s forever
(`DisplayMainTarget`, `DisplayEnemyTarget`, `DisplayPartyTarget`,
`DisplaySubTarget`). A Decided command runs `Label_MainTargetDecided`
VisualOpacity from 0 to 1 and each Border's `Canvas.Top` from 44 to 28 over
0.15 s, and scales its kind's own scale label from 1 to 2 and VisualOpacity
from 1 to 0, with the completion command `SQWTDesignCommands.StopRotate<Kind>Target`
which stops that kind's Display storyboard. The `Hide`, `Close` and Hide
Decided commands run the reverse timelines. The Display and Hide commands of
the three Decided rows are the only triggers that reference
`Label_MainTargetDecided` and its three Borders. The Display Decided storyboards
also run a `VisualOpacity` pulse on `Label_MainTargetDecided` from 1 to 0.35,
auto-reversing over 0.5 s and repeating forever.

MEASURED. The installed `common/default.skin` (141959 bytes decoded, SHA-256
`929e65e9d5f191292d9b044e3e659ba115f18f6b3d8a82894046a7c75cbcad5a`) defines
for each of `Target_main`, `Target_sub`, `Target_enemy` and `Target_party` an
AnimationSkin of four 44 by 20 CellSkins over the Sequence
`Label start`, frames of 100, 100, 100 and 200 ms and `Goto start`. The
`common/default.style` rows with the same names bind every state to that skin.
`Target_main_decided` is one 20 by 36 CellSkin at `820,861`.

| Skin | Frame 1 | Frame 2 | Frame 3 | Frame 4 |
| --- | --- | --- | --- | --- |
| `Target_main` | `134,306` | `408,734` | `500,741` | `722,736` |
| `Target_sub` | `454,734` | `866,731` | `0,738` | `260,736` |
| `Target_enemy` | `46,748` | `92,748` | `768,747` | `144,744` |
| `Target_party` | `912,749` | `306,746` | `362,733` | `546,741` |

### Floating display storyboards

MEASURED. The decoded `TargetCursorNamePlate.tpl` identified above defines
the following groups under the `RaptureCommands.Display<Kind>Target` and
`RaptureCommands.Display<Kind>TargetDecided` command triggers. Each repeating
group contains two forward tracks. Its first track lasts 300 ms with To
SlowDown 0.8. Its second begins at 300 ms and lasts 300 ms with To SlowDown
0.3. The group has `RepeatBehavior=Forever`. The children have no repeat or
AutoReverse attribute. The [group clock](target-bar-enmity.md#conditional-loopanime-group-clock)
describes the matching sequential repeat shape.

| Group | Kinds | Property | Values at 0, 300, and 600 ms |
| --- | --- | --- | --- |
| `<Kind>MoveAnime_Start` | Main, Enemy, Party, Sub | `Label_<Kind>Target.Canvas.Top` | 0, 10, 0 |
| `<Kind>BlinkAnime_Start` | Main, Enemy, Party, Sub | `Border_<Kind>TargetStatus_2.VisualOpacity` | 0, 1, 0 |
| `<Kind>DecidedBlinkAnime_Start` | Main, Enemy, Party | `Border_DecidedTargetFlame_Glare_2.VisualOpacity` | 0, 0.6, 0 for Main, 0, 0.5, 0 for Enemy and Party |

The finite `<Kind>TargetAnime_Start` group first supplies a 0 to 1
`VisualOpacity` track on `Label_<Kind>TargetScale` with zero BeginTime and
omitted Duration. The `Border_<Kind>TargetFlame_Glare.VisualOpacity` then
runs 0 to 1 over 100 ms with no easing attributes, followed by 1 to 0
over 200 ms from 100 ms with To SpeedUp 0.8.

The finite `<Kind>TargetDecidedAnime_Start` group selects the matching
`BOD_namePlate_target<Kind>_3` style on `Border_DecidedTargetStatus_3` and
sets `Label_MainTargetDecided.VisualOpacity` from 0 to 1 with omitted
Duration. In markup order, `<Kind>DecidedGlareAnime_Start` declares these
tracks. The timed tracks have To SlowDown 0.8 and no BeginTime attribute.

| Target | Property | From and To | Duration |
| --- | --- | --- | --- |
| `Label_DecidedTarget` | `RenderTransform.ScaleX` and `ScaleY` | 1 to 1 | omitted |
| `Border_DecidedTargetFlame_Glare` | `RenderTransform.ScaleX` and `ScaleY` | 0.85 to 0.85 | omitted |
| `Border_DecidedTargetFlame_Glare` | `VisualOpacity` | 0 to 1 | omitted |
| `Border_DecidedTargetFlame_Glare` | `VisualOpacity` | 1 to 0 | 300 ms |
| `Border_DecidedTargetFlame_Glare` | `RenderTransform.ScaleX` and `ScaleY` | 0.85 to 1.25 | 300 ms |
| `Label_DecidedTarget` | `RenderTransform.ScaleX` and `ScaleY` | 1 to 0.85 | omitted |

Main, Enemy and Party each have a Hide trigger with an omitted-duration
opacity track on the ordinary scale label. Its completion sends
`SQWTDesignCommands.StopLoop<Kind>Target`, whose trigger stops that kind's
reveal, motion and pulse groups. Close for those three kinds and Sub sets the opacity of
the corresponding scale label to zero with omitted Duration and completes with
`ApplicationCommands.Close`. Each Hide Decided trigger sets
`Label_MainTargetDecided.VisualOpacity` to zero with omitted Duration and has stop actions
for all three corresponding decided groups. These observations describe
the decoded trigger markup.
