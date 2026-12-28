# Repeated SetMap and the layout loading byte

A SetMap `0x0005` that names the region already held can stage no layout. It
does so only while one byte on the layout element is clear. This page records
that early return, who sets and clears the byte, the two client `0x0007`
emitters around it, and what remains unproved for a seamless map crossing.
It also records how staged region and weather values become the retained
inputs read by the ordinary weather indicator.

## Tiers

| Tier | Meaning |
| --- | --- |
| STATIC | Read from instructions or data at a cited address |
| INFERRED | A consequence of cited facts. The unproved link is stated |
| UNKNOWN | No evidence closes the question |

## Input and method

The executable is retail 1.23b `ffxivgame.exe`, 15996808 bytes, image base
`0x00400000`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`. All
addresses are VAs. Rows were read with `ghidra disasm` on Ghidra 12.1.4. The
project holds no instructions for the `0x0059CED0` arm and some other ranges,
so those were read with LLVM objdump 21.0.0 (`objdump -d
--x86-asm-syntax=intel`). Table cells were read from the file-backed PE
sections.

Direct call sites below come from a scan of `.text` for `E8` relative calls
that resolve to the target. `ghidra x-ref` listed only some of the sites for
`0x00586F40` and `0x00586FB0`.

## Layout element

The dispatcher arm `0x004DCBF7` takes the pointer at dispatcher object
`+0x4E0` and calls its slot 9 for opcodes `0x0005`, `0x000D`, and `0x0010`.
`0x0059CED0` is in slot 9 of the MapLayoutElement table `0x00FAAD88`, at cell
`0x00FAADAC`. The constructor `0x0059EE50` stores that table. The getter
`0x004D7390` returns the `+0x4E0` field of its receiver.
[Map loading state and writers](../event/airship-scene-sequence.md#map-loading-state-and-writers)
gives the construction chain from the factory callback to that field of the
element container. It also records the `+0xB9` writers, including the store at
`0x0059CF66` in the staging branch below and the reset `0x0059C8F0`.
[Reset inputs](../event/airship-scene-sequence.md#reset-inputs) records the
same container as the receiver of the main command dispatcher `0x004DC690`.
This page calls the element L.

## STATIC: repeated SetMap

The `0x0005` arm of `0x0059CED0` starts at `0x0059CEF9`. R is the u32 at
application `+0x00`.

1. It stores application `+0x04` at L `+0x98` and calls `0x00560FC0` with the
   byte at application `+0x08`, raised to at least 1.
2. If R is zero it stores 1 in byte L `+0xBA` and returns.
3. It calls `0x00586F40` with R OR `0x400` (`0x0059CF36`).
4. At `0x0059CF3E..0x0059CF4D`, if byte L `+0xBC` is zero and dword L `+0x94`
   equals R, it jumps to `0x0059CF72` and returns.
5. Otherwise it calls `0x00586F40` with `0x4FF`, stores R at L `+0xAC`, and
   stores 1 in bytes L `+0xB9` and `+0xBA`.

The early return therefore stages nothing at `+0xAC` and sets neither
`+0xB9` nor `+0xBA`. Steps 1 and 3 still run.
It does not clear an older staged region or either existing flag. The
zero-region arm also leaves `+0xAC` and current region `+0x94` unchanged.

## STATIC: who sets +0xBC

The CharaElement `0x00E2` arm stores 1 at `0x0058CDC3` through `0x004D7390`.
It does so for every case except a self actor with selector `0x15` or `0x16`.
A non-self actor also reaches the store. The
[selector page](e2-selector-state.md#conditional-effects) owns that arm.

## STATIC: who clears +0xBC

| Store of zero | Routine |
| --- | --- |
| `0x0059E4BA` | The consumer `0x0059E3C0`, on both of its branches |
| `0x0058A759` | Stage 15 of the arrival tick `0x0058A090`, for the local element |
| `0x0059C935` | A field reset at `0x0059C8F0` that also zeroes `+0x94`. Its direct callers are `0x004DAFA2`, inside `0x004DAF00`, and `0x0059EAB4` |
| `0x0059D11A` | `0x0059D0D0`, which also zeroes `+0x94`. Its direct callers are `0x006AF403` and `0x006B24D2` |
| `0x0059EF19` | The constructor |

The `0x000E` dispatcher arm at `0x004DCC65` calls `0x004DAF00` at
`0x004DCC73`, and the `0x0011` arm calls it at `0x004DCCA0`. The call sites
`0x004DB5D5`, `0x004DB657`, and `0x004DB676` are three arms of `0x004DB5B0`,
slot 1 of the dialog event at container `+0x49C`. They serve values 2, 1, and 0
of its second argument byte. With a non-null phase controller pointer at
container `+0x4BC`, they request phases `0x18`, `0x0A`, and `0x0B`. The
[dialog callback arms](zone-link-loss-error.md#button-handler-and-the-screen-after-it)
record these effects.
[Reset inputs](../event/airship-scene-sequence.md#reset-inputs) traces the
message-dialog producer chain into the callback and reads that byte from
message metadata, apart from the dialog result.

At `0x004DAF91` the reset routine `0x004DAF00` loads the receiver of
`0x0059C8F0` from container `+0x4E0`, and it calls at `0x004DAFA2` when that
pointer is not null. Reset
inputs records the same call. At `0x0059EAB4`, MapLayoutElement destructor
`0x0059E9D0` calls the reset on itself. The deleting destructor
`0x0059F590`, reached through table cell `0x00FAAD88`, calls that destructor
at `0x0059F593`. That the receivers of `0x0059D0D0` are the layout element
is INFERRED from the shared field offsets. No producer of a particular
`0x000E` or `0x0011` record is identified. Whether a dialog completes at a
map change is not traced. Both `0x0059D0D0` calls are
[conditional on a byte of the calling object](../resource/layout-residency-and-seam-join.md#region-and-byte).

The consumer takes a region as its first stack argument. When it is nonzero it
writes it to L `+0x94`. A zero region leaves `+0x94` unchanged. Both branches
reach the `+0xBC` store.

The consumer has three direct call sites: `0x0059E6F7` in `0x0059E6D0`,
`0x006A7970`, and `0x006B0A34`. The
last two pass fixed regions, see
[Region and byte](../resource/layout-residency-and-seam-join.md#region-and-byte).
`0x0059E6D0` passes L `+0xAC` as the region. Its one direct caller is
`0x0058A383` in stage 6 of the arrival tick. Stage 6, at `0x0058A345`, reaches
it only for the local element, only when the arrival type at element `+0xE4`
is 1 or the zoning flag at `+0xE6` is 1 (`0x0058A35C..0x0058A36C`), and only
after `0x0059C960` returns true.

Stage 15 stores zero for the local element without testing the type. The
[arrival stage table](../actor/animation-bank-routing.md#receive-case-immediate-arm-and-arrival-stages)
owns the stages and their waits. The tick runs stages for types 1 to 10 and 15
to 24.

### Writer search limits

Two searches support the setter and clear rows.

- A byte scan of `.text` from `0x0055C000` to `0x00600000` for the byte store
  forms `C6 /0` and `88 /r` with a 32-bit displacement of `0xBC` and no SIB
  byte. Its hits are the set and the five zero stores above.
- For each direct call of the getter `0x004D7390` anywhere in `.text`, the 64
  bytes that follow were read. The only stores to `+0xBC` there are
  `0x0058CDC3` and `0x0058A759`.

Neither search covers other addressing forms, wider or overlapping stores,
block copies, indirect calls, a saved or inline-loaded layout pointer used
outside the scanned range, or runtime writes. The table is not a writer
census.

## STATIC: retained region and weather publication

The [received numeric inputs](../actor/zone-initialization-inputs.md#received-numeric-and-string-inputs)
distinguish SetMap region and zone. The
[ordinary region owner](../resource/minimap-base-tiles.md#ordinary-region-owner-and-query-admission)
records their scene publication. The retained fields here feed the
[weather indicator reader](../resource/system-tray-weather-indicator.md#current-map-and-weather-input),
whose priority is nonzero `+0x9C`, then nonzero `+0xB0`, then a region
default using nonzero `+0x94`, otherwise `+0xAC`. The reader does not require
the pending weather byte `+0xBB` or a nonzero current region before returning
either weather field.

### Arrival readiness before region consumption

STATIC, from Ghidra and LLVM instruction reads checked against the identified
PE. Let A be the CharaElement, P its container at A+`0x7C`, and L the current
MapLayoutElement returned through `0x004D7390` on P. The
[received arrival arm](../actor/animation-bank-routing.md#receive-case-immediate-arm-and-arrival-stages)
calls `0x0058ADC0`, then calls the arrival dispatcher `0x0058A090`
immediately at `0x0058B35C`. This setup resets the stage bits only when the
previous stored zoning flag A+`0xE6` is not 1. Its stored-flag-1 arm replaces
the destination and retains the current type and stage.

The dispatcher entry `0x0058A096..0x0058A0C2` returns for a negative signed
type A+`0xE4`, nonzero byte A+`0xEC`, or a null P+`0x4CC` returned by
`0x004D7340`. The supported type switch still applies. It determines local
identity at `0x0058A0E2..0x0058A0F3` by comparing A with `0x004D86B0(P)`.
That getter prefers P+`0x17838`, otherwise P+`0x17834`. These are current
pointer conditions, not a conclusion based only on the packet's actor ID.

Stage 0 falls through into stage 1 in the same call. Stage 1 requests the
loading or fade path described below. Stages 2 through 5 each advance the
stage bits and return when admitted. They do not loop through to stage 6
inside one dispatcher call. CharaElement table cell `0x00FA7C68` selects
slot 6 `0x0058DF90`, which calls the dispatcher at `0x0058DFBA` for later
visits. The following table describes the local branch only.

| Stage | Native entry | Gate or action before advancing |
| ---: | --- | --- |
| 2 | `0x0058A238` | Under A+`0xE8` bit `0x80`, waits while `0x004D70F0(P)` returns nonzero. Otherwise waits while `0x0055DB00` on P+`0x4CC` returns nonzero. |
| 3 | `0x0058A274` | Stored zoning flag other than 1 clears A+`0xE8` bit 0, posts `0x27 {1,type}` and copies the destination through `0x005878A0`. Flag 1 skips these actions here. |
| 4 | `0x0058A2EC` | Zoning flag 1 passes. Otherwise waits for A+`0xE8` bit 0. |
| 5 | `0x0058A30E` | Stores `0x708` at global `0x01338D30`, then advances and returns. |
| 6 | `0x0058A345` | Only type 1 or zoning flag 1 tests L+`0xBA` through `0x0059C960`. Zero returns at `0x0058A780` without advancing. Nonzero calls `0x0059E6D0` at `0x0058A383`, then advances to 7 and returns. Other types with flag other than 1 advance without that consumer. |

The `0x708` counter is consumed by the later stage-9 loading wait. Stage 6
does not decrement it or impose a deadline. The
[SetMap branches](#static-repeated-setmap) supply L+`0xBA`: zero region sets
it, and an admitted nonzero staged region sets it. Same-region suppression
sets no new pending flag. The earlier arrival gates do not manufacture a
pending region when this byte is zero.

#### Loading timer or fade completion

The [loading-bit contract](../actor/animation-bank-routing.md#loading-bit-and-the-temporary-gain)
owns the type-dependent bit and stage-1 calls. For the bit-`0x80` path,
`0x004D6FE0(1,1)` reaches `0x0056A5F0` on NowLoading N at P+`0x175A4`.
A null N makes the wrapper do nothing, and stage-2 reader `0x004D70F0`
returns zero without one. With N present, the reader calls `0x00569F40`,
which returns N+`0x228`.

At `0x0056A5F3..0x0056A61D`, an existing positive count N+`0x21C` and
second argument 1 skip new setup. Otherwise the method increments the count
and writes the first argument to N+`0x228`. The admitted positive-count,
nonzero-first-argument arm records `GetTickCount` at N+`0x220`, clears
N+`0x224` and resets the embedded timer with due 0 and period 33 ms at
`0x0056A64B`. It does not turn a reused positive count into a fresh timer.

Constructor `0x0056A4A0` builds TimerEx at N+`0x1B8` and installs table
`0x00FA5880` there. TimerEx callback `0x00569B80` calls virtual `+4`, whose
cell `0x00FA5884` is `0x0056A850`. Its receiver T is N+`0x1B8`.
The callback returns while byte N+`0x34` is zero at `0x0056A859`.
For positive N+`0x21C`, it computes the native `GetTickCount` difference
from N+`0x220/+0x224`, divides by double 1000.0 at `0x00F91C48`, and stores
the result as binary32. Only a result strictly above 1.0 stops the timer and
clears T+`0x70`, which is N+`0x228`, at `0x0056A8D9`.
This is a conditional timer completion, not a number of arrival visits.
Its current form-completion state, timer admission and clock history remain
inputs. Clock rollover and presentation remain unqualified. The
[timer dispatcher](../resource/sqwt-timer-label.md#timer-dispatch)
owns the shared callback scheduling boundary.

N+`0x34` is written by the shared XamlMenuBase form-completion path.
NowLoading construction `0x0056A4A0` calls base `0x006A5230` at
`0x0056A4D1`. That base initializes the byte to zero at `0x006A527B`.
NowLoading then calls `0x006A52D0` at `0x0056A53F` with the same receiver
and its form path. With handler allocation successful,
`0x006A530E..0x006A5316 -> 0x006A59F0 -> 0x006A58A0` retains N at
handler+`0x18` and callback `0x006A5000` at handler+`0x1C`.
The [shared completion contract](../input/sqwt-creation-pointer-joins.md#standard-worldselection-completion)
owns registration on the reader and the admitted asynchronous completion
dispatch. Cell `0x00FCFE98` selects `0x006A54F0`, which restores the retained
N from handler+`0x18` and jumps to handler+`0x1C`.

`0x006A5014..0x006A502B` transfers the result container into N+`0x1B0`
and reads its Window through N+`0x1B4` then container+`0x2C`. After the
owner assignment and drawing-context request at `0x006A503D/0x006A504B`,
`0x006A5056` stores 1 to this N+`0x34`. The context request's return is
not tested before the store. It precedes NowLoading virtual `+0x10`, cell
`0x00FA589C -> 0x0056A7F0`, and virtual `+0x14`, a no-op through
`0x00FA58A0`. It also precedes pending-Show processing at
`0x006A508A..0x006A50B8`. The marker therefore records the admitted form
completion, not a successful Window attachment, shown transition or draw.

With allocation successful, the container calls N's constructor at
`0x004D7B43` and retains its result at P+`0x175A4` at `0x004D7B55`.
Allocation failure stores zero there. `0x004D6FE0`, `0x004D70F0` and
`0x004D7110` use that same current field. The last returns N+`0x34`, while
the stage-2 reader returns the separate N+`0x228`. The loading count and
timer above belong to this shared object. `0x004D6FE0` tests N for null but
does not test N+`0x34` before calling `0x0056A5F0`. These bodies do not
prove that completion precedes the first loading request or timer reset.
The ordinary Show/Hide helpers `0x006A4D60/0x006A4DB0` do not directly
change the marker. Their retained NowLoading `+0x18/+0x1C` targets at
`0x00FA58A4/0x00FA58A8` are both the no-op `0x006CE2E0`.

A bounded search for byte-store forms `C6 /0` and `88 /r`, with `+0x34`
as a one-byte or four-byte displacement and no SIB byte, found no candidates
in `[0x0056A4A0,0x0056AA00)` and only `0x006A5056/0x006A527B` in
`[0x006A4D30,0x006A5356)`. The delegate receiver and retained table targets
above qualify those two stores for N. This does not exhaust saved aliases,
other addressing forms, wider stores, bulk copies or runtime writers.

For the bit-clear arm, `0x0055DB00` returns the fade owner's byte `+0x244`.
Stage 1's `0x005606B0` writes it from whether the requested frame count is
positive. `0x0055DA80` clears it on selector `0x19`. The
[PlaneFade route](../resource/plane-fade-scene-record.md#controller-update)
records the conditional completion producer and its remaining return-route
qualification. A guessed loading delay cannot substitute for either reader.

#### NowLoading end, opacity and same-owner rearm

STATIC. Ghidra CLI disassembly and LLVM objdump were checked against the
identified PE for `0x004D70B0`, `0x0056A5F0`, `0x0056A6D0`,
`0x0056A7C0`, `0x0056A850` and the shared Show/Hide helpers. N below
denotes one live object selected by P+`0x175A4` throughout the call.
Count C is the signed dword N+`0x21C`.
The wait byte N+`0x228`, form-complete byte N+`0x34` and separate
control byte N+`0x229` have distinct stores and readers.

For normal stage 1's request `0x004D6FE0(1,1)`, C=0 admits
`0x0056A5F0`: C becomes 1 at `0x0056A611`, the wait byte becomes 1
at `0x0056A617`, and the current `GetTickCount` epoch is stored before
the due-0, 33-ms reset at `0x0056A64B`. It requests shared
Show `(1,1,0)`, root VisualOpacity 0 and N+`0x229=1` at
`0x0056A658..0x0056A675`. Existing C>0 with second argument exactly
1 returns before these writes. The general start arm increments when
C<=0 or that argument is not 1, writes its first argument's low byte
to N+`0x228`, and performs presentation setup only when the new C is
positive. Its zero-first-argument arm stops the timer, requests shared
Show, requests opacity 1 and sets N+`0x229=1`.

The [stage-12 predicates](../actor/animation-bank-routing.md#loading-bit-and-the-temporary-gain)
require the local element, a true `0x004D7110` form-completion read,
type other than `0x10` or `0x15` and loading bit `0x80`. That selected
arm calls `0x004D70B0(1)` at `0x0058A60E`. The independently registered
Lua `_fadeInNowLoadingForNoticeEventJustInArea` route reaches the same
wrapper with argument 1 through `0x0075B510..0x0075B519`, under its
[MyPlayer identity-pair predicate](https://github.com/XIVLegacy/xivl-client-structs/blob/6b435b3d5a8c802760e390dff3ba03ccca0cdc07/manifests/fade_actor_group_native_call_contract.json).
The MyPlayer override `0x006E32F0` skips the call only when both receiver
dwords `+0x128/+0x12C` equal the current dword at `0x0130C778`.
Otherwise `0x006E331C` calls `0x0075B510` and then copies the current
sentinel into both fields at `0x006E3326/0x006E3332`. The Lua and stage
callers must still resolve their respective context to the same live P
before their loading state can be combined.

STATIC. `0x004D70B0` returns when P+`0x175A4` is null. Otherwise it
requests the [temporary gain restore](../resource/sound-effect-triggers.md#temporary-gain-and-restore)
at `0x004D70CC`, then reloads the current N at `0x004D70D5` and calls
`0x0056A7C0(a)` at `0x004D70DC`. The same-N interpretation requires
that field still to select the live N after the gain call. The wrapper checks the pointer before the gain call.

`0x0056A7C0` returns when C is zero. For nonzero C it calls
`0x0056A6D0(a,0)` at `0x0056A7D3`, then forcibly stores C=0 at
`0x0056A7D8`. Only the helper can schedule the hide.
The generic decrement helper `0x0056A6D0(a,b)` returns without mutation
only when C=0 and b is exactly 1. Otherwise it subtracts one, stores C
at `0x0056A6EF`, and writes a's low byte to N+`0x228` at
`0x0056A6F5`. Only a post-decrement count of exactly zero enters its
presentation arms.

The separate wrapper `0x004D7030(a,b)` uses the same current field and
gain-restore call, but forwards both arguments to `0x0056A6D0` at
`0x004D7061` without the force store.

| Selected input | Count and wait writes | Timer or presentation request |
|---|---|---|
| Force end `(1)` with C=0 | None | Existing timer is unchanged. The outer wrapper already requested gain restore. |
| Force end `(1)` with C=1 | Helper decrements to 0, wait becomes 1, force store leaves C=0 | Reset due 0, period 33 ms at `0x0056A713`, then save a fresh tick epoch, request shared Show `(1,1,0)` and root opacity 1 at `0x0056A718..0x0056A74E`. |
| Force end `(1)` with C>1 | Helper decrements once, wait becomes 1, force store then makes C=0 | No timer reset, stop, new epoch, Show or immediate opacity write in this arm. |
| Generic decrement with post-count 0 and a=0 | Wait becomes 0 | Stop at `0x0056A75F`, shared Hide at `0x0056A766`, opacity 0 at `0x0056A77E`, control byte N+`0x229=0` at `0x0056A783`. |

The nonzero-a, post-count-zero branch uses the same internal timer at
N+`0x1D8` as the start path's TimerEx. It resets the timer before reading
and storing the new epoch. The helper contains no general clamp against
an unbalanced decrement: C=0 with b other than 1 becomes -1 and does
not enter a presentation arm. The normal loading lifecycle below uses counts 0 and 1.

STATIC. The callback `0x0056A850` returns without a timer or opacity
write while N+`0x34` is zero. With that gate admitted, its C>0 branch
samples elapsed seconds, requests root opacity rising toward 1 and
stops only after the binary32 result is strictly above 1. It clears
N+`0x228` at `0x0056A8D9` without clearing C or N+`0x229`.
Its C<=0 branch derives `1 - elapsedSeconds` and holds at zero without
ending when the result is exactly zero. Only a result below zero enters
`0x0056A921..0x0056A948`: it clamps to zero, stops the timer, clears
T+`0x70` = N+`0x228` at `0x0056A93D`, calls Window Hide
`0x00921F30` at `0x0056A943`, then clears T+`0x71` = N+`0x229`
at `0x0056A948`. Both branches request the sampled float through
VisualOpacity setter `0x009402C0` at `0x0056A95C` on the Window
from `[N+0x1B4]+0x2C`. The
[indicator contract](../resource/nowloading-indicator-animation.md#separate-native-opacity-timer)
qualifies that property and separates it from the icon's skin clock.

INFERRED under these current-object and clock conditions. A normal
single request followed by force end changes C from 0 to 1 to 0,
arms fade-out from a fresh epoch and permits a later stage-1 `(1,1)`
request to start again on this N. A new start at C=0 replaces the
shared timer's schedule and epoch even if a prior fade-out has not yet
finished. The callback reads the current C, rather than a retained
direction from the earlier request. A force end from C>1 leaves the
old schedule and epoch in place. A still-running callback then takes
its C<=0 branch using that epoch. An already stopped timer gets no
new hide visit from the force store alone.

Shared Show `0x006A4D60` first stores its pending byte at N+`0x35`.
It requires the result container N+`0x1B4` and its Window `+0x2C` to
be nonnull before dispatch through `0x0096DE30`. Shared Hide
`0x006A4DB0` tests the same pointers before `0x0096DE70`. The
[shared Window route](../input/sqwt-creation-pointer-joins.md#standard-worldselection-completion)
does not equate Show success with Desktop attachment. The direct opacity
accesses following these calls perform their own pointer loads, not a
new success test. Valid retained container/Window and admitted property
writes remain prerequisites for the presentation interpretation.

The followed start, end and timer paths leave N+`0x34` set once form
completion delivered it. The MyPlayer override writes its identity pair separately. The count and timer result are conditional on the same N, its
retained Window, actual callback visits and non-rollover elapsed inputs.
They do not transfer a completion, epoch or count to a replacement N,
establish live Show/Hide delivery, or advance arrival stages 2 through 6
without their other gates.

#### Keyed stage-4 acknowledgement

The stage-3 message `0x27 {1,type}` can take the CharaActor handler
`0x00662D30`'s subtype-1 arm at `0x006631A0`. The
[handler admission](../actor/chara-look-at-consumers.md#record-path)
still requires its virtual slot 154 to return zero. On the retained table
this is `0x00669650`, which reports actor+`0x2B70` bit 6.
Outer table selection uses byte `0x00663C2F` and the corresponding entry of
`0x00663AE8` to reach `0x00663171`. Subtype cell `0x00663C70` selects
`0x006631A0`.

That arm clears actor+`0x2B74` bit 3, calls actor virtual `+0x130` and,
if its result is nonnull, clears result+`0x58` bit 2. It then sends local
selector `0x5F`, size 1, through `0x00663ACF -> 0x007CE7B0`.
The [local envelope transport](ferry-scene-notice-producer.md#native-result-producers-and-local-transport)
uses actor+`0xDC` as its key, adds 3 to the selector and queues a copy.
`0x004DAA10` resolves the key and dispatches element slot `+0x20`.
If that resolves to A with retained CharaElement table `0x00FA7C50`, cell
`0x00FA7C70` selects `0x0058E0C0`. Its selector-`0x5F` arm sets
A+`0xE8` bit 0 at `0x0058E601`. The payload byte is not the completion
value. This arm sets the bit regardless of that byte.

The reply carries no arrival-generation comparison in the inspected setter.
Key identity, actor and element lifetimes, handler admission and actual queue
delivery remain conditions for this reply route. Zoning flag 1 bypasses the
wait at stage 4 and defers its stage-3 actions to stage 7, so no such reply
is required before stage 6 on that arm. The inspected stage-4 waiting arm
has no local timeout. Actual timing and intervening state writers remain
unobserved.

Reproduce by decoding `0x0058A090..0x0058A787`, `0x0058ADC0`,
`0x0058B2A0..0x0058B365`, `0x0058DF90`, the loading wrappers and
`0x0056A4A0/0x0056BA60/0x00569B80/0x0056A5F0/0x0056A850`.
Read stage table `0x0058A7A8`, loading cell `0x00FA5884`, the stated
CharaActor tables, `0x006631A0..0x006631CD`, `0x00663ACD..0x00663AE7`
and the local-envelope receiver through `0x0058E601`. Check decoded bytes
against file-backed PE sections. The body and table checks establish
conditional control flow, not actual timer visits, message delivery or a
rendered loading transition.

#### Fresh character admission to the keyed reply

STATIC. The [ordinary character construction route](../resource/attribute-resource-and-scene-binding.md#container-command-39-and-non-cut-activation)
joins the self packet's type-8 CharaElement to a type-`0x11` scene actor
request. Case 2 requests the element at `0x004DCC34` and retains the same
packet key through `0x004DCC41`. CharaElement construction calls
`0x005876D0` at `0x0058BA8C`. Its record contains type `0x11`.
For an absent actor key, the container can call `0x007C9110`. Factory
dispatch `0x007A02D0` selects type `0x11` at index 6. Registration
`0x007A05D3` supplies factory `0x0079FAE0`, which allocates `0x2BB0`
bytes and calls CharaActor constructor `0x0065F180` at `0x0079FB34`.
An existing-key command 13 skips this construction branch.

STATIC. This constructor clears EBX at `0x0065F1E7`, installs primary
table `0x00FC0D34` at `0x0065F1FD` and stores zero to the entire word
C+`0x2B70` at `0x0065F7F1`. Primary cell `0x00FC0F9C` selects getter
`0x00669650`, so that fresh stored value returns zero to the record
handler's `+0x268` call. This is an explicit initialization, independent
of allocation contents. The [movement-wait contract](https://github.com/XIVLegacy/xivl-client-structs/blob/6b435b3d5a8c802760e390dff3ba03ccca0cdc07/docs/action-movement-wait.md#native-boundary)
records the separate timer wrappers that use the same gate.

STATIC. An independent LLVM objdump 21.0.0 linear sweep of the pinned
PE found 44 direct literal dword stores to `[register+0x2B70]`. The zero
initialization and bit-6 setter store `0x00669640` can change bit 6.
The other 42 preserve it, including the low-nibble countdown stores at
`0x0066676D/0x00666779`. Primary cell `0x00FC0F98` selects setter
`0x00669630`. Teardown `0x007CEF20` calls the current `+0x264` slot
with 1 at `0x007CEF2D`, before its `0x007C9740` removal call at
`0x007CEF3A`. That removal clears container self C only when it still
matches the retiring pointer. Direct literal stores and recorded xrefs
do not exhaust computed setter calls, aliased or bulk writes, or a
replacement vptr. Current actor identity and lifetime remain conditions.

STATIC. After the record handler's getter returns zero, subtype 1 at
`0x006631A0` does not read the second payload dword containing arrival
type `0x0F`. Its primary `+0x130` cell is `0x00FC0E64 -> 0x007CD4E0`,
a getter for C+`0x18`. Null skips the pointed-to flag clear and still
reaches the reply. The inspected subtype arm has no timer test.
`0x007CE7B0` additionally requires the current provider's `0x0060B2A0`
result to be nonnull (`0x007CE7F5..0x007CE7FE`) before it queues the
keyed local envelope. Successful handler admission alone does not prove
that this envelope was queued or delivered.

INFERRED. A current type-`0x0F`, flag-0 local arrival can use this
acknowledgement without an additional actor timer when its scene record
resolves to the same constructed, nonretiring CharaActor, the primary
getter still returns zero under the stated writer domain, and the local
reply resolves to the same current CharaElement. Stage 3 clears its bit
before posting the request. Its stage-4 wait remains until a delivered
selector `0x5F` sets the bit. The reply has no arrival-generation test, so
a same-key reply from an overlapping or earlier opening is not evidence
of this opening's completion. The stage-5 `0x708` counter is stored only
after stage-4 admission. It supplies no stage-4 timeout. The earlier
stage-2 loading gate and later stage-9 counter remain separate.

Verify current gate state and keyed delivery separately from the arrival
type. Queue latency and live retail completion remain open.

Reproduce using the identified executable, Ghidra CLI 0.2.2 and LLVM
objdump 21.0.0 in Intel x86 syntax. Compare the cited windows and table
cells with section-mapped PE bytes. For the bounded writer check, select
instructions whose first operand is a dword at register plus `0x2B70`,
then inspect each store's mask or source. Keep constructor initialization,
current virtual dispatch, scene-key resolution and main-key resolution
as separate checks. The [record route](../actor/chara-look-at-consumers.md#record-path)
and [local envelope transport](ferry-scene-notice-producer.md#native-result-producers-and-local-transport)
supply the intervening queues.

#### Same-zone continuation through stage 12

STATIC. The 16 dwords at `0x0058A7A8` select stages 8 through 12 as
`0x0058A419`, `0x0058A484`, `0x0058A4D3`, `0x0058A517` and
`0x0058A5CD`. The following observations retain the local/current-object
and dispatcher gates above. Type `0x0F` with stored zoning flag 0 reaches
these entries. Stage 6 skips its pending-region consumer on that arm,
and stage 7 advances without repeating the stage-3 move. Each admitted
stage below advances once and returns. A wait returns without advancing.

| Stage | Local continuation |
| ---: | --- |
| 8 | At `0x0058A421..0x0058A432`, only stored zoning flag 1 waits again for A+`0xE8` bit 0 and reloads `0x01338D30` with `0x708` on admission. Both flag arms then resolve L. If L+`0xBC` is nonzero, `0x0058A451` calls `0x0059CA00`, which posts local record `0x14` with size 0. `0x0058A45A` always calls `0x0059CEB0(1)`, then advances to 9. |
| 9 | `0x0058A48C..0x0058A49B` resolves current L and tests L+`0xB9`. Zero advances to 10. Nonzero decrements the dword at `0x01338D30` by one at `0x0058A4A1` and waits unless the result is exactly zero. |
| 10 | `0x0058A4DB..0x0058A4EC` calls `0x004D7470(P)` and predicate `0x00575400`. Zero waits. Nonzero advances to 11. The predicate is detailed below. |
| 11 | `0x0058A51F..0x0058A526` waits for bit `0x04` of byte A+`0x26D`. Once set, it takes the conditional heading and helper calls below, then advances to 12. |

Stages 8 and 9 read through the L returned by `0x004D7390` directly.
They require a live layout pointer as well as the dispatcher's
nonnull drawing context.

The [map-loading writer and reply chain](../event/airship-scene-sequence.md#map-loading-state-and-writers)
owns `0x0059CEB0`, the conditional MapLayoutActor zero reply, and the
keyed receiver `0x0059E660`. The setter stores its argument byte at
L+`0xB9` at `0x0059CEB4` and posts the same byte as record `0x2C`.
Stage 8 therefore raises this wait even for zoning flag 0. That arm uses
the `0x708` written in stage 5 at `0x0058A316`. The visit counter is a
shared dword. The whole-image LLVM
listing has direct absolute references at those two reloads and the
stage-9 decrement. This search does not exclude aliased stores. With no
intervening writer, `0x708` admitted stage-9 visits with the byte still
nonzero exhaust it. A clear byte advances immediately without decrement.
No seconds, frame rate, initial byte value or renderer completion is
established by that count.

STATIC. `0x004D7470` returns P+`0x510`. Call that route state H and
its owner aggregate Y=`[H+4]`, whose setup and current MyPlayer publication
are traced in [profile work accessors](../event/player-profile-work-accessors.md#owner-join).
Predicate `0x00575400..0x005754D8` admits only all of the following:

- The script lookup through `[H]`, `0x00CC9500`, key `0xC0000024` and
  `0x00CC7A50` returns a nonnull control, with its byte `+0x5C` nonzero
  (`0x00575427..0x00575470`). This is the
  [local DesktopWidget key](../actor/actor-instantiation-and-self-player.md#local-desktopwidget).
- The dword at `[[Y+0x0C]+0x128]` equals the current sentinel dword
  `[0x0130C778]` (`0x00575472..0x00575484`). The native does not test
  Y or Y+`0x0C` for null on this branch. The separate
  [MyPlayer fade override](#nowloading-end-opacity-and-same-owner-rearm)
  can reset this field at `0x006E3326`. Its current value remains an input.
- Byte Y+`0xD4` is zero (`0x00575486..0x0057548D`). This is byte `+0xBC`
  of the [current-area list](../actor/current-area-master-list.md#the-list)
  constructed at Y+`0x18`. Its constructor clears the byte.
  The [0x0007 trim](../actor/current-area-master-list.md#trim-on-0x0007)
  can set it for one retained area, and the next admitted area insertion
  clears it before evicting the old first entry. A bound Desktop alone
  therefore does not establish stage-10 admission.

STATIC. Stage 11 reads the retained element bit. Its
[event-0x55 producer](../resource/minimap-marker-entries.md#actor-entries)
posts a four-byte value 1 from `0x0065FDA0` at `0x0065FF37`, under its
controller-change flag and decrement gates. Admitted element event `0x55`
reaches table cell `0x0058E6DC -> 0x0058E3EC`, invokes the inline NamePlate
callback and sets bit `0x04` at `0x0058E407`. An appearance post clears that
bit at `0x00585DF5`. The stage-11 code neither sets the bit nor checks a
reply generation. The producer's current request, later clears and keyed
delivery remain prerequisites. Model residency and the stage-4 completion
bit have separate checks.

At `0x0058A536`, helper `0x00585E50` returns 1 only when
`u8(A+0xE9) & 0x3F` lies in `0x15..0x21` or equals `0x23`.
The dispatcher sets EDX to 1 at `0x0058A18B`. Neither the stage-11
prefix nor this helper changes EDX. `0x0058A53B` subtracts EDX from
EAX, and `0x0058A53D` jumps to `0x0058A58C` when the result is nonzero.
A helper result of 0 therefore skips the heading write. Result 1 falls
through to `0x0058A53F`, and `0x0058A54A` reads the accumulated
heading through `0x004DD8B0(A,1)`, including the parent when A+`0x98`
is nonnull. It adds the binary64 constant
`3.1415927410125732` at `0x00F62F48`, rounds that sum to binary32,
and passes it to normalizer `0x005850D0`. That helper uses zero at
`0x01086650` and the binary64 period `6.2831854820251465` at
`0x00F62FE0`. It uses the signed half-period adjustment before truncating
the quotient. At `0x0058A582`, the vector supplied to `0x0058F1B0`
is `(0, normalizedHeading, 0, 0)` with argument 1. That setter updates
A+`0xAC`, normalizes it again and posts local heading record `0x24` of
size `0x10`.
Nonfinite inputs, out-of-range integer conversion and exact cross-platform
floating-point fidelity are outside this interpretation.

The dispatcher also retained D=`0x004D7340(P)` and helper C=`[P+0x4C4]`
at entry. It sampled D+`0x248` through `0x0055DF90` at `0x0058A0CC`.
The result-1 heading branch clears the copied helper byte. With nonnull C,
`0x0058A597` calls `0x00563BD0` with that byte. A zero byte returns,
while nonzero calls `0x005636B0`, the
[default position routine](../actor/camera-input-chain.md) of the camera.
Call `0x0058A5A3` supplies the original sampled byte to `0x0055DFD0`,
which is `RET 4` in this executable. Neither call adds a wait in the
inspected stage-11 arm. Stage 12 then uses the already traced
[form-completion and loading-end gates](#nowloading-end-opacity-and-same-owner-rearm).

INFERRED. A type-`0x0F`, flag-0 arrival can advance from the stage-4
acknowledgement to the stage-8 loading request on the current region.
Stage 9 advances when the current L+`0xB9` reaches zero or the visit
counter is exhausted. Stage 10 and stage 11 require their own predicates.
The current owner must survive across visits. The actual retained values
and callback order in Play remain UNKNOWN.

Reproduce with Ghidra CLI 0.2.2 and LLVM objdump 21.0.0 on the identified
PE. Read table `0x0058A7A8`, decode `0x0058A17A..0x0058A196` and
`0x0058A3AD..0x0058A5CC`, and follow `0x0059CA00`, `0x0059CEB0`,
`0x004D7470`, `0x00575400`, `0x00585E50`, `0x004DD8B0`,
`0x005850D0`, `0x0058F1B0`, `0x00563BD0` and `0x0055DFD0`.
Check the stated instructions, table cells and constants against their
section-mapped file bytes. Recheck the linked area-list and event-0x55
writers rather than substituting an initialized or rendered-state default.
No original client execution or dynamic timing is established.

### Arrival consumes the staged region

At stage 6, the local/type/zoning gates above remain required.
`0x0059C960..0x0059C966` only returns byte L+`0xBA`. It does not test
scene loading or resource readiness. The
[arrival stage contract](../actor/animation-bank-routing.md#receive-case-immediate-arm-and-arrival-stages)
owns the other waits and stage admission.

The consumer `0x0059E6D0..0x0059E6FC` first reads L+`0xB0`. If nonzero,
`0x0059E6DA` copies it to L+`0x9C`, without testing `+0xBB`.
It then calls `0x0059E3C0` at `0x0059E6F7` with region L+`0xAC`,
weather L+`0x9C`, literal mode 1 and zone L+`0x98`. Thus staged nonzero
weather takes precedence for this region request. With zero `+0xB0`, the
request carries the previous `+0x9C`, including a value retained across a
reset below.

For a nonzero supplied region, `0x0059E3C0` does the following in order:

1. At `0x0059E3D6..0x0059E3F1`, it supplies the counter with 64-bit whole
   part 1 and fractional part 0 to duration publisher `0x0059E1F0`.
   It does not use pending duration L+`0xB4` for this region request.
2. L+`0xBD` selects scene operation 5 and is cleared. Otherwise supplied
   mode 0 selects 6, mode 1 selects 7 and other modes select 9 at
   `0x0059E409..0x0059E424`.
3. It writes supplied zone to L+`0x98` at `0x0059E42E`, region to
   L+`0x94` at `0x0059E443` and weather to L+`0x9C` at `0x0059E449`.
   These stores precede zone selector `0x0A` at `0x0059E44F` and the
   selected region operation at `0x0059E474`. The latter's dword combines
   low 16 bits of region with weather shifted left 16 bits.

A zero supplied region skips those publications and three stores. Both
branches set L+`0xB9` and publish selector `0x2C` with byte 1, then clear
`+0xAC`, `+0xBA`, `+0xB0`, `+0xBB`, `+0xA0`, `+0xA4` and `+0xBC`
at `0x0059E496..0x0059E4BA`. The earlier `0x0059E6DA` promotion can still
have changed `+0x9C` when the supplied region is zero. No equality test in
this helper suppresses a repeated nonzero region or weather.

### Packet weather and the direct Lua setter

The [weather packet contract](weather-transition-runtime.md#packet-fields-and-publication)
owns the unsigned word ID and unsigned byte duration. At
`0x0059CF96..0x0059CFB8`, only a nonzero ID replaces L+`0xB0` and
L+`0xB4`. A zero ID leaves both previous values intact. Both arms set
L+`0xBB` to 1, so a zero packet can leave an earlier staged value pending.

Ordinary update `0x0059EBA0`, table cell `0x00FAADA0` at slot 6, reaches
weather publication only when L+`0xBB` and L+`0x94` are both nonzero at
`0x0059EC6B..0x0059EC7B`. It supplies L+`0xB0` and a counter formed from
L+`0xB4`, with zero fractional part, to `0x0059E4D0` at `0x0059EC9F`.
This update does not consume pending region `+0xAC`.

For a nonzero supplied weather, `0x0059E4D0..0x0059E520` first publishes
duration, stores the ID to L+`0x9C` at `0x0059E4F4`, then publishes scene
selector `0x0C` at `0x0059E4FE`. A zero supplied ID preserves `+0x9C` and
publishes neither duration nor ID. Both arms clear `+0xA0`, `+0xA4`,
`+0xB0` and `+0xBB` at `0x0059E504..0x0059E516`. There is no same-ID
test in this helper.

The [Lua weather-ID bridge](weather-transition-runtime.md#lua-weather-id-setter)
independently reaches that helper. `0x0075C910` obtains current L through
`0x004D7390`, sign-extends the low word ID and low byte duration, then
tails to `0x0059E700`. Its call at `0x0059E71D` has neither the ordinary
update's pending-byte guard nor its nonzero-region guard. A nonzero supplied
ID therefore replaces `+0x9C` directly. Zero preserves it. Either arm clears
any pending packet weather through the common helper tail. This path uses the
same retained field, not a separate persistent override field.

### Reset and current-element lifetime

Constructor `0x0059EE50` clears L+`0x94`, `+0x98` and `+0x9C` at
`0x0059EECB/0x0059EED1/0x0059EED7`. It also clears pending `+0xAC`,
`+0xB0`, `+0xB4` and bytes `+0xB8..+0xBD`.
The two inspected reset bodies have narrower effects:

| Body | Relevant clearing | Retained fields |
| --- | --- | --- |
| `0x0059C8F0..0x0059C943` | `+0x94`, `+0xAC`, `+0xBA`, `+0xB0`, `+0xBB`, `+0xA0`, `+0xA4`, `+0xA8`, `+0xB4`, `+0xBC`, `+0xB9` | `+0x98`, `+0x9C` |
| `0x0059D0D0..0x0059D122` | `+0x94`, `+0xAC`, `+0xBA`, `+0xB0`, `+0xBB`, `+0xA0`, `+0xA4`, `+0xBC` | `+0x98`, `+0x9C`, `+0xB4` |

Zone is therefore not coupled to a nonzero committed region. SetMap writes
it before the region equality test, including zero-region and same-region
packets. These resets preserve it and the last committed weather while the
element remains alive. They do not establish a readable object after
destruction.

The [current owner and factory](../event/airship-scene-sequence.md#map-loading-state-and-writers)
establish container C+`0x4E0` as L. The reached factory stores selector-9's
callback result at factory+`0x34` at `0x005376FF`. The container field and
global `0x0133D10C` are separate storage locations for an element pointer.
The constructor stores itself there at `0x0059F0B4`. The destructor
unconditionally stores zero there at `0x0059EAC1`.
The global's two inspected readers at `0x0059CAF6` and `0x0059F322`
retain it in listener objects. The indicator and Lua adapter instead use the
container getter. Current pointer retention and invocation on a live element
remain conditions, not observations of a particular instance.

### Publication and scheduling boundary

These instructions establish field and publication order inside each call.
They do not establish packet dispatch versus arrival, map update or indicator
timer scheduling. In particular, the indicator can read the last committed
weather in preference to a newer staged one. Its zone field can already have
changed before a staged region is consumed. Actual reads between those calls,
scene completion, ancestor visibility and rendering remain unobserved.

Reproduce against the identified PE by checking the cited instruction windows,
the `0x0059DF20..0x0059DF7E` reader, table cells `0x00FAADA0/0x00FAADAC`,
and `0x0059E6D0`, `0x0059E3C0`, `0x0059E4D0`, `0x0059E700`, the two
resets, constructor and destructor. For the Lua join, check registration
`0x00733787/0x00733839`, thunk `0x0071E410`, MyPlayer cell `0x00FD79A0`,
`0x006E6070` and `0x0075C910`. Ghidra and LLVM instruction reads were
compared to the original file-backed PE mapping. These are bounded readers
and writer bodies, not an exhaustive alias, bulk-copy or runtime writer search.

## INFERRED: effect on later SetMap records

After a self `0x00E2` sets the byte, the next SetMap stages even the same
region unless a clear runs first. An arrival that reaches stage 15 leaves the
byte clear. A self `0x00CE` of type 11 to 14 or above 24 starts no arrival
stage. Type 0 starts none when the flag is not 1. For the local element, which
`0x004D86B0` returns, a flag of 1 rewrites type 0 to 1, and that takes the
arrival arm. The
[receive case and arrival stages](../actor/animation-bank-routing.md#receive-case-immediate-arm-and-arrival-stages)
record this rewrite. A self type `0x16` leaves its case early. A record that
starts no arrival stage leads to none of the arrival clears, so the byte stays
set unless another writer or an earlier arrival clears it. The unproved links
are the writer search limits and which reset routes run at a map change. A
staged region that no arrival consumes is covered under
[Unconsumed stage](../resource/layout-residency-and-seam-join.md#unconsumed-stage).

## STATIC: arrival records on the wire

Both emitters build a Map serverbound `0x0007` record of size `0x18`
(`xivl-client-structs:manifests/symbols.json#BCS-Y-0330`). The value below is
the application u32 at `+0x04`.

