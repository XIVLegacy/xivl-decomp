# Idle fidgets and the motion pack bank number

A standing or posed actor can fidget when its idle-kind 0 bank holds a
`fxpf_idle` scheduler. The scheduler plays blocks of motion, and a
`RandomClip` with block transitions picks the next block. No native fidget
timer was found on that path. This page records the writer of the bank number,
the request that starts `fxpf_idle`, and the authored selection rule.

The bank path table, the idle kind field and the load records are on the
[idle bank selection](idle-bank-selection.md) page.

## Source and method

Retail `ffxivgame.exe` 1.23b, PE32 x86, 15,996,808 bytes, image base
`0x00400000`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`. Addresses
are VAs. Instructions were read with GNU `objdump` over the image and table
data with Python standard-library reads of the PE sections. Calls and pointers
were searched in the whole disassembly and image. STATIC is read from the
executable. OBSERVED is a local walk of installed build `2012.09.19.0001` with
`tools/scb_clip_scheduler.py` for actors, blocks and clips, and an untracked
walk of the `@CCNT` and `RIDTBL` chunks. No client ran.

## Bank number writer

STATIC. `A` is the CharaActor and `H` its CharaVisual at `A+0x2B5C`.

1. The constructor `0x007B82B0` of the object at `A+0xBF0` zeroes its word
   `+0x30`, which is `A+0xC20` (`0x007B82EA`).
2. The `0x0144` receiver `0x00588C50` publishes subtype `0x3B` with the dword
   at payload `+0x00`, the mode byte and the u16 at payload `+0x06`. Case
   `0x006638A4` of the scene receiver passes that u16 to `0x007A5260`
   (`0x006638C0..0x006638C7`). `0x007A5260` stores it at `A+0xC20` at once. It
   does not enter the [state ring](part-break-state-drain.md), so no result
   serial gates it. The scene receiver drops the whole message while actor
   virtual `+0x268` is nonzero.
3. The appearance apply method `0x00665E40` reads `A+0xC20` through
   `0x007A48F0` and calls visual slot 26 (`0x006BE5C0`), which stores it at
   `H+0x376` (`0x00665ED5..0x00665EEE`). It then calls slot 25
   (`0x00665EFD..0x00665F0D`), which starts the staged bank loads.

So the client latches the motion pack when it applies an appearance bank. A
`0x0144` that changes the pack after that changes `A+0xC20` only. The idle bank
keeps the old number until the next
[appearance apply](appearance-dirty-apply.md). A pack received in the same
update as the appearance words is in place in time, because the apply runs on a
later actor tick (INFERRED from the staged order on that page).

The path builder formats the number with `%04d` and reads 0 and 1 as 1
([idle kinds](idle-bank-selection.md#idle-kinds-slot-0x33)).

Two other routes reach `A+0xC20`. Scene subtype `0x40` (`0x00663966`) passes
its dword to the same setter. No publication of subtype `0x40` with a literal
subtype was found. State ring entry type 4 stores a word there when it drains
(`0x007BF3FE`, `0x007BF63B`). Its enqueue routine `0x007B4480` has no direct
caller. A search of the instructions near each load of `A+0x2B5C`, and of the
CharaVisual code range, found no other call of slot 26.

## Scheduler request

STATIC.

| Actor field | Meaning |
| --- | --- |
| `A+0x1178` | requested idle scheduler id. Reset value `0xC9` (`0x0065F8A8`, `0x0066483E`) |
| `A+0x2B70` bit `0x01000000` | a request is pending |
| `A+0x2B70` bits 26 to 28 | countdown, set to 7 |

The routine `0x0065FDA0`, which consumes a
[controller state request](weapon-slot-attach-and-sheathe.md#controller-state-writer),
ends by writing id `0xC8` to `A+0x1178` and arming the pending bit and the
countdown, unless the id is already `0xC8` (`0x0065FF46..0x0065FF73`). The
per-tick routine `0x0065AB90`, called at `0x00668149` just before
`0x0065FDA0`, decrements a nonzero countdown. At zero it submits an action
queue request with category `0x7F`, request type 2 and that id through
`0x00846080` (`0x0065ABB8..0x0065AC0E`), then writes `0xC9` back to
`A+0x1178`. The call at `0x00668149` is gated by `0x00846540` on the queue at
`A+0x1960` and by actor virtuals `+0x258` and `+0x2DC`
(`0x0066811C..0x00668145`).

Category `0x7F` takes the default branch of the name method `0x00798A40`, so
the name comes from `0x007987F0`
([name dispatch](cast-selector-schedulers.md#name-dispatch)). Its row for base
200 points at `0x012C45C0`, whose first pointer names `fxpf_idle`.

A second setter of `A+0x1178`, `0x0065AB60`, has no direct caller and no
pointer in the image.

INFERRED. The request is therefore made again after each controller state
change, eight calls of `0x0065AB90` later, and the queue finds the scheduler by
name among the banks that the actor has loaded. An actor whose banks hold no
`fxpf_idle` gets no fidget. Which state posts happen at spawn was not traced.

## Selection and timing

The choice is authored data in the scheduler. The client rules are:

- A block ends when no clip holds the scheduler and scheduler time reaches the
  block length. The next block instance is the target of the first transition
  whose conditions pass ([scheduler end
  rules](chara-scheduler-release.md#when-a-scheduler-ends)).
- A condition is the 8 byte record of the
  [IfClip section](../event/grand-company-mission-bytecode.md#ifclip-record):
  u8 operator, u8 type, s16 clip index and s32 value. A string condition, type
  1, is 20 bytes. The transition builder walks conditions with the same
  iterator `0x00A2AA50` (`0x00A27E34`), so the next transition starts where the
  last condition ends. The transition header is 4 bytes.
- [RandomClip](../resource/cut-track-gate-random-and-register-clips.md#randomclip)
  draws `r` in `[0, 1)`, takes the first row whose threshold is above `r`, and
  stores a uniform integer in that row's `[low, high)`. It draws again each
  time its block plays.
- A MotionClip does not hold scheduler time, so a block ends at its block
  length whatever its motion does ([phase
  word](../resource/cut-scheduler-clip-timing.md#phase-word)).
- Times are scheduler ticks. That 300,000 ticks make one second is INFERRED on
  the [clip timing page](../resource/cut-scheduler-clip-timing.md#time-unit).

OBSERVED example, `client/chara/pc/c001/act/cmn/fid/base/1025`, one scheduler
named `fxpf_idle`. The block names are the authored ones.

| Instance | Block | Length in ticks | MotionClip | Next |
| ---: | --- | ---: | --- | --- |
| 0 | `block0` | 900,000 | `cbfm_rx_chair01` | value 1 to instance 1, value 2 to instance 2, any value but 999999 to instance 3 |
| 1 | `bunki01` | 900,000 | `cbfm_rx_chair01` | instance 0 |
| 2 | `bunki02` | 3,000,000 | `cbfm_rx1_hima01` | instance 0 |
| 3 | `bunki03` | 630,000 | `cbfm_rx1_hima02` | instance 0 |

The RandomClip is clip index 4, starts at tick 50,000 of instance 0 and has the
rows `[1, 3)` below 0.5 and `[1, 4)` below 1.0. The three targets are therefore
taken with probabilities 5/12, 5/12 and 1/6.

A transition is followed by the next one at the end of its last condition, so
a transition with one non-string condition is 12 bytes. In this file the
MotionClip `s32(D+0x10)` selects a 16 byte name of the `RIDTBL` resource: in
its `RIDT` table the u32 at `+0x0C` is the name count and names start at
`+0x10`.

OBSERVED in c001 `cmn/fid/base`:

- 164 banks contain the string `fxpf_idle`, each with one scheduler. 125 of
  the schedulers have a RandomClip and 39 do not. No other c001 file under
  `act` contains the string.
- Every block instance of those 125 schedulers has a transition, so they do not
  end by themselves. Their conditions use only operators 1 and 2 and test a
  RandomClip of the same block.
- 32 of the other 39 have one block instance and no transition, so the
  scheduler ends after one block (20,000 ticks in 28 of them). Clips still
  running are then [ended](chara-scheduler-release.md#when-a-scheduler-ends).
  What pose the actor keeps afterwards is UNKNOWN.
- 136 MotionClips in the 164 banks have flags `0xA0` and selector byte `0xFF`,
  which sets [phase 2](../resource/cut-scheduler-clip-payloads.md#motionclip),
  so duration does not end them. The other 358 have flags `0x20`.
- Banks 1009, 1015, 1016 and 1041 share one three instance form. The base block
  draws `[1, 3)` and goes to one of two other blocks. Each of those draws again
  and goes to the third block or back to the base block, each with one half.
- The base block motion of bank 1041 is `cbfm_id0`, of 1015 `cbfp_u_id1` and of
  1016 `cbfp_u_id2`. The other two blocks of those three banks play
  `cbfm_hima10` and `cbfm_hima11`.
- A block may hold more than one MotionClip, such as a full body `cbfm_` clip
  and an upper body `cbfp_` clip in bank 1012. In 10 banks the instance 0 block
  holds two. One block instance of bank 1012 holds none.
- In every one of the 164 banks the first MTB entry in resource directory order
  is one of the instance 0 motions. In banks 1004, 1012, 1019, 1021 and 1043
  that first entry is a `cbfp_` clip while the block holds a second clip.
- Bank 0001, the number that packs 0 and 1 read, holds no `fxpf_idle`. The
  `emp_emp/bid/base/0000` `initf_idle` scheduler has no RandomClip and no
  MotionClip ([installed files](idle-bank-selection.md#installed-files)).

So in c001 an unarmed standing actor with no motion pack has no
data-driven fidget on this path. Other body models were not walked at this
detail.

## Open

- Whether a `0x0144` that arrives before the scene actor exists reaches
  `A+0xC20` later.
- The controller state posts that a newly spawned actor receives.
- What pose remains after a `fxpf_idle` without transitions ends.
- The action queue lane rules for a category `0x7F` request, and what stops a
  running `fxpf_idle` when the actor moves, emotes or changes idle kind.
- The RandomClip generator seed and stream.
- Whether any native path plays the `cbnm_id1` and `cbnm_id0_id1` motions of
  bank 0001.
- No live retail session was observed.

## Reproduction

Check the digest. Disassemble `0x007B82B0`, `[0x00588C50,0x00588D11)`,
`[0x006638A4,0x006638CC)`, `0x007A5260`, `0x007A48F0`,
`[0x00665E40,0x00665F56)`, `[0x0065AB90,0x0065AC6E)`,
`[0x0065FF46,0x0065FF79)`, `[0x006680F0,0x00668163)`, `0x00798A40`,
`0x007987F0` and `[0x00A27DE0,0x00A27E8E)`. Read the 12 byte rows at
`0x00FE4498` and the pointer at `0x012C45C0`. For the bank counts, search each
c001 `cmn/fid/base` file for `fxpf_idle`, parse its `SEDBSCB` schedulers and
read the `@CBIS` records as the scheduler end rules describe. Read the MTB
entry order from each file's `SEDBRES` directory.
