# 1.23b native record consumer sites

The instruction sites below show separate client operations: a row cursor,
fixed-size append, vector record, block storage, and packed-bit code mapping.
A direct call or pointer calculation links them only where stated. The
instructions do not establish packet opcodes or names for undocumented fields.

## Binary and method

Input: local `orig/ffxivgame.exe`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`.
The PE image base is `0x00400000`; each entry below gives both its VA and RVA.
The byte ranges were independently mapped with `pefile 2024.8.26` and decoded
as x86-32 with Capstone 5.0.7.

## Accessor used by the record wrappers

At VA `0x004D7380` (RVA `0x000D7380`), the complete body is the seven bytes
`8B 81 DC 04 00 00 C3`: it loads the dword at `[ECX+0x4DC]` into EAX and
returns. This records the accessor's direct field read without assigning a
type or role to the receiver or returned value.

## Repeated-row table path

At VA `0x004B62C0` (RVA `0x000B62C0`), the wrapper preserves its packet
argument, calls `0x004D7380`, loads the returned object's `+0xEC` pointer, and
calls `0x00532660` with that pointer in ECX. The wrapper tests packet byte
`+0x0E` bit 0 before an optional call to `0x00532650`, then tests bit 1 after
the row call before an optional call to `0x00532BB0`. If bit 1 is clear, bit 2
can instead call `0x00532BD0`; a final test of bits 1 or 2 can call
`0x00532640`. These instructions do not name the bits' meanings.

At VA `0x00532660` (RVA `0x00132660`), the body treats packet byte `+0x0C` as a
signed loop count: `cmp byte ptr [edi+0x0C], 0` followed by a signed `jle`
check. Its row cursor begins at packet `+0x16` and advances by `0x50` per
iteration. Before processing an iteration, it stops when object dword `+0x23C`
is at least `0x14`; completed iterations increment that dword. The loop makes
four calls to `0x00944ED0` per processed row, using reads at cursor `+0`,
`+2`, `+6`, and `-6`. For a positive packet count, the function also calls
`0x00943980` after the loop.

The same `0x00532660` body passes PE literal pointers for `UnitPrice`
(`0x00FA011C`), `UnitCost` (`0x00FA0128`), `Set` (`0x00FA0134`),
`StreetName` (`0x00FA0138`), `UnitTime` (`0x00FA0144`), `Visible`
(`0x00FA0150`), and `Hidden` (`0x00FA0158`) to `0x00447260`. It also passes
numeric IDs `0x2981`, `0x2982`, and `0x2987` to `0x009D4F83` with the literal
format text `@%d/i%d` at `0x00FA0160`, `0x00FA0168`, and `0x00FA0170`.
The pre-loop setup and row-loop stack arguments associate four input reads with
four local column objects. The cursor is six bytes into the row that begins at
packet `+0x10`. For `UnitPrice`, the helper divides the signed dword at row
`+0x08` by the signed word at row `+0x06`, formats the quotient with ID
`0x2981`, and passes that value with the `UnitPrice` object to the sink at VA
`0x00532835`. For `UnitCost`, the signed word at row `+0x06` is formatted with
ID `0x2982` and paired with the `UnitCost` object at `0x005328A1`. For `Set`,
the helper pairs the `Set` object with its prebuilt `Visible` or `Hidden` value;
the value is `Visible` only when row byte `+0x0C` is nonzero and the signed
word at row `+0x06` is greater than 1 (`0x005328BA`-`0x005328E4`). The dword at
row `+0x00` is paired with the `UnitTime` object and formatted with ID
`0x2987` at `0x0053293C`. These are local display-column associations; they do
not establish a wire schema or the meanings of the input fields.

The listed call sites and stack-local label/value objects were checked against
the pinned PE.

The two optional flag branches from `0x004B62C0` converge at the same small
helper. At VA `0x00532BB0` (RVA `0x00132BB0`) and VA `0x00532BD0` (RVA
`0x00132BD0`), a nonzero object byte `+0x244` calls `0x00532B30`. That helper
returns immediately when signed object dword `+0x23C` is positive. Otherwise,
object byte `+0x245` selects literal numeric argument `0x297E` or `0x2985`
for `0x009D4F83`, and the resulting local buffer is passed with object dword
`+0x238` to `0x004EC720` (`0x00532B47`-`0x00532B8F`). These are guarded call
effects; the flag and message meanings remain unresolved.

After the `0x02` or `0x04` packet-flag path, the wrapper tests mask `0x06` and
calls `0x00532640` at VA `0x004B6316`. That helper writes zero to byte
`0x013362C0` and returns (`0x00532640`-`0x00532647`). The destination byte's
owner and role are unknown.

At VA `0x004B6290` (RVA `0x000B6290`), a separate wrapper calls `0x004D7380`,
loads the returned object's `+0xE8` pointer, and conditionally calls
`0x00526060`. That callee checks object byte `+0xC60`; when nonzero, it writes
`1` to byte `+0xC54` and calls `0x00522830` (`0x00526060`-`0x00526070`).
The wrapper then calls `0x004F1070`, which increments global dword
`0x013302CC` (`0x004B62AC`, `0x004F1070`). This is a distinct path from the
`0x004B62C0` row wrapper; no message or refresh semantics are assigned.

At VA `0x00522830` (RVA `0x00122830`), the body compares byte `[ESI+0xC61]`
with `1` at `0x0052286D`. On equality, it formats a local value using the
pinned PE literal `@%d` at VA `0x00F99D80` and numeric argument `0x297E`, then
passes that value with object dword `+0x240` to `0x004EC720` at
`0x005228A6`; it then jumps to cleanup at `0x005228AB`. In the other branch,
it initializes the `+0x240` sink through `0x0093C2A0` at `0x005228C5` and
builds local values using literals including `SellerName`, `UnitPrice`,
`UnitCost`, `StreetName`, `Set`, `Visible`, `Hidden`, `MateriaIcon`,
`MateriaNumber`, and `HQGrade` (PE VAs `0x00F99D84`-`0x00F99DE4`). The body
checks count dword `+0x244` at `0x00522A13`, sets its loop cursor to
`+0x264` at `0x00522A1F`, advances it by `0x80` at `0x00522DB2`, and calls
`0x00944ED0` with dword `+0x230` as receiver; the first such call is at
`0x00522A50`. It calls `0x00943980` at `0x00522DCD` after the loop. The row
record base and detail-copy range are documented separately in
[`record-detail-and-buffer-constructor.md`](record-detail-and-buffer-constructor.md).

At VA `0x00522A1F`, EBP is set to object `+0x264`; the row begins at object
`+0x248`, so EBP is row `+0x1C`. In the `Set` cell path, byte `[EBP-4]`
(row `+0x18`) must be nonzero and dword `[EBP-8]` (row `+0x14`) must be
greater than 1 to select the prebuilt `Visible` object; otherwise it selects
`Hidden`. The selected object and prebuilt `Set` object are passed to
`0x00944ED0` at `0x00522D39`. The stack objects trace to the PE literals
`Visible` `0x00F99DB8`, `Hidden` `0x00F99DC0`, and `Set` `0x00F99DB4` in the
renderer setup. This describes the stored-row display branch only. The
instructions establish literal arguments and local object paths; they do not
identify upstream row writers, packet fields, server behavior, or successful
runtime display.

At VA `0x00944ED0` (RVA `0x00544ED0`), the body reads three stack dwords. It
passes the first to `0x00944850` with the original ECX at `0x00944F77`-
`0x00944F82`; a nonzero return is advanced by `8` at `0x00944F87`. The body
passes the third stack dword and a local address to `0x00914C70` at
`0x00944F99`-`0x00944FAA`, then calls `0x009425B0` with the original ECX at
`0x00944FC4`, using the saved second stack dword and intermediate pointers.
The function returns with `ret 0x0C` at `0x00944FF7`. The `0x00522830` calls
above and the `0x00532660` calls in the repeated-row path show this helper in
table updates, but its argument types, callee contracts, and application
meaning remain unresolved; no source-level prototype is assigned here.

## Byte-counted fixed-size append

The bodies at VA `0x004B6250` (RVA `0x000B6250`) and VA `0x004B6270`
(RVA `0x000B6270`) both call `0x004D7380`, load the returned object's `+0xE8`
pointer, and conditionally jump to `0x004F11C0` and `0x004F1210`, respectively.
This records the direct wrapper edges without assigning an opcode to either
edge.

At VA `0x004F1210` (RVA `0x000F1210`), a nonzero object byte `+0xC60` gates the
copy. The body reads a dword count from its argument `+0x0C`, multiplies that
count by `0x80`, and copies from argument `+0x10` to
`object+0x248 + object[+0x244] * 0x80`. It then adds the same dword count to
`object+0x244`. The immediate shift-by-7 instructions establish the `0x80`
scale; no row field interpretation is made here.

The sibling body at VA `0x004F11C0` (RVA `0x000F11C0`) uses the same object
gate, zeroes `0x0A00` bytes beginning at `object+0x248`, resets dword
`object+0x244`, and writes object byte `+0xC61` from the comparison of argument
dword `+0x10` with `1`.

## `0x5C` input records and `0x60` vector elements

At VA `0x004C77B0` (RVA `0x000C77B0`), the object dword `+0x20` is compared
with immediate `0x1DD`. With the surrounding state and identifier checks
passed, the body reads a signed byte count from argument `+8`; each source
record begins at argument `+0x0C`. It copies `0x17` dwords (`0x5C` bytes) to a
temporary record, zeroes the temporary dword at `+0x5C`, and calls
`0x004D3900` with the vector at object `+0x40`. The source cursor advances by
`0x5C` for each item.

At VA `0x004D3900` (RVA `0x000D3900`), the append helper advances the vector end
pointer by `0x60` after a successful element construction. The index helper at
VA `0x004D0100` (RVA `0x000D0100`) computes `begin + index * 0x60` after its
bounds check. Together these bodies establish a `0x5C`-byte copied portion, a
zeroed trailing dword, and a `0x60`-byte vector stride.

At VA `0x004C77F5`, the same input body tests bit 0 of argument byte `+0x0A`
before copying argument dword `+0` into object dword `+0x38` when that object
field is zero. It tests bit 2 of byte `+0x0A` at `0x004C7817`; when set, it
calls `0x004B5DF0` with value `4`. The normal record path calls that helper
with value `2`. These are branch effects only; the bits' protocol meanings are
unresolved.

## `0x258`-byte block append and indexed pointer writes

At VA `0x004C78A0` (RVA `0x000C78A0`), the object dword `+0x20` is also compared
with immediate `0x1DD`. After the state checks, object dword `+0x38` must equal
argument dword `+0`. The body tests bit 2 of argument byte `+6`; when set, it
passes value `4` to `0x004B5DF0`.

Otherwise, the body uses the vector at object `+0x50` for pointers to allocated
blocks. A new block is allocated and zeroed at size `0x1004` when needed. For
each append, the code copies `0x96` dwords (`0x258` bytes) from argument
`+0x0C` to block `+4` plus the current 16-bit used offset, then stores
`used+0x258` in the block's 16-bit end field at `+2`.

A positive signed byte count at argument `+4` drives a bounded loop over
three-byte entries in that block. Entry byte 0 is used as an index into the
vector at object `+0x40`; bytes 1 and 2 form a 16-bit length as
`(byte1 << 8) + byte2`. After bounds checks, the code writes a pointer past
the three-byte entry header to the indexed `0x60`-stride element at `+0x5C`,
then advances the block's used offset. At completion, argument byte `+6` bit 1
selects value `3` for `0x004B5DF0`; otherwise it passes value `2`. No names are
assigned to these flag bits or entries.

## Packed-bit code mapping

VA `0x00767370` (RVA `0x00367370`) is a separate code-emission path. It loads
one function argument pointer, starts a byte cursor at argument `+9`, and
checks eight bit positions in each byte. The cursor and base code advance for
256 bytes, from argument offsets `+9` through `+0x108` and code values
`0x1ADB1` through `0x1B5B0`. For each set bit, the function calls
`0x007213F0` with code `0x1ADB1 + 8 * byteIndex + bitIndex`.

Later in this body, a pointer loaded from stack slot `[esp+0x14]` at
`0x0076742E` is used to read a dword and a byte at `+8`. The dword is tested at
masks `0x1`, `0x2`, `0x4`, `0x200`, and `0x8000`; enabled paths pass fixed codes
among `0x00A91911`-`0x00A91917` to `0x007213F0`. The byte is tested at masks
`0x01`-`0x40`; enabled paths pass codes `0x1B0E5`-`0x1B0E8` and
`0x00A91918`-`0x00A9191D`. The pointer's relationship to the repeated-row,
append, and vector sites above is not established by these instructions.

The code block at VA `0x004DD391` (RVA
`0x000DD391`) adds `0x10` to ESI, pushes that pointer, sets ECX from EBX, and calls
`0x00576140` (RVA `0x00176140`). That helper loads `[ECX+4]`, then
`[ECX+0x10C]`, and tail-jumps to `0x00767370` (RVA `0x00367370`). This confirms
the static call path without assigning an opcode or wire-level meaning to the
block.

In `0x00767370`, the code reads four qwords from the EDI-based structure at
offsets `+0x109`, `+0x111`, `+0x119`, and `+0x121`, places them in a local
32-byte buffer, and passes that buffer through `0x00447260`. The returned
value is then passed to `0x00447450` with ECX set to ESI `+0x2C`. After those
calls, the function copies the word at `[EDI+4]` to `[ESI+0x80]`, the byte at
`[EDI+6]` to `[ESI+0x82]`, and the byte at `[EDI+7]` to `[ESI+0x83]`. These
are storage widths and offsets only; this observation does not assign field
meanings.

## Additional message consumer bodies

The selector-to-target rows are in
[message-id-dispatch-and-create.md](message-id-dispatch-and-create.md). The
following bodies add instruction-level copy, branch, and tail-jump observations;
they do not establish message direction, wire layout, or workflow meanings.

### `0x01C5`, `0x01C7`, and `0x01C8`

At VA `0x004B5EF0` (RVA `0x000B5EF0`), the first stack argument is read as an
input pointer. If its byte `+0x0D` equals `1`, three input dwords at `+0`, `+4`,
and `+8` are copied to the ECX-based object at `+0x88`, `+0x8C`, and `+0x90`,
and input byte `+0x0C` is copied to object byte `+0x94`. Otherwise those three
dwords and byte are zeroed. Both paths write `2` to object dword `+0x10`.

At VA `0x004B5F50` (RVA `0x000B5F50`), the body passes object pointer
`+0x98`, zero, and size `0x968` to `0x009D2110`. It stores input dwords
`+0x960` and `+0x964` at object `+0x9F8` and `+0x9FC`, then uses input dword
`+0x960` as the iteration count. Each input record and object output slot
advances by `0x50`; the loop copies selected fields from each input record into
the corresponding slot. No local upper-bound check appears before this
count-driven loop, so where that count is bounded remains unresolved. The body
writes `0x0A` to object dword `+0x10` after the loop.

At VA `0x004C9BB0` (RVA `0x000C9BB0`), the body passes object pointer
`+0xA00`, zero, and size `0x1E8` to `0x009D2110`, then copies input byte
`+0x1E0` to object byte `+0xBE0`. If the input byte equals `1`, it copies four
dwords from input `+0` through `+0x0C`, copies four entries at `0x0C`-byte
strides using two dwords and four bytes per entry, and copies four qwords from
input `+0x1C0` through `+0x1D8` to object `+0xBC0` through `+0xBD8`. If the
byte is not `1`, it calls `0x004C7710` with `0xB8B`. Both paths write `8` to
object dword `+0x10`. Other helper calls in the selected branch remain
unassigned. The [current recruitment count contract](current-recruitment-member-count.md)
joins the four input bytes `+0x1B + 0x0C*i` to the details UI and distinguishes
them from the response-status byte `+0x1E0`.

### `0x01D0` and `0x01D2`

At VA `0x004B6030` (RVA `0x000B6030`), the body passes object pointer
`+0xCC0`, zero, and size `0x280` to `0x009D2110`. It then copies five `0x80`-
byte blocks from input offsets `+0`, `+0x80`, `+0x100`, `+0x180`, and `+0x200`
to object offsets `+0xCC0`, `+0xD40`, `+0xDC0`, `+0xE40`, and `+0xEC0`, and
writes `0x1C` to object dword `+0x10`.

At VA `0x004B60C0` (RVA `0x000B60C0`), the body passes object pointer
`+0x1FC8`, zero, and size `0x140` to `0x009D2110`. It copies five `0x40`-byte
blocks from input offsets `+0`, `+0x40`, `+0x80`, `+0xC0`, and `+0x100` to
object offsets `+0x1FC8`, `+0x2008`, `+0x2048`, `+0x2088`, and `+0x20C8`, and
writes `0x20` to object dword `+0x10`.

### Support Desk FAQ boot and conditional `0x01D4`

STATIC. Ghidra CLI disassembly of the pinned `ffxivgame.exe` above was checked
against section-mapped file bytes. All addresses in this subsection are VAs.
The [entry table and visible-root step](party-root-edit-state-entry.md#entry-table)
identify `Window_SupportDeskWidget` as entry 6. The
[current form match](friend-and-ignore-list-rows.md#why-the-step-sees-a-window)
supplies the FormElement used below. A is the operation object at module
`+0x18`. Its dword `+0x10` is distinct from entry byte `+0x40`.

For a visible matching entry in state 1, `0x004CE00A..0x004CE00E` calls
`0x004CD9B0`. Store `0x004CD9F3` sets entry state 2, then its index-6 arm
`0x004CDA68..0x004CDA70` calls `0x004C0AF0` with the same FormElement and
index. That handler calls `0x004B7F90` at `0x004C0B81`, then writes entry
state 3 at `0x004C0BB6` without a local send-success check. This admission
contains no read of the Lua signal on `TextBlock_TopicTitle`.

`0x004B7F90` requires `A+0x10` zero. At `0x004B7FB5..0x004B7FC6`, it obtains
an interface through `A+8` and `0x004D74C0`, calls virtual `+0x18` and reads
the returned dword. The concrete ExcelModule table `0x01108C00` selects
`0x00C98150`, returning its `+0x14` language field, as established by the
[default table and named language fields](../resource/sqwt-plain-text-reference-lookup.md#default-table-and-named-language-fields).
The current interface and language remain inputs. At `0x004B7FCB..0x004B7FDB`
the producer writes opcode `0x01D0`, IPC length `0x18` and that application
dword. The remaining four application bytes have no local initialization
proved here. A nonnull `0x004D7460` result permits the send through
`0x004E0240` at `0x004B7FF6`. Accepted send sets `A+0x10=0x1B` at
`0x004B7FFF`. No tail-zeroing or server interpretation follows from these
instructions.

The `0x01D0` receive storage above sets `A+0x10=0x1C`. In entry state 3,
`0x004C0C04..0x004C0C07` selects its completion arm. It removes
`Info_Maker` rows, scans the five buffers in ascending `0x80`-byte order and
skips empty strings at `0x004C1652..0x004C1659`. Nonempty buffers are assigned
successive maker indices in that scan order. At `0x004C1CDA`, zero byte `A+0x14`
selects Update on `Info_Maker`, then `Call_Maker`, followed by
`TextBlock_TopicTitle.IntData.Value2=2` at `0x004C1EC3`. It clears `A+0x10`
at `0x004C1EEF` and writes entry state 4 at `0x004C1F36`. This arm does not
clear or populate `Call_Maker`. Empty Call contents therefore require a fresh
empty-maker premise, not merely an Update.

A nonzero byte `A+0x14` instead clears `A+0x10` at `0x004C1CE2` and calls
`0x004B8210` at `0x004C1CEC`. This requests `0x01D4` with
IPC length `0x18` and one explicit zero application dword
(`0x004B8238..0x004B8248`). Accepted send sets `A+0x10=0x23` at
`0x004B8270`. The `0x01D4` receiver `0x004B6160` clears `0x880` bytes from
`A+0x1748`, copies `0x80` and `0x800` bytes to `A+0x1748` and `A+0x17C8`,
and sets `A+0x10=0x24`. Entry state 3 accepts that operation at `0x004C0C0D`.
A nonempty header at `A+0x1748` clears and rebuilds Call row 0 with kind 3.
An empty header skips that rebuild (`0x004C0C41..0x004C0C48`). Both arms
Update Info then Call, publish signal 2 at `0x004C1524`, clear `A+0x10` at
`0x004C1553` and reach entry state 4. The body at `A+0x17C8` is separate
from this header projection. `A+0x14`'s current value remains unqualified.

SCRIPT. The selected root carrier is
`xivl-client-scripts:manifests/retail_lua_coverage.json` resource
`n1635q/rpuuvsq65rzn1635q.le.lpb`, `5811` bytes, SHA-256
`9f2da9b94ce160e34ba688c4f65efc7d0395ec24f8fa54c6dea70da8d53fafb3`.
Decode with `xivl-client-scripts:tools/retail_script.py` and inspect the
unluac instruction listing using zero-based PCs within each prototype. Root
prototype 5 PCs 42-57 handle signal 2 by calling `displayTopic`, `makeInformation` and `makeGMCall`, then
writing signal 10. Native writes use the same matched FormElement through
`0x004B6430 -> 0x00537DE0` and the ordinary
[property delivery](../resource/sqwt-property-change-delivery.md) admission.
Actual response arrival, current makers, root lifetime and rendered composition
remain runtime conditions.

### `0x01D7`-`0x01D9` and `0x01E1`

The wrappers at VA `0x004B61F0` (RVA `0x000B61F0`), `0x004B6210` (RVA
`0x000B6210`), `0x004B6230` (RVA `0x000B6230`), and `0x004B6320` (RVA
`0x000B6320`) load `[ECX+8]`, call `0x004D7380`, then load the returned
pointer's `+0xC8` field. A nonzero field tail-jumps to `0x004EEAF0`,
`0x00525DD0`, `0x00527EE0`, and `0x004F7F70`, respectively; a zero field
returns with `ret 4`. These branches establish no contract for the called
functions or the object field.

### `0x01DE`

At VA `0x004D0DA0` (RVA `0x000D0DA0`), the existing comparison of object dword
`+0x2130` with `0x1DB` gates the remaining path. If it matches, the body reads
object dword `+0x2110` and returns when that value is `3`, `4`, or `5`.
Otherwise it copies `0x89` dwords (`0x224` bytes) from the first argument
pointer `+8` to object offset `+0x2170`, writes `3` to the first stack argument,
and tail-jumps to `0x004B5DF0` with ECX set to object `+0x2110`. The comparison
and branch behavior do not establish meanings for these values or fields.

At VA `0x004C45B0`, a separate state path requires dword `[ESI+0x24]` to be
nonzero and dword `[ESI]` to be at most 2 before calling `0x009D5725`. It
subtracts dword `[ESI+0x08]` from that call's result and compares the low
dword with `[ESI+0x30]`; when the guarded value is greater, it passes literal
5 to `0x004B5DF0` (`0x004C45CE`-`0x004C45E3`). On the setter's accepted-state
path, `0x004B5DF0` stores its argument at the receiver's offset `+0`
(`0x004B5E05`-`0x004B5E09`). These instructions do not name the compared
fields or the helper result.

### `0x01C3`, `0x01C4`, `0x01C6`, and `0x01D1`

At VA `0x004C9B20` (RVA `0x000C9B20`), the body writes zero to an eight-byte
field at object `+0x80`, copies the first input byte there, and tests that byte.
It calls `0x004C7710` with `0xB87` when the byte is `1`, otherwise with `0xB88`;
both paths write `4` to object dword `+0x10`.

At VA `0x004C9B70` (RVA `0x000C9B70`), the body tests the first input byte and
calls `0x004C7710` with `0xB89` for `1`, otherwise with `0xB8A`. Both paths
write `6` to object dword `+0x10`.

At VA `0x004C9D60` (RVA `0x000C9D60`), the body writes zero to an eight-byte
field at object `+0xBE8`, copies the first input byte there, and calls
`0x004C7710` with `0xB8D` only when that byte is zero. It writes `0x0C` to
object dword `+0x10`.

At VA `0x004CA9D0` (RVA `0x000CA9D0`), the body passes object pointer `+0xF40`,
zero, and size `0x808` to `0x009D2110`. It copies the input's first dword to
object `+0xF40`, then copies `0x800` bytes from input `+4` to object `+0xF44`.
If the first copied byte is zero, it calls `0x004C7710` with `0xF15`. It writes
`0x1E` to object dword `+0x10`. The call to `0x009D2110` is recorded by its
arguments; this observation does not assign that helper a contract.

### `0x01D3`-`0x01D6`

At VA `0x004B6140` (RVA `0x000B6140`), if the first input byte is `1`, the body
writes `1` to object byte `+0x14` and returns. Otherwise, a byte value of `2`
leaves object byte `+0x15` untouched; any other value writes zero to `+0x15`.

At VA `0x004B6160` (RVA `0x000B6160`), the body passes object pointer `+0x1748`,
zero, and size `0x880` to `0x009D2110`. It copies `0x80` input bytes to object
`+0x1748`, then copies `0x800` bytes from input `+0x80` to object `+0x17C8`.
It writes `0x24` to object dword `+0x10`.

At VA `0x004CAA30` (RVA `0x000CAA30`), the body copies the first input byte to
object `+0x2108`. For byte value `1`, it writes `1` to object byte `+0x15` and
calls `0x004C7710` with `0xF17`; otherwise it calls that function with `0xF16`
without writing `+0x15`. Both paths write `0x26` to object dword `+0x10`.

At VA `0x004B61B0` (RVA `0x000B61B0`), if the first input byte is `1`, the body
writes zero to object byte `+0x15`, passes object pointer `+0x1748`, zero, and
size `0x880` to `0x009D2110`, then writes zero to object byte `+0x14`.
Otherwise those bytes are untouched. Both paths write `0x28` to object dword
`+0x10`.

### `0x01C9`-`0x01CF`

At VA `0x004CDB60` (RVA `0x000CDB60`), the body sign-extends the first input
byte for its `0`, `1`, and `2` case checks and copies it to object `+0xBF0`. In
case `2`, it copies four qwords from input offsets `+0x1`, `+0x9`, `+0x11`, and
`+0x19` into a local block passed to `0x004C9DA0`.

At VA `0x004C9FF0` (RVA `0x000C9FF0`), when the first input byte is `1`, the
body loads a pointer from object `+0xC4C`, dereferences it to obtain a node, and
takes the address of node `+0x8` and passes that pointer to `0x00445210`. It
compares the returned text with bytes beginning at input `+0x1`. Equality
reaches a call to `0x004D1760`; other paths do not take that call. All paths
write `0x10` to object dword `+0x10`.

At VA `0x004CDCF0` (RVA `0x000CDCF0`), the body reads a count from input `+0x4`.
When nonzero, it walks entries beginning at input `+0x8` with a `0x20`-byte
stride, calling `0x004D1270` and `0x004D2260` during each iteration. After the
loop, another branch tests the first input dword against zero. The entry layout
is in [friend list and blacklist replies](friend-and-blacklist-replies.md).

At VA `0x004CA410` (RVA `0x000CA410`), the body copies the byte at input `+0x9`
to object byte `+0xC61`, separately sign-extends it for the `0`, `1`, and `2`
case checks, and branches on those values. In case `2`, it copies qwords from
input offsets `+0x0A`, `+0x12`, `+0x1A`, and `+0x22` to a local block passed to
`0x004CA1B0`.

At VA `0x004CA600` (RVA `0x000CA600`), when the first input byte is `1`, the
body loads a pointer from object `+0xCB8`, dereferences it to obtain a node, and
takes the address of node `+0x18` and passes that pointer to `0x00445210`. It
compares the returned text with bytes beginning at input `+0x1` and reaches
`0x004D1D80` on equality. All paths write `0x16` to object dword `+0x10`.

At VA `0x004CA7E0` (RVA `0x000CA7E0`), the body reads a count from input `+0x4`.
When nonzero, it walks `0x28`-byte entries and passes the dwords at input
`+0x28` and `+0x2C` of the walking pointer, with local temporary data, through
calls to `0x004D0DF0` and `0x004D23D0`. The walking pointer starts at input
`+0x0`, so those dwords belong to the first entry, which starts at input `+0x8`.
The entry layout is in
[friend list and blacklist replies](friend-and-blacklist-replies.md).

At VA `0x004C3DE0` (RVA `0x000C3DE0`), the body reads a count from input `+0x4`
and walks entries beginning at input `+0x8` with a `0x10`-byte stride. It
compares each entry's first two dwords during a lookup; the selected path
writes entry byte `+0x8` to byte `[EDI+0x6C]`. The lookup structure and byte
meaning are not established here.
