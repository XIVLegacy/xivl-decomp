# SparkleControl Source and Sequence

## Input and method

Observed against FINAL FANTASY XIV 1.23b ffxivgame.exe, build
2012.09.19.0001, 15996808 bytes, SHA-256
9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9,
image base 0x00400000. All locators are VAs. Ghidra CLI produced the
disassembly, xrefs and decompilation used to navigate the trace. Instructions,
branch operands, referenced tables and RTTI were checked against the identified
PE. LLVM objdump 21.0.0 and little-endian reads of the installed files verify
the ActionMenu sequence locators and offsets. Runtime selection and rendering
remain unproved.

## Property wrappers and dispatch

OBSERVED. Constructor 0x00990560 installs tables 0x0107801C, 0x01077EF4 and
0x01077EE0 at control offsets 0, 0xB4 and 0x194. Complete-object locators
0x0117EC94, 0x0117ECA8 and 0x0117ECBC identify those adjustments through type
descriptor 0x012BADA8, .?AVSparkleControl@Controls@Sqwt@@. The constructor
initializes the two wrappers with callback 0x009902D0 and stores class record
0x0135F7B4 at control +4 at 0x009906D6.

| Property | Info record | Id | Control wrapper | Setter | Apply target |
| --- | --- | --- | --- | --- | --- |
| Source | 0x0135F7F4 | 0 | +0x2A4 | 0x00990470 | 0x0098FE00 |
| Sequence | 0x0135F818 | 1 | +0x2AC | 0x00990250 | 0x00990280 |

OBSERVED. Initializers 0x00F26B40 and 0x00F26B60 bind the property names at
0x01077E5C and 0x01077E64 and ids 0 and 1. Both setters call generic helper
0x009BA4E0. Handler 0x009902D0 reads event +0x70, then descriptor +0x14, and
dispatches through table 0x0099037C. Id 0 reaches 0x009902F2 and calls
0x0098FE00 with the Source wrapper value. Id 1 reaches 0x00990305 and calls
0x00990280 with the Sequence wrapper value.

