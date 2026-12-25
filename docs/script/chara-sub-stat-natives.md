# CharaBase sub-stat and gear natives

`_getSubStatWaste`, `_getSubStatGuard`, `_getSubStatMotionPack` and `_getGear`
are four `CharaBase` Lua natives that read fields of the `CharaElement` found
under the receiver's identity. Three of them read what the last `0x0144` left
in the element, and `_getGear` reads the move state word. None of them tests
the registry result, so an identity with no element makes each one load
through a null pointer.

## Input and method

Input: retail Windows 1.23b `ffxivgame.exe`, PE32 x86, preferred image base
`0x00400000`, 15,996,808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Addresses are preferred VAs. No client code ran.

Instructions were read with `llvm-objdump` 21.0.0 (`-d`, Intel syntax) over
the original file. Name literals, jump table words and the references to each
name literal were read from the file bytes through the PE section table with
Python. Caller lists are a byte scan of `.text` for `E8 rel32` calls to the
stated target, so they cover direct calls only. The writers of element
`+0x210` come from a byte scan of `.text` for 16 bit moves, compares and zero
extending loads with a `disp32` of `0x210`. The scan does not cover byte or
dword stores that overlap the word, block copies or computed addresses. Script
call sites are counted from the `*.calls.json` indexes of
`xivl-client-scripts:lua/scripts/`.

Tiers: STATIC is read from instructions or data at the cited address.
INFERRED is a join across cited facts that no single instruction states.
UNPROVED has a lead and no closing evidence. MEASURED is a count taken from a
repository index.

This page does not restate these records and links to them instead:

- the registrar shape, the list builders, the readers, the pushers, the
  `CharaBase` wrapper `0x00726460` and the whole `_getGear` contract, in
  `xivl-client-structs:docs/chara-world-native-contract.md`, sections
  Registration, Status bit natives and Chara state reads
