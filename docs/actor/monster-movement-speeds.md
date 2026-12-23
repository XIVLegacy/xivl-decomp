# Monster movement speeds

This page gives the retail `0x00D0` speed list of every monster actor class
seen in the captures, keyed by the client actor class id, and the `0x00CF`
move state and target behavior that goes with each speed. The machine readable
copy is `config/monster_movement_speeds.json`.
[Retail movement attribution](retail-movement-attribution.md) owns the split
by actor kind and the [remote actor auto-move](remote-actor-auto-move.md)
finding owns the client contract.

Labels. OBSERVED means it was counted in the captures. STATIC is carried over
from a linked client finding. INFERRED is an interpretation. UNPROVED is not
established. NOT FOUND means the captures were searched and hold no case.

## Method

The corpus is the `pcapng` files of build `2012.09.19.0001` listed in
`xivl-captures:sources/pcap-1.23b/manifest.yaml`. The producer is
`tools/census_monster_movement_speeds.py`, which reads streams with the
`xivl-captures` extractor and refuses a file whose SHA-256 differs from the
manifest:

```text
python tools/census_monster_movement_speeds.py --captures <xivl-captures> --pcaps <dir> --check
```

- The actor class id is the first Lua value of the monster's `0x00CC`, which
  `NpcBaseClass._onInit` stores as `npcWork.actorClassId`
  (`xivl-client-scripts:docs/actor-director-initializer-operands.md`,
  NPC substitutions). STATIC for the field, OBSERVED for the values.
- A lifetime runs from `0x00CA`, or the first record of an actor, to `0x00CB`.
  Lifetimes without `0x00CC` are left out.
- The zone is bits 19 to 27 of the actor id. OBSERVED: it equals the zone of
  the connection's last `0x0005` in all 526 `/Chara/Npc/` lifetimes that have
  both.
- A speed is the float of a `0x00D0` record in the named slot. Move state is
  the u16 of `0x00CF`, which selects the speed slot of the same number
  (STATIC). Main state is the last `0x0134` of the lifetime.
- Distances are flat (x and z). Intervals use the outer frame timestamp.
- The JSON field `aggro` counts the value at position 4 after the actor class
  id, which the same page reads as `npcWork.battleCommon.aggro`. The captured
  values are 0 and 2. Their meaning is UNPROVED.

## Answer

OBSERVED, over 48 actor classes, 258 lifetimes, 316 `0x00D0` records and 3197
`0x00CF` records:

- Every monster list has three slots: 0 stop (always 0), 1 walk and 2 run.
  Slot 3 is never sent to a monster.
- Each actor class has one list. So does each script class name.
- The list does not change with main state. 258 records were sent before any
  `0x0134`, 40 under main state 2 and 18 under main state 3, and each repeats
  the list of its class.
- Walk and run do not scale together: walk runs from 1.0 to 3.0 and run from
  3.5 to 6.0, and their ratio differs between classes.

Whether one actor class can have different lists in two zones is UNPROVED,
because every actor class was seen in one zone only. Script classes seen in two
or more zones keep one list.

OBSERVED: each base model id (`0x00D6`) also has one list, across the script
classes that share it. The captures therefore do not show whether the server
chose a list by actor class, script class or model. The table is keyed by actor
class id because that is the narrowest of the three.

## Actor classes

