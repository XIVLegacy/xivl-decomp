# Friend list and ignore list window rows

The social module feeds the two list windows from the lists the Map `0x01CB`
and `0x01CE` replies fill. This page records the row order of the blacklist,
the writers of the online byte of a friend, the clientbound Map `0x01CF`, the
state machines of the two window entries, and why the per frame step can see
the window. The replies themselves are in
[Friend list and blacklist requests and replies](friend-and-blacklist-replies.md).
The entry table and the per frame step are in
[PartyRootWidget edit-state entry](party-root-edit-state-entry.md#per-frame-step).

## Input and method

Retail `ffxivgame.exe` 1.23b (`2012.09.19.0001`), `15996808` bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Ghidra CLI decompilation, disassembly and cross references, plus a
byte scan of the `.text` section for stores of the friend node byte. The forms
were read with `xivl extract-resource` from `xivl-tools`. No client ran. Tiers
are STATIC (instructions or data), MEASURED (retail capture), INFERRED and
UNKNOWN. R is the social state object of
[the replies page](friend-and-blacklist-replies.md#input-and-method) and A is
the operation word `R+0x10`.

## Blacklist row order

STATIC. The blacklist list at `R+0xC4C` is sorted by `0x004D3F60` after the
last page of `0x01CB` (`0x004CDDDA`) and after the single add of `0x004CDB60`
(`0x004CDC87`, the handler of Map `0x01C9`). Those are its only two callers.
The routine is the list sort of the C++ runtime. It splits the list into
bucket lists and merges them through `0x004D3C40`, which calls the comparator
`0x00446EF0` at `0x004D3CB9` with ECX the element of the second list and the
element of the first list pushed. A true result moves the second list's node in
front of the first, so the order is ascending under the comparator.

The comparator reads two string objects at node `+0x08`. Each holds the data
pointer at `+0x00` and the byte count including the terminating NUL at `+0x08`
(`0x00447260` writes the count as the length plus one). It takes the smaller
count, calls `0x00445B70` with it and returns true when the result is negative.
`0x00445B70` subtracts the sign-extended bytes one by one, returns the first
nonzero difference, and returns 0 when the bytes are equal at a NUL or after the
count. So the order is a signed byte compare of the names, where a name that is
a proper prefix of another sorts first because its NUL is compared, and a byte
of `0x80` or above sorts before every ASCII byte. It is case sensitive. Two
names that compare equal are the same string up to the NUL, so their relative
order is not visible in the rows.

The window copies the list in order. `0x004D37F0` builds the copy through
`0x004D2AB0`, which appends each source element before the sentinel while the
source iterator advances. Entry 4 therefore writes the rows in sorted order.

## Online byte of a friend

STATIC. A friend map node (`0x004D23D0` inserts it) holds the u64 id at node
`+0x10`, the name string from `+0x18` and the online byte at node `+0x6C`. The
pair built by `0x004D0DF0` copies the byte from a local of the caller.

| Writer | Source | Value |
|---|---|---|
| `0x004CA7E0` (`0x01CE`) | local byte set to 0 (`0x004CA89A`), copied into the pair at `0x004CA8BB` | 0 |
| `0x004CA410` (`0x01CC`, result byte at record `+0x09` equal to 1) | record byte `+0x08` copied to a local that the pair copies | the record byte |
| `0x004C3DE0` (`0x01CF`) | entry byte `+0x08`, stored at `0x004C3EB0` | the entry byte, not clamped |

A scan of `.text` between `0x004B0000` and `0x004E8000` for byte stores to a
`+0x6C` displacement finds only the store at `0x004C3EB0`. The reset
`0x004C4220` empties the map. So the byte of an entry that a `0x01CF` has not
named stays at the value the creating reply gave it.

## Clientbound 0x01CF

STATIC, `0x004C3DE0`, with P the application pointer.

| Offset | Field | Use |
|---|---|---|
| `+0x00` | Next state word | Stored at `R+0xCB0` |
| `+0x04` | Entry count | Loop bound, not clamped |
| `+0x08` | Entries, `0x10` bytes each | u64 id, then the online byte at entry `+0x08` |

Each entry looks its id up in the friend map by the lower bound and an equality
test (`0x004C3E13..0x004C3E8E`). A missing id writes nothing. After the loop A
is 0. A zero state word writes `R+0xCB0` 0 and A `0x1A`. A nonzero one calls
`0x004B7EF0`, which sends the next page.

STATIC. `0x004B7EF0` builds opcode `0x01CF`, size word `0x18` and the state
dword `R+0xCB0` at `+0x18`. It sends through `0x004E0240` only when A is 0 and
`0x004D7460` returns nonzero, and then sets A `0x19`. Its only callers are
`0x004C3DE0` and the entry 5 handler, so the online bytes are requested only
when the Friend List window is opened.

MEASURED. `xivl-captures:derived/payload_samples.json` holds two retail sessions
with this pair, `friendlist_search.pcapng` and `invite_join_party.pcapng`. Each
c2s `0x01CF` carries the state dword 0 and the second application dword that
the builder leaves unwritten. Each s2c `0x01CF` carries state 0, count 1 and one
entry for the id `0x00C17798`, 1608 application bytes, which is 8 plus 100
entries of 16 bytes. The entry byte is 0 in the first session and 1 in the
second. The id is the one of the `0x01CE` sample of
[the replies page](friend-and-blacklist-replies.md#clientbound-0x01ce).

## Friend List entry

STATIC, handler `0x004CBFF0` (entry 5) with the form E and the entry index i.
`0x004CDE10` calls it through `0x004CD9B0` when the entry state is 1 (which
stores state 2 first) and through `0x004CDAD0` when it is 3, so a state 3 entry
runs the handler on every step.

| Entry state | Action |
|---|---|
| 2 | Writes `IntData.Value3` 0 to `Button_Add`, calls `0x004B7EF0`, sets the entry to 3 (`0x004CC078..0x004CC14B`) |
| 3, A is `0x1A` | Sets the entry to 5 and A to 0 |
| 3, A is 0 | Reads `Button_Add.IntData.Value2`. The value `0x1F` or `0x15` starts the add or remove request with `Button_Add.StringData.Value2` ([builders and results](friend-and-blacklist-edits.md)) |
| 3, A is `0x14` and byte `R+0xC61` is 1, or A is `0x16` and byte `R+0xC88` is 1 | Sets the entry to 5 and A to 0, so the rows are written again after an add or remove |
| 3, A is `0x14` or `0x16` otherwise | Writes `Button_Add.IntData.Value2` as its read value plus 2 and sets A to 0 |
| 5 | Writes the rows below, then sets the entry to 3 |

The step that moves an entry to state 5 writes the rows in the same call, and the
entry is back at state 3 when it returns. State 5 copies the friend map through `0x004D3610`, which copies the tree
(`0x004D2C90`). It then writes, each as one property write through `0x00537DE0`
on the `Address_Maker` source of the form unless noted:

1. `Action` = `RemoveRange(0-)`.
2. `TextBlock_Total.IntData.Value2` = the size of the copy, which counts every
   friend.
3. First pass, over the copy in key order (the high dword and then the low
   dword, ascending), for each node whose byte is 1, with a running index that
   starts at 0: `Index`, `AttributeName` = `name`, `ValueType` = `String`,
   `StringValue` = the name, `Action` = `SetAttr`, `AttributeName` = `online`,
   `ValueType` = `Int`, `IntValue` = the byte, `Action` = `SetAttr`.
4. Second pass, the same nine writes for each node whose byte is 0, with the
   index continuing from the first pass.
5. `Action` = `Update`.
6. `Button_Add.IntData.Value2` = its read value (`0x00537FA0`, parsed with base
   10) plus 1.

A node whose byte is neither 0 nor 1 is written by neither pass, though the
total counts it. The strings at `0x00F8F2C0`, `0x00F8F3E4` (`name`) and
`0x00F8F370`, `0x00F8F494` (`Int`) were read from the image. The form root is
`Window` with `Name="Window_AddressListWidget"` and holds the
`SqwtXmlDataMaker` named `Address_Maker` (`XPath="/Address"`).

So the first pass lists the online friends and the second the offline ones,
each in id order, and the `online` attribute is the stored byte. No sort by name
is applied to the friend rows.

## Ignore List entry

STATIC, handler `0x004CB0D0` (entry 4). In entry state 2 it copies the blacklist
list (`0x004D37F0` on `R+0xC48`), then writes `RemoveRange(0-)`,
`TextBlock_Total.IntData.Value2` with the count and `Button_Add.IntData.Value3`
0, and for each node in list order the `Index`, `AttributeName` = `name`,
`ValueType` = `String`, `StringValue` and `Action` = `SetAttr`, then `Update`
and `Button_Add.IntData.Value2` as its read value plus 1. It sets the entry to 3
and sends nothing. The form root is `Window` with
`Name="Window_IgnoreListWidget"`. Entry state 3 with A equal to 0 reads
`Button_Add.IntData.Value2` for `0x1F` (add) and `0x15` (remove), and with A
`0x0E` or `0x10` and the result byte at `R+0xBF0` or `R+0xC18` equal to 1 it
sets the entry back to 2, which writes the rows again.

## Why the step sees a window

STATIC. `0x004DA680` calls `0x004CDE10` with ECX the module at container
`+0x950` and the element map at container `+0x17804` (`0x004DA82C..0x004DA839`),
after the gate on the bytes at container `+0x504` and `+0x54B` and the call to
`0x00575740` (`0x004DA680`). The three are clear in ordinary play and close the
step only after the client leaves play, between a pair of s2c `0x0004`, or after
the script engine reports an error (STATIC,
[Rapture container walk gates](rapture-walk-gate-state.md)). For each
element `0x004B6360` loads the dword at element `+0x88`, looks it up through
`0x00535960` in the widget map at `0x013369CC` (a miss returns 0), and
compares the name text of the form with the entry name.

The element map holds every FormElement. The FormElement constructor
`0x0053AF60` calls the element base constructor `0x004DAB50` at `0x0053AFA1`.
That constructor stores its first argument at `+0x88` and zero at `+0x8C`
(`0x004DABCE`, `0x004DABD4`) and enrolls `(E+0x88, E)` at container `+0x17804`
through `0x004DA9A0` at `0x004DABE6`
([Constructor attachment](../input/chara-interface-attachment.md#constructor-attachment)).
The FormElement constructor then enters itself in the widget map under the same
first argument (`0x0053B154..0x0053B16F`, `0x005420E0`), and its teardown
`0x0053AC10` looks the same id up in that map and erases the entry
(`0x0053AC10` to `0x0053EE00`). So a loaded form is visible to the step for as
long as the element lives, and the step's lookup returns the element itself.

The name text comes from `0x00535890`. It takes entry 0 of the form's map at
`+0xD4` (`0x00535690`), and from that record the object at `+0x2C`, and copies
the string that its virtual slot `+8` returns (`0x00910C80` returns the pointer
stored at `+8`). Load completion `0x005387F0` reads the same object from the load result,
compares the string at its `+8` with the literal `Window_PopupHelpWidget`, and
calls the interface at its `+0xB4`. The root `Window` of
`widget/PopupHelpWidget.form` carries `Name="Window_PopupHelpWidget"`. Both
list forms carry the entry names in their root `Name`. So the match is the
form root name, and the object tested for bit 0 at `+0x135` is the root.

## What remains

- Bit 0 at `+0x135` of that root is the effective IsVisible cell. After the
  window is attached it is the local Visibility AND the inherited value, falls on
  Hide and rises on a repeat Show (STATIC,
  [UIElement IsVisible cell](../resource/uielement-isvisible-cell.md)). The retail
  captures show it set after the first Show. UNKNOWN: which call pushes the
  Desktop's value into a Window at its attach.
- A native write through `0x00537DE0` of `Button_Add.IntData.Value2` is the same
  call a script write makes. Its change raises the property change event that
  the Button offers to its trigger collections, and the Trigger handler tests that
  event (STATIC,
  [Sqwt property change delivery](../resource/sqwt-property-change-delivery.md)).
  INFERRED: that the collections hold the Style trigger and that its property name
  resolves to the `IntData.Value2` descriptor.
- UNKNOWN: whether the script has bound `Button_Add` before the first step
  writes it.
- UNKNOWN: the meaning of the second application dword of the c2s `0x01CF`,
  which the builder leaves unwritten.
- The gate `0x004D7460` of the sender, taken as open for the shipped requests
  because the retail capture holds them.

Also observed: `0x004CDE10` calls `0x004B8180` once the seconds clock at module
`+0x20` is more than `0xB3` ahead of its stored value and then stores the clock
(`0x004CDE10`, after the element walk), so c2s `0x01D3` is also resent every
`0xB4` seconds under the gates of
[the replies page](friend-and-blacklist-replies.md#clientbound-0x01ce).

## Reproduction

1. Check the executable digest.
2. Decompile `0x00446EF0`, `0x00445B70`, `0x004D3C40`, `0x004D3F60`, `0x004D37F0`,
   `0x004D2AB0`, `0x004C3DE0`, `0x004B7EF0`, `0x004CA410`, `0x004CA7E0`,
   `0x004CBFF0`, `0x004CB0D0`, `0x004CD9B0`, `0x004CDAD0`, `0x004CDE10`,
   `0x004B6360`, `0x00535890`, `0x00535690`, `0x005387F0`, `0x0053AF60` and
   `0x004DAB50`, and disassemble `0x004D3C90..0x004D3CC0`, `0x004C3E13..0x004C3EB3`
   and `0x004DA82C..0x004DA839`.
3. Scan `.text` for `88 /r` and `C6 /0` stores with displacement byte `0x6C`
   between `0x004B0000` and `0x004E8000`.
4. Read the strings at `0x00F8F2C0`, `0x00F8F370`, `0x00F8F3E4`, `0x00F8F494`,
   `0x00F8F260`, `0x00F8F270` and `0x00F8F278`.
5. Read `0x01CF` samples of both directions from
   `xivl-captures:derived/payload_samples.json`.
6. Extract `widget/AddressListWidget.form`, `widget/IgnoreListWidget.form` and
   `widget/PopupHelpWidget.form` and read the root `Name`.
