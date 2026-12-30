# Target state inputs and decide-time senders

This page settles the items that
[battle target select, decide and lock senders](target-lock-decide-senders.md#open)
leaves open. It records every store to the container slot `G +0x17834` and the
classes those stores can install, the script and native chain that reaches
`DesktopWidget.processCharacterActorMainStatUpdated`, the writers of the pick
viewport floats at `G +0x470` and `G +0x474`, the scene consumer of the select
and lock events posted through `0x004D7980`, and what bounds the stale second
dword of a lock record. Items that another page already settles are linked,
not repeated.

The short form: only a `CharaElement` or the `CutManagerElement` is installed
at `G +0x17834`, and slot 3 of both is a bare `ret 4`, so the first call of the
decide routine sends nothing. A clientbound `0x0134` reaches the script handler
with its state byte as the new value, also when the state is unchanged. The
viewport floats are the configured window size, set when the container is
built, and no later float writer was found. The select event
feeds a `TargetActor` and one scene global. The lock event is stored and no
reader of it was found.

## Input and method

Retail `ffxivgame.exe` 1.23b, 15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, PE32 image
base `0x00400000`. Addresses are VAs. No client ran.

`llvm-objdump -d --x86-asm-syntax=intel` over the cited ranges produced every
instruction claim. A Python 3.10 read of the PE section table and file bytes
produced the vtable cells, the jump table, the float constants, the RTTI names
behind `[vtable - 4]` and the scans. Two scans are used. The first lists every
`.text` position of the little-endian dword `0x00017834` and decodes the
instruction around it. The second lists `E8` and `E9` `rel32` targets, which
gives direct callers only. Capstone 5.0.7 in x86-32 mode decoded the
instructions around each `.text` position of the dwords `0x00000470` and
`0x00000474`. `zword` constant search was a lead for the first scan. Class
names and slot targets were checked against
[`ffxivgame.rtti.json`](../../config/ffxivgame.rtti.json) and
[`ffxivgame.vtable_slots.jsonl`](../../config/ffxivgame.vtable_slots.jsonl).

Script facts are cited from tracked `xivl-client-scripts` pages and were not
decoded again here. Every script path is INFERRED for the executable.

Tiers: STATIC is an instruction or data read. INFERRED is a conclusion drawn
from STATIC items and named in the text. UNPROVED is not established.

Terms. G is the element container whose `+0x7C` back pointer every element
holds. Its final vtable `0x00F912E4` names
`.?AVRaptureElementContainer@Main@Application@@` and its base constructor
`0x0091B020` installs vtable `0x0106934C`,
`.?AVDesktopWindow@Sqwt@@` (`0x004DBF6D`, `0x0091B055`, `0x004DBFAB`).

## Verdict

| Claim | Tier |
| --- | --- |
| `.text` holds nine stores to a `+0x17834` displacement. Two store a nonnull pointer: `0x004D72C1` in `0x004D72A0` and `0x004D76BB` in `0x004D7660` | STATIC |
| `0x004D7660` stores its own receiver. One caller passes the type 8 element of clientbound `0x0002`, one passes a type 8 element it has just created, three pass entries of pointer arrays in `0x006AA990` and `0x006AE910` | STATIC |
| `0x004D72A0` has two direct callers, both in `0x0055D990`, whose one direct caller is the selector 6 arm of the `CutManagerElement` slot 8 routine `0x00566740`. It stores the receiver of that routine, or the element found for the identity saved before | STATIC |
| The classes installed at `G +0x17834` are `CharaElement` and `CutManagerElement` | INFERRED |
| Slot 3 of the `CharaElement` vtable `0x00FA7C50` is `0x00585180` and slot 3 of the `CutManagerElement` vtable `0x00FA4DB8` is `0x00776340`. Both bodies are `ret 4` | STATIC |
| The first call of the decide routine `0x00562C60` sends no frame and has no other effect | INFERRED |
| The `0x0134` state byte reaches chara `+0xF0` through `0x00588BA0` | STATIC, recorded in [main state native reads](../actor/main-state-native-reads.md#writers) |
| `processCharacterActorMainStatUpdated` has no native caller. `CharaBaseClass._onChangeActorMainStat` calls it, and the native firer of that callback is `0x006FA840` | INFERRED for the script call, STATIC for the firer |
| Its third argument is the new main state, which for clientbound `0x0134` is the low byte of message `+0x10` | INFERRED |
| Text command 217 is the row of `/battlemode` and 224 the row of `/lockon` in `xtx/_textCommand`. The input is a chat line or a macro line | INFERRED, recorded in `xivl-client-scripts:docs/text-command-clause-census.md` |
| `G +0x470` and `G +0x474` are written by the base constructor `0x0091B020` (640.0 and 480.0) and by `0x0091A310`, whose one direct call at `0x004DC549` passes the two startup option ints at `+0x38` and `+0x3C` | STATIC |
| Those ints are the configured window width and height, so the click pick normalizes against the configured size for the whole session | INFERRED |
| `commandForced` is the name `CharaBaseClass.getCommandName` returns for a game command whose `getPriority` is 11 | INFERRED, recorded in [command admission state](../script/command-admission-state.md) |
| The priority cell of command sheet row 21001 | UNPROVED |
| Select event kind 0 and lock event kind 1 reach slot 157 of `TargetActor`, `0x006131B0` | STATIC for the receiver, INFERRED for the keyed delivery |
| Kind 0 stores the identity at `TargetActor +0x12C` for index 0 and `+0x130` for any other index, publishes one of the two to scene global `0x012D0E34` and sets bit `0x04` of `+0x16A` | STATIC |
| Kind 1 stores the identity at `TargetActor +0x134`. No other instruction with that displacement exists in `0x00611000..0x00615000` apart from the constructor store | STATIC for the scan, INFERRED that nothing reads it |
| The `0x00589290` call in the select routine is the look-at entry of clientbound `0x00DB` | STATIC, recorded in [facing and posture triggers](../actor/facing-and-posture-triggers.md#target-look-at) |
| The script thread the decided dispatch uses has its own fiber stack, created with commit `0x20000` | STATIC for the creation chain, INFERRED for the dispatch running on it |
| The routine that leaves `0x0466E6A4` in the lock slot | UNPROVED |

## Stores to `G +0x17834`

STATIC. The scan finds 25 positions of the dword `0x00017834` in `.text`. Nine
are stores.

| Store VA | Routine | Value |
| --- | --- | --- |
| `0x004D72C1` | `0x004D72A0`, receiver G | Its stack argument, which may be null |
| `0x004D76BB` | `0x004D7660`, receiver an element E | E, with G taken from E `+0x7C` |
| `0x004D7777` | `0x004D7760`, receiver an element | 0, after slot `+0x28` of the old value with 0 |
| `0x004D92D8` | `0x004D92D0` | 0, together with `+0x17838` |
| `0x004DA2BB`, `0x004DA339`, `0x004DA3B9` | Three release arms | 0, after slot `+0x28` of the old value with 0 |
| `0x004DAD57` | Element removal `0x004DAC20` | 0, when the removed element equals the stored one (`0x004DAD39`) |
| `0x004DC253` | Container constructor `0x004DBF40` | `ebx`, zeroed at `0x004DBF72` |

Both nonnull stores call slot `+0x28` of the previous element with 0 and of
the new element with 1 (`0x004D72B6..0x004D72D2`, `0x004D76B2..0x004D76CA`).
[Enrollment and global selection](../input/chara-selection-producers.md#enrollment-and-global-selection)
describes the rest of `0x004D7660`.

### `0x004D7660`, the element stores itself

STATIC. The `rel32` scan finds five callers.

| Call VA | Receiver |
| --- | --- |
| `0x004DCC5B` | The result of `0x004D90C0(8, K)` at `0x004DCC34`, the clientbound `0x0002` arm recorded in [session control opcodes](session-control-opcodes.md#clientbound-0x0002) |
| `0x006ACB36` | `esi`, the result of `0x004D90C0(8, id)` at `0x006ACA43` in `0x006AC9F0`. The next call, `0x004D7760` at `0x006ACB3D`, clears the slot again |
| `0x006AAB60`, `0x006AAC0F` | `[ebx + 4*edi]` in `0x006AA990` |
| `0x006AEAB7` | `[esi + 4*edi + 0xEC]` in `0x006AE910`, with `esi` the receiver |

[Position reporting and default camera subject](../resource/attribute-resource-and-scene-binding.md#position-reporting-and-default-camera-subject)
lists the same call sites and records that BootupManager slot 2, `0x006B0220`,
calls `0x006AA990` and `0x006AE910`.

Type 8 is `CharaElement`, as
[attribute resource and scene binding](../resource/attribute-resource-and-scene-binding.md)
records. The one direct caller of the `CharaElement` constructor `0x0058B4E0`
is `0x00533594`, and the vtable `0x00FA7C50` is referenced from `.text` only
at `0x0058B53E` and `0x0058E88B`.

INFERRED. The three array receivers are `CharaElement` objects. The basis is
that the same routines pass entries of the same arrays to `0x005854D0`
(`0x006AAC07`, `0x006AEAAB`), a non-virtual routine that posts kind `0x2D`
with no payload through `0x004D7980`. It directly precedes `0x005854E0`,
which the state setter `0x00588BA0` calls on its own receiver (`0x00588BD9`).
`0x005854D0` reads no field of its receiver, so that address is the only
class evidence. The arrays were not traced to
their fill.

### `0x004D72A0`, the cut manager

STATIC. `0x0055D990` takes one byte argument. Its receiver keeps G at `+0x7C`.

- A nonzero byte stores the result of `0x004D7420` at receiver `+0xEC`, stores
  the identity `0x004D6750` of the current `G +0x17834` element at receiver
  `+0xF0` when that element is nonnull, calls `0x004D7C70` on G with
  `0x7FFFFFFF` and calls `0x004D72A0` with the receiver itself
  (`0x0055D99D..0x0055D9D2`).
- A zero byte passes receiver `+0xF0` to `0x004D9910` and the result to
  `0x004D72A0`, restores `+0xEC` through `0x004D7C70` and stores `0x7FFFFFFF`
  at `+0xEC` and `0xC0000000` at `+0xF0` (`0x0055D9DB..0x0055DA09`).
  `0x004D9910` is a key lookup in the general map at `G +0x17804`
  (`0x004D9916..0x004D9928`).

The one direct caller is `0x00566799`, which passes the first payload byte.
It is the selector 6 arm of `0x00566740` (table `0x00566854`, entry 2,
`0x0056678F`). `0x00566740` is slot 8 of the vtable `0x00FA4DB8`, whose
locator `0x011473BC` has offset 0 and names
`.?AVCutManagerElement@System@Element@Main@Application@@`. No data pointer to
`0x0055D990` exists in the file.

INFERRED. While a cut holds the slot, `G +0x17834` is the `CutManagerElement`.
The zero arm reinstalls the element whose identity was saved, so it installs
whatever class that key resolves to at that time. The saved identity came from
the slot, so the set stays closed over the two classes unless a key is reused
by another element type between the two messages. What sends selector 6 was
not traced.

### Slot 3 of the two classes

STATIC. The dword at `0x00FA7C5C` is `0x00585180` and the dword at
`0x00FA4DC4` is `0x00776340`. The bytes at both targets are `C2 04 00`. The
`TargetElement` primary vtable `0x00FA50C4` holds `0x00776340` in the same
slot, as the senders page records.

INFERRED. Step 1 of the
[decide routine](target-lock-decide-senders.md#decide-0x00562c60), the call of
vtable `+0x0C` on `G +0x17834` with cursor `+0x04`, does nothing for either
class. The decide routine sends only its own `0xCD`, plus whatever the script
dispatch of step 2 sends.

## Main state callback chain

The writer question is closed elsewhere. The state setter `0x00588BA0` stores
the request at chara `+0xF0`, with the exception for requests 1 and 3, and its
caller `0x0058D326` is the clientbound `0x0134` arm
([main state native reads](../actor/main-state-native-reads.md#writers)).

The handler has no native caller (INFERRED from the script corpus).
`xivl-client-scripts:docs/desktop-main-stat-target-release.md`, section
"Forwarding", records that `CharaBaseClass._onChangeActorMainStat(self, A1, A2)`
always calls `desktopWidget:processCharacterActorMainStatUpdated(self, A1, A2)`.
The `lua/registry.json` of that repository lists `_onChangeActorMainStat` for
`chara/charabaseclass` only.

The native side is STATIC and recorded in
[fire contracts of state callbacks](../script/state-callback-fire-contracts.md#_onchangeactormainstat):
`0x006FA840` appends two ints, new then old, and calls `0x00CC7A90` with the
name literal `0x00FD4514`. The setter reaches it through `0x00575260` on both
of its storing branches.

Joined, the chain for a clientbound `0x0134` is:

1. `0x0058D326` passes the low byte of message `+0x10` to `0x00588BA0`
   (STATIC, linked pages).
2. Unless the request is 1 or 3 on an element whose `+0xF0` is not
   `0xFFFFFFFF`, the setter raises `_onChangeActorMainStat(new, old)` with
   the request as `new` (STATIC, linked pages).
3. The script forwards `(self, new, old)` to
   `processCharacterActorMainStatUpdated` (INFERRED).

The third argument of the handler, counting the receiver, is therefore the new
main state (INFERRED). The branch that calls `requestAutoLockonTarget`
compares it with 2. The setter does not compare the request with the stored
value, so a repeated `0x0134` with state 2 for the player runs that branch
again.

## Text commands 217 and 224

INFERRED, from tracked pages. The dispatch value of
`DesktopWidget.executeTextCommandLocal` is the row key of `xtx/_textCommand`
that the chat line parser `0x0056E380` returns for a leading `/word`
([text command parser core](../input/text-command-parser.md)).
`xivl-client-scripts:docs/text-command-clause-census.md` names row 217 as
`/battlemode` and row 224 as `/lockon`, and records that neither key passes
the guard while `work.tutorialFlag` or `work.lockUserControl` is true.

Two script callers submit a line. The desktop chat entry calls
`executeTextCommand(text, false)`
([typed auto-run ingress](../actor/auto-run-latch.md#typed-auto-run-ingress)),
and `MacroCommand.fire` sends each nonempty macro line through
`executeTextCommand(line, true, nil, previousType)`
([text command and macro requests](../actor/job-soulstone-state.md#text-command-and-macro-requests)).
No key binding issues either value. The key path for Active Mode is
`UILuaCommands.ChangeActivateMode` through `0x00896AF0`, as the
[Active Mode key](target-command-handler.md#active-mode-key) section records.

## Writers of `G +0x470` and `G +0x474`

STATIC. The Capstone pass over every `.text` position of the dwords `0x470`
and `0x474` finds four routines that store floats at both displacements of a
register base.

| Stores | Routine | Value |
| --- | --- | --- |
| `0x0091B121`, `0x0091B12D` | `0x0091B020`, the `Sqwt::DesktopWindow` constructor, called only at `0x004DBF6D` | Floats `0x01069494` and `0x01069490`, 640.0 and 480.0 |
| `0x0091A31A`, `0x0091A328` | `0x0091A310`, `ret 8` | Its first and second stack floats |
| `0x00963049`, `0x00963052` | `0x00963020` | Floats at argument `+0x3C` and `+0x34` |
| `0x00963B73`, `0x00963B79` | `0x009638C0` | 0.0 |

`0x0091A310` has one direct caller and no data pointer. The call at
`0x004DC549` is in `0x004DC3A0`, the wrapper that constructs the container at
its own `+0x10` (`0x004DC401..0x004DC414`). It passes `edi`, that container, as
the receiver, the int at `[ebx+0x38]` converted with `CVTSI2SS` as the first
float and the int at `[ebx+0x3C]` as the second (`0x004DC52D..0x004DC549`).
`ebx` is the first stack argument of the wrapper (`0x004DC3DB`), and the one
caller pushes its `esi` there (`0x004B3694`), the startup options object of
`0x004B2DF0`.

That object is Main `+0x3A0`
([socket kind selection](socket-kind-selection.md)), so the two ints are Main
`+0x3D8` and `+0x3DC`. `0x00402F3C` and `0x00402F2F` store there the
configured width and height after the clamps to at least `0x400` and `0x2D0`
([config.sys consumers](../input/system-configuration-consumers.md#direct-startup-joins)).

STATIC. The same pass finds four integer stores to one of the two
displacements of a register base: `0x0061B819` and `0x0061B92F` to `+0x470`,
`0x004F4DEC` and `0x007BCE7B` to `+0x474`. `0x0061B819` follows a 16-byte
store at `+0x46C` (`0x0061B812`), and `0x004F4DEC` is one of three immediate
stores at `+0x460`, `+0x474` and `+0x488`. Their receivers were not
identified.

INFERRED. `0x00963020` and `0x009638C0` write another class. `0x009638C0` is
entered with its own receiver from one caller, `0x0096F7DB`, and is not on the
constructor chain of G. `0x00963020` is referenced only as an immediate at
`0x00963B0E` inside it. So `W` and `H` of the
[click pick](target-cycle-and-pick.md#click-pick) are the configured window
width and height, set once when the container is built. No resize writer was found. This
reads the four integer stores above as fields of other classes, on the basis
that G holds floats there and a vtable pointer at `+0x478` (`0x0091B133`). The
scan sees only `disp32` operands, so a store through a pointer to the field
would be missed.

After the stores `0x0091A310` passes the values on to Sqwt routines
(`0x0092ECA0`, `0x0092EC30`, `0x0093C600`, `0x0091A0D0`) and sets byte `+0x48C`
from comparisons with 620.0, 264.0, 800.0 and 600.0
(`0x0091A371..0x0091A3CB`). Those belong to the Sqwt owner and were not read.

## The `commandForced` name for command 21001

Recorded elsewhere, INFERRED. The
[command admission state](../script/command-admission-state.md) table gives
the rule: `CharaBaseClass.getCommandName` returns `commandForced` for a
`GameCommandBaseClass` command whose `getPriority` is 11, and the base
`getPriority` reads column 29 of the command sheet
([selection producers](../input/chara-selection-producers.md)).
`xivl-client-data:docs/identity-catalogs.md` maps 21001 to
`/Command/Game/ActivateCommand`, and
`xivl-client-scripts:docs/equipment-cancel-command-contracts.md` records
column 29 as 11 for the neighbouring rows 21005 and 21006.

The retail request for 21001 carries `commandForced`
(`xivl-captures:studies/c2s-012d-event-start/README.md`, MEASURED there). That
fits a priority of 11 on row 21001 (INFERRED). The cell itself was not read
for this page, and whether `ActivateCommand` overrides `getPriority` was not
checked, so the value is UNPROVED here.

## Select and lock event consumers

STATIC. The select routine posts kind 0 with eight bytes, the cursor index
then the identity (`0x00562DF3..0x00562E0A`). The lock builder posts kind 1
with four bytes, the identity now at state `+0xC0`, at `0x00561CE3` and
`0x00561D54`. `0x004D7980` adds `0x15` to the kind (`0x004D79D2`), builds a
record keyed by element `+0x88` through `0x004EC080` and submits it through
slot 3 of the object at element `+0x84` (`0x004D79EA..0x004D79F6`). The
[scene record path](../resource/attribute-resource-and-scene-binding.md#container-command-39-and-non-cut-activation)
carries it to slot 157 of the actor with that key, with the kind restored.

Slot 157 of the vtable `0x00FB83CC` (cell `0x00FB8640`) is `0x006131B0`. The
locator `0x01154EBC` names
`.?AVTargetActor@System@Actor@Scene@Application@@`. The
[hover section](target-cycle-and-pick.md#hover) already reads entry 5 of its
jump table `0x0061329C`. The other entries:

| Kind | Arm | Effect |
| --- | --- | --- |
| 0, select | `0x006131E6` | Payload dword 0 equal to 0 stores dword 1 at actor `+0x12C`. Any other value stores it at `+0x130`. Then `+0x130`, or `+0x12C` when `+0x130` is `0xC0000000`, is stored at global `0x012D0E34` through `0x0065DF90`, and bit `0x04` of byte `+0x16A` is set |
| 1, lock | `0x00613240` | Stores payload dword 0 at actor `+0x134` |
| 2 | `0x006131BC` | Copies the low two bits of the payload byte into `+0x16A` |
| 3, 4 | `0x00613251`, `0x0061326B` | Store the dword at `+0x138` or `+0x13C` and at global `0x012D0E38` through `0x0065DFA0` |
| 5, hover | `0x00613285` | Global `0x012D0E3C`, as the linked section records |

Readers of the kind 0 result, STATIC:

- The other `TargetActor` slot body in this range, `0x006132C0`, resolves
  `+0x130`, or `+0x12C` when that is `0xC0000000` or does not resolve, through
  `0x007A0150` on `[+0x118] + 0x54` (`0x006132E5..0x00613332`). It then
  maintains a point at `+0x16C` from the resolved object, adding the double
  `0x00FB8650`, 0.15, to one lane, and clears bit `0x04` of `+0x16A` when it
  copies the point directly (`0x00613338..0x00613438`). The consumers of that
  point were not traced.
- Global `0x012D0E34` has three reads, all in `0x00842450`
  (`0x008424E2`, `0x0084252D`, `0x0084253C`). That routine compares the dword
  at `[[receiver+0x2C]+0xDC]` with this global, with `0x012D0E38` and with the
  hover global `0x012D0E3C`, and derives a signed count from -2 to 2 whose
  sign it then tests (`0x008424DF..0x0084256B`). Its one direct caller is
  `0x00842C51`. Its address lies among the routines of the fade object that
  [actor visibility](../actor/actor-visibility.md) describes, which is a lead
  and not an identification. The presentation it drives belongs to the render
  owner.

INFERRED. Cursor index 0 is the main target and any other index a sub-target,
so the scene side tracks the sub-target while one exists and the main target
otherwise.

The kind 1 value has no reader in the `TargetActor` code. The `disp32` scan of
`0x00611000..0x00615000` finds `+0x134` twice, the constructor store at
`0x0061303D` and the arm store at `0x00613247`. INFERRED: the lock identity is
recorded on the scene side and not used there. The lock presentation the
player sees comes from the cursor vtable `+0x0C` calls of the lock builder
and from the script, not from this event. A reader outside that range that
holds a `TargetActor` pointer is not excluded.

The lock event is also gated at the source. The builder posts it only while
state byte `+0xA1` is nonzero, as the senders page records.

## The look-at call in the select routine

Settled elsewhere, STATIC. `0x00589290` has two direct callers, the select
routine at `0x00562DEE` and the clientbound `0x00DB` case at `0x0058D1C4`.
[Target look-at](../actor/facing-and-posture-triggers.md#target-look-at) and
[chara look-at consumers](../actor/chara-look-at-consumers.md#look-at-records)
record that it writes look-at slot 1 at priority `0x64` with weight 1.0, and
that the select routine calls it only while `G +0x17838` is null. The cast of
`G +0x17834` to `CharaElement` in front of it fails while the
`CutManagerElement` holds the slot, so no look-at is written during a cut
(INFERRED from the class set above).

## The stale second dword of a lock

The senders page shows that the lock builder never writes the second
application dword of `0xCC` and leaves its source open. Three facts bound it.
The writer itself is UNPROVED.

STATIC. The [Lua callback dispatcher](../script/lua-callback-dispatcher.md)
records `0x00CF09C0` as the routine that builds a thread and stores it at M
`+0x2C`. That routine calls `0x00CD7CC0` (`0x00CF09F0`), which calls
`0x00CD7540` (`0x00CD7D1A`), which calls the thread constructor `0x00CF3230`
(`0x00CD754F`). The constructor passes the dword at `0x0130D034` to the fiber
creator `0x00DCEF60` (`0x00CF3231..0x00CF3242`). The constructor has two
direct callers, `0x00CD754F` and `0x00CF12A1`. The senders page gives the
image value `0x00020000` and the `CreateFiberEx` call with reserve
`(v >> 1) * 3`, which is `0x30000`.

STATIC. The fiber start routine `0x00DCEF10` is a loop. After its call of
`0x00DCF140` returns it switches back through the import cell `0x00F3E0D8`
with the fiber at state `-0x0C` and then jumps to `0x00DCEF20`
(`0x00DCEF55..0x00DCEF5B`). The cell names `SwitchToFiber`. The pushes of the
loop body are balanced, so a later resume of the same state re-enters that
loop at the same stack depth.

INFERRED. Every handler that `0x00CC7A90` enters on its resume arm runs on
that one fiber stack, and a native callback called from a Lua function at the
same Lua call depth starts at the same stack address each time. The lock slot
sits `0x8AC` or `0x8B0` bytes below S, the `esp` of the MyPlayer slot body
`0x006E5DC0` after its prologue pushes, as the senders page derives. It
therefore keeps what the last earlier native callback that went that
deep on this fiber wrote there. That callback need not belong to the decided
dispatch. This would answer the question of whether the decided dispatch has
its own fiber, on the assumption that the state resumed by `0x00CF4230` is the
one `0x00CF09C0` created.

STATIC for the arithmetic. `0x0466E6A4` is `0x195C` below `0x04670000` and the
one-off `0x048AE2A4` is `0x1D5C` below `0x048B0000`. Both boundaries are
multiples of `0x10000`, and the two offsets differ by `0x400`.

UNPROVED. A stack address inside a fiber whose reservation ends on such a
boundary would have that shape, and a saved frame link written by an earlier
call is one way a stack address lands in a stack slot. Nothing read here
shows that the reservation ends there, that the value is a stack address or
which routine wrote it. A debugger read of the slot at `0x00561C80` is the
check that would settle it.

## Leads for a server

These are leads, not established behaviour.

- A repeated clientbound `0x0134` with state 2 for the own actor raises the
  script handler again. Under the conditions on the senders page it can make
  the client send a lock `0xCC` with no decide and no `0xCD`.
- The second dword of serverbound `0xCC` is stack residue. A server that
  reads it as a field gets a value that depends on what the client ran
  before.
- While a cut holds `G +0x17834`, a target change writes no look-at and the
  lock builder compares against the `CutManagerElement`, so target records
  sent during a cut are built from a different local state than in play.
- The click pick normalizes against the configured window size, not a
  server value.

## Open

- What sends selector 6 to the `CutManagerElement`, and the fill of the three
  BootupManager element arrays.
- Whether an element key can be reused between the two selector 6 messages,
  which would let the restore arm install another class.
- Column 29 of command sheet row 21001 and whether `ActivateCommand`
  overrides `getPriority`.
- Readers of `TargetActor +0x134` outside `0x00611000..0x00615000`, and the
  consumers of the point at `TargetActor +0x16C`.
- What kinds 3 and 4 of the `TargetActor` receiver carry, what `0x00842450`
  drives and which class owns it.
- Any store to `G +0x470` or `G +0x474` that does not use a `disp32` operand,
  and the receivers of the integer stores at `0x0061B819`, `0x0061B92F`,
  `0x004F4DEC` and `0x007BCE7B`.
- The routine that leaves `0x0466E6A4` in the lock slot, and whether the
  state resumed by `0x00CF4230` is the fiber-backed state that `0x00CF09C0`
  created.

## Reproduction

Check the executable size and SHA-256 and map VAs to file offsets through the
section table. Search `.text` for the bytes `34 78 01 00` and decode each hit
with `llvm-objdump` to rebuild the store table. Scan `.text` for `E8` and `E9`
`rel32` targets equal to `0x004D72A0`, `0x004D7660`, `0x0055D990`,
`0x0091A310`, `0x0091B020`, `0x00589290` and `0x00842450`. Read the dwords at
`0x00FA7C5C`, `0x00FA4DC4`, `0x00FB8640` and the six entries of `0x0061329C`,
the locators at `[vtable - 4]` and the names at type descriptor `+0x08`. Read
the floats at `0x01069494` and `0x01069490` and the double at `0x00FB8650`.
Search `.text` for the dwords `0x00000470` and `0x00000474`, decode the
instruction around each hit and keep the stores. Disassemble `0x006131B0` to
`0x00613299`, `0x006132C0` to `0x00613440` and `0x008424DF` to `0x0084256B`
for the event arms and their readers, and `0x00CF09C0`, `0x00CD7CC0`,
`0x00CD7540`, `0x00CF3230` and `0x00DCEF10` for the fiber chain. No decompiled
body, script body or ignored export is a tracked evidence dependency.
