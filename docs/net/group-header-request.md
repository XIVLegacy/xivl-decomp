# Group header request c2s 0x0133

The retail client sends c2s `0x0133` with an 8-byte group reference at
application `+0x00`. In the captures this reference carries all 64 bits of the
group id of an earlier s2c `0x017C` group header, with one request unmatched.
This page records that join, when requests follow headers, and the native
builder with the part of its input chain that was read.

The layouts are
[serverbound.h](https://github.com/XIVLegacy/xivl-opcodes/blob/07d137cb370e41bb9b96a693e0dc648063ea166a/structs/map/serverbound.h#L213-L223)
for `0x0133` and
[clientbound.h](https://github.com/XIVLegacy/xivl-opcodes/blob/07d137cb370e41bb9b96a693e0dc648063ea166a/structs/map/clientbound.h#L2483-L2492)
for `0x017C`. The relation-group exchange of one invitation is in
[Group invitation relation](../script/group-invitation-relation.md). The drain
that reaches the builder is described in
`xivl-client-structs:docs/client-architecture.md`, "Zone actor binding and Lua
class readiness".

This page does not establish the meaning of the header type values, the
meaning of the reference's high byte or of the `/_init` bytes, or the server's
reply to a request. Request is this page's label for the packet. The opcode
catalog names it `GroupWorkUpdatePacket`, and nothing here shows that the
client asks the server for a reply.

## Inputs and method

| Item | Identity |
| --- | --- |
| Reference and request shape | [`studies/c2s-0133-group-request-id`](https://github.com/XIVLegacy/xivl-captures/blob/842be7386fec913104be432b1a7d6ccea32c6570/studies/c2s-0133-group-request-id/README.md), which reads every c2s `0x0133` message of the 54 captures of `pcap-1.23b` from capture bytes, and its [accounting](https://github.com/XIVLegacy/xivl-captures/blob/842be7386fec913104be432b1a7d6ccea32c6570/studies/c2s-0133-group-request-id/derived/accounting.json) |
| Capture identity | The member SHA-256 values of [`sources/pcap-1.23b/manifest.yaml`](https://github.com/XIVLegacy/xivl-captures/blob/842be7386fec913104be432b1a7d6ccea32c6570/sources/pcap-1.23b/manifest.yaml). The captures are restricted inputs |
| Arrival order and timing | The `events` reader of [`tools/extractors/extract_group_combat_contracts.py`](https://github.com/XIVLegacy/xivl-captures/blob/842be7386fec913104be432b1a7d6ccea32c6570/tools/extractors/extract_group_combat_contracts.py), which orders messages by captured TCP packet, frame and subevent |
| Executable | `ffxivgame.exe`, retail 1.23b, 15996808 bytes, SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base VA `0x00400000` |
| Instruments | `ghidra-cli 0.2.2` disassembly and direct cross-references on the analyzed program, and Python 3 with Capstone 5.0.7 x86-32 over the raw PE bytes for the builder body |

Application offsets start after the 16-byte subevent header and the 16-byte
game-message header. H is the dword at `+0x08` of the game-message header, and
dH is a request's H minus a header's H. That H reads as Unix seconds is
INFERRED from its range and order. A request's reference is the u64 at
application `+0x00`. A header's group id is the u64 at application `+0x28` and
its type is the u32 at `+0x30`. A header also has an 8-byte field at `+0x18`,
which often differs from the one at `+0x28`
([study](https://github.com/XIVLegacy/xivl-captures/blob/842be7386fec913104be432b1a7d6ccea32c6570/studies/c2s-0133-group-request-id/README.md#the-two-header-id-fields)). Packet numbers are capture
packet numbers counted from 1.

A header is earlier than a request when its frame completes in an earlier
captured TCP packet on the same connection. A request follows the latest
earlier header that has its reference as group id. A resent header is one
whose group id an earlier header on the same connection already carried. A
repeat request is one whose reference an earlier request on that connection
already carried. Distinct group ids are counted once per capture and
connection.

Do not take c2s `0x0133` references from `derived/payload_samples.json`. Its
text scrub zeroes `/_init` together with printable id bytes that touch it
([study](https://github.com/XIVLegacy/xivl-captures/blob/842be7386fec913104be432b1a7d6ccea32c6570/studies/c2s-0133-group-request-id/README.md#what-the-published-samples-change)).

Evidence labels:

- MEASURED: computed from the capture bytes.
- STATIC: read directly from the instructions at the cited address.
- INFERRED: a reading that joins those facts with a stated assumption.
- NOT TRACED: not established.

## Request shape

MEASURED. All 270 requests have a 40-byte application block. Bytes `+0x08` to
`+0x0D` hold the six ASCII bytes `/_init`, and bytes `+0x0E` to `+0x27` are
zero.

## Reference and group id

MEASURED. In 269 of the 270 requests the reference equals, in all 64 bits, the
group id of an earlier header. No request matches only after discarding bits
56 to 62, and none without a full match shares its low 56 bits with an earlier
group id. The client does not clear those bits on the wire. The
[study](https://github.com/XIVLegacy/xivl-captures/blob/842be7386fec913104be432b1a7d6ccea32c6570/studies/c2s-0133-group-request-id/README.md#findings) tabulates the high byte by header type. Compare
the reference with the header field at `+0x28`, not the one at `+0x18`.

The unmatched request is at packet 838 of `war_quest_update2.pcapng`. No
header of that capture carries its reference. Its reference equals the one
group id that the type 80001 headers of nine other captures carry. That the
client held this group from before the capture began is INFERRED and not
witnessed.

## Headers and requests by type

MEASURED. The 365 headers and 270 requests lie in 16 captures. Requests followed
excludes the unmatched request.

| Header type | Headers | Requests followed | Distinct group ids | Distinct ids requested | Resent headers | Resent headers followed by a request |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 10001 | 16 | 1 | 12 | 1 | 4 | 1 |
| 10002 | 265 | 254 | 213 | 212 | 52 | 43 |
| 30001 | 65 | 1 | 1 | 1 | 64 | 0 |
| 30006 | 4 | 0 | 1 | 0 | 3 | 0 |
| 50001 | 2 | 1 | 1 | 1 | 1 | 0 |
| 80001 | 13 | 12 | 9 | 9 | 4 | 4 |
| All | 365 | 269 | 237 | 224 | 128 | 48 |

The 269 requests follow 269 different headers. They name 224 distinct ids, so
45 are repeat requests. Each repeat request follows a header that arrived after
the previous request for the same id.

## Request delay

MEASURED. The two requests of `login.pcapng` follow their headers by 19.129 and
19.493 seconds of capture time, with dH 19. The other 267 matched requests
follow by 0.112 to 2.032 seconds. Their dH is -1 in 5 requests, 0 in 243, 1 in
16, 2 in 2 and 3 in 1.

## Departures from an ask-once rule

Under a rule that asks once for each group id the first time its header
arrives, each id would be requested once and every new id promptly. The
captures depart from that rule in four ways. MEASURED for each observation.

1. The type 80001 group is asked again on later arrivals. All 13 type 80001
   headers carry one group id. Outside login, a type 80001 header and a type
   10001 header arrive in one TCP packet with one H 11 times, and a request
   follows each of those 11 type 80001 headers. Login also requests it. All 4
   resent type 80001 headers are followed by a request.
2. Some groups are not asked. Of the 237 distinct ids, 13 are never requested
   in their capture. Eleven are the type 10001 id, which all 16 type 10001
   headers carry and which only `login.pcapng` requests. The other two are a
   type 30006 id and a type 10002 id of `war_quest_update2.pcapng`. Their
   headers start at packet 498, and none of the capture's 12 requests, at
   packets 838 to 855, names either. The other 212 distinct type 10002 ids are
   each requested.
3. The login requests are late. In `login.pcapng` the type 80001 and 10001
   headers arrive at packet 959 and again at packet 961. One request for each
   id follows, at packets 1093 and 1097, with the delay given above. The type
   10001 request comes first, the reverse of the header order.
4. A resent header is sometimes asked again. Of 128 resent headers, 48 are
   followed by a request. In `combat_autoattack.pcapng` the headers of one
   type 10002 id at packets 109 and 275 have H values 21 apart, and each is
   followed by a request. The two type 50001 headers of
   `invite_join_party.pcapng`, at packets 86 and 90, share one H and have
   `+0x74` equal to 1 and then 2. One request, at packet 89, follows the first.
   In `party_battle_leve.pcapng` the type 30001 id has 65 headers. One request,
   at packet 122, follows the first, at packet 118, and none follows the other
   64.

MEASURED. The captures hold 12 s2c `0x0143` messages, in
`invite_join_party.pcapng`, `party_battle_leve.pcapng` and
`war_quest_update2.pcapng`. Each carries at application `+0x18` a group id of a
header on the same connection. None lies between two successive headers of the
id it carries there, so no repeat request has such a message for its id between
the two headers. This page does not establish what `0x0143` does.

The captures do not show which native route sent a repeat request or whether a
group left the client's store before it. The routes are on the
[group store transaction page](group-store-transaction.md#when-0x0133-is-sent).

INFERRED readings, not checked against the captures:

- A resent header of a held group replaces it and sends nothing, so a request
  after it has another cause.
- The repeat type 80001 requests most likely come from the
  [`0x0007` route](group-store-transaction.md#removal-by-s2c-0x0007). A work
  stream marker naming `/_init` is not excluded.
- A type 10002 group removed by the actor sweep of `0x0007` is inserted and
  asked again by its next header. Which captured repeats this covers is
  unknown.
- The late login requests fit the
  [tick gates](group-store-transaction.md#processor-tick-gates). The type 10001
  group is applied on the carrier's processor first, and its apply releases the
  processor that holds type 80001.
- Candidates for the unrequested type 30006 group are the non-member discard
  and a group with no synced work. No cause is established for it or for the
  unrequested type 10002 id.

## Native builder

STATIC, from `ghidra-cli` disassembly and direct cross-references.

| Step | Observation |
| --- | --- |
| Builder `0x0075E950` | Body `[0x0075E950,0x0075EA42)`, 242 bytes, SHA-256 `3c936dfc360d1bc20d3932171c46cf0bd2a31c8487e06688eaf35ef3acf8129a`, ending `RET 8`. It zeroes a 32-byte block (`0x0075E974..0x0075E984`), copies the byte vector of its second argument into it (`0x0075E9B5`), reads the two dwords at the pointer of its first argument (`0x0075E9C6`, `0x0075E9C8`), and builds a record with type `0x133` and size `0x38` (`0x0075EA09`, `0x0075EA11`). In that record the two dwords sit `0x18` bytes after the type and the 32-byte block follows them. That they are application `+0x00` and `+0x08` is INFERRED from the size and the 40-byte captured blocks. It submits the record through `0x004D6D30` (`0x0075EA26`). No instruction in it changes the two dwords |
| Its caller | The only direct caller is `0x006C72E0` at `0x006C74E7`, which passes its own second argument as the reference pointer (`0x006C74D6..0x006C74E2`) |
| Callers of `0x006C72E0` | `0x006C8E1C` in `0x006C8CF0`, `0x006C81BF` in `0x006C8060`, `0x006C87C5` in `0x006C84A0` and `0x006C7A96` in `0x006C7A80`. Wrappers at `0x006C7550`, `0x006C7570` and `0x006C7580` also call or jump to it (`0x006C7566`, `0x006C7576`, `0x006C75A2`), and no direct call, jump or stored address that reaches them was found |
| `0x006C8CF0` | Passes its second argument (`0x006C8DBF`) as the reference pointer at `0x006C8E1C`, with third argument `0x0134C4B0`. It makes that call only when the dword at `+0x18` of the object it stored at `+0xA0` is nonzero (`0x006C8E01..0x006C8E0A`), and sets that object's `+0x4C` to 1 before the call or to 2 when it skips (`0x006C8DF8..0x006C8E15`) |
| `0x006CBC90` | The only direct caller of `0x006C8CF0`, at `0x006CBD6A`. It passes its own first argument as the reference pointer (`0x006CBD5C`) |
| `0x006DB9A0` | Calls `0x006CBC90` at `0x006DB9EE` with the record's `+0x08` when `+0x10` is nonzero and `+0x2C` is zero, and at `0x006DBA2E` with `+0x0C` when `+0x14` is nonzero and `+0x30` is zero. Its only direct caller is `0x006CD8E0` at `0x006CDA49` |
| Record | `0x006CD8E0` builds it with `0x006DA9D0` (`0x006CD9FD`), which stores its third argument at `+0x08` (`0x006DAA2F`) and its fifth at `+0x0C` (`0x006DAA23`) |

So from `0x006DB9A0` to the builder each step passes on the same pointer,
and the builder copies the eight bytes unchanged. The other callers of
`0x006C72E0` reach the builder too, so a request is not proved to come from
this route alone. The work-stream route is in
`xivl-client-structs:docs/linkshell-rank-work-contract.md`.

That copy keeps all 64 bits of the reference, which agrees with the capture
join above.

## Open items

- NOT TRACED. Which of the callers of `0x006C72E0` sends each captured request.
- NOT TRACED. Which gate accounts for the login delay.
- NOT TRACED. The server's reply to a request, and the meaning of `/_init` and
  of the reference's high byte.

The [group store transaction page](group-store-transaction.md#when-0x0133-is-sent)
traces when an applied header sends a request, which callers can send another
and when none is sent. It does not join any captured request to a caller.

## Reproduction

Restore the captures, check them against the manifest, and run
`python tools/extractors/extract_c2s_0133_group_request_id.py --check` in
`xivl-captures` at the cited commit. It reproduces the request shape and the
reference join. For the type, repeat, delay and `0x0143` observations, read
each capture with the `events` reader. That reader does not return H, so read
the dword at `+0x08` of each game-message header from the same subevent.
Apply the definitions under Inputs and method. Capture time is the completion
time of a message's frame. For the native rows, verify the executable identity,
list the cited instructions with Ghidra, and take direct cross-references to
`0x0075E950`, `0x006C72E0`, `0x006C8CF0`, `0x006CBC90` and `0x006DB9A0`. Keep
executable bytes, generated listings and capture payloads outside published
artifacts.
