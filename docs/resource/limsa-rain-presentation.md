# Limsa rain DrawEnv and VFX inputs

The resource selected for supplied Limsa region key `101` and weather `8007`
contains typed DrawEnv definitions and a referenced `vfx_cam_rain` definition.
The native Weather resource constructs a DrawEnv container and can register
the ten selected definitions in the map its blend path reads. Successfully
initialized work enters the resource tree under the exact definition names
and can be copied into the weather owner. A deferred cube bind can refresh
the matching work before the first copy. The blend combines name-matched
work. The checked application Weather load supplies a
null descriptor receiver and skips the alias submission. Deferred block
binding can populate the two VFX resource fields through VFX slot 22. The
later direct instance setup can then request the selected Qix effect group.
The installed group selects one rain child through the VINS, LEAF and VEFF
records. Live cache population, effect creation and rendering remain open.

The [weather transition finding](../net/weather-transition-runtime.md#limsa-rain-selection)
owns the packet, region lookup and queue route to resource `0x29D90013`.
This page follows that resource's presentation inputs.

## Inputs and method

| Input | Identity |
| --- | --- |
| Retail executable | FFXIV 1.23b `ffxivgame.exe`, 15,996,808 bytes, image base `0x00400000` |
| Executable SHA-256 | `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9` |
| Selected resource | `data/29/D9/00/13.DAT`, 113,024 bytes |
| Resource SHA-256 | `11b2735ee161d302ad212a27041c84060a5b4f61da438c15c9f4bec982d83012` |

Native locators below are VAs in that executable. Retained Ghidra instruction
listings were checked instruction by instruction against the original PE
using pefile `2024.8.26` and Capstone `5.0.7`, x86-32 mode. Python `struct`
and `hashlib` checked the resource framing, typed records, pointers, strings
and dependency rows. These observations used preserved files without client
execution.
The vector-insertion tail at `0x0079EC05..0x0079ECD2` was decoded directly
from the same PE.
GNU objdump 2.46.1 and LLVM 21.0.0 x86-32 disassembly checked the DrawEnv
constructor and registration branch. Independent PE32 and LYB relocation
reads checked the interface cells and selected list records.

The DAT's outer header dword at file `0x20` selects the `SEDBlyb` at
`0x5E0`; its header length at `0x5EE` is `0x30`. Embedded LYB offsets
therefore add `0x610` to obtain file offsets. The LYB node-type table gives
record extents, sizes and reference-field descriptors; the class reference
at object `+4` identifies the class descriptor. The generic
[typed-wrapper creation path](bgchip-model-binding.md) describes the separate
native loading and creation contracts.

## Authored DrawEnv and rain definitions

The selected LYB contains these `0x3C`-byte records of class ID `0x0DA4`,
path `DrawEnvObjects/DrawEnv/DrawEnvObject`:

| Name | LYB offset | File offset | Wrapper list index |
| --- | --- | --- | --- |
| `dwev_sky` | `0x6058` | `0x6668` | 34 |
| `dwev_cld` | `0x6094` | `0x66A4` | 36 |
| `dwev_00` | `0x60D0` | `0x66E0` | 37 |
| `dwev_10` | `0x610C` | `0x671C` | 38 |
| `dwev_20` | `0x6148` | `0x6758` | 39 |
| `dwev_11` | `0x6184` | `0x6794` | 47 |
| `dwev_21` | `0x61C0` | `0x67D0` | 48 |
| `dwev_12` | `0x61FC` | `0x680C` | 49 |
| `dwev_22` | `0x6238` | `0x6848` | 50 |
| `dwev_13` | `0x6274` | `0x6884` | 55 |

Their class descriptor is at LYB `0x4348`, file `0x4958`. This typed
inventory does not identify which spatial or timeline lane is active.

The `InstanceObject` named `cbind_rain` is at LYB `0x5D80`, file `0x6390`.
Its definition-reference field `+0x3C` contains `0x83A0`, selecting the
`0x28`-byte `vfx_cam_rain` definition at file `0x89B0`. That definition's
class descriptor at LYB `0x449C`, file `0x4AAC`, has class ID `0x0A5D`
and path `BaseObjects/VFX/VFXBaseObject`. This is an explicit typed
reference, beyond a rain-related string occurrence.

The definition's alias pointers match outer dependency rows. Group header
`vfx_cam_rain` is at file `0x3C0`; the next group, `vfx_cloud`, is at
`0x480`. Each intervening dependency row is `0x20` bytes: alias at `+0`,
raw four-byte tag at `+0x10`, numeric key at `+0x14`. Tags below are stored
ASCII bytes. The fresh-bind index is conditional on the complete, fresh
enumeration described in [the acquisition path](#rain-collection-and-bind-entry-acquisition).
A dash identifies a group dependency without a checked definition field.

| Fresh bind index | Definition field | Alias | Dependency row file offset | Raw tag | Resource key |
| --- | --- | --- | --- | --- | --- |
| 0 | `+0x18` | `1ipGk6vleafinst` | `0x460` | `sniv` | `0x898C0011` |
| 1 | `+0x1C` | `2Dn7c7cam_rain` | `0x440` | `fael` | `0x898B0002` |
| 2 | `+0x20` | `2UXnSGrain0001s` | `0x420` | `ffev` | `0x898D0054` |
| 3 | - | `36uZ6Yrain0001s` | `0x400` | `ldmv` | `0x898A0085` |
| 4 | - | `032sPXrain0001s` | `0x3E0` | `xetv` | `0x89890052` |

The first alias/key also occurs at outer row `0x5C0` in the cloud group.
The resource separately contains `vfx_cloud` at LYB `0x83C8`, file `0x89D8`.
The `cbind_rain` and `vfx_cam_rain` names alone do not prove camera binding.

## DrawEnv container and definition registration

STATIC. Let R be a complete MapLayoutWeather resource and P a relocated
definition. The mode-zero constructor chain `0x0083C99D -> 0x0083C300`,
`0x0083C32D -> 0x00651CD0` and `0x00651D01 -> 0x00A8D770` preserves R.
The base constructor clears R+`0xD0` at `0x00A8D8D7`. At
`0x00A8D956..0x00A8D96C` it calls slot 8 of `[0x01365B08]`, calls slot 5
on the returned interface, and stores the second result at R+`0xD0`.

Default startup `0x00A77A30` publishes the wrapper through
`0x00AB70F0`, installs the Draw manager through `0x00A84290` and passes
the connector to wrapper slot 1 at `0x00A77C64`. Wrapper cell
`0x010A8AE0 -> 0x00ABB970` forwards to connector slot 5. Its cell
`0x010A0280 -> 0x00A841C0` returns the Draw manager interface at
`[0x01365770]+4` when the manager exists. Draw manager cell
`0x010A041C -> 0x00A842D0` requests a fresh LayoutDrawEnvContainer
through `0x00A751E0` and returns its +4 interface or null. The container
installs table `0x0109EC50` and requests hash capacity 16 at complete
offset `0x0C`. Valid storage requires successful allocation.

The state-4 path at `0x00645490` requires a nonzero result from
`0x006434F0`. The call at `0x006454C6..0x006454D8` passes the stored
pointer `[R+0x144]` and zero to Weather slot 13, `0x00642E10`.
With the identity checks and a nonnull buffer, it relocates the payload
through `0x00C1EF90` and calls slot 12, `0x0064F430`. The selected
mode-2 DAT's first root wrapper is at file `0x3C9C`. Its first two fields
select the list at file `0x3CBC` and count `0xD3`. The table above
identifies the ten entries whose class chain matches
`DrawEnvObjects/DrawEnv/DrawEnvObject` and bypasses every preceding
class branch in this wrapper walk.

At `0x0064F5FA..0x0064F61D` the class match and nonnull R+`0xD0`
admit container slot 1 with P. Cell `0x0109EC54 -> 0x00A75250`
requires nonnull P, a constructed `0x40`-byte object and a true
`0x00A817C0` result. It requests insertion of P and the object's +4
interface at `0x00A752F7..0x00A75309`. The map is the same complete
container `+0x0C` storage used by the later Weather iterator. With
fresh capacity 16 and these ten distinct inserts, the pre-insert
threshold `used + (used >> 1)` reaches at most 13. All ten bypass
growth under those conditions. The insertion result is unchecked.
Actual load admission, storage success and per-object work validity
remain conditions.

## Conditional DrawEnv blend contract

Let R be a complete MapLayoutWeather resource and O the weather owner used
in the [provider and queue path](../net/weather-transition-runtime.md#layout-providers-and-environment-receivers).
Constructor `0x0083C970` installs primary table `0x0103D0BC` and the
complete-object `+4` interface table `0x0103CEC4`. Primary slot 19 selects
`0x0083C110`, which calls `0x0083BE80` at `0x0083C1D7`.

`0x0083BE80` rebuilds R+`0x3D0`. Its interface slot-104 call at
`0x0083BEC2` resolves to `0x00657680` in the constructed table. That
getter reads interface `+0xCC`, complete R+`0xD0`. The caller adjusts a
nonnull returned interface by minus four and enumerates through
`0x00A75460/0x00A75470/0x00A75490/0x00A754B0`.
For each returned layout interface, it calls slot 40 at `0x0083BF38` and
builds a name-keyed entry using the returned work pointer and copied work
buffers (`0x0083BBE0`, calls at `0x0083BF50..0x0083BF6E`).

On default LayoutDrawEnvObject interface table `0x0109FD44`, slot 40 is
`0x00C4BAE0`. It returns interface `+0x14`; the complete-object locator
at `0x0118AAC0` records interface offset four in its `+4` field, so this
is complete object `+0x18`. The definition tail at
`0x00A8DDD1..0x00A8DDE9` calls nonnull container slot 8,
`0x00A755C0`. Its object slot 39 selects `0x00A823E0 -> 0x00A82020`.
The diagnostic-anchored
[DrawEnv initialization finding](draw-env-texture-binding-boundary.md#caller-observations)
owns the generic work-pointer setup.

### Selected work and owner tree

STATIC. In `0x00A82020` the object retains R+4 at complete offset
`0x14` and clears the previous work. At `0x00A82072..0x00A820AA`
it requests `0x458` bytes, constructs work W through `0x00C1FDD0`
on successful allocation, and stores W at complete offset `0x18`.
A zero result exits before the definition reads. The nonnull path
passes relocated definition `+8` to `0x00C1F420` at `0x00A820D1`.
That call stores the name pointer at W+`0x410` before optional lookups.

The selected definitions supply the following inputs, checked in their
relocated records and the LLVM 21.0.0 x86-32 decode of the work builder.

| Definition input | Selected values and effect |
| --- | --- |
| Directional list `+0x20` | Null for `dwev_sky`. Each other record supplies one `0x30`-byte entry to the path at `0x00A820DA..0x00A82110`. |
| Light set `+0x24` | Present on all ten. The `0x00A81C20` helper can store a light set at W+`0x328`. The additional list at `+0x14` has count zero on all ten. The live block or fallback result at `0x006453A0` and later type-1 receiver at `0x00A81D7C..0x00A81DD0` remain unresolved. |
| Wind list `+0x18/+0x1C` | Only `dwev_00` and `dwev_11` request one key each, `wind_02_0000` and `wind_11_0000`. Weather slot `+0x5C` selects `0x00A8AC30`, which forwards to the exact relocated-definition lookup at `0x00A88E80`. The later wind call requires a nonnull lookup. |
| Environment-map list `+0x28` | The eight numbered records each request index zero from the same-wrapper `envmap_NN` definition through that same lookup. Sky and cloud skip this path. A nonnull base result is required for the handoff to W+`0x35C`. |

The default cube creator's fresh path uses `0x00AAD030`. It prepares
and clears the slot array through `0x00AACFF0`, then the null context
guard at `0x00AAD074` bypasses texture loading. On successful preparation
with no intervening writer, the nonnull base's slot `+0xAC` can return
zero for index zero, which `0x00A8239F..0x00A823A6` writes to W+`0x35C`.
A nonzero texture needs another writer before that read.
[Deferred cube delivery](#deferred-cube-delivery) supplies a later writer.

The tree build at `0x0083BF38..0x0083BFDC` reads the work pointer and
its name, makes four copies and stores the original and copies under
the name in R+`0x3D0`. The insertion path tests no optional light,
wind or environment-map result. All ten names enter with valid
registered objects, work allocations and copies. The tree build
requires a usable W for the name read.

With R retained at O+`0x68` and primary slot 18 returning true at
`0x007E916F`, `0x007E912F..0x007E913E` passes R's tree and
O+`0x20` to `0x007E7C50`. That call adds the names with five fresh
work copies each. The destination can contain other names. The live
owner resource, selected blend pair, optional receiver results and
rendered output remain open.

### Deferred cube delivery

STATIC. The eight numbered definitions' cube keys also occur as Instance
`+0x3C` references in `blk_0000`, folder file offset `0x8C40`. Its
zero-based entries 21 through 27 and 34 join the same eight `envmap_NN`
definitions. Each definition names one alias with a unique matching
nonzero-key outer dependency row of type `bxt`. These joins use the
mode-2 pointer records in the selected DAT. LLVM x86-32 decoding and
direct PE table reads verify the native dispatch below.

The admitted state-1 block path at `0x006408ED/0x00640926` offers the
existing or freshly constructed instance to block slot 5. Its base can
be the same registered cube used by the DrawEnv lookup. Resource
enumeration requests its alias and type at `0x0064FB30`, and a surviving
bind entry retains that cube interface at `+0x20`. With one prepared
null slot and a nonnull bind result, block state 4 dispatch at
`0x0064B0C2` calls cube slot 22, `0x00AACB90`, with notification byte 1.
Calls at `0x00AACBF5..0x00AACBFD` read bind slot 5 for index zero and
pass the value to the array writer. The writer at `0x00AACDFE` stores
it when the index fits the live array.

The notification at `0x00AACC27` can reach the constructed cube
listener `0x00AAD4B0 -> 0x00AAD310`. The retained base manager leads
back to the Weather resource and its DrawEnv container. The listener
compares each DrawEnv's nonnull definition key to the cube's exact
definition pointer at `0x00AAD465..0x00AAD476`. On a match the call
`0x00AAD556 -> 0x00A816C0` rereads slot zero and stores it in the
original W+`0x35C` at `0x00A816F2`. An existing resource tree entry at
`+0x64` aliases W. The callback leaves independent copies outside its
update path.

States 1 through 5 of an admitted pending block contribute to the
aggregate written at `0x006509E8` in resource states 8 and 9 with the
latch clear. The Weather build gate at `0x0083B59A` waits for that
aggregate to clear before the first tree copy through `0x0083B556`.
When the selected block stays in that pending aggregate and its
listener succeeds, the original work refresh precedes those copies.
Other readiness routes, successful live texture delivery and rendered
use remain open.

The continuing blend branch uses the following contracts:

| Locator | Observation |
| --- | --- |
| `0x007E78D0 -> 0x007E6690`, call `0x007E7A25` | Supplies newest and oldest queue resources plus the weather fraction. Queue retirement and readiness substitution follow the existing weather finding. A pair can refer to the same resource. |
| `0x007E66EE..0x007E6711` | Obtains each complete resource's DrawEnv tree through `0x0083A740`, which returns resource `+0x3D0`, then calls `0x007E65A0` with destination O+`0x20`, new tree, old tree, fraction and the separate fourth input of `0x007E6690`. |
| `0x007E665D` | Calls `0x007EB8A0` with destination, new tree, old tree and fraction. Its name comparisons select matching source entries; a missing match skips that blend. |
| `0x007EBA59/0x007EBA76/0x007EBA93` | Passes work pointers from tree-node `+0x64/+0x68/+0x6C` to `0x008CB340`, with the fraction and mode zero. That wrapper forwards to `0x008CB080`. |
| `0x008CB0D1..0x008CB0FB` | Compares data counts through `0x00C1F380`; incompatible counts return before the interpolation body. |
| `0x008CB111..0x008CB1C0`; `0x008CB24C/0x008CB27C/0x008CB2C4/0x008CB30C` | Interpolates scalar components and calls the four-float helper `0x007E9E40`. The helper's `SUBPS/MULPS/ADDPS` at `0x007E9EB0/0x007E9EFB/0x007E9F38` compute `old + fraction * (new - old)`. Field semantics and units remain unassigned. |

The later call at `0x007E6675` enters `0x007E6460`, whose independent
[spatial fade](../net/weather-transition-runtime.md#independent-spatial-fade)
is distinct from the packet fraction. ScreenEnv uses resource `+0x3DC`
through `0x0083A750` and its separate branch in `0x007E6690`.
These DrawEnv interpolation instructions do not establish a rain emission
rate or particle-opacity formula.

### Conditional character sampler offer

STATIC. The owner copy at `0x007E7C50` carries all 32 cube slots in
each work through `0x008CB490..0x008CB4A7`. The mode-zero scalar
interpolation at `0x008CB080` leaves that pointer array outside its
write set. An existing name can reuse a tree node. The selected
resource must supply the current work for a name to identify its cube.

The ordinary owner build calls `0x007E8910` after copying the work.
It passes all five works to `0x007E6300`. Each nonnull source slot
compares four texture dwords at `+0x20..+0x2C` against the same index
of a candidate pool list. The first compatible list replaces the
prefix at `0x007E6438..0x007E6453`, including indices with null
source slots. This requires valid pool objects and a prefix of at
most 32 for in-bounds writes. With no compatible list the work retains
its original pointers. The separate pool-processing input at
`0x007E6766` takes the two resource `+0x42C` trees. Membership of the
selected numbered cubes in those inputs remains open.

The character query can read `RaptureAttribute` bits 7 through 11
and obtain an indexed layout object at `0x007D425C..0x007D427E`.
The base work name or an explicit override reaches `0x007D3C4A`
with resource identity zero. With nonnull retained queue resources,
that identity selects the owner tree at `0x007E4597`. The exact name
lookup returns the controller's two work lanes through `0x007E4617`.
A live query must select a name and lane supplied by this resource.

With current controller work installed, `0x007D8269` can publish
controller `+0x6E0` through the model to node `+0xF4`. A valid
alternate work can supply the 32 slots copied through
`0x007D6FCA` when the controller ratio is below 1. The other
branch at `0x007D702F` copies the current work. The scene-query
caller `0x007D8AA8` supplies flag 1. The separate flag-zero
caller `0x007D8D1E` reuses current state and reaches the same
cube-copy core.

An admitted nonnull node with byte `+0x2A9` other than `0xDE` can
offer its work to the retained draw context at `0x00C58375`.
The environment record path at `0x00C40360..0x00C403A3` uses
slot zero for both named records. A null slot takes the separate
fallback at `0x00C403D6`. Both `reflectMap` and `lightDiffuseMap`
serialize stage zero. The
[selected equipment sampler mappings](chara-engine-samplers-and-light-inputs.md#selected-equipment-sampler-stages-v)
give stages 0 and 1 for the ordinary compatible equipment programs.
The direct path can rewrite the serialized stage on a program change.
Its internal no-override programs use a different map. The live
query result, selected program and pool entry, effective device
bindings and rendered output remain open. These joins use LLVM
x86-32 decoding and direct reads of the original PE.

## Conditional VFX alias consumer

Creator table `0x0103C574` supplies kind `0x0F` through slot 5
`0x00AA7180`. Its slot-6 matcher `0x00AA71E0` accepts the class ID in
cell `0x010A2CD8`, `0x0A5D`. Slot 1 `0x00839F50` constructs through
`0x008D4EF0` and returns complete object `+4`, whose table is
`0x010622B4`. This is a matching native creator contract, conditional on
registration, the [creation policy](../net/weather-transition-runtime.md#creation-policy-inputs),
manager admission and successful loading.

The [generic creation path](bgchip-model-binding.md) attaches a definition
through interface slot 7 before later initialization. Here slot 7
`0x008D5440 -> 0x00AA89A0` stores that pointer at interface `+4`;
slot 8 `0x008D5570` returns it. Slots 42/43 in this table are
`0x00AB4F10/0x00AB4F60`: both call slot 8, then return the attached
definition's `+0x18/+0x1C`. For the selected rain definition those are
the `leafinst` and `cam_rain` aliases in the table above.

Slot 9, `0x00AB5150`, requires its supplied context's `+4` pointer to be
nonnull. Calls at `0x00AB5184/0x00AB5192` obtain those two aliases.
The slot-26 calls at `0x00AB51E6/0x00AB51F9` use selectors 0 and 1;
`0x00AB4E90` returns type words from `0x010A2028/0x010A2024`, respectively
`0x76696E73/0x6C656166`. Their little-endian bytes match raw tags
`sniv/fael`. The initializer pairs these words with the two aliases in
the descriptor's input storage and passes the descriptor's address to
context `+4`'s virtual slot 1 at `0x00AB5273`.

The definition's `+0x20` alias is an authored dependency here; this
initializer's two getters do not consume that field. No inspected path
joined these VFX inputs to the DrawEnv blend fraction.

### Context producer and application null path

`0x00A8B350` receives a definition and a second pointer argument. After
attachment and registration, `0x00A8B3C1..0x00A8B3D9` builds a temporary
two-pointer context and passes its address to the created object's slot 9:

| Context field | Producer value | VFX initializer use |
| --- | --- | --- |
| `+0` | Current complete layout manager `+4` interface | Calls its slots 113 and 89 at `0x00AB520D/0x00AB521B` to supply descriptor inputs. |
| `+4` | Unchanged second argument of `0x00A8B350` | Null check at `0x00AB516E`; otherwise slot-1 receiver at `0x00AB5273`. |

The constructed MapLayoutWeather `+4` table `0x0103CEC4` has slot 13
`0x00642E10` and slot 12 `0x0064F430`. On the checked state-4 load path,
`0x006454D3..0x006454D8` supplies literal zero as slot 13's second
argument. `0x00642E8C..0x00642E99` forwards it unchanged to slot 12.
The admitted base-object branch `0x0064F56D..0x0064F576` passes it to
`0x00A8B350`; the instance helper `0x00A8D0B0` also forwards its supplied
third argument when it needs to create a missing base object, at
`0x00A8D0F9..0x00A8D106`.

Thus a VFX object initialized by this load receives context `+4 == 0` and
returns through `0x00AB52A9` before alias getters or descriptor submission.
This is a conditional native control-flow result for that load path, not
a claim that Weather can never bind or activate VFX through another path.

### Generic default receiver

The generic LayoutManager `+4` table `0x010A22A4` instead has slot 13
`0x00A8B7D0` and slot 12 `0x00A8E290`. The complete original-byte range
`0x00A8B7D0..0x00A8B8F1` constructs a local listener through
`0x00AB73F0` at `0x00A8B805`. When its second argument is null,
`0x00A8B81A..0x00A8B81E` substitutes that listener's `+4` interface.
It retains a supplied nonnull argument unchanged. After its resource checks,
the wrapper forwards the selected pointer to slot 12 at `0x00A8B8B6`.
The admitted generic base-object branch forwards it to `0x00A8B350` at
`0x00A8E400..0x00A8E40C`. Both bodies return with `RET 8`.

Constructor `0x00AB73F0` installs interface table `0x010A86A0` at
complete listener `+4`. The table's locator at `0x0118E8F4` records
offset four and RTTI name
`.?AVDefaultSetupListenerWithReferenceResource@Layout@Stella@Lay@Engine@CDev@SQEX@@`.
Its slot 1, cell `0x010A86A4`, selects `0x00AB74B0`. This identifies a
concrete receiver for the generic wrapper's substituted context. The
application Weather override above does not perform that substitution.

`0x00AB74B0` queries descriptor inputs and writes output pointers:

| Locator | Checked receiver behavior |
| --- | --- |
| `0x00AB74BB..0x00AB74CF` | Requires nonzero count at descriptor `+0`, pair pointer at `+4` and query interface at `+0x14`. The failing branch clears the result vector's low 24-bit count at `+0x24`. |
| `0x00AB74D1..0x00AB74D7` | Sizes output storage at descriptor `+0x1C` through `0x00AA4C10`. |
| `0x00AB74E2..0x00AB74F5` | Calls global `0x0136578C`'s slot 17 with descriptor `+0x10`; a null result skips that pair's lookup. |
| `0x00AB74F7..0x00AB7508` | Takes the current pair's alias at `+4` and calls `0x0062E2D0` with literal `0x10` to prepare local lookup input. |
| `0x00AB750D..0x00AB7531` | Takes the pair's type word at `+0`, calls descriptor `+0x14`'s slot 4 with the type and prepared alias input, and stores returned EAX at output-pointer `+0x20` indexed by pair number. |

For a VFX initialization that reaches this receiver and its successful
lookup branch, the pairs are the `sniv/leafinst` and `fael/cam_rain` inputs
above. `0x00AB5275..0x00AB527B` reads the two output pointers. The calls
at `0x00AB529B/0x00AB52A5` dispatch complete VFX slots 3/6, whose cells
`0x01062378/0x01062384` select `0x00AB4F20/0x00AB4F70`. Those setters
store the values at complete VFX `+0x4C/+0x50`, with guarded calls to
`0x00A3E680/0x00A3E670` around pointer replacement. This closes the
conditional alias-query-to-retained-pointer contract. The deferred Weather
route uses a separate binding and setup path.

The wrapper and generic slot-12 bodies were decoded directly from the pinned
PE at `0x00A8B7D0..0x00A8B8F1` and `0x00A8E290..0x00A8E5FC`.
The remaining function observations used the byte-checked retained listings
and tools identified above. The query interface's concrete implementation,
its alias resolution and the actual pointer results remain unjoined.

### Later Weather placement and VFX setup

The selected rain placement has a deferred folder route. In the pinned DAT,
`cbind_rain`'s serialized byte `+0x14` is `0x05`. Bit 1 is clear, so
the initial inventory branch at `0x0064F4E8..0x0064F4EC` skips its automatic
instance creation. The same wrapper's definition inventory contains its
`vfx_cam_rain` definition separately; skipping the Instance is distinct from
the base object's guarded creation and null initialization above.

Folder `blk_0000` is at LYB `0x8630`, file `0x8C40`. Its `+0x10`
points to the 37-entry array at LYB `0x770C`. Zero-based entry 35 at
file `0x7DA8` points to wrapper `0x872C`, file `0x8D3C`, whose first
dword selects Instance `0x5D80`, `cbind_rain`. Folder byte `+0x62` at
file `0x8CA2` is zero. After the DivideMap class check, its clear bit 0
selects deferred registration at `0x0064F594..0x0064F5AE`.
See [DivideMap registration and state-1 placement](layout-block-activation.md).

With MapLayoutActor byte `+0x1B8` set, `0x0062B33F` calls `0x007E91D0`
on the weather owner at actor `+0x158`. The owner's loop calls primary
slot 6 on the complete resource at each queue record's `+8` at
`0x007E927F`, before the blend call at `0x007E933D`. Weather table
`0x0103D0BC` cell `0x0103D0D4` selects `0x0083B500`, which calls
resource dispatcher `0x00648950` at `0x0083B504`.

After the loaded-wrapper checks in resource state 4, `0x00645503`
calls `0x00644B10`. For mode zero and clear resource byte `+0x1B2`,
the helper returns 6. The dispatcher uses jump-table cell `0x00648A14`
for resource state 6 and calls primary slot 15 at `0x0064899A`.
Weather cell `0x0103D0F8` selects `0x0064E200`, which calls
`0x0064C330` at `0x0064E20A` before setting resource state 9.
The pass compares deferred, resident and pending counts. When the
counts admit its scan, it creates or queues missing deferred folders.
The pass computes distance without a per-folder radius cutoff and
walks the existing deferred order. The separate queued creator sorts
resident blocks at `0x006501AE` through comparator `0x006403E0`.
The blend fraction is outside this selection.

The separate actor update `0x0062AB70` uses the same `+0x1B8` guard
and calls the weather owner through `0x007E6DB0` at `0x0062AC06`.
Its queue loop calls primary slot 22 at `0x007E6E4B`. Weather cell
`0x0103D114` selects `0x0083A820`, which supplies three zeros to
`0x00650750` at `0x0083A826`. This manager pass processes admitted
pending work and can stop after one pending entry. It dispatches
retained blocks through `0x00650400` at `0x0065084E`.
Its block state 1 calls `0x00648770` at `0x00650475`. The DAT
and these two owner paths leave actual block admission and completion open.

For a block owned by the constructed Weather resource, primary slot 2
in table `0x0103D0BC` is `0x00640870`. Its missing-instance branch at
`0x00640908..0x00640913` calls `0x00A8D0B0` with the block interface,
Instance pointer, context zero and mode zero. It does not repeat the
automatic-instance bit test. `0x00A8D0F5..0x00A8D106` either reuses an
existing base object without calling its slot 9, or passes that zero context
to `0x00A8B350` when a base object must be created. This later route does
not supply a nonnull receiver or retry an existing VFX's initializer.

The additional checked Weather `+4` interface slot 53, cell `0x0103CF98`,
is `0x00A8E6E0`. Its admitted folder branch at
`0x00A8E725..0x00A8E734` supplies context zero to `0x00A8E120`.
The latter forwards that context to the missing-instance helper at
`0x00A8E1CD..0x00A8E1DD`. It supplies no default listener substitution.

For a newly created direct instance on the state-1 route, `0x00A8D250`
writes the nonnull block interface to setup descriptor `+0x48`.
`0x00A8D23A` writes the separate zero context to descriptor `+0x4C`.
The kind-`0x0F` branch at `0x007FEA0B` takes the nonnull-block exit
to `0x007FEAB3`, bypassing the early base slot-18 call and the store
to complete instance `+0x50` bit 0 at `0x007FEA29`. The fresh
constructor clears that bit at `0x007FB7A5`.

The setup gate `0x00624C50` returns true when the current MapLayoutActor's
`+0x1F0` differs from 3. After admission, `0x007FE9C5..0x007FE9EF`
copies serialized `+0x14` bit 0 through instance slot 38, `0x00A99DB0`,
to interface `+0x2A` bit 1, and serialized bit 2 through slot 51,
`0x00800430`, to interface `+0x2A` bit 2. The selected `0x05` sets
both. Separately, `0x007FD710` supplies zero to slot 53 on the checked
mode-zero owner route. Slot 53 clears interface `+0x2A` bit 3, which
slot 52 reads during later setup.

When base slot 18 is called, its VFX setup consumes existing resource pointers.

| Locator | Checked setup behavior |
| --- | --- |
| `0x007FE9F8..0x007FEA27` | The zero-block branch for base-object kinds other than `0x12` calls slot 18 with the instance interface and descriptor `+0x40`. RaptureVfx kind getter `0x005F0660` returns `0x0F`. Its interface table `0x010622B4` slot 18 is `0x008D4FA0`. |
| `0x008D4FA5..0x008D4FCB` | Requires instance slot 50 true, then calls `0x00AB5010` with the instance and unchanged second setup argument. Slot 50, `0x00800420`, reads the bit written above. A false helper result skips the remaining VFX-specific setup in this body. |
| `0x00AB5019..0x00AB5027` | Requires both interface `+0x48/+0x4C`, complete VFX `+0x4C/+0x50`, nonnull. Either missing pointer returns false at `0x00AB50D5` before property setup. |
| `0x00AB502D..0x00AB5086` | Obtains the instance's property through slot 47 and expects property kind `0x0F`. If its slot 37 is false, calls property slot 34 with the two retained pointers and the second setup argument. |

Neither `0x008D4FA0` nor `0x00AB5010` contains a direct call to initializer
`0x00AB5150` or constructs its two-pointer context. Within these bodies,
the second setup argument is forwarded to property slot 34. The caller at
`0x007FEA27` proceeds without testing the setup result, so its successful
instance creation does not establish VFX resource binding or activation.

Fresh VFX construction `0x008D4EF0 -> 0x00AB4FA0` zeros complete
`+0x4C/+0x50` at `0x00AB4FEF/0x00AB4FF6`. With the initial null-receiver
path and no intervening pointer writer, these checked later setup bodies
take the missing-pointer exit. The deferred block binder below supplies
a separate pointer writer.

### Rain collection and bind-entry acquisition

The selected rain placement can use the block's direct-placement collection.
After successful creation, `0x0064091E..0x00640926` calls block interface
slot 5, cell `0x00FBFBA8`, `0x00A941F0`, with the instance. Subject to
its interface `+0x60` bit-0, duplicate and allocation guards, this registers
the instance in block full-object `+0x20` storage. State 1 then calls `0x006480F0` at
`0x00648783`.

When the collection's low 24-bit count at block `+0xB8` is zero,
`0x0064813D..0x006481AC` obtains each direct instance's base interface
through slot 19. On table `0x00FF279C`, cell `0x00FF27E8` selects
`0x00A29AA0`, which reads instance interface `+0x10`. A nonnull base
whose slot 24 returns a nonzero count is appended once to the collection
at block `+0xAC`, with pointer storage at `+0xB4`, after successful growth.
The VFX count is two. This direct branch does not call the nested-child
predicate `0x007FBFF0`. `0x0064878F..0x006487A4` selects state 2 when
the resulting collection is nonempty, otherwise state 5.

State 2 has a VFX-specific enumeration branch. After the admission call
`0x00624C70` at `0x0064FD74` succeeds, kind `0x0F` selects
`0x0064FBB0` at `0x0064FD8E`, rather than the generic `0x0064FB30`.
It uses the owner's `+0x14C` dependency helper and base-object slot 2.
For this VFX, `0x008D5430 -> 0x00AA89B0` reads the attached definition's
name, `vfx_cam_rain`.

The checked load branch `0x006483F4 -> 0x00640A40` constructs that helper
at owner `+0x14C` and visits the outer rows from file `+0x40` in ascending
`0x20`-byte steps. `0x0079D110` converts each row into a `0x24`-byte
record. Zero-key rows establish group names; dependency records retain
the alias at `+4`, numeric key at `+0x18` and type word at `+0x1C`.
`0x0079D190` compares the requested group name and appends that group's
dependency records to its output vector until the next group header.
For the selected DAT, this supplies the five rows at `0x3E0..0x460`
in file order, including dependencies beyond the two alias getters.

`0x0064FC5E..0x0064FC71` passes each row's alias, type and numeric key to
`0x0064EDC0`. Its typed cache lookup is at `0x0064EE7F`; a cache miss
can submit the numeric key through `0x0079C890` at `0x0064EEB9`.
The [numeric request finding](map-layout-request-boundary.md#bridge-to-resourcemodule)
owns the subsequent request/open contract. Pending-node and block-flag
guards can defer or omit entry creation; submission does not prove a load.

The admitted paths call `0x0064D790`, which creates or reuses a bind object
for the base interface and calls `0x0064C900` to create its entry.
For kind `0x0F`, `0x0064C980..0x0064C99E` inserts the new pointer at
the vector's beginning through `0x0079ED90 -> 0x0079EA70`.
Thus, when all five selected group rows create one entry each in a fresh
bind object, their order is reversed: the table above gives indices 0/1
as `sniv/leafinst` and `fael/cam_rain`. This does not establish the contents
of a partially populated, reused or historically observed bind vector.

Entry constructor `0x00652E20` stores type at entry `+0x0C`, numeric key
at `+0x10`, alias at `+0x18` and an initial cached resource pointer, or zero,
at `+0x28`. State 3 calls acquisition helper `0x00649160` at
`0x0064D3F2` unless its preceding status and pointer checks bypass it:

| Locator | Checked pointer acquisition |
| --- | --- |
| `0x006491C1..0x006491E1` | Starts at bind count minus one and skips entries whose slot-5 resource pointer is already nonnull. |
| `0x00649479..0x00649501` | On the admitted typed-cache-hit branch, retains the returned pointer and supplies it with the current index to `0x00648C40`. |
| `0x006495A8`; `0x00649618..0x00649686` | The request/factory branch calls virtual slot 2 on the interface returned by `0x0060B370`, scene `+0x114` object's `+8` field. A nonnull returned EAX reaches `0x00648C40` with the current index. The [decoder contract](#concrete-request-decoder-and-selected-rain-draw-records) identifies the ordinary receiver. |
| `0x00648C40..0x00648C57` | Resolves the indexed entry and stores the supplied pointer at `+0x28`, which bind slot 5 later returns to the VFX binder. |

The generic state-3 pointer-presence check still governs advancement to
state 4. These instructions identify the selected dependency keys and a
conditional route into entries 0/1; they do not observe successful acquisition,
the selected block's historical bind vector, or actual nonnull pointer values.

### Concrete request decoder and selected rain draw records

With the ordinary RaptureWorld retained, the scene's +0x114 pointer supplies
world+8 through 0x0060B370 at 0x006491A8. World constructor 0x0060C2C0
stores the graph at +8 at 0x0060C3D0. Graph constructor 0x007CBE90
installs the RaptureResourceSceneGraph table 0x00FE96FC at 0x007CBEDD.
The request call at 0x006495A8 uses its +0x08 cell, 0x00FE9704 ->
0x00A642F0. For the five selected types, the category 0x0F branch in
0x00642B80 chooses graph+0x2C, the Res.BgEffect root.

The decoder requires a nonnull backing view from [request+8]+4, nonnull
bytes from its virtual +4 and nonzero length. Each of the five numeric
dependencies above is a bare SEDB file with a root name matching its
dependency alias and a header type of vins, leaf, veff, vmdl or vtex.
The bare non-RES branch at 0x00A646D8 folds the type and looks it up
through 0x00A3C800. Successful ordinary Rapture allocations and registrations replace the
matching CDev factory entries through 0x00A448ED. The weather caller
zeros context byte +0x14 at 0x0064953C. With those entries retained,
all five factories return true from slot 5 at 0x00B73290. The call at 0x00A6477D therefore
takes factory slot 3. Its selected Rapture targets for vins, leaf,
veff, vmdl and vtex are 0x007C9FF0, 0x007CA080, 0x007C9F60,
0x007CA110 and 0x007CA1A0. A nonnull decoder result follows the
existing 0x00649686 -> 0x00648C57 entry-store route.

The selected veff 0x898D0054 has a version-0x1D root at file 0xCE0.
Unit 2 includes Position3DCameraBind:CoordRoot and GenerateTimeArea.
The latter's parameter block at file 0x24D0 has a payload-relative
child pointer at +0x0C that selects unit 1 at file 0x14BC. Unit 1
control 9 is DrawResource at file 0xF60. The in-veff reference at file 0x23C0 names the selected
0x898A0085 vmdl from the kind-1 parameter block. Unit 1 link row 5
for control 9 names the unit's ColorRGBARoot and MatrixLinkEx nodes. The model's texture reference
names the selected 0x89890052 vtex. Unit 3 separately carries
ManyGenerateDrawRainFilter, with native descriptor 0x013130B8.

The selected Vmdl has an endian-1 mxfv version-4, variant-0 model
at file [276,5112). ModelBuffer ordinal 0 selects VertexBuffer 0
and IndexBuffer 0. VertexDeclaration ordinal 0 selects VertexBuffer 0.
The supplied vertex bytes at [1764,3784) hold 101 vertices at stride 20.
The index bytes at [3812,4880) hold 534 u16 indices in 0 through 100,
with raw primitive code 4.

The selected VertexBuffer component and offset tables supply four
tuples in (offset, component count, storage, semantic) order. They are
(0,4,3,10), (8,4,8,13), (12,4,8,25) and (16,2,7,14).
The [modern declaration converter](vfx-modern-model-geometry.md#common-declaration-interpretation)
maps them to SHORT4 POSITION0, UBYTE4N NORMAL0, UBYTE4N COLOR0 and
FLOAT16_2 TEXCOORD0. These are the first four tuples of the selected B0
comparison. The two additional B0 elements are outside this declaration.
This checks serialized input storage. Material state and shader input
eligibility remain separate.

These are conditional acquisition and authored control relationships.
Actual bind entries, backend creation and dependency-manager resolution,
camera and alpha inputs, first emission and draw remain unknown.

Replay the instruction and table reads against the identified executable.
The installed dependencies are the four-byte numeric keys in the group
above, resolved through the same data directory rule as the weather DAT.
Read the headers and root table with the Qix container method, then the
unit, link and control arrays with the effect body method. Read the
selected Vmdl's model libraries with the
[modern model geometry dictionary](vfx-modern-model-geometry.md#selected-frame).

### Selected rain camera placement

The selected veff `0x898D0054` is `data/89/8D/00/54.DAT`, 9,616 bytes,
SHA-256 `d71826ba3098594b97ddca10724a46d47eaedae68164052643733fded2cacfbc`.
The [Qix container](../../tools/vfx_qix_resource.py),
[effect body](../../tools/vfx_effect_body.py) and
[emitter body](../../tools/vfx_emitter_body.py) readers locate the selected
records below. File offsets are hexadecimal. Native instruction windows
were decoded from the identified PE32 with Apple LLVM `llvm-objdump` 21.0.0.
Descriptor and table cells were read from the PE's file-backed sections.

Unit 2 control 0 declares `Position3DCameraBind:CoordRoot`. The Rapture
descriptor at `0x013171F8` gives coordinate ID 1 at `+0x58` and calc
`0x00D7DF70` at `+0x78`. Its single slot record at file `0x1080` selects
standard graph A0, binding 0, with no random graph. The graph at file
`0x15F8` is `StandardPolynomialFloat32X3`. Bit 0 of the parameter byte at
file `0x2380` is set.

#### Camera matrix selection

Calc reads the position pointer from work `W+0x20`, sets its fourth lane
to 1 at `0x00D7DF8D`, and passes `W` to `0x00E39FA0`. In that selector,
let `N = [W]`, `U = [N+8]`, `E = [U]`, `D = [U+8]` and `R = [D+0x18]`,
where brackets load a pointer unless a field width is stated.

| Selector condition | Returned camera object |
| --- | --- |
| Byte `R+3` is nonzero at `0x00E39FB1` | `[E+0xF0]` at `0x00E39FB7` |
| Byte `R+3` is zero and the signed dword at `[C+0xBC]+0x64` is below 16 | `[C+0xB0]` at `0x00E39FD0` |
| Byte `R+3` is zero and that dword is at least 16 | `[C+0xB4]` at `0x00E39FD7` |

On the zero-byte branch, `C = [[E+0x10]+0x0C]`. The measured unit 2
instance row at file `0x1E24` has byte `+3` equal to zero. That selects
the latter pair if the runtime pointer retains that row.

Calc dispatches virtual slot `+0x0C` on the returned object at
`0x00D7DFA1`. For the BaseCamera table `0x0113E1F4` and SphereCamera
table `0x0113DECC`, that cell is `0x00E3C780`, which returns receiver
`+0x84`. For the D2Camera table `0x0113DFBC`, it is `0x00E3B780`,
which returns receiver `+4`. These are conditional table examples.
The actual selected object, its table and the getter's current matrix
are unknown.

#### Screen camera publication and normal source

STATIC. The zero-byte selector reads retained screen camera pointers.
The Context receiver passed by `0x00BAC7A0` into `0x00BD3F70` becomes
the first initializer argument at `0x00BD4747`, stored in DataEffect
`+0x0C` at `0x00BD3D3E`. This is C in the selector above.
For ScreenManager `S` and nonnull ScreenItem `I`, `0x00BB9FD0` stores
`I` at `S+0x18` and calls `0x00BB9C20(I)` at `0x00BB9FE8`.
Let `C = [S+4]` and `k = u8(I+0x14)`. Its nonzero flag branch writes
`C+0xB0 = [I+0x0C+4*k]` and
`C+0xB4 = [I+0x0C+4*((k-1)&1)]` at `0x00BBA02F/0x00BBA035`.
The zero flag branch performs the same writes at
`0x00BBA0AF/0x00BBA0B5`. ScreenItem construction at `0x00BB9A70`
sets `k` to zero and gives `I+0x0C` and `I+0x10` the same constructed
BaseCamera pointer at `0x00BB9AE3/0x00BB9AE6`. Runtime updates can change
the effective matrix and selected item. Removal
`0x00BBA5C0` can select a remaining item, refresh it at `0x00BBA623`
and replace the context pointers at `0x00BBA63D/0x00BBA643`.

STATIC. `0x00BB9C20` refreshes `K = [I+0x0C+4*k]`. Its first branch
uses a debug override when byte `[[C+0xBC]+0x7C]+0x84` is nonzero.
The normal branch at `0x00BB9C97` requires `S+0x2C` bit 0. It takes
nonnull `Q = [I+0x18]` directly. Otherwise it reads `World = [C+0x13C]`
at `0x00BB9CA4`, calls World virtual `+0x0C`, then calls the returned
object's virtual `+0x18` with dword `I+4`, the screen ID. A null World
or returned `Q` exits without refreshing K. With bit 0 clear and no
debug override, it only invokes K virtual `+4`.

The RaptureWorld table `0x00FB6F44` has `0x00CB1C80` at `+0x0C`,
which returns World `+0x0C`. RaptureWorld construction `0x0060C2C0`
assigns that field at `0x0060C854` the CameraContainer constructed by
`0x00A5F090` at `0x0060C82C`.
The container table `0x0109C8AC` has `0x00A5EC10` at `+0x18`.
That getter scans its pointer vector at `+0x0C..+0x10`, matches each
camera's virtual `+0x24` result to the requested screen ID, and compares
byte results from virtual `+0x0C` at `0x00A5EC88..0x00A5ECA2`.
The greatest byte wins, with the later vector entry winning equality.
An empty match returns null. This route requires that concrete World
and container. The current camera collection and winner remain open.

STATIC. With Q present, `0x00BB9CC8..0x00BB9D18` copies its virtual
`+0x14` and `+0x18` matrix results through `0x00545670/0x0061F0F0`
to K virtual `+0x40/+0x44`, then invokes K virtual `+4`.
For the constructed BaseCamera table, those setters are
`0x00E3CAD0/0x00E3CB40`. They copy 64 bytes to `K+4/K+0x44` and
set bits `0x1000/0x2000` of word `K+0x14E`. Update `0x00E3D540`
calls `0x00E3D1E0`, whose `0x00E3D1F1..0x00E3D201` copies the first
matrix from `K+4` to effective matrix `K+0x84`. That routine can further
modify the effective matrix when byte `K+0x151` is nonzero. The rain
getter `0x00E3C780` returns this effective matrix.

STATIC. The context driver `0x00BAF3B0` calls root evaluation
`0x00BAF280` at `0x00BAF450` in its initial effect loop. Its later
screen loop tests item byte `+8`, then under its worker-readiness branch
calls `0x00BB9FD0(I,0)` at `0x00BAF50B`. It also publishes the selected
screen camera to `0x01367F68` at `0x00BAF51B`.

INFERRED. This driver refreshes its screen input after the root calculation. An
earlier call or retained pointer can supply the root input.
A conditional evaluator can consume an explicitly qualified current
context camera pointer and the getter's finite invertible affine matrix using
the calculation below.

UNKNOWN. The active screen, CameraContainer entries and byte priorities,
explicit item camera override, debug override, owning-manager mode,
camera pointer initialization and sampling epoch remain runtime inputs.
Ordinary Play selection, camera following, residency, rain emission and
draw remain open. Reproduce the native joins
with the identified PE and LLVM x86-32 instruction windows
`0x00BAC7A0..0x00BAC7BB`, `0x00BD4735..0x00BD474C`,
`0x00BD3D20..0x00BD3D50`, `0x0060C81D..0x0060C857`,
`0x00BB9A70..0x00BB9D29`, `0x00BB9FD0..0x00BBA0C0`,
`0x00BBA5C0..0x00BBA64C`, `0x00A5EC10..0x00A5ECD2`,
`0x00E3CAD0..0x00E3CBB0`, `0x00E3D1E0..0x00E3D206` and
`0x00BAF3B0..0x00BAF52C`. Read the named vtable cells directly from
the file-backed sections. Ghidra decompilation supplies the callgraph
leads, with the field, branch and matrix-copy claims checked against
those instructions.

#### Ordinary CameraActor view carrier

STATIC. The constructed RaptureWorld CameraContainer can create a concrete
MatrixCamera. Container table `0x0109C8AC` slot 1 selects `0x00A5EA70`,
which allocates `0xB4` bytes and calls `0x00A6B860`. That constructor
installs table `0x0109DCE8` at `0x00A6B88C`, stores its container at
`Q+0xA4`, its supplied screen ID at `Q+0xA8` and initial priority byte
zero at `Q+0xAC`. With a nonnull container it calls container `+0x3C`
at `0x00A6B8F9`. Cell `0x0109C8E8 -> 0x00A5EED0` appends Q to the
same vector at container `+0x0C..+0x10` used by the screen-ID selection.

CameraActor constructor `0x0061B5A0` retains its fourth pointer argument
at `0x0061B5D7..0x0061B5DE`. At `0x0061B8C1..0x0061B900` it calls
that object's virtual `+0x0C`, then the returned container's virtual `+4`,
twice with screen ID zero. The first result, the named cut camera, goes
to actor `+0x13C`. The second goes to actor `+0x138`. When the supplied
object and returned container are the constructed RaptureWorld path above,
both are MatrixCamera objects, appended in that order. With their initial
equal priorities and no other winning entry, the later normal camera wins
screen-zero selection. Other entries and later priorities remain current
selection inputs, not constructor invariants.

| MatrixCamera virtual | Cell | Target and storage |
| --- | --- | --- |
| `+0x0C` | `0x0109DCF4` | `0x00A6B710` reads priority byte `Q+0xAC` |
| `+0x14` | `0x0109DCFC` | `0x00A6B730` returns `Q+8` |
| `+0x18` | `0x0109DD00` | `0x00A6B740` returns `Q+0x48` |
| `+0x1C` | `0x0109DD04` | `0x00A6B760` copies a supplied 64-byte matrix to `Q+8` |
| `+0x24` | `0x0109DD0C` | `0x00A6B750` reads screen ID `Q+0xA8` |

The [CameraActor view builder](../actor/camera-input-chain.md#combined-view-and-projection)
finishes its adjusted view at actor `+0x250`. `0x00618085` copies that
matrix to temporary storage, then `0x0061808A..0x0061809D` publishes it
through the normal camera's `+0x1C`. The unadjusted basis branch negates
the normalized target-minus-eye direction at `0x00617E2E..0x00617E41`
and forms its perpendicular axes at `0x00617E49..0x00617ED1`.
The finished matrix, including the builder's subsequent composition,
is the view operand used by the documented row-vector `V * projection`.
This finding transfers that finished matrix rather than replacing its
upstream basis, degeneracy or adjustment rules.

For this selected Q, the normal screen refresh at `0x00BB9CCF` receives
its `Q+8` view. Helpers `0x00545670`, `0x0061F0F0` and the BaseCamera
setter preserve the 16 dwords. This transfer adds no transpose or inverse.
The setter copies it to `K+4` and sets word `K+0x14E` bit `0x1000`.
BaseCamera update `0x00E3D180` tests that bit at `0x00E3D18D` and
skips rebuilding `K+4` through `0x00E3D192`. The later `0x00E3D1E0`
copies it to effective `K+0x84` before its optional adjustment branch. Screen construction
`0x00BB9AD2` uses `0x00E3D4F0` with 16 adjustment entries. Initialization
clears byte `K+0x151` at `0x00E3CD41`. This is mutable: `0x00E3C660`
can set it and `0x00E3C6B0` recomputes it from entry state. Current
`K+0x151==0`, tested at `0x00E3D206`, bounds the direct view equality.
Its initial zero does not establish that condition for every frame.

INFERRED. A completed normal screen refresh with the selected normal
MatrixCamera, valid retained pointers, current adjustment byte zero and
the existing screen/provider guards gives the rain getter the retained
CameraActor view, in the same native matrix order. The root calculation
precedes that driver's later screen refresh. This join establishes the
sample carrier and copy order, not a fixed age of one frame or proof that
the first root calculation has already received a world-camera update.
Actual selected screen, override state, camera winner and update ordering
against CameraActor remain runtime inputs. It does not authorize replacing
an unqualified root camera with an arbitrary current view matrix.
The original PE instructions, relative calls, RTTI catalog identities and
vtable cells above were checked with LLVM and direct PE reads.

#### Ordinary screen view and projection handoff

STATIC. The normal CameraActor projection refresh copies the finished
projection from actor +0x290 at `0x0061131E`, then calls the normal
MatrixCamera at actor +0x138 through slot +0x20 at `0x00611333`.
For its table `0x0109DCE8`, cell `0x0109DD08` selects `0x00A6B780`,
which copies the supplied block to Q+0x48. This is the storage
returned by Q slot +0x18. The view arrives independently in Q+8.
[Projection and view production](../actor/camera-input-chain.md#combined-view-and-projection).

The normal refresh at `0x00BB9CC8..0x00BB9D18` takes both Q matrices
through K's two copy setters. The second setter `0x00E3CB40` writes
K+0x44 and marks word K+0x14E bit 0x2000. On this marked path the
BaseCamera update `0x00E3D480` skips rebuilding K+0x44. The ensuing
`0x00E3CDE0` copies K+0x44 to K+0xC4 and takes the direct exit when
K+0x151 is zero. The projection getter at `0x00E3C790` returns K+0xC4.
The existing view getter at `0x00E3C780` returns K+0x84.

With the nonzero flag at `0x00BB9FD0 -> 0x00BB9D30` and the
selected screen slot retaining K, those two getters supply the current
shader matrices at `0x01308520` and `0x01308560`. The flag-zero
refresh skips the shader matrix setter call. The refresh of K uses slot
k, while the setter uses slot ((k-1)&1) of the same screen item. Both
slots start with one BaseCamera pointer. They can diverge, and the Calc
camera selection and draw setup have separate delivery times. This
bounds the ordinary unadjusted sample under the stated continuity and
ordering conditions. It leaves the Calc sample epoch, selected current
camera, adjusted branches and other matrix producers open.
[Current shader block setters](vfx-model-material-values.md#current-matrix-setters-and-derived-storage).

Reproduce with the identified executable and LLVM objdump 21.0.0 at
`0x006112F5..0x00611335`, `0x00A6B780..0x00A6B79B`,
`0x00BB9CC8..0x00BB9D29`, `0x00BB9FD0..0x00BBA0C0`,
`0x00E3CB40`, `0x00E3D480..0x00E3D4EA` and
`0x00E3CDE0..0x00E3CE03`. Read the named cells from the PE.

#### Position calculation and child link

Let `A` be the matrix returned by the camera getter and `p` the sampled
XYZ. Calc calls the [affine inverse helper](model-draw-context-matrix-registers.md#apply-routine)
`0x0042EE50` at `0x00D7DFAA`. With `I = inverse(A)`, it saves row 3 of
`I` and, on the set-bit branch at `0x00D7DFB8`, replaces that row with
`(0,0,0,1)` to form `J`. It builds translation matrix `T(p)` through
`0x00430430` and computes `T(p) * J` at `0x00D7E041`. At
`0x00D7E0C6` it adds the saved inverse row 3 to the product's row 3.
It forces the fourth lane to 1 and stores that vector at work `+0x10` at
`0x00D7E12A..0x00D7E12F`. In row-vector form, the XYZ is the sampled
position times the inverse basis plus the inverse translation. This
requires valid work, slot and camera pointers, and an invertible affine
input.

Unit 2 MatrixRoot's position link at file `0x1340` uses code `0x00020000`
to consume that output. MatrixRoot's parameter byte at file `0x2390` is
mode 0. Its [mode-zero calculation](vfx-root-matrix-mode-zero.md)
retains the separate root getter and current matrix prerequisites.
Unit 2 GenerateTimeArea's link at file `0x135C` uses code `0x00020003`
for the MatrixRoot output. The optional emitter gate at `0x00D6B5B1` tests parameter
`+0x10` bit 0, which is clear in the selected block at file `0x24D0`.
On the admitted child path, the position coordinate ID from
`0x00D6B6FB` is 2 for unit 1 group 0 node 1,
`Position3DGenerated:GendNormal:CoordLocal`. The spawn preparation call
at `0x00D6B720` reaches the local sample copy at `0x00D99072`,
bypassing the spawn position and direction matrix operations for IDs 0
and 1.

The child has a separate matrix link. The create call at `0x00E3A3D5`
supplies the emitter unit as parent, which the unit construction path
stores at `+4` at `0x00BCD987`. The fourth code in unit 1 MatrixLinkEx's
link row at file `0x12B4` is `0x100A0000`. Its family declaration 10
at file `0x1FEC` names `AbstractMatrix3D`. The build reads that
declaration's name and looks it up in the context registry at
`0x00BD40C5..0x00BD40F9`. The successful path writes the context
descriptor ordinal into bits 16 through 27 at `0x00BD4162..0x00BD418C`.

The link resolver uses the remapped ordinal, starts at the parent at
`0x00BDC135..0x00BDC13D` and follows each candidate descriptor's
parent chain at `0x00BDC180..0x00BDC18C`. It stores the matched
provider's work `+0x10` pointer at `0x00BDC272..0x00BDC27B`. With
the successful remap, matching registry, and selected parent controls
retained, the matching provider is unit 2's MatrixRoot. MatrixLinkEx's
parameter byte at file `0x23A0` is mode 4. Calc `0x00BA7220` forwards
to `0x00BA7030`, which passes the local position pointer at work
`+0x60` and family matrix pointer at work `+0x6C` to
`0x00BA9D30`. For coordinate ID 2, mode 4 and a nonnull family matrix,
`0x00BAA176..0x00BAA1A3` applies that matrix to the child position before
the mode-specific calculation. DrawResource's separate unit 1 link row 5
references the MatrixLinkEx output.

The joins identify the selected position input and its conditional family
provider. The current graph sample, camera matrix, MatrixRoot result,
child completion and submission remain open.

### Selected parent MatrixRoot inputs

MEASURED: unit 2's node order is CameraBind, Angle3D, Scale3D,
MatrixRoot and GenerateTimeArea. Its control indices are respectively
0, 1, 2, 3 and 10. The same authenticated VEFF supplies the following
current-output inputs. File offsets include its `0x30` payload header.

| Node | Slot and graph | Selected graph value | Expression |
| --- | --- | --- | --- |
| Position3DCameraBind:CoordRoot | Slot `0x1080`, standard A0 binding 0, random selector `0xFF` | Seven degree-2 XYZ segments starting at 0, 45000, 90000, 140000, 200000, 255000 and 300000 ticks. X coefficients are zero. Y is constant 2.5. Z depends on the current polynomial sample. | None |
| Angle3D:CoordRoot | Slot `0x1090`, standard A1 binding 0, random selector `0xFF` | One degree-0 XYZ segment at tick 0, `(0,0,0)` | Word `0x10000000` at `0x1430` |
| Scale3D:CoordRoot | Slot `0x10A0`, standard A0 binding 1, random selector `0xFF` | One degree-0 XYZ segment at tick 0, `(1,1,1)` | Word `0x10000000` at `0x1434` |

The graph records A0/A1 are at `0x15F8/0x1604`, both standard module
51, StandardPolynomialFloat32X3. Their overflow IDs are 0 and 1.
The scale binding at `0x170C` points through cell `0x1D68` to its
segment `0x1D70`. The angle binding at `0x1718` points through cell
`0x1D90` to segment `0x1D98`. The
[polynomial contract](vfx-effect-data-body.md#graph-records-and-polynomial-segments)
initializes degree-0 outputs from their constants and the evaluator
retains them. After successful ordinary graph construction and node calc,
the selected angle and scale outputs are therefore zero XYZ and unit XYZ.
Current graph storage and admitted updates remain conditions.

STATIC: the angle and scale use the same descriptors and own-slot
copy routines as the [selected child outputs](#selected-child-angle-and-scale-slot-outputs).
The top-nibble-1 expression words resolve to null. Each routine copies
its own work `+0x20` XYZ and writes fourth lane 1. CameraBind descriptor
`0x013171F8` has one slot at work `+0x20`, static count zero and expression
count zero. Its selected link entry `0x12EC` has both lists empty.
Calc `0x00D7DF70..0x00D7E139` on the selected set-bit parameter branch
uses that slot and camera getter without an expression read or helper.
The three vector descriptors have coordinate ID 1 at `+0x58`.

MatrixRoot's link entry `0x1340` has exactly three static codes,
`0x00020000/0x00020001/0x00020002`, at file
`0x1460/0x1464/0x1468`. They select those three current unit outputs.
It has no slots or expressions. Its parameter at `0x2390` has bytes
`(mode,angle selector)=(0,4)`. The descriptor `0x01302FB0` stores the
three links at work `+0x60/+0x64/+0x68`. Its own coordinate field is
`0xFF`. The mode-0 wrapper reads these pointers directly. It does not
apply the MatrixLinkEx coordinate-ID preparation to them.

The selected zero angle and unit scale take A=S=G in the
[mode-zero formula](vfx-root-matrix-mode-zero.md#conditional-equation-and-simd-boundary).
For a finite CameraBind output p with at least one nonzero XYZ lane,
MatrixRoot copies current Q, replaces only its final block with
`(p.xyz,1)` and applies the separate B product under the existing pointer
guard. This supplies parent F under the retained family link conditions
above. CameraBind has already consumed its own current camera matrix.
B and Q remain explicit inputs independent of the camera matrix.

Mode 0 bypasses the mode-10 work-flag readiness test.
`0x00BA6A2A..0x00BA6A38` reads work `+0x50` bit 0 only for mode 10.
The mode predicate `0x00BA7AE0` returns false for mode 0, skipping the
optional vector preparation. Call `0x00BA6A91` still performs mode-0
preparation and `0x00BA6A99` clears bit 0 after normal return.
The separate camera getter and virtual `+0x0C` at
`0x00BA6A15/0x00BA6A24` must return normally even though mode 0 does
not consume their matrix result. These method facts do not establish
that the generic unit/control stage admitted or completed the call.

For all ordered-zero p.xyz, `0x00BAAA61` instead calls `0x00E3AD50`.
That getter returns the fixed pointer `0x0137B648`. This global vector's
current contents are outside the nonzero-p formula. An invertible finite
camera does not prove transformed p is nonzero, since its translation
can cancel the local sample. The bounded B/C/Q-only formula requires
at least one nonzero lane in the resulting p.

The emitted unit 1 is instance ordinal 2 at file `0x1E6C`.
Its byte `+3` is zero, as is unit 2 instance ordinal 1 at `0x1E24`.
Under those retained instance rows and the inherited same complete owner,
`0x00E39FA0` reaches the same Context C=`[[owner+0x10]+0x0C]` and
chooses C+`0xB0` below signed index 16 or C+`0xB4` at index 16 or above.
The index is read from `[C+0xBC]+0x64` on each call, and equality of
camera objects and matrices throughout a frame remains conditional. A changed current owner, instance, index, camera or
matrix can affect a later call. Separate explicit parent and child camera
matrices preserve that remaining boundary.

GenerateTimeArea's link entry `0x135C` has only static code
`0x00020003` at file `0x146C` and no expressions. Its descriptor
`0x013126C0` stores that one link at work `+0x28`. It therefore consumes
the retained MatrixRoot output through this selected link, conditional on
normal link construction and emitter-stage admission.

The selected records were read with the Qix/effect/emitter body readers.
LLVM x86-32 decoding and direct PE descriptor reads verify the method and
selector branches. Current provider values, getter success, graph age,
control/frame admission and visible rain were not observed.

### Selected child matrix provider

STATIC: the selected child inherits its complete effect owner through unit
construction. `0x00E3A3C0..0x00E3A3D5` takes the parent unit's first
pointer as the first owner argument to `0x00BCE540`. The continuing child
create at `0x00BCE73F..0x00BCE754` forwards that argument to
`0x00BCDDA0`. During control construction, `0x00BCE057..0x00BCE060`
supplies that unit to `0x00BDB9D0`. The latter stores the unit at control
record `+8` at `0x00BDB9EE` and installs the control backlink at work[0]
at `0x00BDBA14`.

Getter `0x00E39F40..0x00E39F50` follows work[0], control `+8`, then
unit[0], and tail-dispatches complete owner virtual `+0x68`. The two
[constructed single-product tables](ambient-garlean-fleet.md#j-operations-and-conditional-bit-polarity)
`0x010B8484/0x010B892C` select `0x00B9BC40/0x00B9CD70` in that
cell. Both thunks reach `0x00BB3770`. This join applies to those two
constructed owners.

At `0x00BB3770..0x00BB3785`, the receiver's S+`0x14` supplies R to
`0x00BCD2A0(R,-1,0)`, followed by `0x00BDA240`. The
[leaf resource construction contract](ambient-garlean-fleet.md#j42-resource-descriptor-and-type-selection)
identifies R's distinct origin. `0x00BB71B9..0x00BB71D2` obtains the
source DataLeaf's slot 7, supplies its result to `0x00BCDDA0(S,0,N7,0,0)`
and stores the returned root at S+`0x14`. N7 can be the current source's
own `+0x24` or the admitted inherited result. This allocation is the
separately constructed leaf-control root.

The signed-negative search `0x00BCD2AD..0x00BCD2F0` scans R+`0x64`
records at stride `0x24`, bounded by its current header count, and compares
signed key -1 against binding-header `+0x14`. It returns the matching
runtime record. `0x00BDA240` prepares descriptor DWORD 4 and calls
`0x00BDA0F0` at `0x00BDA254`, then returns descriptor `+4` at
`0x00BDA259`. That reader follows record `+4`, then `+8`, then `+8`,
to the module descriptor and invokes its callback `+0xA8` with the runtime
payload and descriptor. The selected path requires a matching record and
callable callback. The callback diagnostic path can still reload and call
its current pointer if the diagnostic call returns.

MEASURED: the authenticated selected VINS single 2 and LEAF row each have
three eight-byte control entries. Their signed-key -1 entries are at file
`0x488/0x2CC`, select declaration 0 and parameters at `0x520/0x2F0`.
Both declarations name
`SQEX/CDev/Engine/Vfx/QixControl/Controls/MatrixLeaf`, signature
`030000000000`, kind 256 and revision 964. Both parameter blocks have
zero translation and angle vectors and unit XYZ scale at offsets
`+0/+0x10/+0x20`. These file values do not establish the effective merged
parameter block or the current output. The versioned resource path retains
the selected signed key and type name under the cited construction contract.

STATIC: in the two authenticated startup type sets, this exact name's
hash `0xA5236D6A` has one match among their 218 descriptors, CDev index 12
at `0x01300C58`. Its callback at `+0xA8` is `0x00BA2A00`.
This qualifies the selected callback under successful lookup, registration,
backing and retention. Additional registrations and current registry state
remain separate conditions. The descriptor's DWORD-4 jump-table cell
`0x00BA2B38` selects `0x00BA2A9F`. That branch writes payload+`0x10`
to descriptor `+4` at `0x00BA2AA9`. B is therefore the current retained
MatrixLeaf output on this admitted path.

The basic MatrixLeaf construct entry `0x00BA1FE0` returns AL=1 without
initializing that matrix. Leaf initialization `0x00BA2900..0x00BA29F3`
uses its supplied effective parameter block to prepare payload+`0x50`,
initializes payload+`0x90/+0xD0` as identity and writes the composed
output at payload+`0x10` through `0x00BA29DB`. Callback types 0 and 2
copy supplied matrices into `+0x90/+0xD0` at
`0x00BA2A31/0x00BA2A71`, then call `0x00BA26D0`, which recomputes
and copies the output through `0x00BA2701`. Type 5 instead writes a
matrix through a descriptor-supplied destination. Other phase callbacks
and current writes remain qualified.

INFERRED: this closes the selected owner-to-output-pointer join for a
current initialized MatrixLeaf runtime record. Matrix contents still require
its actual effective leaf parameters, completed initialization and retained
subsequent state. Current matrix contents, camera, effect activation,
phase completion and visible output remain open. To reproduce the joins,
map the named VAs through the pinned PE sections and decode the getter,
provider, initializer and callback with LLVM x86-32. Compare the two
authenticated DAT records and both constructed vtable cells directly.

#### Effective MatrixLeaf parameters and initialization

STATIC: the common constructor has a concrete leaf-initialization phase.
After a nonnull root is stored at S+`0x14`, `0x00BB71F8..0x00BB720F`
obtains source N slot 22 and passes its result to `0x00BCD7F0(R,list)`.
Only afterwards does `0x00BB7219` attempt initial child generation.
The constructed Leafins and Leaf slot-22 cells
`0x010CD824/0x010C8F3C` both select `0x00BDEE50`, which supplies
global list storage `0x0136B300` to `0x00BDEA00`. Source setup
`0x00BDEEFA/0x00BDEF29/0x00BDEF2C` retains the supplied parent at
L+`0x0C` and the two headers at L+`0x30/+0x34`.

For source L with nonnull L+`0x30`, `0x00BDEA21..0x00BDEB24`
follows the current L+`0x0C` ancestry and processes it from the furthest
retained parent towards L. It uses parameter scratch `0x0136A300` and
calls `0x00BDDE30` for each stage. A null L+`0x30` takes the distinct
`0x00BDEA0C..0x00BDEA1E` return of the table at
`u32(u32(u32(L+8)+0xD0)+0x10)`. That branch returns the module
default table directly.

`0x00BDDE50..0x00BDDE7C` selects the current control header L+`0x34`
or that module default table. The resource path reads eight-byte entries
and uses the descriptor array at L+`0x20`. `0x00BDDE90..0x00BDDEBA`
orders reserved keys through `0x00BD1C90`. The output list contains a
DWORD count followed by twelve-byte entries: a signed 16-bit key at
`+0`, parameter pointer at `+4` and module descriptor at `+8`.
The selected installed headers and signed key -1 above supply inputs to
this route. Descriptor retention and successful type lookup remain required.

At `0x00BDDFCD..0x00BDE005`, a stage searches the preceding list for
the same key. A match and nonnull current descriptor `+0xB8` admit its
merge callback at `0x00BDE04C`. A true AL result selects the current
scratch pointer at `0x00BDE05D` and advances it by the prepared size.
No matching entry, a null callback or a false AL result retains the current
stage's source parameter pointer at `0x00BDE08F/0x00BDE0B9`.

For the retained MatrixLeaf descriptor `0x01300C58`, cell `0x01300D10`
selects merge callback `0x00BA2860`. Its `0x00BA2865..0x00BA287C`
guards require equal parent/current descriptor pointers and current descriptor
DWORDs `+0x10/+0x14` equal to 0 and 12. Context construction
`0x00BCB4D8..0x00BCB4E6` and helper `0x00BCB580` implement those
checks. The selected descriptor has those values and parameter size
`0x30` at `+0x48`. On admission, `0x00BA287E..0x00BA28AB` supplies
the parent, current and output translation/angle/scale fields to
`0x00BCB890`. That helper multiplies scale lanes and adds translation
lanes, and uses its angle conversion/composition helpers. The output depends on the admitted inputs.

The initialization walk requires a nonnull descriptor `+0x98`. It matches
the runtime record's key against the list at `0x00BCD81C..0x00BCD83D`,
then passes the matched parameter pointer through `0x00BCD845`.
`0x00BDC7E0..0x00BDC7F4` calls descriptor `+0x98` with three arguments:
the payload, the ordinary control-data parameter pointer and the matched
list parameter pointer. MatrixLeaf cell `0x01300CF0` selects
`0x00BA2900`. Its reads at `0x00BA2907/0x00BA2911` select the third
argument as effective parameters and the first as payload. The composition and output copy
are the initialization writes above.

Reset also obtains the current N slot-22 list at `0x00BB3F7D..0x00BB3F85`
and repeats the leaf-initialization walk at `0x00BB3F8A`, before the
subsequent child-generation call. Separate single-effect primary slots 22
and 23 select `0x00B9BC00/0x00B9BC10` or
`0x00B9CD30/0x00B9CD40`. They reach `0x00BB53B0/0x00BB53E0`.
With S+`0x1C` bit 0 set, these methods find key -1 in S+`0x14` and
supply callback types 0 and 2 through `0x00BDA180/0x00BDA1E0`.
They can therefore replace the retained `+0x90/+0xD0` inputs and
recompute B. Callback types 1 and 3 separately return aliases to those
inputs at `0x00BA2A55/0x00BA2A94`.

INFERRED: the two installed parameter blocks are source operands for a
conditional list/merge/initialization route. The effective pointer is the
current matched list entry, which can select shared scratch or a retained
source block. Completed initialization copies a composed matrix into retained
output storage. The selected instance's ancestry, effective parameter values,
phase completion and later matrix writes remain open.
The first unresolved value inputs are the current source chain and its
module-default/merged entries at `0x00BDEA0C/0x00BDEA21`. Subsequent B
still depends on actual delivery and inputs of the two setter routes above
and any writes through returned aliases.
The locators were checked against the pinned PE with LLVM x86-32 decoding,
direct section reads and available Ghidra instruction-boundary comparisons.

#### Fresh versioned MatrixLeaf source chain

STATIC: the selected versioned construction has a concrete three-source
ancestry. Let E be the VEFF-created Data::Leaf, L the selected LEAF value
and I the VINS single. The LEAF bulk walk at `0x00BC9F03..0x00BC9F27`
passes the resolved VEFF backend's `+0x84` as the parent argument to
`0x00BC9BB0`. Its constructor call at `0x00BC9C88..0x00BC9C93`
passes that E to `0x00BD7BC0`. The VINS builder passes the successful
selected LEAF lookup result L to `0x00BDF810` at
`0x00BBFC30..0x00BBFC3B`.

Both constructors use `0x00BDF110`. Its parent slot-4 call at
`0x00BDF14D` supplies the module context, while `0x00BDF15D` separately
passes the parent itself to `0x00BDEEE0`. The stores at
`0x00BDEEFA/0x00BDEF29/0x00BDEF2C` retain that parent at `+0x0C`
and the supplied type/control headers at `+0x30/+0x34`.
Thus the retained fresh chain is I -> L -> E on these successful paths.

The VEFF builder's version test at `0x00BC2D18..0x00BC2D1C`
admits the selected version 29. The call at `0x00BC2D63` constructs E
through `0x00BD7B40 -> 0x00BDF0A0`. The latter passes parent zero
at `0x00BDF0D7` to the shared setup. E therefore terminates this chain.
The builder supplies VEFF root `+0x94` as the type header and the
pointer in root `+0xCC` as its control header.

MEASURED: the authenticated VEFF has type header file `0x0D74` and
control-header pointer cell `0x0DAC`, selecting file `0x20C4`. The
selected MatrixLeaf entry is at `0x2118`, signed key -1, declaration 0,
with parameters at `0x2130`. Like the LEAF and VINS blocks above, its
translation and angle vectors have four zero lanes, and its scale is
`(1,1,1,0)`. The type headers at VEFF `0x0D74`, LEAF `0x1F0` and
VINS `0x288` each name MatrixLeaf, ColorRGBALeaf and LeafLife in that
order. All three selected control headers contain three entries and no
second-list entries.

STATIC: with these headers and the resolved descriptors retained,
`0x00BDEA21..0x00BDEB24` processes E, L and I in that order. Each
source has a nonnull type header, so none takes the module default-table
return at `0x00BDEA0C..0x00BDEA1E`. Their nonnull control headers
also select the authored lists at `0x00BDDE50..0x00BDDE7C`. The first
stage supplies E's parameters. At each following stage, `0x00BDDFCD..0x00BDE04C` matches
key -1 and invokes the current MatrixLeaf descriptor `+0xB8`.
For retained T=`0x01300C58`, this is `0x00BA2860`. Equal parent/current
T and T+`0x10/+0x14` values 0 and 12 admit its `0x00BCB890`
composition. If M(a,b) denotes that native parameter composition, the
initial effective block is M(M(P_E,P_L),P_I). Its angle field retains
the native conversion and composition helpers.

The matched list entry supplies the third argument at `0x00BDC7F4`.
`0x00BA2907` consumes that argument as the initializer's parameters.
At `0x00BA29DB`, the retained output has the initializer's composition
from this effective block and fresh identity `+0x90/+0xD0` inputs.
This is a constructive initial-input contract. An identity substitution or
bit-exact merged angle result requires the native angle helper arithmetic.

The restriction to the retained versioned branch matters.
`0x00BC2D7B..0x00BC2DC7` can construct a default-backed E through
`0x00BD7AD0` if the versioned result is null, including allocation failure.
Success with a nonnull backend parent alone does not exclude that fallback.
With equal retained descriptor arrays, `0x00BDF5C0` can also leave I+`0x24`
null and inherit L's slot-7 result through `0x00BDF7F0`. That selects the
root's control data separately from I's slot-22 parameter ancestry.

INFERRED: this pins the fresh source chain and initialization operands under
successful versioned construction, matching retained resources/descriptors,
normal helper returns and no intervening mutation. Later notification,
effect creation return, activation, reset and writes through setters or
aliases can determine the current matrix. The native joins use direct pinned-PE section reads, LLVM
x86-32 decoding and available Ghidra instruction comparisons. The selected
DAT records use the same payload-relative pointer mapping described above.

#### Fresh zero-input MatrixLeaf initialization

STATIC: the three authenticated primary sources above admit a numerical
initialization result under a narrower floating-point condition. Their
translation and angle lanes are positive zero. Their scale is `(1,1,1,0)`.
Require the successful versioned E -> L -> I ancestry, both ordinary merge
callbacks returning true, unchanged retained descriptors, readable nonoverlapping
scratch/output storage and normal helper completion. Require MXCSR rounding
control bits 13..14 zero (round-to-nearest, ties-to-even), correctly initialized
helper mask tables and masked x87 exceptions. This does not establish a live
floating-point environment or a current matrix after later writes.

The locators use the pinned executable's PE section mapping, LLVM x86-32
instruction decoding and Ghidra decompilation for navigation. Direct PE reads
checked referenced constants and call targets. A bounded symbolic evaluation
rounded each packed arithmetic operation to binary32 and retained signed zero.
It did not execute the original client or its callbacks.

At `0x00BCB8F3/0x00BCB9A4`, merge helper `0x00BCB890` converts the
parent/current angle triples through `0x0062DDC0`. Its call at `0x0062DE2F`
uses the packed polynomial helper `0x00622FD0`. The selected instance
fallback has its own helper at `0x00652200`. The child MatrixLinkEx
preparation at `0x00BA9310` is separate from both.

For either signed-zero lane, `0x00623153..0x00623195` obtains integer
quotient zero and signed-zero residual. The two range-reduction constants at
`0x010D3000/0x0113B500` have repeated words `0x3FC90FDA/0x33A22169`.
The zero square reduces the cosine polynomial's result to the four exact
`0x3F800000` lanes at `0x01065510`. The sine polynomial's final coefficient
at `0x01095B60` has repeated word `0xBE2AAAA1`. Its last multiply and add
at `0x006231E3..0x006231E9` produce positive zero under the stated rounding
mode, including a negative-zero residual. The quotient-zero selections at
`0x006231EC..0x0062326D` retain sine positive zero and cosine one.
The cache stores at `0x00623060..0x0062314B` initialize the integer masks
3, 1 and 2. These values must still hold when the cached branch uses them.

With those sine/cosine lanes, the packed shuffles, products and sums at
`0x0062DE34..0x0062DFB2` produce the exact identity matrix. The two
angle matrices therefore multiply to identity at `0x00BCBA35`, using the
[canonical packed product](vfx-root-matrix-mode-zero.md#conditional-equation-and-simd-boundary).
The result is passed to extraction helper `0x00823740` at `0x00BCBAAC`.

For identity input, `0x0082379E..0x008237F3` obtains exact square root
one and positive sign factor one. The three calls at
`0x0082380F/0x00823846/0x00823979` supply `(y,x)` pairs
`(-0,1)`, `(+0,1)` and `(+0,1)` to `0x009DAEBA`. That shim names the
`atan2` record at `0x012EBB80` and jumps to `0x009ECA10`.
The classification path `0x009E6837..0x009E68C1` selects descriptor
cell `0x012EBBA0`, target `0x009EC9D5`, for a positive normal x and
signed-zero y. This branch discards both inputs and returns zero with y's
sign at `0x009EC9E6..0x009EC9F0`. It does not execute `FPATAN`.
The wrapper loads x87 control word `0x133F` at `0x009E684E..0x009E6859`
and restores the caller's saved word at `0x009ECB32` on the ordinary return.

The output stores at `0x00823989..0x0082399D` therefore return angle
words `(0x00000000,0x80000000,0x00000000,0x00000000)`.
The second merge reconstructs identity from this signed-zero triple through
the same checked polynomial. Both completed merges retain translation
`(+0,+0,+0,+0)` and scale `(1,1,1,0)` through the packed addition and
multiplication at `0x00BCBB2B/0x00BCBBDC`.

Initializer `0x00BA2900` passes scale XYZ to `0x00430350` at
`0x00BA2924` and the effective angle block to `0x0062DDC0` at
`0x00BA2943`. The diagonal scale and reconstructed angle matrices are
identity. The product and copy at `0x00BA294D/0x00BA2955` put identity
in payload `+0x50`, the fresh L operand. Translation XYZ are positive zero,
and `0x00BA2969..0x00BA2987` explicitly replaces the translation W lane
with one. All sixteen words of this L are therefore `0x3F800000` on the
four diagonal lanes and `0x00000000` elsewhere.

The two `0x0042FCF0` calls at `0x00BA2992/0x00BA29AD` separately
construct the fresh payload `+0x90/+0xD0` inputs as identity. Their products
and the copy at `0x00BA29CB..0x00BA29DB` also initialize payload `+0x10`
to identity. The subsequent notification at `0x00BA29E1` and all later
callbacks, setters, aliases, resets and placement offers remain separate
operations. This proves the fresh stored values at the stated copies. It does
not authorize replacing a current retained L, D or provider matrix with identity.

### Selected local mode-4 child matrix output

STATIC: the selected unit 1 MatrixLinkEx parameter bytes at file
`0x23A0/0x23A1` are `(4,4)`. Its first three static links select unit 1
nodes 1, 2 and 3, respectively the generated local position, root angle
and root scale. Their coordinate descriptors are `0x01301D90`,
`0x01301E78` and `0x013025B8`. Descriptor `+0x58` is respectively
2, 1 and 1. The fourth link retains the conditional family matrix above.

The following joins use direct reads of the pinned PE and LLVM x86-32
instruction decoding, with Ghidra decompilation as a lead. Addresses are
VAs. `0x00BA7220..0x00BA7233` forwards work W and parameter P to
`0x00BA7030`. The latter supplies output `W+0x10`, position `W+0x60`,
angle `W+0x64`, scale `W+0x68` and family `W+0x6C` to `0x00BA9D30`
at `0x00BA7070`. Getter `0x00E39F40(W)` supplies a separate matrix B
at `0x00BA7065`. The selected calculation bypasses the prior bit at work
`+0x50`. The wrapper clears that bit after the call.

Let Q denote the current contents at pointer G returned by
`0x00E3ACF0`. B and the family matrix arrive through separate operands. The
[MatrixRoot pointer and product contract](vfx-root-matrix-mode-zero.md)
defines G and the packed-float matrix product M(L,R). Each input below
requires its current retained readable storage and successful getter calls.

| Locator | Selected preparation |
| --- | --- |
| `0x00BA9D43..0x00BA9D67` | Copies all four position lanes p and prepares angle matrix A through `0x00BA9310`, with selector 4 and the linked angle vector. |
| `0x00BA9D78..0x00BA9D8E` | Builds the scale diagonal from the linked scale vector and obtains coordinate IDs through `0x00E3A080`. That reader follows the value's metadata to descriptor `+0x58`. |
| `0x00BA9DDD..0x00BA9F3E` | Scale coordinate 1 selects B. When B is nonnull, forms D_B from the XYZ lengths of its first three blocks, then S=M(D_B,diag(scale)). A null B leaves the initial scale diagonal. Each length uses SQRTSS after `(z*z+x*x)+y*y`. |
| `0x00BA9F66..0x00BA9F81` | Angle coordinate 1 and mode 4 bypass inherited B or family basis processing. A remains the angle helper result. |
| `0x00BAA176..0x00BAA1B7` | Position coordinate 2 with nonnull family F applies `0x0042EC50` to the full p vector and F, retaining all four resulting lanes V. A null F leaves V=p. |
| `0x00BAA1CD..0x00BAA218` | Supplies G as the mode calculation's base. Getter `0x00E39FA0(W)`, followed by its returned object's virtual `+0x0C`, supplies camera matrix C. |
| `0x00BAA285` | Calls `0x00BA8400` with the prepared descriptor. Its mode-4 table cell `0x00BA92E8` selects `0x00BA8742`. |

For ordered-zero angle XYZ, `0x00BA938B..0x00BA939A` copies Q into A.
The selected nonzero X-only branch is joined below.

STATIC: `0x00BA8742..0x00BA88A6` forms a fixed-up facing basis.
Its helper call `0x00BA874F` obtains t through `0x0042F210`, applying
V.xyz to Q with implicit translation coefficient 1. That helper's packed
addition order is `((Q[1]*V.y + Q[0]*V.x) + Q[2]*V.z) + Q[3]`,
with a translation coefficient of 1.

At `0x00BA8762`, `0x0042EE50` obtains the affine inverse I of C.
This helper uses a reciprocal estimate and refinement, so a portable inverse
is not a bit-exact substitute. Call `0x00BA8778` subtracts t from I's
final block through `0x0042E4C0`. Call `0x00BA8786` normalizes that
vector through `0x0053B750`. Stores `0x00BA8796/0x00BA879C` clear
its Y and W lanes. Call `0x00BA87E4` normalizes the projected vector
again to obtain Z. The fixed up vector U is `(0,1,0,0)`.
Call `0x00BA881B` uses `0x0042E930` to obtain X=U cross Z.
The basis H uses that cross product directly and has blocks X,U,Z and
`(0,0,0,1)`.

The call at `0x00BA8898` supplies `(output,G,V,A,S,H)` to
`0x00BA7C10`. That helper separately forms D_Q from the XYZ lengths
of Q's first three blocks. Its calls have this order:

| Locator | Result |
| --- | --- |
| `0x00BA7D4B` | Recomputes t with the same affine Q/V helper. |
| `0x00BA7D7D` | Copies Q into output O. |
| `0x00BA7D8F/0x00BA7D97` | Replaces O with M(O,S). |
| `0x00BA7DA9/0x00BA7DB1` | Replaces O with M(O,A). |
| `0x00BA7DE8/0x00BA7DFB` | Sets H's final block to `(0,0,0,1)`. |
| `0x00BA7E0E/0x00BA7E18` | Constructs D_Q and computes M(H,D_Q). |
| `0x00BA7E1F/0x00BA7E27` | Replaces O with M(O,M(H,D_Q)). |
| `0x00BA7E46/0x00BA7E58` | Replaces only O's final block with `(t.x,t.y,t.z,1)`. |

The S and A products have pointer-identity guards against G. Both operands
are separate preparation storage on this selected call and take those
products even if their contents equal Q. F supplies the earlier p transform.
B supplies scale lengths, C supplies facing, and Q participates in both the
matrix products and translation.

INFERRED: these joins define a bounded explicit-input local mode-4 output
for finite inputs and a nonsingular affine C. A zero-angle case can use the
observed Q copy without a nonzero angle formatter. Admission still requires
the selected registry/link ownership and actual current B, C, Q, p, angle
and scale storage. The family transform takes all four position lanes.
The [selected generated-position calc](vfx-generate-emitters.md#selected-generated-position-input)
supplies a fourth lane of 1 on its null-expression path. Native reciprocal,
normalization, exceptional values and floating-point mode remain separate
numeric fidelity constraints. The live matrix, draw submission and weather
presentation remain open.

### Selected child angle and scale slot outputs

STATIC. The selected VEFF has unit 1 Angle3D:CoordRoot control 6
and Scale3D:CoordRoot control 7 at file `0x0EF4/0x0F18`. Each has one
slot. Their 16-byte slot records at file `0x10D0/0x10E0` select standard
graph A2 binding 0 and A1 binding 1. Both random selector bytes are
`0xFF`. The graph records at `0x15BC/0x15B0` select module 51,
StandardPolynomialFloat32X3, with overflow IDs 1 and 0, respectively.
These IDs and the current graph age remain inputs to the
[graph time and polynomial contract](vfx-generate-emitters.md#graph-time-and-the-frame-stage).

The angle binding record is at `0x16B8`. Its segment-pointer cell is
`0x1C20`, start array `0x1930`, and first segment `0x1C24`.
It has three degree-2 XYZ segments starting at ticks 0, 340000 and
710000. Every Y and Z coefficient is ordered-zero, including serialized
negative zero. The X constant terms are respectively
`0.3904372751712799`, `0.15186743438243866` and
`0.02633216418325901`. The current X output uses the active segment's
polynomial and its retained carry.

The scale binding record is at `0x167C`. Its segment-pointer cell is
`0x1B54`, start array `0x1914`, and first segment `0x1B58`.
Its three degree-2 XYZ segments start at ticks 0, 225000 and 750000.
The first segment constants are
`(1.8582894802093506,3.4491779804229736,3.9170305728912354)`.
The user-supplied file carries the remaining coefficients.
[`vfx_emitter_body.py`](../../tools/vfx_emitter_body.py) `unit_graphs`
recovers these records through unit 1's standard graph directory, whose
first record is at file `0x15A4`. The payload begins at file `0x30`.
These records describe the installed resource.

The angle and scale link expression words at file `0x1428/0x142C` are
both `0x10000000`. Under the
[selected null-expression and slot-pointer contract](vfx-effect-data-body.md#link-codes),
these resolve to null expression pointers. Calc entries
`0x00BA5550..0x00BA5591` and `0x00BA5E40..0x00BA5E81` each read
its own work `+0x20` slot pointer, copy its first three floats into work
`+0x10/+0x14/+0x18`, and write float 1 into `+0x1C`.
Their work `+0x24` checks at `0x00BA5583/0x00BA5E73` bypass the
expression helpers on null. The selected output therefore uses its own
current graph XYZ without a post-expression alteration. This remains
conditional on successful graph construction and the current node update.

STATIC. `0x00BA9310` checks angle XYZ against ordered zero before its
nonzero construction. For finite X different from zero and ordered-zero Y/Z,
`0x00BA93BC/0x00BA93D1` pass X directly to `0x009D63B0/0x009D6280`.
The calls receive the slot's angle unchanged and narrow their results
through `FSTP` to binary32. The wrappers select an
optimized path through `0x009E6B90/0x009E6620` when their global and
floating-point control predicates admit it. Their alternate paths reach
`FSIN` at `0x009D641D` and `FCOS` at `0x009D62ED`, giving the radian
interpretation. Exact CRT path selection and trigonometric bit fidelity
remain current-state dependencies.

The ordered-zero Y/Z branches at `0x00BA941B/0x00BA9480` skip their
trigonometric calls and retain sine 0 and cosine 1. Selector 4 reaches
`0x00BA9A68` through table `0x00BA9D0C`. The vector products and sums
at `0x00BA9B3E..0x00BA9BAB` and shared tail
`0x00BA9901..0x00BA991B` construct A through `0x004201A0`.
That constructor copies the four supplied blocks in argument order.
Writing s and c for the narrowed sine and cosine results, ordinary finite
algebra gives consecutive blocks
`(1,0,0,0)`, `(0,c,s,0)`, `(0,-s,c,0)`, `(0,0,0,1)`.
The native construction retains its scalar products, sums, conversions
and signed-zero distinctions. For nonzero X it constructs these blocks.
Ordered-zero XYZ selects the separate Q copy.

INFERRED. A bounded consumer can evaluate the selected polynomial inputs,
retain their ordinary graph timing/carry behavior, and use this X-only angle
matrix in the mode-4 product above. Other angle axes and selectors are outside
this join. Current B/C/Q, emitter ownership, linked position and family
matrix remain the explicit inputs already identified. Live activation, the
instance's current age and visible output remain open. The native joins were checked through
LLVM x86-32 decoding and direct PE data reads, with Ghidra decompilation as
a lead.

### Selected rain shader and texture inputs

The shader inputs below come from the two named installed dependencies.
File ranges are hexadecimal and half-open. The token walk uses
[`d3d9_shader_decode.py`](../../tools/d3d9_shader_decode.py) and checks
instruction lengths, relative operands and the Bool blocks against the
complete streams. Python `struct` and `hashlib` check the wrapper,
material and texture records. Ghidra disassembly, LLVM objdump 21.0.0
and PE section reads check the native locators against the executable
identified above.

| Resource | File | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| `0x898A0085` | `data/89/8A/00/85.DAT` | 11324 | `a9dd1cfbf65fa27de81f6fd03ad16f9b2531177c33ef39e6fdc8e22cc870621e` |
| `0x89890052` | `data/89/89/00/52.DAT` | 87652 | `9afe04c1d4d834fc1c7cf5988f5afcdceb8e9a2e09c21f94002b2b7dc6f5d582` |

The Vmdl root at file `0xA0` selects shader set 0 at file `0xE8`.
Its pointers are relative to payload base `0x30`. Each wrapper holds
a 16-byte key, a big-endian length, twelve zero padding bytes and a
token stream. Both END tokens close their declared streams.
The [program consumer](seasonal-model-material-bindings.md#program-and-geometry-consumers)
owns the native wrapper submission route.

| Stage and range | File range | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| `vs_3_0` wrapper | `[0x1590,0x2A14)` | 5252 | `f3436ea3909e53be2956461712bba1f7c66cf71309e8158c099e22afeffe514b` |
| `vs_3_0` stream | `[0x15B0,0x2A14)` | 5220 | `de3a6ceb846ee705220b342f3f6908463e553a0993d58ae60df79ed8b0b6895a` |
| `ps_3_0` wrapper | `[0x2A14,0x2C3C)` | 552 | `fe60e3a152ad3d188de6dfc647d749fbd4569c01af9b29f03c6ba090fdb89d60` |
| `ps_3_0` stream | `[0x2A34,0x2C3C)` | 520 | `9f04eaf6f67f280979eadcae39b9dde9227c1f4350250d3ace87865a96bb5120` |

The VS CTAB header at `0x15BC` has 31 entries. It places
`isSkining` at `b0` and eight lighting Bools at `b8..b15`.
The VS input declarations at `0x1B58..0x1B94` name `v0..v5`
as POSITION0, COLOR0, NORMAL0, TEXCOORD6, TEXCOORD7 and TEXCOORD0.
Under hypothetical `b0=false`, the source operands use exactly the
four supplied semantics for every lighting Bool assignment and have
zero relative operands. The `b0=true` body at `[0x1C3C,0x1E58)`
adds both absent semantics and 12 relative constant operands. The
unchanged stream retains both declarations. A `b0=false`
specialization that drops those declarations gives an exact four-element
input match. Acceptance of the unchanged shader with the four-element
declaration remains unverified.

Constructor `0x00C0FAA0` clears shader `+0x4E` at `0x00C0FAE2`.
With a nonzero `isSkining` handle, the call at `0x00C11010` requests
Bool register 0 from the current byte. The selected draw-time byte
remains unknown.

VS CTAB entry `0x1830` assigns `worldViewProjMatrix` to four Float4
registers at `c8..c11`. The operands at
`0x1F00/0x1F0C/0x1F20/0x1F34` feed clip position `o0`, written at
`0x29C8`. The [matrix producer](vfx-model-material-values.md#matrix-and-system-producers)
conditionally requests these registers at `0x00C10952` from the
supplied matrix multiplied by the current block at `0x013085E0`.

The PS CTAB header at `0x2A40` declares `latitudeParam` at `c171`,
`fogColor` at `c172`, `_sampler_00TexColor` at `c173` and
`_sampler_00` at `s0`. The sampler declaration at `0x2BA4` is 2D
and the only sample uses `s0` at operand `0x2BBC`. Its UVs are
VS output TEXCOORD4.xy, produced from the supplied TEXCOORD0 and
`textureMatrix0` registers `c187/c188/c190` at `0x1F78..0x1F9C`.
The pixel TEXCOORD6.w input comes from the VS fog output at `0x296C`.

Material ordinal 0 at `0x4E8` has one sampler. Its table at `0x65C`
selects dependency ordinal 0 and sampler-name ordinal 0. The dependency
at file `0xFC` names `032sPXrain0001s` with type `xetv`. The kind 7
record at file `0x478` names `_sampler_00`. Under the ordinary
[material and texture join](seasonal-model-material-bindings.md#material-and-texture-joins),
the resolved dependency supplies material sampler ordinal 0.
A successful [sampler reflection lookup](vfx-model-material-values.md#sampler-names-generated-values-and-native-records)
maps the name to stage 0. The selected Vtex root at `0x6C` matches
the dependency name and type. Its payload-relative pointer and length
at root `+0x1C/+0x20` select GTEX file `[0x94,0x15664)`.
The [GTEX header and surface table](gtex-pwib-loader.md#gtex) give
format index 26, flags 0, a 256 by 256 2D texture with depth 1 and nine
bounded DXT5 levels. The table and source bases are `0x18` and
`0x60` relative to the GTEX header. The last level ends at the file
boundary.

The named Vmdl material parameter `latitudeParam` has no serialized
payload. The current value comes from the shared pixel register
producer described below.

#### Selected model register producers

STATIC. With `b0=false`, the vertex program reads Float4 rows
`c0..c6`, `c8..c19`, `c169..c188`, `c190..c199` and
`c201..c203`. Rows c7 and c20 are immediate definitions.
Bools `b8..b15` select the four directional or point/cone
light pairs. The first Bool in a pair takes precedence over
the second. Rows `c191..c194` affect only TEXCOORD7.xy.
The selected pixel program declares TEXCOORD0, TEXCOORD4.xy and
TEXCOORD6.w, and writes color output 0. Its current Float4 inputs
are `c171..c173` and its sole sampler is `s0`.

The [model matrix producers](vfx-model-material-values.md#matrix-and-system-producers)
request the supplied model matrix at c0, its inverse transpose
at c4, the model-view product at c12 and the model-view-projection
product at c8. The c16 request at `0x00C109E2` takes the view
inverse transpose. The selected programs receive these values from
the retained draw state.

MEASURED. ModelBuffer ordinal 0 at file `0x1328` supplies
binary32 bounds min XYZ at +8 and max XYZ at +0x14. VertexDeclaration
ordinal 0 at `0x13F4` supplies the SHORT4 position declaration.
All 101 four-word positions carry W=1.
The SHORT4 branch at `0x00C17792..0x00C177DA` copies the
binary32 constant `1/32767` from `0x010D2CBC` into the
retained upper bound's W. The valid-bound path
`0x00C11045..0x00C11094` forms the scale XYZ as
`(max - min) * 0.5 * max.w`. The corresponding offset path
starting at `0x00C110F5` uses `(max + min) * 0.5`.
Valid shader overrides at shader +0xAC and +0xB0 can replace
these inputs. The consumers upload their XYZ values to
`ModelBBoxScale` at c169 and `ModelBBoxOffSet` at c170.

The material binder at `0x00D860DD..0x00D8610D` copies the
linked RGBA through the `controlColor` storage index at
`0x01308689`. The selected vertex program uses it at c203.
The following material records dispatch to `0x00D8678C`.
They use the signed key at +0 and the signed selector pair at
+4. The call at `0x00D86791` resolves the current graph binding
through `0x00E3A0A0`. The call at `0x00D8679C` takes its
four Float32 values to the resolved hint storage at
`0x00E3A8B0`, using the hint index from `(key >> 4) & 0xFF`
and the retained table at Data::Effect +0x58.

| File | Type/key | Current graph binding | Hint and shader input | Authored degree-zero lanes |
| --- | --- | --- | --- | --- |
| `0x2474` | `0x06/0x00A0` | A0 binding 1, segment file `0x19A8` | `_sampler_00TexColor`, PS c173 | `(1, 1, 1, 1)` |
| `0x247C` | `0x05/0x0060` | A1 binding 3, segment file `0x1BEC` | `ambientColor`, VS c197.xyz | `(0, 0, 0)` |
| `0x2484` | `0x05/0x0070` | A1 binding 4, segment file `0x1C10` | `specularColor`, VS c198.xyz | `(1, 1, 1)` |
| `0x248C` | `0x01/0x0080` | A5 binding 0, segment file `0x1D40` | `shininess`, VS c199.x | `0x429576C9` |
| `0x2494` | `0x03/0x0090` | A1 binding 5, segment file `0x1BFC` | `exLightParam`, VS c196.xyz | `(0.5, 0.5, 0x3DCCCCCD)` |

Each selected binding has one segment starting at zero.
The standard polynomial initializer at `0x00BEC270` copies the
coefficient-zero lanes and the degree-zero branch at `0x00BEC2C0`
leaves them in place. The rows above give the consumed lanes
after successful graph construction and material application.
The [generated sampler color seed](vfx-model-material-values.md#sampler-names-generated-values-and-native-records)
and the VEFF tint writer both supply ones under their own conditions.

For the same material, type `0x0D` at file `0x2434` selects
cell `0x00D867F8` and calls `0x00BE32B0` at `0x00D863ED`.
Type `0x0E` at `0x243C` selects cell `0x00D867FC` and
calls `0x00BD8380` at `0x00D863DC`. Both take the
queried pointer from the material binder's local results.
When the root query at `0x00D8607E` has the selected base
ColorRGBALeaf message-5 result, both pointers are null.
The null branches produce `fogParam=(0,100,1,1)` and
`fogColor=(1,1,1,0)`, respectively. Successful metadata
reads at `0x01308694/0x01308695` select the value storage.
The selected vertex CTAB assigns these values c201 and c202,
and the pixel CTAB assigns fogColor c172. For finite fog
arithmetic, the alpha lane of c202 caps TEXCOORD6.w at zero.

The ordinary latitude producer `0x00BF7530` builds the
value in `0x0136E600` from the draw context. Under a valid
handle acquired at shader +0x54 by `0x00C11274`, the call
at `0x00C10C13` requests that value at PS c171.
With the ambient handle present, `0x00C102B0` requests
`0x0136E610` at VS c195. A separate guard at
`0x00C103ED..0x00C1041F` admits the walk of shared light
entries starting at `0x0136E624` when shader +0xA4 is
nonzero. A type-0 entry terminates the walk, type 1 selects
the first Bool in each pair, types 2 and 3 select the second,
and type 4 skips the entry. The ordinary producer order is
described below.

Reproduce the register surface using the embedded shader
token and CTAB readers above, the graph and hint records in the
identified VEFF, and the cited instructions and file-backed
constants in the identified PE with LLVM objdump 21.0.0 x86-32.
Current matrix and lighting inputs, live handle and cache state,
and delivered rendering remain conditions.

#### Selected model light setup order

STATIC. The DrawResource handler calls `0x00D82750` at
`0x00D66853`. A successful setup reaches the kind-1 part
path through the call to `0x00D87180` at `0x00D66884`.
Setup resolves the light carrier with
`0x00E3A3A0 -> 0x00BCCE90`. When unit flags at +0x98 have
bit `0x10` set or bit `0x20` clear, `0x00BCCE90` returns
the drawable at unit +0xB0. Otherwise it takes the
aggregate drawable lookup through `0x00BB4EA0`.
The getter at `0x00E3A3A0` returns the selected drawable's
light carrier at drawable +0x134.

The same setup resolves element 0 at
`0x00D828AB -> 0x00E3A3E0 -> 0x00BB3A70`. With a valid
element, the call at `0x00D828C0` invokes element slot
+0x10 with arguments (1,0). A nonzero result admits the
element slot +0x6C call at `0x00D828CD`. When that second
result is zero, the model slot +0x10 call at `0x00D828DD`
takes a null light carrier. The other branches call the
same model slot at `0x00D828F5` with the resolved carrier.

With model table `0x010CE074` retained, slot cell
`0x010CE084` is `0x00BE2E00`. It passes the supplied
matrix through model +0x54 slot +0x44 and calls
`0x00BE2D60` with the light carrier and matrix +0x30.
A null light carrier returns without changing the shared
ambient or light entries. A nonnull carrier copies its
first 16 bytes to `0x0136E610`, clears four light
typewords starting at `0x0136E624` and marks their dirty
bytes. A positive count byte at carrier +0x150 admits
packing of records from carrier +0x10. A zero count leaves
all four light typewords empty and keeps the copied ambient.

After setup, the selected per-part draw reaches
`0x00C1E642 -> 0x00C13770 -> 0x00C10F80`.
The ordinary binder branch calls `0x00C10E40` at
`0x00C11223`. Its call to `0x00C102B0` at
`0x00C10E4D` reads the current ambient and typewords
before the reflected vertex-value loop.

The reset at `0x00BB9D89..0x00BB9DCE` sets ambient
to `(1,1,1,1)` and clears the first typeword. The
call at `0x00BBA001` requires a nonnull ScreenItem
and nonzero second-argument low byte in `0x00BB9FD0`.
The retained Calc call at `0x00BAF50B` supplies zero
for that flag. Another white ambient writer at
`0x00F2C2C0` has a reference at `0x00F5307C`.
It supplies a setup value that later producers can change.

Drawable construction invokes `0x00C69CE0` for its
carrier. That helper initializes the count and pointer
fields. The draw collector's admitted `0x00C628F0` branch
can instead seed the carrier ambient to `(0,0,0,1)` at
`0x00C6293E..0x00C62971` before filling current lights.
The branch requires drawable +0x2A8 bit 0 clear and
drawable +0xA0 mask `0x400` set. Drawable +0x2A8 bit 1
then admits the fill from current light sources.
The selected element's slot results and current drawable
light carrier still determine which shared ambient and
typewords reach this draw.

Reproduce with the identified PE and LLVM objdump 21.0.0
x86-32 at the cited caller, writer and reset branches.
Read the model table cell from the file-backed section.

#### Fresh model light carrier

STATIC. The [Qix creator route](#state-5-vfx-activation-and-qix-group-request)
passes its nonnull creator to the child constructor as the
element resolver. `0x00B99E4C` pushes the creator, and it
travels through `0x00B97D30 -> 0x00BC0BA0 -> 0x00BDF2C0`
to factory slot 2 `0x00B95AF0` and group builder
`0x00B9E3C0`. `0x00B9E4C9` pushes it as the fourth argument
of `0x00B9D5E0`, and `0x00B9D550 -> 0x00BC6C00` hand it to
`0x00BB6D20` as the fifth argument.

The constructor reads the element count from the child's
`Data::Leafins` slot +0x24 at `0x00BB701C`, stores its low
byte at S+0x1C3 at `0x00BB7022` and skips the element table
at `0x00BB7028` when the count is zero. With table
`0x010CD7CC`, cell `0x010CD7F0` is `0x00BDE330`. It returns
zero for a null element map at +0x18, else the map's count
byte. `0x00BDEE84` builds that map from the index list at
VINS row +0x10 and the count at row +0x14. A zero count
leaves the map pointer null at `0x00BDED1C..0x00BDED26`.

MEASURED. In the installed VINS `0x898C0011`, single
ordinal 2 starts at file `0x3B8` and its count dword at file
`0x3CC` is zero.

The selected child therefore leaves construction with no
element slot, and the constructor calls no resolver.
`0x00BB3A74..0x00BB3A7A` sends every index at or above the
count byte to the fallback, so element 0 takes it while that
byte is zero.

The writer `0x00BB5CC0` returns false for such an index at
`0x00BB5CCF..0x00BB5CD7`. This covers the single object
binding methods at slots +0x78 (`0x00BB6C30`) and +0x7C
(`0x00BB6BF0`) of table `0x010B892C`, which do not grow the
element table. Slot +0x80 differs. Cell `0x010B89AC` is
`0x00BB6C70`, which calls `0x00BB3DC0` at `0x00BB6C96` when
the count byte is below the index plus one. `0x00BB3DC0`
reallocates the element table at S+0xEC, zeroes the new
entries and stores the index plus one at S+0x1C3. The writer
then accepts the index, so this method can add element 0
after construction. The secondary table `0x010B883C` at
object offset 0x21C reaches the same method from its slot
+0x80 through thunk `0x00B9CDF0`. `0x00BB3DC0` has one
direct call, from `0x00BB6C70`.

Whether any call reaches slot +0x80 on the selected child is
open. The fallback for element 0, and the carrier path that
follows from it, hold after construction only while no such
call has done so.

The fallback at `0x00BB3A8C..0x00BB3A9C` calls slot +0x10 of
the `Data::Leafins` retained at S+0x0C. Cell `0x010CD7DC` is
`0x007143E0`, which returns the context M at +8. It then
reads the object at M+0xBC and returns that object's +0x1C.
Context construction stores the manager at M+0xBC at
`0x00BAD654`. Manager initialization `0x00BABC10` calls
`0x00BB8D30` and stores the result at manager +0x1C at
`0x00BABCCE`. The constructor at `0x00BB8D4A` installs table
`0x010BE754`, whose complete object locator at `0x011960E0`
names `.?AVBaseActor@Qix@Vfx@Engine@CDev@SQEX@@`. Slot +0x10
at VA `0x010BE764` is `0x00BB8A80`, which returns zero.

With element 0 still on the fallback and that construction
object still at manager +0x1C, the query at `0x00D828C0`
goes to the resolved light-carrier call at `0x00D828F5`.
With the per-unit drawable retained, this copies the carrier
at drawable +0x134 through `0x00BE2D60`.

The drawable setter call at `0x00BCE3FF` requires unit flags
+0x98 with mask `0x10000` clear, `0x1000` set and the
registered mask `0x10`, which `0x00BCE3BF` sets after
registration. With drawable table `0x010CE79C`, slot +0x5C
selects `0x00BE5BF0`, which sets drawable +0xA0 mask `0x400`
for the supplied true value. This is the mask the light
collector tests. The unit flags start at `0x802` at
`0x00BCD993`.

One producer of mask `0x1000` is model resolution. When
`0x00E3A610` reports bit 8 of the word at control +0x1C,
`0x00D85B41` calls `0x00E3AB80 -> 0x00BDBD00`. For a
resolved `vmdl` dependency whose slot +0xA8 returns true,
`0x00BDBD71` calls `0x00BCC950`, which sets the mask and
applies the same drawable slot when a drawable is
registered. On `QixModel` table `0x010CE074`, cell
`0x010CE11C` is `0x00BE3290`, which returns bit 0 of byte
+0x7C. `0x00BE2D03` sets that bit from bit 0 of byte +0x99
of the model resource at +0x54. `0x00C17920` sets the latter
when any of the 0x4C-byte records at resource +0x70 has bit
8 of its dword at +0x30.

The slot +0x80 reach, the selected control bit, the selected
model's record flags and the carrier's resulting values
remain open. The carrier's ambient and light list come from
the
[per-node light list](chara-engine-samplers-and-light-inputs.md#per-node-light-list-and-ambient-seed-v),
and the selected drawable's source fields for that routine
are untraced. The constructor `0x00C69CE0` writes no ambient
lane.

Reproduce with the identified PE and read-only Ghidra
disassembly of the cited windows, the table cells and RTTI
descriptor in the file-backed sections, and a direct read of
the identified VINS.

#### DrawResource texture matrix

The selected Vmdl material and VS CTAB supply no `textureMatrix0`
payload. The [predefined material table](vfx-drawresource-and-shaders.md#engine-material-constants)
has that name at ordinal 15, VA `0x01308880`, with size 64.
The admitted count-zero initialization at `0x00C13C20` can seed its
value with identity under the [source and copy conditions](vfx-model-material-values.md#value-area-construction-reset-and-predefined-conditions).
The selected DrawResource also supplies a writer for the same name.

In the selected veff, the kind-1 record at file `0x23B8` selects a
single material element at `0x24A0`. The element's ten parameter
pointers start at file `0x23E0`. The record at `0x2450`
has the signed 16-bit key `0x0050` at +0, an unsigned type
byte 0x0A at +2 and binary32 pivot XY `(0.5, 0.5)` at +0x10.
The native switch reads just the type byte at `0x00D86167`
and cell `0x00D867EC` selects `0x00D86375`. The signed key
load at `0x00D863B6` reads the two bytes at +0.
The key field selects hint index `(key >> 4) & 0xFF = 5` in
`0x00E3A930`. The root's 11-entry hint table starts at file `0x217C`.
Row 5 at `0x221C` names `textureMatrix0` and gives size 64.
The build at `0x00BD4453 -> 0x00BE8070 -> 0x00BE7E90` resolves the
hint name to a material metadata ordinal. `0x00BD3DDB` retains the
resolved table at Data::Effect `+0x58`.

Kind 1 bypasses the kind-8 flipbook callback setup at
`0x00D87241`. In the admitted type-`0x0A` branch without an override
callback, `0x00D863AA` calls `0x00D83990`. That helper resolves
three signed selector pairs through `0x00E3A0A0` and passes their
values with the pivot to `0x00D82A70`.

| Parameter offset | Selector | Selected unit 1 graph | Input to the matrix |
| --- | --- | --- | --- |
| `+0x18` | `(-1, 0)` | B0 binding 0 at graph file `0x15EC`, `RandomPolynomialFloat32X2` | XY translation |
| `+0x1C` | `(4, 0)` | A4 binding 0 at graph file `0x15D4`, `StandardPolynomialFloat32` | Rotation, authored constant zero |
| `+0x20` | `(3, 1)` | A3 binding 1 at graph file `0x15C8`, `StandardPolynomialFloat32X2` | XY scale, four polynomial segments |

STATIC. `0x00E3A0A4/0x00E3A0AD` sign-extend both words of
each selector. The current unit U is reached through the
ControlNode at work+0 and its pointer at +8. A nonnegative
graph index `g` chooses record `g` of U+0x0C's graph A array.
A negative index chooses record `-g-1` of U+0x10's graph B
array. Each record is 24 bytes and its +0x10 supplies the
binding pointer array. The signed binding word indexes that
array. With a valid binding node, the helper returns node+0x30
when byte +0x1F bit 0 is set, else node+0x20. For the first
selector this is the current B0 binding 0 value. The helper
has no local bounds or null fallback for these reads.

Reproduce these fields and the selector branches with the
identified installed VEFF and LLVM objdump 21.0.0 x86-32 at
`0x00D86167`, `0x00D86375..0x00D863C6`, `0x00D83990`
and `0x00E3A0A0..0x00E3A0E3`. Read the switch cell
from the identified PE file-backed section.

`0x00D82A70` starts from identity, applies negative pivot translation,
then conditionally multiplies scale, rotation and sampled translation
on the right, and applies positive pivot translation on the right.
The helpers skip the scale, rotation or sampled translation product
for ordered inputs `(1,1)`, `0` or `(0,0)`, respectively.
After a successful matrix build, the call at `0x00D863C3` supplies
the key and matrix to `0x00E3A930`. Its hint lookup feeds the
64-byte store at `0x00BBB990`. With the selected effect and matching
metadata retained, that store targets the named `textureMatrix0` value.

The native material builder `0x00C13E50` puts predefined metadata
ordinals 0 through 20 in the list at material `+0x40`. The shader
builder walks that list at `0x00C114D0`. With the expected metadata
retained, size-kind 5 asks for the vertex handle by name at
`0x00C1163C`. A successful lookup
stores the value-block byte and matrix flag in the record at
`0x00C117AD..0x00C117BE`. The selected VS CTAB maps the name to four
Float4 registers starting at `c187`. The matrix branch
`0x00C10E70 -> 0x00C1D3E1 -> 0x00B956A0` requests the four current
blocks through the live handle. The selected UV calculation reads
`c187.xy`, `c188.xy` and `c190.xy`.

The authored selectors establish the graph inputs. The selected B0
producer is described below. Callback and shared-store ordering, valid
reflection handles and successful upload remain conditions.

#### Selected B0 random graph

MEASURED. In the identified VEFF, the unit 1 graph B0 at file
`0x15EC` uses module 50, `RandomPolynomialFloat32X2`.
Its single binding at `0x16F4` references a degree-zero,
two-component segment at `0x1D5C` with coefficient words
`0x3E2FF547` and `0x00000000`. DrawResource control 9 at
`0xF60` supplies the generator slot at `0x1130`. The slot's
graph selectors pair A3 binding 0 with B0 binding 0. Its mode
byte at +4 is 2. Its first pointer is relative to payload file
`0x30` and selects the generator parameter at file `0x1224`.
The parameter's first signed dword is 150000.

STATIC. Construction at `0x00BCE060 -> 0x00BDB9D0` sets up the
B0 module and the call at `0x00BDBBA3` selects the mode-2
generator descriptor at VA `0x01305E80` through `0x00BF6BA0`.
During initialization, `0x00BDBC42 -> 0x00BF3A20` dispatches
the generator initializer at `0x00BF4BD0`. Given valid work, it
writes both output lanes as zero, both clocks at work +8 and +0xC
as zero, and the two pairs at +0x10 and +0x20 as `(0.5, 0.5)`.
It sets phase `0x0800` at +0x18 and sets bit 0 at +0x1A.
This initializer uses zero random words.

The graph update at `0x00BCC101 -> 0x00BE4550` can dispatch
module descriptor VA `0x013058B0` +0x20 to `0x00BF3A70`.
Its generator call at `0x00BF3A9A` reaches
`0x00BF4FC0 -> 0x00BF4C80`. The selected graph B evaluator call at
`0x00BE4F42` passes the signed difference of unit tick and
segment start through binary32, divides by the binary64 constant
5000 at VA `0x00FA9598` and rounds the result to binary32
at `0x00BE4F0B`. This is the segment-local time sample.

For an ordered finite sample,
`0x00BF4C80` saves the old value at work +0xC, writes work +8
plus the sample to +0xC, and forms the ratio between the
difference and the parameter period divided by the binary64
constant 5000 at VA `0x00FA9598`, rounding through binary32 at
the stores and conversions. The selected denominator is 30.
Given both clocks zero at the call, the ratio reaches 0.5 at a
sample of 15. The descriptor +8 call
`0x00BF3AC0 -> 0x00BF4C20` adds the segment transition span to
work +8 when that field is nonnegative. B0 has one segment
starting at zero. The loop callback at
`0x00BE5254 -> 0x00BF2EC0 -> 0x00BF4C50` sets work +8 to -1
and work +0xC to the loop-start local sample. The wrapper at
`0x00BF4FC0` clamps negative work +8 to zero before the next
evaluation.

For a ratio of at least 0.5, `0x00BF4CEE` branches to
`0x00BF4DD2`, sets phase `0x0800` and bit 0 at work +0x1A,
and consumes two shared random words at `0x00BF4DF6` followed
by two at `0x00BF4E52`. This includes the Y lane although its
selected polynomial coefficient is zero. For a smaller ratio
whose product with -4096 fits a signed dword, the phase word
subtracts the truncated product. The phase is masked with `0x0FFF` for the branch
and blend. A change in its bit `0x0800` relative to the
stored flag consumes two words at `0x00BF4E52`. A matching
flag uses the retained pairs without drawing words. Both
call sites convert an unsigned word into a binary32 sample
using the binary64 constant at VA `0x010C6268`. On the
short branch the intermediate pair is the old +0x20 minus
+0x10 when entering the high phase and their sum when
entering the low phase. On the long branch the pair is the
two first random samples. For each lane, let `p` be this
pair's entry and `r` the next random sample. The update at
`0x00BF4E85..0x00BF4ECC` forms `a = (r - p) * 0.5` and stores
`p + a` at work +0x20. Work +0x10 receives `a` for the
high phase or `-0.0 - a` for the low phase.

The blend at `0x00BF4EE0..0x00BF4F65` uses the phase and
the cosine helper at `0x009D6280`. It passes the masked
phase multiplied by the binary64 values 0.00048828125 and
3.141592025756836, rounded to binary32. The helper has an
SSE branch at `0x009E6620` and an x87 FCOS branch at
`0x009D62ED` under separate capability and control-word
conditions. The caller rounds the result to binary32.
It forms the cosine times work +0x10 plus work +0x20.
Slot byte +5 is zero, so `0x00BF4F82..0x00BF4F92` subtracts
0.5 from this blend and multiplies it by 2 before storing
the output. Slot bytes +7 and +8 are also zero. The
combine at `0x00BF3410`, specifically
`0x00BF35B8..0x00BF35DD`, adds the current A3 component to
the B0 coefficient multiplied by the corresponding generator
output. The texture parameter reads the current bank through
`0x00E3A0A0`.

Checks use the identified PE with LLVM objdump 21.0.0 x86-32
at the cited call sites, descriptors and generator body, and
payload-relative reads in the identified VEFF. The captured-image
comparison, native FP path and masks, and the shared RNG seed and
interleaving with other producers remain conditions for a frame
replay.

#### Sampler state

The selected material element has a type-`0x07` record at file
`0x2408`. Key `0x4000` selects sampler ordinal 0 through
`0x00E3A280 -> 0x00E3AC80`. The ordinary pixel sampler record uses
that ordinal and stage 0 when the selected reflection lookup succeeds.

The seed helper `0x00BBBA00`, called at `0x00C13B7D`, initializes
24 rows of stride 12 at `0x0136E748`. It writes bias `-1.0` at
`+0`, address codes `0/0` at `+4/+5`, byte `2` at `+6`, filter
gate `1` at `+7`, and filter codes `2/2/2` at `+8/+9/+0xA`.

The selected type-`0x07` branch uses parameter `+0x1E/+0x1F` as
address codes `0/0` and `+0x1D` as row byte `+6` with value 2.
Calls at `0x00D862E1` and `0x00D862F3` write those fields.
Parameter `+0x18` bit 4 is clear. The call at `0x00D86300` therefore
clears the row's filter gate, and the branch skips the filter and bias
writer at `0x00D86325`. The ordinary stage-0 consumer at
`0x00C1D55E..0x00C1D661` reads the current ordinal-0 row. With the
selected writes retained, the gate-clear branch supplies three zero
filter codes and zero local bias.

For this stage, `0x00C1D620 -> 0x00C0F2E0` can suppress the address
request on equality with its two cached codes. With Core table
`0x010B590C` retained, a changed pair goes through slot `+0x60`,
`0x00B9FF60 -> 0x00418300 -> 0x0041CC60`.
Address code 0 maps to value 1 in the PE table at `0x00F59750`.
The lower path requests state parameters 1, 2 and 3 with value 1,
using code 0 for parameter 3.

The filter request at `0x00C1D661` uses Core `+0x78`,
`0x00B9FF90 -> 0x004186E0 -> 0x0041CD00`. That body consults current
filter and bias policy dwords at `0x01329884/0x01329888`. Its
filter3-zero tail at `0x0041CE1B..0x0041CE59` requests zero for
parameters 9, 8 and 7. Both lower paths call `0x004236A0`, where
value equality can suppress backend dispatch. See the
[sampler state cache and backend dispatch](sqwt-icon-control-textures.md#observed-size-dependent-numeric-sampler-requests).
The selected row can be changed by later writers. Live policy,
cache contents, backend state and actual filtering remain unknown.

#### DrawResource fixed state

The selected VEFF kind byte at file `0x23B4` is 1. The record at
`0x23B8` selects one element at `0x24A0`. Element bytes
`+0x28..+0x2B` give blend code 3, cull index 1, depth comparison
index 7 and flags `0x02`. The kind-1 path at `0x00D87358` reaches
the material binder at `0x00D868C3`. Its writes at
`0x00D86083..0x00D860DD` set draw-node `+0x46/+0x45/+0x47`
to 3/1/7, clear depth-write bit 2 of `+0x30` and set bit 0.

The selected Vmdl indexed libraries have one Node and one NodeValue.
The Node at file `0x13D8` selects NodeValue ordinal 0 at `0x1374`
through its signed index at `+0x0A`. The NodeValue has type 0 at
`+0`, byte 1 at `+2`, and signed single/multi selectors 0 and -1
at `+0x52/+0x54`. The model build copies the type to part `+0x8E`
at `0x00C1732C` and sets part `+0x8F` from the nonzero test at
`0x00C1759D..0x00C175A4`. With model table `0x010D2C14` retained,
the type-0 arm at `0x00C170F4..0x00C17118` uses slot `+0x20`
`0x00C19490` to retain single-buffer ordinal 0 at part `+0x80`.
Constructor `0x00C1E580` installs the single-buffer table `0x010D3098`.

After a true binder result and a nonnull model slot `+0x40` return,
`0x00D868E7` calls `0x00C1DE60`. That helper requires part
`+0x8F == 1` and nonnull `+0x80` before dispatching its slot 1.
The single-buffer target `0x00C1E5A0` checks the current buffers
and matching draw node, requires node flag bit 0, and admits positive
current draw-color alpha with mode 3. It calls `0x00C13770` at
`0x00C1E642` with the bound cull index still in place.
`0x00C13792` skips the fixed-state block when `0x00C0EF60` returns 1.

With the fixed-state block admitted and Core table `0x010B590C`
retained, the selected values yield these numeric requests.

| State IDs | Selected request | Consumer and lower setter |
| --- | --- | --- |
| 27 | 1, blend enabled | `0x00C13804 -> 0x00C0EF30 -> 0x00BA0260 -> 0x0041C1F0` |
| 19/207, 20/208 | 5/5 for source alpha, 2/2 for destination factor one | Mode 3 at `0x00C0F05D -> 0x00BA0310 -> 0x0041D050` |
| 171/209 | 1/1, add | `0x00C0F058 -> 0x00BA02B0 -> 0x0041D010` |
| 14, 23 | 0 for depth write, 8 for comparison always | `0x00C137EA -> 0x00BA03C0 -> 0x0041C2B0` and `0x00C137D4 -> 0x00BA0390 -> 0x0041D100`, through the engine setters |
| 7 | Node flag bit 6, forced to 0 by global `0x0136E868` mask `0x40` | `0x00C1379F..0x00C137C5 -> 0x00BA03E0 -> 0x0041C270`, through the engine setter |
| 22 | 2, clockwise-face culling | `0x00C13822 -> 0x00C0F220 -> 0x00BA0360 -> 0x0041D0E0` |

The normal factor and operation requests require blend setter object
`+0xB8 != 1` and cached mode byte `+0xA0 != 3` at
`0x00C0EFD0..0x00C0F017`. The `+0xB8 == 1` branch instead
requests 2/2 for source factor one, 1/1 for destination factor zero
and the same add operation. These factor and operation setters send
color and alpha values separately. The active separate-alpha setting
remains unknown.

The constructor at `0x00C13B60` seeds draw-node flags `0x53` with
the identified PE mask values at `0x01308680/0x01308684`. It zeros
`+0x34/+0x38/+0x3C`. With those inputs retained through the selected
bind, depth bit 6 is set and alpha-test bit 5 is clear. The alpha-test
enable, comparison and reference requests are then 15=0, 25=7 and
24=1. The reference addition at `0x00C1385B` uses the constant at
`0x010A8A18` before the lower conversion at `0x0041CF50`. The bias
requests from `0x00C1383C` give 175=0 and 195=0 through `0x0041CC00`.

Replay the file records using the same Qix and indexed model methods
above, and the native locators with the same LLVM and PE table reads.
The engine caches can suppress unchanged requests. The lower
[render-state cache and device dispatch](pram-packed-render-state.md#state-manager-dispatch)
also suppresses equal numeric values before the backend call. Current
flags, reference, biases, override state, cache contents and actual
device calls remain unobserved.

### Deferred VFX resource binding and clearing

The RaptureVfx primary table `0x0106236C` and generic VfxBaseObject
primary table `0x010A824C` share the two pointer setters described above.
The generic table's slot-3/slot-6 cells are `0x010A8258/0x010A8264`.
Their paired `+4` interface tables, `0x010622B4/0x010A8194`, share two
further write routes:

| Interface slot | Rapture cell | Generic cell | Target |
| --- | --- | --- | --- |
| 22 | `0x0106230C` | `0x010A81EC` | `0x00AB4DC0` |
| 23 | `0x01062310` | `0x010A81F0` | `0x00AB52C0` |

Slot 22 supplies a conditional binding route separate from initializer
slot 9. The [deferred block resource-binding contract](bgchip-instance-resource-setup.md#block-phases-and-resource-binding)
owns the common phases and state-4 dispatch. The selected VFX enumeration
uses the five-row group above. Its alias getters expose two resources:
slot 24 `0x00AB4E50` reports that count; slot 25
`0x00AB4E60` selects the same two aliases through slots 42/43, and slot 26
`0x00AB4E90` supplies their type words as described above.

The state-4 helper `0x0064B060` obtains the base-object interface from
bind object `+0x20`. When base-object slot 27 is false, its call at
`0x0064B0C2` supplies that bind object and a false notification argument
to slot 22. VFX slot 27, `0x00AB4EB0`, requires both retained pointers
nonnull, so an initially unbound VFX takes the binding branch.

On the constructed `BaseObjectResourceBindInfo` table `0x00FBFA9C`,
slot 3 is count getter `0x005CDCC0`, slot 5 is `0x00648C00` and slot 7
is `0x00B73290`, which returns true. Slot 5 returns the selected entry's
`+0x28` resource pointer. The VFX binder consumes this interface:

| Locator | Checked binding behavior |
| --- | --- |
| `0x00AB4DC2..0x00AB4DD9` | Takes the first argument as the bind interface and returns false when its slot-3 count is zero. |
| `0x00AB4DDC..0x00AB4DFC` | Tests complete VFX slot 2, the `+0x4C` getter. A null value admits replacement directly; a nonnull value requires bind slot 7 true. The concrete bind table above satisfies that second guard. |
| `0x00AB4DFE..0x00AB4E11` | Calls bind slot 5 with index zero and passes returned EAX to complete VFX slot 3, storing it at `+0x4C`. |
| `0x00AB4E13..0x00AB4E26` | Calls bind slot 5 with index one and passes returned EAX to complete VFX slot 6, storing it at `+0x50`. |

This connects acquired bind-entry pointers to the VFX fields, conditional on
the selected object entering the block's collection and reaching this stage.
It does not require initializer context `+4` to be nonnull. The binder does
not itself reject null slot-5 results. As in the generic binding contract,
the block's completion byte does not establish successful VFX setup or rendering.

Slot 23 instead supplies zero as each setter argument:

| Locator | Checked behavior |
| --- | --- |
| `0x00AB52D4..0x00AB52F4` | Reads interface `+0x48`, complete VFX `+0x4C`, and conditionally appends that value to caller-supplied vector storage. A false resize result at `0x00AB52E6` skips the append. |
| `0x00AB52F8..0x00AB5305` | Both append branches join here. Adjusts interface `this` by minus four, then calls complete-object slot 3 with literal zero, clearing `+0x4C` through `0x00AB4F20`. |
| `0x00AB5307..0x00AB5310` | Calls complete-object slot 6 with literal zero, clearing `+0x50` through `0x00AB4F70`. |

This operation clears bindings; it does not supply nonnull rain resources.
Its actual invocation for the selected Weather object remains unjoined.

The bounded writer search checked the original PE cells and retained entry
bodies in these four tables, plus constructors `0x008D4EF0/0x00AB4FA0`
and destructor bodies `0x008D4F50/0x00AB4CE0`, then followed the existing
block-binding caller and its concrete bind interface. A byte scan of
executable PE sections found no `E8 rel32` call candidate to either setter.
Literal setter-address occurrences were the four primary-table cells above.
These checks did not enumerate arbitrary virtual callers, writes through
untyped aliases or bulk copies, or observe the selected rain object's bind
entries and pointer values.

### State-5 VFX activation and Qix group request

Block state 4 calls the binder at `0x0064D544` for entries with
`+0x18` clear. An empty list skips binding. Unless a budget exit
precedes it, the check at `0x0064D5BF` tests the entry flags through
`0x00642AA0` before writing block state 5 at `0x0064D5C8`. An
empty list passes that flag check. In state 5, `0x0064D5E0` builds a parent
translation matrix from Weather interface slot 91, `0x00A8BD40`, and
walks the direct instance array at block `+0x20` with the low 24 bits of
`+0x24` as its count. At `0x0064D6A9` it calls `0x007FF6D0` with the
complete block and that matrix.

With complete instance `+0x50` bit 0 clear, a kind-`0x0F` base and
the fresh false slot-52 result, `0x007FF776` calls base slot 18.
`0x008D4FA0 -> 0x00AB5010` applies the resource and property checks
above. The placement helper sets instance `+0x50` bit 0 at
`0x007FF7E8` without checking the base setup result. If the state-5
loop finishes, `0x0064D764` sets block state 6. These completion fields
can be set even if the VFX setup failed.

When the property backend is empty and both VFX pointers are available,
`0x00AA4170 -> 0x00AA47A0` supplies the two resources to the property
setup. It requires a nonnull manipulator at `0x00AA4817` and a
successful slot-1 setup at `0x00AA484A`. At `0x00AA4860` it reads
instance slot 37, `0x00A99DA0`, which returns interface `+0x2A`
bit 1. The fresh caller supplies zero as the third argument of
`0x00AA47A0`, so the path keeps that byte at `0x00AA4867`.
The alternate nonnull third argument can force 1 at `0x00AA4885`.
The selected byte becomes the low byte of the first argument to
LayEffectManipulator slot 4, `0x00A87510`, at `0x00AA48AC`. With the selected set bit retained and a nonnull
creator, `0x00A87546` calls Qix EffectCreator `0x00B99E40` and
`0x00A8754D` stores its result at the manipulator's interface
`+0x0C`. A zero bit skips creation. The checked fresh route uses
the placement and authored flags without an authored VFX timeline
clip prerequisite.
See the [VFX property contract](ambient-garlean-fleet.md#conditional-vfx-property-and-backend-production).

The instance initializer passes the address of serialized Instance
`+0x10` through slot 16 at `0x007FE935`. Slot 17, `0x00A99D10`,
follows that field's pointer when `0x00AA47F3` calls it. The pointer
cell at file `0x63A0` selects LYB `0x83F0`, file `0x8A00`.
`0x00AA489B` reads the target's `+4` dword as the Qix key. File
`0x8A04` supplies `0x00460000`.

With the first bound `sniv` resource retained at creator `+0x10`,
`0x00B99E52` takes the leaf-instance branch. `0x00B97D30..0x00B97D3C`
requires a nonnull receiver at that resource's `+0x54` before calling
`0x00BC0BA0`. The key masked by `0x000F0000`
equals `0x00060000`. The selected call at `0x00BC0C74` passes
the full key and creation argument zero to group lookup `0x00BC0560`.
The lookup requires resource byte `+0x64` bit 7 clear and bit 1 set,
plus `+0x66` bit 0 set. At `0x00BC05BD` it searches the nonnull
`+0xC8` container. A miss skips on-demand population. A returned group
node with `+4` bit 0 set can reach the owner-derived EffectFactory
slot 2 at `0x00BDF31C` via `0x00BDF2C0`. The constructed factory's
mode-2 route supplies the group effect on success.
See [Qix effect runtime](vfx-effect-runtime.md#spawn-routes).

For replay, disassemble the cited VA windows from the identified PE32
with Apple LLVM `llvm-objdump` 21.0.0. Read the jump-table and vtable
cells as little-endian dwords from their file-backed PE sections. Read
the selected folder, instance and Qix key at the absolute DAT file
offsets above.

### Selected VINS group and effect child

The two [rain dependency rows](#authored-drawenv-and-rain-definitions)
select these installed files. The [selected VEFF](#selected-rain-camera-placement)
is the end of the authored chain.

| Resource | Installed DAT | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| VINS `0x898C0011` | `data/89/8C/00/11.DAT` | 1,632 | `580745b2418f669b91455a25042f8a57358b0c5d4bafafbbdc427c30bf3dab8b` |
| LEAF `0x898B0002` | `data/89/8B/00/02.DAT` | 825 | `0931f617fc22650f27848fe048e29cf2cc2ace9cc6fcba39d227a967fa600f3c` |

The [Qix container reader](../../tools/vfx_qix_resource.py) locates the
roots and mode-2 relocation cells in these bare SEDB files. The payload
base is file `0x30` in each file. The following table uses absolute
file offsets and little-endian keys. Both named links match the complete
16-byte identifiers, including padding.

| Record | Selected fields |
| --- | --- |
| VINS v8 root `1ipGk6vleafinst` at `0x288` | Root `+0x38/+0x3C` select four singles at `0x318`, stride `0x50`. Root `+0x40/+0x44` select two groups at `0x5F0`, stride `0x34`. |
| VINS group ordinal 0 at `0x5F0` | Key `0x00460000` at `0x614`. Pointer at `0x61C` selects the child-key array at `0x658`. Count at `0x620` is one. Its sole key is `0x00440002`. |
| VINS single ordinal 2 at `0x3B8` | Key `0x00440002` at `0x3DC`. Identifier `2Dn7c7cam_rain` at `0x3E4`, LEAF tag `0x6C656166` at `0x3F4`, LEAF key `0x00400000` at `0x404`. |
| LEAF v8 root `2Dn7c7cam_rain` at `0x1F0` | Root `+0x38/+0x3C` select one row at `0x278`, stride `0x54`. Its key `0x00400000` is at `0x29C`. Identifier `2UXnSGrain0001s` at `0x2A4` and VEFF tag `0x76656666` at `0x2B4` identify the VEFF v`0x1D` root at file `0xCE0`. |

The LEAF bulk walk `0x00BC9ED0` uses the row identifier and VEFF
tag through `0x00BC8C30` at `0x00BC9EF6`. With a resolved VEFF
backend and nonnull parent at its `+0x84`, `0x00BC9BB0` can build
the LEAF value for insertion into the LEAF backend's `+0xA0` cache at
`0x00BC9D2A`. VINS single builder `0x00BBFB10` requires key class
`0x00040000` under mask `0x000F0000`. It uses the LEAF identifier
and tag through `0x00BBEE50` at `0x00BBFBCA`, then queries the
LEAF key with creation argument zero at `0x00BBFBF0` through
`0x00BC9DA0`. A nonnull LEAF value admits single construction for
insertion into VINS `+0xC4` at `0x00BBFCF9`.

Both nonnull insertion paths require their respective backend
`+0x64` bit 7 clear and bit 1 set, and `+0x66` bit 0 set. Each
requires a nonnull construction result and zero at global
`0x0136B604`, checked at `0x00BC9CAE` for the LEAF value and
`0x00BBFC7A` for the VINS single.

Both typed name lookups use cache-only mode 1 of `0x00BBD220`.
The dependency walk `0x00BC9340` enumerates the row identifiers.
Only an empty named entry `+0x14` at `0x00BBC3ED` takes the fill
at `0x00BBC404..0x00BBC40F`. The fill queries slot 3 of the interface
at backend `+0x40` and stores a nonnull result in that entry.
With the constructed resource interface retained, `0x00B932B0`
calls slot 4 on the reference receiver and forwards a returned
node's `+0x54` at `0x00B932F8`. On the nonnull supplied-context
Rapture branch,
the VINS and LEAF factories store manager slot-3 returns in setup
context `+4` at `0x007CA036/0x007CA0C6`. The constructed manager
uses `0x008C7CE0` to return the RaptureBaseReferenceResource at
manager `+0x18`. The store at `0x00B93CD6` retains the supplied
receiver at node `+0x74`. The reference receiver table `0x00FE937C`
selects slot 4 `0x007CA8E0`, which checks the retained node vector
by tag and identifier before the graph fallbacks.

On VINS table `0x010C2794`, slots 26 and 27 select
`0x00BC1910/0x00BC1880`. After backing refresh and cache setup at
`0x00BBF910`, both call the single walk `0x00BBFF00` before the
group walk `0x00BC0630`. That walk requires version 8 or later and a nonnull
group array. Its builder `0x00BBFF40` checks the group key class and
VINS `+0x66` bit 0. For the selected positive child count, it first
looks up each single with creation argument zero at `0x00BC0010`.
Nonnull child results admit group construction using the first
child's context. After a nonnull group return, `0x00BC00CA`
requires global `0x0136B60C` to be zero. The child-array allocation
path at `0x00BDF4C8..0x00BDF512` uses that status to report a null
array.

The second lookup at `0x00BC014B..0x00BC0158` also uses creation
argument zero. It passes the result directly to the capacity-checked
append `0x00BDF220` without retesting for null. The caller ignores
the append result before the insertion at `0x00BC0171`, which uses
the full key and group pointer in the VINS `+0xC8` cache searched
at `0x00BC05BD`. Separate named notification paths can attempt
creation with argument one at `0x00BC1533` for a VINS single,
`0x00BC097A` for an affected group and `0x00BCA7CE` for a LEAF value.

With the [constructed EffectFactory](ambient-garlean-fleet.md#constructed-resources-parent-context-and-effect-factory)
retained, mode 2 reaches group builder `0x00B9E3C0`. The child
path at `0x00B9E497..0x00B9E4A2` dereferences the retained child
pointer and requires a true slot-2 readiness result. Slot 5 at
`0x00B9E4C3` then gets the VEFF-derived Data::Effect through the
VINS single's saved LEAF parent. VINS slot 5 `0x00BDF8A0` forwards to LEAF slot 5
`0x0061FEE0`, which reads the pointer retained at parent `+0x3C`.
The current Data::Effect `+0x38` byte at `0x00B9E4C5`
selects the nonzero route to `0x00B9D5E0` or the zero route to
`0x00B9C4B0`. The append at `0x00B9E4E7` requires a nonnull
child product. An allocated group can have zero children.

Replay the native VAs and PE table cells with the same LLVM method as
the group request above. The authored group key and dependency matches
establish the selected inputs to these guarded routes. Actual dependency
retention and cache fill before the spawn lookup remain unobserved.

### Weather layout translation source

STATIC. Let W be the complete MapLayoutWeather resource and M=W+4 its
constructed interface, table `0x0103CEC4` installed at `0x0083C9B6`.
The constructor chain reaches `0x00A8D770`, whose `0x00A8D7FB`
clears complete `W+0x80`, equivalently `M+0x7C`. This initial null
pointer is not a translation value or a fallback used by slot 91.

The application slot-12 loader `0x0064F430` uses that same interface
as its receiver. In its relocated definition walk, `0x0064F492..0x0064F49D`
class-tests each node against `[0x012F594C]`, whose string at
`0x010A2714` names `MiscObjects/LaySettings/LaySettingsObject`.
On success `0x0064F4A9` stores the node directly at `M+0x7C`.
This is the application Weather writer, separate from the generic
LayoutManager writer at `0x00A8E326`. The
[relocation and definition walk](bgchip-model-binding.md#lyb-relocation-and-attachment)
precede the pointer publication.

MEASURED. The selected DAT contains one matching settings node,
`wtr_rain`, at LYB `0x3A40`, file `0x4050`, with declared size `0x70`.
Its class descriptor at LYB `0x42E4`, file `0x48F4`, has ID `0x0FF9`
and the exact path above. Root definition-list index 2 at file `0x3CC4`
selects that node. Node-type row LYB `0x3B8` selects extent `0x884`,
which declares this one node. The three words at node `+0x40/+0x44/+0x48`
are each `0x00000000`. The node block SHA-256 is
`eb61f13e9a94ec14d2e39e4fd5aad872a82cb9a819f0c0b82070f786063a6499`.
The full DAT identity and payload-base recipe are in
[Inputs and method](#inputs-and-method).

STATIC. After successful [block creation](layout-block-activation.md#selection-and-deferred-creation),
`0x0064BF0B` stores the complete manager W at complete block `+0x80`.
State 5 loads that pointer at `0x0064D61B`, selects M=W+4 at
`0x0064D621` and calls its slot 91 at `0x0064D631`. Cell
`0x0103D030` selects `0x00A8BD40`. That getter reads `M+0x7C`,
copies the retained node's `+0x40/+0x44/+0x48` and supplies fourth lane 1 from
`0x00F54F70`. It does not test that node pointer for null.

INFERRED from this owner-preserving load and the selected unchanged
serialized lanes: the current selected rain layout supplies
`w=(0,0,0,1)` to the state-5 placement matrix. Admission requires the
selected relocated node, the same current block owner and the retained
slot identities. It does not substitute a position when settings are
missing or prove current residency, activation or visible rain. Other
settings replacement and runtime mutation remain outside this invariant.
LLVM disassembly and direct file-backed PE instruction, interface-cell
and string reads checked the native join. Typed LYB declarations and
little-endian reads checked the selected installed node and coordinates.

### State-5 matrix offer to the selected child

STATIC: state 5 supplies a concrete placement matrix C_setup, separate
from the camera matrix C above. At `0x0064D631`, Weather interface slot
91 supplies w. Its constructed method `0x00A8BD40` reads XYZ from
`u32(Weather+0x7C)+0x40/+0x44/+0x48` and supplies W=1.
`0x0064D633..0x0064D67B` builds C_setup with identity first three
blocks and final block `(w.x,w.y,w.z,1)`. The call at `0x0064D6A9`
passes that matrix to `0x007FF6D0`, whose kind-`0x0F` setup call at
`0x007FF776` forwards the same pointer. Actual w remains current state.

The [property construction](ambient-garlean-fleet.md#conditional-vfx-property-and-backend-production)
selects P table `0x00FF2E84`. The complete-instance property setter
`0x00A99EB0`, cell `0x00FF28DC`, calls nonnull P slot 2 with the
instance interface R, complete+4. Cell `0x00FF2E8C` selects
`0x00800830`, which forwards to P+4 slot 1. Its constructed table
`0x010A899C` selects `0x00ABA630`, storing R at P+8. P slot 4,
cell `0x00FF2E94`, uses `0x008006E0` and P+4 slot 3,
cell `0x010A89A8`, `0x008D5570`, to return that retained R.
The property and instance must retain these tables and ownership fields.

After a successful manipulator setup, `0x00AA4854` supplies P to E
slot 27, cell `0x010A1B28`, `0x008004C0`, retaining it at E+`0x20`.
After effect creation, `0x00A875D6` calls that P's slot 39 with C_setup,
before the activation call at `0x00A875FD`. Property cell `0x00FF2F20`
selects `0x00AA4240`. Its `0x0062E420` call copies XYZ from each
of C_setup's four blocks into P+`0x0C..0x38`. This is a packed-field
copy, not a decomposition or a replacement of the matrix pointer used below.
The forwarding branch additionally requires nonnull P+`0x3C`.

At `0x00AA42AC..0x00AA42BA`, P slot 4 supplies R, then R slot 31
supplies matrix N. The constructed Rapture instance table `0x00FF279C`
and engine table `0x010A4024` both select `0x00A9B0A0` in slot 31.
That method obtains scale s, angle a and position p through R offsets
`+0x70/+0x64/+0x58`. It forms the XYZ scale diagonal with final
block `(0,0,0,1)`, passes a to `0x00652200`, and builds translation
T(p). The calls at `0x00A9B1D9/0x00A9B1E0` produce
N=H(H(T(p),Rot(a)),diag(s.x,s.y,s.z,1)), using H defined below.
Rot denotes the native angle
helper, including its numeric behavior.

The current signed indices at R+`0x24/+0x26/+0x28` control these
three vector getters. `0x008003D0` tests each for nonnegative values.
Those branches use the current manager's indexed values. Negative indices
select the serialized-instance or member-record fallbacks through
`0x00A9ACC0/0x00A9AE30/0x00A9AFB0`. Construction initializes the
three indices to -1 at `0x00A9B530..0x00A9B538`, but later writers
can replace them. The selected installed instance at file `0x6390` has
p=`(0,0,0)` at `0x63B0`. Its angle and scale pointer cells at
`0x63BC/0x63C0` select file `0x4320/0x4720`, giving a=`(0,0,0)`
and s=`(1,1,1)`. These supply the serialized fallback, not every current N.

`0x00AA42CB` calls `0x0061D050` with C_setup as its left operand,
N as its right operand and separate output storage. Define its result as O=H(C_setup,N), where
H(A,B)[j] is `((A[1]*B[j].y + A[0]*B[j].x) + A[2]*B[j].z)
+ A[3]*B[j].w`, with packed binary32 operations in that order. H names
the actual helper operands. It is distinct from the canonical M(L,R) in
the [MatrixRoot product contract](vfx-root-matrix-mode-zero.md), whose
`0x0042EDB0` wrapper takes L on the stack and R in ECX and accumulates
coefficients in X,Y,Z,W order.
The call at `0x00AA42E2` passes O through P slot 38, `0x00AA4040`,
to E slot 12, `0x00A87C50`. It copies the full matrix through
`0x0061F0F0` and calls the retained effect J slot 22.

The constructed group J cell `0x010B8CE4` selects `0x00B9E6E0`.
Its `-0xC4` receiver adjustment reaches `0x00B9DB40 -> 0x00BC7660`.
The latter requires current G+8 bit 0 and nonzero WORD count G+`0x0C`,
then calls slot 22 on each current nonnull child in G+`0x18`.
Group construction writes G+8=1 at `0x00BC8578`. Thus activation is not
needed to set that initial guard bit. Its current value, child membership
and each child's own guards still control actual delivery.

For the selected single-child tables, slot 22 reaches `0x00BB53B0`.
Current S+`0x1C` bit 0 admits key -1 lookup and MatrixLeaf callback type 0.
At `0x00BA2A31`, O is copied to payload+`0x90`. Recalculation
`0x00BA26F1/0x00BA26F8` forms M(D,M(L,O)), where L and D are the
current payload+`0x50/+0xD0` matrices. The copy at `0x00BA2701`
replaces B at payload+`0x10`. Neither the offered O nor B is forced to
identity by the selected serialized vectors.

INFERRED: under the retained setup, ownership, group and child guards, this
is a concrete post-create offer and conditional MatrixLeaf overwrite before
activation. Its conservative provider formula is B=M(D,M(L,H(C_setup,N))).
Current Weather w, vector indices/manager values, numeric angle helpers,
retained L/D, intervening callbacks and actual delivery remain inputs.
Activation, reset or later setters can change the result again. This does not
establish B at the first update, draw or live frame. The new native joins use
LLVM x86-32 and Ghidra instruction comparisons against direct pinned-PE
section reads, plus the selected layout DAT fields above.

### Activation and placement-completion matrix offer

STATIC: the [group activation route](vfx-effect-runtime.md#group-child-admission-to-context-updates)
has distinct Play and restart branches. With nonnull E+`0x0C`, false J
slot 42 and E+`0x1C != 3`, `0x00A87696` tests J slot 11. Its
`0x00BC7470` predicate requires every current nonnull child's slot 13
true. Both single-child tables use `0x00BB3650`, reading S+`0x18`
bit 7. A false result selects J slot 3 at `0x00A876B2`, reaching the
current-child Play fanout `0x00BC7270`. The child method
`0x00BB42D0` requires S+`0x1C` bit 0, false slot 13 and S+`0x18`
bits 26 and 3 clear. Its unit helper `0x00BCC550` returns directly.
It sets bit 3 in both flag dwords, then can call each current S+`0xB8`
list receiver's slot 5 at `0x00BB432E`. This body does not itself repeat
leaf initialization. Those current receivers remain separate callback inputs.

A true J slot-11 result instead calls J slot 5 at `0x00A876A4`.
The constructed group cell `0x010B8CA0` selects `0x00B9E590`, whose
receiver adjustment reaches `0x00BC72F0`. With G+8 bit 0 set, it
clears G+8 bit 20, zeros WORD G+`0x0E` and calls slot 7 on each
current nonnull child. Both selected single-child tables reach
`0x00BB3600`. With current S+`0x1C` bit 0 set, it calls primary
`+0x140`, `0x00BB4150`, with zero.
The latter calls `0x00BB3EF0`, whose leaf-initialization walk at
`0x00BB3F8A` can replace B with newly initialized output. Play and
restart therefore do not have one unconditional retained-matrix result.

The placement helper makes a later offer in the same call.
After base setup and activation return, `0x007FF7DB..0x007FF7E6`
again calls the instance R's slot 64 with the original C_setup pointer.
Only afterwards does `0x007FF7E8` set the complete instance's setup bit.
Constructed instance cell `0x00FF289C` selects `0x00A9AA60`.
Its nonnull R+`0x14` branch calls P slot 21 at `0x00A9AA8C`, with
C_setup and R. Property cell `0x00FF2ED8` selects `0x007FF020`,
which calls `0x00AA43C0` at `0x007FF02F` before its bounds helper.

`0x00AA43C0` copies C_setup's packed XYZ fields, then requires
nonnull P+`0x3C` for propagation. Calls `0x00AA442C/0x00AA443A`
obtain the current owner R and its current slot-31 matrix N_after.
`0x00AA444B` recomputes O_after through `0x0061D050`, and
`0x00AA4462` forwards it through P slot 38 to the current effect.
For H(A,B) naming that helper's ECX basis A and stack coefficient B,
H(A,B)[j] is `((A[1]*B[j].y + A[0]*B[j].x) + A[2]*B[j].z)
+ A[3]*B[j].w`, retaining packed binary32 order.
The same group, child and MatrixLeaf type-0 guards still apply.
Under them, O_after=H(C_setup,N_after) replaces payload+`0x90` and
the provider copy at `0x00BA2701` yields B_after=M(D_after,M(L_after,O_after)).
M is the [canonical MatrixLeaf product](vfx-root-matrix-mode-zero.md#conditional-equation-and-simd-boundary).
L_after and D_after denote the current payload+`0x50/+0xD0` contents,
including any initialization caused by the preceding restart branch.
The wrapper subsequently calls bounds helper `0x007FE380` at
`0x007FF037`. Its [static bounds operation](#bounds-continuation-after-placement)
is distinct from the live MatrixLeaf provider.

The [first-update route](vfx-effect-runtime.md#per-frame-update) has a
concrete selected state-query owner. CDevEffect state getter
`0x00B9D430` visits its current `+0x224..+0x228` callback vector before
`0x00BB6320`. The base getter visits S's `+0xDC..+0xE0` vector.
The group's registered G+4 receiver reaches `0x00BC7190`, then group
primary `+0xE4`, `0x00B9E220`. Its current `+0xCC..+0xD0` vector
can reach the registered E+4 receiver's `0x00A87A30`. That method's
nonnull property branch calls P slots 42 and 40. Selected cells
`0x00FF2F2C/0x00FF2F24` choose `0x00800920/0x0061FF10`, which
read P+`0x44/+0x40`. These selected getters do not write B. Additional
current vector entries, and the group's base vector at `+0x24..+0x28`,
are qualified independently of the two registered receiver identities.

The type-4 control dispatch checks descriptor `+0x78` at
`0x00BCD73C` before its Calc call. Retained MatrixLeaf descriptor
`0x01300C58` has zero at `+0x78/+0x88/+0x8C`. This excludes that
record's own ordinary Calc, event and post-Calc query callbacks on those
slots. It does not exclude writes through aliases or calls to initialization
and the separate `+0xA8` value callback.

INFERRED: a consumer can model the activation branch and then recompute
the guarded placement-completion offer from current N_after, L_after and
D_after. It must not retain only the pre-activation snapshot or substitute
identity. This finding does not establish the current optional hook at
`0x01365780`, arbitrary populated tag/callback vectors, later owner lifetime,
reset, matrix setter delivery or B at a live draw. The
[zero-angle result](#zero-angle-instance-matrix-helper) has its own input
and numerical conditions. The native
joins use LLVM x86-32 decoding, Ghidra instruction comparisons and direct
reads of the pinned PE sections and table cells.

### Bounds continuation after placement

STATIC: the call at `0x007FF037` uses the complete layout property
Q=P-`0x4C` as the receiver of `0x007FE380`. Its direct stores target
Q+`0xC0..0xDC` and Q+`0xE0/+0xE4`, separate from MatrixLeaf work.
The current P slot 4 supplies R. R slot 9, cell `0x00FF27C0`,
selects `0x008D5410`, returning the retained block interface at R+`0x48`.
The block must be nonnull. After subtracting 4, `0x007FE421/0x007FE427`
reads its AABB at full+`0x84` and requires AABB+`0x12` bit 0 clear.

The [block constructor](layout-block-activation.md#selection-and-deferred-creation)
retains that AABB. `0x006427EC..0x006427F2` copies folder+`0x62`
bit 0 into AABB+`0x12`. The selected folder's byte at file `0x8CA2`
is zero. With these constructed pointers and that flag retained, the
selected folder therefore admits this bounds branch. R slot 19 must
also supply a base object whose primary slot 2 returns a nonnull resource.
`0x007FE473 -> 0x00B97D90` additionally requires its +`0x54` backend.

P slot 30, `0x00AA3F90`, supplies the resource key. For the selected
`0x00460000`, `0x00BC0E34..0x00BC0E71` selects group lookup
`0x00BC0560` with creation argument zero, then `0x00BDF330`.
That data-group walk requires its +4 bit 0 and calls each data child's
slot 23 until one succeeds. The retained Leafins cell `0x010CD828`
selects `0x00BDEB40`, which obtains the static parameter list through
the [existing merge path](#effective-matrixleaf-parameters-and-initialization).
For signed key -1, `0x00BDEC58` calls `0x00BDA270`.

`0x00BDA270` invokes descriptor+`0xA8` with work argument zero and
operation 5. MatrixLeaf cell `0x01300D00` selects `0x00BA2A00`.
Its operation-5 table cell `0x00BA2B3C` selects `0x00BA2AB4`, which
constructs a matrix from the supplied parameter record and writes the
caller's output at `0x00BA2B17`. This is a static bounds matrix, not
the live payload+`0x10` getter and not a live O, D or B setter.

After a successful bounds query, `0x007FE48C` calls `0x007FB960`.
It obtains the current R slot-31 matrix and the current property through
R slot 46, cell `0x00FF2854`, `0x00C4BAE0`. Nonnull P slot 6,
cell `0x00FF2E9C`, selects `0x00800CB0`. That method expands the
twelve packed fields at P+`0x0C` through `0x0062E7A0`, adding W
lanes 0,0,0,1 into caller-owned matrix storage. It does not fetch B.
The continuation transforms bounds in temporary storage and copies the
result to Q+`0xC0/+0xD0` at `0x007FE4F6/0x007FE501`.

INFERRED: the resolved MatrixLeaf operation in this continuation is a
static parameter query. It supplies no additional live B overwrite.
Current resource/provider identities, successful lookup and bounds query
remain required. This is not a no-alias or lifetime invariant through
other callbacks, subsequent block work, the first update or a draw.

### Zero-angle instance matrix helper

STATIC: for the selected serialized fallback with negative current vector
indices, angle XYZ at file `0x4320` consists of positive zeros. At
`0x00652229..0x0065223F`, the native `0x00652200` helper masks off
the input W lane before calling `0x0063FC70`. The latter's lazy
initialization installs packed integer masks 3,1,2 at
`0x0133EFA0/0x0133EF90/0x0133EF80`, gated by bits 0,1,2 of
`0x0133EFB0`. The following result assumes those masks retain their
initialized values and the pinned constant vectors retain their values.

For this positive-zero input, the checked packed arithmetic produces
cosine `(1,1,1,1)` and sine zero in all four SSE rounding modes.
The matrix stored at `0x00652290/0x006522A8/0x006522B5/0x006522BA`
has numerical blocks `(1,0,0,0)`, `(0,1,0,0)`, `(0,0,1,0)` and
`(0,0,0,1)`. All zero lanes have positive sign under round-to-nearest,
round-up and round-toward-zero. Under round-down, zero-based linear
lanes 1,3,6,8,11 instead have negative-zero bits. The sine lanes also
have negative-zero bits under round-down.

This is an exact zero-input arithmetic result, checked against both
decoders and the pinned constants. It does not establish the caller's
current MXCSR or mutable mask state. Nonnegative current indices can
select other angles. The result does not replace H or M with a different
product order, simplify exceptional inputs, or fix current Weather w,
L, D or B at a draw.


### State-5 block completion boundary

STATIC: on completion of the direct-instance loop, `0x0064D731` calls
`0x0064B9D0` with the complete block. It walks the current tree whose
head is at block+`0x1F8`. Each non-sentinel node supplies its +`0x60`
bucket to `0x00649D30` at `0x0064BA25`, with mode zero. The bucket's
first complete instance supplies its property through interface+`0xBC`.
Its property predicate at virtual+`0x14` gates further calls.
The admitted path at `0x00649D87` obtains a separate object through
`0x006406B0`, including a property virtual+`0xC4` call, then uses its
+`0x34` receiver. Selected VFX membership and the concrete property for
this tree path remain unjoined. It cannot be treated as a VFX no-op.

The following block-interface slot-1 call at `0x0064D751` is concrete.
Cell `0x00FBFB98` selects `0x00644360`. Its receiver is block+4,
and it walks the direct-instance pointers at full+`0x20`, using a saved
low-24-bit count from full+`0x24`. Each call uses instance slot 3.
For retained R table `0x00FF279C`, cell `0x00FF27A8` selects
`0x007FB850`. Nonnull R slot 47 supplies P, then P slot 20 selects
`0x007FEFE0` through cell `0x00FF2ED4`.

Its `0x00AA40D0` call forwards to P+4 slot 4. The constructed
cell `0x010A89AC` selects `0x00ABA640`, which returns directly.
`0x007FF000` then calls the retained-owner getter P slot 4.
`0x007FF005` writes P+`0x9C`=1 and `0x007FF00C` repeats the
[static bounds continuation](#bounds-continuation-after-placement).
The separate R slot-58 branch returns R+`0x18` through `0x00410780`.
If nonnull, `0x007FB89E` calls that receiver's virtual+`0xFC`.
Construction clears R+`0x18`, but this is not a claim of current null.

The [root update](vfx-effect-runtime.md#per-frame-update) also has a
separate loop callback gate. In `0x00BCE890`, the admitted loop walk
checks control descriptor+`0x80` at `0x00BCE98F` before calling
`0x00BDB640` at `0x00BCE99C`. MatrixLeaf descriptor `0x01300C58`
has zero at +`0x80/+0x84`, cells `0x01300CD8/0x01300CDC`.
Its own loop callback therefore cannot supply a B overwrite there.
This does not close the earlier block-tree path, a populated auxiliary
receiver, other current update callbacks, child generation or retirement.


### Owned block release and selected effect stop

STATIC, from LLVM objdump 21.0.0 x86-32 disassembly and PE section
reads of the identified executable. The
[Weather cleanup](../net/weather-transition-runtime.md#queue-retirement-and-weather-cleanup)
supplies the retained block's interface to the current factory at
`0x0064BE6D`. Its construction at `0x00643800` installs the outer
interface table `0x00FBF8CC`. Cell `0x00FBF904 -> 0x00641860`
performs release bookkeeping and forwards the block to the wrapped
factory interface's `+0x38`. For its constructed table `0x00FBF9EC`,
cell `0x00FBFA24 -> 0x00641490` calls the block interface's slot 0
with deletion flag 1.

For the retained block table `0x00FBFB94`, slot 0 selects
`0x006574E0 -> 0x00658ED0 -> 0x00650250`. The destructor calls
`0x00A94610` at `0x006503DC`, which calls `0x00A944C0` at
`0x00A94645`. The latter checks complete block `+0x64` bit 0
before transferring its direct-instance array to temporary storage
through `0x00AAD280`. After the intervening listeners, the
walk at `0x00A94595..0x00A945A4` reloads each retained entry
and calls its current instance interface `+0x12C`.

For the selected interface I with table `0x00FF279C`, cell
`0x00FF28C8 -> 0x00A9B450` decrements the 16-bit count at
I+`0x40`. Only a zero result reaches callbacks and the reloaded
I slot `+8` call at `0x00A9B48C`. Its selected cell
`0x00FF27A4 -> 0x007FB840 -> 0x00A9B7F0` obtains the
current property P through I+`0xBC`. A nonnull P is called
through `+0x68`, cell `0x00FF2EEC -> 0x00AA4080`. That
method calls listeners and reloads P's current `+0x8C` cell.
Selected `0x00FF2F10 -> 0x00AA41A0` destroys the nonnull backend
interface at P+`0x3C`.

The selected LayEffectManipulator interface's slot 0 is
`0x010A1ABC -> 0x00A87F60 -> 0x00A87F80 -> 0x00A87B00`.
Let E be its complete object and J the group interface currently
at E+`0x10`. With J nonnull, `0x00A87B4E` calls J+`0x88`
with listener E+8. Selected `0x010B8D14 -> 0x00B9E2B0` removes
the matching pointer. The destructor reloads E+`0x10` at
`0x00A87B50` and calls the reloaded nonnull J's `+8` with zero
at `0x00A87B5E`. Selected cell `0x010B8C94 -> 0x00B9E5C0`
adjusts J by -`0xC4` and reaches `0x00B9D9C0 -> 0x00BC71B0`
on complete group G. The destructor then clears E+`0x10`.

`0x00BC71B0` sets G+`0x08` bit `0x40000`, and for each nonnull
child S in the current array at G+`0x18` with count WORD[G+`0x0C`],
it writes 1 to S+`0x1E4`. The visited slots and children stay in
place. A nonzero field makes both ordinary draw
(`0x00BF755D..0x00BF7563`) and the traversal at `0x00BB4A80`
(`0x00BB4A89..0x00BB4A90`) return before their normal work.
The latter would send control pass type `0x12` through
`0x00BB4ADA -> 0x00BCDBB0 -> 0x00BCD650`.

This path requires the selected block, backend and group to survive
the preceding callbacks, with their expected tables and memberships.
Queue erasure alone does not establish the stop. Immediate or eventual
Qix allocation retirement and visible retail behavior remain open.

Reproduce by following the named cells in file-backed PE sections and
decoding the listed sites, including `0x00A944C0..0x00A945AC`,
`0x00A9B450..0x00A9B48E`, `0x00AA4080..0x00AA40AE`,
`0x00AA41A0..0x00AA41B8`, `0x00A87B19..0x00A87B67`
and `0x00BC71B0..0x00BC71E1`.

### State-5 bucket registration family

STATIC: the completion call `0x0064D731 -> 0x0064B9D0` visits the
complete block's current tree at +`0x1F4`, whose head is at +`0x1F8`.
Each node's +`0x60` bucket reaches `0x00649D30` at `0x0064BA25`.
The checked appender `0x0064DA20` looks up its caller-supplied name
through `0x00654480`. A miss allocates a bucket, initializes its vector
pointers through `0x00656940` and inserts it into receiver+`0x1F4` at
`0x0064DAEA`. Node construction retains the bucket at node+`0x60`.
For an existing bucket, `0x00649C90` returns a matching instance's index.
Otherwise `0x0064DC07` appends the complete instance through
`0x0079EE80`. Index zero can be the first successful append.

The checked direct setup callers are `0x008D4013/0x008D4022` in
`0x008D3FD0`, and `0x00628CB3` in the
[display wrapper](bgchip-instance-resource-setup.md#display-factory-and-background-actor).
The former is BGParts base slot 18, cell `0x010613C4`. It requires
the instance admission bit and `0x007FF500` before its bucket branch.
Its nonnull block result selects block full-object storage. Both setup
bodies obtain the bucket name through `0x007FBBA0`.

At `0x007FBBAD..0x007FBBB5`, that helper returns null for base kind 1
and for every base kind other than 2. On the kind-2 path it expects a
kind-2 property at complete instance+`0x18`, which is R+`0x14`, then
requires a nonnull, nonempty name returned by property virtual+`0xB4`.
This property is separate from the optional R+`0x18` auxiliary pointer.

The selected VFX base table `0x010622B4` has kind method
`0x005F0660`, returning `0x0F`, and slot-18 cell `0x010622FC`
selects `0x008D4FA0`. That setup body does not call the appender.
The display wrapper's explicit null-name test at `0x00628CA6/0x00628CA8`
also skips its appender call for this kind. Thus the checked ordinary
setup routes do not enroll the selected rain instance in this bucket.
This does not establish that the block tree is empty.

For a retained BGParts property table `0x00FF2534`, the predicate in
`0x00649D30` uses cell `0x00FF2548`, `0x00A97C00`. It tests the
display pointer returned by property+`0xC0`. Property+`0xC4` returns
that same P+`0x0C` pointer through `0x00CB1C80`. The admitted update
can write the separate display object's +`0x30` index and +`0x68` bit 0
at `0x00649FCA..0x00649FDE`, and call the current renderer helpers.
These stores do not identify the selected MatrixLeaf payload.

The separate auxiliary creator is R slot 56, cell `0x00FF287C`,
`0x00A99F30`. It obtains a product through global factory `0x01365788`
slot 5 and stores it at R+`0x18` at `0x00A99F4A`. Slot 57,
`0x00A99F60`, releases and clears that field. The descriptor setup call
at `0x007FEA5F` is inside the base-kind-`0x12` arm, skipped by kind
`0x0F`. Construction clears R+`0x18`. Current null still requires its
retention, since the later completion branch can call a nonnull auxiliary.

INFERRED: this closes the selected instance's ordinary bucket-admission
branch. It is not a whole-process no-write proof. Other current bucket
members, indirect admissions, replaced tables, auxiliary writers and
callbacks through aliases remain independently qualified before retaining B
through the first update or a draw.


### Fresh auxiliary and first-update callback boundary

STATIC: R+`0x18` is the optional UnitInfo interface, separate from the
property P at R+`0x14`. The [UnitInfo factory](bgchip-model-binding.md#unittree-child-creation-and-admission-source)
uses `0x00641630 -> 0x00641160 -> 0x007FBE70` and installs table
`0x00FF298C`. The observed nonnull store is R slot 56,
`0x00A99F4A`. R slot 57 clears the field at `0x00A99F85` after
its release calls. Fresh instance construction clears complete+`0x1C`,
equivalently R+`0x18`.

Descriptor setup calls slot 56 at `0x007FEA5F` only on its
base-kind-`0x12` branch. The selected kind `0x0F` skips that arm.
The state-5 method `0x007FF6D0` also separates its kind-`0x12` child
walk from the selected VFX setup. Neither that method's kind-`0x0F`
body nor `0x008D4FA0` directly calls the UnitInfo creator. With the
fresh null field retained through these checked calls, both optional
UnitInfo continuations below are absent. This is a fresh construction
condition, not an assertion of current null after other writers.

After P's placement offer returns, `0x00A9AA98..0x00A9AA9C` tests
the slot-58 result. A nonnull result permits UnitInfo virtual+`0xF8`
at `0x00A9AAD8`. Cell `0x00FF2A84` selects `0x00A9E390`.
It stores packed placement fields in the UnitInfo, composes its matrix,
then calls current child instance slot 64 at `0x00A9E433` and nested
UnitInfo virtual+`0xF8` at `0x00A9E463`. The low-24-bit counts
at UnitInfo+`0x64/+0x50` control those separate walks. Thus a nonnull
auxiliary can forward matrix offers after the parent's P call.

The completion call at `0x007FB89E` instead uses UnitInfo virtual
+`0xFC`, cell `0x00FF2A88`, `0x00A9E480`. The same two counts
gate child instance slot 3 at `0x00A9E4AD` and nested UnitInfo
virtual+`0xFC` at `0x00A9E4E0`. Current membership still matters.

The first-update callback containers have explicit construction and
append paths. These do not prove that no other entries are retained.

| Container | Construction | Observed append path |
| --- | --- | --- |
| S+`0x224/+0x228/+0x22C` | `0x00B9D5B0..0x00B9D5BC` clears all three | Interface S+`0x21C` method `0x00B9D6D0` deduplicates and calls `0x00B9CB00` |
| S+`0xDC/+0xE0/+0xE4` | `0x00BB6DF4` and following stores clear all three | `0x00BB7310` deduplicates and appends through `0x00BB89D0`; group child admission supplies G+4 |
| G+`0xCC/+0xD0/+0xD4` | `0x00B9E391..0x00B9E39D` clears all three | `0x00A8757C` registers E+4 through J slot 33, `0x00B9E510 -> 0x00B9CB00` |
| G+`0x24/+0x28/+0x2C` | `0x00BC8510` clears the three base-vector fields | Current extra entries remain separately qualified |
| S+`0xB8` tag head | `0x00BB6DE2/0x00BB6DEE` clear the head and initialize its tail link | `0x00BB3A30` forwards a tag to queue Add, `0x00BAFBE0`, whose `0x00BAFC54/0x00BAFC56` stores link it through the current tail |

The [state-query chain](#activation-and-placement-completion-matrix-offer)
reads the vectors in their established order and can stop at the first
nonzero state result. The registered E+4 receiver reads current P state
and time through P slots 40 and 42. P slot 41, cell `0x00FF2F28`,
`0x00800910`, writes P+`0x40`. Slot 43, cell `0x00FF2F30`,
`0x00800380`, writes P+`0x44`. Those current values can therefore
differ from construction defaults without directly writing MatrixLeaf B.

INFERRED: a retained fresh null UnitInfo removes these two same-call
fanouts. Carrying B into a first update still requires the current listener
and tag membership, P state/time, owner lifetime and matrix aliases to
remain qualified. The constructor values and registered G/E identities
do not establish that complete current set or B at a live draw.


### Fresh state and Make tag recipient

STATIC: the selected property constructor `0x007FDDB0` calls base
`0x00AA45E0` with receiver P-4. Stores at `0x00AA4672/0x00AA4675`
clear backend P+`0x3C` and state P+`0x40`, respectively.
`0x00AA4678` initializes time P+`0x44` from the binary32 value 2.0
at `0x00F62F64`. The derived constructor obtains the current
MapLayoutActor through `0x00623C60`. If its `+0x1F0` equals 3 at
`0x007FDE93`, `0x007FDE9F` replaces P+`0x44` with zero.
Both branches retain state zero. A later admission result does not identify
which constructor branch ran.

The matrix-copy calls in `0x00AA4240/0x00AA43C0` use
`0x0062E420` to write packed XYZ fields in [P+`0x0C`, P+`0x3C`).
They do not reach those state/time fields. The backend store at
`0x00AA486D` also uses P-4 and writes P+`0x3C`, not state P+`0x40`.
The [state/time setters](#fresh-auxiliary-and-first-update-callback-boundary)
remain independent writers.

Common single construction at `0x00BB6FA6` initializes S+`0x1E0`
to zero. The checked derived bodies `0x00BC6C00/0x00B9D550` do
not directly replace it. The registered E+4 query `0x00A87A30` reads
P+`0x44`, multiplies it by the binary64 constant 300000.0 at
`0x00F67020`, converts it through `0x009D6600` and writes the
caller's time output at `0x00A87A55`. It separately returns P+`0x40`.
With these fresh values retained and P nonnull, this receiver returns state
zero and writes time 600000 or zero. Its null-P branch returns and writes
zero. These are this receiver's results, not a claim about other listeners.

Selected modern-child creation calls `0x00B9D5E0` at
`0x00B9E4D1` with a null first argument. The factory obtains context
M through the node's slot 4 and calls `0x00BAC8B0` at `0x00B9D627`.
That getter returns the existing root effect K at M+`0x20`. The factory
passes K to `0x00B9D550 -> 0x00BC6C00 -> 0x00BB6D20`.
Common construction retains it at S+`0xC0`. With K nonnull,
`0x00BB7252..0x00BB726E` inserts the new child's tag S+`0x54`
into K's queue interface K+`0xB4`. The tag's payload S was stored
at S+`0x58` by `0x00BB6FD9`.

This registration targets the existing root, not the new child's own queue
S+`0xB4`. The latter's head S+`0xB8` was cleared at `0x00BB6DE2`.
Queue Add `0x00BAFBE0` links the tag through the recipient's current
tail at `0x00BAFC54/0x00BAFC56`. This queue is also distinct from
the [context category lists](vfx-effect-runtime.md#group-child-admission-to-context-updates).
It does not prove that other calls leave the child's own tag head empty.

Group child admission `0x00BC7EC0` at `0x00B9E4E7` registers G+4
through child slot 0, `0x00BB7310`, into S+`0xDC..+0xE0`.
The nonzero Make result path registers E+4 at `0x00A8757C` through
J slot 33, cell `0x010B8D10`, `0x00B9E510`, into G+`0xCC..+0xD0`.
This follows the optional global creation hook at `0x00A8755D`.
These registrations do not themselves append to S+`0x224..+0x228`
or to the child's own tag queue. Current extra entries and the hook's
possible effects remain independently qualified.

INFERRED: if the first query at `0x00BC6E97` returns zero and fresh
S+`0x1E0` is still zero, equality at `0x00BC6E9B/0x00BC6EA1`
skips the state-change block and resumes the ordinary update at
`0x00BC6EFD`. In that case there is no state-1 primary+`0x114` call
at `0x00BC6EF5`, nor state-2
primary+`0xA4` call at `0x00BC6EC0` and its following life/reset calls.
This permits omission of those transition calls under that equality guard.
It does not permit omission of the state query or prove that later update
work retains B. The current creation hook, extra listeners, own-tag
membership, explicit setters and matrix aliases remain separate inputs.
These joins use LLVM x86-32 decoding, Ghidra instruction comparisons and
direct reads of the pinned PE sections, constants and table cells.


### Creation hook storage and ordinary own-tag boundary

STATIC: creation hook cell `0x01365780` lies in the zero-filled virtual
tail of PE section `.data`. That section has RVA `0x00E65000`, virtual
size `0x00117940` and raw size `0x000BF000`. The cell's section offset
is `0x00100780`, beyond its file backing. Its fresh loaded value is zero.
This does not observe its value during a running Make call.

An unaligned search of the pinned executable for the cell's little-endian
VA finds one occurrence, at file `0x00687554`, in the operand of
`0x00A87552`. Independent LLVM x86-32 decoding and the existing Ghidra
xref set both identify only that direct read. No encoded direct writer or
exact address-taking reference is present in this census. Adjacent stubs
`0x00F2B3A5/0x00F2B3B5` write the separate DWORD cells
`0x0136577C/0x01365784`, leaving the hook untouched.

After successful creation, `0x00A87552/0x00A87558` loads and tests
the hook. A retained zero takes `0x00A8755A -> 0x00A87562`, skipping
only the call at `0x00A8755D`. The nonnull arm passes the created J.
E+4 registration still follows at `0x00A8757C`. This permits omission
of the hook callback under the retained-zero guard. The direct-reference
result does not exclude computed aliases, bulk writes spanning the cell,
writes from another module or external modification.

The own-tag wrappers `0x00BB3A30/0x00BB3A50` forward argument
child+`0x54` to receiver+`0xB4` queue slots 0 and 1. Neither wrapper
address occurs as an absolute DWORD in the pinned file. A raw relative
E8/E9 call/jump scan over the executable `.text` and `MSSMIXER`
sections finds no direct caller to either entry. Existing Ghidra xrefs are
also empty. This does not exclude computed dispatch to these wrappers or
other virtual paths to the queue. The ordinary Play body reads current
S+`0xB8` at `0x00BB431C` and calls each current tag receiver's slot 5
at `0x00BB432E`. It contains no direct own-tag append.

The constructor handoff `0x00BB7219 -> 0x00BCE770` has a
[selected initial-generation contract](#selected-initial-unit-generation).
Its synthetic root schedule and local callbacks remain separate from
Make's insertion into K and from a complete current own-tag census.

To reproduce, read the PE section table, search the complete input for the
encoded cell and wrapper addresses, compare the hook xrefs with LLVM
x86-32 decoding, and check raw relative branch candidates to the wrappers.
The hook guard, adjacent stubs, tag wrappers, constructor queue insertion,
Play and initial generation ranges were decoded from the original mapped
PE bytes. Ghidra instruction comparisons cover the existing analyzed
ranges. These static checks do not observe runtime execution or exclude
all indirect writers before the first update or draw.


### Selected initial unit generation

STATIC: the [synthetic leaf-control root](#selected-child-matrix-provider)
R at S+`0x14` retains a copied child schedule. It is distinct from the raw
VEFF unit-0 node. Require the successful versioned source effect, current
slot-7 source identity, matching descriptors, normal helper returns and
nonoverlapping fresh allocations. A cached result requires its own retained
identity check. Fresh construction uses
`0x00BD7A50 -> 0x00BDDE10 -> 0x00BD3010 -> 0x00BD2F00`.
The cache-miss call at `0x00BD2F8E` reaches
`0x00BD1C20 -> 0x00BD13B0`.

`0x00BD1406/0x00BD1416` obtain the source DataEffect's first UnitData
and Instance wrappers through the `+0x20/+0x24` getters.
`0x00BD1635` copies the `0x38`-byte unit header, then
`0x00BD1653/0x00BD1655` replace its control list and count with the
synthetic leaf controls. `0x00BD1660..0x00BD1675` copies the child
instance indices. `0x00BD1685..0x00BD16A5` copies each schedule row's
tick DWORD and child-index WORD. These stores do not copy its padding WORD,
which `0x00BCE770` does not read. The synthetic root can therefore retain
MatrixLeaf and the authored unit-0 child schedule together.

MEASURED: the [authenticated VEFF](#selected-rain-camera-placement)
has four unit records beginning at file `0x1484` and four instance records
beginning at `0x1DDC`. The instance unit indices are 0, 2, 1 and 3.
Unit 0's child list is `[1,2,3]`. Its schedule selects these records:

| Schedule row file | Start tick | Child-list index | Instance / unit | Unit byte `+0x35` |
| --- | --- | --- | --- | --- |
| `0x158C` | 0 | 0 | Instance 1 at `0x1E24`, unit 2 at `0x14F4` | `0x03` at `0x1529` |
| `0x1594` | 0 | 1 | Instance 2 at `0x1E6C`, unit 1 at `0x14BC` | `0x02` at `0x14F1` |
| `0x159C` | 0 | 2 | Instance 3 at `0x1EB4`, unit 3 at `0x152C` | `0x03` at `0x1561` |

Successful root construction writes R+`0x8C` time zero at `0x00BCE503`.
`0x00BCDAEC..0x00BCDAFA` initializes its signed R+`0xA6` index
to zero for a positive schedule count, otherwise -1. The copied count is 3.
Require those values to survive the intervening leaf initialization before
`0x00BB7219`. `0x00BCE770` checks the signed index, current count,
current time against the row tick and the selected unit's `+0x35` bit 0.
With retained fresh time/index zero, units 2 and 3 pass. Unit 1, the emitted
particle, fails that flag gate and is not allocated by this scheduled call.

`0x00BCE843` calls `0x00BCDDA0` with S, parent R, the resolved child
Instance, current time minus row tick, and zero. Literal 1 from
`0x00BB7217` suppresses the later S flag-mask-`0x1000` stores.
The index advances at `0x00BCE867` and becomes -1 at `0x00BCE878`
on exhaustion. Allocation/control error global `0x01368578` can stop the
walk. Both admitted units have no child schedules of their own.

For the nonnull parent, `0x00BCE0EE` skips a control whose raw link's
signed word `+0x16` is positive. The selected unit-2/3 links, at files
`0x12EC..0x1404`, have zero there. `0x00BCE11E -> 0x00BDC690`
therefore admits each nonnull descriptor `+0x68` constructor. The wrapper
exposes the ControlNode at `0x0136B68C` during its call at
`0x00BDC734` and clears that global at `0x00BDC736`.

| Selected controls | Constructor | Bounded result |
| --- | --- | --- |
| Unit 2 CameraBind 0 | `0x00D7DF20` | Initializes its own zero XYZ, W=1 output |
| Units 2/3 Angle 1/15, Scale 2/16, unit 3 Position 14 | `0x00BA5500`, `0x00BA5DF0`, `0x00BA4C10` | Initialize their own coordinate outputs |
| Units 2/3 MatrixRoot 3/13 | `0x00BA6820 -> 0x00BA7A80` | Sets own work flags. Selected parameter bytes at files `0x2390/0x2580` are zero, excluding the helper's mode-5 call |
| Unit 2 GenerateTimeArea 10 | `0x00D6B500` | Zeros own accumulator/count. It makes no child-create call |
| Unit 3 Color 12 | `0x00BA6460` | Returns true without a write |
| Unit 3 RainFilter 11 | `0x00D76A90` | Initializes an owned buffer, then calls the cull-disable helper |

RainFilter's `0x00D76BB4 -> 0x00E3AC00 -> 0x00BDB620`
reaches `0x00BCC9A0`. It sets U+`0x98` mask `0x1000`, but its
drawable dispatch requires current bit 4 or 5. The fresh unit seed
`0x0802` at `0x00BCD993` and pre-construction mask `0x0180` at
`0x00BCE0B7` leave both clear. Under that fresh guard, the initial call
has no drawable dispatch. Later concrete drawable table `0x010CE79C`
cells `0x010CE7F8/0x010CE7FC` select `0x00BE5BF0/0x00BE5C20`.
Those cull setters change Q+`0xA0` flags without calling the effect owner.

The parent admission at `0x00BCE491` targets R's `+0x48` unit queue.
The process admissions at `0x00BCE4A1/0x00BCE4AF` use
`0x00BB65A0`, S+`0x100+12*p` and U+`0x18+4*p`. These are separate
from S's own-tag queue at `+0xB4/+0xB8`. The checked local constructors
and named admissions contain no direct own-tag append or MatrixLeaf setter.
They do not establish the absence of writes through other current aliases.

The [drawable registration finding](#selected-drawable-registration-and-matrix-copy)
bounds the following renderer/spatial admission separately. The
[real update route](vfx-effect-runtime.md#per-frame-update) still requires
its supplied delta, current listeners/tags and control-stage admission.
Initial unit generation does not establish the emitted particle's sample age
or B at the first visible frame.

Reproduction uses the typed [VEFF reader](../../tools/vfx_effect_body.py),
payload-relative unit/instance fields and direct pinned-PE descriptor reads.
LLVM x86-32 decoding and Ghidra instruction comparisons checked 38 bounded
windows against the original PE, with 2561 matching instructions and eight
selected control descriptors. These are static replay results, not runtime
observations or a complete census of indirect writers.

### Selected RainFilter unit repeat

MEASURED. In the authenticated `0x898D0054` VEFF, unit 3 at file
`0x152C` has duration 300000 at +0x28, repeat start zero at +0x2C,
period 300000 at +0x30 and repeat count byte 0xFF at +0x34. Its
instance 3 at file `0x1EB4` has byte 0x03 at +0x0F.

STATIC. For an admitted unit U with those retained wrappers,
`0x00BCE900` tests instance +0x0F bit 1 before the repeat path.
At `0x00BCE928` it compares U+0x8C with start plus period.
At or beyond that boundary, `0x00BCE935..0x00BCE94E` requires
`u8(U+0xAD) + 1 + (elapsed - start - period) / period < 255`
under valid nonnegative signed arithmetic and a positive period.
The count-0xFF arm at `0x00BCE950..0x00BCE968` calls
`0x00BB35D0(S,1)` on the retained owner S and requires its
+0x28 bit 0 clear. This arm bypasses the finite-count increment
at `0x00BCE96C`.

The admitted wrap at `0x00BCE972..0x00BCE9B1` stores the
signed remainder plus start back to U+0x8C, with any current
loop callbacks handled before that store. The RainFilter descriptor
`0x013130B8` has zero at +0x80 and +0x84. Its control does not
receive that loop callback. For the selected zero start and
300000 period, the resulting age is below 300000 when the
duration comparison at `0x00BCEA09` runs. The one-second duration
then permits the retained unit to continue through the wrap.

The checked branch requires current membership, valid timing inputs,
stable bindings and the clear owner bit. The weather resource being
queued establishes none of those native runtime conditions by itself.
Reproduce with the VEFF identities and offsets above, the two
descriptor cells in the original PE and LLVM objdump 21.0.0 at
`0x00BCE890..0x00BCEA96` and `0x00BB35D0..0x00BB35E0`.

### Selected drawable registration and matrix copy

STATIC: the [initial-generation contract](#selected-initial-unit-generation)
provides two initial drawable candidates, unit 2 and unit 3. Each has
UnitData+`0x35` bit 1 set. Each still requires successful allocation at
`0x00BCE217` and current S+`0x18` bit 9 at `0x00BCE299` before
`0x00BCE3BA -> 0x00C27A10`. This is conditional registration, not
an observed running-client pair or a draw callback.

There is a separate UnitNode draw queue at S+`0x160`, with head S+`0x164`.
Construction clears that head at `0x00BB6E25`. Cell `0x010BCF98`
selects Add `0x00BB7970`, which appends U+`0x38` at `0x00BCE1F7`,
before drawable allocation. This is distinct from S's single-effect own-tag
queue at `+0xB4/+0xB8` and the unit's control-draw queue at `+0x80`.

The selected Instance+`0x0E` bytes at files `0x1E32/0x1EC2` are zero.
`0x00BCE001..0x00BCE009` copies them to U+`0xAA`. The queue walk
`0x00BCE1B6..0x00BCE1DD` compares current tag+`0x72` with that byte.
For a U+`0x38` tag, those fields are U+`0xAA`, and tag+`0x78` is
U+`0xB0`, its retained drawable Q. With an initially empty queue,
successful unit-2 construction and no extra members or intervening order
changes, unit 3's equal-zero walk retains unit 2 as its predecessor.
`0x00BCE2E6 -> 0x00C578A0` then links Q3+`0xA8` to Q2 and
Q2+`0xAC` to Q3. These are concrete drawable siblings, not MatrixLeaf
aliases. Their initially zero sibling fields come from `0x00C57A60`.
Other current members require their own retained drawable identities.

Before registration, `0x00BCE36C` calls S primary+`0x68`. The selected
modern cell `0x010B8994` reaches `0x00BB3770` through `0x00B9CD70`.
It searches root R for key -1, then `0x00BDA240` supplies descriptor type 4
to `0x00BDA0F0`. MatrixLeaf cell `0x01300D00` selects `0x00BA2A00`.
Type 4 uses switch cell `0x00BA2B38`, target `0x00BA2A9F`, which
returns payload+`0x10` through the caller's descriptor+4. This arm writes
no MatrixLeaf payload and does not select its type-0/type-2 matrix setters.
The matching root record, retained descriptor and normal-return guards remain.

`0x00BCE36E..0x00BCE39F` copies that matrix's last row to Q+`0x90`.
This is a copy, not a B alias. Q's own matrix at `+0x30` comes from
`0x0042FCF0/0x00545670`. With intact constants it is identity.
The lazy default bounds from `0x00BE6030`, copied at
`0x00BE5D17..0x00BE5D81`, are `(-1,-1,-1,1)/(1,1,1,1)` at
Q+`0x70/+0x80`. Their retained static storage remains qualified.
The copied Q+`0x90` row precedes the later
[placement-completion matrix offer](#activation-and-placement-completion-matrix-offer).
It does not replace that later B contract or establish final world bounds.

For current DrawManager M, `0x00C27A4C` reads Q's signed low-seven-bit
category through `0x00C2DBF0`. An index at least the category count becomes
zero at `0x00C27A6A`. The following unsigned bounds check still requires a
valid index and nonempty vector. `0x00C27A93 -> 0x00C38D80` appends Q
to category+`0x1C` before spatial admission. This renderer vector is separate
from the UnitNode queue and the single-effect own-tag queue above.

M+`0x950CC` supplies byte `0x0136EB11` at `0x00C27AF3`.
`0x00C27B20 -> 0x00C38BB0` selects `0x00C6F660 -> 0x00C8C860`
when that byte is nonzero. Zero selects the ordinary `0x00C6E170` route
after the bounds test. The checked spatial bodies consume Q+`0x30`,
`+0x70/+0x80`, `+0x90`, flags and drawable siblings, plus their own
container storage. They do not follow Q+`0x2F0` to the unit/effect owner.
Invalid spatial bounds can return after the earlier category append.

The remaining manager/category values have exact source reads. Let
V=`u32(0x01367F44)`. At `0x00BCE2AD/0x00BCE2B0`, `u32(V+0x6C)`
supplies its `+0x13C` receiver. Its virtual+`0x18` result at
`0x00BCE2BB` is M. Both selected Instance+8 bytes are `0xFF`.
`0x00BD192C..0x00BD1942` obtains T=`u32(u32(V+0x6C)+0xC4)` and
calls `0x00BD4F40` with signed -1. That input selects
`u32(T)+u32(T+4)*0x20`, retained at N+`0x18`. The entry's byte+1
initially supplies Q's category at `0x00BCE28A`. Its signed byte+0 can
instead select a current category or the name fallback through
`0x00BCE2EB..0x00BCE32B`. Current V, receiver table, T base/count,
default-entry bytes and M category population remain unobserved values.

INFERRED: with successful retained objects, typed nonoverlapping containers
and normal allocation/diagnostic behavior, this local registration chain
adds no MatrixLeaf setter or single-effect own-tag callback. Balanced
reference operations also require Q's owner at U+`0xB0` to remain retained.
This is not a census of indirect writers. The
[real update route](vfx-effect-runtime.md#per-frame-update), current
listeners/tags, later setters and aliases remain separate before a draw.
Neither registration nor its copied row establishes B at the first visible
frame or supplies an authored retained-leaf stand-in.

Reproduction uses the authenticated VEFF rows, original PE sections and
little-endian table reads at the cited VAs. LLVM x86-32 decoding checked
49 bounded windows, including 3209 Ghidra instruction/PE comparisons, six
table cells and three float constants. Standalone LLVM LOCK prefixes were
combined for Ghidra comparison. The unanalyzed MatrixLeaf type-4 arm was
decoded from original bytes without adding instructions to Ghidra. These
static checks do not observe runtime execution or callback delivery.


### Selected DrawResource dispatch

The [Qix context update](vfx-effect-runtime.md#group-child-admission-to-context-updates)
can reach the selected child's graph and unit update independently of the
renderer. The continuing CDevEffect table `0x010B892C` dispatches
`0x00BC6690` through offset `+0xE8`. It reads the process-1 head at S+`0x110`.
The child path requires U+`0x98` bit 1 at `0x00BC66BC..0x00BC66C1`. After
update, bit 2 clear permits removal from process 1 at `0x00BC67C4`. A
nonnull U+`4` value saved before the update at `0x00BC66C7/66D5` and
reloaded at `0x00BC67A8` permits insertion in process 3 at `0x00BC67D4`. Process 3
uses U+`0x24` and head S+`0x128` through `0x00BB6780`.
Here S is the single effect and U the child UnitNode.

The unit walk `0x00BB4930` converts each entry to U by subtracting
`0x24` and calls `0x00BCC1E0` at `0x00BB4986`. The call passes delta,
literal 1 and elapsed plus delta. U+`0x98` bit 6 selects a scaled delta
from S+`0xD0` and U+`0x94`. The literal 1 bypasses further scale in
`0x00BCC1E0`. Its ordinary and loop arms call `0x00BCC000`. The graph
dispatch at `0x00BE4550` uses graph descriptor offsets `+0x20` and
`+0x24`. The draw callback uses a separate control list.

#### Draw list and renderer admission

The child construction path `0x00E3A3D5 -> 0x00BCE540` calls
`0x00BCDDA0` at `0x00BCE754`. With an emitter parent, the test at
`0x00BCE0DE..0x00BCE0EE` skips a control if the signed word at
`[[ControlNode+4]]+0x16` is positive. The call at `0x00BCE11E` requires
a parent and nonnull descriptor offset `+0x68`. A false result from
that call leads to unit teardown. The selected DrawResource descriptor
`0x01311670` has `+0x78` cell `0x013116E8` = `0x00D66790` and
`+0x7C` cell `0x013116EC` = `0x00D667F0`. A nonzero descriptor
`+0x7C` admits insertion of ControlNode+`0x18` through the queue at
U+`0x80` at `0x00BCE182`. Queue initialization and insertion retain
the corresponding head at U+`0x84`.

The per-unit drawable path requires UnitData+`0x35` bit 1 at
`0x00BCE1A9..0x00BCE1AD` and successful allocation at `0x00BCE217`.
It constructs the drawable Q at `0x00BCE23C` and retains Q at U+`0xB0`.
S+`0x18` bit 9 at `0x00BCE299..0x00BCE2A2` gates the
`DrawManager::AddObject` call at `0x00BCE3BA`. Q holds U at
`+0x2F0` and its tag at `+0x2F4`. Tag table `0x010D0B14` slot 1
selects `0x00BF7BB0`. That callback returns before dispatch if
global byte `0x01308480` is zero and bit 1 of the byte at
`[[U+8]+4]+0x29` is set. Otherwise `0x00BF7BEB` calls `0x00BF7530`
with U. The separate callback at `0x00BF6902` walks its owner's
`+0x344` list and requires U+`0x98` bit 11.

The renderer at `0x00BF7530` requires nonzero global byte `0x0130707E`,
zero S+`0x1E4`, S+`0x18` bit 18 clear and either a zero
`0x01369E58/5C` limit or a limit greater than the cumulative
`0x01369EE0/E4` value. It reads the U+`0x84` head at `0x00BF7851`
and subtracts `0x18` to recover the ControlNode. Its call at
`0x00BF78B6` reaches `0x00BDB670`. Bit 0 of the byte at
`[[ControlNode+4]]+0x18` gates that wrapper. The callback parameter
pointer is loaded separately through `0x00BD2100`. The wrapper loads
the descriptor `+0x7C` at `0x00BDB694` and invokes it at `0x00BDB699`, selecting
`0x00D667F0` for the DrawResource descriptor above.

#### Selected drawable and tag fields

The selected VEFF unit array has four records. Its root pointer at
file `0x0D20` and one `0x38` stride select unit ordinal 1 at
file `0x14BC`. The emitter parameter pointer at file `0x24DC`
selects the same record. Unit ordinal 1 has byte `0x02` at
`+0x35`, file `0x14F1`. The four instance records refer to units
0, 2, 1 and 3 in order. Instance ordinal 2 starts at file `0x1E6C`
and has byte zero at `+0x29`, file `0x1E95`. Neither flag byte
falls within a relocation cell in this resource.

The VEFF builder passes the relocated unit record through
`0x00BD45F3 -> 0x00BAC670 -> 0x00BD2660`. The last routine retains
the record at UnitData wrapper+`4` at `0x00BD2BC6`. The instance
builder at `0x00BD468B` retains the relocated instance pointer
at N+`4` and its UnitData pointer at N+`0x10` through
`0x00BD1B70`. The emitter loads the selected unit pointer at
`0x00D6B569` and calls `0x00E3A3C0`. The child lookup at
`0x00BCE602..0x00BCE609` matches the unit record against the
UnitData pointer field. It then matches that wrapper against
N+`0x10` at `0x00BCE6D7..0x00BCE6DE`. The selected N supplies
the UnitData at `0x00BCDDDA` and the unit record at `0x00BCDDE7`.
With these pointers retained, the selected `0x02` passes the
drawable mask at `0x00BCE1A9`.

Both single-effect factory arms call the common constructor
`0x00BB6D20`. It seeds S+`0x1C` and S+`0x18` with
`0x01020201` at `0x00BB6F74/0x00BB6F77`. Both retained single-effect
tables have methods at offsets `+0xC4` and `+0xC8` that clear and
set bit 9 in these two flag dwords through `0x00BB45A0` and
`0x00BB4600`. The registration branch tests the current bit at
`0x00BCE299`. With the bit set and a valid manager, the call at
`0x00BCE3BA` is followed by setting U+`0x98` bit 4.

Construction retains N at U+`8` at `0x00BCD98A`. If the selected
drawable reaches the tag callback with these unit and instance
pointers retained, the zero-global branch at `0x00BF7BC2/0x00BF7BC5`
recovers the instance record. Its selected zero byte at `+0x29`
passes the bit-1 test at `0x00BF7BC8/0x00BF7BCC`. A nonzero
global byte `0x01308480` enters dispatch at `0x00BF7BC0`
before either pointer load.

#### Conditional indexed submission

The DrawResource handler requires ordered color alpha above 0.0 and
nonzero returns from `0x00D85E70` and `0x00D82750` before calling
`0x00D87180` at `0x00D66884`. Its work, state and resolved resources
must be nonnull. Resource virtual offset `+0x84` must return a value
other than 3 and offset `+0x3C` must agree with the resolved record
`+4` count. Resource kind 1 uses table cell `0x00D873DC`, bypassing
the kind-8 matrix setup. `0x00D87358` calls `0x00D86820`. The model
part at that call needs `+0x8F == 1`, a nonnull `+0x80` buffer,
a successful binder at `0x00D868C3` and a nonnull resource slot
`+0x40` result. The guarded call at `0x00D868E7` reaches the buffer
slot 1 through `0x00C1DE60`. Selected table `0x010D3098` supplies
`0x00C1E5A0`.

The [selected fixed state](#drawresource-fixed-state) uses that buffer
method. After current vertex/index buffer and node validation, the
method calls the fixed-state and buffer setup helpers. It calls Core offset `+0x6C` at `0x00C1E69E`. The retained Core table
`0x010B590C` selects `0x00BA07D0`. The nonzero index count reaches
`0x0041CB10` at `0x00BA07ED`. That helper also requires a current
index binding at `0x01328EC8` and a nonzero topology lookup. It
passes six converted arguments through `0x004232F0` to backend slot
26. If the current topology and counts match the selected serialized
values 4, 101 and 534, the resulting indexed tuple is
`(4, 0, 0, 101, 0, 178)`.

Backend slot 26 selects one of `0x00438AF0`, `0x00437660` and
`0x00434280` in the three retained table alternatives. The first
calls the task processor directly at `0x00438B33`. The other two
call queue helper `0x0043C2D0` with the allocated task at
`0x004376BA/0x004342DA` or with null at `0x004376C9/0x004342E9` on
allocation failure. The task processor `0x00435D60` calls
device offset `+0x148` at `0x00435D86` with the six stored arguments.
See [indexed submission](floor-model-render-path.md#indexed-submission)
for the backend contract.

The PE32 instructions and table cells establish conditional routes. The
selected unit and instance flags admit the conditional drawable and tag
paths. Construction still requires retained pointers and successful
allocation. Registration requires the current S+`0x18` bit 9 and
a valid manager result.
Live tag delivery, graph and material values, backend selection, queued
task execution and device results remain unobserved.

## Selected RainFilter callbacks and vertex recipe

STATIC, from Ghidra and LLVM disassembly checked against the identified
`ffxivgame.exe` PE32 file at image base `0x00400000`. The selected VEFF
`0x898D0054` has SHA-256
`d71826ba3098594b97ddca10724a46d47eaedae68164052643733fded2cacfbc`.
Its unit 3 at file `0x152C`, instance 3 at `0x1EB4`, carries
ManyGenerateDrawRainFilter control 11. This is separate from the
[DrawResource submission](#conditional-indexed-submission).

### Selected inputs and callback slots

The RainFilter declaration selects descriptor `0x013130B8` in the
[Rapture module table](vfx-control-module-registry.md). Its relevant cells
are `+0x68 -> 0x00D76A90`, `+0x6C -> 0x00D76570`,
`+0x78 -> 0x00D76BD0`, `+0x7C -> 0x00D765C0`,
`+0x8C -> 0x00D765B0`, `+0xCC -> 0x00D764F0` and
`+0xD0 -> 0x00D76590`. The parameter block P starts at file `0x2510`.
The work buffer W has size `0x30`.

Control 11 has no graph slots or expression links. Its static links
at file `0x1404` are `0x00030000` and `0x00030004`. The
[local-link decoder](vfx-effect-data-body.md#link-codes) resolves these to
unit 3 node 0 ColorRGBARoot and node 4 MatrixRoot. Their output pointers
occupy W+`0x28` and W+`0x2C`. The inspected RainFilter Calc and draw
bodies do not read W+`0x2C`.

Color control 12 has one slot at file `0x11E0`, selecting graph A 0,
binding 0 and random index `0xFF`. That graph uses standard module 52,
with one degree-0 four-component segment at file `0x19D0`, start tick
zero and coefficients `(1,1,1,1)`. Its expression list is the single
`0x10000000` cell. This fixes the authored graph input, not the final
Color output. `0x00BA65E0 -> 0x00BA64D0` copies the graph value,
conditionally applies the expression interface and multiplies by the
Color returned through `0x00E39F60`.

| P offset | Selected typed value | Native use |
|---|---|---|
| `+0x00..+0x0C` | f32 `(0.5,0.5,0.5,0.4)` | Head RGBA |
| `+0x10..+0x1C` | f32 `(0,0,0,0)` | Tail RGBA |
| `+0x20..+0x28` | f32 `(0,0,1)` | Direction normalized during construction |
| `+0x2C`, `+0x3C` | f32 `30`, `1` | Vertical extent and horizontal radius |
| `+0x30`, `+0x34`, `+0x38` | f32 `0`, f32 `0.1`, u32 `6` | Motion target range, smoothing and refresh interval |
| `+0x40` | u32 `400` | Record count |
| `+0x44`, `+0x48` | f32 `1`, `0.2` | Length base and random extent |
| `+0x4C`, `+0x50` | u32 `6`, `4` | Lifetime base and random bound |
| `+0x54` | f32 `0.3` | Random alpha reduction |
| `+0x58`, `+0x5C`, `+0x60` | f32 `1`, `0.1`, `0` | Downward speed base, random reduction and motion scale base |
| `+0x64`, `+0x66` | u16 `3`, `5` | Fade-in and fade-out intervals |
| `+0x68` | u8 `3` | Draw-state selector |

Decimal fractions here identify the serialized binary32 values. Their
native rounding and evaluation order remain part of the recipe.

### First buffer and first positive Calc

Construction at `0x00D76AA1..0x00D76AB3` clears W+`0x10`, `+0x18`,
`+0x1C`, `+0x20`, `+0x24` and sets W+`0x14` to twice the record
count, 800. It requests `400*0x40+0x1C = 25628` CPU bytes through
`0x00E3A230`. A null allocation returns false. On success W+`0x20`
retains the allocation and W+`0x1C` points `0x1C` bytes into it.
At `0x00D76BA0/0x00D76BA3`, each `0x40`-byte record receives
age 1 at `+0x20` and lifetime 0 at `+0x24`. This constructor does
not initialize the record positions or the other simulation fields.

The separate draw constructor `0x00D764F0` requests
`W+0x14 * 16 = 12800` buffer bytes through `0x00E3A670` and stores
its result at W+`0x10`. Null returns false. The helper calls current
Core virtual `+0xB8` with size 12800 and codes `0x30000,1,0`.
The retained Core table `0x010B590C` supplies `0x00B9FC50`.
The caller's earlier codes `0x20000,2,0` are not the Core arguments.
`0x00BC6B90` drains S+`0x158` through `0x00BCD090`, which calls
`0x00BDC810` only for nonnull descriptor `+0xCC`. The wrapper records
the draw-construction phase in ControlNode+`0x1C` bit 2. This is a
conditional pending-unit path, not proof of actual first buffer creation.

The [Calc pass](vfx-effect-runtime.md#per-frame-update) reaches descriptor
`+0x78` through `0x00BCDD80 -> 0x00BCD650 -> 0x00BDBD80`.
`0x00D76BDF` rejects a nonpositive delivered integer delta d.
The admitted body scales displacement by binary32 `d/5000` and reads
the current camera through `0x00D81B20 -> 0x00E39FA0`. Camera virtual
`+0x0C` and inverse helper `0x00420200` supply the placement center.
The actual camera and delivered delta, including upstream scaling,
remain required inputs.

With fresh records and a positive d whose age addition does not overflow,
the age/lifetime test recycles every record. Recycling resets age to zero,
chooses a lifetime in `6..10` times 5000 ticks, samples a position around
the camera and initializes velocity, length and head/tail alpha. Positions
are sampled within the horizontal square and vertical extent. The later
recycle condition tests the horizontal circle of radius 1 and vertical
distance 30. There is no initial disk-rejection loop in this body.
Movement follows initialization in the same Calc. Selected motion scale
and target range are zero, leaving the selected downward-speed term.

The random calls explicitly use retained state `[0x0137B780]`, including
`0x00D76E11 -> 0x00E3F1B0` and the bounded sampler at `0x00E3F240`.
`0x00E3F1B0` consumes and can refill that state. The authored parameters,
camera and d alone do not determine the records. Neither a seed nor the
selected current RNG contents and interleaving are established here.

### Fresh record random words and movement

STATIC. This is the selected fresh path with the refresh accumulator
initially zero and delivered signed `d` in `1..29999`. The six-interval
refresh is 30000 ticks, so this call does not set the separate
refresh flag. The current inverse-camera translation and the
shared random word stream are explicit inputs.

Each recycled record consumes the following sequence. Calls through
`0x00E3F230` forward to the same generator.

| Field | Calls in order | Calculation |
| --- | --- | --- |
| Alpha reduction | `0x00D76E17` | Unsigned unit sample times P+`0x54` |
| Lifetime | `0x00D76E66` | Draw words until `(word & 7) - 1` as unsigned is at most 4. The helper returns `word & 7` in EAX. Divide that by 5 and retain the remainder, then add 6 and multiply by 5000. |
| Position offsets | `0x00D76E89/0x00D76EAE/0x00D76ED3` | Signed samples in Z, Y, X order, scaled by radius, extent, radius respectively |
| Length | `0x00D77018` | Unsigned unit sample times P+`0x48`, then add P+`0x44` |
| Downward speed | `0x00D77054` | P+`0x58` minus unsigned unit sample times P+`0x5C` |
| Horizontal motion | `0x00D770A9` | Consume a signed sample because the selected P+`0x38` is nonzero. Multiply it by the selected zero range and add the selected zero base. |

The unsigned conversion loads the word as a signed dword, adds
`4294967296.0` for negative values, then multiplies by the binary64
at `0x010C6268` (bits `0x3DF0000000100000`) and narrows to
binary32. The signed conversion first narrows the signed word to
binary32, multiplies through binary64 `2^-31` at `0x010CFD40`
and narrows again. Offset, reduction and length products are each
narrowed before the next position add, alpha subtract or length add.
Each head and tail alpha is clamped against zero after subtracting
the same reduction.

The selected horizontal motion is zero. Per record,
`0x00D772F9..0x00D7735F` produces velocity XYZ `(0,-speed,0)`.
It then multiplies the velocity by the narrowed `d/5000` and adds it
to the stored position in the same call
(`0x00D7739C..0x00D774A2`). Age stays zero. These observations
describe the initialized raw record. The later visible tick, the
shared generator owner and the normalized draw velocity remain
separate.

Reproduce with LLVM objdump 21.0.0 on `0x00D76BD0..0x00D774BF`,
the forwarding thunk at `0x00E3F230`, the bounded helper at
`0x00E3F240..0x00E3F299`, and PE reads of the conversion constants.

### Fresh Calc at the refresh threshold

STATIC, from LLVM objdump 21.0.0 x86-32 decoding of the identified PE.
The allocation constructor clears header A+`0x18` at `0x00D76B33`.
It writes age 1 and lifetime 0 to each record at
`0x00D76BA0/0x00D76BA3`. For a delivered signed delta in
`30000..2147483646`, the age addition at `0x00D76D6E` leaves a
positive signed result. The signed lifetime comparison at `0x00D76D7D`
takes the branch at `0x00D76DA1` to recycle at `0x00D76E11`.
Intervening X/Z reads and floating-point operations preserve the
integer comparison flags. The qualification requires those operations
to complete normally despite the constructor's unspecified positions.

With round-to-nearest floating-point conversion, the refresh test
crosses 1 at 30000 and stays admitted for the stated range.
`0x00D76D14/0x00D76D1B` reset A+`0x18` and set one refresh byte
for the whole call. After each record's ordinary recycle draws,
`0x00D77153` consumes exactly one additional signed word from the
same RNG. The selected zero range and base still yield zero current
and target horizontal motion. The final displacement uses the
recycled downward speed and the delivered step once. Age stays zero
from its reset at `0x00D76E3B` through the next-record branch.

Reproduce with `0x00D76B17..0x00D76BAA`,
`0x00D76CD0..0x00D76E74` and `0x00D770F1..0x00D774BF`.
These are conditional Calc results for an explicit delta and shared
stream. Delivery of a long frame from the
[scene clock](vfx-effect-runtime.md#measured-scene-count-at-the-vfx-root)
and the next visible sample remain separate.

### Calc camera inverse center

STATIC, from LLVM objdump 21.0.0 x86-32 disassembly of the identified PE.
At `0x00D76C19`, the Calc calls `0x00D81B20`, a forwarding jump to
`0x00E39FA0`. The [camera selector](#camera-matrix-selection) chooses
the retained camera object. Its current virtual `+0x0C` result at
`0x00D76C28` supplies matrix A. The caller copies all 16 dwords at
`0x00D76C2A..0x00D76C9F`, then calls `0x00420200` at
`0x00D76CA8`. Matrix selection and the value returned by the virtual
call remain explicit inputs.

The helper reads all 16 matrix lanes. The shuffle, multiply, add and
subtract sequence at `0x004202D0..0x00420502` constructs a 4-by-4
adjugate and determinant. With rounding omitted, the cofactor lanes
form `adjugate(A)` and D is `determinant(A)`. The output scales those
lanes by the refined reciprocal below. This is a full matrix inverse recipe.
Its determinant reduction at `0x00420407..0x00420429` sums four
products as `(t3+t2)+(t1+t0)`. `rcpps` at `0x0042042C` estimates the
reciprocal of that replicated determinant D. With estimate q0, the
separate packed operations at `0x0042042F..0x00420447` evaluate
`q0 + (1 - q0*D)*q0`. The binary32 `1` comes from `0x00F54F70`.
The cofactor lanes are multiplied by that refined reciprocal, then
stored as the four output rows at `0x004205CB..0x0042061C`.

The Calc copies output `+0x30/+0x38` at
`0x00D76CB2..0x00D76CC8`. These are the full last row, including W,
retained at stack `+0x30..+0x3C`. The volume tests consume center
X, Z and Y at `0x00D76D75`, `0x00D76D80` and `0x00D76DA8`.
Fresh position construction copies all four center lanes at
`0x00D76EDE..0x00D76F6A` and adds the sampled offset carrier at
`0x00D76F9E`. That carrier has W equal to binary32 `1`.
The full four-lane sum is stored at record `+0x00..+0x0C` at
`0x00D76FE5..0x00D76FF6`. No division by center W occurs on these
paths. Initial record W is therefore the inverse last-row W plus 1.

This establishes the center transformation for an explicit finite,
invertible camera matrix whose native intermediate results stay finite
and whose computed determinant is nonzero. It does not establish the
selected camera's current contents, matrix sampling epoch or update delivery.
The estimate, intermediate rounding and floating-point environment
preclude a claim that a portable inverse is bit-identical. Singular
and nonfinite inputs remain outside this qualified recipe.

Reproduce with the original PE windows `0x00420200..0x00420624`,
`0x00D76C08..0x00D76CC8`, `0x00D76D68..0x00D76E0B`,
`0x00D76EDE..0x00D76FF6` and `0x00E39FA0..0x00E39FDD`.
Resolve the scalar at VA `0x00F54F70` through the PE section table.

### Retained record ageing and refresh

STATIC. With the selected refresh interval 6, the Calc adds the
delivered signed delta to allocation head +`0x18` at
`0x00D76CDC`. It tests the updated value after converting through
binary32 and multiplying by the narrowed reciprocal of 30000 in
binary64. The comparison succeeds when the product is at least 1.
For the selected rate, tick 29999 is below 1 and tick 30000 is above
it. Promotion resets the accumulator to zero at `0x00D76D14`
and sets the call's refresh byte at `0x00D76D1B`.

Each record adds the same signed delta to age at `0x00D76D6E`.
Recycle occurs if the updated age reaches the lifetime or if the
retained position is outside the current camera volume. The
vertical arm uses a strict greater-than comparison of absolute
Y difference with the selected extent 30 at `0x00D76DD7`.
The horizontal arm compares the sum of squared X and Z differences
with radius squared at `0x00D76E07`. Both use differences narrowed
through binary32. The horizontal products and sum are binary64.
Position exactly on either boundary does not recycle on that arm.

The skipped-recycle branch at `0x00D76E0B` joins the same refresh
check at `0x00D7713B` as a recycled record. A set refresh byte
consumes a signed word at `0x00D77153` even with the selected zero
motion inputs. This is one extra word for each visited record,
ordered immediately after that record's recycle words when it
recycles. The selected range and base zero make the target zero.
Smoothing retains zero current horizontal motion on this selected
path. The final movement therefore preserves a retained record's
downward speed and multiplies by the delivered step once, with a
separate position add. The step converts the signed delta to binary32
at `0x00D76BF4`, promotes it to binary64 for division by the stored
5000 at `0x00FA9598`, and narrows the quotient to binary32 at
`0x00D76C04`.

This supports a later Calc from the selected initialized record
state, current inverse-camera center, retained refresh accumulator
and caller's shared random words. The original accumulated state,
overflowing counters and current application-to-Calc delta are
outside the qualified input.

Reproduce with LLVM objdump 21.0.0 on
`0x00D76CD0..0x00D76E11` and `0x00D7713B..0x00D774BF`
and a PE section read of the binary64 1.0 at `0x00F598A0`.

### Conditional vertex stream and renderer inputs

The generic draw wrapper `0x00BDB670` requires bit 0 of the byte at
`[[ControlNode+4]]+0x18`, then invokes descriptor `+0x7C` at
`0x00BDB699`. RainFilter draw `0x00D765C0` requires ordered linked
Color alpha above zero at `0x00D76621` and a nonnull W+`0x10` buffer.
Those checks do not establish valid initialized CPU records or a valid
material owner.

Each record emits two vertices at stride 16 through
`0x00D854A0 -> 0x00D91680 -> 0x00D91590`. The first position is
record position plus normalized record velocity times record length.
The second is the record position. Each vertex stores XYZ followed by
four color bytes. `0x00D82910` clamps finite RGBA components to `[0,1]`,
multiplies by 255, and calls `0x0042EBA0` with truncation toward zero.
The byte reversal at `0x00D82A60` makes the stored byte order R,G,B,A.
The selected head RGB therefore stores 127 in each channel. The selected
tail alpha stays zero.

Head and tail alpha also include the per-record random reduction and
`0x00D92560` fade factor. The selected fade-in is 15000 ticks and
fade-out is 25000 ticks. Immediately after the first healthy positive
Calc, every recycled record has age zero, so the fade-in factor and both
emitted alphas are zero. This does not establish the first visible sample
or justify drawing the constructor's uninitialized positions.

The draw path uses `0x00E3ACF0`'s fixed matrix pointer `0x0137B698`.
Its `+0x8C` callback `0x00D765B0 -> 0x00D833C0` also returns that
pointer and the `0x00E3AD10` bounds pointer `0x0137B6F8` to the unit
collection pass. See the [fixed matrix boundary](vfx-root-matrix-mode-zero.md).
Neither pointer proves its current contents. Shader setup
`0x00D87AD0 -> 0x00D82E90` additionally reads the current global
matrix at `0x01308520` and conditionally uses the supplied fixed matrix
when byte `0x0137A824` is zero. It also queries root ColorRGBALeaf and
LeafLife through `0x00E39F80` and `0x00E3A770`.

Let V be `[0x01367F44]` and X be `[[V+0x6C]+0xC8]`.
The draw body reads X+`0x13C` for its material/state receiver R and
X+`0x5C` for its format argument. The constructed sources are
[below](#default-material-and-vertex-format). `0x00D87AD0` skips its own setup on
null R, but the caller subsequently reads R+`0x48` and R+`0x2C`.
A null R is not a safe supported rendering case. Selected P+`0x68`
passes through `0x00D815D0` as code 3 to R+`0x46`.

With the retained Core table, stream setup uses `+0x64 -> 0x00BA0710`,
format setup uses `+0x70 -> 0x00BA0770`, and submission uses
`+0x68 -> 0x00BA0780`. The latter forwards `(3,0,400)` to
`0x0041CAA0`. Table cell `0x00F595D0` converts primitive code 3 to
backend code 2 before `0x004232F0`. This establishes a conditional
800-vertex, 400-primitive stream. It does not observe backend execution.

This recipe can support a separate draw using explicit initialized records
and authenticated camera, matrix, Color/life, format, material and renderer
inputs. It does not establish a deterministic fresh Weather simulation or
replace the selected MatrixLeaf provider ownership. No explicit MatrixLeaf
getter occurs in the inspected RainFilter Calc/draw bodies and listed
shader helpers, but the generic owners and current globals remain inputs.

Reproduce with the selected VEFF's control, link, unit, slot and graph
layouts in the [effect body contract](vfx-effect-data-body.md), retaining
payload base `0x30` and root file `0x0CE0`. Read the parameter block
with the types above. Check descriptor cells and the bounded PE windows
`0x00D764F0..0x00D774BF`, `0x00D82910..0x00D82A6D`,
`0x0042EBA0..0x0042EC4A`, `0x00D87AD0`, `0x00D82E90`,
`0x00D91590`, `0x00D92560`, `0x00E3F1B0..0x00E3F298`,
and the cited phase/Core wrappers. Compare decoded instruction bytes to
the file-backed PE mapping, not to a function-size extent alone.


### Initialized record to vertex stream

STATIC. The loop begins at record+`0x10` (`0x00D7678A..0x00D7678E`)
and steps by `0x40`. It reads position at record+`0x00`,
velocity at +`0x10`, signed age and lifetime at +`0x20/0x24`,
length at +`0x34` and head and tail alpha at +`0x38/0x3C`.
`0x00D767A6` calls `0x0042EAD0` for the velocity. That helper
writes XYZ after reciprocal-square-root estimation and refinement.
LLVM objdump 21.0.0 on the identified PE shows the squares at
`0x0042EB0D` and the shuffles and additions at
`0x0042EB13..0x0042EB1E`. For raw components x, y and z, the
three binary32 squared-length lanes use these orders:

| Output lane | Squared-length sum S |
| --- | --- |
| X | `(z*z+x*x)+y*y` |
| Y | `(x*x+y*y)+z*z` |
| Z | `(y*y+z*z)+x*x` |

Each multiplication and addition above rounds separately.
`rsqrtps` at `0x0042EB29` supplies an estimate r per lane.
`0x0042EB30..0x0042EB4E` evaluates
`r + (1 - ((r*S)*r))*(0.5*r)` with separate packed operations.
PE scalar reads establish binary32 `1` at `0x00F54F70` and
`0.5` at `0x00F62F60`. `0x0042EB51` multiplies each raw
component by its refined estimate. `0x0042EB57/0x0042EB5A`
restores the original fourth lane before the four-lane output stores.

For the selected initialized raw XYZ `(0,-speed,0)`, all three S
lanes reduce to the same rounded `speed*speed`. The resulting Y
is `-speed` times the refined estimate. No exact unit-length claim
or supplied normalized direction replaces this raw-record input.
This qualification does not cover arbitrary velocity vectors, zero
length or nonfinite records. Estimate rounding and the current
floating-point environment remain outside bit-identical portability.

The returned vector supplies the separate length multiply and position
add at `0x00D767FC` and `0x00D768A7`. The position carrier
ultimately stores only XYZ at each vertex.

The draw multiplies the unsigned fade duration words by 5000 at
`0x00D76632/0x00D7663C`. For each nonzero duration it converts the
tick count through binary32, divides binary64 1.0 by that value and
stores a binary32 reciprocal (`0x00D76650..0x00D76694`). A zero
duration skips its own term in `0x00D92560`. The helper clamps the
age times fade-in reciprocal into `[0,1]`. It also applies the
clamped remaining-lifetime times fade-out reciprocal once age
reaches lifetime minus the fade-out duration. Each multiplication
first converts the signed tick difference through binary32 and then
uses binary64 before narrowing to binary32.

The two color records take their RGB from the authored head and tail
colors. They use the initialized per-record alpha multiplied by
the returned fade at `0x00D76921..0x00D7692C` and
`0x00D76963..0x00D7696A`. The color packer uses binary32
multiplication by 255 at `0x00D82A17` before integer truncation.
The ordered stream therefore accepts initialized positions, the
native normalization result, recorded alpha, length, age and
lifetime as explicit inputs. The recipe leaves Calc state,
normalization of an unqualified input and device submission open.

Reproduce with the signed tick and float instruction windows
`0x00D7662A..0x00D7669D`, `0x00D76773..0x00D769A3`,
`0x00D92560..0x00D92650` and the cited normalize and pack helpers.
The normalize helper is `0x0042EAD0..0x0042EB8F`.
The double numerator is at `0x00F598A0`.

### Default material and vertex format

STATIC. On the [constructed manager branch](ambient-garlean-fleet.md#constructed-resources-parent-context-and-effect-factory),
`0x00B9A683..0x00B9A6B6` allocates `0x2C8` bytes, constructs X
through `0x00B9F420 -> 0x00BCB430 -> 0x00BBB610`, and saves the
returned pointer at M+`0xC8`. A null allocation supplies zero before
later field accesses. The constructor chain installs the offset-zero
tables `0x010C0724`, `0x010C6134` and `0x010B968C`. Their RTTI
identifies ShaderManager, the Qix Resource Manager and its derived
CDevResourceManager respectively. This qualifies the initialized owner
when allocations and intervening initialization succeed.

`0x00BBB636/0x00BBB643` select an inline format record at X+`8` and
clear its object slot at record+`0x54`. The first call to
`0x00BBB4C0` at `0x00BBB6AB` passes the two element triples
`(1,3,0)` and `(3,4,3)`. The format helper generates elements at
offsets 0 and 12 and terminates the list with stream `0xFF`. It
requests Core slot `+0xC0` at `0x00BBB5D9`, stores the returned
format at X+`0x5C` and saves stride 16 at X+`0x60`.
For the retained Core table, cell `0x010B59CC` selects
`0x00B9FCE0 -> 0x004188B0 -> 0x00419A20`.
The type table `0x00F57D8F` and usage table `0x00F57DB4` yield
stream 0, offset 0, FLOAT3 with POSITION0 and stream 0,
offset 12, UBYTE4N with COLOR0. The method byte is zero for both.
The backend declaration call uses device slot `+0x158`.

`0x00BBB760..0x00BBB7A5` allocates `0x264` bytes, writes an
eight-entry count, constructs eight `0x4C`-byte material records
through `0x00C13B60` and publishes the first at X+`0x13C`.
The initial table `0x010D28D8` identifies the offset-zero
VfxMaterialResource. `0x00BBB82A..0x00BBB879` passes that first
record to `0x00BBB390` with the two constant-storage addresses
`0x01368038` and `0x01368078`. The helper writes R+`0x28`,
R+`0x48` = 2 and R+`0x2C` before its material setup calls.

The next call at `0x00BBB8AA` passes the same R and two embedded
programs to `0x00BBAC00 -> 0x00C138A0`. The second material call
at `0x00BBB901` uses the record at R+`0x214` and a different
program pair. RainFilter reads the first record at
`0x00D7673F`, calls its constant reset with that R and keeps the
first format from X+`0x5C` for Core slot `+0x70`.

| Program supplied to the first material | PE address | Supplied span | Bytes through END | SHA-256 through END |
| --- | --- | ---: | ---: | --- |
| Vertex shader model 3 | `0x010BEFD8` | `0x9D0` | `0x9C8` | `20456c1f058e604869ae804e23a9dd7e8305ed234ba02273d353a8d0ff8d6756` |
| Pixel shader model 3 | `0x010BF9A8` | `0x1D0` | `0x1C4` | `adb6e9ef6d11d784bc5e5b3efe20b2983df1b825b87db3a20b535b6cde116165` |

MEASURED. The supplied spans end with zero padding after each END
token. Only the program identities and declaration joins are
established here. The vertex program declares additional input
semantics. Active shader lanes, parameter writes, texture use,
current render context and actual device creation remain separate.
The randomness comes from the already identified DefaultContext
generator seeded from the clock. Its current consumed state is still
an input. [Random source](vfx-generate-emitters.md#random-source).

Reproduce with PE section reads for the four offset-zero RTTI
tables, the declaration mapping bytes at `0x00F57D8F/0x00F57DB4`
and both shader spans. Decode the cited constructor, allocation
and device wrapper instructions with LLVM objdump 21.0.0.

### Ordinary model pass before the post effect

STATIC, from LLVM objdump 21.0.0 x86-32 decoding and PE section reads.
The [normal draw walk](footstep-detector-and-ground-material.md#model-phase-and-the-selected-screenmap-input)
visits groups 20 through 59 in ascending order on each admitted
iteration. Group 32, `DRAW_MODEL`, can reach renderer R at
`0x00A52883/0x00A52A3F -> 0x00C28B80`.
`0x00C2936F -> 0x00C59970` supplies context C=R+`0x30` to the
manager at R+`0xCB0`, where the manager stores it at `+4`.

The collection at `0x00C2954F -> 0x00C57FD0 -> 0x00C57DD0`
calls each admitted drawable's current slot `+0x2C` at
`0x00C57EBD`. The selected per-unit drawable Q has table
`0x010CE79C`, with cell `0x010CE7C8 -> 0x00BE5B40`.
That callback submits its tag at Q+`0x2F4` through
`0x00BE5B5D -> 0x00C598B0`. Table construction at
`0x00BE5C50` retains the unit at Q+`0x2F0`. The selected
unit-3 byte `0x03` at file `0x1561` includes the per-unit
drawable flag. Registration and current draw-layer admission
remain required.

The ordinary renderer dispatch at
`0x00C29556 -> 0x00C59280 -> 0x00C591D0 -> 0x00C583A0`
can call the current tag's slot 1 with C at
`0x00C58834/0x00C58C4F/0x00C58FAB`. The selected tag cell
`0x010D0B18 -> 0x00BF7BB0` calls `0x00BF7530` at
`0x00BF7BEB`. The admitted control walk reaches
`0x00BDB670`, whose descriptor `+0x7C` cell
`0x01313134` selects the RainFilter draw at `0x00D765C0`.

Post-effect construction at `0x00A58510` inserts a record at
owner+`0xA0` into the same Framework lists. Group and name
cells `0x010934A8/0x010934AC` supply 42, `DRAW_POST_EFFECT`.
The record uses adapter `0x004EB9A0` to call
[PostEffect::Draw](screen-env-glare-latitude.md#render-state-writes-v)
at `0x00A57D70`. An admitted RainFilter tag in the normal
group-32 draw therefore runs before the group-42 post-effect call
in the same iteration. The normal walker can repeat the range,
and each iteration has its own order.

INFERRED. The selected unit-1 per-unit drawable passes the
same mask at `0x00BCE1A9` and the same instance test
([Selected drawable and tag fields](#selected-drawable-and-tag-fields)),
so it takes the same constructor, table and tag route. Its
DrawResource draw can therefore also run in group 32 before
the group-42 call. The one unproved link is that the layer
selected for unit 1 is admitted by the same group-32
collection.

The join requires retained drawables and tables, mask-1 collection,
layer and sort admission, ordinary shader and control guards, and
normal returns. The menu and composite draw routes and the direct
reflection call at `0x00A534CD` have separate admission. Live
delivery, GPU completion and visible retail output remain open.

### Ordinary shader selection and fallback texture

STATIC. After writing the vertices, RainFilter passes R, the fixed
matrix and the selected draw code to shader setup at `0x00D769CD`.
If R+`0x48` is positive and R+`0x2C` points to a texture array, it
writes zero to slot 0 at `0x00D769E2`. It calls `0x00C13770` with
R and the fixed matrix at `0x00D769ED`.

`0x00C1377B` passes R+`0x24`'s shader object S to `0x00C10F80`.
Creation of the supplied pair stores the vertex object in S+`0x84`
and the pixel object in S+`0x88` through `0x00C0FBD0`. When the
vertex object is present and the override query `0x00C0EF60` returns
zero, `0x00C10FC6` calls `0x00C0EE20`. That setter takes both
shader objects from S and forwards changed nonzero objects through
Core slots `+0x0C` and `+0x14`. The override branch is separate.

With bit 4 of R+`0x30` retained, the ordinary state path calls
`0x00C13140 -> 0x00C0F7F0 -> 0x00C1D460` for each retained
sampler record. The constructor's identified mask values seed bit 4.
The first material supplies the name `_sampler_00` at source ordinal 0.
The embedded pixel program's CTAB selects ordinary 2D stage 0.
The corresponding reflected record takes material texture slot 0.
The RainFilter zero store therefore makes this record request texture
zero when the ordinary selector and retained array are in force.

A changed request goes through Core slot `+0x20`, and
`0x0041BEE0` substitutes the texture at `0x01329870` for a zero
object. On its first initialized path `0x0041DB5D..0x0041DB92`
stores packed `0xFFFFFFFF` at `0x013298BC`. It creates the texture
with dimensions 1 by 1 and format index 4 at `0x0041DBA4..0x0041DBCC`,
then supplies that word to `0x00431080` at `0x0041DBFE`.
Format index 4 is `D3DFMT_A8R8G8B8`, so the requested substitute
is an opaque white texel under successful creation and upload.
[Format mapping](gtex-pwib-loader.md#retail-format-mappings).
[Sampler dispatch and cache](vfx-model-material-values.md#requested-texture-effective-object-and-selected-device-call).

These conditions identify the default material's ordinary requested
sampler input. A retained override, cache equality, an earlier failed
upload or altered live state can change what reaches the backend.
Vertex defaults, current uniform contents and state at submission
remain separate.

Reproduce with a PE section read of the selected pixel CTAB and
LLVM objdump 21.0.0 instruction windows
`0x00D769B8..0x00D769F2`, `0x00C10F80..0x00C10FCB`,
`0x00C13140..0x00C13176`, `0x00C1D460..0x00C1D4A8` and
`0x0041DB41..0x0041DC03`.

### Ordinary line render state

STATIC. The RainFilter draw allocates a local state package at stack
`+0x100`. It writes zeros to its first 16 bytes and clears low bits
0 to 2 of byte `+0x14` at `0x00D766D2`. It writes bytes
`1,0,3,0` at package `+0x10..+0x13` at `0x00D7670B..0x00D7672B`.
The setup call at `0x00D769CD` passes that package, the fixed
matrix, a null optional matrix pointer, the linked Color pointer,
the authored draw selector and an explicit zero cull argument.

The selected draw selector 3 maps to blend mode 3 through
`0x00D815D0`. Setup writes mode 3 to R+`0x46`, cull index 0 to
R+`0x45`, depth comparison index 3 to R+`0x47`, and clears depth
write bit 2 of R+`0x30`. These writes come from
`0x00D87AD0` before the ordinary material call.

With ordinary state application, intact tables and no blend
override, mode 3 requests color and alpha factors source-alpha and
one with add. The cull setter chain
`0x00C0F220 -> 0x00BA0360 -> 0x0041D0E0` converts index 0
through table `0x00F597C8` to 1, no culling. The depth setter chain
`0x00C0F170 -> 0x00BA0390 -> 0x0041D100` converts index 3
through table `0x00F596C0` to 4, less-equal. Depth testing is
enabled if retained R+`0x30` bit 6 is set and global `0x0136E868`
bit `0x40` is clear. This is the ordinary depth-test request with
the identified constructor's flag masks. Depth writes remain off.
[Shared state requests](#drawresource-fixed-state).

The same material call supplies a null model parameter. The
ordinary shader's bbox setter branches can therefore use scale
`(1,1,1,1)` and offset `(0,0,0,1)` when their handles are present
and S+`0xAC/0xB0` are null. At `0x00C10FCB..0x00C11010` the
registered skinning handle supplies Bool register 0 from shader
byte S+`0x4E`, initially cleared by its constructor. Later writers
of that byte and the retained runtime shader constants remain
conditions. The embedded pixel shader writes fragment depth from
its TEXCOORD7.x divided by TEXCOORD7.y.

Reproduce with LLVM objdump 21.0.0 on the identified executable,
the assembly windows
`0x00D766CF..0x00D76731`, `0x00D769B8..0x00D769F2`,
`0x00D87AD0..0x00D87CF0` and `0x00C10FCB..0x00C1118E`,
and PE reads of both mapping tables and the embedded pixel program.

### Ordinary line shader matrices

STATIC. In the selected line draw the low three bits of state byte +0x14
are cleared at `0x00D766D2`. The bit 1 test at `0x00D87C16`
therefore selects the zero offset vector at `0x00D87C1B..0x00D87C68`.
The call at `0x00D87C7E` supplies that vector and the fixed world
matrix pointer Q to `0x00D82E90`.

Let A and B be the current 64-byte blocks at `0x01308520` and
`0x01308560`. The helper copies A and skips the offset branch for the
zero vector. It calls `0x0042EDB0` at `0x00D82F73` with B in ECX
and the copy of A as the left operand. If byte `0x0137A824` is zero, the
second multiply at `0x00D82F9F` takes Q as its left operand and the
first product as its right operand. With a nonzero byte the helper
retains the first product.

`0x00C134DC` passes the PE string `depthOffSetWVPMatrix` at
`0x010D29B0` to the name lookup and `0x00C1350B` stores the resulting
index at `0x0130868B`. The draw setup reads that index at `0x00D87C89`
and calls `0x00BBB990` at `0x00D87C9F` to copy the 64-byte result
into the selected parameter storage. The fixed matrix Q independently
reaches the ordinary VfxShader call at `0x00D769ED` and the system
producer at `0x00C1121B`. That call precedes the vertex parameter loop
at `0x00C11223 -> 0x00C10E40 -> 0x00C1D3A0`. The parameter loop
may forward the stored depth matrix on its reflected vertex path.
In particular, the earlier system requests can include a dirty B
submission at register 175. The reflected write is a separate request
after that submission.

| Embedded vertex CTAB entry | Float4 range | Selected source |
| --- | --- | --- |
| `worldMatrix` | 0..3 | Q |
| `worldViewProjMatrix` | 8..11 | Q times (A times B) from the current product cache |
| `worldViewMatrix` | 12..15 | Q times A |
| `depthOffSetWVPMatrix` | 175..178 | Q times (A times B) if the byte is zero, otherwise A times B |

The table assumes the system product cache represents the supplied A and
B. Each product uses the native matrix helper order and its four Float4
groups in memory order. The depth matrix comes from a fresh product of A
and B. The installed shader's multiply-add sequence uses its depth groups
to compute TEXCOORD7.xy, which the pixel shader divides for fragment
depth. The live override byte, current matrices, shader parameter
admission, cache equality and backend delivery remain conditional.

Reproduce with the selected vertex CTAB and LLVM objdump 21.0.0 spans
`0x00D82E90..0x00D82FB4`, `0x00D87BA8..0x00D87CA4`,
`0x00C134DC..0x00C13510`, `0x00BBB990..0x00BBB9F5` and
`0x00C1120D..0x00C11228`. Read the name at `0x010D29B0` from the PE.
[Ordinary matrix sources and cache](vfx-model-material-values.md#matrix-and-system-producers).
[Reflected values](vfx-model-material-values.md#current-value-records-handles-and-constant-counts).
[Fixed Q matrix](vfx-root-matrix-mode-zero.md).

### Linked line color and ordinary fog branch

STATIC. The RainFilter loads its linked ColorRGBARoot pointer from
W+`0x28` at `0x00D76603`. The alpha at pointer+`0x0C` drives the
ordered positive-alpha test at `0x00D76606..0x00D76621`. A finite
alpha at or below zero takes the no-draw branch. The same pointer
saved at `0x00D7661D` is loaded at `0x00D769B0` and pushed at
`0x00D769BF` as argument six of shader setup.

Setup at `0x00D87B01..0x00D87B30` reads that pointer and copies four
Float32 values to the parameter storage selected by byte `0x01308689`.
The lookup at `0x00C13497` takes `controlColor` from `0x010D29D8`.
The store at `0x00C134BB` assigns the resulting index.
The selected embedded vertex CTAB assigns the vector to c181. The
shader multiplies vertex color by c181 before its fog color mix and
retains the multiplied alpha. The alpha gate and the uniform take the
same linked output. The per-record vertex alpha and the linked alpha
remain separate inputs.

The setup also queries the root's signed key -2 at
`0x00D87B59 -> 0x00E39F80 -> 0x00BB37C0`. Message 5 is sent through
`0x00BD9D80 -> 0x00BD9C60` to descriptor slot +0xA8. When that
root retains the selected base ColorRGBALeaf descriptor, slot +0xA8
is `0x00BA23A0`. Its message 5 entry in the tables at
`0x00BA2430/0x00BA2414` selects `0x00BA23F0` and clears both
output pointer fields. The setup then takes the null return
branch. It clears material field R+0x30 bit 7 if set and skips
`0x00BD8380` and `0x00BE32B0`. Those skipped calls would write
the registered fogColor and fogParam slots with the corresponding
nonnull override. Their omission preserves the incoming fog parameter
storage on this branch. The reflected path below reads that storage.

Reproduce with the selected vertex program CTAB and instructions,
the descriptor manifest's CDev ColorRGBALeaf row, and LLVM objdump
21.0.0 at `0x00D76600..0x00D76627`, `0x00D769AC..0x00D769D2`,
`0x00D87AFE..0x00D87BA8`, `0x00BD9D80..0x00BD9DB5` and
`0x00BA23A0..0x00BA2411`. Read the two jump-table cells from the
PE before decoding message 5. The linked node's evaluated RGBA and
the current root receiver remain conditional.

#### Initial fog values and reflected application

STATIC. The CDevResourceManager constructor calls `0x00C13C20`
at `0x00BBB80F`. At `0x00C13C76` the predefined initializer
admits the registration loop when DataTableMap D+0x0C is zero.
See the [predefined value-area conditions](vfx-model-material-values.md#value-area-construction-reset-and-predefined-conditions).
Rows 8 and 9 of the table are:

| Row VA | Name VA | Name | Declared bytes | Binary32 words |
| --- | --- | --- | ---: | --- |
| `0x013087A0` | `0x010D2914` | `fogParam` | 12 | `(0, 100, 1, 1)` |
| `0x013087C0` | `0x010D2908` | `fogColor` | 16 | `(1, 1, 1, 1)` |

With valid registration output, the small-row path at
`0x00C13D1D..0x00C13D31` copies all four words of each row.
The DataTableMap metadata lookup at `0x00C133E0 -> 0x00C12860`
stores the resolved `fogParam` byte at `0x01308694` through
`0x00C1364B` and the `fogColor` byte at `0x01308695` through
`0x00C13673`. These bytes identify metadata entries.
Shader register selection occurs during separate reflection.

The default material construction at `0x00BBB446 -> 0x00C13E50`
uses a material parameter list at R+0x40 that includes canonical
ordinals 0 through 20 on the initialized path. With a nonzero
vertex handle returned at `0x00C11564`, the reflection branch at
`0x00C1156A..0x00C115A6` builds an 8-byte record with a handle
at +0, a value start block at +4, a material ordinal at +5 and
vector kind 0 at +6. The finalize path at
`0x00C11CED..0x00C11DB5` retains the vertex records at S+0x8C.

The ordinary vertex parameter loop at `0x00C10E60..0x00C10E7E`
passes each record to `0x00C1D3A0`. The vector branch reads the
current 16 bytes starting at D+0x1C's value pointer plus 16 times
the record's start block. The typed vertex interface slot +0x2C
uses cell `0x010B5C80 -> 0x00B95910 -> 0x0041A7D0`. The latter
looks up a register using the reflected handle and requests one
vector at `0x0041A829..0x0041A82D -> 0x00422F90`. The selected
embedded vertex CTAB maps `fogParam` to c179, count one, with
three shader components, and `fogColor` to c180, count one,
with four.

With the checked initial values, valid storage, matching reflection,
successful setup and no intervening writer, those rows supply the
ordinary draw's requested fog vectors. An already populated table
skips the initializer. The reset at `0x00BBAEA0` clears other
material slots without reseeding these rows. A separate Qix model
writer can change them through the DrawEnv path below.
Current fog values and backend cache state remain unobserved.

Reproduce with LLVM objdump 21.0.0 x86-32 disassembly of
`0x00BBB7E2..0x00BBB818`, `0x00C13C20..0x00C13D6B`,
`0x00C13614..0x00C13674`, `0x00BBB390..0x00BBB4AF`,
`0x00C13E50`, the reflection and application spans above,
`0x00C1D3A0`, `0x00B95910..0x00B95928`, and
`0x0041A7D0..0x0041A837`. Read the original PE rows, names
and interface cell, and read the CTAB of the authenticated
[embedded vertex program](#selected-rainfilter-callbacks-and-vertex-recipe).

#### Ordinary draw context and separate model fog writer

STATIC. The ordinary tag walk `0x00C583A0` calls
`0x00C58310` at `0x00C58615/0x00C58A27/0x00C58DE4` before
the corresponding dispatches. When the DrawEnv differs from the
retained scheduler selection, `0x00C5838F -> 0x00C20050` takes
the [DrawEnv layer-blend path](weather-fog-parameters.md#layer-blend-v).
Its calls to `0x00C48A10` and `0x00C48390` store blended RGBA at
C+0x30C and start, end and exponent at C+0x31C..0x324 of the
ordinary draw context C. These setters have no shared VFX
DataTableMap write.

The QixModel table's +0x94 cell `0x010CE108` selects a different
writer at `0x00BE2000`. Its `0x00C1F3C0` call selects the first
raw fog entry. On the continuing branch it copies that entry's
start and end, multiplies its exponent by the call's float
argument and supplies W=0. With a positive material count from
model+0x54, it calls `0x00BE32B0` at `0x00BE20B8` for each
material. In that loop it also stores zero RGBA to the shared
`fogColor` value block at `0x00BE20E2/0x00BE20EC` when
metadata byte `0x01308695` differs from 0xFF. That zero RGBA
is supplied by the model writer even when the ordinary context
holds blended color.

Delivery of the model writer before the selected RainFilter draw
requires its actual caller, retained model and DrawEnv inputs,
and scheduling order. The ordinary context copy does not establish
that delivery or the current contents of the two shared rows.
Reproduce with LLVM objdump 21.0.0 from the identified PE using
the four ordinary caller landmarks, `0x00C20050`,
`0x00C1F3C0` and `0x00BE2000..0x00BE2100`. Read the named
model table cell from its file-backed section.

### Selected leaf tint and life inputs

MEASURED. The three sources in the
[fresh versioned source chain](#fresh-versioned-matrixleaf-source-chain)
each carry signed key -2 with declaration 1 and key -3 with
declaration 2. Declaration 1 is the base ColorRGBALeaf, and declaration 2
is LeafLife. The parameters are stored at these file offsets:

| Source | Color entry | Color parameter | Life entry | Life parameter |
| --- | --- | --- | --- | --- |
| VEFF | 0x2120 | 0x2160 | 0x2128 | 0x2170 |
| LEAF | 0x2D4 | 0x320 | 0x2DC | 0x330 |
| VINS single | 0x490 | 0x5A0 | 0x498 | 0x5D8 |

All three Color parameters have four binary32 1.0 words. All three
Life parameters begin with DWORDs 300000 and 150000 and mode byte 1.
The Life values describe serialized parameters. The current owner clock
and the native mode-1 boundary determine the life value.
[Mode-1 LeafLife](../actor/model-state-color-transitions.md).

STATIC. The base ColorRGBALeaf descriptor at `0x01300B70` has size
0x10 at +0x48 and merge callback `0x00BA2070` at +0xB8. With the
successful type and context checks, that callback multiplies the
parent and current four-lane serialized parameters and stores the
product into the destination supplied by the merge context. The
selected merged color is therefore all ones when the three selected
rows are used. Leaf initialization at `0x00BA2340` copies the selected
base to the work color at +0x20 and initializes the tint at +0x30 to all
ones. It then calls `0x00BA2250`. That evaluator multiplies the base and
current tint as binary32 lanes. The alpha product alone is multiplied by
the current scalar read through work+0x40, with binary64 arithmetic and
a final binary32 store. The result is the quad at work+0x10. The
message 0 path at `0x00BA23B9` can update the tint and rerun that
evaluator. The initializer's unity tint is conditional on that state
still being current.

The ColorRGBARoot evaluator at `0x00BA64D0` gets the leaf quad through
`0x00E39F60`. Its owner slot +0x54 in the two selected single tables
leads through `0x00BB3710` to signed key -2 and message 4 at
`0x00BD9D50`. In the base ColorRGBALeaf table that message returns
work+0x10 through `0x00BA23E5`. The root evaluator takes the sampled
graph quad, applies the optional expression interface when present
and multiplies it by that leaf quad at `0x00BA658B`. In the selected
unity graph with no effective expression change, the linked Color is
the base leaf output. That condition still needs the current lifetime
scalar and any later tint changes before the RainFilter alpha test.

Reproduce with the three identified installed resources, the control list
field order in [effect data bodies](vfx-effect-data-body.md), and LLVM objdump
21.0.0 on the identified executable. Read base descriptor cells +0x48,
+0x98, +0xA8 and +0xB8 and the two single tables' +0x54 cells.
Decode `0x00BA2070..0x00BA2156`, `0x00BA2250..0x00BA2326`,
`0x00BA2340..0x00BA239F`, `0x00BA23A0..0x00BA2411`,
`0x00BA64D0..0x00BA65DF` and `0x00BD9D50..0x00BD9D71`.
Check the message-4 jump-table cell before reading its return.

#### Selected base LeafLife mode 1

MEASURED. The identified `0x898D0054` VEFF is 9616 bytes. Its
version-`0x1D` root at file `0x0CE0` has DWORD `0x0016E360`,
1500000, at root+`0x50`, file `0x0D30`.
This is separate from the authored LeafLife parameters above.

STATIC, from LLVM objdump 21.0.0 x86-32 decoding and PE section reads.
Base descriptor `0x01300F10` has callbacks `+0x78 = 0x00BA4370`,
`+0x98 = 0x00BA4440`, `+0xA8 = 0x00BA45A0` and
`+0xB8 = 0x00BA4430`. The last returns false. The successful
Data::Effect construction path `0x00BD4747 -> 0x00BD3D20`
calls `0x00BD2CD0` at `0x00BD3DF8`, copying root+`0x50` to
data+`0x44` at `0x00BD2CDC`.

Let S be the node's retained owner and N its LeafLife work.
Initialization `0x00BA4440` sets N+`0x10` to binary32 1,
clears N+`0x1D`, reads S+`0x10`'s data+`0x44` and stores it
as threshold N+`0x14` at `0x00BA4466`. It initializes N+`0x18`
to 150000 and copies the parameter's mode byte to N+`0x1C`.
Mode 1's table cell `0x00BA44C8 -> 0x00BA44C1` returns
without replacing that threshold with the serialized 300000 word.
Thus threshold 1500000 is qualified only when S retains the data
constructed from the identified VEFF and no later write changes N.

Update `0x00BA4370` obtains the owner through `0x00E3A460`
and reads its signed clock S+`0xC4` through `0x00BB3BD0`.
With N+`0x1C` still 1, it skips the mode-5/6/7 latch changes
and evaluates `0x00BA42A0`, storing the scalar at N+`0x10`.
State table cell `0x00BA4354 -> 0x00BA42D0` compares that
signed clock with N+`0x14`. Before the threshold it returns 1.
At or after the threshold it calls `0x00BCCB50` on S+`0x14`
and returns 1 exactly when that object's `+0x4C` head is nonnull,
otherwise zero. `0x00BCCB90` walks next links from that head.
The recursive flag-checking traversal `0x00BCCB60` is separate.
Mode 1 is therefore not a time-only cutoff or a 150000-tick fade.

The draw's direct life query is also separate from the stored scalar.
Setup calls `0x00E3A770` at `0x00D87BD2`. It dispatches owner
virtual `+0xF0`, whose two selected single-table cells
`0x010B8574/0x010B8A1C` select `0x00BB3C30`.
That method resolves signed key -3 through `0x00BCD2A0`, then
`0x00BDA560` sends message 5 through descriptor `+0xA8`.
For the retained base descriptor, cell
`0x00BA4754 -> 0x00BA46CD` writes binary32 1 to the message's
return slot before calling `0x00BA4370` to refresh N+`0x10`.
The query returns that unity slot after a successful call. It does
not return the prior or newly evaluated stored scalar.

These joins require valid retained owner, node and unit-root pointers,
stable owner identity during the calls, successful construction and callback
delivery, and unchanged selected mode, threshold and descriptor.
They establish neither another effect's
current metadata nor the live owner clock, unit membership or visible rain.

Reproduce with the selected VEFF offsets above and original PE windows
`0x00BD3F70..0x00BD3F9E`, `0x00BD4747..0x00BD475F`,
`0x00BD3DE3..0x00BD3DFD`, `0x00BD2CD0..0x00BD2CE4`,
`0x00BA4440..0x00BA44C2`, `0x00BA4370..0x00BA4429`,
`0x00BA42A0..0x00BA434E`, `0x00BCCB50..0x00BCCBA9`,
`0x00BB3BD0..0x00BB3BDC`, `0x00BB3C30..0x00BB3C45`,
`0x00BDA560..0x00BDA586` and `0x00BA46CD..0x00BA46E8`.
Resolve the descriptor, single-table and jump-table cells through the PE
section map. Use the base LeafLife descriptor rather than LeafLifeEx.

### Ordinary pixel latitude inputs

STATIC, from LLVM objdump 21.0.0 x86-32 disassembly and section reads
of the identified PE. The selected embedded pixel program's CTAB joins
the parameter names to these registers. Shader initialization
`0x00C11230` resolves each name against S+`0x88` through the pixel
parameter manager and retains the returned handle.

| Parameter | Pixel register | Name VA | Handle store |
| --- | --- | --- | --- |
| `latitudeParam` | c171 | `0x010D26BC` | S+`0x54` at `0x00C11274`, lookup name supplied at `0x00C11256` |
| `latitudeMax` | c200 | `0x010D2668` | S+`0x68` at `0x00C1132D`, lookup name supplied at `0x00C11311` |

On the [ordinary shader branch](#ordinary-shader-selection-and-fallback-texture),
`0x00C1118E..0x00C111C2` requires a nonzero S+`0x68` handle,
reads the float at `0x0130847C` and submits `(value,0,0,0)`.
The later `0x00C11223 -> 0x00C10E40 -> 0x00C10F0B` reaches
`0x00C10BA0`. With nonzero S+`0x54`, `0x00C10C09/0x00C10C10`
submits the four floats at `0x0136E600`. Both requests pass S+`0x88`
and the retained handle to `0x00C10600`, which forwards the value
pointer through pixel parameter-manager virtual `+0x2C`.
These are submission inputs, not observed final device registers.

The admitted [control draw renderer](#draw-list-and-renderer-admission)
`0x00BF7530` receives draw context C as its first argument, retained
in EDI at `0x00BF75E2`. `0x00BF77B2..0x00BF7819` builds the
[latitudeParam formula](screen-env-glare-latitude.md#pixel-driver-constants-v)
from C+`0x1B8`, C+`0x1BC` and C+`0x1B4`, preserving its binary64
operations and binary32 narrowing. This path has no C+`0x77C` clamp.
It writes the quad at `0x0136E600/0x0136E608` through
`0x00BF7825/0x00BF7833`, before reading U+`0x84` and invoking
the control draw wrapper at `0x00BF78B6`. Thus an admitted RainFilter
control on that walk can consume the quad prepared from that draw
context. Current context values, valid range and intervening writes
remain conditions of this join.

The scalar snapshot has a separate producer. Construction at
`0x00B9A62A` installs M's primary context table `0x010B78D4`.
Its slot 4 cell `0x010B78E4` selects `0x00B9A3B0`.
That method reads M+`0x13C` as the world receiver, calls its virtual
`+0x18` at `0x00B9A3BE`, reads returned renderer R+`0x1EC` at
`0x00B9A3C0`, and writes `0x0130847C` at `0x00B9A3CA` before
tail-calling `0x00BADB90`. The world binding is stored at
`0x00B9A82E`. With retained RaptureWorld table `0x00FB6F44`,
cell `0x00FB6F5C` supplies `0x0060D4C0` and the
[published renderer chain](floor-shadow-context.md#policy-receiver-and-value-producers).
The [render-state field](screen-env-glare-latitude.md#render-state-writes-v)
R+`0x1EC` is C+`0x1BC` in that renderer's inline context.

The [normal scene callback walk](vfx-effect-runtime.md#measured-scene-count-at-the-vfx-root)
can deliver this read in group 434, `UPDATE_VFX_QIX_DRAW_CONSTRUCT`.
The VFX root's record at root+`0x1F8` is written at
`0x00A4BD36..0x00A4BD6A`. Cells `0x01093668/0x0109366C` supply
the group and name. The record binds the root receiver with zero
adjustment and callback `0x00A4B5E0`. The zero shift gives index
`2 * 434` at insertion `0x00A4BFF8..0x00A4C02A`.
Adapter `0x004EB9A0` calls the record with the adjusted receiver.
`0x00A4B5E0 -> 0x00BAB3F0` reloads root+`0x6C` and dispatches
its slot `+0x10` at `0x00BAB429` if nonnull. The selected module
cell `0x010B78E4` reaches the scalar writer described above.

The walker advances groups in ascending order at
`0x00A00E9B..0x00A00EA3`. With retained memberships and normal
returns, group 424's root update call returns before group 434 is
visited. Actual completion of a queued worker Calc, the order of
ScreenEnv writes relative to the scalar snapshot, and the later
draw context's values remain open.

The adjacent interface I=M+`0x140` has table `0x010B78C4`,
installed at `0x00B9A634`. Binding stores M at I+4 at
`0x00B9A8DA`. Its slots 1 and 2 test I+4 for null at
`0x00B9A393/0x00B9A3A3` before forwarding on M. Those are
separate adapter entries. The scalar writer uses M's primary table
and has no local null guard for its world or returned renderer.
Their current identity and lifetime must support those accesses.

The c200 request samples the retained scalar global. The c171 request
samples the quad prepared during the admitted draw walk. The static
joins do not establish a shared renderer, sampling epoch or unchanged
value between these callbacks. Handle retention, ordinary shader
selection and later reflected parameter writes remain draw conditions.
No constructor value fixes either current input.

Reproduce with the selected embedded pixel CTAB and original PE windows
`0x00C11250..0x00C1132D`, `0x00C1118E..0x00C11223`,
`0x00C10E40..0x00C10F30`, `0x00C10BFC..0x00C10C15`,
`0x00C10646..0x00C10662`, `0x00BF77B2..0x00BF78B6`,
`0x00B9A390..0x00B9A3D7`, `0x00B9A62A..0x00B9A663`
and `0x00B9A8AD..0x00B9A900`. Resolve both context tables,
the name strings and the RaptureWorld slot through the PE section map.

### Visible arithmetic of the ordinary line programs

STATIC. This is the selected default pair with vertex Bool register 0
clear, the ordinary white fallback texture bound and finite shader
inputs. The vertex program reads POSITION0 and COLOR0 from the line
stream. It scales and offsets the position XYZ by `ModelBBoxScale`
and `ModelBBoxOffSet` at c169 and c170. The position has an implicit W
of 1 for the selected FLOAT3 input. Let p be that resulting position
quad and C be the unpacked vertex color.
[Direct3D vertex declaration types](https://learn.microsoft.com/en-us/windows/win32/direct3d9/d3ddecltype).

For any matrix group M, let M(p) be its four lane result. The shader
starts with row 1 times p.y, adds row 0 times p.x, then row 2 times
p.z and row 3 times p.w. Each row is the Float4 at that group's
corresponding register.

| Vertex result | Source |
| --- | --- |
| Clip position | M(p) for c8..11 |
| View depth | Negative Z of M(p) for c12..15 |
| TEXCOORD7.xy | Z and W of M(p) for c175..178 |
| TEXCOORD.xyz base | RGB of C multiplied by c181 |
| TEXCOORD.w | Alpha of C multiplied by c181.w |

Let near, far and exponent be c179.xyz and F be c180. For nonzero
far minus near, the fog term is
`pow(saturate((viewDepth - near) / (far - near)), exponent)`.
The shader takes the reciprocal of far minus near before multiplying
by viewDepth minus near. Its minimum with F.a becomes the amount used
to interpolate the linked RGB toward F.rgb. The alpha remains the product above.
The vertex program also outputs TEXCOORD4 from the supplied texture
coordinate and c171/c172/c174. Under finite sample coordinates and
the qualified one-texel fallback that sample contributes unit RGBA.

The pixel program reads TEXCOORD, TEXCOORD4.xy and TEXCOORD7.xy.
It multiplies the sampled texture with interpolated TEXCOORD. With
that product named U, the numeric RGB result before fixed blending is
`((U.rgb * c171.x + c171.y) * c171.z) * c200.x`. Its alpha is U.a.
The c171 and c200 here belong to the pixel register file. The shader
takes the reciprocal of interpolated TEXCOORD7.y and multiplies it
by interpolated TEXCOORD7.x to write its own depth.

The selected pixel program reads no other varying. A qualified
visible-line evaluator can use the listed values with explicit
current registers, without implementing the inactive skinning or
unused varying terms. Current fog, bbox, linked color,
[pixel latitude](#ordinary-pixel-latitude-inputs), depth inputs and
the original backend's numerical precision remain separate conditions.

Reproduce with the two byte ranges and digests in
[Default material and vertex format](#default-material-and-vertex-format).
Read the embedded CTAB and the instruction tokens for both programs.
Check Bool register 0, vertex output usages and the pixel input
declarations before isolating the visible arithmetic. The proof
requires no original device execution or program payload in the
repository.

## Remaining boundary

The preserved artifacts establish the selected resource's typed rain
reference, the conditional DrawEnv interpolation contract, the VFX context
producer, the application load's null receiver and the generic default
resource-query receiver. Deferred binding and placement provide the
conditional Qix group request. The installed group selects one child and
the native loader has a conditional population route. The ordinary graph
decoder, selected emitter-to-model reference, shader input profile and
texture dependency leave current draw inputs unresolved.

- The selected DAT's admitted DrawEnv objects and their population of the
  manager returned from complete resource `+0xD0`.
- Actual acquisition and delivery of nonnull bind-entry pointers to the
  selected rain object's slot 22. The dependency rows and complete fresh-bind
  ordering are established; historical bind vectors and pointer results remain
  unobserved.
  A separate nonnull initializer receiver and its concrete query interface
  remain unjoined to Weather; the generic default listener does not prove that join.
- Live selection and completion of the rain folder and instance, retention of
  the named dependencies, cached VINS group population before the lookup at
  `0x00BC05BD`, and the lookup result.
- Successful Qix group and child construction, child membership in the Qix
  context list, update delivery, emission and draw submission.

The [roof fade and weather change fade](weather-layout-effects.md#roof-fade)
set the alpha submitted to this effect. The step from that alpha to the
selected leaf tint is INFERRED.

Neither authored names nor the arithmetic above establish visible rain,
camera following, particle density, final opacity, or GPU submission. Those
claims require the missing native joins. This finding does not substitute an
assumed rain-effect implementation for them.
