# Fade record and the PlaneFade filter

The client path from the fade record to the
`Application::Scene::Actor::System::GameManagerActor::PostEffectController::PlaneFade`
filter, and the engine fade object that draws the plane. The plane covers the
3D world and every window attached to an actor. It is drawn before the desktop
window tree. The Lua fade natives and the record's sender arguments are in
`xivl-client-structs:docs/fade-actor-group-native-contract.md`.

## Evidence identity

- Binary: retail 1.23b `ffxivgame.exe`, size `15996808`, SHA-256
  `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image
  base `0x00400000`. Addresses are VAs.
- Tools: ghidra-cli 0.2.2 with Ghidra 12.1.4. Decompiler output was a lead.
  RTTI names are those of
  [`config/ffxivgame.rtti.json`](../../config/ffxivgame.rtti.json).
- Tiers: STATIC is read from instructions or data. INFERRED needs the stated
  assumption. UNKNOWN is not established.

## Sender and receiver

STATIC. The `Application::Main::Element::System::GameManagerElement`
constructor `0x005600C0` initializes element `+0x23C` and `+0x244` and sends
the scene packet `0x0D` under its element identity with the 4 byte actor type
`0x0E` (`0x00560115..0x00560163`). The sender `0x005606B0` posts record 0
with 0x14 bytes, four floats and a signed frame count, through `0x004D7980`
and then writes its receiver's `+0x23C` and `+0x244`. That its receiver is the
GameManagerElement is INFERRED from those two fields. `0x004D7980` adds `0x15`
to the record number, so the packet command is `0x15` and the record number at
the actor is 0
([record path](../actor/chara-look-at-consumers.md#record-path)).

STATIC. The scene actor factory table entry for type `0x0E` is `0x0079F8E0`,
which runs the `Application::Scene::Actor::System::GameManagerActor`
constructor `0x00614AE0`. The factory at container `+0x54` stores that actor
at its `+0x18`, container `+0x6C`. The actor's vtable `0x00FB8134` holds the
record handler `0x00613B10` at offset `0x274`.

STATIC. The actor constructor builds the `PostEffectController` at actor
`+0x160` (`0x00614B76..0x00614B7C`). The controller constructor `0x00621090`
builds the PlaneFade filter at controller `+0x04`
(`0x006210C6..0x006210CF`).

## Record 0

STATIC. The record 0 case (`0x00613B45..0x00613BA0`) copies the four floats,
turns the frame count `n` into `n * 300000 / 30` with signed integer
division, and calls `0x0060FA50` on actor `+0x164`, the PlaneFade filter. That
routine stores the four floats at filter `+0x08`, the converted duration at
`+0x18`, and sets the filter flag dword at `+0x04` to
`(flags & ~1) | 2`.

INFERRED, from the receiver identity above. The record that the fade natives
post therefore drives this filter.

## Controller update

STATIC. `0x006125E0` is the controller update. When filter flag bit `0x02` is
set, it calls `0x00A59F30` on the object at the global `0x01365560` with the
four floats and the duration, and clears the bit
(`0x006125EB..0x00612619`). While flag bit `0x01` is clear it asks the same
global object through `0x00A59920`, which returns its byte `+0x39`. A nonzero
answer sends message `0x19` with the 4 byte value 1 through `0x007CE7B0` and
sets bit `0x01` (`0x0061261D..0x0061264B`).

STATIC. `0x006140C0` calls the update at `0x006141C8` for the actor at
container `+0x6C`, after two tests of other objects. The ordinary camera update
reaches `0x006140C0` at `0x00619B3A` when camera byte `+0x480` is nonzero.
Rel32 calls or jumps to `0x006140C0` also stand at `0x00614DC6`,
`0x006158F3`, `0x00616301`, `0x0061731D` and `0x006177FD`.

## Fade object

STATIC. The object at `0x01365560` is G4 of the
[frame task phase table](../script/frame-task-phase-table.md#record-owners).
Its constructor `0x00A59FB0` stores it there (`0x00A5A082`) and links two task
records, `DRAW_PLANE_FADE` at priority 72 with target `0x00A59B90` and
`UPDATE_FADE` at priority 464 with target `0x00A59A40`. No RTTI names its class.

| Offset | Field |
| ---: | --- |
| `+0x00` | Current colour, four floats |
| `+0x10` | Start colour, four floats |
| `+0x20` | Target colour, four floats |
| `+0x30` | Duration in seconds, float |
| `+0x34` | Elapsed seconds, float |
| `+0x38` | Byte, the ramp has finished |
| `+0x39` | Byte, the draw task has run since the ramp finished |
| `+0x3A` | Byte, enable. The setter does nothing while it is 0 |
| `+0x3B` | Byte, a fade is active |

STATIC. The initializer `0x00A59D90`, called directly after the constructor at
`0x00A47ECD`, zeroes the colours and times and sets the enable byte to 1
(`0x00A59E2B`). No other writer of that byte was searched for.

### Ramp

STATIC. Both entries, `0x00A59F30` for the filter and `0x00A59F70` with
duration 0 for the
[cut fade clip](cut-plugins-script-clips.md#fadescreenclip), reach the setter
`0x00A59960`.

- The duration is ticks / 300000.0 seconds (`0x00F67020`). A frame count `n` in
  record 0 therefore lasts `n / 30` seconds.
- A new fade starts from the current colour. When the current fourth float is
  0.0, it starts from the first three floats of the target with a fourth float
  of 0.0 (`0x00A599A9..0x00A599D1`).
- A duration of 0 or less sets the current colour to the target at once
  (`0x00A599EC..0x00A59A15`).
- The update `0x00A59A40` adds the frame time to the elapsed time and
  interpolates each of the four floats linearly
  (`0x00A59AD2..0x00A59B7C`).

STATIC. Completion takes two steps. The update sets `+0x38` when the ramp
reaches 1.0 or the duration is 0 (`0x00A59ACB`). The next run of the draw task
then sets `+0x39` (`0x00A59C5A..0x00A59C5F`), the byte that the controller
reads. This step also runs when the quad is skipped. Draw tasks run before
update tasks in a frame, so completion is not reported in the frame whose
update ends the ramp.

### Drawing

STATIC. The draw task `0x00A59B90` draws one quad through `0x00425CD0`
(`0x00A59C52`) in the current colour. The quad starts at (0, 0) and has the
full current target width and height, `0x01328FA0` and `0x01328FA4`. The fourth
float is the alpha.

| Fourth float | Effect |
| --- | --- |
| 0.0 | No quad (`0x00A59BA7`) |
| Below 1.0 | Blending on. Colour factors source alpha and inverse source alpha, alpha factors one and zero (`0x00A59BBA..0x00A59BF3`, factor table `0x00F596E0`) |
| 1.0 or more | Blending off (`0x00A59BFD`) |

The task calls no blend operation setter (`0x0041D010`). That the operation in
force is add is INFERRED.

INFERRED. The first three floats are red, green and blue in that order.

## Draw position

STATIC. The [frame order](../script/frame-task-phase-table.md#frame-order) walks
draw priorities in ascending order. The rows that place the plane are:

| Priority | Draw |
| ---: | --- |
| 32 | Models |
| 36 | Scene actors, and in WindowActor slot 136 the windows attached to them |
| 42 | [Post effects](post-effect-chain.md#frame-phase-and-order) |
| 64 | Composite and cross fade |
| 72 | Plane fade |
| 73 | Movie, then the desktop window tree in WindowActor slot 139 |

The plane therefore covers every window that slot 136 draws and does not dim
the desktop tree. The
[WindowActor frame methods](sqwt-draw-commands.md#order-of-children-and-windows)
own the slot split.

INFERRED for the place of each window, which assumes the window actor or
desktop attachment that its own page leaves conditional:

| Surface | Against the plane |
| --- | --- |
| [Name plates, target cursors, damage plates and the level-up, EXP, link and countdown popups](../script/popup-entry-gate.md#attach-helper-0x0054af00) | Below |
| Ordinary windows, chat, talk text and captions | Above |
| [NowLoading form](nowloading-indicator-animation.md#separate-native-opacity-timer), draw order 1.0 | Above |
| Software mouse cursor, draw order 200.0 | Above, and above NowLoading |

STATIC for the software cursor facts. `0x0090F125..0x0090F134` sets its draw
order from the global `0x012DFA68`. The file value is 2.0, but the
`RaptureElementContainer` constructor `0x004DBF40` replaces it with 200.0
(`0x00FA1250`) through `0x0090ED30` (`0x004DC36B..0x004DC374`). That setter also
updates a cursor that already exists, and this is its only direct call.

STATIC. Slot 10 of `Sqwt::DesktopWindow` and of `RaptureElementContainer`,
`0x00919F10`, stores the `MouseElement` at desktop `+0x454` and adds it as a
child (`0x00919F90`). In hardware
[cursor mode](../input/screenshot-capture-route.md#the-mouse-cursor) the client
calls `SetCursor`, outside the frame.

The filter setter `0x00612400` (one caller, `0x00819124`) and the cut fade clip
end in this one object (STATIC), as does the sender `0x005606B0` under the
receiver identity above (INFERRED). All of them share this position.

## Unresolved

- The live attachment of the NowLoading form and of the software cursor to the
  desktop tree that slot 139 draws was not observed. The live link of each
  attached window to its own WindowActor was not observed either.
- Whether the target is written with sRGB conversion during the plane draw was
  not traced, so the exact brightness inside a ramp is UNKNOWN.
- Whether the post effects change the attached windows drawn before them was
  not examined.
- The route of message `0x19` back to the element was not traced. The fade
  contract above records that `0x0055DA80` clears the sender's `+0x244` byte
  on the argument `0x19`. That the update's message is that argument is
  INFERRED.

## Reproduction

Hash the executable. Read the constructor sends at `0x00560115`, the factory
entry stores in `0x007A0450` and the type switch of `0x007A02D0`, the actor
vtable cell `0x00FB83A8`, and the ranges named above.
