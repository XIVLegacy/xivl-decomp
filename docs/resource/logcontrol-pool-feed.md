# LogControl and pool feed static contract

## Input and method

Observed against FINAL FANTASY XIV 1.23b ffxivgame.exe, build 2012.09.19.0001, 15996808 bytes, SHA-256 9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9, image base 0x00400000. Locators below are VAs. Ghidra CLI 0.2.2 produced the disassembly, vtable data, RTTI walk, and decompilation used to navigate the trace. Instructions and data confirm the claims. Static analysis does not establish execution or live visibility.

## Document and shared module

OBSERVED. LogControl constructor 0x00595A20 allocates a LogDocument through 0x00592300 and stores it at control +0x1B04. LogDocument's primary vtable is 0x00FA951C. Its LogControlDocumentBase interface at document +0x28 uses vtable 0x00FA9504. RTTI type descriptor 0x012713A8 names .?AVLogDocument@CustomControl@SqwtInterface@Main@Application@@, with the interface offset recorded by complete-object locator 0x01149288.

OBSERVED. Per-frame 0x005954D0 calls accessor 0x004D7590 with control +0x1B08. The accessor returns dispatcher +0x660. The control caches that module pointer at +0x1B0C and passes it through document-interface slot 1, target 0x00593950, which stores it at full document +0xB0. Slot 2 is 0x00594A20. Slot 4, 0x00590960, returns the integer at full document +0x15C. The caller compares that integer with zero. The slot is not independently established as a boolean emptiness method.

OBSERVED. Document 0x00591F80 obtains line IDs and uses 0x004C3F10 to read category/source/text snapshots. It compares the recovered 16-bit category against 32-bit entries in the vector whose begin/end pointers are stored at control +0x1A5C and +0x1A60, and adds matching line IDs to the document's deque. No default category set is established.

## Native arguments and record

OBSERVED. _appendLogPool at 0x006ECF80 calls shared worker 0x006E8360 with flag 0. _appendMessagePool at 0x006ECED0 calls it with flag 1 after its yield request. The worker reads argument 1 as an integer category, argument 2 as an ActorBase control converted to identity, argument 3 as an integer text selector, and collects parameter cells beginning at index 4. Its logger is the second state-chain object +0xF8.

