# Character popup entry gate and attachment

Five popup routines of a character element share one entry gate. The gate
tests that the Sqwt desktop exists and that its shutdown flag is clear. It
tests no game state. A popup requested while the gate is closed is lost, with
no queue and no retry.

The literal `EID_NAME` that these routines hold is only a default. The
installed ExpPopup, CountdownPopup, LevelupPlate and DamagePlate forms name
`EID_BODY_DYN` and replace it. The two LinkPopup forms name nothing and keep
`EID_NAME`.

Everything here is static. Nothing was observed in a running client.

## Input and method

The input is retail 1.23b `ffxivgame.exe`, image base `0x00400000`, size
15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`. Addresses
are VAs. The observations come from Capstone disassembly over a PE section
map, a direct call and dword reference scan of the same file, and the class
names in `config/ffxivgame.vtable_slots.jsonl`. The form attributes come from
the installed forms, decoded with `xivl extract-resource` from `xivl-tools`.

STATIC marks instructions and file data. MEASURED marks installed form data.
INFERRED marks a reading of them.

## The gate

STATIC. The gate is two reads.

| Function | Body | Popup continues when |
| --- | --- | --- |
| `0x0091A1B0` | Returns the dword at `0x01356E10` | Nonzero |
| `0x00919D30` | Returns the byte at `0x01356E14` | Zero |

The dword is the `Sqwt::DesktopWindow` pointer. Constructor `0x0091B020`
stores its own receiver there at `0x0091B2F3`. Destructor `0x0091AE80` stores
zero at `0x0091AEFD`. Both routines install the class table `0x0106934C`.
The dword and the byte both lie past the raw data of `.data`, so both start
as zero.

The byte is a one way shutdown flag. Four instructions name its address. Two
store 1 and two read it. None clears it.

| Address | Access |
| --- | --- |
| `0x00919D60` | Stores 1, then jumps to `0x0096A940` |
| `0x0091A1F3` | Stores 1, then calls `0x0096A940` twice |
| `0x00919D30` | Read, the gate above |
| `0x00919E20` | Compare with 1, in `Sqwt::DesktopWindow` slot 80 |

Each store has one direct route, and both are in teardown routine
`0x004D9BC0`. It calls `0x00919D60` at `0x004D9BCF`, before it releases its
other members, and `0x0091A1F0` at `0x004D9C55`. The
`Application::Main::MainModule` destructor `0x004DBE10` calls that routine
at `0x004DBE4E` for the `RaptureElementContainer` at module `+0x10`. The other
two callers are that container's destructor `0x004DBAF0` (`0x004DBB5C`) and
`0x004DA620` (`0x004DA626`), which also passes `+0x10` of its receiver.

INFERRED. The gate has three states.

| State | Pointer | Flag | Popup |
| --- | --- | --- | --- |
| Before the desktop is constructed | Zero | 0 | Dropped |
| Normal operation | Nonzero | 0 | Admitted |
| From the start of main teardown | Nonzero, later zero | 1 | Dropped |

An implementation that raises popups only while its interface is alive needs
no equivalent test. The gate reads no zone, cutscene, visibility, target,
option or login state. Any such condition has to come from the caller.

## Popup routines behind the gate

STATIC. Each routine makes the two calls in the same order, pointer first,
and leaves through its epilogue when either test fails.

| Class | Routine | Gate | Exit |
| --- | --- | --- | --- |
| `DamagePlate` | `0x00795630` | `0x0079567C..0x00795690` | `0x007967A2` |
| `LevelupPlate` | `0x007969D0` | `0x00796A0D..0x00796A21` | `0x00796C94` |
| `LinkPopup` | `0x00796F80` | `0x00796FBD..0x00796FD1` | `0x007973B7` |
| `ExpPopup` | `0x007975C0` | `0x007975FD..0x00797611` | `0x007979C0` |
| `CountdownPopup` | `0x00797C80` | `0x00797CC8..0x00797CDC` | `0x00797FAE` |

A closed gate has these effects.

- No field of the popup object is written. For the
  [countdown consumer](../net/e5-countdown-consumer.md) this includes the
  count, the deadline and the text. A countdown that was already stored
  keeps its values.
- No result is reported. The routine leaves no status for its caller, and the
  ExpPopup caller `0x0058C5A3` goes on to the ordinary message path at
  `0x0058C5A8` in every case. A dropped popup does not suppress its message.
- Nothing is kept for later. A later request is tested afresh.

The gate is not the only early exit. `LevelupPlate`, `LinkPopup`, `ExpPopup`
and `CountdownPopup` also leave when their widget slot is still null after the
creation step (`0x00796A8A`, `0x00797044`, `0x00797672`, `0x00797D3A`).
DamagePlate has further exits on the row data (`0x007956CB`, `0x007956E5`).

The per-frame countdown update `0x00797FE0` does not call either gate
function. See [Countdown popup per-frame update](../net/countdown-popup-update.md).

## Attachment element

### Name selection

STATIC. LevelupPlate, LinkPopup, ExpPopup and CountdownPopup pick the element
name only when they create a widget. They keep the widget and do not attach it
again on later requests.

1. Set the name to the literal `EID_NAME`.
2. Read the property `StringData.Value0` of the form's root Window through
   `0x00911020`, with an empty string as the output and inheritance off. The
   return value is ignored.
3. When the output has at least one character (`0x00445E50`), copy it over the
   name through `0x00447450`.
4. Attach with the resulting name.

| Class | Property read | Length test | Attach call |
| --- | --- | --- | --- |
| `LevelupPlate` | `0x00796B43` | `0x00796B51` | `0x00796BB3` |
| `LinkPopup` | `0x00797285` | `0x00797296` | `0x007972C3` |
| `ExpPopup` | `0x0079787C` | `0x0079788D` | `0x007978DC` |
| `CountdownPopup` | `0x00797E19` | `0x00797E27` | `0x00797E7F` |

Each class has its own property descriptor. The ExpPopup one at `0x0134D3B4`
is built from the literal `StringData.Value0` at `0x00F19ED0`. DamagePlate
reaches the same result in the other order. It reads the property at
`0x00796431` and substitutes `EID_NAME` only for an empty result
(`0x00796442..0x0079646E`).

MEASURED. The root Window attribute in the installed forms under
`client/sqwt/system/ingame/` gives the name that results.

| Form | Decoded SHA-256 | `StringData.Value0` | Element used |
| --- | --- | --- | --- |
| `EXPPopupWidget.form` | `9fa3fe19f50c8a14eb6f8e077c0794f854d53fad510058631a678f09557ab353` | `EID_BODY_DYN` | `EID_BODY_DYN` |
| `CountdownPopupWidget.form` | `d54f3e5e3402f861d5283073fc82c7a1f1f04c9e449358f8e8f286fd47d9d770` | `EID_BODY_DYN` | `EID_BODY_DYN` |
| `LevelUpWidget.form` | `b03ca11c0ab2489bcac3657e8d42a291e063152d55e50e07b93b094d5e5ec138` | `EID_BODY_DYN` | `EID_BODY_DYN` |
| `DamagePlateWidget.form` | `830ac577f2ed980bdfb1a938a15846c806b11fad8a9583ea97825b24175fb204` | `EID_BODY_DYN` | `EID_BODY_DYN` |
| `LinkPopupWidget.form` | `73ab39163031769cd1a18de04c36437de5a24ef0e0ca845f084926b0813e7c1f` | Absent | `EID_NAME` |
| `LinkCountPopupWidget.form` | `6fd5a7c222e49c0579080599cc46bd82c6219cdc58c5f621fef8545b1282a4da` | Absent | `EID_NAME` |

The two LinkPopup templates do not set the property either. INFERRED for the
last column, which joins the native rule to the form data.

The [target cursor page](../resource/target-cursor-visual-source.md#character-attachment)
owns the `EID_BODY_DYN` rows of the installed player skeletons, on joint
`n_hara`. The
[name plate page](../actor/nameplate-layout-and-attachment.md#eid_name-model-record-and-world-position)
owns the `EID_NAME` rows, on joint `n_root`, and the lookup.

### Attach helper `0x0054AF00`

STATIC. The helper is `cdecl` with five arguments. It gets the drawing peer of
the window through `0x0093F880` and casts it from
`Sqwt::Media::DrawingContext` to `DrawingToolContext`. When the cast gives
null it returns and nothing is attached. Otherwise it makes these virtual
calls, in this order. The targets are those of table `0x00FA28E4`.

| Argument | Peer slot | Target | Stored at record |
| --- | --- | --- | --- |
| 2, element key | `+0xB0` | `0x0055A540` | `+0x36C` |
| 3, element name | `+0xBC` | `0x0055A5A0` | `+0x388`, at most 15 characters |
| 4, offset vector pointer | `+0xC0` | `0x0055A5F0` | `+0x398`, 16 bytes, skipped for a null pointer |
| 5, option mask | `+0xB8` | `0x0055A580` | `+0x35C` |

Argument 1 is the window. The helper resolves no name and reports no failure.
The name is looked up later against the actor that the key selects.

STATIC. All eight direct callers and the values they pass:

| Caller | Key | Offset | Mask |
| --- | --- | --- | --- |
| `ExpPopup` `0x007978DC` | Object `+0x04` | `(0, 0, 0, 1)` | 0 |
| `CountdownPopup` `0x00797E7F` | Object `+0x08` | `(0, 0, 0, 1)` | 0 |
| `LevelupPlate` `0x00796BB3` | Object `+0x04` | `(0, -0.15, 0, 1)` for kind 0, `(0, 0.15, 0, 1)` otherwise | 0 |
| `LinkPopup` `0x007972C3` | Object `+0x04` | Null | 4 |
| `DamagePlate` `0x0079649B` | Object `+0x04` | Null | `0x1A0` |
| Name plate `0x006A290B` | Argument | Null | `0x51` |
| Target cursor `0x005634D0` | Cursor child `+0x0C` | Null | Cursor child `+0xA0` |
| Target cursor `0x00563B1F` | Argument, stored at `+0x0C` afterwards | Null | Cursor child `+0xA0` |

INFERRED, for a peer that reaches its own window actor. These windows are drawn
in the actor pass, so the
[plane fade](../resource/plane-fade-scene-record.md#draw-position) covers them
and desktop windows lie over them.

The key is the first argument of the element constructor `0x0058B4E0`, which
passes it to the ExpPopup constructor `0x00797460` at `0x0058B7A4`. The
popup constructor stores it at `+0x04` (`0x007974B2`). The countdown
constructor `0x00797AF0` stores the same argument at `+0x08`
(`0x00797B4B`).

The [context parent scale](../actor/window-actor-anchor-producer.md#context-parent-scale)
and [filters](../actor/window-actor-anchor-producer.md#retention-filters-and-publication)
of the window actor own the meaning of the mask bits. INFERRED from those
tables, for a peer whose mask reaches the window actor. Mask 0 selects the
default scale with base `0.0075`, no growth compensation past depth 17.5 and
no position smoothing. Mask 4 selects the scale of bit `0x04`, which
compensates on both sides.

## Colour setters

STATIC. Each function takes a pointer to four floats, a source value and a
notify value, and forwards them to property store `0x00939200`.

| Function | Property | Descriptor | Control field |
| --- | --- | --- | --- |
| `0x00938020` | `Foreground` | `0x01359244`, index 11 | `+0x300` |
| `0x00938050` | `FontEdgeColor` | `0x013590C4`, index 12 | `+0x308` |

The names are the literals `0x0106B948` and `0x0106B954`, bound to the
descriptors at `0x00F22540` and `0x00F22570`. ExpPopup passes source 0 and
notify 1 for both, on the control `TextBlock_EXPText`, in the order Foreground
then FontEdgeColor (`0x007977DD..0x00797827`). It sets them on every raise.

For source 0 the store refuses the write only when bit 1 of the property's
flag byte is set. An accepted write clears bit 0. It stores and notifies only
when at least one of the four floats differs (`0x006A2830`). The
[DamagePlate page](../resource/damage-plate-form-rules.md#foreground-to-the-drawing-peer)
owns the remaining store rules and the push to the drawing peer.

By those rules a Foreground change pushes both colours to an existing peer
and a FontEdgeColor change pushes nothing. INFERRED. When a raise changes
both colours, the push made for Foreground carries the edge colour of the
previous state. Whether that is ever visible is open.

The two sets that the flag argument selects are in
[ExpPopup raise and form](exp-popup-raise.md#body-of-0x007975c0). The lanes
are alpha, red, green, blue under the reading in
[Sqwt text colour lanes](../resource/sqwt-text-colour-lanes.md). As bytes
they are:

| Flag | Foreground | FontEdgeColor |
| --- | --- | --- |
| 1 | `(255, 255, 245, 180)` | `(255, 66, 46, 20)` |
| Other | `(255, 255, 255, 255)` | `(255, 26, 26, 26)` |

## Number format

STATIC. `0x005434A0` is a stream insertion of one 32-bit integer. It calls
slot 7 of the `std::num_put<char>` table `0x00F91BC8`, `0x004E79D0`, which
builds its format from the literal `ld` at `0x00F91C18`. The value is therefore
signed. ExpPopup builds a fresh string stream for each raise
(`0x00797703`) and inserts only the number, with no manipulator before it.

The stream starts with flags `0x201` and width 0 (`0x00540480`) and a space as
fill (`0x0054367A..0x0054368C`). The format builder `0x004E54A0` tests these bits.

| Flag bits | Effect | Set here |
| --- | --- | --- |
| `0x20` | Adds `+` for a positive value | No |
| `0x08` | Adds the base prefix | No |
| `0xE00` equal to `0x400` | Octal | No |
| `0xE00` equal to `0x800` | Hexadecimal | No |

So the format string is `%ld`. The result is plain decimal, with `-` only for
a negative value, no `+`, no leading zeros and no padding. ExpPopup adds no
suffix to this control. The unit text is the separate `TextBlock_Text`
control of the form.

Digit grouping comes from the `numpunct` facet, read at `0x004E7034`. The
inserter skips grouping when the grouping string is empty (`0x004E7096`).
The lazily created facet loads locale `C` (`0x004E59E3`). The only call that
installs a global locale is the first-use initializer (`0x009D07CB`), and it
names that locale `C` too. INFERRED that no thousands separator appears,
because the `C` locale has an empty grouping string.

The countdown does not use `0x005434A0`. Its update inserts the seconds with
`0x004E75F0`, which calls slot 6 of the same table, the unsigned form.

LinkPopup uses `0x005434A0` for the message reference numbers 1045 and 1046
and for its count argument (`0x007971AC`, `0x0079719C`). Its text is `@1045`
for a zero argument. For any other argument it is `@1046/i` followed by the
argument.

## Other users of the flag

STATIC. `0x00919D30` has 17 direct call sites. Five are the popup routines
above. The rest are interface code.

| Site | Routine | Effect of flag 1 |
| --- | --- | --- |
| `0x005362D1` | `0x00536280`, form element event handler | Returns, no handling |
| `0x0066E9F3` | `0x0066E9E0`, widget command callback | Returns, no handling |
| `0x005522F9` | `0x005522D0`, drawing peer factory | Returns null |
| `0x00916DF3` | `0x00916DF0`, release of an interned four-float value | Skips the release |
| `0x0099A653` | `0x0099A650`, release of an interned string | Skips the release |
| `0x0091CE91` | `0x0091CE90`, per-thread list walk | Adds a null test of the per-thread pointer and returns when it is null. Any other flag value walks the list untested |
| `0x0096A7C6`, `0x0096A8A7` | `0x0096A7A0`, resource loading | Returns, or skips two calls |
| `0x0096AC41` | `0x0096ABC0`, resource loading | Skips two calls |
| `0x0096AC96` | `0x0096AC90`, resource loading | Returns |
| `0x0096B009` | `0x0096AFE0`, resource loading | Returns |
| `0x0096AD94` | `0x0096ACE0`, resource loading | None, the result is not tested |

`0x00536280` and `0x0066E9E0` call `0x0091A1B0` immediately before but do not
test its result. They depend on the flag alone. Only the five popup routines
call both functions and test both results. The
[command parameter consumer](../resource/sqwt-command-parameter-consumer.md#entry-gates)
owns the first of these handlers.

## Reproduction

Disassemble the two gate functions and scan `.text` for the dword
`0x01356E14`. Expect four hits, at the instructions listed above. Follow the
`0x00911020` call in each popup routine to the length test after it. Decode
the forms and read the root Window attribute `StringData.Value0`.

## Open

- The live moment of teardown against the last popup request was not observed.
- What `0x0096A940` drains when the flag is set was not traced.
- The behaviour of `0x0054AF00` when the element name is missing from the
  actor's model belongs to the attachment lookup and was not traced for these
  popups.
- The delivery of the mask, key and offset from the peer to a window actor
  was not followed for these forms.
- Whether the previous edge colour shows for a frame when the ExpPopup flag
  changes between raises.
- The initial flag byte of the `TextBlock_EXPText` colour properties, and so
  whether bit 1 can refuse the ExpPopup colours.
- What the text behind messages 1045 and 1046 says, and the meaning of the
  LinkPopup count.
