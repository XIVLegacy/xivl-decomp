#!/usr/bin/env python3
"""Tests for config/net_opcode_bounds.json."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config" / "net_opcode_bounds.json"
ADDRESS_RE = re.compile(r"^0x[0-9a-fA-F]{6,8}$")
IMAGE_BASE = 0x00400000
IMAGE_END = 0x01399000
TEXT_START = 0x00401000
TEXT_END = 0x00F3C56D

PASSED: list[str] = []
FAILED: list[str] = []


def check(name: str, condition: bool) -> None:
    (PASSED if condition else FAILED).append(name)


def opcodes(rows: list[dict]) -> list[int]:
    return [int(row["opcode"], 16) for row in rows]


def expand(ranges: list[str]) -> list[int]:
    values: list[int] = []
    for text in ranges:
        low, _, high = text.partition("..")
        values.extend(range(int(low, 16), int(high or low, 16) + 1))
    return values


def in_text(text: str) -> bool:
    return bool(ADDRESS_RE.match(text)) and TEXT_START <= int(text, 16) < TEXT_END


def stub_digest(slots: list[dict]) -> str:
    lines = "".join(
        f"{s['slot']}:{s['opcode'][2:].upper()}:{int(s['stub'], 16):08X}\n"
        for s in sorted(slots, key=lambda s: s["slot"])
    )
    return hashlib.sha256(lines.encode("ascii")).hexdigest()


def in_image(text: str) -> bool:
    return bool(ADDRESS_RE.match(text)) and IMAGE_BASE <= int(text, 16) < IMAGE_END


def main() -> int:
    doc = json.loads(CONFIG.read_text(encoding="ascii"))
    meta = doc["meta"]
    zone = doc["channels"]["zone"]
    lobby = doc["channels"]["lobby"]
    chat = doc["channels"]["chat"]

    check(
        "meta pins the retail executable",
        meta["binary"] == "ffxivgame.exe"
        and meta["binary_sha256"]
        == "9341f2b4567440b310a4d494f5cc5599ca334ba51c8042247317ff466492f2e9"
        and meta["size"] == 15996808
        and meta["image_base"] == "0x00400000",
    )

    zslots = zone["down"]["slots"]
    zops = opcodes(zslots)
    check("zone down has 197 dedicated slots", len(zslots) == 197)
    check("zone down opcodes are unique and ascending", zops == sorted(set(zops)))
    check(
        "zone down vtable slots run 2..198 in distinct order",
        sorted(s["slot"] for s in zslots) == list(range(2, 199)),
    )
    check(
        "zone down accepted range is 0x0001..0x01F6",
        zone["down"]["range"] == "0x0001..0x01F6"
        and zops[0] == 0x0001
        and zops[-1] == 0x01F6,
    )
    catchall = expand(doc["catchall_ranges"]["zone_down"])
    check(
        "catchall holds 305 opcodes and the count field agrees",
        len(catchall) == 305 and doc["catchall_ranges"]["count"] == len(catchall),
    )
    check(
        "dedicated slots and catchall partition 0x0001..0x01F6",
        sorted(zops + catchall) == list(range(1, 0x1F7)),
    )
    noop = [s["opcode"] for s in zslots if s["consumer_kind"] == "slot_noop"]
    check(
        "zone down slot-only opcodes are the twelve listed",
        noop
        == [
            "0x00D2",
            "0x012C",
            "0x0147",
            "0x0171",
            "0x0172",
            "0x0173",
            "0x0174",
            "0x018C",
            "0x01C2",
            "0x01F4",
            "0x01F5",
            "0x01F6",
        ],
    )
    check(
        "zone down has 185 slots with a consumer",
        sum(1 for s in zslots if s["consumer_kind"] == "real") == 185,
    )
    check(
        "zone down tables are the cited addresses",
        zone["down"]["byte_table"] == "0x00DC1274"
        and zone["down"]["dword_table"] == "0x00DC0F5C"
        and zone["down"]["vtable"] == "0x01128B4C",
    )
    check(
        "zone down stubs are image addresses",
        all(in_image(s["stub"]) for s in zslots),
    )
    check(
        "zone down stubs lie in .text and are unique",
        all(in_text(s["stub"]) for s in zslots)
        and len({int(s["stub"], 16) for s in zslots}) == len(zslots),
    )
    check(
        "zone down slot-to-stub mapping matches the pinned digest",
        meta["zone_down_slot_stub_sha256"] == stub_digest(zslots)
        and stub_digest(zslots)
        == "146a54e86545284fdc3e7ba75edb8da454099f692238380dd95966d444bee751",
    )
    check(
        "opcode 0x00E0 is a dedicated slot 40",
        any(s["opcode"] == "0x00E0" and s["slot"] == 40 for s in zslots),
    )

    shared = doc["meta"]["shared_receiver_0x4DCFFF"]
    parts = shared["path_A"] + shared["path_B"] + shared["path_C_0x12E_0x13D"]
    check(
        "shared receiver paths hold 25, 50 and 16 opcodes",
        (
            len(shared["path_A"]),
            len(shared["path_B"]),
            len(shared["path_C_0x12E_0x13D"]),
        )
        == (25, 50, 16)
        and shared["count"] == 91
        and len(set(parts)) == 91,
    )
    check(
        "shared receiver opcodes are dedicated zone slots",
        all(int(p, 16) in set(zops) for p in parts),
    )

    zsites = zone["up"]["sites"]
    check("zone up has 64 sites", len(zsites) == 64)
    check(
        "zone up has 50 opcodes",
        len({s["opcode"] for s in zsites}) == 50,
    )
    check(
        "zone up includes the 0x0004 and 0x01D7..0x01DA senders",
        {4, 0x1D7, 0x1D8, 0x1D9, 0x1DA} <= {s["opcode"] for s in zsites},
    )
    check(
        "zone up sink call sites are the six listed",
        zone["up"]["sink_direct_call_sites"]
        == ["0x4E01B2", "0x4E026E", "0x4E02EC", "0x4E048B", "0x4E230A", "0x4E235E"],
    )
    check("zone up lists 5 unreferenced helpers", len(zone["up"]["unreferenced"]) == 5)

    lslots = lobby["down"]["slots"]
    check(
        "lobby down has the twelve opcodes",
        opcodes(lslots)
        == [0x1, 0x2, 0xC, 0xD, 0xE, 0xF, 0x10, 0x15, 0x16, 0x17, 0x1F4, 0x1F5],
    )
    check(
        "lobby down slots run 2..13",
        [s["slot"] for s in lslots] == list(range(2, 14)),
    )
    lnoop = [s for s in lslots if s["consumer_kind"] == "slot_noop"]
    check(
        "lobby down slot-only opcodes are 0x0001 0x01F4",
        [s["opcode"] for s in lnoop] == ["0x0001", "0x01F4"],
    )
    check(
        "lobby down slot-only rows record the map-miss side effect",
        all("0x00DA6CD0" in s.get("side_effect", "") for s in lnoop),
    )
    check(
        "lobby down 0x0002 consumer is the map-miss body 0x00DAD7B0",
        any(
            s["opcode"] == "0x0002" and "0x00DAD7B0" in (s["consumer"] or "")
            for s in lslots
        )
        and any(
            "0x00DAD7B0" in item["function"] and item["opcodes"] == ["0x0002"]
            for item in lobby["down"]["real_consumers"]
        ),
    )
    lup = lobby["up"]["sites"]
    check(
        "lobby up has 8 opcodes at 10 sites",
        len(lup) == 10
        and sorted({s["opcode"] for s in lup}) == [3, 4, 5, 6, 11, 15, 501, 502],
    )
    check(
        "lobby opcode 0x01F6 has no down slot",
        0x1F6 not in opcodes(lslots) and 502 in {s["opcode"] for s in lup},
    )

    cslots = chat["down"]["slots"]
    check(
        "chat down has the eight opcodes",
        opcodes(cslots) == [0x1, 0x2, 0x64, 0xC8, 0xC9, 0xCA, 0xCB, 0x190],
    )
    check(
        "chat down slots run 2..9",
        [s["slot"] for s in cslots] == list(range(2, 10)),
    )
    check(
        "chat down slot-only opcodes are 0x0001 0x0064 0x0190",
        [s["opcode"] for s in cslots if s["consumer_kind"] == "slot_noop"]
        == ["0x0001", "0x0064", "0x0190"],
    )
    cup = chat["up"]["sites"]
    check(
        "chat up has 4 opcodes at 5 sites",
        len(cup) == 5 and sorted({s["opcode"] for s in cup}) == [2, 200, 201, 300],
    )

    for channel, block in (("zone", zone), ("lobby", lobby), ("chat", chat)):
        sites = block["up"]["sites"]
        check(
            f"{channel} up call sites are image addresses",
            all(in_image(s["call_site"]) for s in sites),
        )
    check(
        "lobby and chat table addresses",
        lobby["down"]["byte_table"] == "0x00DA42CC"
        and lobby["down"]["dword_table"] == "0x00DA42A0"
        and chat["down"]["byte_table"] == "0x00E40734"
        and chat["down"]["dword_table"] == "0x00E40720",
    )

    lead = next(row for row in doc["leads"] if row["id"] == "0x01FD")
    check(
        "0x01FD has no zone slot and lies above every catchall opcode",
        0x1FD not in zops and 0x1FD > max(catchall),
    )
    check(
        "0x01FD is not a consumer opcode in any channel",
        all(
            0x1FD
            not in [
                int(op, 16)
                for item in block["down"]["real_consumers"]
                for op in item["opcodes"]
            ]
            for block in (zone, lobby, chat)
        ),
    )
    check(
        "0x01FD lead records the twelve triaged constant hits",
        "12 constant hits (8 code, 4 .rdata)" in lead["claim"]
        and len(lead["rows"]) == 10,
    )

    if FAILED:
        print(f"FAIL: {len(FAILED)} of {len(FAILED) + len(PASSED)}")
        for name in FAILED:
            print(f"- {name}")
        return 1
    print(f"PASS: {len(PASSED)} net opcode bounds tests")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
