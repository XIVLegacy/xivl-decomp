# Auto-run flag and latch

Actor command `0x20` toggles a movement helper flag that keeps a character
moving with no held direction. A latch byte on the actor decides when a
held direction ends that state. The flag is the predicate `ctl` of the
[locomotion selection](locomotion-selection.md#selector-0x00661270) page and the
follow predicate of the [camera input chain](camera-input-chain.md#follow-tick).

`C` is the `CharaActor` and `H` is its movement helper at `C+0xBF0`.

## Evidence identity and method

The executable is FINAL FANTASY XIV 1.23b `ffxivgame.exe`, build
`2012.09.19.0001`, PE32 x86, 15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Addresses are VAs at image base `0x00400000`. Ghidra CLI disassembly
supplied the command arms and the helper routines. The Ghidra project
holds no instructions at the update arm `0x0066534F`, so Capstone 5.0.7 in
x86-32 mode decoded `0x0066534F..0x006656F8` from the file-backed bytes.
Reads of the file-backed PE sections supplied the two jump tables and the
constants. No target process ran.

## Command names

The image holds these command name literals:

| Literal | Addresses |
| --- | --- |
| `RaptureCommands.MoveCharacterAutoRun` | `0x00FA2098`, `0x00FA7EBC` |
| `RaptureCommands.ChangeMoveCharacterMode` | `0x00FA7E78` |
| `RaptureCommands.ChangeCameraMode` | `0x00FA2204`, `0x00FA7EE4` |

The default key rows of those commands are recorded in
[Speed toggle, auto-run and camera mode rows](https://github.com/XIVLegacy/xivl-client-data/blob/ed860d7658e72c259ac3e3238cfcf29a16623926/docs/movement-binding-rows.md#speed-toggle-auto-run-and-camera-mode-rows).
The tracked
[auto-run finding](https://github.com/XIVLegacy/xivl-client-structs/blob/79b7404cf5852f7c35fd26ae2b34762089357f7a/docs/client-architecture.md#L701-L728)
records that `MoveCharacterAutoRun` reaches the input listener `0x00589490`,
which raises scene operation `0x20` toward the dispatcher below. STATIC.
The same listener's `ChangeMoveCharacterMode` arm raises command `0x21`, under
the tests in
[Walk toggle command](../input/movement-and-target-input.md#walk-toggle-command).

## Typed auto-run ingress

OBSERVED. The installed LogWidget and Desktop connector give the source
order of a normal Enter submission. The source files below are beneath
`client/script/n1635q`. Unwrap the LPB payload and use unluac
2025-12-23 in disassembly mode. Offsets are in the decoded payload.

| Carrier | Bytes | SHA-256 | Prototype, code offset and word count |
| --- | ---: | --- | --- |
| `yv3n1635q.le.lpb` | 19090 | `d99be24e3e64e9d105b25b722d119ee349c5f9244ddddf4e2e1f048c32355ad7` | `main/f2`, 4014, 126. `main/f32`, 13004, 29 |
| `65rzqvun1635q_7vww57qvs.le.lpb` | 213487 | `0f8ca1585bb97c40d36cbf120dd3f6fa6351927c4530e3fad76a71582af95425` | `main/f123`, 77666, 8. `main/f463`, 172394, 2147 |

The LogWidget Enter arm calls `processInputWordAnalyze` at `main/f2`
PCs 6 to 9 before `setDeactiveBatch` at PCs 27 to 28. Desktop
`main/f123` PCs 0 to 3 call `executeTextCommand(text,false)`
directly. Its key-226 branch at `main/f463` PCs 911 to 916 requests
`sendDesktopCommand` with the auto-run command name. The later
`setDeactiveBatch` cancels focus at `main/f32` PCs 26 to 27. The
[shared request wrapper](https://github.com/XIVLegacy/xivl-client-scripts/blob/c70f7cd44d11b700ccc3c0ee080bf9341bc0f45c/docs/default-camera-continuation.md#senddesktopcommand-request-boundary)
supplies the receiver, explicit nil, an empty target and the command.

STATIC. The
[registered native](https://github.com/XIVLegacy/xivl-client-structs/blob/5702b61da789bc112c2b04208d6fb80705a8e5af/docs/boot-native-call-contract.md#storyboard-commands)
reaches `0x006EBF30`. Original PE reads and LLVM objdump confirm the
omitted-operand tag 6 is tested at `0x006EC010`. The admitted branch
constructs `WithNone` at `0x006EC01D -> 0x007175F0` and calls
`0x006EBE80` at `0x006EC04C`. The leading nil uses the tag-6 arm at
`0x006EBEB4`, through `0x0075BAD0 -> 0x00535670 -> 0x005355C0`.
The WithNone table cell `0x00FD57AC` selects `0x00717650`. Its
processor handoff reaches `0x00543700`, builds the kind-0 record, and
calls `0x00538AF0`.

For the empty target, `0x00538B50..0x00538B60` calls command slot 2
with a null target. The [conditional recipient route](../input/player-movement-command-origin.md#conditional-command-recipients)
then uses current keyboard focus and its matched route snapshot. The
CharaElement listener compares the auto-run command address
`0x013393F8` at `0x00589662`, checks the selected actor through
`0x005852C0` at `0x0058966E`, and sends operation `0x20` at
`0x00589679..0x0058967D` when admitted.

### Typed delivery

The submit call reaches command slot 2 with a null target while the chat
editor still holds focus. The rows below follow the command from there to the
CharaElement listener. The tools for these rows are llvm-objdump 23, `zword`,
direct PE byte scans and decoded forms.

| Observation | Locator | Tier |
| --- | --- | --- |
| Only one code compare uses the auto-run object `0x013393F8`. A byte scan finds it at `0x00589663` (CharaElement), `0x00F0D615` (initializer) and `0x00F2FC21` (destructor) only | PE byte scan | STATIC |
| The CharaElement listener skips its command arms when the handled byte (through event `+0x10`, which points at `+0x19`) is already set. It still calls the base handler | `0x00589497..0x005894A0`, `0x00589687..0x0058968A` | STATIC |
| Base Executed handler calls the element's attached delegate, then sets the handled byte `+0x19` when the command is in the consumed list. Its own body does not write stop byte `+0x17`. The script form handler sets neither for a script delivery ([who handles Cancel](../input/escape-key-routing.md#who-handles-cancel)) | `0x0091D8F0..0x0091D92B`, `0x0091D870` | STATIC |
| Slot 65 overrides of `TextBox` (`0x0095A980`), `TextBoxBase` (`0x0092D1F0`), `RaptureTextBox` (`0x0066A3C0`) and `Window` (`0x00926320`) write no `+0x17`. Their handled writes sit in command-specific arms, and none can name the auto-run object (byte scan above). Which of these classes the chat editor is was not traced | llvm-objdump, RTTI | STATIC |
| `widget/LogWidget.form` and `.sd.form` consumed lists: `RaptureCommands.Chat`, `UILuaCommands.PressEnter`, `ShortCutAction`, `OpenUserMacro`, `ShortCutActionCtrl`, `ShortCutActionAlt`. The common script list does not add the auto-run command ([who handles Cancel](../input/escape-key-routing.md#who-handles-cancel)) | decoded forms | MEASURED |
| Across all decoded sqwt files only two name `RaptureCommands.MoveCharacterAutoRun`, both in a Window `ConsumedCommand`: `widget/EmoteListWidget.sd.form` and `widget/WItemListWidget.sd.form` | decoded forms | MEASURED |
| Direct calls to the route enroller `0x0091DFB0`: the selection helper `0x004D7660` at `0x004D76CF` (the selected CharaElement, see [enrollment and global selection](../input/chara-selection-producers.md#enrollment-and-global-selection)), and the constructors of MainElement (`0x0056503C`), CutManagerElement (`0x0056530A`), CameraElement (`0x005665CB`) and TargetElement (`0x00566A37`). MainElement and CutManagerElement use the base slot 65 `0x0091D8F0`. CameraElement `0x00566D10` and TargetElement `0x00565E10` do not compare the auto-run object | direct-call scan, RTTI | STATIC (direct calls only) |
| Unfocused windows contribute an empty chain. The focused pair is walked first | [null target route](../input/escape-key-routing.md#null-target-route) | STATIC |

#### Interpretation (INFERRED)

- With the chat editor focused, the only window chain walked is the LogWidget
  chain. No traced part of it consumes the command. No traced recipient sets the
  stop byte. So the command reaches the CharaElement pair with the handled byte
  clear. The `PreviewExecuted` stage that precedes `Executed` was not traced for
  this command.
- The emote list and item list low-resolution forms consume the command when one
  of them holds focus. They then block the `R` key too. This is not on the typed
  route.
- CharaElement admission in a live route vector was not observed. The inference
  that it is a recipient rests on its enrollment, its interface bit 1
  ([interface bit 1](../input/escape-key-routing.md#interface-bit-1)) and the `R` key using
  the same null-target route.

#### The actor gate still applies

The listener raises actor command `0x20` when the element is the selected one
(`0x005852C0`, `0x00589669..0x0058967D`). It reads no `RaptureUserControl`
counter. The `0x20` arm (`0x00662D94..0x00662E04`, see [command arms](#command-arms)) stops an
active auto-run. It starts one only when the applied movement level
(`0x007A4860`) is not 0, and not in the camera-mode case that [command arms](#command-arms)
records.

INFERRED: `/automove` typed while standing still does nothing. It stops a
running auto-run. It starts auto-run only if the character is moving at the
moment of submit. Whether a held movement key still moves the character while
the chat editor has focus is UNKNOWN.

## Flag routines

| Routine | Operation |
| --- | --- |
| `0x007A4610` | Returns bit 3 of the dword at `H+0x04`. |
| `0x007B04A0` | With a nonzero byte argument it sets bit 3 of `H+0x04` and returns. With zero it clears the bit, and when the object at `H+0x2D4` is nonnull and its slot 1 writes a nonzero answer byte it stores 0 at `H+0x1A0`, the requested level (`0x007B04BC..0x007B04DE`). It then calls `0x007AFD90`. |
| `0x007A4860` | Returns the dword at `H+0xE0`, the applied level. |
| `0x0061F990` | Returns 1 when the camera dword at `+0x434` is 1, 3, 5 or 7, else 0. |

## Command arms

STATIC. The actor command dispatcher `0x00662D30` indexes the byte table
`0x00663C08` with the command and jumps through the table `0x00663AE8`.

| Command | Arm | Operation |
| ---: | --- | --- |
| `0x1E` | `0x00662D78` | Stores the argument dword at `C+0x11B8`, the four signed input bytes. |
| `0x20` | `0x00662D94` | The auto-run toggle below. |
| `0x21` | `0x00662E45` | Flips the byte `C+0x168`. |
| `0x22` | `0x00662E1D` | Stores 1 at the latch byte `C+0x169` and calls `0x007B04A0` with 0 (`0x00662E1D..0x00662E2C`). |

The `0x20` arm calls `0x007A4610`.

- Flag set, `0x00662DA7..0x00662DB0`: store 1 at `C+0x169` and call
  `0x007B04A0` with 0.
- Flag clear, `0x00662DC9..0x00662E04`: return with no change when
  `0x007A4860` returns 0. Otherwise read the camera `K` at `+0x64` of the
  object at `C+0x118`. When `K` is nonnull, `0x0061F990` returns nonzero
  for it and the signed byte `C+0x11B9` is above 0, return with no change.
  Otherwise store 0 at `C+0x169` and call `0x007B04A0` with 1.

So the command starts auto-run only while the applied level is not 0, that
is while the character is already moving, and it clears the latch when it
does.

## Per-frame update

STATIC. The update `0x00665220` takes one float argument `dt`. At
`0x00665247..0x00665286`, with the flag clear and all four bytes
`C+0x11B8..0x11BB` zero, it calls `0x00661270` with 0.0 and `dt` and goes
to the common tail. Otherwise it reads the camera `K` as above and returns
when it is null. It divides each signed byte by the binary64 100.0 at
`0x00F55AD0` into the floats `a`, `b`, `c` and `d`, in address order
(`0x006652CF..0x00665335`). A camera mode `u32(K+0x434)` above 10 goes to
the tail. The byte table `0x00665AC8` and the arm table `0x00665ABC` send
modes 0, 2, 8, 9 and 10 to `0x0066534F`, modes 1 and 3 to `0x006656F8` and
modes 4 to 7 to `0x006658A5`.

The arm `0x0066534F` calls `0x007A4610`. With the flag clear it takes the
[camera-relative displacement branch](character-movement-displacement.md#signed-bytes-and-camera-transform)
at `0x006655DC`. With the flag set:

| Locator | Operation |
| --- | --- |
| `0x0066535E..0x006653DE` | Build the vector `(0, 0, 1, 0)`, read the f32 at `+4` of the result of the actor's virtual `+0x94`, and pass both through `0x0042FDC0`, `0x0061CF20` and `0x0053B750`. Keep the result as `F`. |
| `0x006653E7..0x00665461` | `L = double(c) + double(a)`. Build `q = (f32(-0.0 - L), 0, f32(-0.0 - (double(d) + double(b))), 0)` with the binary64 negative zero at `0x00F63008`. |
| `0x00665467` | `n` is the result of `0x0042F740` on `q`, the length the displacement page records. |
| `0x0066547A..0x006654A6` | `x` is the result of `0x0042F650` on `q` and the vector `(1, 0, 0, 0)`. That routine sums the products of lanes 0, 1 and 2 (`0x0042F6BB..0x0042F6CC`), so `x` is `q.x`. |
| `0x006654AB..0x006654C8` | Call the selector `0x00661270` with `n` and `dt`. |
| `0x006654CD..0x0066553B` | Pass `q` and the camera f32 `K+0x420` through the same three helpers, then `s` is the result of `0x0042F650` on that vector and `F`. |
| `0x00665540..0x00665581` | Take the release path only when `n` is above the binary64 0.800000011920929 at `0x00FA55D0`, the absolute value of `x` is below the f32 0.699999988079071 at `0x00FB9310` and `s` is below the f32 -0.699999988079071 at `0x00FC1058`. Any failed test goes to the keep path. |
| `0x00665583..0x006655A0` | Release path. With the latch `C+0x169` zero, go to the tail with no change. Otherwise store 1 at the latch and call `0x007B04A0` with 0. |
| `0x006655A5..0x006655D7` | Keep path. Pass `f32(L / -20.0 * dt)` to the turn routine `0x007AA5B0`, with the binary64 -20.0 at `0x00FC1050`, then store 1 at the latch. |

The flag-set branch makes no call to the direction store `0x007AA690`. Its
calls are `0x007A4610`, the actor's virtual `+0x94`, `0x0042FDC0`,
`0x0061CF20`, `0x0053B750`, `0x0042F740`, `0x0042F650`, `0x00661270`,
`0x007AA5B0` and `0x007B04A0`. The tail at `0x00665A9B` calls
`0x007AFD90`.

The only gate of the turn routine `0x007AA5B0` is slot 1 of the object at
`H+0x2D4` (`0x007AA5C7..0x007AA5E8`). It then rotates `H+0xC0` and copies it to
`H+0x190`. It has no test of the
[status flag byte](status-movement-flags.md#flag-readers) `C+0xB7D`.

## Reading

INFERRED from the arms and the update.

- The flag keeps the helper's retained direction, since the flag-set
  branch stores none. The
  [direction-preserving branch](character-movement-displacement.md#retained-direction-and-state)
  of `0x007AFD90` then keeps the character moving.
- While the flag is set, the lateral input sum `L` turns the character
  through `0x007AA5B0` on every update that takes the keep path.
- The latch is 0 from the key press until the first update on the keep
  path, and 1 afterwards. The release test only ends auto-run once the
  latch is 1. So a direction held when the key is pressed does not end
  auto-run until it has left the release cone once.
- The release cone is an input longer than 0.8 whose lateral part is under
  0.7 and whose camera-rotated direction has a product under -0.7 with
  `F`. `F` is read as the actor forward, a unit Z turned by the actor
  heading.

The
[timing page](locomotion-timing-and-turn-rate.md#auto-run-turn-and-release)
records the turn rate and the arms `0x006656F8` and `0x006658A5` of the other
camera modes. UNKNOWN: the screen direction of a positive rotation and of the
release cone.

## Consumer implications

- Auto-run may start only from a moving state, keep the heading it had and
  clear on a second key press or on actor command `0x22`. The traced
  [senders of `0x22`](../input/movement-and-target-input.md#what-stops-auto-run-besides-input)
  are a player control lock and link loss.
- The release thresholds 0.8, 0.7 and -0.7 and the latch order are retail
  values. The turn rate of a held key and the direction of the release cone
  are CALIBRATION.
