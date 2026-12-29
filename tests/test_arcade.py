import unittest
import arcade
from config import PlayerMode, FIXED_DT
from entities import Projectile, HomingMine, PlayerInput
from test_core import game, tick, land

class ArcadeTests(unittest.TestCase):
    def test_combo_cap_and_scoring(self):
        sim=game(); p=sim.players[0]
        got=[sim._combat_kill(100,1,300,300) for _ in range(12)]
        self.assertEqual(got,[100,100,200,200,300,300,400,400,500,500,500,500])
        self.assertEqual(p.combo_chain,12)
        self.assertEqual(sim.active_account.score,sum(got))
        self.assertLessEqual(len(sim.powerups),3)

    def test_combo_timeout_and_hit(self):
        sim=game(); p=sim.players[0]; sim.level.walls=[]
        sim._combat_kill(100,1,p.x,p.y);sim._combat_kill(100,1,p.x,p.y)
        tick(sim,n=155);self.assertEqual(p.combo_chain,0)
        sim._combat_kill(100,1,p.x,p.y);p.invuln_timer=0
        sim._damage_player(p);self.assertEqual(p.combo_chain,0)

    def test_drop_order_and_wall_clearance(self):
        sim=game(); p=sim.players[0]
        for i in range(12): sim._combat_kill(100,1,p.x,p.y)
        self.assertEqual([u.kind for u in sim.powerups],list(arcade.KINDS))
        for u in sim.powerups:
            self.assertFalse(any(sim._aabb_overlap(u.x-42,u.y-35,84,70,w.x,w.y,w.w,w.h) for w in sim.level.walls))

    def test_shield_and_full_shield(self):
        sim=game();p=sim.players[0];p.shield=1
        for expected in (2,3,3):
            sim.powerups=[arcade.PowerUp(p.x,p.y,'shield')];sim._update_powerups(FIXED_DT)
            self.assertEqual(p.shield,expected);self.assertFalse(sim.powerups)
        self.assertEqual(sim.active_account.score,150)

    def test_rapid_fire_and_expiration(self):
        sim=game();p=sim.players[0];sim.level.walls=[]
        sim.powerups=[arcade.PowerUp(p.x,p.y,'rapid')];sim._update_powerups(FIXED_DT)
        self.assertEqual(p.rapid_timer,8.)
        p.fire_cooldown=0;sim._update_player(FIXED_DT,p,PlayerInput(fire=True),False)
        self.assertEqual(p.fire_cooldown,arcade.RAPID_INTERVAL)
        p.rapid_timer=.01;p.fire_cooldown=0;sim._update_player(FIXED_DT,p,PlayerInput(fire=True),False)
        self.assertEqual(p.rapid_timer,0);self.assertEqual(p.fire_cooldown,.13)

    def test_emp_local_and_no_points(self):
        sim=game();p=sim.players[0];x,y=p.x,p.y
        sim.projectiles=[Projectile(x,y,1,0,False),Projectile(x+300,y,1,0,False),Projectile(x,y,1,0,True)]
        sim.mines=[HomingMine(x,y),HomingMine(x+300,y)]
        sim.powerups=[arcade.PowerUp(x,y,'emp')];sim._update_powerups(FIXED_DT)
        self.assertEqual(len(sim.projectiles),2);self.assertEqual(len(sim.mines),1)
        self.assertEqual(sim.active_account.score,0)

    def test_coop_pickup_and_combo_ownership(self):
        sim=game(PlayerMode.TWO_COOP);p1,p2=sim.players
        p1.x=p2.x=500;p1.y=p2.y=375
        sim.powerups=[arcade.PowerUp(500,375,'rapid')];sim._update_powerups(FIXED_DT)
        self.assertEqual(p1.rapid_timer,8);self.assertEqual(p2.rapid_timer,0)
        for _ in range(3): sim._combat_kill(100,2,500,375)
        self.assertEqual(sim.accounts[1].score,400);self.assertEqual(sim.accounts[0].score,0)
        self.assertEqual(p1.combo_chain,0)

    def test_near_miss_once_and_no_invulnerable_reward(self):
        sim=game();p=sim.players[0];p.invuln_timer=0
        q=Projectile(p.x,p.y+p.half_width+5,0,100,False)
        sim._check_near_miss(q);q.y+=60;sim._check_near_miss(q)
        self.assertEqual(sim.active_account.score,100)
        p.near_cooldown=0;q.y=p.y+p.half_width+5;sim._check_near_miss(q);q.y+=60;sim._check_near_miss(q)
        self.assertEqual(sim.active_account.score,100)
        p.invuln_timer=1;q2=Projectile(p.x,p.y+p.half_width+5,0,100,False)
        sim._check_near_miss(q2);q2.y+=60;p.invuln_timer=0;sim._check_near_miss(q2)
        self.assertEqual(sim.active_account.score,100)

    def test_near_miss_collision_not_awarded(self):
        sim=game();p=sim.players[0];p.invuln_timer=0
        q=Projectile(p.x,p.y+p.half_width+5,0,-600,False)
        sim._check_near_miss(q);sim.projectiles=[q];sim._update_projectiles(FIXED_DT,1280)
        self.assertEqual(sim.active_account.score,0);self.assertEqual(p.shield,p.max_shield-1)

    def test_landing_clears_arcade_state(self):
        sim=game();p=sim.players[0];p.combo_chain=3;p.combo_timer=2;p.rapid_timer=8
        sim.powerups=[arcade.PowerUp(p.x,p.y,'emp')];land(sim)
        self.assertEqual(p.combo_chain,0);self.assertEqual(p.rapid_timer,0);self.assertFalse(sim.powerups)

    def test_expired_pickup_and_dead_pilot(self):
        sim=game();p=sim.players[0];p.alive=False
        sim.powerups=[arcade.PowerUp(p.x,p.y,'rapid',.01),arcade.PowerUp(p.x,p.y,'shield')]
        sim._update_powerups(FIXED_DT);self.assertEqual(len(sim.powerups),1);self.assertEqual(p.rapid_timer,0)

    def test_real_projectile_kill_triggers_combo(self):
        sim=game();p=sim.players[0];sim.level.walls=[]
        targets=sim.level.surface_targets[:4]
        for t in targets:
            t.hp=1; t.alive=True
            sim.projectiles=[Projectile(t.x,t.y,0,0,True,owner_id=p.player_id)]
            sim.camera_x=max(0,t.x-300)
            sim._update_projectiles(FIXED_DT,1280)
        self.assertTrue(all(not t.alive for t in targets))
        self.assertEqual(p.combo_chain,4);self.assertEqual(len(sim.powerups),1)

    def test_score_popup_preserves_extra_life(self):
        sim=game(); p=sim.players[0];p.combo_chain=2;p.combo_timer=1
        sim.active_account.score=sim.active_account.next_extra_life-100
        sim._combat_kill(100,1,p.x,p.y)
        self.assertIn('+200 x2',[t.text for t in sim.floating_texts])
        self.assertTrue(any('1UP' in t.text for t in sim.floating_texts))