OBSERVED. Argument 0 selects source-name handling: integer -> 0x007721B0, UTF-8 string -> 0x00772560, WorldMaster -> 0x00772650, CharaBase -> 0x00772050. The integer and Chara paths resolve a source display name. [Integer source name](#integer-source-name) traces the integer request. The string path supplies that source name directly. WorldMaster supplies an empty source name. Argument 0 is not a literal message-body argument in these paths.

OBSERVED. The sinks allocate a 0x118-byte record at 0x0076B3D0/0x00776690 and append it to logger deque +0x08. It owns UTF-8 text at +0x00 and source name at +0x54. It stores argument 3 at +0x104, initially assigns the source integer/Chara ID or zero to +0x108, and stores the low 16 bits of argument 1 at +0x10E, source-name enable byte at +0x110, and flag at +0x111. The ordinary valid-owner branch at 0x007723CF..0x007723F0 resets +0x108 to zero before copying the source name. The field does not retain the initial source ID through that branch. WorldMaster sets source-name enable to 0. The other three sinks set it to 1. The ready byte +0x112, suppression/empty-text byte +0x113, fallback-result byte +0x114, and 16-bit poll count +0x10C initially contain zero.

## Integer source name

OBSERVED. Worker 0x006E8360 tests the tag byte of cell 0 at 0x006E8491..0x006E8497 and sends tag 0 to the integer branch. That branch reads cell 0 through 0x005819A0 (0x006E84C2) and calls 0x007721B0 on the logger at 0x006E84E1 with six stack arguments in this order: the cell 0 integer, the category read from cell 1, the address of the owner identity from 0x00CC73B0 (0x006E8404), the row read from cell 3 (0x006E8440), the collector object built by 0x007702C0 (0x006E8455), and the worker's flag argument. The sink returns with RET 0x18.

OBSERVED. 0x007721B0 calls 0x0076B3D0 with the row, the category, a literal 1 and the flag (0x007721D6..0x007721E9). It stores the integer argument unchanged at record +0x108 (0x007721EE, 0x007721F6). No instruction in the sink maps -1 to zero, unlike the CharaBase sink 0x00772050. It allocates 0x48 bytes (0x007721FC) and constructs the SourceDisplayNameResolverListener 0x00789CD0 with the logger, the record, the owner identity address, the row and the collector (0x00772214..0x00772223). The constructor installs vtable 0x00FE046C (0x00789D12), keeps the record at +0x08 and the owner dword at +0x0C, and stores itself at record +0xA8 (0x00789D18..0x00789D44).

OBSERVED. The sink reaches the second state-chain object through 0x00CC7510 and loads its +0xE0 dword (0x00772243..0x00772263). It calls 0x00770F10 on that object with the integer argument and the listener pointer (0x00772269..0x00772271), then polls the queue head through 0x00770C00 (0x00772278). The CharaBase name setter 0x006FAFF0 (0x006FB089..0x006FB098, 0x006FB229..0x006FB233) and the listener fill 0x007898E0 (0x0078994A..0x00789954) reach their name request receiver through the same accessor and offsets.

OBSERVED. 0x00770F10 (RET 0x8) copies the listener pointer into an argument slot and calls 0x0076FD80 with the id, the address 0x0130C778, a zero follow-up value and the listener (0x00770F39..0x00770F64). 0x0076FD80 tests the byte at receiver +0x14 (0x0076FDC6). When it is set, it calls 0x0076FB10 on the object at second state-chain +0xDC with the sheet name global 0x0134BBC0, row 0xDE and the id (0x0076FDD7..0x0076FE0A). Initializer 0x00F185B0 builds that global from the literal xtx/_text_ui at 0x00FD87C4 (0x00F185B6..0x00F185C0). 0x0076FB10 pushes the id into the text context through 0x00769AE0 (0x0076FB6F..0x0076FBC5). That routine writes an id other than 0xFFFFFFFF to integer context element 6 (0x00769B02). For 0xFFFFFFFF it takes the string branch (0x00769AE6, 0x00769B37) with the structure string, which 0x0076FB10 set to the empty string object 0x01266B10 (0x0076FB76..0x0076FBA9). 0x0076FB10 then calls TextModule slot +0x0C with the sheet name, the row, column selector 0xFF, the parameter set and an output string (0x0076FBE2..0x0076FBFD). A clear byte or a failed lookup sends the request to the pending list that the [Talker page](logcontrol-talker-name.md#display-name-lookup) records (0x0076FDD1, 0x0076FE11).

OBSERVED. A lookup result greater than zero reaches 0x00758F30 (0x0076FE13..0x0076FE2B). With a listener present, that routine builds a name structure through 0x006BF420 whose id is the requested id, whose string at +4 is the lookup output and whose byte +0x59 is 1, and passes it to listener slot 1 (0x00758F82..0x00758FDB). Slot 1 of vtable 0x00FE046C is 0x00789F40. That callback clears record +0xA8 and calls 0x007722A0 with the structure, the record, the owner dword address, the row and the collector copy (0x00789F43..0x00789F6C). On the ordinary owner branch, 0x007722A0 copies the structure's string at +4 into record +0x54 when +0x110 is nonzero (0x007723CF..0x007723F0), and the integer sink set +0x110 to 1. Queued completion at 0x007701E0 reaches the same routine ([numeric request context](display-name-id-zero.md#numeric-request-context-and-completion)).

OBSERVED. The actor branch of 0x00758F30 compares the dword at the key address with the dword at 0x0130C778 and skips the actor write when they are equal (0x00758FEE..0x00758FF6). The integer request passes 0x0130C778 itself as the key address, so it writes no actor name structure.

INFERRED. The integer source of _appendMessagePool and _appendLogPool is a display-name id. The instructions above send any value other than 0xFFFFFFFF unchanged as integer context element 6 of row 222 of xtx/_text_ui, the same request that resolves an unready CharaBase name, and deliver the result as the record's source name. The row's cells look the context integer up in xtx/displayName ([Talker page](logcontrol-talker-name.md#display-name-lookup)). The link from the pushed context to the decoder vector is the INFERRED step of [Row 222 and the text context](display-name-id-zero.md#row-222-and-the-text-context). The record text still comes from the owner key and row through 0x007722A0 and 0x00771C20.

UNKNOWN. The integer values that shipped scripts pass, the rendered source name for an integer of 0 or -1, and the source name of a record whose request never completes before the 900-poll fallback sets +0x114.

### Owner key at name completion

OBSERVED. Ghidra 12.1.4 and LLVM objdump 21.0.0 establish the call order.
The integer sink `0x007721B0` and Chara sink `0x00772050` construct
the source listener before starting the name lookup. The constructor
copies the owner handle dword at `0x00789D1E..0x00789D20`. It then
copies the row and parameters at `0x00789D28..0x00789D37`. Neither sink
reads the owner's text key before entering its resolver. The Chara
branch uses the same listener as the
[integer sink](#integer-source-name).
[Character name resolver](logcontrol-talker-name.md#source-name-of-an-npc-record).

When the name completes, the listener passes the retained handle to
`0x007722A0` at `0x00789F63..0x00789F6C`. On the ordinary branch,
the callback resolves the owner at `0x0077233F` and reads its current
key at `0x00772351`. An absent owner or an empty current key takes
the branch at `0x00772376..0x007723A3` and copies the empty object
`0x01266B10`. With that empty output, it marks suppression and
readiness at `0x007723BC..0x007723C9`. A nonempty key takes the normal
branch at `0x007723CF` and starts the body lookup at `0x007724B0`.
The key-read decision occurs at name completion. No key value is
retained by the source listener. The separate category `0x1B`
branch can finish earlier inside the callback.

## Conditional four-explicit native frame

The generic descriptor and marshalling rules remain canonical in
XIVLegacy/xivl-client-structs:docs/talk-native-contract.md, Message and log pools,
and XIVLegacy/xivl-client-structs:docs/widget-native-call-contract.md, Argument
marshalling and Variable argument reader.

OBSERVED. The pool list builder at 0x00743A30 declares five formals: source
Which, int category, LuaControl owner, int row and Variable suffix. Marshaller
0x00D19A20 initializes cursor 2 at 0x00D19AC2 and compares the final cursor
with saved top at 0x00D19B0D..0x00D19B15. Cursor greater than top bypasses
GetArguments_. Missing-position dispatcher 0x00CFAA10 tests at 0x00CFAA47,
constructs/appends one internal tag-6 placeholder at 0x00CFAA6B/0x00CFAA7D
and increments the cursor once at 0x00CFAA8F. It reads no present Lua value
on that branch.

INFERRED. With retained descriptors, a valid native frame, a DesktopWidget
receiver accepted by its holder route, four prefix readers that succeed and
each advance once, and normal placeholder-helper completion, a receiver plus
four explicit values has saved top 5.
The prefix advances cursor 2->6. The omitted fifth Variable produces one tag-6
cell and advances 6->7. Since 7>5, this selected argument-count gate accepts.
This is conditional count acceptance, not proof of current receiver/type or
dynamic method acceptance. The [player frames](../script/logcontrol-player-producer.md#player-call-frames)
supply the corresponding fixed four-explicit Lua cases without a trailing nil.

OBSERVED. With the log wrapper's flag 0, worker 0x006E8360 requires cells 0..3
and starts collector 0x007702C0 at index 4. For the valid five-cell vector above,
tag 6 at index 4 follows 0x00770382/0x0077039C -> 0x00770560 and exits at
0x00770572 after advancing the index. That iteration appends no formatter
argument and performs no context-value write. Under the same normally initialized
collector state and normal helper completion, its formatter/context state equals
the four-cell, no-iteration case. The internal placeholder is not a supplied Lua
argument, message body or invented formatter value.

## Conditional parameter-free path

OBSERVED. A bounded shared-worker case uses a WorldMaster source, category C, text-owner ActorBase A, text selector R, and no parameter cells at index 4 or later. The collector initializes an empty parameter vector when the cell count is 4. On the ordinary owner-lookup branch of 0x007722A0, the text owner must resolve, and 0x00758860 must return a nonempty key. That helper copies the UTF-8 object at actor +0x08. A conditional category 0x1B path at 0x007722E0..0x00772330 can set empty text, suppression, and readiness and return before owner lookup.

OBSERVED. On that ordinary owner-lookup branch, 0x007722A0 creates GetLogStringListener at 0x00777DF0 and calls 0x00771C20 on the object at second state-chain +0xDC. The ordinary lookup path resolves the owner again and invokes TextModule slot +0x0C, target 0x00CA0930, with the owner key, unchanged row selector R, literal 0xFF, a parameter-set object, and an output string. The [ordinary text lookup contract](logcontrol-text-lookup.md) establishes the installed provider, loaded sheet-name key, named Excel lookup, configured default logical column, and conditional plain-byte result. A result greater than zero forwards that output to listener callback 0x00777EC0. The callback copies the output to record +0x00, marks an empty output at +0x113, sets ready +0x112, and detaches the listener link. String assignment 0x00447450 copies into destination-owned storage.

UNKNOWN. The selected registered sheet for this instance, any numerically specified valid C/R pair, a concrete current owner key, actual receiver/type and dynamic method acceptance, and the parameter or macro requirements of any real row remain unproved. The generic lookup rule establishes R as an unchanged row selector but selects no real row. This conditional native path is not a demonstrated parameter-free retail text or live-client feed.

## FIFO, flags, publication, and lifetime

OBSERVED. 0x00770C00 examines only the queue head. 0x0076F040 increments that record's poll count and returns its ready byte while the count is at most 900. Above 900 it takes a separate fallback path, sets +0x114, and returns success. This threshold counts polls. The ordinary ready head is removed, published through 0x00762F00, destroyed through 0x00758C20, and freed. An unready head prevents this function from processing later records.

OBSERVED. Publisher 0x00762F00 passes the record's zero-extended 16-bit category, source, text, and flag to dispatcher 0x004D6D90. A set suppression byte skips ordinary publication when flag=0. Flag=1 takes additional string-helper branches when suppressed. Their marker meaning is unknown. The dispatcher uses the same +0x660 module for both flags. Flag=0 forwards text directly. Flag=1 combines text with dispatcher +0x177B0 through 0x0044AB90 first. The [message-wait contract](logcontrol-message-wait.md) records the bounded checker and conditional handler path. The [key-wait page](logcontrol-key-wait.md) records the release path for the NpcSay control and an INFERRED resume, and the [NpcSay window chain](../event/npcsay-window-chain.md) records the window show and hide.

OBSERVED. Module append 0x004CE760 serializes the category using %04X and combines category/source/text. The storage path 0x00C9A8E0 -> virtual +0x1C -> 0x00C9AD40 -> 0x00C9BAE0 copies the serialized bytes and advances line IDs. The append stores the returned ID in the category-specific deque at the vector-data pointer stored at module +0x50, plus C*0x14. The module is the same dispatcher +0x660 object returned by the document accessor. Pool records can be destroyed after publication because the module stores copied bytes. Reader 0x004C3F10 recovers the leading four hex digits as the 16-bit category and recovers source/text strings from the retained line.

OBSERVED. Record destruction clears the back-links of outstanding source-name and text listeners before destroying owned strings. This establishes those listener links' detachment, not complete asynchronous cancellation behavior.

## Pool clear

OBSERVED in LLVM objdump 21.0.0 over the identified `ffxivgame.exe`.
The `_clearLogPool` registrar `0x00739090` binds callback `0x006E1AD0`.
The callback calls `0x0075BD10` before calling `0x0076E100` on the
logger at context `+0xF8` (`0x006E1AE2..0x006E1AEF`). The first helper
dereferences its receiver and jumps to `0x004D6EE0`, which tail-calls
slot 1 of the dispatcher `+0x660` module when present. For the
`RaptureLogModule` table `0x00F91434`, slot 1 resolves to `0x00C9AE50`.

OBSERVED. Slot 1 invokes `0x00C9ABC0`, then passes 20 and a null pointer
to `0x00C9BA10` on module `+0x18`. The first routine destroys the
non-null storage entries in the deque at `+0x18`, clears that deque
and resets the line storage at `+0x2C`. It then zeros module dwords
`+0x0C`, `+0x10` and `+0x14` (`0x00C9AC1E..0x00C9AC89`).
The [module line reader](logcontrol-line-format.md#lf-01-property-indices-and-change-handler)
rejects every prior nonnegative line ID when `+0x10` is zero. The next
append returns line ID 0 from the same counter at `0x00C9AD59..0x00C9AD92`.

OBSERVED. `0x0076E100` takes pending records from logger deque `+0x08`
head first. It sets only record `+0x113` and appends each pointer to a
temporary deque (`0x0076E18D..0x0076E1D7`). At `0x0076E1E5`,
`0x00786130` assigns the temporary deque back to logger `+0x08`.
The nonempty source and empty destination take `0x007861CD` and reach
`0x00784980` through `0x00785D50`. The range insertion appends in source
order at `0x00784C50..0x00784C78`. Records retain their order, ready
bytes and poll counts. The text listener at `0x00777EE6..0x00777EF3`
preserves a set suppression byte when text later resolves. The ordinary
flag-0 publisher suppresses the marked records. The clear marks all
records pending at the call, including ordinary records from the shared
non-Lua producers.

### Document cursor after a module reset

OBSERVED in LLVM objdump 21.0.0. The update path at `0x00594E70`
calls the document filter `0x00591F80`. That filter loads the last-read
ID from document `+0x17C` and compares it with the current highest ID
from module slot 3 (`0x00591FBD..0x00591FEC`). When the highest ID is
less than or equal to the saved ID, it skips the new-line loop and
returns from `0x00592121` using the existing document fields `+0x178`
and `+0x4C`. This branch leaves the saved ID and document list intact.
The module returns highest ID -1 immediately after its count is zeroed.
An unchanged document with a prior nonnegative ID therefore takes this
branch after a module reset and while new IDs still fall at or below
its saved ID.

### Visibility notification and explicit document reset

STATIC. LLVM objdump 21.0.0 and direct PE reads identify
`IsVisibleChangedEvent` at string `0x0106BE5C`. Its registration
`0x00F22840..0x00F22856` sets descriptor `0x01359680` to event ID
`0x2D`. On the changed IsVisible callback path,
`0x0093BA2D..0x0093BA65` reads the effective bit at owner `+0x135`
and submits that descriptor to the owner interface at `+0xB4`.
Constructor `0x0093DCC0` places the complete owner at event
`+0x08` and the current Boolean at `+0x1C`
(`0x0093DCCF/0x0093DCFB`).

The [shared framework dispatcher](sqwt-command-parameter-consumer.md#dispatch-to-the-handler-store)
`0x00939800` selects ID `0x2D` and calls the complete owner's
primary slot 29 at `0x0093983D..0x0093984D`. On the LogControl
table `0x00FA935C`, cell `0x00FA93D0` selects `0x005941B0`.
After its base call, the override requires event `+0x08` to match
this control, event `+0x1C` to be zero and control `+0x19E3` to
have mask `0x20` (`0x005941BE..0x005941D4`). That mask is the
[IsDisplayLastOne flag](logcontrol-key-wait.md#boolean-property-storage).

With a nonnull retained module at control `+0x1B0C`, `0x00594150`
reads that module's highest line ID through slot 3 at `0x00594167`.
It adds one and calls `0x00591C00` on the control's document at
`0x00594173`. The document writes that cutoff at `+0x190`
(`0x00591C15`). Its loop compares the leading stored ID against
the cutoff with a signed branch at `0x00591CA6..0x00591CA9`.
It stops at the first ID greater than or equal to the cutoff,
or erases the leading entry through `0x005985A0` at `0x00591CDB`
and continues through `0x00591CEF`.

The control then calls `0x00592160(1)` at `0x00594180`. This reset
reads the document's module slot 3 at `0x00592250` and saves the
result at document `+0x17C` at `0x00592252`. If the document module
is null, it saves -1. This read follows the cutoff and erase loop.
The caller stores 1 at document `+0x198` at `0x0059418B`, calls
`0x005933E0` and tail-calls `0x005910F0` to submit TextChanged, then
LogChanged.
The [Categories change path](logcontrol-line-format.md#lf-01-property-indices-and-change-handler)
uses a separate reset. [LogControl event submissions](logcontrol-key-wait.md#events-raised).

### NpcSay visibility inherited from its containing Window

MEASURED. The installed `NpcSayWidget.form` nests the named
`LogControl_NpcSay` inside a body Label under `Grid_Main` in
`Window_NpcSayWidget`. The Label declares neither a Template nor a Style.
The Window selects `ControlTemplate_Window_NpcSay`, with a sole root
`ContentPresenter` whose ContentSource is omitted. The Hiding trigger
selects `ApplicationCommands.InvisibleWindow` as the storyboard's
completion command. The identified form and template were decoded and
re-encrypted byte for byte using the recorded basename-key recipe.
[NpcSay carrier identities and reproduction](https://github.com/XIVLegacy/xivl-client-data/blob/82538ccb94d3b582a7d283c67be6754a27e41916/docs/sqwt-npc-dialogue-structure.md).
[Installed NpcSay control properties](logcontrol-key-wait.md#control-properties-of-the-npcsay-and-chat-logs).

STATIC. The ordinary attach paths give the Window and body Label
their template roots at `0x00936ED7`. A matching presenter's
Content callback attaches the content logically at `0x0099D110`.
The constructed ContentSource is `Content`. The Grid child-add
path attaches its Label at `0x00995676`. These calls reach
`0x009313C0`, which appends the child at `0x00931482` to the parent
vector rooted at `+0x260`. `0x0092C2F0` and `0x0092D680` enumerate
that vector. This supplies a conditional logical chain from Window
through its presenter, `Grid_Main`, the body Label and its default
presenter to `LogControl_NpcSay`. The Window and Label dependency
child accessors `0x00937140` and `0x00937170` enumerate their ordinary
children and can also expose their retained template.
[Content and panel attachment](../input/sqwt-press-focus-script-query.md#attach-rules-by-child-kind).

STATIC. The executed `InvisibleWindow` arm requests Visibility
`Hidden` at `0x0092675C..0x00926788`. The `Hide` routine requests
the same value at `0x00921FD4` if Hiding returns without cancellation.
On an admitted changed Visibility write, the callback at
`0x0093B7E0..0x0093B7F8` requests local IsVisible false through
`0x0093A3B0`. A storyboard opacity change alone does not take
this Visibility arm. [Window show and hide](sqwt-anime-property.md#show-and-hide-routines).

STATIC. The IsVisible initializer `0x00F22A00..0x00F22A23` assigns
ordinal 7 and metadata `0x30` to descriptor `0x013593D8`. Its
callback `0x0093B700` calls the current receiver's primary `+0x18`
at `0x0093B732` before testing the effective-change bit at
`0x0093B739`. The Window and Label `+0x18` at `0x0106A0BC` and
`0x010738B4` select `0x00934B60`. The Grid and ContentPresenter
tables `0x01074554` and `0x0107A9B4` select `0x0092DF20`. The
LogControl table `0x00FA935C` selects `0x009580A0`. These paths
reach `0x00912AC0` through `0x0092DF20 -> 0x0093BD80`. When
metadata mask `0x10` admits the walk at `0x00912B6E`, it reads the
current owner property at `0x00912B95` and submits its value to
each enumerated dependency child with mode 1 at `0x00912BC8`.
The IsVisible getter cell `0x0093A36C` selects
`0x0093A285 -> 0x0093E100`, which reads receiver `+0x135` bit 0.

STATIC. The mode-1 property engine checks metadata mask `0x20`
at `0x0091294E`. IsVisible's setter cell `0x0093D33C` selects
`0x0093D1A3 -> 0x0093E350 -> 0x0093E120`. With an admitted mode-1
false update, the setter clears bit `0x40` at `+0x135`. When the
prior effective bit was true, it clears bit 0 and reports the
effective change (`0x0093E18F..0x0093E1EB`). An admitted repeat
with an already false effective value can still traverse the
generic prelude, but skips the visibility-specific event arm
at `0x0093B739`.

STATIC. In the changed arm `0x0093BA2D..0x0093BA4C`, the
constructor receives the current child owner and its current
Boolean. It stores that complete owner in both event `+0x08`
and `+0x0C` at `0x0093DCCF..0x0093DCD2`. The caller then submits
from the same child's `+0xB4` interface at `0x0093BA51..0x0093BA65`.
Registration gives this event route mode 0 (`0x00F22853`,
`0x0097F70A`). With the input's `+0x64` pointer nonnull
(`0x0091E1FC..0x0091E201`), the route preserves the source at
`0x0091E20F..0x0091E217`, appends the initial input before its
ancestors (`0x0091E293..0x0091E2A6`) and visits that input first
when walking the reversed list backward (`0x0091E31D..0x0091E32C`,
`0x0091D289..0x0091D2AC`). The exact LogControl input cell
`0x00FA9268` selects `0x00979E20`, which dispatches ID `0x2D`
through `0x00938BA0 -> 0x0092D060 -> 0x00939800`. Its slot 29
therefore receives the LogControl as both complete receiver and
event source on this admitted path.

INFERRED. When the installed logical chain remains attached,
the descendant starts effectively visible and the writes and
callbacks are admitted, the Window's Hidden transition supplies
the LogControl with its own false event during the synchronous
property walk, before the Window submits its own ordinary event.
The installed `IsDisplayLastOne=True` selects the cutoff and reset
when the control has retained its module. For a stable nonempty
module whose highest ID includes the document's old rows, the
cutoff retires those rows. A control without a bound module skips
the cutoff and reset at `0x00594153..0x0059415A`. Live attachment,
the timing of Hiding cancellation or completion, callback reentry,
module changes during delivery and displayed pixels remain unobserved.
[NpcSay script and Hiding flow](../event/npcsay-window-chain.md).

Reproduce the selected join with LLVM objdump 21.0.0 on the
identified PE and direct section reads of the cited tables. Read
`0x0093B700..0x0093B758`, `0x00912B6E..0x00912BD4`,
`0x0093D1A3..0x0093D1CD`, `0x0091D289..0x0091D2B2`,
`0x00594150..0x005941E5` and `0x00591C00..0x00591D14` for the
changed callback, child walk, child setter, delivery and cutoff.

### Relation to a shared pool clear

The checked `_clearLogPool` entry, module slot-1 reset and pending
record marking and requeue branches contain no direct call to the
visibility event producer or the document reset.

INFERRED. If the document still points to the cleared module and a
qualifying self-sourced false visibility event arrives while the
module is empty, the cutoff is 0 and the reset stores -1. The cutoff
alone preserves a leading nonnegative document ID in that case.
If new lines already exist, each call samples the highest ID at its
own read.

UNKNOWN. A reachable clear caller and its ordering relative to the
selected visibility callback remain unverified. The displayed rows
after clear, category index lifetime and exceptional flag-1 rendering
remain open.

Reproduce against the identified PE with LLVM objdump x86-32 ranges
`0x00F22840..0x00F22866`, `0x00939800..0x0093987B`,
`0x0093BA2D..0x0093BA6A`, `0x0093DCC0..0x0093DD04`,
`0x00594150..0x005941E5` and `0x0059224B..0x00592258`.
Read the string and primary table cell directly from their file-backed
PE sections.

## Head poll expiry

OBSERVED in Ghidra and LLVM objdump 21.0.0 over the identified
`ffxivgame.exe`. The record constructor initializes the word at
`+0x10C` to zero at `0x0077670A`. At `0x0076F076..0x0076F08D` the
poll increments that word and branches on an unsigned comparison with
900. The in-range branch reads the ready byte at `0x0076F0F7`.
On poll 901 the other branch calls the timeout reporter at
`0x0076F0D6`, stores 1 at record `+0x114` and returns 1 at
`0x0076F0DB` and `0x0076F0F3`. This branch bypasses the ready-byte read.
The reporter reaches the script diagnostic writer `0x0076E270` through
`0x0076EA44` in `0x0076E890`.

OBSERVED. After removing the head, `0x00770CB0..0x00770CC3` chooses
`0x0076FCF0` for `+0x114` set and `0x00762F00` otherwise.
The expired path clears and detaches the source-name and text listeners
at `0x0076FD06..0x0076FD4C`. It calls the same publisher only when both
the suppression byte `+0x113` and flag byte `+0x111` are nonzero
(`0x0076FD52..0x0076FD65`). The ordinary SendLog apply paths pass flag
zero, including the final flag arguments at `0x0089FE42` and
`0x0089FFC9` for sinks `0x00772650` and `0x00772560`, which forward
them at `0x00772697` and `0x007725AE`. The [other sink flag operands](../script/sendlog-sink-chain.md#sl-02-packet-fields-in-the-record)
also pass zero. An expired ordinary SendLog head produces a diagnostic
and leaves the queue without ordinary publication.

OBSERVED. The head removal loop returns to the next queued record at
`0x00770CE0..0x00770CE3`. When the head fails the readiness test at
`0x00770C79..0x00770C7B`, the loop exits before touching a later
record's poll count. The rate at which the scheduler calls the drain
and the displayed meaning of the exceptional flag remain unknown.

## Drain callers

OBSERVED in Ghidra cross-references and LLVM objdump 21.0.0 over the
identified `ffxivgame.exe`. The update sequence `0x00578970` loads its
receiver's `+0x28` pointer at `0x00578A2C` and calls the logger drain
at `0x00578A2F`. The [update admission gates](../event/order-receiver-retry-queue.md#retry-cadence)
apply before this sequence. The drain also has five direct calls from
the [ordinary sinks](../script/sendlog-sink-chain.md#sl-01-shared-sinks),
at `0x00772024`, `0x00772176`, `0x00772278`, `0x00772612` and
`0x00772707`. The drain can therefore be entered through a sink as
well as during the application update. The wall-time cadence remains
unknown.

OBSERVED. The drain calls the release helper and free at
`0x00770CD2` and `0x00770CD8`, then reads the count at
`0x00770CE0`. A nonzero count jumps to the next head at
`0x00770CE3`. Each call can retire the entire ready prefix.

## Shared ordinary queue receiver

OBSERVED in Ghidra and LLVM objdump 21.0.0 over the identified
`ffxivgame.exe`. The application initializer at `0x0057A3C0`
stores the queue at its state object's `+0x28` at `0x0057A887`.
It passes that same pointer as the tenth stack argument of the
context constructor `0x00773270` (`0x0057A98A..0x0057A98D`,
call `0x0057A9E9`). The constructor reads that argument at
`0x007733BA` and stores it at context `+0xF8` at `0x007733D4`.
The initializer stores the constructed context at state `+0x04`
at `0x0057AA1A` and passes it into Lua initialization at
`0x0057AA9E..0x0057AAB1`.

OBSERVED. The script pool worker obtains the context through
`0x00CC7510` and loads the queue at context `+0xF8`
(`0x006E8462..0x006E846C`). It uses that pointer as the receiver
of the sinks at `0x006E84E1`, `0x006E8512` and `0x006E855F`.
The SendLog apply method reads the context through the same accessor
chain (`0x0089FC41..0x0089FC48`), then loads `+0xF8` at
`0x0089FE01` for its sink calls. The [battle log caller](battle-log-line-path.md#bl-06-sink-resolver-and-the-parameter-record)
uses the application's state `+0x28` at `0x00575C0D`.
In the matching initialized context the three paths therefore reach
the same queue. A waiting head holds later ordinary records from any
of those callers.

The [direct print callbacks](https://github.com/XIVLegacy/xivl-client-structs/blob/262fa49fa3b9e8d016ff7e8cf5f50e1d76a36410/docs/scheduler-item-native-contract.md#log-output)
send their zero-flag text through `0x0075D4C0` to the published-line
dispatcher as an immediate append.
The ordering of separate events within a live update remains unknown.

## Reproduction and limits

Use the identified executable in Ghidra. Inspect instructions at 0x00595A20, 0x00592300, 0x005954D0, 0x00593950, 0x006E8360, the four sinks, 0x00776690, 0x00789CD0, 0x00789F40, 0x00770F10, 0x0076FD80, 0x0076FB10, 0x00769AE0, 0x00758F30, 0x007722A0, 0x00771C20, 0x00777EC0, 0x00770C00, 0x0076F040, 0x00762F00, 0x004D6D90, 0x004CE760, 0x00C9AD40, 0x00C9BAE0, 0x004C3F10, and 0x0076E100. Read vtables 0x00FA9504, 0x00F91434 and 0x00FE046C, the global initializer 0x00F185B0, and RTTI 0x01149288/0x012713A8. Account for the document interface receiver adjustment of 0x28. No instruction body, byte dump, or decompiled body is needed in a published artifact.

Category defaults, channel names, color mappings, actual sheet/default-column selection, row contents, complete LogFormat meaning, exact diagnostic output, scheduling, and live rendering are unknown.
