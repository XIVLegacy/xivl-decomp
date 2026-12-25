# Lua callback dispatcher 0x00CC7A90

`0x00CC7A90` is the native entry most client code uses to raise a named Lua
callback such as `_onInit` or `_onTouch` on a script object. This page records
its parameters, the thread it runs the handler on, what it does when the
handler yields, fails or is missing, and what its callers do with it.

The short form: the handler runs inline on the thread held at M `+0x2C`. The
traced routines store no request for later. A handler that returns normally has
finished before `0x00CC7A90` returns. A handler that yields or raises is not
resumed by this path. The dispatcher discards that thread and installs a fresh
one before it returns. A missing handler is dropped without a visible report.

## Input and method

Retail `ffxivgame.exe` 1.23b, 15,996,808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs.

`llvm-objdump -d --x86-asm-syntax=intel` over the cited ranges produced every
instruction claim. A Python read of the PE section table and file bytes
produced the string literals, the image values of `.data` cells and the scan
for `rel32` calls and data pointers to `0x00CC7A90`. That scan does not see
calls through registers. `zword` pseudocode was used as a lead only. Vtable
slot targets come from
[`ffxivgame.vtable_slots.jsonl`](../../config/ffxivgame.vtable_slots.jsonl).
No client ran.

Tiers: STATIC is an instruction or data read. INFERRED is a conclusion drawn
from STATIC items and named in the text. UNPROVED is not established.

