# Static-actor command registry

In the 1.23b client, `/StaticActor.san` is a separate ID-to-client-class-path
registry. A command DAT row can describe an action without supplying the
static actor record needed to resolve that command as a live actor object.
The presence of a Lua class file or a readable Actions & Traits row does not
establish a mapping for a newly assigned command ID.

## File contract and retail coverage

The installation stores the logical resource as
`client/script/rq9q1797qvs.san`. The 108,911-byte file has SHA-256
`bb7306461b1728493242016a16d9dd5257d7512c60e423b017de5ec7aced3d14`.
Its 13-byte prefix combines an eight-byte `sane` envelope, an `FF` marker
and four encoded count bytes. XOR `0x73` decoding yields 2,812 unique
records, each a big-endian low actor ID,
UTF-8 client class path, and NUL terminator. A runtime static-actor ID uses
`0xA0F00000 | low_id`.

The decoded tail has `29721..29742` mapped to
`/Command/Game/DummyCommand`, then no record for `29743..29770`.
`29801` resumes at `/Command/Game/Ability/PointSearchAbility` and `29862`
maps to `/Command/Game/Ability/CmnCrafterAbility`. Thus custom ID 29743
would be `0xA0F0742F`, but this retail registry has no class-path record
for it. These are facts about the pinned retail file, not proposed class
paths for a modded registry.

## Native count, extent and lookup boundary

Request `0x007904A0` constructs callback `0x00792250`. Its vtable
`0x00FE1130` selects parser `0x00792C40` at slot `+4`. On the callback's
success path, input-view virtual slots `+0x18/+0x28` supply the source
pointer and reported extent at `0x00792D0D/0x00792D19`.

| Field or condition | Native consumer and enforcement |
|---|---|
| Envelope | `0x00792D39..0x00792D5F` selects decoding when reported extent is signed greater than eight and the first four bytes are `sane`. Otherwise it parses the original pointer as a decoded stream; this is not malformed-envelope rejection. |
| Envelope dword `+4` | `0x00792D66` reads the declared decoded extent, used to allocate the output buffer. It is not compared for equality with physical file size. The pinned file declares 108902 decoded bytes, physical size minus nine. |
| Marker and encoded stream | Decoder `0x00D35930` receives source `+8` and reported extent minus eight at `0x00792DA0..0x00792DB6`. It requires the leading `FF`, skips it, XORs following bytes with `0x73` and checks source/destination extents. The callback ignores its return at `0x00792DB6` before parsing the output. |
| Decoded count | `0x00792DDE` reads the first decoded dword. A zero count skips rows; otherwise `0x00792FBF/0x00792FC4` decrements and repeats until zero. No local count-versus-decoded-extent predicate is established. |
| Row ID and path | `0x00792E65` reads a dword ID and `0x00792E8F` advances four bytes. String construction at `0x00792E9A` reaches the NUL scan in `0x00447260` without a SAN end pointer. `0x00792EBE` advances by string length plus one. No local remaining-row or terminator-within-extent check is established. |

Global `0x0134B368` controls byte swapping of envelope length, decoded
count and row IDs. Zero becomes -1 and selects swapping at
`0x00792CD8..0x00792CF4`; a positive override and its writers remain
untraced. The pinned member's metadata is big-endian.

Rows are processed in serialized order without a previous-ID comparison,
uniqueness test or sort. After the counted loop, `0x00792FCA` begins
cleanup without comparing the final cursor with the decoded end. A suffix
is not locally examined, and an oversized count is not safely rejected by
this parser. These observations do not establish safe malformed execution.

Identity conversion `0x00CC70E0` at `0x00792EC2` supplies the key to class
publication `0x00CC7110` at `0x00792EDE`. Publication reaches `0x00D13AB0`
through `0x00CD8080`. Class-table accessor `0x00D15DE0` reuses an existing
exact dword key through `0x00D144D0/0x00D143D0`. Lookup hashes the key
and tests equality at `0x00D14463..0x00D14465`; it does not use numeric
ordering. Ascending input order is therefore not required by this class
table. A later row resolving to the same runtime key assigns its path over
the selected value at `0x00D13BE5`.

