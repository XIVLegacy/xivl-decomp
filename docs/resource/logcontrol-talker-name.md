# LogControl Talker and the speaker display name

The NpcSay window shows a speaker name in `TextBlock_NpcName`. The widget
script copies it from the `Talker` property of its `LogControl`. This page
traces where that property gets its value and how an NPC's display name is
produced. The window chain is in the
[NpcSay window chain](../event/npcsay-window-chain.md). The key wait is in
[LogControl key wait, Wait0 and page advance](logcontrol-key-wait.md). The
message-record fields are in the
[pool feed contract](logcontrol-pool-feed.md).

## Input and method

Observed against FINAL FANTASY XIV 1.23b `ffxivgame.exe`, build
`2012.09.19.0001`, 15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. All locators are VAs. Ghidra CLI navigated the code and Capstone
5.0.7 listings of the identified PE checked every cited instruction and data
word. OBSERVED marks instructions, data and decoded assets. INFERRED marks an
interpretation of observed code. UNKNOWN marks what was not traced.
`tools/verify_npcsay_log_wait.py` re-checks the listings, tables and caller
sets below.

Two sheet exports supply the text facts. `xtx__text_ui.csv` is 1284564 bytes
with SHA-256
`23762a422118d99c4144a48b3495c52511b1b1b865e4fc50fdc61a973e3c6ece`.
`xtx_displayName.csv` is 838262 bytes with SHA-256
`36c5dfba312695d9f4ee090dba123dfd7792feba55d88b0062c070d98abc0505`. Both match
the entries in `xivl-client-data:manifests/tables.json`. The stock `xivl extract` command stopped on this install at a
sheet block whose offset file lists fewer slots than the block declares, so the
export came from an `xivl-cli` build with that one count check disabled. The
exported bytes equal the manifest hashes.

## Where Talker is written

OBSERVED. `Talker` is dependency property id 11 at control `+0x19D8`, declared
by the initializer `0x00F0FC50` (info object `0x0133C4CC`, name literal
`0x00FA8E80`). Getter `0x00591620` exports the held string. Its ordinal-11
arm selects control `+0x19D8` at `0x0059171B` and calls `0x005965B0` at
`0x00591721`. The helper reads the held pointer, substitutes the empty
string when null and copies the value to the supplied output.

OBSERVED. LogDocument update slot 2 (`0x00594A20`) writes the property while it
appends rows. For each new row it calls the line reader `0x00592F30` with an
index, a category output and a string output. When the string is nonempty it
calls `0x00445DB0` with the string and the current `Talker` value
(`0x00594F8B..0x00594FAC`), and nothing reads the return value afterwards. That
the call is a comparison is INFERRED from its operands, and any other effect of
the callee was not traced. The `LastCategory` store is conditional. It runs only
when `(byte[+0x19E1] & 3)` is nonzero and the category low byte differs from
the stored `LastCategory`, and it also sets bit `0x04` of `+0x19E1`
(`0x00594FD6..0x00594FF0`). The routine then assigns the string output to
`Talker` through `0x00684A70` with the info object `0x0133C4CC`
(`0x00594FF6..0x00595017`), and notifies the change through `0x006984B0`
(`0x0059501C..0x00595037`). The assignment runs after the successful row
builder at `0x00592F30` appends its LogDocument row through `0x00599030` at
`0x00593204`. The notification precedes processed-row cursor advancement at
`0x00595042`. The string compare can be skipped on an empty output and the
assignment still runs. A processed row with empty string output clears
`Talker`.

OBSERVED. The string output is a copy of the string that the record reader
`0x004C3F10` stores in its fourth argument (`0x00592A62..0x00592AA1`). The
reader's other string output is the message text. That the fourth argument is
the record's source name is INFERRED from the pool record layout, from the
`{NAME}` and `{TEXT}` templates, and from the widget script that shows
`Talker` as the speaker. The reader then passes that copy through the
TextModule at container `+0x554` (`0x004D74E0`, slot `+8`, call at
`0x00592B03`) into a separate local, and a nonempty result selects the
`{NAME}` template at control `+0x19A0` instead of the `{TEXT}` template at
`+0x19A8`. The expanded local is not stored in `Talker`. The two templates are
INFERRED to be `LogFormat` and `LogFormat2` from the property order. The NpcSay
form carries the raw attributes `LogFormat="2600"` and `LogFormat2="2600"`,
and how those resolve to a template was not traced.

## ReceiveTell on a processed LogWidget row

