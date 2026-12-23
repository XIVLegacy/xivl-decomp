#!/usr/bin/env python3
"""Census monster movement speeds per actor class id from the retail captures.

--captures is an xivl-captures checkout (stream and frame readers), --pcaps the
directory holding the corpus named by sources/pcap-1.23b/manifest.yaml. Every
pcap must match its manifest SHA-256. Only per-class and per-speed aggregates
are written: no coordinates, actor ids, names or payload bytes.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import struct
import sys
import zlib
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "config" / "monster_movement_speeds.json"
NPC_PREFIX = "/Chara/Npc/"
MONSTER_PREFIX = "/Chara/Npc/Monster/"
OPCODES = {0x00CA, 0x00CB, 0x00CC, 0x00CF, 0x00D0, 0x00D6, 0x0134, 0x013D}
WALK_MIN_UNITS = 0.5


def instantiate_values(stream: bytes) -> tuple[str, list]:
    """Parse a 0x00CC stream: config/actor_instantiation.json, stream.steps."""
    offset = 0

    def take(count: int) -> bytes:
        nonlocal offset
        chunk = stream[offset : offset + count]
        offset += count
        return chunk

    def string() -> str:
        nonlocal offset
        end = stream.index(0, offset)
        value = stream[offset:end].decode("latin1")
        offset = end + 1
        return value

    def flag() -> bool:
        return take(1)[0] == 3

    take(1)
    path = string()
    flag()
    if flag():  # setup bundle
        take(1)
        string()
        take(1)
        string()
        take(5)
        take(2)
        take(2)
    for _ in range(3):  # controls C, D, E with their words
        if flag():
            take(5)

    values: list = []
    while offset < len(stream):
        tag = take(1)[0]
        if tag == 0x00:
            values.append(struct.unpack(">i", take(4))[0])
        elif tag == 0x01:
            values.append(struct.unpack(">f", take(4))[0])
        elif tag == 0x02:
            values.append(string())
        elif tag in (0x03, 0x04):
            values.append(tag == 0x03)
        elif tag == 0x05:
            values.append(None)
        elif tag == 0x06:
            values.append(struct.unpack(">I", take(4))[0])
        elif tag == 0x0F:
            break
        else:
            raise ValueError(f"unhandled 0x00CC value tag 0x{tag:02x}")
    return path, values


def wrapped_records(path: Path, readers):
    """Yield (connection, time_ms, source actor, record) for clientbound records."""
    reconstruct_lanes, parse_outer_frames = readers
    for connection, lane in enumerate(reconstruct_lanes(path)):
        for frame in parse_outer_frames(lane["streams"].get("s2c", b"")):
            body = frame["body"]
            if body[:2] == b"\x78\x9c":
                body = zlib.decompress(body)
            time_ms = struct.unpack("<Q", frame["timestamp"])[0]
            offset = 0
            while offset + 16 <= len(body):
                size, kind = struct.unpack_from("<HH", body, offset)
                if size < 16 or offset + size > len(body):
                    break
                if kind == 3 and size >= 32:
                    source = struct.unpack_from("<I", body, offset + 4)[0]
                    yield connection, time_ms, source, body[offset + 16 : offset + size]
                offset += size


def lifetimes(records) -> list[dict]:
    """Split one capture's records into actor lifetimes (0x00CA to 0x00CB)."""
    live: dict[tuple[int, int], dict] = {}
    done: list[dict] = []
    zones: dict[int, int] = {}
    for connection, time_ms, source, record in records:
        opcode = struct.unpack_from("<H", record, 2)[0]
        data = record[16:]
        if opcode == 0x0005:
            zones[connection] = struct.unpack_from("<I", data, 4)[0]
            continue
        if opcode not in OPCODES:
            continue
        key = (connection, source)
        if opcode in (0x00CA, 0x00CB) and key in live:
            done.append(live.pop(key))
        if opcode == 0x00CB:
            continue
        life = live.get(key)
        if life is None:
            life = live[key] = {
                "actor": source,
                "zone": zones.get(connection),
                "events": [],
            }
        if opcode == 0x00CC:
            life["path"], life["values"] = instantiate_values(data[0x44 : 0x44 + 192])
        elif opcode == 0x00D0:
            count = struct.unpack_from("<I", data, 0x80)[0]
            speeds = {}
            for index in range(min(count, 16)):
                value, slot = struct.unpack_from("<fH", data, 8 * index)
                speeds[slot] = round(value, 4)
            life["events"].append(("speed", time_ms, speeds))
        elif opcode == 0x00CF:
            x, y, z = struct.unpack_from("<3f", data, 8)
            state = struct.unpack_from("<H", data, 24)[0]
            hover = round(struct.unpack_from("<f", data, 0x24)[0], 2)
            life["events"].append(("move", time_ms, (x, y, z), state, hover))
        elif opcode == 0x0134:
            life["events"].append(("main", time_ms, data[0]))
        elif opcode == 0x00D6:
            life["model"] = struct.unpack_from("<I", data, 0)[0]
        elif opcode == 0x013D:
            life["name"] = struct.unpack_from("<I", data, 0)[0]
    return done + list(live.values())


