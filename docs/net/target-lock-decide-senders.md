# Battle target select, decide and lock senders

The client builds serverbound map record `0xCC` in one routine and record
`0xCD` in two routines of the target cursor state object. A select sends
`0xCD` with the decided identity as its second dword. A decide sends `0xCD`
with the cursor identity and the decided identity. A lock sends `0xCC` and
writes only its first dword. In active mode the decide path can send the lock
from inside the synchronous `_onTargetDecided` script dispatch, before the
decide routine sends its own `0xCD`. That order puts both records in one call
chain. A main stat update of 2 for the player can also send the lock from the
script, with no decide. The Active Mode request for command 21001 is a script
command request, not a native target-cursor sender.

Each fact carries a tier. `STATIC` is read from the cited instructions or
data. `MEASURED` is counted by the cited tracked study or manifest.
`INFERRED` is a role, name or run-time path that the bytes do not state.
`UNKNOWN` was not traced.

## Input and method

The input is retail 1.23b `ffxivgame.exe`, 15996808 bytes, PE32 image base
`0x00400000`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Addresses are VAs. Python 3.10.22 and Capstone 5.0.7 x86-32 decoded the
selected bodies from the raw PE bytes through the section table after the size
and hash were checked. Direct callers were found by scanning `.text` for
`rel32` `call` and `jmp`. Virtual and indirect callers are not covered by that
scan. RTTI names were read from the type descriptors that the complete-object
locators cite. Import names were read from the PE import directory. No client
was executed.

| Complete body, half-open | Bytes | SHA-256 |
| --- | ---: | --- |
| `[0x00561BB0,0x00561DB8)` lock builder | 520 | `ff4b29353717dad6a4874cfca387ff9c3828fabe41fd12622027509a2f816389` |
| `[0x00562C60,0x00562D26)` decide | 198 | `5fd665f9d2e66bdb3db75bba264875bd143c8d5438404bb58dfbd27f399a34e5` |
| `[0x00562D30,0x00562E89)` select | 345 | `d8d2a5451d8726fae866febfa377be433c4da2a73e36b2f8a2246e4ddd775e68` |
| `[0x00565E10,0x005660FE)` input handler | 750 | `3233e836c3434b9e23f38043d6d2e320d105e2a18c879288ae6d08a4fc535f31` |
| `[0x00574DB0,0x00574E0E)` decided getter | 94 | `645a773dfed370c3dac4fb47adae6e553ba38855194abe0190001d44fafc8064` |
| `[0x00563920,0x005639A8)` object release | 136 | `06d337fbc7b742944fe1012f173d57f9016057c501dd997c5104525296641e7b` |
| `[0x0075C6B0,0x0075C714)` lock wrapper | 100 | `7602451a613b48f539d5b53900eb2cadf44a06dbda4f0e4044857f7adbab37ac` |
| `[0x0075C720,0x0075C73D)` unlock wrapper | 29 | `b62c79ba91495d5d7ae07f08bc273e580c5403f8a7fc32fa716ef039d4503fb1` |
| `[0x006E5DC0,0x006E5EA7)` MyPlayer slot `+0x134` | 231 | `8219b83c89b99bb45ecaa9334571d122d80ab0bc6c1ae4400451a2ae36269ccf` |
| `[0x0075EB30,0x0075EB92)` widget `0xCD` poster | 98 | `96a64c07a256945c44bf4ea24471156183e32099a3bc1da3022b14e53b9eb526` |
| `[0x006DE870,0x006DE87A)` `_setLockonTarget` callback | 10 | `0ec16258a11e90fdcafbefe4ac1abed803d09d94d28ea8b152e35011e91f384b` |
| `[0x00892D70,0x00892E2D)` `_onTalkEvent` caller | 189 | `0f4be88825259d2ad1ed0b1c7783df0481fbace3bc621e7192a645a414d08fcf` |
| `[0x00CC7A90,0x00CC7AC6)` decided dispatch call | 54 | `2eb18497f48591638f13089c4d4bc4cd81f08f04c6c24a6bcab3151abed3c59d` |
| `[0x00CC7AD0,0x00CC7B15)` event thread request | 69 | `66db355963192f44686597b11eb1188948193210c14eba1945f048001978ad3e` |
| `[0x00CF1060,0x00CF15EA)` script thread lookup or create | 1418 | `09c9e115f359328ada5476c291d6119f06802755d92b36cddd0e8093c97f192d` |
| `[0x00CF3230,0x00CF3261)` thread constructor | 49 | `a212daf7383f3456f850620d8cb28d959d67edeee055f181462e26fcc9cb5bbc` |
| `[0x00DCEF60,0x00DCEFBF)` fiber create | 95 | `470752073fcb10b61a3e9d936f3c12c8030294a76dba806bc5cdfcb0791faaeb` |
| `[0x00DCEFE0,0x00DCF018)` fiber switch | 56 | `4b50f38aa2d634e6df32d53bb16889e9c13a77400dce4bd69324ef775fddd621` |
| `[0x00DCFD30,0x00DCFDB4)` resume | 132 | `c2087bc0f98b0b1b302b066d14bf642e4edb54f4d81e1988e0e4f36ea19eda71` |

| Data, half-open | Bytes | SHA-256 |
| --- | ---: | --- |
| `[0x0130D034,0x0130D038)` thread stack size dword | 4 | `313588ae36b23498c072b8718f9a3614d9e52b444cdcea74ecd49c93044741b3` |

The script facts come from the canonical decoded scripts of extraction
`2012.09.19.0001`, reproduced with `xivl-client-scripts:tools/retail_script.py`
and its pinned unluac.
`xivl-client-scripts:lua/scripts/widget/desktopwidget_connector.lua` has
SHA-256
`9c33f21c1f70a0056147e716d53300634efabe5b744ef6e8690114db21613a01`.
`xivl-client-scripts:lua/scripts/chara/charabaseclass_cliprog.lua` has SHA-256
`ea04844921f8820562afd172845cab7baf2df235725d20ad179bb713754c87fd`.
`xivl-client-scripts:lua/scripts/chara/npc/npcbaseclass.lua` has SHA-256
`f18c6c3198db0402431ca6aa683b601afbf5a0dc5c22481b3c1da1deabef0dc2`.
`xivl-client-scripts:lua/scripts/chara/npc/populace/populacecutsceneplayer.lua`
has SHA-256
`0080cafda1b0174612d464308a33e1ce4489cfba6bafb6c7adfff209e5e69747`.
All four identities are recorded in `xivl-client-scripts:manifests/scripts.json`.
Line numbers below refer to those files. Script control flow is static reading
of decompiled bytecode, so every script path is `INFERRED`.

