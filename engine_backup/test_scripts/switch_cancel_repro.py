"""
The reported sequence: a paired unit moves, switches, the partner attacks and moves again
(canto), switches back, and the player cancels. The cancel must not undo the attack.
"""
import os, sys, traceback
sys.path.insert(0, os.getcwd())
from app.engine.codegen import source_generator
source_generator.generate_all()
from app.tests.engine_harness import EngineTestCase
class Run(EngineTestCase):
    project = os.environ['PROJECT']
    def runTest(self):
        from app.engine import action
        self.h = h = self.start_harness(); h.click_through_events = True
        h.start_level('0')
        for _ in range(60):
            try: h.run_until_state('free', max_frames=1500); break
            except AssertionError:
                if h.state == 'player_choice': h.press('SELECT'); h.step(5)
        game = h.game
        import app.engine.config as cf
        cf.SETTINGS['autoend_turn'] = 0
        a, b = game.get_unit('Eirika'), game.get_unit('Seth')
        for u in (a, b): action.do(action.AddSkill(u, os.environ.get('CANTO', 'Canto')))
        action.do(action.PairUp(b, a))
        def until(names, limit=6000):
            names = (names,) if isinstance(names, str) else names
            for _ in range(limit):
                st = game.state.current()
                if st in names and not game.state.temp_state: return st
                if st in ('event', 'alert', 'player_choice'): h.press('SELECT')
                else: h.step(1)
            raise AssertionError('never reached %s: %s' % (names, [s.name for s in game.state.state]))
        def on_map(): return a if a.position else b
        def free_spot(u, near=None):
            moves = [p for p in game.path_system.get_valid_moves(u) if not game.board.get_unit(p) and p != u.position]
            if near: moves.sort(key=lambda p: abs(p[0]-near[0]) + abs(p[1]-near[1]))
            return moves[0]
        def move(u, pos):
            if game.state.current() == 'free': h.move_cursor_to(u.position); h.press('SELECT'); until('move')
            h.move_cursor_to(pos); h.press('SELECT'); until('menu')
        def switch():
            h.choose('Switch'); h.step(12)
            if game.state.current() == 'targeting': h.press('SELECT'); h.step(12)
            until('menu')
        until('free')
        enemy = next(u for u in game.units if u.position and u.team == 'enemy')
        enemy.ai = 'None'
        T = free_spot(a)
        spot = next(p for p in ((T[0]+1,T[1]),(T[0]-1,T[1]),(T[0],T[1]+1),(T[0],T[1]-1)) if game.board.check_bounds(p) and not game.board.get_unit(p) and p != a.position)
        action.do(action.Teleport(enemy, spot))
        action.do(action.ChangeHP(enemy, 500)); enemy.set_hp(enemy.get_max_hp())
        for u in game.units:
            if u.team == 'enemy': u.ai = 'None'
        try:
            move(a, T); switch()
            print('on map after switch:', on_map().nid, '| options', [o.get() for o in game.state.current_state().menu.options])
            hp0 = enemy.get_hp()
            h.choose('Attack'); until('weapon_choice')
            for _ in range(4):
                if game.state.current() == 'weapon_choice': h.press('SELECT'); h.step(10)
            until('combat_targeting'); h.press('SELECT')
            st = until(('move', 'free'), 20000)
            hp1, idx1 = enemy.get_hp(), game.action_log.action_index
            print('after attack: state', st, '| enemy hp', hp0, '->', hp1, '| alive', not enemy.dead, '| log index', idx1)
            assert st == 'move', 'no second move after the attack, the sequence cannot be tested'
            # as in the report: a skill had refreshed the unit, so this is a full move, not a canto
            action.do(action.Reset(on_map())); idx1 = game.action_log.action_index
            move(on_map(), free_spot(on_map(), near=on_map().position)); switch()
            h.press('BACK'); h.step(10)
            print('after cancel: log index', game.action_log.action_index, '| enemy hp', enemy.get_hp(), '| state', game.state.current(), '| on map', on_map().nid, on_map().position)
            rewound = game.action_log.action_index < idx1 or enemy.get_hp() != hp1
            print('ATTACK UNDONE BY CANCEL:', rewound)
            # keep going: more move / switch / cancel rounds, looking for the crash
            for i in range(6):
                if game.state.current() != 'move':
                    while game.state.current() != 'free': h.press('BACK'); h.step(4)
                u = on_map()
                if u.finished: break
                move(u, free_spot(u, near=u.position)); switch(); h.press('BACK'); h.step(10)
            print('NO CRASH in', i + 1, 'more rounds')
        except Exception:
            traceback.print_exc(); print('CRASHED OR FAILED')
Run().debug()
