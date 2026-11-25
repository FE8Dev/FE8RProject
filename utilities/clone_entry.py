#!/usr/bin/python3
"""
clone_entry.py - duplicate an existing unit / class / item / skill under a new
nid, with optional field overrides. The fastest way to make "one like X".

Writes the clone as a chunk file in the editor's exact format (via ltproj).

Usage:
    python clone_entry.py items Iron_Sword My_New_Sword
    python clone_entry.py items Iron_Sword My_New_Sword --set damage=12 --set name="My Blade"
    python clone_entry.py units Amelia Amelia_Clone --set level=5 --category "New"
    python clone_entry.py classes Archer Frost_Archer --set desc="A chilly archer."

Notes:
  * The clone's nid is set to <new_nid>; its name defaults to <new_nid> unless
    you --set name=... .
  * --set key=value: value is parsed as JSON when possible (so 12 -> int,
    true -> bool, [\"A\"] -> list), otherwise treated as a string.
  * For items/skills, to change a component value use the raw 'components' key,
    e.g. --set 'components=[["weapon",null],["damage",12]]' (or edit the file
    afterward). Component-level overrides are intentionally left explicit.
"""

from __future__ import annotations

import argparse
import copy
import json
import sys
from typing import Any

from ltproj import LTProj, read_json

TYPES = ("units", "classes", "items", "skills")


def parse_set(pairs) -> dict:
    out = {}
    for p in pairs or []:
        if "=" not in p:
            sys.exit(f"--set expects key=value, got: {p!r}")
        k, v = p.split("=", 1)
        try:
            out[k.strip()] = json.loads(v)
        except json.JSONDecodeError:
            out[k.strip()] = v
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="Clone an FE8R data entry under a new nid.")
    ap.add_argument("type", choices=TYPES)
    ap.add_argument("source_nid")
    ap.add_argument("new_nid")
    ap.add_argument("--set", dest="overrides", action="append", metavar="KEY=VALUE",
                    help="override a top-level field (repeatable)")
    ap.add_argument("--category", default=None, help="editor category for the clone")
    ap.add_argument("--ltproj", default=None)
    ap.add_argument("--force", action="store_true", help="overwrite if the new nid exists")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    proj = LTProj(args.ltproj)
    src_path = proj.chunk_path(args.type, args.source_nid)
    if not src_path.exists():
        sys.exit(f"Source {args.type} '{args.source_nid}' not found ({src_path.name}).")
    if proj.exists(args.type, args.new_nid) and not args.force:
        sys.exit(f"{args.type} '{args.new_nid}' already exists. Use --force to overwrite.")

    entry: dict = copy.deepcopy(read_json(src_path)[0])
    overrides = parse_set(args.overrides)

    entry["nid"] = args.new_nid
    if "name" not in overrides and "name" in entry:
        entry["name"] = args.new_nid
    for k, v in overrides.items():
        if k not in entry:
            print(f"  ! note: '{k}' is not an existing field on this {args.type[:-1]}; setting anyway.")
        entry[k] = v

    print(f"Cloning {args.type} '{args.source_nid}' -> '{args.new_nid}'"
          + (f"  [{args.category}]" if args.category else ""))
    if overrides:
        print("  overrides:", ", ".join(f"{k}={v!r}" for k, v in overrides.items()))
    if args.dry_run:
        print("\n[dry-run] would write:")
        print(json.dumps(entry, indent=4)[:1200])
        return 0

    path = proj.write_entry(args.type, entry, category=args.category, overwrite=args.force)
    print(f"  wrote {args.type}/{path.name}")
    print(f"\nDone. Run:  python validate_refs.py   (or reload the project) to check it.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
