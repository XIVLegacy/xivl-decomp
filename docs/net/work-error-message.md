# Work ErrorMessage class and work-update fault handling

`Component::Lua::GameEngine::Work::ErrorMessage` is the message catalog of the
Lua game engine's work system. This page records who builds and holds it, what
its 73 message slots do in this build, which code calls them and what follows
each call. It also records that the bodies of the `0x0137` property parser
and of the scalar writer apply routines hold no load of the catalog pointer.

[Actor work property stream](work-property-stream.md) owns the record grammar
and what the parser does with an unknown property hash, a width and a record
that leaves the stream. [Work request queue](work-request-queue.md) owns the
request deque. [Widget work members](../script/widget-work-members.md#member-creation)
owns the member creation routine that holds one of the three call sites. The
[delegate command page](../script/delegate-command-producer.md) and the
[define-class page](../script/define-class-repeat-definition.md#failure-reports)
own the `ErrorHandler` reporters and handler slots. None of that is restated
here.

## Identity and method

| Item | Identity |
|---|---|
| Executable | `ffxivgame.exe`, FINAL FANTASY XIV 1.23b, build `2012.09.19.0001` |
| Size | `15996808` bytes |
| SHA-256 | `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9` |
| Image base | VA `0x00400000` |
| Tools | `llvm-objdump -d` over the file. Python reads of vtable cells, strings and data through the PE section table. Python scans of `.text` for `call` and `jmp` rel32 targets, for absolute pointers and for the load pattern below, with Capstone `5.0.7` decoding each hit. zword `decompile` of `0x00D2AB60` as a lead, confirmed against the disassembly |
| RTTI | `config/ffxivgame.rtti.json` rows for vtables `0x0110F324` and `0x0110F454`, 74 slots each |

All addresses are VAs. STATIC is read from instructions or data. INFERRED is an
interpretation. UNPROVED was not established. This was static analysis,
without client execution.

## Verdict

| Claim | Tier | Section |
|---|---|---|
| The engine constructor `0x00CDC410` allocates the 4-byte object, builds it through `0x00D18EA0` and stores it at engine `+0x1D4`. No other rel32 call reaches `0x00D18EA0` and the vtable immediate occurs once in `.text` | STATIC | [Construction and holder](#construction-and-holder) |
| `ErrorMessageInterface` slots 1 to 73 are the pure-call stub `0x009D364D` | STATIC | [Vtables](#vtables) |
| `ErrorMessage` slots 1 to 73 are 73 separate 33-byte bodies that differ only in the `ret` immediate. Each returns a copy of the string object at `0x01266B10` and reads neither `this` nor an argument | STATIC | [Slot bodies](#slot-bodies) |
| The string object at `0x01266B10` is empty in the file image | STATIC | [Slot bodies](#slot-bodies) |
| Every message the catalog returns at run time is the empty string | INFERRED | [Slot bodies](#slot-bodies) |
| Three sites dispatch through the object: slot 29 at `0x00D1D347`, slot 68 at `0x00D2AC6D` and slot 67 at `0x00D2ACE2` | STATIC | [Call sites](#call-sites) |
| No other `mov r32, [r32+0x1D4]` load in `0x00CC0000..0x00D4FFFF` reads the engine field | STATIC | [Call sites](#call-sites) |
| The bodies of the `0x0137` parser `0x00775180` and of the scalar writer routines `0x00D2F8B0..0x00D30550` hold no load of a `+0x1D4` object field, so they make no direct `ErrorMessage` dispatch | STATIC | [Work update faults](#work-update-faults) |
| The slot 29 site passes the returned string to `0x00CD4370`, which calls `0x00CF38A0` on every path | STATIC | [After the call](#after-the-call) |
| The slot 67 and slot 68 sites report through `0x00CD3E70` after the lookup calls of their arm have run, and the member walk continues | STATIC | [After the call](#after-the-call) |
| The purpose of the 70 slots that no site calls | UNPROVED | [Open](#open) |

## Construction and holder

STATIC. `0x00D18EA0` is three instructions: it copies `ECX` to `EAX`, stores
`0x0110F454` at `[EAX]` and returns. Its only rel32 caller is `0x00CDC68E` in
the engine constructor `0x00CDC410`. That site allocates 4 bytes through
`0x009D1B35` (`0x00CDC670..0x00CDC677`), calls the constructor when the
allocation is not null and stores the result at engine `+0x1D4`
(`0x00CDC697`). The object therefore holds a vtable pointer and no data.

The store follows the `ErrorHandler` store at engine `+0x1CC`
(`0x00CDC65B..0x00CDC664`), which the
[define-class page](../script/define-class-repeat-definition.md#failure-reports)
records.

STATIC. A routine that starts at `0x00CDC040` loads `+0x1D4` at `0x00CDC15E`
and, when it is not null, calls slot 0 with argument 1
(`0x00CDC16D..0x00CDC173`). INFERRED: it is the engine teardown, from that
deleting call. Slot 0 of both
vtables is `0x00D18EC0`, which stores the interface vtable `0x0110F324` at
`[ECX]` and frees the object through `0x009D1B17` when bit 0 of the argument
is set.

STATIC. The immediate `0x0110F454` occurs once in `.text`, in the instruction
at `0x00D18EA2`. The immediate `0x0110F324` occurs twice, in the instruction
at `0x00D18EB0`, which with a `ret` forms a two-instruction body that has no
rel32 caller, and in the instruction at `0x00D18EC8` in slot 0.

STATIC. `0x00CF3EE0` makes four calls on the state at `[ECX]`
(`0x00CF3EED..0x00CF3F10`): `0x00DCE380` with the dword at `0x0130D4E0`,
`0x00DCE460` with index `0xFFFFD8F0`, `0x00DCE090` with index -1 and
`0x00DCDB00` with -2. It returns the `+0x1D4` field of the pointer that the
third call returned (`0x00CF3F15`). No rel32 call or jump targets it and no
file-backed dword holds its address. INFERRED: the sequence is a Lua registry
lookup of a userdata, from the registry index `0xFFFFD8F0`.

## Vtables

STATIC. Cells read from the file.

| Vtable | Class | Slot 0 | Slots 1 to 73 |
|---|---|---|---|
| `0x0110F324` | `Component::Lua::GameEngine::Work::ErrorMessageInterface` | `0x00D18EC0` | `0x009D364D` in every cell |
| `0x0110F454` | `Component::Lua::GameEngine::Work::ErrorMessage` | `0x00D18EC0` | The 73 targets below |

`0x009D364D` pushes the dword at `0x01364654`, calls `0x009DF187` and calls
the pointer that returns when it is not null. INFERRED: it is the compiler's
pure virtual call stub, so the interface declares 73 pure virtual methods. The
rest of its body was not read.

The dword after slot 73 of `0x0110F454`, at `0x0110F57C`, is the start of the
string `Component::Lua::GameEngine::Functor::Execute`, which bounds the table
at 74 slots.

## Slot bodies

STATIC. Each of slots 1 to 73 points at its own body. The bodies sit `0x30`
apart from `0x00D17EC0` through `0x00D18C40`. Each is 33 bytes and 11
instructions, followed by 15 bytes of `int3`. A byte comparison of all 73
found them identical except for the displacement of one call, which resolves
to `0x00447200` in every body, and the 16-bit `ret` immediate.

The body, by instruction:

1. Pushes `ECX` and `ESI`. The pushed `ECX` only reserves a local dword.
2. Loads the first stack argument into `ESI`. It is the caller's result
   buffer.
3. Pushes the address `0x01266B10`, moves `ESI` to `ECX`, zeroes the local
   and calls `0x00447200`.
4. Returns `ESI` in `EAX` with `ret N`.

`0x00447200` is the string copy constructor. It sets the inline buffer pointer
at `+0x00`, capacity `0x40` at `+0x04`, length 1 at `+0x08`, then sizes the
destination to source `+0x08` and copies that many bytes from the source
pointer (`0x0044720D..0x00447242`). The sizing routine `0x00447010` stores
its first argument at `+0x08` (`0x0044709E`). The sibling `0x00447260` builds
the same layout from a C string and passes its length plus 1 to
`0x00447010` (`0x004472AE..0x004472B4`), so the length field counts the
terminator.

STATIC. The object at `0x01266B10` is file-backed in `.data`. Its image holds
pointer `0x01266B22` at `+0x00`, which is its own inline buffer at `+0x12`,
capacity `0x40`, length 1, and a zero byte at the buffer start. That is the
empty string. [Lua call function bridge](../script/lua-call-function-bridge.md)
records the same object as an operand.

INFERRED. The object is empty at run time and each slot returns an empty
string. The basis is the image content and the use of the same address as a
default. The dword `0x01266B10` occurs 464 times in `.text`, 301 of them
after a `push imm32` opcode byte. A run time store into it was not
excluded.

No body reads `this`, the vtable or any argument other than the result
buffer. The only call in each body is the one to `0x00447200` and the only
data reference is `0x01266B10`. The only effect of a slot is the returned
string.

The `ret` immediate is the stack byte count that the slot removes, which
includes the result buffer pointer. With 4-byte stack arguments a slot with
`ret 0x08` takes one argument after the buffer and a slot with `ret 0x30`
takes eleven. INFERRED: the widths of individual arguments were not read, so
an 8-byte argument would lower a count.

| Slot | Target | `ret` | Slot | Target | `ret` | Slot | Target | `ret` |
|---:|---|---:|---:|---|---:|---:|---|---:|
| 1 | `0x00D17EC0` | `0x08` | 26 | `0x00D180D0` | `0x0C` | 51 | `0x00D18820` | `0x10` |
| 2 | `0x00D17EF0` | `0x0C` | 27 | `0x00D18100` | `0x14` | 52 | `0x00D18850` | `0x1C` |
| 3 | `0x00D17F20` | `0x08` | 28 | `0x00D18130` | `0x14` | 53 | `0x00D18880` | `0x14` |
| 4 | `0x00D17F50` | `0x1C` | 29 | `0x00D18400` | `0x08` | 54 | `0x00D188B0` | `0x20` |
| 5 | `0x00D17F80` | `0x14` | 30 | `0x00D18430` | `0x08` | 55 | `0x00D188E0` | `0x18` |
| 6 | `0x00D17FB0` | `0x0C` | 31 | `0x00D18460` | `0x08` | 56 | `0x00D18910` | `0x18` |
| 7 | `0x00D17FE0` | `0x14` | 32 | `0x00D18490` | `0x18` | 57 | `0x00D18940` | `0x14` |
| 8 | `0x00D18010` | `0x18` | 33 | `0x00D184C0` | `0x18` | 58 | `0x00D18970` | `0x14` |
| 9 | `0x00D18160` | `0x10` | 34 | `0x00D184F0` | `0x18` | 59 | `0x00D189A0` | `0x14` |
| 10 | `0x00D18190` | `0x14` | 35 | `0x00D18520` | `0x24` | 60 | `0x00D189D0` | `0x1C` |
| 11 | `0x00D181C0` | `0x14` | 36 | `0x00D18550` | `0x28` | 61 | `0x00D18A00` | `0x14` |
| 12 | `0x00D181F0` | `0x10` | 37 | `0x00D185B0` | `0x30` | 62 | `0x00D18A30` | `0x14` |
| 13 | `0x00D18220` | `0x14` | 38 | `0x00D18580` | `0x30` | 63 | `0x00D18A60` | `0x08` |
| 14 | `0x00D18250` | `0x0C` | 39 | `0x00D18610` | `0x30` | 64 | `0x00D18A90` | `0x08` |
| 15 | `0x00D18280` | `0x18` | 40 | `0x00D185E0` | `0x30` | 65 | `0x00D18AC0` | `0x08` |
| 16 | `0x00D182B0` | `0x18` | 41 | `0x00D18640` | `0x28` | 66 | `0x00D18AF0` | `0x0C` |
| 17 | `0x00D182E0` | `0x18` | 42 | `0x00D18670` | `0x1C` | 67 | `0x00D18B20` | `0x14` |
| 18 | `0x00D18310` | `0x1C` | 43 | `0x00D186A0` | `0x1C` | 68 | `0x00D18B50` | `0x14` |
| 19 | `0x00D18340` | `0x18` | 44 | `0x00D186D0` | `0x20` | 69 | `0x00D18B80` | `0x14` |
| 20 | `0x00D18370` | `0x1C` | 45 | `0x00D18700` | `0x1C` | 70 | `0x00D18BB0` | `0x08` |
| 21 | `0x00D183A0` | `0x08` | 46 | `0x00D18730` | `0x14` | 71 | `0x00D18BE0` | `0x08` |
| 22 | `0x00D183D0` | `0x08` | 47 | `0x00D18760` | `0x10` | 72 | `0x00D18C10` | `0x08` |
| 23 | `0x00D18040` | `0x14` | 48 | `0x00D187C0` | `0x28` | 73 | `0x00D18C40` | `0x08` |
| 24 | `0x00D18070` | `0x10` | 49 | `0x00D18790` | `0x24` |  |  |  |
| 25 | `0x00D180A0` | `0x14` | 50 | `0x00D187F0` | `0x28` |  |  |  |

## Call sites

STATIC. A scan of `.text` for `mov r32, [r32+0x1D4]` (opcode `8B`, mod 2,
displacement `0x000001D4`) found 83 loads, 11 of them in
`0x00CC0000..0x00D4FFFF`. Five of the 11 read the engine field: the teardown
at `0x00CDC15E`, the unreferenced accessor at `0x00CF3F15` and the three
dispatch sites below. The other six, from `0x00D451E3` through `0x00D47C07`,
each sit next to a `lea` of the `+0x1D0` field of the same object and do not
dispatch through the loaded value. INFERRED: they read a container field of
another class. Every other occurrence of the dword `0x000001D4` in that range
is a store, a stack slot offset or a stack frame size. The same pattern with
a SIB byte has 19 hits in `.text` and none in that range.

| Site | Slot | Arguments after the result buffer | Containing routine | Reporter |
|---|---:|---|---|---|
| `0x00D1D324..0x00D1D347` | 29 (`+0x74`) | The key string | Member creation `0x00D1CE10` | `0x00CD4370` at `0x00D1D36D` |
| `0x00D2AC35..0x00D2AC6D` | 68 (`+0x110`) | The results of `0x00CD2A30` on descriptor `+0x04` and on descriptor `+0x18`, the address of descriptor `+0x28`, and the result of `0x00CD2A30` on the second argument of the routine | `0x00D2AB60` | `0x00CD3E70` at `0x00D2AC85` |
| `0x00D2ACA7..0x00D2ACE2` | 67 (`+0x10C`) | The same four | `0x00D2AB60` | `0x00CD3E70` at `0x00D2ACFC` |

Both reporters take the returned string and are called on the object at
`+0x1CC` of the same object that supplied `+0x1D4`. At the slot 29 site that
object is the dword at `[EBX]`.

### Slot 29

The [member creation table](../script/widget-work-members.md#member-creation)
records the condition: no record in the receiver's chain matches the target
class name built from the key.

### Slots 67 and 68

STATIC. `0x00D2AB60` is a plain function with six stack arguments. Its third
argument is the object whose `+0x1C4`, `+0x1CC` and `+0x1D4` fields it reads,
INFERRED to be the engine from those three offsets. Its fifth argument points
at a 32-bit key, which the slot 6 caller writes with the one-dword store
`0x00CC9320`, and its sixth is a byte tested at `0x00D2AC0E` and
`0x00D2AC9D`, called the report flag here.

| Step | Sites | Effect |
|---|---|---|
| Group membership test `0x00D03540` on the classifier at `+0x1C4` fails | `0x00D2ABCF..0x00D2ABF2` | Looks the key up through `0x00CD8160` and, when found, passes the result to `0x00D121C0`. No report |
| Membership holds and `0x00D035D0` is true | `0x00D2ABF7..0x00D2AC2F` | Calls `0x00CDB0E0` with the key. Reports through slot 68 only when the flag is nonzero, classifier byte `+0x54` is nonzero and descriptor byte `+0x2C` differs from the byte at `0x0130D423` |
| Membership holds and `0x00D035D0` is false | `0x00D2AC90..0x00D2ACA5` | Calls `0x00CD8190`, then `0x00CD8210` with its result. Reports through slot 67 only when the flag is nonzero |

The two predicates are recorded in
[event base callback arguments](../event/event-base-callback-arguments.md).
The byte at `0x0130D423` has file value 2. Its address is the sync selector
that [SyncWriter property handlers](sync-writer.md) records. INFERRED: slot
68 is not reached for a member of the sync group, reading descriptor byte
`+0x2C` as the group byte of the member.

STATIC. `0x00D2AB60` has three rel32 callers.

| Caller | Routine | Flag |
|---|---|---:|
| `0x00D2AE28` | `ActorInformation` slot 6, `0x00D2AD70` | 1 |
| `0x00D2C7FF` | `ActorInformation` slot 27, `0x00D2C710` | 0 |
| `0x00D2C972` | `ActorInformation` slot 27, `0x00D2C710` | 0 |

`ActorInformation` is vtable `0x0110FF0C`. Of these three calls only the one
in slot 6 passes a nonzero flag. Slot 6
returns at once when the dword at its storage argument is zero
(`0x00D2AD9A`). Otherwise it calls `0x00D12040` on that storage with
descriptor `+0x2C` and `+0x14`, builds the key from the result through
`0x00CC9320` and passes it to `0x00D2AB60` (`0x00D2ADFE..0x00D2AE28`).

STATIC. Slot 6 of the scalar descriptors is `0x00D25C50`, a bare `ret 0x1C`.
That holds for `Integer16Information` (`0x0110FCB4`),
`IndividualIndexInformation` (`0x0110FFFC`), `TimerInformation`
(`0x0110FF84`) and `InitializeInformation` (`0x0110FA84`).

STATIC. The walker `0x00D1D600` calls slot 6 of each member descriptor of one
group with the addresses `0x0130D78C`, `0x0130D798` and `0x0130D79C` as its
last three arguments (`0x00D1D673..0x00D1D68F`). INFERRED: they are index
sentinels, from the compares against the dwords at `0x0130D78C` and
`0x0130D79C` in slot 6 (`0x00D2ADC0`, `0x00D2ADCE`). `0x00D16150` calls the
walker once for each nonzero dword at its receiver `+0x60`, `+0x64` and `+0x68`, with the
group bytes from `0x01377FB9`, `0x0130D422` and `0x0130D423`
(`0x00D1619C..0x00D161E7`). `0x00D1C210` calls it when its receiver `+0x48`
is not zero (`0x00D1C224`), and its two callers, `0x00D21787` and
`0x00D217B9`, are in `NestingInformation` slot 6 `0x00D21750`.
`ArrayInformation` slot 6 is `0x00D21F00` and loads slot 6 of the object at
its receiver `+0x14` (`0x00D21F46`). `0x00D16150` is called from `0x00CE4CE9`
and `0x00CE51CF`.

INFERRED. Slots 67 and 68 report an actor-reference member whose stored key
belongs to a registered key group when the per-record member walk visits it.
They are not reached through slot 27, which passes flag 0.
[Work type descriptors](../script/work-type-descriptors.md) records slot 27
as the store that the write routine calls.

## Work update faults

STATIC. Neither the parser body nor the writer bodies load the catalog
pointer. Whether a routine they call reaches one of the three sites was not
traced.

| Fault | Routine | `ErrorMessage` call | Recorded behavior |
|---|---|---|---|
| Property hash not in the context map | `0x00775180` | None | [Skipped by its width](work-property-stream.md#property-record) |
| Width that does not match the registered type | Writer slot 6 bodies `0x00D2F8B0..0x00D30550` | None | [Copied by width](work-property-stream.md#writer-apply-and-width) |
| Record that starts at or past the stream length | `0x00775180` | None | [Calls `0x009D22B4`](work-property-stream.md#out-of-range-input) |
| Record that starts inside the stream and runs past it | `0x00775180` | None | [No check](work-property-stream.md#out-of-range-input) |
| Update for an actor with no context | `0x00775A30` | None | [Cached](work-request-queue.md#update-before-the-actor) |

The basis for the "None" column is the load scan above, so "None" means no
direct dispatch from the named routine. `.text` holds no `mov r32,
[r32+0x1D4]` load between `0x0071E653` and `0x007E25CF`, which covers
`0x00775180` and `0x00775A30`. The one SIB-form hit in that span, at
`0x00774589`, reads the stack slot `ESP+0x1D4`. The other occurrences of the
dword in `0x00775180`, at `0x0077532B`, `0x007753D0` and `0x00775497`, are
`lea` instructions on `ESP+0x1D4`. The hits at `0x0071E652` and the four from
`0x007E25D0` through `0x007E2658` load offset `0x1D4` of a vtable and jump to
or call the result. The span `0x00D2F8B0..0x00D30550` holds no occurrence of
the dword `0x000001D4` at all.

An index outside an array and an unknown group have no separate check in the
parser. A property is addressed only by its hash, so both arrive as a hash
that is or is not in the map.

So the parser and the writer bodies build no message text from this class
for a malformed `0x0137` stream. What they do with it is what
[the stream page](work-property-stream.md) records.

## After the call

### Slot 29 site

STATIC. `0x00CD4370` takes the returned string, appends the newline string at
`0x0110E544` and the string that `0x00CD3280` builds, pushes the result
through `0x00CF3340` and calls `0x00CF38A0` (`0x00CD43A5..0x00CD447F`).
[Require reentry](../script/require-reentry.md) records that `0x00CF38A0`
ends in `lua_error` `0x00DCEBC0`. INFERRED from that record: the member
creation routine does not return to its caller on this arm, and the member is
not created. INFERRED: with an empty catalog string the error text starts
with the newline.

### Slot 67 and 68 sites

STATIC. Both arms have finished their lookup calls before the catalog call.
`0x00CD3E70` then receives the string, the string is destroyed through
`0x00446F50` and `0x00D2AB60` returns to slot 6 (`0x00D2AC6F..0x00D2AD3C`).
Between the reporter call and the return `0x00D2AB60` makes no other call
than the string destructor and the stack cookie check `0x009D20F4`. When the
walker `0x00D1D600` is the caller of slot 6, it advances through
`0x00D1F540` and loops (`0x00D1D691..0x00D1D6A6`).

What `0x00CD3E70` does with the text, including the stack trace it appends
and the handler slot it calls, is recorded in the
[delegate command page](../script/delegate-command-producer.md). That page
also records the Client handler slot 4 `0x0076F360`. INFERRED: its arm for
text with neither bracket prefix would receive this report when that handler
is installed.

## Unreferenced helpers next to the class

STATIC. Two routines beside the slot bodies have no rel32 caller and no
file-backed pointer.

| Routine | Observed effect |
|---|---|
| `0x00D17E40` | Compares a group byte with `0x01377FB9`, `0x0130D422` and `0x0130D423` and returns `save` (`0x0110F308`), `temp` (`0x0110F310`), `sync` (`0x0110F318`) or a copy of `0x01266B10` |
| `0x00D18C70` | Copies a name. When a second string is not empty it appends `.` (`0x0110F2FC`) and that string. On that arm only, when an index differs from the dword at `0x0130D78C`, it also builds `[` (`0x0110F304`), the index plus 1 converted with base argument 10 through `0x00454ED0` and `]` (`0x0110F300`) and appends their concatenation |

INFERRED. They are the group-name and member-path formatters of message
bodies that this build does not contain.

## Open

- The declared purpose of each slot. Only the argument count of each and the
  three call sites are established. Slots other than 29, 67 and 68 have no
  observed caller.
- Whether any routine stores into the string object at `0x01266B10` at run
  time.
- The callers `0x00CE4C60` and `0x00CE5140` of `0x00D16150`, and so which
  event starts the member walk that can reach slots 67 and 68. Whether that
  walk runs as part of a server work update was not traced.
- The identities of `0x00CDB0E0`, `0x00CD8190` and `0x00D121C0` in
  `0x00D2AB60`, and what sets classifier byte `+0x54`.
- The string that `0x00CD3280` contributes to the slot 29 error text.
- The return of `0x00CF19C0` inside `0x00CD3E70` for these two reports, which
  decides whether the handler slot is called.
- The 72 loads of a `+0x1D4` field outside `0x00CC0000..0x00D4FFFF`, and the
  19 SIB-form loads, were not traced. A copy of the catalog pointer held
  elsewhere would not show in the load scan.
- Whether the routine at `0x00CDC040` is the engine destructor.
- The width of each slot argument, and so the exact argument count behind
  each `ret` immediate.

## Reproduction

```text
llvm-objdump -d --no-show-raw-insn --start-address=0xD17E40 --stop-address=0xD18F20 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --start-address=0xCDC63D --stop-address=0xCDC6A0 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --start-address=0xCDC15E --stop-address=0xCDC178 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --start-address=0xD1D2F3 --stop-address=0xD1D38B ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --start-address=0xD2AB60 --stop-address=0xD2AE60 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --start-address=0xD1D600 --stop-address=0xD1D6B0 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --start-address=0xD16150 --stop-address=0xD161F0 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --start-address=0xCD4370 --stop-address=0xCD44B0 ffxivgame.exe
llvm-objdump -d --no-show-raw-insn --start-address=0x447200 --stop-address=0x4472D4 ffxivgame.exe
```

Read 75 dwords at VA `0x0110F324` and at `0x0110F454`, 32 bytes at
`0x01266B10`, the strings from `0x0110F2FC` through `0x0110F31C` and the byte
at `0x0130D423`. Search `.text` for the bytes `8B`, a mod 2 ModRM byte and
`D4 01 00 00`, and for rel32 `call` and `jmp` instructions that resolve to
`0x00D18EA0`, `0x00D2AB60`, `0x00CF3EE0`, `0x00D17E40` and `0x00D18C70`.
