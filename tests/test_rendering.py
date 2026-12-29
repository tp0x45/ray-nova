"""Pixel-level smoke checks; run with pygame-ce installed (CI or local)."""
import os
import unittest
from types import SimpleNamespace
os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
try:
    import pygame
except ImportError:
    pygame = None


@unittest.skipIf(pygame is None, 'pygame-ce unavailable')
class RenderingTests(unittest.TestCase):
    def test_projectile_is_narrow_beam_not_halo(self):
        from renderer import Renderer
        from config import ViewProjectionMode
        from entities import Projectile
        pygame.init()
        try:
            for mode in ViewProjectionMode:
                screen = pygame.Surface((1280, 720))
                renderer = Renderer(screen, mode)
                for owner in (1, 2):
                    screen.fill((0, 0, 0))
                    bolt = Projectile(640, 375, 800, 0, True, owner_id=owner)
                    sim = SimpleNamespace(particles=[], projectiles=[bolt], camera_x=0)
                    renderer._draw_projectiles_and_particles(sim, 0, 0)
                    x, y = renderer.proj.world_to_screen(bolt.x, bolt.y, 20, 0)
                    region = screen.subsurface(pygame.Rect(int(x)-25, int(y)-25, 50, 50))
                    pixels = [(i,j) for i in range(50) for j in range(50) if region.get_at((i,j))[:3] != (0,0,0)]
                    self.assertTrue(pixels)
                    self.assertLessEqual(max(j for i,j in pixels)-min(j for i,j in pixels)+1, 4)
                    self.assertGreaterEqual(max(i for i,j in pixels)-min(i for i,j in pixels)+1, 30)
        finally:
            pygame.quit()

    def test_installations_and_mission_screens(self):
        from pathlib import Path
        from config import ALL_DISPLAY_MODES, AudioMode, Difficulty, PlayerMode, ViewProjectionMode
        from simulation import Simulation, GamePhase
        from renderer import Renderer
        from entities import PlayerInput
        from test_core import land, tick, overload
        pygame.init()
        try:
            levels=sorted((Path(__file__).resolve().parents[1]/'levels').glob('*.json'))
            for size in [(640,400),(1280,720)]:
                for mode in ViewProjectionMode:
                    surf=pygame.Surface(size); renderer=Renderer(surf,mode)
                    sim=Simulation(levels);sim.start_new_game(Difficulty.MEDIUM,PlayerMode.ONE_PLAYER)
                    for idx in range(len(levels)):
                        sim.active_account.level_idx=idx;sim._load_current_account_stage();sim.phase=GamePhase.PLAYING
                        sim.camera_x=max(0.,sim.level.surface_targets[0].x-200.)
                        renderer.render(sim,0,ALL_DISPLAY_MODES,False,AudioMode.OFF)
                    sim.active_account.level_idx=4;sim._load_current_account_stage();sim.phase=GamePhase.PLAYING
                    land(sim);renderer.render(sim,0,ALL_DISPLAY_MODES,False,AudioMode.OFF)
                    tick(sim,n=40);renderer.render(sim,0,ALL_DISPLAY_MODES,False,AudioMode.OFF)
                    tick(sim,PlayerInput(fire=True));renderer.render(sim,0,ALL_DISPLAY_MODES,False,AudioMode.OFF)
                    tick(sim,PlayerInput(left=True),n=270);self.assertEqual(sim.phase,GamePhase.STAGE_CLEAR)
                    tick(sim,n=60);renderer.render(sim,0,ALL_DISPLAY_MODES,False,AudioMode.OFF)
        finally: pygame.quit()

    def test_arcade_capsules_and_hud_both_views(self):
        import arcade
        from test_core import game
        from config import ViewProjectionMode, ALL_DISPLAY_MODES, AudioMode
        from renderer import Renderer
        pygame.init()
        try:
            for size in ((640,400),(1280,720)):
                for mode in ViewProjectionMode:
                    surf=pygame.Surface(size); r=Renderer(surf,mode); sim=game()
                    p=sim.players[0];p.combo_chain=9;p.combo_timer=2.;p.rapid_timer=5.
                    sim.powerups=[arcade.PowerUp(500+i*90,375,k) for i,k in enumerate(arcade.KINDS)]
                    r.render(sim,0,ALL_DISPLAY_MODES,False,AudioMode.OFF)
        finally: pygame.quit()


    def test_volumetric_mesh_and_emp_both_views(self):
        from config import ViewProjectionMode, ALL_DISPLAY_MODES, AudioMode, PlayerMode, FIXED_DT
        from entities import EnemyFighter, Projectile
        from renderer import Renderer
        from test_core import game
        import arcade
        pygame.init()
        try:
            for size in ((640,400),(1280,720)):
                for mode in ViewProjectionMode:
                    screen=pygame.Surface(size); r=Renderer(screen,mode); sim=game(PlayerMode.TWO_COOP)
                    for p in sim.players: p.invuln_timer=0.;p.bank_angle=.3;p.edge_roll=.5
                    sim.enemies=[EnemyFighter(500+i*100,300+i*40,-200,300+i*40,0,0,1,1,2,kind=k) for i,k in enumerate(('scout','interceptor','drone'))]
                    sim.powerups=[arcade.PowerUp(500+i*80,500,k) for i,k in enumerate(arcade.KINDS)]
                    r.render(sim,0,ALL_DISPLAY_MODES,False,AudioMode.OFF)
                    p=sim.players[0];sim.powerups=[arcade.PowerUp(p.x,p.y,'emp')];sim.projectiles=[Projectile(p.x+90,p.y,0,0,False)]
                    sim._update_powerups(FIXED_DT);sim.emp_pulses[0].age=.2
                    self.assertEqual(len(sim.emp_pulses[0].cleared),1)
                    r.render(sim,0,ALL_DISPLAY_MODES,False,AudioMode.OFF)
        finally: pygame.quit()