def summary(values: list[float]) -> dict:
    """Count, extremes and nearest-rank quartiles."""
    ordered = sorted(values)
    if not ordered:
        return {"count": 0}

    def rank(share: float) -> float:
        return round(ordered[min(len(ordered) - 1, int(share * len(ordered)))], 2)

    return {
        "count": len(ordered),
        "min": round(ordered[0], 2),
        "p25": rank(0.25),
        "median": rank(0.5),
        "p75": rank(0.75),
        "max": round(ordered[-1], 2),
    }


def engaged_unattributed(all_lifetimes: list[dict]) -> list[dict]:
    """Lifetimes with no 0x00CC, a three slot list and a state 2 record."""
    rows = []
    for life in all_lifetimes:
        if "path" in life:
            continue
        lists = {
            tuple(sorted(event[2].items()))
            for event in life["events"]
            if event[0] == "speed"
        }
        moves = [event for event in life["events"] if event[0] == "move"]
        if not any(len(values) == 3 for values in lists):
            continue
        if not any(event[3] == 2 for event in moves):
            continue
        changes = [
            math.dist(old[2][::2], new[2][::2])
            for old, new in zip(moves, moves[1:])
            if new[3] == 2 and new[2] != old[2]
        ]
        rows.append(
            {
                "zone": (life["actor"] >> 19) & 0x1FF,
                "list": [speed for _, speed in next(iter(lists))],
                "stateTwoRecords": sum(event[3] == 2 for event in moves),
                "runTargetChangeUnits": summary(changes),
            }
        )
    return sorted(rows, key=lambda row: json.dumps(row, sort_keys=True))


