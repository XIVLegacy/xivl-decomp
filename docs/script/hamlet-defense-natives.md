# Hamlet defense natives and result payloads

`_waitForHamletDefenseScore` is registered on `DirectorBase` with an empty
argument list, an empty return list and a callback that is a bare `ret 4`. It
installs no resume checker and parks nothing. The two ranking natives,
`_countHamletSupplyRanking` and `_getHamletSupplyRanking`, are `AreaBase`
members whose contract is already tracked. This page records the wait native,
joins the tracked parser pages to the natives, and states how a position in a
received payload becomes a row number a native accepts.

## Input and method

Retail `ffxivgame.exe` 1.23b, 15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs. `.text`, `.rdata` and `.data` each have equal
RVA and file offset in the section table, so a file offset is
`VA - 0x00400000` for every address below.

Instructions were read with `llvm-objdump -d` over the PE. Immediate and
`rel32` references were found with zword `xrefs` and `callers` and repeated by
a Python scan of the PE bytes. Strings and type descriptor names were read
from the PE bytes with Python. Read-only `ghidra` CLI decompilation of
`0x006F97F0`, `0x006E58F0`, `0x007231A0` and `0x00721A20` was used as a lead
and checked against the listing. Class and vtable names come from
`config/ffxivgame.rtti.json` and `config/ffxivgame.vtable_slots.jsonl`. No
client was run.

STATIC is read from instructions or data. INFERRED joins STATIC items.
UNPROVED was looked for and not established.

## Verdict

| Claim | Tier |
| --- | --- |
| `_waitForHamletDefenseScore` is registered by `0x0073C120`, called once, at `0x007582D4` in `0x00758260`, slot 2 of the `DirectorBase` vtable `0x00FD5D6C` | STATIC |
| Its callback is `0x006DCB00`, whose whole body is `ret 4` | STATIC |
| Its declared argument list and return list are both empty | STATIC |
| The native never yields, so no packet or frame event resumes it | INFERRED |
| The tracked call site index has no entry for the native | STATIC for the index, UNPROVED for the client |
| `_countHamletSupplyRanking` and `_getHamletSupplyRanking` are `AreaBase` members read from `AreaBase+0x60` | STATIC, tracked elsewhere |
| A ranking tree node holds the converted record at node `+0x0C` | STATIC for the reads on both sides, INFERRED for the join |
| Ranking row `n` is the `n`th node in the client sort order, not the `n`th received record | STATIC for the sort, INFERRED for the displayed order |
| The score parser appends one row per selector byte, in payload order | STATIC |
| Score row `k` of `_getHamletDefenseScore` is the `k`th selector byte | INFERRED from the append order and the tracked getter |
| The score `Receive` does not read its second argument, and the score handler does not read its first stack argument | STATIC |
| The eight parser addresses are fed by s2c `0x01A6` and `0x01A8` only, apart from the sheet load helper `0x006F1450` | STATIC, tracked elsewhere |

## _waitForHamletDefenseScore

### Registration

STATIC. The name string `_waitForHamletDefenseScore` is at `0x00FD7338`. Its
one immediate reference is the `push` at `0x0073C209`, inside the registrar
`0x0073C120`. The registrar has one `rel32` caller, `0x007582D4`, in
`0x00758260`. That call is the fifth of five gated calls there, after
`0x0073BFD0`, `0x0073FC50`, `0x007570B0` and `0x00757200`
(`0x0075827C..0x007582D4`). The tracked
[DirectorBase hooks](../event/director-base-hooks.md) page identifies
`0x00758260` as the `DirectorBase` typed init slot.
`config/ffxivgame.vtable_slots.jsonl` lists it as slot 2 of the `DirectorBase`
vtable `0x00FD5D6C`.

