#!/usr/bin/env python3
"""Derive the category parent table read by the achievement state initializer."""

from __future__ import annotations

import argparse
import json
import struct
from pathlib import Path

try:
    from . import build_achievement_title_map as native
except ImportError:
    import build_achievement_title_map as native

FORMAT = "xivl-achievement-initializer-rule-v1"
PARENT_FUNCTION = "category_parent"
PARENT_BOUNDS = (0x0057ED40, 0x0057EDA4, 0x0057EDA4 + 0x7BE * 4)
# Dispatch accepts ids 0x65 up to and excluding 0x65 + 0x7BE.
FIRST_ID = 0x65
ID_COUNT = 0x7BE
MASTERS = (100, 200, 400, 500, 600, 700, 900, 1000, 1200, 1300, 1400, 1500)
SUMMARY = {
    "master_ids": 12,
    "parented_ids": 729,
    "ordinals_without_achievement": 283,
}


def derive(image: native.Image) -> dict:
    native.FUNCTIONS[PARENT_FUNCTION] = PARENT_BOUNDS
    mapping = native.NativeMappings(image)
    parents = {}
    for achievement in list(range(0, FIRST_ID + ID_COUNT + 16)) + [0xFFFFFFFF]:
        result, _ = mapping.evaluate(PARENT_FUNCTION, achievement)
        signed = result - (1 << 32) if result >= 1 << 31 else result
        in_range = FIRST_ID <= achievement < FIRST_ID + ID_COUNT
        if signed != -1:
            if not in_range:
                raise ValueError(f"{achievement}: parent outside the dispatch range")
            parents[achievement] = signed
    unmapped = sum(
        mapping.evaluate("ordinal_to_achievement", ordinal)[0] == 0
        for ordinal in range(1024)
    )
    return {
        "format": FORMAT,
        "producer": "tools/build_achievement_initializer_rule.py",
        "inputs": {
            "ffxivgame.exe": {
                "bytes": native.EXE_BYTES,
                "sha256": native.EXE_SHA256,
                "image_base": "0x00400000",
            }
        },
        "method": {
            "decoder": "Capstone 5.0.7, x86-32",
            "category_parent": {
                "entry_va": native.va_text(PARENT_BOUNDS[0]),
                "code_end_exclusive_va": native.va_text(PARENT_BOUNDS[1]),
                "lookup_end_exclusive_va": native.va_text(PARENT_BOUNDS[2]),
                "default_return": "-1 at 0x0057ED9D for ids outside the table and for ids the table maps to no parent",
            },
            "master_ids": "Compared by the initializer 0x006EDB70 at 0x006EDBE3-0x006EDC37 and 0x006EDCFB-0x006EDD71.",
        },
        "master_ids": list(MASTERS),
        "parents": {str(key): parents[key] for key in sorted(parents)},
        "summary": {
            "master_ids": len(MASTERS),
            "parented_ids": len(parents),
            "ordinals_without_achievement": unmapped,
        },
    }


def validate_artifact(document: dict) -> list[str]:
    errors = []
    if not isinstance(document, dict) or document.get("format") != FORMAT:
        return ["artifact format differs"]
    if document.get("inputs", {}).get("ffxivgame.exe") != {
        "bytes": native.EXE_BYTES,
        "sha256": native.EXE_SHA256,
        "image_base": "0x00400000",
    }:
        errors.append("executable identity differs")
    if document.get("master_ids") != list(MASTERS):
        errors.append("master id set differs")
    parents = document.get("parents")
    if not isinstance(parents, dict):
        return errors + ["parents must be an object"]
    for key, parent in parents.items():
        if not key.isdigit() or not FIRST_ID <= int(key) < FIRST_ID + ID_COUNT:
            errors.append(f"{key}: id outside the dispatch range")
        if parent not in MASTERS:
            errors.append(f"{key}: parent is not a master id")
        if int(key) in MASTERS:
            errors.append(f"{key}: a master id has no parent")
    if document.get("summary") != {**SUMMARY, "parented_ids": len(parents)}:
        errors.append("summary differs")
    if len(parents) != SUMMARY["parented_ids"]:
        errors.append("parented id count differs")
    return errors


def serialize(document: dict) -> str:
    return json.dumps(document, indent=2, ensure_ascii=True) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exe", type=Path, required=True)
    destination = parser.add_mutually_exclusive_group(required=True)
    destination.add_argument("--output", type=Path)
    destination.add_argument("--check", type=Path)
    args = parser.parse_args()
    try:
        image = native.Image(
            native.pinned_bytes(args.exe, native.EXE_SHA256, native.EXE_BYTES)
        )
        document = derive(image)
        errors = validate_artifact(document)
        if errors:
            raise ValueError("; ".join(errors))
        rendered = serialize(document)
        if args.check:
            if args.check.read_bytes() != rendered.encode("ascii"):
                raise ValueError("initializer rule differs from exact-build derivation")
            print("Achievement initializer rule: PASS")
        else:
            if args.output.resolve() == args.exe.resolve():
                raise ValueError("output must not replace an input")
            args.output.write_bytes(rendered.encode("ascii"))
    except (OSError, ValueError, KeyError, struct.error, ImportError) as error:
        parser.exit(1, f"ERROR: {error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
