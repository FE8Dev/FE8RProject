import os, sys, logging, traceback, collections
sys.path.insert(0, os.getcwd())
OUT = sys.argv[1]
from app.engine.codegen import source_generator
source_generator.generate_all()
from app.tests.engine_harness import EngineTestCase
import pygame
errs = collections.Counter()
class H(logging.Handler):
    def emit(self, r): errs[(r.levelname, r.getMessage()[:160])] += 1
logging.getLogger().addHandler(H(logging.WARNING))
shots = []
def shot(h, name):
    h.step(2); pygame.image.save(h.surf, '%s/%s.png' % (OUT, name)); shots.append(name)
class T(EngineTestCase):
    project = 'FE8R.ltproj'
    def runTest(self):
        from app.data.database.database import DB
        h = self.start_harness(); h.click_through_events = True
        h.start_level('0')
        for attempt in range(60):
            try: h.run_until_state('free', max_frames=1500); break
            except AssertionError:
                if h.state == 'player_choice': h.press('SELECT'); h.step(5)
        h.click_through_events = False
        game = h.game; errs.clear()
        e = game.get_unit('Eirika')
        game.get_party().money = 20000 if hasattr(game.get_party(), 'money') else 0
        print('money', game.get_money(), 'items', [i.nid for i in e.items])
        # ---- shop
        h.start_event('shop;Eirika;Lava_Dagger,Heat_Sword,Gust_Dagger,Mend,Bolting,Hero_Crest,Elixir,Vulnerary;vendor')
        h.run_until_state('shop', max_frames=400); h.step(60)
        st = game.state.current_state()
        shot(h, 'shop_1_open')
        for i in range(6):
            h.press('SELECT'); h.step(20)
            if st.state == 'choice': break
        shot(h, 'shop_2_choice_buy'); print(' state', st.state)
        h.press('RIGHT'); h.step(20); shot(h, 'shop_3_choice_sell')
        h.press('LEFT'); h.step(20)
        h.press('SELECT'); h.step(40); print(' state', st.state); shot(h, 'shop_4_buy_list')
        h.press('RIGHT'); h.step(30); shot(h, 'shop_5_buy_next_page')
        h.press('LEFT'); h.step(30)
        h.press('INFO'); h.step(40); shot(h, 'shop_6_buy_info'); h.press('INFO'); h.step(10)
        item = st.buy_menu.get_current(); before = game.get_money(); n_items = len(e.items)
        h.press('SELECT'); h.step(60); print(' state', st.state); shot(h, 'shop_7_buy_confirm')
        for i in range(4):
            if st.state != 'buy_confirm': break
            h.press('SELECT'); h.step(40)
        print(' bought', item.nid if item else None, 'money', before, '->', game.get_money(), 'items', n_items, '->', len(e.items), 'state', st.state)
        shot(h, 'shop_8_after_buy')
        h.press('BACK'); h.step(30); h.press('RIGHT'); h.step(10); h.press('SELECT'); h.step(40); print(' state', st.state); shot(h, 'shop_9_sell_list')
        for i in range(8):
            if game.state.current() != 'shop': break
            h.press('BACK'); h.step(40)
        h.step(60); print(' after leaving, state =', game.state.current())
        # ---- promotion
        options = {u.nid: DB.classes.get(u.klass).turns_into for u in game.units if u.team == 'player'}
        print('promo options', options)
        cand = [n for n, o in options.items() if len(o) > 1] or [n for n, o in options.items() if o]
        if cand:
            h.start_event('promote;%s' % cand[0])
            for i in range(400):
                h.step(1)
                if game.state.current() in ('promotion_choice', 'promotion'): break
            print(' promo state', game.state.current())
            if game.state.current() == 'promotion_choice':
                h.step(60); shot(h, 'promo_1_choice')
                ps = game.state.current_state()
                print(' skills per option', [[s.nid for s in x] for x in ps.skills])
                h.press('DOWN'); h.step(40); shot(h, 'promo_2_second_option')
                h.press('INFO'); h.step(45); shot(h, 'promo_3_info')
                h.press('RIGHT'); h.step(45); shot(h, 'promo_4_info_skill')
                h.press('BACK'); h.step(20)
                h.press('SELECT'); h.step(20); shot(h, 'promo_5_confirm')
t = T()
try: t.setUp(); t.runTest()
except Exception: traceback.print_exc()
finally:
    try: t.tearDown(); t.doCleanups()
    except Exception: pass
print('--- logged after reaching free')
for (lvl, msg), n in errs.most_common(15): print(n, lvl, msg)
cols = 4; rows = (len(shots) + cols - 1) // cols
sheet = pygame.Surface((480 * cols, 320 * rows))
for i, n in enumerate(shots):
    sheet.blit(pygame.transform.scale(pygame.image.load('%s/%s.png' % (OUT, n)), (480, 320)), ((i % cols) * 480, (i // cols) * 320))
pygame.image.save(sheet, OUT + '/shop_promo_sheet.png'); print(shots)
