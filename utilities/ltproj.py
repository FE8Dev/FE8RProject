#!/usr/bin/python3
"""
ltproj.py - shared core for FE8R content tools.

Reads and writes the *chunked* Lex Talionis project data in the exact byte
format the LT-maker editor produces, so generated entries load correctly and
produce clean git diffs.

Facts encoded here (verified against the engine source):

* The chunked directory (game_data/<type>/) is authoritative. When the folder
  exists the engine reads only the per-entry files and ignores the monolithic
  <type>.json. So we write chunk files and leave the big .json alone.
* Each chunk file is a 1-element JSON array: ``[ { ...entry... } ]``.
* The editor writes with ``json.dump(indent=4)`` in text mode, which on Windows
  yields CRLF line endings, ASCII-escaped (ensure_ascii), and NO trailing
  newline. Keys follow each Prefab's attribute declaration order.
* Chunk filename = ``re.sub(r'[\\/*?:"<>|]', '', nid).replace(' ', '_') + '.json'``.
* Two editor-only sidecars per type (engine ignores them, but we keep them tidy):
  ``<type>/.orderkeys`` (append the sanitized stem) and
  ``<type>.category.json`` (map nid -> "Category/Sub").

This module intentionally does NOT import the engine - it works on raw JSON
dicts only, matching the existing utilities (add_multi_desc.py etc.) and
avoiding the heavy editor dependencies.
"""

from __future__ import annotations

import json
import os
import re
import shutil
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

# --------------------------------------------------------------------------- #
# Canonical lists (from stats.json / weapons.json - the ground truth order).
# --------------------------------------------------------------------------- #
STATS: Tuple[str, ...] = ("HP", "STR", "MAG", "SKL", "SPD", "LCK", "DEF", "RES", "CON", "MOV")
WEAPON_TYPES: Tuple[str, ...] = (
    "Sword", "Lance", "Axe", "Bow", "Staff", "Light", "Anima", "Dark", "Default", "Monster",
)

# The six data types stored as chunked directories (see database.save_as_chunks).
CHUNKED_TYPES: Tuple[str, ...] = ("units", "classes", "items", "skills", "levels", "events")

CONFIG_FILE = Path(__file__).with_name("ltproj_config.json")
_DEFAULT_CONFIG = {"LTPROJ_FOLDER": "../FE8R.ltproj"}


# --------------------------------------------------------------------------- #
# Low-level helpers
# --------------------------------------------------------------------------- #
def sanitize_filename(nid: str) -> str:
    """Reproduce the editor's chunk-filename derivation (database.py)."""
    name = re.sub(r'[\\/*?:"<>|]', "", nid)
    return name.replace(" ", "_")


