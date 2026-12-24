# Player achievement titles

The player title selector belongs to `StatusWidget`. The main menu opens
`StatusWidget` for entry 0 and `EquipWidget` for entry 1. Separate status and
equipment shortcuts follow the same split. `StatusWidget` opens
`AchievementTitleListWidget` from `Button_ChangeAchieve`.
Sources: `xivl-client-scripts:lua/scripts/widget/mainmenuwidget.lua:420`,
`xivl-client-scripts:lua/scripts/widget/desktopwidget_connector.lua:3915`,
and `xivl-client-scripts:lua/scripts/widget/statuswidget.lua:3736`.

The client keeps the selected title separately from the available-title set.
Selecting a list entry changes the local selected-title field immediately and
builds a c2s `0x0134` request. Selecting entry 0 clears the selected title by
using title ID 0. Achievement availability is derived from achievement state
and the retail achievement sheet.

## Evidence and method

The executable is retail 1.23b `ffxivgame.exe`, 15,996,808 bytes, image base
`0x00400000`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
All native addresses below are VAs. Ghidra instruction listings supplied
function boundaries and search leads. The cited native instructions and
function-pointer entries were checked against file-backed PE bytes using
pefile 2024.8.26 and Capstone 5.0.7. STATIC denotes those observations or
the recovered Lua and CSV contents. INFERRED marks an interpretation.

Lua identity is defined by the `relativePath` entries in
`xivl-client-scripts:manifests/scripts.json`, extraction `2012.09.19.0001`.
The scripts cited here were checked against their canonical LF SHA-256 and
byte counts. The CSV identities are the matching rows in
`xivl-client-data:manifests/tables.json`:

| CSV | SHA-256 |
|---|---|
| `achievement.csv` | `3aecdc3005619b76c813318b12ba7e9b38588d0e3007811d43668a307a68243f` |
| `xtx_achievement.csv` | `149f932d206dfb21dd271bd64c6028ead8ec4d3eb2adcc4258947863b05c85b5` |
| `xtx_title.csv` | `490c6346ed541f78e50e78f087f8a4b01975bee7648359f6acd25ac5ca94f1e4` |
| `xtx__text_ui.csv` | `23762a422118d99c4144a48b3495c52511b1b1b865e4fc50fdc61a973e3c6ece` |

## Selected title and Lua API dispatch

STATIC: the selected title is a dword at Lua control `PlayerBase+0xE8`.
The constructor `0x006ED720` initializes it to zero. The initializer
`0x006F0220` copies a dword from its input `+0x48` into this field at
`0x006F0254`. `_getAchievementTitle` reads it through callback
`0x00706D70`, registered by `0x0074F620`. The s2c `0x019D` receiver
`0x0089C5F0` writes the same field on the actor selected by the message actor
ID. The [profile accessor finding](../event/player-profile-work-accessors.md)
owns the receive dispatch and getter details.

The N-API catalog's `0x00753F90` PlayerBase registry address is not the setter
callback. The concrete title APIs are:

| API | Registration | Callback | MyPlayer virtual implementation |
|---|---|---|---|
| `_setAchievementTitle` | `0x007349B0` | `0x0071E570`, vtable `+0x19C` | `0x006E6360` |
| `_countEnableAchievementTitle` | `0x00734B00` | `0x0071E580`, vtable `+0x1A0` | `0x00705B30` |
| `_getEnableAchievementTitle` | `0x00729B60` | `0x0071E590`, vtable `+0x1A4` | `0x00705B60` |
| `_hasAchievementTitle` | `0x00729CB0` | `0x0071E5A0`, vtable `+0x1A8` | `0x00705BD0` |

STATIC: these four slots in `PlayerBase` vtable `0x00FD5E04` point to the
bare `ret 4` at `0x00776340`. `MyPlayer` vtable `0x00FD785C` overrides them
with the implementations above. Thus the meaningful availability and setter
paths described here belong to the local player.
Sources: `config/ffxivgame.rtti.json`, the `PlayerBase` and `MyPlayer` rows;
`config/ffxivgame.vtable_slots.jsonl`, slots 103-106; and the native VAs above.

## Available-title storage and ordering

STATIC: `MyPlayer+0x114` points to an achievement state allocation of
`0xAC` bytes. Its construction is visible at `0x006F3598-0x006F35FC`, with
constructor `0x006F2F60`. The relevant fields are:

| Offset from achievement state | Observed use |
|---|---|
| `+0x00..+0x7F` | 1024 achievement-completion bits |
| `+0x90` | Ordered tree of nonzero available title IDs |
| `+0x94` | Tree header pointer |
| `+0x98` | Number of title entries |

`_countEnableAchievementTitle` returns state `+0x98`. The indexed getter
subtracts one from its Lua integer argument at `0x00705BA0`, then calls
`0x006E14C0`. That helper begins at the tree's first node and advances through
`0x00420630`, returning node `+0x0C`. The insertion helper `0x007213F0`
compares signed title IDs, rejects equal entries and inserts through
`0x0077E820`. That allocator increments tree `+8` at `0x0077E8B3`.
Therefore list positions are one-based, unique and ascending by signed title
ID, rather than achievement receipt order or localized title text.
The getter does not clamp an invalid index. Its iterator validation can reach
the assertion helper `0x009D22B4`.

STATIC: actor-dispatch opcode `0x019A` selects byte-map entry 12 at
`0x0058D994+(0x019A-0x0135)` and target `0x0058D59D`. That arm forwards
the application data after the incoming `+0x10` header through `0x005751A0`,
which selects implementation vtable `+0x120`, slot 72. `NullActorImpl`
vtable `0x00FE02AC` supplies `0x0076CFC0`. That function obtains the pending
initializer object through `0x0076A3F0` and passes the source range
`[payload, payload+0x80)` to byte-vector assignment helper `0x007846F0`
at object `+0x24`. The vector therefore holds 128 application bytes.
The production `LuaActorImpl` slot 72 at `0x0075A490` is a bare `ret 4`.

