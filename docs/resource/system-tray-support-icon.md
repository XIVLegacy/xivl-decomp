# SystemTray support icon

The standard SystemTray SupportModuleIconControl copies one installed icon
ID and blinks it while a retained support-module byte is nonzero. Its timer
alternates Visible and Hidden. An inactive transition requests Collapsed.
The selected main-module packet consumer is distinct from the transport
callback that returns without processing the same opcode.

## Sources and standard declaration

All native addresses are VAs in retail `ffxivgame.exe`, build
`2012.09.19.0001`, PE32 x86, image base `0x00400000`, size `15996808`,
SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Ghidra CLI supplied xrefs, disassembly and decompilation leads. LLVM objdump
and PE section mapping checked instructions, table cells and RTTI data.
Python struct and hashlib checked the installed resource. No retail process,
packet injection or visible frame supplied these native findings.

The standard form is `client/sqwt/widget/SystemTrayWidget.form`, `3531`
bytes, SHA-256
`99f149a8517331eb013706ac1396332e94b28a554c5ad1b430efbe2260c56b97`.
Its decoded identity is `3523` bytes, SHA-256
`8ab2af3e7144d12608090c3372803cc31e81f0e1681a64087b5a6612d289e8c0`.
The [calendar contract](system-tray-clock-and-date.md#sources-and-method)
owns its basename-keyed SQEX recipe and conditional Desktop static-slot-11
ownership.

OBSERVED. `CustomControl_Support` declares Type
`SupportModuleIconControl`, Width and Height `28`, IsHitTestVisible
`False`, IntData.Value0 `447`, Help.Type `1` and Help.Value0 `@75696`.
It declares no Visibility, IconDatas, command or child markup. It is the
last child of an unnamed horizontal StackPanel, after `Grid_Main`,
`CustomControl_Moon`, `CustomControl_Weather` and `Grid_Calendar`.
The StackPanel declares SqwtStyle `NULL` and IsHitTestVisible `False`.
The control's remaining ancestors are the unnamed Grid and
`Window_SystemTrayWidget`. This page admits only this standard declaration.

## Construction and first timer visit

STATIC. Factory `0x00549330` compares the type literal at
`0x00549925..0x00549938`, requests `0x328` bytes and calls constructor
`0x006A1BD0` at `0x0054995D`. RTTI descriptor `0x012BD490` names
`.?AVSupportModuleIconControl@CustomControl@SqwtInterface@Main@Application@@`.
The constructor calls IconControl constructor `0x0096A230` at
`0x006A1BFA`, then installs tables `0x00FCD45C`, `0x00FCD334` and
`0x00FCD31C` at offsets `+0`, `+0xB4` and `+0x194`.

It constructs callback subobject `+0x2C0` through `0x006A1D50`, with
the control and callback `0x006A1A80`, at
`0x006A1C0A..0x006A1C33`. Timer `+0x2D8` is constructed through
`0x00987090` at `0x006A1C50`. The supplied owner C is retained at
control `+0x318` at `0x006A1C6E`. Stores
`0x006A1C74..0x006A1C82` initialize one-time flag `+0x31C` to 0,
blink flag `+0x31D` to 0 and last input `+0x320` to `0xFFFFFFFF`.
Reset `0x009871C0` at `0x006A1C88` receives due 0 and period 1000 ms.
Destructor `0x006A1CB0` destroys the embedded timer and callback before
the IconControl base.

The constructor does not directly call the callback or request an initial
IconDatas or Visibility value. The [shared timer dispatcher](sqwt-timer-label.md#timer-dispatch)
owns the first admitted visit and its visibility-independent callback walk.
Due zero alone does not prove a first displayed icon or a full second of
initial visibility.

STATIC. On a visit with `+0x31C` zero, the callback obtains
IntData.Value0 through a mode-0 `0x00911020` read at `0x006A1B08`.
It passes that string to IconDatas setter `0x0096A010` at
`0x006A1B17`, with trailing operands `0, 1`, then sets `+0x31C=1`
at `0x006A1B1C`. The standard declaration supplies the decimal icon ID
447. The copied source is retained after this one-time visit. A later
IntData change alone does not repeat this initialization on the followed path.

## Current input and visibility cadence

STATIC. At `0x006A1B2F..0x006A1B3C`, the callback loads retained C,
calls `0x004D7510` and passes its result to `0x004B5E60`.
The former returns `C+0x950`. The latter reads pointer
`A=[module+0x18]`, compares byte `A+0x14` with zero at `0x004B5E65`
and returns exactly 0 or 1. This is not operation state dword `A+0x10`,
permission byte `A+0x15`, a network rate or a local focus value.

| Input returned by `0x004B5E60` | Condition | Visibility request | Blink flag after visit |
|---:|---|---|---:|
| 1 | Blink flag was 0 | 2, Visible | 1 |
| 1 | Blink flag was nonzero | 1, Hidden | 0 |
| 0 | Last input differs | 0, Collapsed | 0 |
| 0 | Last input already 0 | No request | Unchanged |

The active branch is `0x006A1B6C..0x006A1B97`. It requests visibility
on every admitted callback, even when the input remains 1. The inactive
changed-input branch is `0x006A1B47..0x006A1B63`. Both use
Visibility setter `0x0093C2A0` with trailing operands `0, 1`.
Store `0x006A1B9D` records the current input after either branch.
The setter and ordinary property flags still qualify effective delivery.

STATIC. Initial last input `0xFFFFFFFF` differs from the reader's false
result. A first admitted callback on a freshly inactive owner therefore
copies icon 447 and requests Collapsed. A first active callback requests
Visible. Later admitted active callbacks alternate Visible and Hidden at
the timer's one-second visits, rather than animating opacity. The followed
callback issues no sound or command request and performs no hit or focus test.
It does not restart an already running timer on each packet.

The [layout core](damage-plate-form-rules.md#canvas-measurement)
gives a Collapsed child DesiredSize `(0,0)` through `0x0093CD90`.
A Hidden child is still measured. The horizontal StackPanel sums child
desired widths at `0x009B7292`. With an admitted Collapsed write, the
first inactive callback removes this child's contribution from the stock
horizontal layout. The Hidden half of an
active blink retains that contribution. The declared 28-unit
box, effective scale, layout minimum and ancestor arrangement determine
the active footprint. This does not prove a 28-pixel viewport displacement
or the root's final bounds.

## Constructed owner, initialization and reset

STATIC. Main owner construction `0x004DBF40` forms `C+0x950` at
`0x004DC0D8` and calls `0x004CAA80` at `0x004DC0DE`.
That constructor installs the RaptureSupportModule table `0x00F90A80`.
On successful allocation it constructs `0x23F8` bytes through
`0x004C9920` at `0x004CAB18`, then stores A at module `+0x18`
at `0x004CAB28`. Core construction installs the
RaptureSupportModuleCore table `0x00F90AA4` at `0x004C994F`.
It initializes byte `A+0x14=0` at `0x004C995E`, separately from
`A+0x15=1` at `0x004C9961`.

STATIC. Reset `0x004C4220` clears the same byte at `0x004C422E`,
clears operation state `A+0x10` and restores `A+0x15=1`.
Core construction calls that reset at `0x004C9AFC`, and destruction
also calls it at `0x004C7589`. Module reset `0x004C44B0` clears its
own dwords `+0x38/+0x3C`, loads its retained A at `0x004C44B8`
and tail-calls the same reset at `0x004C44BB`.

The Main path `0x004D9980` invokes that module reset at `0x004D99CA`
when its incoming identity differs from `C+0x1783C` and equals
`0xC0000000` (`0x004D99B8..0x004D99CA`). This establishes the selected
reset condition, not every possible disconnect or reattachment lifecycle.
Successful current construction and the retained owner/module identity
remain prerequisites for the timer read. The selected reset does not
directly rewrite the control's blink flags. Its next admitted callback
handles the changed false input. Other aliases or wider writes are not
exhaustively excluded by these byte-store observations.

## Receive consumer and the independent no-op callback

STATIC. Main dispatcher `0x004DC690` calls `0x004CE190` at
`0x004DC715`, with module `C+0x950` and its incoming native packet P.
This call precedes its main opcode switch. The
[opcode selector](../net/message-id-dispatch-and-create.md#selector-at-0x004ce190)
records the table, and the
[main dispatcher gates](../event/player-profile-work-accessors.md#routing)
still apply. The support switch does not compare the supplied actor key
before these selected arms.

`0x004CE190` reads unsigned opcode word P+2. The table based at
`0x004CE38C` selects arm `0x004CE29E` for `0x01D3` and
`0x004CE2CB` for `0x01D6`. Both load the same A from module `+0x18`
and pass application pointer `P+0x10`. Their calls are
`0x004CE2A5 -> 0x004B6140` and
`0x004CE2D2 -> 0x004B61B0`. The
[existing message consumer contract](../net/record-consumer-sites.md#0x01d3-0x01d6)
owns the other storage effects.

| Incoming opcode | Application first byte | Effect on selected `A+0x14` |
|---|---:|---|
| `0x01D3` | 1 | Store 1 at `0x004B614A` |
| `0x01D3` | Any other value | Retain it. Byte 2 also retains `A+0x15`, other values clear `A+0x15`. |
| `0x01D6` | 1 | Store 0 at `0x004B61D6` |
| `0x01D6` | Any other value | Retain it |

The separate `0x01D5` consumer `0x004CAA30` can set `A+0x15` and
operation state `A+0x10`. It does not set `A+0x14` on its followed path.
A failed or negative `0x01D3` response therefore does not itself stop an
already active support blink.

STATIC. ZoneProtoDown callbacks `0x00DB9020` and `0x00DB9050`
for these two opcode integers are separate bodies that return with stack
cleanup and perform no payload read or state write. The
[callback catalog](https://github.com/XIVLegacy/xivl-client-structs/blob/6b435b3d5a8c802760e390dff3ba03ccca0cdc07/manifests/zone_dummy_callback_cluster.json)
qualifies those no-op targets. Their classification does not establish
that the later Main module consumer above is a no-op. Conversely, the
Main consumer does not change the identity of the transport callbacks.
Neither selected body names a complete server workflow.

## Installed icon

OBSERVED. The [ordinary IconControl resource calculation](../actor/player-nameplate-icons.md#form-and-resource-evidence)
maps decimal 447 to resource `0x1C5901BF`, installed as
`data/1C/59/01/BF.DAT`. The file is `4128` bytes, SHA-256
`ed3a824cd9bc01a36bf0c3aa48c96e98e04d733a0316dd13abfdc53beae1d1e9`.
Its GTEX header declares format index 4, one mip, flags 0, width and
height 32, depth 1, surface-table base 24 and source-data base 32.
The single surface has relative offset 0 and encoded size 4096.
These are installed file measurements, not a selected runtime texture or
an observed final 28-unit rendering.

The [IconControl parser and drawing peer](sqwt-icon-control-textures.md#observed-numeric-input-and-resource-resolution)
qualify the decimal list, resource resolution and native rendering route.
No replacement atlas, alternate frame or invented notification art is
needed for this selected declaration.

## Separate implementation interop boundary

IMPLEMENTATION, not retail policy. Bahamut's
[request handler](https://github.com/BahamutXIV/bahamut/blob/c1c61cb059f2ff5de23ca1c1eea7417fa9d8e6d1/src/map/session_lifecycle.cpp#L848-L901)
loads an existing open support ticket for its session character. A
successful load replies with `0x01D3` whose
[builder](https://github.com/BahamutXIV/bahamut/blob/c1c61cb059f2ff5de23ca1c1eea7417fa9d8e6d1/src/common/protocol/game/s2c/0x01d3_start_gm_ticket.cpp#L16-L30)
first application byte is 1 when an open ticket exists and 0 otherwise.
The [end handler](https://github.com/BahamutXIV/bahamut/blob/c1c61cb059f2ff5de23ca1c1eea7417fa9d8e6d1/src/map/session_lifecycle.cpp#L1051-L1104)
can reply with `0x01D6`. Its
[builder](https://github.com/BahamutXIV/bahamut/blob/c1c61cb059f2ff5de23ca1c1eea7417fa9d8e6d1/src/common/protocol/game/s2c/0x01d6_end_gm_ticket.cpp#L16-L29)
first application byte is 1. This establishes authored emitter availability,
not a run, current database content or a retail ticket policy.

The [retail periodic request](../net/friend-and-ignore-list-rows.md#what-remains)
and `0x004B8180` supply a conditional ordinary request route. A positive
interop exercise requires an existing open ticket and admitted request,
response and current module delivery. A no-ticket response leaves a fresh
owner inactive. A protocol fixture supplying application byte 1 through
the same current Main consumer can test the positive blink independently
of database content. It must not be reported as a retail session.

## Reproduction and limits

Check the executable and form identities, then inspect the factory,
constructor, callback, `0x004D7510`, `0x004B5E60`, owner construction,
reset and selected dispatch/consumer intervals above. Compare mapped
instruction bytes and the two opcode jump-table cells with the Ghidra
listing. Decode the standard form only in private and verify its digest.
Read the installed GTEX fields with the loader's big-endian widths and
verify its full digest.

The closed scope is one standard retained icon, one-time icon-ID pickup,
false-state collapse and conditional one-second Visible/Hidden requests
from the exact current support input. Actual timer visits, current module
lifetime, property admission, ancestor visibility, native texture residency
and painted output remain runtime conditions. No direct pointer action,
support-message meaning, current positive packet, automatic dialog opening,
SD layout or visible retail execution follows from this trace.
