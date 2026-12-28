# Layout objects switched by time of day and weather

Which objects of the installed MapLayout files the retail client turns on and
off by itself from the current weather ID and Eorzea time: lamps, window
light, birds, beacons, scheduled movers, rain and sand effects. A condition
holds only weather IDs and half-hour masks and names no server message.

Addresses are VAs in 1.23b `ffxivgame.exe` (15996808 bytes, image base
`0x00400000`, SHA-256
`9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9`).
Instructions were decoded with Capstone from the file bytes. The census is a
read of the installed layouts. No client was run.

The condition evaluator, its half-hour mask and its admission gates are on
[TimeLine weather-condition evaluator](timeline-weather-condition.md). This
page adds what the installed data conditions and two VFX routes.

## Verdict

| Claim | Tier | Section |
|---|---|---|
| 598 of 4185 installed TimeLine nodes carry a weather condition, and 222 of the 598 have a partial-day mask | OBSERVED | [Census](#census) |
| The usual night window of those records is 18:00 to 06:00 and the usual day window 06:00 to 18:00 | OBSERVED | [Day and night](#day-and-night) |
| No night or day record lists weather ID 8027 | OBSERVED | [Weather IDs a record does not list](#weather-ids-a-record-does-not-list) |
| Some layouts run fixed cycles of one to four hours, including beacon blink patterns and moving objects | OBSERVED | [Cycles and short windows](#cycles-and-short-windows) |
| Rain, storm, sand, fog and mist effects are records whose masks are all day for the named IDs | OBSERVED | [Weather-only records](#weather-only-records) |
| A VFX placed in a queued weather layout starts at alpha 0 and can follow the weather fraction | STATIC | [Weather layout VFX alpha](#weather-layout-vfx-alpha), [weather change fade](weather-layout-effects.md#weather-change-fade) |
| `VfxGraphManager` positions the playback of graphs whose byte `+0xC4` is 0 from the Eorzea time of day | STATIC, no caller of the routines that create its graphs was traced | [VFX graph time position](#vfx-graph-time-position) |

## Rule

The evaluator `0x007FCBF0` belongs to a layout TimeLine instance. It reads

- the newest queued weather ID (`0x007E14D0`), so a condition changes as soon
  as a weather change is queued, not at the middle of the transition as
  [ambience](music-modes-and-weather-ambience.md#weather-layout) does, and
- the half hour of the Eorzea day from the weather manager clock
  (`0x007E0430`), see [Eorzea clock source](eorzea-clock-source.md).

One half hour is 87.5 real seconds. A set bit starts the TimeLine and a clear
bit resets a TimeLine that the evaluator had started. An object whose bit is
clear when the record is first evaluated is not touched and keeps its authored
state. Admission of a given instance to the evaluator stays conditional, as the
evaluator page states.

## Census

OBSERVED. The 287 installed MapLayout files were parsed with
`xivl-tools:tools/research/census_layout.py`, `parse_layout`, at revision
`21bc3ea964b5a0994f5f480157ad5b6247ec6827`. A node of class
`TimeLineBaseObject` holds its property reference at `+0x1C`. The property
holds the condition vector at `+0x10` and its count at `+0x14`. Each entry is
8 bytes: a u16 weather ID and the six mask bytes at `+2`. Clip names are
strings of the SCB blob at node `+0x14` with size `+0x18`. Record names below
are node names. A name is a label and not proof of what an object looks like.

| Records | Count |
|---|---:|
| TimeLine nodes | 4185 |
| With a condition vector | 598 |
| Every entry all day or never | 376 |
| At least one partial-day mask | 222 |

Vectors hold 17, 19, 21, 22 or 23 entries. In each of the 222, every entry is
either never or one shared mask.

## Day and night

| Mask of the on entries | On IDs | Records |
|---|---|---:|
| 18:00 to 06:00 | every listed ID | 118 |
| 18:00 to 06:00 | 8001-8003 | 6 |
| 18:00 to 06:00 | 8030 | 5 |
| 18:00 to 06:00 | 8029 | 2 |
| 06:00 to 18:00 | 8001-8003 | 36 |
| 06:00 to 18:00 | every listed ID | 12 |
| 06:30 to 17:30 | 8001-8003 and 8031 | 4 |
| 06:30 to 17:30 | 8001-8003 and 8029-8032 | 3 |

Weather names by ID are on
[Region weather resource rows](region-weather-resource-rows.md): 8001 to 8003
are `wtr_fine`, `wtr_suny` and `wtr_clod`.

INFERRED from record and VFX resource names: night records are mostly lamp and
window effects, for example
`time_vfx_lampa_yoru` in `wil_w0_twn01`, `time_vfx_hwin_vst1` in several
fields and the numbered `time_vfx_tNN_vtp1` records of `sea_s0_twn01` and
`fst_f0_twn01`. Day records include `bird`, `butf` and `ray` names, which
mostly require clear weather. Three of the 598 conditioned
records carry a `LayRapturePointLightClip`. Only one of them has a partial-day mask:
`time_bg_bh_lam00_lop0` in `sea_s0_fld03` (`data/29/D9/00/05.DAT`), on from
18:00 to 06:00. The other two, `time_bg_smmr_show` in `srt_o0_lin01` and
`srt_o0_lin02`, switch on weather 8029 alone. The registered zone point light
route is on the
[lighting page](zone-lighting-source-and-time-of-day.md#zone-point-light-route).

The layout night of 18:00 to 06:00 differs from the script predicate
`isHydaelynNight`, whose night is 19:00 to 05:00, see
[WorldMaster](../actor/world-master.md).

## Cycles and short windows

| Layout files | Records | Mask |
|---|---|---|
| `wil_w0_twn02`, `wil_w0_dun02` | `time_bg_carg_a2_stt0` | hours 0, 4, 8, 12, 16, 20 |
| same | `time_bg_carg_a1_stt1`, and `b1_stt1` in `dun02` | hours 1, 5, 9, 13, 17, 21 |
| same | `time_bg_carg_a1_stt0`, and `b1_stt0` in `dun02` | hours 2, 6, 10, 14, 18, 22 |
| same | `time_bg_carg_a2_stt1` | hours 3, 7, 11, 15, 19, 23 |
| `lak_l0_fld01` | `time_vfx_bcn_lmp_a` to `_d` | four different patterns of one hour slots, with sound clips |
| `lak_l0_fld01` | `time_vfx_bcn_slmp` | 18:00 to 06:00 |
| `sea_s0_dun04`, `sea_s0_dun06` | `time_vfx_a`, `_b`, `_vtp` records | repeating patterns with sound clips |
| `srt_o0_lin01`, `srt_o0_lin02` | `time_vfx_t1_vtp2` | 07:00, 09:00, 11:00, 13:00, 15:00 and 17:00, one hour each, in 8001-8005 |
| `roc_r0_low`, `roc_r0_fld01` | `time_vfx_bt_nrs`, `time_vfx_norosi_von1` | 07:00 to 08:00 and 19:00 to 20:00 |
| `roc_r0_dun05` | `time_vfx_bird_vtp1` | 04:00, 11:00, 17:00 and 22:00, half an hour each |
| `sea_s0_air01`, `fst_f0_air01` | `time_stt0` | 03:00 and 15:00, half an hour each |
| `wil_w0_air01` | `time_stt0` | 03:00, 09:00, 15:00 and 21:00, half an hour each |
| `roc_r0_air01` | `time_stt0` | 09:00 and 21:00, half an hour each |
| the four air layouts | `time_end0` | 09:00 and 21:00, half an hour each |
| `sea_s0_low`, `wil_w0_low`, `fst_f0_low`, `srt_o0_low` | `hanabi2`, `natu` and `starttime` records | 20:00 to 20:30 in 8029 only |

The `carg` records carry transform clips and scheduler calls. INFERRED: they
move objects on a four-hour cycle with no server message. The 8029 records are
the start of the summer fireworks, see
[Limsa fireworks bindings](limsa-fireworks-scheduler-bindings.md). The meaning
of the air layout `stt0` and `end0` records was not traced.

## Weather IDs a record does not list

The evaluator treats an unlisted ID as no match, and resets only what it had
started. Of the 131 records on the 18:00 to 06:00 mask, none lists 8027, 9 list
8028 and 103 list 8029 and 8032. A listed ID can carry an empty mask: of the 9
that list 8028, only the `time_vfx_t4_vtp1` records of `srt_o0_lin01` and
`srt_o0_lin02` turn on under it. None of the 48 records on the 06:00 to 18:00
mask lists 8027 or 8028.

INFERRED: under a weather ID that a record does not list or lists with an empty
mask, that lamp or bird is not started, and one already running is reset. A
record that was never started keeps its authored state, which was not read. So
under the seasonal IDs 8027 and 8028 most night lamp records are unstarted or
reset. No record of the 222 with a partial-day mask turns on under 8027.

## Weather-only records

376 records have only all-day or never masks, so the weather ID alone decides
them. The largest groups:

| On for | Records | Names |
|---|---:|---|
| 8007, 8008, 8009, 8010 | 85 | VFX clips, 33 named `rain` |
| 8027 / every other listed ID | 60 / 60 | seasonal show and hide pairs, see [city Halloween owners](city-halloween-owner-joins.md) |
| 8006 | 52 | VFX clips, 11 named `stom` or `storm` |
| 8030 and 8032 / every other listed ID | 25 / 23 | seasonal show and hide pairs |
| 8012 | 22 | VFX clips named `sand` |
| 8028 | 9 | show records, mostly ring and `mog` names |
| 8017 | 4 | VFX clips named `fog` |
| 8007 | 4 | VFX clips named `rain` |
| 8004 | 3 | records named `mist` |

The region table authors 8007 and 8010 as rain and bolt, and no row with 8008
or 8009.

## Weather layout VFX alpha

STATIC. `RaptureVfxInstanceObjectProperty` (vtable `0x00FF2E84`) has its own
weather rule, separate from TimeLine records. It acts only when its layout is
one of the queued weather layouts (`0x007E20C0` over manager `+0x6C`). The
setup routine writes the two alpha fields first and applies that test before it
submits.

- The setup routine `0x007FF040` (called at `0x008D502C` and `0x008D5038`)
  runs `0x007FE1A0`. That writes property `+0xB8` = 0 and `+0xBC` = 1 and
  submits colour (1, 1, 1, min of the two) through the target's slot `+0x44`,
  so the effect starts transparent.
- The update `0x007FE280` calls `0x007FCF30`. When weather manager dword
  `+0x158` reads 3, it writes `+0xB8` = `1 - f` for the layout of the older
  queue entry (`0x007E4030(1)`) and `f` for any other, where `f` is the
  [weather fraction](../net/weather-transition-runtime.md). With any other
  value it writes 1.0.
- When byte `+0xB4` is set, `+0xBC` takes manager float `+0x1A0`. `0x007FF040`
  sets the byte when the name of the property contains `cbind_`
  (`0x00FF20B8`).
- The submitted alpha is the smaller of `+0xB8` and `+0xBC`.

The manager constructor writes 3 to `+0x158` (`0x007E8CD9`) and the actor
constructor then calls the setter `0x007E1580` (`0x0062D97C`), which stores 0
while the queue is empty. The queue routines write it from the number of queued
layouts, see [weather change fade](weather-layout-effects.md#weather-change-fade).
UNPROVED: the sender and values of the message that reaches the setter call at
`0x0062CF16`.

## VFX graph time position

STATIC. The manager routines for messages 100 and 102 (`0x007E1600` and
`0x007E1820`, see [Eorzea clock source](eorzea-clock-source.md#alternate-clock))
hand the Eorzea seconds of the day `s` to `0x0080B5E0`. Its receiver is the
object at `+0x368` of the pointer at weather manager `+0x48`. The manager
constructor stores its second argument there (`0x007E8B71`), which is the
`MapLayoutActor` that builds the manager (`0x0062D960..0x0062D964`). The actor
constructor builds the `+0x368` object with `0x0080E1A0`
(`0x0062D92C..0x0062D93F`), vtable `0x00FF55C0`,
`.?AVVfxGraphManager@Vfx@Scene@Application@@`.

- The target position is `s / (86400 * 30.0)` of the graph length
  (`0x00FE5490`).
- `0x00809E90` runs on each child of the vector at `+0x38`. It skips a child
  whose byte `+0xC4` or `+0xC5` is 1. For any other child it sets `+0xC5` and
  advances the graph from its current fraction to the target, wrapping forward.
  `0x0080A840` clears `+0xC5` again (`0x0080A88C`, `0x0080A89F`).
- `0x0080AF10`, from the manager update, feeds one child per admitted call
  with the clock of `0x007E0430`.
- The graph constructor `0x0080C630` writes `+0xC4` = 0. Manager slot 3
  (`0x0080D030`) sets the byte of a graph it creates from its fifth argument.
  Slot 4 (`0x0080D170`) creates graphs and leaves it 0. A nonzero byte
  therefore removes a graph from clock positioning.
- `0x00809D50` places a graph with `+0xC4` = 0 once when its resource is
  attached and then writes 0.0 through the graph's slot `+0xAC`.

INFERRED: the graph slots `+0x44`, `+0x48` and `+0x8C` are position, length and
advance. NOT FOUND: a direct `call` or `jmp` to slot 3 or slot 4. Each has one
stored pointer, its vtable cell. Which graphs these create and what they draw
is open.

## Server implications

- INFERRED: send the weather ID and keep the packet-header clock correct. The
  records for lamps, window light, birds, beacons and the cycles above take no
  other input, so no per-object message is needed for those admitted in a live
  zone. Compute server-side times with the
  [client conversion](eorzea-clock-source.md#conversion).
- A weather change switches conditioned records as soon as it is queued. Sound
  ambience and lighting follow the transition fraction instead.
- INFERRED: under 8027 or 8028 most night lamp records here are unstarted or
  reset.
- A server rule that must match when night lamp records switch should use 18:00
  to 06:00. A rule that must match client scripts keeps `isHydaelynNight`.

## Open

- Which records of the census are admitted to the evaluator in a live zone.
- The sender and values of the message that reaches the `+0x158` setter call at
  `0x0062CF16`.
- The target of the air layout `time_stt0` and `time_end0` records.
- The callers of manager slots 3 and 4, which create VFX graphs.

To reproduce the census, run `parse_layout` over every installed DAT whose
first bytes are `MapLayoutResourceData`, select `TimeLineBaseObject` nodes and
read the fields above. Mask bit `n` is half hour `n` of the day, least
significant bit first. For the VFX routes decode `[0x007FCF30,0x007FCFBB]`,
`[0x007FE1A0,0x007FE37C]`, `0x007FF040`, `0x007E20C0`, `0x007E4030`,
`[0x00809D50,0x00809E87]`, `[0x00809E90,0x0080A133]`, `0x0080A840`,
`0x0080AF10`, `0x0080B5E0`, `0x0080D030` and `0x0080D170`.
