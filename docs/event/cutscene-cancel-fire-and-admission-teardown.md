# Cutscene cancel callbacks and event admission teardown

This page records two teardown routes of the script layer. The first is the
native route that raises `_onPreCutSceneCancel` and `_onPostCutSceneCancel`.
The second is the routine that drops the pending, active and NonBlock
execution records keyed to one actor when that actor's implementation is
removed.

Facts owned elsewhere are linked and not repeated:

- The nine stages that run between the two callbacks are in
  [CutScene reload](../actor/zone-arrival-and-loading-release.md#cutscene-reload).
- The CutScene slot 5 routine and its generic raisers are in
  [generic CutScene removal](airship-scene-sequence.md#generic-cutscene-removal)
  and in `xivl-client-structs:docs/cutscene-native-contract.md`, section
  `Slot 5 teardown routine`.
- The four input groups behind `0x0075B300` and `0x0075B330` are in
  [RaptureUserControl groups](../net/s2c-0193-native-state.md#raptureusercontrol-groups).
- The record bytes, the cancel boolean and the warp gate are in
  [event cancel routes](event-cancel-routes.md).
- The content of the end request that `0x0075E230` builds is in
  [command admission records](../script/command-admission-records.md#end-request).
- The Block arbiter and the three manager actions are in
  [manager admission and replacement](event-base-callback-arguments.md#manager-admission-and-replacement).
- The callers of `LuaActorImpl` slot 5 are in
  [single area removal](../actor/current-area-master-list.md#single-area-removal).

## Input and method

Retail `ffxivgame.exe` 1.23b, `15996808` bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs. Instruction observations come from
`llvm-objdump -d` over the named ranges. Strings, vtable cells, jump table
cells and data bytes come from direct PE reads in python3, using the section
table for the VA to file offset map. Reference sets come from a python3 scan
of the file: every `E8` or `E9` rel32 in `.text` that resolves to the target,
and every absolute dword equal to the target. For `0x00762C80` the same
question was also put to `zword` `xrefs` and to `ghidra x-ref to`. A scan of
that kind does not find a call made through a register or a vtable slot, so
each caller set is a lower bound. Class names come from
`config/ffxivgame.vtable_slots.jsonl` and from the type descriptor strings in
the image. No client ran.

A is a CharaElement, on the referenced arming route the one that `0x004D9970`
returns for the self key (`0x0075B1C5..0x0075B1CF`). L is the holder at
A+`0x80` and D the actor implementation it points to. P is the MyPlayer. G is
the `PlayerManager` at P+`0xF8`. R is an execution record. N is the condition
descriptor at R+`0x04`.

## Verdict

| Claim | Tier |
| --- | --- |
| `_onPreCutSceneCancel` (`0x01057538`) is pushed only at `0x008A4698` in `0x008A45D0`. `_onPostCutSceneCancel` (`0x01057550`) is pushed only at `0x008A47FE` in `0x008A4720` | STATIC |
| Each routine has one direct caller, the `LuaActorImpl` slot 38 wrapper `0x00759AD0` and slot 39 wrapper `0x00759B40`. The `NullActorImpl` cells of the same slots hold a bare `ret` | STATIC |
| Both callbacks are raised on the control that `0x00CC7A50` resolves for the fixed key `0xC0000024`, with an empty operand list. The lookup result is not tested for null | STATIC |
| That control is the DesktopWidget | INFERRED |
| The pre routine fires and then calls `0x0075B300`. The post routine calls `0x0075B330` and then fires | STATIC |
| Slot 38 is called only from `0x00589190`, stage 0 of the CutScene reload run. Slot 39 is called only from `0x005891B0`, stage 8, and from the run teardown `0x0058AAE0`. Bit `0x40` of byte A+`0xED` pairs them | STATIC for the direct reference set |
| Among the routines with a found reference, only `0x0058BC30` stores 1 at A+`0xEC`. Its referenced caller chain starts at CutScene control slot 5 `0x006FCAA0` | STATIC for the direct reference set |
| The only direct reference to each firing routine is its slot wrapper. Neither warp gate (`0x008A4410`, `0x008A44D0`) calls them | STATIC for the direct reference set |
| No s2c opcode handler and no skip input routine reaches the two routines | INFERRED from the referenced caller chain |
| The event that makes CutScene slot 5 run during retail play | UNPROVED |
| `0x008955C0` is reached only through `0x006E11B0`. Its two direct callers are `LuaActorImpl` slot 5 `0x00763480` and the static routine `0x00762C80` | STATIC |
| `0x00762C80` has no direct caller and no stored address in the image | STATIC for the reference scan |
| `0x008955C0` calls no record builder itself. A pending record that matches the actor key is deleted through its slot 0, with no record slot 1 call and no builder call in this routine | STATIC |
| A matching active Block record goes through `0x00894630`. That sends a c2s `0x012D` end request only when record `+0x20` is zero and record slot 4 returns nonzero | STATIC |
| A matching NonBlock record gets record slot 1 with the reason address `0x012D7C38` and the `0x00CD09A0` call on its thread handle. It is not unlinked in this routine and no record builder is called for it here | STATIC |
| `0x008930E0` replaces N with a new `OwnerAbsence` object that copies the kind byte, the priority byte and the slot 7 byte of N, and sets R+`0x1E` | STATIC |
| R+`0x1E` means that R owns N. The only reader is the base destructor `0x00895380`, which deletes N when the byte is set | STATIC for the read set in `0x00891F00..0x0089A000`, INFERRED for the meaning |
| At `0x00895CF3` the first argument of `0x0075E510` is the key of the second argument of `0x00895A30`, and the second argument is the third argument of `0x00895A30` passed through | STATIC |
| The dword that third argument points at is stored as R+`0x08` of the new record (`0x0089589A..0x0089589C`) | STATIC |

## Cutscene cancel callbacks

### Firing routines

STATIC. The string at `0x01057538` is `_onPreCutSceneCancel` and the string at
`0x01057550` is `_onPostCutSceneCancel`. Each address occurs once in the
image, as the operand of a `push` at `0x008A4698` and `0x008A47FE`.

Both routines are `ret 4` members whose one stack argument T is the context
handle that `0x00CC7510`, `0x00CC7A50` and `0x00CC7A90` take as `ECX`.

| Step | `0x008A45D0` (pre) | `0x008A4720` (post) |
| --- | --- | --- |
| Input groups | after the fire, `0x0075B300` at `0x008A46EC` | before the lookup, `0x0075B330` at `0x008A4762` |
| Key | `0x00CC9320` wraps `0xC0000024` (`0x008A45FC..0x008A4605`) | the same (`0x008A4767..0x008A4770`) |
| Lookup | `0x00CC7A50` on T (`0x008A461D`), result kept in `EBP` | the same (`0x008A4781`) |
| Operands | a vector whose three dwords are zero is copied through `0x00584E10` (`0x008A4643..0x008A4663`) | the same (`0x008A47A7..0x008A47C7`) |
| Fire | `0x00CC7A90` on T with the control, the name string and the operand list (`0x008A46BA..0x008A46C7`) | the same (`0x008A4820..0x008A482D`) |

The receiver of the group helpers is the dword at `+0x08` of the object Y
that `0x00CC7510` leads to (`0x008A46DD..0x008A46E9`,
`0x008A4753..0x008A475F`). The
[warp gates](../net/s2c-0193-native-state.md#charaelement-implementation-and-current-control-owner)
pass the same holder, which the linked section names G. It is not the G of
this page. `0x0075B300` calls slots `+0x04`, `+0x10`, `+0x1C` and `+0x28` of
the object that `0x004D7580` returns, which the linked groups section identifies
as the RaptureUserControl, one setup per group. `0x0075B330` calls slots
`+0x08`, `+0x14`, `+0x20` and `+0x2C` (`0x0075B300..0x0075B35D`). Those are
the slots that teardown-all `0x0075B360` calls as the paired decrement of
each group (`0x0075B379`, `0x0075B38F`, `0x0075B3A5`, `0x0075B3BB`), here
with no count test.

`0x00CC7A50` returns 0 when its inner lookup returns null
(`0x00CC7A73..0x00CC7A79`). Neither routine tests `EBP` before the fire, and
neither casts the control. The group call is unconditional in both.

`0x00CC7A90` is the request form of the other callbacks on
[state callback fire contracts](../script/state-callback-fire-contracts.md).

INFERRED. The pre warp gate `0x008A4410` resolves the same key and casts the
result from `LuaControl` to `DesktopWidget` (type descriptors `0x01270B4C` and
`0x012C2108`, `0x008A4455..0x008A4499`), and the script registry of
`xivl-client-scripts` lists both callbacks as methods of `DesktopWidget`.
On that basis the control is the DesktopWidget. What the two script bodies do
is in
`xivl-client-scripts:docs/desktop-widget-cutscene-mode-contract.md` and on
[desktop widget](../script/desktop-widget.md).

### Slots 38 and 39

STATIC. `0x008A45D0` has one reference, the call at `0x00759B0D`.
`0x008A4720` has one reference, the call at `0x00759B7D`.

| Slot | `LuaActorImpl` `0x00FDFB2C` | `NullActorImpl` `0x00FE02AC` | Thunk on L |
| ---: | --- | --- | --- |
| 38 (`+0x98`) | cell `0x00FDFBC4`, `0x00759AD0` | cell `0x00FE0344`, `0x0075AE00`, a bare `ret` | `0x00574E90` |
| 39 (`+0x9C`) | cell `0x00FDFBC8`, `0x00759B40` | cell `0x00FE0348`, `0x0075AE10`, a bare `ret` | `0x00574EA0` |

Each wrapper takes no stack argument. It builds an empty stack receiver
(`0x008A3BA0` and `0x008A3BC0` return their `ECX`) and passes the address of
D+`0x04`, the context word (`0x00759B05..0x00759B0D`,
`0x00759B75..0x00759B7D`). The actor control at D+`0x08` is not passed, so the
callback target does not depend on which actor owns D.

The thunks load D from L and jump through the slot with no null test of D
(`0x00574E90..0x00574E9A`, `0x00574EA0..0x00574EAA`). `0x00574E90` has one
caller, `0x005891A2`. `0x00574EA0` has two, `0x005891C2` and `0x0058AB45`.

### The latch at A+0xED bit 0x40

STATIC.

| Routine | Condition | Effect |
| --- | --- | --- |
| `0x00589190` | bit clear (`0x00589193..0x0058919A`) | slot 38 on L, then sets the bit (`0x005891A7`) |
| `0x005891B0` | bit set (`0x005891B3..0x005891BA`) | slot 39 on L, then clears the bit (`0x005891C7`) |
| `0x0058AAE0` | A equals the result of `0x004D86B0` on the dword at A+`0x7C`, and the bit is set (`0x0058AAE3..0x0058AB3D`) | slot 39 on L, then clears the bit (`0x0058AB4A`) |

The bit is toggled whichever implementation D is. With a `NullActorImpl` the
slot is a bare `ret`, so the bit changes with no script call and no group
call.

`0x00589190` is called only at `0x0058A941`, the stage 0 entry of the run.
`0x005891B0` is called only at `0x0058AAA4`, the stage 8 exit, which then
clears bits 1 to 5 of A+`0xED` and byte A+`0xEC` (`0x0058AAA9..0x0058AAB0`).

### What runs between the two fires

The stage table of the linked CutScene reload section is the answer. This page
adds only the two fire points and the teardown.

- Stage 0 fires pre before it raises the Now Loading count
  (`0x0058A93F..0x0058A955`).
- Stages 1 to 7 hold the loading screen, post the cut stop request, wait on
  the layout loading byte and request the fade in.
- Stage 7 stores `0x14` at byte A+`0xEE` (`0x0058AA81`). Stage 8 counts that
  byte down to 0 and only then fires post (`0x0058AA8D..0x0058AAA4`).

INFERRED. Local input stays suspended through the four groups for the whole
run, because the pre routine raises them and only the post routine lowers
them.

`0x0058AAE0` is the early exit. When A equals the `0x004D86B0` result and
A+`0xEC` is 1 it repeats two stage 7 calls: `0x004D70B0(1)` when `0x004D7110`
returns nonzero, and `0x005606B0` with the frame count `0x1E`
(`0x0058AAEF..0x0058AB31`). It then fires post under the latch. It has four
direct callers.

| Call | Routine | Note |
| --- | --- | --- |
| `0x0058BC33` | `0x0058BC30` | The arming routine. It then keeps only bits `0x40` and `0x80` of A+`0xED` and stores 1 at A+`0xEC` (`0x0058BC38..0x0058BC3F`) |
| `0x0058E905` | element destructor `0x0058E860` | After `0x0058A7F0` and `0x0058E720` |
| `0x0058AED3` | `0x0058AED0` | Stores its byte argument at A+`0xEC`. No reference to this routine was found |
| `0x0058B483` | `0x0058B480` | The same body. No reference to this routine was found |

INFERRED from the table. A run that is armed again before stage 8 fires post
from the teardown and then pre again from the new stage 0.

### Trigger

STATIC for the direct reference set. `0x0058BC30` has two references.

| Reference | From | Condition |
| --- | --- | --- |
| call `0x0075B1CF` | `0x0075B1B0`, called only at `0x006FCB0F` in CutScene slot 5 `0x006FCAA0` | The key passed equals the `0x004D7490` result (`0x0075B1BC..0x0075B1C3`), which the linked reload section calls the self key. The element comes from `0x004D9970` with that key |
| jump `0x005628DA` | `0x00562890` | Taken when A+`0x80` is null or `0x004D7430` returns 0, and the `0x004D86B0` element cast from `RaptureElement` to `CharaElement` is nonnull (type descriptors `0x01269C58`, `0x01269CC0`, `0x005628B4..0x005628DA`). The receiver is the cast result. The other arm jumps through `0x00574E80` to slot 37 of D. No reference to `0x00562890` was found |

`0x006FCAA0` reaches `0x0075B1B0` only when byte `+0xC0` of the CutScene
control is nonzero or its dword `+0x64` is nonnull
(`0x006FCAD1..0x006FCAE3`). It is stored only in cell `0x00FD5990`, slot 5 of
the CutScene vtable.

INFERRED. The pair is not a reply to one s2c opcode and is not the handler of
a skip key. It is raised when a CutScene control that still holds an
unfinished play is removed, and the linked removal section records which
generic instance removal routes reach slot 5. "Cancel" in the two names is the
removal of that control, not a request from the player.

Neither warp gate takes part. `0x008A4410` and `0x008A44D0` are called from
the slot 41 and 42 wrappers, as the linked warp gate section records, and
fire `_onPreWarp` and `_onPostWarp` on the same control through their own
firers. Neither gate calls `0x008A45D0` or `0x008A4720`. They use the same
key `0xC0000024` and the group helpers `0x0075B300` and `0x0075B330`.

## Admission teardown for one actor

### Callers

STATIC. `0x008955C0` has one reference, the call at `0x006E11BC`.
`0x006E11B0` is a `ret 4` member of P. It loads G from P+`0xF8` and calls
`0x008955C0` on G with P and its own stack argument, an actor control C
(`0x006E11B0..0x006E11C1`). It has two references.

| Call | Routine | P | C |
| --- | --- | --- | --- |
| `0x0076349B` | `0x00763480`, `LuaActorImpl` slot 5 (cell `0x00FDFB40`) | dword `+0x0C` of the object Y that `0x00CC7510` leads to from D+`0x04` (`0x00763488..0x00763497`) | D+`0x08`, the control of the actor being removed (`0x00763484`) |
| `0x00762C96` | `0x00762C80` | the same Y+`0x0C` path, from the first stack argument (`0x00762C80..0x00762C93`) | the second stack argument (`0x00762C8B`) |

`0x00763480` then calls slot 29 of C through `0x006DBE10` (`0x007634A0..0x007634A4`).
The linked single area removal section records that slot 5 runs from the
element destructor, which the `0x00CB` and `0x0007` arms reach, and from the
`0x00CD` case. So the teardown runs before the control of a removed actor is
released.

`0x00762C80` is a `ret 8` routine that does not read `ECX`. The rel32 and
dword scan, `zword` `xrefs` and `ghidra x-ref to` all return no reference to
it. It is either unreachable or reached through a computed address that this
method cannot see.

### What the routine does

STATIC. `0x008955C0` takes the key K of C through `0x00CC73B0` on G+`0x04`
(`0x008955EE..0x00895606`).

| Record | Match | Effect |
| --- | --- | --- |
| Pending, G+`0x0C` | R+`0x08`, read through `0x00892570`, equals K (`0x0089560F..0x00895638`) | Deleted through its slot 0 with 1. G+`0x0C`, G+`0x1C` and G+`0x1D` are cleared (`0x0089565F..0x00895675`). No record slot 1 call and no builder call in this routine |
| Active, G+`0x08` | `0x00895400` returns nonzero (`0x00895679..0x0089568C`) | `0x008930E0` on R, then `0x00894630` on G with P (`0x0089568E..0x0089569C`) |
| Each NonBlock record in the list at G+`0x10` | `0x00895400` with the record receiver at node `+0x08` (`0x008956CD..0x008956DE`) | `0x008930E0`. Unless R+`0x1D` is 1, it is set and record slot 1 runs with G+`0x04`, P and the reason address `0x012D7C38` (`0x008956FB..0x0089571A`). `0x006DE2D0` then builds a thread handle from P, G+`0x04` and R+`0x20`, and `0x00CD09A0` is called on it (`0x00895726..0x00895745`) |

The loop moves to the next node without unlinking the record
(`0x00895758..0x00895764`). `0x00895400` returns 1 when K equals R+`0x08`
and otherwise searches the dword range from R+`0x10` to R+`0x14` for K
(`0x00895408..0x00895460`). The pending test does not use it. The reason
address `0x012D7C38` is on the cancel routes page linked at the top.

The active arm is the only one that reaches a record builder in the routines
read here.

| Active record | `0x00894630` | Frame |
| --- | --- | --- |
| `+0x20` nonzero (`0x0089465C..0x00894661`) | `0x008935B0` with P and the name at N+`0x04` | None here. The delegated function thread is cancelled, and the [thread cancel listener](event-cancel-routes.md#thread-cancel-listener) owns the later c2s `0x012E` |
| `+0x20` zero, record slot 4 nonzero (`0x0089467B..0x00894684`) | `0x0075E230` at `0x008946F2`, then `0x00893520` | c2s `0x012D` end request, type 100 or 101 |
| `+0x20` zero, record slot 4 zero | record slot 1 with the false reason, then `0x00CD09A0` or `0x00893B00` (`0x00894738..0x0089478D`) | None |

Record slot 4 is `0x00892680` for `ExecutionClientSideBlockEvent` (vtable
`0x01057080`), which tests the dword at R+`0x28`, and `0x008926F0` for
`ExecutionServerSideBlockEvent` (vtable `0x01057030`), which returns the byte
at R+`0x28`.

Because `0x008930E0` runs first, the kind byte and the name that the end
request carries are read from the replacement descriptor below, not from the
descriptor of the removed actor (`0x008946D7..0x008946EB`).

### The OwnerAbsence replacement and R+0x1E

STATIC. `0x008930E0` calls `0x00892FF0` on N (`0x00893104..0x0089310C`),
stores the returned object at R+`0x04` (`0x00893119..0x00893121`) and writes 1
to R+`0x1E` (`0x0089313C`). The old N is not deleted.

`0x00892FF0` allocates `0x64` bytes and constructs them through `0x00899BA0`,
which stores vtable `0x01056FAC`. The slot catalog names that vtable
`Application::Lua::Script::Client::Event::OwnerAbsence`.

| Field of the new object | Source | Locator |
| --- | --- | --- |
| base, with the name string at `+0x04` | N+`0x04`, through `0x00891FB0`, which stores the `Event::Base` vtable `0x01056C5C` and builds the string at `+0x04` | `0x00899BC8..0x00899BCD`, `0x00891FD8..0x00891FE6` |
| `+0x58` | `byte[0x0134C3FD]` | `0x00899C01..0x00899C07` |
| `+0x5C` | the pointer N | `0x00899BDA..0x00899BE2` |
| `+0x60` | the byte that N slot 5 points at, the kind | `0x00893060..0x00893067`, `0x00899BEF..0x00899BF2` |
| `+0x61` | the byte that N slot 8 writes, the priority | `0x00893050..0x0089305D`, `0x00899BF5..0x00899BFB` |
| `+0x62` | the byte N slot 7 returns | `0x00893047..0x0089304E`, `0x00899BF7..0x00899BFE` |

The new object answers the descriptor slots from its copies.

| Slot | Cell target | Behaviour |
| ---: | --- | --- |
| 4 | `0x00899C30` | With `+0x5C` nonnull, calls slot 4 of the original N with the same four arguments and then stores 0 at `+0x5C` |
| 5 | `0x00899C60` | Returns the address of `+0x60` |
| 6 | `0x00899C70` | Compares `+0x60` with the byte its argument points at |
| 7 | `0x00899C80` | Returns `+0x62` |
| 8 | `0x00899C90` | Writes `+0x61` to its argument |
| 11 | `0x00899D00` | With `+0x5C` nonnull, jumps to slot 11 of the original N |

Slots 1 and 10 (`0x00CCAF50`), 2 (`0x00712B40`) and 3 and 9 (`0x00A72A20`)
each consist of one `ret` that only drops the stack arguments.

In `0x00891F00..0x0089A000` the byte at displacement `0x1E` is touched at
seven sites. Four address G: the warp gate store `0x008947C9`, its reads at
`0x00893326` and `0x008939C9`, and the constructor store `0x00895FBC`. Three
address R: the constructor store of 0 at `0x008958BD`, the store of 1 at
`0x0089313C`, and the read at `0x008953B6`. That read is in `0x00895380`, the
routine that restores vtable `0x01056FF4` (`ExecutionEventBase`). When the
byte is nonzero and R+`0x04` is nonnull it calls slot 0 of that object with 1
(`0x008953B6..0x008953C9`).

INFERRED. A record normally borrows its descriptor from the script control
of the owner actor. When that actor is removed, the record gets a private
stand-in that keeps the name, kind and priority, and R+`0x1E` marks the
stand-in as owned so the record destructor frees it. NonBlock record slot 1
`0x00892720` (vtable `0x0105705C`, `ExecutionClientSideNonBlockEvent`) calls
N slot 11 (`0x00892727..0x0089273E`), so on the NonBlock
arm above the call still reaches the original descriptor through `+0x5C`
while the removed control is alive.

### The staged request at 0x00895CF3

`0x00895A30` is a `ret 0x10` member of G with arguments `(N, X1, X2, X3)`. Its
one reference is the call at `0x00895D47`. It is the server ordered
counterpart of the Block manager on the linked admission section and uses the
same arbiter `0x008939C0` (`0x00895A5D..0x00895A73`).

STATIC. On the stage arm (`0x00895BE2..0x00895D19`):

- `0x00CC73B0` on G+`0x04` writes the key of X1 into the stack cell of X1
  (`0x00895BEA..0x00895BF5`). X1 is the object whose `+0x128` and `+0x12C` are
  compared with the sentinel `dword[0x0130C778]` at `0x00895A94..0x00895AA8`.
  INFERRED from those two fields: X1 is P.
- The new record is built by `0x00895950` from N and X2
  (`0x00895C9E..0x00895CA6`) and stored at G+`0x0C` (`0x00895CCF`). The
  base constructor `0x00895860` stores the dword X2 points at as R+`0x08`
  (`0x0089589A..0x0089589C`).
- `0x00893290` on the new record takes X3 (`0x00895CC8..0x00895CD2`).
- `0x0075E510` then receives the address of the X1 key cell, X2, the N slot 5
  result and N+`0x04` (`0x00895CD7..0x00895CF3`).

With the builder layout on
[staged request](../script/command-admission-records.md#staged-request), the
staged request built here carries the key of X1 at application `+0x00` and
the dword X2 points at, which is also R+`0x08`, at `+0x04`. INFERRED from the
role of R+`0x08` on the linked pages: that is the same pair of local player
key and owner key as at the script staged site `0x008974EB`.

Before the new record is stored, a pending record whose slot 3 returns
nonzero is answered through `0x0075E3A0` (`0x00895C21..0x00895C75`). The
reject arm calls the same builder at `0x00895B13`. Its content is on
[type-0 Kick field roles and outgoing records](event-base-callback-arguments.md#type-0-kick-field-roles-and-outgoing-records).

## Consequences for a server

INFERRED from the sections above. These are leads for a server that orders
events, not measured behaviour.

- Removing the actor that owns the player's active Block event, by `0x00CB`,
  by a `0x0007` trim or by `0x00CD`, can make the client send a `0x012D` of
  type 100 or 101, or cancel a delegated function and later send a `0x012E`.
  Neither is a protocol error.
- Removing the owner of a pending event drops it silently. The staged request
  the client sent for it is not followed by any end record.
- For active and NonBlock records the key test also matches a key in the
  range R+`0x10` to R+`0x14`, so removing an actor listed there tears the
  event down as well. The pending test compares only R+`0x08`.
- A NonBlock event of a removed actor ends with record slot 1 and a thread
  terminate, and no record is sent for it in the routines read here.
- No packet raises the two cutscene cancel callbacks directly. They follow
  from removal of a CutScene control with an unfinished play, and the run
  between them holds Now Loading and suspends input until stage 8.

## Reproduction

Check the digest. Disassemble `0x008A45D0..0x008A4872`,
`0x00759AD0..0x00759BA4`, `0x00574E80..0x00574EF3`,
`0x00589190..0x005891CF`, `0x0058A8E0..0x0058AB5C`, `0x0058AED0..0x0058AEED`,
`0x0058B480..0x0058B49D`, `0x0058BC30..0x0058BC48`,
`0x00562890..0x005628E0`, `0x0075B1B0..0x0075B1D9`,
`0x006FCAA0..0x006FCB33`, `0x0075B300..0x0075B35F`, `0x00CC7A50..0x00CC7AC6`,
`0x006E11B0..0x006E11C4`, `0x00762C80..0x00762C9E`,
`0x00763480..0x007634AD`, `0x008955C0..0x0089578F`,
`0x00894630..0x008947B9`, `0x00895400..0x00895482`,
`0x00895860..0x008958D9`, `0x00891FB0..0x00891FEB`,
`0x0075B360..0x0075B3C3`, `0x00892FF0..0x0089314F`,
`0x00899BA0..0x00899D3E`, `0x00895380..0x008953F9`, `0x00892720..0x00892744`
and `0x00895A30..0x00895D1E`. Read the strings at `0x01057538` and
`0x01057550`, the jump table at `0x0058AABC`, the vtable words at
`0x00FDFBC4`, `0x00FDFBC8`, `0x00FE0344`, `0x00FE0348`, `0x00FDFB40`,
`0x01056FAC`, `0x01057030`, `0x0105705C` and `0x01057080`, and the type descriptor strings at
`0x01270B4C`, `0x012C2108`, `0x01269C58` and `0x01269CC0`. List references to
`0x008A45D0`, `0x008A4720`, `0x00574E90`, `0x00574EA0`, `0x00589190`,
`0x005891B0`, `0x0058AAE0`, `0x0058BC30`, `0x0075B1B0`, `0x00562890`,
`0x006E11B0`, `0x008955C0`, `0x00762C80`, `0x008930E0`, `0x00892FF0`,
`0x00895A30` and `0x0075E510`. In `0x00891F00..0x0089A000` list every operand
with displacement `0x1E`.

## Open

- The retail event that removes a CutScene control with an unfinished play,
  and whether a player skip input or a server message leads to it.
- Whether the lookup of `0xC0000024` can return null while a reload run is
  armed. Neither firing routine guards that case.
- How `0x00762C80`, `0x00562890`, `0x0058AED0` and `0x0058B480` are reached,
  if at all. No direct call and no stored address was found for any of them.
- What slot 37 of the actor implementation, the other arm of `0x00562890`,
  does.
- What the dword and the byte at R+`0x28` hold, which decide between the end
  request and the silent arm of `0x00894630`.
- The lifetime of the pointer at `+0x5C` of an `OwnerAbsence` object after the
  owner control is released. Only its slot 4 clears it.
- When a NonBlock record that this routine cancelled leaves the list at
  G+`0x10`.
- Whether the `0x00CD09A0` call on a NonBlock thread handle, or the slot 0
  delete of a pending record, later leads to an outgoing record. Neither
  callee was followed.
- The caller chain above `0x00895D47` that fixes X1, X2 and X3 for each s2c
  event order.
- Any live result. Nothing here was run.
