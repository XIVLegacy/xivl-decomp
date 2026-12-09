# Character creation camera input

Which input turns and zooms the previewed character in character creation. The
creation camera is context key 9. Its look-at modes, view states and update
are on [character creation camera elements](character-creation-camera-elements.md)
and [character select status block](character-select-status-block.md#creation-camera-context).
The update reads only camera move words, so this page follows those words from
the bound keys, and records where pointer input stops.

## Identity and method

Executable: retail FINAL FANTASY XIV 1.23b `ffxivgame.exe`, build
`2012.09.19.0001`, 15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, PE32
image base `0x00400000`. Addresses are VAs. The instructions were read with
Capstone `5.0.7` over the file-backed sections and with the `ghidra` CLI.
Caller claims cover direct `E8` and `E9` calls and absolute dword references.
Calls through registers and tables are outside them. STATIC means read from
instructions or data. MEASURED means read from installed files. INFERRED
needs the stated assumption.

## Selection of camera key 9

STATIC. The BootupManager B keeps the camera element at `B+0x64`, taken from
container `+0x4C4` (`0x006B3881..0x006B388D`, getter `0x004D7320`). Container
`+0x4C4` holds element type 2: the creator table stores `0x005330C0` for type
2 (`0x0053B2FA`), which calls the CameraElement constructor `0x00566380`, and
the factory `0x00537620` stores type 2 at that slot.

STATIC. The arm of [command 34](character-creation-camera-elements.md#view-state-senders)
for payload value 0 (`0x006B150E..0x006B1525`) sends camera command 8 with the
value that `0x004D6750` returns (`0x0055F1B0`) and then camera command 16 with
key 9 (`0x0055F270`). The value 1 sends key 8 (`0x0055F250`). `0x0055F270` has
the one call at `0x006B1525`. The two senders that take the key as an
argument, `0x0055C3E0` and `0x0055F1D0`, have no direct call and no stored
pointer.

STATIC. The AppearancePhase arm of the phase factory
(`0x006AFB73..0x006AFC32`) queues command 34 with the value 0 through
`0x006AE530` at `0x006AFBA9`, before it constructs the phase (`0x00869260`).
The other direct posts of command 34 with an immediate command number carry
the values 1, 2 and 5, and the helper `0x006B5230` has two callers that pass
5. The TribePhase arm posts only 5 (`0x006AFACE`).

So the Appearance step selects key 9, and no traced post selects it on the
Race, Tribe or Template steps.

## Leaving the step

STATIC. The constructor stores the table `0x0104C560` at AppearancePhase
`+0x1B8` (`0x008692A6`), whose cell `0x0104C564` holds `0x00867AA0`, the
secondary interface of
[the pointer route page](../input/sqwt-creation-menu-pointer.md#standard-creation-phase-destinations).
The method returns while the byte `+0x28D` is zero. Otherwise it clears the
byte, runs arms for the values -1, -2 and -3 of the dword `+0x120`, and from
every arm and from any other value queues command 34 with the value 1
(`0x00867C95`) and then with the value 5 (`0x00867CB3`) through `0x006AE530`.
The value 1 sends camera command 16 with key 8 (`0x0055F250`).

INFERRED. A step out of Appearance, forward or back, leaves key 9. This needs
every way out of the step to set `+0x28D` and reach this method, which was not
traced. What key 9 holds on a second visit was not traced.

## Words the key 9 update reads

STATIC. The update `0x007F27B0` reads these camera fields and no other input
field: the signed words `+0x1BC`, `+0x1BE` and `+0x1C2` and bit 3 of the byte
`+0x1C6` (`0x007F27FB..0x007F285A`). With `dt` its float argument:

| Quantity | Gain per update | Condition |
| --- | --- | --- |
| Yaw `+0x08`, degrees | `x / 100 * dt * 3.5`, `x` from `+0x1BC`, negated by bit 3 of `+0x1C6` | Yaw mode `+0x54` is 1 (`0x007F294C..0x007F2962`) |
| Distance goal `+0x14` | `y / 100 * 0.1 * dt`, `y` from `+0x1BE` | Either yaw mode (`0x007F2892..0x007F289D`) |
| Distance goal `+0x14` | `w / 2000 * dt`, `w` from `+0x1C2` | Bit 0 of the actor byte `+0x2B78` clear (`0x007F280D..0x007F2884`) |

The distance goal is then limited to 1.0 and 5.0. Nothing negates `y`. Each
[view state handler](character-select-status-block.md#creation-camera-context)
replaces the distance goal and clears the yaw mode, so a view change drops a
zoom and holds yaw input until the turn to the new goal ends.

## Command 1 and the words

STATIC. Camera command 1 copies 12 bytes to `+0x1BC` and `+0x1C4`. Its key
request is skipped for context keys of 8 and above (`0x0061A7E8`), so a
nonzero word leaves key 9 selected. The family toggle of command 17 has the
same test (`0x006187FA`).

STATIC. The CameraElement fills the four words at element `+0x94` to `+0x9A`
and its constructor clears them (`0x0056640E..0x00566423`).

| Writer | Words |
| --- | --- |
| Command handler `0x00566D10` | Words 0 and 1 from the `MoveCamera` pair. A nonzero float that `ZoomCamera` left replaces word 0 |
| Interface slot 28 `0x0055C600`, `PreviewPadChange` | Words 2 and 3 from the 16-bit values at `+0` and `+4` of the record at event `+0x44` |
| Element update `0x005627F1..0x00562810` | Clears words 0 and 1 when no `MoveCamera` arrived since the last update |

Each of the three then sends command 1. Which pad controls the record values
are was not traced.

## Turn sign

STATIC. Before it sends command 1, the command handler reads the game config
store and writes the four camera reverse keys into bits 0 to 3 of the byte that
command 1 copies to `+0x1C6` (`0x00566F74..0x0056702D`). Bit 3 comes from
`0x004B4E50`, which reads group 2 key 3, `cam_tp_horizontal`, through the
accessor `0x00443E40` and reduces it to 0 or 1. The accessor returns the record
value at `+0x60`. In `xivl-client-structs:docs/user-config-store-contract.md`,
"Group 2, Lua group 3" and "Override order", the key is registered with the
value 1, a character file overlays it only after a switch to a real character
id and a switch to no character restores the registered values.

So with the registered value the key 9 update negates `x`: J raises the yaw and
L lowers it.

INFERRED. The store holds the registered value during creation. This needs no
character file to have replaced it, which was not observed.

STATIC. The apply routine `0x0060CE50` returns
`x * row0 + y * row1 + z * row2 + w * row3`. With the rows of `0x0060D290`, the
offset `(0, 0, -d)` at the yaw `a` is `(-d sin a, 0, -d cos a)`. At the front
view of an actor with rotation 0, where `a` is 180 degrees, a raised yaw moves
the eye toward +x.

## Bound keys

MEASURED. In the installed `key_config` data resource `0x0103016A` (67221
bytes, SHA-256
`d9e380a32a0060c4db47ff22aa41ed21ed2672bc3e09cc14d75016d0f82a48b6`) the
`RaptureCommands.MoveCamera` text is `AxisR`, an empty pad shift, the defaults
I, K, J and L in the variables `MoveCameraUp1$`, `MoveCameraDown1$`,
`MoveCameraLeft1$` and `MoveCameraRight1$`, four empty second keys and an
empty last token. The `RaptureCommands.ZoomCamera` text is `AxisR`, `L1`, O
and P as the first up and down keys, NumPad9 and NumPad3 as the second ones,
and empty left, right and last tokens.

STATIC. The generator splits the text at commas into `0x54` byte strings and
writes tokens 0 to 5 as `PadAxis`, `PadShift`, `UpKey1`, `DownKey1`,
`LeftKey1` and `RightKey1` (`0x0054FC94..0x005503B0`, and from `0x0055059B`
for the longer form). The short form writes token 6 as `MouseButton`. The
parser `0x0054A960` stores `UpKey1` to `RightKey2` at markup `+0x180` to
`+0x19C`. The construction `0x00552199..0x0055221F` passes them in that order
and `0x0055A660` stores them at gesture `+0x20` to `+0x3C`. With the
[polling helper](../actor/camera-held-keys-and-lock-aim.md#held-key-pair) the
pair is `x = -100` for Left, `x = +100` for Right, `y = -100` for Up and
`y = +100` for Down.

So under key 9, J and L change the yaw with the [turn sign](#turn-sign), I
lowers the distance goal and K raises it. The `MoveCamera` text names no mouse
button.

STATIC. The `ZoomCamera` arm keeps its first value as the float that replaces
`MoveCamera` word 0 and, while a second stored float is zero, sends its second
value times 1/64 as camera command 23 (`0x00566E96..0x00566EEE`), which stores
the float at `+0x424`. The key 9 update does not read `+0x424`. O and P give a
first value of zero, so they neither turn nor zoom the creation camera.

## Delivery in bootup

STATIC. These joins were read between a held key and command 1.

- The container update calls the key configuration loader (`0x004DA95C`,
  `0x00553BE0`), which parses the three profiles once their sheets are ready.
  The loader tests no login state.
- The [axis update](../input/player-movement-command-origin.md#binding-record-and-command-arguments)
  runs a binding only while the global `0x013406F8` is zero and the profile
  byte matches. The keyboard helper returns early while the byte `0x01356F31`
  is nonzero (`0x0091B590`). Its setter `0x0091B580` is called at
  `0x0069C18C`, `0x0069CC92` and `0x0097A4EF`.
- A command without a target walks the
  [route entries](../input/player-movement-command-origin.md#conditional-command-recipients).
  The CameraElement constructor enrolls its own interface
  (`0x005665C9..0x005665CB`, `0x0091DFB0`).
- Apart from the descriptor's initializer and destructor, the one compare of
  the `MoveCamera` descriptor `0x01339358` is in the CameraElement handler
  (`0x00566D43`).
- The handler takes no command whose event is already handled, or while the
  CutManagerElement at container `+0x4C8` has a nonzero `+0x98`
  (`0x00566D14..0x00566D3D`).
- `0x004D7980` forwards the 12 bytes as a
  [scene packet](../net/ferry-scene-notice-producer.md#native-result-producers-and-local-transport),
  and the dispatch calls actor virtual `+0x274`, slot 157, the camera command
  receiver. The lookup from the camera element id to the CameraActor that
  receives it was not traced, so this join is [open](#open).

The values of those gates during creation were not observed.

## Update clock

STATIC. The registration at `0x004EAA9D..0x004EAABD` binds callback
`0x004E8B50` through adapter `0x00A68EF0` under the name
`UPDATE_CAMERA_RAPTURE` in group `u32(0x01093628) + 3`, which is 411. That is
inside the 100 to 499
[framework callback walk](action-queue-scheduler-handoff.md#framework-callback-entry).
The callback keeps the walk's count pointer on the stack for its tail jump to
the camera update `0x006195D0`.

INFERRED. The count is the
[measured scene count](vfx-effect-runtime.md#measured-scene-count-at-the-vfx-root)
at 300000 a second, so `dt` runs at 30 a second. This needs the scheduler's
cap, fixed count, addend and scale branches and the earlier callbacks to leave
the count alone. Under it a held J or L turns 105 degrees a second and a held
I or K moves the distance goal 3.0 a second.

## Pointer, wheel and form controls

STATIC. The [CameraElement pointer handlers](../actor/camera-input-chain.md#pointer-path)
send camera commands `0x28`, `0x29` and `0x2A`. The two queue pushes request a
family key only below key 8 (`0x00618BF9`, `0x00618C59`), the handler of
`0x29` acts only under keys 2 and 6 (`0x00618D33..0x00618E76`), and key 9 runs
the single update arm, which reads neither queue. A drag or a wheel notch
therefore does not turn or zoom the creation camera.

MEASURED. The 151 `.form`, `.tpl`, `.skin` and `.style` files under
`client/sqwt/system/bootup` without `.sd.` in the name, decoded under their
file names, are XML. None names a camera command, a rotation or a zoom, and
none declares a `Slider` or a `RepeatButton`. The local input bindings of the
creation forms are cancel and focus bindings.

STATIC. The calls of the [facing setter](character-select-status-block.md#facing-setter-0x00587c10)
`0x00587C10` in BootupManager code (`0x006AA9F6`, `0x006AE0A1`, `0x006AFF01`)
pass 0.0. No input handler that turns the previewed actor was found.

## Open

- The lookup from the camera element id to the CameraActor.
- Which pad controls fill words 2 and 3, and the pair a pad axis produces.
- Whether every way out of Appearance reaches its close method, and what key 9
  holds on a second visit.
- The gate values and the count branches during a retail creation session.
- Which way on screen a retail creation session turns for each key.
- What the camera reset keys do under key 9.

## Reproduction

```text
ghidra disasm 0x006AFB73 -n 45
ghidra disasm 0x006B1505 -n 12
ghidra x-ref to 0x0055F270
ghidra disasm 0x00867AA0 -n 150
ghidra disasm 0x007F27FB -n 40
ghidra disasm 0x00566F74 -n 55
ghidra disasm 0x004B4E50 -n 8
ghidra disasm 0x00443E40 -n 10
ghidra disasm 0x0060CE50 -n 28
ghidra disasm 0x007F294C -n 8
ghidra disasm 0x0061A7B5 -n 20
ghidra disasm 0x00566D10 -n 200
ghidra disasm 0x0055C600 -n 20
ghidra disasm 0x0054A960 -n 400
ghidra disasm 0x00552199 -n 40
ghidra disasm 0x0055A660 -n 50
ghidra disasm 0x00618CB0 -n 40
ghidra disasm 0x004EAA9D -n 12
ghidra disasm 0x004E8B50 -n 16
```

Read the dwords `0x0104C560` and `0x0104C564`. Search the code section for the
dword `0x01339358` and for direct calls to `0x006AE530`, `0x006B5230` and
`0x00587C10`. Read the strings
`0x00FA1B24..0x00FA1BA8` and `0x00FA1FDC..0x00FA2028` and the dword
`0x01093628`. The `key_config` strings of the data resource are XOR `0x73`.
