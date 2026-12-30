# RaptureCommands without a visible effect

The client builds 65 global command objects with a `RaptureCommands` name. This
page covers the names that no other page gives an effect for. Four of them have
a native arm: FocusLogWindow, BattleAlt, ShowForm and TPSCameraMemorize. One,
ChainTimerStart, is raised by native code and handled by a script. The Hide and
Close families of the target cursor have markup triggers, HideSubTarget
excepted, and no raiser. The rest, UpdateHelp included, have neither a native
handler nor a native raiser.

Everything here is static. Nothing was observed in a running client.

## Input and method

The input is FINAL FANTASY XIV 1.23b `ffxivgame.exe`, build `2012.09.19.0001`,
15996808 bytes, image base `0x00400000`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`. Addresses
are VAs. Instructions and tables were read with Python Capstone and pefile.

Three more sources were searched for the names:

- The installed `client/sqwt` markup of the same build, decoded with
  `xivl-tools:tools/blowfish.py`.
- All 2671 client scripts, decoded with
  `xivl-client-scripts:tools/retail_script.py`.
- The sheets `key_config`, `key_config2`, `key_config3` and the alternate master
  of `key_config`, from `xivl-client-data`. The alternate master is written
  `key_config(2)` below.

| Label | Meaning |
| --- | --- |
| STATIC | Read from instructions, tables or strings |
| MARKUP | Read from decoded markup, scripts or sheets |
| INFERRED | Bounded consequence of the above |
| UNKNOWN | Not established |

## Command objects

STATIC. Each name has one global object, and the objects are `0xA0` bytes apart.
Seventy-one objects stand in a row from `0x013390D8`: 62 RaptureCommands from
MoveCharacter to CastAutoFace, six UILuaCommands (`0x0133B798..0x0133BAB8`), then
ShowHelp, CloseHelp and UpdateHelp. `PopupShowHelp` (`0x0133BD38`) follows them.
The initializers start at `0x00F0D350` and repeat every `0x80` bytes. Each
RaptureCommands initializer passes its name to the constructor `0x00928C90`. The
six UILuaCommands use `0x00928D90`. Both keep the name at `+0x24` and append the
object to the command registry. Lookup by name is `0x00928280`.
`0x00928F90` also looks up by name and creates the object when the name is
missing.

A command can therefore be used in two ways. Native code can hold the address of
the object, or any caller can resolve the name. The absence results below test
both:

1. The whole file was scanned for the 32-bit value of each object address. Every
   object has a reference in its initializer and in its exit destructor. Any
   further reference is a use.
2. The executable was searched for a second copy of each name, and the markup,
   the scripts and the four sheets were searched for the name.

The scan does not exclude an address computed at run time, or a name assembled
at run time.

| Name | String | Object | Native use | Raised by | Result |
| --- | --- | --- | --- | --- | --- |
| FocusLogWindow | `0x00FA805C` | `0x01339B78` | `0x004D9DCD` | none found | [Debug log focus](#focuslogwindow) |
| BattleAlt | `0x00FA81E4` | `0x0133A258` | `0x004D9DF8` | Alt+0 to Alt+9 | [Text command that finds no handler](#battlealt) |
| ShowForm | `0x00FA8618` | `0x0133B5B8` | `0x004D9FBA` | none found | [Opens a form file](#showform) |
| ChainTimerStart | `0x00FA8634` | `0x0133B658` | `0x0058C47D` (raise) | text ID 33919 | [Chain bonus timer](#chaintimerstart) |
| TPSCameraMemorize | `0x00FA7FFC` | `0x01339998` | `0x00566EF6` | key, pad, script | [Saves the camera default](#tpscameramemorize) |
| UpdateHelp | `0x00FA8754` | `0x0133BC98` | none | none found | [Unused](#names-with-no-handler) |
| ChangeCameraLock | `0x00FA7F08` | `0x01339538` | none | none found | [Unused](#names-with-no-handler) |
| Menu | `0x00FA807C` | `0x01339C18` | none | none found | [Unused](#names-with-no-handler) |
| Cancel | `0x00FA8200` | `0x0133A2F8` | none | none found | [Unused](#names-with-no-handler) |
| Test | `0x00FA8218` | `0x0133A398` | none | none found | [Unused](#names-with-no-handler) |
| TimerStart | `0x00FA8560` | `0x0133B1F8` | none | none found | [Unused](#names-with-no-handler) |
| CastAutoFace | `0x00FA8654` | `0x0133B6F8` | none | script | [Raised, not handled](#names-with-no-handler) |

The target cursor names are in
[their own section](#target-hide-and-close-families).

## Desktop handler

STATIC. FocusLogWindow, BattleAlt and ShowForm are arms of `0x004D9D70`. It is
slot 65, the Executed handler, of the Desktop interface at `W + 0xB4`, where `W`
is the UI container. The cell is `0x00F912C0`. The
[parameter page](../resource/sqwt-command-parameter-consumer.md) describes how a
command reaches this slot.

The handler returns without testing any command when the byte that event `+0x10`
points to is nonzero (`0x004D9DBE..0x004D9DC4`). Otherwise it compares the
command pointer at event `+0x1C`. Each of the three arms sets the handled byte
at event `+0x19` to 1, whether or not its work succeeded.

### FocusLogWindow

STATIC. The arm `0x004D9DD4..0x004D9DF3` takes no parameter.

1. Look up the element with key `0xC0000020` through `0x004D9910`.
2. When it exists, call `0x00599820` on it. That routine reads the pointer at
   element `+0xB8`. When it is nonzero, it calls slot 14, the focus request, on
   that object's interface at `+0xB4`.
3. Set the handled byte.

INFERRED. The element is a `LuaDebugLog`, not the chat log. `0x00599820` lies
among the methods of that class and uses its fields. The constructor is
`0x00599CB0` and the factory arm is `0x00533840`, element type 17 in the [type
table](../net/actor-add-and-remove.md). `+0xB8` holds the Window found under the
name `Window_DebugLogWidget` (`0x00FA9828`) in the form
`\debug\DebugLogWidget.form` (`0x00FA9868`).

INFERRED. The command does nothing in the installed client, for three
independent reasons:

- No raiser was found in the executable, the markup, the scripts or the sheets.
- The value `0xC0000020` occurs once in the file, in this arm. The fixed element
  creations in `0x004D9110` use other keys and never type 17. The calls of
  `0x004D90C0` at `0x004DCC34`, `0x006ACA43`, `0x0075BE6C` and `0x00774B78` push
  type 8 or 26. The dynamic allocator `0x004D7C10` gives keys from `0xC1000000`.
  The remaining route is the add-actor packet `0x00CA`, which carries the type as
  a dword and uses the source actor as the key (`0x004DCCBF..0x004DCCD8`).
- MARKUP. The installed `client/sqwt` tree has no `debug` directory and no
  `DebugLogWidget.form`.

### BattleAlt

MARKUP. The sheets bind the command to Alt with each digit. The digit is also
the integer parameter. The Japanese label column marks each row as debug.

| Sheet | Rows | Order of the digits |
| --- | --- | --- |
| `key_config`, `key_config3` | 252 to 261 | 0 to 9 |
| `key_config2` | 132 to 141 | 1 to 9, then 0 |
| `key_config(2)` | 124 to 133 | 1 to 9, then 0 |

No pad row, markup or script raises it. In `key_config(2)` column 1 of these ten
rows is 0, where the other sheets have 128. The effect of that value was not
traced.

STATIC. The arm is `0x004D9DFF..0x004D9E6B`.

1. Format the integer at event `+0x7C` with `//shortcut %d <t>` (`0x00F90D84`)
   into a buffer of 32 bytes. Alt+3 gives `//shortcut 3 <t>`.