- the `0x0144` word and its store into the element, in
  [Battle NPC body-part state](../actor/battle-npc-body-parts.md#opcode-0x0144-and-exact-bit-order)
- the argument cell failures, in
  [Native argument failure routes](native-argument-failure-routes.md)
- the registry find `0x004DE190`, in
  [Target cycle and pick](../net/target-cycle-and-pick.md#registry)

`E` is the `CharaElement` the registry returns. `W` is the dword at `E +0xF8`.

## Verdict

| Claim | Tier |
| --- | --- |
| Each of the four name literal addresses occurs once in the file, as the operand of a `push` inside its registrar. Each registrar has one direct caller, inside the `CharaBase` switchboard `0x007574A0` | STATIC |
| `_getSubStatWaste` declares one `int` argument and one `int` return. Its callback is `0x006F9D60` | STATIC |
| `_getSubStatWaste` returns a 2 bit field of `W`: bits 30 and 31 for argument 0, 28 and 29 for 1, 26 and 27 for 5, 24 and 25 for 6. Arguments 2, 3 and 4 and every other value return 0 | STATIC |
| `_getSubStatGuard` declares one `int` argument and one `bool` return. Its callback is `0x006F9E20` | STATIC |
| `_getSubStatGuard` returns whether bit 17 of `W` is set for argument 1 and whether bit 16 is set for argument 2. Every other value returns false | STATIC |
| `_getSubStatMotionPack` declares no argument and one `int` return. Its callback is `0x006FA100` | STATIC |
| `_getSubStatMotionPack` returns the low byte of the word at `E +0xFE`, zero extended. The high byte of that word does not reach the script | STATIC |
| `_getGear` returns the word at `E +0x210`, zero extended, as the linked record states | STATIC |
| `W` is application dword `+0x00` of the last `0x0144` and `E +0xFE` is its word at `+0x06`, both stored by `0x00588C50` | STATIC |
| The Waste fields are the four bit pairs of `0x0144` application byte `+0x03`, the Guard bits are bits 1 and 0 of byte `+0x02` and the MotionPack result is byte `+0x06` | INFERRED |
| The scan finds three 16 bit stores to `+0x210` of a non-stack base in `.text`: the constructor `0x0058B4E0`, the non-self arm of the `0x00CF` case and case `0x51` of the element handler `0x0058E0C0` | STATIC |
| Those three stores are the only writers of `E +0x210` | INFERRED |
| The constructor `0x0058B4E0` stores 0 at `E +0xF8`, `+0xFC`, `+0xFE` and `+0x210` | STATIC |
| An element that has had no `0x0144` and no move state gives 0, false, 0 and 0 | INFERRED |
| The callback bodies load only `ExecuteParameters +0x04`, `+0x0C`, `+0x10` (Waste and Guard) and `+0x1C`. The identity is the dword at `+0x0C`. No instruction in the callbacks or the accessors tests a readiness byte | STATIC |
| The registry find returns null for the identity `0xC0000000` and for a key that is not in the map. No instruction in the accessors tests that result before the loads at `0x00585410`, `0x00585430` and `0x0075C2EE` | STATIC |
| For an identity with no element the natives read addresses `0xF8`, `0xFE` and `0x210` | INFERRED |
| The outcome of those reads at run time | UNPROVED |
| The meaning of the names Waste, Guard, MotionPack and Gear, and the meaning of each selector value | UNPROVED |

## Registration

STATIC. A byte search of the file for each literal address finds one hit, the
operand of the `push` listed here. The operand starts one byte after the
instruction address.

| Native | Literal | Push | Registrar | Caller | Callback | Return builder | Argument builder |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `_getGear` | `0x00FD7B54` | `0x0074A999` | `0x0074A8B0` | `0x00757525` | `0x006F9C70` | `0x00728C20` | `0x0072B440` |
| `_getSubStatWaste` | `0x00FD7B74` | `0x0074AC39` | `0x0074AB50` | `0x0075754F` | `0x006F9D60` | `0x00728C20` | `0x00728C20` |
| `_getSubStatGuard` | `0x00FD7B88` | `0x0074AD89` | `0x0074ACA0` | `0x00757564` | `0x006F9E20` | `0x00728B70` | `0x00728C20` |
| `_getSubStatMotionPack` | `0x00FD7BD8` | `0x0074B2C9` | `0x0074B1E0` | `0x007575B8` | `0x006FA100` | `0x00728C20` | `0x0072B440` |

Each registrar loads the callback into `esi` (`0x0074A8E7`, `0x0074AB87`,
`0x0074ACD7`, `0x0074B217`), calls the two builders in the order return then
argument, and passes both lists and the callback to the wrapper `0x00726460`
(`0x0074A92A`, `0x0074ABCA`, `0x0074AD1A`, `0x0074B25A`). The linked record
names `0x00728C20` as the one `int` list, `0x00728B70` as the one `bool` list,
`0x0072B440` as the empty list and `0x00726460` as the const `CharaBase`
wrapper. INFERRED from that record: the receiver is a `CharaBase` control.
The linked record also states that a failed cast returns without calling the
callback.

The script side, `MEASURED` from the call indexes: `_getSubStatWaste`,
`_getSubStatGuard` and `_getSubStatMotionPack` each have one call site, all in
`commanddebugger/commanddebuggerdev`. `_getGear` has one there and one in
`widget/desktopwidget_connector`. The script bodies were not read for this
page.

## Shared read path

STATIC. Every callback takes one pointer `P` to the execute parameters.

1. It copies the dword at `P +0x0C` to a stack slot (`0x006F9D98`,
   `0x006F9E58`, `0x006FA106`, `0x006F9C7F`).
2. It calls `0x00CC7510` on the dword at `P +0x04` and follows the result
   through three loads to an object `X` (`0x006F9DA2..0x006F9DAC`, the same
   shape in the other three).
3. It calls a small accessor on `X` with the address of the stack slot. The
   accessor loads the dword at `X +0x00`, pushes the identity and calls
   `0x004D9970`, which adds `0x4AC` and jumps to the registry find
   `0x004DE190`.
4. The accessor reads one field of the returned pointer and returns it.

| Accessor | Called from | Field read |
| --- | --- | --- |
| `0x0075C1D0` | `0x006F9DB3` (Waste), `0x006F9E73` (Guard), and three more callbacks | dword `E +0xF8` through `0x00585410` |
| `0x0075C210` | `0x006FA121` (MotionPack), its only direct caller | word `E +0xFE` through `0x00585430`, zero extended to `eax` |
| `0x0075C2E0` | `0x006F9C90` (Gear), its only direct caller | word `E +0x210` at `0x0075C2EE` |

The other three callers of `0x0075C1D0` are `0x006F9F13`, `0x006F9F94` and
`0x006FA073`, which the body-part page attributes to `_getSubStatChant`,
`_getSubStatObject` and `_getSubStatBreakage`.

## `_getSubStatWaste`

STATIC. `0x006F9D60` tests the argument vector reached from `P +0x10` for at
least one cell (`0x006F9D6B..0x006F9D7F`) and reads cell 0 as an int through
`0x005819A0` (`0x006F9D91`). After the shared read it compares the int with 6
as unsigned (`0x006F9DB8`). A larger value keeps the preset result 0. A value
from 0 to 6 indexes the dword table at `0x006F9E00`.

| Argument | Table cell | Target | Result |
| ---: | --- | --- | --- |
| 0 | `0x006F9E00` | `0x006F9DCC` | `W >> 30` |
| 1 | `0x006F9E04` | `0x006F9DD1` | `(W >> 28) & 3` |
| 2, 3, 4 | `0x006F9E08..0x006F9E10` | `0x006F9DE5` | 0 |
| 5 | `0x006F9E14` | `0x006F9DD6` | `(W >> 26) & 3` |
| 6 | `0x006F9E18` | `0x006F9DDB` | `(W >> 24) & 3` |

The result is pushed as an int through `0x00584F70` (`0x006F9DF2`). The
argument is used as read, with no subtraction, so 0 is a valid selector and
the selectors are not contiguous. A negative int compares above 6 and
returns 0.

INFERRED. All four fields lie in bits 24 to 31 of `W`, which is application
byte `+0x03` of `0x0144` under the little-endian store at `0x00588C5A`.

## `_getSubStatGuard`

STATIC. `0x006F9E20` makes the same vector test (`0x006F9E2B..0x006F9E3F`)
and the same int read (`0x006F9E51`). After the shared read it clears `edx`
and subtracts 1 from the int twice (`0x006F9E78..0x006F9E84`).

| Argument | Path | Result |
| ---: | --- | --- |
| 1 | `0x006F9E8B` | `(W >> 17) & 1` |
| 2 | `0x006F9E86` | `(W >> 16) & 1` |
| other | `0x006F9E84` to `0x006F9E93` | 0 |

The callback compares the value with 1 and pushes the `sete` byte as a bool
through `0x00748870` (`0x006F9E93..0x006F9EAA`).

The same two bits feed the native chant and guard consumer at `0x007B95D0`
that the body-part page records under
[bytes +0x01 and +0x02](../actor/battle-npc-body-parts.md#bytes-0x01-and-0x02).
`0x007B9616..0x007B9628` there extract bits 17 and 16 of its argument with
the two chant nibbles. UNPROVED: selector 1 and selector 2 are the two hands.
The only lead is the analogy with the hand argument of `_getSubStatChant` on
that page. No instruction here names them.

## `_getSubStatMotionPack`

STATIC. `0x006FA100` reads no argument cell. After the shared read through
`0x0075C210` it executes `movzx ecx, al` (`0x006FA126`) and pushes that value
as an int through `0x00584F70` (`0x006FA13A`). `0x00585430` returned the full
word at `E +0xFE` in `eax`, so the callback discards bits 8 to 15.

The store is `0x00588C75..0x00588C79`, which copies the word at application
`+0x06` of `0x0144` to `E +0xFE`. The same routine copies the full word into
the scene event of subtype `0x3B` (`0x00588CAB..0x00588D04`), so the native
consumer of that event can see the high byte while the script cannot.

## `_getGear`

The contract is recorded in the linked Chara state reads section. This page
adds the writers of `E +0x210`, which that section leaves open.

STATIC. The byte scan finds three stores and one load of a word at `+0x210`
of a register base with a 16 bit operand. A fourth store, at `0x0042BFF1`, has
`esp` as its base and writes a stack local, so it is not an element write.

| Site | Routine | Value stored |
| --- | --- | --- |
| `0x0058B5E6` | constructor `0x0058B4E0` | 0, from `ebx` cleared at `0x0058B52D` |
| `0x0058CF2A` | `0x00CF` case of the element switch, arm taken when `0x004D7490` and `0x004D6750` differ (`0x0058CF08`) | the word at message `+0x28` |
| `0x0058E248` | case `0x51` of the element handler `0x0058E0C0`, slot 8 of the `CharaElement` table `0x00FA7C50` | the low word of the state value in `edx`, stored together with the byte pair at `+0x212` and `+0x213` |
| `0x0075C2EE` | accessor `0x0075C2E0` | load only |

The `0x00CF` word is the move state at wire offset 40, see
[c2s report and remote actors](../actor/locomotion-selection.md#c2s-report-and-remote-actors).
The slot 8 store is the pair update that
[the second byte section](../actor/position-report-cadence.md#second-byte)
describes. `0x005857A0` returns true when the dword at `E +0xF4` is 1 or 3,
and the routine then clears `edx` before the store (`0x0058E220..0x0058E22B`).
The store runs only when the compare at `0x0058E22D..0x0058E23E` finds a
change, and only after the four byte tests at `0x0058E1E9..0x0058E20C`. The
second of those bytes is the `sete` result at `0x0058E1BF..0x0058E1C1`, which
compares the same two keys as the `0x00CF` case, so the store runs only for
the element whose key equals the self key. The other three tests are in
[Element gates](../actor/position-report-cadence.md#element-gates).

STATIC. The self arm of `0x00CF` (`0x0058CF0C..0x0058CF24`) does not write
`+0x210`.

INFERRED, on the condition that the three stores are the only writers. For an
element whose key is not the self key `_getGear` returns the last `0x00CF`
move state word. For the self element it returns the state of the last report
that passed the tests above, or 0 while main state `+0xF4` is 1 or 3.

## Absent and unready actors

STATIC. The four callback bodies load `P +0x04`, `P +0x0C`, `P +0x1C` and, in
Waste and Guard, `P +0x10`, and nothing else from `P`. The readiness bytes
that other routes test, such as `CharaBase +0x5C` and the class binding
`+0x7D` of the
[ChangeActorSubStatStatus receiver](../event/actor-substat-receiver.md), are
not read in the callbacks or the accessors. The key passed to the registry
find is the dword at `P +0x0C`. The body of `0x00CC7510` was not read for
this page.

STATIC. `0x004DE190` returns 0 at `0x004DE19D` when the key is `0xC0000000`
and at `0x004DE1F9` when the map search ends at the end node. The accessors
pass that result straight to the field read: `0x0075C1DE..0x0075C1E0`,
`0x0075C21E..0x0075C220` and `0x0075C2EE`.

INFERRED. An identity with no registered element therefore produces a load
from address `0xF8` (Waste and Guard), `0xFE` (MotionPack) or `0x210` (Gear).
Those are reads of low addresses with no value to return. Nothing on the path
substitutes a default, so there is no nil, 0 or false result for this case.

STATIC. `0x0058B555..0x0058B562` store 0 at `+0xF8`, `+0xFC` and `+0xFE` and
`0x0058B5E6` stores 0 at `+0x210`. `ebx` holds 0 from `0x0058B52D` through
those stores.

INFERRED. A registered element that has received neither `0x0144` nor a move
state holds the constructor values, and the four natives then return 0,
false, 0 and 0. This assumes no other writer of `+0xF8` and `+0xFE`, which
were not scanned. The zero store at `+0xFC` also answers
the mode word question that
[the mode change callback section](../actor/battle-npc-body-parts.md#the-mode-change-callback)
leaves open, on the condition that `0x0058B4E0` is the only constructor of
the element. That condition was not checked here.

Argument failures follow the general routes. An omitted or nil argument to
Waste or Guard becomes a tag 6 cell that the int reader rejects, see
[typed cell readers](native-argument-failure-routes.md#typed-cell-readers-and-0x00cca730).
A value that is not a number becomes 0, which selects bits 30 and 31 in Waste
and false in Guard.

## Server-facing consequences

INFERRED, as leads for an implementation that sends `0x0144`.

- The four Waste fields are spread over selector values 0, 1, 5 and 6. A
  server that fills byte `+0x03` cannot assume that selectors 1 to 4 map to
  its four bit pairs in order.
- The Guard selectors are in reverse bit order: selector 1 is the higher bit.
- A motion pack value above 255 is truncated for the script and kept for the
  scene event.
- `_getGear` reflects only `0x00CF` for a remote actor. The scan found no
  other receive case storing the word.

## Open

- What the names Waste, Guard, MotionPack and Gear denote and what each
  selector value means. The only script callers of the three sub-stat natives
  are in the debug command script, whose body was not read.
- Why Waste accepts 0, 1, 5 and 6 and returns 0 for 2, 3 and 4. A shared
  selector enumeration with another native is a lead and was not traced.
- Whether selector 1 and selector 2 of Guard are the two hands. The consumer
  `0x007B95D0` was not traced past the bit extraction.
- The run time outcome of the low address loads for an identity with no
  element, and whether any caller can reach the natives in that state. The
  insert and erase sites of the registry map were not traced.
- Whether the identity at `ExecuteParameters +0x0C` can differ from the
  identity of the `CharaElement` that belongs to the receiver control.
- Whether `0x0058B4E0` is the only constructor that produces an element in
  the registry.
- Writers of `E +0x210` that use an indirect or computed address, a block
  copy, or a byte or dword store that overlaps the word. The scan covers only
  the 16 bit `disp32` forms listed under Input and method.
- Writers of `E +0xF8` and `E +0xFE` other than `0x00588C50` and the
  constructor.
- Whether `0x00CC7510` or the object `X` it leads to depends on the receiver
  control.
- The native consumer of the motion pack word in the subtype `0x3B` scene
  event.
