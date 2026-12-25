# Command admission records

This page closes items that
[command admission, queries and cancel](command-admission-state.md#not-established)
left open: the content of the two outgoing records built at `0x0075E510` and
`0x0075E230`, the stores to the manager latch `+0x1C`, and what
`_executeCommand` does with a nil name or a name that has no descriptor.

Facts owned elsewhere are linked and not repeated:

- The role and writers of record byte `+0x20`, and bytes `+0x1D`, `+0x21` and
  `+0x22`, are in
  [event cancel routes](../event/event-cancel-routes.md#record-bytes).
- The application layout of the c2s `0x012D` record that `0x00776760` fills is
  in [the emote condition wire page](../event/npc-emote-condition-wire.md#c2s-0x012d-for-an-emote-condition).
- The kind to type table of `0x0078DE50` is in
  [server-order event type values](../event/server-order-type-values.md#condition-kind-and-event-type).
- The append of command descriptors at player `+0xFC` is in
  [set event status](../net/set-event-status.md) and in
  [command descriptor registration](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/command-descriptor-registration.md).
- The gates and argument cells of `_executeCommand` are in
  [the command and talk contracts](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/command-talk-native-contract.md).

## Input and method

Retail `ffxivgame.exe` 1.23b, `15996808` bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs. Instruction observations come from
`llvm-objdump -d` over the named ranges. Caller sets come from `zword` `callers`
and `xrefs` and from a scan of the `llvm-objdump -d` listing of `.text` for
direct calls. Indirect calls are not covered, so a caller set is a lower
bound. Data bytes and vtable words come from direct PE reads. Class names come
from `config/ffxivgame.vtable_slots.jsonl`. No client ran.

G is the `PlayerManager` at MyPlayer `+0xF8`. R is an execution record.

## Verdict

| Claim | Tier |
| --- | --- |
| `0x0075E510` and `0x0075E230` both fill a c2s `0x012D` record through `0x00776760` and pass it to `0x004D6D30`. Neither copies command parameters. | STATIC |
| `0x0075E230` writes type byte 100 when the kind byte of the record's descriptor equals `byte[0x0134C3FF]`, and 101 otherwise. | STATIC |
| A type 100 or 101 record is the client asking the server to end the named event. It is not an event start. | INFERRED |
| Selector 101 of the capture study is this record for a talk and a notice event. | INFERRED |
| In `0x00891F00..0x0089A000` the only stores of a nonzero value to G+`0x1C` are in `0x00893660`. The store at `0x00892607` is assigned to R by argument count only. | STATIC |
| No store to G+`0x1C` exists outside that range. | UNPROVED |
| In the same range the byte at `+0x20` of a Block record has the four writers the linked page lists and no other. A NonBlock record holds a word at `+0x20`, stored at `0x00895A0E`. | STATIC |
| Past the slot gate, `_executeCommand` with a non-string first argument reaches the `invalid argument` raise in `0x0071CE70`. | STATIC |
| `_executeCommand` with a string that matches no descriptor passes a null pointer to `0x00898480` unless an earlier refusal or reader raise leaves the native. That routine reads the dword at address 0 at `0x00898485`. | STATIC |
| That read faults and the client does not recover. | INFERRED |

## Two objects carry a byte at 0x1C

Stores with displacement `0x1C` in the manager code do not all address G.
`ExecutionEventBase` (vtable `0x01056FF4`, constructor `0x00895860`) has its
own bytes at `+0x1C`, `+0x1D` and `+0x1E`, zeroed at
`0x008958B7..0x008958BD`. The same constructor stores the descriptor pointer at
R+`0x04` and the dword its second argument points at at R+`0x08`.

| Object | Byte | Observed use |
| --- | --- | --- |
| G | `+0x1C` | Latch of the admission page. |
| R | `+0x1C` | Guards record slot 2. Each store of 1 is followed by a call of vtable `+0x08`, or a tail jump to it (`0x00892607`, `0x008934E1`, `0x00893ACA`, `0x00895E2D`). |
| R | `+0x1D` | Guards record slot 1, as the cancel routes page records. |
| R | `+0x1E` | Set to 1 by `0x008930E0` (`0x0089313C`), after it replaces R+`0x04` with the result of `0x00892FF0`. |

A third class, `FormManager` (vtable `0x01056FE0`, constructor `0x008951B0`),
keeps its own latches at `+0x1C` and `+0x1D` with records at `+0x04` and
`+0x08` (`0x00896AF0`, `0x00896ED0`). The constructed object is stored at
`+0x60` of its owner (`0x006E37EF`), and the two direct callers of
`0x00896ED0` load their receiver from `+0x60` (`0x006E13F1`, `0x006E1E1E`).
Its stores at `0x00895216`, `0x00896BAA`, `0x00896BB3` and `0x00896F05` are
not stores to G.

`0x00892600` holds the store at `0x00892607`. The direct call scan and a
search of the image for its address as a dword find no reference to it. It
returns with `RET 8` when the byte is already 1 and otherwise jumps to vtable
`+0x08` of its receiver. Record slot 2 takes two stack arguments at its other
call sites, and `PlayerManager` slot 2 `0x00896260` returns with `RET 0x10`.
INFERRED from that count: its receiver is R.

## Stores to the manager latch

Every byte store with displacement `0x1C` in `0x00891F00..0x0089A000` was
read and assigned to its base object. These address G:

| Store | Routine | Value |
| --- | --- | --- |
| `0x00895FB6` | Constructor `0x00895F50` | 0 |
| `0x00893706` | Admit `0x00893660`, active record slot `+0x10` returned 1 | 1 |
| `0x00893740` | Admit `0x00893660`, after the thread terminate call `0x00CD09A0` | 1 |
| `0x0089376E`, `0x00893777` | Admit `0x00893660`, no active record | 1, then 0 with G+`0x1D` set to 1 |
| `0x0089341B` | Promotion `0x00893410` | 0 |
| `0x00893511`, `0x00893596` | End routines `0x008934A0`, `0x00893520` | 0 with G+`0x1D` set to 1, only when G+`0x1C` was nonzero |
| `0x00893AEC`, `0x00893B2B` | End routines `0x00893AB0`, `0x00893B00` | The same |
| `0x008937EA` | Selector 3 routine `0x008937A0` | 0 |
| `0x00893848` | Selector 5 routine `0x00893800` | 0 |
| `0x00895671` | Actor key routine `0x008955C0` | 0 |
| `0x00895B5D`, `0x00897372` | Activation in `0x00895A30` and `0x00897310` | 0 |

So within the range the latch is raised only by the admit routine of
[EndEvent selector 2](command-admission-state.md#promotion-of-a-staged-command).
The inference on the admission page that preemption follows the admission
reply holds for this range.

## Record byte 0x20

The same scan, for displacement `0x20`, finds these byte stores to R: the
constructor `0x008958E0` (`0x00895925`, 0), `0x00896F70` (`0x00897155`, 1),
`0x00894AB0` (`0x00894B70`, 0) and `0x00894BC0` (`0x00894C22`, 0). They are
the writers the
[cancel routes page](../event/event-cancel-routes.md#record-bytes) lists. The
constructor belongs to `ExecutionBlockEventBase` (vtable `0x01057004`). The
three later stores address the record at G+`0x08`.

One wider store covers the same offset. The constructor `0x008959C0` of
`ExecutionClientSideNonBlockEvent` (vtable `0x0105705C`) calls the base
constructor `0x00895860` directly and copies a word from its second argument
to `+0x20` (`0x00895A0E`). `0x00895560`, which writes the same vtable and then
calls the base routine `0x00895380`, passes the address of `+0x20` to
`0x00CD0A30`. So `+0x20` of a NonBlock record is a different member and not
the Block byte.

Byte reads at `+0x20` in the range: `0x008935F5`, `0x008936D6`, `0x0089385B`,
`0x0089394C`, `0x0089465C` and `0x0089487C`. Each reads the record at
G+`0x08`. `0x00893940` returns true only when the active record has `+0x20`
nonzero and a descriptor kind equal to `byte[0x0134C3FF]`.

## Outgoing records

### Builder arguments

`0x00776760` stores message word `0x012D` and size `0xC8` and takes seven
stack arguments (`RET 0x1C`). It stores them at record `+0x18`, `+0x1C`,
`+0x20`, `+0x24` and `+0x28`, copies 32 bytes to `+0x29` and 128 bytes to
`+0x49`. Record `+0x18` is application offset 0 of the linked layout.

Both builders are `thiscall` on a three dword snapshot that `0x0075D460` fills
from `+0x00`, `+0x10` and `+0x14` of its source. At the call sites below,
`0x00CC7510` on G+`0x04` returns the address of a pointer P, and the source is
the dword at P+`0x04` (`0x0089468D..0x0089469E`, `0x008948A4..0x008948B5`,
`0x00897408..0x00897419`). Both:

- zero a 128 byte buffer and let `0x0078F790` write `0x0F` to its first byte
- compute the CRC32 over those 128 bytes through `0x00D3AB60`, which calls
  the table routine `0x00D3A380` (table `0x01110808`)
- take the name bytes from the first dword of the string object passed as the
  fourth argument (`0x00445210`)
- call `0x004D6D30` with a receiver loaded through the first snapshot dword
  (two dereferences)

| Application | `0x0075E510` | `0x0075E230` |
| ---: | --- | --- |
| `0x00` | Dword at argument 1 | Dword at argument 1 |
| `0x04` | Dword at argument 2 | Dword at argument 2 |
| `0x08` | Snapshot `+0x08` | Snapshot `+0x08` |
| `0x0C` | CRC of the buffer | CRC of the buffer |
| `0x10` | `0x0078DE50` of the byte at argument 3 | 100 or 101 |
| `0x11` | 32 bytes of the name | 32 bytes of the name |
| `0x31` | `0x0F` and 127 zero bytes | `0x0F` and 127 zero bytes |

The buffer content is fixed, so the CRC field is the constant the linked
layout gives. The pushes are at `0x0075E5F3..0x0075E600` and
`0x0075E321..0x0075E32A`.

### Staged request

`0x0075E510` has two call sites, `0x008974EB` in `0x00897310` and `0x00895CF3`
in `0x00895A30`. At `0x008974EB`:

| Argument | Source |
| --- | --- |
| 1 | The key that `0x00CC73B0` writes for the MyPlayer argument of `0x00897310` (`0x008973EC..0x008973FB`) |
| 2 | The key pointer that `_executeCommand` built from its second Lua argument (`0x0070A10C..0x0070A11C`, passed at `0x0070A2B6`) |
| 3 | The result of descriptor slot 5 (`0x008974DA`). For a command descriptor that is `0x00899120`, which returns the address `0x0134C3FF` |
| 4 | The address of descriptor `+0x04`, the name string object (`0x008974D4`) |

`0x00897310` receives the descriptor, the MyPlayer pointer, the key pointer
and the cell vector from `0x00898480` (`0x0089849F..0x008984A7`), which calls
it when descriptor slot 7 returns 1. The site at `0x00895CF3` pushes the slot
5 result and descriptor `+0x04` the same way (`0x00895CD7..0x00895CE8`). Its
first two arguments were not traced.

For a Block command staged at `0x008974EB` the record therefore carries the
local player key, the key of the command actor, type 50 when
`byte[0x0134C3FF]` is 0, and the descriptor name. The command arguments are
absent. INFERRED from the layout:
the two keys are the actor ids that the capture study calls trigger actor and
owner actor.

### End request

`0x0075E230` has two call sites, `0x008946F2` in `0x00894630` and `0x00894909`
in `0x00894800`. Both pass:

| Argument | Source |
| --- | --- |
| 1 | The key that `0x00CC73B0` writes for the actor argument of the routine |
| 2 | R+`0x08` of the active record, through `0x00892570` |
| 3 | The kind byte of the record's descriptor, through `0x00892550` (descriptor slot 5) |
| 4 | The address of descriptor `+0x04`, the name string object |

`0x0075E2B3` loads 100 (`0x0078DE10`, `MOV AL,0x64`). When the kind byte
differs from `byte[0x0134C3FF]`, `0x0075E2C9` replaces it with 101
(`0x0078DE20`, `MOV AL,0x65`).

`0x00894630` requires record `+0x20` to be zero and record slot `+0x10` to
return nonzero (`0x0089465C..0x00894684`). `0x00894800` requires slot `+0x10`
to return 1 and `+0x20` not to be 1 (`0x0089486F..0x00894880`). Three routes
lead to them:

| Route | Then |
| --- | --- |
| Nonzero byte argument written to G+`0x1E`, `0x008947C0 -> 0x00894630` (`0x008947F7`) | Calls `0x00893520` (`0x00894720`), which deletes the active record when record slot 3 returns 1 |
| Actor key routine `0x008955C0 -> 0x00894630` (`0x0089569C`) | The same |
| A cancel native, `0x00895060` or `0x008950D0 -> 0x00894800` (`0x008950B6`, `0x0089519F`) | Returns after the send with the record still at G+`0x08` |

The cancel natives are the five of
[the contract](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/command-talk-native-contract.md).
`_cancelCommand` passes the kind cell `0x0134C3FF` (`0x006E8DF8`,
`0x006E8E4C`). The other four pass `0x012C3F7A`, `0x012C3F7E`, `0x012C3F7C`
and `0x012C3F7B`, image values 1, 5, 3 and 2. `0x00894800` calls descriptor
slot 6 with that cell and returns when the result is zero (`0x00894842`).
Slot 6 is the kind test of
[the kind table](../event/server-order-type-values.md#condition-kind-and-event-type).
For the command classes it is `0x00899130`, which compares the byte its
argument points at with `byte[0x0134C3FF]`. INFERRED: on that route type 100
follows `_cancelCommand`, and type 101 follows the other four unless
`byte[0x0134C3FF]` holds the kind value the native passed.

`0x008955C0` is reached from `0x006E11B0`, which loads G from its receiver
`+0xF8` and passes the receiver and its one stack argument (`0x006E11BC`).
`0x008955C0` takes the key of that stack argument through `0x00CC73B0`. It
deletes the pending record and clears both latches when pending R+`0x08`
equals that key (`0x0089560F..0x00895675`). For the active record, when the
key test `0x00895400` passes, it calls `0x008930E0` and then `0x00894630`
with the receiver of `0x006E11B0`. For each NonBlock record that passes the
same test it calls `0x008930E0`, runs record slot 1 once and reaches the
thread terminate call `0x00CD09A0` (`0x008956CD..0x00895745`). `0x00895400`
returns 1 when the key equals R+`0x08`, or when it is found in the dword
range R+`0x10` to R+`0x14`.

`0x006E11B0` has two direct callers. `0x0076349B` is in `0x00763480`, which
[the area list page](../actor/current-area-master-list.md#removal) records.
`0x00762C96` was not read.

### Capture join

`xivl-captures:studies/c2s-012d-event-start/derived/verdicts.md` counts 126
client `0x012D` messages with selectors 0, 1, 2, 5 and 101. Selector 101
appears once for `talkDefault` and once for `noticeEvent`. That matches the
101 arm above for kinds 1 and 5. The study has no message with selector 100
and none with 50 to 55, so it holds no end request for a command and no
staged request of any kind.

## Descriptor lookup

`0x0071CA50` and the vector at player `+0xFC` are on the pages linked at the
top. One detail is added here. The name test `0x00445D20` first compares the
dwords at `+0x08` of the two string objects and then compares bytes from that
count minus 2 down to index 0. INFERRED: `+0x08` is a length that includes the
terminator, the key is the whole name, and the match is case sensitive.

## A nil or unknown name

The slot gate at `0x0070A03D..0x0070A096` runs before any argument is read.
When it refuses, the native pushes false whatever the name is.

Otherwise `0x0070A0C8` reads cell 0 through `0x0071CE70`. A cell whose tag
byte is not 3 goes to `0x00CCA730` (`0x0071CF3C`), the raise that
[native argument failure routes](native-argument-failure-routes.md#typed-cell-readers-and-0x00cca730)
records. That page gives the tag of a nil cell as 6 and holds the INFERRED
[no return](native-argument-failure-routes.md#no-return-to-the-native) of
that call. The instructions after the call return the static string object
`0x0134B4C8` (`0x0071CF41`), so the lookup would run with it if the call
returned.

For a string that matches no descriptor, `0x0071CA50` returns 0
(`0x0071CAB6`). The native stores it (`0x0070A0DF`) and does not test it. The
order after that is:

1. Cell 1 is read through the cast reader `0x0071BB80` and its key taken
   (`0x0070A10C..0x0070A11C`). That reader has its own `0x00CCA730` sites on
   the linked page.
2. When player `+0x128` is not the sentinel `dword[0x0130C778]` and differs
   from that key, the native pushes false (`0x0070A129..0x0070A154`).
3. The cells that `0x00753B90` collects (`0x0070A171`) are walked. A tag 4
   cell with a non-null control that fails the tests at
   `0x0070A20E..0x0070A230` pushes false (`0x0070A26F`).
4. `0x00898480` is called with the stored descriptor (`0x0070A2C1`). It
   loads that argument at `0x00898481` and reads the dword it points at at
   `0x00898485`.

So an unknown name gives false only on the refusals of steps 2 and 3. On every
other path that reaches `0x0070A2C1` the read at `0x00898485` uses a null
pointer. The stored result is not read between `0x0070A0DF` and its load at
`0x0070A2BB`.

The script wrapper recorded in
`xivl-client-scripts:docs/player-widget-command-request.md` passes the first
result of `getCommandName` to `_executeCommand` without a test, and
`getCommandName` returns nil in its last row
([priority sources](command-admission-state.md#priority-sources)).

## Consequences for a server

INFERRED from the sections above.

- Every command name a script can select needs its `0x0132` definition
  applied before the first use. A missing definition is not a soft refusal.
- A `0x012D` with type 50 to 55 is an admission request with no parameters. A
  type 100 or 101 is an end request. Neither starts an event.
- After a cancel native sends type 100 or 101 the client keeps the record
  active. In the routines read here only a later server message or thread end
  removes it.
- While a delegated function runs (`+0x20` equal to 1), the cancel natives do
  not send this record. They terminate the function thread, and any reply is the
  `0x012E` of the [thread cancel listener](../event/event-cancel-routes.md#thread-cancel-listener).

## Reproduction

Check the digest. Disassemble `0x0075E230..0x0075E391`,
`0x0075E510..0x0075E667`, `0x00776760..0x007767D2`, `0x0078DE10..0x0078DEB9`,
`0x0075D460`, `0x00892550`, `0x00892570`, `0x00894630`, `0x00894800`,
`0x008955C0`, `0x00895400`, `0x008930E0`, `0x00897310`, `0x00898480`,
`0x00892600`, `0x008959C0`, `0x00895560`, `0x00899120`, `0x00899130`,
`0x006E11B0`, `0x006E8D90..0x006E91E3`, `0x0070A010..0x0070A34D`,
`0x0071CA50`, `0x0071CE70` and `0x00445D20`.
Disassemble `0x00891F00..0x0089A000` and list byte stores with displacement
`0x1C` and `0x20`, and word and dword stores that cover those offsets. Read
the bytes at `0x012C3F7A..0x012C3F84`, the jump table at `0x0078DEBC` and the
vtable words at `0x01056FE0`, `0x01056FF4`, `0x01057004`, `0x0105705C` and
`0x0105706C`. List the
callers of `0x0075E230`, `0x0075E510`, `0x00894630`, `0x00894800`,
`0x00895060`, `0x008950D0` and `0x008955C0`.

## Open

- A store to G+`0x1C` outside `0x00891F00..0x0089A000`. A whole image scan by
  displacement cannot separate G from other objects.
- Server handling of types 50 to 55, 100 and 101, and whether a retail server
  answered a staged command with selector 2. No tracked capture holds a staged
  request.
- Which of the three routes produced the two selector 101 messages of the
  capture study.
- The caller `0x00762C96` of the actor key route, and the purpose of
  R+`0x1E`.
- How `0x00892600` is reached. No direct call or stored address was found.
- The first two arguments of the staged request site `0x00895CF3`.
- The run-time result of the null read at `0x00898485`.
- The run-time value of `byte[0x0134C3FF]`, which selects between types 100
  and 101 and feeds the type 50 mapping.
- The frame cadence of MyPlayer slot 4, left open on the admission page.