def read_json(path: Path) -> Any:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def write_json_exact(path: Path, obj: Any) -> None:
    """Write ``obj`` in the editor's exact format.

    Text mode (no ``newline=`` argument) so Windows emits CRLF; ``indent=4`` and
    default separators; ``ensure_ascii=True`` (default) so output is pure ASCII;
    no trailing newline. Written to a .tmp sibling then atomically replaced,
    exactly like app/utilities/serialization.py:save_json.
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=4)
    os.replace(tmp, path)


def comp(nid: str, value: Any = None) -> List[Any]:
    """A single component / serialized as ``[nid, value]``."""
    return [nid, value]


# --------------------------------------------------------------------------- #
# LTProj - a handle to one .ltproj's game_data
# --------------------------------------------------------------------------- #
class LTProj:
    def __init__(self, ltproj_folder: Optional[os.PathLike | str] = None):
        if ltproj_folder is None:
            ltproj_folder = self._load_config()["LTPROJ_FOLDER"]
        # Resolve relative to this file's directory so tools work from anywhere.
        base = Path(ltproj_folder)
        if not base.is_absolute():
            base = (Path(__file__).parent / base).resolve()
        self.root = base
        self.game_data = self.root / "game_data"
        if not self.game_data.is_dir():
            raise FileNotFoundError(f"game_data not found under {self.root}")
        self.resources = self.root / "resources"
        self._nid_cache: Dict[str, set] = {}
        self._res_cache: Dict[str, Optional[set]] = {}

    # -- config ------------------------------------------------------------- #
    @staticmethod
    def _load_config() -> dict:
        if CONFIG_FILE.exists():
            try:
                return {**_DEFAULT_CONFIG, **read_json(CONFIG_FILE)}
            except Exception:
                pass
        return dict(_DEFAULT_CONFIG)

    # -- paths -------------------------------------------------------------- #
    def type_dir(self, type_name: str) -> Path:
        return self.game_data / type_name

    def chunk_path(self, type_name: str, nid: str) -> Path:
        return self.type_dir(type_name) / (sanitize_filename(nid) + ".json")

    def category_path(self, type_name: str) -> Path:
        return self.game_data / (type_name + ".category.json")

    def orderkeys_path(self, type_name: str) -> Path:
        return self.type_dir(type_name) / ".orderkeys"

    # -- registries --------------------------------------------------------- #
    def all_nids(self, type_name: str, refresh: bool = False) -> set:
        """Every existing nid of a chunked type (read from the chunk files).

        Cached; pass ``refresh=True`` after writing new entries in the same run.
        """
        if refresh or type_name not in self._nid_cache:
            nids = set()
            d = self.type_dir(type_name)
            if d.is_dir():
                for f in d.glob("*.json"):
                    try:
                        for entry in read_json(f):
                            if isinstance(entry, dict) and "nid" in entry:
                                nids.add(entry["nid"])
                    except Exception:
                        continue
            self._nid_cache[type_name] = nids
        return self._nid_cache[type_name]

    def exists(self, type_name: str, nid: str) -> bool:
        return nid in self.all_nids(type_name)

    def single_file_nids(self, type_name: str) -> set:
        """Nids from a NON-chunked game_data/<type>.json (affinities, weapons, ...).

        These monolithic files are authoritative for their (non-chunked) types.
        """
        key = "__single__" + type_name
        if key not in self._nid_cache:
            nids = set()
            p = self.game_data / (type_name + ".json")
            if p.exists():
                try:
                    data = read_json(p)
                    if isinstance(data, list):
                        for e in data:
                            if isinstance(e, dict) and "nid" in e:
                                nids.add(e["nid"])
                    elif isinstance(data, dict):
                        nids.update(data.keys())
                except Exception:
                    pass
            self._nid_cache[key] = nids
        return self._nid_cache[key]

    def exists_singlefile(self, type_name: str, nid: str) -> bool:
        return nid in self.single_file_nids(type_name)

    def resource_nids(self, resource_type: str) -> Optional[set]:
        """Nids of a resource type from resources/<type>/<type>.json.

        Returns ``None`` if the manifest can't be read (so callers can avoid
        false 'missing' warnings). Manifest entries may be dicts (with a 'nid'
        key) or bare strings.
        """
        if resource_type not in self._res_cache:
            manifest = self.resources / resource_type / (resource_type + ".json")
            if not manifest.exists():
                self._res_cache[resource_type] = None
            else:
                try:
                    data = read_json(manifest)
                    nids = set()
                    for entry in data:
                        if isinstance(entry, dict) and "nid" in entry:
                            nids.add(entry["nid"])
                        elif isinstance(entry, str):
                            nids.add(entry)
                    self._res_cache[resource_type] = nids
                except Exception:
                    self._res_cache[resource_type] = None
        return self._res_cache[resource_type]

    def resource_exists(self, resource_type: str, nid: str) -> bool:
        """True if ``nid`` exists, OR the manifest can't be verified."""
        nids = self.resource_nids(resource_type)
        return nids is None or nid in nids

    # -- writing ------------------------------------------------------------ #
    def write_entry(
        self,
        type_name: str,
        entry: dict,
        *,
        category: Optional[str] = None,
        overwrite: bool = False,
        update_orderkeys: bool = True,
        dry_run: bool = False,
    ) -> Path:
        """Write one entry as a chunk file (+ orderkeys/category sidecars)."""
        nid = entry["nid"]
        path = self.chunk_path(type_name, nid)
        if path.exists() and not overwrite:
            raise FileExistsError(
                f"{type_name}/{path.name} already exists (nid '{nid}'). "
                f"Pass overwrite=True / --force to replace it."
            )
        if dry_run:
            print(f"  [dry-run] would write {type_name}/{path.name}")
        else:
            write_json_exact(path, [entry])
            if update_orderkeys:
                self._append_orderkey(type_name, sanitize_filename(nid))
            if category is not None:
                self._set_category(type_name, nid, category)
            self._nid_cache.setdefault(type_name, set()).add(nid)
        return path

    def _append_orderkey(self, type_name: str, stem: str) -> None:
        p = self.orderkeys_path(type_name)
        order: List[str] = []
        if p.exists():
            try:
                order = read_json(p)
            except Exception:
                order = []
        if stem not in order:
            order.append(stem)
            write_json_exact(p, order)

    def _set_category(self, type_name: str, nid: str, category: str) -> None:
        p = self.category_path(type_name)
        cats: Dict[str, str] = {}
        if p.exists():
            try:
                cats = read_json(p)
            except Exception:
                cats = {}
        cats[nid] = category
        write_json_exact(p, cats)

    # -- events ------------------------------------------------------------- #
    def load_event(self, nid: str) -> dict:
        return read_json(self.chunk_path("events", nid))[0]

    def save_event(self, event: dict, *, backup: bool = True, dry_run: bool = False) -> Path:
        path = self.chunk_path("events", event["nid"])
        if dry_run:
            print(f"  [dry-run] would update events/{path.name}")
            return path
        if backup and path.exists():
            backup_file(path)
        write_json_exact(path, [event])
        return path

    # -- builders (return dicts in exact Prefab key order) ------------------ #
    def build_wexp_gain(self, usable: Dict[str, Sequence]) -> Dict[str, list]:
        """Build a wexp_gain dict for all weapon types in canonical order.

        ``usable`` maps a weapon type -> (usable_bool, wexp_int, cap_or_None).
        Types not listed default to (False, 0, None) - the engine's own default.
        """
        out: Dict[str, list] = {}
        for wt in WEAPON_TYPES:
            if wt in usable:
                u, w, *rest = usable[wt]
                cap = rest[0] if rest else None
                out[wt] = [bool(u), int(w), cap]
            else:
                out[wt] = [False, 0, None]
        return out

    @staticmethod
    def _stat_dict(values: Optional[Dict[str, int]], default: int = 0) -> Dict[str, int]:
        values = values or {}
        return {s: int(values.get(s, default)) for s in STATS}

    def build_unit(
        self,
        nid: str,
        klass: str,
        *,
        name: Optional[str] = None,
        desc: str = "",
        variant: Optional[str] = None,
        level: int = 1,
        tags: Optional[List[str]] = None,
        bases: Optional[Dict[str, int]] = None,
        growths: Optional[Dict[str, int]] = None,
        stat_cap_modifiers: Optional[Dict[str, int]] = None,
        starting_items: Optional[List[list]] = None,
        learned_skills: Optional[List[list]] = None,
        wexp_gain: Optional[Dict[str, list]] = None,
        portrait_nid: Optional[str] = None,
        affinity: Optional[str] = None,
    ) -> dict:
        # Key order mirrors UnitPrefab (app/data/database/units.py).
        return {
            "nid": nid,
            "name": name if name is not None else nid,
            "desc": desc,
            "variant": variant,
            "level": int(level),
            "klass": klass,
            "tags": list(tags or []),
            "bases": self._stat_dict(bases),
            "growths": self._stat_dict(growths),
            "stat_cap_modifiers": self._stat_dict(stat_cap_modifiers),
            "starting_items": [list(i) for i in (starting_items or [])],
            "learned_skills": [list(s) for s in (learned_skills or [])],
            "unit_notes": [],
            "wexp_gain": wexp_gain if wexp_gain is not None else self.build_wexp_gain({}),
            "alternate_classes": [],
            "portrait_nid": portrait_nid,
            "affinity": affinity,
            "fields": [],
        }

    def build_class(
        self,
        nid: str,
        *,
        name: Optional[str] = None,
        desc: str = "",
        tier: int = 1,
        movement_group: str = "Infantry",
        promotes_from: Optional[str] = None,
        turns_into: Optional[List[str]] = None,
        tags: Optional[List[str]] = None,
        max_level: int = 20,
        bases: Optional[Dict[str, int]] = None,
        growths: Optional[Dict[str, int]] = None,
        growth_bonus: Optional[Dict[str, int]] = None,
        promotion: Optional[Dict[str, int]] = None,
        max_stats: Optional[Dict[str, int]] = None,
        learned_skills: Optional[List[list]] = None,
        wexp_gain: Optional[Dict[str, list]] = None,
        icon_nid: Optional[str] = None,
        icon_index: Sequence[int] = (0, 0),
        map_sprite_nid: Optional[str] = None,
        combat_anim_nid: Optional[str] = None,
    ) -> dict:
        # Key order mirrors Klass (app/data/database/klass.py).
        default_max = {s: 40 for s in STATS}
        default_max["HP"] = 240
        default_max["LCK"] = 50
        default_max["MOV"] = 15
        return {
            "nid": nid,
            "name": name if name is not None else nid,
            "desc": desc,
            "tier": int(tier),
            "movement_group": movement_group,
            "promotes_from": promotes_from,
            "turns_into": list(turns_into or []),
            "tags": list(tags or []),
            "max_level": int(max_level),
            "bases": self._stat_dict(bases),
            "growths": self._stat_dict(growths),
            "growth_bonus": self._stat_dict(growth_bonus),
            "promotion": self._stat_dict(promotion),
            "max_stats": self._stat_dict(max_stats or default_max),
            "learned_skills": [list(s) for s in (learned_skills or [])],
            "wexp_gain": wexp_gain if wexp_gain is not None else self.build_wexp_gain({}),
            "icon_nid": icon_nid,
            "icon_index": list(icon_index),
            "map_sprite_nid": map_sprite_nid,
            "combat_anim_nid": combat_anim_nid,
            "fields": [],
        }

    def build_item(
        self,
        nid: str,
        *,
        name: Optional[str] = None,
        desc: str = "",
        icon_nid: Optional[str] = None,
        icon_index: Sequence[int] = (0, 0),
        components: Optional[List[list]] = None,
    ) -> dict:
        # Key order mirrors ItemPrefab.save (app/data/database/items.py).
        return {
            "nid": nid,
            "name": name if name is not None else nid,
            "desc": desc,
            "icon_nid": icon_nid,
            "icon_index": list(icon_index),
            "components": [list(c) for c in (components or [])],
        }

    # Skills serialize identically to items (nid, name, desc, icon_nid, icon_index, components).
    build_skill = build_item

    def build_weapon(
        self,
        nid: str,
        weapon_type: str,
        weapon_rank: str,
        *,
        name: Optional[str] = None,
        desc: str = "",
        icon_nid: Optional[str] = None,
        icon_index: Sequence[int] = (0, 0),
        damage: int = 5,
        hit: int = 90,
        crit: int = 0,
        weight: int = 5,
        min_range: int = 1,
        max_range: int = 1,
        wexp: int = 1,
        magic: bool = False,
        prf_unit: Optional[str] = None,
        extra_components: Optional[List[list]] = None,
    ) -> dict:
        """A standard weapon, following the engine's 'Weapon Template'
        (item_component_access.py) plus common extras."""
        comps: List[list] = [
            comp("weapon"),
            comp("target_enemy"),
            comp("min_range", int(min_range)),
            comp("max_range", int(max_range)),
            comp("damage", int(damage)),
            comp("hit", int(hit)),
            comp("crit", int(crit)),
            comp("weight", int(weight)),
            comp("weapon_type", weapon_type),
            comp("weapon_rank", weapon_rank),
            comp("wexp", int(wexp)),
        ]
        if magic:
            comps.append(comp("magic"))
        if prf_unit:
            comps.append(comp("prf_unit", [prf_unit]))
        comps.extend([list(c) for c in (extra_components or [])])
        return self.build_item(
            nid, name=name, desc=desc, icon_nid=icon_nid,
            icon_index=icon_index, components=comps,
        )

    def build_arsenal(
        self,
        unit_nid: str,
        weapon_nids: Sequence[str],
        *,
        nid: Optional[str] = None,
        name: Optional[str] = None,
        desc: str = "",
        icon_nid: Optional[str] = None,
        icon_index: Sequence[int] = (0, 0),
    ) -> dict:
        """A personal ``multi_item`` arsenal (unstealable + prf_unit)."""
        arsenal_nid = nid or f"{unit_nid}_Arsenal"
        comps = [
            comp("multi_item", list(weapon_nids)),
            comp("unstealable"),
            comp("prf_unit", [unit_nid]),
        ]
        return self.build_item(
            arsenal_nid,
            name=name if name is not None else f"{unit_nid}'s Arsenal",
            desc=desc, icon_nid=icon_nid, icon_index=icon_index, components=comps,
        )


