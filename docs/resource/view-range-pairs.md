# Near and far view range pairs

This page records what the two near and far pairs of the renderer control, their
values outside a cut, and how the cut clips
[RaptureCameraClipOnOffClip](cut-actor-utility-clips.md#rapturecameracliponoffclip)
and
[RaptureCameraNearFarClip](rotation-basis-and-camera-quake.md#near-and-far-clip)
reach them. The range getters are on
[background visibility](../actor/background-visibility.md) and the object test
is on [floor model visibility](floor-model-visibility.md).

## Artifact and method

Input: retail 1.23b `ffxivgame.exe`, 15,996,808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs. The observations use `ghidra` CLI disassembly,
decompilation and cross references, direct PE reads, and read-only parses of
the files of one install with the same executable. No client ran.

STATIC is read from instructions or file bytes. OBSERVED is a count or range
over that install. INFERRED joins such facts. UNKNOWN is not established.

## The pairs

| Pair | Near | Far | Value outside a cut |
| --- | ---: | ---: | --- |
| First | `+0x950C4` | `+0x950C8` | 0.1 and 2000.0 |
| Second | `+0x950BC` | `+0x950C0` | 50.0 and 10000.0 |

STATIC. The offsets are in the renderer object of size `0x95170` built by
`0x00C28240`. The clip setters (`0x0060F1E0`, `0x0060F240`) and the background
readers (`0x006247B0`, `0x00624820`) take their actor's `+0x114` object and call
the same virtual `+0x18`, which for RaptureWorld is `0x0060D4C0` and returns that
renderer. INFERRED: both actors hold the one RaptureWorld, whose constructor has
one call site (`0x004E85CC`).

STATIC. The first float is near and the second far, by the arguments of the
perspective builder `0x007DF8C0` (`0x00C28E91..0x00C28F12`). The renderer
constructor writes 0.1, 2000.0, 100.0 and 10000.0
(`0x00C284D8..0x00C28510`), and the world constructor then writes 50.0 and
10000.0 to the second pair (`0x0060CB7C..0x0060CBA3`).

## Depth planes of the draw layers

STATIC. While renderer byte `+0x8DEA` is nonzero, the main draw `0x00C28B80`
copies the current projection twice and replaces the four z and w terms with
those of a perspective built from a pair (`0x00C28E7F..0x00C29066`). Field of
view and aspect stay those of the camera. Each layer is drawn with one of the
copies (`0x00C2918A..0x00C291B1`). The world constructor sets the byte to 1
(`0x0060CB8B`), and no code that clears it afterwards was found.

STATIC. The pair of a layer is byte `+0x0D` of its descriptor in the table at
`0x00FE6008`:

| Pair | Layers |
| --- | --- |
| Second | SKY, WTR, BGLOW, EFFLOW |
| First | BG, CHR, WATER, EFF, EFFCAM |

Descriptor byte `+0x0B` is set for BGLOW and BG and clears the depth buffer to
1.0 before that layer (`0x00C29158..0x00C29182`).

INFERRED. A clip on the first pair therefore moves the near and far planes of
scenery, characters, water and effects together. The near and far of a
[cut camera record](cut-camera-ccb.md) do not survive into these layers,
because their z terms are always replaced.

## Range cull of background objects

STATIC. The pairs also bound the range test of one layout object of base type 2
(BGParts) in `0x007FD2E0`. Type 1 (BGChip) goes to `0x007FEAC0`, which reads no
pair. For an object range with far F and near N (`0x007FB470`):

- F becomes min(F, pair far) when F is above 0, and N becomes
  max(N, pair near) when N is above 0. A value that is not above 0 has no test,
  so the pair near does nothing for an object with no authored near.
- An object with far 0 first takes the range of its manager, except on layer
  BGLOW.
- Resource type `0x1000` uses the second pair and every other type the first.

STATIC. The object is culled unless the distance from the focus point to the
nearest point of its world box is below F plus scene `+0x1D0`, which is 16.0
(`0x007FB370..0x007FB444`, `0x0062D6C8`). A first far of 50 therefore culls from
a box distance of 66, while the layer far plane cuts at view depth 50.

STATIC. Type `0x1000` is the child type of the layout in the region table.
OBSERVED: 49 children have it, and every name but `test_r0_plate_l` contains
`_low`, such as `fst_f0_low`.

## Focus point

STATIC. The point is virtual `+0x88` of the object that `0x00624950` returns:

- With scene `+0x1F0` equal to 3 it is the CutManagerActor when its byte
  `+0x370` is set, and null otherwise (`0x00612320`). Its point is the vector at
  `+0x380`.
- Otherwise it is the camera subject when that subject's virtual `+0x2E4` is
  nonzero. If not, it is the camera actor only when scene `+0x190` equals
  `0xCE`, and null for any other value (`0x006249A2..0x006249B5`).

With a null object the range test is skipped and nothing is culled by range
(`0x007FD408..0x007FD410`).

INFERRED. In a cut the camera listener fills `+0x380` with the interest point
when dword `+0x3F0` is 0 and with the eye when it is 1
(`0x006102FB..0x00610399`). RaptureBgFocusClip sets that dword (`0x00613A30`).

## Pixel clip

STATIC. `pixelClippingDistance` is drawable `+0x2C8` (near) and `+0x2CC` (far).
The driver uploads it only when near is above 0 and far is above near
(`0x00C665F0..0x00C66648`). In the floor program that was read, the compared
value is clip-space z and not a world distance.

STATIC. Actor slot 162 (`0x0062A740..0x0062AA66`) computes the two values. M is
the manager range, F and N are the actor's far and near at `+0x124` and
`+0x128`, and D is the absolute difference between the actor's distances to the
camera and to the focus point:

- far = max(0.1, f0 + D - first near - e), with f0 = min(F, M), or M when F is 0.
  e is scene `+0x1E0`, 0.0 by constructor, when f0 equals M and `0x006251D0`
  returns 0, and is 0 otherwise.
- near = max(0.1, N + D - first near) when N is above 0, and 0.1 otherwise.

The first far is loaded and dropped, so a clip that changes only that value does
not change the pixel clip. INFERRED: slot 162 serves all background models,
because slot 160 selects it by a bit that no code found clears. Slot 161
(`0x0062A330`) is the other routine and does use the second pair.

## Writers and restore

STATIC. The cut begin saves all four floats at CutManagerActor `+0x480` to
`+0x48C` (`0x00611CD1..0x00611D0E`). The cut end restores all four
(`0x00611E87..0x00611ED5`). A clip value that is not at least 0.0 stores the
matching saved value. Neither clip restores anything at its own end.

STATIC. Two other writers were found. The camera command receiver `0x0061A6C0`
stores one float for each of its commands 12 to 15. `0x00626BE0` rewrites the
second near when a layout range changes, to
max(1.0, min(S, range - 37.0)) for a nonzero range with the constructor value of
scene `+0x1D8`. S is the near saved at the first such change. RaptureBgFocusClip
reaches that routine through `0x00613A30` and `0x00629650`, so its order against
RaptureCameraNearFarClip matters.

## Open conditions

- What virtual `+0x2E4` tests, and who sends camera commands 12 to 15.
- The RaptureBgFocusClip field that picks the eye or the interest point.
- The body of the frustum cull behind `0x00C38920`.
- How often actor slot 160 refreshes the pixel clip.
- Whether every program that names `pixelClippingDistance` compares clip z.
- Any live result.

## Reproduction

Check the digest. Disassemble the cited ranges, read the layer descriptors from
the pointer list at `0x012C4C20`, and list the type `0x1000` children of
`data/03/C0/00/00.DAT`.
