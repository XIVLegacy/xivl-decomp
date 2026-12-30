# Waiting callback dispatcher, thread types and cancel checker

`0x00CC7AD0` is the neighbour of the inline dispatcher `0x00CC7A90`. It does
not run a handler. It hands out a script thread for a script instance and a
thread descriptor and returns a two dword call context. The caller then runs a
named callback on that thread through `0x00CD0910` or `0x00CD0940`. A handler
started this way may wait: a yield returns control to the native caller at
once, and the update loop resumes the thread later. This page records the
request routine, its callers, the descriptor kinds and types they pass, the
thread bytes the hand-out writes, the route of a yield back to the caller, and
the cancel checker that ends a waiting thread without resuming it.

## Input and method

Retail `ffxivgame.exe` 1.23b, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, 15996808
bytes, image base `0x00400000`. Addresses are VAs.

`llvm-objdump -d --x86-asm-syntax=intel` over the cited ranges produced every
instruction claim. A Python read of the PE section table and file bytes
produced the data words, the vftable slots, the string literals, the scan for
`rel32` calls and jumps to a target, and the scan for absolute 32 bit operands
equal to an address. Those scans do not see calls through registers or
pointers built at run time. A linear `llvm-objdump` sweep of
`0x00CC0000..0x00D20000` produced the list of byte operands at thread
displacements `0x139` to `0x13E`. Class names for vftable slots come from
[`ffxivgame.vtable_slots.jsonl`](../../config/ffxivgame.vtable_slots.jsonl).
The start of an enclosing routine is given only where a `rel32` caller or a
vftable slot targets it. The two exceptions are `0x00CC9470` and `0x00CD2620`,
whose starts are read from the padding or `ret` before them and have no
reference. No client ran.

Tiers: STATIC is an instruction or data read. INFERRED is a conclusion drawn
from STATIC items and named in the text. UNPROVED is not established.

