# Fire contracts of state callbacks

This page records the native fire contract of seven Lua callbacks: the routine
that holds the name literal, the object the call is raised on, the operands
pushed after it and the route that reaches the routine. Two of them,
`_onDebugInput` and `_onLoadKeyAsync`, are traced here in full. The other five
are owned by existing pages. For those this page links the owner and adds only
what the owner does not state.

The operand appenders and their Lua types are in
[the operator vector](../event/event-base-callback-arguments.md#operator-vector).
The receiver is the first Lua argument, per the
[invocation boundary](lua-call-function-bridge.md#invocation-boundary). Operand
lists below exclude it.

## Input and method

The input is retail 1.23b `ffxivgame.exe`, PE32 x86, image base `0x00400000`,
15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`. Addresses
are VAs.

Instructions were read with `llvm-objdump -d` over the cited ranges. Strings,
vtable cells and RTTI type descriptor names were read from the file with
python3, using the PE section table for the VA to file offset map. Reference
sets come from a python3 scan of the file: every `E8` or `E9` rel32 in `.text`
that resolves to the target, and every absolute dword equal to the target. A
scan of that kind finds direct calls, jumps, pushed literals and table cells.
It does not find a call made through a register or a vtable slot. Class names
for vtables come from `config/ffxivgame.rtti.json` and
`config/ffxivgame.vtable_slots.jsonl`. No client code ran.

## Verdict

| Claim | Tier |
| --- | --- |
| `_onDebugInput` (`0x01057584`) is pushed only at `0x008A4BFB`, in `ExecuteDebugCommandReceiver` slot 1 `0x008A4880` | STATIC |
| The receiver of `_onDebugInput` is the object that `0x00CC7A20` returns for the name `debug` (`0x0105757C`). It is not taken from the arguments of `0x008A4880` | STATIC |
| Its operands are one per non-empty token of the command text split on a space. `<t>` becomes an object or nil, `<me>` an object, every other token a string | STATIC for the branches, INFERRED for the split |
| The first two characters of the command text are erased before the split | STATIC |
| The command reaches `0x008A4880` from `CharaElement` slot 7 `0x00588A00` through actor implementation slot `+0x1C`, which is `0x00759630` on `LuaActorImpl` | STATIC |
| The caller of `CharaElement` slot 7, and so the s2c opcode or local event behind `_onDebugInput` | UNPROVED |
| `_onLoadKeyAsync` (`0x00FD4DD8`) is pushed only at `0x007073AF` in `0x00707300`, whose only direct caller is `0x0075CF0D` in `0x0075CEA0` | STATIC |
| `_onLoadKeyAsync` is raised on a `SpreadSheet` control with one integer operand, the key of the pending record | STATIC |
| The pending record is armed by the native bound to `_loadKeyAsync` (`0x006E68B0`), holds one key at a time, and is polled from `0x0076DAB0` | STATIC for each routine, INFERRED for the name binding and that the armed and polled records are the same object |
| The only direct reference chain into `0x00707300` is `0x0075CEA0`, then `0x0076DAB0`, then `0x00578A3C`. The fire is a poll, not a packet arm | STATIC for the direct reference set |
| `_onChangeActorMainStat` is also raised from the s2c state setter `0x00588BA0` on a `LuaActorImpl`, with no test that the new state differs from the old one | STATIC |
| The three `_onCancelJobQuestComplete*` callbacks carry no operands | STATIC |
| `_onCheckTargetableNearest` carries its index argument plus 1 as an int, the candidate control as an object and the `+0x78` byte as an int | STATIC |

## _onDebugInput

### Route into the receiver

STATIC. The literal `0x01057584` has one reference, the push at `0x008A4BFB`.
The routine that holds it, `0x008A4880`, has one direct caller, `0x00759683`
in `0x00759630`, and one data reference, cell `0x010575F0`, which is slot 1 of
the `ExecuteDebugCommandReceiver` vtable at `0x010575EC`.

| Step | Locator | Observation |
| --- | --- | --- |
| Element slot | cell `0x00FA7C6C`, target `0x00588A00` | Slot 7 of the `CharaElement` vtable at `0x00FA7C50`. It loads element `+0x80` and jumps to `0x00574B90` (`0x00588A00..0x00588A06`) |
| Thunk | `0x00574B90` | Jumps through slot `+0x1C` of the bound actor implementation |
| `LuaActorImpl` slot 7 | cell `0x00FDFB48`, target `0x00759630` | Builds the receiver from its one stack argument with `0x008A3C10`, then calls `0x008A4880` with implementation `+0x04` and the dword at implementation `+0x08` (`0x0075965F..0x00759683`) |
| Receiver constructor | `0x008A3C10` | Stores vtable `0x010575EC` and copy constructs a `Utf8String` at receiver `+0x04` from the argument through `0x00447200` (`0x008A3C46..0x008A3C54`) |

So the argument of element slot 7 is a pointer to a `Utf8String`. The slot map
row for slot 7 is in
[the actor implementation slot map](../net/actorimpl-receiver-dispatch.md#recovered-slot-map-luaactorimpl).

`0x00588A00` has no direct caller and no reference other than its vtable
cell. `0x00574B90` is referenced only by that jump. No other vtable in the
slot catalog holds `0x00588A00`, and the element vtables whose slot 9 is the
base receive routine `0x004D8860` hold `0x00776340` at slot 7, a bare
`ret 4`. The call site that invokes element slot 7 was not found, so this page
ties `_onDebugInput` to no s2c opcode. The element receive routine
`0x0058CCA0` is slot 9 of the same vtable and is a different entry.

### Text handling

STATIC unless marked. `0x008A4880` works on a copy of the receiver string
(`0x008A48E2..0x008A48ED`).

| Step | Locator | Observation |
| --- | --- | --- |
| Prefix drop | `0x008A48FA..0x008A4904` | `0x004460A0` is called with position 0 and count 2. That routine walks UTF-8 lead bytes to convert both numbers to byte offsets and closes the gap with a memory move (`0x004460E0..0x004461B4`), so it erases two characters. The call is unconditional and the two characters are not compared with anything |
| Leading blanks | `0x008A4909..0x008A4956` | `0x00446FB0` searches the copy with the set at `0x01057568`, bytes `20 09 0A`. When the result equals the sentinel dword at `0x00F67298` the copy is cleared through `0x00445530`. Otherwise `0x004460A0` erases from 0 to the result. INFERRED: a left trim of space, tab and line feed |
| Empty exit | `0x008A496F..0x008A49A3` | A copy whose first byte is 0 returns with no script call |
| Split | `0x008A49A8..0x008A49DD` | `0x0044F770` receives the copy, the separator string at `0x0105756C` (one space) and an output vector whose elements are `0x54` bytes apart (`0x008A4B8C`). INFERRED: a split on a space |
| Token loop | `0x008A4A80..0x008A4B8F` | A token whose first byte is 0 is skipped (`0x008A4A95..0x008A4A9A`). The others are compared with `<t>` (`0x01057570`) and then `<me>` (`0x01057574`) through `0x00445D60` (`0x008A4AAB..0x008A4AB9`, `0x008A4B2F..0x008A4B3D`) |

`0x00445D60` is a byte by byte equality test that returns 1 for equal strings
(`0x00445D60..0x00445D9E`), so the two markers match only as whole tokens and
in that exact case.

### Operands

STATIC. Each surviving token appends exactly one operand, in token order.

| Token | Locator | Operand |
| --- | --- | --- |
| `<t>` | `0x008A4ABB..0x008A4B22` | `0x0075B6A0` is called on a pointer reached from the first stack argument through `0x00CC7510`. It dereferences its `ECX`, reads `+0x4C0` of that object through `0x004D7310`, then its `+0xB4`, and returns that record's `+0x04` or `0xC0000000` when `+0xB4` is null (`0x0075B6A0..0x0075B6BA`). The id is wrapped by `0x00CC9320` and resolved through `0x00CC7A50`. A resolved control is appended as an object through `0x0089B130`. A null result appends nil through `0x00748EC0` |
| `<me>` | `0x008A4B3F..0x008A4B65` | The second stack argument, the dword from implementation `+0x08`, is cast with `__RTDynamicCast` (`0x009DA6CC`) from `ActorBase` (type descriptor `0x01270964`) to `MyPlayer` (`0x012C19A4`) and appended as an object through `0x0089B130`. The cast result is not tested for null before the append |
| other | `0x008A4B6C..0x008A4B7C` | The token itself, appended as a string through `0x00748DA0` |

The `+0x4C0` object and its `+0xB4` cursor are the TargetElement and its
current cursor on the pages that read the same path, for example
[target bar enmity](../resource/target-bar-enmity.md). INFERRED from those
pages: `<t>` is the control of the current target.

### Receiver and dispatch

STATIC. After the loop the routine builds the name `debug` from `0x0105757C`
and passes it to `0x00CC7A20` (`0x008A4B94..0x008A4BBE`). `0x00CC7A20` calls
`0x00CD8870` with the name and a zero, and returns the first dword of the
record or 0 (`0x00CC7A20..0x00CC7A37`). The result is used with no null test.
`0x00CC7AD0` builds a call context pair from it and the descriptor
`0x01377EE0` (`0x008A4BD9..0x008A4BE6`). That descriptor is the type 1 row of
[the thread type table](restrict-yield-function.md#assignment-by-thread-type).
`0x00CD0910` is then called on the pair with the object, the method name and
the operand list (`0x008A4BFB..0x008A4C26`).

`0x00CD0910` resolves the object through `0x00CD7A30` and calls `0x00CCF9B0`
(`0x00CD0910..0x00CD092D`). That is the request form that
[the operator vector section](../event/event-base-callback-arguments.md#operator-vector)
describes for `0x00CD0940`, without the listener registration. It is not the
`0x00CC7A90` form that the other callbacks on this page use.

The script registry of `xivl-client-scripts` lists `_onDebugInput` as a method
of class `Debug` in `system/debug`. INFERRED: the object named `debug` is the
instance of that class. The second stack argument of `0x008A4880`, the dword
from implementation `+0x08`, reaches the operand list only on the `<me>` arm.

## _onLoadKeyAsync

### Fire routine

STATIC. The literal `0x00FD4DD8` has one reference, the push at `0x007073AF`
in `0x00707300`. That routine takes the receiver in `ECX` and two stack
arguments. It appends the second argument as an int through `0x00585020`
(`0x0070738B..0x007073A3`) and calls `0x00CC7A90` with the first argument as
the call context, the receiver, the literal and the one entry list
(`0x007073C5..0x007073D7`).

### Trigger

STATIC. The only direct reference to `0x00707300` is the call at `0x0075CF0D`
in `0x0075CEA0`. That routine works on a 12 byte record in `ECX`: an actor
identity at `+0x00`, an integer key at `+0x04` and a pending byte at `+0x08`.

| Step | Locator | Observation |
| --- | --- | --- |
| Gate | `0x0075CEA3..0x0075CEA7` | Returns when the pending byte is 0 |
| Resolve | `0x0075CEAF..0x0075CECB` | Resolves the identity through `0x00CC7A50` and casts the control from `LuaControl` (`0x01270B4C`) to `SpreadSheet` (`0x012C2308`) |
| Lost sheet | `0x0075CED0..0x0075CEE5` | A null cast stores the dword at `0x0130C778` as the identity, clears the key and the pending byte and returns with no script call. The file value of `0x0130C778` is `0xE0000000` |
| Poll | `0x0075CEE8..0x0075CEF5` | Calls `0x006EB5A0` on the sheet with the key. A nonzero result returns and leaves the record pending |
| Fire | `0x0075CEF7..0x0075CF0D` | On result 0 it resets the record the same way, then calls `0x00707300` on the sheet with the call context and the saved key |
| Release | `0x0075CF12..0x0075CF16` | Calls `0x006F63A0` on the sheet with the same two values |

STATIC. `0x006EB5A0` first looks the key up in the structure at sheet `+0xC4`
through `0x0071CAC0` and returns 0 when the returned position differs from the
end position at `+0xC8` (`0x006EB5B5..0x006EB5E9`). Otherwise it searches the
list at `+0xB8` through `0x0071D960` and returns 1 when the returned position
differs from the list end, 2 when it equals it (`0x006EB5EC..0x006EB636`). The
bodies of the two lookups are not established here. INFERRED: 0 means the key
is present at `+0xC4`, 1 that it is still in the list at `+0xB8`. The result 1
is the value that the completion predicate of
[virtual item creation](virtual-item-creation.md#completion-predicate) tests
for.
`0x006F63A0` is the routine that
[the item appearance boundary](../actor/item-appearance-boundary.md) records as
removing a queued key and updating the keyed reference count at `+0xC4`.
INFERRED: the callback fires on the first poll that finds the key loaded, and
the release drops the reference the request took. STATIC: a result of 1 or 2
returns with no call and leaves the record pending (`0x0075CEF3..0x0075CEF5`).

`0x0075CEA0` has one direct caller, `0x0076DAB9` in `0x0076DAB0`, which is
entry 10 of the ordered call sequence of `0x00578970` in
[the application hierarchy](../resource/application-hierarchy.md). The one
direct reference to `0x0076DAB0` is the call at `0x00578A3C`. So the fire is a
poll on that sequence. `0x00707300` and `0x0075CEA0` have no other direct or
absolute reference.

### Request side

STATIC. The literal `_loadKeyAsync` (`0x00FD7828`) is pushed at `0x00747499`.
The registration call at `0x007474C9` receives the closure that `0x00746D60`
built at `0x0074742A` from the function address `0x006E68B0`, loaded at
`0x007473E7`. INFERRED from that adjacency: `0x006E68B0` is the native body
of `_loadKeyAsync`.

`0x006E68B0` reads argument 0 as an int through `0x005819A0`
(`0x006E68D6..0x006E68E8`) and calls `0x0075CF30` on the pointer at `+0xFC`
of an object reached from the call context, with the context, the caller
identity at binding `+0x0C` and the key (`0x006E68E5..0x006E6903`).

`0x0075CF30` does this (STATIC):

- When the record is already pending and its sheet still resolves, it calls
  `0x006F63A0` on that sheet with the old key (`0x0075CF58..0x0075CF8C`). No
  callback is raised for the replaced key.
- It stores the new identity, the new key and pending byte 1
  (`0x0075CF91..0x0075CFC6`).
- It resolves the new sheet and calls `0x006F0D80` with the context and the
  key (`0x0075CFDA..0x0075CFFD`). The cast result is not tested for null.

So the record holds one identity and one key, and a second request made
before the first completes replaces the first without `_onLoadKeyAsync`. That
the pointer at
`+0xFC` and the `ECX` of `0x0076DAB0` are the same object is INFERRED from the
shared record layout. The store of that pointer is open.

The script registry lists `_onLoadKeyAsync` as a method of class `SpreadSheet`
in `gamedata/spreadsheet`, and `_loadKeyAsync_inl` in `gamedata/spreadsheet_u`.
Its native index holds no entry for `_loadKeyAsync`.

## Callbacks owned by other pages

### _onChangeActorMainStat

The firer `0x006FA840`, its operands and the local selector `0x54` route are
in
[KO movement and committed callback](../actor/locomotion-selection.md#player-ko-movement-and-committed-callback).
The writers of element `+0xF0` are in
[main state native reads](../actor/main-state-native-reads.md#writers). Three
points extend them.

STATIC. `0x006FA840` appends two ints through `0x00585020`, its second stack
argument and then its third (`0x006FA8CB..0x006FA904`), and calls `0x00CC7A90`
with its first stack argument as the call context and `ECX` as the receiver
(`0x006FA926..0x006FA938`). The literal `0x00FD4514` has that one reference.
`0x006FA840` is slot 34 (`+0x88`) of the `CharaBase`, `PlayerBase` and
`NpcBase` control vtables (cells `0x00FD5D34`, `0x00FD5E8C`, `0x00FD6504`). Its
one direct caller is the `MyPlayer` slot 34 routine `0x00704820` at
`0x00704835` (cell `0x00FD78E4`). `0x008A2E30` casts the control from
`ActorBase` to `CharaBase` (type descriptor `0x012709A4`) and calls slot
`+0x88` with its first, third and fourth stack arguments
(`0x008A2E30..0x008A2E64`). Its one direct caller is `0x0075D9D3` in
`0x0075D9B0`, which passes implementation `+0x04`, the dword at `+0x08` and
its own two stack arguments (`0x0075D9BD..0x0075D9D3`).

STATIC. The thunk `0x00575260`, which jumps through actor implementation slot
`+0x150` (cell `0x00FDFC7C`, target `0x0075D9B0`), has three direct callers.
`0x0058E3D0` is the selector `0x54` arm. The other two, `0x00588BCB` and
`0x00588BF8`, are in the state setter `0x00588BA0`, which the element receive
routine calls for s2c `0x0134`, `0x0197` and `0x01A0` per the writers table.

| Setter branch | Locator | Callback operands |
| --- | --- | --- |
| Element `+0xF0` is `0xFFFFFFFF` | `0x00588BAA..0x00588BCB` | new is the request, old is the dword `0xFFFFFFFF`. INFERRED from the int operator type: the script sees -1 |
| Request is neither 1 nor 3 | `0x00588BE0..0x00588BF8` | new is the request, old is the previous `+0xF0` |
| Request is 1 or 3 and `+0xF0` is not `0xFFFFFFFF` | `0x00588BE0..0x00588BE8` | No call. Only `+0xF4` is written |

Neither calling branch compares the request with the stored value. The
selector `0x54` arm does compare. For s2c `0x0134` the request is the low byte
of message `+0x10`, zero extended by the `AND` at `0x0058D319`.

INFERRED. A repeated s2c `0x0134` that carries the state the actor already
holds raises `_onChangeActorMainStat(new, old)` again with equal operands,
except for states 1 and 3.

### _onChangeSystemFlag

Fully recorded in
[the system flag word](../actor/status-record-slot-reads.md#system-flag-word),
with the s2c `0x018E` producer route. The literal `0x00FD45A4` has one
reference, `0x006FAF75`. `0x006FAE70` has one reference, the jump at
`0x0089CAA8`. Nothing is added here.

### _onCancelJobQuestCompleteFirst, Second and Third

The states that select each callback and the routes into `0x006F7CD0` that
the owner traces are in
[the cancellation section](../event/job-quest-triple-receiver.md#cancellation).
The s2c opcode is `0x01A2`, for a replacing packet.

STATIC. The literals `0x00FD4A20`, `0x00FD4A40` and `0x00FD4A60` have one
reference each, at `0x006F7D7C`, `0x006F7E38` and `0x006F7EF4`, all in
`0x006F7CD0`. For the first, the operand list is built by `0x00584E10` from a
vector that `0x006D60C0` zeroes, and no appender is called before the
`0x00CC7A90` call (`0x006F7D31..0x006F7DB4`). The second and third blocks zero
their vector inline and have the same shape
(`0x006F7DE6..0x006F7E70`, `0x006F7EA2..0x006F7F2C`). In each call the receiver
is the dword at presenter `+0x04` and the presenter itself is passed as the
call context in `ECX`. So each cancel callback receives the receiver alone.

### _onCheckTargetableNearest

The accept routine `0x006FE720`, its callers and the meaning of the result are
in
[the native predicate](../net/target-cycle-and-pick.md#predicate-native-layer).
The trigger is local target selection, not a packet.

STATIC. The two literals are used differently. `0x00FD477C`, pushed at
`0x006FE7AF`, is paired with the class name `DesktopWidget` (`0x00FD4798`) in
a call to `0x00CC7780` (`0x006FE7A9..0x006FE7F3`). A zero result returns 1
with no script call (`0x006FE7F8..0x006FE827`), and no operand list exists
yet at that point. The owner page reads that call as the test for an absent
method. `0x00FD47BC`, pushed at `0x006FE8DB`, is the name of the call. Its
operands are the second stack argument plus 1 as an int through `0x00585020`
(`0x006FE74E..0x006FE75B`, `0x006FE862..0x006FE86B`), an object through
`0x00748F20` (`0x006FE870..0x006FE879`) and the byte at `+0x78` zero extended
and appended as an int through `0x00585020` (`0x006FE8BF..0x006FE8CF`). The
object is the control that `0x00CC7A50` resolved for the candidate, or a null
pointer when the candidate identity is `0xC0000000`
(`0x006FE776..0x006FE79C`). The call is
`0x00CC7A90` at `0x006FE8FE`, and the boolean result is read through
`0x0071CD30` at `0x006FE919`.

## Leads for a server

- A debug command string loses its first two characters on the client with no
  check of what they are. A sender that omits a two character prefix has the
  head of its command removed. Which sender and which prefix apply is open.
- The script receives debug tokens as strings. A numeric token is not
  converted by the native side.
- s2c `0x0134` is not idempotent on the script side. See the inference under
  `_onChangeActorMainStat`.

## Open

- The caller of `CharaElement` slot 7 (`0x00588A00`) and the opcode or local
  input that supplies its string. Only direct and absolute references were
  scanned. A call through a vtable slot is outside that scan.
- Whether any element class other than `CharaElement` overrides slot 7 with a
  working body. The catalog shows only `0x00588A00` and the `ret 4` stub for
  the classes checked.
- Whether `0x00CCF9B0` runs `_onDebugInput` before `0x00CD0910` returns.
- The exact search and split semantics of `0x00446FB0` and `0x0044F770`. Their
  bodies are not established here.
- The bodies of the lookups `0x0071CAC0` and `0x0071D960` that decide the
  result of `0x006EB5A0`.
- The store of the record pointer at `+0xFC` that `0x006E68B0` reads, and the
  owner object of that field.
- The body of `0x006F0D80`, which starts the asynchronous key load, and the
  case in which `0x006EB5A0` returns 2 for a pending record.
- `0x0076A490`, the second call of `0x0076DAB0`. The literal
  `_onLoadMultiKeyAsync` at `0x00FD4DF8` was not traced.
- The non `LuaActorImpl` targets of actor implementation slots `+0x1C` and
  `+0x150`.

## Reproduction

Disassemble the cited ranges with
`llvm-objdump -d --no-show-raw-insn --start-address=<va> --stop-address=<va>`
on the executable. Read each literal as a C string at its VA and each vtable
cell as a little endian dword, after mapping the VA through the PE section
table. For a reference set, scan `.text` for `E8` and `E9` instructions whose
rel32 resolves to the target and scan the whole file for the target as an
absolute dword.
