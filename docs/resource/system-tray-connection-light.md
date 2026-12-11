# SystemTray connection light

The standard SystemTray connection light is a native ConnectionSparkle.
It selects a named sequence from the installed connection package using a
cached Zone receive rate and a retained millisecond probe. The display
timer, rate sample gate and probe update are separate operations.

## Sources and method

All native locators are VAs in retail `ffxivgame.exe`, build
`2012.09.19.0001`, PE32 x86, image base `0x00400000`, size `15996808`,
SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Ghidra CLI supplied xrefs and disassembly. LLVM objdump and PE section
mapping independently checked instructions, switch cells, strings and
referenced constants. Little-endian bounded reads checked the SPK records.
The GTEX header uses the [separate big-endian layout](gtex-pwib-loader.md#gtex).
No retail execution or displayed light supplied these native observations.

The standard form is `client/sqwt/widget/SystemTrayWidget.form`, `3531`
bytes, SHA-256
`99f149a8517331eb013706ac1396332e94b28a554c5ad1b430efbe2260c56b97`.
Basename-keyed SQEX decoding produces `3523` bytes, SHA-256
`8ab2af3e7144d12608090c3372803cc31e81f0e1681a64087b5a6612d289e8c0`.
The [calendar source](system-tray-clock-and-date.md#sources-and-method)
owns the decode recipe and conditional Desktop static-slot-11 ownership.

The selected `CustomControl_Latency` declares type `ConnectionSparkle`,
Width and Height 32, HorizontalAlignment `Left`, VerticalAlignment
`Center`, IsHitTestVisible `False`, Help.Type `1` and Help.Value0
`@75691`. Its ancestors, scale, current visibility and attachment remain
the standard form's separate composition conditions. This page does not
admit the SD form or another custom control.

## Native owner and display timer

STATIC. Factory `0x00549330` compares the ConnectionSparkle type literal
at `0x0054966D..0x00549680`, requests `0x328` bytes and calls constructor
`0x0069AD20` at `0x005496A5`. Type descriptor `0x012BC6F0` names
`.?AVConnectionSparkle@CustomControl@SqwtInterface@Main@Application@@`.

The constructor calls SparkleControl constructor `0x00990560` at
`0x0069AD60`. It creates callback subobject `+0x2C8` with callback
`0x0069AC40` at `0x0069AD73..0x0069AD9C`, constructs timer `+0x2E0`
through `0x00987090` at `0x0069ADBC`, stores the supplied owner at
`+0x320` and initializes cached state `+0x324` to 4 at
`0x0069ADD9..0x0069ADDF`. Reset `0x009871C0` at `0x0069AE5A`
receives due 0 and period 5000 ms. It does not directly invoke the callback.
The [shared timer dispatcher](sqwt-timer-label.md#timer-dispatch) qualifies
the first admitted visit. Due zero alone does not prove a first painted state.

STATIC. Callback `0x0069AC40` obtains NetworkModule N through the retained
owner and `0x004D7460`. It reads unsigned dword `N+0x3AC` at
`0x0069AC55` and tests `N+0x384` at `0x0069AC60`. The latter is the
[cached Zone receive rate](system-tray-connection-label.md#counter-producers-and-network-sample-gate),
not socket presence or a connection-state enum.

| Cached receive rate | Unsigned probe `N+0x3AC` | State | Sequence | Apply call |
|---|---|---:|---|---|
| Nonzero | 0 through 2000 | 0 | `high` | `0x0069AC93` |
| Nonzero | 2001 through 5000 | 1 | `middle` | `0x0069ACBF` |
| Nonzero | 5001 through 10000 | 2 | `low` | `0x0069ACEB` |
| Zero, or nonzero with probe above 10000 | Any, or above 10000 | 3 | `dead` | `0x0069AD0F` |

The unsigned comparisons are at `0x0069AC6D`, `0x0069AC9D` and
`0x0069ACC9`. Each arm returns without a Sequence request when the
cached state is already equal. Otherwise it stores the new state before
calling `0x00990280`. Repeated selection therefore does not itself restart
the sequence. The callback has no focus, Visibility, sample-age or explicit
measurement-validity check. Its state cache starts outside the four states.
Helper `0x0069ABE0` also accepts a state and selects the same names with an
equal-state return. Its current callers are not established here.

## Probe producer and retained state

STATIC. The [selected Zone owner](system-tray-connection-label.md#which-network-lane)
at `N+0x234` supplies the receive loop in `0x004E20A0`. At
`0x004E2163..0x004E2175`, `0x00DAE520` supplies the caller's retained
holder local H. With nonnull H, `0x004E220E..0x004E221D` passes
`P=[H+0x24]` to `0x004DC690`. That dispatcher retains its incoming P
at `0x004DC6D0`. Its [profile work arms](../event/player-profile-work-accessors.md#routing)
identify `P+0x10` as the application body.

After normal dispatcher return, `0x004E2222..0x004E2233` reloads H from
the same local and its current `+0x24` pointer, then reads the opcode word
at P+2. Opcode 1 selects byte zero in table `0x004E2654`, whose first
dispatch cell `0x004E2644` selects `0x004E2251`. That arm calls
`timeGetTime` through IAT `0x00F3E55C`, reloads the holder and its current
P, and reads unsigned dword `stamp=[P+0x10]` at `0x004E2266`.
The post-dispatch reload is part of the contract. Equality of the pointed
buffer before and after arbitrary callback mutation is not established.

STATIC. Let `now` be the unsigned 32-bit tick return. The comparison at
`0x004E2269` and branches through `0x004E2273` produce:

| Native unsigned condition | Stored value at `0x004E2278`, modulo 2^32 |
|---|---|
| `now > stamp` | `now - stamp` |
| `now <= stamp` | `now - stamp - 1` |

The destination is `N+0x3AC`. Equality stores `0xFFFFFFFF`. This is a
millisecond tick-difference probe. It is not the 5000-ms display period or
the separate 3000-ms default rate-sampling interval. Calling it an RTT
requires a returned client stamp in the same tick domain.

STATIC. NetworkModule construction initializes the probe to zero at
`0x004E115B`. The followed teardown `0x004E14B0` clears cached receive
and send values when the selected wrapper exists at
`0x004E1555..0x004E155B`, releases it and clears `N+0x234` at
`0x004E1599`. It contains no explicit probe reset. The followed constructor
and receive writer do not establish exhaustive alias or wider-store coverage.
Neither an absent wrapper nor an elapsed timer independently proves a new
probe. Constructor zero is initial state, not a measured active sample.

The [periodic Map serverbound 0x0001 producer](../net/periodic-map-0001.md)
supplies its own `timeGetTime` word at application +0, followed by 20 zero
bytes. The receive reader's first application word is therefore compatible
with an echoed sender tick. The native producer alone establishes no server
echo policy.

## Qualified retail echo witnesses

OBSERVED. The restricted inputs are members of the
[retail capture manifest](https://github.com/XIVLegacy/xivl-captures/blob/2cec032a65662f983d7464138c56080d49c3ddce/sources/pcap-1.23b/manifest.yaml).
Their identities are:

| Capture | SHA-256 |
|---|---|
| `login.pcapng` | `28e06b54fe559870031f077f8549b9244caafa7e5177dbca08a7feae6c2b1b62` |
| `from_gridania_to_blackshroud.pcapng` | `eff300de679230653953ea3399939a15ce9d6aeafd202c7ebcf5f55e6d24930f` |

Scapy 2.7.0 and the manifest revision's `extract_streams` and
`extract_observations` modules reproduced the following check. Select main
connection 0, reconstruct each TCP direction and parse complete outer
frames. Associate each reconstructed byte with its earliest agreeing capture
packet index. Exclude a whole frame if any byte has no source coverage or
any overlapping segment disagrees. Inflate admitted compressed frames,
select wrapped game opcode 1 and read its little-endian application dword
at subevent +32, after the separate 16-byte subevent and 16-byte game-message
prefixes. For each admitted incoming stamp, require an identical outgoing
stamp whose complete frame was available at a strictly earlier packet index
on the same connection.

| Capture | Outgoing stamps | Incoming matches / admitted incoming stamps | Excluded c2s frames | Excluded s2c frames |
|---|---:|---:|---:|---:|
| `login.pcapng` | 42 | 6 / 6 | 0 | 54 |
| `from_gridania_to_blackshroud.pcapng` | 110 | 52 / 52 | 0 | 130 |

These are preceding-word echo witnesses for the admitted records, not a
universal server policy, request/reply adjacency, native elapsed measurement
or a claim about excluded frames. No host `timeGetTime` sample was recorded.
The [scrubbed payload samples](https://github.com/XIVLegacy/xivl-captures/blob/2cec032a65662f983d7464138c56080d49c3ddce/docs/pcap-decoding.md#payload-sample-scrubbing)
are a separate lead and do not supply this ordering or raw-byte proof.

The current transport must still select the same Zone protocol owner and
preserve the application stamp in its originating tick domain. The
[native wrapper boundary](../net/network-dispatch-paths.md#the-dispatch-wrapper---fun_00dae520)
does not identify every outer-wire/current-holder relationship. The native
P+0x10 application reader above and the capture application offset are
independently grounded. They do not prove an arbitrary transport backend's
current holder, TCP selection, peer behavior or clock epoch.

## Installed Source and sequence records

STATIC. Global initialization `0x00F14F90..0x00F14FAA` constructs Source
`0x013460B8` from UTF-16 literal `0x00FCA378`,
`system/ingame/connection.spk`. The constructor builds suffix `.le.spk`
at `0x0069ADFD..0x0069AE2A` and applies `0x00452CB0` at
`0x0069AE39`. That helper replaces the suffix from the last period using
`0x00446FD0` and `0x00447EA0`. For this selected path the resulting Source
is `system/ingame/connection.le.spk`. It is applied through `0x0098FE00`
at `0x0069AE48`.

Globals `0x01346110`, `0x01346168`, `0x013461C0` and `0x01346218`
are initialized from `high`, `middle`, `low` and `dead` at
`0x00F14FB0..0x00F1502A`. The UTF-16 literals are at `0x00FCA3B4`,
`0x00FCA3C0`, `0x00FCA3D0` and `0x00FCA3D8`.

OBSERVED. The installed files below are relative to `client/sqwt/`.
The full [Source and Sequence route](sparklecontrol-source-sequence.md#property-wrappers-and-dispatch)
qualifies the current drawing peer, proxy flush, scene consumer and renderer
buffer identity. Declaring a matching file does not remove those conditions.

| File | Bytes | SHA-256 |
|---|---:|---|
| `system/ingame/connection.le.spk` | 2900 | `f39140bd4147b982392ba10a6237f1a5bb8bf6c27eed4b6e631206d55df87140` |
| `system/ingame/connection.win32.gtex` | 65568 | `8a70bee73a7e8b373f9f3b8b217405be4270becd373907acc69756c2eb820723` |

The SPKL header has 36 section cells at `[0x14,0xA4)`, destination size
32 by 32 at `+8/+0xA` and nominal rate 30 at `+0xC`. Section zero is
type 2 at `0xA4`, with two tracks, four records and name table at `0xC0`.
The [native record formulas](sparklecontrol-source-sequence.md#selected-command-and-leaf-fields)
give these selections, with every cited span inside its selected section:

| Name | Index | Root record | Stop command | Following sample | Track | Selected section |
|---|---:|---|---|---|---:|---:|
| `high` | 0 | `0x100` | `0x104` | `0x110` | 0 | 11 |
| `middle` | 1 | `0x118` | `0x11C` | `0x128` | 0 | 22 |
| `low` | 2 | `0x130` | `0x134` | `0x140` | 0 | 33 |
| `dead` | 3 | `0x148` | `0x14C` | `0x158` | 1 | 35 |

Each root record contains a 12-byte stop command with mask `0x80` and
selector 1, followed by an 8-byte sample with mask zero. The stop arm
`0x008E369D..0x008E36AF` sets the stopped byte and continues the same
command loop. The following sample still applies. Nested reader work can
continue after root stop, as established in the
[shared clock](sparklecontrol-source-sequence.md#clock-and-selected-records).

Sections 11, 22 and 33 at `0x2C8`, `0x4DC` and `0x830` are type-2
readers, each with two tracks and respectively 10, 30 and 45 records.
Their commands all have mask zero and contain no stop command.
Under the shared advance at `0x008E398B..0x008E39A2`, these nested
record sequences wrap at their record counts. The selected nominal rate
produces integer `1000 / 30 = 33` ms per reader step, not an exact 30-Hz
period. The first admitted render seeds the deadline and may immediately
step. A later render can consume multiple due steps before drawing.

Section 35 at `0xB18` is type 1 with two leaves. Both select rectangle
section 34 with source rectangle `(0,66,24,22)`. Their six binary32
transform fields in native order `sx,sy,x_to_y,y_to_x,tx,ty` are
`(1,1,0,0,2,2)` and `(-1,-1,0,0,30,29)`. This establishes the retained
dead body without inventing a substitute icon. The sibling GTEX is format
index 4, one mip, flags zero and 128 by 128 by 1. Texture resolution,
actual clip, inherited transform and current renderer state remain conditional.

## Consumer boundary

STATIC. With the current standard control, a zero cached receive rate
selects `dead` independently of the probe. An active classification requires
the current retained probe and nonzero cached receive input, not a guessed
latency from frame rate, scheduling delay or an unrelated session lane.
The display callback has no native unknown-measurement state, but an
implementation with an unobserved probe has not established an active state.
This page proves conditional requests and installed replay inputs. It does
not prove current delivery, a visible frame or a universal echo protocol.
