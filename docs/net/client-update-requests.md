# Client update requests c2s 0x0130 to 0x0133

The retail client asks for refreshed state with four short serverbound
records. This page names their fields, lists what makes the client send each
one and states what the client waits for afterwards. None of the four builders
leaves a pending request, starts a timer or yields. The one related gate is a
per-group context state that holds back `_onUpdateWork` after a `/_init`
request.

The actor work range request `0x012F` is covered in
[Actor work request queue](work-request-queue.md).

| Opcode | Builder | Payload | Fields |
| --- | --- | ---: | --- |
| `0x0130` | `0x0075E860`, `0x0075E8D0` | 16 | actor, group type, group id |
| `0x0131` | `0x0075EA50` | 8 | actor, item package |
| `0x0132` | `0x0075EAC0` | 8 | owner actor, item slot, item package |
| `0x0133` | `0x0075E950` | 40 | group id, work target text |

Opcode catalog names (`UpdateGroupPacket`, `UpdateItemPackagePacket`,
`ItemWorkUpdatePacket`, `GroupWorkUpdatePacket`) are labels. They are not
established retail names.

## Identity and method

STATIC. The executable is retail `ffxivgame.exe`, 15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
VA `0x00400000`. Addresses are VAs. Instructions were read with `ghidra` CLI
`disasm`, `decompile` and `x-ref`, and with zword `callers` and
`instructions_at`.

| Builder range | Bytes | SHA-256 |
| --- | ---: | --- |
| `[0x0075E860,0x0075E8CA)` | 106 | `59209600347cffab7262887f1e26575ac552fd3bef78dbfe4b199417dd8b2409` |
| `[0x0075E8D0,0x0075E942)` | 114 | `caf05e928b21369df0c09b03362485670e2373851d5d225993358e1ce46e4607` |
| `[0x0075EA50,0x0075EAB2)` | 98 | `5eec8c7be89a7d0fb9d17f5e54e14989ff710ea01bf71c3745c5e35bc6816ffc` |
| `[0x0075EAC0,0x0075EB2B)` | 107 | `8a0aecbf0ed95629355c0ab25aa64e524eab34ef0eda903fff74e6ee9c999cd5` |
| `[0x0075E950,0x0075EA42)` | 242 | `3c936dfc360d1bc20d3932171c46cf0bd2a31c8487e06688eaf35ef3acf8129a` |

Script observations come from the installed LPB members, decoded with
`xivl-client-scripts:tools/retail_script.py`. A constant scan of the decoded
payloads of all 2671 `.lpb` files under `client/script` bounds the caller
statements. A name built at run time would not be found by that scan. Native
argument reading for these callbacks is also recorded in
`xivl-client-structs:docs/work-binder-native-contract.md`,
`achievement-target-native-contract.md`, `trophy-group-native-contract.md` and
`linkshell-rank-work-contract.md`.

Payload offsets start after the game message header. The record size that each
builder declares is the payload size plus `0x10`.

MEASURED. The `inner_opcodes` c2s table of
`xivl-captures:derived/observations.json` at
`49e41749e693c6ed06b29b4694b4ddc3baad42a2` lists `0x0133` (270 records) and
lists none of `0x0130`, `0x0131` or `0x0132`. The layouts of those three are
static only.

## Send gate shared by the four

All four submit through `0x004D6D30` to `0x004E0240` to `0x00DAE010`.
`0x004D6D30` returns 0 when the dword at its receiver `+0x174EC` is zero.
`0x004E0240` returns 0 when its `+0x234` pointer, or that object's `+0x70`, is
zero. `0x00DAE010` returns 0 when its state dword at `+0x8C` is below 1, and
in other states can also refuse. No builder or traced caller tests the result.
A record refused here is dropped with no error, no callback and no retry at
this level.

## 0x0130 group request

