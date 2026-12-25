# Event condition binding state

The event condition pages share a set of open items: the run-time value of
three zero-fill bytes, the writers of the condition status byte, the element
gate in front of the message switch, the lifetime of the per-actor condition
vectors and the talk scan. This page closes the ones that static reading can
close and links the ones that other pages already own.

The three cells have no encoded store anywhere in the file. The status byte has
four stores. The condition vectors have seven append sites and one destroy
helper that only the owning control object's destructor calls. No receiver
class name denotes a removal, and no direct callee of the swept vector sites
erases one element.

## Input and method

Retail Windows 1.23b `ffxivgame.exe`, PE32 x86, `15996808` bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs. No client ran.

- Instructions were read from `llvm-objdump` 21.0.0 output (Intel syntax) of
  the file. Sweeps over an address range are linear disassembly of that range,
  so an instruction that the sweep decodes out of alignment can be missed.
- Address references were found with a Python byte scan that tests every
  4-byte window of the file, at every byte offset, for a little-endian value in
  a given range. It finds each absolute address encoded as an immediate or a
  displacement. It does not find a pointer computed at run time.
- Direct callers were found with a Python scan of `.text` for `E8` and `E9`
  rel32 targets.
- Vtable cells and image bytes were read through the PE section table. Class
  names come from `config/ffxivgame.vtable_slots.jsonl`.
- A zword decompile of `0x008935B0` served as a lead only.

Tiers are STATIC (read from instructions or data), INFERRED and UNPROVED.

## Verdict