Lifetimes are followed by distinct actor ids. Move state counts are `0x00CF`
records in states 0, 1 and 2. Height is the set of second vector `y` values
([second vector height](retail-movement-attribution.md#second-vector-height)).

| Actor class | Script class | Walk | Run | Lifetimes / actors | `0x00D0` | Zone | States 0 / 1 / 2 | Height |
|---:|---|---:|---:|---|---:|---:|---|---|
| 2100301 | `SerowFemaleStandard` | 2 | 5 | 2 / 2 | 2 | 145 | 16 / 2 / 0 | 0 |
| 2100501 | `MonkeyLesserStandard` | 1.5 | 4.5 | 2 / 2 | 2 | 150 | 19 / 4 / 0 | 0 |
| 2100502 | `MonkeyLesserStandard` | 1.5 | 4.5 | 3 / 2 | 3 | 154 | 8 / 5 / 0 | 0 |
| 2100504 | `MonkeyLesserStandard` | 1.5 | 4.5 | 2 / 1 | 2 | 162 | 50 / 11 / 0 | 0 |
| 2100516 | `MonkeyLesserStandard` | 1.5 | 4.5 | 20 / 20 | 20 | 152 | 99 / 27 / 0 | 0 |
| 2100517 | `MonkeyLesserStandard` | 1.5 | 4.5 | 12 / 12 | 12 | 152 | 62 / 21 / 0 | 0 |
| 2100518 | `MonkeyLesserStandard` | 1.5 | 4.5 | 15 / 12 | 15 | 152 | 66 / 9 / 0 | 0 |
| 2100907 | `CactusNormalStandard` | 2 | 5 | 1 / 1 | 1 | 172 | 5 / 0 / 0 | 0 |
| 2100915 | `CactusLesserStandard` | 2 | 5 | 3 / 3 | 3 | 172 | 15 / 0 / 0 | 0 |
| 2101112 | `SpiderChildStandard` | 2 | 5 | 1 / 1 | 1 | 151 | 6 / 0 / 0 | 0 |
| 2101424 | `WolfStandard` | 2 | 6 | 6 / 4 | 6 | 162 | 58 / 12 / 0 | 0 |
| 2101608 | `BombNormalStandard` | 3 | 6 | 2 / 2 | 2 | 172 | 10 / 1 / 0 | 1.4, 1.5 |
| 2102103 | `OrebeetleLesserStandard` | 2 | 5 | 1 / 1 | 1 | 172 | 22 / 5 / 0 | 0 |
| 2102503 | `OgreLesserStandard` | 2.4 | 5.5 | 4 / 4 | 4 | 172 | 15 / 2 / 0 | 0 |
| 2102708 | `FlowerStandard` | 2 | 4.5 | 18 / 5 | 20 | 162 | 309 / 0 / 13 | 0 |
| 2102721 | `FlowerPoisonousStandard` | 2 | 4.5 | 1 / 1 | 1 | 162 | 59 / 0 / 0 | 0 |
| 2103905 | `LadybugStandard` | 1.5 | 4 | 11 / 4 | 11 | 162 | 251 / 63 / 0 | 0 |
| 2104006 | `NuteaterStandard` | 1.2 | 3.7 | 1 / 1 | 1 | 145 | 6 / 3 / 0 | 0 |
| 2104007 | `NuteaterStandard` | 1.2 | 3.7 | 3 / 2 | 3 | 162 | 28 / 6 / 0 | 0 |
| 2104009 | `HareStandard` | 1.2 | 3.7 | 10 / 10 | 10 | 150 | 87 / 20 / 0 | 0 |
| 2104011 | `HareStandard` | 1.2 | 3.7 | 19 / 15 | 19 | 152 | 86 / 20 / 0 | 0 |
| 2104017 | `GlirulusStandard` | 1.2 | 3.7 | 8 / 2 | 8 | 162 | 225 / 91 / 0 | 0 |
| 2104018 | `GlirulusStandard` | 1.2 | 3.7 | 1 / 1 | 1 | 151 | 2 / 4 / 0 | 0 |
| 2104022 | `HareStandard` | 1.2 | 3.7 | 9 / 9 | 9 | 152 | 35 / 12 / 0 | 0 |
| 2104028 | `HareStandard` | 1.2 | 3.7 | 15 / 15 | 15 | 150 | 131 / 59 / 0 | 0 |
| 2104102 | `BatNormalStandard` | 2 | 5 | 5 / 3 | 5 | 152 | 20 / 4 / 0 | 1.3, 1.5, 1.6 |
| 2104105 | `BatNormalStandard` | 2 | 5 | 3 / 3 | 3 | 162 | 12 / 4 / 0 | 1.4, 1.5, 1.6 |
| 2104217 | `SlugLesserStandard` | 2 | 4 | 3 / 2 | 3 | 154 | 3 / 1 / 0 | 0 |
| 2104305 | `PetitghostLesserStandard` | 2.5 | 5.5 | 1 / 1 | 1 | 172 | 27 / 3 / 0 | 1.4 |
| 2104306 | `PetitghostLesserStandard` | 2.5 | 5.5 | 1 / 1 | 1 | 150 | 10 / 0 / 0 | 1.4 |
| 2104324 | `PetitghostLesserStandard` | 2.5 | 5.5 | 1 / 1 | 1 | 150 | 1 / 0 / 0 | 1.7 |
| 2105603 | `ChigoeLesserStandard` | 1 | 4 | 4 / 3 | 4 | 152 | 15 / 8 / 0 | 0 |
| 2105612 | `ChigoeLesserStandard` | 1 | 4 | 12 / 12 | 12 | 150 | 103 / 32 / 0 | 0 |
| 2105705 | `MoleMoleStandard` | 2 | 3.5 | 1 / 1 | 1 | 150 | 8 / 2 / 0 | 0 |
| 2105706 | `MoleMoleStandard` | 2 | 3.5 | 2 / 1 | 2 | 152 | 9 / 0 / 0 | 0 |
| 2105802 | `FireflyNormalStandard` | 2 | 5 | 1 / 1 | 1 | 150 | 6 / 3 / 0 | 1.5 |
| 2105803 | `FireflyNormalStandard` | 2 | 5 | 2 / 2 | 2 | 152 | 10 / 4 / 0 | 1.1, 1.3 |
| 2105901 | `FunguarLesserStandard` | 2 | 4 | 16 / 16 | 16 | 150 | 134 / 12 / 0 | 0 |
| 2105902 | `FunguarLesserStandard` | 2 | 4 | 3 / 3 | 3 | 150 | 22 / 4 / 0 | 0 |
| 2105904 | `FunguarLesserStandard` | 2 | 4 | 1 / 1 | 1 | 154 | 6 / 0 / 0 | 0 |
| 2105916 | `FunguarLesserStandard` | 2 | 4 | 9 / 9 | 9 | 152 | 35 / 3 / 0 | 0 |
| 2105917 | `FunguarLesserStandard` | 2 | 4 | 12 / 12 | 12 | 150 | 89 / 9 / 0 | 0 |
| 2106506 | `LizardmanPugilistStandard` | 2.5 | 5.5 | 1 / 1 | 1 | 172 | 5 / 0 / 0 | 0 |
| 2107606 | `CrabLesserStandard` | 2 | 5 | 1 / 1 | 1 | 162 | 5 / 0 / 0 | 0 |
| 2110308 | `GoblinBommerGlaStandard` | 2 | 5 | 1 / 1 | 1 | 151 | 6 / 0 / 0 | 0 |
| 2202301 | `YakMaleStandard` | 2 | 5 | 2 / 2 | 16 | 162 | 92 / 0 / 47 | 0 |
| 2202305 | `YakFemaleStandard` | 2 | 5 | 2 / 2 | 18 | 162 | 75 / 0 / 58 | 0 |
| 2204502 | `PiranhaSandyStandard` | 1.2 | 3.5 | 4 / 4 | 30 | 162 | 165 / 0 / 85 | 0 |

## Move state and record cadence

OBSERVED. A passive monster gets state 0 and 1, an engaged monster state 0 and
2 ([walk and run](retail-movement-attribution.md#monster-walk-and-run)). The
table gives consecutive `0x00CF` records of one lifetime by their two states.

| States | Records | Target moved | Median interval, s | Median target change, units |
|---|---:|---:|---:|---:|
| 0 to 0 | 2156 | 0 | 2.04 | - |
| 0 to 1 | 111 | 107 | 1.39 | 9.66 |
| 0 to 2 | 49 | 6 | 0.8 | 0.32 |
| 1 to 0 | 98 | 0 | 2.05 | - |
| 1 to 1 | 324 | 11 | 2.03 | 8.49 |
| 2 to 0 | 47 | 0 | 0.78 | - |
| 2 to 2 | 154 | 11 | 0.99 | 0.74 |

## Distances by speed

Each cell is the sample count, then the 25th, 50th and 75th percentile.

A walk leg is the change of target on a state 1 record. Time ratio is the time
from the record that starts a leg longer than 0.5 units to the first state 0
record, divided by leg length over walk speed. Stand time runs from that state
0 record to the next state 1 record that starts a walk. From first is the
distance of a walk target from the first target of the lifetime, which is not
known to be a spawn or home point.

| Walk speed | Leg, units | Time ratio | Stand time, s | From first, units |
|---:|---|---|---|---|
| 1 | 6: 7.24 / 9.93 / 11.26 | 5: 1.06 / 1.13 / 1.17 | - | 6: 7.24 / 9.93 / 11.26 |
| 1.2 | 46: 9 / 10.79 / 12.65 | 22: 1.04 / 1.13 / 1.19 | 17: 20.78 / 25.08 / 27.11 | 46: 9.55 / 11.19 / 15.39 |
| 1.5 | 42: 6.23 / 8.3 / 11.36 | 22: 1.15 / 1.26 / 1.38 | 16: 23.4 / 28.4 / 38.34 | 42: 7.12 / 9.53 / 11.94 |
| 2 | 21: 8.19 / 9.34 / 11.57 | 12: 1.21 / 1.29 / 1.37 | 3: 13.96 / 27.69 / 34.69 | 21: 8.61 / 9.7 / 13.93 |
| 2.4 | 1: 4.44 / 4.44 / 4.44 | - | - | 1: 4.44 / 4.44 / 4.44 |
| 2.5 | 1: 10.38 / 10.38 / 10.38 | 1: 1.03 / 1.03 / 1.03 | - | 1: 10.38 / 10.38 / 10.38 |
| 3 | 1: 18.09 / 18.09 / 18.09 | - | - | 1: 18.09 / 18.09 / 18.09 |

| Run speed | Target change between state 2 targets, units |
|---:|---|
| 3.5 | 8: 0.27 / 0.52 / 0.98 |
| 5 | 9: 0.38 / 0.72 / 1.53 |

OBSERVED. A walking monster receives the leg's destination, not a series of
points along it: 313 of 324 consecutive state 1 records repeat the target, about
2 seconds apart. State 0 then repeats the same target. Stand times are biased
short, because a capture ends a long pause before it can be measured.

INFERRED: the server sends a walk destination once, repeats it on its record
timer and sends state 0 after arrival. A time ratio near 1, with no sample
below 1.0, supports slot 1 as units per second.

## Engaged actors without a class id

Six non-player lifetimes have no `0x00CC`, a three slot list and at least one
state 2 record. They hold the 22 `0x00D0` records that no class id covers. That
they are monsters is INFERRED. The JSON field `engagedUnattributed` carries
them.

| Zone | List | State 2 records | Target changes: count, median, max units |
|---:|---|---:|---|
| 154 | 0, 2, 5 | 1 | none |
| 154 | 0, 2, 5 | 7 | 1, 15, 15 |
| 172 | 0, 2.5, 5.5 | 5 | 1, 0.34, 0.34 |
| 172 | 0, 2.5, 5.5 | 20 | 6, 2.71, 3.99 |
| 172 | 0, 2.5, 5.5 | 18 | 6, 2.18, 4.94 |
| 172 | 0, 2.5, 5.5 | 29 | 7, 2.87, 8.53 |

A change here is counted against the previous `0x00CF` of the same lifetime.

OBSERVED, one case in zone 154: a state 2 record moves the target 15 units, the
next record repeats it 1.33 seconds later and a state 0 record follows 3.35
seconds after the first. 15 units at run speed 5 take 3 seconds. INFERRED: a
run target can also be a destination that the client runs to by itself.

## Using the values

- Send a monster's class list as three slots at spawn.
- Move the server position at the slot speed of the move state sent: walk in
  state 1 and run in state 2.
- For a walk, send the destination with state 1, then the same target with
  state 0 on arrival. The client walks there at slot 1 by itself (STATIC, behind
  the [chase gate](remote-actor-chase-gate.md)).
- For an actor class outside the table the captures give no value. A list shared
  by a script class name is a lead for another actor class of that name, not an
  observation of it.

## Limits

- UNPROVED: speeds of actor classes outside the table.
- UNPROVED: cadence and step length of a long chase. State 2 target changes are
  at most 6.82 units in the actor class table and at most 15 units in the
  [engaged actors without a class id](#engaged-actors-without-a-class-id), and
  no capture is known to hold a sustained chase. A capture of one monster pulled
  and then led away for 30 units or more would settle it.
- NOT FOUND: a monster `0x00CF` with state 3, and a monster lifetime whose
  speed list changes. The effect of a movement status on the list is UNPROVED.
- UNPROVED: a return-to-home speed or state. No leashing monster is identified
  in the captures. No class table lifetime has a `0x00CF` under main state 0
  after it was under main state 2.
- 22 `0x00D0` records of non-player actors have no `0x00CC` and no class id, 18
  of them 0, 2.5, 5.5 in zone 172.