The existing-entry output branch of identity conversion is qualified below.
Equal low IDs produce equal keys when they resolve the same stored group
base and the stated output-preservation conditions hold. This is not an
unconditional duplicate policy across changed classifier state.
Reverse-name alias selection remains
unestablished at `0x00D13310`, reached from `_getStaticActor` through
`0x00CC7130`.

This finding used original-PE normal-CFG decoding with Python 3.12.0,
pefile 2024.8.26 and Capstone 5.0.7 in x86-32 mode, image base
`0x00400000`, against the executable identity in Provenance. The SAN's
size/SHA-256 and envelope metadata were checked without repeating its
record census. Normal-CFG coverage excludes exception paths and does not
identify the input view's concrete provider. No malformed input or edited
registry was executed. A general replacement profile and client acceptance
remain unestablished.

### Existing-entry identity conversion

`0x00CC70E0` forwards its output pointer O and low-ID argument x unchanged
through `0x00CD8050` to `0x00D03A50`. The first wrapper loads its incoming
receiver's dword; the second loads that object's +0x1C4 as classifier S.
The direct calls are `0x00CC70F6` and `0x00CD806A`. Both wrappers return O.
Their complete straight-line spans are `[0x00CC70E0,0x00CC7102)` and
`[0x00CD8050,0x00CD8076)`.

