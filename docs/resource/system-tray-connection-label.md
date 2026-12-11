# SystemTray connection labels

The standard SystemTray Send and Receive controls are native ConnectionLabel
instances. They format cached NetworkModule values from the Zone protocol
lane. The label timer is separate from the network sampling gate. Neither
an absent connection nor a delayed sample independently proves a new zero.

## Sources and method

All native addresses are VAs in retail `ffxivgame.exe`, build
`2012.09.19.0001`, PE32 x86, image base `0x00400000`, size `15996808`,
SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Ghidra xrefs and decompilation located the paths. LLVM objdump and PE
section mapping checked the instructions, constants and class tables.
The installed standard form was decoded in memory using the authenticated
carrier and recipe in
[SystemTray ClockLabel and DateLabel](system-tray-clock-and-date.md#sources-and-method).
No retail process or visible frame supplied these observations.

The standard form is `client/sqwt/widget/SystemTrayWidget.form`, `3531`
bytes, SHA-256
`99f149a8517331eb013706ac1396332e94b28a554c5ad1b430efbe2260c56b97`.
Its decoded identity is `3523` bytes, SHA-256
`8ab2af3e7144d12608090c3372803cc31e81f0e1681a64087b5a6612d289e8c0`.

| Selected control | Type | Width | IntData.Value0 |
|---|---|---:|---:|
| `CustomControl_Send` | `ConnectionLabel` | 40 | 1 |
| `CustomControl_Receive` | `ConnectionLabel` | 40 | 0 |

Both declare IsHitTestVisible `False`, Help.Type `1` and Help.Value0
`@75691`. Neither declares Height, initial Content or Visibility. They
belong to `StackPanel_CustomControl` in column 2 of `Grid_Main`, beside
the separate label StackPanel. The root font and layout declarations and
conditional Desktop static-slot-11 ownership remain in the linked calendar
contract. ConnectionSparkle is a separate control and is outside this page.

## Label construction and sampling

STATIC. Factory `0x00549330` compares type literal `ConnectionLabel`
at `0x0054960C..0x0054961D`, allocates `0x3D0` bytes and calls
constructor `0x0069AA50` at `0x00549644`. The RTTI name at `0x012BC628`
is `.?AVConnectionLabel@CustomControl@SqwtInterface@Main@Application@@`.

STATIC. The constructor calls Label constructor `0x009742A0` at
`0x0069AA7C`. It installs class tables `0x00FC9FDC`, `0x00FC9EB4`
and `0x00FC9EA0` at offsets `+0`, `+0xB4` and `+0x194`. It creates
callback subobject `+0x370` through `0x0069A690`, with the control and
callback `0x0069A850`, at `0x0069AA8B..0x0069AAB5`. Timer `+0x388`
is constructed at `0x0069AAD2`. The supplied owner is stored at `+0x3C8`
at `0x0069AAED`. Reset `0x009871C0` at `0x0069AAFD` receives due 0
and period 5000 ms. The constructor requests `LAB_null` through
`0x0092F4C0` at `0x0069AB27`.

The constructor does not directly invoke the label callback. The
[shared timer dispatcher](sqwt-timer-label.md#timer-dispatch) owns its
first admitted visit and lack of a visibility test. Destructor
`0x0069A7B0` destroys the timer, callback and Label base. Due zero does
not prove initial Content before the first dispatcher visit.

## Exact cached-value display

STATIC. Callback `0x0069A850` obtains `IntData.Value0` through descriptor
`0x013459B0`, lazily named at `0x0069A8A6..0x0069A8B0`. It performs
a mode-0 property read at `0x0069A8E8`, obtains the string and calls
`_atol` at `0x0069A8FA`. The parsed selector branches at
`0x0069A902..0x0069A90E`.

| Parsed selector | Source through retained owner `+0x3C8` and `0x004D7460` |
|---:|---|
| 1 | Unsigned dword `NetworkModule+0x380`, read at `0x0069A91B` |
| 0 | Unsigned dword `NetworkModule+0x384`, read at `0x0069A92E` |
| Other | Literal zero, without either network read |

STATIC. For either selected lane, `0x0069A934..0x0069A93D` divides
the unsigned dword by 10. `0x0069A940..0x0069A948` caps the quotient
at 9999. The display value is therefore `min(raw / 10, 9999)` with integer
division. The callback has no session-presence, connection-state, focus or
Visibility predicate, and no previous-value equality check.

STATIC. It inserts that nonnegative value through integer stream helper
`0x004E75F0` at `0x0069A967`, without a width, fill, unit suffix or text-bank
lookup. The extracted string is converted at `0x0069A98A` and supplied to
`0x009350A0` at `0x0069A9A5`, with trailing operands `0, 1`.
That setter creates a ContentObject and writes Content descriptor
`0x01358F94` through `0x009367B0`. This is Label Content, not the direct
TextBlock Text setter used by ClockLabel and DateLabel.

INFERRED under the checked default numeric facet. The text is unpadded
decimal in `0..9999`. Raw values below 10 display `0`. The callback does
not add a Send/Receive prefix or choose a localized row. Parent font,
selected Label presenter and current layout still determine the painted
text. The [Label presenter contract](sqwt-timer-label.md#draw-join)
provides the separate construction and inheritance qualifications.

## Which network lane

STATIC. Connection setup `0x004E1600` creates the wrapper through
`0x004E0C70` and stores it at `N+0x234` at `0x004E188E`.
Helper `0x004E00E0` constructs the manager through `0x00DAE5E0`
at `0x004E0124`, then stores it at wrapper `+0x70` at `0x004E0135`.
The manager's RTTI identity and vtable `0x01129094` are
`Application::Network::ZoneClient::RaptureChannelManager`, as recorded
in the [ZoneClient contract](../arr-debug-comparison.md#zoneclient-outbound-packet-forwarding).

STATIC. Manager construction calls `0x00DB7C50` at `0x00DAE654` and
stores its result at manager `+8` at `0x00DAE663`. That constructor
installs table `0x01129768` at `0x00DB7C97`, naming
`Application::Network::ZoneProtoChannel::ServiceConsumerConnectionManager`.
It constructs a ConsumerConnection through `0x00DB76F0` at
`0x00DB7CDD`, then retains it at `+0xF4` at `0x00DB7CE2`.
This joins the selected counters to the Zone/map protocol lane.

The socket kind is a separate input. Configuration constructor
`0x00DB7A30` initializes kind `+0x58` to zero, but `0x004E1600`
has protocol-configuration overrides and `0x00DB7AA0` copies that field.
Consumer construction passes it through `0x00D36800`; `0x00D36960`
branches on the retained kind when constructing the socket implementation.
The default alone does not prove a current TCP selection. This page
establishes neither an arbitrary TCP counter nor a chat/lobby aggregate as
the selected input.

STATIC. The sibling path `0x004E2670` uses `N+0x238` and stores its
samples at `N+0x388/+0x38C`. ConnectionLabel reads neither of those fields.

## Counter producers and network sample gate

STATIC. The selected getters use the manager at
`[[N+0x234]+0x70]`, then its `+8` connection manager.
Getter `0x00DB70F0` returns zero when that manager's `+0xF4` is null,
otherwise the ConsumerConnection's unsigned dword `+0x10D4`.
Getter `0x00DB7110` similarly returns dword `+0x10D8` or zero.
They are called at `0x004E250D` and `0x004E2588`, respectively.

| Counter | Producer | Width and boundary |
|---|---|---|
| `+0x10D4` | `0x00DB7D10`, ADD at `0x00DB7DEA` | 32-bit addition of a positive send-result count after `0x00D36020`. The socket send can accept only part of the pending buffer. |
| `+0x10D8` | `0x00DB7220`, ADD at `0x00DB7241` | 32-bit addition of the incoming callback length, before copying those bytes into receive buffers. |

The [socket callback setup](../net/zone-link-loss-error.md#connection-manager-state-word)
records `0x00DB7680` forwarding the callback arguments into
`0x00DB7220`. The send boundary requests a byte span and advances its
pending byte offset by the accepted positive result. These counters count
bytes at those consumer boundaries. They are not a count of decoded
subpackets, application records or physical IP/TCP headers. The ADD
instructions wrap modulo `2^32`, without saturation.

STATIC. NetworkModule constructor `0x004E0DC0` initializes the two cached
fields to zero at `0x004E1134..0x004E113A` and sampling interval
`I = N+0x3A8` to 3000 at `0x004E1151`. It initializes the sampling
clock through `0x00D353F0` at `0x004E114C`. That helper seeds
`N+0x398/+0x39C` from `timeGetTime()` with high dword zero.

STATIC. Tick `0x004E30A0` clears a local sample flag and compares the
current `timeGetTime()` result, extended with high dword zero, against
the retained clock and unsigned interval at `0x004E30E8..0x004E310D`.
When the unsigned 64-bit subtraction reaches the interval, it sets the
flag, refreshes the clock and forwards that flag to `0x004E20A0` at
`0x004E3304` or `0x004E3391` on the selected state branch.
It does not loop once for every missed interval.

STATIC. On the admitted normal sampling arm of `0x004E20A0`, with a
nonzero sample flag, each counter and the interval are interpreted as
unsigned 32-bit values. `0x004E2512..0x004E2548` and
`0x004E258D..0x004E25C3` compute `count * 1000.0 / I` using x87,
store a binary64 argument and call `0x009DA820`. Constants are `1000.0`
at `0x00F91C48` and the unsigned
conversion correction `4294967296.0` at `0x00F91C50`. The helper result
is converted to a signed 64-bit integer, then its low dword is stored at
`N+0x380` at `0x004E256E` or `N+0x384` at `0x004E25E9`.

The [finite rounding contract](../script/lua-math-ceil-paths.md#finite-rounding-conditions)
owns the helper's optimized and fallback branches and mutable floating-point
conditions. Let `x` be that stored binary64 argument. Under admitted finite
upward-rounding conditions, the stored rate is the low 32 bits of
`ceil(x)`. This does not prove equivalence to arithmetic with a different
intermediate precision. The constructor's
3000-ms interval yields a byte-rate sample before the label's separate
division by 10. The denominator is the configured interval, not measured
elapsed time, even if the tick was delayed. Zero interval, exceptional
floating-point state and arbitrary later interval mutation are not assigned
portable behavior here.

STATIC. After both samples, `0x004E2603` calls `0x00DB7130`, which zeroes
both ConsumerConnection counters when `+0xF4` is nonnull. A null backend
makes the getters return zero and this reset do nothing. The label's
5000-ms timer only reads the cached fields. It does not reset the counters,
request a new network sample or define that sample's interval.

## Initial, absent and retained state

STATIC. A newly constructed NetworkModule supplies raw zero until another
writer changes the cached values. On a label callback that reads those
zeros, the display value is zero. There is no blank or unavailable text arm.
Initial Label Content before its own first callback remains separate.

STATIC. The outer guard of `0x004E20A0` requires nonnull `N+0x234`.
An absent wrapper skips the sample and leaves cached fields unchanged.
With a wrapper, the teardown and channel-error branches can bypass ordinary
sampling. Their [ZoneClient state conditions](../net/zone-link-loss-error.md#error-post-in-the-networkmodule-tick)
remain applicable. A false sample flag also leaves cached values unchanged.

STATIC. Teardown `0x004E14B0` writes zero to both selected cached fields
at `0x004E1555..0x004E155B` only inside its nonnull `N+0x234` branch,
then releases that lane and clears its pointer at `0x004E1599`.
This establishes a reset on that path. Absence by itself is not a request
to synthesize zero, and no selected callback null-checks the NetworkModule
returned through its retained owner.

## Consumer scope and reproduction

The closed display input is the two current cached unsigned dwords and
the exact installed selector. A consumer that constructs its own equivalent
rates must also establish the matching Zone protocol boundary, counter
lifetime, sample flag, current interval and rounding conditions. This page
does not select the consumer's TCP, chat, lobby or packet-count metrics by
name alone. It does not establish relative order between a particular
network sample and label timer visit, or an atomic snapshot across send,
receive and counter reset.

Current owner and form lifetime, timer admission, Label presenter, inherited
font, ancestor visibility and final layout remain composition conditions.
No ConnectionSparkle behavior, SD composition, live throughput, wall-clock
cadence or visible retail rendering is established.

Reproduce using the identified PE. Inspect factory `0x0054960C..0x0054966C`,
constructor `0x0069AA50..0x0069AB58`, full callback `0x0069A850`,
the stated lane constructors, getters `0x00DB70F0/0x00DB7110`,
counter writers `0x00DB7220/0x00DB7D10`, network gate
`0x004E30E8..0x004E3148`, sample arm `0x004E24F5..0x004E2607`,
and reset `0x004E14B0`. Resolve instruction and constant bytes through
the PE section table. Decode only the selected form in memory with the
linked recipe. No binary bytes, native body or decoded markup is part of
this record.