| Emitter | Gate and value | Direct call sites |
| --- | --- | --- |
| `0x00586F40` | Only while byte `0x01338D28` is zero. The caller supplies the value | `0x0058A160` arrival tick report. `0x0058CDB3` self `0x00E2`, `0x4FE`. `0x0058CF1C` self `0x00CF`, `0x4FD`. `0x0059CF36` and `0x0059CF58` SetMap, as above. `0x0059CF8E` and `0x0059CFA3` the `0x000D` arm |
| `0x00586FB0` | No test of that byte. The value is `0xFFFFFFFF` | `0x0058A778` stage 15, local element. `0x0058CE2A` self `0x00CE` of type `0x16` |

The tick report at `0x0058A110..0x0058A174` runs for the local element when
the stage, bits 1 to 5 of `+0xE8`, differs from dword `0x01270B8C`. Its value
is the stage, OR `0x100` when the type is 1, OR `0x200` when the flag is 1.

Stage 15 stores 1 in byte `0x01338D28` at `0x0058A730`. `ghidra x-ref` also
lists writes at `0x00565ABD`, which stores zero when its argument is 10, and at
`0x0058A806` in `0x0058A7F0`, which stores 1.

`xivl-captures:studies/seam-self-position-block/README.md` records which of
these records follow self position blocks. It holds no `0x4xx` value, although
the SetMap arm calls the gated emitter with one. The gate byte at those calls
was not observed, so the reason is UNKNOWN.