| Claim | Tier | Section |
|---|---|---|
| `0x0134C3FD`, `0x0134C3FE` and `0x01355296` are encoded only as byte reads: 2, 10 and 2 sites | STATIC | [Cells](#cells) |
| No instruction materializes the address of any of the three cells | STATIC | [Cells](#cells) |
| The two neighbouring addresses that are passed by pointer, `0x0134C3FC` and `0x01355294`, reach code that reads one byte and stores nothing | STATIC | [Pointer escapes](#pointer-escapes) |
| The three cells hold 0 for the whole run | INFERRED, a store through a pointer computed at run time is not excluded | [Cells](#cells) |
| Condition `+0x58` has four stores: two constructors and the two slot 9 bodies | STATIC for the swept ranges | [Status byte](#status-byte) |
| Condition `+0x58` has six readers, all of which compare it with `byte[0x012C3F77]` | STATIC for the swept ranges | [Status byte](#status-byte) |
| No reader tests the status of a notice or command condition | STATIC for the swept ranges and the direct callers of the scans | [Status byte](#status-byte) |
| Element `+0x92` has one store of 1, two stores of 0, one store of a register byte and two readers | STATIC for the swept range | [Element gate](#element-gate) |
| Each condition vector is emptied only by `0x0071DCF0`, called from the destructor of the control object that owns it | STATIC for the direct calls and the swept ranges | [Vector lifetime](#vector-lifetime) |
| The LuaActorImpl destructor does not destroy the control object or its vectors | STATIC | [Vector lifetime](#vector-lifetime) |
| The seven append functions call no lookup, so an equal name adds a second object | STATIC for the append functions. The arrival paths are on the linked pages | [Re-send and reset](#re-send-and-reset) |
| No receiver class name denotes a removal, and no direct callee of the swept vector sites erases one element | STATIC for the class list and the callee set | [Single removal](#single-removal) |
| A registered notice or command condition cannot be changed by a message | INFERRED, virtual callers of slot 9 are not enumerated | [Single removal](#single-removal) |
| The talk scan returns the newest condition with status 1 and ignores its predicate argument | STATIC | [Talk scan](#talk-scan) |
| `_executeTalk` also requires key 0 in the player's item package manager. `_executeEmote` does not | STATIC for the lookup, INFERRED for the manager identity | [Talk scan](#talk-scan) |

## Cells

Each cell lies in the part of `.data` with no file bytes, as
[the emote wire page](npc-emote-condition-wire.md#s2c-0x016c-fields) records.

The byte scan gives the layout around them.

| Address | Encoded references | Kind |
| --- | --- | --- |
| `0x0134C3A8` | `0x00F192FB`, `0x00F33160` | A static string object of `0x54` bytes, built from `ZoneInitDataNetIo` (`0x00FDF694`) by `0x00447260`. It ends at `0x0134C3FC`. |
| `0x0134C3FC` | `0x00894B53` | Address pushed. Owned by [event update producers](event-update-producers.md). |
| `0x0134C3FD` | `0x00891FF3`, `0x00899C01` | `mov cl, byte ptr` reads. |
| `0x0134C3FE` | the ten sites in [selector cell references](push-condition-receivers.md#selector-cell-references) | `movzx`, `cmp` and `mov` from memory. |
| `0x0134C3FF` | 19 sites | Reads, address pushes and one address load (`0x00899120`). Owned by [event update producers](event-update-producers.md). |
| `0x0134C400` | `0x00767EE0`, `0x00F1955F`, `0x00F33340` | The next static object, constructed by `0x0070AA10`. |
| `0x01355240` | `0x00F1F6EB`, `0x00F34D90` | A static string object of `0x54` bytes, built from `ClientSelectDataNNetIo` (`0x0105688C`). It ends at `0x01355294`. |
| `0x01355294` | 13 sites | Ten compares and three address pushes. |
| `0x01355295` | `0x008939D6`, `0x00893A06`, `0x00895A7C`, `0x0089735C` | Reads. |
| `0x01355296` | `0x0075AEEC`, `0x008993C4` | `mov cl, byte ptr` reads. |
| `0x01355297` | `0x006E61AF` | Address loaded, then one byte read at `0x006E61B4`. |
| `0x01355298`, `0x0135529C` | `0x00F1F7A5`, `0x00F1F7B5` | Dwords stored by two initializers. |

No address strictly between `0x0134C3A8` and `0x0134C3FC`, or between
`0x01355240` and `0x01355294`, is encoded anywhere. Each group of four bytes
therefore sits between two separately constructed objects, and each byte of a
group has its own reference set.

The initializer that builds each string is followed by a run of initializers
that store nothing. `0x00F19320..0x00F194E0` (29 functions) and
`0x00F1F710..0x00F1F790` (9 functions) each only pass a handler to `0x009D25C2`.
Every handler (`0x00F33170..0x00F33330`, `0x00F34DA0..0x00F34E20`) is a single
`ret`.

INFERRED from the above. The cells are byte-sized constant objects whose
constructor and destructor compile to nothing, so their zero-fill value is
their value. The enumerators of the same families with nonzero values are
image bytes, such as the type bytes 1, 2 and 3 at
`0x012C3F7A..0x012C3F7C` and the enabled status 1 at `0x012C3F77`. Which
initializer stub belongs to which cell is not established.

Consequences, all resting on that inference:

- `0x0134C3FD` = 0: a new condition has status 0 and is disabled.
- `0x0134C3FE` = 0: selector byte 0 builds the Block leaf and every other
  value builds the NonBlock leaf.
- `0x01355296` = 0: a zero priority byte stays 0, and NonBlock slot 8 returns
  0.

### Pointer escapes

A store into a cell would need a pointer to it. No instruction encodes the
address of `0x0134C3FD`, `0x0134C3FE` or `0x01355296` except the reads above.
The lower neighbours whose address is taken were followed.

- `0x0134C3FC`, pushed at `0x00894B53`. The
  [selector page](push-condition-receivers.md#selector-cell-references)
  records that the callee `0x0075E670` reads one byte and stores nothing.
- `0x01355294`, pushed at `0x0089360B`, `0x00893877` and `0x00894C10` as the
  third argument of slot 1 of the object at `[esi+0x08]`. The three slot 1
  bodies are `0x00893C80`, `0x00893DE0` and `0x00892720` (vtable cells
  `0x01057084`, `0x01057034` and `0x01057060`, the ClientSideBlock,
  ServerSideBlock and ClientSideNonBlock `Execution` classes). `0x00893C80`
  and `0x00892720` forward the pointer as the fourth argument of slot 11 of
  the object at their `+0x04`. `0x00893DE0` compares the pointed byte with
  `byte[0x01355294]` (`0x00893DF1..0x00893DF3`) and forwards the pointer the
  same way when they are equal. Each slot 11 body of the leaf classes
  (`0x00897D90`,
  `0x00897EE0`, `0x00898030`, `0x008981A0`, `0x00898310`, `0x00898760`,
  `0x008988D0`, `0x00898A40`, `0x00898BB0`) loads one byte through it and
  compares that with `byte[0x01355294]` (for TalkBlock at
  `0x00898B17..0x00898B20`). NoticeNonBlock slot 11 (`0x00892860`) is a bare
  `ret 0x10`. OwnerAbsence slot 11 (`0x00899D00`) tail jumps to slot 11 of the
  object at its `+0x5C`. None of these bodies stores through the pointer.

## Status byte

The sweep covered `[0x00891000, 0x0089B000)` (the `Event` classes) and
`[0x0071C000, 0x0072A000)` (the vector helpers) for byte accesses at
displacement `0x58` off a general register.

| Site | Function | Access |
| --- | --- | --- |
| `0x00891FF9` | base constructor `0x00891FB0` | store of `byte[0x0134C3FD]` |
| `0x00899C07` | OwnerAbsence constructor | store of `byte[0x0134C3FD]` |
| `0x00899056` | slot 9 `0x00899050` | store of the byte at the third argument |
| `0x00894E46` | Push slot 9 `0x00894D30` | store of the byte at the third argument |
| `0x0071D1F3` | `0x0071D1D0`, emote reverse scan | compare |
| `0x0071DA32` | `0x0071DA00`, forward scan behind `_isTalkable`, `_isEmotable`, `_isPushable` | compare |
| `0x0071DF53` | `0x0071DF30`, talk reverse scan | compare |
| `0x00892900` | circle and fan matcher | load, compared at `0x00892903` |
| `0x00892930` | trigger box matcher | load, compared at `0x00892933` |
| `0x00894D58` | Push slot 9 `0x00894D30` | load of the old value before the store, compared at `0x00894D63` |

The six readers hold the six encoded references to `0x012C3F77`. Two stores
at `0x0071FD04` and `0x0071FD79` in the second range write records laid out
at a `0x5C` byte stride. Offset 0 of each record is the receiver of the string
helper `0x00447450` and a dword is stored at `+0x54`. A condition has its
vtable at offset 0 and its string at `+0x04`, so these records are not
conditions.

`0x00899050` fills thirteen vtable cells: slot 9 of `Base`, `Command`,
`CommandBlock`, `CommandNonBlock`, `Emote`, `EmoteBlock`, `EmoteNonBlock`,
`Notice`, `NoticeBlock`, `NoticeNonBlock`, `Talk`, `TalkBlock` and
`TalkNonBlock`. The three `Push` tables hold `0x00894D30`.

No reader lies on a path that scans a notice or command vector. The talk
scan is reached only through `0x00720730`, whose three direct calls form
`+0xE8`. The emote scan is reached only through `0x00720810`, whose two direct
calls (`0x006EDB65`, `0x00704D16`) form `+0xF8`. The forward scan is reached
only through `0x0071DE70`, whose three direct calls (`0x00706AB0`,
`0x00706AF0`, `0x00706B30`) form `+0xE8`, `+0xF8` and `+0x108`. The two
matchers and `0x00894D30` belong to push conditions. Within the swept ranges
the status of a notice or command condition is therefore stored at
construction and not tested.
[SetEventStatus](../net/set-event-status.md#apply) records that s2c `0x0136`
cannot address those two families either.

A wider sweep of `[0x006D0000, 0x008B0000)` for the same store form finds
further sites (`0x006D7C7D`, `0x006D7D69`, `0x006FB0C9`, `0x006FB223`,
`0x006FB2D5`, `0x00716807`, `0x00717DA4`, `0x007184CC`, `0x007D4A56`) and the
eight sites at `0x0089D45E..0x0089DECE`, which the receiver pages own. The
nine other sites were read only at the store. `0x00716807`, `0x00717DA4` and
`0x007184CC` write a record with the same `+0x54` dword and `+0x58` byte as
the `0x5C` stride form above. `0x006FB0C9` and `0x006FB223` write a record
whose offset 0 dword is compared with -1. `0x006D7C7D` and `0x006D7D69` write
a record whose offset 0 dword is copied from a register. `0x006FB2D5` writes
a record whose `+0x04` is the receiver of `0x00447450`.
`0x007D4A56` rewrites flag bits of a byte it has just loaded. INFERRED: none
of the nine writes a condition. The class of each written object was not
established. Callers of condition slot 9 other than `0x006E67C0` were not
enumerated, because the call is virtual.

## Element gate

The owners of this state are
[appearance admission before binding](../resource/attribute-resource-and-scene-binding.md#appearance-admission-before-binding)
and [actor add and remove](../net/actor-add-and-remove.md). They record that
s2c `0x00CA` sets element `+0x92`, that `0x00CC` clears it, and that
`0x00574AA0` calls slot 2 of the implementation at `*(E+0x80)`: `0x0075AB60`
(NullActorImpl, tests its byte `+0x50`) or `0x007595F0` (LuaActorImpl, returns
1).

One closure is added here. A sweep of `[0x004C0000, 0x005A0000)` finds six
byte accesses at displacement `0x92`:

| Site | Access |
| --- | --- |
| `0x004D8830` | compare with 0, in the admission predicate |
| `0x004D8863` | compare with 0, in the message switch `0x004D8860` |
| `0x004D88B0`, `0x004D88EA` | store of 0, in `0x004D8860` |
| `0x004DABE0` | store of a register byte |
| `0x004DCCDD` | store of 1 |

`0x00574AA0` has five direct references: a tail jump at `0x004D87FA` and calls
at `0x004D8843`, `0x004D8876`, `0x004DB05F` and `0x004DB36A`. Element code
outside the swept range was not searched.

## Vector lifetime

Each vector is a `0x10` byte object with begin at `+0x04`, end at `+0x08` and
capacity end at `+0x0C`. It holds pointers to conditions.

| Vector | Family | Append site | Destroy site |
| --- | --- | --- | --- |
| NpcBase `+0xE8` | Talk | `0x006F2A62` in `0x006F29B0` | `0x006F389A` |
| NpcBase `+0xF8` | Emote | `0x006F2B4C` in `0x006F2A90` | `0x006F388B` |
| NpcBase `+0x108` | Push | `0x006F23C7` in `0x006F2310`, `0x006F2DFA` in `0x006F2D00` | `0x006F387B` |
| NpcBase `+0x118` | Notice | `0x006F2F32` in `0x006F2E80` | `0x006F386B` |
| DirectorBase `+0x60` | Notice | `0x006F142F` in `0x006F1380` | `0x006ECFC9` |
| MyPlayer `+0xFC` | Command | `0x006F1CD2` in `0x006F1C20` | `0x006F9484` |

The seven append sites are all seven direct calls of `0x00725ED0`.

`0x0071DCF0` is the destroy helper. It calls `0x0071CDD0`, which calls slot 0
of each non-null element with argument 1 and writes 0 over the pointer
(`0x0071CDE0..0x0071CDF9`). It then erases the whole range through
`0x0071CC50` and frees the storage. It has six direct calls, the destroy
sites above, and twelve tail jumps from the unwind region
(`0x00E984A1..0x00E9A6D7`).

The destroy sites lie in three destructors:

| Destructor | Class (vtable stored) | Only direct caller | Deleting destructor cell |
| --- | --- | --- | --- |
| `0x006F37A0` | NpcBase (`0x00FD647C`) | `0x0073E7B3` in `0x0073E7B0` | `0x00FD647C`, slot 0 |
| `0x006ECF90` | DirectorBase (`0x00FD5D6C`) | `0x00721373` in `0x00721370` | `0x00FD5D6C`, slot 0 |
| `0x006F9310` | MyPlayer (`0x00FD785C`) | `0x007493E3` in `0x007493E0` | `0x00FD785C`, slot 0 |

`0x0073E7B0` has no direct caller and one encoded reference, the vtable cell.
The NpcBase constructor `0x006F3650` zeroes the three pointers of each of its
four vectors (`0x006F3686..0x006F36F7`).

Other uses of the vector addresses were collected from a sweep of
`[0x006D0000, 0x00730000)` and `[0x00890000, 0x008A2000)` for `lea` and `add`
forms of the displacements `0xE8`, `0xF8`, `0x108`, `0x118` and `0xFC`. The
DirectorBase displacement `0x60` is too common to sweep, so that vector rests
on the direct callers of the append and destroy helpers alone. On the other
five vectors the callees are the lookup `0x0071CA50` (also through the tail
jumps at `0x006E6886`, `0x006E6896` and `0x006E68A6`), the scans `0x00720730`,
`0x00720810` and `0x0071DE70`, the gate helpers `0x0071D7B0`, `0x0071D840` and
`0x0071D8D0`, the push setter `0x006F2310`, the append and the destroy helper.
None of them erases an element. Within the two ranges the range erase helper
`0x0071CC50` has four direct calls: `0x0071DD78` in the destroy helper,
`0x006F16C3` on a vector at `+0x10` of another object, `0x006EEDBF` on a
vector passed by pointer and `0x00722E44` in a resize helper. Seven further
sites form the same displacements on other objects or for an unidentified
use, and are listed under [Open](#open).

In the same ranges no instruction stores a dword at displacement `0xEC`,
`0xF0`, `0xFC` or `0x100` off a general register other than ESP, so the begin
and end pointers of the talk and emote vectors are not written in line. Dword
stores at `0x10C..0x124` exist. They lie in the MyPlayer constructor
`0x006F9140` and destructor `0x006F9310`, in the PrivateAreaBase constructor
`0x006F3D90`, and in functions that use the offset as one owned pointer
(`0x006E6209`, `0x006F94F5`, `0x006F959D`, `0x006F95DE`, `0x006F960E`,
`0x00706A7F`, `0x0070A3D4`, `0x006FB8DE`, `0x006F35F3`). None has the shape
of a vector pointer update on
an NpcBase, which is INFERRED from the store shapes and not from a class
identity for every function.

INFERRED from that: a registered condition stays in its vector, at its
position, until the control object is destroyed. An erase through a vector
pointer held in a register across a call boundary is not excluded.

The LuaActorImpl destructor `0x00759580` (reached from its deleting destructor
`0x00777F30`, slot 0 of `0x00FDFB2C`) stores the vtable, calls `0x00CC77F0` on
`+0x04` and stores the base vtable `0x00FDF98C`. `0x00CC77F0` is a store of 0
through ECX followed by `ret`. The destructor does not read the control
pointer at `+0x08`. Destroying the bound implementation therefore leaves the
control object and its conditions alone.

### Re-send and reset

- A condition message that arrives while a LuaActorImpl is installed is
  dropped, as the [binding window](../net/event-message-binding-window.md#slot-behaviour)
  records. It does not clear or replace anything.
- A condition message that arrives while a NullActorImpl is installed is
  queued and later appended, as the same page records. The seven append
  functions (`0x006F29B0`, `0x006F2A90`, `0x006F2310`, `0x006F2D00`,
  `0x006F2E80`, `0x006F1380`, `0x006F1C20`) contain no call of the lookup
  `0x0071CA50`, so an equal name adds a second object.
  [Shape slots](push-condition-containment.md#shape-slots) records the same
  for push conditions.
- The conditional reset `0x00574AB0` deletes the installed implementation
  through its slot 0 (`0x00574B05` or `0x00574B4B`) and either clears the
  holder (`0x00574B07`) or installs the result of slot 4 (`0x00574B4D`). For a
  LuaActorImpl slot 4 is `0x0076C040`, which returns the object built by
  `0x0076A090`. Neither arm calls a control object destructor directly.

UNPROVED: whether a later bind reuses the old control object, which would
keep the old conditions and append the re-sent ones behind them, or builds a
new one with empty vectors.
[Peer player job initialization](../actor/peer-player-job-initialization.md)
treats both cases as possible.

## Single removal

The namespace `Application::Lua::Script::Client::Command::Network` has 32
classes in the RTTI catalog: 31 with a `Receiver` suffix and
`StartServerOrderEventFunctionChecker::UnpackerFunctor`. Eight of them name a
condition or a status: `SetTalkEventConditionReceiver`,
`SetEmoteEventConditionReceiver`, `SetNoticeEventConditionReceiver`,
`SetCommandEventConditionReceiver`, the three
`SetPushEventConditionWith*Receiver` classes and `SetEventStatusReceiver`. No
class name in the namespace denotes a removal.

INFERRED from the class list, the callee set above and the
[SetEventStatus](../net/set-event-status.md#apply) page: the only message
effect on a registered condition is the status store of `0x0136`, which
reaches talk, emote and push conditions by name, and a notice or command
condition is not changed after it is registered.

## Talk scan

`0x00720730` takes the vector as ECX and a pointer to a one byte predicate
object. It builds reverse iterators over `[begin, end)`, pushes the predicate
byte by value and calls `0x0071DF30` (`0x0072079B`). That is the only direct
call of `0x0071DF30`.

`0x0071DF30` walks down from the end pointer. For each element it loads the
pointer at `[cursor-4]` and compares its byte `+0x58` with
`byte[0x012C3F77]` (`0x0071DF50..0x0071DF5D`). `0x0071DF30` does not read the
predicate byte that `0x00720730` pushes. `0x006EDB30` passes the address of a
stack byte it does not initialize (`0x006EDB31`).

`0x00720730` returns the matched condition pointer (`0x007207EF`) or 0
(`0x007207FC`). No name, priority or leaf class enters the choice. The
element nearest the end pointer whose status equals `byte[0x012C3F77]`, which
is 1 in the image, wins. Under the reading of `0x00725ED0` as an append at
the end, that is the last registered one.

It has three direct callers.

| Call | Caller | Use of the result |
| --- | --- | --- |
| `0x006EDB3C` | `0x006EDB30`, a wrapper that adds `0xE8` to ECX. Its only caller is `0x007048EA` | below |
| `0x00704BE4` | `0x00704B60`, `_canExecuteTalk` | [predicates](../net/set-event-status.md#_canexecutetalk-and-_canexecuteemote) |
| `0x006EE868` | Kick apply `0x006EE680`, type 1 | [readers](../net/set-event-status.md#readers) |

### `_executeTalk`

The name `_executeTalk` (`0x00FD6848`, pushed at `0x00730A49`) is registered
next to thunk `0x006DE660` (`0x00730997`), which jumps through virtual `+0xAC`.
MyPlayer cell `0x00FD7908` (`0x00FD785C + 0xAC`) holds `0x00704860`.

`0x00704860` returns a false byte through `0x00748870` unless every step
passes:

1. Player `+0x128` and `+0x12C` both equal `dword[0x0130C778]`
   (`0x00704889..0x007048A0`).
2. `0x006F51A0` on the player returns a manager, and `0x006E5BA0` on it with a
   pointer to a zero dword returns nonzero (`0x007048A6..0x007048C1`).
3. The object returned through `0x0071B980`, the scan target, has a nonzero
   byte `+0x5C` and a zero byte `+0x5D` (`0x007048DC..0x007048E6`).
4. `0x006EDB30` on the target returns a condition (`0x007048EA..0x007048F3`).

It then calls `0x008984C0` with ECX loaded from the pointer at player `+0xF8`
and the player, the condition and a context as arguments
(`0x0070490B..0x00704918`), and returns that result through `0x00748870`.

`0x008984C0` calls condition slot 7 (`0x00898512`). A result of 1 selects
`0x00897310` and any other result `0x00896510` (`0x0089851C..0x00898531`).
This is the talk twin of the emote dispatcher `0x008985A0`, whose managers are
on [admission](npc-emote-condition-wire.md#admission). `0x008984C0` has one
direct caller.

A rejected condition has no fallback to an older enabled one, because the scan
returns a single element.

Step 2 has no counterpart in `_executeEmote` (`0x00704990`): `0x006F51A0` has
no call between `0x00704990` and the dispatcher call at `0x00704A32`.
`xivl-client-structs:docs/chara-world-native-contract.md` reads `0x006F51A0`
and `0x006E5BA0` as the lazy item package manager at receiver `+0xD8` and its
search by key. INFERRED from that reading: `_executeTalk` fails while the
player has no item package with key 0.

## Open

- A store into one of the three cells through a pointer computed at run time,
  or through a block write that starts in another object, is not excluded.
- Which initializer stub belongs to which cell, and the source type of the
  cells.
- Callers of condition slot 9 other than `0x006E67C0`.
- What calls slot 0 of an NpcBase, DirectorBase or MyPlayer control object, and
  so when the condition vectors are destroyed against s2c `0x00CB`, a zone
  change or a reset.
- Whether a bind after a reset reuses the control object.
- In-line access to the push, notice and command vector pointers was checked
  only for dword stores. Byte or register-indirect forms were not searched.
- `0x006F2E80` appends a notice condition at `+0x118` of its receiver. The
  MyPlayer constructor `0x006F9140` also zeroes three pointers at
  `+0x11C..+0x124`, and `0x007044AC` in `0x00704430` appends at `+0x118` of
  its receiver through `0x00723C60`, the helper under `0x00725ED0`. What a
  notice condition addressed to an actor that is neither a DirectorBase nor
  an NpcBase does was not traced.
- `0x00703A91..0x00703AB9` reads the begin and end pointers of a vector at
  `+0x118` of its receiver in line. The receiver class was not established.
- `0x006ED52C`, `0x006ED68C`, `0x006ED6D2` and `0x006ED702` pass `+0xF8` of an
  object as the first argument of `0x006ED140` or `0x006ED200`. The object
  class and the use of that argument were not established.
- The native `0x00706D70` (referenced at `0x0074F657`) passes its receiver
  `+0xE8` to `0x00584F70`. Its name and receiver class were not established.
- Whether any path that ends an event touches a condition vector, and whether
  the `Execution` objects own the condition pointer at their `+0x04`.
- Whether any of the eight condition and status decoders reads a field that
  acts as a remove flag. This page did not read the decoders.
- The class of the objects written by the `+0x58` byte stores outside the
  `Event` range.
- The key 0 item package and the state in which it is absent.
- What target selection and interaction markers read from these vectors.
- No live retail session was observed.

## Reproduction

Check the digest. Scan every byte offset of the file for dwords in
`[0x0134C350, 0x0134C440)` and `[0x01355200, 0x013552A0)` and map the hits
through the section table. Disassemble the initializers
`0x00F192F0..0x00F19570` and `0x00F1F6E0..0x00F1F7C0` with their handlers.
Disassemble `0x00893C80`, `0x00893DE0`, `0x00892720` and the slot 11 bodies
named above. Sweep `[0x00891000, 0x0089B000)` and `[0x0071C000, 0x0072A000)`
for byte accesses at displacement `0x58`, and `[0x004C0000, 0x005A0000)` for
displacement `0x92`. List the direct callers of `0x00725ED0`, `0x0071DCF0`,
`0x0071CDD0`, `0x0071CC50`, `0x0071CA50`, `0x00720730`, `0x00720810`,
`0x0071DE70`, `0x0071DF30`, `0x006EDB30`, `0x008984C0` and the three
destructors. Disassemble `0x0071DCF0`, `0x0071CDD0`, `0x006F3650`,
`0x006F37A0`, `0x006ECF90`, `0x006F9310`, `0x00759580`, `0x00CC77F0`,
`0x00574AB0`, `0x0076C040`, `0x00720730`, `0x0071DF30`, `0x00704860` and
`0x008984C0`. Read the cells `0x00FD7908`, `0x00FD647C`, `0x00FD5D6C` and
`0x00FD785C`.
