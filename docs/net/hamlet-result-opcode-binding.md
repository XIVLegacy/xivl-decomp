# Hamlet result receivers: opcode binding and row labels

`HamletSupplyRankingReceiver` is fed by s2c `0x01A6` and
`HamletDefenseScoreReceiver` by s2c `0x01A8`, and by nothing else. This page
walks each link of that binding from the receiver constructor back to the
opcode word, names the Zone Down callback slot of each opcode, and labels the
decoded ranking and score values by the native result and the script argument
that consume them. It closes the three items left open on
[Hamlet result payload parsers](hamlet-result-payloads.md#unresolved-boundaries).
The decode arithmetic and the native contracts are not repeated here.

## Input and method

Retail `ffxivgame.exe` 1.23b, 15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VAs. `.text`, `.rdata` and `.data` have equal RVA
and file offset, so a file offset is `VA - 0x00400000` for every address below
except the globals `0x0134B75C` and `0x0134B768`. Those lie in the zero-filled
tail of `.data`, past its raw size `0xBF000`, and have no file bytes.

Instructions were read with `llvm-objdump -d` over the PE. Jump table bytes,
vtable words and the sheet name literal were read from the PE bytes with
Python. `rel32` callers and 4-byte immediate references were found by a Python
scan of the whole file, which does not see computed or virtual transfers. Class
and vtable names come from `config/ffxivgame.rtti.json` and
`config/ffxivgame.vtable_slots.jsonl`. No client was run.

STATIC is read from instructions or data at the cited address. INFERRED joins
STATIC items, and the join is stated. UNPROVED was looked for and not
established. "Tracked" marks a fact owned by another page, which is linked.

## Verdict

| Claim | Tier |
| --- | --- |
| The live route of `0x01A6` is switch `0x004DC690` -> `0x004DCFFF` -> element slot 9 -> `0x004D8860` case `0x004D8B90` -> thunk `0x00575240` -> actor implementation slot 82 | STATIC. The step from slot 9 to `0x004D8860` is per element class and is read here for `CharaElement` only |
| The live route of `0x01A8` is the same with case `0x004D8BA8`, thunk `0x00575250` and slot 83 | STATIC |
| Each of the two cases is selected by one opcode only | STATIC |
| Every `rel32` link from the case down to the state handler has only the callers listed under [Closure](#closure), so no other opcode reaches either receiver through direct calls | STATIC for the scan, INFERRED for the closure |
| The Zone Down callback slots are 161 for `0x01A6` and 163 for `0x01A8`, and both slot bodies in the `ZoneProtoDownDummyCallback` vtable are `ret 0xC` | STATIC |
| A `CharaElement` whose `0x004D8830` test returns 0 discards both opcodes | STATIC |
| The bind replay enters `Receive` with the two values that the `LuaActorImpl` constructor stores at `+0x04` and `+0x08`, the fields the direct cell call passes | STATIC |
| The nine declared results of `_getHamletSupplyRanking` are int, Utf8String, int, Utf8String and five ints | STATIC |
| Ranking record offsets `+0x04`, `+0x08`, `+0x4A`, `+0x28`, `+0x48` and `+0x00` become results 1, 2, 3, 4, 5 and 9 | STATIC for the getter and the decoder, INFERRED for the join through the node, whose copy was not read |
| Results 6, 7 and 8 never carry a payload value | STATIC |
| Score selector `n` picks the `n`th row key that the sheet walk retained, in increasing key order | STATIC for both sides, INFERRED for the join |
| Selector `n` is row key `n` of `hamletDefScore` | UNPROVED, it holds only if the row keys are `1..N` with no gap |
| The factor byte is unsigned, and factors 0 and 1 give the same points | STATIC |

## Opcode binding

### The Zone Down callback slot

STATIC. The callback dispatcher `0x00DBFD10` reads the opcode word at message
`+0x02` (`0x00DBFD1B`), subtracts 1 and indexes the byte table `0x00DC1274`
and the target table `0x00DC0F5C`, as
[opcode handling bounds](opcode-handling-bounds.md#zone-down) records.

| Opcode | Byte cell | Value | Target cell | Target | Callback call | Slot | Vtable cell | Slot body |
| --- | --- | ---: | --- | --- | --- | ---: | --- | --- |
| `0x01A6` | `0x00DC1419` | 159 | `0x00DC11D8` | `0x00DC0BCA` | `call [vtable+0x284]` at `0x00DC0BD0..0x00DC0BDC` | 161 | `0x01128DD0` | `0x00DB8EE0`, bytes `C2 0C 00` |
| `0x01A8` | `0x00DC141B` | 161 | `0x00DC11E0` | `0x00DC0BFA` | `call [vtable+0x28C]` at `0x00DC0C00..0x00DC0C0C` | 163 | `0x01128DD8` | `0x00DB8F00`, bytes `C2 0C 00` |

The vtable cells are in `0x01128B4C`, which the RTTI catalog names
`Application::Network::ZoneClient::ZoneProtoDownDummyCallback`. Values 159 and
161 each occur once in the byte table, at the cells above. Both callback
bodies return at once, so the callback slot names the opcode and does no work.
[Zone Down callback implementers](zone-down-callback-implementers.md) owns the
question of other implementers.

### The live route

STATIC. The receive switch `0x004DC690` takes the high range at
`0x004DCFE3..0x004DCFF8`: it subtracts `0x0143`, reads a byte from
`0x004DD5B4` and jumps through `0x004DD4F8`. The cells for `0x01A6` and
`0x01A8` are `0x004DD617` and `0x004DD619`. Both hold 1, and target cell 1
(`0x004DD4FC`) is `0x004DCFFF`. That path looks up the element through
`0x004D9910` and calls its slot 9 (`0x004DD005..0x004DD01A`), as
[receive dispatcher ranges](receive-dispatch-ranges.md#element-routed-opcodes)
records.

The element routine that carries the two cases is `0x004D8860`. It subtracts
`0xCC` from the opcode (`0x004D88C4`, an add of `0xFFFFFF34`), reads a byte
from `0x004D8C24` and jumps through `0x004D8BC0`.

| Opcode | Byte cell | Value | Target cell | Case | Thunk call | Thunk | Implementation slot |
| --- | --- | ---: | --- | --- | --- | --- | --- |
| `0x01A6` | `0x004D8CFE` | 22 | `0x004D8C18` | `0x004D8B90` | `0x004D8B9E` | `0x00575240` | `+0x148`, slot 82 |
| `0x01A8` | `0x004D8D00` | 23 | `0x004D8C1C` | `0x004D8BA8` | `0x004D8BB6` | `0x00575250` | `+0x14C`, slot 83 |

Values 22 and 23 each occur once in the 221-byte table, at the cells above.
Each case loads element `+0x80`, returns with no effect when it is null, and
passes message `+0x10` as the one stack argument (`0x004D8B90..0x004D8B9E`,
`0x004D8BA8..0x004D8BB6`). Each thunk loads the implementation pointer from
the holder and jumps through its vtable (`0x00575240..0x0057524A`,
`0x00575250..0x0057525A`). The pre-gate at the head of `0x004D8860` and the
set of element classes that reach it are on
[s2c 0x0138, 0x018E and 0x0192 element consumers](s2c-0138-018e-0192-element-consumers.md#admission-by-element-class).

The implementation cells are:

| Slot | `LuaActorImpl` cell | Body | `NullActorImpl` cell | Body |
| ---: | --- | --- | --- | --- |
| 82 | `0x00FDFC74` | `0x0075A7C0` | `0x00FE03F4` | `0x00762920` |
| 83 | `0x00FDFC78` | `0x0075A870` | `0x00FE03F8` | `0x007629E0` |

`0x0075A7C0` builds the ranking receiver on its frame through `0x0089CDB0`
(`0x0075A808`), calls `Receive` `0x0089CE70` (`0x0075A824`) and destroys it
(`0x0075A838`). `0x0075A870` does the same with `0x0089CEA0`
(`0x0075A8B8`) and `0x0089E420` (`0x0075A8D4`). The constructors store the
vtables `0x01057324` (`0x0089CDEB`) and `0x01057330` (`0x0089CEDB`). Slot 1 of
each vtable is the `Receive` routine (`0x01057328`, `0x01057334`).

### Closure

STATIC for the scan. Each link below has exactly the callers listed. No
address in the left column appears as a 4-byte immediate anywhere in the file
except the vtable cells named above.

| Routine | `rel32` callers |
| --- | --- |
| Thunk `0x00575240` | `0x004D8B9E` |
| Thunk `0x00575250` | `0x004D8BB6` |
| Ranking constructor `0x0089CDB0` | `0x0075A808`, `0x0076296A` |
| Score constructor `0x0089CEA0` | `0x0075A8B8`, `0x00762A2A` |
| Ranking `Receive` `0x0089CE70` | `0x0075A824` |
| Score `Receive` `0x0089E420` | `0x0075A8D4` |
| Ranking state handler `0x006F3310` | `0x0089CE94` |
| Score state handler `0x006F2210` | `0x0089E43C` |

INFERRED: `0x01A6` is the only opcode that builds a
`HamletSupplyRankingReceiver` and `0x01A8` the only one that builds a
`HamletDefenseScoreReceiver`. The join is the single opcode per case, the
single caller per thunk and the two cells per slot. A virtual call of slot 82
or 83 from a site other than the two thunks is not excluded by a byte scan,
see [Open](#open).

### CharaElement admission

STATIC. `0x0058CCA0` is slot 9 (cell `0x00FA7C74`) of the vtable `0x00FA7C50`,
which the RTTI catalog names `Application::Main::Element::Chara::CharaElement`.
It calls `0x004D8830` first (`0x0058CCE5`).

- When it returns nonzero, opcodes above `0x0134` go to the selector at
  `0x0058D330`, which subtracts `0x0135` and compares with `0x72`. `0x01A6`
  reads byte cell `0x0058DA05`, value 24, whose target cell `0x0058D990` holds
  `0x0058D675`. `0x01A8` is above the bound and takes the same default. Both
  therefore reach the call of `0x004D8860` at `0x0058D678`.
- When it returns 0, opcodes above `0x0134` go to `0x0058CD55`, which subtracts
  `0x0137` and compares with `0x69`. Both opcodes are above the bound and jump
  to the exit `0x0058D67D`. Neither is queued.

INFERRED: a `0x01A6` or `0x01A8` addressed to a `CharaElement` while that test
returns 0 is lost. The meaning of the test is owned by the page linked above.

### Before bind and the replay

STATIC. The `NullActorImpl` cells allocate the receiver on the heap, `0x5F8`
bytes for ranking (`0x00762946`) and `0x110` bytes for score (`0x00762A06`),
construct it (`0x0076296A`, `0x00762A2A`) and hand it to `0x007945A0` with the
queue at implementation `+0x20` in `ECX` (`0x007629A1..0x007629A9`,
`0x00762A61..0x00762A69`).

The bind routine `0x0076C8D0` drains that queue through `0x00794480`
(`0x0076CA0B..0x0076CA10`). It pushes its second stack argument, loaded at
`0x0076C9FA`, then the address of implementation `+0x04`. `0x00794480` calls
slot 1 of each queued receiver with the address first and that argument second
(`0x00794509..0x0079451A`) and then destroys the receiver through slot 0
(`0x0079455F..0x00794567`).

The direct cells pass the address of implementation `+0x04` first and the
dword at implementation `+0x08` second (`0x0075A818..0x0075A81F`,
`0x0075A8C8..0x0075A8CF`). After the drain the bind routine passes the same
two values to the constructor `0x00759510` (`0x0076CA2F..0x0076CA33`), which
stores the `LuaActorImpl` vtable `0x00FDFB2C`, copies the dword at the first
value into `+0x04` and stores the second at `+0x08`
(`0x00759549..0x0075955D`). The replay therefore enters `Receive` with the
second argument that a later direct call reads from `+0x08`, and with a first
argument that addresses the dword later copied to `+0x04`. That the second
value is the script control is tracked on the page linked below, not read
here. This answers the replay question left open on
[Hamlet defense natives](../script/hamlet-defense-natives.md#open). The rest
of the drain is on [actor work apply gate](actor-work-apply-gate.md#replay-at-bind).

## Ranking: payload offset to result position

### Declared result types

STATIC. The list builder `0x007437F0`, called once from `0x0074A3B0`, reserves
nine entries (`0x00743836`) and loops positions 0 to 8
(`0x00743850..0x007438E7`). Each arm fetches the type registry through
`0x00CCA210` and appends one registry entry through `0x0078DD00`. Registry
index 0 is the entry at registry vector `+0x00` and index 3 the entry at
`+0x0C`.

| Position | Arm | Position test | Registry index |
| ---: | --- | --- | ---: |
| 0 | `0x0074389A` in `0x007437F0` | `0x00743850` | 0 |
| 1 | `0x00743859` in `0x007437F0` | `0x00743854` | 3 |
| 2 | `0x0074389A` in `0x007437F0` | `0x00743895` | 0 |
| 3 | `0x00740D59` in `0x00740D50` | `0x00740D54` | 3 |
| 4 | `0x0073E4E9` in `0x0073E4E0` | `0x0073E4E4` | 0 |
| 5 | `0x0072CFA9` in `0x0072CFA0` | `0x0072CFA4` | 0 |
| 6 | `0x0072CF49` in `0x0072CF40` | `0x0072CF44` | 0 |
| 7 | `0x0072CEAB` in `0x0072CEA0` | `0x0072CEA4` | 0 |
| 8 | `0x0072CEF1` in `0x0072CEA0` | `0x0072CEEC` | 0 |

The arms chain by tail jump: `0x007438DC` calls `0x00740D50`, which jumps to
`0x0073E4E0` (`0x00740DA8`), then `0x0072CFA0` (`0x0073E534`), `0x0072CF40`
(`0x0072CFF4`) and `0x0072CEA0` (`0x0072CF94`). Each of `0x00740D50` and
`0x0073E4E0` has one `rel32` reference. The registry order, with index 0 as
`int` and index 3 as `Sqex::Misc::Utf8String`, is in the
[widget native call contract](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/widget-native-call-contract.md).
Positions 4 to 8 are therefore five ints, which closes the item left open on
[Hamlet defense natives](../script/hamlet-defense-natives.md#open).

### Pushed values

STATIC. The callback `0x006F97F0` passes the row number minus 1
(`0x006F98BB`) and six output addresses to the getter `0x006E58F0`
(`0x006F989A..0x006F98D3`), stores the returned byte (`0x006F98DF`) and then
pushes nine values in order. The getter fills each output from one node
offset, and the comparator inside `0x007214B0` reads the stored element at
node `+0x0C` with the decoder's intermediate offsets
(`0x007214E0..0x007214FB`: element `+0xAC` against node `+0xB8`, then `+0xA8`
through a pointer to node `+0x0C`). The record offset column follows from the
decoder `0x006DCB50` (`0x006DCB84..0x006DCBDE`).

| Result | Push site | Pusher | Getter write | Node offset | Record offset | Width as read |
| ---: | --- | --- | --- | --- | --- | --- |
| 1 | `0x006F98E9` | `0x00584F70` int | `0x006E5959..0x006E5962` | `+0xB8` | `+0x04` | dword |
| 2 | `0x006F98FE` | `0x007487C0` string | `0x006E596E..0x006E5975` | `+0x0C` | `+0x08` | string |
| 3 | `0x006F9910` | `0x00584F70` int | `0x006E5984..0x006E598E` | `+0xBE` | `+0x4A` | byte, zero extended |
| 4 | `0x006F9928` | `0x007487C0` string | `0x006E599A..0x006E59A1` | `+0x60` | `+0x28` | string |
| 5 | `0x006F993A` | `0x00584F70` int | `0x006E59B0..0x006E59BA` | `+0xBC` | `+0x48` | word, sign extended |
| 6 | `0x006F994C` | `0x00584F70` int | none | none | none | frame dword zeroed at `0x006F98C3` |
| 7 | `0x006F995E` | `0x00584F70` int | none | none | none | frame dword zeroed at `0x006F98C7` |
| 8 | `0x006F9970` | `0x00584F70` int | none | none | none | frame dword zeroed at `0x006F98CB` |
| 9 | `0x006F99D6` | `0x00584F70` int | `0x006E59C6..0x006E59CF` | `+0xB4` | `+0x00` | dword |

The returned byte is node `+0xBF` (`0x006E59DB`), which the decoder sets from
the first byte of the second string (`0x006DCBD8..0x006DCBDE`). When it is 0
the callback makes five calls of `0x00748920` for results 4 to 8
(`0x006F997C..0x006F99C4`) and then pushes result 9 as above. The decoder does
not read record byte `+0x4B`. The pusher roles (`0x00584F70` int, `0x007487C0`
string, `0x00748920` nil) are tracked on the
[player and world native contract](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/player-world-native-contract.md)
and were not re-read here. The join from node offset to record offset is
INFERRED: it assumes the node at `+0x0C` holds a copy of the element that the
decoder fills, see [Open](#open).

### Labels by consumer

The script side is not in this binary. The labels below are the ones the
tracked
[`hamlet_wire_contract.json`](https://github.com/XIVLegacy/xivl-client-structs/blob/main/manifests/hamlet_wire_contract.json)
and `xivl-client-scripts:docs/hamlet-supply-ui-contract.md` give for
`HamletDefenseRankingWidget.setRankingList`, joined here to the offsets above.
INFERRED for the join, tracked for the script use.

| Record offset | Result | Script consumer | Label |
| --- | ---: | --- | --- |
| `+0x04` | 1 | `setRankingListItem` | Points shown in the row |
| `+0x08` | 2 | `setRankingListItem` | Player name |
| `+0x4A` | 3 | `setRankingListItem` | Grand Company icon selector |
| `+0x28` | 4 | nil test, then `setRankingListItem` | Linkshell name. An empty string turns results 4 to 8 into nil |
| `+0x48` | 5 | `DesktopWidget.getLinkshellIconID` | Linkshell icon input |
| none | 6, 7, 8 | none recorded | Constant 0, or nil with result 4 |
| `+0x00` | 9 | none recorded | No script label. In native code it is the skip test (`0x006EE060`) and the second sort key |
| `+0x4B` | none | none | Not read by the decoder `0x006DCB50` |

The displayed rank is the row index of the loop, which follows the client sort
on [Hamlet result payloads](hamlet-result-payloads.md#row-order), not the
position of the record in the payload.

## Score: selector to row

### Vector position to sheet row

STATIC. The one caller of the append helper `0x006F1450` is `0x0076B116`, in
the sheet walk inside `0x0076A9C0`. The walk opens the sheet named by the
literal at `0x00FD8624`, `hamletDefScore` (`0x0076AFDD..0x0076B005`), and takes
a vector of dwords from sheet slot `+0x38` (`0x0076B03A..0x0076B043`). It
reads that vector two dwords at a time (`0x0076B12D`). For each pair it runs a
key from the first dword up to the first plus the second minus 1
(`0x0076B085`, `0x0076B0B9..0x0076B0C0`, `0x0076B126..0x0076B12B`).

For each key:

1. A key that is not greater than the last retained key, held at state
   `+0x20`, is skipped. The compare is signed (`0x0076B0D4..0x0076B0D7`).
2. The row is fetched through sheet slot `+0x18` with the key as its argument
   (`0x0076B0D9..0x0076B0E3`). A null row ends the whole walk
   (`0x0076B0E7..0x0076B0E9`).
3. The key becomes the last retained key (`0x0076B0F3`).
4. Row slot `+0x08` is called with argument 0, its result goes through
   `0x00C9A480`, and a word is read from the returned address with zero
   extension (`0x0076B0FB..0x0076B10A`).
5. `0x006F1450` is called with the key and that word (`0x0076B114..0x0076B116`).
   It stores the word in the map `0x0134B75C` under the key
   (`0x006F1455..0x006F1468`) and appends the key to the vector `0x0134B768`
   through `0x00725E50` (`0x006F146B..0x006F1471`). That routine copies one
   word, so the vector keeps the low 16 bits of the key
   (`0x00725E7E..0x00725E87`).

The parser indexes the vector as 16-bit words with the selector minus 1
(`0x006F14BC..0x006F14E3`) and reads the mapped word with sign extension
(`0x006F1503`).

INFERRED from the two sides:

- Vector position `p`, counted from 0, holds the row key that the walk
  retained at step `p`. The retained keys are strictly increasing.
- Selector `n` therefore names the `n`th retained key. It is a rank among the
  row keys, not the key.
- The base points of that row are the word that step 4 reads. That step 4
  reads column 0 of the row is INFERRED from the argument 0. The accessor
  bodies were not walked.
- A selector above the number of retained keys takes the invalid parameter
  route `0x009D22B4` (`0x006F14D5..0x006F14D9`).

UNPROVED: that selector `n` is the row with key `n`. That holds only if the
sheet's key ranges start at 1 and leave no gap. The ranges are run-time sheet
data, and the decoded rows of `csv/hamletDefScore.csv` (75 data rows in
`xivl-client-data:manifests/tables.json`) are not an input of this page. A reader
with the decoded sheet can settle it from the key column alone: sort the keys
ascending, and selector `n` is the `n`th.

### Labels by consumer

STATIC for the stores, tracked for the natives and the script. The parser
appends one row of three dwords per selector, in payload order
([Hamlet defense natives](../script/hamlet-defense-natives.md#score-s2c-0x01a8)).
`xivl-client-scripts:docs/hamlet-supply-ui-contract.md` records how
`HamletDefenseScoreWidget.initAsk` uses the three results of
`_getHamletDefenseScore(k)`.

| Payload source for row `k` | Row dword | Store | Result | Script consumer |
| --- | --- | --- | ---: | --- |
| Map word of the selected key, times the factor rule below | computed points | `0x006F1511` | 1 | `setListProperty(..., "point", points)` |
| Selector byte `+0x05 + (k - 1)`, through the key vector | row key, sign extended from 16 bits at `0x006F151D` | `0x006F1527` | 2 | `setListText(..., "bonus", 13019, category, factor)`, as `category` |
| Factor byte `+0x85 + (k - 1)` | factor, zero extended at `0x006F1515` | `0x006F152B` | 3 | the same call, as `factor` |

INFERRED: the value the widget formats as the category is the sheet row key,
not the selector byte. The two differ unless the keys are `1..N`.

### Factor rule

STATIC. `0x006F1501` is `test cl, cl` on the factor byte, `0x006F1503` loads
the mapped word with `movsx`, and `0x006F1506` is `jbe` to the add at
`0x006F150E`. `test` clears the carry flag, so the branch is taken only when
the byte is 0. Otherwise `0x006F1508` zero extends the byte and `0x006F150B`
multiplies with `imul eax, ecx`.

| Factor byte | Points added |
| --- | --- |
| `0x00` | the signed base word, unchanged |
| `0x01` | the same value |
| `0x02..0xFF` | the signed base word times 2 to 255 |

The factor is unsigned: `0x80..0xFF` multiply by 128 to 255 and never negate.
The sign of the product comes from the base word alone. The factor stored in
the row is the raw byte (`0x006F1515`), so factors 0 and 1 give equal points
and different third results. The rule is also stated on
[Hamlet defense natives](../script/hamlet-defense-natives.md#score-s2c-0x01a8).

## Leads for a sender

INFERRED from the items above. None was run.

- The Zone Down callback slot of each opcode is an empty stub. All work is
  done on the element route, so the target actor id in the message header
  selects the element and decides whether the packet is applied.
- `0x01A6` has to reach an actor whose script control casts to `AreaBase`. The
  cast result is used with no null test, as
  [Hamlet result payloads](hamlet-result-payloads.md#row-order) records.
- Both opcodes are dropped by a `CharaElement` while its `0x004D8830` test
  returns 0, and by any element whose `+0x80` is null.
- Sent before the actor is bound, either opcode is queued and applied at bind.
- A score selector is a rank among the sheet row keys. A sender that writes
  the row key into the selector byte is correct only if the keys are `1..N`.
- A factor byte of 0 does not zero the row. To show a multiplier of 1 the
  sender has a choice of 0 or 1 with the same points and a different displayed
  factor.

## Follow-up for xivl-opcodes

`xivl-opcodes:opcodes.json` already has rows for `0x01A6` and `0x01A8` with
the receiver class and the `LuaActorImpl` slot. This page implies no new row.
It adds these facts that the two rows could carry:

- Zone Down callback slot 161 for `0x01A6` and 163 for `0x01A8`, both stubs.
- Element case `0x004D8B90` for `0x01A6` and `0x004D8BA8` for `0x01A8` in
  `0x004D8860`.
- For `0x01A8`, the selector is a rank in increasing row key order and the
  factor is an unsigned byte where 0 leaves the base points unchanged.
- For `0x01A6`, record `+0x00` is returned as result 9 and has no script
  consumer recorded.

## Reproduction

```
llvm-objdump -d --x86-asm-syntax=intel --start-address=0x00DBFD10 --stop-address=0x00DBFD3C ffxivgame.exe
llvm-objdump -d --x86-asm-syntax=intel --start-address=0x004DCFE3 --stop-address=0x004DD021 ffxivgame.exe
llvm-objdump -d --x86-asm-syntax=intel --start-address=0x004D8860 --stop-address=0x004D8BC0 ffxivgame.exe
llvm-objdump -d --x86-asm-syntax=intel --start-address=0x00575240 --stop-address=0x0057525C ffxivgame.exe
llvm-objdump -d --x86-asm-syntax=intel --start-address=0x0058CCA0 --stop-address=0x0058CD71 ffxivgame.exe
llvm-objdump -d --x86-asm-syntax=intel --start-address=0x00762920 --stop-address=0x00762A98 ffxivgame.exe
llvm-objdump -d --x86-asm-syntax=intel --start-address=0x00794480 --stop-address=0x0079459F ffxivgame.exe
llvm-objdump -d --x86-asm-syntax=intel --start-address=0x0076C9F6 --stop-address=0x0076CA38 ffxivgame.exe
llvm-objdump -d --x86-asm-syntax=intel --start-address=0x00759510 --stop-address=0x00759560 ffxivgame.exe
llvm-objdump -d --x86-asm-syntax=intel --start-address=0x00725E50 --stop-address=0x00725E91 ffxivgame.exe
llvm-objdump -d --x86-asm-syntax=intel --start-address=0x007437F0 --stop-address=0x00743904 ffxivgame.exe
llvm-objdump -d --x86-asm-syntax=intel --start-address=0x0072CEA0 --stop-address=0x0072CFF9 ffxivgame.exe
llvm-objdump -d --x86-asm-syntax=intel --start-address=0x006F97F0 --stop-address=0x006F9A2C ffxivgame.exe
llvm-objdump -d --x86-asm-syntax=intel --start-address=0x006E58F0 --stop-address=0x006E59EA ffxivgame.exe
llvm-objdump -d --x86-asm-syntax=intel --start-address=0x0076AFD4 --stop-address=0x0076B13E ffxivgame.exe
llvm-objdump -d --x86-asm-syntax=intel --start-address=0x006F14B0 --stop-address=0x006F1543 ffxivgame.exe
```

The table cells are single bytes or little-endian dwords at
`VA - 0x00400000` in the file.

## Open

- Do the row keys of `hamletDefScore` run `1..N` with no gap? This decides
  whether a selector equals a row key. It needs the decoded sheet, not the
  executable.
- The accessors in step 4 of the sheet walk (row slot `+0x08`, `0x00C9A480`)
  were not walked, so the column that supplies the base word is INFERRED.
- `0x0076A9C0` has one `rel32` caller, `0x005789F8`. When that call runs
  relative to the first `0x01A8`, and whether the vector can still be empty
  when a score arrives, were not traced.
- A byte scan finds two more thunks that jump through `+0x148` and `+0x14C`,
  `0x0071E420` and `0x0071E430`, referenced as immediates at `0x007338D8` and
  `0x00729118`. They dispatch on `ECX` itself, not through a holder. Their
  receiver class was not traced, so that they belong to a different vtable is
  INFERRED from the shape. Virtual calls of slots 82 and 83 through a register
  other than the scanned forms are not excluded.
- Which element class holds an actor whose control is an `AreaBase`, and so
  which slot 9 routine a `0x01A6` passes through, was not traced.
- The node copy inside `0x007214B0` was read only through its comparator. The
  allocation and copy of the element into node `+0x0C` were not read.
- Results 6, 7 and 8 of `_getHamletSupplyRanking` have a declared type and a
  constant value. Whether an earlier build filled them is outside this binary.
- No script use of result 9 is recorded in the tracked contract. The script
  body is not an input of this page, so a use outside `setRankingListItem` is
  not excluded.
- Which slot 9 routine an element class other than `CharaElement` supplies
  for `0x01A6` and `0x01A8`, and whether it reaches `0x004D8860`, was not read
  here. The linked admission table lists the classes.
- The initial value of the last retained key at state `+0x20` was not read. If
  it is 0, a row key of 0 is never retained.
