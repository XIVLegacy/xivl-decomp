# World draw lists and scene commands

This page covers four parts of the retail 1.23b scene thread: container commands
`0x0E` to `0x14` and their senders, the second walk of the world draw lists,
the alternate programs of that walk, and the reference count of numbered UI
textures.

## Input and method

| Field | Value |
| --- | --- |
| Client | `ffxivgame.exe` 1.23b (2012.09.19.0001) |
| Size | 15996808 bytes |
| SHA-256 | `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9` |
| Image base | `0x00400000` |

Code was read with Capstone linear disassembly from the file bytes.
References come from ghidra-cli and from a second instruction index. Class
names come from the RTTI locator before each vtable. Shader programs were
decoded with `tools/d3d9_shader_decode.py`. All results are static. No client
session was run. Text is an observation unless a sentence is marked INFERRED
or UNKNOWN.

## Verdict

- Commands `0x0E` to `0x14` remove an actor, select the default camera subject,
  set or clear a hide bit, set a parent, write one float and set a scene key.
  Six have a sender. No sender was found for `0x13`.
- The second walk is a depth pass. The one task that was traced to it is
  `DRAW_MODEL`, which comes before the ordinary walk. That route needs a byte
  that is written again each frame.
- Its pixel programs reject low coverage and write depth instead of colour.
- The UI texture count is per image number. The texture is deleted in the same
  call that brings the count to zero.

## Scene commands 0x0E to 0x14

The handler `0x007C93C0` checks the command at `0x007C9609..0x007C9615` and
jumps through seven cells at `0x007C9720`. It first resolves the packet key to
an actor. An unknown key ends at `0x007C95CB` with no effect. The scene packet
constructor is `0x004EC080`.

| Command | Arm | Effect | Sender |
| ---: | --- | --- | --- |
| `0x0E` | `0x007C96FE` | Calls actor virtual `+0x260` with no argument | Element destructors, below |
| `0x0F` | `0x007C9661` | Replaces the actor at container `+0xD0` | `0x004D7660`, packet at `0x004D76E5` |
| `0x10` | `0x007C9696` | Calls `0x007CCCC0` with 1 | `0x004D7890`, at `0x004D78EE` |
| `0x11` | `0x007C96B4` | Calls `0x007CCCC0` with 0 | `0x004D7890`, at `0x004D7903` |
| `0x12` | `0x007C96D2` | Finds a parent by the first data dword and sets it through `0x007CE620` | `0x0054AFA0`, at `0x0054AFED` |
| `0x13` | `0x007C963E` | Writes the data float to actor `+0xE4` through `0x007CE000` | None found |
| `0x14` | `0x007C961C` | Sets the scene key through `0x007CCEC0` | `0x004D77B0`, at `0x004D7811` |

The [name plate page](../actor/nameplate-range-and-overlap.md) covers the plate
use of `0x12` to `0x14`. The [visibility page](../actor/actor-visibility.md)
covers the hide bits behind `0x10`, `0x11` and `0x14`.

### Command 0x0E

