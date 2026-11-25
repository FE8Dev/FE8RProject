#!/usr/bin/python3
"""
new_character.py - turn a character *request spec* into fully-wired FE8R content.

From one spec file it creates (as chunked JSON, in the editor's exact format):
  * any NEW classes in the character's class line,
  * any NEW prf skills,
  * every weapon-stage item across every weapon line,
  * the character's personal ``multi_item`` arsenal,
  * the unit itself (wexp / learned skills / starting items wired up), and
  * the character's ``elif`` block inside events/Global_WeaponEvolution.json.

Scope: entities only. It does NOT place the unit into any chapter or write a
recruitment cutscene.

Usage:
    python new_character.py my_request.json            # write for real
    python new_character.py my_request.json --dry-run  # show the plan only
    python new_character.py my_request.json --force     # overwrite existing nids
    python new_character.py my_request.json --no-evolution   # skip the event edit

Spec format: JSON by default. YAML is also accepted if PyYAML is installed.
See templates/character_request.example.json for the full schema.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

import ltproj
from ltproj import LTProj, comp, build_evolution_block, splice_unit_block_into_source


# --------------------------------------------------------------------------- #
# Spec loading
# --------------------------------------------------------------------------- #
def load_spec(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() in (".yaml", ".yml"):
        try:
            import yaml  # type: ignore
        except ImportError:
            sys.exit("This spec is YAML but PyYAML is not installed. "
                     "Run `python -m pip install pyyaml`, or use a .json spec.")
        return yaml.safe_load(text)
    return json.loads(text)


# --------------------------------------------------------------------------- #
# Small spec helpers
# --------------------------------------------------------------------------- #
def wexp_from_spec(proj: LTProj, spec_wexp: Optional[Dict[str, dict]]) -> Dict[str, list]:
    """Convert a spec ``wexp`` mapping into a full wexp_gain dict."""
    usable = {}
    for wt, cfg in (spec_wexp or {}).items():
        cfg = cfg or {}
        usable[wt] = (cfg.get("usable", False), cfg.get("wexp", 0), cfg.get("cap"))
    return proj.build_wexp_gain(usable)


def weapon_item_from_stage(proj: LTProj, unit_nid: str, line: dict, stage: dict) -> dict:
    """Build a full weapon item dict from a weapon-line stage."""
    extra: List[list] = [list(c) for c in stage.get("components", [])]
    skills = stage.get("skills", [])
    if skills:
        extra.append(comp("multi_status_on_equip", list(skills)))
        extra.append(comp("multi_desc_skill", list(skills)))
    return proj.build_weapon(
        stage["nid"],
        line["weapon_type"],
        stage.get("rank", "E"),
        name=stage.get("name", stage["nid"].replace("_", " ")),
        desc=stage.get("desc", ""),
        icon_nid=stage.get("icon_nid", line.get("icon_nid")),
        icon_index=stage.get("icon_index", [0, 0]),
        damage=stage.get("damage", 5),
        hit=stage.get("hit", 90),
        crit=stage.get("crit", 0),
        weight=stage.get("weight", 5),
        min_range=stage.get("min_range", 1),
        max_range=stage.get("max_range", 1),
        wexp=stage.get("wexp", 1),
        magic=stage.get("magic", False),
        prf_unit=unit_nid if stage.get("prf", True) else None,
        extra_components=extra,
    )


# --------------------------------------------------------------------------- #
# Generation
# --------------------------------------------------------------------------- #
def generate(proj: LTProj, spec: dict, *, dry_run: bool, force: bool, do_evolution: bool) -> int:
    char = spec["character"]
    unit_nid = char["nid"]
    warnings: List[str] = []
    planned: List[tuple] = []   # (type, nid, entry, category)

    # ---- preflight collision check ---------------------------------------- #
    if proj.exists("units", unit_nid) and not force:
        sys.exit(f"Unit '{unit_nid}' already exists. Use --force to overwrite.")

    # ---- classes (create only those that don't already exist) ------------- #
    for cls in spec.get("classes", []):
        cnid = cls["nid"]
        if proj.exists("classes", cnid) and not force:
            print(f"  - class '{cnid}' already exists; skipping.")
            continue
        entry = proj.build_class(
            cnid,
            name=cls.get("name", cnid),
            desc=cls.get("desc", ""),
            tier=cls.get("tier", 1),
            movement_group=cls.get("movement_group", "Infantry"),
            promotes_from=cls.get("promotes_from"),
            turns_into=cls.get("turns_into", []),
            tags=cls.get("tags", []),
            max_level=cls.get("max_level", 20),
            bases=cls.get("bases"),
            growths=cls.get("growths"),
            growth_bonus=cls.get("growth_bonus"),
            promotion=cls.get("promotion"),
            max_stats=cls.get("max_stats"),
            learned_skills=cls.get("learned_skills", []),
            wexp_gain=wexp_from_spec(proj, cls.get("wexp")),
            icon_nid=cls.get("icon_nid"),
            icon_index=cls.get("icon_index", [0, 0]),
            map_sprite_nid=cls.get("map_sprite_nid"),
            combat_anim_nid=cls.get("combat_anim_nid"),
        )
        planned.append(("classes", cnid, entry, cls.get("category")))

    # ---- skills ----------------------------------------------------------- #
    for sk in spec.get("skills", []):
        snid = sk["nid"]
        if proj.exists("skills", snid) and not force:
            print(f"  - skill '{snid}' already exists; skipping.")
            continue
        entry = proj.build_skill(
            snid,
            name=sk.get("name", snid),
            desc=sk.get("desc", ""),
            icon_nid=sk.get("icon_nid"),
            icon_index=sk.get("icon_index", [0, 0]),
            components=sk.get("components", []),
        )
        planned.append(("skills", snid, entry, sk.get("category")))

    # ---- weapon items (every stage of every line) ------------------------- #
    weapon_lines = spec.get("weapon_lines", [])
    weap_category = f"Personal Weapons/{unit_nid}"
    arsenal_start: List[str] = []   # base weapons that start in the arsenal
    evo_lines: List[dict] = []      # payload for build_evolution_block

    for line in weapon_lines:
        stages = line["stages"]
        for stage in stages:
            wnid = stage["nid"]
            if proj.exists("items", wnid) and not force:
                print(f"  - weapon '{wnid}' already exists; skipping create.")
            else:
                planned.append(("items", wnid, weapon_item_from_stage(proj, unit_nid, line, stage),
                                stage.get("category", weap_category)))
        if line.get("starts_in_arsenal", True) and stages:
            arsenal_start.append(stages[0]["nid"])
        evo_lines.append({
            "weapon_type": line["weapon_type"],
            "label": line.get("label", f"{line['weapon_type']} Line"),
            "starts_in_arsenal": line.get("starts_in_arsenal", True),
            "alert": line.get("alert"),
            "stages": [{"item": s["nid"], "threshold": s.get("threshold", 0)} for s in stages],
        })
    # drop the None alert key so build_evolution_block uses its default
    for e in evo_lines:
        if e["alert"] is None:
            del e["alert"]

    # ---- arsenal ---------------------------------------------------------- #
    ars = spec.get("arsenal", {}) or {}
    arsenal_nid = ars.get("nid", f"{unit_nid}_Arsenal")
    arsenal_entry = proj.build_arsenal(
        unit_nid, arsenal_start, nid=arsenal_nid,
        name=ars.get("name"), desc=ars.get("desc", ""),
        icon_nid=ars.get("icon_nid"), icon_index=ars.get("icon_index", [0, 0]),
    )
    if proj.exists("items", arsenal_nid) and not force:
        print(f"  - arsenal '{arsenal_nid}' already exists; skipping create.")
    else:
        planned.append(("items", arsenal_nid, arsenal_entry, weap_category))

    # ---- unit ------------------------------------------------------------- #
    starting_items = [[arsenal_nid, False]] + [list(i) for i in char.get("extra_starting_items", [])]
    unit_entry = proj.build_unit(
        unit_nid,
        char["base_class"],
        name=char.get("name", unit_nid),
        desc=char.get("desc", ""),
        variant=char.get("variant"),
        level=char.get("level", 1),
        tags=char.get("tags", []),
        bases=char.get("bases"),
        growths=char.get("growths"),
        stat_cap_modifiers=char.get("stat_cap_modifiers"),
        starting_items=starting_items,
        learned_skills=char.get("learned_skills", []),
        wexp_gain=wexp_from_spec(proj, char.get("wexp")),
        portrait_nid=char.get("portrait_nid"),
        affinity=char.get("affinity"),
    )
    planned.append(("units", unit_nid, unit_entry, char.get("category")))

    # ---- soft-reference warnings ------------------------------------------ #
    new_class_nids = {n for (t, n, _, _) in planned if t == "classes"}
    if not (proj.exists("classes", char["base_class"]) or char["base_class"] in new_class_nids):
        warnings.append(f"base_class '{char['base_class']}' does not exist and is not being created.")
    if char.get("portrait_nid") and not proj.resource_exists("portraits", char["portrait_nid"]):
        warnings.append(f"portrait_nid '{char['portrait_nid']}' not found in resources/portraits.")
    if char.get("affinity") and not proj.exists_singlefile("affinities", char["affinity"]):
        warnings.append(f"affinity '{char['affinity']}' not found in game_data/affinities.json.")

    # ---- report ----------------------------------------------------------- #
    print(f"\nPlan for '{unit_nid}':")
    for t, n, _, cat in planned:
        catstr = f"  [{cat}]" if cat else ""
        print(f"  + {t:8} {n}{catstr}")
    print(f"  ~ events   Global_WeaponEvolution (append elif block for {unit_nid})"
          if do_evolution else "  (evolution event edit skipped)")
    for w in warnings:
        print(f"  ! WARNING: {w}")

    if dry_run:
        print("\n[dry-run] nothing written.")
        return 0

    # ---- write ------------------------------------------------------------ #
    for t, n, entry, cat in planned:
        proj.write_entry(t, entry, category=cat, overwrite=force)
    print(f"  wrote {len(planned)} entries.")

    if do_evolution and evo_lines:
        event = proj.load_event("Global_WeaponEvolution")
        block = build_evolution_block(unit_nid, arsenal_nid, evo_lines)
        event["_source"] = splice_unit_block_into_source(event["_source"], block, unit_nid)
        path = proj.save_event(event, backup=True)
        print(f"  updated {path.name} (+{len(block)} lines; backup written).")

    print(f"\nDone. Reload the project in the editor/engine to see '{unit_nid}'.")
    if warnings:
        print("Review the warnings above (usually missing art/class references).")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Generate a wired FE8R character from a request spec.")
    ap.add_argument("spec", type=Path, help="path to the request spec (.json or .yaml)")
    ap.add_argument("--ltproj", type=str, default=None, help="override the .ltproj folder")
    ap.add_argument("--dry-run", action="store_true", help="show the plan without writing")
    ap.add_argument("--force", action="store_true", help="overwrite existing nids")
    ap.add_argument("--no-evolution", action="store_true", help="do not edit the evolution event")
    args = ap.parse_args()

    proj = LTProj(args.ltproj)
    spec = load_spec(args.spec)
    return generate(proj, spec, dry_run=args.dry_run, force=args.force,
                    do_evolution=not args.no_evolution)


if __name__ == "__main__":
    raise SystemExit(main())
