# Actor placement and scheduler target natives

`_setPosition`, `_setDirection`, `_getPosition`, `_getDirection`,
`_getFloatingOffset`, `_getCharacterLocation` and
`_runCharaSchedulerAgainstTarget` are the natives an event script uses to
place a chara, read where it is and run a scheduler on it against another
chara. This page records which side of the client each one touches. The two
setters write no `CharaElement` field and build no packet. They post two scene
records to the actor. The getters read `CharaElement` fields that the actor
refreshes through its report event, so a read that follows a set in the same
script slice returns the value from before the set. The scheduler native
builds the same queue record as the s2c `0x00E0` and `0x00E1` arms.

## Input and method

Input: retail Windows 1.23b `ffxivgame.exe`, PE32 x86, preferred image base
`0x00400000`, 15,996,808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
Addresses are preferred VAs. No client code ran.

Instructions were read with `llvm-objdump` 21.0.0 (`-d`, Intel syntax) over
the original file. Name literals, jump table words and constants were read
from the file bytes through the PE section table with Python. The reference
count of each name literal is a byte search of the whole file for its address.
The direct caller of `0x0058EF40` comes from the zword `callers` query, which
reported a partial function index, and was confirmed at the cited call site.
The store scans are a text search of the `llvm-objdump` output for a
destination operand with the stated displacement and a general register base
other than `esp` and `ebp`. They do not cover block copies, computed addresses
or stores made through a pointer to the field.

Tiers: STATIC is read from instructions or data at the cited address.
INFERRED is a join across cited facts that no single instruction states.
UNPROVED has a lead and no closing evidence.

This page does not restate these records and links to them instead:

- arity, list builders, argument readers, value pushers, the alias names
  `_setPos`, `_setDir`, `_getPos` and `_getDir`, the fold of `_getDirection`
  and the script call site counts, in
  `xivl-client-structs:docs/binding-map-native-contract.md` (Character
  natives), `xivl-client-structs:docs/debug-console-native-contract.md`
  (Position natives, State reads and actions) and
  `xivl-client-structs:docs/presentation-native-contract.md` (Visibility and
  floating offset, Scheduler against a target)
