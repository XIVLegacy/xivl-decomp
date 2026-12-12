# Character creation camera elements, swatches and world marks

The character creation scene looks at one of three points of the created
actor, and its dialogs read colour entries and a world population word. This
page records the CharaActor camera elements and the look-at helpers that read
them, the yaw and distance update of the creation camera context, the senders
of the creation view state, the colour swatch writers and the world crowding
marks. The camera commands, the view state routine `0x006AAC60` and the
creation window table are in
[character select status block](character-select-status-block.md#creation-camera-context).

## Identity and method

Executable: retail FINAL FANTASY XIV 1.23b `ffxivgame.exe`, build
`2012.09.19.0001`, 15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, PE32
image base `0x00400000`. Addresses are VAs. The instructions were read with
Capstone `5.0.7` over the file-backed sections and with the `ghidra` CLI
`disasm` and `x-ref`. Float and string constants were read from the
file-backed data. STATIC means read from instructions or data. INFERRED means
concluded from a STATIC read without tracing the use. The install reads are
in `xivl-client-data:docs/skeleton-cib-and-ik-members.md`.

## CharaActor camera elements

STATIC. The CharaActor initializer `0x00664890` looks up ten element names
through virtual `+0x54` of the actor and stores the ids at `+0x1690`
(arm `0x00664D34..0x00664DED`):

| Name | String | Id at |
| --- | --- | --- |
| `EID_CAMINT_HI` | `0x00FC01F4` | `+0x1690` |
| `EID_CAMINT_LOW` | `0x00FC0204` | `+0x1694` |
| `EID_CAM_HEAD` | `0x00FC0214` | `+0x1698` |
| `EID_CAM_FACE` | `0x00FC0224` | `+0x169C` |
| `EID_CAM` | `0x00FC0234` | `+0x16A0` |
| `EID_CAM_SIT` | `0x00FC023C` | `+0x16A4` |
| `EID_CAM_CFT` | `0x00FC0248` | `+0x16A8` |
| `EID_CAM_GRD` | `0x00FC0254` | `+0x16AC` |
| `EID_CAM_CHO` | `0x00FC0260` | `+0x16B0` |
| `EID_CAM_GB` | `0x00FC026C` | `+0x16B4` |

STATIC. It then caches the matrix of each element, through virtual `+0x60`,
in 0x40 byte slots (`0x00664E14..0x00665054`): `+0x16C0` CAMINT_HI, `+0x1700`
CAMINT_LOW, `+0x1740` CAM_HEAD, `+0x1780` CAM_FACE, `+0x17C0` CAM, `+0x1800`
CAM_SIT, `+0x1840` CAM_GRD, `+0x1880` CAM_CHO, `+0x18C0` CAM_GB and `+0x1900`
CAM_CFT. It stores the actor position (virtual `+0x88`) added to the CAMINT_HI
translation row at `+0x1940` (`0x006650A7`).

MEASURED. All nine `client/chara/pc/c00N/skl/0001` skeletons hold the ten
names. `client/chara/pc/cmn/0001` holds `EID_CAMINT_HI` and `EID_CAMINT_LOW`
only.

## Look-at helpers

STATIC. `0x00664100(out, t)` returns the cached `+0x1940` when bit 9 of
`+0x2B70` is clear (`0x00664121`). Otherwise it builds the actor basis from
virtual `+0x9C` (scale) and `+0x94` (rotation, through `0x00652200`), reads the
byte at `+0x1350` (`0x0066420B`) and switches on it through the byte table
`0x00664404` and the jump table `0x006643F0`:

- values 1, 3 and 13 take the CAM_GRD matrix (`+0x1840`)
- 11 takes CAM_SIT (`+0x1800`)
- 15 and 91 take CAM_CHO (`+0x1880`) when the dword `+0x2B9C` is 0 and
  CAM_GB (`+0x18C0`) otherwise
- 30, 31 and 32 take CAM_CFT (`+0x1900`)
- every other value blends the CAMINT_HI and CAMINT_LOW translations by `t`,
  with `t` limited to 0..1

In each case the translation is carried through the actor basis and added to
the position, and the result is stored at `+0x1940` (`0x006643C4`). With
`t = 0.5` (`0x00F62F60`) the blend is the midpoint of the two translations.

STATIC. `0x00660090(out)` takes the CAM_FACE translation (`+0x1780`) through
the actor basis and adds the position. `0x006601D0(out)` takes the vector
`(0, 0.6, 0, 0)` through the actor basis and adds the position. The vector is
the static at `0x0133F060`, filled once under the guard byte `0x0133F070` from
the float 0.6 at `0x00F62F78` (`0x00660235..0x0066025A`).

STATIC. The creation context update `0x007F27B0` calls them by the mode at
`+0x50`: 0 calls `0x00664100` with 0.5, 1 calls `0x00660090` and 2 calls
`0x006601D0` (`0x007F28D3..0x007F2912`). The result is stored at `+0x30`.

INFERRED. View state 2, the body view, looks at the midpoint of the two
CAMINT elements. View state 3, the close view, looks at the CAM_FACE joint.
View state 4 looks 0.6 above the actor origin.

## Yaw and distance update

STATIC. The handlers `0x007F12B0` (view state 2), `0x007F1170` (3) and
`0x007F13F0` (4) take the component 1 of the actor rotation (virtual `+0x94`
of the actor from `0x00616310`), multiply it by 180.0 (`0x00F62F40`) over pi
(`0x00F62F48`) and store it as the yaw goal at `+0x0C`. States 2 and 3 add
180.0 and state 4 adds nothing. The goal is wrapped into -180..180 with the
constants `0x00FF0FC0` (-180), `0x00FF0FBC` (180) and 360 (`0x00FC3300`). A
negative current yaw `+0x08` with a positive goal then gains 360, and a
positive yaw with a negative goal loses 360 (`0x007F139A..0x007F13CC`). With no
actor the goal is left as it was.

STATIC. The update `0x007F27B0` in yaw mode `+0x54` equal to 0:

- the step share is `dt * 0.3` (double `0x00FB7DE0`), taken as 1.0 when it
  exceeds 1.0 (`0x00F598A0`), applied to `goal - yaw`
- the step is limited to `dt * 15.0` (`0x00F62FD8`)
- when the result is within 1.0 of the goal, the mode `+0x54` becomes 1 and
  the yaw is set to the goal (`0x007F2A9B..0x007F2AA7`)
- the yaw is wrapped into -180..180 and turned to radians for the rotation
  `0x0060D290`, which uses the cosine helper `0x009D6280` and the sine helper
  `0x009D63B0` and gives the rows `(c, 0, -s)` and `(s, 0, c)`

In yaw mode 1 the yaw gains the camera move word `+0x1BC / 100` (negated when
bit 3 of the byte `+0x1C6` is set) times `dt` times 3.5 (`0x00FF12A8`). These
words come from
[bound keys and the pad](character-creation-camera-input.md#words-the-key-9-update-reads),
not from pointer movement.

STATIC. The distance goal `+0x14` gains `+0x1C2 / 2000` (`0x00FF12B0`) times
`dt`, unless bit 0 of the actor byte `+0x2B78` is set, and `+0x1BE / 100 * 0.1`
(`0x00F55AD0`, `0x00FBAD50`) times `dt`. It is limited to 1.0 at the low end
(`0x00F54F70`) and 5.0 (`0x00FA7B20`) at the high end.

STATIC. The ramp `+0x18` gains 1/60 (`0x00FEE2B8`) a frame while it is below
0.5. The current distance `+0x10` closes on `+0x14` by `+0x18 * dt`, limited to
1.0. The look-at point `+0x40` closes on the goal `+0x30` by the same share.
The rotation of the yaw is applied to `(0, 0, -distance)` through `0x0060CE50`
with the distance before this update. The eye, stored at camera `+0x330`, is
the look-at point before this update plus that offset. The look-at point after
the update is stored at camera `+0x340`.

## View state senders

STATIC. A scan of every `E8` and `E9` opcode in the code section and every
dword occurrence of `0x006AAC60` in the file finds 12 calls and no other
references. 10 push 2 or 3 as listed in the
[view state table](character-select-status-block.md#view-state-b3e94). The
other two are in `0x0085E840`, which loads the dword `+0x29C` of its Button
argument, subtracts 3 and, for the result 0 to 5, picks a jump table entry
`0x0085E888` through the bytes at `0x0085E890`. The values 3, 4, 5, 7 and 8
send state 3 (`0x0085E86C`) and any other value, including 6, sends state 2
(`0x0085E880`). A scan finds no call, jump or absolute reference to
`0x0085E840`.

STATIC. No call of `0x006AAC60` pushes 4. Camera event `0x1E` (view state 4)
is sent by `0x0055C990`, which the BootupManager update command 34 reaches.
The command switch `0x006B0683` reads `[esi+0x44]`, subtracts 1 and indexes
the table `0x006B25EC`, whose entry 33 is `0x006B1505`. That arm reads the
payload dword at `[[esi+0x48]]`. The values 2, 3 and 4 call `0x0055C980`
(`0x1D`), `0x0055C970` (`0x1C`) and `0x0055C990` (`0x1E`). The value 1 calls
`0x0055F250`, the value 5 is the focus arm already recorded, and 0 calls
`0x004D6750`, `0x0055F1B0` and `0x0055F270`. The
[posts of command 34](character-creation-camera-input.md#selection-of-camera-key-9)
that were read carry 0, 1, 2 and 5.

STATIC. The BootupManager initializer calls `0x0055C980` at `0x006AF4EE` and
`0x006AF592`, so the scene starts in view state 2 once the background exists.

## Colour swatches

STATIC. `0x00863830` reads the window id at `+0x1C0`, finds the row of the
table `0x012D1738`, takes the colour cell list of dword 3 through
`0x006AA030` and, for each of 32 slots whose element `+0x3F0 + 4 * i` is
bound, stores the entry `i` at `+0x1CC + 4 * i` and calls `0x0085EAE0(element,
entry, 0)`. The slot whose Button value equals `+0x1C4` also gets virtual
`+0xB4` slot `+0x38` of the Button. `0x0086D0D2..0x0086D166` binds the slot
elements by the name `Border_CaraMakeColorChip_%d` (`0x0104A234`), 1 to 32.

STATIC. `0x0085EAE0(element, colour, custom)`:

- colour `0xFFFFFFFF` writes the style `Border_CharaMakeColorPaletNot`
  (`0x0104A4B0`) through the `SqwtStyle` descriptor `0x01358958` and sets the
  three channel writers to 1.0 (`0x0085EB73..0x0085EBAC`)
- any other colour writes `Border_CharaMakeColorPaletBase` (`0x0104A4EC`) and
  sets `VisualOpacityRed`, `VisualOpacityGreen` and `VisualOpacityBlue`
  (`0x0106C4EC`, `0x0106C500`, `0x0106C514`) to byte 0, byte 1 and byte 2 of
  the colour divided by 255.0 (`0x00F598B0`) through `0x00940320`,
  `0x00940380` and `0x009403E0`
- a nonzero `custom` takes `Border_CustomColorChipNot` (`0x0104A4D0`) and
  `Border_CustomColorChipBase` (`0x0104A50C`) instead

STATIC. The hex reader `0x006A8F50(text)` returns `0xFFFFFFFF` when the first
or second character is NUL. Otherwise it reads up to six pairs of digits. A
digit is `0x30..0x39` minus 0x30, `0x61..0x7A` minus 0x57 or `0x41..0x5A` minus
0x37, so any letter is a digit up to 35 (`0x006A8F80..0x006A8FEB`). Each pair
adds `(high * 16 + low) * m` where `m` starts at 1 and shifts left 8 after
each pair (`0x006A8FF5..0x006A8FFD`), so only the first four pairs contribute.
The loop ends after six pairs or at a NUL read before a pair
(`0x006A9000..0x006A900D`). A character in none of the three ranges leaves the
previous digit in the register, which was not modelled.

INFERRED. The text `b49a8b` reads as red `0xB4`, green `0x9A` and blue
`0x8B`, because the first pair lands in the lowest byte and `0x0085EAE0`
divides byte 0 for red. The one character entry `0` of the highlight list is
no colour.

## World crowding marks

STATIC. `Border_WorldCrowded` (`0x0104BD94`) is bound for each world row at
`0x0086CBE8`. `0x00863680(element, value)` walks the table `0x0104BC74` of
`(threshold, style)` pairs from the entry at `0x0104BC84` down to the first
entry, and takes the first whose threshold is at or below `value` as an
unsigned compare (`0x008636AD..0x008636C1`):

| Threshold | Style | String at |
| ---: | --- | --- |
| 0 | `Border_WorldSelectCrowded1` | `0x0104BC20` |
| 60 | `Border_WorldSelectCrowded2` | `0x0104BC3C` |
| 80 | `Border_WorldSelectCrowded3` | `0x0104BC58` |

It writes the style through the `SqwtStyle` descriptor `0x0134F0C8`.

STATIC. The row fill `0x0086CE88..0x0086D072` tests byte `+3` of each world
record, the high byte of the list position word, against the masks 1 at
`0x012D171A`, 2 at `0x012D171B` and 4 at `0x012D171E`. The receiver
lookups bind `TextBlock_WorldName` to stack local `+0x24` through
`0x0086CBCA -> 0x006A4270`, `Border_WorldCrowded` to `+0x28` through
`0x0086CC25 -> 0x0056BC30`, and `Button_WorldSelect` to `+0x2C`
through `0x0086CC80 -> 0x0053E360`. The lookup helpers cast to
TextBlock, Border and Button respectively. These offsets use ESP with
no outgoing arguments. Subsequent pushes must be included when following
the setter receivers.

| Element | No mask bit set | Any mask bit set |
| --- | --- | --- |
| `TextBlock_WorldName` | VisualOpacity 1.0 at `0x0086CF9E` | VisualOpacity 0.5 at `0x0086D008` |
| `Border_WorldCrowded` | Visibility 2 at `0x0086CF4D`, then population style through `0x0086CF8B -> 0x00863680` | Visibility 1 at `0x0086D01F`, with no population-helper call |
| `Button_WorldSelect` | `SqwtStyle=Button_WorldSelect` at `0x0086CFD8` | `SqwtStyle=Button_WorldSelect_disable` at `0x0086D05A` |

The population helper receives world-record dword `+4`. The half-opacity
constant is `0x00F62F60`. The normal and disabled Button style literals are
`0x0104BDE4` and `0x0104BDC8`, respectively.

STATIC. Both opacity calls use `0x009402C0`, descriptor `0x0135988C`.
Initializer `0x00F232B0..0x00F232BF` names it VisualOpacity from
`0x0106C4DC`. Both visibility calls use `0x0093C2A0`, descriptor
`0x013596BC`. The [Visibility conversion](sqwt-tab-scroll-text-parts.md#scrollviewer-and-scrollcontentpresenter)
identifies 1 as Hidden and 2 as Visible. Native `0x00914580` maps
Hidden to 1 and `0x009145F0` converts 1 back to Hidden, while 2 uses
Visible. The disabled-row opacity request targets the name TextBlock.
These arms make no corresponding Button VisualOpacity request.
They are setter requests, subject to the property's admission and
notification rules.

MEASURED. In the authenticated standard
[WorldSelection template](../input/sqwt-creation-pointer-joins.md#template-root),
`ControlTemplate_ListBoxItem_WorldSelect` declares the Button's normal
`Button_WorldSelect` style, the name TextBlock's `NULL` style and the
Border's `Border_WorldSelectCrowded1` style. The name and crowding
Border omit local VisualOpacity and Visibility attributes. On an admitted
fresh template application, a disabled row therefore has the initial
crowding style but hides that Border without choosing a population style.
Current template and property retention remain conditions.

STATIC. The loaded fill path requests removal at index zero while the
list count is positive (`0x0086CA91..0x0086CAD6`), then constructs a fresh
ListBoxItem for each record through `0x0086CB1C -> 0x0099E140` and applies
its template at `0x0086CB72`. This is a rebuild path. It does not establish
an in-place disabled-to-enabled update of the old row. Its enabled arm
explicitly requests Visible, the current population style, name opacity
1.0 and the normal Button style on the newly constructed row.
LLVM i386 disassembly and section-mapped reads of the pinned PE establish
the receiver and branch joins. No original process was run.

## Open

- A post of BootupManager command 34 with the value 3 or 4.
- The creation slot offsets `B+0x194 + 4 * mode`.

## Reproduction

```text
ghidra disasm 0x00664D34 -n 100
ghidra disasm 0x00664E14 -n 140
ghidra disasm 0x00664100 -n 200
ghidra disasm 0x00660090 -n 80
ghidra disasm 0x006601D0 -n 60
ghidra disasm 0x007F12B0 -n 90
ghidra disasm 0x007F27B0 -n 340
ghidra x-ref to 0x006AAC60
ghidra disasm 0x0085E840 -n 20
ghidra disasm 0x006B1505 -n 40
ghidra disasm 0x00863830 -n 80
ghidra disasm 0x0085EAE0 -n 120
ghidra disasm 0x006A8F50 -n 60
ghidra disasm 0x00863680 -n 20
ghidra disasm 0x0086CE88 -n 120
```

Read the strings at `0x00FC01F4..0x00FC026C`, `0x0104A234`, `0x0104A4B0..0x0104A50C`,
`0x0104BC20..0x0104BC58`, `0x0104BD94..0x0104BDF8` and `0x0106C4EC..0x0106C514`,
the bytes at `0x006643F0..0x0066445F`, `0x0085E888..0x0085E895`, the dwords at
`0x0104BC74..0x0104BC8C` and the bytes at `0x012D171A..0x012D171E`.

## Qualified ordinary c001 Goobbue focus

STATIC. The ordinary unlocked key-0 update also uses the look-at helper.
At `0x007F3E45` it loads the context's retained actor from `+4` into ECX,
then calls `0x00664100` at `0x007F3E48`. The earlier actor resolution and
virtual `+0x258` test remain conditions under
[the endpoint writer](../actor/camera-transform-inputs.md#retail-endpoint-writers).
For a current CharaActor with state byte `+0x1350` equal to 15 or 91,
family `+0x2B9C` nonzero selects cached CAM_GB at `+0x18C0` through
`0x006642AC..0x006642EE`. Family 1 is the selected
[Goobbue resolver profile](../actor/goobbue-mount-resolver.md).
This changes the source actor's focus input without redirecting the camera
to the carrier actor.

### Qualified lookup and setup snapshot

The primary CharaActor table `0x00FC0D34` selects name resolver
`0x0065D420` at `+0x54` and matrix accessor `0x00661FC0` at `+0x60`.
Both first test actor slot `+0x2AC`, `0x006694B0`, which returns
`(u32(actor+0x2B70) >> 4) & 1`. The
[body load](../actor/body-resource-inputs.md#packing-count-and-exact-model-call)
sets that bit before binding the model. The
[completed-load setup](attribute-resource-and-scene-binding.md#group-flag-setters)
reaches `0x00664890` from CharaVisual selector 3 after a successful
CharaActor cast. These are current table, load and callback conditions.

Setup resolves `EID_CAM_GB` through `+0x54` at `0x00664DF4`, retains
the ID at actor `+0x16B4`, then queries it through `+0x60` at
`0x00664F0F`. Stores `0x00664F14/1F/2A/35` cache the returned four rows
at actor `+0x18C0..+0x18FF`. This is the setup query and retained result,
not a demonstrated per-frame refresh of that matrix. Setup also sets
`+0x2B70` bit `0x200` at `0x006650F9`. With that bit clear,
`0x00664100` returns the previous `+0x1940` without recalculating it.

The name resolver calls `0x00854F10` on actor `+0x143C` with selector
9 and pair 0. The [auxiliary actor search and model provider](../actor/nameplate-layout-and-attachment.md#eid_name-model-record-and-world-position)
remain ordered inputs. The following model result requires no earlier
eligible auxiliary match and the actual ElementId compositor selecting the
identified c001 row. A different provider or a fallback is not this result.

### Installed row and three triples

MEASURED. The installed `client/chara/pc/c001/skl/0001` is 54672 bytes,
SHA-256 `d90a756fc1cba6f03bb8dc102b367feb905b5e57a00d209ff4fccddaa17cd031`.
The [typed model member](../actor/nameplate-layout-and-attachment.md#installed-c001-example)
at physical path `[3,1,0]` covers `[0x5B10,0x7D56)`, with type
`0x00656C62` read at `0xD2C0`. Its 8774-byte payload SHA-256 is
`d4d64ad56d65a25279ebff561b82d198612dce9183d03f718d8e4d0e97053a4c`.
The version-3, endian-byte-zero table has 139 records and one exact
`EID_CAM_GB` match, row 137. Its joint is `n_root`. The joint and
attachment strings begin at whole-file offsets `0x7701/0x7D3F`.

| Triple | Whole-file offset | Value | Selected role |
|---|---|---|---|
| Fixed record `+0x08` | `0x6C78` | `(0,2.869999885559082,0)` | Local translation |
| Fixed record `+0x14` | `0x6C84` | `(0,0,0)` | No read in the selected matrix path below |
| Separate row-137 triple | `0x731C` | `(0,0,0)` | Local rotation |

The translation's Y has binary32 bits `0x4037AE14`. Parser table
`0x0109ACC8` slot `+0x10` selects `0x00A46F90`, reading fixed record
`+0x08`. Slot `+0x18`, `0x00A46E10`, returns a pointer to that same
triple. Slot `+0x14`, `0x00A47000`, reads the separate rotation array,
whose base is fixed-array end (`0x00A46F5E..0x00A46F6A`). The retained
compositor's translation wrapper `0x00C51B40` uses its pointer getter
`0x00C51E10`; rotation wrapper `0x00C51DC0` forwards to the selected
parser's `+0x14`. This selected path does not interpret the zero triple
at fixed record `+0x14` as another offset or a scale vector.

### Root-space result and current actor basis

STATIC. With a current Drawable, model slot `+0x10C`, `0x008DE8D0`,
reaches name lookup `0x008DD880`. An ElementId hit receives tag
`0x01000000`. Actor `+0x60` reaches `0x00855030`; with no auxiliary-selector
bits set it uses `0x007CCF50 -> 0x00A5FE80`. Under the retained
RaptureModelObject table, this calls model `+0x118`, `0x008DEE40`, then
`0x008DE550`. Its tagged branch clears that tag and calls `0x008DE3B0`.
A valid current provider and index reach `0x00A3ED80` at `0x008DE418`.

Let G be the first four rows of the remapped joint's `0xA0`-stride output.
`0x00A3ED90..0x00A3EDA1` obtains that address from the populated signed-short
remap and skeleton output base. Calls `0x00A3EDB2/0x00A3EDF7` obtain the
local translation and rotation. `0x00A3EE38` builds the local rotation,
the fourth row is replaced with the translation and W=1, and
`0x00A3EE6B` produces `L * G` in row-vector notation. Unlike the separate
nameplate path through `0x00A3EC70`, this root-space accessor does not first
multiply G by the skeleton/world matrix. Valid remap allocation, current
joint output and unchanged provider remain required.

INFERRED from those operands and `0x0061D050`. Let K be the cached setup
result `L * G_setup`, S the diagonal XYZ scale obtained from actor `+0x9C`,
and R the rotation matrix built from actor `+0x94`. Helper calls
`0x00664206/0x006642EE` form `K * (S * R)`. It adds the current actor
`+0x88` position to that product's translation at `0x00664258..0x006643AE`,
then forces output W to zero and updates `+0x1940`. No homogeneous divide
occurs. This uses the source actor's current scale, rotation and position.
It does not use the carrier's current root height as the focus.

For the installed row with identity `G_setup`, K is translation
`(0,2.869999885559082,0)`. The paired c001 root's serialized constructor
translation/quaternion/scale are `(0,0,0)`, `(0,0,0,1)` and `(1,1,1)`
under the [constructor-pose contract](skeleton-constructor-pose.md#serialized-groups-and-selectors).
Those inputs establish an identity constructor pose, not the root's state
at every setup callback. With that identity snapshot and a level yaw-only
actor rotation, focus XYZ is actor position plus
`(0,2.869999885559082 * scaleY,0)`. A live setup snapshot need not be identity.

Reproduce with section-mapped reads of the identified PE and LLVM i386 or
Ghidra disassembly of the named accessors, setup and key-0 call. Verify the
primary actor/model/parser/compositor cells. Select the installed member
through its three physical rows, bound the selected views and type word,
then verify row 137 and all three triples. An AUTHORED finite check uses
identity G, scaleY=2 and actor Y=11, yielding binary32 focus Y
`16.739999771118164`. Choosing CAM_CHO or omitting scale changes that result.
Changing only the extra fixed triple leaves the two selected getter inputs
unchanged. These checks do not execute the client or establish a live winner,
setup-time pose, cache lifetime or displayed framing.

## Mounted focus in the wheel context

STATIC. Commands 40 through 42 request key 2 for the ordinary unlocked key-0
family before storing the wheel or drag item. The held-movement and lock
checks still apply. [Camera input chain](../actor/camera-input-chain.md#update-pipeline-and-command-receiver).

The [key-2 endpoint producer](../actor/camera-endpoint-calculation.md#producer-dataflow)
loads its current object receiver from context `+0x04` at `0x007F57A2` and
calls the same focus helper `0x00664100` at `0x007F57AD`. Key 2 supplies the
scalar from `0x00F62F60` at `0x007F579B`. Key 0 supplies the scalar computed
at `0x007F3E2F..0x007F3E44`.

For the qualified current state-15 or state-91 Goobbue actor, the CAM_GB arm
calls the matrix helper at `0x006642EE` and jumps at `0x006642FC` to
`0x0066424D`. It reads actor position through slot `+0x88`, then goes to the
vector sum at `0x006643AE` and stores the cache at `0x006643C4`. This path
bypasses the scalar load at `0x0066433E`. Consequently both contexts supply
the same mounted focus input under the same actor, setup and refresh
conditions. In key 2, `0x007F57DC` adds that input to the distance-scaled
view vector before the first query. The key-2 query and final endpoint
rules remain separate from the mounted focus input.

## Moving key-0 Goobbue focus

STATIC. Preserve the actor, provider and family-1 conditions of the
[qualified ordinary c001 profile](#qualified-ordinary-c001-goobbue-focus).
The key-0 worker refreshes its retained actor through context
virtual `+0x10` when the result of `0x00616380` differs from context `+4`
(`0x007F3BD5..0x007F3BE9`). A nonnull actor and a true actor virtual
`+0x258` result remain required at `0x007F3BEB..0x007F3C02`.
For the primary CharaActor table, cell `0x00FC0F8C` selects
`0x006694E0`. That predicate requires actor `+0x2B70` bit `0x20`
set and its low nibble zero. The focus helper separately requires
the completed-setup bit `0x200`, as
[the setup snapshot](#qualified-lookup-and-setup-snapshot) records.

The worker calls `0x00664100` at `0x007F3E48` on the retained actor.
The helper's state table maps actor byte `+0x1350` values 15 and 91
to `0x006642AC`. With family `+0x2B9C` nonzero, the call at
`0x006642EE` consumes the cached matrix at actor `+0x18C0`.
This call site and selected helper arm have no requested-level-zero
condition. The mounted walk and run
[use separate movement levels and machine states](../actor/goobbue-mount-resolver.md#sustained-mounted-gait).
Actor byte `+0x1350` is a separate input. This profile requires the same
actor-state, family, setup and current-target conditions during movement.

The matrix comes from the held setup result K. Setup queries actor virtual `+0x60` at `0x00664F0F`
and copies its four returned rows to `+0x18C0..+0x18FF`
at `0x00664F14/1F/2A/35`. The selected update arm reads that cache
directly. It uses
the current source actor scale and rotation, then adds the current
actor position through virtual `+0x88` at `0x00664258`.
The [root-space formula](#root-space-result-and-current-actor-basis)
owns the multiplication order, position addition, W handling and
qualified c001 values. The helper's origin is the source actor.

INFERRED. While those conditions and K remain held, movement can change
the helper's world result through the current source actor basis and
position. Replacing K with the walking or running clip's current root
matrix would change the input. Refreshes of K, the live setup pose and
the instantaneous displayed focus remain separate observations.
After the helper, the worker can ease the focus height through context
`+0x70` while CameraActor `+0x1D4` is positive
(`0x007F3E4D..0x007F3F38`). The
[endpoint queries and smoothing](../actor/camera-transform-inputs.md#key-0-endpoint-queries-and-smoothing)
and outer camera interpolation remain separate. Mounted radius, lens and
whole-rider visibility remain open for this profile.

Reproduce with the identified PE and Ghidra CLI disassembly of
`0x007F3BA0`, `0x00664100`, `0x00664890` and `0x006694E0`.
Read the primary table cell and both state-table entries from file-backed
sections. Check the four setup stores, the cached-matrix operand and
the final position addition. A private mutation from `+0x18C0` to
`+0x1880`, or a change to the state-15 dispatch entry, must fail the
corresponding check. For a held K, vary the current actor position
separately from an authored current root pose. Only the former reaches
this helper path. This is a static reproduction.