| Payload | Width | Field |
| --- | --- | --- |
| `+0x00` | u32 | Actor id |
| `+0x04` | u32 | Group type |
| `+0x08` | u32 | Group id, low dword, or 0 |
| `+0x0C` | u32 | Group id, high dword, or 0 |

The name "group type" is INFERRED: the two drain senders store `0x2711`
(10001) there, and `0x006C0E90` compares the same value with the dword at
group entry `+0x04`. 10001 is also a `0x017C` header type, see
[Group header request](group-header-request.md#headers-and-requests-by-type).
All four dwords are copied unchanged, with no range test. "Local actor
identity" below is the INFERRED reading of the dword at `+0x10` of the client's
local send context, reached through `0x00CC7510`.

| Sender | Trigger | `+0x00` | `+0x04` | `+0x08` |
| --- | --- | --- | --- | --- |
| `CharaBase._updateGroup` (`0x006E42E0`, call `0x006E4372`) | Script call with one int | Dword at ExecuteParameters `+0x0C` (receiver actor) | The int, no adjustment | 0 |
| `GroupBase._updateMemberAndInformation` (`0x006E2130`, call `0x006E21A4`) | Script call, no argument | Local actor identity | Dword at group entry `+0x04` | Control dwords `+0x70`, `+0x74` |
| Group drain `0x006DAE90`, call `0x006DB00E` | Incoming type 10001 group, see below | Local actor identity | `0x2711` | 0 |
| Group drain `0x006DACD0`, call `0x006DAE4F` | Type 10001 group removed | Local actor identity | `0x2711` | 0 |

The thunk names rest on the name literals in their registrars:
`_updateGroup` at `0x00FD66D4` (registrar `0x0072F1C0`) and
`_updateMemberAndInformation` at `0x00FD6820` (registrar `0x007306C0`).

The two drain senders run from `0x006CD8E0`, calls in the order `0x006DAE90`,
`0x006DACD0`, then the `0x0133` route `0x006DB9A0`.

Before these calls `0x006CD8E0` stores the currently registered type 10001
group id in the drain record at `+0x20` (`0x006C0E90`, call `0x006CDA18`).

- `0x006DAE90` sends when the record's first incoming group (`+0x10`) has type
  10001 and the id that `+0x08` points to differs from the id at `+0x20`. It
  does not send when the id that `+0x0C` points to equals `+0x20` and the
  record has no second group (`+0x14`), at `0x006DAEC0..0x006DAF03`.
- `0x006DACD0` sends when `+0x20` holds an id and a new `0x006C0E90` lookup
  finds no group of type 10001. It removes the old registration before the
  send.

The control dwords that `_updateMemberAndInformation` sends are the
[`0x017C` group id](group-work-request-and-current-consumer.md#control-group-id).

A type with a zero id therefore asks by type alone. That the server resolves it
to a group is not established by the client.

Script reach:

- No decoded payload calls `_updateGroup`. The only related name is the
  `_updateGroup_inl` declaration on `CharaBaseClass`, which returns the strings
  `self` and `_updateGroup_cpp`. No decoded payload calls that either.
- `_updateMemberAndInformation` has one call site,
  `CompanyGroup.updateMemberInformation`. `CompanyGroup.initAsCommunityGroup`
  calls it, as do `DesktopWidget.updateLinkshellMemberInformation` (community
  group type 20002) and `PopulaceLinkshellManager` for each live linkshell it
  lists. No `canRequestInformation` guard is on this path, so a loop over
  several groups sends one record per group.

Neither native waits, and no response test for `0x0130` was found. Which s2c
records the server should answer with is not established.

## 0x0131 item package request

| Payload | Width | Field |
| --- | --- | --- |
| `+0x00` | u32 | Actor id that owns the package (the receiver) |
| `+0x04` | u8 | Package code, zero based |
| `+0x05` | 3 bytes | Not written by the builder. Ignore them |

`CharaBase._updateItemPackage` (`0x006E79D0`, then `0x006E5AD0`) reads one Lua
number, `0x0078BC90` subtracts 1 and the builder keeps the low byte
(`0x0075EA78`, `0x0075EA92`). There is no range test: Lua 0 sends `0xFF`, and
values above 256 wrap.

| Script caller | Lua packages | Throttle |
| --- | --- | --- |
| `RetainerBaseClass.updateRetainerItemPackage` and its `retryRequest` timer | 1, 100, 8 | Own 1 unit throttle, see [retainer item storage](retainer-item-storage.md#package-request) |
| `CharaBaseClass.updateItemPackage` from `DesktopWidget.updateBazaarPackage` | 8 | Shared guard, then a 15 unit interval after success |
| Same from `DesktopWidget.orderBazaarWidget` | 8 | Shared guard |
| Same from `MateriaAttachAskWidget` | 6 | Shared guard |

The shared guard is the local player's `canRequestInformation` and
`recordRequestInformation`, described in
`xivl-client-scripts:docs/player-command-event-routes.md`. A call that the
guard refuses sends nothing and returns false. The native itself is unguarded.

The native waits for nothing. Contents change only when a package transaction
(`0x016D`, `0x0146`, item records, `0x016E`) arrives. Silence leaves the cached
package or no package.

One script caller does wait. In mode 3, `MateriaAttachAskWidget.initAsk`
requests package 6 of another actor and calls `setCommonTimer(5)`. Its
`updateItemList` acts only on that actor and package 6. It closes the widget
when `getItemPackageItemCount` is not 4, and otherwise shows it. Its
`processTimer` closes the widget if it is still not shown. No resend is made on
this path. The timer unit is not established.

## 0x0132 item work request

| Payload | Width | Field |
| --- | --- | --- |
| `+0x00` | u32 | Owner actor id, resolved from the item control's owner at `+0x64` through `0x00CC73B0` |
| `+0x04` | u16 | Low word of the item control's slot dword at `+0x6C` |
| `+0x06` | u8 | Item control's package key at `+0x68` |
| `+0x07` | 1 byte | Not written by the builder. Ignore it |

`xivl-client-structs:manifests/c2s_payload_decoding.json` calls `+0x04`
`workId` and `+0x06` `workValue`. The `+0x04` value is the reference's slot
(`0x006E2AF0` passes receiver `+0x6C`, the field that
`xivl-client-structs:docs/item-native-contract.md` identifies as the slot).
That the slot and package key equal the zero based codes of the item package
records is INFERRED. The variant byte at `+0x70`, which selects a linked
reference, is not sent. The callback tests neither the key value nor whether
the item still exists.

The one script route is `ItemBase._updateWork`, called only by
`NormalItemBaseClass.updateWork`, which applies the shared guard. That method is
reached through `DesktopWidget.updateItemWork`, which returns false without a
call while an event is playing. `ItemListWidget` and `MateriaRemoveWidget` call
it from `processBeforeShow` and store the result in `work.demandSync`. No read
of that field appears in either member. Neither waits for a reply.

The traced s2c route that ends in an item `_onUpdateWork` is `0x0176`, which
applies 16 work values to one entry and then calls it
([s2c 0x0176](s2c-00e4-0135-0176.md)). `0x006F73B0`, which builds the
`ItemBase` control and fires the callback, is reached from that command only.
`NormalItemBaseClass._onUpdateWork` refreshes the open item widgets through
`DesktopWidget.processUpdateItemWork`. The staged `0x0190` route applies the
same record layout without the callback.

That `0x0176` is the server's reply to `0x0132` is INFERRED from the callback.
The `0x0176` key is two dwords, not the slot and package of the request, so the
server has to know the entry's key. Whether those dwords are the item's unique
id is not established.

## 0x0133 group work request

| Payload | Width | Field |
| --- | --- | --- |
| `+0x00` | u32 | Group id, low dword |
| `+0x04` | u32 | Group id, high dword |
| `+0x08` | 32 bytes | Work target, zero filled then copied from the serialized target |

The two caller words are the group id. MEASURED: they equal the `0x017C` header
group id in 269 of 270 captured requests
([join](group-header-request.md#reference-and-group-id)). The builder zeroes the
32 byte block and then copies the whole serialized vector into it
(`0x0075E974..0x0075E9B5`) with no length test. A target longer than 32 bytes
writes past the block, and one of exactly 32 bytes has no terminator.

| Route to `0x006C72E0` | Trigger | Target | Sets context state 1 |
| --- | --- | --- | --- |
| `0x006DB9A0`, `0x006CBC90`, `0x006C8CF0` | Group drain creates a group whose work context dword `+0x18` is nonzero | `/_init` | Yes |
| `0x006C8060` | s2c `0x0007` | `/_init` | Yes |
| `0x006C84A0` | A request marker in a group work stream (s2c `0x017A`) | The marker's decoded target | No |
| `0x006C7A80` from `0x006E8890` | `GroupBase._updateWork` | Script [work name and member, optional range](group-work-request-and-current-consumer.md#_updatework-arguments-and-target) | No |

The text `/_init` is the empty work name, the separator and the member
`_init`, built at `0x0134C4B0` by `0x00F195C0`. All 270 captured requests carry
it. The captures are not joined to one of the first two routes.

`0x006C8060` runs from `0x00575F60`, which the zone consumer `0x004DC690` calls
at `0x004DCB2F` in its `0x0007` case (catalog label
`DeleteAllActorsPacket`). It walks the registered groups and asks again for each
entry that has a nonzero kind record byte `+0x26`, type 80001 (`0x13881`), the
local player as a member (`0x006C3240`) and a nonzero work context `+0x18`, see
[Removal by s2c 0x0007](group-store-transaction.md#removal-by-s2c-0x0007).

The marker route is INFERRED to be server driven paging. Stream tags
`0x60..0x81` and `0xA4` and above request their target back, see
`xivl-client-structs:docs/linkshell-rank-work-contract.md`. No script guard or
client throttle applies to it.

No decoded script outside the debugger member calls `_updateWork` on a group
object, so shipped gameplay reaches `0x0133` through the first three routes.
This reads the seven `_updateWork` call sites of
`xivl-client-scripts:lua/napi_index.json` by their receiver classes.

### What the client waits for

The answer to a `/_init` request is a group work stream (s2c `0x017A`) for the
same group that ends in the completion marker `/_init`. No traced native code
yields or times out on it. The context dword `+0x4C` records the progress:

- `0x006C8CF0` sets 1 before it sends and 2 when it has no work to request.
  `0x006C8060` sets 1 before it sends.
- `0x006C0140` sets 2 when a completion target equals `/_init`, and dispatches
  `_onUpdateWork` only while the value is 2. That first callback is
  `_onUpdateWork(nil, "_init")`.

Ordering requirements for a server:

- Send the `0x017C` header before expecting the request, and answer with the
  group id the request carries.
- End the initial data with the `/_init` completion marker. Property values
  are applied while the stream is parsed, but while the state is 1 no update
  callback fires for this context.
- A stream that is byte identical to the context's previous one returns before
  parsing (`0x006D1A30`). A second answer to a repeated `/_init` request that
  matches the retained stream byte for byte would not move the state from 1 to
  2.

The last point follows from the comparison in
`linkshell-rank-work-contract.md` and the state write at `0x006C8060`. It was
not run against a client.

The client has no resend for an unanswered request. A later `0x0007` (type
80001 only), a new group registration or another marker can send one again.

## Not established

- The retail server's handling of `0x0130`, `0x0131` or `0x0132`, and any
  captured instance of them.
- Which s2c records answer `0x0130`.
- The meaning of group types other than the numeric values above.
- The class and key of the `0x0176` lookup entry.
- Live client behavior for any of the four. No client was run.
