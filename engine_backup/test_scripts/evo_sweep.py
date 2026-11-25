import os, sys, logging, traceback, collections, re, json
sys.path.insert(0, os.getcwd())
from app.engine.codegen import source_generator
source_generator.generate_all()
from app.tests.engine_harness import EngineTestCase
errs = collections.Counter(); cur = ['']
class H(logging.Handler):
    def emit(self, r):
        if r.levelno >= logging.ERROR: errs[(cur[0], r.getMessage()[:150])] += 1
logging.getLogger().addHandler(H(logging.WARNING))
class T(EngineTestCase):
    project = 'FE8R.ltproj'
    def runTest(self):
        from app.data.database.database import DB
        from app.engine import action
        h = self.start_harness(); h.click_through_events = True
        h.start_level('0')
        for attempt in range(60):
            try: h.run_until_state('free', max_frames=1500); break
            except AssertionError:
                if h.state == 'player_choice': h.press('SELECT'); h.step(5)
        game = h.game; errs.clear()
        from unittest.mock import patch
        from app.engine import unit_funcs
        cap = patch.object(unit_funcs, 'get_weapon_cap', lambda unit, wt: 999); cap.start(); self.addCleanup(cap.stop)
        src = [e for e in DB.events if e.nid == 'Global WeaponEvolution'][0].source.split('\n')
        blocks = collections.OrderedDict(); u = None
        for l in src:
            m = re.match(r"\s*(el)?if;unit\.nid == '([^']+)'", l)
            if m: u = m.group(2); blocks[u] = set(); continue
            if u: blocks[u].update(re.findall(r"wexp\['([^']+)'\]", l))
        arsenals = collections.defaultdict(set); u = None
        for l in src:
            m = re.match(r"\s*(el)?if;unit\.nid == '([^']+)'", l)
            if m: u = m.group(2); continue
            p = l.strip().split(';')
            if u and p[0] in ('add_item_to_multiitem', 'remove_item_from_multiitem') and len(p) >= 4 and p[1] == u: arsenals[u].add(p[2])
        only = sys.argv[1].split(',') if len(sys.argv) > 1 and sys.argv[1] else None
        ranks = sorted(r.requirement for r in DB.weapon_ranks)
        results = {}; stuck = []
        def settle(tag):
            for i in range(4000):
                st = game.state.current()
                if st == 'free' and not game.state.temp_state: return True
                if st in ('event', 'alert', 'player_choice'): h.press('SELECT')
                else: h.step(1)
            stuck.append((tag, game.state.state_names())); return False
        for nid, wtypes in blocks.items():
            if only and nid not in only: continue
            if nid not in DB.units: results[nid] = 'no such unit'; continue
            unit = game.get_unit(nid)
            if not unit:
                from app.engine.objects.unit import UnitObject
                unit = UnitObject.from_prefab(DB.units.get(nid), game.current_mode)
                game.full_register(unit)
            for wt in unit.wexp: unit.wexp[wt] = 0
            from app.engine import item_funcs
            for ars in sorted(arsenals.get(nid, [])):
                if ars in DB.items and not any(it.nid == ars for it in unit.items):
                    it = item_funcs.create_item(unit, ars); game.register_item(it)
                    for sub in it.subitems: game.register_item(sub)
                    unit.add_item(it) if hasattr(unit, 'add_item') else unit.items.append(it)
            gained = []
            for wt in sorted(wtypes):
                if wt not in unit.wexp: continue
                for req in ranks:
                    cur[0] = '%s %s %d' % (nid, wt, req)
                    before = set(s.nid for it in unit.items for s in (it.subitems if it.multi_item else []))
                    unit.wexp[wt] = max(0, req - 1)
                    action.do(action.AddWexp(unit, wt, 1))
                    if not settle(cur[0]): break
                    after = set(s.nid for it in unit.items for s in (it.subitems if it.multi_item else []))
                    new = after - before
                    if new:
                        w = unit.get_weapon()
                        gained.append((wt, req, sorted(new), w.nid if w else None))
            if nid == 'Jack':
                for wt in ('Sword', 'Lance', 'Axe'): unit.wexp[wt] = 480
                unit.wexp['Axe'] = 479; cur[0] = 'Jack ultimate'
                action.do(action.AddWexp(unit, 'Axe', 1)); settle(cur[0])
                subs = set(x.nid for it in unit.items for x in (it.subitems if it.multi_item else []))
                w = unit.get_weapon()
                gained.append(('ULTIMATE', 480, ['Sword_Axe_Lance'] if 'Sword_Axe_Lance' in subs else ['NOT GRANTED'], w.nid if w else None))
            results[nid] = gained
            if stuck: break
        json.dump({'results': results, 'stuck': stuck, 'errors': [[k[0], k[1], n] for k, n in errs.items()]}, open(sys.argv[2], 'w'), indent=1)
        print('units swept', len(results), 'stuck', stuck[:2], 'error lines', sum(errs.values()))
t = T()
try: t.setUp(); t.runTest()
except Exception: traceback.print_exc()
finally:
    try: t.tearDown(); t.doCleanups()
    except Exception: pass
