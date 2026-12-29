"""Capture real renderer output at reproducible game states; no audio or window required."""
import argparse
import os
from pathlib import Path

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
import pygame
import arcade
from arcade_frontend import AttractDemo, InitialsEditor
import formations
from config import ALL_DISPLAY_MODES, AudioMode, Difficulty, PlayerMode, ViewProjectionMode, FIXED_DT, VERSION
from entities import PlayerInput, Projectile, EnemyFighter, WallBlock, HomingMine
from dataclasses import replace
from music import DEFAULT_VOLUMES
from renderer import Renderer
from simulation import GamePhase, Simulation

ROOT = Path(__file__).resolve().parent


def capture(out, size):
    pygame.init()
    try:
        screen = pygame.display.set_mode(size)
        mode_idx = next((i for i, m in enumerate(ALL_DISPLAY_MODES) if (m.width, m.height) == size), 4)
        levels = sorted((ROOT / 'levels').glob('*.json'))
        sim = Simulation(levels)
        renderer = Renderer(screen)
        out.mkdir(parents=True, exist_ok=True)

        def shot(name, help=False, paused=False):
            renderer.render(sim, mode_idx, ALL_DISPLAY_MODES, help, AudioMode.OFF, paused=paused)
            pygame.image.save(screen, str(out / name))

        def ticks(n, p1=PlayerInput(), p2=PlayerInput()):
            for _ in range(n):
                sim.step(FIXED_DT, p1, p2, renderer.proj.logical_view_w)

        shot('01_title_screen.png')
        shot('05_title_help.png', help=True)
        # Draw clean title beneath the mixer rather than leaving the help panel visible.
        renderer.render(sim, mode_idx, ALL_DISPLAY_MODES, False, AudioMode.SFX_AND_VOICE)
        renderer.draw_audio_settings(DEFAULT_VOLUMES, 0, AudioMode.SFX_AND_VOICE)
        pygame.image.save(screen, str(out / '10_audio_mixer.png'))
        sim.start_new_game(Difficulty.MEDIUM, PlayerMode.ONE_PLAYER)
        sim.phase = GamePhase.PLAYING
        ticks(200, PlayerInput(right=True, fire=True))
        shot('02_classic_25d_combat.png')
        # Controlled close-up: actual renderer output with visible plasma bolts.
        p = sim.players[0]
        p.alive, p.invuln_timer = True, 0.0
        p.x, p.y, p.facing = sim.camera_x + renderer.proj.logical_view_w * .35, 375, 1
        sim.projectiles = [Projectile(p.x + dx, p.y + dy, 800, 0, True, owner_id=1)
                           for dx in (100, 220, 340) for dy in (-12, 12)]
        shot('09_plasma_beams.png')
        shot('06_pause.png', paused=True)
        sim.start_new_game(Difficulty.MEDIUM, PlayerMode.TWO_COOP)
        sim.phase = GamePhase.PLAYING
        renderer.set_projection_mode(ViewProjectionMode.OBLIQUE_3D)
        ticks(200, PlayerInput(right=True, fire=True), PlayerInput(right=True, fire=True))
        shot('03_oblique_3d_2p_coop.png')
        renderer.set_projection_mode(ViewProjectionMode.CLASSIC_25D)
        sim.start_new_game(Difficulty.MEDIUM, PlayerMode.ONE_PLAYER)
        sim.phase = GamePhase.PLAYING
        sim.land_now = True
        p = sim.players[0]
        p.x, p.y, p.vx = sim.level.runway_x + sim.level.runway_w / 2, sim.level.runway_y, 150
        sim.camera_x = min(sim.level.deck_length - renderer.proj.logical_view_w, p.x - renderer.proj.logical_view_w / 2)
        ticks(1); shot('17_touchdown.png'); ticks(36)
        shot('04_reactor_overload.png')
        ticks(1, PlayerInput(fire=True)); ticks(40, PlayerInput(right=True))
        shot('07_escape.png')
        for _ in range(270):
            if sim.phase == GamePhase.STAGE_CLEAR: break
            ticks(1, PlayerInput(right=True))
        assert sim.phase == GamePhase.STAGE_CLEAR
        ticks(24); shot('18_finale.png'); ticks(36)
        shot('08_stage_clear.png')
        # Deliberately staged showcase of each sector; genuine renderer output.
        for idx, name in enumerate(('ferrum','glacium','pyrium','iridium_prime','titanium','nexium','obsidian','nova_core')):
            sim.start_new_game(Difficulty.MEDIUM, PlayerMode.ONE_PLAYER)
            sim.active_account.level_idx=idx
            sim._load_current_account_stage(); sim.phase=GamePhase.PLAYING
            renderer.set_projection_mode(ViewProjectionMode.CLASSIC_25D if idx%2==0 else ViewProjectionMode.OBLIQUE_3D)
            sim.camera_x=1450. if idx==4 else 350.; sim.time_elapsed=2.25; sim.mine_spawn_timer=.25
            p=sim.players[0]; p.x=sim.camera_x+370; p.y=370; p.invuln_timer=0.; p.vx=520
            sim.enemies=[EnemyFighter(x=sim.camera_x+500+i*105,y=345+i*44,vx=-220,base_y=345+i*44,phase=0,amp=0,freq=1,wave_id=1,fire_timer=2,kind=kind)
                         for i,kind in enumerate(('scout','interceptor','drone'))]
            sim.level.surface_targets[0].alive=False; sim.level.surface_targets[0].hp=0
            sim.projectiles=[Projectile(p.x+dx,p.y+dy,800,0,True,owner_id=1) for dx in (80,160) for dy in (-12,12)]
            shot(f'{11+idx if idx<6 else 24+idx-6:02d}_sector_{name}.png')
        # Identical staged four-target layout with a player, for view comparison.
        sim.start_new_game(Difficulty.MEDIUM, PlayerMode.ONE_PLAYER)
        sim.phase=GamePhase.PLAYING; sim.camera_x=0.; sim.time_elapsed=1.8
        targets=sim.level.surface_targets
        width=renderer.proj.logical_view_w
        sim.level.surface_targets=[replace(next(t for t in targets if t.kind==kind),x=width*frac,y=y)
                                   for kind,frac,y in [('radar',.20,250),('turret',.40,250),('fuel',.58,440),('core',.76,440)]]
        sim.level.walls=[]
        p=sim.players[0]; p.x=width*.35; p.y=375; p.invuln_timer=0.
        renderer.set_projection_mode(ViewProjectionMode.CLASSIC_25D)
        shot('19_installations_classic.png')
        renderer.set_projection_mode(ViewProjectionMode.OBLIQUE_3D)
        shot('20_installations_oblique.png')
        sim.start_new_game(Difficulty.MEDIUM, PlayerMode.ONE_PLAYER)
        sim.active_account.level_idx=4; sim._load_current_account_stage(); sim.phase=GamePhase.PLAYING
        sim.land_now=True; p=sim.players[0]; p.x=sim.level.runway_x+sim.level.runway_w/2; p.y=sim.level.runway_y; p.vx=-150
        sim.camera_x=0.; ticks(1); ticks(36); ticks(1,PlayerInput(fire=True)); ticks(40,PlayerInput(left=True))
        assert sim.phase==GamePhase.SELF_DESTRUCT and sim.escape_direction==-1
        shot('21_escape_left.png')
        # Staged arcade showcase; both views use the same capsule locations and HUD state.
        sim.start_new_game(Difficulty.MEDIUM, PlayerMode.ONE_PLAYER)
        sim.phase=GamePhase.PLAYING; sim.camera_x=0.; sim.time_elapsed=2.
        p=sim.players[0]; p.x=300; p.y=375; p.invuln_timer=0.; p.combo_chain=7; p.combo_timer=1.8; p.rapid_timer=5.6
        sim.powerups=[arcade.PowerUp(500,250,'shield'),arcade.PowerUp(700,375,'rapid'),arcade.PowerUp(850,510,'emp')]
        sim.projectiles=[Projectile(410,363,800,0,True),Projectile(410,387,800,0,True)]
        renderer.set_projection_mode(ViewProjectionMode.CLASSIC_25D); shot('22_arcade_classic.png')
        renderer.set_projection_mode(ViewProjectionMode.OBLIQUE_3D); shot('23_arcade_oblique.png')
        # Stage real spawned formations inside the viewport; no artificial sprites.
        for idx, pattern in enumerate(('sweep','wedge','column','split')):
            sim.start_new_game(Difficulty.MEDIUM,PlayerMode.ONE_PLAYER)
            sim.active_account.level_idx=6; sim._load_current_account_stage(); sim.phase=GamePhase.PLAYING
            renderer.set_projection_mode(ViewProjectionMode.OBLIQUE_3D if idx%2 else ViewProjectionMode.CLASSIC_25D)
            sim.camera_x=1600.; sim.wave_counter=formations.ORDERS[7].index(pattern); sim.wave_timer=0
            p=sim.players[0]; p.x=sim.camera_x+220; p.y=375; p.invuln_timer=0.; p.facing=1
            width=renderer.proj.logical_view_w
            sim._update_spawners(FIXED_DT,width)
            assert all(e.pattern==pattern for e in sim.enemies)
            shift=width+60-width*.52
            for e in sim.enemies: e.x-=shift
            shot(f'{26+idx:02d}_formation_{pattern}.png')
        sim.start_new_game(Difficulty.MEDIUM,PlayerMode.ONE_PLAYER)
        sim.active_account.level_idx=7; sim._load_current_account_stage(); sim.phase=GamePhase.PLAYING
        sim.land_now=True; p=sim.players[0]; p.x=sim.level.runway_x+sim.level.runway_w/2; p.y=sim.level.runway_y; p.vx=150
        sim.camera_x=sim.level.deck_length-renderer.proj.logical_view_w
        ticks(1); ticks(40); ticks(1,PlayerInput(fire=True))
        for _ in range(271):
            if sim.phase==GamePhase.STAGE_CLEAR: break
            ticks(1,PlayerInput(right=True))
        assert sim.phase==GamePhase.STAGE_CLEAR
        ticks(60); shot('30_campaign_complete.png')
        # Matched view comparison: real geometry, two pilots, three fighter classes and capsules.
        sim.start_new_game(Difficulty.MEDIUM,PlayerMode.TWO_COOP)
        sim.phase=GamePhase.PLAYING; sim.camera_x=0.; sim.time_elapsed=2.4
        width=renderer.proj.logical_view_w
        sim.level.walls=[WallBlock(width*.24,220,100,65,40),WallBlock(width*.62,455,110,70,44)]
        sim.level.surface_targets=[]
        for i,p in enumerate(sim.players):
            p.x=width*(.32+i*.14); p.y=365+i*70; p.invuln_timer=0.; p.facing=1 if i==0 else -1; p.vx=420*p.facing; p.bank_angle=.35 if i==0 else -.25
        sim.enemies=[EnemyFighter(width*(.62+i*.12),300+i*38,-220,300+i*38,0,0,1,1,2,kind=k) for i,k in enumerate(('scout','interceptor','drone'))]
        sim.powerups=[arcade.PowerUp(width*(.35+i*.18),550,k) for i,k in enumerate(arcade.KINDS)]
        renderer.set_projection_mode(ViewProjectionMode.CLASSIC_25D);shot('31_volumetric_classic.png')
        renderer.set_projection_mode(ViewProjectionMode.OBLIQUE_3D);shot('32_volumetric_oblique.png')
        p=sim.players[0];sim.powerups=[arcade.PowerUp(p.x,p.y,'emp')]
        sim.projectiles=[Projectile(p.x+dx,p.y+dy,0,0,False) for dx,dy in ((90,-40),(120,70),(-70,40),(300,0))]
        sim.mines=[HomingMine(p.x+110,p.y+40)];sim._update_powerups(FIXED_DT)
        assert len(sim.emp_pulses)==1 and len(sim.emp_pulses[0].cleared)==4
        sim.emp_pulses[0].age=.25
        shot('33_emp_oblique.png')
        renderer.set_projection_mode(ViewProjectionMode.CLASSIC_25D);shot('34_emp_classic.png')
        sim.phase=GamePhase.TITLE
        renderer.render(sim,mode_idx,ALL_DISPLAY_MODES,False,AudioMode.OFF)
        rows=[dict(initials='RAY',score=48120,difficulty='MEDIUM',mode=PlayerMode.ONE_PLAYER.value,pilot=1),
              dict(initials='NVA',score=32500,difficulty='HARD',mode=PlayerMode.TWO_COOP.value,pilot=2)]
        renderer.draw_scores(rows,12500)
        pygame.image.save(screen,str(out/'35_high_scores.png'))
        renderer.draw_initials(rows[0],InitialsEditor('RAY',1))
        pygame.image.save(screen,str(out/'36_initials_entry.png'))
        demo=AttractDemo(levels)
        for _ in range(180): demo.step(FIXED_DT,renderer.proj.logical_view_w)
        renderer.render(demo.sim,mode_idx,ALL_DISPLAY_MODES,False,AudioMode.OFF)
        renderer.draw_attract()
        pygame.image.save(screen,str(out/'37_attract_mode.png'))
        renderer.draw_diagnostics('FPS 60.0 | FRAME 16.7ms | SIM 1 (SAMPLE)')
        pygame.image.save(screen,str(out/'38_frame_diagnostics.png'))
        (out / 'CAPTURE_VERSION.txt').write_text(VERSION + '\n', encoding='utf-8')
        # Gallery is generated only from completed real-renderer captures.
        gallery = ["# Ray Nova — in-engine gallery", "", f"Captured from v{VERSION}, {size[0]}×{size[1]}, using the actual renderer in staged scenes.", ""]
        for name, caption in [('01_title_screen.png','Title'),('02_classic_25d_combat.png','Classic combat'),('03_oblique_3d_2p_coop.png','Co-op, oblique view'),('04_reactor_overload.png','Reactor sabotage'),('32_volumetric_oblique.png','Volumetric geometry'),('35_high_scores.png','Hall of Fame')]:
            gallery.extend([f"## {caption}", f"![{caption}]({name})", ""])
        (out / 'GALLERY.md').write_text('\n'.join(gallery), encoding='utf-8')
    finally:
        pygame.quit()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=ROOT / 'docs/screenshots')
    parser.add_argument('--width', type=int, default=1920)
    parser.add_argument('--height', type=int, default=1080)
    args = parser.parse_args()
    capture(args.out, (args.width, args.height))
