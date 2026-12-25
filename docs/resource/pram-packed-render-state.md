# PRAM packed render-state consumers

The material factory retains a PRAM payload pointer. An ordinary material
application reads a packed word at that pointer and sends selected bits to
the Direct3D 9 state manager. This record describes that static path, its
context guards, and its alpha-reference conversion. It does not establish
a complete material format or a live rendered result.

## Target and method

- Target: retail FINAL FANTASY XIV 1.23b, build `2012.09.19.0001`.
- Executable: `ffxivgame.exe`, `15996808` bytes.
- SHA-256: `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
- PE32 image base: `0x00400000`. All addresses below are VAs.
- Instruments: Apple LLVM `llvm-objdump` `17.0.0` bounded disassembly for the
  handoff, dispatch, alpha-reference and first five state rows. Ghidra `12.1.4`
  disassembly, cross-reference and memory reads of the same image for the
  blend, anti-aliasing, depth-bias, light-mask and context-byte rows. LLVM
  `llvm-objdump` `21.0.0` bounded disassembly verifies the header conversion
  and the additional body and draw-context accesses.
- Confirmation: map every displayed instruction through the PE section table
  and compare its encoded bytes with the supplied executable. Read referenced
  strings, lookup tables, and floating-point constants from the same image.
- Tiers: V = verified from cited instructions or image bytes, I = inferred
  from verified observations, U = unknown or untraced.

Function labels inferred from catalogs are leads. The locators and observed
instructions below carry the findings independently of those labels.

## Payload handoff

| Locator | Observation |
|---|---|
| `0x00C8FE49-0x00C8FE61`, `0x00C90230-0x00C9028E` | The input's virtual slot `+0x04` supplies the header. The factory saves the pointer and validates the `SEDBshd` tag and an endian-decoded version of at least `4` before continuing. |
| `0x00C8FF34-0x00C8FF36` | The factory passes the enclosing SEDB header to `0x00C902A0`. |
| `0x00C902A3-0x00C90395` | Header byte `+0x0C` zero takes the return at `0x00C90392`. Otherwise the helper reverses the byte order of the header dword at `+0x08`, word at `+0x0E` and qwords at `+0x10` and `+0x18`, and clears byte `+0x0C`. Its writes stay within the header. |
| `0x00C8FF64-0x00C8FF6B` | The factory passes the string at `0x011071DC`, whose retained text is `PRAM`, to `0x00C697E0`. |
| `0x00C8FF72-0x00C8FF7F`, `0x00C8FFC5-0x00C8FFE2` | The aligned branch selects the inline body at section pointer plus `0x10`. The unaligned branch copies from the same offset using the big-endian size at section `+0x08`. The copy preserves body byte order. |
| `0x00C8FFEF-0x00C90018` | The factory reloads the saved header pointer and reads its endian-decoded version dword at `+0x08`. Below `0x1A` it sets word bit `0x0800` in the PRAM body. |
| `0x00C90033`, `0x00C2CE0C`, `0x00C2CEC2` | Shader bundle construction forwards the body as the fourth stack argument to `0x00C2C4F0` and `0x00C2C790`. The vertex builder leaves it unused. The pixel builder forwards it to `0x00C57050` at `0x00C2C842-0x00C2C849`. |
| `0x00C5707A-0x00C57157` | The pixel helper reads the sampler count at body `+0x14` and the tables at `+0x18` and `+0x1C`. The sampler results go to separate wrapper storage. |
| `0x00C900BD-0x00C900E6` | The factory passes the selected body pointer and section size to the constructor at `0x00C3D980`. |
| `0x00C3D9CE-0x00C3D9DB` | That constructor stores its body-pointer argument at object offset `+0x30`. |
| `0x00C3EE71-0x00C3EE8B` | The material application reaches `0x00C3D340` through its selected material object. |
| `0x00C3D384-0x00C3D38D` | The state consumer loads the body pointer from `+0x30`. Equality with the cached material at `0x01374CA8` skips the packed-state setup block. |

V. The ordinary material path can pass the retained body to `0x00C3E1D0`
for vertex and pixel parameters at `0x00C3ED14` and `0x00C3EDB8`.
The write arm requires nonzero context byte `+0xBA0`, an available
`vfogRange` index at parameter-array `+0x18` and nonzero context `+0xC38`
(`0x00C3E1D7-0x00C3E208`). At `0x00C3E283-0x00C3E2E7` the helper
reads the table offset at body `+0x0C`, resolves four records and forms
destinations at record `+0x10`. Its writes at `0x00C3E3B5-0x00C3E401`
each cover 16 bytes. The dispatch at `0x00C3E415` can then pass the body to
`0x00C3E8B0` for vertex parameters or `0x00C3E9A0` for pixel parameters.
Both read float vectors from the body for register upload.
[Vertex parameter uploads](../actor/body-shader-constant-join.md#names-material-records-and-bbox)
and [pixel parameter uploads](floor-material-alpha.md#material-values-and-upload).

I. For a validated SEDBshd with endian byte zero and parameter write
destinations outside the body header, the traced path preserves serialized
body bytes `+0x04..+0x07` through the ordinary alpha load. A version
at least `0x1A` also preserves the little-endian packed word at body
`+0x00`.

U. Serialized PRAM byte order for other resource variants and writes
through other material paths remain outside this trace.

## State-manager dispatch

The helper at `0x004236E0` first calls the cache predicate at `0x00424010`.
On a cache miss, `0x004236FB-0x00423704` forwards the state identifier and
value through manager device virtual slot `+0x24`. The ordinary wrapper
constructor writes vtable `0x00F660F8` at `0x00439015`. Its slot `+0x24`
contains `0x00438740`. At `0x00438740-0x00438756`, that target forwards
the two arguments through the underlying device slot `+0xE4`, the
Direct3D 9 `SetRenderState` interface position. The official
[`d3d9.h` declaration](https://github.com/microsoft/win32metadata/blob/76c04c2021ef4a831a6f1e06d9566002d746139b/generation/WinSDK/RecompiledIdlHeaders/shared/d3d9.h#L361-L422)
contains three `IUnknown` slots and 55 device methods through
`SetRenderState`. Its zero-based index is `57`, and `57 * 4 = 0xE4`
for the PE32 pointer width.

The numeric state names follow Microsoft's
[D3DRENDERSTATETYPE definition](https://learn.microsoft.com/en-us/windows/win32/direct3d9/d3drenderstatetype).
The binary supplies the identifiers and values.

| Packed state | Consumer and setter | Observed device state |
|---|---|---|
| Bit `0x0002` | `0x00C3D3EB-0x00C3D43C`, setter `0x0041C1D0` | Identifier `15`, `D3DRS_ALPHATESTENABLE`, receives `1` when set and `0` when clear. |
| Bit `0x0008` | `0x00C3D393-0x00C3D3A2`, setter `0x0041D0E0` | Identifier `22`, `D3DRS_CULLMODE`, receives lookup entry `0` or `1` from `0x00F597C8`. Those entries are `1` and `2`. |
| Bit `0x0010` | `0x00C3D535-0x00C3D54A`, setter `0x0041C2B0` | Identifier `14`, `D3DRS_ZWRITEENABLE`, receives the extracted Boolean. |
| Bit `0x0800` | `0x00C3D54F-0x00C3D566`, setter `0x0041C270` | Identifier `7`, `D3DRS_ZENABLE`, receives the extracted Boolean. |
| Bit `0x0001` and context floats | `0x00C3D4FD-0x00C3D530`, setter `0x0041C1F0` | Identifier `27`, `D3DRS_ALPHABLENDENABLE`, receives `1` when the bit is set or either context float at `+0xBF0` or `+0xC00` compares below `1.0`. Otherwise it receives `0`. |

The cull values mean no culling and clockwise-face culling respectively,
according to Microsoft's
[D3DCULL definition](https://learn.microsoft.com/en-us/windows/win32/direct3d9/d3dcull).
This does not determine the winding conversion in another graphics backend.

The cull setup precedes a context guard. The stores to context bytes `+0x4E4`
and `+0x773` require context byte `+0xB9E` to be zero. The remaining setup
also requires the predicate at `0x00C47AC0` to return zero. The predicate
returns context byte `+0x776` at `0x00C47AC0-0x00C47AC6`. The earlier
sampler update helper at `0x00C40D00` takes its no-write return at
`0x00C40DBE` when the same predicate returns zero
(`0x00C40D04-0x00C40D0F`).

## Alpha reference

On a material-cache miss with both context bytes zero and bit `0x0002`
set, `0x00C3D408` reads the little-endian float from body `+0x04`.
The sequence at `0x00C3D3FE-0x00C3D429` multiplies it by context float
`+0xBF0`, adds the double `0.003921568859368563` at `0x010A8A18`,
and stores the result as a 32-bit float. The call to `0x00BA0B70` supplies
internal comparison index `6` and the stored float.

At `0x00BA0B90`, the helper forwards both to `0x0041CF50`. The setter
reads table `0x00F596C0`, whose entries are `1, 2, 3, 4, 5, 6, 7, 8`.
Index `6` therefore selects value `7` for state identifier `25`,
`D3DRS_ALPHAFUNC`, at `0x0041CF57-0x0041CF67`. Microsoft's
[D3DCMPFUNC definition](https://learn.microsoft.com/en-us/windows/win32/direct3d9/d3dcmpfunc)
identifies value `7` as `D3DCMP_GREATEREQUAL`.

The reference conversion at `0x0041CF6C-0x0041CFC2` multiplies the float
argument by double `255.0` at `0x00F598B0`, adds double `0.5` at
`0x00F59898`, temporarily selects x87 truncation toward zero, and converts
to a signed 64-bit integer. It takes the low 32 bits and compares them with
`255` as unsigned. Values above `255` select `255`. The selected
value is sent to identifier `24`, `D3DRS_ALPHAREF`. This is not a
clamp-to-zero operation for negative inputs. NaN, infinity, overflow, and
unusual floating-point environments have no consumer interpretation here.

## Ordinary draw context

V. The [three collection loops](floor-shadow-context.md#explicit-writer-order)
in `0x00C583A0` dispatch MeshDrawTag vtable slot 1 at
`0x00C58834`, `0x00C58C4F` and `0x00C58FAB`. When the drawable pointer
changes, each loop writes context vector `+0xBE4..+0xBF3`. The first two
replace its last lane with the float `1.0` from `0x00FB7A60` before storing
it at context `+0xBF0` (`0x00C58669-0x00C58687`,
`0x00C58A7E-0x00C58AA2`). The third loop instead stores drawable
`+0xBC` there (`0x00C2DCC0`, `0x00C58E18-0x00C58E3C`).
Reusing the drawable skips that loop's write.

V. Ordinary slot 1, `0x00C439C0`, copies tag `+0xA0..+0xAF` into
context `+0xBF4..+0xC03` at `0x00C43A60-0x00C43A78`. Thus its
context `+0xC00` comes from tag `+0xAC`. The constructor and tag setup
call `0x00C417D0` at `0x00C448BB` and `0x00C448F2`. It stores
`1.0` from `0x00F54F70` at tag `+0xAC` (`0x00C417DB`, `0x00C41852`).
In vtable `0x010D7A04`, slot 6 (`0x00C45280`) returns the tag vector
address and slot 7 (`0x00C45290`) replaces the vector from its argument.

V. Context initialization at `0x00C48C40` clears `+0x776` and `+0xB9E`
at `0x00C48F06` and `0x00C48FFF`. It initializes `+0xBF0` and `+0xC00`
to `1.0` at `0x00C49084` and `0x00C490A4`. The alternate MeshDrawTag
slot sets and clears `+0xB9E` at `0x00C44037` and `0x00C444B5`.
The pass at `0x00C26420` sets and clears `+0x776` through `0x00C47A30`
at `0x00C26434` and `0x00C2656D`. In ordinary slot 1, a difference
between the signed tag word at `+0x04` and context `+0x1A4` clears
the cached material pointer at `0x00C43AA1` before the material
application at `0x00C43EC3`. [Material upload order](floor-material-alpha.md#upload-order).

V. The single-entry
[model drawable constructor](floor-model-render-path.md) at
`0x00C3BFC0` calls its base constructor `0x00C2EA70` at `0x00C3BFF1`.
The base clears the vector at `+0xB0` at `0x00C2EADC`, then
overwrites all four lanes at `0x00C2EC4B` with the float `1.0` from
`0x00FB7A60` (`0x00C2EC26..0x00C2EC4B`). Getter `0x00C2DCC0`
returns the address at `+0xB0`. The last lane at `+0xBC` supplies the
third collection loop's `+0xBF0` write. Ghidra instructions in these
ranges match the section-mapped executable bytes.

I. For a newly encountered drawable, any of the three loops can
supply a unit `+0xBF0` when its input stays at the constructed value.
A tag retaining its initialized alpha supplies the other unit factor
if the writes reach material application unchanged. With both guard
bytes zero and a cache miss, word `0x081A` then takes the
alpha-reference conversion with unit multiplier and requests disabled
alpha blending. The two factors also multiply to `1.0` if the
PixelLight callback reads them.

U. Current tag alpha and actual drawing remain unobserved. The selected
installed cutout below supplies one conditional loop classification.

### Selected static background cutout and collection mode

V. The following installed model provides an alpha reference distinct from
0.5. Python struct reads authenticated its RES directory and bounded
SHD/PRAM and WRB chunks.

| Input or site | Observation |
| --- | --- |
| `data/89/7D/00/FB.DAT` | 39848 bytes, SHA-256 `758caa52bb287ef01b25df3784780c629cffddb23e3460fec8037430da61db0b`, top RES type brt |
| RES entry 0 at file `0x90` | SHD `F00\w0f_b4_g0001_1h.win32`, version 29, endian byte zero |
| PRAM chunk/body at `0x4540/0x4550` | Stored word `0x081A`, reference at body `+0x04` has binary32 bits `0x3F333333`, value `0.699999988079071` |
| RES entry 1 at file `0x4E58` | WRB `F01\w0f0_b4_box1l_h.opt16.win32`, one MESH at `0x4F78`, length 18640 |
| MESH STR at `0x4FC8`, RSID at `0x4FE8` | Material name `w0f_b4_g0001_1h` and sixteen zero identifier bytes |

The [ordinary name binder](floor-model-render-path.md#selected-material-binding)
therefore selects this sole material for that mesh when normal construction
and binding succeed. The endian-zero, version-29 branch preserves its packed
word and reference. The selected parameter data offsets keep every
record float4 destination outside body bytes +0..+7 on the traced
parameter-table route. A path match does not establish current loaded ownership.

V. Installed MapLayout `data/61/5A/00/05.DAT` is 1776544 bytes with
SHA-256 `0f5c76b740cc8a8b88cb67d8a5f9399b39a51570201b26203dc94a90b6567cda`.
Resource row 553 at file `0x4560` declares brt ID `0x897D00FB`
under key `4Blds9w0f0_b4_h`. Its BGPartsBaseObject at payload
`0x13CE3C`, file `0x1441EC`, names that primary key at +0x20
and stores dword `0x100` at +0x38. The low byte is zero.
The authenticated [MapLayout framing](https://github.com/XIVLegacy/xivl-tools/blob/9c44b51f15c6e4ecef8e928145fc67f7633f1be7/docs/formats/zone-geometry.md)
and declared node class distinguish this from a BGChip or arbitrary occurrence
of the resource identifier. Current placement activation remains conditional.

V. BGParts property table `0x00FF2534` slot 46 selects `0x00A98460`.
On its nonnull-resource path, `0x00A9847D..0x00A984A5` requests
key zero from global display manager `0x01365B04`. A nonnull return
receives a slot 1 call with resource, instance and setup data. With the
standard key-zero registration retained, this reaches the
[wrapper also used by BGChip](bgchip-instance-resource-setup.md#display-factory-and-background-actor).
The wrapper `0x00628B80` obtains a layer
name through `0x006259A0 -> 0x006237E0`, resolves it through
`0x006259E0 -> 0x00C269F0`, and supplies the resulting index in
its actor model call at `0x00628E0D`. A missing name maps to index zero.

V. The layer-name selector `0x006237E0` returns only SKY, BGLOW, BG
or WATER. It reads base-object slot 45. BGParts cell `0x01061430`
selects `0x00AAA780`, which gets attached data through slot 8 and
returns byte +0x38 at `0x00AAA787`. Its nonzero classified groups
select one of those four names. The zero/default arm uses the manager
type at +0x150 but still returns only SKY, BGLOW or BG.

V. Application construction passes configuration `0x00FE6008` at
`0x0060CB63..0x0060CB68` to DrawLayerManager slot 1, table cell
`0x00FB6E3C -> 0x00A5E120`. The table has layer and sorting-record
counts 9, pointer lists `0x012C4C20` and `0x012C4BFC`.
Its SKY, BGLOW, BG and WATER layers have indices 0, 2, 4 and 6,
respectively. Their selected sorting records all have mode 2.
The initializer reads each sorting mode byte at `0x00A5E15E` and
forwards it at `0x00A5E171 -> 0x00C23EA0 -> 0x00C593A0`.
Constructor `0x00C592A0` stores that mode at record +0x28.
Layer construction `0x00C287A0` stores the supplied sorting index at
layer +0x180. Collection `0x00C57FD0` selects that record into
scheduler +0x8028 at `0x00C5801B..0x00C58037`.

V. After tag mask `0x01` admission, selector `0x00C598B0` reads
record `+0x28` at `0x00C598FD..0x00C59911`. Mode 2 reaches
`0x00C59710`.
For clear tag mask `0x02` and zero scheduler `+0x808C`, it appends
an eight-byte key/tag pair to record +0x14 at
`0x00C59764..0x00C59775`. A set mask or nonzero `+0x808C` instead
requires a nonzero scheduler byte `+0x00` at `0x00C5972A`.
Both admitted branches target the same vector. Its begin and end at
record `+0x18/+0x1C` feed the first and second collection loops. Those
loops supply unit `+0xBF0` on their drawable-change branches.

I. With the original application configuration retained, successful current
BGParts loading and binding, and enabled ordinary collection, this
selected material reaches a mode 2 record for any returned layer name.
If the unit `+0xBF0` reaches material application unchanged and the
zero guards and cache miss admit the conversion, its body reference
converts to ALPHAREF 179. Body reference 0.5 under the same inputs
converts to 128.

U. Placement activation, current tag alpha and configuration, guard state
at `+0xB9E/+0x776`, the material-cache decision and prior device state
remain conditions. BGParts setup reuse and alternate registered factories
require their own current-ownership admission. Shader output and live
rendering are unobserved.
[Material cache boundary](#material-cache-across-dispatch).

### Material cache across dispatch

V. On entry to `0x00C28B80`, `0x00C28BAE..0x00C28BB3` calls
`0x00C48AB0` on the inline context at renderer `+0x30`. On normal
return from the preceding calls, `0x00C48C1E -> 0x00C3FF00` clears
global material pointer `0x01374CA8` at `0x00C3FF02`. It also clears
the three following dwords. The [draw manager](floor-shadow-context.md#inline-context-and-draw-manager)
later uses the same inline context at `0x00C29556 -> 0x00C59280`.
Its `0x00C591D0` helper resets the drawable vector at `+0xBE4..+0xBF3`
to four unit lanes and resets `+0x1A4` to zero before its collection
call at `0x00C59263`. This helper has no direct material-cache clear
before dispatch.

V. The material path compares its receiver pointer with the global at
`0x00C3D384`. A hit branches to `0x00C3D58A`, past the alpha-reference
and blend-state calculation, and can still run the pixel callbacks.
The common normal return stores the receiver at `0x00C3D5BF`, including
returns that bypass the packed-state block under the context guards.
The tag copies its vector before the cache decision. A change of its
signed `+0x04` word clears the cache at `0x00C43AA1`; the ordinary stage
chooser compares selected pixel and vertex candidate `+0x1C` pointers
with their corresponding retained globals. A difference clears the cache
at `0x00C41A31` or `0x00C41A46`.

I. A later draw with the same material, unchanged tag word and unchanged
compiled-wrapper pointers can reuse packed state even when its context factors
differ. The entry clear applies to that render invocation. Later material
calls can populate or invalidate the cache before a particular tag, so
the entry clear alone cannot establish a miss for a selected mesh.

The section-mapped PE bytes and bounded LLVM disassembly confirm the
entry, clear, dispatch and cache-compare ranges above. The exact prior
draw, current context guards and later state restoration for a selected
material remain unobserved.

### Selected background guard and cache limits

V. Current tag +0xAC supplies context +0xC00 on ordinary slot 1.
It is separate from the +0xBF0 multiplier used to form ALPHAREF.
The instructions at `0x00C3D3FE..0x00C3D429` select only `+0xBF0`
from the context. The current `+0xC00` remains an input to blend
enable and the [PixelLight alpha product](floor-material-alpha.md#upload-order).

V. MeshDrawTag initializer helper `0x00C417D0` seeds +0xAC to 1.0.
Getter cell `0x010D7A1C -> 0x00C45280` returns the address of
its whole +0xA0 vector. Setter cell `0x010D7A20 -> 0x00C45290`
replaces sixteen bytes at +0xA0..+0xAF, including alpha
(`0x00C45294..0x00C452AD`). The returned address is another
possible write alias. Current callers and this BGParts tag's retained
alpha remain conditions.

V. With the selected material still bound, `0x00C3CE10` returns
PRAM word bit 0x0002. Binding at `0x00C41490..0x00C414A5`
uses that result to set tag +0x1A mask 0x04. The alternate tag
slot 2, `0x010D7A0C -> 0x00C43FD0`, requires masks 0x04 and
0x08 both clear at `0x00C44024..0x00C44029`, before its +0xB9E
write at `0x00C44037`. Thus a retained alpha-test flag excludes
this selected 0x081A tag from raising +0xB9E through that entry.
Other admitted tags can enter it, and its ordinary completion clears
`+0xB9E` at `0x00C444B5`. The incoming context byte remains a condition.

V. Setter `0x00C47A30` writes its byte argument to context +0x776.
The inspected caller pairs request 1 and later 0 at
`0x00C26434/0x00C2656D`, `0x00BE8CE5/0x00BE8D7E`,
`0x00C9320C/0x00C932EE` and `0x00C933E6/0x00C934E4`.
Each selected tail writes zero on normal return. Draw order, reentry
and other writers remain separate conditions.

V. The `0x00C26420` scope provides a concrete reason why an entry
cache clear leaves a later cache state possible. It sets `+0x776` before
calling `0x00C48AB0` and collecting mask-1 drawables. The dispatch at
`0x00C26539..0x00C2653D` uses Drawable slot 7. Selected table cell
`0x010D6430 -> 0x00C39370` visits enabled tags and calls their
slot 1 at `0x00C393F8..0x00C393FC`, reaching ordinary
`0x00C439C0`. A material application can therefore reach
`0x00C3D340` with +0x776 set. Its common cache store still occurs
when the packed-state arm is bypassed. Clearing +0x776 at scope exit
leaves the material pointer and ALPHAREF as separate state.
The selected installed mesh's participation remains unobserved.

V. The stage chooser `0x00C41990` uses context +0xBA8 when nonnull.
Otherwise a nonzero +0x776 selects `0x00C64B00` at
`0x00C419F6..0x00C41A1A`. That helper returns an element of the
array held at `0x01374E84`, indexed by the +0x777 predicate.
At normal selection, a selected pixel or vertex candidate `+0x1C`
pointer that differs from its retained global clears the material cache
at `0x00C41A31/0x00C41A46`. The conditional pixel-wrapper comparison
is detailed below.
Current wrapper readiness remains a condition.

I. A cache hit can retain the correct ALPHAREF for repeated applications
of this static material if a prior admitted setup used its unchanged
reference and unit +0xBF0, and no intervening relevant state request
replaced that result. Under those conditions the hit preserves 179.
Blend state has its own `+0xC00` input. A first hit whose preceding
application bypassed setup still needs a valid reference from earlier.

U. The remaining first-use discriminator is a current admitted ordinary
setup or a proven valid cached-reference epoch. Constructor-zero guards,
a path match and a mode-2 record do not provide that epoch alone.
Selected tag alpha and actual shader readiness remain separate current
inputs. Runtime execution is unobserved.
All new instruction, table and call observations were corroborated by
LLVM 21.0.0 disassembly and Python PE section reads of the pinned image.

### Current context restoration and collection inputs

V. Frame preparation `0x00C48AB0` has no direct write to context
`+0xB9E`, `+0x776` or `+0xBA8`. Its cache reset at
`0x00C48C1E -> 0x00C3FF00` therefore does not establish those values.
Constructor values and completed scoped restoration remain distinct
from a current draw's inputs.

V. Setter `0x00C47850` compares its argument with context +0xBA8.
On inequality it replaces that pointer at `0x00C4785E` and requests
`0x004186A0(3)` at `0x00C47864`. Helper `0x00C24290` passes zero
on the renderer's inline context +0x30 at `0x00C24293..0x00C24298`.
This explicitly requests a null override. Calls at
`0x00C26FFA/0x00C278E2` and the tail jump at `0x00C2702D` reach the
helper. Its ordering before a particular ordinary collection remains
a current condition.

V. Collection helper `0x00C57DD0` reads drawable +0xBC through
`0x00C57DF9 -> 0x00C2E070` and requires it greater than zero before
the selected collection calls. For finite admitted values it writes
scheduler +0x808C as one only when drawable +0xBC or +0xC0 is below
1.0 and context +0xBA8 is null. The branch reads +0xC0 only when
+0xBC is at least 1.0 and reaches the +0xBA8 read only when either
comparison is below 1.0. The other admitted branch writes zero
(`0x00C57E16..0x00C57E45`). A nonpositive +0xBC exits before the
scheduler write.
This is an input to the mode-2 admission already described above.

V. Both retained-pair loops start their previous-drawable register at
zero (`0x00C585BA`, `0x00C589C9`). They obtain the current tag's
drawable through tag +0x10 at `0x00C58605` or `0x00C58A17`.
Inequality selects the drawable-change branch. Those branches supply
unit context +0xBF0 through the stores at `0x00C58687` and
`0x00C58AA2`. Equality skips those stores.

I. A first admitted tag with a nonnull drawable takes that loop's
change branch. Reuse of the immediately preceding drawable does not.
The installed model identity and mode-2 record alone do not identify
which branch a current occurrence takes or preserve the factor across
intervening callbacks.

U. The remaining placement-specific join is the current retained tag
and drawable occurrence with its context and preceding dispatch state.
The first unresolved current field in the selected collection helper
is drawable +0xBC at `0x00C57DF9`. Its static asset identity does not
provide that field, drawable +0xC0, context +0xBA8, the packed-state
guards, the retained-pair order or the material-cache epoch.
These instructions do not establish that tuple for ordinary Play.
Ghidra output was corroborated with section-mapped PE reads and bounded
LLVM disassembly of the pinned image. No retail execution was performed.

### Fresh BGParts drawable alpha and tag handoff

V. For the selected category-2 BGParts base, table `0x0106137C` slot 1
selects `0x00B8D680`, which returns 2. The key-zero wrapper's fresh branch
maps category 2 to actor type `0x14` at `0x00628D00..0x00628D0D`. The actor
factory subtracts `0x0B` at `0x007A02E2`. Creator index 9, stored at
`0x007A063C`, selects `0x0079FC60`. It calls `0x006234F0`, which installs
BgObjActor table `0x00FBA6DC` at `0x0062353D`. Its slot 15 selects
`0x00A602B0`. The base call at `0x00623335` reaches RaptureActor
constructor `0x007CEF80` and its
[retained model factory](bgchip-instance-resource-setup.md#display-factory-and-background-actor).
Its RaptureModelObject slots 2 and 1 select `0x00A630E0` and `0x00A61DF0`.
This path requires the registered factory, admitted fresh setup and
successful resource and model construction.

V. Both ordinary model builders call `0x00C3BFC0` for a new drawable D
(`0x00C4F9BF/0x00C5079F`). The constructor calls base `0x00C2EA70`
at `0x00C3BFF1` and installs DrawableObject table `0x010D6414`.
The base clears the vector at D+0xB0 and float at D+0xC0 at
`0x00C2EADC/0x00C2EAE3`. At `0x00C2EC4B/0x00C2EC52` it overwrites
both with `1.0` lanes from `0x00FB7A60`. D+0xBC is the last vector lane.

V. The [model builders' ownership path](../actor/body-mesh-pass-admission.md#ownership-before-registration)
attaches the component and Mesh to the MeshDrawTag and publishes D's tag
vector before model +0xD8. On admitted collection, `0x00C57E4B` writes
the current D to scheduler +8. At `0x00C57EBD`, D's slot 11
(`0x010D6440 -> 0x00C39A20`) walks D+0x39C/+0x3A0. Both calls to
`0x00C598B0` copy this D to tag +0x10 at `0x00C598C3` before testing
tag mask `0x01`. A successful bind of the selected nonnull material
through `0x00C41479..0x00C4148D` clears tag +0x1A mask `0x02`.
The helper `0x00C3CDD0` takes PRAM bit 0 via the return-one
`0x0041BAC0` branch. That bit is clear in word `0x081A`.

V. RaptureModelObject table `0x010653A4` has two admitted writer routes
when model +0xD8 is nonnull. Entry +0xD4 calls `0x008DE690 -> 0x00C2E050`
and stores the input at D+0xBC at `0x00C2E056`. Entry +0xE0 calls
`0x008DE700 -> 0x00C3A4E0`. Its first pass calls `0x00C33090` at
`0x00C3A54E` for each present component. It sends the input float to
tag +0xAC through slot 7 when the mask contains the bit indexed by tag
+0x133's low five bits. The selected bound PRAM byte +3 supplies zero
there. The second pass initializes an aggregate to `1.0` at
`0x00C3A564..0x00C3A574`. For each present component it calls
`0x00C33160` at `0x00C3A593` for selectors 0 through 31 and keeps a
result when it compares below the current aggregate. It stores that
aggregate at D+0xC0 at `0x00C3A5D7`. Other observed stores include the
`dr` parameter branch at `0x00C2F57C` and the paired copy at
`0x00C2F37F/0x00C2F3B8`. Their use on this occurrence is untraced.

I. If the same new D reaches the selected collection without a write that
changes the two unit lanes, `0x00C57DD0` admits the positive D+0xBC and
writes scheduler +0x808C zero without reading context +0xBA8.
For an admitted mode-2 tag retaining the clear mask `0x02`, that value
selects the direct insertion branch. Retained instance and tag ownership,
enable, intervening writes, preceding dispatch, packed-state guards and
material-cache state remain current conditions. Constructor and bind
results alone leave these conditions open.

Reproduce with the authenticated PE and two carriers above. Check the
category selector and creator store, both constructor edges and unit
stores, then the model and drawable table cells, tag bind, collector
store and writer sites using PE section reads and LLVM disassembly.

### First retained pair and packed-state admission

V. The [ordinary tag construction path](floor-model-render-path.md#draw-tags-and-indexed-submission)
zeros the signed word at tag +0x04 in constructor `0x00C44830`
(`0x00C4486A`). The same construction loop calls mesh attachment
`0x00C448E0` at `0x00C33638`. Attachment stores word 1 at
`0x00C448FB` after retaining the Mesh at tag +0x1C.

V. Dispatch `0x00C591D0` resets context +0x1A4 at `0x00C59252`
before calling `0x00C583A0` at `0x00C59263`. The first retained
pair loop requires either a nonzero scheduler +0x808E or a nonzero
+0x808D with global byte `0x01309F37` zero (`0x00C5854E..0x00C58567`).
The second requires +0x808E zero (`0x00C58908..0x00C58914`). Both test
the bit indexed by scheduler +0x802C in mask +0x8030
(`0x00C5856D..0x00C58582`, `0x00C5891A..0x00C58933`).
Constructor `0x00C59310` initializes the mask to all ones at
`0x00C5933C`. The setter reached through `0x00C23ED0` writes a
supplied mask at `0x00C57D64`.

V. The first loop's exit and skip paths rejoin before unit +0xBF0 and
zero +0x1A4 stores at `0x00C588BC` and `0x00C588FE`. Both loops
dispatch tag slot 1. On normal return, they copy the tag's signed word
to +0x1A4 at `0x00C5884B` or `0x00C58C66`. The optional
scheduler +0x80A8 callback then clears that word when it returns
nonzero (`0x00C5885E..0x00C58867`, `0x00C58C79..0x00C58C82`).
The copy follows the call even when the tag takes a no-draw return.

I. If the selected attached tag retains word 1 and leads an admitted
mode-2 pair loop with its nonnull drawable, the drawable-change branch
supplies unit +0xBF0. With +0x1A4 still zero at the slot 1 comparison,
`0x00C43A85..0x00C43AA1` clears the material pointer even if an
earlier pass cached the same material. The selected nonnull material
misses at `0x00C3D384` if no intervening call replaces that pointer.
Zero +0xB9E and +0x776 at their checks then admit the retained
`0x081A` word. If +0xBF0 stays unit, the [alpha conversion](#alpha-reference)
requests ALPHAREF 179 independently of tag +0xAC.

U. The current mask, pair order, tag word, context guard bytes and
intervening effects remain conditions. A first successful draw may
follow a retained pair that already changed +0x1A4. Construction
and completed scoped clears do not establish current guard values or
device state. Reproduce with section-mapped PE reads and LLVM
disassembly of the attachment, both loop entries and returns, and the
tag and material comparisons in the pinned executable.

### Selected background normal and special pixel wrappers

V. The selected installed SHD above contains three embedded pixel FILE
candidates. Their FILE offsets are relative to the full BRT carrier.
All three descriptor +0x18 bytes are zero, so these selected records do
not use the loader's external-code alternative.

| FILE offset | Name | Program bytes | Program SHA-256 |
|---|---|---|---|
| `0x0C20` | `w0f_b4_g0001_1h_000.fpo` | 4276 | `c7652511cc58b36bccb828bf9f7596f5fbf1bb906daa3ff47a0e31426aec6680` |
| `0x1D40` | `w0f_b4_g0001_1h_001.fpo` | 4904 | `c6425935ef8347d2c1325b7b82ca3116a50de4f667285f5b6a97cf1f97ba178c` |
| `0x30D0` | `w0f_b4_g0001_1h_002.fpo` | 5040 | `01b3bb12e736b42d4e072031121394e3addf88551e7bf3cfeaed4120a03df37a` |

V. The normal loader `0x00C2CAD0` calls the pixel candidate builder
`0x00C2C790` at `0x00C2CEC2` and links the result through
`0x00C2CEE6 -> 0x00C2D610`. Stores at `0x00C2CF0C/0x00C2CF2A`
write the holder and candidate in the retained eight-byte vector entry.
Normal selection `0x00C67090` searches that vector at `+0x18/+0x1C`.
It begins with selected index zero and rank 0xFF, applies candidate
`+0x20/+0x24` masks and chooses a strictly lower `+0x2C` rank
(`0x00C670F0..0x00C6711C`). No match retains index zero. The selected
entry yields its candidate at `0x00C671B4..0x00C671C2`. With the bundle
intact, the current request masks select among these three programs.

V. Initializer `0x00C64B30` stores a two-element candidate array at
`0x01374E84`. It builds index zero from the embedded PE program at
`0x010F80E0`, 432 bytes, SHA-256
`517bf02ae9a312f817f9fba30b7a107ce06663863220b49b757fa6c5d5230a47`,
and index one from `0x010F8290`, 464 bytes, SHA-256
`1212d1ef228f7815bce14d91875f216958e0d9e6c3646a407a2b1db507535196`.
The calls at `0x00C64B67/0x00C64B9F` use `0x00C2CA70`, which
calls the same builder at `0x00C2CAA9`. Both embedded programs and
the three normal programs begin with the ps_3_0 token 0xFFFF0300.
These are embedded special programs, not names selected from this BRT.

V. Candidate +0x1C is an owned compiled-wrapper pointer, not a fixed
shader number or a bytecode hash. The builder calls `0x00419590` at
`0x00C2C80E`, transfers its result and stores it through
`0x00C56E80` at `0x00C2C829`. The factory requests a fresh sixteen-byte
allocation through `0x00419C40` at `0x004195D6`. That helper calls the
allocator at `0x00419C9D -> 0x0040E110`. The factory initializes the
wrapper and supplies its +0x04 device-object destination to `0x0041B210`
at `0x00419612`. The wrapper is not interned. The device shader object inside
it can be shared through the
[device shader cache](shader-container-program-selection.md#device-shader-cache).

V. The stage chooser calls normal material selection at
`0x00C419CD -> 0x00C3D790`, whose call at `0x00C3D853` uses
`0x00C67090`. It publishes the selected pixel candidate to
`0x01374CAC` at `0x00C41A78`. The final binder reads that candidate
at `0x00C41AAE` and compares its `+0x1C` with `0x01328DB0` at
`0x00C41AB9..0x00C41ABF`. If they differ
and `0x004180B0` result bit 0x02 is clear, it stores the candidate's pointer
at `0x00C41ADE` before calling `0x0041C460`.
The stage chooser compares that global with the next selected pixel
candidate +0x1C at `0x00C41A2C`. Inequality clears the material cache
at `0x00C41A31`.

I. Successful, valid and simultaneously retained separate allocations
have different wrapper pointers. If the direct binder recorded either
special pointer and `0x01328DB0` still holds it, selecting a pixel candidate
from the intact normal bundle with context `+0xBA8` null and `+0x776`
zero clears the local material cache. This holds for each normal request
mask. The comparison uses the current global and survives only while it
retains the recorded pointer. Device acceptance remains unobserved.

U. Allocation or initialization failure, retired or replaced candidates,
address reuse, a nonnull +0xBA8 override and the binder's bit-0x02-set
alternative remain outside this conditional identity claim. This does
not establish current +0xB9E/+0x776, selected tag alpha, actual draw
participation or historical execution. Instruction and data observations
were checked against the pinned PE and selected BRT without executing them.

## Blend factors and operation

The blend selection at `0x00C3D489-0x00C3D4F5` runs for every material
application that reaches the packed-state block, independent of bit
`0x0001`. It tests bit `0x0100` first, then bit `0x0200`, and selects a
blend-operation index and a destination-factor index. The source-factor
index is always `6`.

| Word bits | Operation index | Destination index |
|---|---|---|
| `0x0100` set, `0x0200` ignored | `0` | `1` |
| `0x0100` clear, `0x0200` set | `4` | `1` |
| Both clear | `0` | `7` |

The operation setter `0x00A53E00` jumps to `0x0041D010`. That routine maps
the index through the table at `0x00F5971C` and sends the result to
identifiers `171` (`D3DRS_BLENDOP`) and `209` (`D3DRS_BLENDOPALPHA`). The
first entries of the table are `1, 4, 5, 2, 3, 1, 2, 3, 4, 5, 7, 8`. Index
`0` selects `1` and index `4` selects `3`. The factor setter `0x00BA0BC0`
calls `0x0041D050`. That routine maps both indices through the table at
`0x00F596E0` and sends the results to identifiers `19`, `20`, `207`, and
`208` (`D3DRS_SRCBLEND`, `D3DRS_DESTBLEND`, `D3DRS_SRCBLENDALPHA`,
`D3DRS_DESTBLENDALPHA`). The first entries of that table are
`1, 2, 3, 4, 9, 10, 5, 6, 7, 8, 11, 14`. Index `6` selects `5`, index `1`
selects `2`, and index `7` selects `6`.

With Microsoft's
[D3DBLEND](https://learn.microsoft.com/en-us/windows/win32/direct3d9/d3dblend)
and
[D3DBLENDOP](https://learn.microsoft.com/en-us/windows/win32/direct3d9/d3dblendop)
definitions, the three cases are:

| Word bits | Operation | Source | Destination |
|---|---|---|---|
| Neither `0x0100` nor `0x0200` | `D3DBLENDOP_ADD` | `D3DBLEND_SRCALPHA` | `D3DBLEND_INVSRCALPHA` |
| `0x0100` | `D3DBLENDOP_ADD` | `D3DBLEND_SRCALPHA` | `D3DBLEND_ONE` |
| `0x0200` alone | `D3DBLENDOP_REVSUBTRACT` | `D3DBLEND_SRCALPHA` | `D3DBLEND_ONE` |

The alpha-channel identifiers receive the same mapped values as the color
identifiers. This path does not write identifier `206`. Whether the blend
stage is active depends on identifier `27`, described above. Table entries
beyond those listed are not specified here.

## Anti-aliasing request

At `0x00C3D469-0x00C3D47E` the consumer extracts bit `0x0004`, stores it at
`0x01328F10`, and calls the setter at `0x0041C340`. The setter reads a mode
dword at `0x01329878` and sends an immediate code through the state helper:

| Mode | Identifier | Bit set | Bit clear |
|---|---|---|---|
| `0` | `154` | `0x314D3241`, bytes `A2M1` | `0x304D3241`, bytes `A2M0` |
| `1` | `181` | `0x434F5441`, bytes `ATOC` | `0` |
| `2` | `181` | `0x41415353`, bytes `SSAA` | `0` |

Other mode values write nothing. Microsoft's identifier list names `154`
`D3DRS_POINTSIZE` and `181` `D3DRS_ADAPTIVETESS_Y`. The values written are
four-character codes, not values from those states' ordinary domains. Reading
them as a driver-specific transparency anti-aliasing request is an inference.
Their effect on a given host is not established here.

## Light mask and context bytes

The consumer stores two derived context bytes before the alpha and blend
setup:

- At `0x00C3D3CD-0x00C3D3D8`, bit `0x0400` is stored at context byte
  `+0x773`.
- At `0x00C3D3B7-0x00C3D3C8`, bit `0x0040` is negated and passed to
  `0x00C483C0`, which stores it at context byte `+0x4E4`. The stored byte is
  `1` when bit `0x0040` is clear.

The routine at `0x00C3D5D0` stores zero to both bytes. Other callers of
`0x00C483C0` exist at `0x00C43AE1` and `0x00C440EB` and are not traced.

Byte `+0x773` has two readers:

| Locator | Observation |
|---|---|
| `0x00C22C32`, in `0x00C22A90` | After a guard on a byte at offset `+0x58` of a caller object, a loop appends up to four entries from the light block at context `+0x308`. The block's count byte is at `+0x150`, its entries start at `+0x30` with stride `0x24`, and entries whose dword at `+0xDC` equals `4` are skipped. When `+0x773` is zero, the loop also requires the per-entry enable byte at block `+0x148+i` to be nonzero. When it is nonzero, that enable byte is not consulted. |
| `0x00C230E5`, in `0x00C22DD0` | When `+0x773` is nonzero, the routine sends a four-lane splat of the float at `0x00FB7A60`, which is `1.0`, to the constant slot at `+0x128` of its object and returns. The constant uploads to slots `+0x130` through `+0x13C` and the later light-block pass, which also reads the enable byte at `+0x148+i` at `0x00C236A6`, do not run. |

The nonzero case therefore bypasses the enable mask in the first routine and
skips the later constant fill in the second. It does not skip the first
routine's light accumulation. The names of the constant slots and the
rendering meaning of the bypass are not established here.

Byte `+0x4E4` has three readers through the getter at `0x00C483D0`:
`0x00C22B03` in `0x00C22A90`, and `0x00C22EEF` and `0x00C23044` in
`0x00C22DD0`. Each reader proceeds when `+0x4E4` or the neighboring byte
`+0x4E5` is nonzero, so a set bit `0x0040` takes that path only when
`+0x4E5` is nonzero. The path in `0x00C22DD0` copies context data through
`0x00C48A30` into an object constant slot. The meaning of the data is not
established here.

## Depth bias

When bit `0x1000` is set, `0x00C3D444-0x00C3D461` loads the body floats at
`+0x24` and `+0x20` and calls `0x004182C0` with `+0x24` as the first
argument and `+0x20` as the second. That routine stores both floats at
`0x01328F1C` and `0x01328F20` and calls `0x0041CC00`. The first argument is
sent unchanged to identifier `175`, `D3DRS_SLOPESCALEDEPTHBIAS`. The second
argument is converted to double, divided by the double at `0x00F59890`, and
sent to identifier `195`, `D3DRS_DEPTHBIAS`. That double is `16777215.0`.
When the bit is clear, the block does not call the routine, so these two
states keep their earlier values.

## Packed word bit map

| Bit | Observed use in `0x00C3D340` | Tier |
|---|---|---|
| `0x0001` | Alpha blend enable, identifier `27`, also forced by the context floats | V |
| `0x0002` | Alpha test enable, identifier `15`, with alpha reference from body `+0x04` | V |
| `0x0004` | Anti-aliasing request code through `0x0041C340` | V for the code, I for the meaning |
| `0x0008` | Cull mode lookup, identifier `22` | V |
| `0x0010` | Depth write enable, identifier `14` | V |
| `0x0020` | Not read by `0x00C3D340` | V for the absence, U for other readers |
| `0x0040` | Negated into context byte `+0x4E4` | V for the store, U for the effect |
| `0x0080` | Not read by `0x00C3D340` | V for the absence, U for other readers |
| `0x0100` | Selects additive blend with destination `ONE` | V |
| `0x0200` | Selects reverse-subtract blend with destination `ONE` when `0x0100` is clear | V |
| `0x0400` | Context byte `+0x773`, light mask bypass and constant fill skip | V for the store and readers, U for the rendering meaning |
| `0x0800` | Depth test enable, identifier `7`, set by the factory for older resources | V |
| `0x1000` | Slope-scale depth bias from body `+0x24` and depth bias from body `+0x20` | V |

Bits `0x2000`, `0x4000`, and `0x8000` are not read by `0x00C3D340`. The
callees `0x00C40D00`, `0x00C402B0`, `0x00C56F30`, and `0x00C56FF0` are not
traced for reads of the word, so an absence here covers the consumer body only.

## Installed-file census

The word at PRAM body `+0x00`, read as a little-endian signed 16-bit value
by a Rust model-resource parser outside this repository, was tallied over the
`client` and `data` trees of one installed retail client. The parser exposes
the stored word, so the factory's version-dependent `0x0800` bit is not
applied. These counts are installed-file existence only. They do not say
which mesh is drawn, in which zone, or under which gameplay state.

- Meshes: meshes whose name resolves to a material that carries a PRAM
  word and whose word equals the row. Meshes with no matching material or no
  PRAM are not counted.
- Files: model files with at least one material carrying the word. A file is
  counted once per word whether or not a mesh uses that material, so a word
  can have more files than meshes.

| Word | Bits set among the listed ones | Meshes | Files |
|---|---|---|---|
| `0x0809` | `0x0001`, `0x0008`, `0x0800` | 3,261 | 1,629 |
| `0x080A` | `0x0002`, `0x0008`, `0x0800` | 42 | 42 |
| `0x080B` | `0x0001`, `0x0002`, `0x0008`, `0x0800` | 314 | 186 |
| `0x0810` | `0x0010`, `0x0800` | 119 | 100 |
| `0x0812` | `0x0002`, `0x0010`, `0x0800` | 88 | 73 |
| `0x0813` | `0x0001`, `0x0002`, `0x0010`, `0x0800` | 47 | 47 |
| `0x0817` | `0x0001`, `0x0002`, `0x0004`, `0x0010`, `0x0800` | 1 | 1 |
| `0x0818` | `0x0008`, `0x0010`, `0x0800` | 19,240 | 7,403 |
| `0x0819` | `0x0001`, `0x0008`, `0x0010`, `0x0800` | 1,744 | 1,757 |
| `0x081A` | `0x0002`, `0x0008`, `0x0010`, `0x0800` | 8,547 | 6,740 |
| `0x081B` | `0x0001`, `0x0002`, `0x0008`, `0x0010`, `0x0800` | 478 | 435 |
| `0x081D` | `0x0001`, `0x0004`, `0x0008`, `0x0010`, `0x0800` | 1 | 1 |
| `0x081E` | `0x0002`, `0x0004`, `0x0008`, `0x0010`, `0x0800` | 1 | 1 |
| `0x0909` | `0x0001`, `0x0008`, `0x0100`, `0x0800` | 144 | 143 |
| `0x0919` | `0x0001`, `0x0008`, `0x0010`, `0x0100`, `0x0800` | 1 | 1 |
| `0x0C01` | `0x0001`, `0x0400`, `0x0800` | 201 | 199 |
| `0x0C10` | `0x0010`, `0x0400`, `0x0800` | 21 | 21 |
| `0x0C12` | `0x0002`, `0x0010`, `0x0400`, `0x0800` | 982 | 889 |
| `0x0C13` | `0x0001`, `0x0002`, `0x0010`, `0x0400`, `0x0800` | 4 | 4 |
| `0x0C18` | `0x0008`, `0x0010`, `0x0400`, `0x0800` | 50 | 49 |
| `0x0C1A` | `0x0002`, `0x0008`, `0x0010`, `0x0400`, `0x0800` | 103 | 133 |

The rows sum to `35389` meshes over `21` words. No counted word has bit
`0x0020`, `0x0040`, `0x0080`, `0x0200`, or `0x1000` set. Among these model
materials, the depth-bias path and the reverse-subtract blend are therefore
never selected, and context byte `+0x4E4` is always stored as `1`.

## Interpretation boundary

For an interpreted runtime word `0x081A`, the listed bits enable alpha
testing, clockwise culling, depth writes, and depth testing on the stated
path. Word `0x0818` has the same listed bits except alpha testing is
disabled. This is arithmetic over the observed masks, not evidence that
either word belongs to a particular model, shader variant, or gameplay state.

Alpha reference depends on the body float and context factor. Blending also
depends on context. The selected installed draw and state restoration
remain open. The observations
do not establish texture aliases, a fixed cutoff, skeleton matrices, shader
output equivalence, another device-wrapper variant, or live retail parity.
