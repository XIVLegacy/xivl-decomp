# Peer PlayerBase job initialization from s2c 0x01A4

STATIC. Map s2c `0x01A4` supplies one byte at application offset
`+0x00`. With an admitted CharaElement packet and a current NullActorImpl
whose byte `+0x50` is zero, it stages the byte in the pending actor
record at `+0xC6`. When an admitted actor initializer later consumes that
same record for a PlayerBase control, the byte is copied to `PlayerBase+0xF1`.
The separate queued and LuaActorImpl routes call the changed-job setter.

## Input and receive boundary

The executable is retail `ffxivgame.exe` build `2012.09.19.0001`,
`15996808` bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Addresses are VAs with PE image base `0x00400000`. Ghidra decompilation
supplied leads. Focused LLVM objdump 21.0.0 disassembly and section-mapped
PE data reads verify the locators.

The [packet catalog](https://github.com/XIVLegacy/xivl-opcodes/blob/07d137cb370e41bb9b96a693e0dc648063ea166a/opcodes.json)
names Map s2c opcode `0x01A4` SetCurrentJobPacket with observed wrapped
length 40. Application byte `+0x00` is native game-message view
`P+0x10`, complete sub-event `+0x20` and the legacy generated
`SetCurrentJobBody+0x08` field. The
[wire field boundary](https://github.com/XIVLegacy/xivl-client-structs/blob/6b435b3d5a8c802760e390dff3ba03ccca0cdc07/docs/wire-field-boundaries.md)
gives the separate 16-byte wrapper and game headers. The
[capture job context](https://github.com/XIVLegacy/xivl-captures/blob/2cec032a65662f983d7464138c56080d49c3ddce/studies/c2s-012d-event-start/README.md#job-change-context-extension)
independently records the byte at application `+0` for 18 occurrences.
The capture rows establish the payload byte. The holder, field admission
and first Check depend on the execution state.

After the [dispatcher pre-gates](https://github.com/XIVLegacy/xivl-decomp/blob/63c1838d603db4c971129005799360e8a1eaadc4/docs/net/combat-result-element.md#element-resolution),
`0x01A4` takes `0x004DCFFF`. The key lookup at `0x004DD005` returns
an element E. Null exits at `0x004DD00C`. A CharaElement with table
`0x00FA7C50` takes slot 9 `0x0058CCA0`. This function calls the
rebuild predicate `0x004D8830` at `0x0058CCE5`. A closed gate takes
the high filter at `0x0058CD55`, where `0x01A4-0x0137=0x6D` exceeds
the unsigned bound `0x69` and exits at `0x0058CD5D`. An open gate
reaches the case table. Byte cell `0x0058DA03` is `0x15` and target
cell `0x0058D984` selects `0x0058D623`.

At `0x0058D623..0x0058D62D` the case passes `P+0x10` through holder
L at `E+0x80` to `0x00575220`. That thunk reads D=[L] and jumps through
D's table `+0x13C` (slot 79) without changing the payload pointer.

| D implementation | Cell and target | Effect |
| --- | --- | --- |
| NullActorImpl `0x00FE02AC`, D+0x50 zero | `0x00FE03E8 -> 0x0076D1B0` | `0x0076D258` reads application byte 0 and `0x0076D25A` calls `0x0076A3F0`. The returned pending record O receives the byte at `0x0076D25F` (`O+0xC6`). A zero payload is written as supplied. |
| Same NullActorImpl, D+0x50 nonzero, element gate open | Same cell, different arm | `0x0076D1F6` reads application byte 0 and `0x0076D1FC` constructs a JobChangeReceiver with it. `0x0076D22C..0x0076D233` supplies the receiver to the queue at D+0x20. This arm has no O+0xC6 store. |
| LuaActorImpl `0x00FDFB2C`, element gate open | `0x00FDFC68 -> 0x0075A6B0` | Stack-builds the same receiver, invokes its apply at `0x0075A6FB -> 0x0089CB60`, and goes through `0x00706DC0`. |

`0x0089CAB0` constructs JobChangeReceiver and retains the argument byte
at receiver `+4`. Receiver table `0x01057300` selects
`0x0089CB60` at offset `+4`. The latter casts to PlayerBase and calls
the [changed-job setter](https://github.com/XIVLegacy/xivl-decomp/blob/63c1838d603db4c971129005799360e8a1eaadc4/docs/actor/job-soulstone-state.md#active-state-and-notification).
An unequal byte updates `PlayerBase+0xF1` and supplies new and old
signed numbers to `_onChangeJob`. An equal byte exits without the
notification. The direct copy uses its own store at `0x006F0275`.

## Record ownership and holder state

The [per-actor bracket and gate](https://github.com/XIVLegacy/xivl-client-structs/blob/6b435b3d5a8c802760e390dff3ba03ccca0cdc07/docs/client-architecture.md#the-per-actor-rebuild-transaction-s2c-0x00ca-opens-only-0x00cc-closes-it)
owns `0x00CA` and `0x00CC` actor routing. `0x00CA` reuses the
element if present and writes `E+0x92=1` at `0x004DCCDD`. The
element gate is closed only when E+0x92 is nonzero, L is nonnull and
its implementation returns true from slot 2. NullActorImpl's slot 2
`0x0075AB60` tests D+0x50. LuaActorImpl's `0x007595F0` returns 1.

A new NullActorImpl installs its table at `0x0076A00B`, clears its
O pointer at `0x0076A048`, and clears D+0x50 at `0x0076A05D`.
`0x0076A3F0` reuses nonnull `[D+0x48]` at `0x0076A416..0x0076A41B`.
Otherwise it requests a 0xCC-byte record and calls its constructor at
`0x0076A440`. Constructor `0x00767730` seeds O+0xC6 to zero at
`0x0076782B`. The helper retains the result at `0x0076A46E`, releasing
a distinct nonnull old pointer if detected after allocation. The Job
writer has no null check after `0x0076A3F0`. Allocation success is a
condition and a failed allocation does not select a clean zero-job branch.
On successful successive writes to the same O, the later received byte
replaces the earlier one.

The binding request constructor `0x005745F0` stores L at request
`+8` and sets request `+0x0C=1` at `0x0057462D..0x00574630`.
For a nonnull current implementation and successful NullActorImpl cast,
`0x00574658 -> 0x0075AB70` stores D+0x50=1 at `0x0075AB74` and
retains the supplied request identity at D+0x4C. If request `+0x0C`
is still set, cleanup `0x00574680` invokes `0x0075AB80` at
`0x005746D4` through the cast of the holder's then-current implementation.
The callee clears D+0x50 and resets D+0x4C to the null key. The clear does
not restore a previously transferred O.

The two bracket exits are distinct. While the gate is closed, `0x00CC`
calls `0x00575860` at `0x004D88AB` and clears E+0x92 at
`0x004D88B0`. It leaves the ordinary record apply branch unused.
With the gate open, `0x004D88EA` clears E+0x92 and the nonnull-L arm
calls `0x00574780` at `0x004D8902`. That routine returns on a successful
LuaActorImpl cast. Its ordinary NullActorImpl arm reaches
`0x00774AD0`, whose stream terminator and argument processing remain
independent. A failed terminator guard does not move O. On a normal
admitted submission, request construction at `0x00775032` can set D+0x50
before `0x00775048..0x00775055` moves [D+0x48] out and clears the field.
The resulting open E+0x92 gate can therefore coexist with an unresolved
NullActorImpl whose D+0x50 is set. A later admitted job in that state
uses the receiver queue. A later `0x00CA` with the same flag set
closes the gate again. Closing a bracket does not establish that the
holder was replaced.

The [mutable holder finding](https://github.com/XIVLegacy/xivl-decomp/blob/63c1838d603db4c971129005799360e8a1eaadc4/docs/input/chara-selection-producers.md#selected-actor-implementation-handle-and-slot23)
owns fresh holder creation and replacement. An argument-zero reset at
`0x00574970` keeps the already-NullActorImpl case through its cast
branch. Other inspected reset/replacement or teardown paths can discard
D or clear L. The staged value belongs to the retained D or the transferred
O, so a repeated element key alone is insufficient to join a prior write
to a later bind.

## Direct initializer and deferred receiver

On the ordinary `0x00CC` submission, `0x007750B0 -> 0x00774530`
moves the O pointer into the immediate bind or the deferred descriptor.
The [record submission and readiness](https://github.com/XIVLegacy/xivl-decomp/blob/63c1838d603db4c971129005799360e8a1eaadc4/docs/actor/actor-instantiation-and-self-player.md#creation-order)
owns control A, state 10 and the deferred readiness checks. For the
deferred branch, descriptor `+0x134` supplies the record at
`0x00772DCA` and calls `0x007687F0` at `0x00772DF4`.
A nonnull record and successful initializer allocation construct F at
`0x007688C2 -> 0x00781750`, where F+8 receives O at `0x007817A4`.
If there is no O, F remains null and this path skips its slot-1 callback.

`0x0078BBF0 -> 0x00CC7800` returns the native control for a successful
class/instance creation. If F is nonnull, `0x0078BC08` calls its slot 1
before `0x0078BC50` requests the Lua init thread. F's callback
`0x00781850` loads O at `0x00781871`, clears F+8 at `0x00781877`, and
passes O to `0x006E0150` at `0x0078189C`. That routine calls the
resolved control's slot 30 at `0x006E01AB`. The PlayerBase table
`0x00FD5E04` supplies `0x006F0220` through `0x00FD5E7C`. The
initializer reads O+0xC6 at `0x006F026E` and stores it at control
`+0xF1` at `0x006F0275`, before `0x006EECD0` cleans up O. An
allocated untouched O supplies zero. A fresh PlayerBase with no admitted
copy or changed update retains the constructor zero at `0x006ED77D`.
For a reused control, its existing byte and intervening updates govern the result.

The [native class registrations](https://github.com/XIVLegacy/xivl-decomp/blob/63c1838d603db4c971129005799360e8a1eaadc4/docs/script/native-class-registration-parents.md)
associate `Player` with `PlayerBaseClass` and the latter with native
constructor `0x006ED720`. The deferred key comparison with the self
id at `0x00772CFD` selects the separate MyPlayer prototype arm only on
equality. MyPlayer slot 30 reaches the same direct initializer via
`0x006F3420`. The observed peer record class `Player` and a non-self
key support selection of the ordinary PlayerBase path under normal
class and instance resolution. This is a conditional identity join.

With request/key and registry readiness retained,
`0x00766F00` calls completion `0x00574830` at `0x0076703A`.
It recovers L from request+8 and calls `0x0076C8D0` at
`0x00574880` with the resolved control. That routine drains D+8 and
D+0x20 at `0x0076CA06` and `0x0076CA10`. The drain invokes a queued
receiver's table+4 at `0x0079451A`. A retained JobChangeReceiver
therefore has a changed-setter path even before the holder becomes
LuaActorImpl. Its nonnull allocation, queue admission and consumption,
valid target class, and any intervening lifecycle effects remain conditions.
After those calls, `0x0076CA33` conditionally constructs LuaActorImpl.
Completion stores its result to [L] at `0x005748CE` and clears request
`+0x0C` at `0x005748D1`. Registry readiness, a closed bracket, and
a currently installed LuaActorImpl are three separate observations.

## Check boundary and verification

The [standard Check consumer](https://github.com/XIVLegacy/xivl-decomp/blob/63c1838d603db4c971129005799360e8a1eaadc4/docs/script/examine-equipment.md#job-header-and-crystal-boundary)
gets the job through `getMainClassOrJob` on the examined Actor. If the
Check uses the same admitted PlayerBase control, its `_getJob` reads
the signed byte at `+0xF1`. A nonzero result can supply the job argument
to text row 231, while the selected script substitutes zero for equal
class and class/job. The first effective value depends on the particular
packet order, E and L identity, pending/queued delivery and control lifetime.
Verifying the rendered value of a first Check requires one correlated
packet and actor lifetime.

Reproduce the entry and decision ranges with LLVM objdump over the pinned
PE. Map the high filter, final case and vtable cells through their PE
sections. Compare native application offset `+0x00` against the two
header boundaries and the older normalized field offset separately.
Verify the zero and nonzero D+0x50 arms, open and closed E+0x92
combinations, the O pointer load/clear and the late holder-pointer store.
Negative controls should test a lower filter case admitted while closed,
wrong implementation table, no retained O, and pre-closure versus
post-closure jobs on the same NullActorImpl. No client executed.

## Stock PcProfileWidget refresh boundary

The standard profile carrier `client/script/n1635q/u7usv41y5n1635q.le.lpb`
is 20753 bytes, SHA-256
`eb706b7357a0cda1966a5e1bd4838868c1ef788782f7e31a82d17ae981cc4c6c`.
Its 20740-byte decoded Lua chunk is SHA-256
`f137e531aa325255df6a7c3130fc21af700cee52a460f14d9e4667d269e37000`.
The profile, Desktop connector, inherited WidgetBase common, CharaBase,
PlayerBase, Player and Player_work installed chunks matched the
[published carrier manifest](https://github.com/XIVLegacy/xivl-client-scripts/blob/11a4fa76b5fc0467e89c0bf767d6a748a2f13cb3/manifests/retail_lua_coverage.json)
and parsed through EOF. All following PCs are zero-based.

The profile chunk has 34 direct child prototypes. Root PC 12 binds
`setCharaSkillName` to `root/proto1`. PCs 4-5 of that child
(`0x5FF..0x603`) read `getMainClassOrJob` and PC 15 (`0x62B`)
requests the rank text after selecting the job argument. The entire
profile chunk has one direct self-call site for `setCharaSkillName`.
Its `init` is `root/proto27` with SELF PC 289 and CALL PC 291
(`0x3F92` and `0x3F9A`). The Shown and default-event handler
`root/proto30` submits the Examine request or handles gear/focus
selection and contains no header call. Profile item-update
`root/proto23` acts on the matching actor and package -1 and dispatches
gear setters and slot help, with no direct header call. The
[open and item-update contract](https://github.com/XIVLegacy/xivl-decomp/blob/63c1838d603db4c971129005799360e8a1eaadc4/docs/script/examine-equipment.md#open-and-request)
owns those selected branches.

The Desktop connector's explicit references to `PcProfileWidget` in the
checked chunk are the item-update route at `root/proto86` PC 29, the
mode-change close at `root/proto149` PC 59 and the Check opener at
`root/proto283` PC 10. It has no `setCharaSkillName` operand.
The installed CharaBase registers `_onChangeJob` at root PC 125.
Its `root/proto38` calls `isMyPlayer` (PC 3, decoded offset
`0x2F07`) and returns without a widget call. The checked PlayerBase,
Player and Player_work chunks have no `_onChangeJob` override.

The selected stock paths refresh the skill header during profile init.
The checked job-change, Shown and gear-update routes leave that header
as it was. Other dynamic dispatch and live presentation remain open.
