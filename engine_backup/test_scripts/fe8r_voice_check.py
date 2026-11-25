import os, sys, logging, collections, traceback
sys.path.insert(0, os.getcwd())
from app.engine.codegen import source_generator
source_generator.generate_all()
from app.tests.engine_harness import EngineTestCase
from app.data.database.database import DB
from app.data.resources.resources import RESOURCES
from unittest.mock import patch
errs = collections.Counter()
class H(logging.Handler):
    def emit(self, r): errs[(r.levelname, r.getMessage()[:140])] += 1
logging.getLogger().addHandler(H(logging.WARNING))
played = []
class T(EngineTestCase):
    project = 'FE8R.ltproj'
    def runTest(self):
        from app.engine import voices, sound, skill_system, item_system, combat_calcs, equations
        print('load errors about voice cmds:', sum(n for (l, m), n in errs.items() if 'voice' in m))
        kinds = collections.Counter()
        import re
        for nid in RESOURCES.sfx.keys():
            m = re.match(r'(.+?)(Attack|Crit|Death|Ouch|Happy|Unhappy|Select|Injured)\d+$', nid)
            if m: kinds[m.group(2)] += 1
        print('voice clips by kind:', dict(kinds))
        print('Eirika clips:', {k: len(voices.get_clips('Eirika', k)) for k in ('Attack','Crit','Death','Ouch','Happy','Unhappy','Select','Injured')})
        print('hooks:', hasattr(item_system, 'modify_crit_addition'), hasattr(skill_system, 'modify_crit_addition'))
        h = self.start_harness(); h.click_through_events = True
        h.start_level('0')
        for attempt in range(60):
            try: h.run_until_state('free', max_frames=1500); break
            except AssertionError:
                if h.state == 'player_choice': h.press('SELECT'); h.step(5)
        game = h.game
        st = sound.get_sound_thread()
        with patch.object(st, 'play_sfx', side_effect=lambda nid, *a, **k: played.append(nid)):
            before = len(played)
            h.run_event('happy_chatter;Eirika\nunhappy_chatter;Seth\nselection_voice;Eirika\nselection_voice_injured;Eirika')
            print('event clips played:', played[before:])
            import app.engine.config as cf
            cf.SETTINGS['dialogue_voices'] = 0
            before = len(played)
            h.run_event('happy_chatter;Eirika\nunhappy_chatter;Seth')
            print('with dialogue voices off:', played[before:])
            cf.SETTINGS['dialogue_voices'] = 1
            print('combat Attack/Crit/Death/Ouch:', [voices.play('Eirika', k) for k in ('Attack','Crit','Death','Ouch')])
            cf.SETTINGS['combat_voices'] = 0
            print('combat voices off:', voices.play('Eirika', 'Attack'))
            cf.SETTINGS['combat_voices'] = 1
        e = game.get_unit('Eirika')
        print('assist divisor Eirika:', combat_calcs.assist_damage_divisor(e))
        e.tags  # noqa
        # skills using modify_crit_addition
        users = [s.nid for s in DB.skills if any(hasattr(c, 'modify_crit_addition') for c in s.components)]
        print('skills defining modify_crit_addition:', len(users), users[:5])
        if users:
            from app.engine import item_funcs, action
            w = e.get_weapon()
            base = skill_system.modify_crit_addition(e, w)
            action.do(action.AddSkill(e, users[0]))
            print('crit addition before/after adding', users[0], ':', base, skill_system.modify_crit_addition(e, w))
        # anim commands restored
        n = 0
        for anim in RESOURCES.combat_anims:
            for wa in anim.weapon_anims:
                for pose in wa.poses:
                    for cmd in pose.timeline:
                        if cmd.nid in ('attack_voice', 'crit_voice'): n += 1
        print('attack_voice/crit_voice commands in loaded anims:', n)
t = T()
try: t.setUp(); t.runTest()
except Exception: traceback.print_exc()
finally:
    try: t.tearDown(); t.doCleanups()
    except Exception: pass
print('--- logged'); 
for (lvl, msg), n in errs.most_common(15): print(n, lvl, msg)
