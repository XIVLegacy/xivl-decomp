# Rapture container walk gates

The per frame step `0x004DA680` of the RaptureElementContainer and the
container receive dispatcher `0x004DC690` both test the container bytes `+0x504`
and `+0x54B` and the predicate `0x00575740` on the object at `+0x510`. This
page records what writes each of the three and what state each one means. The
consumers that read the gate are the element walk of
[target lock decide senders](target-lock-decide-senders.md#the-distance-release),
the window entries of
[friend and ignore list rows](friend-and-ignore-list-rows.md#why-the-step-sees-a-window)
and the dispatcher pre-gate of
[combat result element](combat-result-element.md#element-resolution).

## Input and method

Retail `ffxivgame.exe` 1.23b (`2012.09.19.0001`), `15996808` bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Ghidra CLI disassembly, decompilation for orientation, cross
references, and one linear disassembly of the whole `.text` section searched for
stores. No client ran. G is the container, the object `0x004DA680` runs on. The
container is built at module `+0x10` by `0x004DBF40`, so a module offset is a
container offset plus `0x10`. Tiers are STATIC (instructions or data), MEASURED
(retail capture), INFERRED and UNKNOWN.

## Gate in the step

STATIC, `0x004DA680` with ECX G.

| Test | Site | Effect when true |
| --- | --- | --- |
| byte `G+0x504` nonzero | `0x004DA6A9` | Returns 0 at once (`0x004DA6B2..0x004DA6C7`) |
| byte `G+0x54B` nonzero | `0x004DA715` | Jumps to `0x004DA980`, which returns 1 with nothing else done |
| `0x00575740` on `G+0x510` nonzero | `0x004DA728` | Same jump |

The jump skips the sheet work, the element walk at `0x004DA7C6..0x004DA817`, the
window module step `0x004CDE10` (`0x004DA839`) and the update `0x00578970`
(`0x004DA948`). A step that runs to its end returns 1 when `+0x504` is clear
(`0x004DA963..0x004DA96C`). The block at `0x004DA6C8..0x004DA70F` runs before the
`+0x54B` test and is not skipped. The
step is entered by the tail jump `0x004DAB41` from `0x004DAA10`, which
`0x004B3C50` calls at `0x004B3DD4` and keeps the result in BL (`0x004B3DE5`).

STATIC, the dispatcher `0x004DC690` tests the same two at `0x004DC6D5` and
`0x004DC6F2`. With either true it exits for every opcode except `0x0004`
(`0x004DC6DF`, `0x004DC6FB`).

## Byte +0x504

STATIC. The constructor `0x004DBF40` clears it (`0x004DC025`, from BL). A scan
of every `.text` store whose displacement is `0x504` (container), `0x514` (module)
or, for the dialog route, `0x68` from the event subobject at container `+0x49C`
finds these stores, and no store clears it after the constructor.

| Store | Routine | Reached from |
| --- | --- | --- |
| `0x004D71F0`, byte `+0x504` = 1 | setter on the container | `0x006A5E83` in `0x006A5E40` (the phase 24 object, see [zone link loss](zone-link-loss-error.md#button-handler-and-the-screen-after-it)), `0x00875C7B` in `0x00875C70`, `0x006B2760` and `0x006B281E` in `0x006B2710` |
| `0x004D7630`, byte module `+0x514` = 1 | setter on the module | `0x004E9359` in `0x004E9320`, the SceneThread worker slot 2, only when byte `+0x3A` of the object at `[this+0x38]` is set and its byte `+0x422` is clear, which the call sets |
| `0x004DB667`, byte `+0x68` of the subobject at `+0x49C` | the error dialog Button handler `0x004DB5B0` | Buttons 1 and 2 when the phase controller pointer at subobject `+0x20` (container `+0x4BC`) is null (`0x004DB5DF`, `0x004DB661`) |

INFERRED. The byte is a latch that ends the container's updates when the client
leaves play: it is set when a bootup phase object is built, when the scene thread
worker sees its stop flag and when the dialog returns to the title with no
controller. The routine named by the caller `0x00875C70` was not read. The caller
`0x006B2710` is the lobby
[dialog result handler](lobby-reply-error-classification.md#dialog-result-destinations). No indirect store is excluded. The byte `+0x3A` of the scene object is
set by `0x00A488E0`, a virtual method whose callers were not traced.

## Byte +0x54B

STATIC. The byte is byte `+0x3B` of the `0x3C` byte route state that the
constructor call `0x004DC03D` zeroes through `0x00577FD0`
(`0x0057806E`, see [s2c 0x0193 native state](s2c-0193-native-state.md)). The
update `0x00578970` also reads it as `[this+0x3B]` (`0x00578996`).

| Store | Routine | Effect |
| --- | --- | --- |
| `0x004DAF99`, `= 1` | `0x004DAF00` | Set at the start of the reset routine |
| `0x004DB567`, `= 0` | `0x004DAF00` | Cleared at its end, after the walk, the music reset (`0x004DB45D`), the script engine rebuild `0x0057A3C0` (`0x004DB4E2`) and the element pass |
| `0x004DCD6C`, `= 1` | arm of opcode `0x0004` | Set when the byte was clear, before the actor map walk and the reset |
| `0x004DCD59`, `= 0` | arm of opcode `0x0004` | Cleared when the byte was set, then `0x004D8080(1)` |

STATIC. `0x004DAF00` is one routine and sets and clears the byte inside one call.
Its callers are the dialog Button handler (`0x004DB5D5`, `0x004DB657`,
`0x004DB676`) and the arms `0x000E` and `0x0011` (`0x004DCC73`, `0x004DCCA0`),
so no frame runs between its two stores and a frame can see the byte set only
through the opcode `0x0004` arm. The first `0x0004` sets it and resets, the next
`0x0004` clears it. Between them the step skips its walk and the dispatcher drops
every other opcode. The meaning of the opcode `0x0004` payload and which streams
send the pair are UNKNOWN. No retail capture sample holds one
([friend list and blacklist replies](friend-and-blacklist-replies.md#state-lifetime)).

## Predicate 0x00575740

STATIC. The call receiver is the address `G+0x510` (`0x004DA722`, `0x004DC6EA`).

1. `0x00575740` loads the dword P at that address and returns 0 when it is zero,
   else tail jumps to `0x00CC9890` with ECX the dword.
2. `0x00CC9890` loads B from the first dword of that object, then C from B
   `+0x1CC`, and returns the byte at C `+0x08`.

The object at `G+0x510` is the route state. Its first dword is stored by
`0x0057A3C0` (`0x0057A481`, called with ECX `G+0x510` from `0x004D7ADA`,
`0x004DB4E2` and `0x004DCF35`). The stored object comes from `0x00CC9540`
(`0x0057A44F`), which allocates `0x228` bytes and runs the script engine
constructor `0x00CDC410`, then keeps the engine in its first dword. So B is that
script engine. Its constructor stores a `Component::Lua::GameEngine::ErrorHandler`
at engine `+0x1CC` (`0x00CDC65B`, `0x00CDC664`), and `0x0057A3C0` replaces it with
the `Application::Lua::Script::Client::ErrorHandler` that `0x00764840` builds
(`0x0057A588`) through `0x007634B0` (`0x0057AAB1`, store `0x00CD8332`). The
handler base constructor `0x0078F330` calls `0x00CD37D0`, which writes byte
`+0x08` = 0 (`0x00CD37DD`). The engine error handler is described in
[define class repeat definition](../script/define-class-repeat-definition.md#failure-reports)
and [delegate command producer](../script/delegate-command-producer.md).

STATIC. Stores of 1 to handler byte `+0x08` sit in seven engine routines:
`0x00CD3540` (`0x00CD35A7`), `0x00CD3800` (`0x00CD384B`), `0x00CD3990`
(`0x00CD39E2`), `0x00CD3B30` (`0x00CD3B82`), `0x00CD3CD0` (`0x00CD3D22`),
`0x00CD3E70` (`0x00CD3EBC`) and `0x00CD4080` (`0x00CD40D2`). Stores of 0 are the
conditional clear inside `0x00CD3E70` (`0x00CD3FC7`) and the helper `0x00CD31D0`,
which clears bytes `+0x08` and `+0x09` when `+0x08` is set. The helper is called
at the start of the engine initializer `0x00CD8990` (`0x00CD89CB..0x00CD89D0`) and
by `0x00CCE150` (`0x00CCE1A8`). Other readers of the byte are the call
preparation `0x00CCF9B0` (`0x00CCF9B3`), which runs nothing while it is set, and
the object record walk gate `0x00CDA37B`.

So the predicate is true from the moment the script engine reports a script
error until the engine is initialised again or the engine object is replaced.
A reported error also reaches the Client handler slots that queue the 40000 error
dialog
([delegate command producer](../script/delegate-command-producer.md#lua-error-inside-the-called-function)).
The state is the script error flag and not a play, zone or login state, and the
engine builds a new handler with the byte clear whenever `0x0057A3C0` runs.

## What a retail session shows

MEASURED. The retail captures `friendlist_search.pcapng` and
`invite_join_party.pcapng` of `xivl-captures` carry a clientbound and a
serverbound Map `0x01CF`. The serverbound record has two builders
(`0x004B7EF0`, called by entry 5 of the window step and by the reply handler
`0x004C3DE0`, see
[friend and ignore list rows](friend-and-ignore-list-rows.md#clientbound-0x01cf)),
so the first one of a session comes from the window step. In those sessions
all three gates were therefore open when a Friend List window was shown. This
shows the gates open in ordinary retail play and does not show any state in which
they close.

## Not established

- The meaning of the opcode `0x0004` payload and the streams that send it.
- The routine `0x00875C70` that calls the `+0x504` setter, and
  the callers of the scene stop method `0x00A488E0`.
- Whether a script error in a retail session of this build occurs, which is the
  only way the predicate is true while the client plays.
- The seven error routines were not each read. Only their byte stores are STATIC.

## Reproduction

1. Check the executable digest.
2. Disassemble `0x004DA680`, `0x004DC6D5..0x004DC706`, `0x00575740`,
   `0x00CC9890`, `0x0057A3C0` around `0x0057A440..0x0057A490`, `0x00CC9540`,
   `0x00CDC650..0x00CDC670`, `0x00CD37D0`, `0x004DAF00` (stores `0x004DAF99` and
   `0x004DB567`), `0x004DCD4C..0x004DCD6C`, `0x004D71F0`, `0x004D7630`,
   `0x004E9320`, `0x004DB5B0` and `0x00CD31D0`.
3. Disassemble the whole `.text` section and search for byte stores whose
   displacement is `0x504`, `0x514` and `0x54B`, and for byte stores of
   `0x01` to a `+0x08` displacement between `0x00CD2000` and `0x00CD5000`.
4. List cross references to `0x004D71F0`, `0x004D7630`, `0x004DAF00`,
   `0x00CD31D0` and `0x00CC9890`.
