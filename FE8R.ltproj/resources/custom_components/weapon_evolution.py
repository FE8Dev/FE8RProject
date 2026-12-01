"""
FE8R weapon evolution, driven by the table in weapon_evolution_data.py.

The Global WeaponEvolution event calls evolve(unit) when a unit gains a weapon rank:

    for;evo_i;__import__('custom_components.weapon_evolution', fromlist=['evolve']).evolve(unit)
        sound;StageClear
        alert;{e:game.memory['_evo_alerts'][{evo_i}][0]};{e:game.memory['_evo_alerts'][{evo_i}][1]}
    endf

Tiers that need the same weapon types form one line (a unit's Sword line, its Dark line, a
combined weapon). In each line the highest tier the unit qualifies for is the one it should
hold. If it does not hold it yet, the tier's items go into the arsenal, the items it replaces
come out, and its weapon is equipped where the unit can wield it.
"""
from __future__ import annotations

import logging
from typing import Dict, List, Tuple

from app.data.database.database import DB
from app.engine import action, evaluate, item_funcs
from app.engine.game_state import game
from app.engine.text_evaluator import TextEvaluator

from custom_components.weapon_evolution_data import CHAINS

# When a unit jumps past a tier (a promotion, an event granting rank), also take out what
# the tiers it skipped would have replaced. Stepping one rank at a time, this changes nothing
CATCH_UP_REMOVES = True

# Where two tiers of a line share a level (Tyrande's two staves at Staff 120), give one each
# time the unit gains a rank, as the old event did. False gives them together, which is what
# FE8R wants: Fajar's Inazuma and Dawnbringer both come at Sword 420
ONE_TIER_PER_RANK_UP = False

def _multi_item(unit, nid):
    for item in unit.items:
        if item.nid == nid and item.multi_item:
            return item
    return None

def _holds(unit, arsenal_nid, item_nid) -> bool:
    arsenal = _multi_item(unit, arsenal_nid)
    return bool(arsenal) and any(sub.nid == item_nid for sub in arsenal.subitems)

def _qualifies(unit, tier) -> bool:
    for wtype, points in tier['needs'].items():
        if unit.wexp.get(wtype, 0) < points:
            return False
    if tier['extra']:
        try:
            if not evaluate.evaluate(tier['extra'], unit):
                return False
        except Exception as e:
            logging.error("weapon_evolution: could not evaluate %s for %s: %s", tier['extra'], unit.nid, e)
            return False
    return True

def pending(unit) -> List[Tuple[dict, List[Tuple[str, str]], List[Tuple[str, str]]]]:
    """
    The tiers the unit should be given now, each with the (arsenal, item) pairs to take out
    and the pairs carried over from tiers the unit jumped past.
    In each line that is every tier at the highest level the unit has reached and does not
    hold yet, in the order the table lists them
    """
    lines: Dict[tuple, List[dict]] = {}
    for tier in CHAINS.get(unit.nid, []):
        lines.setdefault(tuple(sorted(tier['needs'])), []).append(tier)
    found = []
    for tiers in lines.values():
        met = [tier for tier in tiers if _qualifies(unit, tier)]
        if not met:
            continue
        level = max(sum(tier['needs'].values()) for tier in met)
        # What the unit would hold had it climbed one tier at a time. A line can carry a second
        # weapon that the top tier does not replace (Karu's knife beside the katana): a jump past
        # the knife's tier must still hand it over
        kept: List[Tuple[str, str]] = []
        for tier in sorted(met, key=lambda t: sum(t['needs'].values())):
            kept += [pair for pair in tier['adds'] if pair not in kept]
            kept = [pair for pair in kept if pair not in tier['removes'] or pair in tier['adds']]
        tops = [tier for tier in met if sum(tier['needs'].values()) == level]
        carried = [pair for pair in kept if not any(pair in tier['adds'] for tier in tops)]
        for top in met:
            if sum(top['needs'].values()) != level:
                continue
            if not _multi_item(unit, top['arsenal']) or _holds(unit, top['arsenal'], top['has']):
                continue
            # A tier never takes out what it puts in: some tiers clear an older copy of an item first
            removes = [pair for pair in top['removes'] if pair not in top['adds']]
            if CATCH_UP_REMOVES:
                for tier in met:
                    if sum(tier['needs'].values()) < level:
                        removes += [pair for pair in tier['removes'] if pair not in removes and pair not in top['adds']]
            removes = [pair for pair in removes if pair not in carried]
            found.append((top, removes, carried))
            carried = []
            if ONE_TIER_PER_RANK_UP:
                break
    return found