2. Pass the text to `0x0056DD20` on the command manager at `W + 0x848`.
3. Set the handled byte. The result of the call is ignored.

STATIC. `0x0056DD20` splits the text on spaces and double quotes through
`0x0044F840`. A word that follows a separator ends at the next copy of that same
character, so a quoted word can hold spaces (`0x0044F8C1..0x0044F905`). When the
first word begins with `/`, it looks the word up in two maps, at manager `+0x04` and
`+0x10`, through `0x0056DB60`. On a hit it calls slot 1 of the stored command
object as an accept test and then slot 2 to run it. A miss, or a first word
without the slash, goes to the default handler at manager `+0x1C`. A null default
handler returns 0 with no other effect. The object is the
[ShellCommandContainer](debug-windows-and-shell-commands.md#shellcommandcontainer).

STATIC. The constructor `0x0056E300` leaves both maps empty and the default
handler null. The displacement `0x848` of the container is used by the
constructor call (`0x004DC09F`), the destructor (`0x004DBD44`), two unwind
entries (`0x00E5D91D`, `0x00E5DB44`), the console submit routine `0x004D6800` and
this arm. No use registers a command or sets the default handler. The other uses
of that displacement, at `0x00672720..0x0067B489` with two unwind entries, belong
to another class that has a second object at `+0x8A4`. The word `shortcut` occurs
once in the executable, in the format string.

INFERRED. Alt with a digit has no effect except that the command counts as
handled. This manager is not the
[chat text command parser](text-command-parser.md), so the text never reaches
the normal slash commands. A client that omits the ten rows behaves the same,
provided that Alt with a digit does not fall through to another binding.

### ShowForm

STATIC. The arm `0x004D9FBA..0x004D9FEA` takes a string at event `+0x28`.

1. Pass the string to `0x00926250`. That routine loads it as a UI file path
   through the synchronous reader `0x0096B8C0` and takes the root Window at
   `+0x2C` of the result.
2. With a root Window, `0x00926250` runs the show routine `0x00925AA0` with
   arguments 1, 0 and 1 and sets bit `0x80` of Window `+0x444`.
3. With a root Window, the arm also calls `0x0091CDA0`, which stores the input
   binding collection `W + 0x175AC` at `+0x6C` of the Window interface. That is
   the same object the [Desktop root
   uses](player-movement-command-origin.md#provider-and-configuration-boundary).
4. Set the handled byte.

A file that does not open gives an empty result whose `+0x2C` is zero. Steps 2
and 3 are then skipped and the command is still handled. The path rules and the
reader are described in the
[file loading page](../resource/sqwt-form-file-loader.md#path-join). This route
uses no language token.

The helper `0x00926250` also serves
[`ApplicationCommands.ShowWindow`](../resource/sqwt-window-command-effects.md).
Step 3 is what ShowForm adds. No raiser of ShowForm was found in the executable,
the markup, the scripts or the sheets.

## ChainTimerStart

This is the only name on this page that native code raises.

### Raise

STATIC. The raise is in `0x0058C220`, which drains combat result records. The
[combat result page](../net/combat-result-element.md) owns the record and the
order of the routes. All of these must hold:

- The record text ID at row `+0x0C` is `0x847F`, decimal 33919
  (`0x0058C3BC..0x0058C3D5`).
- The row passes the sound filter `0x005859F0`. `0x847F` is in its table at
  `0x01270BA4`, so the target ID at row `+0x00` must equal the local actor ID at
  container `+0x1783C`.
- The target ID also equals the ID of the element that `0x004D86D0` returns: the
  override at container `+0x17838`, or `+0x17834` when the override is null
  (`0x0058C3DB..0x0058C3EC`).
- The widget lookup for `Window_PlayerProfileWidget` (`0x00FA7204`) through
  `0x005350A0` succeeds.

The code then executes `0x0133B658` at `0x0058C47D..0x0058C482`. The target is
the interface at `+0xB4` of that widget's Window, or zero when the Window pointer
is null. The parameter is a pair of dwords from `0x0052D3A0`.

| Parameter | Source | Meaning in the script |
| ---: | --- | --- |
| 0 | Dword at row `+0x04`, the numeric value | Passed on and not used |
| 1 | Byte at row `+0x0E`, zero extended, 0 to 255 | Timer length in seconds |

The next step is separate. It looks up `Window_ChainBonusEffectWidget`
(`0x00FA7220`) and queues the numeric value there through `0x005391D0`
(`0x0058C4EF`). A missing widget skips only its own step. The default log line
follows for every row with this text ID that passes the sound filter.

### Script handler

MARKUP. `widget/playerprofilewidget.lua` (SHA-256
`b734a6424a6236cce0eb00d7a31e1a9f3000837435fff12a859adc33dbc5a796`) registers
`RaptureCommands.ChainTimerStart` as a command condition in `init`. Its
`processUICommandDefault` compares the name and calls
`startChainTimer(value, seconds)`:

1. Set on `CustomControl_TimerLabel`: `IntData.Value0` = 1, `FloatData.Value0` =
   seconds, `FloatData.Value1` = 0, `FloatData.Value2` = 4.
2. Start the common widget timer with seconds + 3.
3. Send `UILuaCommands.ChainDisplayOn` to `Label_ChainBonus`.

When the common timer ends, `endChainTimer` sends
`UILuaCommands.ChainDisplayOff`. The [TimerLabel
page](../resource/sqwt-timer-label.md) owns the meaning of the label values.

MARKUP. `widget/PlayerProfileWidget.tpl` (decoded SHA-256
`660b048768c7c6c042b4153e2563f42a781a9048863c5e78f273ca564adec39e`) answers:

| Command | Effect |
| --- | --- |
| `UILuaCommands.ChainDisplayOn` | Show `Grid_ChainBonusTime`, collapse `Grid_ChainBonusLimit`, fade `Grid_ChainBonus` to opacity 1 in 0.2 s, stop the ChainDisplayOff storyboard |
| `RaptureCommands.TimerEnd` | Swap to `Grid_ChainBonusLimit` and play sound file number 77 |
| `UILuaCommands.ChainDisplayOff` | Fade to opacity 0 in 1 s, stop the ChainDisplayOn storyboard |

`Grid_ChainBonusLimit` holds UI text 1048, `Time Up!`, in
`widget/PlayerProfileWidget.form`.

INFERRED. The player sees a countdown of the given seconds beside the profile
widget, then the time up text, then a fade that begins 3 seconds after the
requested length. A second record during the countdown restarts it with the new
length.

## TPSCameraMemorize

MARKUP. The command saves the current third person camera as the default. Its
raisers are:

| Source | Input |
| --- | --- |
| `key_config`, `key_config3` row 63 | `[@ChangeCameraPositionSet1$=End Control]` |
| `key_config`, `key_config3` row 64 | `[@ChangeCameraPositionSet2$=]`, no default key |
| `key_config`, `key_config3` row 227 | Pad `L1+R3` |
| `key_config2` row 5 | Pad `L1+R3` |
| `key_config2` row 130 | End with Control |
| `widget/desktopwidget_connector.lua`, `setDefaultCamera(true)` | Script |

`setDefaultCamera` with any other argument sends `TPSCameraInitialize`. The
bracket form is explained in [key config
substitution](key-config-substitution.md).

STATIC. The handler is `0x00566D10`, the
[camera command handler](../actor/camera-input-chain.md). In the offsets below `E`
is the camera element, 8 bytes below the handler receiver.

1. Skip every command arm when the stop byte behind event `+0x10` is set, or when
   the `CutManagerElement` exists and its dword at `+0x98` is nonzero
   (`0x00566D24..0x00566D3D`). `0x004D7330` returns that element from container
   `+0x4C8`, where the element factory stores [type
   3](../net/actor-add-and-remove.md) (`0x005376D1`). These gates cover every
   camera command, and a skipped command does not set the handled byte.
2. Read the mode at `E + 0x184` (`0x00566EFF`). Only 0 and 2 continue. Any other
   mode sets the handled byte and saves nothing.
3. Write the float at `E + 0x128` to user configuration group 2 key `0x13`
   (`0x00566B00`).
4. Write the float at `E + 0x138` to group 2 key `0x12` (`0x00566BA0`).
5. Write UI text 1358 (`0x54E`) as a chat log line with category `0x20`
   (`0x0055F670`). The English text is `Current camera position saved.`
6. Set the handled byte.

`xivl-client-structs:docs/user-config-store-contract.md` names key `0x13`
`cam_def_distance` and key `0x12` `cam_def_height`. Both are strings. The
default position routine `0x005636B0` loads the same pair through `0x0055F460`
and `0x0055F570`. `TPSCameraInitialize` writes 4.5 to the distance and 0.0 to the
height, applies them and logs UI text 1359 (`0x54F`), with no mode test
(`0x00566F4A..0x00566F70`).

The mode at `E + 0x184` is stored by the element's record `0x13`
(`0x0055F065..0x0055F06B`). The constructor sets it to 11 (`0x00566566`). The
names of modes 0 and 2 were not traced here.

## Target Hide and Close families

STATIC. None of these objects has a native use, and no second copy of any of the
names exists in the executable. The Display names of the same families do have
second copies at `0x00FA36F0..0x00FA3804`, which is how the client [raises
them](../resource/target-cursor-visual-source.md#cursor-image-and-visibility-options).

| Name | String | Object | Markup trigger |
| --- | --- | --- | --- |
| HideMainTarget | `0x00FA82EC` | `0x0133A758` | yes |
| HideMainTargetDecided | `0x00FA8338` | `0x0133A898` | yes |
| CloseMainTarget | `0x00FA8360` | `0x0133A938` | yes |
| HideSubTarget | `0x00FA83A4` | `0x0133AA78` | no |
| HideEnemyTarget | `0x00FA83E8` | `0x0133ABB8` | yes |
| HideEnemyTargetDecided | `0x00FA8434` | `0x0133ACF8` | yes |
| CloseEnemyTarget | `0x00FA845C` | `0x0133AD98` | yes |
| HidePartyTarget | `0x00FA84A4` | `0x0133AED8` | yes |
| HidePartyTargetDecided | `0x00FA84F0` | `0x0133B018` | yes |
| ClosePartyTarget | `0x00FA8518` | `0x0133B0B8` | yes |

There is no CloseMainTargetDecided or other decided Close name. Two cursor names
exist only in markup and have no string in the executable:
`RaptureCommands.CloseSubTarget` in the cursor templates and
`RaptureCommands.CloseLockonImage` in the lock-on templates.

MARKUP. The triggers are in three templates under `system/ingame`.

| Template | Decoded SHA-256 | Hide and Close triggers |
| --- | --- | --- |
| `TargetCursor.tpl` | `dc2334014ce3a4e2d9521d80c55b09d1be39fa5f4b7e6d5304042cd3ea6ee1e0` | All nine above and CloseSubTarget |
| `TargetCursorNamePlate.tpl` | `7178fd90c2ad78eea63c2671ab00f687f263cf0aa1d193be8d9868939c64719d` | The same ten |
| `TargetCursor.sd.tpl` | `349ba484f73fc1134d5b714120c962f64614c92c94ace506ebc5201a4281a3a2` | The three Main names and CloseSubTarget |

The four triggers of the `sd` file equal those of `TargetCursor.tpl`.

### World cursor triggers

`X` is Main, Enemy or Party. All tracks last 0.15 s unless noted.

| Trigger | Tracks | Then |
| --- | --- | --- |
| Hide`X`Target | `Label_XTargetScale` scale X and Y 1 to 2, opacity 1 to 0 | Command `SQWTDesignCommands.StopRotateXTarget`, which stops storyboard `DisplayXTarget` |
| Close`X`Target, CloseSubTarget | The same three tracks, for CloseSubTarget on `Label_SubTargetScale` | Command `ApplicationCommands.Close` |
| Hide`X`TargetDecided | `Label_MainTargetDecided` opacity 1 to 0, three `Border_MainTargetDecided` parts `Canvas.Top` 28 to 44, `Label_XTargetScale` scale 2 to 1 and opacity 0 to 1, `Label_XTarget` angle 0 to 360 in 1 s forever | Stop storyboard `DisplayMainTargetDecided` |

The Decided form is a transition back from the decided art to the plain rotating
cursor. The Enemy and Party forms name the Main storyboard in their stop element,
so they do not stop their own Display storyboard.

### Nameplate cursor triggers

Each trigger has one opacity track from 1 to 0 with no `Duration` attribute.

| Trigger | Target | Then |
| --- | --- | --- |
| Hide`X`Target | `Label_XTargetScale` | Command `SQWTDesignCommands.StopLoopXTarget` |
| Close`X`Target | `Label_XTargetScale` | Command `ApplicationCommands.Close` |
| CloseSubTarget | `Label_SubTargetScale` | Command `ApplicationCommands.Close` |
| Hide`X`TargetDecided | `Label_MainTargetDecided` for all three | Stop the `X` storyboards `XTargetDecidedAnime_Start`, `XDecidedBlinkAnime_Start` and `XDecidedGlareAnime_Start` |

### Consequence

No raiser of any Hide or Close name was found in the executable, in a markup
`Command` attribute, in the scripts or in the sheets.

INFERRED. These animations never play. The client removes a cursor through the
[refusal
path](../resource/target-cursor-visual-source.md#cursor-image-and-visibility-options)
of the refresh `0x00562E90`, which hides the Window at `0x00563300..0x00563313`
without a command. An implementation should drop the cursor at once and should
not play the 0.15 s shrink or fade from the template.

## Names with no handler

STATIC and MARKUP. The objects below have no reference outside the initializer
and the exit destructor. No markup trigger names them.

| Name | Note |
| --- | --- |
| UpdateHelp | The popup help handler `0x00536070` raises ShowHelp and CloseHelp and compares `ApplicationCommands.MoveHelp` (`0x01358368`) for its move arm. It never uses UpdateHelp |
| ChangeCameraLock | Its second string is one entry of the camera command group in the [input lock record](../net/s2c-0193-native-state.md). No handler compares it |
| Menu | No raiser |
| Cancel | No raiser. [Escape routing](escape-key-routing.md) uses other commands |
| Test | No raiser |
| TimerStart | No use of the full name. Templates that answer a `TimerStart` name `UIFormCommands.TimerStart` or `UILuaCommands.TimerStart` |
| CastAutoFace | Raised by a script, see below |

MARKUP. `widget/actionmenuwidget.lua` (SHA-256
`81aafee07ca7f70ff31ee909f3883c9893dd6df941abd79c86f42c79bb1949ea`, line 634)
sends `RaptureCommands.CastAutoFace` to the desktop in `processSubTargetDecided`.
It does so when a target was decided, the third result of
`getPlayerEquippedCustomCommand` is not false, and the command answers true to
`isMagicCommand()`. The next call is `executePlayerCommand`. No
native code, script condition or markup answers the name. INFERRED. The name
suggests turning toward the target before a cast, but this command does not do
it in this build.

MARKUP. The sheets also bind Ctrl+E to `RaptureCommands.SetDebugControl`
(`key_config` and `key_config3` row 262, `key_config2` row 142, `key_config(2)`
row 134). The executable has no such string, and no markup or script names it.
INFERRED. The [binding construction](../resource/sqwt-input-bindings.md#construction)
creates an object for the unknown name, and nothing handles that object.

## Names tracked elsewhere

| Names | Page |
| --- | --- |
| MoveCharacter, MoveCharacter2, ShiftMoveCharacter | [Attribute resource and scene binding](../resource/attribute-resource-and-scene-binding.md) |
| MoveCharacterAutoRun, ChangeMoveCharacterMode | [Auto run latch](../actor/auto-run-latch.md) |
| Chat | [Escape key routing](escape-key-routing.md) |
| ShowHelp, CloseHelp | [Command parameter consumer](../resource/sqwt-command-parameter-consumer.md) |
| MoveCamera, ZoomCamera, camera On and Off names, ChangeCameraMode, DefaultCameraPosition, TPSCameraInitialize | [Camera input chain](../actor/camera-input-chain.md) |
| ChangeTarget, ChangeEnemyTarget and ChangeBattleTarget names, LockTarget | [Target command handler](../net/target-command-handler.md) |
| LogControlWait0, LogControlPress names | [LogControl key wait](../resource/logcontrol-key-wait.md) |
| Display names of the target cursor, DisplayLockonImage | [Target cursor visual source](../resource/target-cursor-visual-source.md) |
| TimerEnd, TimerCommand1, TimerCommand2 | [Sqwt TimerLabel](../resource/sqwt-timer-label.md) |
| ScreenShot | [Screenshot capture route](screenshot-capture-route.md) |
| ResetWidgetPosition, and SizeUp and SizeNormal, which have no global object | [Window command effects](../resource/sqwt-window-command-effects.md) |
| HateLevel0 to HateLevel4, which have no global object | [Target bar enmity](../resource/target-bar-enmity.md) |

## Open

- A raiser that builds a command name or an object address at run time is not
  excluded. The searches covered whole names and whole addresses.
- Whether a server ever sent an add-actor record with type 17 and key
  `0xC0000020` is UNKNOWN. The form it needs is not installed.
- The class of `0x00599820` rests on its fields and neighbours, not on a table
  entry.
- The meaning of the mode values 0 and 2 that TPSCameraMemorize accepts was not
  joined to the camera context keys.
- What sets the `CutManagerElement` dword at `+0x98` was not traced here.
- The effect of the value 0 in column 1 of the `key_config(2)` BattleAlt rows was
  not traced.
- How a missing `Duration` plays in the nameplate triggers was not traced.
- What the queue behind `0x005391D0` draws was not traced.
- The rendered chain timer and the timing of its text were not observed.
