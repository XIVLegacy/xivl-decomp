# `_restrictYieldFunction` and thread yield restriction

Each client Lua thread carries a one byte yield state. The ActorBase native
`_restrictYieldFunction` moves that byte between two of its three values, and
`LuaThreadImpl::YieldLua` raises a Lua error when a native asks to yield on a
thread whose byte is not the accepted value. This page records the state
values, every writer and reader of the byte, the error text and the points at
which the state returns to the accepted value.

## Input and method

Retail `ffxivgame.exe` 1.23b, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, 15996808
bytes, image base `0x00400000`. Addresses are VAs. `llvm-objdump -d -M intel`
disassembled the cited ranges. A Python byte scan of the image, mapped through
the PE section table, read the data bytes, strings, vftable words and RTTI
names, and found `rel32` calls and absolute operands. That scan does not see
calls through registers or stores through a pointer. `zword` rendered
`0x00CF1A10` as a lead that the disassembly then confirmed. Tiers are STATIC
(instructions or data), INFERRED and UNPROVED. No client ran.

The sibling record
[Yield and resume](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/scheduler-item-native-contract.md#yield-and-resume)
already states the body `0x0078BFC0`, the two writers `0x00CD27B0` and
`0x00CD2830`, the wrapper `0x00CD2860` and the guard compare in `0x00CCD390`.
Its manifest `xivl-client-structs:manifests/scheduler_item_native_call_contract.json`
adds the registrar `0x0072E200`, the callback `0x006DBD20` and the bool read
through `0x0071BA00`. In this repository
[the state byte](lua-callback-dispatcher.md#the-state-byte) records the
constructor store, the `0x00CF09C0` store and the three accessors,
[native argument failure routes](native-argument-failure-routes.md) records
the typed readers, `0x00CCA730` and the call sites of `0x00CF38A0`, and
[require reentry](require-reentry.md#test-before-any-load) records the raise
below `0x00CF38A0`. This page does not repeat those derivations. It adds what
they leave untraced.

## Verdict

| Claim | Tier |
| --- | --- |
| The state is the byte at `+0x138` of the 0x140 byte thread implementation object. Every store to it copies one of three data bytes, `0x01377FBA`, `0x0130D424` (image value 1) or `0x0130D425` (image value 2). | STATIC |
| The byte at `0x01377FBA` is 0 at run time, so the state values are 0, 1 and 2. | INFERRED, zero fill and no store by absolute operand |
| The byte at `0x01377FBA` is the accepted value. The byte at `0x0130D424` is assigned by thread type when a thread is handed out and to the `+0x2C` thread of the holder. The byte at `0x0130D425` is stored only by `0x00CD27B0`, whose one `rel32` caller is the true arm of the `_restrictYieldFunction` body. | STATIC |
| `_restrictYieldFunction(true)` changes the accepted state to 2 and leaves any other state unchanged. | STATIC |
| `_restrictYieldFunction(false)` stores the accepted byte on any state other than 1. On state 1 it leaves the byte and tail-jumps to `0x00CD63F0`, which calls slot `+0xDC` of its receiver. | STATIC |
| That receiver is an `ErrorHandler`. Slot `+0xDC` is a bare return in all three `ErrorHandler` vftables. | STATIC for the slot contents, INFERRED for the receiver |
| A non-bool argument makes the reader `0x0071BA00` call `0x00CCA730`, the `invalid argument` raise. The false arm follows only if that call returns. | STATIC for the call, the non-return is INFERRED on the linked page |
| A yield request with flag 0 on a thread whose state differs from the accepted byte pushes the text `Component::Lua::GameEngine::LuaThreadImpl::YieldLua,639` and calls `0x00CF38A0`, which sets a registry entry keyed by the Lua state pointer and calls the Lua error routine. | STATIC |
| The raise does not return to `YieldLua`, so no checker is stored. | INFERRED |
| The wrapper `0x00CD2860`, which has 27 `rel32` call sites, and the call at `0x00D0D3BE` pass flag 0. `0x00CCD560` passes flag 1 and skips the guard. | STATIC |
| `0x00CD27D0`, the one routine that reads the state and returns it, has two `rel32` callers, both in the `_createActor` callback. | STATIC for `rel32` callers |
| No byte operand at displacement `0x138` stores to the state outside `0x00CD27B0`, `0x00CD2830`, the constructor, `0x00CF09C0`, `0x00CF1A10` and the hand-out routine `0x00CF1060`. | STATIC for the swept range |
| A thread cached by the `_onLoop` record keeps state 2 across calls. | INFERRED |
| The decoded script corpus calls `_restrictYieldFunction`. | UNPROVED, no call site found |

## State byte and its three values

STATIC. Three data bytes name the values. The byte at `0x01377FBA` lies past
the raw data of `.data` (zero fill) and is the accepted value. INFERRED: it
is 0 at run time, since no instruction stores to it by absolute operand. The
byte at `0x0130D424` is 1 and the byte at `0x0130D425` is 2. The image holds six
absolute references to `0x01377FBA`, four to `0x0130D424` and one to
`0x0130D425`. All of them load the byte, except `0x00CF1553` and `0x00CF155A`,
which load an address that `0x00CF155F` reads through. None stores to these
three bytes.

The thread implementation constructor `0x00CCE2D0` stores the accepted byte at
`+0x138` (`0x00CCE40B..0x00CCE410`) and clears `+0x139` to `+0x13E`. Its four
`rel32` call sites each follow an allocation of 0x140 bytes (`0x00CF0A15`,
`0x00CF1417`, `0x00CF1AA0`, `0x00CF1ADE`).

A linear disassembly sweep of `0x00CC0000..0x00D20000` for byte operands with
displacement `0x138` off a non-stack register finds these and no others. The
sweep does not see a store through a computed pointer. The one instruction in
the range that takes the address of thread `+0x138` is the `lea` at
`0x00CCE549`, whose callee `0x00CFFB00` is a bare `ret`.

| Site | Access |
| --- | --- |
| `0x00CCD3E0` | read, guard in `YieldLua` |
| `0x00CCE410` | write 0, constructor |
| `0x00CD27B3`, `0x00CD27C7` | read, write 2 (`0x00CD27B0`) |
| `0x00CD27D3` | read (`0x00CD27D0`) |
| `0x00CD2833`, `0x00CD2855` | read, write 0 (`0x00CD2830`) |
| `0x00CF0A7B` | write 1, routine `0x00CF09C0` |
| `0x00CF1561` | write 0 or 1, routine `0x00CF1060` |
| `0x00CF1B32` | write 1, routine `0x00CF1A10` |

## Assignment by thread type

STATIC. `0x00CF1A10` constructs the holder object that its one `rel32` caller
stores at `+0x1C0` of another object (`0x00CD8BC1`, `0x00CD8BF9`). It builds
two thread implementations, stores them at `+0x2C` and `+0x30`, copies `+0x2C`
to `+0x34` and copies the byte at `0x0130D424` to the state of the `+0x2C`
thread (`0x00CF1B1C..0x00CF1B32`). `0x00CF09C0` replaces the `+0x2C` thread
and copies the same byte again (`0x00CF0A71..0x00CF0A7B`).

`0x00CF1060` hands out a thread for a descriptor passed as its second stack
argument. It compares the dword at descriptor `+0x04` with the dwords at
`0x01377ED0`, `0x0130CEE8` (1) and `0x0130CEF0` (3). A match stores the
accepted byte, anything else stores the byte at `0x0130D424`
(`0x00CF1538..0x00CF1561`). The same
block sets byte `+0x139` to whether the dword equals the one at `0x01377ED0`.
The block is reached both after a new construction (`0x00CF1469`) and when the
lookup `0x00CF0AA0` returns an existing thread (`0x00CF1304`), so each hand-out
rewrites the state.

The static initialisers at `0x00F2CFE0`, `0x00F2D010` and `0x00F2D040` fill
three descriptors.

| Descriptor | Word `+0x00` | Type dword `+0x04` | Pushed at |
| --- | --- | --- | --- |
| `0x01377ED8` | `0xFFFE` | copy of `0x01377ED0` | `0x00CDE1D1` for the `0x00CF1060` call at `0x00CDE1D7`, and `0x0078BC0A` for the `0x00CC7AD0` call at `0x0078BC17` |
| `0x01377EE0` | `0xFFFB` | 1 | `0x008A4BD9` for the `0x00CC7AD0` call at `0x008A4BE6`, caller not traced |
| `0x01377EE8` | `0xFFFD` | 3 | `0x00CE185C` for the `0x00CF1060` call at `0x00CE1862`, the `_onLoop` call of the [interval scheduler](loop-interval-scheduler.md#the-call) |

`0x00CC7AD0` forwards its third stack argument as the descriptor of its
`0x00CF1060` call (`0x00CC7AD1`, `0x00CC7AE7`, `0x00CC7AF9`). The
`0x0078BC17` call is recorded in
[initialization completion and record insertion](../resource/attribute-resource-and-scene-binding.md#initialization-completion-and-record-insertion).

INFERRED: `0x01377ED0` holds 0. It lies in the zero fill and no instruction
stores to it with an absolute operand. Five sites push its address
(`0x006DC8DB`, `0x006DDBE5`, `0x006DDC9B`, `0x006DDCFB`, `0x006FD7C3`), each
as the second stack argument of `0x00CD0A40`, which only loads the dword
through it (`0x00CD0A49..0x00CD0A52`). On that reading types 0, 1 and 3 start
in the accepted state and every other type starts in state 1, as do the
threads at `+0x2C` of the holder.

INFERRED: state 1 means the thread kind may never yield, and state 2 means a
script asked for the same refusal on a thread that otherwise may yield.

## The native

STATIC. The registrar `0x0072E200` loads the callback `0x006DBD20`
(`0x0072E237`) and passes it with two type lists to `0x00726300`
(`0x0072E27A`). It passes the result and the name at `0x00FD65F4`
(`_restrictYieldFunction`) to `0x00CCCAD0` (`0x0072E319`). The callback calls
the body `0x0078BFC0` with its one stack argument (`0x006DBD5B`). The body
calls no push routine. It reads cell 0 through `0x0071BA00` and tests the
returned byte (`0x0078BFF5`). Both arms take `ECX` from the dword at `+0x08`
of that argument, and both routines read the thread implementation from
receiver `+0x04`.

- Nonzero: `0x00CD27B0` (`0x0078BFFD`, its one `rel32` caller). When the state
  equals the accepted byte it stores the byte at `0x0130D425`. Otherwise it
  returns with the state unchanged.
- Zero: `0x00CD2830` (`0x0078C008`, its one `rel32` caller). When the state
  equals the byte at `0x0130D424` it tail-jumps to `0x00CD63F0` with `ECX` set
  to the dword at `+0x1CC` of the object at receiver `+0x08`. Otherwise it
  stores the accepted byte.

`0x0071BA00` returns the dword at cell `+0x08` only when the cell tag byte at
`+0x0C` is 2. For any other tag it calls `0x00CCA730` (`0x0071BA9D`) and then
returns the address of the static byte `0x0134B470`, which the same routine
clears on first use (`0x0071BA3F`). `0x00CCA730` raises
`invalid argument: <n>, <name>` through `0x00CF38A0`, as recorded in
[native argument failure routes](native-argument-failure-routes.md#typed-cell-readers-and-0x00cca730).
That page holds as INFERRED that the call does not return. The false arm is
therefore reached by a non-bool argument only if it does return, with the
byte at `0x0134B470`, which has no other reference by absolute operand.

The registrar builds the two type lists through `0x0072B440` and `0x00728B70`
before the `0x00726300` call. Their contents are not decoded here.

## The state 1 arm of the false call

STATIC. `0x00CD63F0` builds a string through `0x00CD3410`, passing the dword
at its receiver `+0x04`, and passes the string to slot `+0xDC` of the receiver
(`0x00CD641F..0x00CD643A`). `0x00CD3410` loops over levels 0 to 15
(`0x00CD3480..0x00CD34E3`). For each it calls `0x00DCFF30` through the thunk
`0x00CF3C00`. `0x00DCFF30` queries the level with the option string `Sl` at
`0x01131234`. The loop appends the resulting text and stops at the first
level that leaves the string nonempty.

An object with vftable `0x0110E564`,
`.?AVErrorHandler@GameEngine@Lua@Component@@`, is built by `0x00CD37D0` (call
at `0x00CDC65B`) and stored at `+0x1CC` of the constructed object
(`0x00CDC664`). The setter `0x00CD8310` replaces the dword at `+0x1CC` of its
receiver. Slot `+0xDC` is `0x00CD3060`, a bare `ret 4`, in that vftable and
in the vftables `0x00FE0FAC`
(`.?AVErrorHandler@Common@Script@Lua@Application@@`) and `0x00FE0184`
(`.?AVErrorHandler@Client@Script@Lua@Application@@`). The byte scan finds
`0x00CD3060` at exactly those three slots (`0x0110E640`, `0x00FE1088`,
`0x00FE0260`), and `config/ffxivgame.rtti.json` lists no other class named
`ErrorHandler`.

INFERRED: the object at receiver `+0x08` of `0x00CD2830` is the one that
holds this `ErrorHandler` at `+0x1CC`. The instructions of `0x00CD2830` do not
identify it. On that reading `_restrictYieldFunction(false)` on a state 1
thread formats a script position and discards it. STATIC: the state stays 1
on that arm.

## What a yield request does on a restricted thread

STATIC. `0x00CCD390` takes a resume checker and a flag byte. With the flag
zero and the state different from the accepted byte it runs
`0x00CCD3EE..0x00CCD420`.

1. It formats `%s,%i` (`0x0110E480`) into a 0x400 byte buffer with the literal
   `Component::Lua::GameEngine::LuaThreadImpl::YieldLua` (`0x0110E44C`) and
   the number `0x27F`. The text is
   `Component::Lua::GameEngine::LuaThreadImpl::YieldLua,639`.
2. `0x00CF3360` pushes that text on the Lua stack through `0x00DCE1F0`.
3. `0x00CF38A0` pushes the Lua state pointer through `0x00DCE380` (type tag
   2), pushes the value 1 through `0x00DCE360` (type tag 1), calls
   `0x00DCE680` with the index `0xFFFFD8F0` (-10000) and calls `0x00DCEBC0`.
   That routine calls `0x00DD1E60`, which tests the dword at state `+0x74`.
   [Require reentry](require-reentry.md#test-before-any-load) records these
   steps and the throw below them.

The text carries no native name and no state value. Both restricted states
give the same text. The range `0x00CCD3EE..0x00CCD420` calls only the
formatter `0x009D4F83`, `0x00CF3360` and `0x00CF38A0`.

INFERRED: `0x00DCEBC0` is the Lua error raise and does not return, so the
store of the checker at `+0xE8` (`0x00CCD45F`) is not reached and the calling
native is abandoned as a Lua error. The basis is the non-return recorded in
[native argument failure routes](native-argument-failure-routes.md#no-return-to-the-native).
Statically the instructions after the `0x00CF38A0` call fall through to
`0x00CCD425`, the path a request that passes the guard takes.

`0x00CF38A0` is a shared helper with eleven `rel32` call sites, of which
`0x00CCD420` is one, so the registry entry is not specific to the yield
guard.

## Who reaches the guard

STATIC. `0x00CCD390` has three `rel32` callers.

- `0x00CD28A3` in the wrapper `0x00CD2860`, flag 0 (`0x00CD2885`). The
  wrapper has 27 `rel32` call sites.
- `0x00D0D3BE` in `0x00D0CFB0`, flag 0 (`0x00D0D3A1`). `0x00D0CFB0` is the
  loader that [require reentry](require-reentry.md#test-before-any-load)
  records. This call is not traced further here.
- `0x00CCD5C6` in `0x00CCD560`, flag 1 (`0x00CCD5A9`). This routine allocates
  a 4 byte checker with vftable `0x0110E504`,
  `.?AVCancelResumeChecker@?A0x19db9ab0@@`. When the dword at `+0xE8` is zero
  it calls `YieldLua` and the guard is skipped. Otherwise it replaces the
  checker directly at `+0xE8` (`0x00CCD5DD..0x00CCD60B`). It is reached by
  the tail jumps at `0x00CD2623` and `0x00CD09B1` and the call at
  `0x00CF0CA8`.

The wrapper call sites are `0x006E17B7`, `0x006E1C25`, `0x006E1CFD`,
`0x006E31FA`, `0x006E385E`, `0x006E4C1D`, `0x006E57E8`, `0x006E5CA0`,
`0x006E5F9D`, `0x006E6D55`, `0x006E764A`, `0x006E8C5A`, `0x006E99FA`,
`0x006EC9A1`, `0x006ECF51`, `0x006F0A8C`, `0x006F0BF1`, `0x006F0D52`,
`0x006F1298`, `0x006F2913`, `0x006FB948`, `0x00702DB8`, `0x00709970`,
`0x00709BB2`, `0x00773D24`, `0x0078BF9B` and `0x0078CDE1`. `0x0078BF9B` is in
the `_wait` body `0x0078BED0`. The `xivl-client-structs` native contract
manifests list callbacks whose entry precedes some of these sites for
`_waitForTurning`, `_waitForItemSearchWidget`, `_waitForCameraTutorial`,
`_loadForm`, `_waitForCharaSchedulerFinished`, `_waitForTargetTutorial`,
`_waitForCharaSchedulerTutorialFinished`, `_loadTextDataPermanently`,
`_transformIntoChocobo`, `_appendMessagePool`, `_loadKeyTemporarily`,
`_loadKeySemipermanently`, `_loadAllKeyPermanently`, `_replay`,
`_preloadItemSpreadSheetContainer`, `_play` and `_createActor`. The pairing of
a site with a name was made by nearest preceding entry and is INFERRED.

The one routine that reads the state and returns it is `0x00CD27D0`, which
returns whether the state equals the accepted byte. Its two `rel32` callers
are `0x00709864` and `0x00709AA6`. Both lie in the callback `0x00709640`,
which the registrar at `0x00757387` pairs with the name `_createActor`
(`0x00FD85DC`). A false result skips a block (`0x00709871..0x00709906` at the
first site) and both paths then reach the wrapper call (`0x00709970`). The
role of the skipped block is not traced.

INFERRED: the other wrapper call sites do not test the state before the
request, so on a restricted thread each ends in the error above. The basis is
that `0x00CD27D0` has no other `rel32` caller. The sites were not traced one
by one.

## When the restriction ends

STATIC. State 2 is replaced in three ways.

- `_restrictYieldFunction(false)` stores the accepted byte (`0x00CD2855`).
- `0x00CF1060` rewrites the state by thread type each time it hands the
  thread out (`0x00CF1561`).
- A new thread implementation starts at the accepted byte (`0x00CCE410`).

The sweep above finds no other store to the byte in
`0x00CC0000..0x00D20000`. The guard range `0x00CCD3EE..0x00CCD420` holds no
store to it.

STATIC. `0x00CE1840` calls `0x00CF1060` only when the record dword at `+0x10`
is zero (`0x00CE1849..0x00CE1862`), and stores the returned thread there when
its byte `+0x13A` is zero (`0x00CE1867..0x00CE1870`). INFERRED: a thread
cached there keeps state 2 from one `_onLoop` call to the next until a script
passes false.

## Open

- UNPROVED: any script use. `xivl-client-scripts:lua/napi_index.json` does
  not contain the name `_restrictYieldFunction`, and the scheduler item
  manifest of `xivl-client-structs` notes no corpus call site for it.
- The two type lists the registrar builds (`0x0072B440`, `0x00728B70`) are
  not decoded, so the declared argument and return codes are not stated here.
- Whether the false arm is ever reached with a non-bool argument, which
  requires `0x00CCA730` to return.
- Whether anything stores to `0x01377FBA`, `0x01377ED0` or `0x0134B470`
  through a computed pointer.
- Whether the object at receiver `+0x08` of `0x00CD2830` is the one that holds
  an `ErrorHandler` at `+0x1CC`.
- Thread types other than 0, 1 and 3, and which callers of `0x00CC7AD0` pass
  them. `0x00CC7AD0` takes the descriptor as its third stack argument and the
  first `0x00CF1060` argument from `0x00CD7A30`.
- The caller of the `0x00CC7AD0` call at `0x008A4BE6`, which uses the type 1
  descriptor.
- The reader of the registry entry keyed by the Lua state pointer, and what
  the engine does with the error text after the raise.
- Which flow reaches the flag 0 `YieldLua` call at `0x00D0D3BE` in
  `0x00D0CFB0`.
- The block in `_createActor` that the `0x00CD27D0` test selects.
- Which of the 27 wrapper call sites belongs to which native, beyond `_wait`
  and `_createActor`.
- Indirect callers of `0x00CD27B0`, `0x00CD27D0`, `0x00CD2830` and
  `0x00CD2860`.
