# Mount and dream state value consumers

This page lists every client routine found reading the values that map s2c
`0x01A0`, `0x01A1`, `0x01A7` and `0x0198` deliver, and what each value
selects. The
[mount and dream message page](mount-and-dream-state.md) owns the routing,
the payload offsets and the stores. This page starts at the stored bytes.

## Identity and method

The executable is retail 1.23b `ffxivgame.exe`, 15,996,808 bytes, image base
`0x00400000`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Addresses are VAs. Offsets on `P` are MyPlayer offsets and offsets on `E` are
element offsets.

Every instruction was decoded with Capstone 5.0.7 from the section-mapped
file bytes. Reader sets come from three scans of `.text`
(`0x00401000..0x00F3C56D`), made with the same instrument:

- a linear sweep, filtered for memory operands with the stated displacement
- a scan for `E8` and `E9` rel32 instructions that resolve to a routine
- a scan of the whole file for a routine address as a little-endian dword

A linear sweep can lose alignment after inline data, and none of the scans
sees a computed target, a read through a different base register offset, or a
wider read at a lower displacement. "No reader found" below has that bound.
No process ran.

## Verdict

| Claim | Tier | Section |
|---|---|---|
| The goobbue byte at `P+0x15F` has two readers. One tests it against 1 and one against 0 | STATIC | [Goobbue byte](#goobbue-byte-of-0x01a0) |
| Value 1 makes `_getChocoboRidingGrade` return 257. Every other value with a zero `P+0x15D` returns nil | STATIC | [Goobbue byte](#goobbue-byte-of-0x01a0) |
| Any nonzero value swaps world master row 26005 for 26022 in the mounted circle push notice | STATIC | [Goobbue byte](#goobbue-byte-of-0x01a0) |
| The element copy of the byte reaches the scene actor sign extended through element event `0x2F`, and no referenced routine there selects on it for family 1 | STATIC | [Scene copy](#scene-copy-of-family-and-grade) |
| `P+0x15F` is written only by the `0x0197` store, the `0x01A0` store and the constructor | STATIC, within the scan bound | [Goobbue byte](#goobbue-byte-of-0x01a0) |
| Bits 1 to 7 of the `0x01A1` byte have no reader | STATIC, within the scan bound | [0x01A1 byte](#0x01a1-byte) |
| `_onGetGoobbue` is called on the local player with no argument after the receiver | STATIC | [_onGetGoobbue](#_ongetgoobbue-fire-contract) |
| The dream code has three value classes on MyPlayer: 0, the set 1, 2 and `0x14`, and signed values from `0x15`. Within the last class `0x15` and `0x23` differ from the rest by one animation selector | STATIC | [Dream code](#dream-code-of-0x01a7) |
| The element copy of the dream code has one reader, the arrival heading flip | STATIC | [Dream code](#dream-code-of-0x01a7) |
| The second dream byte is the second `_onLoginEvent` argument and, for codes from `0x15`, the event owner key until `_readyInnBed` runs | STATIC for the stores, INFERRED for the owner role | [Second dream byte](#second-dream-byte) |
| One referenced routine writes global context element 54 by constant index, and no routine was found that reads it by constant index | STATIC, within the scan bound | [Chocobo name](#chocobo-name-element) |
| Which text rows carry a token that reads element 54 | UNPROVED | [Open](#open) |

## Goobbue byte of 0x01A0

STATIC. `0x006DE3C0` stores 0 at `P+0x15D` and its byte argument at `P+0x15F`
(`0x006DE3C4..0x006DE3CB`). The sweep finds five accesses to `P+0x15F` in
`0x006C0000..0x008C0000`:

| Site | Routine | Access |
|---|---|---|
| `0x006DE37E` | `0x006DE370`, the `0x0197` store | writes 0 |
| `0x006DE3CB` | `0x006DE3C0`, the `0x01A0` store | writes the byte |
| `0x006F92AD` | constructor `0x006F9140` | writes 0 |
| `0x0070560B` | `0x007055E0`, `_getChocoboRidingGrade` | compares with 1 |
| `0x006ED3DE` | `0x006ED2D0`, circle push name handler | compares with 0 |

The sixth hit in that range, `0x008A9213`, is a stack operand on `esp`. The
other byte accesses with displacement `0x15F` in the image sit in
`0x00930C71..0x0093CAC7` and belong to the Sqwt element flag byte that
[render transform](../resource/sqwt-render-transform.md) records.

What each value does on the local player:

| Byte | `_getChocoboRidingGrade` | Notice row of the `_!` circle push in state 15 |
|---:|---|---|
| 0 | nil | `0x6595` (26005) |
| 1 | int `0x101` (257) | `0x65A6` (26022) |
| 2 to 255 | nil | `0x65A6` (26022) |

The grade column holds while `P+0x15D` is 0, which `0x006DE3C0` guarantees
at the store. The
[player misc natives](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/player-misc-native-contract.md)
page owns the native, and
[circle push names](../actor/main-state-native-reads.md#circle-push-names)
owns the notice. The row choice is at `0x006ED3DE..0x006ED3EC` and the send
through `0x00772650` at `0x006ED417`.

INFERRED: 257 is the script's goobbue marker. The
[chocobo mount script contracts](https://github.com/XIVLegacy/xivl-client-scripts/blob/main/docs/chocobo-mount-script-contracts.md)
record that `ChocoboJudge.isRidingGoobbue` tests riding grade 257 and that
`getRidingErrorTextId` maps 26005 to 26022 for that grade. The native row
swap uses the same pair of rows but a wider test, nonzero instead of 1.

The three writers above are the only stores found. The rel32 scan finds two
callers of each store routine: the receiver routines at `0x008A2F63` and
`0x008A3129`, and the initialization copy `0x00758AA0` (`0x00758AC2`,
`0x00758AD2`) that slot 30 calls at `0x006F347F`. INFERRED: no writer follows
a change of the main state, so the byte keeps its value after the player
leaves state 15 until the next `0x0197`, `0x01A0` or actor construction. The
notice reader runs only after
`0x0075C1B0` returns `0x0F` for the player (`0x006ED3A9..0x006ED3B1`). The
native tests no state, and its script callers were not traced for one.

Family 1 has one model record and the
[mount resolver](../actor/goobbue-mount-resolver.md) ignores the grade for it,
so no value of the byte changes the carrier model.

### Scene copy of family and grade

STATIC. This closes the join the message page left INFERRED.

1. The `0x01A0` arm stores 1 at `E+0x26A` and the byte at `E+0x26C`
   (`0x0058D411..0x0058D418`). The `0x0197` arm stores 0 and the grade
   (`0x0058D3AC..0x0058D3B3`).
2. `0x00588ED0` copies `E+0x26A` to `E+0x269` and `E+0x26C` to `E+0x26B` when
   they differ, and copies the byte that `0x00574F90` returns to `E+0x268`
   the same way. `0x00574F90` jumps through slot `+0xBC` of the object at
   `[[E+0x80]]`. When any of the three changed it posts element event `0x2F`
   with a three byte payload, in the order `+0x268`, `+0x269`, `+0x26B`,
   through `0x004D7980` (`0x00588F22..0x00588F4B`). Its one caller is element
   slot 6 `0x0058DF90`, at `0x0058E011`.
3. CharaActor slot 157 `0x00662D30` maps event `0x2F` to case `0x00663141`
   (byte table `0x00663C08`, dword table `0x00663AE8`) when its own slot
   `+0x268` returns 0 (`0x00662D4C..0x00662D58`). The case stores
   payload byte 0 at actor `+0x164`, payload byte 1 sign extended at
   `+0x2B9C` and payload byte 2 sign extended at `+0x2BA0`
   (`0x00663141..0x00663157`).

The sweep finds six accesses to actor `+0x2BA0`: the reset at `0x0065F815`,
the store above, the resolver caller's read at `0x00666875`, a copy from one
actor to another at `0x00666A44..0x00666A4A`, and the read in `0x00662990`.
`0x00662990` returns 1 when the dword is at most `0x5A` as an unsigned value.
No rel32 call or jump and no pointer to `0x00662990` was found, and the same
holds for `0x00662980`, which returns 1 when the family is 0.

A byte of `0x80` or more becomes a negative dword at `+0x2BA0`. For family 0
the resolver's key search (`0x0065E06A..0x0065E080`) then matches no record
and stops on the sentinel. For family 1 the value is not read by the
resolver.

The element getters and setters `0x005851D0`, `0x005851E0`, `0x005851F0`,
`0x00585200`, `0x00585210`, `0x00585220` and `0x00585230` have no rel32
caller and no pointer in the file.

## 0x01A1 byte

STATIC. The sweep finds four accesses to `P+0x160` on MyPlayer:

| Site | Routine | Access |
|---|---|---|
| `0x006F8386` | `0x006F8350` | writes the whole byte |
| `0x006F3479` | slot 30 `0x006F3420` | writes the whole pending byte |
| `0x006F92B3` | constructor | writes 0 |
| `0x00705651` | `0x00705650`, `_isEnabledGoobbue` | reads the byte and masks it with 1 (`0x00705657`) |

The store routine tests bit 0 of its argument before the store
(`0x006F8384`). No other instruction tests a bit of the argument or of the
stored byte. In `0x006C0000..0x00780000` the sweep finds no word or dword
operand at displacements `0x15D` to `0x15F`, and the one dword operand at
`0x160` is a vtable slot jump at `0x0071E482`. Bits 1 to 7 are stored and
have no consumer found.

The remaining byte accesses with displacement `0x160` in the image are in
other classes' code ranges (`0x0060F66E..0x0063EA68`,
`0x007DADD7..0x007DC28D`, `0x00930C9A` onward).

## _onGetGoobbue fire contract

STATIC.

- Firer. `0x006F8350`, reached only by the jump at `0x008A3209` in
  `VehicleGradeReceiver` slot 1 `0x008A31E0`. LuaActorImpl slot 70
  `0x0075A380` builds the receiver from payload byte 0 and calls slot 1 at
  `0x0075A3CB`. The rel32 and pointer scans find no other reference to
  `0x006F8350`.
- Trigger. Bit 0 of the received byte is set (`0x006F8384..0x006F838C`). The
  routine does not read the old value of `P+0x160`. The slot 30 copy from the
  pending record at `0x006F3479` does not pass through this routine and does
  not fire.
- Call. `0x00CC7A90` on the first stack argument of `0x006F8350`, with
  MyPlayer, the name built from the literal `0x00FD4BAC` and an argument
  list (`0x006F8418..0x006F842A`).
- Arguments. The list is built by `0x00584E10` from a vector whose three
  pointers were zeroed at `0x006F839F..0x006F83A7`, and nothing is appended
  between that call and the dispatch. The script method receives the player
  and nothing else. The sibling fire sites in `0x00703F60` append with
  `0x00585020` and `0x00748BF0` between the same two calls
  (`0x00704164..0x00704195`), and this routine has no such call.

The script body of `PlayerBaseClass._onGetGoobbue` was not read.

The `_onChocoboRentalRide` contract is recorded in
[completion code source and callback names](chocobo-rental-state.md#completion-code-source-and-callback-names).
The instructions at `0x00704120..0x007041DD` agree with it: the dword at
`P+0x158` appended by address, a bool that is true when the completion code is
`0x14`, then the zero extended byte `P+0x15C`. The gate does not read the
family or `P+0x15F`.

## Dream code of 0x01A7

STATIC. On MyPlayer the code is the signed byte `P+0x161`. Slot 30 is the
only store of a received value, from the pending record. The other stores
write 0: the constructor at `0x006F92B9` and the two clears in the table.
Besides the constructor clear the sweep finds these accesses, all in
`0x006DE342..0x0070A4E4`:

| Site | Routine | Test or store | Recorded in |
|---|---|---|---|
| `0x006F349C` | slot 30 `0x006F3420` | store, then the class branch below | [login event gate](../event/login-event-gate.md#source-of-the-code-and-argument) |
| `0x006E1DB4` | DesktopWidget slot 12 `0x006E1D70` | 1, 2 or `0x14` sets `P+0x163` | [flag writers](../event/login-event-gate.md#flag-writers) |
| `0x0070400C` | `0x00703F60` | signed `0x15` or more, with completion code 1, sets `P+0x163` | the same |
| `0x006DE350` | `0x006DE350` | 1, 2 or `0x14` sets `P+0x163` | the same, unreferenced |
| `0x006DE342` | `0x006DE340` | returns whether the code is nonzero | here, unreferenced |
| `0x00706726`, `0x007067A8` | `_readyInnBed` body `0x00706700` | zero returns through `0x00748920`. Signed `0x15` or more resets `P+0x128` and returns through `0x00748870` with a byte of 1. Other nonzero values return through `0x00748920` after the key store | [bed key](../event/login-event-gate.md#bed-key) |
| `0x0070A443`, `0x0070A4D2`, `0x0070A4E4` | slot 4 `0x0070A350` | first `_onLoginEvent` argument. 1, 2 and `0x14` are cleared on a true result | [fire and clear](../event/login-event-gate.md#fire-and-clear) |
| `0x006F5690` | `0x006F5640` | nonzero blocks the routine when `0x00763030` is nonzero | [command parameter consumer](../resource/sqwt-command-parameter-consumer.md) |
| `0x007039D6`, `0x00703A83` | Block event cleanup `0x00703970` | signed `0x15` or more runs the visibility branch and then stores 0 | [Block event cleanup](../script/chat-log-window-and-nameplate.md#visibility-in-block-event-cleanup), the clear here |

`0x006DE340` and `0x006DE350` have no rel32 caller and no pointer in the
file. The byte accesses with displacement `0x161` in
`0x0060F6E1..0x0061921F` are in another class's code range.

The store of 0 at `0x00703A83` is the only clear of a code from `0x15` found
outside the constructor. It follows the `0x0075B630` calls of that branch,
the second of which runs only when `0x00CC7BE0` returns nonzero
(`0x00703A27`, `0x00703A55..0x00703A6D`), and is followed by a store of the
null handle `[0x0130C778]` at `P+0x130` (`0x00703A8A..0x00703A8F`).

What each value selects:

| Signed code | Slot 30 at initialization | Flag `P+0x163` set by | After a true `_onLoginEvent` result |
|---|---|---|---|
| 0 | nothing | no writer | not reached |
| 1, 2, `0x14` | `0x0075B4C0(0)`, byte `P+0x165` set, `P+0x128` from `[0x0134B78C]` | DesktopWidget slot 12 | code cleared |
| 3 to `0x13`, negative | nothing | no writer | not reached |
| `0x15`, `0x23` | selector `0x04FE8000` on the player, `P+0x128` from the second byte | arrival end with completion code 1 | code kept until Block event cleanup |
| `0x16` to `0x22`, `0x24` to `0x7F` | selector `0x04FE803B` on the player, `P+0x128` from the second byte | the same | the same |

The selector goes through `0x0075C420 -> 0x0058CAF0 -> 0x0058C690`.
`0x0075C420` resolves the player's key to an element through `0x004D9970`,
and `0x0058CAF0` passes that element's own id from `0x004D6750` as the target
and 0 as the control (`0x006F34F6..0x006F3508`, `0x006F352B..0x006F353D`,
`0x0075C420..0x0075C435`, `0x0058CAF0..0x0058CB02`).
[Action effect requests](action-effect-requests.md) owns that builder. By the
[packed selector](../actor/animation-bank-routing.md#packed-selector) rule
both values are category 4, the `lib` route, with character bank `0xFE8`. The
effect bank is 0 for the first and `0x3B` for the second. OBSERVED: the
`main` of that character bank holds a lying pose ([inn login pose](../actor/inn-login-pose.md)).

`0x0075B4C0(0)` calls the fade sender `0x005606B0` with three floats of 0.0,
one of 1.0 and its argument as the count (`0x0075B4C7..0x0075B4E4`).
[Plane fade scene record](../resource/plane-fade-scene-record.md) owns the
sender.

### Element copy

STATIC. The `0x01A7` arm stores `byte0 & 0x3F` in bits 8 to 13 of the word at
`E+0xE8` (`0x0058D654..0x0058D66C`). The sweep over `0x004D0000..0x005A0000`
finds one read of the byte `E+0xE9`, in predicate `0x00585E50`, whose one
rel32 caller is the stage at `0x0058A536` recorded under
[arrival heading flip](seam-layout-staging.md#same-zone-continuation-through-stage-12).
The other accesses to the element word in `0x00589003..0x0058E602` are the
stage dispatcher's reads of bits 1 to 5 (`0x0058A114..0x0058A196`), stage
updates that rewrite those bits, byte tests of bits `0x40` and `0x80`, and
masks that keep or clear bits 8 to 13, such as `0xC0FF` in the arrival setup
at `0x0058ADCA`. No other consumer of the six bits was found.

The two copies decode the byte differently. MyPlayer compares the whole byte
as a signed value. The element keeps six bits and compares them unsigned. A
byte from `0x80` up is below `0x15` on MyPlayer, while its low six bits can
still fall in `0x15..0x21` or equal `0x23` on the element.

## Second dream byte

STATIC. `P+0x162` has five accesses: the slot 30 store at `0x006F34AC`, the
constructor clear at `0x006F92BF`, and three more.

| Site | Use |
|---|---|
| `0x006F354F..0x006F3567` | sign extended, wrapped by `0x00CC9320` and stored as the dword `P+0x128`, only for codes from `0x15` |
| `0x0070A45C` | sign extended as the second `_onLoginEvent` argument |
| `0x0070A4EB` | cleared with `P+0x163` after a true result |

No instruction compares the byte with a constant, so the client selects
nothing on its value. The
[login event command contract](https://github.com/XIVLegacy/xivl-client-scripts/blob/7e8b9549148f02e8892897db27c24c9521ce89f7/docs/login-event-command-contract.md)
owns what the script does with it.

INFERRED: for codes from `0x15` the byte acts as a placeholder event owner.
[Zone arrival and loading release](../actor/zone-arrival-and-loading-release.md)
reads `P+0x128` as the owner of the running event. The reader at
`0x006F5677..0x006F5683` compares the field with the null handle
`[0x0130C778]`, `0xE0000000` in the mapped image. A sign extended byte lies
in `0xFFFFFF80..0x0000007F` and is never that handle, so the field reads as
occupied from actor initialization until `_readyInnBed` stores the null
handle at `0x007067C0`.

The pending record bytes `+0xC7` and `+0xC8` are written by `0x0076D280`
(`0x0076D297..0x0076D29D`), cleared by the record constructor `0x00767730`
(`0x00767831`, `0x00767837`), which `0x0076A440` runs on a `0xCC` byte
allocation, and read by slot 30 (`0x006F3494`, `0x006F34A2`). The other byte
accesses with those displacements in `0x006C0000..0x00780000` are
`0x00762D49`, `0x00762D59`, `0x007682D6` and `0x00773FF1` at `+0xC7` and
`0x00765217` at `+0xC8`. `0x007682D6` is in constructor `0x00768260`, which
runs on a `0xC8` byte allocation (`0x00774301..0x0077432B`), and
[actor work completion targets](actor-work-completion-targets.md) records
`0x00762D20` and `0x00773F10` on that object. The store at `0x00765217`
follows a dword compare at `+0xC4` of the same object (`0x00765205`), where
the pending record holds bytes. INFERRED: none of those five is an access to
the pending record.

## Chocobo name element

STATIC. The scans find two routines that push the constant `0x36` as the
index of the deque accessor `0x008A68A0` and then call the string setter
`0x004D3420`:

| Routine | Reference |
|---|---|
| `0x0076A850` (`0x0076A85A..0x0076A863`) | one caller, the `0x0198` handler at `0x0057619A` |
| `0x00769EC0` (`0x00769EC7..0x00769ED0`) | no rel32 caller and no pointer in the file |

The seed of the element is the empty string, as
[seed values](../resource/rich-text-global-parameters.md#gp-02-seed-values)
records. No routine was found that pushes the constant `0x36` to the
accessor and reads the result, and the strings of the executable that contain
`Chocobo` hold no native name for a chocobo name getter. Callers that pass a
computed index to `0x008A68A0` are outside this scan. INFERRED: the name is
visible to script and text only through the rich-text decoder.

INFERRED, from the index rule in
[global context elements](../resource/battle-log-line-path.md#bl-07-global-context-elements):
the string lead `0xEB` reads zero-based element `N - 1` for a decoded operand
`N`, and that page pairs raw operand bytes `02`, `03` and `04` with elements
0, 1 and 2. A token that reads element 54 then has decoded operand 55 and the
raw form `EB 38`.

## Leads for a sender

These are INFERRED from the static facts above. None was observed on a live
client.

- A `0x01A0` byte of 0 mounts the goobbue model while the riding grade
  native answers nil and the push notice uses the chocobo row. Only the value
  1 makes the script side see a goobbue ride.
- Values 2 to 255 select the goobbue notice row but not the goobbue riding
  grade.
- A `0x01A7` byte from `0x80` up can turn the arrival heading on the element
  while MyPlayer treats the code as below `0x15`.
- A dream code from `0x15` leaves `P+0x128` occupied until a bed object runs
  `_readyInnBed`. The readers of that field decide what waits on it.
- `_onGetGoobbue` runs again for every `0x01A1` with bit 0 set that reaches
  an initialized player. The value delivered before initialization does not
  run it.

## Open

- The text rows that carry an `EB 38` token, or any other token that reads
  global context element 54. This needs the decoded text sheets. The
  executable holds no row.
- The script body of `PlayerBaseClass._onGetGoobbue`.
- Why codes `0x15` and `0x23` share selector `0x04FE8000`, which has no effect
  bank.
- The meaning of payload byte 0 of element event `0x2F`, which comes from
  slot `+0xBC` of the actor implementation and is stored at actor `+0x164`.
- Readers of `P+0x15F`, `P+0x160`, `P+0x161` and `P+0x162` that the scan
  bound above excludes.
- Whether a caller of `0x008A68A0` with a computed index reads element 54
  outside the rich-text leads.
- The class of the object written at `0x00765217`.
- Which script callers of `_getChocoboRidingGrade` test state 15 first.
- Which codes, second bytes and goobbue values a retail server sent.
