# SystemTray moon indicator

The standard SystemTray `MoonPhaseIconControl` selects one ordinary icon
from the NetworkModule's whole-second clock. The ID selects a standalone
installed image in the form's declared control box.

## Sources and method

All native addresses are VAs in retail `ffxivgame.exe`, build
`2012.09.19.0001`, PE32 x86, image base `0x00400000`, size `15996808`,
SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Ghidra xrefs and decompilation located the factory, constructor and callback.
LLVM objdump and PE section mapping checked the instructions and referenced
data. Installed GTEX fields and file digests were read with Python struct
and hashlib. The evidence comes from static analysis.

The authenticated standard form, its decode method and Desktop static-slot
ownership are recorded in
[SystemTray ClockLabel and DateLabel](system-tray-clock-and-date.md#sources-and-method).
That form is `client/sqwt/widget/SystemTrayWidget.form`, `3531` bytes,
SHA-256 `99f149a8517331eb013706ac1396332e94b28a554c5ad1b430efbe2260c56b97`.
Its decoded identity is `3523` bytes, SHA-256
`8ab2af3e7144d12608090c3372803cc31e81f0e1681a64087b5a6612d289e8c0`.
The selected node is `CustomControl_Moon`, Type `MoonPhaseIconControl`,
Width `28`, Height `28`, IsHitTestVisible `False`, Help.Type `1` and
Help.Value0 `@75692`. It is an ordinary child of the form's horizontal
StackPanel, before the calendar grid. It declares no Visibility value.

## Construction and timer

STATIC. Factory `0x00549330` compares the requested type with literal
`MoonPhaseIconControl` at `0x005498C1..0x005498D2`, allocates `0x320`
bytes at `0x005498D6..0x005498DB`, then calls constructor `0x006A1770`
at `0x005498F9`. The RTTI name at `0x012BD3C0` is
`.?AVMoonPhaseIconControl@CustomControl@SqwtInterface@Main@Application@@`.

STATIC. The constructor calls IconControl constructor `0x0096A230` at
`0x006A179C`. It installs class tables `0x00FCCE44`, `0x00FCCD1C` and
`0x00FCCD04` at offsets `+0`, `+0xB4` and `+0x194`, respectively.
It builds callback subobject `+0x2C0` through `0x006A1920` with the
control itself and callback `0x006A1680` at `0x006A17AB..0x006A17D5`.
Timer `+0x2D8` is constructed through `0x00987090` at `0x006A17F2`.
The supplied owner/interface is retained at control `+0x318` at
`0x006A1810`. Reset `0x009871C0` at `0x006A181E` receives due 0 and
period 250 ms. The constructor then sets SqwtStyle to `LAB_null` through
`0x0092F4C0` at `0x006A1848`.

The [timer dispatcher](sqwt-timer-label.md#timer-dispatch) controls the
first admitted callback visit. Due zero schedules that first visit. Destructor
`0x006A1880` destroys the embedded timer at `0x006A18CC..0x006A18D2`.

## Clock input and icon output

STATIC. Callback `0x006A1680` loads the retained owner at
`0x006A16BA`, calls `0x004D7460` at `0x006A16C0`, then reads unsigned
dword `NetworkModule+0x30C` at `0x006A16C5`. Call that value `S`.
The [network clock contract](../actor/cast-timing-clock.md) owns its
whole-second unit, constructor seed and packet synchronization.

STATIC. Unsigned arithmetic at `0x006A16CB..0x006A16E0` produces
`icon = 255 + ((((S / 4200) & 31) + 4) >> 2)`, with integer division.
The masked day index is `0..31`, so the resulting icon is `256..263`.
The explicit unsigned comparison at `0x006A16E5..0x006A16EA` skips the
write only when the result exceeds `263`.

STATIC. The accepted result is formatted as decimal using `%d` at
`0x006A16EC..0x006A16F9`, converted through `0x00447CF0` at
`0x006A171E`, then sent to IconControl setter `0x0096A010` at
`0x006A172E` with trailing operands `0, 1`. That setter forwards through
`0x009BA4E0` with IconDatas descriptor `0x0135B23C` and callback
`0x0096A040`. The
[ordinary IconControl path](sqwt-icon-control-textures.md#observed-numeric-input-and-resource-resolution)
owns decimal ID parsing and resource resolution. Each admitted callback
requests the current IconDatas value.

The HUD uses the unsigned `S` calculation above. The [sky moon phase](sun-moon-orientation.md#moon-phase-index) uses its own formula and an override input.

## Installed resources

The [ordinary resource calculation](../actor/player-nameplate-icons.md#form-and-resource-evidence)
maps IDs `256..263` to `0x1C590100..0x1C590107`. Each is a standalone
GTEX under the contributor's install root. All eight have size `4128`,
format index `4`, one mip, flags `0`, width and height `32`, depth `1`,
surface-table base `24` and source-data base `32`. Their single surface
has relative offset `0` and encoded size `4096`.

| Icon ID | Installed path | SHA-256 |
|---:|---|---|
| 256 | `data/1C/59/01/00.DAT` | `525f589170d7e4d2819e06acee85835e188e3e28d6d2d52af280d306f207c6e6` |
| 257 | `data/1C/59/01/01.DAT` | `353d953233f48430d589653e062ace24ba29ecb5aa729d7d5e7b05944f4eeae5` |
| 258 | `data/1C/59/01/02.DAT` | `7ce177b7687ef24fd01f52f1a3cadd3f3418a932326087bf7fa9480d36f837ac` |
| 259 | `data/1C/59/01/03.DAT` | `965e3e43b2da29fba798fcf9a0903e0f7ca7d505184b4168fac0c5959a17ed65` |
| 260 | `data/1C/59/01/04.DAT` | `d25f1a2098b759fb5049c16b666dcbdca533c6be20162e1943e41e91f7fd7095` |
| 261 | `data/1C/59/01/05.DAT` | `2b445e95c226d00b8424de4e09d8f2b05c26a6dae9a1cce2e80298f9b1493d90` |
| 262 | `data/1C/59/01/06.DAT` | `671c67b735a5bc9655618f0b2d7085da2ba87a3312e9cc0cc661f892e0407c63` |
| 263 | `data/1C/59/01/07.DAT` | `473d5770ed84b6b469a1052faf59c85a3e586e6917f1d76452c22ad9aa40f99c` |

Reproduction reads GTEX multi-byte fields as big-endian at the offsets in
[the native GTEX loader](gtex-pwib-loader.md), verifies the file digest,
then inspects the stated factory, constructor and full callback interval
`0x006A1680..0x006A176D`. The control declares a 28 by 28 box and the
texture measures 32 by 32. The
[IconControl geometry contract](sqwt-icon-control-textures.md#observed-local-image-geometry)
owns destination sizing and unresolved-resource suppression.

## Composition limits

STATIC. The selected standard form participates in Desktop static slot 11
and its conditional mode-8 visibility path, as recorded in
[Desktop ownership](system-tray-clock-and-date.md#standard-form-and-desktop-ownership).
The timer requests IconDatas through the current control.

UNKNOWN. Current slot and form lifetime, effective ancestor visibility,
resource readiness, layout scale and final screen position require the
consumer's current receipts. First-frame timing, live cadence, SD
composition, other tray contents and named meanings for the images remain open.