MEASURED. The standard `widget/LogWidget.form` is 12323 bytes with SHA-256
`0a5cf3d560a7fa4e32d6363a9a4efffba628ca45ec166af7b95c53243eae29fe`.
Its imported `widget/LogWidget.tpl` is 21543 bytes with SHA-256
`1db2198b63cc37f8bbd6131e8029153a5a57bb529803bb865549f9e8a078c112`.
Basename-keyed SQEX decoding and XML parsing reproduce two controls,
`LogControl_Main_1` and `LogControl_Main_2`, both selecting
`Style_LogControl`. That style's MultiTrigger has a Talker condition with
no Value and a LastCategory condition with Value 3. Its action requests
UILuaCommands.ReceiveTell, using the current Talker as the string parameter.
The [received-name script contract](https://github.com/XIVLegacy/xivl-client-scripts/blob/11a4fa76b5fc0467e89c0bf767d6a748a2f13cb3/docs/tell-chat-mode-and-reply-contract.md#received-names)
records the receiver and history rules.

STATIC. LastCategory registration `0x00F0FC80..0x00F0FCA3` names descriptor
`0x0133C4F0`, ordinal 12, and writes metadata `0x80` at descriptor `+0x18`.
The LogControl constructor initializes its byte holder at `+0x19E0` with
zero through `0x00595D12..0x00595D19 -> 0x006845C0`. That helper derives
holder flag bit 0 from metadata bit 5 and bit 1 from metadata bit 7.
Under this registered constructor state, `byte[+0x19E1] & 3` is 2.
Thus the row update's existing LastCategory gate is enabled while that
state is retained. Later property operations can change the current holder flags.

STATIC. The Condition markup wrapper initializes its Property and Value
strings at `0x0094EC18..0x0094EC2E`. Its attribute handler `0x0094EC70`
copies a supplied Value. An omitted Value stays empty. Finalization at
`0x0094ED50` installs that value on the native Condition through
`0x009AFA30`. MultiTrigger dispatch `0x009AFB20` handles PropertyChanged
and reads each condition's current property at `0x009AFC17`. At
`0x009AFC37..0x009AFC43`, an empty condition Value skips comparison.
That condition still reads Talker. Every valued condition
must pass, and at least one condition Property must match the incoming
changed-property name before actions at `0x009AFD1F`. The method keeps
no prior-true latch across calls.

STATIC. For each successful processed row, update `0x00594A20` stores a
different admitted category low byte at `0x00594FF0`, then requests the
Talker assignment with local notification disabled at `0x00595017`.
The distinct `0x00595037 -> 0x006984B0` call explicitly notifies Talker
on every such row, including equal category and equal Talker values. String-store helper
`0x006985D0` only sends its own notification when its supplied notification
flag is 1. This row call supplies 0, followed by the explicit notification.
The LogControl callback forwards through its primary `+0x18` cell
`0x00FA9374 -> 0x009580A0 -> 0x0092DF20 -> 0x0093BD80`.
The latter sets the property event's source to the current LogControl
at `0x0093BEB7..0x0093BEBA` and invokes its input event route at
`0x0093BED2`. The selected style and action remain subject to normal
materialization, property-read, event and command admission.

INFERRED. Take one current primary LogWidget control, for example
LogControl_Main_1, whose current [category filter](logcontrol-line-format.md#lf-02-filter-gate)
admits exact display type 3. Require the ordinary holder state above,
successful row processing and Talker assignment, retained selected style, successful action
delivery and no intervening property or lifetime mutation. A nonempty
plain sender reaches Talker and the action's string parameter. The
[received-tell store](../net/chat-sent-line-local-log.md#sl-06-received-tell)
supplies that sender from the admitted input name. Two processed type-3
rows can each request ReceiveTell even when LastCategory remains 3 and
the sender names are equal. The script separately suppresses history
insertion for an empty name or one equal to its newest entry. Different
admitted names can each enter its 20-name received history.

The callback opportunity belongs to each filtered control and processed row.
The second tab and other log windows have independent admission. The
current category sets and primary defaults remain open. The line builder has already appended
its LogDocument row at `0x00593204` before returning successfully to the
update at `0x00594F83`. Talker publication and its action opportunity
follow that return and precede processed-row cursor advancement at
`0x00595042`. Rendered progress and pixels are separate. Reset
`0x00592160` clears processing state and can rewind the log source cursor.
The same trigger can process an admitted row after a reset or rebuild. Live
history, category ownership, replay, config flag 38, sound and Control+R
delivery remain separate conditions.

## Source name of an NPC record

OBSERVED. `NpcBaseClass.say` calls
`desktopWidget:showMessage(self, 38, quest, row, ...)`
(`chara/npc/npcbaseclass_event.lua:247-312`), and `showMessage` forwards to
`_appendMessagePool` (`widget/desktopwidget.lua:369-384`). A `LuaControl` source
that casts to `CharaBase` selects the sink `0x00772050`
(`xivl-client-structs:docs/talk-native-contract.md`, "Message and log pools").
`WorldMaster.say` passes the `WorldMaster` control, which selects the sink
`0x00772650` and an empty source name
([pool feed](logcontrol-pool-feed.md#native-arguments-and-record)).

OBSERVED. Sink `0x00772050` creates the record through `0x0076B3D0`, stores the
dword at the start of the `CharaBase` name structure into record `+0x108`
(zero when it is -1), and builds the listener `0x00789CD0`, whose table is
`Application::Lua::Script::Client::BehaviorLogger::SourceDisplayNameResolverListener`.
The sink calls `0x0076FF20` with the source actor and that listener
(`0x0077215F..0x0077216F`). The same resolver receives the source of a
[battle log record](battle-log-line-path.md#bl-06-sink-resolver-and-the-parameter-record).

| Locator | Source-name resolver observation |
| --- | --- |
| `0x0076FF4E..0x0076FF69` | The resolver loads the name structure from the actor at `+0x60`. If name byte `+0x59` is nonzero, it passes the whole structure to listener slot 1 immediately. An empty string does not change this branch. |
| `0x0076FF6D..0x0076FFAE` | With name byte `+0x59` zero, it obtains an actor handle through `0x00CC73B0` and calls `0x0076FD80` with the handle, the listener, flag 0 and the id from the structure. It maps id `0xFFFFFFFF` to zero. Other ids pass unchanged. |
| `0x0076FDC6..0x0076FE2B`, `0x0076FE7B..0x0076FED1` | If the resolver at `+0x14` allows the lookup and row 222 succeeds, the routine calls `0x00758F30` with that result. Otherwise it keeps the id, handle and listener in its pending list at `+0x0C`. |
| `0x00758F86..0x00758FFB` | Result delivery constructs a ready structure containing the id and resolved string and invokes listener slot 1 at `0x00758FDB`. It then checks whether the actor handle can resolve for a separate actor update. |
| `0x00FE0470`, `0x00789F40..0x00789F79` | The source listener's slot 1 clears record `+0xA8` and calls `0x007722A0` with the supplied name, owner and row while its record pointer is nonzero. |

The source lookup precedes the ordinary body lookup. The target-name fill in
`0x007898E0` runs later on the formatter's separate target operand. Its
`0x00777370` listener belongs to that
[target path](battle-log-line-path.md#bl-06-sink-resolver-and-the-parameter-record).
The table records static ordering. It leaves cancellation and actor
retirement interactions open.

OBSERVED. The name structure is the object at `CharaBase +0x60`. Its writer is
`SetDisplayNameReceiver` (vtable `0x01057388`, slot 1 `0x0089D610`, applied
through `0x006FAFF0`), which handles the map-server packet `0x013D`
`SetActorName` (`xivl-opcodes:data/client_receivers.json`, receiver
`SetDisplayNameReceiver`).

| Branch of `0x006FAFF0` | Stores | Locator |
|---|---|---|
| id is `0xFFFFFFFF` | id `-1`, the supplied string at `+4`, a byte at `+0x58`, and `+0x59 = 1` | `0x006FB0A1..0x006FB0CE` |
| any other id | the id at `+0`, the string and byte it already held, `+0x59 = 0`, then `0x0076FFF0` starts the name lookup | `0x006FB1D8..0x006FB233` |

The name structure therefore holds either a custom string (id `-1`) or a
display-name id that the client resolves itself. The packet fields, the id `0`
map and the drop rule are in
[SetActorName display-name id 0 and the speaker name](display-name-id-zero.md).
The `0x00CC` object-name string of the actor is not read on any path above.

## Display-name lookup

OBSERVED. The request routine `0x0076FD80` first tests the byte at resolver
`+0x14`. When it is set, it calls `0x0076FB10` (`0x0076FDFE`) with the global
string `0x0134BBC0`, the row `0xDE` and the id. The global is built by the
initializer `0x00F185B0` from the literal `xtx/_text_ui` at `0x00FD87C4`. The
callee loads the TextModule through the adapter at CoreWork `+0xDC`, fills a
parameter set whose first integer is the id, and calls TextModule slot `+0x0C`
(`0x00CA0930`) with the sheet name, the row `222`, the column selector `0xFF`,
the parameter set and an output string (`0x0076FBE2..0x0076FBF8`). A result
greater than zero delivers the output string through `0x00758F30` to the
listener. When the byte is clear, or the lookup returns zero, the request joins
a pending list.

OBSERVED. `0x007700B0`, called each frame from `0x00578970` (`0x005789F0`),
sets resolver `+0x14` once the sheet object for `xtx/_text_ui` exists and
reports ready, and retries every pending request through `0x0076FB10`. The
readiness meaning is INFERRED from the two calls on the sheet object.

OBSERVED. Row 222 of `xtx__text_ui.csv` has five cells, one per sheet column.
Each is a text macro that tests a context value and looks up a name in the
sheet `xtx/displayName`. The English cell, column 1, has this shape:

```text
02 2D 25 FF 23  02 08 1F E9 08 FF 19  02 28 15 FF 10 "xtx/displayName" E9 08 02 03  EB 03 03  03
```

The outer code `2D` wraps an `if` code `08`. The condition and the lookup row
are both `E9 08`. The lookup is code `28`, the same sheet-reference code that
the [WorldMaster message lookup](../script/worldmaster-message-pool.md#selected-gcl107-code-28-reference)
decodes, with the sheet name and a literal column. The else branch is `EB 03`.
The column literals of the cells in columns 0, 1, 3 and 4 are the bytes `01`,
`02`, `0E` and `14`, which decode to `xtx/displayName` columns 0, 1, 13 and 19
under the rule that a literal byte `n` encodes `n - 1`. Column 2 uses code `32`
with an extra leading literal and was not decoded. Column 4 appends further
tokens after the `if`. `E9 08` reads integer context element 6, which holds
the id, and `EB 03` reads string context element 1, which holds the custom
string. The operand decode is in
[the id page](display-name-id-zero.md#row-222-and-the-text-context).

OBSERVED. `xtx_displayName.csv` has 5813 data rows keyed by display-name id,
for example id 1000001 holds the Japanese name in column 0 and `Bardolf` in
column 1. Columns 0, 1, 6 and 13 hold name strings (types `str`), and the other
columns hold flags and further strings. The sheet's use of the other columns is
UNKNOWN.

## Empty names

OBSERVED. The `Talker` assignment at `0x00594FF6` runs for an empty string, as
recorded above, and the NpcSay widget hides `Label_NpcName` for an empty
`Talker`
([window chain](../event/npcsay-window-chain.md#npcsay-widget-script)). The
`WorldMaster` sink `0x00772650` stores the byte 0 at `[ESP+0x80]`
(`0x007726F1`).

INFERRED. That zero is the record's source-name enable flag at record `+0x110`,
and the record reader's fourth argument is the source name. Neither link is
shown by a trace of the reader, and the second is INFERRED above as well. Under
both readings a `WorldMaster` message carries an empty source name, `Talker`
becomes the empty string, and the label is hidden.

## Open items

- Which of the five `xtx/_text_ui` columns the client reads. Selector `0xFF`
  uses the sheet's default logical column from its metadata, and that column
  was not read.
- The meaning of the code `32` cell. The `E9` and `EB` operand classes are in
  [the id page](display-name-id-zero.md#row-222-and-the-text-context).
- How `LogFormat="2600"` and `LogFormat2="2600"` resolve to templates, and so
  whether the NpcSay row text repeats the name.
- The writer of resolver `+0x14` beyond the readiness reading above.

## Reproduction

Read the cited ranges in the identified executable, the vtable at `0x01057388`
with its RTTI, and the initializers `0x00F0FC50` and `0x00F185B0`. Run
`python tools/verify_npcsay_log_wait.py --exe <ffxivgame.exe>` for the pinned
listings. Export the sheets with `xivl extract` and compare the hashes, then
read row 222 of `xtx__text_ui.csv` and a row of `xtx_displayName.csv`. No
instruction body, byte dump or decompiled body is needed in a published
artifact.

## Client implementation notes

A client may implement these parts of the contract.

- Display the speaker from the actor's display-name state, not from the
  `0x00CC` object name. A display-name id other than `0xFFFFFFFF` resolves to
  the `xtx/displayName` row of that id through row 222 of `xtx/_text_ui`. The
  id `0xFFFFFFFF` shows the custom string the server supplied.
- Set the `Talker` value for each processed row before advancing the cursor.
  An empty string clears the value. A `WorldMaster` message is INFERRED to
  clear the name through this assignment.
- Wait for the sheet before resolving. A request made before the sheet is
  ready waits and retries each frame.
- Keep the NPC name and the message text separate. The widget script shows
  the name from `Talker`, and whether the row text also repeats it depends on
  the unresolved `LogFormat` value.

These stay CALIBRATION: the language column of `xtx/_text_ui`, the meaning
of code `32`, and the row template. A client that
uses `xtx/displayName` column 1 for English output matches the decoded cell of
column 1 and does not claim the language selection rule.
