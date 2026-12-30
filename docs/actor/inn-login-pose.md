# Inn login pose

At a login with a signed dream code of `0x15` or above, native code makes the
own player lie in bed. STATIC for the request and the hold, INFERRED for the
picture. The pose is a gesture scheduler whose clock waits for a release that
the login script sends. The release starts a 210 frame get-up. No main state is
involved.

## Identity and method

Executable: retail FINAL FANTASY XIV 1.23b `ffxivgame.exe`, 15996808 bytes,
SHA-256 `9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`,
image base `0x00400000`. Addresses are VAs, read with Ghidra CLI and Capstone
x86-32 disassembly. Clip records of the installed banks were read with
`tools/scb_clip_scheduler.py`, where `D` is a clip record. Motion channels were
read with a decoder of the
[SpuBinary curve codecs](../resource/mtb-compressed-curve-codecs.md).

STATIC means read from instructions, data or script bytecode. OBSERVED means
read from an installed file or a retained capture. INFERRED means concluded
through a link that was not read. UNPROVED means no evidence addresses it. No
client ran.

## Selectors

STATIC. [Slot 30 of MyPlayer](../event/login-event-gate.md#source-of-the-code-and-argument)
chooses the selector and passes it with the player key to `0x0075C420`. That
routine and `0x0058CAF0` do not split it. They hand it to the shared builder
`0x0058C690` with the player as source and target. The
[packed selector](animation-bank-routing.md#packed-selector) rule gives:

| Selector | Sent by | Character bank | Effect bank | [Class](chara-scheduler-release.md#classes-and-replacement) |
| --- | --- | ---: | ---: | ---: |
| `0x04FE8000` | Slot 30 for codes `0x15` and `0x23` (`0x006F352B`), `ObjectBed.cancelLogout` | 4072 | 0 | 12 |
| `0x04FE803B` | Slot 30 for every other signed code from `0x16` (`0x006F34F6`) | 4072 | 59 | 12 |
| `0x04FE9000` | `LoginEventCommand.fire` for a code of 21 or more, `ObjectBed.cancelLogout` | 4073 | 0 | 13 |

Both slot 30 selectors therefore run the same pose. They differ only in the
[effect bank](#effect-bank-59).

OBSERVED. The one `0x01A7` sample in `xivl-captures:derived/payload_samples.json`
(`login.pcapng`) has application bytes `16 02`. Code `0x16` takes the
`0x04FE803B` arm.

## Bank 4072

OBSERVED. The file is `client/chara/pc/<model>/act/cmn/lib/base/4072`. It is
installed for c001 to c009 and for no other model. The c001 file is 96400 bytes,
SHA-256 `b0c152cf310c9c814ed21690276df63f092add6d26714a03ecace55b0b107238`.

STATIC. The path uses `cmn` for every posture group except 1. Group 1, which
includes the drawn weapon posture 2, uses the weapon set directory
([directory step](chara-scheduler-release.md#route-kinds-2-to-5)). OBSERVED: no
such directory holds a bank 4072.

OBSERVED. Its one scheduler has resource ID `main` and one block of 211 frames
with no transition. The clips of c001 are:

| Clip | Class | Start frame | Content |
| ---: | --- | ---: | --- |
| 0 | BindActorClip | 0 | |
| 1 | RapturePhysicsIgnoreLookAtClip | 0 | |
| 2 | MotionClip | 0 | `cbem_bed_out_1`, flags `0xA0`, selector byte `0xFF` |
| 3 | RaptureChantSyncClip | 1 | `D+0x10` is 0 |
| 4 | KillClip | 1 | Lists clip 2 |
| 5 | MotionClip | 1 | `cbem_bed_out_2`, flags `0x20`, motion frames 0 to 210 |
| 6 | RaptureCasterManagedSchClip | 65 | `inn_login_vfx` |

The other models have the same clip classes and motion names in the same order,
except that c007 has no RapturePhysicsIgnoreLookAtClip. The `inn_login_vfx`
start frame differs:

| c001 | c002 | c003 | c004 | c005 | c006 | c007 | c008 | c009 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 65 | 72 | 89 | 115 | 70 | 70 | 146 | 85 | 95 |

### Hold

STATIC. Flags `0xA0` with selector `0xFF` give the lying motion a loop value of
-1 and clip phase 2 (`0x0082F2FB..0x0082F40C`), so it repeats without limit and
does not hold the clock. The
[ChantSync clip](cast-selector-schedulers.md#chant-wait-and-release) does. It
takes phase 1, which stops the scheduler clock at frame 1 and stops the begin
scan (`0x00A1D709..0x00A1D71C`), so clips 4 to 6 wait. It stays until the chant
dword is nonzero, and it reads no time limit.

OBSERVED. `cbem_bed_out_1` is 10 frames long. Its samples at whole
frames 0 to 10 are equal on every channel, in all nine files. It is a still pose.

### Get-up

STATIC. Once the chant dword is nonzero, the KillClip and the second MotionClip
begin in the same scan. The KillClip (slot 1 `0x00DEC7F0`) aborts the lying
clip, whose update retires its motion through `0x007B0FF0` (`0x0082F4F0`).

OBSERVED. `cbem_bed_out_2` runs 210 frames at 30 per second, which is 7.0
seconds. Its first frame equals the lying pose within 0.0003 units. Its last frame
equals frame 0 of `cbnm_id0` of the same model within 0.44 degrees and 0.0003
units. Both comparisons leave out pairs 7 and 9 and scale. The second also
leaves out translation channels of `cbnm_id0` that the decoder could not sample.
The CIBT record of `cbem_bed_out_2` is the same in all nine files: `all` 0,0,2
and `out` 25,2,1 (count, curve, flag).

INFERRED (links: the
[CIBT rules](../resource/motion-resource-request.md#cibt-blend-records) and an
unset cut begun byte). The get-up starts without a blend and blends out over
motion frames 185 to 210.

### Placement

OBSERVED. Neither motion has a root section. The translation of `005_n_hara`
displaces the body, in local x, y, z:

| Model | Lying | End of the get-up |
| --- | --- | --- |
| c001 | -0.441, 0.609, -1.595 | 0.002, 1.074, -0.016 |
| c005 | -0.629, 0.603, -1.601 | -0.003, 0.432, 0.002 |

Over the nine models the lying hip is 0.570 to 0.769 above the actor origin and
1.446 to 1.718 toward local -Z.

INFERRED (link: no root section and no position clip). The actor position does
not change during the pose or the get-up.

STATIC. The [arrival heading step](../net/seam-layout-staging.md#same-zone-continuation-through-stage-12)
adds pi to the player heading for codes `0x15` to `0x21` and `0x23`.
`cancelLogout` makes the same half turn in script before the same pose.

## Bank 4073

OBSERVED. Bank 4073 holds no motion. The c001 file is 1248 bytes, SHA-256
`170ef56808bd5a9c292821c135f3928a632d2a42c228bd2a050001bb0b78fa98`. Its `main`
has a BindActorClip and a RaptureSetParamClip at frame 0 with the text
`chara/cancelchantsyncclip/lib`.

STATIC. That text is the
[bucket 12 control request](../resource/cut-status-and-parameter-clips.md#character-bucket-12-control-request).
It writes 1 to the chant dword of each bucket 12 entry that has a wrapper.
`0x04FE9000` is therefore the release and not a get-up motion. Being class 13,
it does not replace the held class 12 entry.

STATIC. For a code of 21 or more, `LoginEventCommand.fire` locks player control,
runs `0x04FE9000`, waits 8, posts the notice when the code has one and unlocks
control (`command/system/logineventcommand`, `fire` PCs 106 to 183, LPB SHA-256
`c0f76dc92b9beb43ac55b681f01c4874ca587efd37ffb2948492fcdf820ec0f8`). It does not
start the lying pose. `ObjectBed.cancelLogout` turns the player, runs
`0x04FE8000`, waits 1, runs `0x04FE9000` and waits 8
(`chara/npc/object/objectbed`, `cancelLogout` PCs 0 to 25, LPB SHA-256
`4c056254fd1e8c2e3d010d978149da9e25b91f7965c8569b86aa4189c6df3500`).

## Effect bank 59

OBSERVED. `client/vfx/lib/0059` is 112432 bytes, SHA-256
`46117ba78ae401cf5d0bf32bfec6202fdf40ab08a2f5ac04d57ebe1f854c053d`. It has no
`main`. Its scheduler `inn_login_vfx` is one block of 60 frames with a
BindActorClip, a RaptureSoundClip (resource `0x8BE00065`, volume 1.0) and an
ActionClip of 58 frames, all at frame 0. The action of the bank is `yume_get1`.

INFERRED (link: the
[load records and name lookup](animation-bank-routing.md#load-records-and-the-main-search)).
With `0x04FE803B` the `main` of bank 4072 runs and finds `inn_login_vfx` in bank
59. On c001 the sound and effect start 64 frames after the release. The lying
pose itself shows no effect.

INFERRED. With `0x04FE8000` the lookup finds nothing and the get-up runs without
sound or effect. STATIC: a zero lookup result starts no child
(`0x00820680..0x00820856`), and the clip then returns to phase 0
(`0x00820270..0x0082028D`).

## What loses the pose

No retry was found on any of these routes.

- STATIC. A bank path that does not resolve or a load that reports failure ends
  the entry. A pending load is waited for, and the scheduler then starts at
  frame 0 ([entry lifetime](chara-scheduler-release.md#entry-lifetime)).
- INFERRED. In posture group 1 the [path](#bank-4072) names a directory without
  bank 4072. Whether the resolver substitutes another directory was not read.
- STATIC. The [insert gates](chara-scheduler-release.md#refused-insert) can
  refuse the record.
- STATIC. Every appearance apply runs the actor reset `0x00664460`, which
  deletes the queue entries and clears the motion list
  ([apply path](appearance-dirty-apply.md)).
- INFERRED. An insert before the first appearance apply has no model prefix, so
  its bank path does not resolve. STATIC: the CharaVisual constructor makes the
  prefix string at `+0x17C` empty (`0x006B7665..0x006B766B`). The only store
  found through that field address is `0x006B79F6`, in the appearance apply.
- STATIC. `0x007B9920` refuses a motion whose name starts with `cbem` while the
  applied movement level at actor `+0xCD0` is nonzero and no cut has begun
  (`0x007B9983..0x007B99AC`). This covers both bed motions. The scheduler goes
  on without the motion.

INFERRED. If `0x04FE9000` runs while the 4072 entry has no wrapper yet, the
write is skipped (`0x00844F97..0x00844F9B`). The pose then holds with no
release, because that clip is the only writer on this route.

## What ends the hold

STATIC. The hold ends with the chant write, a later class 12 insert, the actor
reset, controller teardown or element destruction.

STATIC. A later class 12 entry normally stops the held scheduler, because the
[bucket limit](chara-scheduler-release.md#limits-and-tick-order) is 1. While
actor float `+0xB30` is above 0.0 the limit pass is skipped, and the pending
entry releases the hold through the
[queue join](cast-selector-schedulers.md#queue-join) instead.

STATIC. Stopping the held scheduler does not stop its motion. With flags `0xA0`
neither end slot of the MotionClip retires it on this start path
([motions at scheduler end](chara-scheduler-release.md#motions-at-scheduler-end)),
so the lying loop stays on the motion list under the new gesture. A movement
level change or a turn start blends it out over 5 frames
([movement](chara-scheduler-release.md#movement-and-the-motion-list)).
INFERRED: the 10 frame blend-out of own movement never takes the lying loop,
because its motion time restarts every 10 frames. INFERRED: when the replacing
gesture ends first, the lying pose can show again.

## Open

- UNPROVED: that the first appearance apply always precedes slot 30 in a retail
  login.
- What moves the player onto the bed at a login. This page covers only the pose
  and the half turn.
- Whether the element lookup in `0x0075C420` can return null when slot 30 runs.
  The routine has no null test.
- Whether a login meets one of the insert gates.
- Whether the first frames of the lying pose blend from the idle. Bank 4072 has
  no CIBT record for `cbem_bed_out_1`, and the default
  [blend count](idle-fidgets.md#blend-length) starts at -1, which means no blend.
  Whether a blend clip runs on the actor before the lying pose was not traced.
- Whether `0x04FE8000` can still find `inn_login_vfx` after bank 59 was loaded on
  the same actor.
- The meaning of actor float `+0xB30`.
- Why codes `0x15` and `0x23` take the selector without the effect bank.
- The emitters of `yume_get1` and the sound of `0x8BE00065`.
