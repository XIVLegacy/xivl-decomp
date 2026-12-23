#!/usr/bin/env python3
"""Tests for the monster movement speed census and catalog."""

from __future__ import annotations

import json
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import census_monster_movement_speeds as census  # noqa: E402

PASSED: list[str] = []
FAILED: list[str] = []


def check(name: str, condition: bool) -> None:
    (PASSED if condition else FAILED).append(name)


def life(speeds: dict, events: list) -> dict:
    return {
        "actor": (4 << 28) | (150 << 19) | 1,
        "zone": 150,
        "path": "/Chara/Npc/Monster/Test/TestStandard",
        "values": [2100000, True, True, 10, 2],
        "name": 3100000,
        "model": 10000,
        "events": [("speed", 0, speeds), *events],
    }


def main() -> int:
    stream = (
        b"\x02/Chara/Npc/Monster/A\0\x04\x04\x04\x04\x04"
        + b"\x00"
        + struct.pack(">i", 2101608)
        + b"\x03\x04\x0f"
    )
    check(
        "instantiate values",
        census.instantiate_values(stream)
        == ("/Chara/Npc/Monster/A", [2101608, True, False]),
    )

    # A 12 unit leg at walk 1.5 takes 8 s. The state 0 record follows at 10 s.
    walk = [
        ("move", 1000, (0.0, 0.0, 0.0), 0, 0.0),
        ("move", 2000, (12.0, 0.0, 0.0), 1, 0.0),
        ("move", 12000, (12.0, 0.0, 0.0), 0, 0.0),
        ("main", 13000, 2),
        ("move", 13000, (13.0, 0.0, 0.0), 2, 0.0),
    ]
    speeds = {0: 0.0, 1: 1.5, 2: 4.5}
    result = census.census([life(speeds, walk)])
    row = result["classes"]["2100000"]
    check("slots", (row["stop"], row["walk"], row["run"]) == (0.0, 1.5, 4.5))
    check("zone from actor id", row["zones"] == {"150": 1})
    check(
        "move states split by main state",
        row["moveRecordsByMainStateAndMoveState"]
        == {"2": {"2": 1}, "unseen": {"0": 2, "1": 1}},
    )
    check("walk leg", result["bySpeed"]["walkLegUnits"]["1.5"]["median"] == 12.0)
    check(
        "walk time ratio",
        result["bySpeed"]["walkTimeOverExpected"]["1.5"]["median"] == 1.25,
    )
    check(
        "run target change",
        result["bySpeed"]["runTargetChangeUnits"]["4.5"]["median"] == 1.0,
    )
    try:
        census.census([life(speeds, []), life({0: 0.0, 1: 2.0, 2: 5.0}, [])])
        check("mixed lists are refused", False)
    except ValueError:
        check("mixed lists are refused", True)

    chase = life(speeds, [("move", 1000, (0.0, 0.0, 0.0), 0, 0.0)])
    del chase["path"]
    chase["events"].append(("move", 2000, (15.0, 0.0, 0.0), 2, 0.0))
    engaged = census.engaged_unattributed([chase, life(speeds, walk)])
    check(
        "engaged actors without a class",
        len(engaged) == 1 and engaged[0]["runTargetChangeUnits"]["max"] == 15.0,
    )

    catalog = json.loads(census.OUTPUT.read_text(encoding="ascii"))
    rows = catalog["classes"]
    check("actor classes", len(rows) == 48)
    check("lifetimes", sum(r["lifetimes"] for r in rows.values()) == 258)
    check("speed records", sum(r["speedRecords"] for r in rows.values()) == 316)
    check(
        "move records",
        sum(
            count
            for row in rows.values()
            for states in row["moveRecordsByMainStateAndMoveState"].values()
            for count in states.values()
        )
        == 3197,
    )
    hare = rows["2104009"]
    check("hare speeds", (hare["walk"], hare["run"]) == (1.2, 3.7))

    for name in FAILED:
        print(f"FAIL {name}")
    print(f"{len(PASSED)} passed, {len(FAILED)} failed")
    return 1 if FAILED else 0


if __name__ == "__main__":
    raise SystemExit(main())