## Seam join

INFERRED. DeleteAllActors does not remove the self element.
[Elements deleted before the trim](../actor/current-area-master-list.md#elements-deleted-before-the-trim)
records that the `0x0007` loops keep a key that the guard accepts, which is
STATIC. That one accepted key is the self player key is INFERRED there.

Two joins are needed before the static routes describe a seamless crossing,
and neither is proved.

1. At the repeated self `0x00CA`, slot 2 of the implementation that the self
   element's holder contains returns true. The
   [rebuild gate](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/client-architecture.md#the-per-actor-rebuild-transaction-s2c-0x00ca-opens-only-0x00cc-closes-it)
   depends on it. A retained LuaActorImpl is one sufficient way. A NullActorImpl
   whose byte `+0x50` is set also returns true, and the
   [appearance admission trace](../resource/attribute-resource-and-scene-binding.md#appearance-admission-before-binding)
   records its setter. The
   [holder trace](../input/chara-selection-producers.md#selected-actor-implementation-handle-and-slot23)
   names routes that can replace the implementation. The timing of these routes
   at a map change is not traced.
2. When the seam SetMap arrives, L `+0x94` holds the incoming region and byte
   `+0xBC` is clear.

INFERRED. With the second join, a seam SetMap for the loaded region takes the
early return and stages no layout. With the first join, the closed gate drops
a self `0x00CE` that sits between that `0x00CA` and its `0x00CC` and whose
application `+0x04` is not `0xFFFFFFFF`, so it neither moves the actor nor
starts an arrival.

Neither a static read nor the capture study shows these values in client
memory. INFERRED. The
[camera carries on](../resource/layout-residency-and-seam-join.md#camera-and-streaming)
across a seam. Without an arrival,
[layout streaming continues](../resource/layout-residency-and-seam-join.md#camera-and-streaming) from the focus position
while scene bytes `+0x1F9` and `+0x1FB` are clear.