In `0x00D03A50`, the entry-rooted normal CFG covers 92 instructions in
`[0x00D03A50,0x00D03B63)`, SHA-256
`d6b58b7a838f28af8926725ff441b9e285633a418b9673f69fe7bd43fb461fcc`.
Its stable post-prologue ESP is entry ESP minus 0x30, so `[ESP+0x34]` is O
and `[ESP+0x38]` is x. It reads group byte g from `0x0130D426` and looks
it up in classifier S+4 through `0x00D03DC0` at `0x00D03A79`.
The [registered-group finding](../event/event-base-callback-arguments.md#runeventfunction-binding)
owns that signed-byte hash lookup, the image value g=0x0F and first-group
base construction. An unchanged image byte is a condition for applying that
value at runtime.

After a successful existing-entry selection and its iterator checks,
`0x00D03AFD` loads B=`[node+0x0C]` into EDI. The addition at
`0x00D03B00` forms K=(B+x) modulo 2^32. This is addition, without a local
low-ID mask or range test. The group-miss arm instead constructs a pair
with g and `(sign_extend(g)+0xA00)<<20` at
`0x00D03AA3..0x00D03ABC`, passes it to `0x00D04090` at `0x00D03ADD`,
then joins the same node-base load and addition. The insertion helper's full
behavior is not established here; the selected returned node supplies B.

The remainder uses K for a second classifier container at S+0x2C through
`0x006D1170` and `0x00D04AE0`; at `0x00D03B45` it writes zero through
the latter's return. It then supplies the held EDI and O to `0x00CC9320`
at `0x00D03B52`. That complete 11-byte helper writes its supplied dword
to its receiver and returns the receiver with `RET 4`.
Thus O receives K if those intervening calls preserve the held EDI,
the expected live stack/control and output-pointer values, and the writes
and reads succeed. The helper bodies, aliasing, call preservation and
exception paths are not closed by the arithmetic observation.

Consequently, two rows with equal x that select the same B produce the
same output key under these conditions. With B=0xA0F00000 and
0<=x<0x100000, addition equals the retail OR expression above. The
already proved class-table assignment then overwrites the earlier path for
that same key, provided the subsequent publication uses that key and table.
No unconditional assertion about changed g, map replacement, concurrent
mutation, failed insertion or lifetime follows. A separate insertion or
runtime discriminator is needed to remove those conditions, rather than
another SAN row census.

Method: original-PE section mapping and Capstone 5.0.7/pefile 2024.8.26
decoding against the executable identity in Provenance. The two wrappers,
`0x00D03A50`, pair constructor `[0x00D03C60,0x00D03C72)` and output
helper `[0x00CC9320,0x00CC932B)` were checked directly. Calls retain
syntactic fallthrough; exceptions and nonreturning calls are not modeled.
No edited SAN or client execution was used.

### Static creation and the wire key

STATIC. The numeric `_getStaticActor` arm takes the key from
`0x0078CD06 -> 0x00CC70E0` and tries an existing control at
`0x0078CD2B`. On its creation arm, `0x0078CD75 -> 0x00CC78C0`
forwards the key address to `0x00CDDE20` at `0x00CC78C9`.
`0x00CDDE5B` retains that address in EBP. The successful clone path calls
`0x00CE2D50` at `0x00CDE150` and takes the new instance S from the
returned output holder at `0x00CDE155..0x00CDE157`. It supplies S,
the engine and the same EBP key address to `0x00CE1CC0` at
`0x00CDE19D..0x00CDE1A1`. The callee reads the dword from that address
and stores it at S+0x70 at `0x00CE1CCE`.

STATIC. The clone calls the
[instance constructor](attribute-resource-and-scene-binding.md#script-instance-handle-and-thread-reuse)
at `0x00CE2DE5`, which stores the Lua control Q in S+0 and S in Q+4.
On normal completion `0x00CDE297` returns S, and `0x00CC78D5` returns
Q. When the same live Q reaches the ordinary
[wire-reference reader](../event/counted-lua-item-references.md#wire-shape)
`0x00CC73B0`, the nonsentinel lookup at `0x00CD7A47` recovers S from Q+4
and `0x00CC7031` reads S+0x70. Thus the ordinary reader returns the
registered key if the binding and its field still hold.

MEASURED. The pinned SAN contains 24223 ItemMovePackageCommand, 24225
ItemTransferCommand and 24226 ItemWasteCommand. With the selected group
base `0xA0F00000`, these low IDs give keys `0xA0F05E9F`,
`0xA0F05EA1` and `0xA0F05EA2`, respectively. This joins the numeric
creation path to the wire owner when the
[item command dispatch](https://github.com/XIVLegacy/xivl-client-scripts/blob/48c64cece8289daab8a7aced15b35dfd674c26b0/docs/loot-item-ui-contract.md#conditional-request-representation)
supplies that control to the reader. Descriptor selection, admission,
existing-instance changes and server effects remain separate conditions.
Ghidra instruction listings for this path were checked against the
section-mapped PE bytes. The three class rows were checked in the installed SAN.

## Native preload boundary

In the pinned `ffxivgame.exe`, the command-sheet loop at
`0x0076ACF1..0x0076AD9A` admits IDs in 12000..12999, 21000..21999,
24000..24999, and 26000..26499 before its high-ID test. It also admits
30000 and the special 30101; ordinary 26500..29999 IDs bypass this eager
preload-building branch. At `0x0076AD8C`, the selected IDs are appended to
the vector rooted at `0x0134B778`. The band filter does not explain the
absence of 29743 from the `.san` file, and bypassing eager preload does not
mean all existing IDs in that range are unusable: existing records can be
resolved by other paths.

The recovered `CharaBaseClass.getCustomCommand` reads an already objectized
`charaWork.command` slot; it is not an ID-to-class-path factory. A displayed
DAT row and a safe live-work command therefore cross different evidence
boundaries. The contributor's reported live-slot crash is consistent with
the missing record, but no exception address or stack was available here to
prove that it was the sole crash cause. No file was modified or
runtime probe performed for this note.

## Provenance

The `.san` byte identity, record count, and ID lookups were checked directly
against the `.san` file itself with a read-only XOR and record walk. Native comparisons
were checked against `ffxivgame.exe` (image base `0x00400000`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`)
at the addresses above. The script access path is recovered
`chara/charabaseclass_cliprog.lua:getCustomCommand` and
`widget/actionmenuwidget.lua:updateMainSlot`. Neither a generated registry nor a live retail
client run establishes the `/StaticActor.san` mappings.
