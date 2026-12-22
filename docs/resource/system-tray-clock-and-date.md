# SystemTray ClockLabel and DateLabel

The standard `SystemTrayWidget` contains native `ClockLabel` and `DateLabel`
custom controls. Both are TextBlock subclasses and read the NetworkModule's
whole-second clock. The selected standard form establishes their placement.
The other tray controls' contents and live retail presentation remain open.

## Sources and method

All native addresses are VAs in `ffxivgame.exe` build `2012.09.19.0001`, PE32
x86, image base `0x00400000`, size `15996808`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Ghidra decompilation and xrefs located the paths. LLVM objdump instructions
and mapped PE data checked the calls, operands, tables and separator strings.
The evidence comes from static analysis.

The contributor-supplied installed standard carriers have these identities.
Decoded XML was checked in memory with the basename-key SQEX Blowfish reader
and an encrypt-back comparison.

| Carrier | Stored bytes / SHA-256 | Decoded bytes / SHA-256 |
|---|---|---|
| `client/sqwt/widget/SystemTrayWidget.form` | `3531` / `99f149a8517331eb013706ac1396332e94b28a554c5ad1b430efbe2260c56b97` | `3523` / `8ab2af3e7144d12608090c3372803cc31e81f0e1681a64087b5a6612d289e8c0` |
| `client/sqwt/widget/SystemTrayWidget.tpl` | `2096` / `70b076d311ddda4036e0c9084ced9fdda658b896b3e39c5b50b0f42b66c2f8db` | `2088` / `8b0418cb300145ef1b94a6f72292f8b4902549fd4bef8435ce3beb89172ff6e3` |

The installed Lua carriers under `client/script/n1635q/` are:

| Logical source | LPB carrier | Bytes / SHA-256 |
|---|---|---|
| `widget/systemtraywidget` | `rlrq5xqs9ln1635q.le.lpb` | `266` / `e030faac48b186b01d1a69032c7d5728181ba55f8abb1455925d00db082cff02` |
| `widget/desktopwidget_connector` | `65rzqvun1635q_7vww57qvs.le.lpb` | `213487` / `0f8ca1585bb97c40d36cbf120dd3f6fa6351927c4530e3fad76a71582af95425` |

Use `xivl-client-scripts:tools/retail_script.py` `decode_lpb` and
`tools/build_quest_contracts.py` `ChunkReader`, `instruction` and `states_for`
to reproduce the instruction locators below. PCs are zero based. LPB offsets
include the 13-byte header. The decoded chunks have SHA-256
`94ab9b707b97034b889fbd0a225ffc4d8f31521edc1fcce685c91be9146ed438`
and `685a0a6dda2d4ae6fe06a9c684e57efd7e819938e145cb1a4a65df56555bd621`,
respectively. The metadata counterpart is
`xivl-client-scripts:lua/registry.json`, logical sources above.

## Native control lifecycle

STATIC. The custom-control factory `0x00549330` compares the selected type
against `ClockLabel` at `0x00549795`, allocates `0x3B8` bytes and calls
`0x006A0AF0` at `0x005497CD`. The adjacent DateLabel arm calls `0x006A0F20`
at `0x00549831`. Each constructor calls TextBlock constructor `0x00955800`.

| Control | Constructor | Callback | Embedded callback / timer | Due / period |
|---|---|---|---|---|
| ClockLabel | `0x006A0AF0` | `0x006A0910` | `+0x358` / `+0x370` | `0` / `1000` ms |
| DateLabel | `0x006A0F20` | `0x006A0DC0` | `+0x358` / `+0x370` | `0` / `10000` ms |

STATIC. Clock construction installs its callback at
`0x006A0B29..0x006A0B53`, constructs the timer through `0x00987090` at
`0x006A0B70`, retains the supplied owner/interface at `+0x3B0` at
`0x006A0B8B`, and resets the timer through `0x009871C0` at `0x006A0B91`.
Date construction does the corresponding work at `0x006A0F59..0x006A0FC1`,
including its `10000` period at `0x006A0FB0` and owner store at `0x006A0FBB`.
Neither constructor directly invokes its text callback.