Actor virtual `+0x260` is `0x007CEF20` in the WindowActor table `0x00FF1CC4`.
The CharaActor body `0x00666500` is covered under
[release](../actor/client-actor-pools-and-release.md#release).

The RaptureElement destructor `0x004DB6A0` builds the packet at `0x004DB747`
with the key at element `+0x88`. It sends the packet at `0x004DB760`.

Eleven derived destructors build their own `0x0E` packet, pass it to the send
thunk `0x004D6780` and then call `0x004DB6A0`:

| Element class | Destructor | Packet built |
| --- | --- | --- |
| BootupElement | `0x0055EC70` | `0x0055ECDC` |
| CameraElement | `0x0055EE90` | `0x0055EEFC` |
| CommonResourceElement | `0x0055FA50` | `0x0055FABC` |
| GameManagerElement | `0x005605C0` | `0x0056062C` |
| ScreenshotManagerElement | `0x00561320` | `0x0056138C` |
| CutManagerElement | `0x00564480` | `0x005644ED` |
| TargetElement | `0x005661C0` | `0x0056627A` |
| MapLayoutElement | `0x0059E9D0` | `0x0059EAD5` |
| EffectDebugElement | `0x00687140` | `0x006871AC` |
| LightElement | `0x0068E560` | `0x0068E5CC` |
| DebugInfoElement | `0x0068E720` | `0x0068E78C` |

INFERRED. These classes queue the command twice. The second one has no effect
if the first has already removed the actor.

### Command 0x0F

The arm calls `0x007CE060` with 0 on the old actor when there is one, stores
the new actor at `0x007C9676`, and calls `0x007CE060` with 1 on it. That helper
writes the dword at actor `+0xD8`. The slot starts at 0 (`0x007C98D6`) and is
cleared at `0x007C977D`. The senders of `0x004D7660` are listed under
[default camera subject](attribute-resource-and-scene-binding.md#position-reporting-and-default-camera-subject).

### Commands 0x10 and 0x11

`0x004D7890` saves its argument byte at element `+0x90`. It is called at
`0x0058BAA2`, `0x0058BAB6`, `0x0075C3D5`, `0x0075CDFC` and `0x0075CE25`.
`0x0075CDFC` passes 0 and `0x0075CE25` passes 1.

### Command 0x13

None of the 29 referenced call sites of `0x004EC080` passes the constant `0x13`.
Two of them, `0x004D79DC` and `0x0054B128`, pass a record number plus `0x15`,
so a record number from 0 up cannot give `0x13`. None of the 11 sites of the
related constructor `0x004EC130` passes `0x13` either. UNKNOWN: a
sender that builds the packet another way.

### Command 0x14 and command 9

`0x004D77B0` saves the key at element `+0x8C`. The one caller found is the
CharaElement constructor `0x0058B4E0`, at `0x0058BAD7`, with constant 1. The arm
passes 1 as the second argument of `0x007CCEC0`, which forwards the key to the
child list at actor `+0xF0` through `0x007D23F0`.

Command 9 (`0x007C959F`) sets the value that keys are compared with. It
re-tests the listed actors through `0x007D2370` and then writes container
`+0xD4` at `0x007C95B1`. Its sender is `0x004D7C70`, which builds the packet at
`0x004D7CCA` and saves the value at world `+0x17844`. Both fields start at 1
(`0x007C98E0`, `0x004DC26B`).

The callers of `0x004D7C70` are `0x0055D9C9` and `0x0055D9FA`, both in
`0x0055D990`. One branch saves the old value through `0x004D7420` and sends
`0x7FFFFFFF`. The other sends the saved value back. A payload byte selects the
branch. The call comes from the CutManagerElement consumer `0x00566740` at
`0x00566799`.

INFERRED. Characters built with key 1 match the normal value. While a cut holds
`0x7FFFFFFF`, the scene key hides them. Actors with key 0 are not affected.

## The second world draw walk

Two SceneThreadImpl methods walk the same lists. Slot 20 (`0x004E8900`) is the
`DRAW_FRAMEWORK_3D` task at priority 36 in the
[phase table](../script/frame-task-phase-table.md). Slot 40 (`0x004E8960`,
cell `0x00F93274`) is not a task. The base Framework body of slot 40,
`0x00A489C0`, only returns.

### Caller and phase

`0x00A520C0` calls slot 40 at `0x00A5214A..0x00A52158`. Its event string is
`DrawDepthTexture` (`0x0109BA50`). It has two callers:

| Call | Owner | Status |
| --- | --- | --- |
| `0x00A528FF` | `0x00A52720`, FrameworkDrawManager slot 1, the `DRAW_MODEL` task at priority 32 | Runs under the conditions below |
| `0x00A53425` | `0x00A53190`, called at `0x00A53AC1` in the six-pass loop of `0x00A537E0` | No caller of `0x00A537E0` found |

`0x00A537E0` carries the name string `FrameworkDrawManager::RenderCubemap`
(`0x0109BBF8`, referenced at `0x00A53857`).

INFERRED. Priority 32 comes before priority 36. The depth walk therefore runs
before the ordinary walk and does not replace it. After the call, `DRAW_MODEL`
continues with the ordinary model draw from `0x00A52907`.

### Conditions

The call in `DRAW_MODEL` needs all of these:

1. FrameworkDrawManager byte `+0x28` is nonzero (`0x00A52744`). The constructor
   sets it to 1 (`0x00A5358C`).
2. World virtual `+0x1C` returns an object (`0x00A528B6..0x00A528C2`).
3. Virtual `+8` of that object, called with 1, returns nonzero
   (`0x00A528E0..0x00A528E4`).
4. FrameworkDrawManager byte `+0x38` is nonzero (`0x00A528EA`).

The constructor clears byte `+0x38` (`0x00A535A0`). Framework slot 19,
`0x00A496D0`, writes it again in `DRAW_FRAMEWORK_BEGIN` at priority 10
(`0x00A49715`). The value is 1 when either test passes:

- `0x00A57CD0` returns nonzero for the post effect object at `0x01365554`. That
  needs its byte `+1` and one of the filter chain bytes `+0x2C`, `+0x2E` and
  `+0x2F`. The [filter chain](screen-env-glare-latitude.md#filter-chain-order-v)
  names them volumetric light, ambient occlusion and depth of field.
- The signed dword `+0x150` of a QixManager sub-object, reached through
  `+0x6C` and `+0xC8`, is above 0 (`0x00A496F7..0x00A4970A`).
  `0x00D81B70` adds 1 to this dword when its flag argument is nonzero
  (`0x00D81BD4`) and otherwise takes 1 away while it is
  above 0 (`0x00D81BE7..0x00D81BF4`). It does so only when virtual `+0x4C` of
  the item it is given returns nonzero (`0x00D81BB2..0x00D81BBD`).

Framework creates its draw manager and QixManager fields `+0x58` and `+0x54` at
`0x00A49A12..0x00A49A97`. `0x00D81BBF` reaches the same QixManager through the
global `0x01367F44`.

INFERRED. The dword counts live effect items that ask for scene depth.

### Work around the walk

`0x00A520C0` does the following in order:

1. Binds the supplied target through `0x00C23FC0`. `DRAW_MODEL` supplies the
   target at `+0x58` of the multi-screen manager `0x01365550` through
   `0x00A55A80`.
2. Sets two camera matrices through `0x00C48780` and `0x00C48790`.
3. Reads the renderer float `+0x644` through `0x00C47D30` and sets it to 0.0
   through `0x00C47CE0`.
4. Runs the model part `0x00C26F90`, then slot 40, then `0x00C25AE0`.
5. Restores the float, then sets default programs through `0x00419240` and
   `0x004186A0`.

The target at `+0x58` is created by `0x00A55F30` and stored at `0x00A55F87`.
`0x00A56920` later draws it into the texture at `+0x54`
(`0x00A56996..0x00A569AC`, `0x0041F6B0`). Field `+0x54` is loaded from `+0x3C`
at `0x00A56403..0x00A5640C`. The post effect reads `+0x3C` through `0x00A55AB0`
and passes it to `0x00C4C540` (`0x00A57EE4..0x00A57F1C`). The copy is reached
from the callback `0x00A570A0`, which `0x00A56C2A` stores in an effect-side
object. Its wrapper `0x00A56A30` repeats the count and post effect tests at
`0x00A56A88..0x00A56AA7`.

Both walks go through `0x0060C1F0`, `0x007C9040` and `0x007D3190`. INFERRED. On
a frame with the depth walk, the draw virtuals of the listed actors run twice.
That includes the name plate activation counter.

## Alternate programs

### Difference between the two walks

| Step | Ordinary `0x004E8900` | Depth `0x004E8960` |
| --- | --- | --- |
| Byte `0x013763C0`, by `0x00CA2F00` | 0 | 1 |
| Byte `0x01376488`, by `0x00CA3B10` | 0 | 1 |
| Screenshot object call `0x00610510` | Yes, `0x004E892E..0x004E8944` | No |

The only readers found for `0x013763C0` are `0x00CA3554` and `0x00CA35E2` in the
flush routine `0x00CA2FD0`. No reader of `0x01376488` was found.

The depth walk does not clear the two bytes. The next `0x004E8900` does.
`0x004E8AB0`, the `DRAW_RAPTURE_WORLD_RAPTURE` task at priority 73, also clears
them (`0x004E8AC0`, `0x004E8AC7`).

### Program substitution

The substitution applies when the flush selects a new program, which it does
when the changed bytes `0x0137645C` and `0x01376484` are set:

| Kind | Selected | Used | Handle |
| --- | ---: | ---: | --- |
| Vertex | 5 | 7 | `0x013763E4` |
| Vertex | 6 | 8 | `0x013763E8` |
| Pixel | 1 | 5 | `0x01376474` |
| Pixel | 3 | 6 | `0x01376478` |
| Pixel | 4 | 7 | `0x0137647C` |

The vertex choice is at `0x00CA355C..0x00CA3592` and the pixel choice is at
`0x00CA35EE..0x00CA365D`. Other selectors keep their own program. `0x00CA36E0`
creates the programs from the payload tables `0x0130BB00` and `0x0130BB80`.

| Program | Payload | Size | SHA-256 |
| --- | --- | ---: | --- |
| Vertex 7 | `0x0110A100` | `0x210` | `6c0510f97939eca4665e607d11ff4f04b4046f815beb89b477e9ae6248eed22a` |
| Vertex 8 | `0x0110A380` | `0x240` | `9adb133fde72991bc870b59b0a074be221a64455860002612cb2a2590532568c` |
| Pixel 5 | `0x0110AC80` | `0x134` | `74609c1ce4f4cc127d2620c4ad967f37efdcd5c2a069f9d5fba1261003f4ebbe` |
| Pixel 6 | `0x0110AE00` | `0x150` | `dd8f66ff650a4df69e36941d0b95524ea11fa2e6d15004982c5ddb0128d9cc64` |
| Pixel 7 | `0x0110AF80` | `0x150` | `aae092872be3207d4fb8c3dee99151ffdd794d8e1444e658e04c1358a59ffbc8` |

Vertex 7 and 8 keep the transform of vertex 5 (`0x01109C80`) and 6
(`0x01109E80`). They add a copy of the clip-space position in one more texture
coordinate.

Each pixel program computes a coverage, subtracts 0.35, rejects the pixel when
the result is negative, and writes clip-space z divided by w to all four
channels. The value is stored as -0.35 in the first component of the `def`
instructions at `0x0110AD14`, `0x0110AE94` and `0x0110B014`.

| Program | Coverage |
| --- | --- |
| Pixel 5 | Texel alpha times vertex alpha |
| Pixel 6 | Sampler 0 texel dotted with the glyph channel mask, times the first colour's alpha |
| Pixel 7 | Sampler 1 texel dotted with the glyph channel mask, times the second colour's alpha |

The ordinary programs 1, 3 and 4 write colour. They are described with the
[numbered icons](sqwt-icon-control-textures.md), the
[font fill](bitmap-font-shader-consumers.md) and the
[font edge](bitmap-font-edge-shader-consumers.md).

### State set and restored

Both walks use the same calls:

- `0x00CA2E50` sets both selectors to none (`0x01376458` to 9 and `0x01376480`
  to 8) and clears the changed bytes.
- `0x00CA3E60` sets blend mode `0x0137649C` to 0, depth mode `0x01376498` to 0,
  filter mode `0x01376494` to 1 and batch mode `0x01376490` to 8. It also resets
  the matrix at `0x013764A8`.
- `0x00CA3A70` flushes a pending batch and sets the batch mode back to 8.
- `0x00CA2EC0` binds the default programs and resets the selectors.

The state routine `0x00CA3890` does not read the alternate byte. In
blend modes 0 and 1 it turns blending on through `0x0041C1F0`, in both walks.
The [backdrop page](npcsay-backdrop-draw.md#states-and-programs) covers the
blend and depth tables. No call that saves and restores the previous device state was
seen in the two bodies. UNKNOWN: how blending changes the stored depth value,
because the alpha channel also holds depth.

## UI texture reference counts

`0x008CC380` is the arm of window operation `0x0B` (`0x008CF3B8` entry 11,
`0x008CEEB7`). Its only caller is `0x008CEEBB`. The payload is an add flag byte
at `+0` and an image number at `+4`.

| Flag | Call | Effect |
| --- | --- | --- |
| Nonzero | `0x00CA25A0` to `0x00CA2400` | Creates the entry with count 1, or adds 1 |
| Zero | `0x00CA2390` to `0x00CA22F0` | Takes 1 away, and deletes the entry at 0 |

The number becomes a string key with the format `:%d` (`0x00F7FE64`,
`0x00CA1EB0`). The map is at texture manager `+4`. An entry has the count at
`+4`, the texture at `+8` and the file resource at `+0xC`.

- **Add, new key.** The entry requests the numbered resource and joins the map.
  The count starts before the file has loaded.
- **Add, known key.** `0x00CA255B..0x00CA2575` adds 1. No new request is made.
- **Remove, unknown key.** Nothing happens (`0x00CA2323`).
- **Remove, known key.** `0x00CA233D..0x00CA234F` takes 1 away. At 0 the map node
  is erased at `0x00CA236B` and the entry is deleted at `0x00CA2378`.

There is no delay and no deferred list on this path. The entry destructor
`0x00CA1F20` drops the listener of a resource that is still pending and deletes
the texture object.

The count covers the texture and not the file resource. The load callback
`0x00CA1FE0` creates the texture through `0x00418F00`, then releases the
resource and clears that field. The [load queue](resource-load-queue.md) covers
the resource side.

### Who adds and removes

The drawing peer methods `0x0055ABF0` and `0x0055AC30` append an add or a remove
record. Both skip number 0. `0x0054E890` sends the records in order as operation
`0x0B` (`0x0054EA68..0x0054EB1D`), after the draw items of the same peer. The
[draw command page](sqwt-draw-commands.md) covers the ring.

The skin renderer uses the same map with names. `0x008E1E70` releases its old
texture (`0x008E11BB`) and requests the new one (`0x008E1F23`). The form loader
adds at `0x008E323B` and removes at `0x008E2E06`. The lookup `0x00CA2190` does
not change the count.

`0x00CA2270` deletes every entry whatever its count. It is called at
`0x004E851D` in SceneThreadImpl slot 2 and at `0x00CA26F8` in the manager
destructor.

### Thread

The operation is taken from the scene packet ring in `0x004E9700`, the
`UPDATE_AI_RAPTURE` task at priority 145, and reaches WindowActor slot 157
(`0x007FA2B0`), which forwards it at `0x007FA8FF`. This is the thread that runs
the frame routine.

INFERRED. Update priority 145 follows the draw priorities. A removal through
operation `0x0B` therefore does not fall inside a draw task. The skin renderer
and form loader paths were not traced to a task.

## Limits and open items

- The sender of command `0x13`.
- The reader of byte `0x01376488`.
- The caller of `RenderCubemap` (`0x00A537E0`).
- What the renderer float `+0x644` controls.
- Writers of FrameworkDrawManager byte `+0x28` after construction.
- Which effect items return nonzero from virtual `+0x4C`.
- When the callback `0x00A570A0` runs within the frame.
- How often a live frame meets the depth conditions.
- What Direct3D releases on the device when the texture object is deleted.
