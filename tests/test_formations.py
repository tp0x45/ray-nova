"""Formation profiles, actual spawning, tracking and scoring regression tests."""
import math
import unittest
from config import Difficulty, PlayerMode, FIXED_DT, DECK_TOP_Y, DECK_BOTTOM_Y
from entities import Projectile
import formations as f
from test_core import game, overload, tick
from entities import PlayerInput
from simulation import GamePhase

class FormationTests(unittest.TestCase):
    def test_all_profiles_are_reachable_and_slots_distinct(self):
        self.assertEqual(set(f.pattern_for(sector,w) for sector in range(1,9) for w in range(1,11)),set(f.PROFILES))
        for name,profile in f.PROFILES.items():
            self.assertEqual(len(f.slots(name)),5)
            for requested in (0,375,1000):
                center=f.center_y(name,requested)
                for x,y,phase in f.slots(name):
                    self.assertGreaterEqual(center+y-profile.amplitude,DECK_TOP_Y+28)
                    self.assertLessEqual(center+y+profile.amplitude,DECK_BOTTOM_Y-28)
            for i,(x,y,_) in enumerate(f.slots(name)):
                for xx,yy,_ in f.slots(name)[i+1:]:
                    self.assertTrue(abs(x-xx)>=50 or abs(y-yy)>=42)

    def test_spawns_both_directions_and_correct_health(self):
        for sector in range(1,9):
            for direction in (-1,1):
                sim=game();sim.active_account.level_idx=sector-1;sim._load_current_account_stage()
                sim.players[0].facing=direction
                sim.wave_timer=0;sim._update_spawners(FIXED_DT,1280)
                name=f.pattern_for(sector,1);p=f.PROFILES[name]
                self.assertEqual(len(sim.enemies),5)
                for e in sim.enemies:
                    self.assertEqual((e.kind,e.hp,e.pattern,e.wave_id),(p.kind,p.hp,name,1))
                    self.assertAlmostEqual(e.vx,-direction*205*sim.diff_params.enemy_speed_mult*p.speed)
                    self.assertTrue((e.x-640)*direction>0)
                sim.wave_timer=0;sim._update_spawners(FIXED_DT,1280)
                sim.wave_timer=0;sim._update_spawners(FIXED_DT,1280)
                self.assertEqual(len(sim.enemies),10)

    def test_projectile_patterns_and_speed(self):
        for name in f.PROFILES:
            vectors=f.shot_vectors(name,0,0,100,0,300,200,255)
            self.assertEqual(len(vectors),2 if name=='column' else 1)
            for vx,vy in vectors: self.assertAlmostEqual(math.hypot(vx,vy),255)
            if name=='column': self.assertAlmostEqual(vectors[0][1],-vectors[1][1])
            elif name=='sweep': self.assertAlmostEqual(vectors[0][1],0)
            else: self.assertGreater(vectors[0][1],0)

    def test_actual_tracking_and_fire_cadence(self):
        sim=game();sim.wave_counter=1;sim.wave_timer=0;sim._update_spawners(FIXED_DT,1280)
        e=sim.enemies[0];sim.enemies=[e];p=sim.players[0]
        e.x=700;e.base_y=375;e.y=375;e.fire_timer=0;p.x=400;p.y=500;p.vx=200
        sim._update_enemies(FIXED_DT,1280)
        self.assertEqual(e.pattern,'wedge');self.assertGreater(e.base_y,375)
        self.assertLessEqual(e.base_y-375,f.PROFILES['wedge'].tracking*FIXED_DT+1e-8)
        self.assertEqual(len(sim.projectiles),1)
        self.assertAlmostEqual(e.fire_timer,sim.diff_params.enemy_fire_interval*.95)
        e.pattern='column';e.fire_timer=0;sim.projectiles=[];sim._update_enemies(FIXED_DT,1280)
        self.assertEqual(len(sim.projectiles),2)
        e.x=1400;e.fire_timer=0;sim.projectiles=[];sim._update_enemies(FIXED_DT,1280)
        self.assertFalse(sim.projectiles)

    def test_wave_wipe_once_and_combo_compatible(self):
        sim=game();sim.wave_timer=0;sim._update_spawners(FIXED_DT,1280)
        sim.level.walls=[];sim.level.surface_targets=[];sim.camera_x=0
        for i,e in enumerate(sim.enemies):e.x=400+i*100;e.y=375
        for e in list(sim.enemies):
            sim.projectiles=[Projectile(e.x,e.y,0,0,True)]
            sim._update_projectiles(FIXED_DT,1280)
        self.assertEqual(sim.waves_cleared,1);self.assertEqual(sim.players[0].combo_chain,5)
        self.assertEqual(sim.wave_kills[1],5)
        self.assertEqual(sim.active_account.score,150*(1+1+2+2+3)+500)
        sim._update_projectiles(FIXED_DT,1280);self.assertEqual(sim.waves_cleared,1)

    def test_final_sector_coop_and_loop(self):
        for diff in Difficulty:
            sim=game(PlayerMode.TWO_COOP,diff);sim.active_account.level_idx=7;sim._load_current_account_stage();sim.phase=GamePhase.PLAYING
            overload(sim);self.assertEqual(sim.escape_direction,1)
            tick(sim,PlayerInput(right=True),PlayerInput(right=True),n=271)
            self.assertEqual(sim.phase,GamePhase.STAGE_CLEAR)
            sim.advance_after_stage_clear();self.assertEqual((sim.level.sector,sim.active_account.loop_count),(1,2))