OBSERVED. Source apply zeroes control +0x2C0/+0x2C4. Its nonempty-input branch
calls 0x009A2270 and requires a nonnull result before reading unsigned 16-bit
values at returned-buffer +8/+0xA. At 0x0098FF0F..0x0098FF4D these become
binary32 values at control +0x2C0/+0x2C4. Conditional forwarding obtains an
object through 0x0093F880 and calls its virtual +0x60 slot. Sequence apply
0x00990280 similarly forwards through virtual +0x64 after its gate and nonnull
object check. The returned buffer is the package file, as the
[SPK package rule](sqwt-form-file-loader.md#spk-packages) states.

## Conditional DrawingToolContext path

OBSERVED. Getter 0x0093F880 checks 0x00974240, which reads global byte
0x0135C2B0. A nonzero gate returns null. Otherwise it can reuse control +0xA0
or call control virtual +0x54, storing the result at +0xA0. The common return
at 0x0093FAE2 loads that cached pointer. SparkleControl table 0x0107801C maps
slot +0x54 to 0x0093EF90. That method obtains the interface pointer through
0x00974220, global 0x0135C2AC, and with a nonnull interface calls virtual +4
using control +0xA8.

OBSERVED. Base constructor 0x009741F0 installs SqwtInterface table 0x01073574
and writes its receiver to global 0x0135C2AC. Constructor 0x0054E190 calls it
and installs table 0x00FA2D8C. Locator 0x01146664 and type descriptor
0x0126EB08, .?AVRaptureSqwtInterface@SqwtInterface@Main@Application@@,
identify that concrete interface. Its +4 slot is factory 0x005522D0.

OBSERVED. On its successful allocation path, the factory requests 0x10 bytes
and calls 0x00553D90, which installs table 0x00FA28E4. Locator 0x011459EC and
type descriptor 0x0126DFC8 identify
.?AVDrawingToolContext@SqwtInterface@Main@Application@@. The factory returns
this proxy only when its local-operation-0x24 call to 0x0054B0D0 returns
AL==1. Null allocation and other failure branches do not establish a proxy.
This constructed path does not type an arbitrary pre-existing cached object
or prove which runtime interface is selected.

| Property | Proxy slot | Target | Staging destination | Buffer +0x59 mask |
| --- | --- | --- | --- | --- |
| Source | +0x60 | 0x0055A260 | +0x27C | 0x08 |
| Sequence | +0x64 | 0x0055A2B0 | +0x2E0 | 0x10 |

OBSERVED. Both targets call 0x00559DE0. A null proxy +8 causes a 0x410-byte
allocation request and, on allocation success, construction through
0x0054D310. The result is cached at proxy +8. On the nonnull staging path,
the targets call 0x00445210 on the supplied value, pass destination/zero/100
to 0x009D2110, then destination/100/value-accessor-result/99 to 0x009DAB81.
They OR the distinct masks above into buffer +0x59 and set byte +0x5C to 1.
These are observed call arguments and writes. Encoding, truncation and
failure semantics of those helpers remain unknown.

## Dirty submission and code domains

OBSERVED. Consumer 0x0054ED88..0x0054EDDE tests the two dirty masks. Each path
requires global interface pointer 0x01336BA8, submits its staging destination
with size 100 through 0x0054B0D0, and clears its own mask only after AL==1.
A failure branches to 0x0054F0F2 before that clear.

The Sequence proxy at `0x0055A2B0` clears and rewrites the same 100-byte
field at `+0x2E0`. The consumer reads that field once per admitted submission
at `0x0054EDB8..0x0054EDDE`. If two sequence values reach the same staging
field before submission, the second replaces the first.

OBSERVED. At 0x0054B11F, helper 0x0054B0D0 adds 0x15 to its local operation.
It constructs an internal ScenePacket through 0x004EC080, submits through
the object at interface +0x20, virtual +0x0C, and returns that virtual call's
AL. The packet constructor writes a 16-bit code at +0x94 and a 16-bit payload
length at +0x96.

| Meaning | Local operation | ScenePacket code | Payload bytes |
| --- | --- | --- | --- |
| Source | 0x0F | 0x24 | 100 |
| Sequence | 0x10 | 0x25 | 100 |
| Proxy creation | 0x24 | 0x39 | 8 |

These are distinct internal code domains. Local operation 0x24 is not
ScenePacket code 0x24, and neither domain establishes a game network opcode.
The AL==1 branches do not prove runtime delivery.

### Ordinary Sqwt update and scene queue

STATIC. The [ordinary Sqwt update](sqwt-double-animation-clock.md#timer-dispatch-order-and-lifetime)
calls the timer wrapper at `0x005527C1`. After it returns, the update walks
the retained drawing proxies and calls `0x0054E890` at `0x00552841` when
proxy `+8` is nonnull. On an admitted visit that consumer first submits
proxy selection (local `0x22` at `0x0054E8FB`), then the dirty Source and
Sequence operations above, then dirty Percent (local `0x16` at
`0x0054EF28`). These are relative positions among the guarded submissions.

The [TimerIcon completion trigger](action-menu-timer-icon-style.md#observed-storyboard-completion-route)
requests `No_anime` and then `Effect_start` on the event source. On the
ordinary non-reentrant return path, both admitted writes to one proxy's
Sequence field occur before its flush. An admitted flush of that buffer
with no intervening overwrite submits `Effect_start` as its Sequence.
The setter forwards before calling its property notification helper at
`0x009C0321`. Alternate scheduling and reentry through notification
remain UNKNOWN.

STATIC. On the constructed interface path, `0x004B356E..0x004B3697` and
`0x004DC43C..0x004DC59B` supply the SceneModule retained at
RaptureSqwtInterface `+0x20` (`0x0054E207`). Its virtual `+0x0C` cell
`0x00F91DF4` selects `0x004E8390`, which calls the retry loop at
`0x004E8350`. The loop calls `0x004E82A0` to admit a copy into the
SceneThreadImpl ring at `+0x370`. The wrapper returns AL=1 at
`0x004E83A3` after the loop returns.

The scene job entry `0x004E9700`, registered at `0x004EAA15`, drains the
ring separately. It reads code from `+0x94` at `0x004E97F0`. The ordinary
route at `0x004E98D1..0x004E98F9` supplies that code, actor key from
`+0x90` and length from `+0x96` to `0x0060C140`, with the payload inline
at `+0x10` for length 100. The callee reaches keyed actor dispatch at
`0x007C93C0`. This establishes the
enqueue and consumer boundary. Which draw or present sees the resulting
state remains UNKNOWN.

## Guarded native cases and Source reader

STATIC. For the admitted WindowActor, dispatch at `0x007C95D3..0x007C95F2`
subtracts `0x15` and calls actor virtual `+0x274`. WindowActor cell
`0x00FF1F38` selects `0x007FA2B0`. With global `0x0134E06C` and a current
context at actor `+0x1A0`, the local `0x10` table entry at `0x007FA953`
selects index `0x0C`. Jump cell `0x007FA94C` reaches `0x007FA8EA`,
which calls the WindowContext dispatcher `0x008CEC60`.

OBSERVED. Handler 0x008CEC60 reads its local operation argument and uses an
unsigned upper bound of 0x28 before indexing table 0x008CF3B8. Entry
0x008CF3F4 selects case 0x008CF0F5 for local 0x0F. Entry 0x008CF3F8 selects
case 0x008CF144 for local 0x10. With their holder/state nonnull, both cases
copy 0x19 dwords from the supplied payload into stack storage. Source reaches
0x008E2F40 through holder helper 0x008CC0B0 and helper 0x0060B270. Sequence
uses existing state +0xD8 and reaches 0x008E3CF0.

OBSERVED. RenderSparkle table 0x01066910 links to locator 0x01176F5C and type
descriptor 0x012DDB68,
.?AVRenderSparkle@Renderer@Window@Actor@Scene@Application@@. The store at
0x008E0B0B installs that table. DrawingToolContext, this renderer identity and
the native handler remain separate. The full allocation and holder lifecycle
remain unresolved.

OBSERVED. On its reader path, Source loader 0x008E2F40 requires a nonempty
path. 0x007FA1F0 interns the path string through 0x007FA030, which returns null
for a null or empty string. The +0x14 field tested at 0x008E2FBA is the string
length set by 0x00404400. The loader stores the possibly null result
B of 0x009A2270 at receiver +0x6C at 0x008E2FF3, then checks B. On nonnull B
and successful 0x28-byte allocation, 0x008E303C calls 0x008E2E30 with B and index zero.

OBSERVED. Reader 0x008E2E30 uses nonnull B to select
P = B + u32LE(B + 0x14 + 4*i) at 0x008E2E70..0x008E2E78 and stores P at
reader +8. Null P skips the count/allocation loop. Otherwise the
unsigned word at P+4 bounds repeated 100-byte runtime allocation requests.
The loop latch at 0x008E2F03..0x008E2F17 rereads that word. The Source caller
uses index i=0. The allocation size is not a file record stride.

## Sequence name selection

OBSERVED. With a reader at renderer `+0x70`, `0x008E3CF0` passes the
sequence name to `0x008E3C30`. With section pointer `P` at reader `+8` and
a nonzero `u32LE(P + 8)`, the lookup sets `Q = P + u32LE(P + 8)`.
It scans up to `u16LE(Q)` entries in order. Entry `i` starts at
`E = Q + u32LE(Q + 4 + 4*i)`. The lookup compares the input and the
NUL-terminated name at `E + 4` byte for byte at `0x008E3C56..0x008E3C95`.
On a match it clears reader byte `+0`, clears the reader list at `+0x1C`,
and passes `u16LE(E)` to `0x008E35B0` at `0x008E3CD7`. That method stores
the selected index at reader `+4`. The renderer clears its fields at `+8`
and `+0xC` only if the lookup succeeds.

On the reader path at `0x008E3622..0x008E3677`, the selected index `j`
picks the record at `P + u32LE(P + 0xC + 4*j)`. The unsigned word at the
record start bounds the command loop. The first command starts at record
`+4`. The unsigned word at the command start advances the command pointer,
for example at `0x008E36A4` and `0x008E3931`.

## Template and package correlations

OBSERVED. client/sqwt/common/MapMarker.tpl, 15166 bytes, SHA-256
c9a9ddb8568e07bf67564e96328722c647a086ded15907900f73092c6706dba5,
decodes to 15158 XML bytes under the basename-keyed
[SQEX format](https://github.com/XIVLegacy/xivl-tools/blob/fd4c97d89eab3bbbf657021297e3d78156c63319/docs/formats/sqex.md#L35-L37).
Decode and re-encode reproduce the exact inputs. Its 16 SparkleControl
declarations use the three Source paths below and bind Sequence to XPath
@SparkleSequence in OneWay mode. This establishes declarations, not concrete
bound values, XML factory invocation or native instantiation.

The package identifiers below are relative to client/sqwt/. The raw-position
reads are in bounds for these inputs. 0x009A2270 is a per-thread map keyed by
the exact path. It returns the file bytes that 0x009A1DB0 loaded through
0x00910360. The [SPK package rule](sqwt-form-file-loader.md#spk-packages) gives
the file choice. The correlations stay conditional on a load of these Source
paths, which was not observed.

| Package | Bytes | SHA-256 | u16 pair +8/+0xA | u32 +0x14 | u16 at selected offset +4 |
| --- | --- | --- | --- | --- | --- |
| common/mapMarker.le.spk | 7016 | fda4bc86fc133aabffe460dff7370f22193c500d62a3e578992c153db3938c1b | 200, 200 | 472 | 1 |
| common/mapMarkerAetheryte.le.spk | 472 | 9622068b6edf47c445f556c45a5a888962584bad3f5ab40b5741c2e8dccc2a08 | 32, 32 | 48 | 1 |
| common/mapMarkerSymbol.le.spk | 8380 | 517c0ef62c909b1ce6b96507939446a3a522b844e25622932d765419ba92de04 | 32, 32 | 584 | 1 |

The selected offsets use index zero in the reader formula. Each selected
offset plus six bytes is in bounds. The values do not establish sequence
counts or record layouts.

The [MapScreen package-path boundary](https://github.com/XIVLegacy/xivl-client-structs/blob/5bcd83fb29bf4f9493591b86dfce993f2680dea9/manifests/s2c_018d_map_marker_presentation.json#L208-L211)
records callbacks 0x0067C220/0x00680810 and package literal 0x00FC3390.
Package-path use does not establish group_marker_data, MapMarkerParty or
wire-record ownership.

## Selected Aetheryte marker sprite

The [marker resource crosswalk](https://github.com/XIVLegacy/xivl-client-data/blob/3fdca48f2ab6d61187b10a1e04f02326661270f7/derived/map_marker_resource_crosswalk.csv#L53-L54)
joins Visible `ma00001` to the Aetheryte and AetheryteUnder rows.
The authenticated MapMarker.tpl declarations at lines 84 and 91 use
32 by 32 SparkleControls with `common/mapMarkerAetheryte.le.spk`
and a OneWay `@SparkleSequence` binding.

For the authenticated 472-byte SPK above, the section cell at
`0x14` selects type-2 root `0x30`, which declares one track and six
records. Its name table at `0x54` resolves `ma00001` from entry
`0x7C` to record index 1. The native lookup passes this index at
`0x008E3CD7` and the reader resolves record `0xC8` at
`0x008E3635..0x008E363E`.

The command at file `0xCC` sets the stop byte through
`0x008E369D..0x008E36AF` and advances within the record. The
mask-zero command at file `0xD8` still executes on that step. It
selects track 0 and section 2, with unit scale and color and zero
cross terms and translation. The retained stop prevents later
root record evaluation through `0x008E3619..0x008E361C`.

The section dispatch at `0x008E3318..0x008E337C` selects the
direct type-1 section `0x154`. Its leaf at `0x158` has an identity
transform and refers to the type-0 rectangle at `0x148`. The
quad call at `0x008E1C57` supplies local destination and source
`(0,0,32,32)`, with unit RGBA before parent modulation.

The same-stem `common/mapMarkerAetheryte.win32.gtex` is 8224
bytes, SHA-256
`88ed526d70d3d05dd6603993e4dec63036c3c314ca74e47be54a9c0653397db0`.
Its format index 4, 64 by 32 extent, depth 1 and single mip put the
8192-byte surface at `[0x20,0x2020)`. The source rectangle selects
its left half. The loader divides 1000 by the SPK rate 30 at
`0x008E3249..0x008E3255`. The resulting 33 ms tick can sample
and draw on the first admitted due frame at `0x008E3AB3` and
`0x008E3C12`.

These observations require the named texture lookup, admitted row
binding, reader state and parent composition. Live row delivery, placement,
clipping and pixels remain unknown.

## Level-up package

MEASURED. `client/sqwt/system/ingame/levelup.le.spk` is 3512 bytes, SHA-256
`23536f8bcaae99d00cac4b0649868a9e380f3252416903173f91d6c284bf13cf`. The reads
use the section, record and leaf layouts of
[Clock and selected records](#clock-and-selected-records) and
[Selected command and leaf fields](#selected-command-and-leaf-fields). The
little-endian u16 words at `+4`, `+6`, `+8`, `+0xA`, `+0xC` and `+0xE` are
256, 101, 280, 200, 60 and 51. The 101 section cells start at `0x14`. By the
[clock rule](#clock-and-selected-records), a rate of 60 gives a 16 ms
interval.

Section 0 starts at `0x1A8` and has type 2, one track and 51 records. Its name
table at root `+0xD8` maps `stop` to index 0 and `start` to index 1. Record 0
holds a 12-byte mask `0x80` command with selector 1, then an 8-byte mask
`0x00` sample of track 0, section 2. Records 1 to 49 each hold one such sample.
Record `k` selects section `2k` for `k` from 1 to 50. Record 50 holds the same
stop command before its sample of section 100.

Sections 1 to 100 alternate a type 0 rectangle and a type 1 leaf section. Each
leaf section has one leaf that refers to the section before it, with
`sx, sy` of 1 and zero cross terms and translation. Rectangle number `n`,
counting from 0 in section order, is 280 by 200 at
`x = 280 * (n mod 7)`, `y = 200 * floor(n / 7)`.

The same-stem `levelup.win32.gtex` is 4194336 bytes, SHA-256
`9b1f1a552eb95273e181ffbbcf53f7e6fad2532f25e38728fe96e9cc10de1748`. Its header
declares format index 26
([DXT5](gtex-pwib-loader.md)), one mip and a 2048 by 2048 extent. The
[LevelUp popup](sound-effect-triggers.md) page owns the form that plays this
package. Rendered output was not observed.

## ActionMenu completion package

The [ActionMenu TimerIcon style](action-menu-timer-icon-style.md#observed-form-and-style-declarations)
declares `common/timerEffect.le.spk` and the sequence names `No_anime`
and `Effect_start`. The named files in the build `2012.09.19.0001` install
are under `client/sqwt/`.

| File | Magic | Bytes | SHA-256 |
| --- | --- | --- | --- |
| `common/timerEffect.le.spk` | `SPKL` | 424 | `bcb3d8cf8fefce3bf77b0ab553226204f494153ed776458357b20ade4a8c1000` |
| `common/timerEffect.win32.gtex` | `GTEX` | 16416 | `9adacfe8e813660d427bcf2d712a8741c929fc5c89e55d25f2ada5edb1c47397` |

OBSERVED. In the SPK file, the unsigned words at `+8` and `+0xA` both
read 80. The index-zero section cell at `0x14` selects `P = 0x24`. The
unsigned word at `P + 4` reads 1. The dword at `P + 8` reads `0x30`, so
the sequence lookup formula selects `Q = 0x54`, where the entry count is 2.
The cells and records below apply those formulas to the file offsets.

| Sequence name | Table cell | Name entry | Selected index | Selected record | First command |
| --- | --- | --- | --- | --- | --- |
| `No_anime` | `0x58` | `0x60` | 0 | `0x84` | `0x88` |
| `Effect_start` | `0x5C` | `0x70` | 1 | `0x94` | `0x98` |

Each selected record contains one command whose leading unsigned word is
12. These offsets establish how the checked formulas would select the
named records if the renderer's package buffer holds this file.

OBSERVED. The Source loader takes the prefix before the first period at
`0x008E3072..0x008E30B0`. The declared source therefore supplies the stem
`common/timerEffect`. Helper `0x00933B80` qualifies the stem using runtime
path state. The loader passes `.gtex` and flag 1 to `0x00D39290` at
`0x008E3140..0x008E3179`. Its callee `0x00D38E50` adds `.*` at
`0x00D38F38` and the extension at `0x00D38FD6`. The resulting search
pattern uses `timerEffect.*.gtex`. When that probe fails,
`0x008E31A7..0x008E31E5` appends `.win32` and then `.gtex` to the
qualified stem. At `0x008E323B` the loader calls `0x00CA2590` with the
selected path. The installed sibling matches the search pattern and the
fallback name. The runtime root, probe result and texture resolution
remain unknown.

## OBSERVED ActionMenu completion render samples

The selected inputs are the installed timerEffect SPK and GTEX pinned in
[the completion package](#actionmenu-completion-package).
The GTEX is format index 4 (`D3DFMT_A8R8G8B8`), 64 by 64, depth 1,
flags 0 and one mip. Its offset table at `0x18` selects the 16384-byte
surface at data base `0x20`. These are checks of the installed files.
The runtime buffer and texture identity remain conditional.

### Clock and selected records

On successful construction, `0x008CC116..0x008CC137` constructs
RenderSparkle, stores it at WindowContext `+0xD8` and `+0xC8`, and sets
renderer byte `+4` to 1. The admitted WindowContext draw at
`0x008CEA7C..0x008CEAA8` visits that slot and calls renderer virtual
`+4`. Cell `0x01066914` selects `0x008E3A40`, which requires its
SPK buffer `+0x6C` and a nonnull named texture result from `0x00CA2190`
at `0x008E3A6B`. On the selected file, B-relative word `+0xC` is 30.
The loader divides integer 1000 by that word and stores 33 at renderer
`+0x74` (`0x008E3249..0x008E3255`).

A successful name selection clears the reader stop byte and renderer
deadline (`0x008E3CA1..0x008E3CD7`, `0x008E3D04..0x008E3D0F`).
On an admitted render with deadline zero, `0x008E3A7B..0x008E3A99` seeds
the deadline from `timeGetTime`. The due loop at
`0x008E3A99..0x008E3AD4` calls the reader `0x008E3600` once per due
step while the unsigned 64-bit deadline is at or before the zero-extended
clock reading. Each step adds 33 ms to that deadline. The renderer draws
after that loop at `0x008E3C12`. The first step can be due in the same draw that seeds
the clock. A later draw can process several steps before submitting a
quad.

The `Effect_start` lookup selects record 1. Its section count word at
`P+6` is 9, and the advance at `0x008E398B..0x008E39A2` visits records
1 through 8 on consecutive due steps. The table gives only the decoded
effective numerators consumed by this path. Omitted scale or alpha lanes
use the implicit default numerator 1024. Every sample command uses track
0 and selected section index 3 in words `+4/+6`.

| Record | Sample command offset | Mask at command +2 | X/Y scale numerator | X/Y position numerator | Alpha numerator |
| --- | --- | --- | --- | --- | --- |
| 1 | `0x98` | `0x04` | 1024 | 800 | 1024 |
| 2 | `0xA8` | `0x04` | 1024 | 800 | 1024 |
| 3 | `0xB8` | `0x05` | 1023 | 800 | 1024 |
| 4 | `0xCC` | `0x0D` | 1130 | 800 | 595 |
| 5 | `0xE8` | `0x0D` | 1199 | 800 | 320 |
| 6 | `0x104` | `0x0D` | 1244 | 800 | 140 |
| 7 | `0x120` | `0x0D` | 1271 | 799 | 35 |
| 8 | `0x148` | `0x0D` | 1280 | 800 | 0 |

The scale and color lanes divide signed words by 1024 and use 1 for
each omitted lane (`0x008E37E2..0x008E3823`,
`0x008E38AB..0x008E392C`). RGB is 1 throughout. Position divides each
signed word by 20 (`0x008E3863..0x008E38A6`). The constants are
`0x01050B00` (binary64 1/1024), `0x00FB6E90` (binary64 20) and
`0x00F54F70` (binary32 1). These paths store binary32 components.
Mask bit `0x02` is clear throughout and its transform terms are zero
(`0x008E3823..0x008E3863`).

In record 8 the preceding command at `0x13C` has mask `0x80` and
selector 1 at `+4`. Dispatch cell `0x008E3A20` selects `0x008E369D`,
which sets the reader stop byte and continues the same command loop.
The alpha-zero sample therefore applies in that step. The stop byte
bypasses future root command evaluation and suppresses record advance
(`0x008E3619..0x008E361C`, `0x008E398B..0x008E398E`).
Nested reader work can still run at `0x008E39A9..0x008E3A08`. The held
terminal state can reach draw submission with packed alpha zero. The
shared state flush requests alpha test GREATER 0 at
`0x00CA34AE..0x00CA34D7`, which rejects those fragments when active.

### Selected command and leaf fields

OBSERVED. For a type-2 reader section `P`, the track count is `u16LE(P+4)`
and the record count is `u16LE(P+6)` (`0x008E2E97..0x008E2F17`,
`0x008E3990..0x008E39A2`). The section-relative record offset table
starts at `P+0xC` and has four bytes per entry. At each record `R`,
`u16LE(R)` counts the commands and the first starts at `R+4`
(`0x008E3635..0x008E3677`). For a command `C`, `u16LE(C)` is its byte
length including the length word, and `u16LE(C+2)` is the mask. The
loop advances by that length at `0x008E36A4..0x008E36AF` or
`0x008E3931..0x008E3940`.

The sample branch reads the unsigned track and section indices at `C+4`
and `C+6` (`0x008E3785..0x008E37CA`). Its payload cursor starts at
`C+8` and advances through each present group in mask order. The
selected masks use these layouts, with all channel words signed and
little-endian. The lengths are the values in the selected file.

| Mask | Length | Channel words at command-relative offsets |
| --- | --- | --- |
| `0x00` | `8` | None |
| `0x04` | `12` | X and Y position at `+8/+0xA` |
| `0x05` | `16` | X and Y scale at `+8/+0xA`, then X and Y position at `+0xC/+0xE` |
| `0x0D` | `24` | Scale and position as in `0x05`, then R, G, B and A at `+0x10/+0x12/+0x14/+0x16` |

The cursor steps and signed reads are at `0x008E37E2..0x008E38A6`
and `0x008E38AB..0x008E3904`. Mask `0x00` is the nested record's
sample. The stop command with mask `0x80` is 12 bytes in this file.
Its selector is `u16LE(C+4)` and the selector-1 arm reads no channel
words (`0x008E367D..0x008E36AF`). The root has one command per record
through record 7, then a stop command followed by a sample in record 8.
The nested reader has one track, one record and one command.

OBSERVED. Let `S(i) = B + u32LE(B+0x14+4*i)`. `0x008E3318..0x008E337C`
dispatches on `u16LE(S(i))` and retains the type-1 section pointer for
leaf draws. The leaf count is `u16LE(S(i)+2)`. Entry `k` starts at
`L = S(i)+4+0x1C*k` (`0x008E1B24..0x008E1B57`,
`0x008E1C5C..0x008E1C76`). `u32LE(L)` selects a rectangle
section through `S`. The six little-endian binary32 words at `L+4`
through `L+0x18` are `sx, sy, x_to_y, y_to_x, tx, ty` in that order.
The stores at `0x008E1B5E..0x008E1BBC` populate an identity matrix so
the local transform is `(sx*x + y_to_x*y + tx, x_to_y*x + sy*y + ty)`.
The rectangle section supplies unsigned little-endian X, Y, width and
height at `+4/+6/+8/+0xA` (`0x008E1BD0..0x008E1C57`). Its leading word
is zero in the selected file.

For bounded extraction of this file, check each offset cell and referenced
span before following it. The four section cells occupy `[0x14, 0x24)`.
Their sorted destinations and the file end bound the root, rectangle,
leaf and nested reader spans at `[0x24, 0x160)`, `[0x160, 0x16C)`,
`[0x16C, 0x18C)` and `[0x18C, 0x1A8)`, respectively. The name offsets
use `Q` as their base and each selected name terminates within the root
section. The root and nested record tables fit in their sections, and
each counted command fits its record, ending by the next record or the
section end. The selected leaf count and stride fit its section and
its crop fits the associated GTEX surface. These are bounds for the
selected extraction, with retail malformed-input handling still unknown.

### Quad and default blend

The command path selects the track and sets its active bit at
`0x008E3785..0x008E37BA`. A changed section index reaches
`0x008E32E0` at `0x008E37CA`. That loader resolves
`B + u32LE(B + 0x14 + 4*i)`. Index 3 selects a type-2 nested reader
at file offset `0x18C`. Its one record at `0x19C` selects type-1
section index 2 at `0x16C`. The nested step occurs through
`0x008E39DE..0x008E3A08`. The type-1 section has one leaf entry,
selects section index 1 at `0x160`, and supplies the identity XY
scale with translation `(-32, -32)`. The selected rectangle words
at `0x164..0x16A` are `(0, 0, 64, 64)`.

Draw `0x008E1930` visits active tracks at `0x008E1968..0x008E1980`.
The consumer `0x008E19A0` composes the parent and track matrices through
`0x0042EDB0`, multiplies the track and parent color components, and
clamps the products to `[0, 1]`. It recurses for the nested reader at
`0x008E1B13`. The leaf applies its matrix at `0x008E1BC5..0x008E1BCB`
and submits the destination rectangle `(0, 0, 64, 64)`, source rectangle,
color and named texture at `0x008E1BD0..0x008E1C57`. In effect-local
coordinates, each axis of the quad is `t + s * (p - 32)`, where
`p` is 0 or 64, `s` is the decoded scale and `t` the decoded position.
For example, the first sample covers `[8, 72]` on each axis before
the renderer and window transforms. The outer renderer loads XY scale
from `0x012DCDD0` and applies optional translation from its
`+0x7C/+0x80` (`0x008E3AE0..0x008E3C07`).

### TimerIcon draw order and translation-only placement

STATIC. The WindowContext factory at `0x008CC150` uses kind `0x15` to
construct RenderTimerIcon when cache `+0xDC` is empty. It stores the
result at `+0xDC` and publishes the cached pointer to draw slot `+0xC4`
at `0x008CC1D3..0x008CC1E3`. The Sparkle factory publishes to slot
`+0xC8` at `0x008CC137`. The admitted draw loop at
`0x008CEA7C..0x008CEAB0` visits `+0xC0`, `+0xC4` and `+0xC8` in order
and calls virtual `+4` on each nonnull enabled renderer. In a context
holding both expected renderers, the enabled RenderTimerIcon visit
precedes the enabled RenderSparkle visit. Cache reuse alone does not
identify the object in slot `+0xC4`.

The local origin producer at `0x0093F8E9..0x0093F8FE` reaches proxy
slot `+0x34`, whose target `0x0055A000` stores integer-truncated X and
Y as binary32 with zero Z. Flush `0x0054F03C..0x0054F055` sends local
operation `0x0E`. The consumer at `0x008CF0A9..0x008CF0E5` retains the
local XYZ values in context `+0x28/+0x2C/+0x30`. In the additive update
branch at `0x008CDA9E..0x008CDB0B`, context `+0x34/+0x38/+0x3C` receives
the local origin or its sum with the current parent's accumulated origin.
The draw path with null transform fields `+0x20/+0x24` uses `0x008CF860`
to build a translation matrix from that accumulated origin.

RenderSparkle initializes its offset pair to zero at `0x008E0B30..0x008E0B3F`.
Operation `0x13` can replace the pair through `0x008CF1C0..0x008CF1E0`
and `0x008E0C20`. Both scale axes use the binary32 at `0x012DCDD0`, whose
file value is 1.0. Operation `0x0C` can change it through `0x008CF06F`
and `0x008DF476`. For the translation-only context, retained scale 1
and zero renderer offset, the selected first sample spans accumulated
origin plus `[8, 72]` on both axes before projection. Active transforms,
the actual stock ancestors and effective scale and offset remain UNKNOWN.

The context passes its clip substate to `0x008CBEF0` at
`0x008CE832..0x008CE838` before visiting the renderers. The admitted rectangle path at
`0x008CBF15..0x008CBF2C` passes `(L, T, L + W, T + H)` to `0x00CA3E30`.
The runtime stock clip remains UNKNOWN.

### Texture sampling and blend

The quad dispatch `0x00CA5760` selects `0x00CBC910` or `0x00CBAB20`
by global `0x013764A0`. That global is a
[pass mode](sqwt-draw-commands.md#batching), 0 for the screen tree and 1 for
windows attached to actors. The screen tree therefore uses `0x00CBC910`.
Both normalize the source rectangle by the
texture dimensions and pack color through `0x00CB9640`, which clamps
and truncates each component times 255. With a white parent, the selected
vertex alpha bytes are `255, 255, 255, 148, 79, 34, 8, 0`. Both paths
select pixel program 1. Its bounded decode at `0x0110A680` multiplies
the sampled texel by interpolated vertex color. See
[the shared quad programs and device state](npcsay-backdrop-draw.md#states-and-programs).

RenderSparkle initializes blend byte `+0x78` to zero at `0x008E0B2D`
and forwards it through `0x00CA4170` at `0x008E3B00`. A local
operation `0x12` can change it through `0x008CF19E` and `0x008E0C10`.
With the constructor mode retained, `0x00CA38E8..0x00CA393A` enables
blending and supplies `SRCALPHA` and `INVSRCALPHA` to both the color
and alpha factor lanes, and `ADD` to both operation lanes. The factor
and operation wrappers are `0x0041D050` and `0x0041D010`. The
separate-alpha enable is state 206 set to 1 by `0x0041C480`, called at
`0x00A487A0` during device setup. With it enabled, a
source alpha `a` gives color `src_rgb*a + dst_rgb*(1-a)` and target
alpha `a*a + dst_a*(1-a)`.

### Projection boundary

These inputs support a bounded preview of the centered, expanding textured
quad and its recorded alpha fade using the installed texture and the
default blend. The selected WindowContext path still applies its actor
and state gates at `0x008CE7D9..0x008CE813` and its context color and
transform. The clipping helper `0x008CBEF0` forwards only with clip
substate `+0x15` nonzero. Substate `+0x14` equal to 1 requests disable.
When the pass mode `0x013764A0` is zero, as in the screen tree,
`0x00CA3E30` uses the rectangle and scissor route at `0x00CA3C60`. The
pass for windows attached to actors forces scissor disable.
Live command delivery, the runtime package and texture joins, window
placement and clipping, retained blend mode, draw cadence and pixel
parity remain unresolved.

## BootupMenu selection sparkle

MEASURED. The standard [BootupMenu template](sqwt-keyframe-target-binding.md#bootupmenu-bound-opacity-targets)
declares eight SparkleControls at lines 100, 109, 118, 127, 136, 145, 154
and 163. Each uses `Source=system/bootup/select.le.spk`, `Blend=0` and
`VisualOpacity=0`, and omits `Sequence`. Each declares left and top
alignment, margin `-20,-10,0,0`, height 20 and no width, and sets
`IsEnabled`, `Focusable` and `IsHitTestVisible` false. The selected
template's four bound enter, leave, anchor and anchor-lost DoubleAnimations
target the named control's local `VisualOpacity`.

| File under `client/sqwt/system/bootup` | Bytes | SHA-256 |
| --- | ---: | --- |
| `select.le.spk` | 2088 | `9ba2bb970c04985c6fe4a55582b7a4cbe79b9c5d295909e7167f97d1d9db379c` |
| `select.win32.gtex` | 1048608 | `58d666b159961870069acccab4399e716f8fa681f4615a07d043af455e90fa6e` |

The SPKL words at `+4`, `+6`, `+8`, `+0xA`, `+0xC` and `+0xE`
are 256, 61, 360, 60, 30 and 30. The 61 section cells occupy
`[0x14, 0x108)`. Section 0 is type 2 at `0x108` with one track,
30 records and name table offset zero. Its record offset table occupies
`[0x114, 0x18C)`. The first record starts at `0x18C`, and the last
occupies `[0x2E8, 0x300)`. The root ends at `0x300`.

As in the [level-up package](#level-up-package), sections after the root
alternate a type-0 rectangle and a type-1 leaf. For record index `k`
from 0 through 29 the sample is mask `0x00`, length 8, track 0 and
section `2k+2`. Its leaf count is one. The leaf selects the preceding
rectangle and uses the identity transform. Each rectangle fits a 12-byte
section and each leaf fits a 32-byte section. The last leaf starts at
`0x808` and ends at the file boundary `0x828`. Every source rectangle
is 360 by 60 at `x = 360 * (k mod 2)` and
`y = 60 * floor(k / 2)`. The last record has a 12-byte mask-`0x80`
command before that sample.

The [GTEX header](gtex-pwib-loader.md#gtex) gives format index 26 (DXT5),
one mip, flags zero, width and height 1024, depth 1 and data base `0x20`
at header `+0x14`. The surface table entry at `0x18` is zero. The DXT5
block surface fits `[0x20, 0x100020)` and contains every crop. An
in-memory alpha-block decode finds zero and 255 in each crop. The first
crop has 10882 texels with alpha greater than zero. The
[shared texture path](#actionmenu-completion-package) uses the
`system/bootup/select` stem and can select the installed sibling.

### Initial record and terminal jump

STATIC. Source creates the reader for section 0 at
`0x008E3034..0x008E3050`. The constructor clears its stop byte and
record index at `0x008E2E61..0x008E2E67`. The first admitted step
reads index 0 at `0x008E3635..0x008E363E`. Name matching needs a
nonzero `P+8` offset (`0x008E3C40..0x008E3C45`). This package can
start without a Sequence write.

The leading command in record 29 is at `0x2EC`. It has selector 2,
target 0 and a nonzero word (1) at command `+8`. Selector cell
`0x008E3A24` selects `0x008E36C5`. That branch sees the nonzero
word and its zero local counter from `0x008E3622..0x008E3629`. It
reaches `0x008E397A..0x008E3986`, sets reader index 0 through
`0x008E35B0` and re-evaluates record 0 in the same step. The sample
after the branch is bypassed. In default playback the reader steps sample
records 0 through 28 and then record 0 again. Each draw uses the retained
state after its due steps.

The [render clock](#clock-and-selected-records) uses 33 ms steps for
this package. The fresh RenderSparkle constructor zeros its deadline
at `0x008E0B11..0x008E0B14`. When that deadline remains zero, the
first admitted draw with a loaded package and resolved texture seeds
it from `timeGetTime`. One draw can process multiple due steps. The
admitted draw is distinct from the animation trigger and its sample
clock. The actual first admitted draw and present time remain UNKNOWN.

### Effective opacity and blend

STATIC. The bound sample requests the inherited VisualOpacity
descriptor `0x0135988C` on the resolved SparkleControl. Its
[Visual property route](sqwt-keyframe-target-binding.md#observed-mixed-numeric-target-writes)
uses the same context callback and tool flush as the other Visual
controls. On the admitted SparkleControl proxy path above, the update
at `0x0054EC3B..0x0054EC5E` sends the four floats as local command 0.
WindowContext cell `0x008CF3B8` selects `0x008CECCB`, which calls
`0x008CC2A0` to store the first float as local alpha `+0x11C`.
The draw at `0x008CE83D..0x008CE8ED` multiplies local RGBA by the
parent effective RGBA when a parent is present. The effective alpha
and extent gates at `0x008CE9F6..0x008CEA48` precede the renderer
visit. Finite effective alpha zero bypasses the RenderSparkle call.

The draw argument setup at `0x008CEA77` puts the effective color
pointer at argument `+0x10`. Both RenderSparkle transform branches
load that pointer (`0x008E3B2E`, `0x008E3BF2`) and pass it to
the reader draw at `0x008E3C12`. The active leaf path multiplies
and clamps RGBA at `0x008E19C8..0x008E1AEC`, and submits the
quad at `0x008E1C57`. In the selected mask-0 samples the leaf
inherits the effective context RGBA through unit track color. The
[quad path](#texture-sampling-and-blend) packs the vertex color and
multiplies it with the texture sample.

Blend descriptor `0x0135F83C` gets id 2 at `0x00F26B80..0x00F26B99`.
Change dispatch cell `0x00990384` selects `0x0099034D`, which
forwards the byte at control `+0x2B4` through proxy virtual
`+0x6C` on its admitted branch. Cell `0x00FA2950` selects
`0x0055A320`, staging the value at tool `+0x408`. The flush
`0x0054EDE8..0x0054EE16` submits local `0x12`. WindowContext cell
`0x008CF400` selects `0x008CF19E` and reaches `0x008E0C10` with
a renderer present. That method stores the low byte at renderer
`+0x78`, which starts at zero. The draw forwards it at `0x008E3B00`.
Both the constructor value and the admitted stock value select
the documented [mode-0 blend](#texture-sampling-and-blend).

### Arranged control and quad origin

MEASURED. The selected Label content template is a lone ContentPresenter
at line 83. Each row Label contains a Grid with no track declarations
at lines 99, 108, 117, 126, 135, 144, 153 and 162. Its SparkleControl
has no attached Grid position or span and declares neither a
`RenderTransform` nor `ClipToBounds`. The outer menu template holds the
rows on Canvases beneath a StackPanel. Their current Label origins are
separate layout inputs.

STATIC. Source apply puts the package dimensions in control
`+0x2C0/+0x2C4` at `0x0098FF3F` and `0x0098FF4D`. The measure
and arrange cells of SparkleControl table `0x0107801C` select
`0x0098FFD0` (+0xDC) and `0x00990010` (+0xD8). Measure returns that
pair times inherited scale `+0xC8`. Arrange calls the base child
arrange at `0x00990022`, then returns the same scaled package pair
at `0x00990027..0x00990050`. These override outputs are intermediate
layout values. The [scale getters](sqwt-layout-scale.md#virtual-dispatch)
use separate `+0xC4`, `+0xC8` and `+0xCC` lanes for authored
dimensions, natural dimensions and the margins on this path.

The [measure wrapper](sqwt-number-input-button-frames.md#layout-minimum)
preserves the natural width when Width is omitted, replaces the
natural height with the explicit scaled Height and applies bounds
before adding margins. The inherited `+0x9C` target `0x008E92C0`
reads `+0x288/+0x28C`. The base constructor sets both from 16.0
at `0x0106A334` times its scale at `0x0092FAA9..0x0092FB0D`.
On the admitted unit-scale path with those bounds retained and
the package loaded, the desired pair including margins is 340 by 10.

The arrange wrapper `0x0092FD20` uses the desired pair, slot width,
explicit Height and scaled margins to form its size candidate
(`0x0092FD54..0x0092FEC9`). The floor and ceiling apply at
`0x0092FECB..0x00930006`. Its `+0xD8` call at `0x00930012`
returns the natural package dimensions into a temporary. The normal
branch at `0x00930087` keeps the candidate. The alternate
`IsScrollContentPanel` byte mask `0x20` at `+0x204` admits a
different size calculation and starts clear at `0x0092F853`.
With unchanged defaults, unit scale and a finite slot width `W`
below the large-size sentinel, the candidate width is
`max(16, min(360, W))`.
The candidate height is 20.

The alignment readers `0x00914670` and `0x00914730` select byte
zero for Left and Top. Their arrange arms at `0x00930190` and
`0x00930219` add the corresponding signed margin to the slot origin.
`0x0093028C..0x009302A9` returns that origin with the arranged
extents. `0x00930422` submits the rectangle through `0x00939720`,
which retains the extents at `+0x178/+0x17C` and forwards the
position to the VisualOffset setter `0x00940110`.

INFERRED for the selected attachment. With the [retained content chain](sqwt-keyframe-target-binding.md#bootupmenu-bound-opacity-targets),
Label arrange cell `0x0107398C` selects `0x00937480` and passes its
template child an inset rectangle. For zero retained padding and border
insets, the rectangle starts at the Label origin. ContentPresenter
arrange `0x0099CA00` starts the child request at zero and its constructor
`0x0099D650` initializes the matched-content alignment bytes to zero
at `0x0099D724` and `0x0099D749`. With these values retained, the
request stays at zero and reaches `0x0093A870` via `0x0099C850`.
An ordinary arranged one-cell Grid supplies a child slot at its own
zero origin through `0x00978A53..0x00978A8C`. With the intervening
zero offsets retained, the SparkleControl's unit-scale origin is
`(-20, -10)` relative to the Label. The same relative offset applies
from the actual Grid cell origin independent of its slot width.

STATIC. Width and height change arms at `0x0092DBB5..0x0092DC01`
request VisualBounds `(0, 0, width, height)`. Proxy cell
`0x00FA2914 -> 0x00559FB0` and flush
`0x0054ECA6..0x0054ECC2` carry that rectangle as local command 2.
WindowContext cell `0x008CF3C0` reaches
`0x008CED9B -> 0x008CC2D0` and keeps integer-truncated extents at
`+0xF8/+0xFC`. They must be nonzero for the renderer visit.

VisualOffset follows the [translation staging and accumulation](#timericon-draw-order-and-translation-only-placement).
With null context transform fields, `0x008CE9D6..0x008CE9DD` builds
the translation from accumulated origin. Otherwise the draw uses
the retained matrix at context `+0x24`. At `0x008CEA77`,
`0x008CF4A0` writes the selected matrix pointer to draw argument
`+0x18`. RenderSparkle reads it at `0x008E3B3F` or
`0x008E3BE2`. Its local scale reads the separate scalar at
`0x012DCDD0` (file value 1.0), and its translation pair starts
at zero. The leaf submission takes its
extent from the selected source rectangle at
`0x008E1BD0..0x008E1C57`.

With unit renderer scale, zero renderer offset and the admitted
translation-only layout above, the 360 by 60 quad spans
`[-20, 340]` by `[-10, 50]` relative to the Grid cell origin before
projection and clipping. The ClipToBounds mask starts clear at
`0x0093CA1D`. The draw can inherit a scissor separately at
`0x008CE838`. Live attachment, the current parent extent and position,
retained scales, actual clip and presented coverage remain UNKNOWN.

### Projection boundary

The selected package and static route support a textured preview with
the source crops, admitted arranged origin, effective alpha and context
transform above. Asset resolution, event delivery and present cadence
remain UNKNOWN.

Reproduce the file read with little-endian SPKL reads and big-endian
GTEX header reads. Use sorted section offsets and the file end to
bound sections. Bound each counted root command by the next record
or the root end. Verify crop bounds against GTEX dimensions before
reading the 16-byte DXT5 blocks of their single surface. Inspect the
constructor, branch table, draw arguments and property operations at
the PE locators above.

## Reproduction and limits

Use Ghidra CLI on the identified executable. Inspect the constructor,
property initializers, handler and apply targets above. Follow the getter,
interface constructors and factory, checking the cited virtual slots and
COL/type links. Inspect the staging methods, dirty consumer, submit helper,
ScenePacket constructor, native cases, Source loader, reader and sequence
lookup at their locators. Compare instructions, branch targets and referenced
data with PE section-based VA mapping. Decode the exact template basename with the
published SQEX algorithm and compare the stated package positions without
assigning other header roles.

UNKNOWN. Live ActionMenu sequence delivery, reentry, full SPKL schema,
signature/version validation, table bounds policy and file record stride remain
unproved. General property-helper flags, staging-helper
encoding/truncation/failure behavior, XML tag-to-factory registration, actual
runtime global selection, cached-object type, command acceptance, marker-data
ownership and rendered output also remain unknown.
