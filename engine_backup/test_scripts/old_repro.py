# Drives the OLD FE8R engine (copy) headless, to reproduce the rank-up + feat freeze.
# Run with Python 3.11 from the old engine copy's folder.
import os, sys, collections, logging, traceback
os.environ['SDL_VIDEODRIVER'] = 'dummy'; os.environ['SDL_AUDIODRIVER'] = 'dummy'
sys.path.insert(0, os.getcwd())
MODE = sys.argv[1]
PROJECT = os.environ.get('PROJECT') or 'FE8R.ltproj'
NXT = int(os.environ.get('NXT', 60)); LVL = int(os.environ.get('LVL', 4))
import random
# BUTTONS=SELECT,START,BACK presses a random one of them each time; SEED picks the sequence; EVERY = frames between presses
BUTTONS = os.environ.get('BUTTONS', 'SELECT').split(','); random.seed(int(os.environ.get('SEED', 0))); EVERY = int(os.environ.get('EVERY', 6))

errs = collections.Counter()
class H(logging.Handler):
    def emit(self, r):
        try: errs[(r.levelname, r.getMessage()[:200])] += 1
        except Exception: pass
logging.getLogger().addHandler(H(logging.WARNING))
logging.getLogger().setLevel(logging.WARNING)

from app.engine.codegen import source_generator
source_generator.generate_all()
from app.data.resources.resources import RESOURCES
from app.data.database.database import DB
from app.data.serialization.versions import CURRENT_SERIALIZATION_VERSION
from app.engine import engine, driver, game_state
from app.engine import config as cf
RESOURCES.load(PROJECT, CURRENT_SERIALIZATION_VERSION)
DB.load(PROJECT, CURRENT_SERIALIZATION_VERSION)
driver.start(DB.constants.value('title'))
import pygame
from unittest.mock import patch
from app.engine.input_manager import get_input_manager
from app.engine.sound import get_sound_thread
from app.constants import WINWIDTH, WINHEIGHT, FPS
FRAME_MS = 1000 // FPS

cf.SETTINGS['animation'] = 'Never'
cf.SETTINGS['mouse'] = 0
game = game_state.start_level('0')
inp = get_input_manager()
surf = engine.create_surface((WINWIDTH, WINHEIGHT))
patch.object(engine, 'get_true_time', engine.get_time).start()
frame = [0]; exp_trace = []

def step(n=1, events=None):
    global surf
    for _ in range(n):
        engine.constants['last_time'] = engine.constants['current_time']
        engine.constants['current_time'] += FRAME_MS
        engine.constants['delta_t'] = FRAME_MS
        raw = events or []
        events = None
        event = inp.process_input(raw)
        surf, repeat = game.state.update(event, surf)
        while repeat:
            surf, repeat = game.state.update([], surf)
        get_sound_thread().update(raw)
        game.playtime += FRAME_MS
        frame[0] += 1
        if os.environ.get('TRACE_EXP'):
            # TRACE_EXP=1: how many frames each step of the EXP / level-up sequence takes
            top = game.state.state[-1] if game.state.state else None
            if top is not None and top.name == 'exp':
                sub = top.state.get_state() if getattr(top, 'state', None) else None
                scr = getattr(top, 'level_up_screen', None)
                label = '%s%s' % (sub, (' / ' + str(scr.state)) if scr is not None and sub == 'level_screen' else '')
                if not exp_trace or exp_trace[-1][0] != label: exp_trace.append([label, 0])
                exp_trace[-1][1] += 1

def key(kind, button):
    return pygame.event.Event(kind, key=cf.SETTINGS['key_' + button])

def press(button):
    step(events=[key(pygame.KEYDOWN, button)]); step(events=[key(pygame.KEYUP, button)]); step(1)

def stack():
    return tuple(s.name for s in game.state.state)

def run(label, limit, done, press_states=('event', 'alert', 'player_choice'), every=6, stuck_limit=5000):
    trace = []; stuck = 0
    for i in range(limit):
        st = stack()
        if not trace or trace[-1][1] != st: trace.append((i, st)); stuck = 0
        else: stuck += 1
        if done(st, i): return trace, None
        top = st[-1] if st else None
        if top == 'start_level_asset_loading':
            import time; time.sleep(0.02); stuck = 0
        if i % EVERY == 0 and top in press_states: press(random.choice(BUTTONS) if label == 'combat' else 'SELECT')
        else: step(1)
        if stuck > stuck_limit:
            return trace, st
    return trace, stack()

try:
    trace, stuck = run('intro', 60000, lambda st, i: st == ('free',) and i > 30)
    print('reached free:', stuck is None, 'frame', frame[0])
    errs.clear()
    cf.SETTINGS['animation'] = MODE
    from app.engine import action
    from app.engine.combat import interaction
    e = game.get_unit('Eirika'); target = game.get_unit('102')
    e.level = LVL; e.exp = 99; e.wexp['Sword'] = NXT - 1
    if os.environ.get('KILL', '1') == '1':
        target.set_hp(1)
    for sk in [x for x in os.environ.get('SKILLS', '').split(',') if x]:
        action.do(action.AddSkill(e, sk))
    action.do(action.Teleport(target, (e.position[0] + 1, e.position[1])))
    step(5)
    print('before: level', e.level, 'exp', e.exp, 'sword wexp', e.wexp['Sword'], 'skills', len(e.skills))
    if os.environ.get('ENEMY'):
        # ENEMY=1: the enemy attacks on its own phase and Eirika gains the level and rank while countering
        target.set_hp(target.get_max_hp()); e.set_hp(e.get_max_hp())
        turn = game.turncount
        game.state.change('turn_change'); game.state.change('status_endstep')
        trace, stuck = run('combat', 60000, lambda st, i: game.turncount == turn + 1 and st == ('free',) and i > 30)
    else:
        interaction.start_combat(e, target.position, e.get_weapon())
        trace, stuck = run('combat', 40000, lambda st, i: st == ('free',) and i > 30)
    print('trace:')
    for i, st in trace[-30:]: print('  ', i, st[-7:])
    if stuck:
        print('STUCK with stack', stuck, '| alerts:', [type(a).__name__ for a in game.alerts])
        cs = game.state.state[-1]
        ev = getattr(cs, 'event', None)
        if ev: print('  top event:', ev.nid, 'state', ev.state)
        for s in game.state.state:
            ev = getattr(s, 'event', None)
            print('   -', s.name, 'started' if s.started else 'not started', ('event=' + ev.nid + ' ' + str(ev.state)) if ev else '')
        pygame.image.save(surf, 'stuck_old_%s.png' % MODE)
    print('after: level', e.level, 'exp', e.exp, 'sword wexp', e.wexp['Sword'], 'skills', len(e.skills), 'alerts left', len(game.alerts), 'final stack', stack()[-7:])
except Exception:
    traceback.print_exc()
if exp_trace: print('exp steps (frames):', ' | '.join('%s %d' % (a, b) for a, b in exp_trace), '| total', sum(b for a, b in exp_trace))
print('--- logged')
for (lvl, msg), n in errs.most_common(12): print(n, lvl, msg)
