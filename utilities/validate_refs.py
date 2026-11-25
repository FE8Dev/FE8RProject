#!/usr/bin/python3
"""
validate_refs.py - report dangling cross-references in the FE8R project before
you load it in the editor/engine.

Checks the wiring that hand-authoring (and generation) can get wrong:
  * unit -> klass / starting_items / learned_skills / wexp types / portrait / affinity
  * class -> promotes_from / turns_into / movement_group / wexp types
  * item & skill -> reference components (multi_item, prf_unit, weapon_type,
    weapon_rank, *status* -> skills, alternate_damage_formula -> equations, ...)
  * arsenal multi_item contents
  * Global_WeaponEvolution.json -> every item / arsenal nid it swaps

Usage:
    python validate_refs.py                 # scan the whole project
    python validate_refs.py --unit Frostine # just this unit + its weapons/arsenal
    python validate_refs.py --quiet         # only print problems (exit 1 if any)
"""

from __future__ import annotations

import argparse
import re
import sys
from typing import Dict, List, Optional, Set, Tuple

from ltproj import LTProj, WEAPON_TYPES

# component nid -> (target set name, is_list)
REFERENCE_COMPONENTS: Dict[str, Tuple[str, bool]] = {
    "multi_item": ("items", True),
    "sequence_item": ("items", True),
    "prf_unit": ("units", True),
    "prf_class": ("classes", True),
    "weapon_type": ("weapon_types", False),
    "weapon_rank": ("weapon_ranks", False),
    "magic_weapon_rank": ("weapon_ranks", False),
    "status_on_equip": ("skills", False),
    "multi_status_on_equip": ("skills", True),
    "status_on_hit": ("skills", False),
    "statuses_on_hit": ("skills", True),
    "multi_desc_skill": ("skills", True),
    "give_status_after_combat": ("skills", False),
    "give_statuses_after_combat": ("skills", True),
    "alternate_damage_formula": ("equations", False),
}

Problem = Tuple[str, str]  # (owner, message)


class RefSets:
    def __init__(self, proj: LTProj):
        self.proj = proj
        self.items = proj.all_nids("items")
        self.skills = proj.all_nids("skills")
        self.units = proj.all_nids("units")
        self.classes = proj.all_nids("classes")
        self.weapon_types: Set[str] = set(WEAPON_TYPES) | proj.single_file_nids("weapons")
        self.equations = proj.single_file_nids("equations")
        self.affinities = proj.single_file_nids("affinities")
        self.weapon_ranks = self._load_weapon_ranks(proj)

    @staticmethod
    def _load_weapon_ranks(proj: LTProj) -> Set[str]:
        ranks: Set[str] = set()
        p = proj.game_data / "weapon_ranks.json"
        if p.exists():
            try:
                from ltproj import read_json
                for e in read_json(p):
                    if isinstance(e, dict):
                        ranks.add(e.get("rank") or e.get("nid"))
                    elif isinstance(e, str):
                        ranks.add(e)
            except Exception:
                pass
        return {r for r in ranks if r}

    def get(self, name: str) -> Optional[Set[str]]:
        return getattr(self, name, None)


def _check(refs: RefSets, target: str, nid, owner: str, label: str, problems: List[Problem]):
    pool = refs.get(target)
    if pool is None or not nid:
        return
    if nid not in pool:
        problems.append((owner, f"{label} '{nid}' -> missing in {target}"))


# --------------------------------------------------------------------------- #
def validate_unit(refs: RefSets, u: dict, problems: List[Problem]):
    owner = f"UNIT {u['nid']}"
    _check(refs, "classes", u.get("klass"), owner, "klass", problems)
    for it in u.get("starting_items", []):
        _check(refs, "items", it[0] if isinstance(it, list) else it, owner, "starting_item", problems)
    for ls in u.get("learned_skills", []):
        _check(refs, "skills", ls[1] if isinstance(ls, list) and len(ls) > 1 else None,
               owner, "learned_skill", problems)
    for wt in u.get("wexp_gain", {}):
        if wt not in refs.weapon_types:
            problems.append((owner, f"wexp type '{wt}' -> not a weapon type"))
    if u.get("affinity"):
        _check(refs, "affinities", u["affinity"], owner, "affinity", problems)
    if u.get("portrait_nid"):
        pn = refs.proj.resource_nids("portraits")
        if pn is not None and u["portrait_nid"] not in pn:
            problems.append((owner, f"portrait_nid '{u['portrait_nid']}' -> missing in resources/portraits"))


