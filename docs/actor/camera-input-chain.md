# Camera input chain

How the 1.23b client turns wheel, mouse drag and camera commands into
`CameraActor` state: which context key a fresh session runs, which float the
wheel writes, the clamp and rate constants, the lens and the blend. The
[indexed float storage](indexed-float-clamp.md) page records the getter and
setter. [Camera context registration](camera-context-selection.md) records
keys 0, 2, 4 and 6. The key table below covers all eleven keys.

The manifest is [`config/camera_input_chain.json`](../../config/camera_input_chain.json).
[`tools/verify_camera_input_chain.py`](../../tools/verify_camera_input_chain.py)
checks the camera context and command contracts against the retail executable
and carries the numeric model that the tests exercise.

## Evidence identity

- Binary: `ffxivgame.exe` retail 1.23b, image base `0x00400000`, size
  `15996808`, SHA-256
  `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
  Addresses are VAs.
- Tools: Capstone 5.0.7 in x86 32-bit mode over the file-backed PE sections,
  with the section table parsed by hand. Ghidra 12.1.4 decompiled
  `0x007F7EF0`, `0x007F8200`, `0x007F7AF0`, `0x007F7D40`, `0x007F7940` and
  `0x0055CDB0` as an independent reading. Its output agreed with the
  instruction reading in every row it covers.
- Tiers: STATIC is read directly from instructions and data. INFERRED needs
  the assumption stated in the row. Anything else is listed as unresolved.
- Notation: `+0xNNN` on its own is a `CameraActor` offset. `ctx` is the
  selected context object. The camera is the argument the context methods
  receive.

## Context keys

The constructor `0x0061B5A0` allocates, constructs and inserts eleven contexts
through the registry call `0x00621BE0`. Each row is checked at its constructor
call, its key store and insert call, and its derived vtable store.

| Key | Class | Constructor | Vtable | Update arm |
|---:|---|---|---|---|
| 0 | `CameraActorContextTPS` | `0x007F3AD0` | `0x00FF10BC` | single |
| 1 | `CameraActorContextFPS` | `0x007F1730` | `0x00FF101C` | single |
| 2 | `CameraActorContextWowTPS` | `0x007F1FC0` | `0x00FF1204` | tick |
| 3 | `CameraActorContextWowFPS` | `0x007F1DC0` | `0x00FF1164` | tick |
| 4 | `CameraActorContextTPS_Lock` | `0x007F4A40` | `0x00FF110C` | single |
| 5 | `CameraActorContextFPS_Lock` | `0x007F1840` | `0x00FF106C` | single |
| 6 | `CameraActorContextWowTPS_Lock` | `0x007F5C10` | `0x00FF125C` | tick |
| 7 | `CameraActorContextWowFPS_Lock` | `0x007F1EC0` | `0x00FF11B4` | tick |
| 8 | `CameraActorContextCharaSelect` | `0x007F2400` | `0x00FF0F24` | single |
| 9 | `CameraActorContextCharaCreate` | `0x007F26D0` | `0x00FF0F74` | single |
| 10 | `CameraActorContextCharaFocus` | `0x007F2C70` | `0x00FF0FCC` | tick |

STATIC. The constructor stores key 11 (`0x0B`) at `+0x438` as the previous-key
sentinel and registers no context under it. Keys 1, 3, 5 and 7 are the
first-person classes.

For keys below 8, `key & 3` names the family: 0 TPS, 1 FPS, 2 WowTPS, 3
WowFPS. Keys 4 to 7 are the same families with the `_Lock` classes. The setter
`0x00618650` moves a requested key into the lock range when `0x00616F90`
returns zero and into the plain range when it returns nonzero. The tables are
at `0x006187BC` (4 to 7 map to 0 to 3) and `0x006187CC` (0 to 3 map to 4 to 7).
When `0x007A3A60` holds for the object at `+0x590` of the pointer that `+0x440`
or `[[+0x118]+0xD0]` resolves to, a second table
(`0x006187E4`, arms at `0x006187DC`) maps 0, 1, 4, 5 to 0 and 2, 3, 6, 7 to 2,
so that predicate removes the first-person keys. With `+0x448` bit `0x10` set,
requests for keys 1, 3, 5 and 7 return before any change. The results of
`0x00616F90` and the lock record it reads are on
[lock record and TargetActor](camera-held-keys-and-lock-aim.md#lock-record-and-targetactor).
The user-level meaning of `0x007A3A60` is unresolved.

Client consequence. A client that models only key 0 can name the
other keys from this table. A client that applies the lock record also needs
keys 4 and 6, and their lock-key behavior is only partly traced, see Open
questions.

## Initial state

STATIC. The constructor writes the following.

| Field | Value | Site |
|---|---|---|
| `+0x3F4`, `+0x3F8`, `+0x3FC`, `+0x400`, `+0x3F0` | float `4.5` from `0x00FB70B8` | `0x0061BC32..0x0061BC63` |
| `+0x434` | literal `1`, replaced by the selection below | `0x0061B7A9` |
| `+0x438` | `0x0B` | `0x0061B7B3` |
| `+0x428` | `0.75` from `0x00F5988C` | `0x0061B791` |
| `+0x42C` | `0.0`, until the first command 6 arrives | `0x0061B799` |
| `+0x1D8` | `1.0` | `0x0061B684` |
| `+0x1C4` | byte `0x12` | `0x0061B663` |
| `+0x1C6` | low nibble cleared | `0x0061B635` |

The selection at `0x0061BC63..0x0061BCD7` starts at key 0 and takes key 4 when
`0x00616F90` returns zero. When the `0x007A3A60` remap holds it turns key 4 into
key 0. A fresh session therefore selects key 0 or key 4 and never a Wow or
first-person key. Because the literal 1 differs, the change block runs and
stores `30.0` to `+0x43C` (see Blend). The slot read by key 0 is slot 0 and the
slot read by key 4 is slot 1, so both start at 4.5 units of eye distance before
the guarded query adjustments of the endpoint producers.

Command 3 restores the four slots to 4.5 through the
[reset routine](#reset-and-seats). The camera element sends event 3 from its
default-position routine, see Pointer path.

Client consequence. The initial chase radius is 4.5. Its look-at height comes
from [model elements](gameplay-camera-follow-and-lock.md#look-at-vectors).

## Update pipeline and command receiver

STATIC. The update `0x006195D0` computes `dt = (float)elapsed * 30.0 /
300000.0` from the first dword of its argument (`0x006195F1..0x006195F9`
with the doubles at `0x00FA7B18` and `0x00F67020`). The unit of `elapsed` is
unresolved, with a conditional reading on the
[update clock](../resource/character-creation-camera-input.md#update-clock)
section. The key then selects one of two arms through the byte table
`0x00619E64` and the table `0x00619E5C`.

| Arm | Keys | Calls |
|---|---|---|
| tick | 2, 3, 6, 7, 10 | ctx `+0x1C` with `dt`, ctx `+0x20` per queue A item, ctx `+0x24` per queue B item, then ctx `+0x28` |
| single | 0, 1, 4, 5, 8, 9 and any other key | ctx `+0x04` with `dt` |

After the arm the update runs the interpolator `0x0060E4C0` and the transform
builder `0x00617A80`. The queues are the containers at `+0x1DC` (A, items are
pointers to a command payload) and `+0x1F4` (B, items are the first 16-bit word
of a payload). Their readers are `0x007F89F0` and `0x007F8A50`.

`CameraActor` vtable slot 157 at `0x00FB92E0` is the command receiver
`0x0061A6C0`. Ids 0 to 0x30 index the table at `0x0061AE48`. The rows below
are the ones traced to a store or a call.

| Id | Effect |
|---:|---|
| 1 | copies 12 payload bytes to `+0x1BC` (4 words) and `+0x1C4` (dword), then requests key 0 (families 0, 2) or key 1 (families 1, 3) when either of the first two words is nonzero |
| 3 | [reset](#reset-and-seats) with flag 1 |
| 4, 5 | float to `+0x40C`, `+0x1D8` |
| 6 | float to `+0x42C`, the first person [listener offset](../resource/sound-playback-rules.md#source). `CameraElement` sends its float `+0x13C` (`0x00562663..0x00562684`), which its constructor sets to -2.0 (`0x0056643F`, from `0x00FA5134`) |
| 7 | float to `+0x430`, the [listener position scale](../resource/sound-playback-rules.md#source) |
| 16 | set context key |
| 17 | toggle the TPS and FPS family |
| 20, 23 | float to `+0x404`, `+0x424` |
| 40 | queue A push |
| 42 | queue B push |
| 41 | key request, payload handled by `0x00618CB0`, see [middle drag steering](gameplay-camera-follow-and-lock.md#middle-drag-steering) |
| 43, 45 | `+0x448` bit `0x04`, bit `0x10` set from the payload |
| 44 | `0x00618B40` with the payload flag |
| 47 | optional key request, slot 0 from payload float 0 through the clamp setter, then `0x00619F80` with float 1 |
| 48 | `0x00619FE0` with two floats |
| 0x2E | sent by the update itself through `0x007CE7B0` (`0x00619A22`) for keys 0 and 2 with 8 bytes, two floats from `0x00619010` and `0x006190E0`. The [camera element](gameplay-camera-follow-and-lock.md#command-0x2e) as receiver is INFERRED |

Commands 40, 41 and 42 return while the first or second word stored by command
1 is nonzero. The pushes `0x00618BF0`, `0x00618C50` and `0x00618CB0` request key
2 for families 0 and 2 and key 3 for families 1 and 3 before they store the
item, through the tables at `0x00618C38`, `0x00618C98` and `0x00618FFC`.

Client consequence. A pointer drag or a wheel notch while in key 0
or key 4 first switches to the Wow family (key 2 or 3, normalized by the lock
rule), then applies its effect. A camera-move command with a nonzero payload
switches back to key 0 or 1. The client can keep one orbit state and treat the
switch as the point where mouse look starts.

## Pointer path

`CameraElement` (`Application::Main::Element::System::CameraElement`,
constructor `0x00566380`) is a UI element, not a camera object. Its constructor
subscribes four handlers at `0x005665D0..0x005666F2`.

| Event | Id and strategy | Handler |
|---|---|---|
| `PreviewMouseMove` | `0x11`, 2 | `0x0055C9B0` |
| `PreviewMouseUp` | `0x17`, 2 | `0x0055CB60` |
| `PreviewMouseDown` | `0x07`, 2 | `0x0055CC90` |
| `MouseWheel` | `0x1E`, 0 | `0x0055CDB0` |

STATIC. The mouse-down handler (before each button branch), the wheel handler
and the mouse-move handler (two sites, `0x0055CA61` and `0x0055CB1A`) first
call `0x004D7580` on `[esi+0x7C]`, then a vtable method of the returned object
(slot `+0x30`, and `+0x0C` at `0x0055CA6A`), and return without sending a
command when the result is nonzero. The mouse-up handler has no such call.
The methods read the player and camera control counts, see
[control count readers](camera-held-keys-and-lock-aim.md#control-count-readers),
so the chain below is not unconditional.

STATIC. The handlers raise events through `0x004D7980` whose ids equal the
camera command ids of the previous section, with matching payload sizes (10
bytes for 0x28, 2 for 0x2A, 12 for 1, 4 for 0x17, 8 for 0x2F).

STATIC. Those records reach the `CameraActor`. The element constructor queues a
creation message, type `0x0D` with the dword payload `0x0C`, under its own id
(`0x00566575..0x00566595`). When no actor holds that id, the scene dispatch
`0x007C93C0` passes the message through `0x007C9110` to the factory
`0x007A02D0` (`0x007C94A5..0x007C94CF`). The factory selects `0x0079F7E0`
(table store `0x007A0501`), and that routine calls the `CameraActor`
constructor `0x0061B5A0` (`0x0079F834`). `0x004D7980` keys each later record
with the same id and queues it through the same object
([record path](chara-look-at-consumers.md#record-path)). The ring write
`0x004E82A0` and read `0x004EB800` keep the order, so the creation precedes
every command. The dispatch then calls virtual `+0x274`, slot 157, of the actor
found for the id (`0x007C95D3..0x007C95F2`).

Buttons. The Win32 handler stores bit 1 for `WM_LBUTTONDOWN`, 4 for
`WM_RBUTTONDOWN` and 2 for `WM_MBUTTONDOWN` (table `0x00D31D9C`, stores at
`0x00D31C6E`, `0x00D31CA3`, `0x00D31C86`). The device state conversion at
`0x00547FBA` maps mask bits 0, 1, 2 to state bytes `+8`, `+9`, `+0xA`.
`PreviewMouseDown` tests byte `+0xA` first and starts the drag that sends
command `0x28`, then byte `+9` for the drag that sends `0x29`. INFERRED. The
right button therefore drives the orbit and the middle button drives command
0x29. The left button is not used by the element. The hop from the Win32
statics to the event's state object is not traced.

Drag payload. The 10-byte payload of command `0x28` is five 16-bit words:
pressed flag, `dx`, `dy`, `x`, `y`. `dx` and `dy` are the cursor change since
the previous move in the event's float coordinates truncated to integers
(`0x0055CA83..0x0055CB57`). The consumers read words 1 and 2.

Wheel. The Win32 handler at `0x00D31D25` adds the signed high word of
`wParam` to an accumulator and divides by 120 keeping the remainder, so the
wheel value is whole notches. The remainder accumulator is the dword at
`0x01378398` and the notch result is stored at `0x013783A8`. STATIC.
`0x0055CDB0` multiplies the notch count by 200, truncates to 16 bits and sends
command `0x2A` with those 2 bytes. STATIC. The device word the handler reads is
loaded from offset 8 of a record at `0x00547F42`. INFERRED. That record is the
statics block around `0x013783A0..0x013783AC` (x, y, wheel, button mask), and
the record handed to the loader is not traced.

Commands. `0x00566D10` handles the `RaptureCommands` objects (names at
`0x00FA7EA0..0x00FA8020`). `MoveCamera` stores its two 16-bit arguments at
sub-object `+0x8C` and `+0x8E`. `ForwardCameraOn` and `BackwardCameraOn` store
-1.0 and 1.0 at `+0x16C` and send event `0x17` with that float, and the `Off`
commands send 0.0. `ZoomCamera` stores its first argument as a float at
`+0x170` and, while `+0x16C` is zero, sends event `0x17` with the second
argument times 0.015625. `ChangeCameraMode` sends event `0x11` and then runs the
default-position routine `0x005636B0`. Every call ends by sending event 1 with
the 12 bytes at `+0x8C` (`0x0056701A`). `DefaultCameraPosition` runs `0x005636B0`,
which sends event `0x2F` with a radius and an angle read from the config blob,
then event 3, then `0x2F` again. `TPSCameraInitialize` first writes 4.5 and 0.0
through the config writers and then sends `0x2F` (`0x00566CA0`). The element
constructor stores 4.5 at `+0x128` and `+0x12C` and the byte `0x12` at `+0x9C`.
The gating of these commands by the RaptureUserControl counts, which the server
drives through s2c 0x0193 subopcodes 0x14 and 0x15, is described in
[s2c 0x0193 native state](../net/s2c-0193-native-state.md) and is not traced
here.

STATIC. The middle-button arm of `0x0055CC90` tests byte `+9`, checks
slot `+0x0C` of the object `0x004D7580` returns, stores byte `+0x16E` = 1
and the cursor position at the words `+0x170` and `+0x172`, and calls
`0x00D35310(1)` (`0x0055CD3F..0x0055CD9B`). It sends no command at the
press. The right-button arm also calls `0x00D35310(1)` after it sends
command `0x28` (`0x0055CD22`). The mouse-move handler sends command `0x29`
for the middle drag, see
[middle drag steering](gameplay-camera-follow-and-lock.md#middle-drag-steering). Neither
button handler has an arm for two buttons held together.

Client consequence. Wheel input should be quantized to whole notches
before it reaches the camera model. Rotation should use the cursor change per
move. Right drag orbits. The left button does not orbit. The middle-button drag
(command `0x29`) [steers the actor](gameplay-camera-follow-and-lock.md#middle-drag-steering).

### Cursor visibility during camera drag

STATIC. In `PreviewMouseDown`, the right-device-byte arm supplies zero
from its admitted control-count check to `0x0090ED80` at `0x0055CCC2`,
before sending the pressed `0x28` payload. The admitted middle-byte
arm also supplies zero at `0x0055CD5B`. The right release at
`0x0055CC25..0x0055CC37` requires the current device byte `+0x0A` clear
and the retained `+0x188` word nonzero. It clears and sends the
released `0x28` payload, then supplies one at `0x0055CC77`. The
middle release requires byte `+9` clear and retained `+0x16E`
nonzero, clears that byte and supplies one at `0x0055CC1A`. A fresh
unarmed release bypasses that arm. The right and middle release
checks are separate.

`0x0090ED80` retains the request at `0x012DFA64` and forwards it to
`0x0090EBC0` at `0x0090ED8A`. When `0x013569C9` is nonzero, the latter
requests cursor-element Visibility 2 only for a nonzero argument and
nonzero retained request. Otherwise it requests 0 for a present
cursor element. `0x0090ED80` separately updates the present `+0x2A4`
child under the same mode byte at `0x0090ED9B..0x0090EDCD`.

With the mode byte zero, `0x0090EC1E..0x0090EC28` calls its configured
callback when present. The
[startup config](../input/system-configuration-consumers.md#direct-startup-joins)
feeds `C+0x50` into `0x013232B5`. Startup supplies the inverse of that
byte and callback `0x004016D0` at `0x0040191D..0x0040192D` to
`0x0090EC80`, which stores the mode and callback at `0x0090EC8A` and
`0x0090EC90`. In that callback, a zero argument reaches USER32
`SetCursor(NULL)` at `0x0040171D`. A nonzero argument can select a
native cursor handle through the cursor field and table below. It
still requires the retained request to be nonzero, a current cursor
object, a matched name and a nonnull handle-cell pointer. Those
checks also reach `SetCursor(NULL)` on failure.

The camera press and release also reach `0x00D35310`, which forwards
to `0x00D31EB0`. The true branch submits its window rectangle to
`ClipCursor` at `0x00D31EEF`. The false branch submits null at
`0x00D31EFD`. This is a separate confinement request from visibility.

### Hardware cursor table

STATIC. Window setup calls USER32 `LoadCursorA` for the eight group
ids at `0x00401DB4..0x00401E5A`, using its retained module handle.
`0x004016D0` reads the current cursor object's `+0x228` name through
`0x0090EA30` and passes it to `0x00403B20` with the count 11 and table
`0x01265018`. The matcher walks name and handle-cell pairs with stride
8, then returns the matching cell pointer through the output argument
at `0x00403B5C..0x00403B69`. The callback dereferences a nonnull cell
for USER32 `SetCursor` at `0x00401714`.

| Name | Handle cell | Group id | Cursor image id | Hotspot |
| --- | --- | --- | --- | --- |
| Arrow | `0x013232B0` | 130 | 8 | (3, 4) |
| Hand | `0x013232AC` | 131 | 9 | (3, 4) |
| IBeam | `0x013232A8` | 133 | 11 | (15, 15) |
| No | null | | | |
| None | null | | | |
| SizeNESW | `0x013232A4` | 134 | 12 | (15, 15) |
| SizeNS | `0x013232A0` | 135 | 13 | (15, 15) |
| SizeNWSE | `0x0132329C` | 136 | 14 | (15, 15) |
| SizeWE | `0x01323298` | 137 | 15 | (15, 15) |
| Wait | null | | | |
| HandGrab | `0x01323294` | 132 | 10 | (15, 15) |

MEASURED. Each nonempty numeric cursor group points to one image of
32 by 32 pixels, with one plane and eight bits per pixel. The group
height is twice the single cursor image height. The image's first
two words give the hotspot in the table. The names, cells, group
links and dimensions were read from the original section-mapped PE.
Ghidra instructions on both camera arms and release gates, config
handoff, mode dispatch and cursor calls were checked against the same
executable bytes. The live cursor name, actual window route and the
selected host cursor result remain conditional. The
[cursor selection rule](../input/sqwt-pointer-cursor-selection.md) owns
which name is applied. No traced code applies No, None or Wait. Startup
presentation order is separate from this visibility trace.

MEASURED. The images were read from the executable's cursor resources:

| Name | Image |
| --- | --- |
| Arrow | Gloved hand, index finger pointing up and left |
| Hand | Open gloved hand, fingers spread |
| HandGrab | Closed gloved hand |
| IBeam | Vertical text bar |
| SizeNESW, SizeNS, SizeNWSE, SizeWE | Double-headed arrow along the named axis |

## Wheel zoom

STATIC. Queue B items are 16-bit wheel payloads `p = 200 * notches`. The
context slot 9 methods process one item each.

| Key | Method | Rule |
|---:|---|---|
| 2 | `0x007F7EF0` | if `p > 0` and slot 0 is at most 1.5, set `+0x448` bit `0x02`. Then slot 0 = clamp(slot 0 - p / 500.0, 1.5, 10.0) through `0x00611350` |
| 6 | `0x007F8200` | the same rule on slot 1 |
| 3 | `0x007F7AF0` | if `p < 0` and `+0x428` is at least 1.0, set the flag. Then `+0x428` = clamp(`+0x428` - p / 1000.0, 0, 1) |

One notch therefore moves the eye distance by 0.4 toward the focus in third
person. From the default 4.5 the eighth notch reaches the 1.5 floor and the
ninth raises the flag. The update tests the flag at `0x0061973C..0x0061974A`,
clears it and calls the family toggle `0x006187F0`. The toggle
table is at `0x00618ACC`. Family 0 requests key 1, family 1 requests key 0,
family 2 requests key 3 and family 3 requests key 2. When `0x00616F90` returns
zero the request is the lock key instead (5, 4, 7, 6), see the arm checks in
the manifest.

First person uses `+0x428` as a zoom in 0 to 1. One notch moves it by 0.2, and
a backward notch at zoom 1.0 returns to third person.

Continuous axis. Command 23 stores a float at `+0x424`. The tick methods add
`+0x424 * dt / 10.0` to slot 0 through the clamp (`0x007F5450` at
`0x007F566E..0x007F5692`). The same `+0x424` read appears in the key 0 update
at `0x007F4061..0x007F40CE`.

The clamp bounds 1.5 and 10.0 are the setter constants documented on the
[indexed float page](indexed-float-clamp.md). They are the radius limits of
slots 0 and 1. Slots 2 and 3 are not written by the traced handlers.

## Held zoom keys

STATIC. The `ZoomCamera` row of `key_config` has binding type 2, the axis type
of [held keys](camera-held-keys-and-lock-aim.md#held-key-pair), so its
keyboard slots take the entries of that page in the same order. Front is the
first slot (O, with NumPad9 as the second key) and takes the entry of Up. Back
is the second slot (P, with NumPad3) and takes the entry of Down. The pair
that reaches the command is therefore (0, -100) while Front is held, (0, 100)
while Back is held and (0, 0) while neither or both are, with the slot names of the `MoveCameraFront1$` family in
`xivl-client-data:docs/movement-binding-rows.md`, "Camera movement rows". The `ZoomCamera` arm sends the second value times
0.015625 as event `0x17` (`0x00566E96..0x00566EEE`), so a held Front sends -1.5625
and a held Back 1.5625. Command 23 stores it at `+0x424`.

STATIC. The key 0 update `0x007F3BA0` reads `+0x424` at `0x007F4061` and
compares it with the float zero at `0x01086650`. A nonzero value computes
`+0x424 * dt / 10.0` (the double 10.0 at `0x00F67848`), adds it to the level
radius at ctx `+0x84` (`0x007F40A1..0x007F40AD`), reads slot 0 through
`0x0060E970`, adds the same step and stores it through the clamp setter
`0x00611350` (`0x007F40B5..0x007F40CE`). The direction-dot arm at
`0x007F41B9..0x007F426B` then clamps the level radius between the greater of
`R - 1` and 1.5 and the slot 0 value `R` read after that store, see the
[endpoint queries](camera-transform-inputs.md#key-0-endpoint-queries-and-smoothing).
The command requests no context key, so a held zoom key keeps key 0 or key 2.
The key 2 tick `0x007F5450` applies the float to slot 0 with divisor 10.0 and
the key 3 tick `0x007F4E90` applies it to the first person zoom with divisor 50.0.

Client consequence. A held Front shrinks the third person radius at
`1.5625 / 10.0` per update unit through the 1.5 to 10.0 clamp, a held Back
grows it, and neither raises the first person toggle that the wheel raises.
The key 0 update carries the step into its level radius as well. First person
moves the 0 to 1 zoom at `1.5625 / 50.0` per update unit. The update unit rate
is the open [update clock](#update-pipeline-and-command-receiver) question.

Client consequence. The third-person wheel step is 0.4 per notch and its radius
limits are 1.5 and 10.0. Zoom in past 1.5 toggles to first person. Wheel input in first person
changes a 0 to 1 zoom that maps to the field of view below.
Mounting changes the third person radius under keys 0 and 2, see
[mounted camera radius](mounted-movement-and-camera.md#camera-radius).

## Drag rotation

STATIC for the formulas and the flag gate, INFERRED for the roles of the two
angles and for what the flag means. Queue A
items are read at words `+2` (`dx`) and `+4` (`dy`). The invert byte `+0x1C6`
negates `dx` for bit 8 and `dy` for bit 4 in third person. In first person bit
2 negates `dx` and bit 1 negates `dy`.

| Key | Method | Rule |
|---:|---|---|
| 2 | `0x007F7D40` | ctx `+0x8` += `dy / 100.0 * 0.2 * s` limited to +-0.7853982 (pi/4). ctx `+0xC` += `dx / 100.0 * 0.2 * s`, wrapped to -pi..pi. `s` is `+0x1D8` |
| 3 | `0x007F7940` | ctx `+0x4` += `dy / 100.0 * 0.15 * s` limited to +-1.3962635 (80 degrees). ctx `+0x8` += `dx / 100.0 * 0.15 * s`, wrapped |

When the follow predicate `0x007A4610` holds, key 3 turns the actor by
`dx / 100.0 * 0.1 * s` through `0x007AA5B0` and leaves its yaw alone. Key 2
tests its context byte `+0x10` at `0x007F7E17` after the pitch update. While
the byte is nonzero it turns the actor by `dx / 100.0 * 0.1` and does not
change ctx `+0xC`. The yaw orbit above therefore applies only while `+0x10` is
zero. The follow tick below writes the byte every tick, 1 at `0x007F5653` and 0
at `0x007F565C`, so it mirrors the predicate. INFERRED. The
[predicate is clear](gameplay-camera-follow-and-lock.md#follow-predicate) during an ordinary
walk, so a walking player's key 2 drag orbits (INFERRED).

The key 2 endpoint producer `0x007F56B0` builds a rotation about X from ctx
`+0x8` with `0x0061F250` and a rotation about Y from ctx `+0xC` with
`0x0060D290` (rows `(1,0,0,0)` and `(0,1,0,0)` respectively). The eye is the
object vector plus slot 0 times the product applied to `(0,0,1,0)`, see the
[endpoint page](camera-endpoint-calculation.md). Pitch is therefore limited to
45 degrees up or down in third person and yaw is unbounded. The sign
convention of the resulting screen motion depends on the rotation order and
the object vector's basis and is not derived here.

With `s = 1.0` the third-person rates are 0.002 radians per cursor unit and the
first-person rates 0.0015.

Key 0 consumes the camera-move payload instead. Its yaw step is
`dx / 100.0 * 0.0625 * dt * s` applied through `0x0060D290`
(`0x007F3FC5..0x007F4000`). The values `MoveCamera` carries for a held key,
the height step and the lock record are on
[held keys and the lock record](camera-held-keys-and-lock-aim.md).

Client consequence. Right drag rates and limits can use these
constants: pitch +-45 degrees and 0.002 radians per cursor unit in third person.
Yaw orbit applies only while the key 2 byte `+0x10` is zero. Retail turns the
actor instead while it is set, under
[auto-run or a middle drag steer](gameplay-camera-follow-and-lock.md#follow-predicate). A client
should orbit during an ordinary walk (INFERRED).

## Key 2 entry

STATIC. The key 2 context vtable `0x00FF1204` holds the tick at `+0x1C`
`0x007F5450`, the drag method at `+0x20` `0x007F7D40`, the wheel method at
`+0x24` `0x007F7EF0` and the endpoint producer at `+0x28` `0x007F56B0`. Its
`+0x08` slot `0x007F59C0` takes the camera and the previous key as stack
arguments. The key 0 vtable `0x00FF10BC` has `0x007F46A0` in the same slot.

STATIC. The slot stores the object receiver from `0x00616380` at ctx `+0x04`.
For previous keys 0, 4 and 6 it calls the focus helper `0x00664100` with the
float 0.5 (`0x00F62F60`) and forms `D`, the camera vector at `+0x330` minus
the helper result (`0x007F5AB5..0x007F5AD8`). For previous keys 1 and 3 it
forms `D` from the vectors at camera `+0x330` and `+0x340`
(`0x007F59FC..0x007F5A1E`). Then ctx `+0x08` is the negated result of the
CRT dispatch `0x009DAEBA` on `D.y` and the length of `D` with its y lane
cleared, and ctx `+0x0C` is the same dispatch on `D.x` and `D.z`
(`0x007F5A5E..0x007F5A85`, `0x007F5B15..0x007F5B3C`). INFERRED. The dispatch
is the two argument arctangent, which the sign of the pitch and the
[endpoint producer rows](camera-endpoint-calculation.md) agree with: a yaw
`atan2(x, z)` of the eye offset turns `(0,0,1)` back onto that offset through
the rows of `0x0060D290`.

STATIC. For any other previous key the slot calls the vtable slot `+0x10`
`0x007F5B80`, the key 2 [seat](#reset-and-seats). Without an object it stores
`-0.1745329` (`0x00FF1250`) at ctx `+0x08` and `-3.1415927` (`0x00FF124C`) at
ctx `+0x0C`. With one it stores the same float at `+0x08` and the actor heading
lane `+4` minus pi at `+0x0C`.

STATIC. Neither the enter slot nor the endpoint producer reads the key 0 eye
distance. The endpoint producer places the eye at ctx object vector plus slot
0 times the rotated `(0,0,1)`, so the eye keeps the direction of `D` and takes
the slot 0 radius. The drag method `0x007F7D40` limits ctx `+0x08` to
`+-0.7853982` after every add, even for a zero `dy`, so a seed beyond 45
degrees moves to the limit on the first drag. The wheel method `0x007F7EF0`
leaves ctx `+0x08` alone, so a wheel notch keeps the seeded pitch.

UNKNOWN. The identity of the caller that passes the previous key, and the
value `0x00664100` returns for the 0.5 argument. The client may read the focus
as the look-at.

## Reset and seats

STATIC. A seat is context vtable slot `+0x10`. It takes the camera and a second
argument, which the key 0 and key 2 seats do not read. The reset
`0x006179B0(flag)` calls the seats of keys 9 and 8, then the seat of the
current key only when `+0x434` is below 4. It writes 4.5 to the four distance
slots only when the flag is nonzero. For keys 1 and 5 it writes 0.75 to
`+0x428` with either flag. It writes neither the key `+0x434` nor the blend
timer `+0x43C`.

Two rel32 callers of the reset were found in the code section. Computed calls
were not searched.

| Caller | Flag | Distance slots |
|---|---:|---|
| Command 3, `0x0061A780` | 1 | restored to 4.5 |
| Actor record `0x27 {3,type}`, `0x0066323D`, sent by an [arrival](zone-arrival-and-loading-release.md#camera) | 0 | kept |

STATIC. The seats of the plain keys act as follows when a target actor
resolves. The heading is that of the follow target named below.

| Key | Seat | Effect |
|---:|---|---|
| 0 | `0x007F6170` | Eye behind the actor heading at the slot 0 radius and 0.5 (`0x00F62F60`) above the focus of `0x00664100` with argument 0. Writes the candidate and the smoothed eye and focus, and camera `+0x330` and `+0x340`, so the key 0 smoothing does not start from the old place. Clears the downward-probe latch ctx `+0x88` |
| 2 | `0x007F5B80` | The pitch and yaw of [key 2 entry](#key-2-entry), which put the eye 10 degrees above the key 2 focus and behind the heading. Leaves the distance alone |
| 1, 3 | `0x007F3690`, `0x007F5190` | View yaw to the actor heading, pitch 0 |

The key 2 endpoint producer then places the eye at the slot 0 distance, applies
its [queries](camera-endpoint-calculation.md#query-results-and-branch-paths)
and stores the result without rate smoothing.

STATIC. A changed target also seats. The follow target is the actor that
`+0x440` names when it resolves, else container `+0xD0`
(`0x00616380..0x006163A7`). Each camera update that reaches the context code
compares that pointer with `+0x1D0`. On a difference it stores the pointer and, for a key below 8, calls
the seat of the current key (`0x00619759..0x006197A7`). This includes the lock
keys 4 to 7, which the reset skips. Keys 0 and 2 make the same comparison with
their ctx `+0x04` (`0x007F3BD5..0x007F3BE9`, `0x007F56EA..0x007F56FE`).
INFERRED. An actor object rebuilt at another address, or after an update that
saw no target, is therefore seated again while the key is below 8.

Key 0 also seats on a [position jump](camera-held-keys-and-lock-aim.md#position-jump).
Key 2 has no such test in its tick or its endpoint producer.

## Follow tick

INFERRED. The key 2 tick `0x007F5450` runs when the actor's helper predicate
`0x007A4610` holds, which reads bit 3 of the helper dword at `+4`. The tick
reads a heading lane from the actor (`+0x94` method, lane at `+4`), subtracts
pi and wraps to -pi..pi. It blends ctx yaw toward it as the vectors
`(cos, sin)` with weight `min(1.0, 0.2 * dt)`, then stores `atan2` of the
result and sets ctx `+0x10` to 1 (`0x007F5653`). When the actor pointer at
`+0x4` is null or the predicate fails, the tick sets `+0x10` to 0
(`0x007F565C`) and skips the blend. In both cases it then adds `+0x424 * dt /
10.0` to slot 0. The predicate is the one named `ctl` on the
[locomotion selection](locomotion-selection.md) page. The
[auto-run page](auto-run-latch.md) records that the actor command `0x20`
arm sets that bit through `0x007B04A0` and that the movement update clears
it, so the predicate is the auto-run flag. Camera command `0x29` also sets it.
Ordinary walking does not (INFERRED), see
[follow predicate](gameplay-camera-follow-and-lock.md#follow-predicate).

Client consequence. Only the blend form and rate are known, so this section
adds nothing to implement beyond the drag gate above.

## First person update

STATIC. The update arms of the
[pipeline](#update-pipeline-and-command-receiver) reach these context
slots, read from the vtables of the [context keys](#context-keys) table.

| Key | Vtable | `+0x1C` tick | `+0x20` drag | `+0x24` wheel | `+0x28` endpoint |
|---:|---|---|---|---|---|
| 2 | `0x00FF1204` | `0x007F5450` | `0x007F7D40` | `0x007F7EF0` | `0x007F56B0` |
| 3 | `0x00FF1164` | `0x007F4E90` | `0x007F7940` | `0x007F7AF0` | `0x007F5020` |

The key 1 single update, slot `+0x04` of `0x00FF101C`, is `0x007F31A0`.

STATIC. Endpoint `0x007F5020`, key 3:

- It builds the view direction from the pitch ctx `+0x4` (sine and cosine
  through `0x009D63B0` and `0x009D6280`) and the yaw ctx `+0x8` (rotation
  `0x0060D290`).
- It takes a head point from `0x00663F80` (`0x007F5105`). That routine
  calls the actor's `+0x88` method and reads an actor matrix at `+0x1740`,
  or at `+0x1880` or `+0x18C0` by the predicate `0x007A40A0` and the
  dword `+0x2B9C` (`0x00664070..0x006640B9`). The matrix producer is not
  traced, so the head height is not a constant here.
- It zeroes the y lane of the view direction, normalizes it through
  `0x0061CFD0` (`0x007F5118..0x007F5126`), and stores the head point minus
  0.22 (float `0x00FF12B8`) times that vector as the eye `+0x330`
  (`0x007F512E..0x007F514D`).
- It stores the eye plus 10.0 (float `0x00FA95A0`) times the view direction
  as the look-at `+0x340` (`0x007F5145..0x007F5167`).

STATIC. Turn by the walking keys. The key 3 tick `0x007F4E90` and the key 1
update `0x007F31A0` call `0x007A4610`, the
[auto-run](auto-run-latch.md) predicate of the
[follow tick](#follow-tick) (`0x007F4ED7`, `0x007F3300`). When it holds,
the yaw (ctx `+0x8` for key 3, ctx `+0x4` for key 1) takes the actor
heading lane from the actor's `+0x94` method. Otherwise the yaw loses
`byte * 0.0004 * dt` (double `0x00FF12C8`, 0.00039999998989515007), the
byte being the signed `C+0x11B8` that `0x0065D2F0` returns
(`0x007F4EFE..0x007F4F34`, `0x007F332C..0x007F3365`), and is wrapped to
-pi..pi. `C+0x11B8` is the byte `a` of the
[movement page](character-movement-displacement.md#signed-bytes-and-camera-transform).

STATIC. The key 3 tick then adds `+0x424 * dt / 50.0` (double
`0x00FC1040`) to the zoom `+0x428` and limits the sum to 0.0..1.0
(`0x007F4F86..0x007F5000`).

INFERRED. In first person the eye stands 0.22 behind the head point along
the level view direction and looks 10 units ahead. While auto-run is off,
byte `a` turns the view and does not enter the movement vector, see the
[first-person arm](character-movement-displacement.md#first-person-arm) of
the movement page. The sign of the turn on screen depends on the rotation
convention of `0x0060D290` and is not derived here.

Client consequence. A first-person eye can use the 0.22 back offset and
the 10.0 look distance. The head height and the turn direction on screen
stay CALIBRATION values.

## Lens

STATIC for the formulas. The post-update arms (`0x00619922`, `0x00619A2D`,
`0x00619A61`, table `0x00619E70`, index `0x00619E7C`) store `+0x40C` per key.

| Keys | `+0x40C` |
|---|---|
| 0, 2, 4, 6, 10 | `2 * atan(15.0876 / (2 f))`, `f` = byte `+0x1C4` limited to 18..28 |
| 1, 3, 5, 7 | `0.5235988 + 0.4363323 * (+0x428)` |
| 8, 9 | `+0x404`, with `-0.3` stored at `+0x414` |

The ordinary update calls `0x00610F00` with argument 0 at
`0x00619904`, before any mode arm writes a new `+0x40C` target.
The call first builds an auxiliary projection at `+0x3B0` through
`0x0060E860`, using `+0x40C + 0.5235988` as the lens input.
The later path at `0x0061115D..0x006111F6` updates three lanes as
`current + (target - current) * 0.30000001192092896`, then
narrows each to binary32. The destination and target pairs are
`+0x408/+0x40C`, `+0x410/+0x414` and `+0x418/+0x41C`.

The perspective call at `0x006112C4` uses the updated lens
`+0x408` copied to `+0x15C`, near 0.25, far 10000.0 and the
viewport width-to-height ratio. The projection builder reaches
`0x007DF300` through `0x007DF8C0`. It narrows
`double[0x00F62FF8] - fov * 0.5` at `0x007DF313`, calls tangent
at `0x007DF31B`, and narrows the result at `0x007DF320` for Y.
X uses that stored result divided by aspect at `0x007DF345`.
The resulting perspective P is copied to camera `+0x170`.

STATIC. The multiplier at `0x00F59898` halves `fov` and the double at
`0x00F62FF8` is `1.5707963705062866`, pi/2. The Y scale is therefore
`cot(fov / 2)`, so `+0x408` is the full vertical angle and the horizontal
angle follows from the viewport ratio. The 15.0876 of the third-person
formula is a vertical extent.

At `0x006112C9..0x0061131A` the camera stores
`P * (T * S)` in `+0x290`. T has the translation row
`(+0x410, +0x418, 0, 1)`. S starts as identity. Ordered positive
`+0x45C` at `0x0061102B..0x0061102E` admits the X/Y scale from
`0x0061F320`. The separate nonzero-argument route of
`0x00610F00` copies the target lens to `+0x408/+0x15C`,
uses near 0.01 and far 1000.0, and directly stores P in `+0x290`.

The `atan` routine is `0x009DAC80`, identified by its error name at
`0x012EAD50`. The offset `(+0x1C5 - 4) / 25.0` is stored at
`+0x41C`. The producer of `+0x1C4` and `+0x1C5` after the constructor is
the camera-move payload, see [focal and offset bytes](#focal-and-offset-bytes).

### Focal and offset bytes

STATIC. The command handler `0x00566D10` reads the game config store through
`0x004D73C0` before it sends event 1
(`0x00566F74..0x0056702D`). Each reader below calls the int get accessor
`0x00443E40` with a group, a key and a fallback. The store, the accessor's
record layout and the key names are on
`xivl-client-structs:docs/user-config-store-contract.md`, "Stores", "Record
model" and "Group 2, Lua group 3".

| Reader | Group, key, fallback | Config key | Payload byte | `CameraActor` field |
|---|---|---|---|---|
| `0x004B4DF0` | 2, 0, 0 | `cam_fp_vertical` | `+0x96` bit 0 | `+0x1C6` bit 0 |
| `0x004B4E10` | 2, 1, 0 | `cam_fp_horizontal` | `+0x96` bit 1 | `+0x1C6` bit 1 |
| `0x004B4E30` | 2, 2, 0 | `cam_tp_vertical` | `+0x96` bit 2 | `+0x1C6` bit 2 |
| `0x004B4E50` | 2, 3, 0 | `cam_tp_horizontal` | `+0x96` bit 3 | `+0x1C6` bit 3 |
| `0x004B4E70` | 2, 4, 18 | `cam_tp_fov` | `+0x94` | `+0x1C4` |
| `0x004B4E80` | 2, 11, 4 | `cam_tp_offset` | `+0x95` | `+0x1C5` |

The first four readers reduce the value to 0 or 1. The payload starts at
`+0x8C` of the same sub-object, and the command 1 arm `0x0061A7B5` copies its
bytes 8 to 11 to `CameraActor` `+0x1C4`.

The registered defaults of `cam_tp_fov` and `cam_tp_offset` are 18 and 4, and
the constructor writes `0x12` to `+0x1C4`. With default settings the
third-person focal value is therefore 18 before and after a command 1
arrives, which gives `2 * atan(15.0876 / 36)`, about 0.7937 radians. The
constructor does not write `+0x1C5`, so the offset target is 0 once a command 1
with the default has arrived. Event 1 reaches slot 157 by the
[pointer path](#pointer-path). What the camera settings widget writes to the
two keys is not traced.

A byte search of `0x0060C000..0x00624000` and `0x007F0000..0x007FA000` for the
displacement `0x1C4` found the `CameraActor` stores at `0x0061B663` and
`0x0061A7C4` only. The stores in `0x006125E0` belong to another object, which
reaches the camera through its own `+0x7A0`. The dword store at `0x00613CAD`
is in `0x00613B10`, slot 157 of the `GameManagerActor` vtable `0x00FB8134`,
not `CameraActor`. It rewrites the low flag bits of that object's own `+0x1C4`
word. Code outside those ranges was not searched.

STATIC. The draw end of the chain is on
[ordinary screen view and projection handoff](../resource/limsa-rain-presentation.md#ordinary-screen-view-and-projection-handoff).
The normal refresh hands the `+0x290` projection to the screen camera. With the
nonzero flag at `0x00BB9FD0` and the selected screen slot retaining that camera,
it supplies the current shader projection. That bounds the ordinary unadjusted
sample under the continuity and ordering conditions stated there. The selected
current camera, the adjusted branches and other matrix producers stay open.

Client consequence. A third-person camera at default settings draws a vertical
field of view of `2 * atan(15.0876 / 36)`. A client that keeps a camera config
store reads `cam_tp_fov` and `cam_tp_offset` from it.

### Combined view and projection

After the normal projection refresh and any mode target write,
the update interpolates endpoints at `0x00619A92` and calls
builder `0x00617A80` at `0x00619A9B`. The builder uses the
`+0x310/+0x320` endpoints for its basis and translation and
stores the adjusted view V in `+0x250`. The adjustment at
`0x00617DEE`, the
[camera shake](../resource/rotation-basis-and-camera-quake.md#shake-law),
requires a remaining ordered positive duration `+0x46C`. The multiply at
`0x00618197` and the stores through
`0x006181C0` publish the row-vector product
`V * projection` to CameraActor `+0x210`.

With camera `+0x448` bit 0 set, the alternate path at
`0x00619659..0x00619702` copies its endpoints, clears three
adjustment fields, and calls the builder. It uses the projection
already stored in `+0x290`. The normal and alternate paths
enter through callback `0x004E8B50`. Its tail jump at
`0x004E8B7D` requires the nonnull CameraActor cached at container
`+0x64`.

The ordinary path samples the target before any mode write within
the same update. Keys above 10 bypass the mode write at
`0x0061990E` and still reach interpolation and view construction. Live lens values, projection age on the
alternate path, and the order relative to the
[body box read](../net/target-cycle-and-pick.md#screen-box) remain open.

## Blend

STATIC. A context change stores `30.0` to `+0x43C` and zero to `+0x1D4`
(`0x0061876B`, `0x006188D3`, `0x00618A7C`, `0x0061BD06`). Each call of the
interpolator `0x0060E4C0` subtracts `dt` from `+0x43C`, floors it at zero and
replaces each working endpoint with `target + (working - target) * w`, where
`w = (+0x43C) / 30.0`. The remaining distance is multiplied by a factor that
falls linearly from 1 to 0 while the timer runs, so the approach is faster than
a straight line. At zero the working endpoints equal the targets. The timer runs
for `30 / dt` updates. INFERRED. With `dt = elapsed * 30 / 300000` the timer
ends after 300000 elapsed units. The unit is unresolved, and the
[screen environment page](../resource/screen-env-glare-latitude.md) leaves the
same unit open.

Client consequence. After every key change, replace the eye and
look-at each frame with `target + (current - target) * w` and let `w` fall
linearly from 1 to 0 over the timer. INFERRED. The timer lasts
[nominally one second](gameplay-camera-follow-and-lock.md#time-unit).

## Collision and look-at

The key 2 endpoint producer's guarded query steps, the 0.5 threshold at
`0x00FF12D0` and the -0.2 offset at `0x00FF12E8` are on the
[endpoint page](camera-endpoint-calculation.md). This page adds no collision
constant. The query helpers call the geometry producer `0x00AF94D0`, so the pull
distance depends on runtime geometry. The look-at is the object vector from
`0x00664100`, built from the actor's `+0x88`, `+0x94` and `+0x9C` methods.

Client consequence. Take the clearance from
[collision margin](gameplay-camera-follow-and-lock.md#collision-margin) and the look-at height
from [look-at vectors](gameplay-camera-follow-and-lock.md#look-at-vectors).

## Script natives and packets

No opcode in the tracked catalogs carries a camera name. The client script
natives `_lockCameraControl`, `_unlockCameraControl`, `_isCameraControlEnabled`
and `_forceCameraTPSMode` (`PlayerBaseClass`) and `_aimCameraTutorial`,
`_cancelAimCameraTutorial`, `_waitForCameraTutorial`, `_aimCameraChocobo` and
`_cancelAimCameraChocobo` are listed in
`xivl-client-scripts:lua/napi_index.json`. Their C++ stubs start at
`0x00732E20`, `0x00732F70`, `0x007330C0`, `0x00735970`, `0x0073B7F0`,
`0x0073B940`, `0x0073A830`, `0x0073BD30` and `0x0073BE80`. The
[aim and cancel pair](camera-held-keys-and-lock-aim.md#_aimcameratutorial)
reaches the camera through the lock record. The
[scripted control page](camera-scripted-control.md) records what
[`_forceCameraTPSMode`](camera-scripted-control.md#force-third-person) and the
[Chocobo pair](camera-scripted-control.md#chocobo-aim) do to the camera. The
server can already gate the camera commands through the user-control groups of
the s2c 0x0193 page cited above.

## Open questions

The manifest lists these as `unresolved`.

- The unit of the update's elapsed integer.
- Which actor state each value behind the
  [look-at vectors](gameplay-camera-follow-and-lock.md#look-at-vectors) names.
- The lock-key drag methods.
- The user-level meaning of `0x007A3A60`.
- The argument values of `MoveCamera` for a pad axis, and the unit behind the
  key 0 rates.
- Indirect writers of the
  [follow predicate](gameplay-camera-follow-and-lock.md#follow-predicate).
- Command 0x2E, which the lens arm
  sends with two floats for keys 0 and 2 (`0x00619A22`), carries the
  [level eye distance and eye height](gameplay-camera-follow-and-lock.md#command-0x2e)
  to the camera element (receiving element INFERRED).

## Reproduction

Hash the executable and map each VA through the section table. Decode the
ranges named in the manifest's `staticChecks` and compare the bytes. The
verifier does this with `python3 tools/verify_camera_input_chain.py --exe
<path>`. The tests in `tools/test_promoted_static_checks.py` build a synthetic
image from the rows, flip one byte per row and shift the addresses to show each
row is enforced, and exercise the numeric model for the wheel, drag, lens,
blend and key rules. The model encodes the disassembly reading and is checked
only against the constant rows. It is not executed against the binary, so a
comparison direction or a branch order in it is not verified by the byte rows.