# --------------------------------------------------------------------------- #
# Weapon-evolution event block generation & splicing
# --------------------------------------------------------------------------- #
def build_evolution_block(
    unit_nid: str,
    arsenal_nid: str,
    weapon_lines: Sequence[dict],
) -> List[str]:
    """Return the ``_source`` lines for one ``elif;unit.nid == '<unit>'`` block.

    ``weapon_lines`` is a list of dicts, each:
        {
            "weapon_type": "Lance",
            "label": "Lance Line (Dulled > Mystic > Arcane > Dragon > Tiamat)",
            "starts_in_arsenal": True,      # main line: stage[0] is a starting weapon
            "alert": "{unit}'s Lance evolved!",   # optional {unit} placeholder
            "stages": [
                {"item": "Dulled_Lance",  "threshold": 0},
                {"item": "Mystic_Lance",  "threshold": 120},
                {"item": "Arcane_Lance",  "threshold": 240},
                {"item": "Dragon_Lance",  "threshold": 420},
                {"item": "Tiamats_Wrath", "threshold": 480},
            ],
        }

    Mirrors utilities/weapon evolution template.txt: within one unit block every
    threshold across every line is a branch of a SINGLE if/elif chain (only one
    evolution fires per rank-up), closed by ``else`` / ``end``.
    """
    lines: List[str] = [f"elif;unit.nid == '{unit_nid}'", "    "]
    branches: List[List[str]] = []

    for wl in weapon_lines:
        wt = wl["weapon_type"]
        stages = wl["stages"]
        starts_in_arsenal = wl.get("starts_in_arsenal", True)
        default_alert = "{unit} gained access to a prf weapon!" if not starts_in_arsenal \
            else "{unit}'s " + str(wt).lower() + " evolved!"
        alert = wl.get("alert", default_alert).replace("{unit}", unit_nid)
        label = wl.get("label", f"{wt} Line")

        # Which stages get a branch: skip stage[0] only when it starts in the arsenal.
        first_branch_idx = 1 if starts_in_arsenal else 0
        for i in range(first_branch_idx, len(stages)):
            item = stages[i]["item"]
            lo = stages[i]["threshold"]
            hi = stages[i + 1]["threshold"] if i + 1 < len(stages) else None
            cond = f"u(\"{unit_nid}\").wexp['{wt}'] >= {lo}"
            if hi is not None:
                cond += f" and u(\"{unit_nid}\").wexp['{wt}'] < {hi}"
            cond += f" and not get_subitem('{unit_nid}', '{arsenal_nid}', '{item}')"

            branch = [
                "        ",
                "        sound;StageClear",
                f"        alert;{alert};{item}",
                "        ",
                f"        add_item_to_multiitem;{unit_nid};{arsenal_nid};{item}",
                f"        equip_item;{unit_nid};{item}",
            ]
            # Remove every earlier stage of THIS line.
            for j in range(0, i):
                branch.append(
                    f"        remove_item_from_multiitem;{unit_nid};{arsenal_nid};{stages[j]['item']}"
                )
            branch.append("        ")
            branches.append((cond, branch, label, i == first_branch_idx))

    if not branches:
        # No evolutions - still emit a well-formed (empty) block.
        lines.extend(["    else", "        ", "    end", "   "])
        return lines

    # Emit branches as one if/elif chain. Prefix a line-label comment before the
    # first branch of each weapon line.
    first_overall = True
    seen_labels = set()
    for cond, branch, label, is_line_first in branches:
        if is_line_first and label not in seen_labels:
            lines.extend(["    ", f"    ###### {label} ######", "    "])
            seen_labels.add(label)
        keyword = "if" if first_overall else "elif"
        lines.append(f"    {keyword};{cond}")
        lines.extend(branch)
        first_overall = False

    lines.extend(["    else", "        ", "    end", "   "])
    return lines


