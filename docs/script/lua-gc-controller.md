# Lua GC module controller

`Application::Lua::LuaGCModuleContoller` is an 8-byte object that drives the
Lua 5.1 collector by hand. It keeps the collector stopped between updates,
and once per run of the UI data update routine it either forces a full
collection (heap at or above `0x1800000` bytes) or runs incremental steps
until a cycle finishes or 15 ms have passed since that routine started. This
page records the two classes, their owner, and every call they make into
`lua_gc`. The Lua VM itself is third party and is described only as far as
needed to name the call.

## Input and method

Retail `ffxivgame.exe` 1.23b, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, 15996808
bytes, image base `0x00400000`. Addresses are VAs. `llvm-objdump -d` (Intel
syntax) disassembled every cited range. `zword` supplied the cross references
to the two vtables and to the constructor. A Python scan of `.text` for
`E8`/`E9` rel32 targets and of the whole file for 4-byte pointers supplied the
caller lists. That scan does not see calls through registers. A text scan of
the `llvm-objdump` output of two ranges looked for register-indirect calls and
jumps through vtable offset `+4` and for `[reg+0x34]` operands. Vtable and
jump-table words were read from the file with Python. Class names come from
the tracked RTTI catalog `config/ffxivgame.rtti.json` and
`config/ffxivgame.vtable_slots.jsonl`. Tiers are STATIC (instructions or
data), INFERRED and UNPROVED. No client ran.

## Verdict