- the actor cases of records `0x24`, `0x25` and `0x26`, in
  [Position and heading](../actor/zone-arrival-and-loading-release.md#position-and-heading)
- the report event `0x51`, its pace, its values and its gates, in
  [Position report 0x00CA cadence and gates](../actor/position-report-cadence.md)
- the s2c `0x00CF` fan-out and the target setter, in
  [Remote actor auto-move](../actor/remote-actor-auto-move.md#0x00cf-fan-out)
- the staged record, its queue and its release, in
  [Staging](../net/combat-result-element.md#staging),
  [Staged type and packed-selector domains](../actor/action-queue.md#staged-type-and-packed-selector-domains)
  and [Chara scheduler release](../actor/chara-scheduler-release.md)
- the word at `E +0x210` and `_getGear`, in
  [CharaBase sub-stat and gear natives](chara-sub-stat-natives.md#_getgear)
- the argument cell failures, in
  [Native argument failure routes](native-argument-failure-routes.md)

`E` is the `CharaElement` that the registry find `0x004D9970` returns for an
identity. `C` is the `CharaActor` and `H` is its movement helper at
`C +0xBF0`. A record number is the first argument of the post routine
`0x004D7980`, which is also the number the actor handler `0x00662D30`
switches on.

## Verdict

| Claim | Tier |
| --- | --- |
| Each of the seven name literal addresses occurs once in the file, as the operand of a `push` in a registrar whose entry is the operand address minus `0xEA` | STATIC |
| `_setPosition` (`0x006E3C60`) and `_setDirection` (`0x006E3D70`) call only the world accessor `0x00CC7510`, the cell bounds helper `0x009D22B4`, the readback `0x0075C230`, the float reader `0x0071BAC0` and the poster `0x0075F120` | STATIC |
| `0x0075F120` posts record `0x24` with the payload `(0, heading, 0, 0)` and then record `0x25` with the payload `(x, y, z, heading)`, and stores nothing in `E` | STATIC |
| `_setPosition` replaces lanes 0, 1 and 2 with its arguments in that order and keeps the heading from the readback. `_setDirection` replaces lane 3 with its argument and keeps the position from the readback | STATIC |
| Each setter therefore applies the element's stored copy of the value it does not set to the actor | INFERRED |
| Neither setter reaches a packet builder or a send routine on the path read | STATIC |
| The position arguments are in the frame of the parent chain sum, because the readback adds the parent chain and the poster does not subtract it | INFERRED |
| Record `0x25` makes `0x007A7CC0` store the position at `H +0x10`, `H +0x50`, `H +0x90` and `H +0xA0` with 1.0 in the fourth lane, so the move target equals the new position | STATIC |
| Record `0x24` makes `0x007A4C30` convert payload lane 1 by `2^24 / (2 pi)` to a 24 bit angle and store it at `H +0x70`, `H +0x1AC`, `H +0x1B0` and `H +0x1B4` | STATIC |
| The heading unit is radians and one turn is `2 pi` | STATIC for the constants, INFERRED for the unit name |
| `_getPosition` and `_getDirection` read `E +0x9C` to `E +0xAC` and the parent chain, and no actor field | STATIC |
| `E +0x9C` and `E +0xAC` are rewritten by case `0x51` of the element handler for any element whose actor posts the report event, by the arrival copy and by nothing else the scan found in `0x00585000..0x00592000` for the position | STATIC for the sites, INFERRED for completeness |
| A get that follows a set before the actor's next report event returns the value from before the set | INFERRED |
| For the local actor the next periodic c2s `0x00CA` carries the placed position, subject to the gates of the cadence record | INFERRED |
| A later s2c `0x00CF` replaces `H +0x50`, so a remote actor placed by script moves on to the server target | STATIC for the store, INFERRED for the visible result |
| `_getFloatingOffset` returns the float at `E +0xB4`, lane 1 of the vector at `E +0xB0` | STATIC |
| That vector is also replaced whole by `0x0058F160`, the second vector step of the s2c `0x00CF` arm, by the arrival copy `0x005878A0` and by the default arm of `0x0058B2A0` (`0x0058B3DD`) | STATIC |
| `_getCharacterLocation` returns the string at `+0xB3C` of the element of its argument control, not of its receiver | STATIC |
| That string is written by the constructor (empty) and by case `0x5B` of the element handler, which stores the name that `0x0059DF90` finds for the event dword or the literal `null` | STATIC |
| `_runCharaSchedulerAgainstTarget` calls `0x0058C690` on the receiver element with the scheduler int, the target identity and a word that is 0 or the low 16 bits of the third argument | STATIC |
| `0x0058C690` stages a one row view: source `E +0x88`, selector at `+0x04`, row count 1 at `+0x20`, the word at `+0x22`, the target at `+0x28` and the dword 1 at `+0x30` | STATIC |
| The s2c `0x00E0` arm (`0x0058D00A`) and the `0x00E1` arm (`0x0058D020`) make the same call with packet fields, so the native with a tag 6 third cell equals `0x00E0` and with any other third cell equals `0x00E1` on the receiver | STATIC for the calls, INFERRED for the equivalence |
| Whether the scene post is delivered before the native returns | UNPROVED |
| Which lane is vertical and the sense of rotation | UNPROVED on this page, see the linked records |

## Registration

STATIC. A byte search of the file for each literal address finds one hit. The
hit is the operand, so the `push` instruction starts one byte earlier.

| Native | Literal | Operand | Registrar | Callback load | Callback | Wrapper |
| --- | --- | --- | --- | --- | --- | --- |
| `_setPosition` | `0x00FD7414` | `0x0073EADA` | `0x0073E9F0` | `0x0073EA27` | `0x006E3C60` | `0x00726460` |
| `_setDirection` | `0x00FD6644` | `0x0072E82A` | `0x0072E740` | `0x0072E777` | `0x006E3D70` | `0x00726460` |
| `_getPosition` | `0x00FD7B24` | `0x0074A5AA` | `0x0074A4C0` | `0x0074A4F7` | `0x006F9A30` | `0x00726460` |
| `_getDirection` | `0x00FD7B34` | `0x0074A6FA` | `0x0074A610` | `0x0074A647` | `0x006F9AC0` | `0x00726460` |
| `_getFloatingOffset` | `0x00FD7CDC` | `0x0074C28A` | `0x0074C1A0` | `0x0074C1D7` | `0x006FA590` | `0x00726460` |
| `_getCharacterLocation` | `0x00FD7F84` | `0x0074FCEA` | `0x0074FC00` | `0x0074FC37` | `0x006FD040` | `0x00726930` |
| `_runCharaSchedulerAgainstTarget` | `0x00FD6774` | `0x0072FBDA` | `0x0072FAF0` | `0x0072FB27` | `0x006E49A0` | `0x00726460` |

Each registrar loads its callback into `esi` as an immediate, so no thunk
stands between the registrar and the body. The wrapper call is `0x43` bytes
past the callback load in all seven. The linked client structs records name
`0x00726460` as the `CharaBase` wrapper and `0x00726930` as the `Debug`
wrapper, and give the list builders.

## Set route

STATIC. Both setters take the world object through `0x00CC7510` on
`ExecuteParameters +0x04`, the receiver identity at `ExecuteParameters +0x0C`
and a `0x10` byte stack vector `V`.

| Step | `_setPosition` | `_setDirection` |
| --- | --- | --- |
| Readback into `V` | `0x0075C230` at `0x006E3C8D` | `0x0075C230` at `0x006E3D9D` |
| Argument cell 0 | `V +0x00` (`0x006E3CC7`) | `V +0x0C` (`0x006E3DE7`) |
| Argument cell 1 | `V +0x04` (`0x006E3D05`) | not read |
| Argument cell 2 | `V +0x08` (`0x006E3D4F`) | not read |
| Post | `0x0075F120` at `0x006E3D59` | `0x0075F120` at `0x006E3DED` |

The readback `0x0075C230` fills `V +0x00` to `V +0x0C` through `0x004CFE30`
with the flag 1 and then overwrites `V +0x0C` with the heading. Its rules are
in the linked binding map record. `0x0075F120` then makes two posts through
`0x004D7980` on the element it finds for the identity (`0x0075F12E`).

| Order | Record | Length | Payload | Locator |
| --- | --- | --- | --- | --- |
| 1 | `0x24` | `0x10` | `0.0`, `V +0x0C`, `0.0`, `0.0` | `0x0075F133..0x0075F17C` |
| 2 | `0x25` | `0x10` | `V +0x00`, `V +0x04`, `V +0x08`, `V +0x0C` | `0x0075F181..0x0075F1A1` |

The body of `0x0075F120` (`0x0075F120..0x0075F1AB`) holds no store through the
element pointer and no call other than `0x004D9970` and `0x004D7980`. The
callbacks hold no other call apart from the cell bounds helper `0x009D22B4`.
`0x0075F120` does not test the pointer from `0x004D9970`. `0x004D7980` loads
`[this +0x88]` at `0x004D79CB`, so an identity with no element reads address
`0x88`. The run-time result was not observed.

INFERRED. Both natives post both records. `_setPosition` re-applies the
element heading `E +0xAC` to the actor, and `_setDirection` re-applies the
element position `E +0x9C` and runs every effect of record `0x25`. Those
values are the element copies described under
[Read route](#read-route), not the actor's live values.

INFERRED. The arguments are in the same frame as the `_getPosition` result.
For an element with a parent at `E +0x98` that frame is the sum along the
parent chain. The poster passes `V` on unchanged, which matches the arrival
routine: the
[arrival record](../actor/zone-arrival-and-loading-release.md#position-and-heading)
states that its posted position is resolved through `0x004CFE30` and its
posted heading adds the parent heading.

### What the actor does with the two records

STATIC. The linked arrival record lists the actor cases. The points that bear
on a script set are these.

Record `0x25`, case `0x00663017`, calls virtual `+0x2E0` with 1, calls
`0x00844C40` with 6 on the action queue at `C +0x2858`, calls `0x0065AF10`
with -1, clears bit 3 of `C +0x2B74`, calls virtual `+0x130` and clears bit 2
of the byte at `+0x58` of a nonzero result (`0x0066303B..0x00663052`), and
calls `0x0065CB80` with the payload and the flag 1. `0x0065CB80` stores the four payload floats at `C +0x11F0`
(`0x0065CBCB`) and calls `0x007A7CC0` on `H` (`0x0065CC12`). That routine
calls `0x007A7570`, replaces the fourth lane with the float 1.0 at
`0x00F54F70` and stores the vector at `H +0x50`, `H +0x90`, `H +0xA0` and
`H +0x10` (`0x007A7CFC..0x007A7D28`). It stores 1.0 at `H +0xB0` and
`H +0xB4` and 0 at `H +0xB8`, then passes the vector to `0x0065B7F0` on the
object at `[H]` with the mode 0, which calls `0x007CE080`.

`H +0x50` is the move target of the
[target setter](../actor/remote-actor-auto-move.md#target-setter-0x007a76c0)
and `H +0x90` and `H +0xA0` are its history. INFERRED: a script set leaves no
older target to walk back to, unlike the forced move of
[forced displacement](../actor/forced-displacement.md#remote-actors).

Record `0x24`, case `0x00662FF9`, calls `0x0065CAE0`, which calls
`0x007A4C30` on `H` (`0x0065CB46`). That routine multiplies payload lane 1 by
the double `2^24` at `0x00FE7EE0`, divides by the float at `0x012C4D20`
(file value `0x40C90FDB`, `2 pi`), truncates toward zero and keeps the low 24
bits (`0x007A4C34..0x007A4C57`). It stores the result at `H +0x70`,
`H +0x1AC`, `H +0x1B0` and `H +0x1B4`, stores 3 at `H +0x84`, clears bit 0 of
`H +0x04` and zeroes `H +0x78`, `H +0x7C`, `H +0x1B8`, `H +0x1C0`,
`H +0x1C4` and `H +0x1C8`. It ends with a tail jump through virtual `+0x8C`
of the object at `[H]` (`0x007A4CAE..0x007A4CBC`), which was not followed. The
[heading target writers](../actor/chara-turn-chase.md#heading-target-writers)
name `H +0x70` as the heading target in 24 bit angle units. The mask makes any
finite radian value, negative ones included, land in one turn. The native does
not fold its argument before the post.

The actor handler drops every record while bit 6 of `C +0x2B70` is set, as
the [record path](../actor/chara-look-at-consumers.md#record-path) states.
INFERRED: a set made in that state changes nothing, because the element
keeps no copy of the request.

### Packets

STATIC. No instruction in `0x006E3C60`, `0x006E3D70` or `0x0075F120` reaches
a packet builder. `0x004D7980` builds a scene record and hands it to virtual
`+0x0C` of the object at `E +0x84` (`0x004D79EA..0x004D79F6`). The
[fan-out record](../actor/remote-actor-auto-move.md#0x00cf-fan-out) states
that the scene dispatch `0x007C93C0` calls slot 157 of the keyed actor.

INFERRED. The server learns of a script placement of the local actor only
through the periodic report. Slot 142 of the local actor reads the actor
position and queues event `0x51`, and case `0x51` of the element handler
sends c2s `0x00CA` when its gates pass
([route](../actor/position-report-cadence.md#route)). The cadence record
states that the case of record `0x25` sets bit `0x80000` of `C +0x2B70`, one
of the two bits the report block needs. A placement of any other actor
produces no c2s frame on the routes read, because the element case sends only
for the element whose key equals the self key.

The call trees under the two actor cases were not swept for a sender.

## Read route

STATIC. `_getPosition` (`0x006F9A30`) calls `0x0075C230` at `0x006F9A58` and
pushes `V +0x00`, `V +0x04` and `V +0x08` in that order through `0x007489D0`
(`0x006F9A76`, `0x006F9A94`, `0x006F9AB2`). `_getDirection` (`0x006F9AC0`)
makes the same call at `0x006F9AE8` and pushes `V +0x0C` (`0x006F9B06`).
`0x004CFE30` reads `E +0x9C` to `E +0xA8` and `0x004DD8B0` reads `E +0xAC`
(`0x004CFE64..0x004CFE92`, `0x004DD8CB`, `0x004DD924`). Neither callback
reads an actor field. The parent sum and the fold are in the linked binding
map record.

### Writers of the element position and heading

STATIC. The scan of `0x00585000..0x00592000` for a store with a destination
displacement of `0x9C` finds the sites below, plus a dword store of a register
at `0x00586BFF`. That store sits in a run that writes the same register as a
dword to offsets from `+0x1C` through `+0xE4` (`0x00586B8D..0x00586C47`),
among them `+0x7C`, `+0x80`, `+0x84`, `+0x88` and `+0x98`, where a
`CharaElement` holds its container, holder and scene pointers, its identity
and its parent, and then the integer `0x3E8` to `+0xA0` through `+0xB4`
(`0x00586C4D..0x00586C70`). INFERRED: its receiver is another class.

| Site | Routine | Reached from | Value |
| --- | --- | --- | --- |
| `0x005878B4`, `0x005878C4` | `0x005878A0` | the arrival copy of the linked arrival record | stored destination `E +0xC0` |
| `0x0058F012`, `0x0058F020` | `0x0058EF40`, parent arm | case `0x51` of `0x0058E0C0`, call at `0x0058E18B` | event position minus the parent chain position |
| `0x0058F034`, `0x0058F041` | `0x0058EF40`, plain arm | the same call | event position |

The zword `callers` query names `0x0058E18B` as the one direct call of
`0x0058EF40`. The constructor of the base class stores 0.0 at `+0x9C`,
`+0xA0`, `+0xA4` and `+0xAC` and 1.0 at `+0xA8` (`0x005340FD..0x0053411D`).

Case `0x51` is entry 7 of the jump table at `0x0058E6B0` (`0x0058E157`). It
skips the copy only when `0x005852C0` reports the self element and the word
at `E +0xE4` is not -1 (`0x0058E166..0x0058E180`). Otherwise it calls
`0x0058EF40` with the event position and `0x0058F060` with the event heading
(`0x0058E19C`), which stores `E +0xAC` and folds it by the doubles at
`0x00F62F48` and `0x00F62FE0`. The self key test at `0x0058E1AA..0x0058E1C1`
comes after both stores. The cadence record states that a second emit site at
`0x00667EDE` posts event `0x51` for actors other than the local one. The
heading writers of `E +0xAC` other than this case are in
[Server heading records](../actor/heading-records-d4-d5.md) and
[Chara turn and field consumers](../actor/chara-turn-and-field-consumers.md#turn-request).

The same case holds the word store at `0x0058E248` to `E +0x210`. That store
and its gates belong to the linked sub-stat record, which ties it to
`_getGear`.

INFERRED. The element position and heading are a copy of the actor's values
as of its last report event. A `_getPosition` or `_getDirection` that follows
a set returns the earlier copy until the actor posts event `0x51` again. The
event heading is the camera heading under the first person camera keys of the
[values section](../actor/position-report-cadence.md#values), so
`_getDirection` on the local actor can differ from the actor rotation in
those contexts.

STATIC. The s2c `0x00CF` arms store no `E +0x9C`. The fan-out record lists
the copies they keep (`E +0x184`, `E +0x214`, `E +0x21C`, `E +0xB0` and
`E +0xB8`) and none of them is read by the two getters. INFERRED: for a
remote actor `_getPosition` follows the chase position of the actor and not
the last server target.

### What overwrites a script placement

| Later input | Effect on the placed actor | Tier |
| --- | --- | --- |
| s2c `0x00CF` for a remote actor | record `0x35` replaces `H +0x50` and the chase moves the actor to it, as the fan-out record states | STATIC for the store, INFERRED for the result |
| s2c `0x00CE` arrival | `0x005878A0` stores `E +0x9C`, `E +0xAC` and `E +0xB0` and posts records `0x24`, `0x25` and `0x26` | STATIC, linked arrival record |
| s2c `0x00D4` and `0x00D5` | `0x00587C10` stores `E +0xAC` and posts a turn | STATIC, linked heading record |
| event `0x51` from the actor | rewrites `E +0x9C` and `E +0xAC` from the actor, so the element converges on the placement | STATIC |

## `_getFloatingOffset`

STATIC. The callback `0x006FA590` calls `0x0075C3A0` (`0x006FA5B0`), which
finds the element and calls `0x00586740`. That routine is one load of the
float at `E +0xB4` (`0x00586740`). The callback pushes it through
`0x007489D0` (`0x006FA5C6`).

STATIC. `E +0xB0` to `E +0xBF` is one 16 byte vector. The scan of
`0x00585000..0x00592000` for a store with a destination displacement of
`0xB0` finds these sites, plus the `0x3E8` store at `0x00586C6A` of the run
described under [Read route](#read-route).

| Site | Routine | Value |
| --- | --- | --- |
| `0x00588391`, `0x0058839B` | `0x00588360`, the `_setFloatingOffset` routine | lane 1 from the argument, the other lanes kept, then record `0x26` |
| `0x0058F168`, `0x0058F17D` | `0x0058F160`, the second vector step of s2c `0x00CF` | all four lanes from the caller, then record `0x26` when the broadcast flag is set |
| `0x00587932`, `0x00587942` | `0x005878A0`, the arrival copy | the vector at `E +0xD0`, as the linked arrival record states |
| `0x00587A3D`, `0x00587A4F` | `0x005878A0` | the vector reloaded from `E +0xB0` itself, so no change |
| `0x0058B3DD`, `0x0058B3EA` | `0x0058B2A0`, default arm `0x0058B366` | all four lanes from the caller, after records `0x24` and `0x25` and before record `0x26`. The linked arrival record owns this arm |
| `0x0058B914`, `0x0058B922` | constructor `0x0058B4E0` | four zero lanes (`0x0058B8CB..0x0058B922`) |

INFERRED. The native returns lane 1 of the last vector that reached the
element from the server or from `_setFloatingOffset`, whichever came last.
The linked second vector record reads that lane as a height. A script value does not survive the next `0x00CF` for that actor. The
actor side of record `0x26` is in
[Floating offset](../actor/chara-turn-and-field-consumers.md#floating-offset).

## `_getCharacterLocation`

STATIC. The callback `0x006FD040` reads argument cell 0 as a control through
`0x0071BC90` (`0x006FD0A1`), converts it to an identity through `0x00CC73B0`
(`0x006FD0B1`) and calls `0x0075C850` with that identity (`0x006FD0E1`). It
does not read `ExecuteParameters +0x0C`. `0x0075C850` finds the element
(`0x0075C895`), takes the address `E +0xB3C` (`0x0075C89A`), calls
`0x00445210` on it and builds the result string from the returned pointer
through `0x00447260` (`0x0075C8AF`). The callback pushes the string through
`0x007487C0` (`0x006FD0F8`). No instruction tests the element pointer.

STATIC. A text search of the disassembly for the displacement `0xB3C` on a
register base finds three sites in `0x00585000..0x00592000`.

| Site | Routine | Use |
| --- | --- | --- |
| `0x0058B712` | constructor `0x0058B4E0` | builds the string from the byte at `0x00FA705E`, which is zero |
| `0x0058E564` | case `0x5B` of `0x0058E0C0`, entry 17 of the table at `0x0058E6B0` (`0x0058E54E`) | passes the address to `0x0059E010` |
| `0x0058E981` | destructor `0x0058E860` | release |

Case `0x5B` stores the event dword at `E +0xB30` (`0x0058E553`), takes the
object that `0x004D7390` returns for the container at `E +0x7C` and calls
`0x0059E010` with the dword and the string address. `0x0059E010` calls
`0x0059DF90` with the dword. A nonzero result is assigned to the string
through `0x004489C0` and the routine returns 1. A zero result assigns the
literal at `0x00FAA378`, the four bytes `null`, and returns 0
(`0x0059E010..0x0059E039`). The case then calls `0x00585D10` with 1.

The dword at `E +0xB30` is the `_getLocation` value of
[`_getLocation`](chara-presentation-natives.md#_getlocation), and
[Scene layout and page inputs](../resource/minimap-base-tiles.md#scene-layout-and-page-inputs)
records event `0x5B`. INFERRED: `_getCharacterLocation` is the name the
layout object holds for that id. It is produced on the client and is empty
before the first event `0x5B` for the element. The table that `0x0059DF90`
searches was not read.

## `_runCharaSchedulerAgainstTarget`

STATIC. The callback `0x006E49A0` reads cell 0 as an int through
`0x005819A0` (`0x006E4A07`), cell 1 as a control through `0x0071BC90`
(`0x006E4A3D`) and converts the control to an identity through `0x00CC73B0`
(`0x006E4A4D`). It then branches on the cell vector.

| Test | Call | Third value |
| --- | --- | --- |
| The vector holds three cells and the tag byte of cell 2 at `+0x2C` is 6 (`0x006E4A86`, `0x006E4AA6`) | `0x0075C440` at `0x006E4AC2` | 0, pushed by `0x0058CB40` at `0x0058CB48` |
| Any other vector | `0x0075C470` at `0x006E4B17` | cell 2 read as an int through `0x005819A0` (`0x006E4AF8`), then `movzx` of its low word (`0x006E4AFD`) |

The word is taken from the third argument and not from the scheduler int.
The second arm tests the cell count before it reads cell 2 and calls the
bounds helper `0x009D22B4` when the vector holds fewer than three cells
(`0x006E4ADE..0x006E4AE3`), so a two cell vector does not take the first arm.
[Stack operator table](stack-operator-table.md) records that the list readers
append a tag 6 cell for nil.
Both glue routines find the receiver element through `0x004D9970` with the
identity at `ExecuteParameters +0x0C` and reach `0x0058C690`, the second by a
tail jump at `0x0058CB60`.

STATIC. `0x0058C690` zero fills a `0x38` byte view `R` (`0x0058C69D..0x0058C6A8`)
and stores these fields.

| View offset | Value | Locator |
| --- | --- | --- |
| `+0x00` | the dword at `E +0x88`, through `0x004D6750` | `0x0058C6B2`, `0x0058C6BE` |
| `+0x04` | argument 1, the scheduler int | `0x0058C6CF` |
| `+0x20` | the word 1 | `0x0058C6D3` |
| `+0x22` | argument 3, the word | `0x0058C6C6` |
| `+0x28` | argument 2, the target identity | `0x0058C6DA` |
| `+0x30` | the dword 1 | `0x0058C6DE` |

It classifies the int through `0x00585800` with the default 5
(`0x0058C6E6`), stages the view through `0x00587370` with the route flag 1
(`0x0058C702`) and pushes the record on the ring at `E +0xA80` through
`0x005901D0` (`0x0058C712`). The view offsets match the single row form of
the linked staging record: source at `+0x00`, effect or animation id at
`+0x04`, row count at `+0x20`, control value at `+0x22`, row target at
`+0x28` and row effect id at `+0x30`.

STATIC. A text search of the `0x00585000..0x00592000` disassembly for a call
or jump to `0x0058C690` finds eight sites: the two wrappers the native uses
(`0x0058CB4C`, `0x0058CB60`) and the six below. The zword `callers` query
reports the same eight and no site outside that range, with a partial
function index.

| Caller | Selector | Target | Word |
| --- | --- | --- | --- |
| s2c `0x00E0` arm, `0x0058D00A` (call at `0x0058D016`) | packet dword `+0x10` | packet dword `+0x14` | 0 |
| s2c `0x00E1` arm, `0x0058D020` (call at `0x0058D02F`) | packet dword `+0x10` | packet dword `+0x14` | packet word `+0x18` |
| `0x0058CAD0`, used by the s2c `0x00DA` arm at `0x0058CFFA` | its argument | `E +0x88` | 0 |
| `0x0058CAF0`, same instructions as `0x0058CAD0` | its argument | `E +0x88` | 0 |
| `0x0058CB10`, same instructions as `0x0058CB40` | its first argument | its second argument | 0 |
| `0x0058CB30`, a bare jump like `0x0058CB60` | passed through | passed through | passed through |

The arm addresses are entries 16, 17 and 10 of the jump table at `0x0058D788`,
which the byte table at `0x0058D7E4` selects for the opcodes `0x00E0`,
`0x00E1` and `0x00DA` (`0x0058CD39..0x0058CD4E`). The callers of `0x0058CAF0`,
`0x0058CB10` and `0x0058CB30` were not traced here.
[`_runCharaSchedulerFromMidstream`](chara-presentation-natives.md#_runcharaschedulerfrommidstream)
records one route into `0x0058CAF0`.

Packet offsets are those of the linked action queue record. INFERRED: on the
receiver element the native with a tag 6 third cell is the local equivalent
of an s2c `0x00E0` and with any other third cell of an s2c `0x00E1`.
The record does not keep which of them built it. The native queues the record
and returns. It builds no packet.

The scheduler receives the receiver as the source and the target identity as
the one result row. The linked
[header line](../net/combat-result-element.md#header-line) record states that
a nonzero control word is used as a log text id for classes 6 to 10 at drain
time. What the scheduler does with the row target was not traced here.

## Leads for a server

These are leads from static reading. None was observed.

- A script placement is not mirrored into the element at the time of the
  call, and the element is what the range tests of
  [Target cycle and pick](../net/target-cycle-and-pick.md#range) and
  [push condition containment](../event/push-condition-containment.md) read.
  Until the next report event those tests use the old position.
- A script placement of a remote actor lasts only until the next s2c `0x00CF`
  for that actor. A standing actor that the server keeps refreshing with its
  old position walks back.
- A script placement of the local actor reaches the server as ordinary
  `0x00CA` reports with no marker that the move was scripted. A server that
  validates step length sees a jump.
- `_setDirection` posts record `0x25` with the element position. It runs the
  action queue call of that record and resets the move target of the actor as
  a side effect, as any placement does.
- The second vector of every `0x00CF` replaces the floating offset vector, so
  a script `_setFloatingOffset` holds only while the server sends a matching
  value.

## Open

- Whether `0x004D7980` delivers the record to the actor before it returns.
  The [record path](../actor/chara-look-at-consumers.md#record-path) names
  the object at `E +0x84` as the SceneModule whose slot 3 queues the packet
  for the scene thread pump, which points to a later delivery. The pump
  timing against the Lua slice was not read here.
- Which payload lane is vertical and the sense of a positive heading. The
  heading is passed as lane 1 of a zeroed vector to the actor, and the
  [second vector](../actor/remote-actor-auto-move.md#second-vector) record
  reads lane 1 as a height. No instruction read here names an axis.
- What reads `C +0x11F0`, the raw copy of the record `0x25` payload that
  keeps the heading in its fourth lane.
- Whether the second emit site of event `0x51` runs for every remote actor
  on every frame. Its gates were not read here, so the delay before a get
  reflects a set is not bounded.
- A sender inside the call trees of the record `0x24` and `0x25` actor cases.
  Only the calls named above were read.
- The callers of the wrappers `0x0058CB10` and `0x0058CB30`, and whether any
  indirect call reaches `0x0058C690`.
- The target of the tail jump at the end of `0x007A4C30` and the result of
  the virtual `+0x130` call in the record `0x25` case.
- Writers of `E +0x9C`, `E +0xB0` and `E +0xB3C` outside
  `0x00585000..0x00592000`, and writers that use a block copy, a computed
  address or a pointer to the field.
- The class of the receiver of the store at `0x00586BFF`.
- The table `0x0059DF90` searches, the content of the returned name and
  whether it is a place name. The meaning of the `0x00585D10` call that
  follows.
- What the scheduler does with the target identity in the result row, and
  whether a target with no element or no actor changes the run.
- The run-time result of the loads through a null element pointer in
  `0x0075F120`, `0x0075C3A0`, `0x0075C850`, `0x0075C440` and `0x0075C470`.
- Whether a script can call the setters on the local actor in a state where
  the report gates are closed, which would leave the server position stale.

## Reproduction

```text
llvm-objdump -d --no-show-raw-insn -M intel \
  --start-address=<decimal VA> --stop-address=<decimal VA> ffxivgame.exe
```

| Subject | Ranges |
| --- | --- |
| Registrars | `0x0073E9F0`, `0x0072E740`, `0x0074A4C0`, `0x0074A610`, `0x0074C1A0`, `0x0074FC00`, `0x0072FAF0`, each for `0xF0` bytes |
| Callbacks | `0x006E3C60..0x006E3DFC`, `0x006F9A30..0x006F9B10`, `0x006FA590..0x006FA5CF`, `0x006FD040..0x006FD13C`, `0x006E49A0..0x006E4B32` |
| Glue | `0x0075C230..0x0075C2D0`, `0x0075F120..0x0075F1AE`, `0x0075C3A0..0x0075C3B8`, `0x0075C440..0x0075C499`, `0x0075C850..0x0075C8C0` |
| Element | `0x004CFE30..0x004CFF31`, `0x004DD8B0..0x004DD92E`, `0x004D7980..0x004D7A10`, `0x00586740..0x00586747`, `0x00588360..0x005883BA`, `0x00586B8D..0x00586C76`, `0x005878A0..0x00587A7C`, `0x0058B366..0x0058B417`, `0x0058B8CB..0x0058B92A`, `0x0058C690..0x0058C71E`, `0x0058CAD0..0x0058CB65`, `0x0058CD21..0x0058CD55`, `0x0058CFFA..0x0058D039`, `0x0058E0C0..0x0058E2D0`, `0x0058E54E..0x0058E593`, `0x0058EF40..0x0058F0FC`, `0x0058F160..0x0058F1AF`, `0x0059DF90..0x0059E03C` |
| Actor | `0x00662FF9..0x00663074`, `0x0065CAE0..0x0065CC5D`, `0x007A7CC0..0x007A7D5B`, `0x007A4C30..0x007A4CBE`, `0x00667EC4..0x00667EE7` |
| Data | jump table `0x0058E6B0` (27 dwords), jump table `0x0058D788` and byte table `0x0058D7E4`, `0x00FE7EE0` (double), `0x012C4D20` (float), `0x00F62F48` and `0x00F62FE0` (doubles), `0x00F54F70` (float), `0x00FAA378` and `0x00FA705E` (bytes) |
