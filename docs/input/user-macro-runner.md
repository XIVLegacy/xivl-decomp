# User macro runner

A user macro is run by the shipped script `MacroCommand.fire`, not by the
native class `Application::Misc::RaptureMacroModule`. The native class only
stores, loads and saves macro text. The script reads ten lines in order and
hands each nonempty line to the same `executeTextCommand` that typed input
uses, with a macro flag set. It adds no general delay between lines. A
1 second wait separates two action-type lines, and `/wait` works only here.

Nothing here was observed in a running client. STATIC marks a statement read
from instructions, bytecode or installed data. INFERRED marks a conclusion
that joins such statements.

## Inputs and method

The executable is retail 1.23b `ffxivgame.exe`, 15996808 bytes, image base
`0x00400000`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`. Native
statements are read from capstone disassembly of that file. Script statements
are read from the Lua 5.1 bytecode that `tools/decode_lpb.py` decodes from the
installed scripts. The script bodies are not tracked.

| Decoded chunk | Bytes | SHA-256 |
| --- | ---: | --- |
| `command/system/macrocommand` | 673 | `609f4e0db9476be80d49f660a9a9673efddabbe186979be1cfff0f2490af99ff` |
| `widget/desktopwidget` | 4016 | `92af6d4fe068c49efcb7f4b1df869e4b5846a86217915bb6cb798fe24c58d14e` |
| `widget/desktopwidget_connector` | 213474 | `685a0a6dda2d4ae6fe06a9c684e57efd7e819938e145cb1a4a65df56555bd621` |
| `widget/actionmenuwidget` | 25113 | `826b09ef44102a51a34f53276ecafed348744688b8ce987831e82f7833fdcecc` |
| `widget/logwidget` | 19077 | `f40fdae854b956352b045242defcfbedf964944bd2219dc621f9f802600b9a91` |
| `widget/usermacroeditwidget` | 7408 | `cdd673462333ff7d6d29bd76616f4be75832281dac4488c8be07e9861f514349` |
| `chara/player/playerbaseclass` | 25833 | `1530dc2b53353888ccc6b47f78920ebd2c2d876335b9968196312153b0db464a` |

A label such as `connector f461` names a direct child of the chunk root in
listing order. PCs are zero based and count instructions.

## The native module holds text only

STATIC. The bank object is container `+0x998`. The container constructor
passes that address to `0x004B72A0` (`0x004DC0EA..0x004DC0F0`), which stores
the vtable `0x00F90A30` (`0x004B72FA`). The table has three slots:

| Slot | Target | Role |
| ---: | --- | --- |
| 0 | `0x004D0830` | Deleting destructor |
| 1 | `0x004BBA10` | Load completion. Parses the file and sets the loaded byte |
| 2 | `0x004B55D0` | Completion that only forwards to virtual `+0x14` of its second argument and returns 0 |

No slot steps a line, holds a line index or reads a clock. The executable
contains none of the ASCII names `MacroCommand`, `macroRequest`,
`executeCommandMacro` or `executeTextCommand`, so it does not name the runner.

The record layout and the script natives over the bank are in
[user macro natives](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/desktop-state-native-contract.md#user-macro-natives).

### Load route

STATIC. `0x004D9980` takes one dword id and returns when the id equals the
current one (`0x004D99AC`). For the id `0xC0000000` it calls the bank writer
with force 0, stores the id at bank `+0x10` and clears the bank
(`0x004D99CF..0x004D99E3`). For another id it stores the id at bank `+0x10` and
calls the loader `0x004B55F0` with set number 0 (`0x004D9AF5..0x004D9B00`).
That is the only direct call of the loader. The loader formats `mcr%d`
(`0x00F8D640`) with the set number and calls virtual `+0x0C` of the object at
bank `+0x04` with the id and the name (`0x004B5620..0x004B565A`).

When the read succeeded with a buffer, slot 1 decodes it in place
(`0x004BBA7E`) and parses it through `0x004BB840`. When the parser answers 0 it
clears the whole bank (`0x004BBA90..0x004BBA9B`). On every path, a failed read
included, it then stores 1 at `+0x0C`, 0 at the dirty byte `+0x0D` and the set
number at `+0x0E` (`0x004BBACE..0x004BBAD6`). The encoding, the file name and
the save side are in
[user data files](../resource/user-data-files.md#macro-file).

The parser expects, for 5 groups of 20 macros, one `T` record, one `I` record
and up to ten `L` records. Each record is a tag byte, a little-endian 16-bit
length and that many bytes. When the next record would start at or past the end
of the buffer, the parser stays on the current record
(`0x004BB8F5`, `0x004BB937`, `0x004BB98A`).

| Tag | Rule |
| --- | --- |
| `T` | Title, cut to at most 60 bytes (`0x004BB8D4`). A missing tag fails the parse |
| `I` | Icon, base 16 (`0x004BB91A`). A missing tag fails the parse |
| `L` | Line, cut to at most 300 bytes (`0x004BB969`). A missing tag gives an empty line and the parser stays on the same record (`0x004BB95E..0x004BB967`) |

The cut keeps whole characters and whole marked payloads (`0x00C9EF40`). A
string that `0x00445070` rejects becomes empty (`0x004B5552..0x004B55B5`).

## Limits

| Limit | Value | Source |
| --- | --- | --- |
| Macros | 100, as 5 groups of 20 | `0x004BB9AA`, `0x004BB9BE` |
| Lines in a macro | 10 | `macrocommand` f1 PCs 13-16 |
| Line length in the editor | `MaxLength` 80 | `TextBox_ChatInput_WriteMacro_1` to `_10` |
| Title length in the editor | `MaxLength` 16 | `TextBox_ChatInput_UserMacroTitle` |
| Line length on load | 300 bytes | `0x004BB969` |

The two editor values carry no unit suffix, unlike the `512b` of the
[chat box](../script/chat-log-window-and-nameplate.md). They are STATIC from the
installed `sqwt/widget/UserMacroEditWidget.form` (31843 bytes, SHA-256
`31905dcee229640cbc863a606189e6e86c2be6dd2f0bf773f1bdc604378b0a34`), decrypted
with the file name as the key.

## Start

STATIC. `ActionMenuWidget` is the only script that starts a macro. Its macro
bar has type 1, labelled `Ctrl`, and type 2, labelled `Alt` (`actionmenu` f34,
UI text rows 1174 and 1175). Each type has 50 entries in 5 pages of 10. A
click on an icon (`UILuaCommands.ExecuteUserMacro`, f1 PCs 180-188) and a
number shortcut while the bar is selected (f15) both call
`desktopWidget:executeCommandMacro(type, index)`. The result goes to
`playCommandExecuteSound`, which sends `UILuaCommands.ExecuteCommand` for true
and `UILuaCommands.ExecuteCommandError` for false (f51).

`executeCommandMacro` (`connector` f459) runs these steps in this order:

1. If a macro is playing, stop it (PCs 0-12). When that macro is waiting for a
   sub-target, first call `subTargetDecided(nil)`.
2. Return false for a type outside 1 to 2 or an index outside 1 to 50
   (PCs 13-24).
3. Add 50 to the index for type 2 (PCs 25-27).
4. Return `commandMacro(number)` (PCs 28-31).

`commandMacro` (`desktopwidget` f6) calls the local player's
`commandAboutWidget` with system command 24229, a true force operand and the
number. Id 24229 is `/Command/System/MacroCommand` in the installed
[static actor registry](../resource/static-actor-registry.md)
(`client/script/rq9q1797qvs.san`, 108911 bytes, SHA-256
`bb7306461b1728493242016a16d9dd5257d7512c60e423b017de5ec7aced3d14`).

Without force, `commandAboutWidget` (`player` f61) returns false when the server
time is below the stored time of the last widget command, or when the command
name is already playing. With the force operand true it ignores both tests,
cancels the command name `macroRequest` again and calls `_executeCommand`
(PCs 5-33). It never calls `canCommand` or `MacroCommand.canFire`. The range
test in `canFire` (1 to 100, `macrocommand` f0) is therefore not consulted on
this route.

`macroRequest` is a [NonBlock command](../script/command-admission-state.md#nonblock-commands).
It has no priority test and gets its own Lua thread. Its request callback
calls `command`, which answers false in the base class, and then `fire`
(`player` f43).

### Refusals in `_executeCommand`

STATIC, `0x0070A010`. These tests run before the command is looked up, or just
after, and make the native push false:

- MyPlayer `+0x128` holds the sentinel at `0x0130C778` and one of these is
  true: `+0x12C` does not hold it, the lookup of key 0 in the `ItemManager` map
  fails, or the manager gate byte `+0x1E` is nonzero
  (`0x0070A03D..0x0070A096`).
- MyPlayer `+0x128` holds neither the sentinel nor the first dword of the
  handle built from the command argument (`0x0070A129..0x0070A154`).

INFERRED. While `+0x128` names an actor other than the macro command, a macro
does not start. The macro that was running is already stopped by then, because
the cancel comes first.

### Nesting

STATIC. The decoded script corpus has one caller of `commandMacro`, which is
`executeCommandMacro`, and its only callers are the two action menu routes
above. No text command clause calls either. No cell of the installed
`xtx/_textCommand` sheet is `/macro`. The word `/macrobar` (row 311) only
switches configuration flag 41. A macro line therefore cannot start or call
another macro, and only one macro runs at a time.

## Line loop

STATIC, `macrocommand` f1. For macro number `n`, let `z = n - 1`:

- group = `floor((z % 50) / 10) + 1`
- macro in group = `(z % 10) + 1`, plus 10 when `z` is 50 or more

The loop keeps a previous line type that starts at 1. For line 1 to 10:

1. Read the line with `_getUserMacroData(group, macro, line)`.
2. Skip it with no delay when it is the empty string.
3. Call `desktopWidget:executeTextCommand(line, true, nil, previousType)`. It
   returns a result and a line type.
4. Store the returned type as the previous type only when the result is
   exactly true and the type is not 1.

A line that fails does not stop the loop. After line 10 `fire` returns true.
The text is read when the loop reaches the line, so an edit that is stored
during a wait changes the lines that have not run yet (INFERRED).

## What `executeTextCommand` does with a macro line

STATIC, `connector` f461. The steps for a macro line are:

1. Try the debug command handler.
2. Parse through `getTextCommandParameter` (f462). A line with no command
   word goes to `chat` in the current chat mode. An unknown word prints the
   error row. Both return false with no type.
3. Read the target operand type.
4. Take the line type and apply the [spacing rule](#spacing-between-lines).
5. Resolve the target actor. This happens after the wait of step 4, so `<t>`
   means the main target at that later moment.
6. Run `executeTextCommandLocal`. If it answers false, or if step 3 gave type
   0, call `errorText`, which prints row 25301 with the line.

The grammar is in [the parser page](text-command-parser.md). The clauses and
their guards are in the
[clause census](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/text-command-clause-census.md).

### Spacing between lines

STATIC. `getTextCommandType` (`connector` f464) gives:

| Type | Command rows |
| ---: | --- |
| 2 | 210 `/partycmd`, 211 `/join`, 212 `/decline`, 216 `/action`, 217 `/battlemode`, 230 `/item`, 231 `/equipaction`, 232 `/equip`, 296 `/display`, 328 `/job` |
| 3 | 227 `/wait` |
| 1 | Every other row |

When the previous type is 2 and the current type is 2, a macro line first
calls `_wait(1.0)` (PCs 50-58). No other pair waits. Lines of type 1 therefore
run one after another in the same resume of the thread, unless a command they
call yields.

The stored previous type survives type 1 lines and failed lines. An action, a
chat line and a second action still get the 1 second wait before the second
action. A successful `/wait` replaces it with 3, so the next action gets no
automatic wait.

The wait matches the player's command timer. `command` (`player` f44) writes 1
to `playerWork.commandBurstBlocker` once `canCommand` has passed, whatever
`_executeCommand` returned (PCs 30-54), and
`canCommand` (f45) refuses every command except 12017 and 12009 while that
timer reads nonnil. The member is a
[timer counted in seconds](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/work-binder-native-contract.md#timer-members).
INFERRED. Two commands within 1 second are refused by that test when the
automatic wait does not apply. Examples are `/random` directly after
`/action`, and an action after an action and `/wait 0`.

### `/wait`

STATIC, `connector` f463 PCs 394-414. The operand is the first text word of
the line, converted by the Lua global `tonumber`.

| Operand | Result |
| --- | --- |
| Missing or not a number | Refused |
| Greater than 60 | Refused |
| 60 or less, fractions included | `_wait(value)`, result true |

- The unit is seconds. `_wait` converts to milliseconds and compares with
  `timeGetTime`
  ([yield and resume](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/scheduler-item-native-contract.md#yield-and-resume)).
- There is no default. Refused means no wait at all, error row 25301 with the
  line, and the next line runs.
- Zero still parks the thread until the next update pass.
- The clause has no lower bound. INFERRED. The poll at `0x0078D940` compares
  unsigned 64-bit milliseconds, so a value of -0.001 or less does not read as
  elapsed in practice and the macro stays parked until it is cancelled.
- The clause tests the macro flag first and refuses when it is false. A typed
  `/wait` prints the error row and does nothing else.
- The guards at the start of the method also refuse it. Row 227 is not in the
  allowed lists for `work.tutorialFlag`, for `work.lockUserControl` or for an
  active sub-target selection.

The installed help sheet `xtx/_textCommand_help`, row 227, says that 1 equals
one second, that 60 is the maximum, and that a larger value counts as 0. The
script agrees that a larger value does not wait, but it also reports an error.

### Sub-target operands

STATIC, `connector` f461 PCs 97-127. For the target types 5 to 10 (`<st>`,
`<stpc>`, `<stnpc>`, `<stparty>`, `<stenemy>`, `<stenmity>`) a macro line:

1. Calls `_wait(0.1)`.
2. Sets `work.subTargetActor` to nil and `work.subTargetMacroFlag` to true.
3. Calls `executeSubTarget` (f24). If it answers false because a selection is
   already active, the actor stays nil, nothing waits and
   `work.subTargetMacroFlag` stays true.
4. Otherwise calls `_wait(0.1)` until the flag is false. There is no timeout.
5. Uses `checkActor(work.subTargetActor)`.

`processSubTargetDecided` (f26) clears the flag and stores the actor, which is
nil for a cancelled selection. A cancelled selection does not stop the macro.
The clause then runs with a nil actor, and the next line follows.

### Macro input against typed input

STATIC. The macro flag is the second operand of `executeTextCommand`.

| Point | Macro line | Typed line |
| --- | --- | --- |
| Caller | `MacroCommand.fire`, flag true | `processInputWordAnalyze` (`connector` f123), flag false |
| `/wait` | Works | Refused with row 25301 |
| Spacing | 1 second between type 2 lines | None |
| Sub-target operand | Blocks the macro thread until decided | Returns the cursor type, and `LogWidget` selects and then submits the line again (`logwidget` f2, f5) |
| Commands during an active selection | Guarded | The second submission carries the bypass operand |
| Input history | Not stored | Stored by `saveInputHistory` |

Within `executeTextCommandLocal` the macro flag is read by the `/wait` clause
only. Chat lines pass the same
[refusals and send gates](chat-send-gates.md) in both cases.

## What stops a macro

STATIC. The script callers that cancel `macroRequest` are:

| Trigger | Route |
| --- | --- |
| Any call of `executeCommandMacro` while a macro plays | `connector` f459. A call with an invalid type or index also stops the running macro |
| An applied desktop mode change | `setDesktopModeDetail` (f149 PCs 10-11) calls `cancelWidgetCommand`, which cancels both `widgetCreate` and `macroRequest` (`desktopwidget` f3, `player` f63 PCs 0-17) |
| `closeMapForCutScene` when the map widget does not close | f175 PCs 7-19 |

`commandAboutWidget` cancels `macroRequest` only on the macro start route. The
development script `commanddebugger/commanddebuggerdev` also calls
`_cancelCommand`, but with `commandForced`, `commandDefault`, `commandWeak`,
`commandContent` and `commandJudgeMode` only (f1 PCs 793-812).

A desktop mode is applied when it is ordered at a level equal to or above the
current one (`connector` f144). A release applies the mode that remains (f145).
A release applies nothing when its level is above the current one, when it
releases an empty slot of level 2 or more, or when the current level is 4 or 5
and higher than the released one. The
[mode contract](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/desktop-widget-mode-hud-contract.md#event-and-command-lock)
owns the values. Outside the opening quest scripts and the first order of mode
8 in `init`, the orders are:

| Mode | Ordered by |
| ---: | --- |
| 16 | `_onPreEvent`, released by `_onPostEvent` |
| 32 | `_onPreCommand` for `commandJudgeMode` and `commandContent`, released by `_onPostCommand` |
| 61 to 63 | Cut scene start |
| 120 | `orderTutorialMode` (`connector` f152) |
| 126 | Instance raid clear, failure and exit cut scene (`instanceraidbaseclass` f9, f10, f11) |
| 127 | `_onPreWarp`, released by `_onPostWarp`, and the cut scene cancel hooks |

INFERRED. An event, a cut scene, a warp, or any command that `getCommandName`
names `commandJudgeMode` or `commandContent` stops the macro, both when it
begins and when it ends, unless a mode of a higher level is in force. The end of
an instance raid stops it too. The
[priority table](../script/command-admission-state.md#priority-sources) shows
which commands get those names. Crafting, gathering and negotiation judge
commands are among them. A macro line that starts such a command ends its own
macro. Commands with other names do not order a mode.

No script cancels `macroRequest` directly for movement, Escape, typed chat, a
target change, damage or death. The native terminator for the NonBlock list,
`0x008949A0`, has one direct caller, `0x008950C0`. The function that holds it,
`0x00895060`, is called directly only from `0x006E8DFF`, `0x006E8EDF`,
`0x006E8FBF`, `0x006E909F` and `0x006E917F`. The first is in `_cancelCommand`.
Indirect calls and teardown of the player object are not excluded.

### How the stop takes effect

STATIC. `0x008949A0` terminates every list entry with a matching kind and name
through `0x00CD09A0`. It tests no command actor. The call reaches
`0x00CCD560`, which replaces the thread's resume checker with one of vtable
`0x0110E504`. Its poll
`0x00CCFCE0` returns the value at `0x0130CED0`, which the update loop treats as
terminate without resuming the thread. A pending `_wait` checker is destroyed
(`0x00CCD5F5..0x00CCD609`). No later line runs. Commands that earlier lines
already submitted are not withdrawn.

## End of a macro

STATIC. Completion of a NonBlock record runs
[no command callback](../script/command-admission-state.md#thread-completion).
Termination runs `_onCommandCancel`, whose handler
`processCancelCommandAboutWidget` acts only for `widgetCreate` (`player` f46,
f64). `fire` prints nothing. There is no start, end or cancel message, and no
sound other than the start sound.

While the thread is alive `isMacroCommandPlaying` answers true. Its only other
readers are in `EquipWidget`, which ignores its repair button and skips the
repair submission during a macro (`equipwidget` f1 PCs 34-39, f140 PCs 6-17).

## Open

- Whether `MaxLength` 80 and 16 count characters or bytes in the editor.
- Which event states leave another actor id in MyPlayer `+0x128`, and so how
  often a macro start is refused natively.
- Whether an indirect call of the loader passes a set number other than 0.
- Whether a line whose clause calls a yielding native, such as a widget open,
  adds a delay of its own. The clauses were not all read for this.
- What the player object does with live NonBlock threads when it is destroyed.
- All timing and display in a running client.

## Reproduction

Disassemble these complete bodies and compare the hashes.

| Body, half-open | Bytes | SHA-256 |
| --- | ---: | --- |
| `[0x004B72A0,0x004B7334)` constructor | 148 | `c49da5c0912bcf56e955cd06a64fa05ba56d956e981de6eddc026bb03735f6c0` |
| `[0x004BBA10,0x004BBAF1)` slot 1 | 225 | `f113bfac8a30ff62e9ce5ee584aabafa637af3a896bfae09d28858be42b5620c` |
| `[0x004B55D0,0x004B55EE)` slot 2 | 30 | `094cde904713c4910724d28a4845b02d8b87bcd3df536ab18081d5b52efa02c6` |
| `[0x004B55F0,0x004B568E)` loader | 158 | `c8d088eb10b5e46fa6bac38a1da3e52c52f2a358e75ef47f04749b6eee72dd1a` |
| `[0x004BB840,0x004BBA0A)` parser | 458 | `5d422771c04031e188c7e35c699946cf0da1bdde7be63b21ffa15b2e1a121441` |
| `[0x008949A0,0x00894AA3)` list terminator | 259 | `64104c1cad9b8029c4db5a96a22eaa7e67090008246e8984ec6165d62e47143d` |
| `[0x00CCD560,0x00CCD623)` thread terminate | 195 | `c4b461e6e173633a203028795131bbf804b90cbaa6d98efe139c17419c5be84f` |

Decode the scripts with `tools/decode_lpb.py`, compare the decoded hashes and
list the named prototypes. To repeat the caller statements, decode every
installed script and search the constants for `executeCommandMacro`,
`commandMacro`, `cancelMacroCommand`, `cancelWidgetCommand`,
`cancelCommandAboutWidget`, `_cancelCommand`, `macroRequest` and 24229.