| Claim | Tier |
| --- | --- |
| `0x00DCEAC0` is `lua_gc(L, what, data)` with the stock 5.1 code order 0..7 | STATIC for the eight arms, INFERRED for the name |
| The controller is `{vtable, state-wrapper pointer}`, 8 bytes, built only at `0x0057A4D9` and stored at `H+0x34` | STATIC |
| Slot 2 (`0x00574300`) is called once per run of the update routine `0x00578970` that passes its two entry gates, after every subsystem call | STATIC |
| Slot 2 forces a full collection (code 2) when the Lua byte count is above `0x17FFFFF` | STATIC |
| Otherwise slot 2 issues step (code 5, data 1) until a step returns 1 or 15 ms have passed since the update routine started, then stop (code 0) | STATIC |
| Slot 1 (`0x005742D0`) issues setpause 100, setstepmul 200, then stop | STATIC |
| A call site for slot 1 | UNPROVED, none located |
| The controller reads no configuration. Every constant is an immediate | STATIC |
| The update routine runs once per frame | UNPROVED, see [battle log line path](../resource/battle-log-line-path.md#input-and-method) |
| Zone change or any other event triggers a collection through the controller | Not observed. The only located call into the controller besides its release is the slot 2 call at `0x00578A7E` |

## The `lua_gc` routine and its wrapper

STATIC. `0x00DCEAC0` is a cdecl routine of three stack arguments. It loads the
global state from `[L+0x10]`, rejects a code above 7 with -1
(`0x00DCEAD0..0x00DCEAD3`, `0x00DCEB8A`) and jumps through the 8-entry table at
`0x00DCEB94`. The table words, read from the file, are `0x00DCEAE0`,
`0x00DCEAED`, `0x00DCEAF9`, `0x00DCEB08`, `0x00DCEB14`, `0x00DCEB23`,
`0x00DCEB6A`, `0x00DCEB7A`.

| Code | Arm | Observation |
| --- | --- | --- |
| 0 | `0x00DCEAE0` | writes `0xFFFFFFFD` to global `+0x40` |
| 1 | `0x00DCEAED` | copies global `+0x44` to `+0x40` |
| 2 | `0x00DCEAF9` | calls `0x00DD5EE0` |
| 3 | `0x00DCEB08` | returns global `+0x44` shifted right by 10 |
| 4 | `0x00DCEB14` | returns global `+0x44` masked with `0x3FF` |
| 5 | `0x00DCEB23` | sets `+0x40` to `+0x44` minus `data << 10` (0 when `data << 10` is above `+0x44`), then calls `0x00DD5E60` while `+0x40 <= +0x44`. Returns 1 as soon as byte `+0x15` is zero after a call, else 0 when the loop ends |
| 6 | `0x00DCEB6A` | swaps `data` into global `+0x50`, returns the old value |
| 7 | `0x00DCEB7A` | swaps `data` into global `+0x54`, returns the old value |

INFERRED: this is Lua 5.1 `lua_gc` with stop, restart, collect, count, countb,
step, setpause and setstepmul in the stock order. `+0x40` is the collector
threshold, `+0x44` the byte total, `+0x50` the pause and `+0x54` the step
multiplier. The join is the arm bodies against the public 5.1 API contract.

STATIC. The game reaches it through a state wrapper, called S below, whose
dword `+0x00` is the `lua_State` pointer. `0x00CF3B30` is a thiscall on S with
arguments `(what, data)`. When byte `S+6` is nonzero it returns 0 and makes no
call (`0x00CF3B30..0x00CF3B38`). Otherwise it calls
`0x00DCEAC0([S], what, data)` at `0x00CF3B48`.

STATIC. Seven short helpers take a pointer to a handle that holds S and
forward to `0x00CF3B30`. Together they hold its eight rel32 call sites, two of
them in `0x00CC9390`. The rel32 callers of the helpers are all inside the
controller.

| Helper | Code, data | Callers |
| --- | --- | --- |
| `0x00CC9340` | 0, 0 (stop) | `0x005742EC` (tail jump), `0x00574377` |
| `0x00CC9350` | 1, 0 (restart) | none found |
| `0x00CC9360` | 2, 0 (collect) | `0x00574317` |
| `0x00CC9370` | 5, argument (step) | `0x00574325`, `0x00574354` |
| `0x00CC9390` | 3 then 4, returns `(count << 10) + countb` | `0x00574309` |
| `0x00CC93C0` | 6, argument (setpause) | `0x005742D8` |
| `0x00CC93E0` | 7, argument (setstepmul) | `0x005742E4` |

`0x00CC9390` rebuilds the byte total from the two halves the API returns.

## Classes and layout

STATIC. The vtable at `0x00FA6ED8` (`LuaGCModuleContollerBase`) holds
`0x005815F0`, `0x005742D0`, `0x00574300`. The vtable at `0x00FA6EE8`
(`LuaGCModuleContoller`) holds `0x00581610`, `0x005742D0`, `0x00574300`. The
derived class overrides only slot 0, the scalar deleting destructor. Slots 1
and 2 are the base implementations.

| Offset | Content |
| --- | --- |
| `+0x00` | vtable |
| `+0x04` | handle, one dword, the pointer to S |

The constructor `0x00574390` writes the base vtable, copies the dword its
argument points at into `+0x04`, then writes the derived vtable
(`0x005743BB..0x005743CE`). The base destructor `0x00574270` restores the base
vtable and calls `0x00CC9530`, a bare `ret`, on the handle. Both deleting
destructors call `0x00574270` and free the object when bit 0 of their argument
is set. `0x005743F0` writes the derived vtable and calls `0x00574270` without
freeing. It has no rel32 caller and no pointer in the file.

## Owner

STATIC. `0x00574390` has one caller, `0x0057A4D9`, inside the init routine
`0x0057A3C0`. The receiver of that routine is the UI data object H at container
`+0x510` documented on the
[battle log line path](../resource/battle-log-line-path.md#input-and-method)
page. Its three call sites and the engine holder are recorded on the
[Rapture container walk gates](../net/rapture-walk-gate-state.md#predicate-0x00575740)
page. The routine:

1. Allocates 4 bytes and runs `0x00CC9540` on them with the argument
   `0x1800000` (`0x0057A41F..0x0057A44F`). That routine allocates `0x228` bytes,
   runs the engine constructor `0x00CDC410` with the same argument and keeps
   the engine pointer in the 4-byte holder. The holder is stored at `H+0x00`
   (`0x0057A481`).
2. Allocates 8 bytes, obtains the handle through `0x00CC9680` on the holder
   `[H+0x00]` (`0x0057A4A1..0x0057A4A8`) and runs the controller constructor.
3. Releases any earlier object at `H+0x34` through its slot 0 with argument 1
   and stores the new controller at `H+0x34` (`0x0057A4EF..0x0057A506`).

`0x00CC9680` loads the engine from the holder and calls `0x00CD7C80`, which
copies `[engine+0x04]` into the handle through `0x00CD7560` and `0x00CC9520`.
So S is the object at `[engine+0x04]`.

The controller is released at two more places, both through slot 0 with
argument 1: the teardown routine `0x00578230` (`0x0057824E..0x0057825D`, which
then clears `H+0x34`) and the destructor `0x00578090`
(`0x005780C1..0x005780CE`).

INFERRED: the value `0x1800000` given to the engine at `0x0057A448` and the
slot 2 threshold `0x17FFFFF` describe one 24 MiB budget. What the engine
constructor does with its argument is not traced here.

## Slot 1: parameters and stop

STATIC, `0x005742D0..0x005742EC`. In order, on the handle at `this+4`:

1. `lua_gc(L, 6, 100)`. The immediate is `0x64` at `0x005742D4`.
2. `lua_gc(L, 7, 200)`. The immediate is `0xC8` at `0x005742DD`.
3. `lua_gc(L, 0, 0)` by tail jump to `0x00CC9340`.

UNPROVED: a call site. `0x005742D0` has no rel32 caller, and its only pointers
are the two vtable words `0x00FA6EDC` and `0x00FA6EEC`. A scan of the
disassembly of `0x00570000..0x00584000` and `0x004D7000..0x004DE000` for a
register load from `[reg+4]` followed by a call or jump through that register
found these load sites: `0x005708E2`, `0x005708F1`, `0x005709D5`,
`0x00570C5A`, `0x005713E3`, `0x0057142E`, `0x00571B67`, `0x00571C25`,
`0x00574A9B`, `0x004DBBAD`, `0x004DC190` and `0x004DC616`. None reads its
receiver from a `+0x34` field in the instructions before the call. Receivers
that arrive in a register or a stack slot were not traced further back. The
disassembly of `0x00570000..0x00584000` reads `[reg+0x34]` and then
dispatches through the loaded object's vtable at four places only: the three
releases above and the slot 2 call below.

## Slot 2: the update step

STATIC. The update routine `0x00578970` on H returns at once when byte `H+0x3B`
is nonzero or when `0x00CC9890` on `[H+0x00]` returns nonzero
(`0x00578996..0x005789A9`). `0x00CC9890` returns byte `+8` of the object at
engine `+0x1CC`, the error handler whose byte `+8` is traced on the
[Rapture container walk gates](../net/rapture-walk-gate-state.md#predicate-0x00575740)
page. The
routine then builds a time record on its stack with `0x00D353F0`, which stores
`timeGetTime()` (import `0x00F3E55C`) at record `+0x08` and zero at `+0x0C`
(`0x00D35402..0x00D3540B`). After the other subsystem updates it calls slot 2 of
`[H+0x34]` with a pointer to that record (`0x00578A71..0x00578A7E`). The only
call after it is `0x00CC77F0` on a stack local (`0x00578A8C`). There is no null
check on `H+0x34` at that site.

STATIC, `0x00574300..0x00574380`, with T the record argument:

1. `total = (lua_gc(L, 3, 0) << 10) + lua_gc(L, 4, 0)` (`0x00574309`).
2. If `total > 0x17FFFFF` (`0x0057430E`, unsigned): `lua_gc(L, 2, 0)` and
   return (`0x00574317..0x00574320`). No stop follows on this path.
3. Otherwise `lua_gc(L, 5, 1)` (`0x00574323..0x00574325`). If it returns 1, go
   to step 6.
4. Compute `timeGetTime() - [T+8]` as a 64-bit value with `[T+0xC]` as the
   high half. If the high half is nonzero or the low half is 15 or more
   (`0x0057434B`, immediate `0x0F`), go to step 6.
5. `lua_gc(L, 5, 1)` again (`0x00574350..0x00574354`). If it returns 1, go to
   step 6. Recompute the elapsed time and repeat step 5 while it is below 15
   (`0x0057435E..0x00574371`).
6. `lua_gc(L, 0, 0)` (`0x00574375..0x00574377`) and return.

Readings:

- STATIC: the step size argument is always 1, so each step call sets the
  threshold to the byte total minus `1 << 10` before it calls `0x00DD5E60`
  (arm `0x00DCEB23`).
- STATIC: the 15 ms are measured from the start of `0x00578970`, not from the
  start of slot 2. Time used by the earlier subsystem updates in that run
  counts against the budget. At least one step runs on every pass that does
  not take the full-collection branch.
- INFERRED: a step return of 1 means the collection cycle reached its idle
  state, so the loop ends early when a cycle completes.
- INFERRED: because every normal pass ends in code 0, which sets the threshold
  to `0xFFFFFFFD`, allocation by scripts does not start collector work between
  passes. Collection happens inside slot 2. The full-collection branch is the
  exception: it returns without code 0, so the threshold the VM sets at the end
  of that collection stays in force until the next pass.
- STATIC: when byte `S+6` is nonzero, `0x00CF3B30` returns 0 for every code.
  Slot 2 then reads a total of 0, no step returns 1, and the loop in step 5
  repeats until 15 ms have passed since the update began.

## Other game-side `lua_gc` call sites

STATIC. `0x00DCEAC0` has ten rel32 callers. Seven are in the wrapper block
`0x00CF3B30..0x00CF3BCB`. Three are at `0x00DDD4FA` (code 3), `0x00DDD541`
(code read from the 7-entry table at `0x01133228`, whose words are 0, 1, 2, 3,
5, 6, 7) and `0x00DDD581` (code 4). INFERRED: those three belong to the VM's
own script-facing library. They are outside this page.

| Routine | Calls | Callers |
| --- | --- | --- |
| `0x00CF3B30` | the gated form above | eight call sites in the seven helpers |
| `0x00CF3B60` | `lua_gc(L, 2, 0)`, not gated by `S+6` | tail jump from `0x00CD7CB0`, reached from `0x00CC7760`, called at `0x0076892A` |
| `0x00CF3B70` | `lua_gc(L, 5, 1)` then `lua_gc(L, 0, 0)`, not gated | none found |
| `0x00CF3B90` | writes its byte argument to `S+6`. Nonzero: `lua_gc(L, 0, 0)`. Zero: `lua_gc(L, 2, 0)` then `lua_gc(L, 1, 0)` | tail jump from `0x00CD7CA0`, reached from `0x00CC7750`, which has no rel32 caller |

So the rel32 scan locates one full collection outside the controller and the
VM block, at `0x0076892A`, and a routine that writes `S+6` (`0x00CF3B90`)
whose only located path has no rel32 caller.

## Configuration

STATIC. Slots 1 and 2 read no global, no file value and no object field other
than the handle at `this+4` and the time record. The pause 100, step
multiplier 200, step size 1, byte threshold `0x17FFFFF` and time limit 15 are
instruction immediates.

## Open

- UNPROVED: who calls slot 1. The `+4` dispatch sites listed under slot 1
  whose receivers come from a register or a stack slot are not traced back, and
  code outside the two scanned ranges is not scanned. Direct reads of container
  `+0x544` are also not scanned. INFERRED: if nothing calls it, the pause and
  step multiplier keep the values the VM sets at state creation, and the first
  stop is the one at the end of the first slot 2 pass.
- UNPROVED: the cadence of `0x00578970`. The 15 ms limit against
  `timeGetTime` fits a per-frame update, and the
  [battle log line path](../resource/battle-log-line-path.md#input-and-method)
  page records the cadence as not traced.
- UNPROVED: whether byte `S+6` is ever set. `0x00CF3B90` is the only writer
  found in the wrapper block, and no caller of its path was located.
- Not traced: the routine around `0x0076892A` that forces a full collection,
  and the condition under which it runs.
- Not traced: the use of the `0x1800000` argument inside `0x00CDC410`.
- The writers of byte `H+0x3B` are not traced here. They are recorded on the
  [Rapture container walk gates](../net/rapture-walk-gate-state.md#byte-0x54b)
  page.
- The identity of the routines around `0x00DDD4FA..0x00DDD581` and whether
  client scripts reach them are not examined.