_UNIT_HEADER_RE = re.compile(r"^(?:el)?if;unit\.nid ==")


def _chain_closing_else(source: List[str]) -> int:
    """Index of the ``else`` that closes the top-level per-unit if/elif chain.

    Robust to events that carry *additional* top-level else/end blocks after the
    chain: it is the first unindented ``else`` appearing after the LAST
    ``if;unit.nid ==`` / ``elif;unit.nid ==`` header. (Unit headers and the
    chain's else/end are unindented; each unit block's inner else/end are
    indented, so they are never matched here.)
    """
    headers = [i for i, l in enumerate(source) if _UNIT_HEADER_RE.match(l)]
    if not headers:
        raise ValueError("no per-unit if/elif;unit.nid chain found in the evolution event")
    after = [i for i in range(headers[-1] + 1, len(source)) if source[i] == "else"]
    if not after:
        raise ValueError("could not find the closing 'else' of the per-unit chain")
    return after[0]


def splice_unit_block_into_source(source: List[str], block_lines: List[str], unit_nid: str) -> List[str]:
    """Insert ``block_lines`` as the last branch of the top-level per-unit
    if/elif chain (just before the chain's closing ``else``), replacing an
    existing block for ``unit_nid`` if present. Any additional top-level
    else/end blocks after the chain are left untouched.
    """
    # Remove an existing block for this unit, if any (from its header up to the
    # next top-level unit header or the chain's closing else).
    header = f"elif;unit.nid == '{unit_nid}'"
    alt_header = f"if;unit.nid == '{unit_nid}'"
    start = next((i for i, l in enumerate(source) if l in (header, alt_header)), None)
    if start is not None:
        stop = _chain_closing_else(source)
        for i in range(start + 1, stop):
            if _UNIT_HEADER_RE.match(source[i]):
                stop = i
                break
        source = source[:start] + source[stop:]

    top_else = _chain_closing_else(source)
    return source[:top_else] + list(block_lines) + source[top_else:]


# --------------------------------------------------------------------------- #
# Misc
# --------------------------------------------------------------------------- #
def backup_file(path: Path) -> Path:
    """Copy ``path`` to ``<name>.bak`` (numbered if that exists). Returns backup path."""
    path = Path(path)
    bak = path.with_name(path.name + ".bak")
    n = 1
    while bak.exists():
        bak = path.with_name(f"{path.name}.bak{n}")
        n += 1
    shutil.copy2(path, bak)
    return bak


if __name__ == "__main__":
    # Smoke test: print a summary of the resolved project.
    p = LTProj()
    print(f"Project: {p.root}")
    for t in ("units", "classes", "items", "skills"):
        print(f"  {t:8}: {len(p.all_nids(t))} entries")
