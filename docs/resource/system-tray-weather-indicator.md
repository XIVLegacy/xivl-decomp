# SystemTray weather indicator

The standard SystemTray `WeatherIconControl` selects an ordinary icon from
the current MapLayoutElement's weather ID. Fixed cases need no time or sky
sample. Two cases also read the current zone, and one clear-weather arm
reads a retained special-event work word through the UI-data object.

## Sources and method

All native addresses are VAs in retail `ffxivgame.exe`, build
`2012.09.19.0001`, PE32 x86, image base `0x00400000`, size `15996808`,
SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Ghidra xrefs and decompilation located the factory, callback and weather
reader. LLVM objdump and PE section mapping checked their instructions,
switch tables and referenced data. Python struct and hashlib checked the
installed GTEX fields and digests. This is static evidence. No retail
process or visible frame supplied these observations.

The authenticated standard form, decode recipe and Desktop owner are in
[SystemTray ClockLabel and DateLabel](system-tray-clock-and-date.md#sources-and-method).
The carrier is `client/sqwt/widget/SystemTrayWidget.form`, `3531` bytes,
SHA-256 `99f149a8517331eb013706ac1396332e94b28a554c5ad1b430efbe2260c56b97`.
Its decoded identity is `3523` bytes, SHA-256
`8ab2af3e7144d12608090c3372803cc31e81f0e1681a64087b5a6612d289e8c0`.
The selected `CustomControl_Weather` has Type `WeatherIconControl`,
Width `28`, Height `28`, IsHitTestVisible `False`, Help.Type `1` and
Help.Value0 `@75693`. It is a child of the horizontal StackPanel between
the moon control and calendar grid. It declares no Visibility value.

## Native lifecycle

STATIC. Custom-control factory `0x00549330` compares literal
`WeatherIconControl` at `0x0054985D..0x0054986E`, allocates `0x328`
bytes at `0x00549872..0x00549877`, and calls constructor `0x006A1370`
at `0x00549895`. The RTTI name at `0x012BD2E8` is
`.?AVWeatherIconControl@CustomControl@SqwtInterface@Main@Application@@`.

STATIC. The constructor calls IconControl constructor `0x0096A230` at
`0x006A139C`. It installs class tables `0x00FCC82C`, `0x00FCC704` and
`0x00FCC6EC` at offsets `+0`, `+0xB4` and `+0x194`, respectively.
At `0x006A13AB..0x006A13D5` it builds callback subobject `+0x2C0`
with the control itself and callback `0x006A1030`. It constructs timer
`+0x2D8` through `0x00987090` at `0x006A13F2`, retains the supplied
owner at `+0x318` at `0x006A1413`, and initializes cached icon
`+0x31C` to `-1` at `0x006A1419`. Reset `0x009871C0` at
`0x006A1427` receives due 0 and period 250 ms. It then requests style
`LAB_null` through `0x0092F4C0` at `0x006A1451`.

The constructor does not directly call the callback. The shared
[timer dispatch](sqwt-timer-label.md#timer-dispatch) owns the first
admitted visit and its lack of a visibility test. Destructor `0x006A1480`
destroys the embedded timer through `0x00986C30`, the callback through
`0x00986AB0`, then the IconControl base through `0x0096A160`.

## Current map and weather input

STATIC. Callback `0x006A1030` reads retained owner `C` at control
`+0x318` at `0x006A106B`, then calls `0x004D7390` at `0x006A1071`.
That getter returns `[C+0x4E0]`, the current MapLayoutElement `E`.
The [container identity](../event/airship-scene-sequence.md#map-loading-state-and-writers)
distinguishes this owner from the main-envelope receiver. A null result
returns at `0x006A1076..0x006A1078`, without changing the cached icon,
Visibility or IconDatas.

STATIC. With a current element, `0x006A1082` calls reader `0x0059DF20`.
Its priorities are:

| Condition | Result | Native range |
|---|---|---|
| `E+0x9C != 0` | That dword | `0x0059DF21..0x0059DF29` |
| Otherwise `E+0xB0 != 0` | That dword | `0x0059DF2B..0x0059DF33` |
| Otherwise | Region-default lookup below | `0x0059DF35..0x0059DF7E` |

STATIC. The last branch chooses nonzero region key `E+0x94`, otherwise
`E+0xAC`. With a nonzero key, it calls `0x00623C60`, which returns global
pointer `0x0133DEF4`, and uses the manager at that object's `+0x154`.
It requires the manager's vector `+0x0C/+0x10` to be nonempty.
`0x0079B380` returns the first RegionInfo whose `+0xB0` matches the key.
A match reaches `0x0079B190(0)` at `0x0059DF72..0x0059DF76`.

STATIC. `0x0079B190` walks the RegionInfo child vector `+0xC0/+0xC4`
in order and considers only children with type `+0x5C == 0`. It returns
an exact key `+0x58` match to the supplied zero if present. Otherwise it
retains the first nonzero qualifying key, or returns zero when none exists.
This is the same
[region normalization](../net/weather-transition-runtime.md#region-lookup-and-resource-key)
helper with argument zero. It is not a reverse lookup of an active effect
resource key. Missing region or lookup match also returns zero. Current
global and manager lifetime remain invocation conditions.

### Packet publication

The [weather packet path](../net/weather-transition-runtime.md#packet-fields-and-publication)
owns opcode `0x000D`. At `0x0059CF79` its application weather word is
zero-extended from packet `+0x10`. Nonzero IDs store at `E+0xB0` at
`0x0059CFAB` and store duration byte at `E+0xB4` at `0x0059CFB1`.
The pending byte `E+0xBB` is set at `0x0059CFB8`, including for a zero ID.

STATIC. With that pending byte and nonzero `E+0x94`, the update supplies
the retained ID and duration to `0x0059E4D0` at
`0x0059EC7D..0x0059EC9F`. For a nonzero supplied ID, that helper publishes
duration, stores the ID at `E+0x9C` at `0x0059E4F4`, then publishes scene
selector `0x0C` at `0x0059E4FE`. Its common tail clears `E+0xB0` and
`E+0xBB` at `0x0059E510..0x0059E516`. Thus a nonzero retained `+0x9C`
has priority over a newer pending `+0xB0` in the icon reader. The element's
constructor `0x0059EE50` initializes both fields to zero. These writes do
not prove the relative scheduling of a particular timer and packet update.

## Selected icon table

STATIC. `0x006A1087..0x006A109C` bounds `weather - 8001` to `0..31`,
then uses byte table `0x006A128C` and target table `0x006A1250`.
The fixed arms are:

| Weather ID | Icon ID | Arm |
|---:|---:|---|
| 8002 | 248 | `0x006A1102` |
| 8003 | 249 | `0x006A110C` |
| 8004 | 250 | `0x006A1116` |
| 8006 | 251 | `0x006A111D` |
| 8007 | 252 | `0x006A1124` |
| 8010 | 253 | `0x006A112B` |
| 8012 | 254 | `0x006A1132` |
| 8014 | 799 | `0x006A1140` |
| 8017 | 255 | `0x006A1139` |
| 8030 | 1108 | `0x006A1193` |
| 8031 | 1107 | `0x006A118C` |
| 8032 | 1109 | `0x006A1185` |

STATIC. The contextual arms read zone `E+0x98`. Its
[SetMap source](../actor/zone-initialization-inputs.md#received-numeric-and-string-inputs)
is the application zone dword, separate from the region key.

| Weather ID | Current zone | Selected icon | Native range |
|---:|---|---|---|
| 8001 | 257 | 1100 | `0x006A10CC..0x006A10D1` |
| 8001 | 134, 160, 180, 232, 233, 234 or 244 | 1109 if unsigned word `[C+0x510+0x38] == 20`, otherwise 1108 | `0x006A10D6..0x006A10F3` |
| 8001 | Every other zone | 247 | `0x006A10F8..0x006A10FD` |
| 8028 | 238 | 931 | `0x006A1170..0x006A1175` |
| 8028 | 239, 250 or 256 | 1023 | `0x006A1177..0x006A117C` |
| 8028 | 257, 267 or 268 | 1101 | `0x006A117E..0x006A1183` |
| 8028 | Every other zone | 799 | `0x006A1140..0x006A1145` |

The zone selector tables are `0x006A12B8 / 0x006A12AC` for 8001 and
`0x006A1344 / 0x006A1334` for 8028. The clear arm reaches the UI-data
object through `0x004D7470`, which returns `C+0x510`, then compares its
word `+0x38` to `0x14` at `0x006A10E3`. The
[event-work copy](#clear-weather-event-work-word) below establishes this
word's packet producer. Its current retained value remains an input.

STATIC. Every other weather ID selects zero. This includes unused entries
within `8001..8032` and IDs outside that interval. No default icon is
substituted for an unknown weather.

### Clear-weather event-work word

STATIC. Let `U = C+0x510`, the same object returned by `0x004D7470`
to the weather callback. Container constructor `0x004DBF40` forms that
address at `0x004DC00D` and calls `0x00577FD0` at `0x004DC03D`.
The latter zeroes the unsigned word `U+0x38` through a 16-bit store at
`0x00578067`. This is construction initialization, not a packet value or
proof of a later reset on zone change, reconnect or profile replacement.

STATIC. The [receive dispatcher](../net/receive-dispatch-ranges.md)
receives `C` and forms `U` in EBX at `0x004DC6EA`. Before the opcode
switch, its two gates at `0x004DC6D5..0x004DC700` can reject every
opcode except `0x0004`. The
[gate contract](../net/combat-result-element.md#element-resolution)
owns these conditions. The call at `0x004DC715` also precedes the
switch, so this section describes the admitted path after that call.

STATIC. High-range table byte `0x004DD607` selects index 43 for
opcode `0x0196`, whose target dword `0x004DD5A4` is `0x004DD384`.
That arm adds `0x10` to the game-message pointer at `0x004DD384`,
passes that application pointer and `U` to `0x00576050` at `0x004DD38A`.
The handler zero-extends the application's unsigned word `+0x02` at
`0x005760DC` and stores its low 16 bits to `U+0x38` at `0x00576108`.
There is no nonzero, changed-value or packed-flag predicate around this
store. An admitted zero word therefore writes zero as well.
The arm does not pass the message actor ID to this handler. The copy is
inline in the current receiver `C`, not in an actor selected from that ID.

The field is zero-based `eventWork0` in
`xivl-client-structs:manifests/data_dependency_overlay.json`,
`s2c_0x0196`, and opcode `0x0196` is catalogued in
[xivl-opcodes](https://github.com/XIVLegacy/xivl-opcodes/blob/main/opcodes.json)
as `SetSpecialEventWorkPacket`. Application offsets here exclude the
16-byte game-message prefix. They are not the generated capture-body
offsets of a different prefix view.

STATIC. The same handler supplies that first word to `0x0075D2D0`,
which stores it at state `+0x8C` at `0x0075D32A`. Its state is reached
through `[U+4]+0x10C`, as established by the
[player profile owner join](../event/player-profile-work-accessors.md#owner-join).
The [work writer and getter](../event/player-profile-work-accessors.md#work-writer)
record the first word as `SpecialEventWork[9]` and the unsigned getter
through `0x0075D3A0`. The weather control reads the direct `U+0x38`
copy. It does not call the Lua getter or wait for an area-weather change.
The [seasonal control-plane contract](../event/seasonal-control-plane.md#player-event-work)
separately establishes other uses of index 9 and keeps event work apart
from area weather.

STATIC, bounded writer search. An LLVM linear disassembly scan of
`0x00570000..0x0057C000` found only `0x00576108` and `0x00578067`
as non-stack 16-bit MOV stores at receiver displacement `+0x38`.
Their receivers are the packet handler's `U` and constructor's `U` above.
The same whole-image scan found no 16-bit MOV store at displacement
`+0x548`, the corresponding container-relative offset. These scans do
not exclude aliases, computed addresses, wider overlapping stores or
memory-copy paths. No additional writer to this exact UI-data word was
established, and reset behavior across later owner reinitialization remains
UNKNOWN. Construction zero must not be substituted for an unobserved
current event-work word.

## Change and absence behavior

STATIC. At `0x006A1198..0x006A119E`, an icon equal to cached `+0x31C`
returns without property writes. Equality is on the selected icon, not the
weather ID. On a changed zero result, `0x006A11B5..0x006A11B8` writes
Visibility `0` through `0x0093C2A0`. It does not clear IconDatas.
On a changed nonzero result, `0x006A11BF..0x006A11C2` first writes
Visibility `2`, then formats the ID as decimal and writes IconDatas through
`0x0096A010` at `0x006A1209`, with trailing operands `0, 1`.
The normal-return tail records the selected icon at `0x006A1222`.

The Visibility setter uses descriptor `0x013596BC`. The IconDatas setter
uses descriptor `0x0135B23C` and callback `0x0096A040`, as in the
[ordinary IconControl path](sqwt-icon-control-textures.md#observed-numeric-input-and-resource-resolution).
The ordinary Visibility values are collapsed `0` and visible `2`.
A first callback with unknown weather differs from no current map: the
former changes cache `-1` to `0` and collapses the control. The latter
leaves cache `-1` and all presentation state untouched. With an existing
control, no current map preserves its previous state.

## Installed icons

The [ordinary icon resource calculation](../actor/player-nameplate-icons.md#form-and-resource-evidence)
maps every selected ID here to `0x1C590000 + icon`. The following
contributor-supplied resources exist under the install root. All are
standalone GTEX of `4128` bytes, format index `4`, one mip, flags `0`,
width and height `32`, depth `1`, surface-table base `24`, source-data
base `32`, and one surface with relative offset `0` and encoded size `4096`.

| Icon ID | Resource ID | SHA-256 |
|---:|---|---|
| 247 | `0x1C5900F7` | `8b5c1adc3b9bd04ce7b83c180d1c5487fa56c8fd1d5439d73a10f84417764efb` |
| 248 | `0x1C5900F8` | `8b3345aad9e87ea1b552979cc3df07ab04451a575fafa4d98a9951fe7077fc42` |
| 249 | `0x1C5900F9` | `4a1c918cc3f8d813c5f1c5d9184a1eded18cb06b0471c8ad595fd24e342019f7` |
| 250 | `0x1C5900FA` | `f65b95cc7fba72b58248bb7f03cf8363e3535f0f65eb7061ed7bcdf35e5e3ef7` |
| 251 | `0x1C5900FB` | `8a0ece56db13c6b8b5482f94de41ee0f6df31714f611cb164c11c47b9f7b7a3f` |
| 252 | `0x1C5900FC` | `df72182e7830a7df571d7db967807b41170fdd9e05743baa45173aa6783ded0c` |
| 253 | `0x1C5900FD` | `a9bcb5d171f03ddbea3277af25ba0cd29782cc0c5c7f3cb802380ab36a18f6c0` |
| 254 | `0x1C5900FE` | `01c5b1096f4b1b68e11297ed9124c93be01b8791f8fe08acc4540a9519b44b62` |
| 255 | `0x1C5900FF` | `cb969d0f8b59f7a2e95b4cd4be0fda11728d74b9bcec377c52963c72f42adb40` |
| 799 | `0x1C59031F` | `3316a794282439d1bcb0c883b3b60c3fbd779fe39d7a406e37dafe59b553d708` |
| 931 | `0x1C5903A3` | `fbcde6d8a94b108c12cd54f96886a027fd37fc18265866cae58264c500677716` |
| 1023 | `0x1C5903FF` | `9de6e55b8b09091e1fc662e279e0941c1218bbee8c2832f51d49e459b3e25a62` |
| 1100 | `0x1C59044C` | `ea6b02ddc89b0f707491ea59c4ecb7bf967607eb8225e05ef038fca98971d139` |
| 1101 | `0x1C59044D` | `85e4c611ad0cdedbe55c02298103601cc0ae42ad22560ca858b7fc2adbd517c4` |
| 1107 | `0x1C590453` | `3b488188fed8f7324e541fb1650bf35e2032fddb02207085e7e2b147eb5156c4` |
| 1108 | `0x1C590454` | `644187a5a7043fc1a028b0bc98771289cdce9f43364ab459a05e5f90fe94f9ee` |
| 1109 | `0x1C590455` | `b800f54f5ce598e6f5fe612def2930a8ae3f67008aba545505e1b83718a62491` |

Resource bytes name `data/AA/BB/CC/DD.DAT`, so icon 252 is
`data/1C/59/00/FC.DAT`. The [GTEX loader](gtex-pwib-loader.md) owns
big-endian field offsets. The
[IconControl geometry](sqwt-icon-control-textures.md#observed-local-image-geometry)
contract separates declared destination size from source texture dimensions
and suppresses drawing while resource resolution returns zero.

## Bounded display and reproduction

The fixed cases and qualified zone-only arms provide a display path from
the exact retained map input through ordinary installed icons. The seven
clear zones additionally require the current UI-data event-work copy.
Construction zero alone does not establish a later current clear variant.
An admitted `0x0196` application word identifies
the packet-supplied input for that owner, without proving a historical
event policy or current retail session.

The [Desktop slot-11 path](system-tray-clock-and-date.md#standard-form-and-desktop-ownership)
owns the tray's conditional root visibility. Current form and slot lifetime,
ancestor visibility, timer admission, retained map identity, global manager
readiness, resource availability, layout scale and final screen position
remain consumer conditions. This page establishes no SD composition,
visible weather particles, live cadence, or physical interaction.

Reproduce against the identified PE by reading the full callback
`0x006A1030..0x006A124F`, the stated switch tables, constructor
`0x006A1370`, reader `0x0059DF20`, helpers `0x0079B380` and
`0x0079B190`, and packet/publication windows above. For the event-work
word also inspect `0x004DC00D..0x004DC03D`, `0x00577FD0..0x00578067`,
`0x004DC690..0x004DC74F`, `0x004DCFE3..0x004DCFFE`,
`0x004DD384..0x004DD390`, and `0x00576050..0x0057613F`.
Resolve original bytes
through the PE section table before decoding instructions or data. Decode
the selected standard form in memory with the linked recipe and check GTEX
headers and digests from the explicit resource IDs. No native body, decoded
markup or image payload belongs in the public evidence.