def census(all_lifetimes: list[dict]) -> dict:
    """Aggregate monster lifetimes by actor class id and movement by speed."""
    classes: dict[int, dict] = {}
    transitions: dict[tuple[int, int], dict] = defaultdict(
        lambda: {"records": 0, "moved": 0, "interval": [], "distance": []}
    )
    by_speed: dict[str, dict[float, list[float]]] = defaultdict(
        lambda: defaultdict(list)
    )
    zone_check = Counter()

    for life in all_lifetimes:
        path = life.get("path", "")
        if path.startswith(NPC_PREFIX) and life["zone"] is not None:
            zone_check["lifetimes"] += 1
            zone_check["equal"] += ((life["actor"] >> 19) & 0x1FF) == life["zone"]
        if not path.startswith(MONSTER_PREFIX):
            continue

        class_id, aggro = life["values"][0], life["values"][4]
        entry = classes.setdefault(
            class_id,
            {
                "scriptClass": set(),
                "displayNameId": set(),
                "baseModelId": set(),
                "lifetimes": 0,
                "actors": set(),
                "zones": Counter(),
                "lists": Counter(),
                "speedByMain": Counter(),
                "moves": Counter(),
                "aggro": Counter(),
                "hover": set(),
            },
        )
        entry["scriptClass"].add(path.rsplit("/", 1)[-1])
        entry["displayNameId"].add(life.get("name"))
        entry["baseModelId"].add(life.get("model"))
        entry["lifetimes"] += 1
        entry["actors"].add(life["actor"])
        entry["zones"][(life["actor"] >> 19) & 0x1FF] += 1
        entry["aggro"][aggro] += 1

        speeds: dict[int, float] = {}
        main = "unseen"
        previous = walk = arrived = first = None
        for event in life["events"]:
            if event[0] == "main":
                main = str(event[2])
                continue
            if event[0] == "speed":
                speeds = event[2]
                entry["lists"][tuple(sorted(speeds.items()))] += 1
                entry["speedByMain"][main] += 1
                continue
            _, time_ms, target, state, hover = event
            time = time_ms / 1000
            entry["moves"][(main, state)] += 1
            entry["hover"].add(hover)
            first = first or target
            if previous:
                old_time, old_target, old_state = previous
                distance = math.dist(old_target[::2], target[::2])
                moved = target != old_target
                row = transitions[(old_state, state)]
                row["records"] += 1
                row["interval"].append(time - old_time)
                if moved:
                    row["moved"] += 1
                    row["distance"].append(distance)
                    speed = speeds.get(state)
                    if state == 1:
                        by_speed["walkLegUnits"][speed].append(distance)
                        by_speed["walkTargetFromFirstUnits"][speed].append(
                            math.dist(first[::2], target[::2])
                        )
                    elif state == 2:
                        by_speed["runTargetChangeUnits"][speed].append(distance)
                if state == 1 and old_state != 1:
                    if arrived is not None:
                        by_speed["standSeconds"][speeds.get(1)].append(time - arrived)
                    arrived = None
                    walk = (
                        (time, distance, target) if distance > WALK_MIN_UNITS else None
                    )
                elif state == 1 and walk and target != walk[2]:
                    walk = None
                elif state == 0 and old_state == 1:
                    arrived = time
                    if walk:
                        expected = walk[1] / speeds[1]
                        by_speed["walkTimeOverExpected"][speeds[1]].append(
                            (time - walk[0]) / expected
                        )
                        walk = None
                elif state == 2:
                    walk = arrived = None
            previous = (time, target, state)

    def only(values: set) -> object:
        if len(values) != 1:
            raise ValueError(f"expected one value per actor class, got {values}")
        return next(iter(values))

    rows = {}
    for class_id, entry in sorted(classes.items()):
        if len(entry["lists"]) != 1:
            raise ValueError(f"actor class {class_id} has {len(entry['lists'])} lists")
        speeds = dict(next(iter(entry["lists"])))
        if sorted(speeds) != [0, 1, 2]:
            raise ValueError(f"actor class {class_id} has slots {sorted(speeds)}")
        moves: dict[str, dict[str, int]] = {}
        for (main, state), count in sorted(entry["moves"].items()):
            moves.setdefault(main, {})[str(state)] = count
        rows[str(class_id)] = {
            "scriptClass": only(entry["scriptClass"]),
            "displayNameId": only(entry["displayNameId"]),
            "baseModelId": only(entry["baseModelId"]),
            "stop": speeds[0],
            "walk": speeds[1],
            "run": speeds[2],
            "speedRecords": sum(entry["lists"].values()),
            "speedRecordsByMainState": dict(sorted(entry["speedByMain"].items())),
            "lifetimes": entry["lifetimes"],
            "distinctActors": len(entry["actors"]),
            "zones": {str(zone): n for zone, n in sorted(entry["zones"].items())},
            "moveRecordsByMainStateAndMoveState": moves,
            "aggro": {str(k): n for k, n in sorted(entry["aggro"].items())},
            "hoverHeights": sorted(entry["hover"]),
        }

    return {
        "zoneIdCheck": dict(zone_check),
        "classes": rows,
        "engagedUnattributed": engaged_unattributed(all_lifetimes),
        "moveStateTransitions": {
            f"{old}->{new}": {
                "records": row["records"],
                "targetMoved": row["moved"],
                "intervalSeconds": summary(row["interval"]),
                "targetChangeUnits": summary(row["distance"]),
            }
            for (old, new), row in sorted(transitions.items())
        },
        "bySpeed": {
            name: {f"{speed:g}": summary(values) for speed, values in sorted(d.items())}
            for name, d in sorted(by_speed.items())
        },
    }


def corpus(captures: Path, pcaps: Path) -> list[Path]:
    text = (captures / "sources/pcap-1.23b/manifest.yaml").read_text(encoding="utf-8")
    members = re.findall(r"- file: (\S+\.pcapng)\s+sha256: ([0-9a-f]{64})", text)
    if not members:
        raise ValueError("no members in the capture manifest")
    for name, digest in members:
        if hashlib.sha256((pcaps / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"{name} does not match its manifest SHA-256")
    return [pcaps / name for name, _ in sorted(members)]


def build(captures: Path, pcaps: Path) -> dict:
    sys.path.insert(0, str(captures / "tools" / "extractors"))
    from extract_streams import parse_outer_frames, reconstruct_lanes

    readers = (reconstruct_lanes, parse_outer_frames)
    paths = corpus(captures, pcaps)
    found: list[dict] = []
    for path in paths:
        found += lifetimes(wrapped_records(path, readers))
    return {
        "format": "xivl-monster-movement-speeds-v1",
        "source": {
            "corpus": "xivl-captures:sources/pcap-1.23b/manifest.yaml",
            "build": "2012.09.19.0001",
            "captures": len(paths),
            "instrument": "tools/census_monster_movement_speeds.py",
        },
        **census(found),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--captures", type=Path, required=True)
    parser.add_argument("--pcaps", type=Path, required=True)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    text = json.dumps(build(args.captures, args.pcaps), indent=1) + "\n"
    if args.check:
        if OUTPUT.read_text(encoding="ascii") != text:
            print(f"{OUTPUT.name} differs from the captures")
            return 1
        print(f"{OUTPUT.name} matches the captures")
        return 0
    OUTPUT.write_bytes(text.encode("ascii"))
    print(f"wrote {OUTPUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
