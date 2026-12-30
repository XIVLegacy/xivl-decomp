# Debug windows, debug callbacks and shell commands

[Documentation index](../README.md)

This page records which developer surfaces of the retail client can still be
reached, by what route, behind which gate, and what they would show or run.

Everything here is static. Nothing was observed in a running client.

- No debug window is created by local code. The factories stay registered with
  no build flag, so only an element type sent in the `0x00CA` packet reaches
  them.
- The three script debug windows need form files that the client does not ship.
- The native debug menu would open as an empty window that cannot be closed.
- The native shell command container is always built and always empty.
- `_onCutScenePreview` has one route, and its first function has no caller.
- `_onDebugInput` has one route, and its caller was not found.
- One debug surface is live. A chat line that begins with `//` runs a script
  debug command when the player has a nonzero GM rank and a command descriptor,
  both from the server.

## Input and method

The input is retail 1.23b `ffxivgame.exe`, build `2012.09.19.0001`, PE32 x86,
image base `0x00400000`, 15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`. Addresses
are VAs. Instructions and tables were read with Python Capstone and pefile.
Script facts come from the Lua 5.1 bytecode of the installed `.le.lpb` files,
cited by function and program counter (PC).

| Label | Meaning |
| --- | --- |
| STATIC | Read from instructions, data or bytecode at the cited place |
| MEASURED | Counted over the installed files or over the retail captures |
| INFERRED | Concluded from the cited facts, not stated by them |

"No reference" on this page means both of these searches found nothing:

1. Every dword of the file, at every byte offset, compared with the address.
   This covers vtable cells, pushes and immediate operands.
2. Every relative `call`, `jmp` and conditional jump in `.text`, compared with
   the address.

The searches do not exclude an address computed at run time.

## Summary of the surfaces

| Surface | Created by | Gate | Retail input reaches it |
| --- | --- | --- | --- |
| DebugWindow, StartMenu | Element type 16 | Type in `0x00CA` | No |
| DebugMenu | Base of StartMenu only | Same | No |
| DebugControl | Label subclass from an open menu | Menu close item flag, always 0 | No |
| DebugCsv | Nothing | None, no reference | No |
| LuaDebugLog | Element type 17 | Type in `0x00CA`, then a form file | No |
| LuaDebugSelect | Element type 18 | Type in `0x00CA`, then a form file | No |
| LuaDebugOut | Element type 19 | Type in `0x00CA`, then a form file | No |
| `_onDebugInput` | `CharaElement` slot 7 | Caller not found | Not found |
| `_onCutScenePreview` | Cut manager event 5 | Event producer has no caller | No |
| ShellCommandContainer | UI container constructor | None, but no command is registered | Alt and a digit, with no effect |
| ShellCommandModule | UI container constructor | None | Yes, it is the chat parser |
| Script `//` command | Chat line or macro line | GM rank not nil | Only with a rank from the server |

## Element types 16 to 19