The registrar follows the common shape described on
[restrict yield function](restrict-yield-function.md#the-native):

- It loads the callback `0x006DCB00` into `ESI` at `0x0073C157` and zero into
  `EDI` at `0x0073C15E`. The pair is pushed as the member pointer at
  `0x0073C18D..0x0073C18E`.
- It builds both type lists through `0x0072B440` (`0x0073C160` and
  `0x0073C177`). That builder reserves capacity 1 through `0x00582AA0` and
  appends no entry, as the
  [define class](define-class-repeat-definition.md) page records for the same
  routine. Both lists are empty, so which of the two is the return list does
  not matter here.
- It calls the wrapper `0x00726D50` at `0x0073C19A`, then installs the result
  under the name through `0x00CCCAD0` at `0x0073C239`.

The wrapper `0x00726D50` indexes a `0x58` byte functor (`0x00726DA0`) and
calls `0x00724F50` (`0x00726DD3`). `0x00724F50` copies the two lists to
functor `+0x14` and `+0x24` (`0x00724F7D..0x00724F9C`) and builds the holder
in place at the start of the functor through `0x0071E290` (`0x00724FEB`),
which stores the vtable `0x00FD5DF8`, the member pointer at `+0x08` and the
adjustment at `+0x0C` (`0x0071E2CD..0x0071E2D6`). The RTTI catalog names that
vtable `MemberFunctionHolder<DirectorBase, void (DirectorBase::*)(ExecuteParameters const&) const>`.

The holder's slot 1, `0x0071E300`, casts its first argument with
`__RTDynamicCast` (`0x009DA6CC`) from the descriptor at `0x01270B4C`
(`.?AVLuaControl@GameEngine@Lua@Component@@`) to the descriptor at
`0x012BF9C8` (`.?AVDirectorBase@Control@Client@Script@Lua@Application@@`). A
failed cast returns 0. Otherwise it calls the stored member with the cast
pointer plus the adjustment in `ECX` and one stack argument, and returns 1
(`0x0071E328..0x0071E337`).

### Callback

STATIC. The three bytes at `0x006DCB00` are `C2 04 00`, a `ret 4`. The bytes
that follow are `int3` padding up to the next routine at `0x006DCB10`. The
address has one reference in the PE, the immediate at `0x0073C157`, and no
`rel32` caller.

The callback therefore reads no argument, pushes no result and calls nothing.
It does not reach any of the checker install sites listed on
[restrict yield function](restrict-yield-function.md), which is how the other
wait natives park, for example
[`_waitForBgSchedulerFinished`](../resource/map-object-scheduler-wait.md).

| Item | Value |
| --- | --- |
| Receiver | A `DirectorBase` control |
| Arguments | None declared, none read |
| Results | None declared, none pushed |
| Parks on | Nothing |
| Resumed by | Not applicable |

INFERRED: a script that calls `director:_waitForHamletDefenseScore()` gets
control back in the same resume with no values, whether or not a score payload
has arrived. Arguments passed to it are not read by the callback. Whether the
call bridge rejects surplus arguments against the empty list was not traced.

### Script side

`xivl-client-scripts:lua/registry.json` lists a method
`_waitForHamletDefenseScore_inl` under `director/directorbaseclass_u`.
`xivl-client-scripts:lua/napi_index.json` has no entry for
`_waitForHamletDefenseScore`, and the call list for that script,
`xivl-client-scripts:lua/scripts/director/directorbaseclass_u.calls.json`,
records one native call, `_getPos`. The index therefore shows no call site,
but it also shows none for the other `_inl` methods of the same script, so it
does not establish that the `_inl` method leaves the native uncalled. The body
of the `_inl` method and its callers are not in the tracked data.

The Hamlet success path tests `_countHamletDefenseScore()` against nil before
it opens the score widget, as recorded on
[Hamlet PushEvent presentation](../actor/hamlet-push-event.md#hamlet-success-result).

INFERRED: for that test to pass, the score cache has to be filled before the
test runs, because a call of this native cannot hold the script until the
score arrives. See [Leads for a sender](#leads-for-a-sender).

## Ranking natives

The registrars, callbacks, receiver, arguments and the nine results of
`_getHamletSupplyRanking` are tracked in the
[player and world native contract](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/player-world-native-contract.md).
This binary agrees with that page at each locator checked here:

| Native | Name string | Registrar | Table call | Callback | Wrapper call |
| --- | --- | --- | --- | --- | --- |
| `_countHamletSupplyRanking` | `0x00FD7AF0`, pushed at `0x0074A309` | `0x0074A220` | `0x00753D9F` | `0x006F97C0`, loaded at `0x0074A257` | `0x0072CD40` at `0x0074A29A` |
| `_getHamletSupplyRanking` | `0x00FD7B0C`, pushed at `0x0074A459` | `0x0074A370` | `0x00753DB8` | `0x006F97F0`, loaded at `0x0074A3A7` | `0x0072CD40` at `0x0074A3EA` |

Neither callback has a direct call to `0x00CCD390`, `0x00CD2860` or
`0x00CCD560`, the checker install routines on
[restrict yield function](restrict-yield-function.md). Their callees were not
walked for one here. The contract records both natives as not yielding.

Two points are added to that contract.

STATIC for the builders, INFERRED for which list is which. Each registrar
builds two lists, and the one built first matches what the callback pushes.
`_countHamletSupplyRanking` builds its first list through `0x00728C20`
(`0x0074A260`), which appends registry index 0 (`0x00728C93..0x00728CA7`), and
its second through `0x0072B440` (`0x0074A277`), which is empty.
`_getHamletSupplyRanking` builds its second list through `0x00728C20`
(`0x0074A3C7`) and its first through `0x007437F0` (`0x0074A3B0`), which
reserves 9 entries (`0x00743836`) and
appends index 0 at positions 0 and 2 and index 3 at position 1
(`0x00743850..0x007438CB`). Positions 3 to 8 go through `0x00740D50`, whose
first arm appends index 3 for position 3. The registry order, with index 0 as
`int` and index 3 as `Sqex::Misc::Utf8String`, is in the
[widget native call contract](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/widget-native-call-contract.md).

STATIC for the reads, INFERRED for the join. The node offsets the getter
reads and the intermediate offsets the decoder `0x006DCB50` writes, listed on
[Hamlet result payloads](../net/hamlet-result-payloads.md#ranking-receiver-path),
differ by `0x0C`. The getter `0x006E58F0` reads the two strings at node
`+0x0C` and `+0x60` (`0x006E5971`, `0x006E599D`), the dwords at `+0xB4` and
`+0xB8` (`0x006E59C6`, `0x006E5959`), the word at `+0xBC` with `movsx`
(`0x006E59B0`), and the bytes at `+0xBE` with `movzx` and `+0xBF`
(`0x006E5984`, `0x006E59DB`). These are the decoder's intermediate `+0x00`,
`+0x54`, `+0xA8`, `+0xAC`, `+0xB0`, `+0xB2` and `+0xB3`
(`0x006DCB8A..0x006DCBDE`). The converted record is therefore taken to be the
element stored at node `+0x0C`. The node copy inside the insertion helper
`0x007214B0` was not read here.

## From payload position to row number

### Ranking, s2c 0x01A6

The row layout, with offsets and widths, is in
[`hamlet_wire_contract.json`](https://github.com/XIVLegacy/xivl-client-structs/blob/main/manifests/hamlet_wire_contract.json):
twenty records of `0x4C` bytes. The sort is on
[Hamlet result payloads](../net/hamlet-result-payloads.md#row-order).

STATIC. A record's position in the payload does not survive. The refill
`0x006EDFF0` walks the twenty positions in order and inserts each record with
a nonzero first dword into an ordered tree. `_getHamletSupplyRanking(n)`
subtracts 1 (`0x006F98BB`) and steps that many nodes from the leftmost one.
Row `n` is therefore the record ranked `n`th by the client comparator among
the records that were inserted. `_countHamletSupplyRanking()` returns the tree
element count, which is the number of inserted records, not twenty and not the
number of nonzero records when two compare equal.

INFERRED: a sender cannot place a record at a chosen rank by its payload
position. Rank follows the dword at record `+0x04` descending, then the dword
at `+0x00` ascending, then the name.

### Score, s2c 0x01A8

The payload layout is in the same manifest. The parser is on
[Hamlet result payloads](../net/hamlet-result-payloads.md#score-receiver-path).

STATIC. `0x006F1480` reserves `0x80` rows of 12 bytes through `0x00721A20`
(`0x006F1498..0x006F149F`) and appends exactly one row per loop pass through
`0x007231A0` (`0x006F152F`). The loop index starts at 0, rises by 1 per pass
and the loop ends at the first zero selector (`0x006F14B4..0x006F14B6`,
`0x006F1534..0x006F153D`). No branch between the selector test and the
append skips the append. The row appended on pass `i` comes from the selector
byte at payload `+0x05 + i` and the factor byte at `+0x85 + i`.

INFERRED: the
[player and world native contract](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/player-world-native-contract.md)
has `_getHamletDefenseScore(k)` subtract 1 and index these rows, so score row
`k` comes from the selector byte at payload `+0x05 + (k - 1)` and the factor byte at `+0x85 + (k - 1)`.

The three dwords of a row are stored at `0x006F1511`, `0x006F1527` and
`0x006F152B`: the computed points, the selected key vector word sign extended
by `movsx edx, di` (`0x006F151D`), and the factor byte zero extended
(`0x006F1515`). The number of rows appended is the number of selectors before
the first zero, at most `0x80`. The reservation `0x00721A20` multiplies its
argument by 12 (`0x00721A81..0x00721A86`) and the append `0x007231A0` advances
the end pointer by `0x0C` (`0x00723207`).

STATIC. The points multiply at `0x006F1501..0x006F150B` uses `jbe` after a
`test cl, cl`, so every nonzero factor byte multiplies and the factor is
treated as unsigned by the `movzx` at `0x006F1508`.

## Receivers behind the parser addresses

Each address reaches the network through one `LuaActorImpl` dispatch cell. The
opcode of each cell is tracked on
[actor pre-bind state](../actor/actor-pre-bind-state.md#queued-and-replayed)
and in the manifest above. The cells were confirmed here from the vtable
`0x00FDFB2C` (slot 82 holds `0x0075A7C0`, slot 83 holds `0x0075A870`) and
their calls. Each receiver constructor has one more `rel32` caller
(`0x0076296A` for `0x0089CDB0`, `0x00762A2A` for `0x0089CEA0`), which
allocates the receiver on the heap. The tracked page gives that route as the
queue that is replayed through the bound implementation at bind. Its call of
`Receive` was not walked here.

| Address | What it is | Reached from | Opcode |
| --- | --- | --- | --- |
| `0x006F3310` | Ranking state handler | `HamletSupplyRankingReceiver::Receive` `0x0089CE70` at `0x0089CE94`, run by cell `0x0075A7C0` at `0x0075A824` | `0x01A6` |
| `0x006EDFF0` | Ranking refill | `0x006F3310` at `0x006F3378` | `0x01A6` |
| `0x006DCB50` | Ranking record decoder | `0x006EDFF0` at `0x006EE06A` | `0x01A6` |
| `0x006F2210` | Score state handler | `HamletDefenseScoreReceiver::Receive` `0x0089E420` at `0x0089E43C`, run by cell `0x0075A870` at `0x0075A8D4` | `0x01A8` |
| `0x006F2290` | The call instruction inside `0x006F2210` that enters the score parser | Same | `0x01A8` |
| `0x006F1480` | Score parser | `0x006F2210` at `0x006F2290` | `0x01A8` |
| `0x006F14B0` | The selector read at the loop head inside `0x006F1480` | Same | `0x01A8` |
| `0x006F1450` | Key vector append helper | The sheet walk `0x0076A9C0` at `0x0076B116`. No receiver calls it. | None |

STATIC. Both cells pass the same two arguments to `Receive`: the address of
cell object `+0x04` first and the dword at cell object `+0x08` second
(`0x0075A818..0x0075A81F`, `0x0075A8C8..0x0075A8CF`). The ranking `Receive`
casts the second with `__RTDynamicCast` from the descriptor at `0x01270964`
(`.?AVActorBase@Control@Client@Script@Lua@Application@@`) to the descriptor at
`0x012C2A6C` (`.?AVAreaBase@Control@Client@Script@Lua@Application@@`)
(`0x0089CE70..0x0089CE86`). The score `Receive` `0x0089E420` never reads the
second. It calls `0x00CC7510` with the first in `ECX` (`0x0089E428..0x0089E42A`),
takes `ECX` for the handler from the result through three loads
(`0x0089E42F..0x0089E434`), and pushes the receiver `+0x08` and then the same
first argument (`0x0089E437..0x0089E43B`). The handler `0x006F2210` returns
with `ret 8` and reads only its second stack argument, the receiver `+0x08`,
at `0x006F2283`. Its first is never read. It stores the new object at
`ECX+0x154` (`0x006F228A`). Neighbouring pages name `0x00CC7510` as the engine
root accessor.

## Leads for a sender

These are INFERRED from the items above and were not run.

- `_waitForHamletDefenseScore` gives a script no way to wait for `0x01A8`. A
  script that tests `_countHamletDefenseScore()` for nil sees whatever the
  cache holds at that moment. A `0x01A8` sent after the event that runs the
  test arrives too late for it.
- The score lands on the object reached through `0x00CC7510`, whichever
  actor the `0x01A8` was addressed to. Addressing it to a director does not put the
  score on the director that owns the wait native.
- Ranking order is the client's. Sending records in rank order with tied
  points does not fix their order, and two records equal on points, the first
  dword and the name collapse to one row.
- A selector of zero inside the score list ends the list. Selectors after it
  are not read.

## Open

- What the call bridge does with an argument or a result count that does not
  match an empty declared list was not traced. The claim that surplus
  arguments are harmless is not made.
- The object that `0x0089E420` resolves from the engine root is taken as the
  local player from the tracked native contract. The three loads at
  `0x0089E42F..0x0089E434` were not walked to a class here.
- Positions 4 to 8 of the `_getHamletSupplyRanking` return list go through
  `0x0073E4E0` and later arms that were not decoded. The callback pushes ints
  or nils there.
- No client script call of `_waitForHamletDefenseScore` was found in the
  tracked index. Does `_waitForHamletDefenseScore_inl` in
  `director/directorbaseclass_u` call the native, and what calls that method?
  A call from a script outside that index, or a server RunEventFunction
  request that names the method, is not excluded.
- Do the callees of the two ranking callbacks reach a checker install
  routine? Only their direct calls were checked.
- Does the replay of a queued `0x01A6` or `0x01A8` receiver enter `Receive`
  with the same two arguments as the direct cell call?
- Whether an earlier client build gave the callback a body is outside this
  binary.
- The effect of `_getHamletSupplyRanking` with a row number past the count, or
  with no ranking object, is the invalid parameter route recorded in the
  tracked contract. Its run-time outcome was not run.
- The mapping from a score selector to a row of `hamletDefScore` stays
  unresolved, as on the result payload page.
