"""
FE8R feats: which feat a unit is due when it levels up.

The Global MyUnitFeats_T1_1st_Main event asks due(unit) on every level-up of a Feat_Unit and
offers the feat that goes with the marker skill it names:

    if;__import__('custom_components.feats', fromlist=['due']).due(unit) == 'MyUnit_T1_1st'

A unit earns a feat at level 5 and at level 15 of each class tier, in the order of MARKERS.
Reaching exactly 5 or 15 gives the next one, as it always has. A feat that was missed (the
level came during Training, or in an older version that only looked at the attacker after a
fight) is made up at a later level-up, one feat per level.
"""
from __future__ import annotations

from app.data.database.database import DB

MARKERS = ['MyUnit_T1_1st', 'MyUnit_T1_2nd', 'MyUnit_T2_1st', 'MyUnit_T2_2nd', 'MyUnit_T3_1st', 'MyUnit_T3_2nd']

def _passed(level: int) -> int:
    """How many of a tier's two feat levels this level has reached"""
    return (1 if level >= 5 else 0) + (1 if level >= 15 else 0)

def _tier(klass_nid) -> int:
    klass = DB.classes.get(klass_nid)
    return max(klass.tier, 1) if klass else 1

def earned(unit) -> int:
    """
    How many feats the unit should have by now: two for each tier it has climbed since it joined,
    plus the feat levels reached in its current class. Feat levels a unit had already passed when
    it joined do not count, so a unit that joins late is not handed the feats it skipped
    """
    prefab = DB.units.get(unit.nid)
    start_tier = _tier(prefab.klass) if prefab else 1
    start_level = prefab.level if prefab else 1
    tier = _tier(unit.klass)
    if tier <= start_tier:
        return max(_passed(unit.level) - _passed(start_level), 0)
    return (2 - _passed(start_level)) + 2 * (tier - start_tier - 1) + _passed(unit.level)

def due(unit) -> str:
    """The marker skill of the feat to offer on this level-up, or '' for none"""
    if not unit:
        return ''
    held = {skill.nid for skill in unit.skills}
    count = next((idx for idx, nid in enumerate(MARKERS) if nid not in held), len(MARKERS))
    if count >= len(MARKERS):
        return ''
    # The standing rule: first, third and fifth feat on reaching level 5, the others on reaching 15
    if unit.level == (5 if count % 2 == 0 else 15):
        return MARKERS[count]
    if count < earned(unit):
        return MARKERS[count]
    return ''
