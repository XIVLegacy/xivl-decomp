# Zone arrival types and loading screen release

This page maps the `0x00CE` spawn type to what the player sees for the self
actor and for [other actors](#arrivals-of-other-actors), records how the
received position and heading reach the actor, and lists the paths that end or
strand Now Loading. The stage waits themselves are owned by
[arrival readiness](../net/seam-layout-staging.md#arrival-readiness-before-region-consumption)
and the
[arrival stages](animation-bank-routing.md#receive-case-immediate-arm-and-arrival-stages).

Binary: `ffxivgame.exe`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image base
`0x00400000`. Addresses are VA. Instructions, table cells and call sites were
decoded with Capstone from the file bytes. Call sites come from a scan for
relative calls and jumps.

"Local" means the element that `0x004D86B0` returns.

Names used below: `A` CharaElement, `C` CharaActor, `P` the element container
at `A+0x7C`, "arrival active" for s16 `A+0xE4` not -1, "loading bit" for bit
`0x80` of `A+0xE8`. Payload offsets are application offsets of `0x00CE`.

## Verdict

| Claim | Tier | Section |
|---|---|---|
| Types 1 to 10 and 15 to 24 run the arrival stages. Types 0, 11 to 14 and above 24 move at once. Self type 22 does not move | STATIC | [Type table](#type-table) |
| Every staged type hides the actor at stage 0. Stage 14 plays a POP effect for types 2 to 10 and 23, else a color fade in | STATIC | [Appearance](#appearance) |
| An arrival of another actor runs the same stages with no waits, no loading screen, no fade in and no `0x0007`. Its appearance follows the same type table | STATIC | [Arrivals of other actors](#arrivals-of-other-actors) |
| Every `0x00CE` for another actor releases a lock and the cursors on that actor | STATIC | [Arrivals of other actors](#arrivals-of-other-actors) |
| Position, heading and the vector at payload `+0x18` reach the actor as records `0x25`, `0x24` and `0x26`. The staged copy adds record `0x27 {3,type}` | STATIC | [Position and heading](#position-and-heading) |
| The only default camera position call in the dispatcher is at stage 11 and needs the initial load flag | STATIC | [Default position](#default-position) |
| The destination copy of a staged self arrival resets the camera. The reset seats an unlocked camera behind the heading and writes neither the camera key nor the distances | STATIC for the calls and stores, INFERRED that the seat reads the arrival heading | [Camera](#camera) |
| Types 16 and 21 raise Now Loading and their stage 12 does not end it | STATIC | [Types that keep the screen](#types-that-keep-the-screen) |
| A type 17 or 23 message received during an active loading arrival leaves the screen up | STATIC for the order of writes and tests, INFERRED that the arrival itself never ends it | [Replacement during an arrival](#replacement-during-an-arrival) |
| Type 1 or zoning flag 1 after a SetMap that took the same-region early return waits at stage 6 | INFERRED, assumes no earlier unconsumed stage left `L+0xBA` set | [Same region](#same-region) |
| `_fadeInAfterWarp` raises Now Loading. A later staged arrival with the loading bit other than type 16 or 21, or `_resetFade` before the warp ends, ends it | STATIC | [Script natives](#script-natives-that-raise-and-end-the-screen) |
| `_fadeInNowLoadingForNoticeEventJustInArea` ends Now Loading for any count while the player has an event owner or staged target | STATIC | [Script natives](#script-natives-that-raise-and-end-the-screen) |
| Retail self `0x00CE` records in the captures use types 1, 2 and 15 only, and the recorded guildleve warp uses type 2 | STATIC (capture bytes) | [Retail sequences](#retail-sequences) |
| A CutScene removal with `+0xC0` or `+0x64` set starts a separate self reload that raises and ends Now Loading without a server packet and holds back arrival stages | STATIC for the route, INFERRED for when a server meets it | [CutScene reload](#cutscene-reload) |

## Type table

The switch of `0x0058B2A0` and the self test for 22 are in the
[receive case](animation-bank-routing.md#receive-case-immediate-arm-and-arrival-stages).
For the local element with zoning flag 1, type 0 becomes 1.

"Screen" is what stage 1 raises and stage 12 ends. "Fade in" is the 30 frame
request at stage 12. Both apply to the local element only. The last column is
the stage 14 appearance.

| Type | Stages | Screen | Fade in | Appearance |
|---|---|---|---|---|
| 0, 11 to 14, above 24 | none | none | none | no record `0x27` |
| 1 | yes, destination also copied before stage 0 | Now Loading | no | color fade |
| 2 to 10 | yes | Now Loading | yes | POP effect with the type as bank |
| 15, 18 to 20, 24 | yes | Now Loading | yes | color fade |
| 16, 21 | yes | Now Loading, not ended at stage 12 | no | color fade |
| 17 | yes | plane fade, byte `A+0xEB` = 10 | yes | color fade |
| 22, self | none. Sends `0x0007` with `0xFFFFFFFF` | none | none | none |
| 22, other actors | yes | none | none | color fade |
| 23 | yes | plane fade, byte `A+0xEB` = 60 | yes | POP effect with bank 2 |

The screen columns come from `0x0058ADC0`, which keeps the loading bit for
every type except 17 and 23, and from the compares at
`0x0058A5F2..0x0058A64F`. The stage reports that the client sends on the way
are [arrival records on the wire](../net/seam-layout-staging.md#static-arrival-records-on-the-wire).

### Appearance

Stage 0 posts record `0x27 {0,type}`. CharaActor case `0x00663183` calls
`0x00661990(0)`, which sets the fourth component, the alpha, of color lane 1 of
the fade object at `C+0x1530` to 0 without a ramp. The lane is a factor of the
[model alpha](actor-visibility.md#spawn-fade), so the
[visibility gate](actor-visibility.md#gate-evaluation) hides the actor and
removes it from targeting while the gate is active. Stage 14 posts
`0x27 {2,type}`. Case `0x006631CE` calls `0x0065AAB0` with the type for 2 to
10, and with 2 for 23. Every other value goes to `0x00663201`, which calls
`0x00661AB0(20)`, a linear change of all four color components from their
current values to 1.0 over 20 frames. The early end posts `0x27 {2,0}`, so it
takes the color fade. The
[arrival type motions](animation-bank-routing.md#arrival-type-and-revival-motions)
record the POP route.

STATIC. `0x0065AAB0` stores a bank that differs from `C+0x1174` there and sets
bit `0x800000` of `C+0x2B70`. The same bank again does nothing. The actor tick
calls `0x0065AAD0`, which queues the effect, clears the bit and stores -1 at
`C+0x1174`, only when the model batches are ready (`0x00846540`), virtual
`+0x258` is nonzero and virtual `+0x2DC` is 0 (`0x0066811C..0x0066815E`). The
deactivation `0x00664460` keeps both the bit and the bank, so a pending POP
effect survives a model load and starts once the model is applied.

### POP color clips

MEASURED with `tools/scb_clip_scheduler.py` on the installed files
`client/vfx/pop/0002` to `0011`. The main scheduler of each bank `0002` to
`0010` holds three `RaptureCharaColorFadeClip` records, all with mask `0xF` and
bit 31 of the mask clear, so each fade starts from the current value. Clip 1
targets color 1.0 and alpha 0, clip 2 alpha 1 with a color of about 1.7 to 1.9,
and clip 3 returns the color to 1.0. The table gives start frame and duration.

| Bank | Clip 1 | Clip 2 | Clip 3 |
|---|---|---|---|
| `0002`, `0004`, `0006`, `0008`, `0009`, `0010` (byte-identical) | 0, 0 | 14, 15 | 29, 10 |
| `0003` | 0, 1 | 14, 15 | 29, 10 |
| `0005` | 0, 0 | 22, 15 | 37, 10 |
| `0007` | 0, 0 | 16, 10 | 26, 20 |

The sound and the ActionClip of these banks start at tick 0. Bank `0011` has no
color or sound clip, and no spawn type selects it. The durations are in
[frames of 30 a second](model-state-color-transitions.md#shared-color-fade-storage).
INFERRED. The start frames take
[10000 ticks](../resource/cut-scheduler-clip-timing.md#time-unit) to a frame.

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
null. It then calls the [camera reset](#camera) `0x006179B0` with 0 on the
latter. With a parent at `A+0x98` the posted heading adds the parent heading
and the posted position is resolved through `0x004CFE30`.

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

STATIC. Record `0x27 {3,type}` runs the
[camera reset](camera-input-chain.md#reset-and-seats) with flag 0, under the
view actor test [above](#position-and-heading). The reset seats keys 0 to 3
from the heading of the follow target, keeps the context key and the distance
slots, and does not seat the lock keys 4 to 7.

| Self arrival | Reset |
|---|---|
| Types 2 to 10, 15 to 21, 23 and 24 | At stage 3, or at stage 7 with zoning flag 1 |
| Type 1, including type 0 with zoning flag 1 | At each receipt and again at stage 3 or 7 |
| Type 0 with flag 0, 11 to 14, above 24 | None. Under key 0 a move of more than 10.0 still seats through the [position jump](camera-held-keys-and-lock-aim.md#position-jump) |
| Type 22 | None |

`0x007A4C30` writes the current and the target angle together
(`0x007A4C30..0x007A4CBC`), so the actor does not turn gradually. INFERRED.
The seat reads the arrival heading and position, provided that the actor is the
follow target, that records arrive in post order and that actor slot `+0x94`
returns that angle.

INFERRED. For an unlocked camera the mode and the wheel distance survive a
staged arrival, while an orbit yaw and pitch are lost. This holds when the
`CameraActor` object survives the warp and stage 11 makes no
[default position](#default-position) call, which restores the distances. While
geometry is absent the camera queries miss and the eye stands at its seat
distance.

### Default position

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

The count is the dword at `+0x21C` of the NowLoading object. The effect of an
end on the count, the timer and the window is under
[loading end](../net/seam-layout-staging.md#nowloading-end-opacity-and-same-owner-rearm).
A scan of the code section for relative calls and jumps to `0x004D70B0`,
`0x004D7030`, `0x0056A7C0` and `0x0056A6D0` finds these release routes.
Computed calls and direct stores to the count were not searched.

| Route | Call | Kind | Condition |
|---|---|---|---|
| Arrival stage 12 | `0x0058A60E` | forced end | local element, form complete, loading bit set, type not 16 or 21 |
| Arrival early end `0x0058A7F0` | `0x0058A866` | forced end | local element, active arrival, form complete, loading bit set |
| [CutScene reload](#cutscene-reload) stage 7 and teardown | `0x0058AA57`, `0x0058AB0C` | forced end | that run |
| `_fadeInNowLoadingForNoticeEventJustInArea` | `0x0075B514` from `0x006E331C` | forced end | [player target test](#script-natives-that-raise-and-end-the-screen) |
| `_resetFade` | `0x0075B514` from `0x006E32D3` | forced end | byte `+0x166` of the player set by `_fadeInAfterWarp` |
| Error dialog Button handler `0x004DB5B0` | `0x004DB648` | forced end, argument 1 | NowLoading object present. Every arm reaches it except button value 0 with a non-null phase controller |
| [BootupManager](../input/sqwt-creation-pointer-joins.md) command 22 | `0x006B11C2` | forced end | title and boot flow |
| BootupManager command 20 | `0x006B117E` (`0x004D7030`) | one decrement | title and boot flow |
| Routine `0x006AF200`, which queues BootupManager commands | `0x006B006B` | forced end, argument 0 | title and boot flow, INFERRED from its callers |

Stage 12 and the early end test the form completion byte (`0x004D7110`)
first. With that byte clear the arrival finishes and the loading count stays
raised. The other routes call the wrapper without that test.

A scan for relative calls and jumps to `0x004D6FE0` and `0x004D7070` finds
that a request for Now Loading comes from arrival stage 1, the CutScene reload,
`_fadeInAfterWarp`, the dialog callback `0x00886440` (`0x0088647C`) and
BootupManager command 19 (`0x006B115B`) or 21 (`0x006B11A0`). The command
numbers are the case indexes of table `0x006B25EC` in the BootupManager
update `0x006B0220`, plus one. The captured initial entry is a type 1 arrival
([retail sequences](#retail-sequences)), so its stage 12 is the in-world end
of the screen at login. INFERRED.

### Types that keep the screen

For types 16 and 21, `0x0058A5F6` and `0x0058A5FC` jump past both the loading
end and the plane fade. Stage 15 then stores -1 in `A+0xE4`, so a later
message finds no active arrival and the early end does nothing. The count
then stays raised until one of the [release routes](#loading-screen-release)
runs. Within a play session these are:

- a later staged arrival with the loading bit that reaches stage 12 or is
  ended early. Its stage 1 request finds the count already positive and starts
  nothing new
- the script natives
  [below](#script-natives-that-raise-and-end-the-screen). Every
  `CutScene.startCutScene` calls
  `_fadeInNowLoadingForNoticeEventJustInArea` before it loads the cutscene, so
  an event that starts one ends the screen when the native's player target
  test passes (INFERRED)
- stage 7 or the teardown of the [CutScene reload](#cutscene-reload)
- the error dialog handler

A later type 17 or 23 arrival takes the plane fade arm and does not end it.
INFERRED. These two types fit a transfer that a script or cutscene ends. No
capture of types 16 or 21 was found (see
[retail sequences](#retail-sequences)).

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
skips stage 6, or supplies a SetMap that sets the byte. The
[recorded warps](#retail-sequences) use both: flag 1 follows a self `0x00E2`,
whose [stored byte](../net/seam-layout-staging.md#static-who-sets-0xbc) makes
the next SetMap stage even a held region, and the moves without a SetMap use
flag 0.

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
| 2 | `0x0058A9AE` | `0x00563C40(2)`, the [cut stop request](../resource/client-music-initiators.md#stop-requests-and-the-mode-dword), on the [CutManagerElement](../resource/character-creation-camera-input.md) at `P+0x4C8` |
| 3 | `0x0058A9BD` | waits for dword `+0x98` of that element to be 0 |
| 4 | `0x0058A9FB` | sets the layout loading byte through `0x0059CEB0(1)`, stores `0x708` at `0x01338D34` |
| 5 | `0x0058AA1B` | waits for `L+0xB9` to be 0 or the counter to reach 0 |
| 6 | `0x0058A9CE` | advances |
| 7 | `0x0058AA3E` | with the form complete, `0x004D70B0(1)`. Requests the 30 frame fade in, stores 20 at `A+0xEE` |
| 8 | `0x0058AA8D` | counts `A+0xEE` down, then `0x005891B0` and clears `A+0xEC` |

A staged arrival received during the run stores its destination and its
stages wait. Type 1 still copies the destination on receipt. A form
that is still incomplete at stage 7 leaves the count raised, and a later
arrival that reaches stage 12 with the loading bit ends it.

## Arrivals of other actors

STATIC, except where marked. The receive case and the type switch are shared,
so types 1 to 10 and 15 to 24 are staged for every element. For an element that
is not local, type 0 stays immediate with either zoning flag, and type 22 is
staged because its early exit needs the self actor ID.

Before the type switch, `0x0058B2A0` passes a non-local element to `0x00563920`
when the TargetElement exists (`0x0058B2BC..0x0058B2CB`). Every such `0x00CE`,
of any type, therefore
[releases the lock and the cursors](../net/target-lock-decide-senders.md#other-lock-and-select-callers)
that hold the actor.

In the [state machine](animation-bank-routing.md#receive-case-immediate-arm-and-arrival-stages)
a non-local element passes stages 1, 2 and 4 to 13 without a test, wait or
action. The remaining stages act as follows:

| Stage | Slot 6 update after receipt | Action |
|---:|---|---|
| 0 | on receipt | hides the actor |
| 3 | 2nd | copies the destination and posts the pose, with either zoning flag. No record `0x27 {1,type}` |
| 14 | 13th | starts the [appearance](#appearance) |
| 15 | 14th | ends the arrival and stores 1 at [`0x01338D28`](../net/seam-layout-staging.md#static-arrival-records-on-the-wire). Sends no `0x0007` |

INFERRED for the update counts. The call on receipt runs stages 0 and 1. Each
later call comes from element slot 6 (`0x0058DFBA`), once per frame and ahead of
the [combat drain](../net/combat-result-element.md#drain), and runs one stage.
Two guards hold for any element: the dispatcher does nothing while `A+0xEC` is
nonzero (`0x0058A0A4`) or while `0x004D7340` returns null (`0x0058A0BC`).

Later messages change a running arrival as follows:

- A staged `0x00CE` with the stored flag not 1 takes the early end, which posts
  `0x27 {2,0}`, and starts a new arrival that hides the actor again.
- With the stored flag 1 it replaces the destination and runs one extra stage.
  Only stage 3 copies the destination, or each receipt when the stored type is
  1, so with another type a destination replaced after stage 3 is never applied
  by that arrival.
- An immediate type ends nothing.
- The `0x00CF` case has no arrival test and does not write the stored
  destination. INFERRED. A `0x00CF` received before stage 3 is undone by it, and
  the actor stands at the `0x00CE` pose until the next `0x00CF`.

The element destructor also runs the early end (`0x0058E8F7`).

### Hide on a fresh spawn

STATIC for the calls. When a ready appearance bank is
[applied](appearance-dirty-apply.md#event-to-renderer-handoff), the
deactivation calls `0x00842B40` on `C+0x1530`. This writes 1.0 to the current
and target values of color lane 1 and 0 to the spawn ramp. Activation
(`0x00843500`) does not write the lane.

INFERRED. The `0x00D6` of a fresh spawn follows its `0x00CE`, so its apply
undoes the hide of stage 0. If it runs before stage 14, a color fade type shows
only the [spawn fade](actor-visibility.md#spawn-fade). An actor that keeps its
model, such as one that warps within the zone, stays at alpha 0 until stage 14
starts its appearance.

### Captured types

MEASURED over the 54 captures of `xivl-captures:sources/pcap-1.23b`, each
checked against its manifest hash. NPC, monster and object IDs carry type 0
flag 0 in 919 records and type 7 flag 0 in 4. The only other staged type on an
actor other than the recording player is one type 2 record. The type 7 and
type 2 records are all in `party_battle_leve.pcapng`:

- Type 7: monsters `0x45100D56`, `0x45100D57`, `0x45100D59` and `0x45100D5A`,
  each with `0x00CA`, `0x016B`, `0x00D0`, `0x00CE`, a `0x00CF` with the same pose
  and `0x00D6`, in that order.
- Type 2, flag 0: player `0x029B27D3`, with no new `0x00CA`. The position is
  about 140 units from its last `0x00CF`. By capture time its `0x00CB` follows
  2.9 seconds later. The recording player gets its own type 2 to nearly the same
  point 4.3 seconds after the first record, and `0x029B27D3` then gets a new
  `0x00CA` with type 0.

## Script natives that raise and end the screen

The MyPlayer table cells `+0x100`, `+0x104` and `+0x108` (vtable
`0x00FD785C`) hold `0x006E3260`, `0x006E32A0` and `0x006E32F0`. Their Lua
names are fixed by the bridges that registration strings reach:
`_fadeInAfterWarp` (bridge `0x006DE7B0`, registration `0x00732250`),
`_resetFade` (bridge `0x006DE7C0`, registration `0x007323A0`, string
`0x00FD6988`) and
[`_fadeInNowLoadingForNoticeEventJustInArea`](../net/kick-dispatcher-clearer.md#ghidra-corrections-and-lua-binding).

| Native | Native body | Effect on the screen |
|---|---|---|
| `_fadeInAfterWarp` | `0x006E3260` calls `0x0075B500` (`0x004D6FE0(0, 0)`), then setup-all `0x0075B300`, then sets byte `+0x166` | Raises the count and shows the window at once. The second argument 0 increments even over a positive count. Arrival stage 2 passes at once because the wait byte `N+0x228` is 0 |
| `_resetFade` | `0x006E32A0` requests a zero frame clear of the plane fade (`0x0075B490(0)`) and clears `+0x165`. With `+0x166` set it calls `0x0075B510` (forced end) and teardown `0x0075B330`, then clears `+0x166` | Ends a screen that `_fadeInAfterWarp` left up |
| `_fadeInNowLoadingForNoticeEventJustInArea` | `0x006E32F0` returns when `+0x128` and `+0x12C` both equal the sentinel dword at `0x0130C778`. Else it calls `0x0075B510` and stores the sentinel in both | Forced end, independent of which code raised the screen |

Byte `+0x166` is set by `_fadeInAfterWarp` and cleared by `_resetFade`, the
[post warp gate](../net/s2c-0193-native-state.md#warp-end-release)
(`0x008A4527`) and the constructor (`0x006F92D7`). Those are the byte stores
with a 32 bit displacement `0x166` found in `0x006D0000..0x008B0000`. The
post gate calls `0x0075B330` and does not end Now Loading. Arrival stage 13
and the local element's early end can reach it through
[`0x00589030`](../net/s2c-0193-native-state.md#warp-end-release), which needs
the pre warp bit set and a LuaActorImpl to dispatch the post call. After an
arrival that reaches the gate, `_resetFade` no longer forces an end.
INFERRED.

`+0x128` holds the owner of the running event. MyPlayer slot 30
`0x006F3420` writes it from the event descriptor
([copy](../resource/sqwt-command-parameter-consumer.md)), including the
non-sentinel constant `0xA0F05E29` for event category bytes 1, 2 and `0x14`
(initializer `0x00F17FD0`, dword `0x0134B78C`).
`+0x12C` holds a
[staged Notice target](../event/notice-widget-lifetime.md#fresh-notice-dispatch).
INFERRED. A script that runs inside a server ordered event therefore passes
the test once, and a second call in the same event does nothing unless one of
the fields was written again.

Callsites are listed in `xivl-client-scripts:lua/napi_index.json`, and file
identities in `xivl-client-scripts:manifests/scripts.json`. The roles below
are read from the hash matched decompiled scripts.

| Native | Script sites |
|---|---|
| `_fadeInAfterWarp` | `QuestBaseClass.startFadeInCutSceneAfterWarp` (skipped in the zone named `test`), `ElevatorStandard`, `PopulaceBountyPresenter`, `PopulaceChocoboLender`, `PopulaceCompanyWarp`, `ChocoboRideCommand`, `LoginEventCommand`, `InstanceRaidBaseClass.failedEvent` and `exitCutScene` |
| `_resetFade` | the `_onEventCancel` of `NpcBaseClass` (talk, push, emote and command event names), of `DirectorBaseClass` (`noticeEvent`) and of `InstanceRaidBaseClass` |
| `_fadeInNowLoadingForNoticeEventJustInArea` | `CutScene.startCutScene`, `QuestBaseClass.questBaseRewardSeting`, the three opening quests `man0l0`, `man0g0`, `man0u0`, `InstanceRaidBaseClass.startEvent` without a cutscene and `reloginEvent`, `relogin` of `RaidFst0Dungeon03` and `RaidRoc0Dungeon01`, and one site in the test director `OccupancyPlayersTest` |

The `_fadeInAfterWarp` sites call it where a script would otherwise fade back
in. INFERRED. A script uses it to hold the screen until the warp that the
server sends. No route that ends it on a client timeout was found.

A cancel of the event reaches `_onEventCancel`, and for the classes above
`_resetFade` then ends the screen if byte `+0x166` is still set. Which cancel reaches the callback depends
on the event record kind, so a server cancel is not a general recovery. The
[cancel routes](../event/event-cancel-routes.md#the-cancel-boolean) record
that a server ordered record runs the callback only for a true reason.

## Retail sequences

STATIC, from capture bytes of `xivl-captures:sources/pcap-1.23b`, decoded
with `xivl-captures:tools/extractors` (`events()`), with each capture checked
against its manifest hash. The
[self position study](https://github.com/XIVLegacy/xivl-captures/blob/main/studies/seam-self-position-block/README.md)
classifies every self `0x00CE` in the set. Their types are 1 (initial entry
and seamless blocks), 2 and 15, and none is 16, 17, 21 or 23.

Every self `0x00E2` in the captures carries the value that the following self
`0x00CE` has as its type (2 or 15). The client does not read it as a type
([`0x00E2` effects](../net/e2-selector-state.md#conditional-effects)).

| Recorded move | Server records in order | Arrival |
|---|---|---|
| Aetheryte teleport, return to inn, inn exit door | event `0x0131`, self `0x00E2`, about 6 seconds, `0x0005` SetMap, self `0x00CE` | type 2 (teleport, return) or 15 (door), flag 1 |
| Guildleve warp point (`eventTalkGuildleveWarp`, `party_battle_leve.pcapng`) | `0x0131`, `0x00E2`, self `0x00CE` in one frame, no SetMap | type 2, flag 0 |
| `war_quest_update2.pcapng` | `0x0131`, `0x00E2`, self `0x00CE` in one frame, no SetMap | type 2, flag 0 |

`gridania_to_coerthas.pcapng` holds one more type 15 flag 1 move after a
self `0x00E2` and a SetMap. There the `0x00E2` precedes the last `0x0131` by
about 3 seconds.

The captures hold one client `0x0007` with `0xFFFFFFFF` after each of these
moves. The client's
[arrival stage 15](../net/seam-layout-staging.md#static-arrival-records-on-the-wire)
sends it, so a server can read it as the end of the arrival. INFERRED.

## Open

- Which server messages or script states remove a CutScene control that has
  `+0xC0` or `+0x64` set, and so produce the CutScene reload in play. The
  [generic removal routes](../event/airship-scene-sequence.md#generic-cutscene-removal)
  are known.
- The readers of mask `0x02` in `A+0x274`.
- The meaning of the nonzero values of the CutManagerElement dword `+0x98`.
- Which retail situation sends arrival types 16, 17, 21 and 23. The captures
  hold none. For actors other than the recording player they hold only
  [types 0, 2 and 7](#captured-types).
- UNPROVED: whether stage 14 of a fresh spawn falls before or after its model is
  applied, and whether the first slot 6 update after a packet runs in the same
  frame as the packet.
- UNPROVED: the audible range of the POP sound on another actor.
- Writers of bits 8 to 13 of `A+0xE8`, which gate the heading flip.
- Whether a loading warp destroys and rebuilds the self actor object or the
  `CameraActor`. For keys 0 to 3 a rebuilt self actor gives the same view,
  because both routes run the same seat.
- Whether the [CutScene reload](#cutscene-reload) changes the camera.
- No live retail session or client run was observed.
