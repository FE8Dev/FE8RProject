# Checks Pair Force in the current engine (scratch copy). Run with Python 3.11 from the engine copy's folder:
#   set PROJECT=<path to an FE8R.ltproj>   then   py -3.11 pair_force_test.py [old]
# "old" runs the same steps against Affinity Strike on an unconverted project, for comparison.
import os, sys, runpy
OLD = 'old' in sys.argv[1:]
sys.argv = ['x', '__none__']
HERE = os.path.dirname(os.path.abspath(__file__))
ns = runpy.run_path(os.path.join(HERE, '..', 'test_scripts', 'new_units_check.py'))
game, action, step, to_free, errs, script = ns['game'], ns['action'], ns['step'], ns['to_free'], ns['errs'], ns['script']
from app.engine import skill_system
from app.engine.combat import interaction
from app.data.database.database import DB
errs.clear()
def names(u): return [s.nid for s in u.skills]
lead, partner = game.get_unit('Eirika'), game.get_unit('Seth')
print('Seth carries:', [n for n in names(partner) if 'Pair' in n], '| Eirika carries:', [n for n in names(lead) if 'Pair' in n])
if not partner.position:
    action.do(action.ArriveOnMap(partner, (lead.position[0] + 1, lead.position[1])))
action.do(action.PairUp(partner, lead)); step(3)
gained = [n for n in names(lead) if ('Pair_Force' in n or 'Affinity' in n) and n not in ('Pair_Force', 'Pair_Up_Affinity_Generic') and not n.startswith('Pair_Up_Affinity_L')]
print('after pairing up, Eirika gains:', [n for n in names(lead) if n.endswith('_Effect')])
arts = skill_system.get_combat_arts(lead)
print('combat arts on Eirika:', {k: [s.nid for s in (v[0] if isinstance(v[0], list) else [v[0]])] for k, v in arts.items()} if arts else arts)
art = next(s for s in lead.skills if s.nid.endswith('_Effect') and ('Pair_Force' in s.nid or 'Pair_Up_Affinity' in s.nid) and 'Generic' not in s.nid)
print('combat art skill: %s | shown as "%s" | %s' % (art.nid, art.name, art.desc.replace('\n', ' / ')))
foe = game.get_unit('102'); foe.traveler = None
spot = (lead.position[0], lead.position[1] - 1)
action.do(action.Teleport(foe, spot)) if foe.position else action.do(action.ArriveOnMap(foe, spot))
foe.set_hp(1); step(3)
skill_system.activate_combat_art(lead, art)
print('art switched on, Eirika has the effect:', [n for n in names(lead) if n.endswith('_Proc')])
interaction.start_combat(lead, foe.position, lead.get_weapon())
ok = to_free()
print('combat finished: %s | enemy dead: %s | Eirika finished her turn: %s (False = refreshed) | has Exhuasted: %s | effect removed after combat: %s'
      % (ok, foe.is_dying or foe.dead or foe.get_hp() <= 0, lead.finished, 'Exhuasted' in names(lead), not [n for n in names(lead) if n.endswith('_Proc')]))
# a hit that does not kill: the enemy must get no status from it
foe2 = game.get_unit('104') or game.get_unit('107'); foe2.traveler = None
action.do(action.Reset(lead)); lead.finished = False
spot = (lead.position[0], lead.position[1] - 1)
action.do(action.Teleport(foe2, spot)) if foe2.position else action.do(action.ArriveOnMap(foe2, spot))
foe2.set_hp(foe2.get_max_hp()); before = set(names(foe2)); step(3)
skill_system.activate_combat_art(lead, art)
interaction.start_combat(lead, foe2.position, lead.get_weapon()); ok = to_free()
print('second combat (no kill) finished: %s | enemy HP %d/%d | statuses the enemy gained: %s' % (ok, foe2.get_hp(), foe2.get_max_hp(), sorted(set(names(foe2)) - before) or 'none'))
# separating takes the art away again
free = next((x, y) for x in range(game.tilemap.width) for y in range(game.tilemap.height) if game.board.check_bounds((x, y)) and not game.board.get_unit((x, y)) and abs(x - lead.position[0]) + abs(y - lead.position[1]) == 1)
action.do(action.Separate(lead, partner, free)); step(3)
print('after separating, Eirika still has the art:', bool([n for n in names(lead) if n.endswith('_Effect') and 'Generic' not in n]))
if not OLD:
    # a unit from an old save still carries its element's skill: it must give Pair Force too
    action.do(action.RemoveSkill(partner, 'Pair_Force')); action.do(action.AddSkill(partner, 'Pair_Up_Affinity_Fire'))
    action.do(action.Reset(partner)); action.do(action.PairUp(partner, lead)); step(3)
    print('old-save stand-in (Pair_Up_Affinity_Fire) gives Eirika:', [n for n in names(lead) if n.endswith('_Effect') and 'Generic' not in n])
    print('enemy skill names:', DB.skills.get('Pair_Up_Affinity_Generic').name, '/', DB.skills.get('Pair_Up_Affinity_Generic_Effect').name)
    print('units still listing an element skill:', [u.nid for u in DB.units if any('Pair_Up_Affinity' in s[1] for s in u.learned_skills)] or 'none')
    print('skills in the database with a missing reference:', [s.nid for s in DB.skills for c in s.components if c.nid in ('pairup_bonus', 'combat_art') and c.value not in DB.skills.keys()] or 'none')
print('errors logged:', dict(errs) or 'none')
