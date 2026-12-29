"""Mesh geometry and EMP contracts without SDL."""
import math
import unittest
import arcade
import volumetric as v
from entities import WallBlock, EnemyFighter, Projectile, HomingMine, PlayerInput
from config import FIXED_DT, PlayerMode, ViewProjectionMode
from projection import create_projection
from test_core import game, land

class VolumetricTests(unittest.TestCase):
    def test_wall_height_visual_only(self):
        sim=game()
        for w in sim.level.walls:
            original=(w.x,w.y,w.w,w.h,w.z_height)
            self.assertGreater(v.wall_height(w),w.z_height)
            self.assertEqual((w.x,w.y,w.w,w.h,w.z_height),original)
        self.assertEqual(v.wall_height(WallBlock(0,0,20,20,40)),68)

    def test_mesh_distinct_and_finite(self):
        meshes=[v.craft_mesh(k,(90,200,250),(220,230,240)) for k in ('ray','scout','interceptor','drone')]
        self.assertEqual(len({tuple((pts,c) for pts,c in m) for m in meshes}),4)
        for m in meshes:
            self.assertGreater(len(m),20)
            self.assertTrue(all(math.isfinite(n) for pts,c in m for p in pts for n in p))
            self.assertGreater(max(p[2] for pts,c in m for p in pts)-min(p[2] for pts,c in m for p in pts),10)
            self.assertTrue(any(sum(a*b for a,b in zip(v._normal(pts),v.VIEW))>0 for pts,c in m))

    def test_yaw_and_roll(self):
        m=v.craft_mesh('ray',(90,200,250),(220,230,240)); rev=v.transform(m,math.pi)
        for (a,_),(b,_) in zip(m,rev):
            for (x,y,z),(xx,yy,zz) in zip(a,b):
                self.assertAlmostEqual(x,-xx);self.assertAlmostEqual(y,-yy);self.assertAlmostEqual(z,zz)
        self.assertNotEqual(m,v.transform(m,roll=1.2))
        proj=create_projection(ViewProjectionMode.OBLIQUE_3D,1280,720)
        self.assertNotEqual(proj.world_to_screen(200,375,0,0),proj.world_to_screen(200,375,15,0))

    def test_capsules_rotate_with_constant_radius(self):
        m=v.capsule_mesh(arcade.COLORS['emp'],0); rotated=v.capsule_mesh(arcade.COLORS['emp'],.7)
        self.assertNotEqual(m,rotated)
        for (a,_),(b,_) in zip(m,rotated):
            for (x,y,z),(xx,yy,zz) in zip(a,b):
                self.assertAlmostEqual(math.hypot(x,y),math.hypot(xx,yy));self.assertEqual(z,zz)

    def test_emp_feedback_range_and_jam(self):
        sim=game();p=sim.players[0];x,y=p.x,p.y
        def enemy(dx,timer): return EnemyFighter(x+dx,y,0,y,0,0,0,1,timer)
        near=enemy(250,.1);far=enemy(251,.1);slow=enemy(100,3.0)
        sim.enemies=[near,far,slow];sim.projectiles=[Projectile(x+250,y,0,0,False),Projectile(x+251,y,0,0,False),Projectile(x,y,0,0,True)]
        sim.mines=[HomingMine(x,y),HomingMine(x+300,y)];sim.powerups=[arcade.PowerUp(x,y,'emp')]
        rng=sim.rng.getstate();sim._update_powerups(FIXED_DT)
        self.assertEqual(sim.rng.getstate(),rng);self.assertEqual(near.fire_timer,2.);self.assertEqual(far.fire_timer,.1);self.assertEqual(slow.fire_timer,3.)
        self.assertEqual(len(sim.enemies),3);self.assertEqual(len(sim.projectiles),2);self.assertEqual(len(sim.mines),1)
        self.assertEqual(len(sim.emp_pulses[0].cleared),2);self.assertEqual(sim.emp_pulses[0].jammed,2)
        self.assertIn('pickup_emp',sim.consume_sounds());self.assertIn('EMP: 2 CLEAR / 2 JAM',[f.text for f in sim.floating_texts]);self.assertEqual(sim.active_account.score,0)

    def test_jammed_fighter_cannot_fire_early(self):
        sim=game();p=sim.players[0];p.invuln_timer=5.;e=EnemyFighter(p.x+150,p.y,0,p.y,0,0,0,1,0)
        sim.enemies=[e];sim.powerups=[arcade.PowerUp(p.x,p.y,'emp')];sim._update_powerups(FIXED_DT)
        for _ in range(119):sim._update_enemies(FIXED_DT,1280)
        self.assertFalse(sim.projectiles)
        for _ in range(2):sim._update_enemies(FIXED_DT,1280)
        self.assertTrue(sim.projectiles)

    def test_pulse_expiry_and_stage_reset(self):
        sim=game();p=sim.players[0];sim.powerups=[arcade.PowerUp(p.x,p.y,'emp')];sim._update_powerups(FIXED_DT)
        self.assertTrue(sim.emp_pulses)
        sim.phase=sim.phase.TITLE
        for _ in range(30):sim.step(FIXED_DT,PlayerInput(),PlayerInput(),1280)
        self.assertFalse(sim.emp_pulses)
        sim.emp_pulses.append(arcade.EmpPulse(0,0,(),0));sim._reset_stage_entities();self.assertFalse(sim.emp_pulses)
        sim=game();sim.emp_pulses.append(arcade.EmpPulse(0,0,(),0));land(sim);self.assertFalse(sim.emp_pulses)

    def test_coop_pickup_uses_collector_center(self):
        sim=game(PlayerMode.TWO_COOP);p1,p2=sim.players;p1.x=200;p2.x=800
        sim.projectiles=[Projectile(p1.x,p1.y,0,0,False),Projectile(p2.x,p2.y,0,0,False)]
        sim.powerups=[arcade.PowerUp(p2.x,p2.y,'emp')];sim._update_powerups(FIXED_DT)
        self.assertEqual(sim.projectiles[0].x,p1.x);self.assertEqual(sim.emp_pulses[0].x,p2.x)
