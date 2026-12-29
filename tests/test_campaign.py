"""Mission and expanded campaign regression checks (no pygame required)."""
import unittest
from config import Difficulty, PlayerMode, ESCAPE_SECONDS, FIXED_DT, DECK_TOP_Y, DECK_BOTTOM_Y
from mission import reactor_accuracy, reactor_bonus, rating, landing_altitude, takeoff_altitude
from structures import prism_faces, box, ring
from loader import load_level
from entities import PlayerInput
from simulation import GamePhase
from test_core import LEVELS, game, tick, land, overload

class CampaignTests(unittest.TestCase):
    def test_new_sector_geometry(self):
        self.assertEqual([load_level(p).sector for p in LEVELS],list(range(1,9)))
        for path in LEVELS[4:]:
            lv=load_level(path)
            self.assertGreaterEqual(len(lv.surface_targets),17)
            self.assertGreater(lv.runway_w,0)
            self.assertGreaterEqual(lv.runway_x,80)
            self.assertLess(lv.runway_x+lv.runway_w,lv.deck_length-80)
            for t in lv.surface_targets:
                self.assertTrue(80<t.x<lv.deck_length-80 and DECK_TOP_Y+26<t.y<DECK_BOTTOM_Y-26)
                self.assertFalse(any(w.x-27<t.x<w.x+w.w+27 and w.y-27<t.y<w.y+w.h+27 for w in lv.walls))
            for w in lv.walls:
                self.assertFalse(w.x<lv.runway_x+lv.runway_w and w.x+w.w>lv.runway_x and w.y<lv.runway_y+lv.runway_h/2 and w.y+w.h>lv.runway_y-lv.runway_h/2)
            # At each wall interval, there must be at least one ordinary flight lane.
            for x in sorted({w.x+1 for w in lv.walls}|{w.x+w.w-1 for w in lv.walls}):
                self.assertTrue(any(not any(w.x-25<=x<=w.x+w.w+25 and w.y-18<=y<=w.y+w.h+18 for w in lv.walls) for y in range(146,605,4)))
    def test_left_escape_coop(self):
        sim=game(PlayerMode.TWO_COOP);sim.active_account.level_idx=4;sim._load_current_account_stage();sim.phase=GamePhase.PLAYING
        overload(sim);self.assertEqual(sim.escape_direction,-1)
        tick(sim,PlayerInput(left=True),PlayerInput(left=True),n=271)
        self.assertEqual(sim.phase,GamePhase.STAGE_CLEAR)
        self.assertTrue(all(p.escaped for p in sim.players))
    def test_left_escape_wrong_direction(self):
        sim=game();sim.active_account.level_idx=4;sim._load_current_account_stage();sim.phase=GamePhase.PLAYING
        overload(sim);lives=sim.active_account.lives
        tick(sim,PlayerInput(right=True),n=280)
        self.assertEqual(sim.phase,GamePhase.BRIEFING);self.assertEqual(sim.active_account.lives,lives-1)
    def test_bonus_and_feedback(self):
        self.assertEqual([reactor_bonus(reactor_accuracy(x)) for x in (0,.25,.5,.75,1)],[1000,5500,10000,5500,1000])
        sim=game();land(sim);self.assertIn('touchdown',sim.consume_radio());tick(sim,n=40)
        sim.reactor_cursor=.5;tick(sim,PlayerInput(fire=True))
        self.assertEqual((sim.reactor_result,sim.reactor_bonus,sim.reactor_precision),('PERFECT',10000,1.))
        self.assertEqual(sim.active_account.score,0)
        tick(sim,PlayerInput(right=True),n=270);self.assertEqual(sim.active_account.score,10000);self.assertEqual(sim.reactor_awarded,10000)
        tick(sim,n=60);self.assertGreater(sim.stage_clear_age,.85);self.assertEqual(sim.active_account.score,10000)
    def test_timeout_feedback(self):
        sim=game();land(sim);tick(sim,PlayerInput(fire=True),n=460)
        self.assertEqual((sim.reactor_result,sim.reactor_bonus),('TIMEOUT',1000))
    def test_loop_after_eight(self):
        sim=game();sim.active_account.level_idx=7;sim._load_current_account_stage();sim.phase=GamePhase.PLAYING;overload(sim)
        tick(sim,PlayerInput(right=True),n=271);self.assertEqual(sim.phase,GamePhase.STAGE_CLEAR)
        sim.advance_after_stage_clear();self.assertEqual((sim.level.sector,sim.active_account.loop_count),(1,2))
    def test_mesh_and_visual_altitude(self):
        for fp in (box(0,0,48,42),ring(0,0,15)):
            sides,top=prism_faces(fp,7,45)
            self.assertGreaterEqual(len(sides),2);self.assertTrue(all(z==45 for x,y,z in top))
            self.assertTrue(all(len(face)==4 and {v[2] for v in face}=={7,45} for face in sides))
        self.assertEqual((landing_altitude(.5),landing_altitude(0)),(26,3))
        self.assertAlmostEqual(takeoff_altitude(ESCAPE_SECONDS),3)
        self.assertAlmostEqual(takeoff_altitude(ESCAPE_SECONDS-.5),26)