STATIC. The constructor `0x0053B230` of the element factory table fills these
arms with no test of a build flag or a configuration value. The
[element type table](../net/actor-add-and-remove.md#element-types) lists the
whole range.

| Type | Factory | Class | Object bytes | Constructor | Vtable |
| ---: | --- | --- | ---: | --- | --- |
| 16 | `0x005337C0` | `DebugWindow` | `0x1E78` | `0x00688710` | `0x00FC5A68` |
| 17 | `0x00533840` | `LuaDebugLog` | `0xF0` | `0x00599CB0` | `0x00FA9AD8` |
| 18 | `0x00533940` | `LuaDebugSelect` | `0x100` | `0x0068DDF0` | `0x00FC6690` |
| 19 | `0x005338C0` | `LuaDebugOut` | `0xBC8` | `0x0068D510` | `0x00FC60E0` |

Each constructor has its factory as the only caller.

STATIC. Two helpers create an element from a type. `0x004D90C0` takes the type
and a key. `0x004D7C10` takes the type and makes a key. Their direct callers
pass these types:

| Helper | Call sites | Types |
| --- | --- | --- |
| `0x004D90C0` | startup `0x004D9110` | 1, 2, 3, 4, 6, 7, 9, 12, 13, 14, 21 |
| `0x004D90C0` | `0x004DCC34`, `0x006ACA43` | 8 |
| `0x004D90C0` | `0x0075BE6C`, `0x00774B78` | 26 |
| `0x004D90C0` | `0x004DCCD8` | First dword of the `0x00CA` application |
| `0x004D7C10` | `0x00552336` | 15 |
| `0x004D7C10` | `0x0067A74E` | 11 |
| `0x004D7C10` | `0x006A6007`, `0x006A86D0`, `0x006B38B2`, `0x00885E95` | 10 |
| `0x004D7C10` | `0x006B38A6` | 5 |
| `0x004D7C10` | `0x0075BE17` | Slot 20 of the script control, 0 or 26 |

So no local code creates types 16 to 19. The `0x00CA` handler passes the wire
value on without a list of allowed types (`0x004DCCD1..0x004DCCD8`). The
[range rule](../net/actor-add-and-remove.md#out-of-range) and the key gate of
that packet still apply. MEASURED. The
[retail `0x00CA` records](../net/actor-add-and-remove.md#retail-records) hold
only types 8 and 0.

Rule for a client. Register nothing for these types, or accept them and create
nothing. Rule for a server. Never send 16 to 19 in `0x00CA`.

Two neighbors show nothing. Type 21, `DebugInfoElement`, can be created at
startup, but its slots `+0x14` (`0x0068E700`) and `+0x18` (`0x0068E710`) only return.
Type 22, `EffectDebugElement`, has no local creator, and its slot `+0x18`
(`0x00686C10`) only returns.

## DebugWindow, StartMenu and DebugMenu

STATIC. `DebugWindow` holds a vector of open menus at `+0x1E60`. The container
calls element slot 6 once per frame, and slot 6 of this class is `0x00688C80`.
It does the following:

1. Call slot 72 of each open menu.
2. Remove each menu whose byte `+0x1638` is 1. It is deleted after step 3 or 4.
3. When no menu is left, allocate `0x16D8` bytes, construct a StartMenu with the
   name `StartMenu` (`0x00FC4878`) through `0x0086E920`, and show the window.
4. Otherwise, when the last menu of the vector is not the current one
   (`+0x1E70`), make it current and focus it.

`0x00688DF0` in step 3 is the only caller of `0x0086E920`. The StartMenu
constructor is the only caller of the DebugMenu constructor `0x00688F80`
(`0x0086E956`). No other menu class is constructed.

| Class | Vtable | Role |
| --- | --- | --- |
| `Window::Debug::DebugMenu` | `0x00FC5C44` | Base window, width 400.0, cyclic arrow navigation |
| `Debug::Start::StartMenu` | `0x0104CE3C` | Root menu |

STATIC. The third constructor argument of DebugMenu goes to byte `+0x1639` and
asks for a close item. StartMenu passes 0. The update `0x0068B330` therefore
never builds the item. Its text would be a left arrow (`0x00FC46FC`).
StartMenu adds no control of its own, and it replaces
the two close paths of the base class:

| Slot | Base class | StartMenu |
| ---: | --- | --- |
| 73 | `0x00687B70`, sets close byte `+0x1638` | `0x0086E7F0`, returns |
| 75 | `0x00687B80`, closes when the activated item is the close item | `0x0086E800`, returns |

Its pad, key and mouse handlers `0x0086E820`, `0x0086E830` and `0x0086E840`
also return at once. INFERRED. If type 16 were created, the player would see one
empty window that takes focus and that no input closes.

## DebugControl and DebugCsv

STATIC. `DebugControl` (constructor `0x006890E0`, vtables `0x00FC4B84`,
`0x00FC4A5C` and `0x00FC4A44`) is the base of the menu items. Five event
handlers forward to its slots `+0x128` to `+0x138`. The subclasses are:

| Subclass | Constructor | Callers |
| --- | --- | --- |
| Label | `0x00689220` | `0x0068B429`, the close item of a menu |
| Text box | `0x006893F0` | No reference |
| Spin | `0x00689B10` | No reference |
| Label and spin | `0x0068A630` | No reference |
| Combo box | `0x0068B060` | No reference |

The one live call is behind byte `+0x1639` of the menu, which StartMenu leaves
at 0. So no debug control is ever constructed.

STATIC. `DebugCsv` has a vtable of one cell, `0x00FC49FC`, which holds the
deleting destructor `0x0068B7B0`. Its constructor `0x00687890` stores two
arguments at `+0x04` and `+0x08` and zero at `+0x0C`. The constructor and the
destructor `0x006878B0` have no reference. The class has no other virtual
method, so what it read or wrote is unknown.

## Script debug windows

STATIC. The three constructors load a form through the
[synchronous form reader](../resource/sqwt-form-file-loader.md) and look up
elements by name.

| Class | Form | Names looked up |
| --- | --- | --- |
| `LuaDebugLog` | `\debug\DebugLogWidget.form` (`0x00FA9868`) | `Window_DebugLogWidget`, `TextBox_DebugLog`, `TextBox_DebugInput` |
| `LuaDebugOut` | `\debug\LuaDebugOut.form` (`0x00FC5F38`) | `Default`, `key1` to `key16`, `value1` to `value16` |
| `LuaDebugSelect` | `\debug\LuaDebugSelect.form` (`0x00FC63E4`) | `Default`, `ListBox0` |

MEASURED. The installed `client/sqwt` tree has the directories `boot`, `common`,
`common_c`, `system`, `widget` and `widget_c`. It has no `debug` directory and
none of the three files.

### LuaDebugLog

STATIC. A missing form file gives an empty component, so every name lookup
answers null. Without the window name the constructor leaves the object inert.
With the form present, two handlers work on key down events of the input box:

| Key code | Effect |
| --- | --- |
| `0x0D` | `0x00599880` reads the line. A nonempty line enters an 11 entry history, clears the box and goes to `0x004D6800` |
| `0x26`, `0x28` | `0x00599880` steps through the history |
| `0x25`, `0x27` | Consumed by `0x00599800` |

`0x004D6800` passes the line to the
[shell command container](#shellcommandcontainer) and has no other caller. The
routine that appends text to the log box, `0x00599B80`, has no reference, so
nothing writes to this log. A second possible user, the
[FocusLogWindow command](rapture-ui-commands.md#focuslogwindow), has no raiser.

### LuaDebugOut

STATIC. The window shows 16 rows of a key text and a value text. Slot 6
(`0x0068D800`) writes all 32 texts again each frame. A missing root element
skips the setup. No code that fills a row was found.

### LuaDebugSelect

STATIC. The window shows a list with a width of 200.0. A selection stores the
index plus 1 at `+0xC4` and sets the done byte `+0xC0` (`0x0068DC30`). The
`UILuaCommands.Cancel` handler stores -1 (`0x0068DB10`). The routine that adds
an item, `0x0068DB90`, has no reference, and no reader of the result was found.

The constructor uses the lookup results without a null test
(`0x0068DF42..0x0068DF4F`, `0x0068DFC9`). INFERRED. Creating type 18 in the
installed client faults, because the form file is missing.

## ShellCommandContainer

STATIC. The container of UI elements constructs this object at `+0x848`
(constructor `0x0056E300`, vtable `0x00FA5ECC`) on every start. No flag gates
it. `0x0056DD20` runs a line in this order:

1. Split the line into words at spaces and double quotes.
2. If the first word begins with `/`, look the whole word up in the map at
   `+0x04`, then in the map at `+0x10`. The match is exact.
3. On a miss, or without the slash, take the default command at `+0x1C` and
   insert its name from `+0x20` as the first word.
4. With no command, return 0.
5. Otherwise call command slot 1 as an accept test, and return 0 when it answers
   0. Then return the answer of slot 2, called with the context, the words and
   a text. The text is the line after the first word for a map hit, and the
   whole line for the default command.

The constructor leaves both maps empty and the default null. Nothing fills them,
as [BattleAlt](rapture-ui-commands.md#battlealt) records together with the
search. Every line therefore ends at step 4.

The two callers are the Enter key of LuaDebugLog (`0x004D680C`) and the
BattleAlt command (`0x004D9E4E`). Retail key rows bind Alt with a digit to
BattleAlt, so retail input reaches this object and gets no effect.

## ShellCommandModule

STATIC. The object at container `+0x8BC` has the vtable `0x00FA5EC4`, one cell
with the deleting destructor `0x0056EA00`. Its constructor is `0x0056D2C0`,
called at `0x004DC0B7`. Despite the name next to the debug container, this is
the live [chat text command parser](text-command-parser.md). It holds the
command sheets and has no debug command.

## _onDebugInput

STATIC. The
[callback page](../script/state-callback-fire-contracts.md#_ondebuginput) owns
the receiver `0x008A4880` and its text rules. The route into it is
`CharaElement` slot 7 (`0x00588A00`), the forwarder `0x00574B90`, and slot 7 of
the script implementation. `LuaActorImpl` runs the receiver at once
(`0x00759630`). `NullActorImpl` queues it (`0x007616F0`). No GM rank is tested on
this route. The callback page leaves the caller of element slot 7 open.

A search for the caller did not find it. No function that calls one of the
element lookups `0x004D9910`, `0x004D7310`, `0x004D7490` or `0x004D9980`
contains a virtual call through `+0x1C`. A function that receives the element
from elsewhere is not excluded.

STATIC. The script method `_onDebugInput` of `/System/Debug` calls
`commandAboutDebug` of the local player with the same operands and prints a "too
long" message when the answer is false. It ends in the same method as the
[chat route](#debug-commands-in-chat), but without the GM rank test at its
entry.

## _onCutScenePreview

STATIC. The string is pushed once, at `0x006FD8C6`. The full route backwards is:

| Step | Address | Condition |
| --- | --- | --- |
| Call the method on the object named `debug` | `0x006FD790`, from `0x008A3790` | The object exists |
| Implementation slot 36 of `NullActorImpl` | `0x0075AD70`, cell `0x00FE033C` | No script actor is bound to the cut manager |
| Forwarder | `0x00574E70` | None |
| Cut manager event 5 | `0x00566783`, `0x00565910` | Element `+0x80` and the local player element (container `+0x17838`) are not null |
| Event producer | `0x0060F078` in `0x0060EFE0` | The stored cut name (`+0x181`) begins with `*` and differs from the request, and `0x0060B2A0` answers nonnull |
| Entry | `0x00611890` | No reference |

With a script actor bound, slot 36 is `0x00759A50`, which only returns. When a
condition of the event 5 row fails, `0x00565910` starts the normal play path
`0x00565500` instead. Two more functions lead to the same forwarder, `0x0055FEC0`
and `0x005661B0`. Neither has a reference.

Events reach the cut manager from the scene side through `0x007CE7B0`. Among its
direct callers, `0x0060F078` is the only one that passes 5. One caller,
`0x0080652C`, passes a variable, which `0x00806AC0` limits to 39 to 41. The only
direct route to `0x0060F078` starts at the unreferenced `0x00611890`. INFERRED.
The callback is dead in retail. No build constant or configuration key takes part.

STATIC. The operands would be the request string, copied as 32 bytes, and an
integer, the dword at element `+0x94` plus 1. `0x00611890` passes the fixed
request `-1` (`0x00FB70DC`), not the stored cut name. The script method in
`/System/Debug_utility` logs a preview message, creates the cut scene with the
string as its name, starts it with fixed arguments, deletes it and fades the
player in. It never reads the integer.

## Debug commands in chat

This is the only live debug entry found. It is script code, and it does not use
the native shell container.

STATIC. `executeTextCommand` of the desktop widget calls `debugCommand` before
the [normal parser](text-command-parser.md) sees the line. Typed lines and
[macro lines](user-macro-runner.md) both take this path. The rules of
`debugCommand` are:

1. Split the line at spaces.
2. Continue only if the first word begins with `//` and not with `///`
   (PCs 9-23).
3. Continue only if `_getGMRank` of the local player is not nil (PCs 24-28).
4. Remove the first `//` from the first word. An empty result becomes one space.
5. Take at most 10 words. Replace `<t>` with the main target and `<me>` with the
   local player. Up to 4 words can become actors. The actors are gathered first
   and then handed out in order to the words `<t>`, `<me>` and `<st>`. Without a
   main target `<t>` gathers nothing, and `<st>` never does, so a later actor
   moves forward into that place or the word becomes nil (PCs 41-76, 107-120).
6. Call `commandAboutDebug` with the words and report the line as handled.

A line that fails step 2 or 3 goes on to the normal parser.

STATIC. `commandAboutDebug` computes a size of 25 plus the bytes of the name,
plus 1 for each operand, plus 8 for an actor, the byte length of a string or 4
for nil. Numbers and Booleans add only the 1. A size of 116 or more prints a "too
long" message and returns false (PCs 50-57).
Otherwise it calls `_executeCommand` with the name `_debugInputCommand` and
static actor 30101, which the installed class list maps to
`/Command/DebugInputCommand`.
The native then needs a command descriptor of that name on the player, as
`xivl-client-structs:docs/command-talk-native-contract.md`, "Execution natives",
records.

STATIC. `DebugInputCommand.command` compares the name first and then tests the
GM rank again:

| Name | Effect |
| --- | --- |
| `devc`, `gmc`, `testc` | Prints the command line, runs `debug:_commandDebug` with the selector `dev`, `gm` or `test` and prints each line of the answer |
| `luac` | Joins the operands with spaces, runs them as a Lua expression with `player` and `target` as locals, in protected mode, and prints the result |
| `lua` | Sends the name, the current target and the operands to the server with `_doServerOnCommand` |
| Any other name, or rank nil | Returns false |

`_commandDebug` needs a debugger actor for the player, as
`xivl-client-structs:docs/debug-console-native-contract.md`, "Command dispatch",
records. The
[creation order](../actor/actor-instantiation-and-self-player.md#creation-order)
says when those actors are admitted.

### The rank gate

STATIC. `_getGMRank` (`0x00706C70`) reads the byte at player `+0xEC` and answers
nil for zero. `0x006F0220` copies that byte from `+0xB6` of the actor's
initialization record. The record byte is the low byte of
[word D of `0x00CC`](../actor/actor-instantiation-and-self-player.md#stream-reads).
So the server alone opens this gate.

MEASURED. The
[retail self records](../actor/actor-instantiation-and-self-player.md#retail-records)
all carry a zero word D. For those players a `//` line is an ordinary unknown
command.

Rule for a server. Send word D as 0 for normal players. A nonzero low byte
opens the only rank gate in front of local Lua expressions from the chat box.

## Open

- The caller of `CharaElement` slot 7, and so any event behind `_onDebugInput`.
- What the engine does after `DebugInputCommand.command` returns false for a
  name such as `gm` or `dev`.
- Whether retail ever sent the `_debugInputCommand` descriptor or a nonzero rank
  to a staff account. The captures hold only ordinary players.
- Whether a computed address reaches any routine listed here with no reference.
- The purpose of `DebugCsv`, and the producers that once filled LuaDebugOut and
  LuaDebugSelect.
- The INFERRED fault for element type 18 and the empty StartMenu were not run.
