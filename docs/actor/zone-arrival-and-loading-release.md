# Zone arrival types and loading screen release

This page maps the self `0x00CE` spawn type to what the player sees, records
how the received position and heading reach the local actor, and lists the
paths that end or strand Now Loading. The stage waits themselves are owned by
[arrival readiness](../net/seam-layout-staging.md#arrival-readiness-before-region-consumption)
and the
[arrival stages](animation-bank-routing.md#receive-case-immediate-arm-and-arrival-stages).

Binary: `ffxivgame.exe`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VA. Instructions, table cells and call sites were
decoded with Capstone from the file bytes. Call sites come from a scan for
relative calls and jumps.

Names used below: `A` CharaElement, `C` CharaActor, `P` the element container
at `A+0x7C`, "arrival active" for s16 `A+0xE4` not -1, "loading bit" for bit
`0x80` of `A+0xE8`. Payload offsets are application offsets of `0x00CE`.

## Verdict

| Claim | Tier | Section |
|---|---|---|
| Types 1 to 10 and 15 to 24 run the arrival stages. Types 0, 11 to 14 and above 24 move at once. Self type 22 does not move | STATIC | [Type table](#type-table) |
| Every staged type hides the actor at stage 0. Stage 14 plays a POP effect for types 2 to 10 and 23, else a color fade in | STATIC | [Appearance](#appearance) |
| Position, heading and the vector at payload `+0x18` reach the actor as records `0x25`, `0x24` and `0x26`. The staged copy adds record `0x27 {3,type}` | STATIC | [Position and heading](#position-and-heading) |
| The only default camera position call in the dispatcher is at stage 11 and needs the initial load flag | STATIC | [Camera](#camera) |
| Types 16 and 21 raise Now Loading and their stage 12 does not end it | STATIC | [Types that keep the screen](#types-that-keep-the-screen) |
| A type 17 or 23 message received during an active loading arrival leaves the screen up | STATIC for the order of writes and tests, INFERRED that no other route ends it | [Replacement during an arrival](#replacement-during-an-arrival) |
| Type 1 or zoning flag 1 after a SetMap that took the same-region early return waits at stage 6 | INFERRED, assumes no earlier unconsumed stage left `L+0xBA` set | [Same region](#same-region) |
| A CutScene removal with `+0xC0` or `+0x64` set starts a separate self reload that raises and ends Now Loading without a server packet and holds back arrival stages | STATIC for the route, INFERRED for when a server meets it | [CutScene reload](#cutscene-reload) |

## Type table

The switch of `0x0058B2A0` and the self test for 22 are in the
[receive case](animation-bank-routing.md#receive-case-immediate-arm-and-arrival-stages).
For the local element with zoning flag 1, type 0 becomes 1.

"Screen" is what stage 1 raises and stage 12 ends. "Fade in" is the 30 frame
request at stage 12. The last column is the stage 14 appearance.

| Type | Stages | Screen | Fade in | Appearance |
|---|---|---|---|---|
| 0, 11 to 14, above 24 | none | none | none | no record `0x27` |
| 1 | yes, destination also copied before stage 0 | Now Loading | no | color fade |
| 2 to 10 | yes | Now Loading | yes | POP effect with the type as bank |
| 15, 18 to 20, 24 | yes | Now Loading | yes | color fade |
| 16, 21 | yes | Now Loading, not ended at stage 12 | no | color fade |
| 17 | yes | plane fade, byte `A+0xEB` = 10 | yes | color fade |
| 22, self | none. Sends `0x0007` with `0xFFFFFFFF` | none | none | none |
| 23 | yes | plane fade, byte `A+0xEB` = 60 | yes | POP effect with bank 2 |

The screen columns come from `0x0058ADC0`, which keeps the loading bit for
every type except 17 and 23, and from the compares at
`0x0058A5F2..0x0058A64F`. The stage reports that the client sends on the way
are [arrival records on the wire](../net/seam-layout-staging.md#static-arrival-records-on-the-wire).

### Appearance

Stage 0 posts record `0x27 {0,type}`. CharaActor case `0x00663183` calls
`0x00661990(0)`, which sets the fourth color component to 0. Stage 14 posts
`0x27 {2,type}`. Case `0x006631CE` calls `0x0065AAB0` with the type for 2 to
10, and with 2 for 23. Every other value goes to `0x00663201`, which calls
`0x00661AB0(20)`, a change of all four color components to 1.0. The early end
posts `0x27 {2,0}`, so it takes the color fade. The
[arrival type motions](animation-bank-routing.md#arrival-type-and-revival-motions)
record the POP route.

## Position and heading

`0x005878A0` copies the stored destination into the element:

| Stored | Element field | Record | Actor case |
|---|---|---|---|
| position `A+0xC0` (payload `+0x08`) | `A+0x9C` | `0x25` | `0x00663017` |
| heading `A+0xE0` (payload `+0x14`) | `A+0xAC`, wrapped by the period at `0x00F62FE0` | `0x24` | `0x00662FF9` |
| vector `A+0xD0` (payload `+0x18`) | `A+0xB0` | `0x26` | `0x00663074` |

It posts `0x24`, `0x25`, `0x26` and then `0x27 {3,type}`, and sets mask
`0x02` in byte `A+0x274` (`0x00587A93..0x00587AA4`). Actor case `0x0066321E`
acts only when `[[C+0x118]+0xD0]` is the actor and `[[C+0x118]+0x64]` is not
null. It then calls `0x006179B0` with 0 on the latter. With a parent at `A+0x98` the
posted heading adds the parent heading and the posted position is resolved
through `0x004CFE30`.

On the actor, record `0x25` does more than move:

- calls virtual `+0x2E0` with 1
- calls `0x00844C40` on the action queue at `C+0x2858` with 6, 8 and 9
- clears bit 3 of `C+0x2B74`
- `0x0065CB80` stores the position at `C+0x11F0` and passes it to the movement
  helper at `C+0xBF0` through `0x007A7CC0`

Record `0x24` goes to `0x0065CAE0`, which passes it to the helper through
`0x007A4C30`. Record `0x26` goes to `0x0065CC60`, whose float at record `+4`
(payload `+0x1C`) is the
[floating offset](chara-turn-and-field-consumers.md#floating-offset). The later
height snap is owned by
[ground placement](ground-placement-acceptance.md).

The staged types copy at stage 3, or at stage 7 with zoning flag 1 for the
local element. Type 1 also copies on receipt (`0x0058B349..0x0058B355`), so
its actor moves before stage 0 hides it. The other
types post the same three records at once from `0x0058B366..0x0058B412`, with
the payload values and no copy into `A+0x9C` or `A+0xAC`. That arm does not
end an active arrival, so a later stage 3 or 7 moves the actor to the older
stored destination. INFERRED, from the absence of any store to `A+0xC0` or
`A+0xE4` in the arm.

## Camera

`0x0058A0CC` reads byte `+0x248` of the object at `P+0x4CC`, the
[initial load flag](position-report-cadence.md#element-gates). Stage 11 passes
that byte to `0x00563BD0` on the CameraElement at `P+0x4C4`
([getter](../resource/character-creation-camera-input.md#selection-of-camera-key-9)).
A nonzero byte runs the
[default position routine](camera-input-chain.md) `0x005636B0`. Stage 15
clears the flag through `0x0055DFE0`, so a later arrival makes no such call
until the
[PhaseGame constructor](position-report-cadence.md#element-gates) sets it
again. Computed writes to the flag were not searched. The call at stage 15 on
the CameraElement, `0x0055C510`, is `RET 4`.

The [heading flip](../net/seam-layout-staging.md#same-zone-continuation-through-stage-12)
of stage 11 also clears the passed byte, so a flipped arrival makes no default
position call. It needs `A+0xE9 & 0x3F` in `0x15..0x21` or equal to `0x23`, and
`0x0058ADC0` zeroes those bits at every message that reaches it. No writer of
them was traced.

## Loading screen release

The arrival routes to `0x004D70B0` are stage 12 and the early end
`0x0058A7F0`. The early end is called by `0x0058ADC0` and by the element
destructor. The other direct callers are listed with the
[loading bit](animation-bank-routing.md#loading-bit-and-the-temporary-gain).
The script route and the effect on the count are under
[loading end](../net/seam-layout-staging.md#nowloading-end-opacity-and-same-owner-rearm).
Stage 12 and the early end call it only when the form completion byte is set
(`0x004D7110`). With that byte clear the arrival finishes and the loading
count stays raised.

### Types that keep the screen

For types 16 and 21, `0x0058A5F6` and `0x0058A5FC` jump past both the loading
end and the plane fade. Stage 15 then stores -1 in `A+0xE4`, so a later
message finds no active arrival and the early end does nothing. The count
then stays raised until another caller of `0x004D70B0` runs, for example:

- a later staged arrival with the loading bit that reaches stage 12 or is
  ended early. Its stage 1 request finds the count already positive and starts
  nothing new
- the script native `_fadeInNowLoadingForNoticeEventJustInArea`
- stage 7 or the teardown of the [CutScene reload](#cutscene-reload)
  (`0x0058AA57`, `0x0058AB0C`)

A later type 17 or 23 arrival takes the plane fade arm and does not end it.
INFERRED. These two types fit a transfer that a script ends. No script or
capture was checked, and the callers `0x006B11C2` and `0x006B006B` were not
tied to this case.

### Replacement during an arrival

`0x0058ADC0` rewrites the loading bit and byte `A+0xEB` from the new type at
`0x0058ADC3..0x0058AE04`, before it tests the stored zoning flag at
`0x0058AE0B` and before it calls the early end at `0x0058AE62`. So the old
arrival is ended by the rules of the new type:

| Stored zoning flag | New message type 17 or 23 | Effect |
|---|---|---|
| not 1 | early end tests the cleared bit (`0x0058A858`) | runs the plane fade arm, the loading count is not ended, the new arrival does not end it |
| 1 | only the destination is replaced | the running arrival reaches stages 2 and 12 with the bit clear and takes the fade arms |

With the stored flag 1, each further message also runs the dispatcher once
(`0x0058B35C`), so it can advance the running arrival.

A replacement of any other staged type, with the stored flag not 1, ends an active
loading arrival at once when the form is complete, including one of type 16 or
21. The type compare at `0x0058A84E` reads the -1 stored just before. Types 0,
11 to 14 and above 24 do not call `0x0058ADC0` and end nothing.

### Same region

A [repeated SetMap](../net/seam-layout-staging.md#static-repeated-setmap) with
the held region leaves `L+0xBA` clear, and stage 6 waits on that byte for type
1 or zoning flag 1. It has no deadline. A SetMap with region 0 sets the byte,
and the
[consumer](../net/seam-layout-staging.md#arrival-consumes-the-staged-region)
with a zero region publishes no region operation. INFERRED. A server that
reloads in the held region either uses another type with zoning flag 0, which
skips stage 6, or supplies a SetMap that sets the byte. Which of these retail
did was not checked.

The other waits are in the
[stage table](../net/seam-layout-staging.md#same-zone-continuation-through-stage-12).
Stage 9 has a visit bound. The waits at stages 4, 8, 10 and 11 have no local
timeout.

### CutScene reload

[CutScene slot 5](../event/airship-scene-sequence.md#generic-cutscene-removal)
`0x006FCAA0` calls `0x0075B1B0` when `+0xC0` or `+0x64` is set. When the key it
passes is the self key, `0x0075B1CF` calls `0x0058BC30` on that element. This
ends any earlier run through `0x0058AAE0` and stores 1 in byte `A+0xEC`. The
other direct caller of `0x0058BC30` is the jump at `0x005628DA` in routine
`0x00562890`. A scan for relative calls, relative jumps and the absolute
address found no reference to that routine.

While `A+0xEC` is not 0 the arrival dispatcher returns at `0x0058A0AB`. Element
slot 6 runs `0x0058A8E0` (`0x0058E00A`). While `A+0xEC` is 1, it indexes table
`0x0058AABC` with bits 1 to 5 of `A+0xED`:

| Stage | Entry | Action |
|---:|---|---|
| 0 | `0x0058A93F` | `0x00589190`, then `0x004D6FE0(0,0)`: count raised, Show and opacity 1 at once |
| 1 | `0x0058A978` | waits for `0x004D70F0` to return 0 |
| 2 | `0x0058A9AE` | `0x00563C40(2)` on the object at `P+0x4C8` |
| 3 | `0x0058A9BD` | waits for dword `+0x98` of that object to be 0 |
| 4 | `0x0058A9FB` | sets the layout loading byte through `0x0059CEB0(1)`, stores `0x708` at `0x01338D34` |
| 5 | `0x0058AA1B` | waits for `L+0xB9` to be 0 or the counter to reach 0 |
| 6 | `0x0058A9CE` | advances |
| 7 | `0x0058AA3E` | with the form complete, `0x004D70B0(1)`. Requests the 30 frame fade in, stores 20 at `A+0xEE` |
| 8 | `0x0058AA8D` | counts `A+0xEE` down, then `0x005891B0` and clears `A+0xEC` |

A staged arrival received during the run stores its destination and its
stages wait. Type 1 still copies the destination on receipt. A form
that is still incomplete at stage 7 leaves the count raised, and a later
arrival that reaches stage 12 with the loading bit ends it.

## Open

- Which server messages or script states produce the CutScene reload in play.
- The effect of `0x006179B0` in the actor case of record `0x27 {3,type}`, and
  the readers of mask `0x02` in `A+0x274`.
- The identity of the object at `P+0x4C8` and of its `+0x98` wait.
- Writers of bits 8 to 13 of `A+0xE8`, which gate the heading flip.
- Camera behaviour after a later arrival, which this dispatcher does not
  command.
- No live retail session or client run was observed.
