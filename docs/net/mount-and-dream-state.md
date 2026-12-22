# Mount, chocobo name and player dream messages

This page covers map s2c `0x0197`, `0x0198`, `0x0199`, `0x01A0`, `0x01A1` and
`0x01A7`. Offsets are application payload offsets, which is packet view
`+0x10`.

## Identity and method

The executable is retail 1.23b `ffxivgame.exe`, 15,996,808 bytes, image base
`0x00400000`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Addresses are VAs. STATIC means read from instructions or data with Ghidra CLI
listings and section-mapped PE reads. INFERRED marks an interpretation.

## Routing

STATIC. All of these except `0x0198` are routed to the CharaElement of the
message actor id and handled by slot 9, `0x0058CCA0`. Its case table is byte
table `0x0058D994` (index opcode minus `0x0135`) and dword table `0x0058D930`.
`0x0198` takes a dedicated arm of the dispatcher at `0x004DD39E` and passes no
actor id.

| Opcode | Case | LuaActorImpl slot | Receiver class (RTTI) | Passes while the [element gate](combat-result-element.md#element-resolution) is closed |
| --- | --- | --- | --- | --- |
| `0x0197` | `0x0058D34C` | 67, `0x0075A200` | `ChocoboReceiver` | yes |
| `0x0199` | `0x0058D423` | 68, `0x0075A280` | `ChocoboGradeReceiver` | no |
| `0x01A0` | `0x0058D3BE` | 69, `0x0075A300` | `GoobbueReceiver` | yes |
| `0x01A1` | `0x0058D437` | 70, `0x0075A380` | `VehicleGradeReceiver` | no |
| `0x01A7` | `0x0058D645` | 81, `0x0075A7B0` (bare `ret 4`) | none | no |

The receiver column corrects a pairing by name. `0x0197` builds
`ChocoboReceiver` (constructor `0x008A2E70`, vtable `0x01057598`), and
`0x0199` builds `ChocoboGradeReceiver` (constructor `0x008A2F70`, vtable
`0x010575A4`). `0x0198` builds neither. The
[player world natives](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/player-world-native-contract.md)
and [player misc natives](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/player-misc-native-contract.md)
pages name the two chocobo receivers against `0x0197` and `0x0198`. The case
table reads above do not agree with that pairing.

## Payloads

| Opcode | Offset | Width | Field | Destination on MyPlayer |
| --- | ---: | --- | --- | --- |
| `0x0197` | `+0x00` | u32 | rental expiry | `+0x158`, only when the grade is 0 |
| `0x0197` | `+0x04` | u8 | rental minutes | `+0x15C`, only when the grade is 0 |
| `0x0197` | `+0x05` | u8 | mount grade | `+0x15D`, and element `+0x26C` |
| `0x0198` | `+0x00` | NUL terminated string | chocobo name | global context element 54 |
| `0x0199` | `+0x00` | u8 | company chocobo grade | `+0x15E` (`_getChocoboGrade`) |
| `0x01A0` | `+0x00` | u8 | goobbue value | `+0x15F`, and element `+0x26C` |
| `0x01A1` | `+0x00` | u8 | goobbue flags | `+0x160` (`_isEnabledGoobbue` reads bit 0) |
| `0x01A7` | `+0x00` | u8 | dream code | element `+0xE8` bits 8 to 13, pending record `+0xC7` |
| `0x01A7` | `+0x01` | u8 | second dream byte | pending record `+0xC8` |

The handlers read no other bytes.

## 0x0197 and 0x01A0: mounting

STATIC. Both arms apply to whichever actor the message names.

1. The receiver path (slot 67 or 69) runs only when the element is the local
   player's and its current main state `E+0xF0` is not 15
   (`0x0058D364..0x0058D36F`, `0x0058D3D6..0x0058D3E1`).
2. Every admitted element then receives main state 15 through `0x00588BA0`.
3. `0x0197` stores 0 in the mount family byte `E+0x26A` and the grade in
   `E+0x26C`. `0x01A0` stores family 1 and its byte in `E+0x26C`.

So another actor is mounted by the same message, and no rental or goobbue
field is stored for it. Repeating the message while the local player is
already in state 15 does not rewrite the MyPlayer fields.

`0x006DE370` stores the grade at `+0x15D` and zero at `+0x15F`. A zero grade
also stores the expiry and minutes. A nonzero grade stores zero at `+0x158`.
`0x006DE3C0` stores zero at `+0x15D` and the goobbue byte at `+0x15F`. The
[rental state page](chocobo-rental-state.md) owns the callbacks.

### Grade values

STATIC. The [mount resolver](../actor/goobbue-mount-resolver.md) `0x0065E040`
selects a 20-byte record by grade. Family 0 uses the table at `0x00FC0B90`:

| Grade | Model | Three appearance values |
| ---: | ---: | --- |
| 0 | 702 | 0, 2, 0 |
| 1 | 702 | 0, 5, 0 |
| 2 | 702 | 0, 6, 0 |
| 3 | 702 | 0, 6, 1 |
| 4 | 702 | 0, 6, 2 |
| 31 | 702 | 0, 5, 64 |
| 32, 33, 34 | 702 | 0, 6, with 64, 65, 66 |
| 61 | 702 | 0, 5, 32 |
| 62, 63, 64 | 702 | 0, 6, with 32, 33, 34 |

A grade outside the table stops on the sentinel record, whose model and
appearance values are all zero (`0x0065E06A..0x0065E086`). The resolver does
not report failure. What is drawn for that record was not traced. Family 1 has
one record and ignores the byte.

INFERRED: element `+0x26A` and `+0x26C` are the inputs that reach the family
and grade the resolver reads at actor `+0x2B9C` and `+0x2BA0`. The joining
writer was not traced here.

## 0x0199 and 0x01A1: ownership bytes

STATIC. Neither arm tests the actor or the current state. `0x0199` reaches
`0x006DE3B0`, which stores the byte at `+0x15E`. `_getChocoboGrade` answers nil
for 0.

`0x01A1` reaches `0x006F8350`, which stores the byte at `+0x160`. Whenever bit
0 of the received byte is set it also calls the Lua method `_onGetGoobbue`
(`0x006F837D..0x006F842A`). It does not compare with the old value, so every
such message calls it again.

The apply routines `0x008A3020` and `0x008A31E0` cast the actor to MyPlayer and
use the result without a null test. INFERRED: on a live actor implementation,
either message addressed to another player or an NPC writes through a null
pointer. Send them for the receiving client's own actor only.

## Before the actor is initialized

STATIC. NullActorImpl holds the values in the pending actor record when its
byte `+0x50` is zero, and queues the receiver otherwise.

| Opcode | Record bytes |
| --- | --- |
| `0x0197` | `+0xC0` grade, `+0xBC` expiry, `+0xB9` minutes |
| `0x0199` | `+0xB7` |
| `0x01A0` | `+0xC1` |
| `0x01A1` | `+0xB8` |
| `0x01A7` | `+0xC7`, `+0xC8`, with no test of `+0x50` |

MyPlayer slot 30 `0x006F3420` copies `+0xB7` to `+0x15E` and `+0xB8` to
`+0x160` without calling `_onGetGoobbue`, and copies `+0xC7` and `+0xC8` to
`+0x161` and `+0x162`. Its record apply `0x00758AA0` calls `0x006DE370` and
then `0x006DE3C0`, so `+0x15D` ends at 0 after initialization.

## 0x0198: chocobo name

STATIC. Handler `0x00576150` builds a string from the payload pointer with a
length of -1, so `0x00447260` scans to the first zero byte. There is no payload
bound. It stores the string in element `0x36` of the global context deque
through `0x0076A850`. A sender must include the terminator inside the payload.
The observed application size is 32 bytes.

INFERRED: this is the deque described under
[global context elements](../resource/battle-log-line-path.md#bl-07-global-context-elements),
so text rows can print the name. No row or Lua reader of element 54 was
traced.

## 0x01A7: player dream

STATIC. The element arm calls slot 81 and then, on either actor
implementation, replaces bits 8 to 13 of the word at `E+0xE8` with
`byte0 & 0x3F` (`0x0058D654..0x0058D66C`). The arrival setup `0x0058ADC0`
clears those bits. Predicate `0x00585E50` returns 1 for values `0x15..0x21`
and `0x23`; the
[arrival heading flip](seam-layout-staging.md#same-zone-continuation-through-stage-12)
is its caller.

On an initialized player the LuaActorImpl slot does nothing else, so
`+0x161` and `+0x162` change only through actor initialization. Their readers,
including the `_onLoginEvent` arguments and the values 1, 2 and `0x14`, are
described in
[the login event path](../resource/sqwt-command-parameter-consumer.md) and
[Block event cleanup](../script/chat-log-window-and-nameplate.md#visibility-in-block-event-cleanup).

## Retail observations

The [packet catalog](https://github.com/XIVLegacy/xivl-opcodes/blob/main/opcodes.json)
lists application sizes of 8 bytes for `0x0197` and `0x0199` and 32 bytes for
`0x0198`. `0x0199` and `0x0198` appear in zone arrival captures. `0x0197`
appears in the mount capture, followed by the faster speed pair in
[movement speed observations](https://github.com/XIVLegacy/xivl-captures/blob/main/studies/movement-speed-band-observations/derived/observed-bands.md).
The catalog lists no capture of `0x01A0` or `0x01A1`.

## Not established

- The server rules for grades, rental times, goobbue ownership and dreams.
- The meaning of the goobbue byte values and of bits 1 to 7 of `0x01A1`.
- The meaning of each dream code and of the second dream byte.
- Which text rows read the chocobo name.
- Runtime behavior for an unlisted grade or a missing name terminator.
