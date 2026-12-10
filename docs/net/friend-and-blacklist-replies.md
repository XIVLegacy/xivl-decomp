# Friend list and blacklist requests and replies

The Map pair `0x01CB` and `0x01CE` loads the blacklist and the friend list
at login. The clientbound bodies are reached through the application selector,
not through the no-op ZoneProtoDown callbacks. This page records the request
producers, both reply layouts, what each reply stores, and where the trace
stops before the two list windows.

## Input and method

Retail `ffxivgame.exe` 1.23b (`2012.09.19.0001`), `15996808` bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Ghidra CLI decompilation, disassembly and cross references. No
client ran. Tiers are STATIC (instructions or data), MEASURED (retail capture),
INFERRED and UNKNOWN. R is the social state object the selector thunks load
from `[X+0x18]`, where X is the container `+0x950` object. The chat sink thunk
`0x004C3DD0` loads the same `[X+0x18]` before `0x004C3B30`, so the name list
the sink matches is the list these bodies fill.

## Route

STATIC. Container receive function `0x004DC690` calls the selector
`0x004CE190` with ECX = container `+0x950` (`0x004DC70A`, `0x004DC715`) before
its opcode switch. The selector maps `0x01CB` to `0x004CDCF0` and `0x01CE` to
`0x004CA7E0` with the application pointer (IPC `+0x10`)
([selector](message-id-dispatch-and-create.md#selector-at-0x004ce190)). The
ZoneProtoDown callbacks `0x00DB8FA0` and `0x00DB8FD0` read nothing and are not
the consumer.

## Request producers

STATIC. Both builders write an opcode word at local buffer `+0x00`, the value
`0x18` at `+0x04` and one state dword at `+0x18` (`0x004CA137`, `0x004CA13F`,
`0x004CA147`), then send through `0x004E0240` only when `0x004D7460` is
nonzero. The sender `0x004E0240` passes the buffer pointer and a local
opcode pair to `0x00DAE010`. In its normal state (the state word at object
`+0x8C` is 3) it copies `buffer[1] - 0x10` bytes from buffer `+0x18` into the
subpacket payload, which is 8 bytes for `0x18`. States 1 and 2 do the same
copy but only when `buffer[0]` is 2, so a `0x01CB` buffer sends nothing there.
The copy starts at `+0x18`, the same offset as the state dword, so the state
dword lies past the `0x18` the buffer's size word states. So
the application is the state dword at offset 0 followed by the dword at buffer
`+0x1C`, which the builder never writes, for any state value. The capture
(below) shows both dwords as 0 for state 0.

| Builder | Opcode | Gate | State word | Effect of a send | Failure text |
| --- | --- | --- | --- | --- | --- |
| `0x004CA100` | `0x01CB` | `R+0x10` is 0 and byte `R+0xC44` is 0 | `R+0xC40` | `R+0x10` = `0x11` | `0x0E9E` |
| `0x004CA730` | `0x01CE` | `R+0x10` is 0 | `R+0xCB0` | `R+0x10` = `0x17` | `0x0E96` |

The first `0x01CB` request has no reply caller. `0x004CAF60` calls
`0x004CA100` when `0x004D7490` (container `+0x1783C`, the current id set by
the kind 2 case, see
[State-ID transition helper](state-id-transition-helper.md)) equals its
argument. The container receive case for kind `0x00CA` passes its key to it
after the element is created or found (`0x004DCCBF` to `0x004DCCEC`). So the
request follows the `0x00CA` of the current id. The 40-byte c2s subpacket is
retained once in `login.pcapng` for each opcode, with the state dword and the
other application dword both 0
(`xivl-captures:derived/payload_samples.json`, samples `c2s` `0x01cb` and
`0x01ce`). The second application dword is the one the builder leaves unwritten.

The container receive function `0x004DC690` passes the same second argument
(the subpacket source key) to the kind 2 case, which calls `0x004D9980` with
it, and to the kind `0x00CA` case, which calls `0x004CAF60` with it. So the id
the request waits for is the source of the last `0x0002` and the key it
compares is the source of the `0x00CA`, with no further join.

## Clientbound 0x01CB

STATIC, `0x004CDCF0`, with P the application pointer.

| Offset | Field | Use |
| --- | --- | --- |
| `+0x00` | Next state word | Stored at `R+0xC40` |
| `+0x04` | Entry count | Loop bound, not clamped |
| `+0x08` | Entries, `0x20` bytes each | A name read as a C string by `0x00447260` with length -1 (`0x00F67298` holds `0xFFFFFFFF`), so the scan runs to the first NUL and passes the 32-byte cell when it has none |

Each entry is appended at the tail of the list at `R+0xC4C`
(`0x004D1270` builds a `0x5C`-byte node and the body links it before the
sentinel). After the loop `R+0x10` is cleared. Then:

- A zero first dword sets byte `R+0xC44` to 1, sorts the list in place
  through `0x004D3F60` and calls `0x004CA730` to ask for the friend list. The
  comparator `0x00446EF0` is an ascending signed byte compare of the names
  ([Blacklist row order](friend-and-ignore-list-rows.md#blacklist-row-order)).
- A nonzero first dword calls `0x004CA100`, which sends the next `0x01CB`
  with that word as state, because `R+0xC44` is still 0.

The count is not checked against the packet length. MEASURED: the retail
login capture holds one s2c `0x01CB` with 648 application bytes, all zero
(`xivl-captures:derived/payload_samples.json`, sample `s2c` `0x01cb`, 664 bytes
after the 16-byte IPC header and 680 with the subpacket header). 648 is 8 plus
20 entries of 32 bytes. The one sample is the only measured extent, and the
body does not clamp the count to it. The bahamut builder sends up to `0x32`
names in a `0x666` byte payload (`bahamut:src/common/protocol/game/s2c/`
`0x01cb_send_blacklist.h`, `kSendBlacklistMaxNames`), more than the 20 of the
sample.

The chat sink compares each stored name with the sender bytewise up to the NUL
and drops the line on a match
(`xivl-client-structs:manifests/s2c_0003_map_send_message.json` lists
`FUN_004CDCF0` as the producer and `0x004C3B30` as the match).

## Clientbound 0x01CE

STATIC, `0x004CA7E0`.

| Offset | Field | Use |
| --- | --- | --- |
| `+0x00` | Next state word | Stored at `R+0xCB0` |
| `+0x04` | Entry count | Loop bound, not clamped |
| `+0x08` | Entries, `0x28` bytes each | Name at `+0x00` of the entry (C string, `0x004489C0` scans to the NUL), u64 id at `+0x20` of the entry |

Each entry builds a pair keyed by the u64 id (`0x004D0DF0`) and inserts it
into an ordered map through `0x004D23D0`, which compares the high dword and
then the low dword and returns the existing node, with no insertion, on an
equal key. The pair holds a copy of the name string and a byte that is 0 when
built. Its later writers are
[listed here](friend-and-ignore-list-rows.md#online-byte-of-a-friend). After the loop
`R+0x10` is cleared. A zero first dword clears `R+0xCB0` and calls `0x004B8180`.
A nonzero one calls `0x004CA730` again.

`0x004B8180` sends c2s `0x01D3` only when `R+0x10` is 0 and byte `R+0x15` is
nonzero, with an application of zero plus one unwritten dword (buffer `+0x18`
is written 0 and `+0x1C` is not). Byte `R+0x15` is 1 after the reset
`0x004C4220`, whose first lines write it (`0x004C4231`), so a login that
reaches the end of the friend list with state 0 sends it. The handlers of s2c
`0x01D3`, `0x01D5` and `0x01D6` also write it, a first byte of 1 in `0x01D5`
setting it and a first byte of 1 in `0x01D6` clearing it, and `0x01D3` clearing
it for any first byte other than 1 or 2
([record consumer sites](record-consumer-sites.md#0x01d3-0x01d6)).

MEASURED: the retail login capture holds one s2c `0x01CE` with 808 application
bytes, count 1, an empty name cell and the id dword `0x00C17798` at application
`+0x28`, which is `+0x20` of entry 0 (`xivl-captures:derived/payload_samples.json`,
sample `s2c` `0x01ce`). 808 is 8 plus 20 entries of 40 bytes.

MEASURED: the same capture holds one c2s `0x01D3` (40 bytes, application
dwords 0 and `0x009D9FF0`, the second one unwritten) and one s2c `0x01D3`
(all zero), both after the `0x01CE` reply by the capture's second clock
(`xivl-captures:derived/payload_samples.json`, samples `c2s` `0x01d3` and
`s2c` `0x01d3`).

## State lifetime

STATIC unless marked. R is the `RaptureSupportModuleCore` object. Its
constructor `0x004C9920` (called from `0x004CAA80` at `0x004CAB18`) and its
destructor `0x004C7550` (called from `0x004D3AF3`) call the reset `0x004C4220`,
and so does `0x004C44B0`, whose only caller is the state-ID setter
(`0x004D99CA`). `0x004C44B0` zeros X `+0x38` and
`+0x3C`, loads R from X `+0x18` and jumps to `0x004C4220`. The reset writes
`R+0x10` = 0, `R+0xC40` = 0, byte `R+0xC44` = 0 (`0x004C43A1..0x004C43AD`),
empties the blacklist list at `R+0xC48` through `0x004D17D0`, writes
`R+0xCB0` = 0 and empties the friend map at `R+0xCB4`
(`0x004C43B2..0x004C43E1`). Its first lines also write dword `R+0x10` = 0, byte
`R+0x14` = 0 and byte `R+0x15` = 1 (`0x004C422B..0x004C4231`).

The state-ID setter `0x004D9980` calls `0x004C44B0` on container `+0x950` in its
`0xC0000000` branch (`0x004D99C4`,
[State-ID transition helper](state-id-transition-helper.md#branches-at-0x004d9980)),
and that branch runs only when the setter's ID differs from the current id.
So the whole social state resets exactly when a sentinel call finds another
id current, and the current id is the sentinel afterwards. The request of
`0x004CAF60` compares the `0x00CA` key with the current id, so a `0x00CA` sent
before the next kind 2 sets an id requests nothing.

The sentinel callers in the container receive function are the arm of
`0x0007` step 6 (`0x004DCA72`, the element equals the override), the `0x00CB`
arm (`0x004DCD2D`, after its lookup of the key, the element equals the
override), the kind 4 arm (`0x004DCF18`, the s2c `0x0004` whose byte at owner
`+0x54B` is clear, which sets the byte, walks the actor map and calls the
sentinel before `0x0057A3C0`, see
[Module reset](../resource/client-music-initiators.md#module-reset)), the
`0x000E` and `0x0011` arms (`0x004DCC6C`, `0x004DCC99`, which then ask for the
lobby phases
[described here](zone-link-loss-error.md#button-handler-and-the-screen-after-it))
and the single element removal `0x004DAC20` (`0x004DAD70`, the removed pointer
equals the override). The link loss paths `0x004DA280`, `0x004DA300`,
`0x004DA380` and `0x004DAF00` also call it. The `0x0004` arm with the byte set
clears it and calls `0x004D8080(1)`, not the sentinel. No capture sample holds
an s2c `0x0004`, so which streams carry one is not measured here.

R lives in the object at container `+0x950`, which belongs to the desktop
container built once by `0x004DC3A0` from `0x004B2DF0`
([Desktop creation and lifetime](../input/chara-selection-producers.md#desktop-creation-and-lifetime)).
Nothing traced here destroys or rebuilds it on a zone change. Which of the
removal triggers a given stream reaches depends on whether the element the
override names is deleted, which is the guard `0x00575750` of the
[ID acceptance guard](id-acceptance-guard.md) and the
[current area master list](../actor/current-area-master-list.md#elements-deleted-before-the-trim)
page, INFERRED there, and on the override naming the same element as the
current id, which this page does not read.

## Window feed

STATIC for the entry table and the rows written, INFERRED and UNKNOWN for the
joins. The per frame step of
[PartyRootWidget edit-state entry](party-root-edit-state-entry.md#per-frame-step)
also serves `Window_IgnoreListWidget` (entry 4) and `Window_AddressListWidget`
(entry 5): constructor `0x004CAA80` lays the names out in that order, and the
state 1 handler `0x004CD9B0` calls `0x004CB0D0` for entry 4 and `0x004CBFF0` for
entry 5 after storing state 2.

Entry 4 (`0x004CB0D0`) copies the list at `R+0xC48`, then writes to the
`Address_Maker` data source of the window: the action `RemoveRange(0-)`,
`TextBlock_Total.IntData.Value2` with the count, `Button_Add.IntData.Value3`
0, and for each entry in list order the `Index`, the attribute `name`, the
value type `String` and the string, each followed by the action `SetAttr`. It
ends with the action `Update` and writes `Button_Add.IntData.Value2` as its
previous value plus 1, which the shipped script reads as the signal that makes
it rebuild its page
(`xivl-client-scripts:docs/ignore-list-widget-contract.md`, "Commands and
paging"). Entry 5 (`0x004CBFF0`) writes the same pair for the friend map in
two passes, each row with `name` and an `Int` attribute `online`.

The row order of the blacklist, the writers of the online byte, the two passes
of `0x004CBFF0` and the reason the step sees a loaded form are in
[Friend list and ignore list window rows](friend-and-ignore-list-rows.md).
What this page does not establish:

- That bit 0 at `+0x135` of the object at `FUN_00535690(form, 0)+0x2C` is the
  shown state of the window. INFERRED, see
  [What remains](friend-and-ignore-list-rows.md#what-remains).
- That a native write through `0x00537DE0` raises the `PropertyChanged`
  trigger of `Button_Add.IntData.Value2`. INFERRED, the same page.

## Reproduction

1. Check the executable digest.
2. Decompile `0x004CDCF0`, `0x004CA7E0`, `0x004CA100`, `0x004CA730`,
   `0x004CAF60`, `0x004B8180`, `0x00DAE010`, `0x004DC690` (kind 2, `0x00CA`
   and 4 cases), `0x004C3DD0`, `0x004C3B30`, `0x004CB0D0` and
   `0x004CBFF0`, `0x004C4220`, `0x004C44B0`, `0x004C7550` and `0x004C9920`,
   and disassemble `0x004CE226`, `0x004CE253`, `0x004DC6F2`, `0x004CA100`,
   `0x004E0240` and the sentinel call sites of `0x004D9980`.
3. Read `0x00F67298` (4 bytes, `FFFFFFFF`) and the name strings at
   `0x00F8D93C` and `0x00F8D954`.
4. Read the s2c samples (`0x01CB`, `0x01CE`, `0x01D3`) and the c2s samples
   (`0x01CB`, `0x01CE`, `0x01D3`) named above.