Terms. C is the cell passed in ECX, whose first dword is the engine. M is the
object at engine `+0x1C0`, called the script manager here as a working name.
T is the thread object at M `+0x2C`. E is the script entry the receiver
resolves to. H is the error handler at engine `+0x1CC`. V is the value collection described in
[the operator vector](../event/event-base-callback-arguments.md#operator-vector).

## Verdict

| Claim | Tier |
| --- | --- |
| `0x00CC7A90` is `thiscall` with three stack arguments (receiver X, name, V) and `ret 0xC` | STATIC |
| It always uses T = `[M+0x2C]` and creates no thread for the call | STATIC |
| The handler is entered inline through `0x00CCF7D0 -> 0x00CCECB0 -> 0x00CCFFE0` | STATIC |
| No path stores the request for a later tick. The bodies of those four routines hold no such store. Their callees were not all traced | INFERRED |
| With no `0x3C`-byte record in the T `+0xDC/+0xE0` range the VM entry is the resume wrapper `0x00CF4230`. With one or more it is the protected call wrapper `0x00CF4010` | STATIC |
| A thread status of 1 after the VM entry makes `0x00CCECB0` return 0, the same value it returns for an error | STATIC |
| On that value `0x00CCF7D0` notifies listeners with phase 0 and, when T is still `[M+0x2C]`, destroys T and stores a new thread at M `+0x2C` | STATIC |
| A handler that yields on the resume arm is therefore unfinished when `0x00CC7A90` returns, and is never resumed | INFERRED |
| The replacement thread carries state byte 1 at `+0x138`, the value the wait natives treat as not accepted | STATIC for the store, INFERRED for the purpose |
| A Lua error is caught by the wrapper, reported through H and sets H byte `+8`, which blocks every later dispatch while it stays set | STATIC |
| A name that does not resolve to a Lua function calls an H slot that is a bare `ret 8` in the three cataloged handler vtables. No call is made and the reporting routine stores nothing to H in its own body | STATIC |
| `0x00CC7A90` sets no EAX value of its own. The five sampled callers do not read EAX | STATIC |
| Results reach the caller only through receivers held in V | STATIC for the call, INFERRED for the role |
| Whether any shipped handler reaches a yield on T | UNPROVED |

## The wrapper

STATIC, `0x00CC7A90..0x00CC7AC5`. ECX is C. The body loads M from
`[[C]+0x1C0]` (`0x00CC7A93`, `0x00CC7A95`) and T through `0x00CF0910`, which is
`mov eax, [ecx+0x2C]` and `ret`. It resolves stack argument 1 through
`0x00CD7A30` on the engine (`0x00CC7AB4`) and calls `0x00CCF7D0` with ECX = T
and the stack arguments (E, argument 2, argument 3) (`0x00CC7ABC`). It then
pops two registers and returns with `ret 0xC`. EAX is whatever `0x00CCF7D0`
left, and that routine sets no result before its epilogue at `0x00CCF936`.

STATIC. `0x00CD7A30` returns 0 for a null X. It returns the pointer P stored
at engine `+0x1BC` when X equals `[P]`. Otherwise it returns `[X+4]`
(`0x00CD7A30..0x00CD7A4A`).

STATIC. `0x00CCF7D0` reads byte `[E+0x7F]` at `0x00CCF811` with no null test on
E. The only earlier exit is the H byte gate. A null E with a clear H byte
therefore reads address `0x7F`. E is null for a null X and for an X whose
dword `+4` is zero.

The neighbour at `0x00CC7AD0` is a different entry. It obtains a thread through
`0x00CF1060` on M (`0x00CC7AF9`) and calls `0x00CD09E0`. It is outside this
page.

## Admission and lookup

The three gates of `0x00CCF7D0` are recorded in
[gates on the invocation](work-nesting-arrays.md#gates-on-the-invocation). The
lookup `0x00CCCD80`, which leaves the function and the receiver table on T's
stack, is recorded in
[function, binding value and supplied frame](delegate-command-producer.md#function-binding-value-and-supplied-frame).
The Lua side of a reflective call is in
[the call alias](lua-call-function-bridge.md#embedded-implementation). This
page adds the frame around them.

STATIC, `0x00CCF824..0x00CCF872`.

- `0x00CF08F0` stores its argument at M `+0x38` and returns 1 when that dword
  is zero or the argument is zero. Otherwise it returns 0 and stores nothing
  (`0x00CF08F0..0x00CF0908`). It is called with E at `0x00CCF82D`. A 1 is
  undone at `0x00CCF900..0x00CCF904` by the same routine with argument 0.
  INFERRED: M `+0x38` names the entry of the outermost dispatch in progress.
- The stack height of T's Lua state is read before the lookup
  (`0x00CCF83B`, `0x00CF34C0 -> 0x00DCDAF0`) and written back after the call
  (`0x00CCF872`, `0x00CF33E0 -> 0x00DCDB00`). The write is unconditional. It
  runs after a yield as well.
- A result byte starts at 1 (`0x00CCF84C`). It lives in the low byte of the
  stack slot of argument 1, after E was copied to EDI. It is replaced by the
  result of `0x00CCECB0` only when `0x00CCCD80` returned true
  (`0x00CCF856..0x00CCF867`). The byte selects the failure path below when it
  is 0.

### Missing callback

STATIC. `0x00CCCD80` tests the looked up value with `0x00CF37C0`, which
compares the Lua type with 6 (`0x00CCCE72`, `0x00CF37D2`). For any other type
it drops three stack values (`0x00CCCE81`, `0x00CCCE83`), joins the entry name,
the literal `:` (`0x0110E388`) and the callback name, and passes the text to
`0x00CD5960` on H (`0x00CCCF03`). `0x00CD5960` formats through `0x00CD3510`
and `0x00CD3410` with the dword at H `+4`, calls H vtable `+0x94`
(`0x00CD59C5`, `0x00CD59D5`) and has no store to H in its own body. Slot 37 of
the three cataloged handler vtables,
`Component::Lua::GameEngine::ErrorHandler` (`0x0110E564`),
`Application::Lua::Script::Client::ErrorHandler` (`0x00FE0184`) and
`Application::Lua::Script::Common::ErrorHandler` (`0x00FE0FAC`), is
`0x00CD2F40`, a bare `ret 8`. `0x00CCCD80` then returns 0 (`0x00CCCF54`).

So the result byte stays 1, the VM is not entered and T is kept. INFERRED: H
byte `+8` stays clear, because the two formatting helpers receive H `+4` and
not H. They were not traced.

STATIC. The other refusal in `0x00CCCD80` is the tentative arm. When
`0x00CE1BB0` returns true for E and the callback name differs from the string
at engine `+0xC4` (`0x00CCCCA0`, compare at `0x00CCCDEE`), it calls
`0x00CD6330` on H and returns 0 (`0x00CCCF58..0x00CCCF67`). `0x00CD6330` calls
H vtable `+0xD8` (`0x00CD6395`), and slot 54 of the three vtables is
`0x00CD3050`, a bare `ret 8`. When the names match, E byte `+0x7E` is cleared
(`0x00CCCE16`) and the lookup proceeds.

## The call

STATIC, `0x00CCECB0`.

- It saves M `+0x34` on entry (`0x00CCECE6`) and passes the saved value to
  `0x00CF0920` on every exit (`0x00CCEE06`). `0x00CF0920` stores a nonzero
  argument at M `+0x34` and stores `[M+0x2C]` there for a zero argument
  (`0x00CF0920..0x00CF092B`).
- It stores `0xFFFFFFFF` at T `+0x11C` (`0x00CCED0D`).
- It counts the `0x3C`-byte records between T `+0xDC` and T `+0xE0`
  (`0x00CCED13..0x00CCED39`, division by 60 through the constant
  `0x88888889`). The mode byte passed to `0x00CCFFE0` is 1 when the count is
  not zero (`0x00CCED3B..0x00CCED41`).
- `0x00CCFFE0` walks V through `0x00CCFA70` with callback `0x00CCFF60`
  (`0x00CD003D..0x00CD004D`) and enters `0x00CF4010` for mode 1 (`0x00CD009C`)
  or `0x00CF4230` for mode 0 (`0x00CD00AB`). The argument count is the counter
  that walk leaves plus one (`0x00CD0052..0x00CD0059`). The linked page below
  records the walk as the push of the V operands.

The wrappers, their VM routines and the fiber switch are recorded in
[the supplied frame table](delegate-command-producer.md#function-binding-value-and-supplied-frame)
and in
[the threads the locks run on](../net/target-lock-decide-senders.md#the-threads-the-locks-run-on).
`0x00CF4010` calls `0x00DCE900` with its own second argument as the result
count, which `0x00CCFFE0` passes as `-1` (`0x00CD0097`), and with error
function 0 (`0x00CF4098..0x00CF409D`). `0x00CF4230` calls `0x00DCFD30` with the
argument count only (`0x00CF42B1..0x00CF42B3`). Both wrappers first compare the
C entry of the function slot with `0x00D07F90` and, on a match, drop the
function and the arguments and return with an empty error record
(`0x00CF4063..0x00CF408A`, `0x00CF4283..0x00CF42AA`). That bypass is recorded
on the first linked page. On it nothing runs and `0x00CCFFE0` returns 0.

INFERRED: the records at T `+0xDC` are calls already in progress on T. A
dispatch made while T is idle resumes T. A dispatch made from native code that
a handler on T called uses a protected call on the same Lua state. The writer
of those records was not traced.

### Results

STATIC. When `0x00CCFFE0` returned 0, the thread did not yield and the entry
`0x00CE1BB0` result was false, `0x00CCECB0` walks V with `0x00CD0840` and
callback `0x00CCFE80` (`0x00CCED94..0x00CCEDAA`), which forwards each element
to `0x00CFAAE0`. `0x00CCFFE0` prepared T `+0x11C` for that walk: `0xFFFFFFFF`
when the range at V `+0x24/+0x28` is empty, otherwise the argument count plus
one (`0x00CD0056..0x00CD007D`).

STATIC. After the walk a stack index local is compared with the stack height
(`0x00CCEDB6`). When the index is not above the height, `0x00CD4970` is called
on H with T `+0x70` and the difference plus one (`0x00CCEDBC..0x00CCEDDE`), and
the call counts as failed (`0x00CCEDE3`). `0x00CD4970` calls H vtable `+0x30`
(`0x00CD49DA`, `0x00CD49EA`). Slot 12 of the three handler vtables is
`0x00CD2DB0`, a bare `ret 0xC`.

INFERRED: V carries result receivers in the range at `+0x24/+0x28`, the walk
moves returned values into them, and returned values left over after the walk
mark the call failed. `0x00CFAAE0` and the update of the index were not traced.
The caller at `0x00579F12` raises `_getAchievementRate` (`0x00FA6D28`), a name
that asks for a value, which fits that reading.

## Yield, error and the failure path

STATIC. `0x00CF39C0` returns 1 only when the status byte at Lua state `+6`
equals 1 (`0x00CF39C3 -> 0x00DCEAB0`, `0x00CF39C8..0x00CF39D2`). `0x00CCECB0`
tests it straight after `0x00CCFFE0` (`0x00CCED59`). A 1 sets BL to 1 and jumps
past result collection and past `0x00CCE8E0` (`0x00CCED62..0x00CCED64`). The
return value is `BL == 0` (`0x00CCEE0B..0x00CCEE0F`). The outcomes are:

| Outcome | `0x00CCFFE0` | Status 1 | `0x00CCE8E0` called | Returns |
| --- | --- | --- | --- | --- |
| Normal return | 0 | no | yes | 1 |
| Normal return with values left over | 0 | no | yes | 0 |
| Lua error | 1 | no | yes | 0 |
| Yield | 0 | yes | no | 0 |

`0x00CF4230` leaves its error record empty for status 1, because only 2, 4 and
5 build one (`0x00CF42BB..0x00CF42CC`). That is why `0x00CCFFE0` returns 0 for
a yield.

STATIC. On a 0 from `0x00CCECB0`, `0x00CCF7D0` runs `0x00CCF909..0x00CCF931`.

1. `0x00CCD910` on T with phase 0 (`0x00CCF910..0x00CCF914`). It returns at
   once when T `+0x134` is zero (`0x00CCD939..0x00CCD943`). Phase 0 calls
   listener slot 1, as recorded in
   [the error path](delegate-command-producer.md#lua-error-inside-the-called-function).
2. A compare of T with `[M+0x2C]` read again through `0x00CF0910`
   (`0x00CCF919..0x00CCF922`). When they differ the routine exits.
3. `0x00D00770` on T `+0xD4` (`0x00CCF924..0x00CCF92A`), which calls
   `0x00D006A0` on each `0x3C`-byte record of the `+0xDC/+0xE0` range.
4. `0x00CF09C0` on M (`0x00CCF931`).

STATIC, `0x00CF09C0`. It calls `0x00CD7CC0` on the pointer at M `+0x10` and
passes the result to `0x00CF31E0` on M, which copies its first dword to M `+0`
and clears byte M `+5` (`0x00CF09E8..0x00CF0A00`). It allocates `0x140` bytes
(`0x00CF0A15..0x00CF0A1A`) and constructs a thread there with `0x00CCE2D0`
(`0x00CF0A47`), passing M and the pointer at M `+0x10`. The constructor stores
that pointer at thread `+0x0C` (`0x00CCE313`), the field `0x00CCF7D0` reads the
engine from. When the old `[M+0x2C]` is nonnull and differs
from the new object it calls `0x00CCE460` on it and frees it through
`0x009D1B17` (`0x00CF0A56..0x00CF0A69`). It stores the new thread at M `+0x2C`
(`0x00CF0A71`) and copies the byte at `0x0130D424` to new thread `+0x138`
(`0x00CF0A74..0x00CF0A7B`). The image value of that byte is 1.

`0x00CCE460` zeroes the dword that thread `+0x18` points to when that pointer
is nonnull, zeroes `+0x18`, `+0x0C` and `+0x10`, and walks the container at
`+0x120` calling slot 0 with argument 1 on each nonnull object pointer at node
`+0x60` (`0x00CCE48D..0x00CCE504`). INFERRED: it is
the thread destructor.

So a yield and an error take the same exit. No store of T into a list was
found in `0x00CCF7D0` or `0x00CCECB0`. When T is still `[M+0x2C]` it is passed
to `0x00CCE460` and freed before `0x00CC7A90` returns, and the Lua stack height
was already written back at `0x00CCF872`.

INFERRED: the remainder of a handler that yields on the resume arm never runs.
The basis is the destruction above and the absence of any store of T by
`0x00CCF7D0` or `0x00CCECB0`.

INFERRED: on the protected call arm a yield does not come back to
`0x00CCECB0` at once. The basis is the fiber switch recorded on the pages
linked above, which suspends the native frames together with the Lua frames.
The status test would then run when the outer resume completes. This arm was
not traced further.

### The state byte

STATIC. The thread constructor copies the byte at `0x01377FBA` to `+0x138`
(`0x00CCE40B..0x00CCE410`). That cell is in zero fill and has no image value.
`0x00CF09C0` then overwrites it with the byte at `0x0130D424`, image value 1.
`0x00CD27D0`, `0x00CD27B0` and `0x00CD2830` take a receiver whose dword `+4`
is the thread. `0x00CD27D0` returns whether thread `+0x138` equals the byte at
`0x01377FBA`. `0x00CD27B0` writes the byte at `0x0130D425`, image value 2,
only when that compare holds. `0x00CD2830` jumps to `0x00CD63F0` with ECX set
to the dword at `+0x1CC` of the object at receiver `+8` when the state equals
the byte at `0x0130D424` (`0x00CD2830..0x00CD284A`). INFERRED: that object is
the engine and the target is an H reporter.

INFERRED: T is marked as a thread on which a wait is not accepted, so the
yield row above is a guard and not the normal way a handler waits. The
[scheduler item contract](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/scheduler-item-native-contract.md)
records the wait natives that read this byte. Callbacks that may wait are
raised on their own threads, as on the
[`_onLoop` call](loop-interval-scheduler.md#the-call).

### Error reporting

The wrappers, the error record types, the reporters `0x00CD3E70`, `0x00CD3990`
and `0x00CD4080`, the stack trace text, the `0x012D` diagnostic records and
code 40000 are recorded in
[Lua error inside the called function](delegate-command-producer.md#lua-error-inside-the-called-function).
`0x00CCFFE0` is shared by both request routines, so all of it applies to
`0x00CC7A90`. There is no separate message handler: the protected call passes
error function 0 and the text is built after the VM returns.

Two consequences are specific to this entry.

- STATIC. Each reporter sets H byte `+8`, and `0x00CCF7D0` returns at once
  while that byte is nonzero (`0x00CCF7F9..0x00CCF807`). After one reported
  error every later `0x00CC7A90` call is a no-op until the byte is cleared.
- STATIC. An error also takes the failure path above, so T is replaced.
  `0x00CCE8E0` has already called `0x00CCD910` with phase 0
  (`0x00CCE9B1..0x00CCE9B5`) when the `+0xDC/+0xE0` range is empty.

## After the call

STATIC, `0x00CCF877..0x00CCF8F9`, run on every admitted pass whatever the
outcome. `0x00CE16F0` and `0x00CE1710` test the dword at E `+8` against the
cells `0x0130D500` (image value `0x00010009`) and `0x0130D504` (image value
`0x0001000A`). For the first value only, the callback name is compared with
the string at engine `+0xC4`. On a match `0x00CE19B0` adds 1 to the word at
`[E+0x0C]+0x74` (`0x00CCF8D1..0x00CCF8D3`). Otherwise the name is compared
with the string at engine `+0xD4`, and a match calls `0x00CE2880` with E and
the engine (`0x00CCF8DA..0x00CCF8F4`).

Both strings are runtime values. The first is the same string the tentative
arm compares. Which names they hold is UNPROVED. The release of the `_onInit`
holder in
[work arrays of nesting members](work-nesting-arrays.md#release-of-the-_oninit-holder-and-factory-reuse)
is a lead.

## Callers

STATIC. The byte scan finds 88 `rel32` calls to `0x00CC7A90`, no `rel32` jump
and no data pointer. Five were read.

| Call site | Name literal | Receiver |
| --- | --- | --- |
| `0x006F6E66` | `_onInit` (`0x00FD48B8`) | result of `0x00CD2980` |
| `0x00898E6E` | `_onTouch` (`0x01056C40`) | a stack argument of the caller |
| `0x00579F12` | `_getAchievementRate` (`0x00FA6D28`) | EBP |
| `0x00706ED0` | `_onChangeJob` (`0x00FD4CDC`) | ESI |
| `0x00CC9448` | forwarded | forwarded |

The four literal sites share one shape. The caller builds V on its stack with
the appenders listed in
[the operator vector](../event/event-base-callback-arguments.md#operator-vector).
It builds a string object from the literal through `0x00447260`, pushes the
address of V, the address of the string and the receiver, and loads ECX with
the cell C. The instruction after the call writes the caller's unwind state,
and the string is destroyed through `0x00446F50`. EAX is not read. Three of the
four read nothing back before they destroy V. The `_getAchievementRate` caller
reads V after the call: it tests the range at V `+0x34/+0x38` for exactly two
`0x10`-byte elements (`0x00579F2B..0x00579F3F`).

`0x00CC9448` sits in a forwarding routine at `0x00CC9400`. It copies the first
dword of its own ECX object into a temporary cell through `0x00CC77E0`, which
stores its argument at `[ecx]`, and passes its own three arguments through
unchanged.

Other pages name further sites, among them
[the bounded callback sample](lua-actor-impl.md#bounded-callback-helper-sample).

## Open

- UNPROVED: whether any shipped handler raised through `0x00CC7A90` reaches a
  yield on T, and what `0x00CD63F0` reports when a wait is refused.
- UNPROVED: the writer of the `0x3C`-byte records at T `+0xDC`, and so the
  exact condition that selects the protected call arm.
- UNPROVED: what happens to an outer handler still running on T when a nested
  dispatch takes the failure path and `0x00CF09C0` destroys T.
- UNPROVED: other writers of M `+0x2C`. `0x00CF09C0` is the one found. A
  routine that stored another thread there would change which thread
  `0x00CC7A90` uses.
- UNPROVED: the meaning of M `+0x34`, which `0x00CCECB0` saves and restores.
- UNPROVED: the strings at engine `+0xC4` and `+0xD4`, and the effect of
  `0x00CE2880`.
- UNPROVED: `0x00CFAAE0`, the result conversion, and whether a handler that
  returns a value to a caller with no receiver really takes the failure path.
- UNPROVED: where H byte `+8` is cleared after an error, apart from the
  conditional clear in `0x00CD3E70` recorded on the delegate command page.
- UNPROVED: whether `0x00CD3510` or `0x00CD3410`, the formatting helpers of
  the three H reporting routines read here, change any handler state.
- UNPROVED: the role of the range at V `+0x34/+0x38` that the
  `_getAchievementRate` caller reads, and how it relates to the range at V
  `+0x24/+0x28` that the result walk uses.
- UNPROVED: whether any callee of `0x00CCF7D0` outside the bodies read here
  keeps the name or V after the call.
- The other 83 call sites were not read.