def evolve(unit) -> List[str]:
    """
    Gives the unit every tier it is due. Returns one index for each banner to show, as strings
    for the event's `for` loop; the banners themselves are left in game.memory['_evo_alerts']
    """
    alerts: List[Tuple[str, str]] = []
    if unit and unit.nid in CHAINS:
        for tier, removes, carried in pending(unit):
            for arsenal_nid, nid in tier['adds'] + carried:
                arsenal = _multi_item(unit, arsenal_nid)
                if not arsenal:
                    logging.error("weapon_evolution: %s does not carry %s, so %s was not added", unit.nid, arsenal_nid, nid)
                    continue
                if nid not in DB.items:
                    logging.error("weapon_evolution: %s's table names an item that does not exist: %s", unit.nid, nid)
                    continue
                # Some tiers list an item the arsenal already has, to renew it. It is kept, not doubled
                if any(sub.nid == nid for sub in arsenal.subitems):
                    continue
                subitem = item_funcs.create_item(unit, nid, assign_ownership=False)
                game.register_item(subitem)
                action.do(action.AddItemToMultiItem(unit.nid, arsenal, subitem))
            if tier['equip']:
                weapon = next((sub for item in unit.items if item.multi_item for sub in item.subitems
                               if sub.nid == tier['equip']), None)
                if weapon and unit.can_equip(weapon):
                    action.do(action.EquipItem(unit, weapon))
            for arsenal_nid, nid in removes:
                arsenal = _multi_item(unit, arsenal_nid)
                old = next((sub for sub in arsenal.subitems if sub.nid == nid), None) if arsenal else None
                if old:
                    action.do(action.UnequipItem(unit, old))
                    action.do(action.RemoveItemFromMultiItem(unit.nid, arsenal, old))
            # Banner text may name game variables, such as a monster's given name: {v:DoggoName}
            parser = TextEvaluator(logging.getLogger(), game, unit)
            alerts += [(parser._evaluate_all(text), icon or '') for text, icon in tier['alerts']]
    game.memory['_evo_alerts'] = alerts
    return [str(idx) for idx in range(len(alerts))]

def check() -> List[str]:
    """Problems in the table: names of units, arsenals and items that do not exist, and mismatched weapon types"""
    problems = []
    for unit_nid, tiers in CHAINS.items():
        if unit_nid not in DB.units:
            problems.append("%s: no such unit" % unit_nid)
        for tier in tiers:
            where = "%s, tier %s" % (unit_nid, tier['has'])
            for arsenal_nid in sorted({arsenal for arsenal, _ in tier['adds'] + tier['removes']}):
                if arsenal_nid not in DB.items:
                    problems.append("%s: no such arsenal %s" % (where, arsenal_nid))
            names = {nid for _, nid in tier['adds'] + tier['removes']} | {tier['has']}
            if tier['equip']:
                names.add(tier['equip'])
            for nid in sorted(names):
                if nid not in DB.items:
                    problems.append("%s: no such item %s" % (where, nid))
            for _, icon in tier['alerts']:
                if icon and icon not in DB.items and icon not in DB.skills:
                    problems.append("%s: banner icon %s is not an item or skill" % (where, icon))
            for wtype in tier['needs']:
                if wtype not in DB.weapons:
                    problems.append("%s: no such weapon type %s" % (where, wtype))
            if len(tier['needs']) == 1 and tier['has'] in DB.items:
                wtype = next(iter(tier['needs']))
                component = DB.items.get(tier['has']).components.get('weapon_type')
                if component and component.value != wtype:
                    problems.append("%s: %s is a %s weapon on the %s line" % (where, tier['has'], component.value, wtype))
            if tier['extra']:
                try:
                    compile(tier['extra'], 'extra', 'eval')
                except SyntaxError:
                    problems.append("%s: extra condition is not valid Python: %s" % (where, tier['extra']))
    return problems
