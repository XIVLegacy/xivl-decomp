# Cast selectors and cast schedulers

A staged action selector with a high byte of `0x6F` or above, other than
`0x78`, does not go through the bank category table. The client turns its low
12-bit lane into a name. This page records that name lookup, the cast
schedulers of the installed resident bank, what releases their chant, the
source of the cast loop pose and the schedulers of selected installed reaction
banks. The [action queue](action-queue.md#staged-type-and-packed-selector-domains)
owns the selector split and the earlier dispatch.

## Identity and method

Executable: retail FINAL FANTASY XIV 1.23b `ffxivgame.exe`, build
`2012.09.19.0001`, 15996808 bytes, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`, image
base `0x00400000`. All native addresses are VA. `ghidra` CLI driving Ghidra
`12.1.4` produced the disassembly. Tables and strings were read from the
file-backed PE sections.

Install measurements walk the RES directories of
`xivl-tools:docs/formats/sedb-res.md`, nested RES entries included, and parse
each `SEDBSCB` child with `tools/scb_clip_scheduler.py`. A clip start frame
is `u32(D+4)` over 10000 ticks
([clip timing](../resource/cut-scheduler-clip-timing.md#time-unit)). A
MotionClip end frame is `u32(D+0x18)` over 10000. A motion name is a `cbbm_`
string inside the span of the scheduler entry.

## Name dispatch

STATIC. In `0x00798470` a high byte of `0x78` is handled first. Another high
byte of `0x6F` or above (`0x0079854E..0x00798551`) needs a nonzero queue
backpointer at visual `+0x1CC`. It calls visual virtual `+0x60` with the high
byte, the low 12-bit lane and a zeroed out pointer
(`0x00798564..0x0079857A`). A null result ends the route. Otherwise it calls
virtual `+0x1C` of the queue object with that name and the result of visual
virtual `+0x4C` (`0x00798582..0x007985A0`). When that call returns 0 and the
out pointer was set, the same call is made once with the out name
(`0x007985A4..0x007985D3`). The [foot visual lookup](#foot-visual-name-lookup-and-wrapper-handoff) below
qualifies that queue virtual on the constructed CharaActionQue path.

STATIC. The concrete visual vtable `0x00FE4544` holds `0x00798A40` at cell
`0x00FE45A4`. That method routes on the high byte:

| High byte | Name routine |
| --- | --- |
| `0x6F` | `0x00798660` |
| `0x70` | `0x007986C0` |
| `0x71` | `0x00798720` |
| `0x7E` | `0x00798780` |
| every other value | `0x007987F0` |

STATIC. `0x00798660` reads one 12-byte record at `0x012C44D4`: first lane 0,
array pointer `0x012C44E0`, count 20. `0x007986C0` reads the record at
`0x012C4530`: first lane 0, array pointer `0x012C4540`, count 20. The named
lanes are:

| Lane | `0x6F` name | `0x70` name |
| --- | --- | --- |
| 1 | `cast_hou_1` | `cast_hou_2` |
| 2 | `cast_jyu_1` | `cast_jyu_2` |
| 3 | `cast_gen_1` | `cast_gen_2` |
| 4 | `cast_sou_1` | `cast_sou_2` |
| 5 | `cast_ws_1` | `cast_ws_2` |
| 7 | `cast_itm_1` | placeholder |
| 8 | `cast_son_1` | placeholder |
| 11 to 19 | `cast_mon_11` to `cast_mon_19` | `cast_mon_21` to `cast_mon_29` |

Every other lane below 20 holds a pointer to a placeholder string, which reads
`*` in each entry of the two arrays.

STATIC. `0x007987F0` walks eleven 12-byte records from `0x00FE4498`. Each
holds a u16 first lane, a flag byte, a u32 array pointer at `+4` and a u32
count at `+8`. The last record has first lane 0, array `0x012C4708` and count
100. Its names include:

| Lane | Name |
| ---: | --- |
| 1 | `dk_only` |
| 2 | `cast_stop_1` |
| 11 | `guard_on_1` |
| 12 | `guard_off_1` |
| 22 | `cast_stop_2` |
| 31 | `guard_on_2` |
| 32 | `guard_off_2` |
| 98 | `put_mes` |
| 99 | `stop_mcast` |

INFERRED. The `0x6F` family starts a cast and lanes 2, 22 and 99 of the
generic table stop one. Which server message sends each selector is not
established by these tables.

## Foot visual name lookup and wrapper handoff

STATIC. For family `0x7E`, the name-dispatch arm above calls the retained
queue Q through virtual +0x1C at `0x0079859E`. CharaActionQue primary
table `0x0103E428` selects `0x00844660` there, distinct from the
loaded-bank callback `0x00844330` at +0x20. Visual slot +0x4C,
`0x00799FE0`, supplies the address V+0x2C of the staged record.
Construction stores Q at V+0x1CC (`0x00843BF6`) and actor A at Q+0x18
(`0x00843BC2`). The
[constructor owner profile](../resource/actor-motion-resource-provider.md#constructor-owner-profile)
qualifies the same actor input through ordinary controller submission.
The names, queue, visual and actor must remain current across these calls.

`0x00844660` requires `0x0065DF20(A)` false and a nonnull name.
The ordinary `1vfx_` and `2vfx_` names do not enter its `@` alias arm
(`0x008446BF..0x008446C2`). It converts the supplied name through
`0x0062E2D0` at `0x00844729`, preserving a terminated name of at most
15 bytes. It then requests type `scb`, dword `0x00736362`, through
A virtual +0x10 at `0x00844748`. It does not substitute `main` for
that request. A zero result enters the failure arm at `0x00844901`.
The outer visual can then try the supplied alternate name through the
same queue virtual at `0x007985CF`.

With CharaActor table `0x00FC0D34` and its qualified provider retained,
A virtual +0x10 selects `0x00620640`. Its nonnull A+8 arm forwards the unchanged
type and normalized name through provider virtual +0x10 at
`0x006206D9`. The
[ordered resource lookup](../resource/actor-motion-resource-provider.md#ordered-local-roots-and-fallback-graph)
selects `0x00857B20`, searches local roots first, then the fallback graph.
It returns the first matching node under that traversal, not necessarily
the installed resident bank's matching entry. Provider construction,
current roots, fallback attachment and resource lifetimes remain conditions.
The installed name match does not choose the current lookup winner.

For a nonzero lookup result R, `0x00844752..0x00844764` supplies
`(u32(A+0xDC),0,R,stagedRecord,0)` to helper `0x00844250` with Q
as receiver. The helper requires nonnull A+0x12F0 before calling
`0x0080E070` at `0x0084427A`. A nonnull returned wrapper W is stored
at Q+0x10 at `0x00844297`, and W virtual +0xEC receives Q+8 at
`0x008442A8`. This is a wrapper request with current actor and resource
inputs, not proof that allocation, parsing or registry setup succeeded.

After its intervening type-specific handling, the successful queue arm
checks Q+0x0C bit 0x04 at `0x008448DF..0x008448E4`. Set requests the
deferred bit 0x02. Clear calls W virtual +0x2C at `0x008448F7`, then
clears bit 0x02. Retention through the listener and intervening calls,
current flags, wrapper acceptance and the outer visual's later completion
path remain separate conditions. A successful name lookup does not by
itself establish a running scheduler.

The two boundaries are distinct. Wrapper readiness still requires the
[effect-controller and factory path](../resource/action-queue-scheduler-handoff.md#base-scheduler-and-wrapper-return).
For a running parent SCB, the
[ActionClip child contract](../resource/scb-clip-factory-composition.md#actionclip-child-scheduler-delivery)
additionally requires its current resource result, parser, registry and
child state. This trace does not identify the selected ActionClip's resource
object, prove an active emitter, or establish visible output or timing.

Reproduce with Ghidra CLI and LLVM i386 disassembly of the pinned PE.
Check table cells `0x0103E444`, `0x00FE4590` and `0x00FC0D44`, the
constructor stores at `0x00843BC2/0x00843BF6`, the two outer queue calls,
`0x0084469F..0x0084476D`, `0x006206CE..0x006206DB`,
`0x00844250..0x008442B2` and `0x008448DF..0x0084490A`.
No original process was run.

## Resident cast schedulers

MEASURED. `data/15/D9/00/00.DAT` (4973264 bytes, SHA-256
`10b8d7dc501a14a640e8338b0e17d2cc521756583fe4ed68859071d004b453e6`), the
[resident bank](hit-damage-schedulers.md#resident-id-list), holds
`sch\neri\cast_gen_1`, `cast_jyu_1`, `cast_hou_1` and their `_2` forms.
`cast_gen_1` and `cast_jyu_1` run these clips:

| Frame | Clips |
| ---: | --- |
| 0 | BindActorClip, RaptureCasterSchClip `cas00` |
| 5 | RaptureActionSubStatusSchKickClip, RapturePutActionLogClip |
| 10 | RaptureSoundClip, ActionClip |
| 12 | RaptureChantSyncClip |
| 14 | RaptureSoundClip, RaptureEffectEndClip |
| 20 | IfClip |
| 37 | RaptureCasterSchClip `shoot_gen_1` or `shoot_jyu_1`, RaptureCharaActionSoundClip |
| 58 | ClipSyncClip |

`cast_hou_1` has the same list without the two sound clips and starts
`shoot_hou_1`. Each `_2` form of these three names `cas01` in place of `cas00`
and starts the same `shoot_` name as its `_1` form. `shoot_gen_1` and
`shoot_jyu_1` hold BindActorClip, RaptureSoundClip and ActionClip at frame 0.
`shoot_hou_1` omits the sound clip.

`cast_stop_1` starts RaptureCasterManagedSchClip `sht_can0` at frame 0, holds
RaptureCancelChantSyncClip entries for `cast_jyu_1`, `cast_gen_1`,
`cast_son_1`, `cast_sou_1`, `cast_abi_1` and `cast_ws_1` at frame 0 and a
RaptureActionSubStatusSchKickClip at frame 20. `cast_stop_2` starts
`sht_can1` and names the `_2` forms except for `cast_son_1`. `stop_mcast`
holds RaptureCancelChantSyncClip entries for `cast_mon_` names, a
RaptureActionSelectClip and a RaptureActionSubStatusSchKickClip, all at
frame 0, and no caster clip.

### Chant wait clips and the branch

MEASURED. The clip indices below are zero based in record order. In
`cast_gen_1` the ActionClip is clip 5 and the RaptureChantSyncClip is clip 6.
The RaptureEffectEndClip at frame 14 holds a count of 1 at `D+0x10` and the
`s16` index 5. In `cast_hou_1` it holds index 4, which is that scheduler's
ActionClip.

MEASURED. The [IfClip record](../event/grand-company-mission-bytecode.md#ifclip-record)
of `cast_gen_1` names track 5 and has three branches. Each has combine mode 0
and one condition: operator 1, type 0, the index of the ChantSync clip and a
value. Value 1 targets track 6, value 2 track 8 and value 3 track 9. The frame
37 and frame 58 clips store 7 in the `s16` at `D+0x08`. INFERRED. Reading
that field as the clip track, and the `@CTRK` rows as parent indices that put
track 7 under track 6, value 1 alone enables the `shoot_` clips. The `@CTRK`
row layout was not established from a consumer.

MEASURED. No branch tests value 4. The `cast_ws`, `cast_jyu`, `cast_hou`,
`cast_abi` and `cast_son` schedulers have the same frames. The player cast
schedulers that start `cas00`, `cas01` or `cas90` hold clips only on tracks 5, 7
and 10. Two schedulers that start `cas00` or `cas01` hold no IfClip and no
`shoot_` clip. INFERRED. They are `cast_sou_1` and `cast_sou_2`.

MEASURED. The sound clips of the cast schedulers each store 1 at `D+0x14`,
volume 1.0 at `D+0x1C`, 0 at `D+0x20` and one resource ID at `D+0x28`. The slot
is `D+0x18`. The
[RaptureSoundClip consumer](../resource/cut-scheduler-clip-payloads-ranks-14-22.md#rapturesoundclip)
owns those fields. Each scheduler below starts one clip at frame 10 and one at
frame 14 in the same slot. The frame 14 resource is `0x07FE0007` in every row.

| Schedulers | Slot in `_1`, `_2` | Frame 10 resource |
| --- | --- | --- |
| `cast_abi_1`, `cast_abi_2` | 1, 2 | `0x615E0000` |
| `cast_gen_1`, `cast_gen_2` | 1, 2 | `0x615E0001` |
| `cast_jyu_1`, `cast_jyu_2` | 1, 2 | `0x615E0002` |
| `cast_ws_1`, `cast_ws_2` | 1, 2 | `0x615E0003` |
| `cast_son_1` | 1 | `0x615E0009` |

`cast_hou_1`, `cast_hou_2`, `cast_sou_1` and `cast_sou_2` hold a
RaptureChantSyncClip and no RaptureSoundClip. `shoot_gen_1`, `shoot_jyu_1`,
`shoot_ws`, `shoot_abi` and `shoot_song` each hold one sound clip at frame 0 in
slot 0 with resources `0x615E0005`, `0x615E0007`, `0x615E0008`, `0x615E0004`
and `0x615E000A`.

MEASURED. No other resident scheduler whose name starts with `cast` or `stop`
holds a RaptureSoundClip. These include `cast_tele1`, `cast_stop_1`,
`cast_stop_2` and `stop_mcast`. So none of the `cast` or `stop` schedulers of
the bank holds a slot 0 sound clip.

MEASURED. The headers below follow the
[SSCF stream header](https://github.com/XIVLegacy/xivl-tools/blob/bb76ad408548a997fec6ac8809970d9ea7d84832/docs/formats/sscf.md).
Each named `0x615E` resource holds one mono stream with codec ID 12. Its codec
head has format tag 2, block align 70 and 128 samples per block. The streams of
the frame 10 resources have rate 44100.

| Frame 10 resource | Loop start | Loop end |
| --- | ---: | ---: |
| `0x615E0000` | 123904 | 285696 |
| `0x615E0001` | 125824 | 408704 |
| `0x615E0002` | 80640 | 306560 |
| `0x615E0003` | 106752 | 197120 |
| `0x615E0009` | 72960 | 360832 |

Each loop end in the table equals the codec data length divided by 70 and
multiplied by 128. INFERRED. For these five streams the loop fields count sample
frames. The client uses that unit for every codec 12 stream, as
[Loop points](../resource/sound-stream-codecs.md#loop-points) records. Both loop
fields are 0 in the five `shoot_` resources above.

The frame 14 resource `0x07FE0007` is 400 bytes, SHA-256
`b673e724a9bba24588030eb122c06638e7a0bcc4cdfa7ad57a250661559c737d`, with a
stream count of 0. The
[music table](../resource/music-song-table.md#stream-less-containers)
records how the client treats such containers on its song path. INFERRED. The
frame 10 resource is the chant loop, and the frame 14 clip ends it by taking its
slot. What a slot play does to a sounding resource was not traced.

## Chant wait and release

STATIC. RaptureChantSyncClip has vtable `0x01017554`. Slot 1 `0x008227A0` sets
the clip phase to 1 through `0x00A210F0`, which
[holds the scheduler clock](../resource/cut-scheduler-clip-timing.md#phase-word).
Slot 2 `0x008228A0` takes the dword at `+0x0C` of its argument (`0x00A20070`)
and forms the member address `+0xF0` in it. A null address stores the clip
value 1 and sets phase 0. Otherwise it calls virtual `+0x6C` of that member and
reads the pointer the result holds. The clip stays when that pointer is null or
its dword at `+0x04` is not `0x00766678`. It also stays while the object's
dword at `+0x48`, read by `0x0080A800`, is 0. A nonzero dword becomes the clip
value through virtual `+0x38` (`0x00A21110`, `s16` at clip `+0x30`), which the
IfClip conditions read, and the phase returns to 0. The slot then resets the
chant dword to 0 at `0x00822941` when byte `+0x04` of the clip virtual `+0xA0`
result is 1 and record byte `D+0x10` is nonzero.

STATIC. The direct callers of the setter `0x0080BCD0` are `0x0081DC47` in
`0x0081DBD0`, `0x00820307` in `0x00820290`, `0x00634AA6` in the thunk
`0x00634A80`, the reset above, the queue join at `0x00845C3C` below and the
[bucket 12 control request](../resource/cut-status-and-parameter-clips.md#character-bucket-12-control-request)
at `0x00844FC2`, which writes 1. An installed pair on that last route is bank
4073, which releases the ChantSync hold of bank 4072
([inn login pose](inn-login-pose.md#bank-4073)). `0x0081DBD0` and `0x00820290`
read a parent chant value and write it to each listed child. Their addresses occupy the
listener cells `0x010117D0` and `0x0101240C`. A rel32 scan of `.text` also finds
a tail jump to the setter at `0x00843F36`, in a routine at `0x00843F10`. No rel32
call or jump and no dword in the file names that routine, so no route into it was
found.

STATIC. RaptureCancelChantSyncClip slot 1 `0x00822BF0` requires byte `D+0x10`
to be 1. It takes the 16 byte name at `D+0x11` and calls virtual `+0x0C` of
the object at RaptureActor `+0x9C` with the actor and that name. In the
`Application::Scene::RaptureActorClipListener` table `0x00FB7AF4` that cell is
`0x007CE870`. It looks the named scheduler up and, when the returned holder is
nonnull, calls `0x00634A80` with 1. On this path a cancel therefore releases
the named chant with value 1, the value that a `mag_r1` or `mag_l1`
[completion](#completion-release) writes. Which object a live actor holds at
`+0x9C`, and what keeps the `shoot_` track from showing after an interrupt, were
not traced.

### Queue join

STATIC. Within each of its 26 buckets,
[`0x00845430`](action-queue.md#controller-consumption) remembers an entry in
state 1 at entry `+0x04` that passes virtual `+0x2C` with 1. A later pending
entry in state 0 of the same pass that also passes it supplies its virtual
`+0x30` value to the remembered entry. Through the remembered entry's `+0x10`
object, virtual `+0xC8` and then virtual `+0x6C`, the routine reaches the
chant object and calls `0x0080BCD0` with that value (`0x00845C0A..0x00845C3C`).
The write needs a nonnull `+0x10` object and nonnull results of both virtuals.
Only one such write happens per bucket pass, and the pending entry that
supplied it is not activated by that arm. The write repeats on every tick while
both entries stay in those states. The `CharaActionQue` method behind
`+0x30` is `0x00843E20`. It returns the dword at `+0x08` of the object that
visual virtual `+0x4C` returns. That object is the staged record copy, and
`+0x08` is its [route flag](../net/combat-result-element.md#staging). The
packet wrappers and the `0x0058C690` builder (`0x0058C6EB`) pass 1, and event
`0x64` passes 0. Virtual `+0x2C` is `0x00846220`, which compares virtual
`+0x28`, the constant 1 (`0x007254A0`), with its argument, so every
CharaActionQue entry passes. A second `0x6F` result for a running cast therefore writes 1.

INFERRED. The join is per bucket, and a `0x6F` cast selector classifies as
[staged type 8](action-queue.md#staged-type-and-packed-selector-domains). The
combat result builders `0x0058C7D0` and `0x0058C880` pass fallback type 6 to
`0x00585800`. A spell result that keeps that fallback does not itself share a
bucket with a held cast. Its scheduler adds the entry that does, as the next
section shows. Monster weaponskill banks release the chant by their own cancel
clips ([battle result visibility](battle-result-visibility.md#monster-completion)).

### Completion release

STATIC. The enter of a RaptureActionSelectClip reaches `0x00665AE0` with the
name at `D+0x10` (`0x00820F5A`, `0x006660F5`). After the `cft0` and `cft1`
compares, that routine searches the name for `mag_r` (`0x00FC0338`), then `mag_l`
(`0x00FC0340`). On a match it converts the text after the first five characters
to an integer N and calls `0x0065AE70` on the clip actor with `(0, 0, N)` for
`mag_r` or `(1, 0, N)` for `mag_l` (`0x00665C78..0x00665CA1`,
`0x00665D3B..0x00665D5E`).

STATIC. `0x0065AE70` (`0x0065AE70..0x0065AF07`) builds a zeroed staged record on
the stack. Its first argument picks the hand, its second is the selector low lane
and its third is the route flag at record `+0x08`.

| First argument | Class | Selector high byte |
| --- | ---: | --- |
| 1 | 9 | `0x70` |
| any other value | 8 | `0x6F` |

The source is the actor's own ID and the serial at `+0x00` stays 0. The record
goes through `0x00846080` and `0x00845E80` into the controller at actor
`+0x2858`. No packet or element ring is involved. `0x00845E80` can
[refuse it](chara-scheduler-release.md#refused-insert): when `0x0065DF20` is true,
or when `0x0065DF30(1)` is true, because `0x008440A0` exempts only `0x7F`
selectors of lanes 100 to 199.

STATIC. The new entry stays in state 0, because the name lookup runs only at its
own start (slot 2, `0x00843DB0`). Behind a running cast entry of the same bucket
it is the pending entry of the queue join, so the join writes N into the chant
object of the held cast. Buckets 8 and 9 have a
[limit of 2](chara-scheduler-release.md#limits-and-tick-order), so the pair does
not trip the limit pass. Once the released cast entry is gone, the remaining
entry starts and looks up the placeholder name `*` of lane 0. If that lookup
fails, slot 3 (`0x00844150`) moves the entry to state 2 on the next tick, which
ends it.

STATIC. The other caller of `0x0065AE70` with a route found is `0x0065C370`. The
[death updater](locomotion-selection.md#ko-pose-request) calls it at `0x007BAF17`
with -1, which inserts value 2 on both lanes. That arm first ends lanes 6, 8 and
9 and, unless actor `+0xE0` is `0x7FFFFFFF`, returns until lanes 8 and 9 are
empty, so this insert does not normally meet a held cast. The wrapper
`0x0065EFA0` also calls `0x0065AE70` (`0x0065EFCA`) and has no reference.

MEASURED. All 720 files of `client/chara/pc/*/act/*/mgc/base/*` hold a
RaptureActionSelectClip at frame 0:

| Bank numbers | Clip name | Files |
| --- | --- | ---: |
| 0001, 0002 | `mag_r1` | 198 |
| 0003 | `mag_r3` | 99 |
| 0004, 0005 | `mag_r4` | 189 |
| 0021, 0022 | `mag_l1` | 90 |
| 0023 | `mag_l3` | 45 |
| 0024, 0025 | `mag_l4` | 90 |
| 1001 | `mag_gm` | 9 |

The c001 `emp_emp` banks 0003 (SHA-256
`5b17075e70182033c62ca7fa146c01c6fd659e2d396d1b970f856279e757b865`) and 0004
(`90ef2fa0c0b1009b4ddc314a2ca266602e721f387be89a11c83baf259d3ca317`) hold the
clip in `main` beside the clips that the
[0001 bank](#selected-magic-completion-schedulers) has, at the same frames.

MEASURED. The same class in the other completion banks:

| Files | Result |
| --- | --- |
| `client/vfx/wsc` (137) | 85 name `mag_r1`, 52 name `Empty` |
| `client/chara/pc/*/act/*/wsc/base/*` (585) | none holds the class |
| `client/vfx/itm` (63) | 59 hold it, all named `Empty` |
| `client/vfx/abl` (178) | 176 hold none, 2 name `Empty` |

In `client/vfx/wsc/0001` (SHA-256
`76f74e50b94d5975a3fa43dc33486de3dd857591cdc241134dabd14fe218a289`) the clip is
at frame 0 of the scheduler that starts `sht00` at 0 and `ws_main` at 30.

### Release timing

INFERRED. These frames count on the cast scheduler clock from its resume at frame
12:

| Offset | Event |
| ---: | --- |
| +2 | The chant sound and glow end |
| +8 | The IfClip takes its branch |
| +25 | With value 1, the `shoot_` scheduler starts |

Values 3 and 4 end the sound and glow and start no `shoot_` scheduler, under the
[track reading](#chant-wait-clips-and-the-branch) above. The value is written by
the first controller tick whose bucket 8 or 9 pass sees the new entry, which
follows frame 0 of the completion `main`. When the completion comes before the
cast scheduler reaches frame 12, the value is already set and the wait clears on
arrival.

STATIC. A cast entry that is never released is ended by the lane watchdog of
`0x00845430`. Controller counter `+0x230` rises by 1 per tick. A check on every
16th tick resets it when lanes 8 and 9 are both empty, and a value above 900 ends
both lanes (`0x00845CFC..0x00845D50`). The counter can already be up to 15 when
the cast enters. The length of a tick in seconds was not established.
[Battle result visibility](battle-result-visibility.md#what-ends-a-queued-result-or-cast-entry)
lists the other triggers that end these lanes.

### Installed cancel entries

MEASURED. In the resident bank, `cast_stop_1`, `cast_stop_2` and `stop_mcast`
are the only schedulers that hold a RaptureCancelChantSyncClip. The four banks
of the next section hold none.

## Selected magic completion schedulers

MEASURED. These install reads cover the `mgc/base/0001` banks of
`client/chara/pc/c001/act` and `client/vfx/mgc/0101`.

| Bank | Bytes | SHA-256 |
| --- | ---: | --- |
| `cmn/mgc/base/0001` | 20960 | `4652451eab7c562659cb8ef46d7b6261ddcc45e3bba5e7d5d24bc4fb32afd558` |
| `emp_emp/mgc/base/0001` | 20512 | `403f445432662240d08fbe928cd93d2df8b31b20d925f43aede1a25edae33fbc` |
| `clw_clw/mgc/base/0001` | 27200 | `070f69f4cba4ad9af961448e68089a967741dec69d25a238b9cdefc36359ca85` |
| `client/vfx/mgc/0101` | 179344 | `4e4de9c6b9a98732e1726b2f686b3438b54f27db7d373d6057513783bdd3e57f` |

In each of the three actor banks, `main` holds BindActorClip,
RaptureCasterManagedSchClip `sht00` and RaptureActionSelectClip `mag_r1` at
frame 0, RaptureCasterManagedSchClip `mag_main` and
RaptureActionSubStatusSchKickClip at frame 30 and ClipSyncClip at frame 38.
`sht00` holds BindActorClip, RaptureClientMoveStopClip,
RaptureServerMoveStopClip and MotionClip at frame 0. In `mgc/0101`,
`mag_main` holds BindActorClip and RaptureCasterSchClip `care1_tar` at frame 0
and ClipSyncClip at frame 59. `care1_tar` holds BindActorClip,
RaptureSoundClip and ActionClip at frame 0 and
RaptureActionSelectDamageMccClip at frame 30. That bank holds no `main`.
These records do not show which action selects these banks.

## c001 reaction bank schedulers

MEASURED. These are entries of `client/chara/pc/c001/act/<set>/bid/base/0001`.
Each `cas` scheduler holds BindActorClip, RaptureClientMoveStopClip,
RaptureServerMoveStopClip and one MotionClip. Each `sht_can` scheduler holds
BindActorClip and one MotionClip. The end is the MotionClip end frame. The
inputs for this section are:

| Set | Bytes | SHA-256 |
| --- | ---: | --- |
| `emp_emp` | 250640 | `75ba240d4c5be143f615dbefd9efcc53c2478cb29c46b38f4b48c8b5e9636154` |
| `clw_clw` | 287184 | `2d947f2c4e5361e2d0febc6f8b297d9c4b1eef76e3b8f5b32ed67e54beca3182` |
| `stf_emp` | 304336 | `7d40543495e47e74b1dbab4ab2b873bf77bebd1d8598630012b066f0cf14f4f3` |
| `swd_emp` | 366288 | `0a5b2b26fcb5fe3f20262d2cd33411fd2cfb73e9135c15a023e61adba3e4f90a` |

| Scheduler | Motion | `emp_emp` end | `clw_clw` end | `stf_emp` end |
| --- | --- | ---: | ---: | ---: |
| `cas00` | `cbbm_abl_1` | 30 | 40 | 30 |
| `cas90` | `cbbm_abl_1` in `emp_emp`, `cbbm_wslp_1` in the others | 30 | 30 | 30 |
| `sht_can0` | `cbbm_abl_3_can` | 52 | 90 | 90 |
| `cas01` | `cbbm_abls_1` | absent | absent | 30 |
| `sht_can1` | `cbbm_abls_3_can` | absent | absent | 45 |

A motion name in a scheduler does not imply a matching MTB entry in the same
bank. `emp_emp` holds MTB entries `cbbm_abl_3_can` and `cbbm_abls_1` but no
`cas01`. `clw_clw` and `stf_emp` hold neither `cbbm_abl_3_can` nor
`cbbm_abls_1`. The `swd_emp` bank has `cas01` and no `cbbm_abls_1` entry.
The `emp_emp`, `clw_clw`, `stf_emp` and `swd_emp` banks each hold an MTB entry
`cbbm_abl_2lp`. No `cas` or `sht_can` scheduler of these four banks names it. The
[cast loop pose](#cast-loop-pose) selects it by another route.

## Cast loop pose

STATIC. No scheduler clip requests the loop pose. `0x007B95D0` takes it from the
chant nibbles of the `0x0144` packed word and installs it in place of the idle
names `cbnm_id0` and `cbbm_id0`. The replacement is in map 0, which is searched
before the map 1 of the
[status pose](status-pose-and-face.md#idle-replacement), so the loop pose hides a
status idle while it is set. The
[chant motion consumer](battle-npc-body-parts.md#battle-npc-byte-1-0xf0-model-supplied-chant-motion)
owns the lookup, the guard priority and the change test. When both chant nibbles
and both guard bits are zero, the arm at `0x007B96F2` clears both replacements
through `0x007B49A0` and calls the same refresh `0x007A4130(0)`. The refresh does
nothing while the posture phase is 1 to 13 or the state machine is outside its
idle sub-states. The new name then waits for the next idle selection. A second
call site, `0x007BB901` in `0x007BB880`, passes the cached word again.

MEASURED. All 101 pc files `act/<set>/bid/base/0001` hold one identical block of a
4-byte header and 30 names of 16 bytes. In c001 `emp_emp` the block is at file
offset `0x3AA40` and the names start at `0x3AA44`.

| Hand | Chant value | Name |
| ---: | --- | --- |
| 1 | 1 | `cbbm_wslp_2lp` |
| 1 | 2 to 15 | `cbbm_abl_2lp` |
| 2 | 1 to 15 | `cbbm_abls_2lp` |

INFERRED. This block is the `cibc` payload that the client queries. It has the
layout of the monster `cibc` tables, but its RES type was not joined. It also fits
the [installed CIBT records](../resource/motion-resource-request.md#installed-cibt-records)
that blend `cbbm_abl_3` and `cbbm_abl_3_can` from `cbbm_abl_2lp`.

STATIC. After an actor's first `0x0144`, the packed word waits in the state ring
until a [drain](part-break-state-drain.md#the-three-record-drains) with an equal
or higher serial, or the
[delay drain](part-break-state-drain.md#the-delay-drain), applies it. Another actor's later result that lists the caster as a
target can also apply it. MEASURED. The kick clip, one of those drains, is at
frame 30 of `main` in 711 of the 720 pc `mgc/base` banks and at frame 0 in the
nine 1001 files. No `client/vfx/wsc` or pc `wsc/base` file holds one, so a weaponskill
completion drains by another route.

MEASURED. `xivl-captures:studies/cast-result-state-order/derived/events.csv` and
`xivl-captures:studies/battle-result-backfit/derived/battle-result-rows.csv` hold
two cast sequences of one source actor and command 27346. In each, a `0x0144` to
the caster is the subevent directly before the result:

| Frame | Byte `+0x01` | Result selector |
| ---: | --- | --- |
| 815 | `0x60` | `0x6F000003` |
| 822 | 0 | `0x01001065` |
| 3291 | `0x60` | `0x6F000003` |
| 3297 | 0 | `0x7F000002` |

INFERRED. `0x60` is hand 1 chant 6, so `cbbm_abl_2lp`. The study assigns no chant
meaning to the byte, and two sequences do not show that every cast is sent this
way.

INFERRED. For a spell sent that way, when no earlier record drains the caster:

| Step | Motion | Idle beneath |
| --- | --- | --- |
| Cast start | `cas00` plays `cbbm_abl_1` | Becomes `cbbm_abl_2lp` at frame 5 and shows when the start motion ends |
| Completion | `sht00` plays `cbbm_abl_3` from frame 0 | Returns to normal at frame 30 of `main` |
| Interrupt | `sht_can0` plays from frame 0 | Returns to normal at frame 20 of `cast_stop_1` |

After a weaponskill completion the idle returns at the damage drain, or when the
queue entry is stopped or destroyed, at a frame that is not established. The rule
is the same for every actor and does not read the cast gauge.

INFERRED. Movement by itself ends neither the loop nor the chant. No movement
routine is among the direct callers that end lanes 8 and 9, and indirect callers
were not searched. The loop is an idle replacement, so a moving actor would show
its gait and then the loop again when it stands, until a `0x0144` clears the
nibble. The watchdog and the other lane
triggers do not clear the nibble either. No native time bound for the pose was
found.

## m011 reaction bank

MEASURED. `client/chara/mon/m011/act/emp_emp/bid/base/0000` (106288 bytes,
SHA-256 `480cdf5197e8f8be89d3ad3625c964b5d87761b625a439dc275efd4c9ca42a9c`)
holds `cast_mon_11` to `cast_mon_14`. `cast_mon_11` starts the caster
scheduler `casb0` and the other three start `casa0`. Both are entries of the
same bank and hold BindActorClip, RaptureClientMoveStopClip and
RaptureServerMoveStopClip with no MotionClip. The bank holds an MTB entry
`cbbm_abl_2lp`.

## Monster cast scheduler sound clips

MEASURED. The pattern `client/chara/mon/*/act/emp_emp/bid/base/*` matches 77
installed files. Nested RES entries included, 58 of them hold 188 schedulers
whose names start with `cast_mon_`. None of the 188 holds a RaptureSoundClip.
The read covers this directory pattern only, and does not follow the child
schedulers that these schedulers start.

## Open

- The body of queue virtual `+0x1C`, and which bank answers a cast scheduler
  name at run time.
- What keeps `shoot_gen_1` from starting after `cast_stop_1`. `0x007CE870`
  destroys the named holder right after its write, and that destructor was not
  followed.
- The controller tick of the join write relative to frame 0 of the completion
  `main`. The order of the scheduler update and the controller tick within one
  frame was not traced.
- Whether the lane 0 lookup of the remaining client-made entry finds a scheduler.
- Which actor shows the `shoot_` ActionClip.
- What releases a cast whose completion bank names `Empty` or holds no select
  clip. This covers the installed item banks, all `client/vfx/abl` banks and 52
  `client/vfx/wsc` banks. No `cast_itm` string was found in the resident bank.
- Whether the client loads the pc name block as its `cibc` resource.
- The meaning of the chant values beyond the names they select.
- The unit of the argument 10 that `0x007A4130` passes to the idle state machine,
  and the blend used when the idle replacement is installed or cleared.
- The routines `0x00798720` and `0x00798780`.

## Reproduction

```text
ghidra disasm 0x00798470 -n 140
ghidra disasm 0x00798A40 -n 30
ghidra disasm 0x00798660 -n 30
ghidra disasm 0x007986C0 -n 30
ghidra disasm 0x007987F0 -n 50
ghidra disasm 0x008228A0 -n 55
ghidra disasm 0x00822BF0 -n 40
ghidra disasm 0x007CE870 -n 55
ghidra disasm 0x00845430 -n 700
ghidra x-ref to 0x0080BCD0
ghidra disasm 0x00665AE0 -n 220
ghidra disasm 0x0065AE70 -n 40
ghidra disasm 0x0065C370 -n 20
ghidra disasm 0x007B95D0 -n 180
ghidra disasm 0x007A4130 -n 45
```

The x-ref list omits the tail jump at `0x00843F36`. Scan `.text` for rel32 calls
and jumps to find it.

Read the three dwords at `0x012C44D4` and `0x012C4530`, the 20 string
pointers of each array, the eleven records at `0x00FE4498` and the cell
`0x00FE45A4`.
