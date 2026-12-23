# Retail movement attribution

This page attributes the Map clientbound `0x00D0` speed lists and `0x00CF`
movement records in the retail captures to actor kinds. The
[wire census](../net/move-actor-wire-census.md) owns the unattributed counts.
The [remote actor auto-move](remote-actor-auto-move.md) finding owns the client
contract.

Labels. OBSERVED means it was counted in the captures. INFERRED is an
interpretation. STATIC is carried over from the linked client finding. OPEN is
not established.

## Identity and method

Evidence is the 54 `pcapng` files of build `2012.09.19.0001` listed in
`xivl-captures:sources/pcap-1.23b/manifest.yaml`. Each local file was checked
against its manifest SHA-256 and all 54 matched. Streams and frames were read
with `reconstruct` and `parse_outer_frames` from
`xivl-captures:tools/extractors/extract_streams.py`. Time is the 8-byte outer
frame timestamp, read as milliseconds. Offsets count from the wrapped record,
whose u16 opcode is at offset 2.

Joins, all inside one capture unless stated:

- An actor lifetime starts at `0x00CA` (or at the first record of an actor seen
  without one) and ends at `0x00CB`.
- The script class path is the string in `0x00CC`. The base model id is the u32
  at offset 16 of `0x00D6`. The main state is the byte at offset 16 of the last
  `0x0134`.
- A record whose sub-event source actor equals its target actor belongs to the
  recipient itself.
