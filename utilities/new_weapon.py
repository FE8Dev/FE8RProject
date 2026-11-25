#!/usr/bin/python3
"""
new_weapon.py - scaffold a single weapon item with correct components.

For quick one-off weapons where you want damage/hit/crit/etc. as first-class
flags (unlike clone_entry, where those live inside 'components'). Built on
ltproj.build_weapon, which follows the engine's Weapon Template.

Usage:
    python new_weapon.py Frost_Edge Sword C --damage 9 --hit 95 --crit 5 --weight 7
    python new_weapon.py Frost_Bolt Anima D --magic --max-range 2 --damage 6 --prf Frostine
    python new_weapon.py Aegis_Blade Sword A --skill Protector_Force --skill Flash_Step_A

New/one-off classes and skills: use clone_entry.py (clone the closest existing
one and tweak) or new_character.py for a full character request.
"""

from __future__ import annotations

import argparse
import sys

from ltproj import LTProj, comp, WEAPON_TYPES


def main() -> int:
    ap = argparse.ArgumentParser(description="Scaffold one FE8R weapon item.")
    ap.add_argument("nid")
    ap.add_argument("weapon_type", choices=list(WEAPON_TYPES))
    ap.add_argument("rank", help="weapon rank nid, e.g. E D C B A S SS")
    ap.add_argument("--name", default=None)
    ap.add_argument("--desc", default="")
    ap.add_argument("--icon-nid", default=None)
    ap.add_argument("--icon-index", nargs=2, type=int, default=[0, 0], metavar=("X", "Y"))
    ap.add_argument("--damage", type=int, default=5)
    ap.add_argument("--hit", type=int, default=90)
    ap.add_argument("--crit", type=int, default=0)
    ap.add_argument("--weight", type=int, default=5)
    ap.add_argument("--min-range", type=int, default=1)
    ap.add_argument("--max-range", type=int, default=1)
    ap.add_argument("--wexp", type=int, default=1)
    ap.add_argument("--magic", action="store_true", help="magic (uses MAG) weapon")
    ap.add_argument("--prf", default=None, help="restrict to this unit nid (prf_unit)")
    ap.add_argument("--skill", dest="skills", action="append", default=[],
                    help="skill granted while equipped (repeatable) -> multi_status_on_equip")
    ap.add_argument("--category", default=None)
    ap.add_argument("--ltproj", default=None)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    proj = LTProj(args.ltproj)
    if proj.exists("items", args.nid) and not args.force:
        sys.exit(f"item '{args.nid}' already exists. Use --force to overwrite.")

    extra = []
    if args.skills:
        extra.append(comp("multi_status_on_equip", list(args.skills)))
        extra.append(comp("multi_desc_skill", list(args.skills)))

    entry = proj.build_weapon(
        args.nid, args.weapon_type, args.rank,
        name=args.name, desc=args.desc, icon_nid=args.icon_nid, icon_index=args.icon_index,
        damage=args.damage, hit=args.hit, crit=args.crit, weight=args.weight,
        min_range=args.min_range, max_range=args.max_range, wexp=args.wexp,
        magic=args.magic, prf_unit=args.prf, extra_components=extra,
    )

    print(f"Weapon '{args.nid}' ({args.weapon_type} {args.rank})"
          + (f"  [{args.category}]" if args.category else ""))
    if args.dry_run:
        import json
        print(json.dumps(entry, indent=4))
        return 0
    path = proj.write_entry("items", entry, category=args.category, overwrite=args.force)
    print(f"  wrote items/{path.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
