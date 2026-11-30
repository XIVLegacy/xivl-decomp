# Script require of an already recorded name

The loader keeps a record of script names. `0x00D0CA50` inserts a name before
it compiles and runs the chunk. When `require` asks for a recorded name,
`_luaGameEngineRequire` returns false, the wrapper skips
`_luaGameEngineLoad`, and `require` returns no values. This covers a chunk that
requires itself and a cycle inside one script thread, such as A requires B and
B requires A. On that path the module is not compiled or run again, and the
native require and the loader do not wait or yield. B then continues while A's
chunk is unfinished. That result holds for a request that finds the name
recorded with fewer than `0x40` call stack entries on the thread, and
`require` returns once `_luaGameEngineRequireEnd` returns normally, which is
not established. At `0x40` entries the request raises a Lua error. That a
running chunk's name is still recorded when its own request is tested is not
fully established. See
[What a leading self-require needs](#what-a-leading-self-require-needs) and
[Scope and limits](#scope-and-limits).

Labels: STATIC means read from instructions or data in the pinned executable.
SHIPPED means read from the installed retail script bytecode. UNKNOWN is not
established.

## Inputs

| Item | Identity |
|---|---|
| Executable | `ffxivgame.exe`, 1.23b `2012.09.19.0001`, PE32 x86, 15,996,808 bytes, SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base `0x00400000`. Addresses are VAs |
| Tools | Capstone 5.0.7 x86-32 over the original file bytes. Direct caller sets are Ghidra 12.1.4 cross references, and function entries and sizes are its function list. The depth limit failing branch and the compile call's callers were read with Ghidra 12.1.4 disassembly and cross references, and its exception handler data from the file bytes |
| Scripts | LPB files under the install's `client/script`, decoded with `xivl-client-scripts:tools/retail_script.py` and read with `ChunkReader` and `instruction` of `xivl-client-scripts:tools/build_quest_contracts.py`. PCs are zero-based. `main/fN` is direct child N of the chunk root |

No client code ran.

## Wrapper and natives

STATIC. `0x00CD8E7D` compiles the `0x147` bytes of Lua text at `0x0110E680`,
and `0x00CD8E9C` runs them. The global `require` defined there calls
`_luaGameEngineRequire`. Only when that call equals `true` does it call
`_luaGameEngineLoad`. It then calls `_luaGameEngineRequireEnd` on both
branches. The function has no return statement, so `require` yields no values.

STATIC. The three names are bound to `0x00D08A10` (`0x00CD8EBD`), `0x00D08180`
(`0x00CD8EEC`) and `0x00D08E50` (`0x00CD8F0C`). The first two take one upvalue
read from `[EDI+0x1D0]` at `0x00CD8EAD` and `0x00CD8EDC`, the loader.
`0x00D08E50` calls `0x00CCDED0` on a script thread object. Its direct calls
include neither the insert, the erase nor the sweep named below.

SHIPPED. The 2671 decoded chunks hold 2605 calls of a directly loaded global
`require`. Every one has `C=1`, so none consumes a result. No chunk assigns the
global `require`. Aliased and `_G` indexed uses were not searched.

## Test before any load

STATIC. `0x00D08A10` reads argument 1, removes every `./` from a copy
(`0x00D08AF5` calls `0x0067AC00` with `0x0110F084` and an empty replacement)
and passes that string to `0x00D0CFB0` (`0x00D08CC9`, its one direct caller).

One branch comes first. `0x00D08BE2` calls `0x00CCD1B0`, which pushes a call
stack entry. Its test `0x00CFFC20` fails when the thread already holds `0x40`
entries of `0x3C` bytes. The failing branch then raises a Lua error before the
record test.

| Address | Step on the failing branch |
|---|---|
| `0x00CCD251` | The string formatted as `%s,%i` from a `LuaThreadImpl::PushCallStack` name goes through `0x00CF3360` to `0x00DCE1F0`, which puts it on the Lua stack |
| `0x00CCD258` | `0x00CF38A0` stores boolean true in the registry (`0xFFFFD8F0`) under the state pointer as a light userdata (`0x00DCE380`, `0x00DCE360`, `0x00DCE680`), then calls `lua_error` `0x00DCEBC0` |
| `0x00DCEBC5` | `0x00DD1E60` runs a configured error handler, then passes status 2 to `0x00DCF9C0` (`0x00DD1EDA` to `0x00DD1EDD`). A handler value that is not a function passes status 5 first (`0x00DD1E7B`) |
| `0x00DCF9C0` | With a nonzero `L+0x70`, throws a C++ exception through `__CxxThrowException` `0x009D1B9F` (`0x00DCF9E4`). With zero, calls a non-null panic function and then `0x009D910E` with 1, the process exit path |

So `0x00CF38A0` does not return normally. The instructions after it in
`0x00CCD1B0` that return false, and the false arm of `0x00D08A10` at
`0x00D08BEF` for a failed push, are not reached through it. The C++ exception
handler data of `0x00CCD1B0` (`0x0124E80C`) and of `0x00D08A10`
(`0x01255910`) lists no try block. At the limit `require` therefore does not
return values and the statement does not return normally. The
[TimeSpan return selection](../resource/sqwt-timer-icon-recast-inputs.md#timespan-return-selection)
reaches the same error path. The results below assume fewer than `0x40`
entries.

STATIC. `0x00D0CFB0` calls the record test `0x00D0B970` at `0x00D0D00B`, before
the path tests, the resource request and the pending branch. On true it calls
slot `+4` of a non-null listener (`0x00D0D014` to `0x00D0D020`) and returns 2
(`0x00D0D022`). `0x00D08A10` takes the arm at `0x00D08D2E` for 2, reaches
`0x00D08BEF` and pushes boolean false through `0x00CF3320` and `0x00DCE360`.
It returns one value to the wrapper. The wrapper therefore skips the load. It
still calls `_luaGameEngineRequireEnd`, and `require` returns, with no values,
only when that call returns normally. `0x00D08E50` calls `0x00CCDED0`, which
makes indirect calls (`0x00CCDFD5` is one). UNKNOWN: that it returns normally.
For comparison, return 1 pushes true
(`0x00D08D43`) and return 0 reaches the yield at `0x00D08DCF`.

## The record

STATIC. The record is an ordered set at loader `+0xF8`. Its elements are
counted tokens for strings interned in a table at loader `+0xB4`.
`0x00CEDFB0` looks up or creates the entry through `0x00D1F7D0`
(`0x00CEE010`). That lookup compares strings through `0x00446EF0`
(`0x00D1F860`, `0x00D1F88D`) and the byte comparison `0x00445B70`, which has no
case folding. The set orders and searches its nodes by interned entry pointer
(`0x00D0E010`). Different bytes, including a different letter case or a missing
leading slash, are different names.

STATIC. `0x00D0B970` makes a temporary token and reads the entry's reference
count at `+0x54` through `0x00CD2A80` and `0x00CEDD40`.

| Set lookup | Count | Result |
|---|---|---|
| Found | Not 1 | True |
| Found | 1 | False |
| Absent | 2 or more | Insert at `0x00D0BA2B`, then true |
| Absent | Below 2 | False |

The count includes the temporary token, and a set element holds a token. UNKNOWN:
which other holders can make an absent name read as recorded.

## Where the name is inserted and erased

STATIC. `0x00D0CA50` runs these steps.

| Address | Step |
|---|---|
| `0x00D0CA87` | Test the name with `0x00D0B970`. On true, call listener slot `+4` when non-null and return. Nothing is compiled or run |
| `0x00D0CADA` | Insert into loader `+0xF8` through `0x00D0E8A0` |
| `0x00D0CB7D` | Compile through `0x00CF4680`. The chunk name is the name plus `.lua` |
| `0x00D0CC07` | Erase through `0x00D0F720` on the compile error branches |
| `0x00D0CD32` | Run through `0x00CF4010` with zero arguments and result count `-1` |
| `0x00D0CE3E` | Erase when the run left an error record. `0x00D0CE18` skips the erase otherwise |

The insert precedes the compile and the run, so the name is already recorded
when the chunk's first statement executes. After a run with no error record the
function leaves the element in place. `0x00D08180` restores the entry stack
count through `0x00CF33E0` and returns no values.

STATIC. `0x00D0CA50` has three direct call sites, and they do not all supply
the same string.

| Call site | Name tested and inserted |
|---|---|
| `0x00D0D552` in `0x00D0D470` | The argument of `_luaGameEngineLoad` as given. `0x00D08180` reads it at `0x00D08218`, copies it at `0x00D0822B` and passes it at `0x00D08245` without calling `0x0067AC00`. `0x00D08245` is the one direct call of `0x00D0D470`, and `0x00D0D54E` forwards that name |
| `0x00D0D284` in `0x00D0CFB0` | The copy with `./` removed. This branch is taken when the map at `0x01377FBC` holds the name, and `0x00D0CFB0` then returns 2 |
| `0x00D0CF85` in `0x00D0CEE0` | A name from the list at `0x01377FE4`. Its producer was not traced |

The load through the wrapper therefore records the raw name, while the test
before the fetch uses the copy with `./` removed. The two are equal for a name
without `./`. SHIPPED: the literal names read at those calls contain no `./`.

STATIC. The direct callers of the insert `0x00D0E8A0` are `0x00D0CADA` and
`0x00D0BA2B`. The direct callers of the erase `0x00D0F720` are `0x00D0CC07`,
`0x00D0CE3E` and `0x00D0BE34` in `0x00D0BCF0`. The sweep `0x00D0BA80` also
removes elements, those whose count is 1. Its one direct caller is
`0x00CDB057` in `0x00CDAEB0`.

STATIC. On the path that reaches the run call, no instruction of `0x00D0CA50`
between the insert and the run call directly calls the erase or the sweep. The
erase at `0x00D0CC07` lies between them in address order, on compile error
branches that skip the run.

STATIC. Around the run, `0x00D0CA50` also puts the name on a list at loader
`+0xEC` that is kept for the running thread (`0x00D0CD0C`) and takes the last
entry off after the run (`0x00D0CDC3`). The one direct caller of `0x00D0BCF0`
is `0x00D0BF60`, the destructor of
`Component::Lua::GameEngine::LpbLoader::ResumeChecker`. Its deleting
destructor `0x00D10420` is referenced from `0x0110F1AC`. When the checker is on
the list at loader `+0xE4` and its byte `+0x76` is zero, `0x00D0BCF0` erases
from the record the names on the `+0xEC` list for that entry's thread.

UNKNOWN. The conditions that destroy such a checker or reach `0x00CDAEB0` at
run time. A set element alone gives its entry one holder, and this page
establishes no other holder for the entry of a running chunk. It therefore does
not exclude that a sweep during the run removes that name.

## Self-require and same-thread cycles

STATIC. A chunk that requires its own name reaches the record test at
`0x00D0D00B`. If the element inserted at `0x00D0CADA` is still in the set
there, the request takes the recorded arm of
[Test before any load](#test-before-any-load), and the chunk continues at its
next instruction once `_luaGameEngineRequireEnd` returns normally. In a cycle,
if A's element is still in the set when B requests A, B's request ends the same
way on the same terms, and B then sees whatever A has done up to its request for
B. The path has the one set lookup and no separate cycle detector. Both results
also assume fewer than `0x40` call stack entries and a requested name that,
after `./` removal, has the bytes that were recorded.

## From the run call to the nested test

This section covers a chunk whose first statement is a `require` of a literal
name, between the insert of the chunk's name and the record test of that
nested request. SHIPPED: the first three instructions of
`widget/achievementlistwidget` are `GETGLOBAL require`, `LOADK` of
`/Widget/AchievementListWidget` and `CALL` with `B=2` and `C=1`.

| Leg | Instructions read |
|---|---|
| Insert to run | `0x00D0CAAC` to `0x00D0CD32`, without the compile error branches `0x00D0CBB4` to `0x00D0CC65` |
| Run call | `0x00CF4010` to the protected call at `0x00CF409D`, which enters `0x00DCE900`. It passes `0x00DCE8E0` to `0x00DCFDC0`, and `0x00DCE8E0` calls `0x00DCFC30` |
| Native require | `0x00D08A10` to `0x00D08CC9`, through the branch that continues to the call of `0x00D0CFB0` |
| Loader | `0x00D0CFB0` to the record test call at `0x00D0D00B`. This range has no earlier call |

STATIC. A closure was taken from the direct call targets in the first and third
legs and in `0x00CF4010` to `0x00CF409D`, plus `0x00DCFC30`, `0x00DCFDC0` and
`0x00D0B970`. It follows each direct call or jump to a listed function entry
and reads each function from its entry over its listed size. It holds 391
functions. None of them is the erase `0x00D0F720`, `0x00D0BCF0`, the destructor
`0x00D0BF60`, the sweep `0x00D0BA80`, `0x00CDAEB0`, the yield wrapper
`0x00CF38D0`, `0x00DCF7D0` or `0x00DCF020`. The legs are bounded on purpose.
`0x00D0CFB0` as a whole directly calls `0x00D0CA50` at `0x00D0D284`, after the
test.

UNKNOWN. This does not show that the element survives. The closure has 136
indirect call sites in 50 of its functions, and their targets were not
resolved. The Lua instructions of this statement run through the interpreter,
where function pointers, metamethods, finalizers, the allocator and hooks were
not enumerated. No lock or thread affinity was traced for the loader, so it is
not established that no other operating system thread can erase or sweep
between the insert and the test. That needs no yield on this thread.

STATIC. A nested request that needs a fetch can yield inside A's run. The
[script thread fiber record](../net/target-lock-decide-senders.md) and
[the invocation table](delegate-command-producer.md) show that threads made by
`0x00CF3230` have their own fiber. The yield wrapper `0x00CF38D0` calls
`0x00DCF7D0`, which for a nonzero `L-0x10` calls `0x00DCF020` and
`SwitchToFiber`. That switch keeps the native frames, so the `0x00D0CA50`
frame for A has not reached either erase. UNKNOWN: whether every thread that
runs `require` was made by `0x00CF3230`.

SHIPPED. In the literal names read at the direct `require` calls, compared
without letter case and leading slash, one chunk requires itself,
`widget/achievementlistwidget`, and no cycle joins two or more chunks. Names
built at run time are outside this result.

## Name used for the file path

The record key is not the string used to find the file. STATIC. When byte
loader `+0x108` is nonzero (`0x00D0D038`), `0x00D0CFB0` converts its name
through `0x00CDB820` (`0x00D0D054`) into a separate local. The first path it
tests is the base directory at loader `+0x08`, that local and the suffix at
loader `+0x5C`. When the test fails, it tests the base directory, the
unconverted name and `.lpb` (`0x00D0D0EE` to `0x00D0D163`).

STATIC. `0x00CDB820` cuts the name at `.prog` (`0x0110E8B4`) when present and
in that case
appends `_p` (`0x0110E8BC`). It keeps `/` and `_`, turns `.` into `_`,
lowers `A` to `Z`, and applies the table of the
[filename cipher](lpb-format.md#filename-cipher) to letters and digits.

STATIC. Constructor `0x00D0C870` stores its last stack argument at `+0x108`
(`0x00D0C9E5`). On the setup route `0x007634B0`, called at `0x0057AAB1`,
`0x00763594` pushes 1. It passes through `0x00CC9640` (call at `0x007635A6`)
and `0x00CD9E80`, which forwards it to the constructor at `0x00CD9EDA`. That route builds the
base from `/client/script` and the suffix from `.le` or `.be` plus `.lpb`.
The other constructor caller, `0x00CD9D80`, passes 0 (`0x00CD9DEC`). Its
wrapper `0x00CC95B0` has no direct cross reference.

## Shipped route for the Achievements menu row

SHIPPED. These script bodies pass the name of main menu row 6 toward a module
whose first statement requires itself. Every row below is script shape. Methods
resolve by name at run time, and each function has gates that can end the route
early.

| Script function and PCs | Request |
|---|---|
| `widget/mainmenuwidget` `main/f1`, 61 to 67 | The row 6 arm of [Rows](main-menu-command-route.md#rows) passes literal `AchievementListWidget` to `desktopWidget:openMainMenuRootWidget` |
| `widget/desktopwidget_connector` `main/f538`, `openMainMenuRootWidget`, 9 to 15 | Passes the name to `openRootWidget` after root index 3 |
| Same chunk, `main/f535`, `openRootWidget`, 11 to 18 | Passes the name to `openWidget` |
| Same chunk, `main/f523`, `openWidget`, 29 to 36 | Passes the name as the first operand of `openWidgetLocal` |
| Same chunk, `main/f522`, `openWidgetLocal`, 23 to 32 | Passes the name as the first operand of `commandCreateWidget` |
| `widget/desktopwidget` `main/f4`, `commandCreateWidget`, 0 to 13 | Calls `commandAboutWidget` on the player with system command 24228, the second operand, then the name as the first extra operand |
| `PlayerBaseClass.commandAboutWidget` | The [player command request](https://github.com/XIVLegacy/xivl-client-scripts/blob/c2f421fd709c209ef10000d31eb194077b398809/docs/player-widget-command-request.md) calls `_executeCommand` with the resolved command name, the command operand and the extra operands, so the name stays first among the extras |
| `command/system/widgetopencommand`, `main/f0`, 6 to 10 | `WidgetOpenCommand.command` requires `/Widget/` joined to its third formal. See [the command body boundary](https://github.com/XIVLegacy/xivl-client-scripts/blob/c2f421fd709c209ef10000d31eb194077b398809/docs/widget-open-command-boundary.md) |
| `widget/achievementlistwidget` chunk root, 0 to 2 | The first statement requires `/Widget/AchievementListWidget` |

| Logical script | Original LPB bytes | SHA-256 |
|---|---:|---|
| `widget/desktopwidget` | 4029 | `be7b0959ba530027991b22308b1d6a84ce5db311bdb727f987678b5dbf810e51` |
| `widget/achievementlistwidget` | 11494 | `608a650b0aa239e89e77620f3fd0205ca35cbe219c7adee69df9eb6a95b746c1` |

The other scripts are pinned on the linked pages. `/Widget/` joined to
`AchievementListWidget` has the same bytes as the module's literal.

UNKNOWN. It is not established that the command dispatch behind
`_executeCommand` delivers the name operand unchanged to the third formal of
`WidgetOpenCommand.command`, or that the script route reaches that body. This
page does not establish the name under which retail first runs this chunk.

## What a leading self-require needs

Let L be the literal in the first statement of
`widget/achievementlistwidget`. At the nested record test there are two cases.

| L at the test | What follows |
|---|---|
| Recorded | STATIC below `0x40` entries: the wrapper skips the load, and `require` returns no values once `_luaGameEngineRequireEnd` returns normally |
| Not recorded | The request goes on to the path tests and the fetch. A load through the wrapper records L at `0x00D0CADA` before it runs the chunk, and that run reaches the same statement |

INFERRED. The first statement returns without error, and the chunk goes on to
its next instruction, under whichever name the chunk first runs, if all five of
these hold. None of the five is established.

1. The element inserted for a running chunk survives until the nested test.
   [From the run call to the nested test](#from-the-run-call-to-the-nested-test)
   gives the direct call result and what it leaves open.
2. The thread holds fewer than `0x40` call stack entries at each of these
   requests. At the limit the request raises a Lua error before the test, as in
   [Test before any load](#test-before-any-load).
3. When the chunk first runs under a name whose bytes differ from L and L is
   not yet recorded, the nested request completes and control returns to the
   first statement without an error. The fetch, a pending yield and its resume,
   the load through `0x00D0D470`, the nested run and the failure reporters were
   not traced to that result. The self-require inside that nested run depends
   on the other links again.
4. Every run of this chunk goes through the recording loader `0x00D0CA50`. A
   run by another route need not record a name. The compile call `0x00CF4680`
   that `0x00D0CA50` uses has other direct callers, in `0x00CD7DC0`,
   `0x00CD8990` (the wrapper text above is one of its calls), `0x00CF4A50` and
   `0x00CDCF40`. What each of them can compile and run was not traced, and
   routes to the Lua loader that bypass `0x00CF4680` were not enumerated.
5. `_luaGameEngineRequireEnd` (`0x00D08E50`, then `0x00CCDED0`) returns
   normally. Its indirect calls were not resolved.

These five links do not use the menu route or the command dispatch. The
delivered name does bear on how many times the chunk body runs, because bytes
other than L leave L unrecorded by the first load. This page does not establish
that number. It also does not establish that the main menu reaches this chunk
in retail, that later statements of the chunk succeed, or that the
Achievements window opens.

## Scope and limits

- This page covers a chunk's own request and a cycle on one script thread. It
  makes no statement about a request from another script thread.
- The error reporter calls on the failure branches of `0x00D0CA50`, and what
  the requiring thread does after them, are outside this page.
- A fetch that is still pending has not reached `0x00D0CA50`. The pending
  branch of `0x00D0CFB0` (`0x00D0D28E` to `0x00D0D436`) does not call the
  insert.
- The listener slot `+4` is called for a recorded name even when the recorded
  chunk has not finished. Its meaning was not traced.
- The five links under
  [What a leading self-require needs](#what-a-leading-self-require-needs) are
  open, including runs that bypass `0x00D0CA50` and the normal return of
  `_luaGameEngineRequireEnd`.
- These are static and shipped-script reads. No live retail run observed a
  self-require or the Achievements route.