The shared [timer dispatch](sqwt-timer-label.md#timer-dispatch) owns the
first admitted visit, clock units and absence of a visibility test in that
dispatcher. Due zero does not prove that the label has text before that
visit. Clock destructor `0x006A0870` destroys the embedded timer at
`0x006A08BC..0x006A08C2`, the callback at `0x006A08CD..0x006A08E1`, then the
TextBlock base at `0x006A08EE..0x006A08F0`.

## Clock text

STATIC. `0x006A093F..0x006A094A` uses the retained owner `+0x3B0`, calls
`0x004D7460` and reads unsigned dword `NetworkModule+0x30C` as `S`.
The [network clock contract](../actor/cast-timing-clock.md) establishes its
whole-second unit, constructor seed and packet synchronization.

`0x006A0952..0x006A0994` uses unsigned 64-bit multiply/divide and remainder:

```text
hour = floor((u64(S) * 24) / 4200) % 24
minute = floor((u64(S) * 1440) / 4200) % 60
```

STATIC. The callback creates a stream through `0x005440F0(3, 1)`, requests
width 2 for the hour through `0x009D171F` at `0x006A09B8`, inserts the hour
at `0x006A09EC`, then inserts the colon literal at `0x00FCB970` through
`0x006A09F2`. It applies width 2 for the minute at `0x006A0A0E`, explicitly
sets fill byte `0x30` at `0x006A0A21`, then inserts the minute at
`0x006A0A25`. Hour insertion retains the current fill byte.

STATIC. Stream construction `0x00543600` initializes fill using input
`0x20` at `0x0054367A..0x0054368C` through `0x005416C0`, whose ctype
virtual `+0x18` supplies the byte. The default ctype table `0x00FA0E24`
selects identity function `0x00540260` there. Calendar integer insertion
`0x004E75F0` calls the numeric facet through `0x004E3D70`, virtual slot
`+0x18`. The default table `0x00F91BC8` has `0x004E7A60` at that slot.
It reaches the shared padder `0x004E6FA0` at `0x004E7ACE`. The
[width and fill contract](sqwt-timer-label.md#width-and-fill) establishes
leading padding under initial flags `0x201`.

INFERRED under those default facets. The output is space-padded `H:MM`
to width 2 for the hour and zero-padded for the minute. For example,
`S=0` yields ` 0:00`, and `S=175` yields ` 1:00`. An alternate facet or locale replacement could change the
output. The callback directly formats the time.

STATIC. The extracted string is converted at `0x006A0A48`, then passed to
TextBlock setter `0x009556A0` at `0x006A0A63` with trailing operands `0, 1`.
That setter uses descriptor `0x0135A300` through `0x009BA4E0`. The callback writes text. NetworkModule construction supplies its
pre-packet local-time seed.

## Date text

STATIC. Date callback `0x006A0DC0` reads the same owner and clock field at
`0x006A0DEF..0x006A0DFA`. Its unsigned arithmetic at
`0x006A0E00..0x006A0E31` produces:

```text
month = floor(S / 134400) % 12 + 1
day = (floor(S / 4200) & 31) + 1
```

STATIC. The stream inserts month at `0x006A0E4D`, slash literal
`0x00FCBF88` at `0x006A0E53`, then day at `0x006A0E5D`. There is no width
or fill manipulator. Under the checked default numeric facet this is
unpadded `M/D`, including `1/1` for `S=0`. The converted string goes to
the same TextBlock setter at `0x006A0E9A` with trailing operands `0, 1`.
The callback writes the month and day text from the NetworkModule value.

## Standard form and Desktop ownership

STATIC, selected standard form. `Window_SystemTrayWidget` is right/top
aligned with Margin `0,32,32,0`, FontSize `11`, FontStyle `Italic`,
FontEdge `True`, style `WIN_null` and Focusable `False`. Its horizontal
StackPanel is not hit test visible. `Grid_Calendar`, Margin `1,1,4,1`,
is vertically centered and has two Auto rows. `CustomControl_Date` is a
right-aligned DateLabel in row 0. `CustomControl_Clock` is a right-aligned
ClockLabel in row 1. Neither has explicit Width, Height or initial Text.
Both declare IsHitTestVisible `False`. These selected nodes and ancestors
declare no Visibility value.

STATIC, installed DesktopWidget. `setDefaultWidgetLocation`,
`root/proto142` PC 109, LPB `0x14AC9`, calls
`createStaticWidget(11, "SystemTrayWidget", nil, 1, true)`.
`createStaticWidget`, `root/proto518` PCs 12-13, calls `createWidget` then
stores the result in `work.widget[slot]`. `SystemTrayWidget.init`,
`root/proto0`, contains only its return instruction.

STATIC. In `setDesktopModeDetail`, `root/proto149`, the mode-8 arm makes
register 12 true at PC 128, LPB `0x15857`. The common PCs 251-254,
LPB `0x15A43..0x15A4F`, apply that register through
`setStaticForceVisible(11, flag)`. `root/proto151` PCs 2 and 5,
LPB `0x16158` and `0x16164`, resolve the static widget then call its
`forceVisible(flag)`. Current form completion and visibility in a retail run remain open. The
text callbacks run independently of keyboard focus.

## Bounded consumer and remaining limits

The clock input is the current unsigned whole-second NetworkModule value.
The retained packet clock supplies that value in a consumer. The daylight
clock reads the same seconds but
[converts them separately](eorzea-clock-source.md#which-clock-drives-what).
Both formats use the numeric stream and literal separator.

Clock and Date form one useful bounded body because Date reserves the upper
Auto row and contributes to the calendar width. Removing or collapsing Date
changes this layout. The selected form also contains connection, moon,
weather and support custom controls. Their native contents, visibility
and contribution to layout remain open.

UNKNOWN. Complete selected form/style admission, intrinsic text measurement,
effective inherited visibility, current Desktop mode and slot lifetime must
still be qualified by the consumer. The SD form, runtime timer cadence,
physical display coordinates, first rendered text relative to form completion
and input routes remain open.