- Lifetimes with no `0x00CC` are unattributed. The one exception is the
  [remote players](#remote-players), joined by actor id across captures.

No coordinates, actor ids, names or payload bytes are recorded here.

## `0x00D0` speed list by actor kind

Speeds are slots 0 upward. All 1247 records are attributed or listed as
unattributed below.

| Actor kind (script class path) | Records | List |
|---|---:|---|
| Recipient, on foot | 205 | 0, 2, 5, 5 |
| Recipient, mounted | 14 | 0, 3.6, 9, 9 |
| Another player | 131 | 0, 2, 5, 5 |
| `/Chara/Npc/Populace/` | 300 | 0, 2, 5, 5 |
| `/Chara/Npc/Populace/` | 80 | 0, 2, 5 |
| `/Chara/Npc/Populace/` | 5 | 0, 2.5, 8 |
| `/Chara/Npc/Populace/` | 1 | 0, 5, 10, 5 |
| `/Chara/Npc/Object/` | 92 | 0, 2, 5 |
| `/Chara/Npc/Object/` | 2 | 0, 2, 5, 5 |
| `/Chara/Npc/MapObj/` | 15 | 0, 2, 5 |
| `/Chara/Npc/Monster/` | 316 | per class, three slots, table below |
| `/Area/`, `/Director/`, `/World/`, `/System/` | 64 | 0 only |
| Unattributed non-player actors | 22 | 0, 2.5, 5.5 (18) and 0, 2, 5 (4) |

The 131 records for another player are 5 attributed inside their capture and
126 joined by actor id. OBSERVED. Every monster class carries one list in every
record, and repeated records within a lifetime repeat that list.

## Monster classes

Class names are the last element of the script class path. States are the
`0x00CF` record counts for state 0, 1 and 2. No monster record has state 3.
[Monster movement speeds](monster-movement-speeds.md) splits the lists by actor
class id.

| Class | Base model | Lifetimes | List | State 0 / 1 / 2 | Second-vector `y` |
|---|---:|---:|---|---|---|
| `SerowFemaleStandard` | 10004 | 2 | 0, 2, 5 | 16 / 2 / 0 | 0 |
| `MonkeyLesserStandard` | 10006 | 54 | 0, 1.5, 4.5 | 304 / 77 / 0 | 0 |
| `CactusLesserStandard` | 10011 | 3 | 0, 2, 5 | 15 / 0 / 0 | 0 |
| `CactusNormalStandard` | 10011 | 1 | 0, 2, 5 | 5 / 0 / 0 | 0 |
| `CrabLesserStandard` | 10013 | 1 | 0, 2, 5 | 5 / 0 / 0 | 0 |
| `SpiderChildStandard` | 10017 | 1 | 0, 2, 5 | 6 / 0 / 0 | 0 |
| `WolfStandard` | 10023 | 6 | 0, 2, 6 | 58 / 12 / 0 | 0 |
| `BombNormalStandard` | 10028 | 2 | 0, 3, 6 | 10 / 1 / 0 | 1.4, 1.5 |
| `OrebeetleLesserStandard` | 10033 | 1 | 0, 2, 5 | 22 / 5 / 0 | 0 |
| `YakFemaleStandard` | 10035 | 2 | 0, 2, 5 | 75 / 0 / 58 | 0 |
| `YakMaleStandard` | 10035 | 2 | 0, 2, 5 | 92 / 0 / 47 | 0 |
| `OgreLesserStandard` | 10037 | 4 | 0, 2.4, 5.5 | 15 / 2 / 0 | 0 |
| `FlowerStandard` | 10039 | 18 | 0, 2, 4.5 | 309 / 0 / 13 | 0 |
| `FlowerPoisonousStandard` | 10039 | 1 | 0, 2, 4.5 | 59 / 0 / 0 | 0 |
| `LadybugStandard` | 10501 | 11 | 0, 1.5, 4 | 251 / 63 / 0 | 0 |
| `HareStandard` | 10502 | 53 | 0, 1.2, 3.7 | 339 / 111 / 0 | 0 |
| `GlirulusStandard` | 10502 | 9 | 0, 1.2, 3.7 | 227 / 95 / 0 | 0 |
| `NuteaterStandard` | 10502 | 4 | 0, 1.2, 3.7 | 34 / 9 / 0 | 0 |
| `BatNormalStandard` | 10503 | 8 | 0, 2, 5 | 32 / 8 / 0 | 1.3 to 1.6 |
| `SlugLesserStandard` | 10504 | 3 | 0, 2, 4 | 3 / 1 / 0 | 0 |
| `PetitghostLesserStandard` | 10505 | 3 | 0, 2.5, 5.5 | 38 / 3 / 0 | 1.4, 1.7 |
| `PiranhaSandyStandard` | 10507 | 4 | 0, 1.2, 3.5 | 165 / 0 / 85 | 0 |
| `ChigoeLesserStandard` | 10512 | 16 | 0, 1, 4 | 118 / 40 / 0 | 0 |
| `MoleMoleStandard` | 10513 | 3 | 0, 2, 3.5 | 17 / 2 / 0 | 0 |
| `FireflyNormalStandard` | 10515 | 3 | 0, 2, 5 | 16 / 7 / 0 | 1.1 to 1.5 |
| `FunguarLesserStandard` | 10516 | 41 | 0, 2, 4 | 286 / 28 / 0 | 0 |
| `LizardmanPugilistStandard` | 10903 | 1 | 0, 2.5, 5.5 | 5 / 0 / 0 | 0 |
| `GoblinBommerGlaStandard` | 10912 | 1 | 0, 2, 5 | 6 / 0 / 0 | 0 |

## `0x00CF` by actor kind

| Actor kind | Records | States |
|---|---:|---|
| Recipient | 0 | none |
| Populace | 2812 | 0 |
| Object | 1574 | 0 |
| MapObj | 125 | 0 |
| Area, director, world and system actors | 64 | 0 |
| Monster | 3197 | 0 (2528), 1 (466), 2 (203) |
| Another player | 1213 | 0 (113), 1 (67), 2 (872), 3 (161) |
| Unattributed non-player actors | 6115 | 0 (5688), 1 (347), 2 (80) |

OBSERVED. The recipient never receives `0x00CF` for itself. State 3 appears
only for another player.

### Spawn

In all 817 lifetimes that hold both `0x00CA` and a `0x00CF`, the records up to
the first `0x00CF` end with `0x00D0`, `0x00CE`, `0x00CF` in that order, and the
script instantiate `0x00CC` comes later.

### Idle repeat

A standing Populace, Object or MapObj actor keeps receiving `0x00CF` with state
0, the same target and the same rotation. The median interval between two
records is 2.04 seconds. An idle monster shows the same cadence (2.04 seconds
between consecutive state 0 records). OBSERVED. INFERRED: the server repeats the
current placement on a timer of about 2 seconds. Whether range or another
condition gates the repeat is OPEN.

### Monster walk and run

For monsters the state follows the main state from `0x0134`.

| Main state | State 0 | State 1 | State 2 |
|---|---:|---:|---:|
| 0 | 1966 | 435 | 0 |
| 2 | 263 | 0 | 179 |
| 3 | 72 | 0 | 24 |
| no `0x0134` seen | 227 | 31 | 0 |

OBSERVED. INFERRED: a passive monster walks with state 1 and an engaged monster
runs with state 2.

INFERRED: a walking monster's target is a destination, not its current
position. OBSERVED: 107 of 111 changes from state 0 to state 1 move the target,
313 of 324 consecutive state 1 records repeat it (median interval 2.03
seconds), and all 98 changes from state 1 to state 0 keep it. In
62 walks longer than 0.5 units with an unchanged destination, the time from the first state 1 record
to the first state 0 record divided by (flat distance between the old and new
target / slot 1 speed) has percentiles 5, 25, 50 and 75 of 1.03, 1.08, 1.19 and
1.32. This is consistent with slot 1 being distance units per second and the
state 0 record following arrival. INFERRED.

Run records between consecutive state 2 records are closer together (median
0.99 seconds), and 17 of the 203 state 2 records that follow a record move the
target.

### Remote players

The four lifetimes of another player in combat captures have no `0x00CC` in
their own capture. Their actor ids carry a `Player_work` instantiate in other
captures. INFERRED from that join that they are players.

Nearly all of these records come from one capture. While such a player moves,
they arrive mostly in frames of two (548 frames of two, 103 of one, 4 larger),
with a median of 0.34 seconds between frames of one moving state. In a frame of two the first record lies close to the last
target of the frame before, and the second advances further. Flat distance per
second between the last targets of consecutive frames, grouped by the state of
those two records, has these medians. OBSERVED.

| State | Pairs | Median units per second | List entry |
|---:|---:|---:|---:|
| 1 | 23 | 2.0 | 2 |
| 2 | 417 | 4.93 | 5 |
| 3 | 56 | 3.99 | 5 |

States 1 and 2 agree with the list entry of the same slot, which supports the
per-second unit of the `0x00D0` values. The lower state 3 median is OPEN.

## Second vector height

`x` and `z` are 0 in every record. The client adds `y` to a ground query hit
(STATIC), and the reading of `y` as a height above the ground is INFERRED
([second vector](remote-actor-auto-move.md#second-vector)).

- OBSERVED. Among attributed monsters, `y` is nonzero in every record of the 16
  lifetimes of `BatNormalStandard`, `BombNormalStandard`,
  `FireflyNormalStandard` and `PetitghostLesserStandard` (115 records, idle and
  walking), and 0 in every record of all other monster lifetimes.
- OBSERVED. `y` is 0 for every player, Populace, Object, MapObj, area, director,
  world and system record.
- OBSERVED. The other 301 nonzero records belong to 15 unattributed lifetimes,
  four of which join by actor id to a bat or petitghost class in another
  capture.
- OBSERVED. `y` is constant within a lifetime, and each actor id that carries a
  nonzero value carries one value, between 1.1 and 1.7. Actors of one class
  differ.

INFERRED: `y` is a per-placement hover height of airborne monsters. How the
server chose it is OPEN.

## Client and server notes

A server that reproduces the captured behavior sends, per actor:

- At spawn, `0x00D0`, then `0x00CE`, then `0x00CF`, with `0x00CC` later.
- No `0x00CF` to a player about its own actor. No capture holds one.
- The list of the actor's kind from the tables above. The captures give no rule
  for actors outside them.
- State 0 with an unchanged target about every 2 seconds for a standing actor.
- For a walking monster, the destination with state 1, repeated, then state 0.
  For an engaged monster, state 2.
- A hover height in the second vector `y` for the airborne classes above, and 0
  otherwise.

## Open

- Attribution of the 419 unattributed non-player lifetimes that hold `0x00CF`,
  413 of which hold no `0x00D0`. They lack an instantiate record in their
  capture. Only the second-vector join by actor id was applied to them.
- Which Populace actors receive three slots, four slots, 0, 2.5, 8 or
  0, 5, 10, 5. The class path does not separate them.
- Speeds of monster classes outside the captures.
- The repeat condition of the 2 second records.