Terms follow [the inline dispatcher page](lua-callback-dispatcher.md). C is
the cell in ECX whose first dword is the engine. M is the object at engine
`+0x1C0`. X is a thread implementation object of 0x140 bytes. S is the script
instance record that `0x00CD7A30` returns. H is the error handler at engine
`+0x1CC`. V is the value collection of
[the operator vector](../event/event-base-callback-arguments.md#operator-vector).
A descriptor is 8 bytes: a kind word at `+0x00` and a type dword at `+0x04`.

These records already hold parts of the route and are not repeated here:

- [Assignment by thread type](restrict-yield-function.md#assignment-by-thread-type):
  the three static descriptors, their initialisers and the state byte
  `+0x138`.
- [Script-instance handle and thread reuse](../resource/attribute-resource-and-scene-binding.md#script-instance-handle-and-thread-reuse):
  the registry tables `0x00CF1060` walks, the create branch and the reuse
  branch.
- [Initialization completion](../resource/attribute-resource-and-scene-binding.md#initialization-completion-and-record-insertion):
  the checker poll, the two status domains and the resume routine
  `0x00CCF290`.
- [The state 1 arm](restrict-yield-function.md#the-state-1-arm-of-the-false-call):
  the report routine `0x00CD63F0` and handler slot `+0xDC`.
- [Who reaches the guard](restrict-yield-function.md#who-reaches-the-guard):
  the three `rel32` callers of `YieldLua` `0x00CCD390`.

## Verdict

| Claim | Tier |
| --- | --- |
| `0x00CC7AD0` is `thiscall` with three stack arguments (out pair, receiver, descriptor) and `ret 0xC`. It returns the out pair, whose dword 0 is the thread and dword 4 the engine | STATIC |
| It runs no Lua. Its only calls are `0x00CD7A30`, `0x00CF1060` with force 0 and the pair store `0x00CD09E0` | STATIC |
| It has 11 `rel32` call sites in 10 routines. No absolute reference to it exists | STATIC for the scan |
| Every descriptor those sites pass has type 0 or type 1. Type 0 is the dword at `0x01377ED0`, type 1 the dword at `0x0130CEE8` | STATIC for the operands, INFERRED for the value 0 as on the linked page |
| Type 2 (`0x0130CEEC`) is referenced only by the compare at `0x00CF158C`. Type 4 (`0x0130CEF4`) has no absolute reference | STATIC for the scan |
| Each hand-out writes thread bytes `+0x138`, `+0x139`, `+0x13A` and `+0x13B` from the type alone | STATIC |
| Byte `+0x139` is 1 only for type 0. No instruction in `0x00CC0000..0x00D20000` reads it | STATIC for the swept range |
| Byte `+0x13A` is 1 for types 0, 1 and 2. With the owner test `0x00CE1BB0` zero and byte `+0x13C` clear, the update loop polls a thread that has it set without reading owner byte `+0x7F`. The completion routine `0x00CCE8E0` calls `0x00CF0D20` for a thread that has it set | STATIC |
| `0x00CF0D20` clears the per-kind cache entry of the instance | INFERRED |
| A thread of type 0 or 1 is therefore reused by a later request only while an earlier invocation on it has not completed | INFERRED |
| A request on a thread whose Lua status is already 1 does not reach the call routine `0x00CCFFE0`. `0x00CCEE30` reports through H slot `+0x9C`, a bare `ret 8` in the three cataloged handler vftables, and returns 0 | STATIC |
| When the Lua status is 1 after the call, `0x00CCEE30` stores a copy of the vector at V `+0x20` at X `+0xFC`, skips the completion routine `0x00CCE8E0` and returns to its caller | STATIC |
| That status 1 arm is how a yield inside the handler returns to the native caller | INFERRED |
| The resume routine `0x00CCF290` has one `rel32` caller, `0x00CF1D1D` in the update loop `0x00CF1B50`, after a poll of the checker at X `+0xE8` | STATIC for the scan |
| No other routine resumes a suspended thread | UNPROVED |
| `CancelResumeChecker` (vftable `0x0110E504`) answers the terminate value 2 at every poll and has an empty resume slot | STATIC |
| `0x00CCD560`, its only installer, never runs the yield guard: one arm calls `YieldLua` with flag 1 and the other stores the checker itself | STATIC |
| `0x00CCD560` is reached by `0x00CD09A0` (11 `rel32` call sites), by `0x00CF0CA8` and by the tail jump in `0x00CD2620`. `0x00CD2620` has no `rel32` caller and no absolute reference | STATIC for the scan |
| On poll value 2 the loop calls `0x00CCE1C0` and not `0x00CCF290`. `0x00CCE1C0` calls `0x00CCD910` with argument 1 and, for a thread with an owner, `0x00CF0D20` | STATIC |
| The third `YieldLua` caller, in the loader `0x00D0CFB0`, passes flag 0 on the thread of the Lua state that called `require`, so a fetch requested on a restricted thread raises the guard error | STATIC for the call, INFERRED for the consequence |
| Whether any shipped flow issues a second request on a still suspended thread | UNPROVED |

## The request routine

STATIC, `0x00CC7AD0..0x00CC7B12`. ECX is C. The stack arguments are the out
pair, the receiver and the descriptor pointer. The body loads M from
`[[C]+0x1C0]` (`0x00CC7ADF`, `0x00CC7AE1`), resolves the receiver to S through
`0x00CD7A30` on the engine (`0x00CC7AF1`) and calls `0x00CF1060` on M with
(S, descriptor, 0) (`0x00CC7ADB`, `0x00CC7AE7`, `0x00CC7AF6..0x00CC7AF9`). It
passes the returned thread and the engine to `0x00CD09E0` on the out pair
(`0x00CC7AFE..0x00CC7B08`) and returns the out pair in EAX.

`0x00CD09E0` stores its first argument at pair `+0` and its second at pair
`+4` and returns (`0x00CD09E0..0x00CD09EF`). It is not a dispatch. The
routine that enters Lua is the caller's next step:

- `0x00CD0910(pair, receiver, name, V)` resolves the receiver on pair `+4`
  and calls `0x00CCF9B0` on pair `+0` (`0x00CD0921..0x00CD092D`). It has four
  `rel32` call sites.
- `0x00CD0940(pair, receiver, name, V, listener)` first registers the
  listener through `0x00CCDDA0` on the thread (`0x00CD0947..0x00CD094A`). It
  has 13 `rel32` call sites, listed in part on
  [the callback vector page](../event/event-base-callback-arguments.md#callback-vectors).

`0x00CCF9B0` has one more `rel32` caller, `0x00CDE235`, which obtains its
thread from the `0x00CF1060` call at `0x00CDE1D7` with the static descriptor
`0x01377ED8` and so does not pass through `0x00CC7AD0`.

Two small predicates on the pair are used by the callers below.

| Routine | Result |
| --- | --- |
| `0x00CD0980` | True when `0x00CCD340` finds one or more `0x3C` byte records in the X `+0xDC/+0xE0` range, or when X `+0xE8` is nonzero (`0x00CD0983..0x00CD099B`, `0x00CCD380..0x00CCD388`) |
| `0x00CD09A0` | When `0x00CCD340` is true, tail-jumps to `0x00CCD560` on the thread. Otherwise returns (`0x00CD09A3..0x00CD09B1`) |

## Descriptors

The three static descriptors are on
[the linked page](restrict-yield-function.md#assignment-by-thread-type). The
other callers build a descriptor on the stack through `0x00CD0A40`.

STATIC. `0x00CD0A40` copies a word through its first stack argument to
descriptor `+0x00` and a dword through its second to descriptor `+0x04`. It
never reads its third argument and returns with `ret 0xC`
(`0x00CD0A40..0x00CD0A55`). Every call site below passes `0x01377ED4` as that
third argument.

The kind words are filled by static initialisers that call `0x00CD0A10`
(`mov word ptr [ecx], arg`) with an immediate. The Python scan pairs each
`0x00CD0A10` call with the preceding `mov ecx` and `push`.

| Word cell | Value | Initialiser call |
| --- | --- | --- |
| `0x0134BBBC` | `0x32` | `0x00F185E7` |
| `0x0134BC18` | `0xC9` | `0x00F1862A` |
| `0x0134BC1C` | `0xCA` | `0x00F1864A` |
| `0x0134BC20..0x0134BC3C` | `0xCC..0xD3` | `0x00F1866A..0x00F1874A` |
| `0x0134BC40` | `0x12D` | `0x00F1876A` |
| `0x0134BC44..0x0134BC60` | `0x12E..0x135` | `0x00F1878A..0x00F1886A` |
| `0x0134BC64` | `0x190` | `0x00F1888A` |
| `0x0134BC68` | `0x191` | `0x00F188AA` |
| `0x0134BC6C` | `0x192` | `0x00F188CA` |

The cell `0x0134BC14` receives `0x65` at `0x00F18607`. No call site on this
page passes it.

The type dwords sit in a row of image constants. `0x0130CEE8`, `0x0130CEEC`,
`0x0130CEF0` and `0x0130CEF4` hold 1, 2, 3 and 4. The kind words of the static
descriptors sit before them: `0x0130CED4` to `0x0130CEE4` hold `0xFFFF`,
`0xFFFE`, `0xFFFD`, `0xFFFC` and `0xFFFB`.

## Caller census

STATIC. The `rel32` scan finds 11 call sites of `0x00CC7AD0`.

| Site | Routine | Kind word | Type cell | After the request |
| --- | --- | --- | --- | --- |
| `0x006DC901` | `0x006DC8B0` | `0x0134BBBC` (`0x32`) | `0x01377ED0` | Tests `0x00CD0980` and calls `0x00CD09A0` when it is true (`0x006DC918..0x006DC925`). No callback is requested |
| `0x006DDC13` | `0x006DDBB0` | Through its fourth stack argument (`0x006DDBDC`) | `0x01377ED0` | Returns the pair to its caller |
| `0x006DDCC4`, `0x006DDD1B` | `0x006DDC50` | A local copy of the word behind its fourth stack argument | `0x01377ED0` | See the scan loop below |
| `0x006FBDD9` | `0x006FBCC0` | `0x0134BC6C` (`0x192`) | `0x0130CEE8` | `0x00CD0910` at `0x006FBE1B` with the name `_onInitializationClip` (`0x00FD464C`) |
| `0x006FBFE5` | `0x006FBE80` | `0x0134BC68` (`0x191`) | `0x0130CEE8` | `0x00CD0910` at `0x006FC026` with `_onInitializationClip` (`0x00FD4664`) |
| `0x006FC9CE` | `0x006FC5F0` | `0x0134BC64` (`0x190`) | `0x0130CEE8` | `0x00CD0940` at `0x006FCA26` with `_onOpenUIClip` (`0x00FD46C4`) |
| `0x006FD7ED` | `0x006FD790` | `0x0134BBBC` (`0x32`) | `0x01377ED0` | Leaves the routine when `0x00CD0980` is true (`0x006FD807..0x006FD80E`). Otherwise `0x00CD0940` at `0x006FD8EC` with `_onCutScenePreview` (`0x00FD4768`) |
| `0x0078BC17` | `0x0078BBB0` | Static `0x01377ED8` (`0xFFFE`) | type 0 by copy | `0x00CD0910` at `0x0078BC50` with `_onInit`, as [the linked page](../resource/attribute-resource-and-scene-binding.md#initialization-completion-and-record-insertion) records |
| `0x008A4BE6` | `0x008A4880` | Static `0x01377EE0` (`0xFFFB`) | type 1 by copy | `0x00CD0910` at `0x008A4C26`, as [receiver and dispatch](state-callback-fire-contracts.md#receiver-and-dispatch) records |
| `0x00CC94C3` | `0x00CC9470` | Forwards its own stack arguments | Forwarded | Returns the pair |

`0x008A4880` is slot 1 of
`Application::Lua::Script::Client::Command::System::ExecuteDebugCommandReceiver`
(vftable `0x010575EC`). `0x00CC9470` has no `rel32` caller and no absolute
reference. The `0x006FBDD9` site is the one
[the preview setup page](../resource/cut-preview-event-consumer.md#string-arguments-and-callback-lookup)
tabulates.

The callers of the two `0x32` routines resolve their receiver from the name
`debug` (`0x01057528`, `0x01057530`) through `0x00CC7A20`: `0x008A3790` calls
`0x006FD790` at `0x008A3818`, and `0x008A3860` calls `0x006DC8B0` at
`0x008A38DE`. `0x008A3860` is called at `0x00759AA1` in slot 37 of
`Application::Lua::Script::Client::LuaActorImpl` (vftable `0x00FDFB2C`).
`0x008A3790` is called at `0x0075ADB9` in slot 36 of `NullActorImpl` (vftable
`0x00FE02AC`). The three clip routines are called from `LuaActorImpl` slots
28, 29 and 34 (`0x0075D84E`, `0x0075D87E`, `0x0075D937`, through `0x008A3960`,
`0x008A3990` and `0x008A3B50`).

### The fixed-kind helper and its wrappers

STATIC. `0x006DDBB0` has four `rel32` callers, each a thin wrapper.

| Wrapper | Call | Word cell | Wrapper call sites |
| --- | --- | --- | --- |
| `0x006DE170` | `0x006DE1B6` | `0x0134BC18` (`0xC9`) | 10 |
| `0x006DE1E0` | `0x006DE226` | `0x0134BC1C` (`0xCA`) | 6 |
| `0x006DE2D0` | `0x006DE316` | Its own third stack argument | 7 |
| `0x006DEDA0` | `0x006DEDE6` | `0x0134BC40` (`0x12D`) | 2 (`0x00896B95`, `0x00896BFA`) |

The `0xC9`, `0xCA` and `0xCC..0xD3` words are the tokens of
[the break natives page](../event/npc-break-natives.md#what-the-natives-do).
The talk route from `0x00892D70` through `0x006DE170` is on
[the lock sender page](../net/target-lock-decide-senders.md).

### The scan loop

STATIC, `0x006DDC50..0x006DDD78`. The routine copies the word behind its
fourth stack argument to a local (`0x006DDC81..0x006DDC88`), requests a thread
of that kind (`0x006DDCC4`) and tests it with `0x00CD0980` (`0x006DDCDC`).
While the test is true it adds 1 to the local word (`0x006DDCF0`), requests
again (`0x006DDD1B`), copies the new pair over the out pair
(`0x006DDD25..0x006DDD2C`) and tests again (`0x006DDD4C..0x006DDD53`). It
returns with `ret 0x14`, so it has five stack arguments. No instruction in the
body reads the fifth.

Its two `rel32` callers pass a first and a last word cell: `0x006DE250`
passes `0x0134BC20` and `0x0134BC3C` (`0x006DE27A..0x006DE29B`), and
`0x006DEE10` passes `0x0134BC44` and `0x0134BC60` (`0x006DEE3A..0x006DEE5B`).
INFERRED: the loop picks the first idle thread from the first kind upward and
has no upper bound of its own, since the last cell is never read. Whether a
caller keeps the count of busy kinds below the range size was not traced.

## Thread bytes written at hand-out

STATIC, `0x00CF1538..0x00CF15A7`. The tail of `0x00CF1060` is reached after a
new construction and after a reuse, as
[the linked page](restrict-yield-function.md#assignment-by-thread-type)
records for the state byte. It reads the descriptor type dword three times and
stores four bytes.

| Byte | Stored value | Site |
| --- | --- | --- |
| `+0x138` | The accepted byte for types 0, 1 and 3, otherwise the byte at `0x0130D424` | `0x00CF1561` |
| `+0x139` | 1 when the type equals the dword at `0x01377ED0`, otherwise 0 | `0x00CF1573` |
| `+0x13A` | 1 when the type equals the dword at `0x01377ED0`, `0x0130CEE8` (1) or `0x0130CEEC` (2), otherwise 0 | `0x00CF15A1` |
| `+0x13B` | 0 | `0x00CF15A7` |

The constructor clears `+0x139` to `+0x13E` (`0x00CCE416..0x00CCE439`).

On the descriptors found, the outcome by type is:

| Type | Descriptors | `+0x138` | `+0x139` | `+0x13A` |
| --- | --- | --- | --- | --- |
| 0 | `0x01377ED8` (`0xFFFE`), and every `0x00CD0A40` descriptor with type cell `0x01377ED0`: kinds `0x32`, `0xC9`, `0xCA`, `0xCC..0xD3`, `0x12D`, `0x12E..0x135` | accepted | 1 | 1 |
| 1 | `0x01377EE0` (`0xFFFB`), kinds `0x190`, `0x191`, `0x192` | accepted | 0 | 1 |
| 3 | `0x01377EE8` (`0xFFFD`) | accepted | 0 | 0 |

INFERRED: no thread that `0x00CF1060` hands out starts in the restricted
state 1, since no descriptor with a type other than 0, 1 or 3 was found. The
basis is the absolute operand scan: `0x0130CEEC` appears only in the compare
at `0x00CF158C` and `0x0130CEF4` nowhere. A descriptor filled through a
computed pointer would escape that scan.

### Readers

STATIC. The sweep of `0x00CC0000..0x00D20000` finds these accesses with a
non-stack base register.

| Byte | Access sites |
| --- | --- |
| `+0x139` | Stores `0x00CCE416` and `0x00CF1573`. No read |
| `+0x13A` | Stores `0x00CCE421`, `0x00CF15A1`. Reads `0x00CCE9BA`, `0x00CE1867`, `0x00CF180A`, `0x00CF1C36`, `0x00CF1CA4` |
| `+0x13B` | Stores `0x00CCE427`, `0x00CF15A7`, `0x00CD3772`, `0x00CD3AEB`, `0x00CD3C87`, `0x00CD3E27`, `0x00CD402D`, `0x00CD41D7`. Reads `0x00CCD264`, `0x00CCE243`, `0x00CCE7DF`, `0x00CCE934` |

Outside that range five instructions in `0x0060E054..0x0061709D` use a byte
displacement `0x139`. They were not examined and are not claimed to act on a
thread.

The `+0x13A` readers do this:

- `0x00CCE9BA`, in the completion routine `0x00CCE8E0` (four `rel32`
  callers). When the byte is set the routine calls `0x00CF0D20` on M with
  the owner key from `0x00CE1740` and
  the address of the kind word at X `+0x14` (`0x00CCE9C3..0x00CCE9E0`).
- `0x00CE1867`, the `_onLoop` caller. It keeps the thread in its record only
  when the byte is zero, as
  [the linked page](restrict-yield-function.md#when-the-restriction-ends)
  records.
- `0x00CF1C36` and `0x00CF1CA4`, in the update loop. See
  [what resumes the thread](#what-resumes-the-thread).
- `0x00CF180A`, in `0x00CF16E0` (`rel32` callers `0x00CC79EB` and
  `0x00CF19F1`). The routine walks a registry table and passes to
  `0x00CF0F60` each thread whose byte is set and whose kind word differs from
  the word at `0x0130CEDC` (`0xFFFD`) (`0x00CF180A..0x00CF1835`). Its purpose
  was not traced.

STATIC. `0x00CF0D20` looks the thread up through the same registry tables,
calls `0x00CCDBC0` on it when the lookup `0x00CF0AA0` answers
(`0x00CF0E21..0x00CF0E2C`), then pushes the kind as a number, pushes a nil
(`0x00CF33A0 -> 0x00DCE150`, type tag 0) and calls the set routine
`0x00DCE680` with index -3 through `0x00CF3400` (`0x00CF0E3A..0x00CF0E63`).
`0x00CCDBC0` sets byte `+0x13C`, as
[the scheduler release page](../actor/chara-scheduler-release.md#owned-threads-are-marked-killed)
records. INFERRED: the per-kind cache entry of that instance is cleared. The
basis is the nil stored under the kind number. The Lua stack layout at the
set was not traced value by value.

### New thread or reused thread

The reuse rule of `0x00CF1060` itself is on
[the linked page](../resource/attribute-resource-and-scene-binding.md#script-instance-handle-and-thread-reuse):
a cached Lua thread for the same instance key and kind word, force 0 and a
native lookup hit give the existing X, and anything else constructs one.
`0x00CC7AD0` always passes force 0.

Adding the eviction above gives the lifetime by type.

- Types 0 and 1 (`+0x13A` set): `0x00CF0D20` runs when an invocation
  completes through `0x00CCE8E0`, and when the loop terminates the thread
  through `0x00CCE1C0` (`0x00CCE29D..0x00CCE2B7`, which does not test the
  byte). INFERRED: the next request for the same instance and kind constructs
  a new thread, and a request returns an existing thread only while an
  earlier invocation on it is suspended or still running. The basis is that
  no other clear of the entry was looked for, so other evictions may exist.
- Type 3 (`+0x13A` clear): completion leaves the cache entry, so the thread
  is reused from call to call.

INFERRED: this is why the callers above test `0x00CD0980` on the returned
pair. A true result means the request returned a thread that is still in
use.

## From a request to the handler

STATIC, `0x00CCF9B0..0x00CCFA05`. ECX is X. The routine returns at once while
H byte `+8` is nonzero (`0x00CCF9B3..0x00CCF9C0`) or S byte `+0x7F` is zero
(`0x00CCF9C7..0x00CCF9CB`). These are the two gates
[the inline dispatcher](lua-callback-dispatcher.md#admission-and-lookup) has.
It saves the Lua stack height (`0x00CCF9D4`), calls the name lookup
`0x00CCCD80` (`0x00CCF9E3`), calls `0x00CCEE30` with (S, V) when the lookup
succeeds (`0x00CCF9F4`) and restores the stack height through `0x00CF33E0`
(`0x00CCF9FC`). It leaves no result of its own in EAX.

STATIC, `0x00CCEE30`. It has one `rel32` caller, `0x00CCF9F4`. Its arms are:

| Condition | Site | Effect |
| --- | --- | --- |
| Lua status of X is already 1 (`0x00CF39C0`) | `0x00CCEE91..0x00CCEFBD` | Builds a text from the function on the stack, passes it to `0x00CD5AA0` on H (`0x00CCEF97`) and returns 0. `0x00CCFFE0` is not called |
| Otherwise | `0x00CCF008..0x00CCF042` | Calls `0x00CCFFE0` with a flag that is 1 when the X `+0xDC/+0xE0` range holds a record. The flag selects the wrapper as on [the inline page](lua-callback-dispatcher.md#the-call) |
| Status is 1 after the call | `0x00CCF08E..0x00CCF226` | The yield arm below |
| Status is not 1 | `0x00CCF09D..0x00CCF1BB` | Delivery to the entries of the vector at V `+0x20` through `0x00CFAAE0` when the call reported no error and the tests at `0x00CCF0AD` and `0x00CCF0BA` pass, then `0x00CCE8E0` |
| `0x00CCFFE0` reported an error | `0x00CCF23B..0x00CCF25D` | `0x00CCDBC0` on X after the common path, and return 0 |

`0x00CD5AA0` calls `0x00CD3510` and `0x00CD3410` and passes their two results
to H slot `+0x9C` (`0x00CD5ADE..0x00CD5B15`). Its own body has no store
through H. Slot `+0x9C` is `0x00CD2F60`, a bare `ret 8`, in the vftables
`0x0110E564`, `0x00FE0FAC` and `0x00FE0184`, the three `ErrorHandler` classes
named on [the linked page](restrict-yield-function.md#the-state-1-arm-of-the-false-call).
INFERRED: with one of those handlers a request on a suspended thread is
dropped with no visible report and no lasting change to the suspended
coroutine. The basis is the empty slot, the absent `0x00CCFFE0` call and the
stack height restore at `0x00CCF9FC`. The callees of the arm were not read.

## How a yield returns to the caller

STATIC. The native call trampoline `0x00D04DA0`, recorded in
[the call chain](native-argument-failure-routes.md#call-chain), calls
`0x00D04FE0` (`0x00D04EA2`), uses the result as the thread whose bytes it
tests, and calls the executor
`0x00D19B70` (`0x00D04EB4`). It returns the executor result when that is zero
or more and thread bytes `+0x13D` and `+0x13C` are both zero
(`0x00D04EBD..0x00D04EDA`). Otherwise it restores M `+0x34` through
`0x00CF0920` and calls `0x00CF38D0` (`0x00D04EDC..0x00D04EEC`), which calls
the Lua yield `0x00DCF7D0` with zero results (`0x00CF38D0..0x00CF38D5`).
`0x00CF38D0` has two `rel32` callers, this one and `0x00D08DCF` in the
`require` native.

STATIC. `YieldLua` `0x00CCD390` does not enter the VM. After the guard it
calls `0x00CF1980` on M with the address of X `+0x04` (`0x00CCD425..0x00CCD432`),
which inserts a node into the list at M `+0x20` and clears M `+0x38`
(`0x00CF1980..0x00CF19B2`). It releases any checker already at X `+0xE8`
through its slot 0 with argument 1, stores the new checker there
(`0x00CCD43E..0x00CCD45F`) and calls `0x00CF0940` on M (`0x00CCD46E`).

INFERRED: a wait native calls `YieldLua` and then makes the executor return a
negative count, which is what sends the trampoline to the yield. The basis is
the branch at `0x00D04EBD`. The store of that negative count was not traced.

From the yield back to the native caller the route is:

1. `0x00DCF7D0` writes status 1 or switches fiber, and the resume routine
   `0x00DCFD30` returns that status, as
   [the status table](../resource/attribute-resource-and-scene-binding.md#initialization-completion-and-record-insertion)
   records.
2. The wrapper `0x00CF4230` builds no error record for status 1, so
   `0x00CCFFE0` returns 0 (the
   [inline page](lua-callback-dispatcher.md#yield-error-and-the-failure-path)
   holds that derivation).
3. `0x00CCEE30` tests the status at `0x00CCF090` and takes the arm at
   `0x00CCF1C4`. It copies the vector at V `+0x20` (`0x005831A0`) and stores
   it into X `+0xFC` through `0x00CD07E0` (`0x00CCF1C4..0x00CCF1EB`). It does
   not call `0x00CCE8E0` or `0x00CCD910`. It returns 1 when `0x00CCFFE0`
   reported no error (`0x00CCF23B..0x00CCF25D`).
4. `0x00CCF9B0` restores the stack height and returns. `0x00CD0910` or
   `0x00CD0940` returns to the caller of `0x00CC7AD0`.

So the native caller continues straight after its request call whether the
handler finished or is waiting. The callers in the census read no result from
`0x00CD0910` or `0x00CD0940`. STATIC for the instructions cited. That V
`+0x20` holds the result receivers is INFERRED from its use with
`0x00CFAAE0` on the completion arm (`0x00CCF0C5..0x00CCF154`).

This differs from the inline form. `0x00CC7A90` discards a thread that
yields, as [its page](lua-callback-dispatcher.md#yield-error-and-the-failure-path)
records. Here the thread is kept, queued on M `+0x20` by `YieldLua`, and its
saved receivers wait at X `+0xFC`.

## What resumes the thread

STATIC, `0x00CF1B50`. The loop returns at once when M `+0x28` is zero
(`0x00CF1B7B`). It sets M byte `+0x3E` for the walk (`0x00CF1BA7`) and maps
each queued entry to its thread through `0x00CF0AA0` (`0x00CF1C0D`). The
caller chain into the loop is on
[the scheduler release page](../actor/chara-scheduler-release.md). For a
thread with an owner S at X `+0x10`:

| Owner test `0x00CE1BB0` | `+0x13C` | `+0x13A` | S `+0x7F` | Outcome |
| --- | --- | --- | --- | --- |
| nonzero | set | set | any | Evicted through `0x00CF0D20` and erased from the queue through `0x00CF22A0`, no poll (`0x00CF1C36..0x00CF1C8E`) |
| nonzero | other | other | any | Skipped |
| zero | set | any | any | Skipped (`0x00CF1C98`) |
| zero | clear | set | any | Polled (`0x00CF1CA4..0x00CF1CAA`) |
| zero | clear | clear | zero | Skipped (`0x00CF1CAC..0x00CF1CAF`) |
| zero | clear | clear | nonzero | Polled |

A thread with a null owner is polled with none of these tests (`0x00CF1C21`).

INFERRED from this table and the type table: a type 0 or type 1 thread keeps
being polled while its instance byte `+0x7F` is zero, and a type 3 thread does
not.
The meaning of S `+0x7F` is the admission byte of `0x00CCF9B0` above.

A polled thread goes through `0x00CCD4A0` (`0x00CF1CD7`). The three outcomes
are on
[the linked page](../resource/attribute-resource-and-scene-binding.md#initialization-completion-and-record-insertion):
value 1 (`0x0130CECC`) leaves the entry queued, value 2 (`0x0130CED0`) erases
the entry and calls `0x00CCE1C0` (`0x00CF1D16`), and any other value erases
the entry and calls `0x00CCF290` (`0x00CF1D1D`). `0x00CCF290` and
`0x00CCE1C0` each have exactly one `rel32` caller, those two sites.

STATIC. `0x00CCF290` calls checker slot 2 (`0x00CCF332`), releases the
checker and clears X `+0xE8` (`0x00CCF356..0x00CCF36C`), and resumes through
`0x00CF4230` (`0x00CCF4BF`). When the status is again 1 it skips completion
(`0x00CCF558..0x00CCF55F`). Otherwise it delivers results to the receivers
saved at X `+0xFC` (`0x00CCF590..0x00CCF64C`) and calls `0x00CCE8E0`
(`0x00CCF6EA`). An error record from the resume goes to the same three
reporters as on the first call (`0x00CCF4F4`, `0x00CCF51F`, `0x00CCF54A`) and
ends with byte `+0x13C` set (`0x00CCF749`).

## The cancel checker

STATIC. The vftable at `0x0110E504` has three slots. The dword before it,
`0x0110E500`, points at the RTTI locator `0x0119E1C0`, and
[the linked page](restrict-yield-function.md#who-reaches-the-guard) gives the
class name `.?AVCancelResumeChecker@?A0x19db9ab0@@`.

| Slot | Target | Body |
| --- | --- | --- |
| 0 | `0x0070A9F0` | Stores vftable `0x00FD4F5C` and frees the object when bit 0 of the argument is set |
| 1 | `0x00CCFCE0` | Copies the dword at `0x0130CED0` (2) to the output pointer, `ret 0xC` |
| 2 | `0x00A72A20` | `ret 0xC` |

The object is 4 bytes, the vftable alone (`0x00CCD58D..0x00CCD59D`,
`0x00CCD5DD..0x00CCD5E9`). The scan finds `0x0110E504` as an operand at those
two stores only, both in `0x00CCD560`.

STATIC, `0x00CCD560`. ECX is X.

- X `+0xE8` is zero: it allocates the checker and calls `0x00CCD390` with the
  checker and flag 1 (`0x00CCD5A9..0x00CCD5C6`). Flag 1 takes the branch at
  `0x00CCD3DE` past the state compare and the `YieldLua,639` raise. The
  thread is queued on M `+0x20` and the checker stored.
- X `+0xE8` is nonzero: it allocates the checker, releases the old checker
  through slot 0 with argument 1 and stores the new one
  (`0x00CCD5DD..0x00CCD60B`). `0x00CCD390` is not called, so the thread is not
  queued again.

Neither arm runs the yield guard. So every cancel that reaches `0x00CCD560`
bypasses the guard, whatever the state byte holds.

### Routes into the installer

STATIC. `0x00CCD560` has three `rel32` references.

| Reference | Route | Gate before it |
| --- | --- | --- |
| `0x00CD09B1` (jump) | `0x00CD09A0` on a pair | `0x00CCD340`: a record in the X `+0xDC/+0xE0` range |
| `0x00CD2623` (jump) | `0x00CD2620`, which loads the thread from receiver `+0x04` | None. `0x00CD2620` has no `rel32` caller and no absolute reference |
| `0x00CF0CA8` (call) | The table arm of `0x00CF0B90`, on [the scheduler release page](../actor/chara-scheduler-release.md#owned-threads-are-marked-killed) | `0x00CCD340` |

`0x00CD09A0` has 11 `rel32` call sites. Each obtains its pair through
`0x00CC7AD0` first, so the cancel passes through the hand-out of
`0x00CF1060` and its byte stores.

| Site | Routine | Pair source | Record |
| --- | --- | --- | --- |
| `0x006DC925` | `0x006DC8B0` | Kind `0x32`, type 0 (`0x006DC901`) | This page, after a true `0x00CD0980` |
| `0x00893636` | `0x008935B0` | `0x006DE1E0`, kind `0xCA` (`0x00893625`) | [Selector 4](../event/event-cancel-routes.md#selector-4) |
| `0x0089373B` | `0x00893660` | `0x006DE1E0`, kind `0xCA` (`0x008936E8`), or `0x006DE170`, kind `0xC9` (`0x0089372E`), by the branch at `0x008936D9` | [EndEvent selector](../event/server-order-talk-admission.md#endevent-selector) |
| `0x008938A2` | `0x00893800` | `0x006DE1E0`, kind `0xCA` (`0x00893891`) | [Selector 5](../event/event-cancel-routes.md#selector-5) |
| `0x008945F5` | `0x00894520` | `0x006DE170`, `0x006DE1E0` or `0x006DE2D0` by the caller's thread word (`0x00894566`, `0x0089458B`, `0x008945E4`) | [Break natives](../event/npc-break-natives.md#what-the-natives-do) |
| `0x00894783` | `0x00894630` | `0x006DE170`, kind `0xC9` (`0x00894765`), after a true `0x00CD0980` | [Command admission state](command-admission-state.md) |
| `0x0089496E` | `0x00894800`, on the branch from `0x00894873` to `0x00894950` | `0x006DE170`, kind `0xC9` (`0x0089495D`) | [Command admission state](command-admission-state.md) |
| `0x00894A68` | `0x008949A0` | `0x006DE2D0` (`0x00894A57`) | [Command admission state](command-admission-state.md) |
| `0x00894CDE` | `0x00894BC0` | `0x006DE170`, kind `0xC9` (`0x00894CA8`), after a true `0x00CD0980` | [Effect of the cancel](../event/npc-break-natives.md#effect-of-the-cancel) |
| `0x00895745` | `0x008955C0` | `0x006DE2D0` (`0x00895737`) | [End request](command-admission-records.md#end-request) |
| `0x00896BA5` | `0x00896AF0` | `0x006DEDA0`, kind `0x12D` (`0x00896B95`) | [Command admission records](command-admission-records.md) |

None of the 11 sites goes through `0x00CD2620`.

INFERRED: a cancel for a kind with no cached thread constructs a thread,
finds no record on it and does nothing more. The basis is the create branch
of `0x00CF1060` and the `0x00CCD340` gate. The constructed thread stays in
the cache until something evicts it.

### What a cancel does to the thread

STATIC. When a walk polls the thread under the table above, the loop
receives 2 from the checker, erases the queue entry (`0x00CF1D03`) and calls
`0x00CCE1C0`. That routine releases the
checker and clears X `+0xE8` (`0x00CCE1E8..0x00CCE1FC`), calls `0x00CCDED0`,
calls `0x00D01130` on X `+0xD4` (`0x00CCE211`), calls `0x00CCD910` with
argument 1
(`0x00CCE216..0x00CCE21A`), calls `0x00CE26C0` for a thread with an owner and
kind word `0xFFFE` (`0x00CCE22A..0x00CCE23E`, on
[the linked page](../resource/attribute-resource-and-scene-binding.md#initialization-completion-and-record-insertion))
and, for a thread with an owner, calls `0x00CF0D20` (`0x00CCE2B7`). Its own
body has no call to the resume wrapper `0x00CF4230`.

The listener route from that `0x00CCD910` call to `PlayerManager` is on
[the admission page](../event/server-order-talk-admission.md#endevent-selector).

INFERRED: the Lua code after the wait in a cancelled handler never runs. The
basis is that `0x00CCF290`, the routine the loop uses to resume a queued
thread, is not on this path, and that `0x00CF0D20` marks the thread killed
through `0x00CCDBC0`.
A cancel on the second arm, where a checker was already installed, depends on
the thread still being queued from the earlier `YieldLua`.

INFERRED: a cancel installed on a thread that is running, not suspended,
takes effect when the trampoline next returns from a native. The first arm
queues the thread but does not yield it. The basis is the
`0x00CCD340` gate, which is true for a thread with an invocation in progress
whether or not it has yielded. This case was not traced to a caller.

## The loader call to YieldLua

[Require reentry](require-reentry.md#test-before-any-load) records the loader
`0x00D0CFB0`, its one direct caller `0x00D08CC9` and the three return values.
This page adds the thread and the flag of its `YieldLua` call.

STATIC, `0x00D0D35E..0x00D0D3BE`. The loader takes M from the engine, maps
the Lua state argument to a thread through `0x00CF0AA0` (`0x00D0D36B`), calls
`0x00CCDE40` on that thread (`0x00D0D38B`) and calls `0x00CCD390` on it with
the 0x78 byte record built by `0x00D0BB10` as the checker and flag 0
(`0x00D0D3A1..0x00D0D3BE`). The record vftable is `0x0110F1AC`
(`0x00D0BB54`), the `LpbLoader::ResumeChecker` of the linked page. The loader
then returns 0 (`0x00D0D436`) and the native reaches its yield at
`0x00D08DCF`. The earlier exit at `0x00D0D2F0..0x00D0D359` returns 1 with no
`YieldLua` call when record byte `+0x74` is set and loader dwords `+0xE8` and
`+0xC8` are zero.

INFERRED: because the flag is 0, a `require` that needs this path on a thread
whose state byte is not the accepted value raises the `YieldLua,639` error.
The thread at M `+0x2C` that `0x00CC7A90` uses carries state 1, as
[the state byte](lua-callback-dispatcher.md#the-state-byte) records, and
`0x00CF0AA0` returns that thread for the main Lua state (`0x00CF0AD4`, on
[the reuse page](../resource/attribute-resource-and-scene-binding.md#script-instance-handle-and-thread-reuse)).
Which callbacks reach a fetching `require` there was not traced.

## Null read in 0x00CD7A50

[The list userdata page](luacontrol-list-userdata.md#__index) records that
`0x00CD7A53..0x00CD7A60` load the instance argument and call `0x00CDE4C0`,
which reads `[instance+8]` with no null test. Nothing is added here beyond
the confirmation that `0x00CDE4C0` is `mov ecx, [ecx+8]` followed by a store
through its argument (`0x00CDE4C0..0x00CDE4C9`), and that `0x00CD7A30`
returns 0 for a null control (`0x00CD7A34..0x00CD7A3A`), which is one source
of a null instance for a caller that forwards the result unchecked.

## Open

- The purpose of thread byte `+0x139`. It is written from the type and has no
  reader in the swept range.
- The role of `0x00CF16E0` and of its callee `0x00CF0F60`, which select
  threads by byte `+0x13A` and kind word.
- Whether any flow issues a callback request on a thread whose status is
  already 1, and so meets the silent drop in `0x00CCEE30`. The `0xC9` and
  `0xCA` requests through `0x00CD0940` do not test `0x00CD0980` in the
  wrappers `0x006DE170` and `0x006DE1E0`. Their callers were not traced for
  an earlier test.
- Whether a caller of `0x006DE250` or `0x006DEE10` bounds the number of busy
  kinds. The scan loop itself has no upper bound.
- Callers of `0x00CC9470` and `0x00CD2620`. Neither has a `rel32` or absolute
  reference.
- How a wait native makes the executor `0x00D19B70` return a negative count.
- Whether the two other `rel32` callers of the resume wrapper `0x00CF4230`
  outside `0x00CCFFE0`, `0x00CCEBCA` and `0x00D0C259`, can resume a thread
  that is queued on M `+0x20`.
- Whether `0x00CCDED0`, `0x00D01130` or `0x00CCD910`, the callees of
  `0x00CCE1C0`, reach the resume wrapper.
- Other clears of the per-kind cache entry than `0x00CF0D20`, and the full
  body of `0x00CF0D20` before `0x00CF0E00`.
- The callback, if any, behind kinds `0x12D` and `0x12E..0x135`, and the
  word `0x65` at `0x0134BC14`.
- The two other absolute references to the `0xFFFE` kind word,
  `0x00708196` and `0x00708357`.
- Whether a descriptor with type 2 or 4 is filled through a computed
  pointer.
- What the receivers at V `+0x20` are for each caller, and whether a handler
  that waits can still return values to them after the native caller has
  left.