## The state object

All three senders are methods of the target cursor state object that the
[target cursor record](https://github.com/XIVLegacy/xivl-client-structs/blob/f303ef13882b74e979190d9c4a63b9056df7e338/docs/target-cursor-native-contract.md)
describes: cursor vector at `+0xA8` and `+0xAC`, current cursor at `+0xB4`,
current index at `+0xB8`. The input handler `0x00565E10` is slot 65 of the
vtable at `0x00FA4F9C` (cell `0x00FA50A0`), whose locator `0x011476F4` names
`.?AVTargetElement@System@Element@Main@Application@@` at complete-object offset
`0x8`. It addresses the state as its receiver minus 8 (`lea ecx, [esi - 8]`)
for every sender call (`STATIC`). The constructor `0x00566880` stores the
primary vtable `0x00FA50C4` at `+0x00` (`0x005668FC`), whose locator
`0x01147600` has offset 0 and names the same `TargetElement` type, so the state
object is that `TargetElement` (`STATIC`). Slot 6 of that vtable is
`0x00563E60`.

| State offset | Use in these bodies | Tier |
| --- | --- | --- |
| `+0x7C` | Game object G. Its `+0x174EC` is the send gate receiver of `0x004D6D10`. | STATIC |
| `+0x80` | Pointer to a holder whose first dword is the decided-target bridge. The helpers `0x00574D90`, `0x00574DA0` and `0x00574DB0` load `[[+0x80]]` and call its vtable `+0x64`, `+0x68` and `+0x6C`. | STATIC |
| `+0x94` | Pick predicate object, called through vtable `+0x04`. | STATIC |
| `+0x98` | Value stored from `RaptureCommands.ChangeTargetMode`. Nonzero skips the handler's first block. The [only sender found](target-command-handler.md#changetargetmode-sender) is a hold key on the alternate master. | STATIC |
| `+0xA0` | Handler enable byte. Zero makes the handler only forward the event. | STATIC |
| `+0xA1` | Lock event byte. Nonzero makes the lock builder post event kind 1 through `0x004D7980`. | STATIC |
| `+0xC0` | Locked identity. `0xC0000000` after an unlock. | STATIC |
| `+0xD0` | Square of the locked cursor's `+0x10` float, 0.0 after an unlock. | STATIC |

`G +0x17834` is read by `0x004D72E0` and `G +0x17838` by `0x004D72F0` and
`0x004D7430`. `0x004D7430` returns true when `G +0x17838` is nonnull. The lock
builder compares the cursor's target object with `G +0x17834`, and the select
routine casts `G +0x17834` from `RaptureElement` to `CharaElement` through
`0x009DA6CC` with type descriptors `0x01269C58` and `0x01269CC0` (`STATIC`).
Reading `G +0x17834` as the controlled player element and `G +0x17838` as the
player character is `INFERRED`.

## Lock builder `0x00561BB0`

The builder takes one byte argument at `[ebp+8]` and returns with `ret 4`.
Let R be the base of its stack record. Both arms store the record code `0xCC`
at R`+0x00`, the size `0x18` at R`+0x04` and one identity at R`+0x18`, then
call `0x004D6D10` with R, `0xCC` and 0 (`STATIC`). No instruction in the body
writes R`+0x1C`, the second application dword (`STATIC`). The size `0x18`
makes the bridge copy 8 application bytes, so the second dword is whatever the
stack slot held (`INFERRED`).
`xivl-client-structs:manifests/c2s_payload_schemas.json` records 10 distinct
u32 values at application offset 4 over 66 serverbound `0xCC` samples
(`MEASURED`). [The second dword](#the-second-dword) gives the slot address,
the threads the locks run on and the values each path sends.

### Argument 0, unlock

- `0x00561CFE` to `0x00561D26` stores `0xC0000000` at R`+0x18` and sends
  (`STATIC`).
- The builder then stores `0xC0000000` at `+0xC0` and 0.0 at `+0xD0`, posts
  event kind 1 with that identity when `+0xA1` is nonzero, and calls cursor
  vtable `+0x0C` with 0 after clearing cursor byte `+0x08` for every vector
  entry (`STATIC`).
- The unlock arm sends unconditionally. It does not test whether a lock
  exists. The unlock wrapper `0x0075C720` makes that test, the builder does
  not (`STATIC`).

### Argument 1, lock

Let T be the dword at `+0x0C` of the current cursor (`+0xB4`), the cursor's
target object, or 0 when there is no current cursor.

- T equal to `G +0x17834` clears cursor byte `+0x08`, calls cursor vtable
  `+0x0C` with 0 when a current cursor exists, and returns without a send
  (`STATIC`). This arm also catches a missing cursor while `G +0x17834` is
  null. The player cannot lock its own element (`INFERRED`).
- T null with a nonnull `G +0x17834` skips the send and reaches only the
  `+0xA1` event post (`STATIC`).
- Otherwise the current cursor must equal vector entry 0, or the routine
  returns without a send (`0x00561C46` to `0x00561C54`, `STATIC`). Only the
  first cursor locks.
- The send stores `0x004D6750(T)`, the dword at T`+0x88`, at R`+0x18`
  (`0x00561C56` to `0x00561C80`, `STATIC`).
- After the send it stores the same identity at `+0xC0`, stores the square of
  cursor `+0x10` at `+0xD0`, sets cursor byte `+0x08` to 1, calls cursor
  vtable `+0x0C` with 1 and posts the `+0xA1` event (`STATIC`). The cursor
  `+0x10` float is the targetable distance that the target cursor record names
  (`INFERRED` there).

The lock path has no read of a main state or battle mode (`STATIC` for this
body). Its callees beyond the listed getters were not traced.

### The second dword

The builder opens with `push ebp`, `mov ebp, esp`, `and esp, -8` and
`sub esp, 0x8B0` (`0x00561BB0` to `0x00561BB6`), stores the cookie at
`[esp+0x8AC]` and pushes `esi` and `edi`. Let E be the aligned `esp` after the
`sub`. Both arms push 0 and `0xCC` and take R as `[esp+0x18]`, which is
E`+0x08` (`0x00561C64`, `0x00561D08`). R`+0x18` is E`+0x20` and R`+0x1C` is
E`+0x24`, which is `(EBP & ~7) - 0x88C`. No instruction in the body writes that
address (`STATIC`).

Battle and talk locks both call `_setLockonTarget` (`INFERRED`, script paths
below), and that native reaches this one builder through one chain
(`STATIC`). `_setLockonTarget` callback `0x006DE870` loads the receiver vtable
cell `+0x134` and jumps to it (`0x006DE870` to `0x006DE878`). The MyPlayer slot
`0x006E5DC0` tests the argument tag at `0x006E5E17` and calls the lock wrapper
`0x0075C6B0` at `0x006E5E72` or the unlock wrapper `0x0075C720` at
`0x006E5E8C`. The wrapper calls `0x004D9970`, `0x004D7310`, the select
routine, the builder with 1 at `0x0075C6F6` and the select routine again, as
[the lock inside the decided dispatch](#the-lock-inside-the-decided-dispatch)
lists.

The slot address follows from that chain (`STATIC`). Let S be `esp` in
`0x006E5DC0` after its nine prologue pushes (`0x006E5DC0` to `0x006E5DDA`).
The push at `0x006E5E6F`, the return address and the three saved registers of
the wrapper put its body at S`-0x14`. The `push 1` at `0x0075C6F2`, the return
address and `push ebp` give the builder an `EBP` of S`-0x20`. The slot is
therefore S`-0x8AC` when S mod 8 is 0 and S`-0x8B0` when S mod 8 is 4. The
unlock path pushes only its 0 argument at `0x0075C733`, so its builder `EBP` is
S`-0x10` and its slot sits `0x10` higher.

Two candidate writers do not supply the value:

- The select routine (`and esp, -8`, `sub esp, 0x8BC` at `0x00562D33` and
  `0x00562D36`) builds its own record at `[esp+0x28]` after five pushes
  (`0x00562E4D`) and stores the getter result at its R`+0x1C` (`0x00562E69`).
  That store lands on the builder slot only when S mod 8 is 4, and only on the
  send path (`STATIC`). The first select in the wrapper is passed the current
  target, so it returns at `0x00562D9E` and sends nothing (`INFERRED` for the
  run-time object).
- The direct callees that run in the same chain before the builder,
  `0x00CC7510`, `0x0071BC90` and `0x00CC73B0` in `0x006E5DC0` and
  `0x004D9970` and `0x004D7310` in the wrapper, reach no more than about
  `0xC4` bytes below their entry on their normal path. The deepest is
  `0x0071BC90`, whose type-4 path calls `__RTDynamicCast` `0x009DA6CC` at
  `0x0071BD07`. That cast opens an `_SEH_prolog4` frame and calls the RTTI
  search helpers `0x009DA476` or `0x009DA578` and the leaf compare
  `0x009D8870`. The others stay within about `0x40` bytes (`INFERRED` from a
  static walk of direct calls that excludes the error branches through
  `0x009D22B4`, the cast-fail branch at `0x0071BD13` and the cast's throw
  path, which its zero last argument skips, and does not cover indirect
  calls).

The dword is therefore stale stack contents left by an earlier, deeper call on
the same stack before the `_setLockonTarget` callback ran (`INFERRED`). Which
routine wrote it is `UNKNOWN`.

#### The threads the locks run on

A battle lock runs inside the decided dispatch (`INFERRED`, from the script
path in [the lock inside the decided dispatch](#the-lock-inside-the-decided-dispatch)).
`0x006FEBB0` calls `0x00CC7A90`, which loads `[[receiver]+0x1C0]`, takes the
script thread from `0x00CF0910` (`mov eax, [ecx+0x2C]`) and runs the handler
through `0x00CCF7D0` (`0x00CC7A95` to `0x00CC7ABC`, `STATIC`). Whether that
thread runs on its own fiber is `UNKNOWN`.

A talk lock runs inside a talk event script (`INFERRED`):

- `NpcBaseClass._onTalkEvent`, lines 406-446 of `npcbaseclass.lua`, calls
  `_setLockonTarget(self)` at line 422 when
  `desktopWidget:isEventLockonCameraEnable()` is true and
  `_setLockonTarget(nil)` at line 427 otherwise. It then calls
  `_callServerOnTalk`, `_setLockonTarget(nil)` at line 437 and
  `cancelAllTarget`.
- `PopulaceCutScenePlayer._onTalkEvent`, lines 41-73 of
  `populacecutsceneplayer.lua`, has the same lock test with the lock at line 49
  and the unlock at line 64, and no `_callServerOnTalk`.

The native caller `0x00892D70` pushes name literal `0x01056C00`
`_onTalkEvent` at `0x00892DCB`. It obtains its script thread through
`0x006DE170` (call at `0x00892DB7`), `0x006DDBB0` (`0x006DE1B6`), `0x00CC7AD0`
(`0x006DDC13`) and `0x00CF1060` (`0x00CC7AF9`) (`STATIC`). On the create branch
`0x00CF1060` calls the thread constructor `0x00CF3230` at `0x00CF12A1`. That
constructor reads the dword at `0x0130D034` (`0x00CF3231`) and passes it to
`0x00DCEF60` (`STATIC`). The file-backed value of that dword is `0x00020000`,
and `0x00CF3231` is its only absolute reference in `.text` (`STATIC` by byte
scan). `0x00DCEF60` creates no fiber for a negative value. It keeps a
value of `0x9000` or more, raises a smaller positive value to `0x9000`, uses
the dword at `0x0137B45C` for 0, rounds down to a multiple of 16 and calls
`CreateFiberEx` through import cell `0x00F3E0D4` with commit v, reserve
`(v >> 1) * 3`, flags 0 and start `0x00DCEF10`. It stores the fiber at
L`-0x10` (`0x00DCEF75` to `0x00DCEFAA`, `STATIC`). For
`0x00020000` the call is commit `0x20000` and reserve `0x30000`. The resume
routine `0x00DCFD30`, whose error literal at `0x01131154` reads
`cannot resume non-suspended coroutine`, calls `0x00DCEFE0` when L`-0x10` is
nonzero (`0x00DCFD54` to `0x00DCFD60`). `0x00DCEFE0` calls
`ConvertThreadToFiber` (`0x00F3E0CC`) when the thread is not yet a fiber and
then `SwitchToFiber` (`0x00F3E0D8`) (`STATIC`). Each script thread made there
therefore has its own fiber stack, as the
[delegate command producer](../script/delegate-command-producer.md) resume
table records.

Fresh fiber stack pages read as zero, so a lock sent before any call on that
fiber reached the slot depth carries 0. That is the explanation of the zero
talk lock and the zero clear sent after the talk event resumes (`INFERRED`).
It is not proven. `0x00CF1060` reuses a cached thread for the same instance
and kind, as the
[script instance thread lookup](../resource/attribute-resource-and-scene-binding.md#script-instance-handle-and-thread-reuse)
traces, and a reused fiber that once ran deeper could carry a nonzero value.

#### Captured values

The retail captures give these second dwords (`MEASURED`). The lock rows and
the totals over all 33 clears are in
`xivl-captures:studies/c2s-battle-engage-order/derived/accounting.json`, key
`lock_second_dword`. Every `actor, nonzero` lock there follows command 21001
and is followed in its frame by a decide on the same actor (key `locks`). The
split of the clears by the preceding actor lock is not a retained product. It
comes from the decoder of
`xivl-captures:tools/extractors/extract_c2s_battle_engage_order.py` run over
the `pcap-1.23b` captures, with each clear attributed to the most recent
actor lock in client order, the join that key `clears` uses.

| Path | Study shape | Second dword | Records |
| --- | --- | --- | --- |
| Lock from the Active Mode decide | `actor, nonzero` | `0x0466E6A4` | 12 of 16 |
| | | `0x00000040` | 3 of 16 |
| | | `0x048AE2A4` | 1 of 16 |
| Talk lock | `actor, zero` | `0x00000000` | 17 of 17 |
| Disengage clear after a battle lock | clear | `0x03918EB0` | 8 of 16 |
| | | `0x00000000`, `0x00000058` | 2 each |
| | | `0x00000020`, `0x00000040`, `0x00CF97AA`, `0x008B000A` | 1 each |
| Clear that ends a talk lock | clear | `0x00000000` | 15 of 17 |
| | | `0x00000040`, `0x65440100` | 1 each |

The three `0x00000040` locks are `party_battle_leve.pcapng` c2s frames 1356,
1360 and 1386, all on one actor. The `0x048AE2A4` lock is
`war_quest_update2.pcapng` frame 101, the only lock frame that also carries a
`commandDefault` EventStart in the study's engage order table. The
`0x00000040` talk clear is `party_battle_leve.pcapng` frame 1785, after the
selector 101 `talkDefault`, and the `0x65440100` clear is
`cutscene_book.pcapng` frame 202.

`0x0466E6A4` and `0x048AE2A4` are 4 mod 8, lie above the end of the image and
equal no actor id in their capture (`STATIC` for the arithmetic, `MEASURED`
for the actor comparison in the study). `0x0466E6A4` repeats in four separate
captures, which fits a stable heap or stack address better than a value
computed per lock (`INFERRED`). Its source is `UNKNOWN`.

## Lock getter `0x007051F0`

`_getLockonTarget` reads the identity the lock builder stored (`STATIC`).
ghidra-cli 0.2.2 decoded these bodies, and the hashes are of the raw PE bytes.

| Complete body, half-open | Bytes | SHA-256 |
| --- | ---: | --- |
| `[0x007051F0,0x0070531C)` MyPlayer slot `+0x138` | 300 | `cdafa88b6a0a7dea91646f96cf29c5d71def0830233fc8a02b55e1cdc3ed2b65` |
| `[0x0075C690,0x0075C6AF)` locked identity reader | 31 | `5e80489b8e1be6aab665876727bf7df1e02ea9b5de892686a71fcc942c055ede` |
| `[0x0055E6B0,0x0055E6C0)` locked object lookup | 16 | `efa0ca02a0e2561bcd0a6d60dd38fa2e2d712bc3ef82ae832a05c49ca89b3c81` |

- The slot loads the same holder that the setter slot `0x006E5DC0` passes to
  the two wrappers, and calls `0x0075C690` at `0x00705225`.
- `0x0075C690` takes the state object from `G +0x4C0` through `0x004D7310`, the
  object whose builder `0x00561BB0` both wrappers call, and calls `0x0055E6B0`.
- `0x0055E6B0` looks up the identity at the state's `+0xC0` through
  `0x004D9970` on G. A null result makes the reader return `0xC0000000`, and
  any other object makes it return the identity at the object's `+0x88`.
- The slot pushes nil for `0xC0000000` (`0x0070522A`), for an identity with no
  control from `0x00CC7A50` and for a control whose byte `+0x5C` is zero
  (`0x007052C6`). It pushes the control otherwise.

An unlock stores `0xC0000000` at `+0xC0`. `0x004D9970` jumps to the
[registry find](target-cycle-and-pick.md) `0x004DE190`, which returns null for
that value (`0x004DE193` to `0x004DE1A2`), so the getter then returns nil. The
writers of the `+0x5C` byte are not traced here.

## Select `0x00562D30`

Arguments are a cursor index and a target object pointer, `ret 8`. The
identity is `0x004D6750(object)` or `0xC0000000` for a null object.

1. The routine fails through `0x009D22B4` for an index outside the vector,
   loads the indexed cursor and returns at `0x00562D9E` when its `+0x0C`
   already equals the object (`STATIC`). An unchanged target sends nothing.
2. When `0x004D7430` is false and `G +0x17834` casts to `CharaElement`, it calls
   `0x00589290` on the cast element with the identity, 1.0 and 0 (`STATIC`).
   The role of that call is `UNKNOWN`.
3. It posts event kind 0 with `{index, identity}`, sets the cursor target
   through `0x0055E7A0` and calls the bridge slot `+0x64` through `0x00574D90`
   with the index and cursor `+0x04` (`STATIC`).
4. When `0x004D7430` is true, it calls `0x00574DB0` and sends record `0xCD`
   with the identity at R`+0x18` and the getter result at R`+0x1C`
   (`0x00562E37` to `0x00562E6D`, `STATIC`).

The send condition is therefore a changed target and a nonnull `G +0x17838`.
The getter `0x00574DB0` calls slot `+0x6C` of the object at `[[+0x80]]` with a
temporary identity, reads the returned dword and releases the temporary through
`0x00CC9330` (`STATIC`).

### The decided-target bridge

The vtable at `0x00FDFB2C`, whose locator `0x0115FB2C` names
`.?AVLuaActorImpl@Client@Script@Lua@Application@@`, holds `0x0075D750`,
`0x0075D780` and `0x0075D7B0` at byte offsets `+0x64`, `+0x68` and `+0x6C`
(`STATIC`). The first two reach the `DesktopWidget` methods `0x006FE960` and
`0x006FEBB0` that dispatch `_onTargetChanged` and `_onTargetDecided`, as the
target cursor record traces. `0x0075D7B0` reaches `0x008A3F00`, which casts its
argument from `ActorBase` (`0x01270964`) to `DesktopWidget` (`0x012C2108`) and
returns the address of `+0x70` (`STATIC`). Reading `[[+0x80]]` as that
`LuaActorImpl` is `INFERRED` from the slot match.

The second `0xCD` dword is therefore `DesktopWidget +0x70` (`INFERRED`). The
target cursor record shows that for cursor index 0 both dispatch methods store
the identity there when the `0x0007A124` test passes after the script returns,
and the dword at `0x0130C778`, `0xE0000000`, when it fails. The stub overload
record ties that test to `mainTargetDecidedFlag`. A select that changes the
target therefore carries `0xE0000000` unless the flag is still set.

## Decide `0x00562C60`

The decide routine takes no arguments and returns with `ret`. Its order is
`STATIC`:

1. `0x00562C81` to `0x00562C9B`: when `G +0x17834` is nonnull, call its vtable
   `+0x0C` with cursor `+0x04`.
2. `0x00562C9D` to `0x00562CB4`: call the bridge slot `+0x68` through
   `0x00574DA0` with the index `+0xB8` and cursor `+0x04`. This is the
   `_onTargetDecided` dispatch.
3. `0x00562CB9` to `0x00562CC4`: call cursor vtable `+0x14`.
4. `0x00562CC6` to `0x00562D0D`: when `0x004D7430` is true, read
   `0x00574DB0` and send `0xCD` with cursor `+0x04` at R`+0x18` and the getter
   result at R`+0x1C`.

The routine has no target-changed test. The getter runs after the dispatch, so
the second dword is the value the decided dispatch left at `DesktopWidget +0x70`
(`INFERRED`). The dispatcher `0x00CC7A90` enters the handler inline and
creates no thread for the call (`STATIC`), and no path stores the request for
a later tick (`INFERRED`), as the
[Lua callback dispatcher](../script/lua-callback-dispatcher.md#verdict)
records.

### The first call is not the lock

The `CharaElement` vtable at `0x00FA7C50` (locator `0x01148980`, offset 0)
holds `0x00585180` at `+0x0C`, and the `TargetElement` primary vtable at
`0x00FA50C4` (locator `0x01147600`) holds `0x00776340` there. Both bodies are
`ret 4` (`STATIC`). `0x004D72A0` and `0x004D7660` store `G +0x17834` and the
direct callers of `0x004D72A0` sit in `0x0055D990`, whose receiver keeps G at
`+0x7C` (`STATIC`). The complete set of classes
stored at `G +0x17834` was not enumerated, so another class whose slot 3 sends
is not excluded (`UNKNOWN`).

### The lock inside the decided dispatch

The `0xCC` builder has six direct callers: `0x004DAF59`, `0x00563940`,
`0x00564139`, `0x00565E83`, `0x0075C6F6` and `0x0075C737`. Only `0x00565E83`
and `0x0075C6F6` can pass 1 (`STATIC`). `0x0075C6B0` is reached from
`0x006E5E72` in `0x006E5DC0` and from `0x006E7013` in `0x006E6F60`. Name
literal `0x00FD6A8C` `_setLockonTarget` is registered with callback
`0x006DE870`, which jumps through receiver slot `+0x134`. The MyPlayer slot
`0x006E5DC0` passes a tag 4 control's identity to `0x0075C6B0` and calls
`0x0075C720` for any other tag
(`xivl-client-structs:manifests/boot_native_call_contract.json`, row
`_setLockonTarget`). The registrar at `0x00733210` pushes that literal at
`0x007332F9` (`STATIC`).

The shipped script reaches `_setLockonTarget` from the decided handler
(`INFERRED`):

- `DesktopWidget._onTargetDecided`, lines 2999-3171, handles cursor 1 with a
  target other than the player by calling `updateActionMenuWidget` with a
  second argument of true at lines 3127-3131, after its bazaar, actor class and
  talk branches have not returned. A decide on the player makes the same call
  at lines 3133-3139.
- `updateActionMenuWidget`, lines 9485-9578, calls
  `setMainTargetCursorStatus(true)` at line 9520 when that argument is true
  and subtarget selection is off.
- `setMainTargetCursorStatus`, lines 1538-1574, sets `mainTargetDecidedFlag`
  and, when `MyPlayer:isActiveMode()` is true, calls
  `requestAutoLockonTarget` at line 1555.
- `requestAutoLockonTarget`, lines 2913-2955, requires config flag 4, the work
  value `autoLockonEnable`, a current target, the decided flag and a false
  `checkPlayerModeTarget`, then calls `lockonCurrentTarget`.
- `lockonCurrentTarget`, lines 2958-2985, calls
  `_setLockonTarget(currentTarget)` at line 2974 when no lock exists and the
  target is not the player.

`0x0075C6B0` resolves that identity through `0x004D9970`, keeps the previous
cursor target, calls the select routine with the same object, calls the lock
builder with 1 and calls the select routine again with the previous object
(`STATIC`). When the locked object is the current target both select calls
leave the target unchanged and send nothing, so the chain sends one `0xCC`
(`INFERRED`).

The dispatch method `0x006FEBB0` stores 1 at `DesktopWidget +0x7C` before the
`0x00CC7A90` call and 0 after it, then performs the `0x0007A124` test and the
`+0x70` store (`STATIC`). Reading the dispatch as synchronous is `INFERRED`.
Under that reading the decided path emits, in one call chain:

1. `0xCC` with the target identity and an unwritten second dword, from the
   script lock.
2. `0xCD` with the target identity twice, from step 4 of the decide routine.

In passive mode `isActiveMode` is false and the chain sends no lock
(`INFERRED`). `afterTargetChanged`, lines 2578-2697, sets `autoLockonEnable` to
true for cursor 1, and `lockonCurrentTarget` clears it after a lock
(`INFERRED`). `setMainTargetCursorStatus` stores its argument in
`mainTargetDecidedFlag` at line 1541 before its branches. Its false branch then
calls `cancelLockon` only when that flag is true, so the call at line 1563 is
unreachable as decoded (`INFERRED`). `cancelLockon`, lines 3175-3196, calls
`_setLockonTarget(nil)` when the work mode is above 1 and a lock exists. It is
reached from `afterTargetChanged` at line 2591 when cursor 1 loses its target,
and from the config value 13 branch of `updateConfigWork` at line 23917
(`INFERRED`).

## Input handler `0x00565E10`

The `TargetElement` command handler `0x00565E10` is the native input caller of
all three senders. It calls the cycle routine `0x005639B0`, which ends in the
select routine, the select routine for a click, `Escape` and `Enter` without a
target, the decide routine for `Enter` with a target and a click on the current
target, and the lock builder for `RaptureCommands.LockTarget` at `0x00565E83`
(`STATIC`). That toggle is the only native input lock in the handler. It can
send `0xCC` alone, with no `0xCD` in the same routine. The command table, the
installed key bindings and the gates are in the
[target command handler](target-command-handler.md).

No instruction in the handler body reads chara `+0xF0`, a main state, or
battle mode (`STATIC`).

### The state gate

The handler, the lock builder and the decide routine do not test the main
state that clientbound `0x0134` reports (`STATIC` for those bodies). The
active-mode gate on the decided lock is `isActiveMode` in the script
(`INFERRED`). `CharaBaseClass.isActiveMode`, lines 326-354 of
`charabaseclass_cliprog.lua`, calls `_isActorMainStatMode` with 2, 4, 8 and 16
in turn. The
[chara desktop record](https://github.com/XIVLegacy/xivl-client-structs/blob/f303ef13882b74e979190d9c4a63b9056df7e338/docs/chara-desktop-native-contract.md#main-stat-mode)
shows that the native reads chara `+0xF0` and that mode 2 is true for stat
`0x02` or `0x51`. Whether the `0x0134` state byte is written to chara `+0xF0`
is `UNKNOWN` here. The toggle lock and the select and decide sends have no
mode gate (`STATIC` for the bodies above).

### The lock from a main state change

`DesktopWidget.processCharacterActorMainStatUpdated`, lines 5494-5641, is a
second script path to the lock (`INFERRED`):

- For the player's own character that is not dead, a third argument equal to 2
  calls `requestAutoLockonTarget` at line 5571, then
  `updateActionMenuWidget(false)`. Under the conditions listed above, a decided
  target with `autoLockonEnable` still set then sends `0xCC` through
  `_setLockonTarget` and `0x0075C6B0` with no decide and no `0xCD` from the
  decide routine. Reading the third argument as the new main stat is
  `INFERRED` from the handler name.
- For the player's own character that is dead, it calls
  `_setLockonTarget(nil)` at line 5530 before it clears the target.
- For a current target that is not a player and is dead, it calls
  `_setLockonTarget(nil)` at line 5606 when that target is the locked one.

A clientbound `0x0134` state 2 record after the 21001 request can therefore
send the lock by itself when a decided target exists, if the native routes
that record to this handler. The native caller of the handler and the source
of its arguments are `UNKNOWN`.

## Other lock and select callers

| Routine | Order | Reached from | Tier |
| --- | --- | --- | --- |
| `0x0075C6B0` | Select the requested object, lock 1, restore the previous object through select. Each select is skipped for a negative `+0xB8`. | `_setLockonTarget` through `0x006E5DC0`, and `_aimCameraTutorial` callback `0x006E6F60` at `0x006E7013` | STATIC |
| `0x0075C720` | Lock 0 only when `+0xC0` is not `0xC0000000`. | `_setLockonTarget` with a non-character argument, and `_cancelAimCameraTutorial` callback `0x006E7050` at `0x006E70F9` | STATIC |
| `0x004DAF00` | Lock 0 at `0x004DAF59` without the wrapper test, then select null for the current index when it is not negative, then clear and set state byte `+0xA0`. | `0x004DB5B0` and `0x004DC690` | STATIC |
| `0x00563920` | Lock 0 when the argument object resolves from `+0xC0`, then select null on every cursor whose target is the argument. | Eight direct sites in `0x004DAC20`, `0x00563E60`, `0x00585E20`, `0x00587880`, `0x005882B0`, `0x00588A20`, `0x0058B2A0` and `0x0058E860`. The site at `0x0058B2CB` runs for every [`0x00CE` of a non-local actor](../actor/zone-arrival-and-loading-release.md#arrivals-of-other-actors) | STATIC |
| `0x00563E60` | Calls `0x00563920` for a cursor target beyond a distance test and calls lock 0 at `0x00564139` when a squared distance exceeds `+0xD0`. | Slot 6 of the `TargetElement` primary vtable, once per frame | STATIC, see [the distance release](#the-distance-release) |

The `_aimCameraTutorial` and `_cancelAimCameraTutorial` registrars at
`0x0073B7F0` and `0x0073B940` load the callbacks at `0x0073B827` and
`0x0073B977` and push name literals `0x00FD72C0` and `0x00FD72D4` (`STATIC`).

`0x004DAF00` and `0x00563920` send the unlock before the select. A clear
through them emits `0xCC` with `0xC0000000` followed by a `0xCD` for the null
identity when the cursor had a target (`INFERRED` from the call order and the
select conditions). The select sends `0xCD` only when the target changes and
`0x004D7430` is true, which means `W +0x17838` is nonzero
(`0x00562E2E..0x00562E35`, `STATIC`). The s2c `0x000E` and `0x0011` arms zero
that dword before they reach `0x004DAF00`, so on that path the reset sends
`0xCC` and no `0xCD`, see
[logout and title return](logout-and-title-return.md#what-the-target-clear-sends-on-this-path).
The selected removal caller is below.

### Character removal

STATIC. The `0x00CB` dispatcher arm at `0x004DCCF6` receives the normalized
sub-event source key. It exits on the `0x00575750` refusal or when the
current element lookup at `0x004DCD0F` returns null. The lookup uses the
general map at `G+0x17804`. This arm takes no actor key from the application
body and performs no generation comparison. `0x004DCD45` calls the
current element's deleting slot 0 with argument 1.

For CharaElement table `0x00FA7C50`, slot 0 selects `0x00590360`, which
calls the destructor at `0x00590363`. The destructor requests separate
actor-control release through `0x0058E8DC`, then passes the element
pointer to `0x00563920` at `0x0058E8F0` if the TargetElement exists.
The helper first resolves the locked key through the factory map at
`G+0x4E4`. Only a result equal to the removed element invokes unlock.
The cursor loop at `0x00563950..0x005639A0` selects null on each cursor
whose `+0x0C` equals the same element. `0x0055E7ED..0x0055E7F4` sets
the no-target key and clears that pointer. Before factory-map erase, the
base cleanup repeats the equality pass at `0x004DAC6D` if the target
element at `G+0x4C0` exists and differs from the removed element. Its
deferred general-map path clears node `+0x10` at `0x004DACC9` before
queuing the physical erase.

The null select calls bridge slot `+0x64` at `0x00562E26` after clearing
the cursor. The bound LuaActorImpl path reaches `0x006FE960`, which
checks the one-based index and packages a nil actor for `0xC0000000`.
`0x006FEACC` requests `_onTargetChanged(index, nil)` before element
erase. The NullActorImpl cell `0x00FE0310` selects a return-only method.
The [script consumers](../script/target-selection-receivers.md#widget-consumers)
describe the separate active-cursor lookup and widget update. The
clear request does not establish live Lua completion or presentation.
The independent `0x00562E2E` gate still controls the outbound select.

## The distance release

STATIC. Slot 6 of `TargetElement`, `0x00563E60`, is the per-frame update of the
state object. Its steps in order, with the body hash in the
[range table](target-cycle-and-pick.md#input-and-method):

1. When `+0x98` is 1 and the current index `+0xB8` is not negative it selects
   the result of `0x004DA4A0(state +0x94, 0)` (`0x00563E70` to `0x00563E9E`).
   The constructor stores 0 at `+0x98` (`0x00566915`), so this step needs a
   later store.
2. It reads `G +0x17834` through `0x004D72E0` and casts it with `0x009DA6CC`
   from type descriptor `0x01269C58` to `0x01269CC0`, the `RaptureElement` to
   `CharaElement` cast the select routine uses. A null result skips every step
   below (`0x00563EC4`). The player position P is `0x004CFE30(out, 1)` of that
   element, the [world position](target-cycle-and-pick.md#range).
3. For each entry of the cursor vector at `+0xA8` to `+0xAC`, a null entry or a
   null target object at cursor `+0x0C` is skipped. Otherwise it forms the
   difference of the target's `0x004CFE30(out, 1)` position and P, sums the
   squares of lanes 0, 1 and 2 (the w lane is not added) and compares in double
   with the square of the float at cursor `+0x10`. The sum is single
   precision, `SUBPS` at `0x00563FA6` and `MULPS` at `0x00563FE3`, then
   `SHUFPS 0xAA` with `ADDPS` (lane 2 plus lane 0, `0x00563FE9` to
   `0x00563FED`), then `SHUFPS 0x55` with `ADDPS` (plus lane 1,
   `0x00563FF0` to `0x00563FF4`), so the order is (z2 + x2) + y2. Lane 0 is
   then converted with `CVTPS2PD` at `0x0056400D` and compared in double with
   the cursor float squared in double. A squared distance strictly
   greater calls `0x00563920(state, target object)` (`0x00563EDA` to
   `0x00564024`). That routine unlocks when the lock holds the object and
   selects null on every cursor that targets it, as in
   [Character removal](#character-removal).
4. It resolves the locked identity at `+0xC0` through `0x004D9970`. A nonnull
   element takes the same difference with P, and a squared distance strictly
   greater than the float at `+0xD0` calls the lock builder with 0
   (`0x00564035` to `0x00564139`). The builder stores that float at lock time
   as the cursor `+0x10` float squared in double and narrowed to float
   (`0x00561C98` to `0x00561CAC`). The unlock arm sends `0xCC` with
   `0xC0000000` unconditionally, as the [unlock](#argument-0-unlock) arm says.
5. The routine goes on to the current-cursor change test at `0x0056413E`,
   which was not traced here.

The cursor `+0x10` float is written by `_setTargetableDistance`
(`0x0075F010` to `0x0055EB30`) and is 50.0 from `0x00FA3490` in a fresh cursor
(`STATIC`, the [target cursor record](https://github.com/XIVLegacy/xivl-client-structs/blob/f303ef13882b74e979190d9c4a63b9056df7e338/docs/target-cursor-native-contract.md#fresh-cursor-and-the-target-result)).
The shipped `DesktopWidget.initializeTargetCursor` calls
`_initTargetCursors(2)`, `_setTargetableDistance(1, 50)` and
`_setTargetableDistance(n, 50)` for each entry n of `work.subTargetCursorIndex`
(`INFERRED`, script path from the decoded `desktopwidget_connector.lua`, function
`DesktopWidget.initializeTargetCursor`). The dev only script
`commanddebuggerdev` also lists `_setTargetableDistance` in
`xivl-client-scripts:lua/scripts/commanddebugger/commanddebuggerdev.calls.json`.
So R is 50 for cursor 1 and for each sub-target cursor, as it is
for a fresh cursor, and the compared value is the squared distance against
2500.0 in position units.

The update runs once per frame while the walk of `0x004DA680` runs. The
Rapture update `0x004B3C50` calls `0x004B3DD4 -> 0x004DAA10`, which tail-jumps
to `0x004DA680` at `0x004DAB41` with the receiver container `+0x10`, and that
receiver is G, the object the element's `+0x7C` holds (see
[retainer item storage](retainer-item-storage.md) and
[rich text handlers](../resource/rich-text-sheet-and-case-handlers.md)). That walk
visits the ordered map at `G +0x17804` from the leftmost node and calls slot 6
of each element (`0x004DA7C6` to `0x004DA817`). The base constructor
`0x004DAB50` of every element calls `0x004DA9A0` at `0x004DABE6`, which inserts
the element into that map under its `+0x88` key through `0x004DE940`
(`0x004DA9C9`), and the `TargetElement` constructor calls the
base constructor at `0x005668DC`. The walk is skipped while container byte
`+0x504` or `+0x54B` is nonzero or while `0x00575740` on the object at
`+0x510` returns true (`0x004DA6A9`, `0x004DA715`, `0x004DA728`). That
predicate follows the first dword of the object at `+0x510` to A, then the
first dword of A to B, and returns byte `+0x08` of the dword at B`+0x1CC`
(`0x00575740`, `0x00CC9890`). The writers and the state each one means are in
[Rapture container walk gates](rapture-walk-gate-state.md): `+0x504` is a latch
that is set when the client leaves play and never cleared, `+0x54B` is set between
a pair of s2c `0x0004` and the predicate is the script engine's error flag, so all
three are clear in ordinary play (STATIC).

Not established here:

- Whether a script error occurs in a play session, the only way the
  `0x00575740` byte is set while the client plays.
- The second dword of the unlock `0xCC` this path sends. The builder
  does not write it (see [the second dword](#the-second-dword)), and the stack
  residue of this call chain was not walked for slot 6. No capture holds a
  lock that was released by distance.
- The unit of a position component and the origin of the `+0x98` parent chain
  that `0x004CFE30` adds for an actor (`UNKNOWN`).

## Active Mode request

The shipped script builds the command 21001 request (`INFERRED`):

- `DesktopWidget.analyzeShortCutCommand`, lines 4762-4838, handles
  `UILuaCommands.ChangeActivateMode`. When the player is not riding it calls
  `executePlayerActivation` with the negation of `isActiveMode()`.
- `executePlayerActivation`, lines 14589-14611, calls
  `executePlayerReadyCommand(21001)` for true and `(21002)` for false unless
  tutorial lock 4 is active.
- `executePlayerReadyCommand`, lines 13739-13785, resolves the ready command and
  calls `executePlayerCommand`, which calls `MyPlayer:command` at line 13663.
- `executeTextCommandLocal`, lines 20180-22503, has a branch for value 217 that
  calls `executePlayerActivation` at line 21023 and a branch for value 224 that
  toggles the lock through `lockonCurrentTarget` or `_setLockonTarget(nil)` at
  lines 21031-21046.

`PlayerBaseClass.command` submits the event through `_executeCommand`, and the
`_callServerOnCommand` and `_doServerOnCommand` callbacks reach the shared
`0x012D` builder `0x006E2FB0`
(`xivl-client-scripts:docs/equipment-cancel-command-contracts.md`, section
"Route and native fallback", and
`xivl-client-structs:docs/command-talk-native-contract.md`, section "Command
requests"). `ActivateCommand.canFireDetail` admits 21001 only from main stat 0
and 21002 only from main stat 2
(`xivl-client-scripts:docs/passive-mode-command-contract.md`, section "Mode
identities and command-list limit"). The retail request carries the event name
`commandForced` and static-owner low 16 bits 21001, and its reply carries
`0x0134` state byte 2
(`xivl-captures:studies/c2s-012d-event-start/README.md`, section "Combat
stance request context", `MEASURED`). The next row of that table is clientbound
`0x0134` with state byte 2 for the same actor (`MEASURED`). Reading it as the
reply is `INFERRED`. The installed `key_config` sheet binds
`UILuaCommands.ChangeActivateMode` to `F`, as the
[target command handler](target-command-handler.md#key-bindings) records.
Which input produced each captured request is `UNKNOWN`.

The native target-cursor senders above do not send `0x012D` (`STATIC` for those
bodies). The selection of `commandForced` for 21001 through the command
priority was not traced here (`UNKNOWN`).

## The `0x0075EB30` record code

`0x0075EB30` stores `0xCD` at R`+0x00` (`0x0075EB62`), `0x18` at R`+0x04`
(`0x0075EB6A`), the dword at its second argument at R`+0x18` (`0x0075EB54`)
and the dword at its third argument at R`+0x1C` (`0x0075EB72`). It then calls
`0x004D6D10` with R, 0 and 0 (`STATIC`). The routine emits record `0xCD`, as
the target cursor record and `xivl-opcodes:opcodes.json` row `0x00cd` state.
`xivl-client-structs:manifests/c2s_emit_sites.json` lists it under `0x0130` in
`opcode_to_emitter_map` and in the note of the `0x004D6D10` thunk row. That
grouping disagrees with the instructions. The thunk row note, but not
`opcode_to_emitter_map`, also lists `0x0075ED30`, which stores code `0xCF` and
size `0x40` at `0x0075EE30` and `0x0075EE38` (`STATIC`).

`0x0075EB30` is the `DesktopWidget` cursor-one image branch poster. The battle
select and decide records come from `0x00562D30` and `0x00562C60`. The
`decompAnchor` of `xivl-opcodes:opcodes.json` row `0x00cd` therefore names a
real but secondary `0xCD` sender (`STATIC` for the code, `INFERRED` for its
share of traffic).

The lock and the battle `0xCD` sends pass the record code as the second
argument of `0x004D6D10`, and `0x0075EB30` passes 0 (`STATIC`). The bridge
copies those two trailing arguments into an 8 byte local for `0x00DAE010`, and
their use there is `UNKNOWN`.

## Open

- The run-time classes stored at `G +0x17834`, and so whether any decide-time
  slot 3 call sends.
- The native caller of `processCharacterActorMainStatUpdated` and the source
  of its third argument.
- The writer that copies the `0x0134` state byte to chara `+0xF0`.
- The input that issues the value 217 and 224 text commands.
- The selection of the `commandForced` event name for command 21001.
- The consumers of the lock event kind 1 and select event kind 0 posted
  through `0x004D7980`.
- The role of the `0x00589290` call in the select routine.
- The routine that leaves `0x0466E6A4` in the lock slot, and whether the
  decided dispatch thread has its own fiber.

## Reproduction

Check the executable size and SHA-256, map VAs to file offsets through the
section table, and decode each half-open body in the first table with Capstone
x86-32. Compare each store, compare and call with the addresses named above.
Scan `.text` for `E8` and `E9` `rel32` targets equal to `0x00561BB0`,
`0x00562D30`, `0x00562C60`, `0x0075C6B0` and `0x0075C720` to rebuild the caller
lists. Read the locators at `[vtable - 4]` and the names at type descriptor
`+0x08` for the RTTI claims. Read the command name literals from the immediate
pushed before each `mov ecx, <object>` and `call 0x00928C90` pair in the
constructors at `0x00F0DD14` to `0x00F0E114` and at `0x00F21209` to
`0x00F21229`. For the second dword, follow `esp` through each push, call and
`ret` operand from `0x006E5DC0` into the builder, read the dword at
`0x0130D034` through the section table, scan `.text` for its little-endian
address, and resolve the import cells `0x00F3E0CC`, `0x00F3E0D4` and
`0x00F3E0D8` through the import directory. Decode the scripts with
`xivl-client-scripts:tools/retail_script.py` and check them against
`manifests/scripts.json` before reading the cited lines. For the captured
values, run the decoder of the study extractor over the `pcap-1.23b` captures
and group every client `0xCC` by its second dword and by the shape of the most
recent actor lock. No decompiled body, script body or ignored export is a
tracked evidence dependency.