def validate_class(refs: RefSets, c: dict, problems: List[Problem]):
    owner = f"CLASS {c['nid']}"
    if c.get("promotes_from"):
        _check(refs, "classes", c["promotes_from"], owner, "promotes_from", problems)
    for t in c.get("turns_into", []) or []:
        _check(refs, "classes", t, owner, "turns_into", problems)
    for s in c.get("learned_skills", []) or []:
        _check(refs, "skills", s[1] if isinstance(s, list) and len(s) > 1 else None,
               owner, "learned_skill", problems)
    for wt in c.get("wexp_gain", {}) or {}:
        if wt not in refs.weapon_types:
            problems.append((owner, f"wexp type '{wt}' -> not a weapon type"))


def validate_components(refs: RefSets, entry: dict, kind: str, problems: List[Problem]):
    owner = f"{kind} {entry['nid']}"
    for c in entry.get("components", []):
        if not isinstance(c, list) or not c:
            continue
        cnid = c[0]
        val = c[1] if len(c) > 1 else None
        if cnid not in REFERENCE_COMPONENTS or val is None:
            continue
        target, is_list = REFERENCE_COMPONENTS[cnid]
        vals = val if is_list and isinstance(val, list) else [val]
        for v in vals:
            if isinstance(v, str):
                _check(refs, target, v, owner, cnid, problems)


# --------------------------------------------------------------------------- #
EVO_ITEM_RE = re.compile(r"(?:add_item_to_multiitem|remove_item_from_multiitem);([^;]+);([^;]+);([^;]+)")
EVO_SUBITEM_RE = re.compile(r"get_subitem\('([^']+)',\s*'([^']+)',\s*'([^']+)'\)")


def validate_evolution(refs: RefSets, problems: List[Problem], only_unit: Optional[str] = None):
    try:
        event = refs.proj.load_event("Global_WeaponEvolution")
    except Exception:
        return
    owner = "EVENT Global_WeaponEvolution"
    cur_unit: Optional[str] = None
    header_re = re.compile(r"^(?:el)?if;unit\.nid == '([^']+)'")
    for line in event.get("_source", []):
        hm = header_re.match(line)
        if hm:
            cur_unit = hm.group(1)
        if only_unit is not None and cur_unit != only_unit:
            continue
        s = line.strip()
        m = EVO_ITEM_RE.search(s)
        if m:
            _unit, arsenal, item = m.group(1), m.group(2), m.group(3)
            _check(refs, "items", arsenal, owner, "arsenal", problems)
            _check(refs, "items", item, owner, "swap item", problems)
        for m in EVO_SUBITEM_RE.finditer(s):
            _check(refs, "items", m.group(2), owner, "get_subitem arsenal", problems)
            _check(refs, "items", m.group(3), owner, "get_subitem item", problems)


# --------------------------------------------------------------------------- #
def load_entry(proj: LTProj, type_name: str, nid: str) -> Optional[dict]:
    p = proj.chunk_path(type_name, nid)
    if not p.exists():
        return None
    from ltproj import read_json
    data = read_json(p)
    return data[0] if data else None


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate FE8R cross-references.")
    ap.add_argument("--ltproj", default=None, help="override the .ltproj folder")
    ap.add_argument("--unit", default=None, help="validate only this unit + its arsenal/weapons")
    ap.add_argument("--quiet", action="store_true", help="print only problems")
    args = ap.parse_args()

    proj = LTProj(args.ltproj)
    refs = RefSets(proj)
    problems: List[Problem] = []

    from ltproj import read_json

    if args.unit:
        u = load_entry(proj, "units", args.unit)
        if not u:
            sys.exit(f"Unit '{args.unit}' not found.")
        validate_unit(refs, u, problems)
        # its arsenal + weapons: any item whose prf_unit is this unit
        for f in proj.type_dir("items").glob("*.json"):
            try:
                it = read_json(f)[0]
            except Exception:
                continue
            prf = next((c[1] for c in it.get("components", []) if c and c[0] == "prf_unit"), None)
            if prf and args.unit in prf:
                validate_components(refs, it, "ITEM", problems)
        validate_evolution(refs, problems, only_unit=args.unit)
        scanned = f"unit '{args.unit}' + its weapons"
    else:
        for f in proj.type_dir("units").glob("*.json"):
            for u in read_json(f):
                validate_unit(refs, u, problems)
        for f in proj.type_dir("classes").glob("*.json"):
            for c in read_json(f):
                validate_class(refs, c, problems)
        for f in proj.type_dir("items").glob("*.json"):
            for it in read_json(f):
                validate_components(refs, it, "ITEM", problems)
        for f in proj.type_dir("skills").glob("*.json"):
            for sk in read_json(f):
                validate_components(refs, sk, "SKILL", problems)
        validate_evolution(refs, problems)
        scanned = "whole project"

    if not args.quiet:
        print(f"Validated {scanned}.")
    if problems:
        print(f"\n{len(problems)} dangling reference(s):")
        for owner, msg in problems:
            print(f"  [{owner}] {msg}")
        return 1
    print("No dangling references found.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
