import unittest
import tempfile
from pathlib import Path
from arcade_frontend import (score_table, qualifies, insert_score, initials, InitialsEditor,
                             pad_input, merge_input, candidates, AttractDemo, DEMO_SECONDS)
from config import Difficulty, PlayerMode, FIXED_DT
from entities import PlayerInput
from persistence import load_data, save_data, best_score
from simulation import Simulation, GamePhase

LEVELS = sorted((Path(__file__).resolve().parents[1]/'levels').glob('*.json'))


def row(score=100, pilot=1):
    return dict(score=score,pilot=pilot,difficulty='MEDIUM',mode=PlayerMode.ONE_PLAYER.value)


class FrontendTests(unittest.TestCase):
    def test_table_limit_order_and_ties(self):
        rows=[]
        for i in range(20): rows=insert_score(rows,row(i*100),'ABC')
        self.assertEqual(len(rows),10)
        self.assertEqual([r['score'] for r in rows],list(range(1900,900,-100)))
        self.assertFalse(qualifies(rows,1000))
        self.assertTrue(qualifies(rows,1001))
        self.assertEqual(insert_score(rows,row(1000),'NEW'),rows)

    def test_bad_records(self):
        self.assertEqual(score_table(None),[])
        self.assertEqual(score_table([None,{},row(-5),row(True),dict(row(),difficulty='UNKNOWN'),row(12,3)]),[])
        self.assertEqual(initials('r!aY7'),'RAY')
        self.assertEqual(initials('x'),'XAA')

    def test_editor(self):
        e=InitialsEditor();e.set_char('r');e.set_char('a');e.set_char('y')
        self.assertEqual((e.name,e.cursor),('RAY',0))
        e.move(-1);e.cycle(1);self.assertEqual(e.name,'RAZ')
        e.cycle(1);self.assertEqual(e.name,'RA0')
        e.set_char('!');self.assertEqual(e.name,'RA0')

    def test_storage_migration_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'save.json';save_data({'high_score':5000,'settings':{'audio':'OFF'}},p)
            old=load_data(p);self.assertEqual(best_score(old),5000);self.assertEqual(score_table(old.get('scores')),[])
            data=dict(old,scores=insert_score([],row(200),'ABC'),legacy_best=best_score(old))
            self.assertTrue(save_data(data,p));self.assertEqual(load_data(p),data)

    def test_pad_deadzone_merge(self):
        self.assertEqual(pad_input(.1,-.2),PlayerInput())
        p=pad_input(.8,-.8,(0,0),True,True)
        self.assertTrue(p.right and p.up and p.fire and p.roll)
        p=merge_input(p,PlayerInput(left=True,down=True))
        self.assertFalse(p.left or p.right or p.up or p.down);self.assertTrue(p.fire and p.roll)
        self.assertTrue(pad_input(hat=(-1,1)).left)

    def test_two_pilot_candidates(self):
        s=Simulation(LEVELS);s.start_new_game(Difficulty.HARD,PlayerMode.TWO_COOP)
        s.accounts[0].score=500;s.accounts[1].score=1000
        self.assertEqual([r['pilot'] for r in candidates(s)],[2,1]);self.assertEqual(candidates(s)[0]['difficulty'],'HARD')
        s.player_mode=PlayerMode.ONE_PLAYER;self.assertEqual(len(candidates(s)),1)

    def test_demo_isolated_and_bounded(self):
        s=Simulation(LEVELS);s.high_score=12345;s.accounts[0].score=234
        demo=AttractDemo(LEVELS)
        for _ in range(int(DEMO_SECONDS/FIXED_DT)+2):
            if demo.finished: break
            demo.step(FIXED_DT,1280)
        self.assertTrue(demo.finished);self.assertGreater(demo.age,1)
        self.assertEqual((s.phase,s.high_score,s.accounts[0].score),(GamePhase.TITLE,12345,234))
        self.assertFalse(demo.sim.sound_events or demo.sim.radio_events)

    def test_restart_preserves_best_resets_run(self):
        s=Simulation(LEVELS);s.start_new_game(Difficulty.HARD,PlayerMode.TWO_COOP);s.high_score=12345
        s.accounts[0].score=500;s.active_account.level_idx=4;s.phase=GamePhase.GAME_OVER
        s.start_new_game(Difficulty.HARD,PlayerMode.TWO_COOP)
        self.assertEqual((s.phase,s.high_score,s.active_account.level_idx,s.accounts[0].score),(GamePhase.BRIEFING,12345,0,0))
        self.assertEqual(len(s.players),2)


try:
    import pygame
except ImportError: pygame=None

@unittest.skipIf(pygame is None,'pygame-ce unavailable')
class FrontendSDLTests(unittest.TestCase):
    def test_overlays_and_pad_no_device(self):
        import os
        os.environ.setdefault('SDL_VIDEODRIVER','dummy');os.environ.setdefault('SDL_AUDIODRIVER','dummy')
        from renderer import Renderer
        from gamepad import Gamepads
        pygame.init()
        try:
            pads=Gamepads();self.assertEqual(len(pads.poll()[0]),2)
            for size in [(640,400),(1280,720)]:
                r=Renderer(pygame.Surface(size));r.draw_scores(insert_score([],row(12345),'ABC'),12345)
                r.draw_initials(row(12345),InitialsEditor());r.draw_attract()
        finally: pygame.quit()