The [pending command record input](../input/chara-selection-producers.md#pending-native-command-record-input)
records the initializer object's handoff through `0x00774AD0` to the
initializer callback and `0x006E0150`, which selects the supplied control's
slot 30. With the `MyPlayer` table installed, that slot is `0x006F3420`.
It passes the pending object and newly constructed achievement state to
`0x0075D3B0` at `0x006F35FC`. This is a conditional static owner handoff;
it does not establish the installed implementation or selected object history
for a particular captured packet.

Initialization passes the byte vector at initializer object `+0x24`
through `0x0075D3B0` to `0x006EDB70`. It reads each source byte from bit 7
down to bit 0. The resulting ordinal is mapped to an achievement ID by
`0x0057ABB0`. The function has separate category/master-achievement handling
before it builds the available-title set. For an admitted title achievement,
it looks up the title ID in global map `0x0134B578` and inserts a nonzero
result into state `+0x90` at `0x006EDE45-0x006EDE4B`.

An individual achievement notification uses actor-dispatch opcode `0x019E`:
byte-map entry 16 selects `0x0058D5ED`, which forwards payload `+0x10`
through `0x005751F0` and implementation slot 76. `LuaActorImpl` supplies
`0x0075A5B0`, which takes the first application dword and constructs
receiver `0x0089C6D0`. That receiver reaches
`MyPlayer` handler `0x00704430`. That handler passes the received integer to
`0x006EDEE0` through state `+0x114`. `0x006EDEE0` maps the achievement ID
through `0x0070AB40` and sets the corresponding completion bit. If native
predicate `0x0070F580` admits the achievement, it obtains a nonzero title
through `0x006E72B0` and inserts it in the same title tree. The helper does
not select the newly available title.

STATIC: the global achievement-to-title map comes from the sheet named
`achievement` at `0x0076ADE1`. The loader reads sheet column 3 at
`0x0076AF0F-0x0076AF1E` and passes the value, with the achievement row ID, to
`0x006F0F70` at `0x0076AF95`. That helper stores a nonzero value in map
`0x0134B578`. The column label is zero-based: the row ID precedes column 0 in
`xivl-client-data:csv/achievement.csv`.

### Complete title-linked achievement map

STATIC: [the complete map](../../config/achievement_title_map.json) accounts for
all 208 `achievement.csv` rows whose logical column 3 is nonzero. The loader's
nonzero store at `0x006F0F75-0x006F0F88` applies when it visits each such row.
The native whitelist `0x0070F580` separately admits 105 rows for available-title
insertion and rejects 103. Those 103 remain nonzero sheet-to-title links. They
are not rejected by the loader. These are static store and admission rules,
not an observation that a particular client loaded the rows or awarded titles.

Every one of the 208 rows has its own proven ordinal in the 1024-bit completion
state. For example, achievement rows 197 and 198 give title IDs 200 and 201.
Rows 390, 391 and 392 give 400, 401 and 402. Their completion-bit ordinals are
18, 19, 146, 147 and 148 respectively. Each direct ordinal was recovered from
`0x0070AB40` and checked by passing that ordinal independently to `0x0057ABB0`,
which returned the original achievement ID. A native result of zero alone is
insufficient: ordinal 0 belongs to achievement 100, while the forward helper's
default path at `0x0070BCB1` also returns zero. No direct ordinal in this map
remains unresolved.

The separate `_hasAchievementTitle` parent join is retained for every input.
All 103 non-whitelisted rows map through `0x0070F910` to a whitelisted row with
the same column-3 title. Their parent ordinals were derived and inverse-checked
using the parent IDs, independently of the inputs' direct ordinals. For example:

| Input achievement | Own completion ordinal | Predicate parent | Parent completion ordinal |
|---|---|---|---|
| 106 | 6 | 197 | 18 |
| 279 | 129 | 392 | 148 |

The 105 whitelisted inputs return zero from `0x0070F910`. Their parent records
use `status: no_parent`, `achievement_id: null` and `completion: null`. That
zero means no predicate parent, not an absent direct completion bit. Direct
records use `status: proven` only after the inverse join succeeds. The tool
represents out-of-range results or inverse mismatches explicitly and refuses
to publish a complete map containing them. The native whitelist does not
establish server award criteria.

[The generator](../../tools/build_achievement_title_map.py) authenticates the
executable and CSV against the identities above. It decodes file-backed PE32
instructions with Capstone 5.0.7 and evaluates only the read-only integer
operations, branches and lookup-table reads needed by these four helpers:

| Mapping | Entry VA | Code end, exclusive | Lookup area end, exclusive |
|---|---|---|---|
| Achievement to own ordinal | `0x0070AB40` | `0x0070BCB4` | `0x0070DBB0` |
| Ordinal to achievement | `0x0057ABB0` | `0x0057BD28` | `0x0057CD28` |
| Available-title whitelist | `0x0070F580` | `0x0070F640` | `0x0070F910` |
| Predicate parent achievement | `0x0070F910` | `0x0070FCA8` | `0x007101E0` |

The coverage is every selected input's decoded path, including table-selected
blocks outside the entry's generated function listing. In particular, the
28-byte listing at `0x0070AB40` is only the dispatcher. Its jump table at
`0x0070BCB4` selects return blocks beyond that listing. The generator follows
those targets rather than treating the listing's size as the helper's semantic
boundary. All instruction fetches and table reads must remain within the
listed helper bounds, and all reads must map to file-backed PE sections.
Rows are ordered by achievement ID only for deterministic output. Sheet order,
reward points and iteration position do not supply an ordinal. The artifact
retains source hashes, helper bounds and result-return VAs, not executable bytes
or decompiled bodies.

Run the reproduction from the repository root with explicit input paths and
Capstone 5.0.7 installed:

```powershell
python tools/build_achievement_title_map.py `
    --exe "<retail-1.23b-ffxivgame.exe>" `
    --achievement-csv "<decoded-achievement.csv>" `
    --check config/achievement_title_map.json
python tools/test_achievement_title_map.py
```

Replace `--check` with `--output` to write a regenerated artifact. `--check`
compares the deterministic ASCII JSON bytes and writes nothing. The focused
asset-free checks enforce complete coverage, source pins, known ordinals,
separate direct/parent joins, loader-store qualification, invalid-input
refusal and output drift detection. They establish the artifact contract.
Recomputing with the pinned inputs establishes this static derivation, not
client execution, runtime update timing or server behavior.

### Complete achievement completion ordinals

STATIC: [the completion ordinal artifact](../../config/achievement_completion_ordinals.json)
accounts for all 746 unique IDs in `achievement.csv`, including rows without
titles. It derives 741 unique ordinals below 1024. Every proven row retains
the native forward result, its return VA, and the independently evaluated
inverse achievement ID and return VA. Its 208 title-linked records agree
exactly with the direct completion records in the title map above.

Rows 1107, 1108, 1109, 1110 and 1221 remain unproven. Each reaches the forward
default return at VA `0x0070BCB3`, producing zero. Evaluating inverse ordinal
0 returns achievement 100 at VA `0x0057ABCB`. Each of these five rows therefore
has `status: unproven_inverse_mismatch` and `ordinal: null`, while retaining
both native results. Achievement 100 legitimately owns ordinal 0. A null
ordinal does not establish that the row cannot be completed or awarded by
the server.

[The generator](../../tools/build_achievement_completion_ordinals.py) reuses
the title generator's bounded native evaluator. The forward helper starts
at VA `0x0070AB40`, with its jump table at `0x0070BCB4`. The inverse starts at
VA `0x0057ABB0`, with 1024 pointer entries at `0x0057BD28`. The exclusive code
and lookup bounds are listed in the helper table above. For a proven ordinal,
the internal state uses the dword at byte offset `4 * (ordinal // 32)`, mask
`1 << (ordinal % 32)`. The writer at `0x006EDF04-0x006EDF17` and reader at
`0x006EDEC0-0x006EDECD` use that layout. In this little-endian PE32 process,
the equivalent state byte is `ordinal // 8`, mask `1 << (ordinal % 8)`,
within the first `0x80` bytes pointed to by `MyPlayer+0x114`. Incoming
initializer bytes instead use `0x80 >> (ordinal % 8)`, as shown at
`0x006EDBC1-0x006EDBCF` and `0x006EDCDD-0x006EDCEB`. Neither CSV position,
reward points nor title eligibility supplies the ordinal.

The artifact pins the binary and sheet bytes, the sheet source
`xivl-client-data:csv/achievement.csv` and its manifest at revision
`492c0e2701747bf63e91cb7ce419e9743f63c3f5`, and the title artifact used for
agreement checking. It also records a digest of the complete sorted sheet ID
set, so asset-free validation detects a substituted ID as well as missing or
duplicate rows. Run from the repository root with Capstone 5.0.7 installed:

```powershell
python tools/build_achievement_completion_ordinals.py `
    --exe "<retail-1.23b-ffxivgame.exe>" `
    --achievement-csv "<decoded-achievement.csv>" `
    --check config/achievement_completion_ordinals.json
python tools/test_achievement_completion_ordinals.py
```

`--output` writes the deterministic ASCII JSON instead. `--check` requires
byte-identical output and writes nothing. The integrity helper and focused
tests require neither retail assets nor Capstone. They check complete sheet
coverage, unique in-range ordinals, explicit unproven records and title-subset
agreement. Only recomputation with the pinned retail inputs establishes the
static native derivation. It does not execute the client or establish server
award criteria.

### Initializer category and master rule

STATIC: [the parent table](../../config/achievement_initializer_rule.json) holds
the result of category-parent helper `0x0057ED40` for every id. The helper
accepts ids `0x65` up to but excluding `0x65 + 0x7BE`, dispatches through the
pointer table at `0x0057EDA4`, and returns signed `-1` at `0x0057ED9D` for any
other id and for ids the table leaves unparented. The generator
[`tools/build_achievement_initializer_rule.py`](../../tools/build_achievement_initializer_rule.py)
evaluates it with the bounded evaluator of the title map generator. Every
returned parent is a master id, no master id has a parent, and the table holds
729 parented ids. Every proven `achievement.csv` id except the 12 masters has a
parent.

STATIC: initializer `0x006EDB70` takes the 128-byte vector of the 0x019A
message. It visits each set bit in byte order, most significant bit first,
which yields the ordinal `8 * byte_index + bit_index`, and maps it to an
achievement id through `0x0057ABB0`. The 283 ordinals no achievement owns map
to 0. The master ids are 100, 200, 400, 500, 600, 700, 900, 1000, 1200, 1300,
1400 and 1500. The function makes two passes over the vector:

| Pass | Entry | Rule for each set incoming bit |
|---|---|---|
| 1 | `0x006EDB70` | A master id sets its completion bit in the state, at the ordinal as dword `ordinal / 32`, mask `1 << (ordinal % 32)` (`0x006EDC39`). Every other id is skipped |
| 2 | `0x006EDC91` | A master id goes straight to the title step. Any other id takes the parent `0x0057ED40` at `0x006EDD72` |

STATIC: in pass 2 a non-master id with parent `-1` is skipped, so it neither
sets a bit nor reaches the title step. A non-master with a parent maps the
parent through `0x0070AB40`. If that master's bit is set in the state, which
only pass 1 can have done, the id's own completion bit is set. The id reaches
the title step whether or not the bit was set. The title step calls whitelist
`0x0070F580` and, for an admitted id, looks the id up in map `0x0134B578`.
It inserts a nonzero result in the title tree through `0x007213F0`
(`0x006EDE45-0x006EDE4B`). The initializer selects no title. An ordinal at or
above 1024 reaches `0x006B4AF0`, and a parent ordinal at or above 1024 returns
from the function through the same call.

INFERRED: the incoming bit order is the reverse of the state bit order of the
writer `0x006EDEE0`, as the ordinal section above records. The artifact
establishes the parent table and the master set. It does not establish which
bits a server sends.

### Unmapped rows and native alternatives

INFERRED: rows 1107, 1108, 1109, 1110 and 1221 are unused development
definitions. Their incomplete text, exclusion from normal lists and receive
callbacks, and missing native ordinals support that interpretation.
Historical server use remains unknown.

STATIC: all five definitions have title and item rewards 0 and icon value 1.
The 1107-1110 definitions are identical apart from their IDs. Row 1221 differs
only in its point value, 5 rather than 1. The localized rows retain:

| Achievement IDs | English name / description | Other retained text |
|---|---|---|
| 1107, 1108, 1109 | `x` / `x` | Japanese fields empty; French fields contain spaces |
| 1110 | `x` / `x` | Japanese objective names three cities' worker achievements; French objective specifies 500 local levequests |
| 1221 | empty / empty | Japanese name and description repeat a label translated as `Moonfire Faire spats A` |

Sources: `xivl-client-data:csv/achievement.csv` and
`xivl-client-data:csv/xtx_achievement.csv`, rows 1107-1110 and 1221, with the
manifest identities above. The Japanese objective for 1110 does not itself
state 500. That number comes from its French description. The meaning of
1221's label is a translation; interpreting it as a development label is an
inference.

Column 4 is an icon value. Loader `0x0076A9C0` reads it at `0x0076AF67`,
then passes it to `0x006F0F70`, which stores it in map `0x0134B5A8` at
`0x006F101E-0x006F1028`. `_getAchievementSheetDataIcon` reaches that map
through implementation `0x00705D70` and helper `0x006E7430`. Localized names
and descriptions instead use the achievement ID as their text row key.
Sources: `xivl-client-scripts:lua/scripts/widget/achievementlistwidget.lua:924`,
and `xivl-client-data:csv/xtx__text_ui.csv`, rows 12015-12016.

STATIC: the alternative native paths give the following results for every one
of the five inputs. Capstone 5.0.7 evaluation of file-backed helper instructions
and lookup tables used the pinned executable above.

| Path | Native evidence | Result |
|---|---|---|
| Initialization | `0x006EDBDB` and `0x006EDCFB` call inverse `0x0057ABB0` | None of its 1024 inputs returns a target ID, so later category/master handling cannot recover one |
| Category parent | `0x0057ED40`, return `0x0057EDA0` | Signed `-1`; no category parent |
| Title/item parents | `0x0070F910`, return `0x0070FCA4`; `0x007101E0`, return `0x0071033F` | Both 0; no parent bit lookup |
| Category item lists | Count `0x0070DBB0`, item `0x0070DC60` | All valid indices across the 12 enumerated categories and three selector branches exclude the five IDs |
| Detail rate lists | Count `0x007107F0`, return `0x007108CE` | Count 0; detail widget hides before listing criteria |
| Direct completion/rate query | `0x00705AB1` and `0x00705F63` call the same forward mapper | Tests achievement 100's bit 0; no independent target state |

The initializer's master set is
`{100,200,400,500,600,700,900,1000,1200,1300,1400,1500}`, selected at
`0x006EDBE3-0x006EDC37`. None is a target ID. Its parent handling starts
from an inverse result and calls `0x0057ED40` at `0x006EDD72`; it does not
select a second ID-to-ordinal map. The separate query handler `0x005794C0`
also uses the same inverse helper at `0x0057977C` and `0x005797F3`.
The detail widget's zero-count return is at
`xivl-client-scripts:lua/scripts/widget/achievementdetailwidget.lua:172`.

The notification path has an important ordering constraint. Handler
`0x00704430` calls writer `0x006EDEE0` at `0x0070446C` before filtering the
ID. The writer maps each target to zero and sets bit 0 at `0x006EDF17`.
Subsequent recent/list predicate `0x0057CE20` and master predicate
`0x0057CD30` both return false in AL for every target. This prevents recent-list
insertion and branches from `0x00704489` to `0x00704673` before Lua callback
`_onReceiveAchievementId` at `0x0070451D-0x0070454D`. The recent predicate's
full EAX is nonzero for these inputs; only AL is the Boolean result.

Lua's generic popup can consume an explicitly supplied ID without a list or
placeholder-text check, but the normal native receive path above does not
dispatch these five IDs to it. Sources:
`xivl-client-scripts:lua/scripts/chara/player/playerbaseclass.lua:2962`,
`xivl-client-scripts:lua/scripts/widget/desktopwidget_connector.lua:24967`,
and `xivl-client-scripts:lua/scripts/widget/achievementpopupwidget.lua:52`.

No independent completion ordinal emerged from these initialization,
notification, query, parent or UI-list paths. This is bounded static coverage;
arbitrary indirect accesses and other message handlers were not exhaustively
established. The five artifact records retain null ordinals. Placeholder intent
and historical awardability do not justify assigning them bit 0 or another
guessed ordinal.

### Popup admission, defer branch and latest vector

STATIC: `0x0057CE20` subtracts 0x65 from its argument and, for a result of
at most 0x7BD, jumps through the 1982-entry table at `0x0057CE3C`. Entry
target `0x0057CE35` returns AL 1 and `0x0057CE38` (and every argument outside
the table) returns AL 0. The table holds 591 entries that target
`0x0057CE35` and 1391 that target `0x0057CE38`. The accepted ids are
101-118, 201-295, 401-412, 501-511, 601-648, 701-811, 901-914,
1001-1106, 1201-1220, 1222-1226, 1301-1310, 1401-1406, 1501-1565, 2001,
2006, 2011 and 2016-2082. None of the twelve master ids that `0x0057CD30`
accepts (100, 200, 400, 500, 600, 700, 900, 1000, 1200, 1300, 1400, 1500)
is in the table. Rows 1107, 1108, 1109, 1110 and 1221 are not accepted
either (1221 is the one gap inside 1201-1226). The table
was read from the PE of the pinned `ffxivgame.exe` with Python and
cross-checked against the decompilation of `0x0057CE20`.

STATIC: `0x00704430` (the `AchievementIdReceiver` handler) runs these steps
in order for the dword it receives:

1. `0x006EDEE0` (the earn writer) on the state at `+0x114`.
2. Return unless `0x0057CE20` or `0x0057CD30` accepts the id.
3. Load the dword at self `+0xF8` and call `0x00892FE0`, which returns
   whether the dword at that object `+8` is nonzero. When it is nonzero, the
   id is appended to the vector at self `+0x118` through `0x00723C60` and the
   handler returns, with no Lua call. See [the word that
   defers](#the-word-that-defers).
4. Otherwise return when `0x0057CD30` accepts the id.
5. Otherwise call Lua `_onReceiveAchievementId` on the receiver with two
   arguments: the id through `0x00585020` and one cell built at
   `0x00704512` from the byte 0 that `0x00704509` stores at stack `+0x17`
   through `0x00748BF0`, which stores tag 2 (Boolean, see
   `xivl-client-structs:docs/door-initialization-native-contract.md`,
   tag 2 reads) through `0x00583E30`. The second argument is therefore
   `false`.

The popup call therefore happens at once exactly for the ids `0x0057CE20`
accepts, with `unlockFlag == false`, when step 3 does not defer. Deferred ids
are drained as described below.

### The word that defers

STATIC. The MyPlayer `+0xF8` dword holds an object pointer. `0x006E34D7` stores
there the object built by `0x00895F50` and deletes the previous one through its
virtual destructor. `0x00892FE0` returns whether that object's dword `+8` is
nonzero. The object is the PlayerManager of
[command admission state](command-admission-state.md) and the
[NpcSay window chain](../event/npcsay-window-chain.md),
and `+8` is its active Block record. The handler `0x00704430` therefore defers
exactly while a Block record is active.

STATIC. The vector at MyPlayer `+0x118` (begin `+0x11C`, end `+0x120`) is
zeroed by the MyPlayer constructor at `0x006F91CB..0x006F91D7`, which installs
vftable `0x00FD785C` at `0x006F9177`.

### The drain

STATIC. `0x00703970` is the cleanup routine already named in
[notice widget lifetime](../event/notice-widget-lifetime.md). Its tail (`0x00703A91..0x00703F41`)
drains the MyPlayer vector. The scan finds five rel32 callers. All five sit
behind a test that Block record byte `+0x21` is nonzero.

| Call site | Function | Record vtable slot |
| --- | --- | --- |
| `0x00893CE4` | `0x00893C80` | `ExecutionClientSideBlockEvent` slot 1 |
| `0x00893D4A` | `0x00893D00` | `ExecutionClientSideBlockEvent` slot 2 |
| `0x00893E51` | `0x00893DE0` | `ExecutionServerSideBlockEvent` slot 1 |
| `0x00893EBA` | `0x00893E70` | `ExecutionServerSideBlockEvent` slot 2 |
| `0x00893C6C` | `0x00893C10` | no reference to this function found |

`+0x21` is set when the record's activation has run (`0x008962C0` client,
`0x00892F60` server; [command admission state](command-admission-state.md)). A record that
ends with `+0x21` zero does not drain. The ids then stay in the vector until a
later drain.

When the vector is not empty:

1. Choose one id (`0x00703AE0..0x00703B95`). The first id in the vector that is
   one of 100, 200, 400, 500, 600, 700, 900, 1000, 1200, 1300, 1400, 1500 is
   chosen with a flag byte of 1. When there is none, the first id is chosen with
   a flag byte of 0. These twelve values are the set of `0x0057CD30`.
2. Walk the whole vector (`0x00703BC3..0x00703EF4`). For each element equal to
   the chosen id, call Lua `_onReceiveAchievementId(id, flag)` (name string
   `0x00FD4B08`, flag cell built by `0x00748BF0` from the flag byte).
3. In the same walk, for each element that is not one of the twelve ids, call
   `0x00771F50` with actor id `0x5FF80001`, category `0x20`, row `0xCF1C` (53020)
   and the id as the argument (`0x00703E2B..0x00703E6A`).
4. Erase the vector (`0x00703EF9..0x00703F41`).

So the `unlockFlag` argument is `true` only for a deferred master id. At most
one popup call is made per drain, apart from duplicate entries of the chosen id.

### The immediate path also sends the row

STATIC. `0x00771F50` is the CharaBase log sink of
[sendLog sink chain](sendlog-sink-chain.md). The arguments here are the MyPlayer
object, category `0x20`, a handle built from `0x5FF80001`, text row `0xCF1C`
and a parameter list built from the id. BL-06 of the
[battle log line path](../resource/battle-log-line-path.md) shows the same handle value used with this sink.

For an accepted id that is not deferred and not one of the twelve,
`0x00704430` calls `_onReceiveAchievementId(id, false)` and then, at
`0x007045DC..0x00704625`, makes the same `0x00771F50` call with actor
`0x5FF80001` and row `0xCF1C`. A master id that is not deferred returns at
`0x007044C1` with no call and no row.

| Id | Block record active | Lua call | Row 53020 |
| --- | --- | --- | --- |
| accept set | no | now, `false` | now |
| master | no | none | none |
| accept set | yes | at drain, only if chosen, `false` | at drain |
| master | yes | at drain, only if chosen (first master), `true` | none |

INFERRED: `0x5FF80001` is the world master actor, so the call adds a
`worldMaster` row 53020 line with the achievement id to the log. UNKNOWN: the
text of row 53020 (not read here) and what category `0x20` selects.

UNKNOWN: how often a Block record ends with `+0x21` zero, or is destroyed
without slot 1 or 2, while ids are waiting.

### The 0x019B vector

STATIC: the actor dispatch for `0x019B` selects byte-map entry 13 at
`0x0058D994+(0x019B-0x0135)` and jump-table cell `0x0058D964` (table base
`0x0058D930`), target `0x0058D5B1`. That arm forwards the application data
after the incoming `+0x10` header through `0x005751B0`, which selects
implementation vtable `+0x124`, slot 73. `LuaActorImpl` slot 73 is
`0x0075A4A0`, a bare `ret 4`. `NullActorImpl` slot 73 is `0x0076CFF0`, which
obtains the pending initializer object through `0x0076A3F0` and assigns the
range `[payload, payload+0x20)` to the vector at object `+0x34` through
`0x00784760`. The vector therefore holds 32 application bytes, eight
dwords. `0x0075D3B0` passes it to `0x006EEA70` at `0x0075D3E8` when its
element count is nonzero (after the `0x006EDB70` call for the `+0x24`
vector), and `0x006EEA70` adds 0x80 to the achievement state and jumps to the
vector assignment `0x00722C70`. The dword vector at state `+0x84` through
`+0x88` that the `0x006EDEE0` shift writes (the eight entry recent list, shifted by
`0x006EDEE0` when `0x0057CE20` accepts the id, see
`xivl-client-structs:docs/player-misc-native-contract.md`, "Achievement state and title") is therefore replaced by the eight
dwords of the latest `0x019B` payload during initialization.

### `_hasAchievementTitle` argument boundary

STATIC: `0x00705BD0` first maps its numeric input through `0x0070F910`.
A zero result returns false. Otherwise it maps the result with `0x0070AB40`
and tests a completion bit. The mapping is not a title-ID lookup:
`0x0070F910(106)` returns achievement 197, and
`0x0070F910(279)` returns achievement 392. Both source/target pairs have the
same column-3 title in `achievement.csv`. There are 103 such non-whitelisted
rows with title values, and all map to a row with the same title value.
In contrast `0x0070F910(200)` returns zero even though title row 200 exists.
No recovered Lua callsite uses `_hasAchievementTitle` outside its generated
wrapper. Its argument must not be documented as an available title ID merely
from the API name.

## Achievement point message

This section rests on ghidra-cli listings.

STATIC: the attribution of s2c `0x019C` to `AchievementPointReceiver`, the
point total at achievement state `+0xA8` and the reset on a negative value are
in the
[trophy group native contract](https://github.com/XIVLegacy/xivl-client-structs/blob/main/docs/trophy-group-native-contract.md).
The `LuaActorImpl` receive slot `0x0075A4B0` reads only the application dword
`+0x00` (`0x0075A4DA`), and no instruction on the path reads `+0x04`. It builds
the receiver (`0x0089C460`), applies it (`0x0089C510`) and destroys it
(`0x0075A4E1` to `0x0075A50B`). The apply path calls no Lua callback and
notifies no widget. A script reads the value through `_getAchievementPoint`.
The indexed shipped caller is `widget/achievementlistwidget` line 769
(`xivl-client-scripts:lua/napi_index.json`).

The `NullActorImpl` receive slot `0x0076D010` also reads only `+0x00`. With its
byte `+0x50` nonzero it queues a receiver (`0x0076D05E`, `0x007945A0`).
Otherwise it stores the dword at `+0x44` of the record that `0x0076A3F0`
returns (`0x0076D0B9` to `0x0076D0C0`).

`0x0089C526` casts the target to `MyPlayer`, and `0x0089C532` to `0x0089C534`
use the result with no null test. `0x006E2DD0` reads `+0x114` of it. INFERRED:
a message that reaches this receiver for another existing actor faults. An
unknown actor id is dropped earlier by the shared route (`0x004DD00A`). No run
was made.

## Earn notification and selected-title order

The achievement state update above precedes the handler's filtered Lua
callback. The recovered `_onReceiveAchievementId` forwards to static widget
24 and `AchievementPopupWidget.setAchivement`, which asynchronously loads
the achievement row. If `unlockFlag == false`, the item reward is zero and
the title reward is nonzero, the popup uses UI row 12012 with the title ID
and an explicit `isFemale()` selector. It then updates list properties,
starts its timer and shows the widget. The callback and popup bodies do not
call the selected-title setter. Sources:
`xivl-client-scripts:lua/scripts/chara/player/playerbaseclass.lua:2962`,
`xivl-client-scripts:lua/scripts/widget/desktopwidget_connector.lua:24967`, and
`xivl-client-scripts:lua/scripts/widget/achievementpopupwidget.lua:52-64,67-263`.

A separate NPC event, `PopulaceAchievement.eventReward`, supplies
`worldMaster:say(self,14,A1,A3)` when A2 is not exactly true, then finishes
the talk turn. Its text source is `populaceAchievement`, so row 14 is the
title-award sentence. The conditional native message path preserves A1/A3
as the achievement/title row keys when both take integer-capture paths,
with message category literal 40. No inspected source orders this NPC
event against receipt of `0x019E` or `0x019D`, or establishes its server
recipient set. The complete row, argument, source-identity and callback
contracts are owned by
`xivl-client-data:docs/title-earn-message-rows.md`, "Title-award sentence"
and "Achievement popup fragment". These text consumers do not turn an
available title into a selected one.

## List selection, clearing and preview

STATIC: `AchievementTitleListWidget.init` reads the native count and current
title, then creates indices 0 through count inclusive. Entry 0 uses UI text
row 12031, whose English text is `No title`. Entries 1 through count use
`_getEnableAchievementTitle(index)` and text row 12035. The current title is
matched by ID to find the focused entry and selected indicators.
Source: `xivl-client-scripts:lua/scripts/widget/achievementtitlelistwidget.lua:63`,
`:81`, `:105`, `:122` and `:289`.

Selecting `ListBox_Achievement` at a positive index calls the indexed getter,
then immediately calls `_setAchievementTitle(returnedId)`. Selecting index 0
calls `_setAchievementTitle(0)`. Both paths close the child widget directly.
Source: `xivl-client-scripts:lua/scripts/widget/achievementtitlelistwidget.lua:171`.

Focus changes only call the parent `previewAchievementTitle` with the focused
title, or zero for entry 0. Cancel restores the title snapshotted at init in
the preview and closes the child, without calling the setter. After showing,
the child initially previews zero. Sources:
`xivl-client-scripts:lua/scripts/widget/achievementtitlelistwidget.lua:212`,
`:234` and `:271`.

`StatusWidget` disables `Button_ChangeAchieve` when the available count is
zero and supplies help row 79510, `You have yet to be awarded a title.`
It snapshots `currentTitle` and `newTitle` at startup. Its close and cancel
handlers submit `newTitle` only when it differs from `currentTitle`.
Its separate `setAchievementTitle` method assigns `newTitle`; the recovered
selector uses the native setter directly. The parent preview method only
sets displayed text and does not assign `newTitle`. Sources:
`xivl-client-scripts:lua/scripts/widget/statuswidget.lua:191`, `:3682`,
`:3709`, `:4396` and `:4410`.

## Native request and incoming state

STATIC: setter implementation `0x006E6360` reads the first integer argument
through `0x005819A0`. It writes it to `MyPlayer+0xE8` at `0x006E63BD`, then
passes the same value to builder `0x0075EBA0` at `0x006E63E7`. This function
contains no available-title membership check, no special clear branch and no
rollback of the local field if send admission fails.

The builder writes c2s opcode `0x0134` and declared size `0x28` at
`0x0075EC73-0x0075EC7B`. The copied application data is:

| Application offset | Size | Value |
|---|---|---|
| `+0x00` | 4 | Selected title ID, including zero for clear |
| `+0x04` | 4 | Result of `0x00D3AAE0` |
| `+0x08` | 16 | Fifteen generated ASCII letters and a trailing zero |

The title store is `0x0075EC83`. The send call at `0x0075EC90` goes through
`0x004D6D30`, `0x004E0240` and `0x00DAE010`. The common copier advances the
source record by `0x18` and copies declared size minus `0x10`, which gives
24 application bytes here. The [record construction finding](../net/record-construction-sites.md)
owns that copy boundary. The [wire-protocol builder table](../net/wire-protocol.md)
and `config/ffxivgame.symbol_evidence.json`, entry
`PacketBuilder_opcode_0x0134_u32PairAndGeneratedAscii16`, record the builder
shape. The setter supplies the selected title ID as the first u32.
The helper-result and generated-field protocol meanings
remain unknown. These local copy offsets do not establish complete wire
framing or server acceptance.

The incoming selected-title path is independent of availability:
s2c `0x019D` reaches `0x0075A530`, constructs a receiver with the first payload
dword, and reaches `0x0089C5F0`, which writes `PlayerBase+0xE8`. It does not
insert in the available-title tree or call a Lua UI-refresh callback in this
receiver body. Source: the [profile accessor finding](../event/player-profile-work-accessors.md)
and native VAs `0x0075A556-0x0075A57A`, `0x0089C60B-0x0089C611`.

## Display consumers and limits

The recovered Lua corpus contains these title display consumers:

| Consumer | Data and text route |
|---|---|
| Selector entries | Available title ID and presentation selector to text row 12035; zero uses row 12031 |
| Local status header | `_getAchievementTitle` to `previewAchievementTitle`, setting `TextBlock_PlayerName` with row 12034 |
| Another player's profile | `_getAchievementTitle`, `isFemale` selector and actor name to `TextBlock_PlayerName` with row 12037 |

Sources: `xivl-client-scripts:lua/scripts/widget/achievementtitlelistwidget.lua:122`,
`xivl-client-scripts:lua/scripts/widget/statuswidget.lua:1024` and `:4396`,
and `xivl-client-scripts:lua/scripts/widget/pcprofilewidget.lua:11`.
The other-player check action opens `PcProfileWidget` with the main target
actor after `isOtherPlayer` succeeds:
`xivl-client-scripts:lua/scripts/widget/desktopwidget_connector.lua:14071`.

STATIC: the text rows 12034, 12035 and 12037 contain encoded `xtx/title`
sheet references. `xtx_title.csv` has two strings and a Boolean for each
locale: column groups 0-2, 3-5, 6-8 and 9-11. For example, English title 200
has `the Exterminator` in columns 3 and 4 and false in column 5; title 201
has `Notorious Monster Hunter` twice and true. PcProfileWidget explicitly
passes `isFemale()` as selector 0 or 1. The title selector passes 1 for tribe
IDs 2, 5, 7, 9, 11, 12 and 13, and 0 otherwise. The decompiled Lua renders
several empty arms in this branch, so this mapping was checked against the
original LPB: `root/proto0`, code offset `0x1B3`, one-based PCs 26-51.
The equality branches for all seven values reach the same assignment at PC48.
The LPB is `n1635q/97215o5x5wqq1qy5y1rqn1635q.le.lpb`, 3450 bytes, SHA-256
`3542d4662ea0ed7662f053c79693ceee08db90bc134f4e616c75abd134cce3fc`;
decoded chunk SHA-256
`9c625ae70395ddb90747b4cd157c3d299b61948de3257f31490fdea95de34733`.
It was decoded by `xivl-client-scripts:tools/retail_script.py` and parsed by
`xivl-client-scripts:tools/build_quest_contracts.py`, `ChunkReader`.
`xivl-client-scripts:manifests/retail_lua_coverage.json` owns both identities.
Sources: `xivl-client-data:csv/xtx_title.csv`, rows 200-201;
`xivl-client-data:csv/xtx__text_ui.csv`, rows 12031, 12034-12037 and 79510;
`xivl-client-scripts:lua/scripts/widget/achievementtitlelistwidget.lua:42`.

A corpus search for the five title APIs and text rows 12034, 12035 and 12037
found no other Lua display consumer. `EquipWidget` has an ordinary player-name
setter and equipment-part headings, but no achievement-title API call.
The nameplate initialization and display-name refresh in
`xivl-client-scripts:lua/scripts/chara/charabaseclass.lua:1063` and `:1132`
call `_setNameplate(1, worldMaster, 10101)` without a title argument. This
does not prove that native nameplate formatting excludes titles. The native
nameplate path was traced from registration `0x00745230` to callback
`0x006F5F30`, listener construction `0x00744C10`, and
`SetNameplateMessageListener` virtual method `0x00744E70`, which submits
formatting through `0x00771C20`. Its `TextModuleListener` at `0x00744F40`
passes the returned text through `0x0075B540` to the nameplate at
`CharaElement+0xBA0`, virtual slot 1. These bodies do not directly read
`PlayerBase+0xE8`. Whether the generic formatting path obtains a title
indirectly remains unestablished. The text formatter's virtual sheet access
and arbitrary native/inlined readers of the selected-title field were not
exhaustively attributed. No runtime update timing, server award validation,
rejection response or persistence behavior is established by these static paths.

### StatusWidget player header

The StatusWidget carrier `n1635q/rq9qprn1635q.le.lpb` is 36435
bytes with SHA-256
`2809eaf420ced30da99c28786a2fe5ab798050b9d654103cba7b3059926016d4`.
Its decoded chunk SHA-256 is
`9668b0bc032dfcacc3f19f285bb5bd5673ad72c3da8d0fc68e893d087b27bb90`.
In zero-based PCs, `root/proto3` PCs 35-39 forward the current
player's `_getAchievementTitle` result to `previewAchievementTitle`.
That method, `root/proto84` at decoded offset `0x8D92`, uses PCs
1-5 to set `TextBlock_PlayerName` from row 12034 with one supplied
integer, the selected title ID.

English `xtx/_text_ui` definition `0x0B450082` selects logical
text column 1. Row 12034 occupies `[70691,70833)` of data resource
`0x0B4502B5` (71588 bytes, SHA-256
`f99e738cf8762e0831f9675f37ddfea7b6072d475b3d4b0c9edeadb67bb013e0`).
The decoded cell SHA-256 is
`1091d6a9257d000b0c4a896de784525432080346f4ff2c8ce7d27fb4800e26eb`.
Its sole top-level token is conditional `0x08`, with a 134-byte
payload and condition `0xE8` index 1. The formatter evaluates the
selected arm and skips the other by width.
[Conditional token and string expression](../resource/rich-string-entry-counts.md).

A zero title selects one `0x29` over `0xEB` index 1 and displays
the local player name. A nonzero title uses the same name and reads
`xtx/title` at the supplied ID. Global integer `0xE9` index 4
selects field 4 when nonzero and field 3 when zero. Boolean field 5
places the name and line break before
the title when false, and after the title when true.
[Named-sheet handler](../resource/rich-text-sheet-and-case-handlers.md#rt-03-handler-0x28-named-sheet-text),
[line break](../resource/logcontrol-line-format.md#code-0x10).

The `MyPlayer` call at `0x006F362A -> 0x0076A750` writes
the string from name structure `+4` to global deque element 0
at `0x0076A77A`. It writes the zero-extended byte from `+0x58`
to element 3 at `0x0076A797`. The row addresses those cells with
one-based operands. The initialization source of the local name
structure's `+0x58` byte remains open.
[Global element producer](../resource/battle-log-line-path.md#bl-07-global-context-elements).

Reproduce the caller with the pinned LPB tools above. Decode the
selected sheet cell with the `xivl-tools` sheet and rich-string
readers. The call sites and operands are STATIC from the installed
resources and x86-32 disassembly of the identified executable.

## Reproduction

Verify the executable hash and map each VA using the PE image base and section
headers. Decode the registry callbacks, both player vtable slots, availability
getter, tree insertion and iteration, initialization and achievement receive
paths, and the title setter/builder. For sheet joins, use `achievement.csv`
column labels, not CSV cell positions counted from the row ID. Evaluate the
pure native integer mappings `0x0070AB40`, `0x0057ABB0`, `0x0070F580` and
`0x0070F910` over the sheet IDs to check the admitted title rows and predicate
parent joins. Verify the cited Lua and CSV files against their manifests before
using their line or row locators. Static instruction evaluation is not client
runtime execution or evidence of server behavior.
