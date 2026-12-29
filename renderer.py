"""High-resolution 2.5D & Oblique 3D renderer with procedural geometry and particles."""

import math
import arcade
import volumetric
from diagnostics import visible_x
import pygame
from config import VERSION, AudioMode, DECK_BOTTOM_Y, DECK_TOP_Y, DisplayMode, PlayerMode, ViewProjectionMode
from projection import create_projection
from deck_art import draw_deck_details, draw_mine_ports
from structures import draw_installation
from mission import reactor_accuracy, reactor_bonus, landing_altitude, takeoff_altitude
from config import ESCAPE_SECONDS
from dataclasses import replace
from simulation import GamePhase, Simulation
from sprites import (
    draw_enemy_ship,
    draw_wreck,
    draw_projected_wall,
    draw_surface_installation,
    draw_xf14_ray,
)


class Renderer:
    def __init__(self, screen: pygame.Surface, proj_mode: ViewProjectionMode = ViewProjectionMode.CLASSIC_25D) -> None:
        self.screen = screen
        self.w, self.h = screen.get_size()
        self.proj_mode = proj_mode
        self.proj = create_projection(proj_mode, self.w, self.h)
        self._alert_tint = pygame.Surface((self.w, self.h), pygame.SRCALPHA)

        self.font_title = pygame.font.SysFont("dejavusansmono", max(24, int(self.h * 0.065)), bold=True)
        self.font_lg = pygame.font.SysFont("dejavusansmono", max(16, int(self.h * 0.032)), bold=True)
        self.font_md = pygame.font.SysFont("dejavusansmono", max(13, int(self.h * 0.024)), bold=True)
        self.font_sm = pygame.font.SysFont("dejavusansmono", max(11, int(self.h * 0.019)))



    def set_projection_mode(self, mode: ViewProjectionMode) -> None:
        self.proj_mode = mode
        self.proj = create_projection(mode, self.w, self.h)

    def resize(self, screen: pygame.Surface) -> None:
        self.__init__(screen, self.proj_mode)

    def _blend(self, color: tuple[int, int, int], other: tuple[int, int, int], t: float) -> tuple[int, int, int]:
        t = max(0.0, min(1.0, t))
        return tuple(int(a + (b - a) * t) for a, b in zip(color, other))



    def _draw_alert_overlay(self, sim: Simulation) -> None:
        urgency = 1.0 - max(0.0, sim.destruct_timer) / 4.5
        alpha = int(16 + 24 * urgency + 10 * (0.5 + 0.5 * math.sin(sim.time_elapsed * 4.0)))
        tint = self._alert_tint
        tint.fill((140, 18, 12, max(10, min(110, alpha))))
        self.screen.blit(tint, (0, 0))
        stripe_h = max(18, int(self.h * 0.03))
        for i in range(-2, self.w // 220 + 4):
            x = i * 220 + int(sim.time_elapsed * 140) % 220
            pygame.draw.polygon(self.screen, (210, 36, 24), [(x, 0), (x + 110, 0), (x + 80, stripe_h), (x - 30, stripe_h)])
            pygame.draw.polygon(self.screen, (210, 36, 24), [(x, self.h), (x + 110, self.h), (x + 80, self.h - stripe_h), (x - 30, self.h - stripe_h)])

    def render(
        self,
        sim: Simulation,
        selected_mode_idx: int,
        modes: list[DisplayMode],
        show_help: bool,
        audio_mode: AudioMode,
        paused: bool = False,
    ) -> None:
        if sim.phase == GamePhase.TITLE:
            self._render_title(sim, selected_mode_idx, modes, audio_mode)
            if show_help:
                self._draw_help_overlay()
            return

        theme = sim.level.theme
        self.screen.fill(theme["space_bg"])

        shake_x = math.sin(sim.time_elapsed * 55.0) * sim.screen_shake if sim.screen_shake > 0 else 0.0
        shake_y = math.cos(sim.time_elapsed * 47.0) * sim.screen_shake if sim.screen_shake > 0 else 0.0

        self._draw_parallax_space(sim, shake_x, shake_y)
        self._draw_dreadnought_deck(sim, shake_x, shake_y)
        draw_deck_details(self, sim, shake_x, shake_y)
        draw_mine_ports(self, sim, shake_x, shake_y)
        self._draw_runway(sim, shake_x, shake_y)
        if self.proj_mode == ViewProjectionMode.OBLIQUE_3D:
            self._draw_oblique_ground(sim, shake_x, shake_y)
        else:
            self._draw_surface_targets(sim, shake_x, shake_y)
            self._draw_walls(sim, shake_x, shake_y)
        self._draw_powerups(sim, shake_x, shake_y)
        self._draw_mines(sim, shake_x, shake_y)
        if self.proj_mode == ViewProjectionMode.OBLIQUE_3D:
            self._draw_oblique_craft(sim, shake_x, shake_y)
        else:
            self._draw_enemies(sim, shake_x, shake_y)
            self._draw_players(sim, shake_x, shake_y)
        self._draw_emp(sim, shake_x, shake_y)
        self._draw_projectiles_and_particles(sim, shake_x, shake_y)
        self._draw_floating_texts(sim, shake_x, shake_y)
        if sim.phase == GamePhase.STAGE_CLEAR:
            self._draw_finale(sim)
        if sim.phase == GamePhase.SELF_DESTRUCT:
            self._draw_alert_overlay(sim)
        self._draw_hud(sim, audio_mode)
        self._draw_radio_banner(sim)
        if sim.phase == GamePhase.PLAYING:
            self._draw_arcade_hud(sim)

        if sim.phase == GamePhase.BRIEFING:
            self._draw_briefing_overlay(sim)
        elif sim.phase == GamePhase.REACTOR_MINIGAME:
            self._draw_reactor_overlay(sim)
        elif sim.phase == GamePhase.SELF_DESTRUCT:
            direction = "RIGHT >>" if sim.escape_direction > 0 else "<< LEFT"
            text = self.font_lg.render(f"ESCAPE {direction}  {max(0, sim.destruct_timer):.1f}s", True, (255, 130, 90))
            self.screen.blit(text, ((self.w - text.get_width()) // 2, int(self.h * .14)))
            if ESCAPE_SECONDS-sim.destruct_timer < 1.45:
                self._center_text(f"{sim.reactor_result}  |  BASE BONUS {sim.reactor_bonus:,} — ESCAPE TO CLAIM", .20, self.font_sm, (255,225,135))
        elif sim.phase == GamePhase.STAGE_CLEAR:
            if sim.stage_clear_age >= .85:
                self._draw_stage_clear_overlay(sim)
        elif sim.phase == GamePhase.GAME_OVER:
            self._draw_game_over_overlay(sim)

        if paused:
            self._draw_pause_overlay()
        if show_help:
            self._draw_help_overlay()

    def _quad(self, x: float, y: float, w: float, h: float, z: float, camera_x: float, sx_off: float, sy_off: float) -> list[tuple[float, float]]:
        pts = [
            self.proj.world_to_screen(x, y, z, camera_x),
            self.proj.world_to_screen(x + w, y, z, camera_x),
            self.proj.world_to_screen(x + w, y + h, z, camera_x),
            self.proj.world_to_screen(x, y + h, z, camera_x),
        ]
        return [(px + sx_off, py + sy_off) for (px, py) in pts]

    def _draw_parallax_space(self, sim: Simulation, sx_off: float, sy_off: float) -> None:
        theme = sim.level.theme
        planet_x = int(self.w * 0.68 - sim.camera_x * 0.06 + sx_off * 0.2)
        planet_y = int(self.h * 0.88 + sy_off * 0.2)
        planet_r = int(self.h * 0.55)
        pygame.draw.circle(self.screen, theme["planet_color"], (planet_x, planet_y), planet_r)
        shadow_col = tuple(max(0, c - 18) for c in theme["planet_color"])
        pygame.draw.circle(self.screen, shadow_col, (planet_x + int(planet_r * 0.16), planet_y + int(planet_r * 0.10)), int(planet_r * 0.94))
        pygame.draw.circle(self.screen, theme.get("planet_rim", (70, 140, 210)), (planet_x, planet_y), planet_r, 3)

        for i in range(110):
            layer = 1 + (i % 3 == 0)
            parallax = 0.09 if layer == 1 else 0.25
            rx = ((i * 397) - sim.camera_x * parallax) % self.w
            ry = (i * 211 + (i % 7) * 13) % self.h
            shade = 125 if layer == 1 else 235
            pygame.draw.circle(self.screen, (shade, shade, min(255, shade + 25)), (int(rx), int(ry)), layer)

        if sim.phase == GamePhase.SELF_DESTRUCT:
            streak_col = self._blend(theme["accent"], (255, 90, 70), 0.55)
            for i in range(16):
                sx = int((i * 93 + sim.time_elapsed * 280) % (self.w + 140)) - 70
                sy = int((i * 47) % self.h)
                pygame.draw.line(self.screen, streak_col, (sx, sy), (sx - 24, sy + 6), 2)

    def _draw_dreadnought_deck(self, sim: Simulation, sx_off: float, sy_off: float) -> None:
        theme = sim.level.theme
        deck_h = DECK_BOTTOM_Y - DECK_TOP_Y
        top_quad = self._quad(0.0, DECK_TOP_Y, sim.level.deck_length, deck_h, 0.0, sim.camera_x, sx_off, sy_off)
        under_quad = self._quad(0.0, DECK_TOP_Y, sim.level.deck_length, deck_h, -26.0, sim.camera_x, sx_off, sy_off)

        pygame.draw.polygon(self.screen, (10, 13, 20), [(x, y + 14) for (x, y) in under_quad])
        skirt_face = [under_quad[3], under_quad[2], top_quad[2], top_quad[3]]
        pygame.draw.polygon(self.screen, theme["deck_secondary"], skirt_face)
        pygame.draw.polygon(self.screen, theme["deck_primary"], top_quad)

        mid_y = (DECK_TOP_Y + DECK_BOTTOM_Y) * 0.5
        bow_tip_1 = self.proj.world_to_screen(sim.level.deck_length + 140.0, mid_y - 70.0, 0.0, sim.camera_x)
        bow_tip_2 = self.proj.world_to_screen(sim.level.deck_length + 140.0, mid_y + 70.0, 0.0, sim.camera_x)
        bow_poly = [top_quad[1], (bow_tip_1[0] + sx_off, bow_tip_1[1] + sy_off), (bow_tip_2[0] + sx_off, bow_tip_2[1] + sy_off), top_quad[2]]
        pygame.draw.polygon(self.screen, theme["deck_secondary"], bow_poly)
        pygame.draw.polygon(self.screen, theme["deck_trim"], bow_poly, 3)

        stern_tip_1 = self.proj.world_to_screen(-95.0, mid_y - 90.0, 0.0, sim.camera_x)
        stern_tip_2 = self.proj.world_to_screen(-95.0, mid_y + 90.0, 0.0, sim.camera_x)
        stern_poly = [top_quad[0], (stern_tip_1[0] + sx_off, stern_tip_1[1] + sy_off), (stern_tip_2[0] + sx_off, stern_tip_2[1] + sy_off), top_quad[3]]
        pygame.draw.polygon(self.screen, theme["deck_secondary"], stern_poly)
        pygame.draw.polygon(self.screen, theme["deck_trim"], stern_poly, 3)

        c0 = self.proj.world_to_screen(0.0, mid_y, 0.0, sim.camera_x)
        c1 = self.proj.world_to_screen(sim.level.deck_length, mid_y, 0.0, sim.camera_x)
        pygame.draw.line(self.screen, self._blend(theme["deck_secondary"], theme["accent"], 0.20), (c0[0] + sx_off, c0[1] + sy_off), (c1[0] + sx_off, c1[1] + sy_off), 4)

        panel_step = 160.0
        cross_step = 82.0
        first_panel = max(0.0, int((sim.camera_x - 200.0) // panel_step) * panel_step)
        wx = first_panel
        while wx < sim.camera_x + self.proj.logical_view_w + panel_step * 2:
            if 0.0 <= wx <= sim.level.deck_length:
                p_top = self.proj.world_to_screen(wx, DECK_TOP_Y, 0.0, sim.camera_x)
                p_bot = self.proj.world_to_screen(wx, DECK_BOTTOM_Y, 0.0, sim.camera_x)
                pygame.draw.line(self.screen, theme["deck_secondary"], (p_top[0] + sx_off, p_top[1] + sy_off), (p_bot[0] + sx_off, p_bot[1] + sy_off), 2)
                b1 = self.proj.world_to_screen(wx, DECK_TOP_Y + 14.0, 0.0, sim.camera_x)
                b2 = self.proj.world_to_screen(wx, DECK_BOTTOM_Y - 14.0, 0.0, sim.camera_x)
                pulse = 0.55 + 0.45 * math.sin(sim.time_elapsed * 3.0 + wx * 0.01)
                col = self._blend(theme["accent"], (255, 255, 255), pulse * 0.35)
                pygame.draw.circle(self.screen, col, (int(b1[0] + sx_off), int(b1[1] + sy_off)), max(1, int(2 * self.proj.scale)))
                pygame.draw.circle(self.screen, col, (int(b2[0] + sx_off), int(b2[1] + sy_off)), max(1, int(2 * self.proj.scale)))
            wx += panel_step

        wy = DECK_TOP_Y + 30.0
        while wy < DECK_BOTTOM_Y - 22.0:
            left = self.proj.world_to_screen(max(0.0, sim.camera_x - 100.0), wy, 0.0, sim.camera_x)
            right = self.proj.world_to_screen(min(sim.level.deck_length, sim.camera_x + self.proj.logical_view_w + 200.0), wy, 0.0, sim.camera_x)
            col = self._blend(theme["deck_primary"], theme["deck_trim"], 0.22 if int(wy // cross_step) % 2 == 0 else 0.10)
            pygame.draw.line(self.screen, col, (left[0] + sx_off, left[1] + sy_off), (right[0] + sx_off, right[1] + sy_off), 1)
            wy += cross_step

        stripe_base = self._blend(theme["accent"], theme["deck_trim"], 0.55)
        for stripe_x in (1300.0, 2600.0, 4050.0, 5600.0, 7100.0):
            if 0.0 <= stripe_x <= sim.level.deck_length:
                for k in range(3):
                    x1 = stripe_x + k * 28.0
                    p1 = self.proj.world_to_screen(x1, mid_y - 95.0, 0.0, sim.camera_x)
                    p2 = self.proj.world_to_screen(x1 + 74.0, mid_y - 25.0, 0.0, sim.camera_x)
                    p3 = self.proj.world_to_screen(x1 + 30.0, mid_y + 20.0, 0.0, sim.camera_x)
                    p4 = self.proj.world_to_screen(x1 - 44.0, mid_y - 52.0, 0.0, sim.camera_x)
                    pygame.draw.polygon(self.screen, stripe_base, [(p1[0]+sx_off,p1[1]+sy_off),(p2[0]+sx_off,p2[1]+sy_off),(p3[0]+sx_off,p3[1]+sy_off),(p4[0]+sx_off,p4[1]+sy_off)], 1)

        pygame.draw.line(self.screen, theme["deck_trim"], top_quad[0], top_quad[1], max(4, int(self.proj.scale_len(9))))
        pygame.draw.line(self.screen, theme["deck_trim"], top_quad[3], top_quad[2], max(4, int(self.proj.scale_len(9))))

    def _draw_runway(self, sim: Simulation, sx_off: float, sy_off: float) -> None:
        lv = sim.level
        q = self._quad(lv.runway_x, lv.runway_y - lv.runway_h * 0.5, lv.runway_w, lv.runway_h, 1.0, sim.camera_x, sx_off, sy_off)
        pygame.draw.polygon(self.screen, (20, 24, 32), q)
        border_col = (80, 255, 140) if sim.land_now else (110, 120, 135)
        pygame.draw.polygon(self.screen, border_col, q, 3)

        active_step = int(sim.time_elapsed * 10) % 10
        for i in range(1, 10):
            wx = lv.runway_x + (lv.runway_w / 10.0) * i
            sx, sy = self.proj.world_to_screen(wx, lv.runway_y, 1.0, sim.camera_x)
            lit = sim.land_now and (i == active_step or (i + 5) % 10 == active_step)
            col = (225, 255, 235) if lit else border_col
            pygame.draw.circle(self.screen, col, (int(sx + sx_off), int(sy + sy_off)), max(2, int((4 if lit else 2) * self.proj.scale)))

        for j in range(6):
            offs = lv.runway_x + 28.0 + j * 76.0
            y1 = lv.runway_y - lv.runway_h * 0.44
            y2 = y1 + 18.0
            p1 = self.proj.world_to_screen(offs, y1, 1.0, sim.camera_x)
            p2 = self.proj.world_to_screen(offs + 28.0, y1, 1.0, sim.camera_x)
            p3 = self.proj.world_to_screen(offs + 16.0, y2, 1.0, sim.camera_x)
            p4 = self.proj.world_to_screen(offs - 12.0, y2, 1.0, sim.camera_x)
            pygame.draw.polygon(self.screen, self._blend(border_col, (255, 220, 120), 0.45), [(p1[0]+sx_off,p1[1]+sy_off),(p2[0]+sx_off,p2[1]+sy_off),(p3[0]+sx_off,p3[1]+sy_off),(p4[0]+sx_off,p4[1]+sy_off)], 1)

        tag_pos = self.proj.world_to_screen(lv.runway_x + 14.0, lv.runway_y - lv.runway_h * 0.42, 1.0, sim.camera_x)
        tag = self.font_sm.render("RWY-01", True, border_col)
        self.screen.blit(tag, (int(tag_pos[0] + sx_off), int(tag_pos[1] + sy_off)))

    def _draw_walls(self, sim: Simulation, sx_off: float, sy_off: float) -> None:
        # Sort walls back-to-front (by y) so 3D oblique extrusions overlap cleanly
        sorted_walls = sorted(sim.level.walls, key=lambda w: w.y)
        for w in sorted_walls:
            if not visible_x(w.x,w.x+w.w,sim.camera_x,self.proj.logical_view_w): continue
            base_q = self._quad(w.x, w.y, w.w, w.h, 0.0, sim.camera_x, sx_off, sy_off)
            top_q = self._quad(w.x, w.y, w.w, w.h, w.z_height, sim.camera_x, sx_off, sy_off)
            draw_projected_wall(self.screen, base_q, top_q, sim.level.theme, self.proj.scale)

    def _draw_oblique_ground(self, sim, ox, oy):
        # Painter ordering by near edge, shared between installations and bulkheads.
        items = [(w.y+w.h, 0, w) for w in sim.level.walls if visible_x(w.x,w.x+w.w,sim.camera_x,self.proj.logical_view_w)]
        items += [(t.y+22, 1, t) for t in sim.level.surface_targets if visible_x(t.x,t.x,sim.camera_x,self.proj.logical_view_w)]
        for _, kind, obj in sorted(items, key=lambda item: item[:2]):
            if kind:
                draw_installation(self, sim, obj, ox, oy)
            elif sim.camera_x-180 <= obj.x+obj.w and obj.x <= sim.camera_x+self.proj.logical_view_w+180:
                volumetric.draw_wall(self,sim,obj,ox,oy)

    def _draw_surface_targets(self, sim: Simulation, sx_off: float, sy_off: float) -> None:
        for t in sorted(sim.level.surface_targets, key=lambda item: item.y):
            if not visible_x(t.x,t.x,sim.camera_x,self.proj.logical_view_w): continue
            sx, sy = self.proj.world_to_screen(t.x, t.y, 7.0, sim.camera_x)
            cx, cy = int(sx + sx_off), int(sy + sy_off)
            if not t.alive:
                draw_wreck(self.screen, t, cx, cy, self.proj.scale, sim.time_elapsed)
                continue
            draw_surface_installation(self.screen, t, cx, cy, self.proj.scale, sim.time_elapsed)

    def _draw_powerups(self, sim, ox, oy):
        # Compact angular supply capsules; no glow rings or changes to projectile rendering.
        for u in sim.powerups:
            if u.ttl < 2 and int(sim.time_elapsed*7)%2 == 0: continue
            if self.proj_mode == ViewProjectionMode.OBLIQUE_3D:
                volumetric.draw_capsule(self,sim,u,ox,oy,arcade.COLORS[u.kind],arcade.LABELS[u.kind])
                continue
            x,y = self.proj.world_to_screen(u.x,u.y,24.,sim.camera_x)
            x,y = int(x+ox),int(y+oy)
            r = max(9,int(self.proj.scale*14))
            if not (-60 < x < self.w+60 and -40 < y < self.h+40): continue
            c = arcade.COLORS[u.kind]
            q = [(x-r,y-r//2),(x-r//2,y-r),(x+r//2,y-r),(x+r,y-r//2),(x+r,y+r//2),(x+r//2,y+r),(x-r//2,y+r),(x-r,y+r//2)]
            pygame.draw.polygon(self.screen,(12,20,29),q)
            pygame.draw.polygon(self.screen,c,q,2)
            if u.kind == 'shield':
                pygame.draw.line(self.screen,c,(x-r//2,y),(x+r//2,y),3)
                pygame.draw.line(self.screen,c,(x,y-r//2),(x,y+r//2),3)
            elif u.kind == 'rapid':
                for dx in (-r//4,r//4):
                    pygame.draw.lines(self.screen,c,False,[(x+dx-3,y-5),(x+dx+2,y),(x+dx-3,y+5)],2)
            else:
                pygame.draw.lines(self.screen,c,False,[(x+3,y-7),(x-4,y),(x+3,y),(x-3,y+7)],2)
            label=self.font_sm.render(arcade.LABELS[u.kind],True,c)
            self.screen.blit(label,(x-label.get_width()//2,y+r+2))

    def _draw_arcade_hud(self, sim):
        # Separate compact badges below radio banner; only visible while active.
        for i,p in enumerate(sim.players):
            if not p.alive or (p.combo_chain < 2 and p.rapid_timer <= 0): continue
            c=(110,240,255) if p.player_id==1 else (255,220,95)
            parts=[]
            if p.combo_chain>=2: parts.append(f'CHAIN {p.combo_chain} x{arcade.multiplier(p.combo_chain)}')
            if p.rapid_timer>0: parts.append(f'RAPID {p.rapid_timer:.1f}s')
            txt=self.font_sm.render(f'P{p.player_id}  '+' | '.join(parts),True,c)
            maxw=int(self.w*.46)
            if txt.get_width()>maxw: txt=pygame.transform.smoothscale(txt,(maxw,max(1,int(txt.get_height()*maxw/txt.get_width()))))
            w=txt.get_width()+16; h=txt.get_height()+13
            x=8 if i==0 else self.w-w-8
            y=int(self.h*.18)
            pygame.draw.rect(self.screen,(12,20,30),(x,y,w,h),border_radius=3)
            pygame.draw.rect(self.screen,c,(x,y,w,h),1,border_radius=3)
            self.screen.blit(txt,(x+8,y+3))
            if p.combo_chain>=2:
                pygame.draw.rect(self.screen,c,(x+4,y+h-4,max(1,int((w-8)*p.combo_timer/arcade.COMBO_WINDOW)),2))

    def _draw_mines(self, sim: Simulation, sx_off: float, sy_off: float) -> None:
        for m in sim.mines:
            sx, sy = self.proj.world_to_screen(m.x, m.y, 18.0, sim.camera_x)
            gx, gy = self.proj.world_to_screen(m.x, m.y, 0.0, sim.camera_x)
            cx, cy = int(sx + sx_off), int(sy + sy_off)
            r = max(9, int(self.proj.scale_len(13)))

            pygame.draw.circle(self.screen, (15, 18, 26), (int(gx + sx_off + 6), int(gy + sy_off + 8)), int(r * 0.8))
            pulse_r = r + int(math.sin(m.pulse) * 3)
            for k in range(6):
                ang = m.pulse * 0.35 + k * (math.pi / 3.0)
                sx1 = cx + math.cos(ang) * (r + 4)
                sy1 = cy + math.sin(ang) * (r + 4)
                pygame.draw.line(self.screen, (255, 80, 120), (cx, cy), (sx1, sy1), 2)
            pygame.draw.circle(self.screen, (255, 60, 110), (cx, cy), pulse_r, 2)
            pygame.draw.circle(self.screen, (255, 210, 90), (cx, cy), int(r * 0.65))

    def _draw_oblique_craft(self, sim, ox, oy):
        # Combined aircraft depth ordering; always above the deck for readability.
        objects=[(e.y,False,e) for e in sim.enemies if e.alive]
        objects += [(p.y,True,p) for p in sim.players if p.alive]
        for _,player,obj in sorted(objects,key=lambda item:item[:2]):
            if player:
                if sim.phase==GamePhase.PLAYING and obj.invuln_timer>0 and int(obj.invuln_timer*16)%2==0: continue
                if sim.phase==GamePhase.REACTOR_MINIGAME and obj.player_id==sim.reactor_pilot_id:
                    obj=replace(obj,z=landing_altitude(sim.reactor_arm_timer,obj.z),vx=0.,edge_roll=0.,bank_angle=0.,flip_timer=0.)
                elif sim.phase==GamePhase.SELF_DESTRUCT and ESCAPE_SECONDS-sim.destruct_timer<.45:
                    obj=replace(obj,z=takeoff_altitude(sim.destruct_timer,obj.z))
            volumetric.draw_craft(self,sim,obj,ox,oy,player)

    def _draw_emp(self, sim, ox, oy):
        # Only a short segmented pulse, not persistent halos around moving entities.
        for pulse in sim.emp_pulses:
            t=min(1.,pulse.age/arcade.EMP_EFFECT_SECONDS)
            radius=arcade.EMP_RADIUS*(.12+.88*t)
            color=self._blend((196,155,255),(85,68,122),t)
            def point(x,y):
                a,b=self.proj.world_to_screen(x,y,20.,sim.camera_x)
                return round(a+ox),round(b+oy)
            for i in range(12):
                a=i*math.tau/12
                q=[point(pulse.x+radius*math.cos(a+j*.04),pulse.y+radius*math.sin(a+j*.04)) for j in range(7)]
                pygame.draw.lines(self.screen,color,False,q,max(1,round((3-2*t)*self.proj.scale)))
            for x,y in pulse.cleared:
                if t>.8: break
                for i in range(4):
                    a=i*math.pi/2+.5; dx,dy=math.cos(a),math.sin(a)
                    pygame.draw.line(self.screen,color,point(x+dx*15*t,y+dy*15*t),point(x+dx*(15*t+9*(1-t)),y+dy*(15*t+9*(1-t))),max(1,round(self.proj.scale)))

    def _draw_enemies(self, sim: Simulation, sx_off: float, sy_off: float) -> None:
        for e in sorted(sim.enemies, key=lambda item: item.y):
            if not visible_x(e.x,e.x,sim.camera_x,self.proj.logical_view_w): continue
            sx, sy = self.proj.world_to_screen(e.x, e.y, 20.0, sim.camera_x)
            gx, gy = self.proj.world_to_screen(e.x, e.y, 0.0, sim.camera_x)
            draw_enemy_ship(
                self.screen, sx + sx_off, sy + sy_off, gx + sx_off, gy + sy_off, e, self.proj.scale, sim.time_elapsed
            )

    def _draw_players(self, sim: Simulation, sx_off: float, sy_off: float) -> None:
        oblique = self.proj_mode == ViewProjectionMode.OBLIQUE_3D
        for p in sorted(sim.players, key=lambda item: item.y):
            if not p.alive:
                continue
            if sim.phase == GamePhase.PLAYING and p.invuln_timer > 0.0 and int(p.invuln_timer * 16) % 2 == 0:
                continue
            visual=p
            if sim.phase == GamePhase.REACTOR_MINIGAME and p.player_id == sim.reactor_pilot_id:
                z=landing_altitude(sim.reactor_arm_timer,p.z)
                visual=replace(p,z=z,vx=0.,edge_roll=0.,bank_angle=0.,flip_timer=0.)
            elif sim.phase == GamePhase.SELF_DESTRUCT and ESCAPE_SECONDS-sim.destruct_timer < .45:
                visual=replace(p,z=takeoff_altitude(sim.destruct_timer,p.z))
            sx, sy = self.proj.world_to_screen(p.x, p.y, visual.z, sim.camera_x)
            gx, gy = self.proj.world_to_screen(p.x, p.y, 0.0, sim.camera_x)
            draw_xf14_ray(
                self.screen, sx + sx_off, sy + sy_off, gx + sx_off, gy + sy_off, visual, self.proj.scale, sim.time_elapsed, oblique=oblique
            )

    def _draw_projectiles_and_particles(self, sim: Simulation, sx_off: float, sy_off: float) -> None:
        # No circular glow sprites or alpha surfaces on moving effects.
        scale = self.proj.scale
        for pt in sim.particles:
            sx, sy = self.proj.world_to_screen(pt.x, pt.y, 18.0, sim.camera_x)
            px, py = int(sx + sx_off), int(sy + sy_off)
            if not (-24 <= px <= self.w + 24 and -24 <= py <= self.h + 24):
                continue
            life = max(0.0, min(1.0, pt.life / max(0.001, pt.max_life)))
            # Draw narrow, directional sparks, fading by shortening and darkening.
            tail_x, tail_y = self.proj.world_to_screen(pt.x - pt.vx * .045, pt.y - pt.vy * .045, 18.0, sim.camera_x)
            dx, dy = sx - tail_x, sy - tail_y
            length = max(1.0, math.hypot(dx, dy))
            factor = min(1.0, 15 * scale / length) * (.4 + .6 * life)
            col = tuple(int(c * (.50 + .50 * life)) for c in pt.color)
            pygame.draw.line(self.screen, col, (px - int(dx * factor), py - int(dy * factor)), (px, py), max(1, int(scale * (1 if pt.max_life <= .24 else 2))))

        for pr in sim.projectiles:
            sx, sy = self.proj.world_to_screen(pr.x, pr.y, 20.0, sim.camera_x)
            ix, iy = int(sx + sx_off), int(sy + sy_off)
            if not (-40 <= ix <= self.w + 40 and -40 <= iy <= self.h + 40):
                continue
            if pr.from_player:
                outer_col = (40, 195, 255) if pr.owner_id == 1 else (255, 185, 45)
                inner_col = (235, 252, 255) if pr.owner_id == 1 else (255, 248, 210)
                half = max(8, int(16 * scale))
                core = max(5, int(11 * scale))
                pygame.draw.line(self.screen, outer_col, (ix - half, iy), (ix + half, iy), max(2, int(4 * scale)))
                pygame.draw.line(self.screen, inner_col, (ix - core, iy), (ix + core, iy), max(1, int(2 * scale)))
            else:
                r = max(3, int(5 * scale))
                q = max(1, int(2 * scale))
                pygame.draw.polygon(self.screen, (255, 85, 65), [(ix, iy-r), (ix+r, iy), (ix, iy+r), (ix-r, iy)])
                pygame.draw.polygon(self.screen, (255, 235, 170), [(ix, iy-q), (ix+q, iy), (ix, iy+q), (ix-q, iy)])

    def _draw_floating_texts(self, sim: Simulation, sx_off: float, sy_off: float) -> None:
        for ft in sim.floating_texts:
            sx, sy = self.proj.world_to_screen(ft.x, ft.y, 26.0, sim.camera_x)
            surf = self.font_sm.render(ft.text, True, ft.color)
            self.screen.blit(surf, (int(sx + sx_off - surf.get_width() // 2), int(sy + sy_off)))

    def _draw_hud(self, sim: Simulation, audio_mode: AudioMode) -> None:
        top_bar_h = int(self.h * 0.085)
        pygame.draw.rect(self.screen, (10, 14, 22), (0, 0, self.w, top_bar_h))
        pygame.draw.line(self.screen, (55, 80, 110), (0, top_bar_h), (self.w, top_bar_h), 2)

        if sim.player_mode == PlayerMode.TWO_COOP:
            p1_acc, p2_acc = sim.accounts[0], sim.accounts[1]
            s1 = self.font_sm.render(f"P1:{p1_acc.score:06d} R:{max(0, p1_acc.lives)}", True, (110, 240, 255))
            s2 = self.font_sm.render(f"P2:{p2_acc.score:06d} R:{max(0, p2_acc.lives)}", True, (255, 215, 85))
            self.screen.blit(s1, (14, 14))
            self.screen.blit(s2, (int(self.w * 0.23), 14))
        else:
            acc = sim.active_account
            score_txt = self.font_md.render(f"P{acc.player_id} SCORE {acc.score:07d}", True, (235, 245, 255))
            self.screen.blit(score_txt, (14, 12))

        stage_txt = self.font_md.render(
            f"S{sim.level.sector}/{len(sim.level_paths)} {sim.level.dreadnought_name} [{sim.difficulty.value}]", True, (255, 210, 110)
        )
        p = sim.lead_player
        shield_str = "■" * p.shield + "□" * max(0, p.max_shield - p.shield)
        shield_txt = self.font_md.render(f"SHIELD {shield_str}", True, (90, 225, 255))
        lives_txt = self.font_md.render(f"RAYS:{max(0, sim.active_account.lives)}", True, (110, 245, 180))

        stage_w=int(self.w*.29)
        if stage_txt.get_width()>stage_w:
            stage_txt=pygame.transform.smoothscale(stage_txt,(stage_w,max(1,round(stage_txt.get_height()*stage_w/stage_txt.get_width()))))
        self.screen.blit(stage_txt, (int(self.w * 0.42), 12))
        self.screen.blit(shield_txt, (int(self.w * 0.72), 12))
        if sim.player_mode != PlayerMode.TWO_COOP:
            self.screen.blit(lives_txt, (self.w - lives_txt.get_width() - 14, 12))

        # Bottom scanner bar
        bot_h = int(self.h * 0.085)
        bot_y = self.h - bot_h
        pygame.draw.rect(self.screen, (10, 14, 22), (0, bot_y, self.w, bot_h))
        pygame.draw.line(self.screen, (55, 80, 110), (0, bot_y), (self.w, bot_y), 2)

        scan_margin = int(self.w * 0.22)
        scan_w = self.w - scan_margin * 2
        scan_h = int(bot_h * 0.58)
        scan_y = bot_y + (bot_h - scan_h) // 2
        pygame.draw.rect(self.screen, (22, 30, 44), (scan_margin, scan_y, scan_w, scan_h))
        pygame.draw.rect(self.screen, (75, 105, 140), (scan_margin, scan_y, scan_w, scan_h), 1)

        deck_len = sim.level.deck_length
        rw_x = scan_margin + int((sim.level.runway_x / deck_len) * scan_w)
        rw_w = max(8, int((sim.level.runway_w / deck_len) * scan_w))
        pygame.draw.rect(
            self.screen, (80, 255, 140) if sim.land_now else (120, 130, 145), (rw_x, scan_y + 4, rw_w, scan_h - 8)
        )

        for target in sim.level.surface_targets:
            if target.alive:
                tx = scan_margin + int(target.x / deck_len * scan_w)
                pygame.draw.line(self.screen, (170, 155, 235), (tx, scan_y + 2), (tx, scan_y + 6), 2)
        for e in sim.enemies:
            ex = scan_margin + int((e.x / deck_len) * scan_w)
            pygame.draw.circle(self.screen, (255, 95, 75), (ex, scan_y + scan_h // 2), 2)
        for m in sim.mines:
            mx = scan_margin + int((m.x / deck_len) * scan_w)
            pygame.draw.circle(self.screen, (255, 210, 90), (mx, scan_y + scan_h // 2), 3)

        for pl in sim.players:
            if pl.alive:
                px = scan_margin + int(max(0, min(1, pl.x / deck_len)) * scan_w)
                col = (90, 235, 255) if pl.player_id == 1 else (255, 215, 85)
                pygame.draw.circle(self.screen, col, (px, scan_y + scan_h // 2), 4)

        if sim.phase == GamePhase.SELF_DESTRUCT:
            direction = "RIGHT >" if sim.escape_direction > 0 else "< LEFT"
            alert = self.font_sm.render(f"{direction} {max(0, sim.destruct_timer):.1f}s", True, (255, 110, 85))
            self.screen.blit(alert, (14, bot_y + 2))
        elif sim.land_now and int(sim.time_elapsed * 4) % 2 == 0:
            alert = self.font_md.render("LAND NOW!", True, (90, 255, 150))
            self.screen.blit(alert, (14, bot_y + (bot_h - alert.get_height()) // 2))

        remaining = sum(t.alive for t in sim.level.surface_targets)
        progress = self.font_sm.render(f"T:{remaining} W:{sim.waves_cleared}/{sim.required_waves}", True, (180, 190, 220))
        self.screen.blit(progress, (14, bot_y + bot_h - progress.get_height() - 2))

        view_short = "3D-SLANT" if self.proj_mode == ViewProjectionMode.OBLIQUE_3D else "2.5D-TOP"
        aud_short = (
            "OFF"
            if audio_mode == AudioMode.OFF
            else ("SFX" if audio_mode == AudioMode.SFX_ONLY else "SFX+VOX")
        )
        right_tag = self.font_sm.render(
            f"[V]{view_short} [M]{aud_short}", True, (150, 185, 220)
        )
        self.screen.blit(right_tag, (self.w - right_tag.get_width() - 12, bot_y + (bot_h - right_tag.get_height()) // 2))

    def _draw_radio_banner(self, sim: Simulation) -> None:
        if sim.radio_banner_timer <= 0.0 or not sim.radio_banner_text:
            return
        top_bar_h = int(self.h * 0.085)
        banner_h = max(28, int(self.h * 0.044))
        banner_w = min(self.w - 40, max(440, int(self.w * 0.62)))
        bx = (self.w - banner_w) // 2
        by = top_bar_h + 8

        pygame.draw.rect(self.screen, (12, 20, 34), (bx, by, banner_w, banner_h), border_radius=6)
        border_col = (255, 195, 70) if "WARNING" in sim.radio_banner_text or "ALERT" in sim.radio_banner_text or "CRITICAL" in sim.radio_banner_text else (80, 225, 255)
        pygame.draw.rect(self.screen, border_col, (bx, by, banner_w, banner_h), 2, border_radius=6)

        # Animated voice waveform bars on left side of radio box
        for k in range(5):
            amp = int((0.3 + 0.7 * abs(math.sin(sim.time_elapsed * 22.0 + k * 1.3))) * (banner_h - 10))
            wx = bx + 14 + k * 5
            wy = by + (banner_h - amp) // 2
            pygame.draw.rect(self.screen, border_col, (wx, wy, 3, max(3, amp)))

        msg = self.font_sm.render(f"CMD RADIO // {sim.radio_banner_text}", True, (240, 248, 255))
        self.screen.blit(msg, (bx + 48, by + (banner_h - msg.get_height()) // 2))

    def _render_title(self, sim: Simulation, mode_idx: int, modes: list[DisplayMode], audio_mode: AudioMode) -> None:
        self.screen.fill((8, 12, 22))

        # 1. Animated starfield & shaded planet horizon
        planet_x = int(self.w * 0.72)
        planet_y = int(self.h * 0.88)
        planet_r = int(self.h * 0.54)
        pygame.draw.circle(self.screen, (22, 58, 108), (planet_x, planet_y), planet_r)
        pygame.draw.circle(
            self.screen,
            (12, 38, 82),
            (planet_x + int(planet_r * 0.16), planet_y + int(planet_r * 0.10)),
            int(planet_r * 0.93),
        )
        pygame.draw.circle(self.screen, (65, 135, 210), (planet_x, planet_y), planet_r, 3)

        for i in range(95):
            layer = 1 + (i % 3 == 0)
            rx = ((i * 397) - sim.time_elapsed * (12.0 if layer == 1 else 28.0)) % self.w
            ry = (i * 211) % self.h
            shade = 135 if layer == 1 else 235
            pygame.draw.circle(self.screen, (shade, shade, min(255, shade + 25)), (int(rx), int(ry)), layer)

        # 2. Title & subtitle
        title = self.font_title.render("RAY NOVA", True, (90, 225, 255))
        sub = self.font_md.render(
            "2.5D / Oblique 3D Super-Scroller // Independent Retro Arcade Game", True, (165, 190, 220)
        )
        self.screen.blit(title, ((self.w - title.get_width()) // 2, int(self.h * 0.08)))
        self._center_text("2.5D / Oblique 3D Super-Scroller // Independent Retro Arcade Game", .17, self.font_md, (165,190,220))

        # 3. Hovering Cyan (P1) and Gold (P2) XF-14 Ray interceptors
        from entities import PlayerCraft
        hover = math.sin(sim.time_elapsed * 3.2) * 5.0 * self.proj.scale
        ship_y = self.h * 0.245 + hover
        p1_demo = PlayerCraft(player_id=1, facing=1)
        p2_demo = PlayerCraft(player_id=2, facing=1)
        draw_xf14_ray(
            self.screen,
            self.w * 0.5 - 48.0 * self.proj.scale,
            ship_y,
            self.w * 0.5 - 48.0 * self.proj.scale,
            ship_y + 18.0 * self.proj.scale,
            p1_demo,
            self.proj.scale,
            sim.time_elapsed,
        )
        draw_xf14_ray(
            self.screen,
            self.w * 0.5 + 48.0 * self.proj.scale,
            ship_y - hover * 0.6,
            self.w * 0.5 + 48.0 * self.proj.scale,
            ship_y - hover * 0.6 + 18.0 * self.proj.scale,
            p2_demo,
            self.proj.scale,
            sim.time_elapsed,
        )

        # 4. Configuration options
        mode = modes[mode_idx]
        opts = [
            f"[P] PLAYERS    : {sim.player_mode.value}",
            f"[D] DIFFICULTY : {sim.diff_params.name}",
            f"[V] CAMERA VIEW: {self.proj_mode.value}",
            f"[R] VIDEO MODE : {mode.label}",
            f"[M] AUDIO MODE : {audio_mode.value}   |   [F11] Fullscreen",
            "",
            "KEYBOARD: Arrows/WASD + Space/Z + Shift",
            "GAMEPAD: Stick/D-pad + A (Fire) + B (Roll)",
            "[H / X] HIGH SCORES   |   AUTO DEMO AFTER 18s",
            "PRESS [ENTER] OR [SPACE / A] TO LAUNCH",
            f"BEST: {sim.high_score:07d}   |   v{VERSION}   |   F1 HELP / F2 AUDIO",
        ]
        for idx, line in enumerate(opts):
            col = (90, 255, 160) if "LAUNCH" in line else (225, 235, 245)
            self._center_text(line, .31+idx*.052, self.font_md, col)

    def _draw_briefing_overlay(self, sim: Simulation) -> None:
        box = pygame.Rect(int(self.w * 0.12), int(self.h * 0.24), int(self.w * 0.76), int(self.h * 0.48))
        pygame.draw.rect(self.screen, (12, 18, 30), box)
        pygame.draw.rect(self.screen, (90, 220, 255), box, 2)

        pilot_label = (
            "CO-OP WINGMEN (P1 CYAN & P2 GOLD) — READY"
            if sim.player_mode == PlayerMode.TWO_COOP
            else f"PLAYER {sim.active_account.player_id} — GET READY! (LOOP {sim.active_account.loop_count})"
        )
        p_surf = self.font_lg.render(pilot_label, True, (255, 220, 95))
        self.screen.blit(p_surf, ((self.w - p_surf.get_width()) // 2, box.top + 22))

        for i, line in enumerate(sim.level.briefing):
            surf = self.font_md.render(line, True, (230, 240, 255))
            self.screen.blit(surf, (box.left + 24, box.top + 74 + i * 36))

        prompt = self.font_md.render("PRESS [SPACE] OR [ENTER] TO ENGAGE", True, (90, 255, 150))
        self.screen.blit(prompt, ((self.w - prompt.get_width()) // 2, box.bottom - 44))

    def _center_text(self, text, y, font, color, max_width=.94):
        img=font.render(text,True,color)
        limit=int(self.w*max_width)
        if img.get_width()>limit:
            img=pygame.transform.smoothscale(img,(limit,max(1,round(img.get_height()*limit/img.get_width()))))
        self.screen.blit(img,((self.w-img.get_width())//2,int(self.h*y)))

    def _draw_reactor_overlay(self, sim: Simulation) -> None:
        # During the short arming phase, leave the landing craft visible.
        if sim.reactor_arm_timer > 0:
            self._center_text("LANDING CONFIRMED — RELEASE FIRE", .20, self.font_lg, (125,255,169))
            self._center_text("Establishing reactor link...", .25, self.font_sm, (225,235,245))
            return
        box=pygame.Rect(int(self.w*.14),int(self.h*.21),int(self.w*.72),int(self.h*.58))
        pygame.draw.rect(self.screen,(14,20,31),box,border_radius=6)
        pygame.draw.rect(self.screen,(215,173,88),box,2,border_radius=6)
        self._center_text("REACTOR SABOTAGE",.245,self.font_lg,(255,215,95),.65)
        self._center_text("Press FIRE when the white marker reaches the green center.",.315,self.font_sm,(235,242,250),.66)
        self._center_text("Better timing = more bonus points. Timeout still triggers overload.",.365,self.font_sm,(180,200,215),.66)
        bar=pygame.Rect(int(self.w*.21),int(self.h*.455),int(self.w*.58),int(self.h*.065))
        for k in range(24):
            x=bar.left+round(bar.width*k/24); end=bar.left+round(bar.width*(k+1)/24)
            center=(k+.5)/24
            col=(62,171,111) if abs(center-.5)<=.14 else (142,109,55) if abs(center-.5)<.29 else (90,56,57)
            pygame.draw.rect(self.screen,col,(x,bar.top,max(1,end-x-2),bar.height))
        pygame.draw.line(self.screen,(198,255,219),(bar.centerx,bar.top-4),(bar.centerx,bar.bottom+4),2)
        x=bar.left+round(sim.reactor_cursor*bar.width)
        pygame.draw.line(self.screen,(255,255,255),(x,bar.top-8),(x,bar.bottom+8),max(2,round(self.proj.scale*3)))
        pygame.draw.polygon(self.screen,(255,255,255),[(x-6,bar.top-12),(x+6,bar.top-12),(x,bar.top-5)])
        accuracy=reactor_accuracy(sim.reactor_cursor)
        self._center_text(f"SYNC {accuracy:.0%}   |   BASE BONUS {reactor_bonus(accuracy):,}",.56,self.font_lg,(125,245,170),.65)
        fire="SPACE / ENTER (P2)" if sim.player_mode==PlayerMode.TWO_COOP else "SPACE / Z"
        self._center_text(f"{fire}  |  TIME {max(0.,sim.reactor_timer):.1f}s",.635,self.font_md,(255,215,110),.65)
        self._center_text("Then hold the escape arrow to fly off the carrier.",.705,self.font_sm,(225,235,245),.65)

    def _draw_finale(self, sim):
        # A brief geometric destruction burst behind the escaping craft, no halo effects.
        age=sim.stage_clear_age
        direction=sim.escape_direction
        edge=sim.level.deck_length if direction>0 else 0.
        for i in range(14):
            wx=edge-direction*(75+i*37); wy=180+(i*91)%390
            a=max(0.,min(.85,age-i*.023))
            if a<=0: continue
            # Angular scorch scars remain after the brief burst.
            q=self._quad(wx-19,wy-10,38,20,1,sim.camera_x,0,0)
            pygame.draw.polygon(self.screen,(27,24,25),q)
            if age>.85: continue
            x,y=self.proj.world_to_screen(wx,wy,18,sim.camera_x)
            for k in range(6):
                angle=k*math.tau/6+i*.7; r=(12+a*105)*self.proj.scale
                dx,dy=math.cos(angle),math.sin(angle)
                c=(255,227,155) if k%2 else (230,100,45)
                pygame.draw.line(self.screen,c,(x+dx*r*.5,y+dy*r*.5),(x+dx*r,y+dy*r),max(1,round(4*(1-a))))
        if age<=.85:
            self._center_text("CARRIER DESTROYED — ESCAPE CONFIRMED",.16,self.font_lg,(165,255,184))

    def _draw_stage_clear_overlay(self, sim: Simulation) -> None:
        box=pygame.Rect(int(self.w*.14),int(self.h*.26),int(self.w*.72),int(self.h*.48))
        pygame.draw.rect(self.screen,(12,20,32),box,border_radius=6)
        pygame.draw.rect(self.screen,(90,255,160),box,2,border_radius=6)
        self._center_text(f"{sim.level.dreadnought_name} DESTROYED",.30,self.font_lg,(90,255,160),.66)
        self._center_text(f"SECTOR {sim.level.sector}/{len(sim.level_paths)}  |  LOOP {sim.active_account.loop_count}",.37,self.font_md,(190,212,230),.66)
        self._center_text(f"{sim.reactor_result} — SYNC {sim.reactor_precision:.0%}  |  AWARDED +{sim.reactor_awarded:,}",.43,self.font_md,(255,225,120),.66)
        scores='  |  '.join(f"P{a.player_id}: {a.score:07d}" for a in (sim.accounts if sim.player_mode==PlayerMode.TWO_COOP else [sim.active_account]))
        self._center_text(scores,.51,self.font_md,(230,240,250),.66)
        self._center_text("MINERAL ARMADA DEFEATED — CAMPAIGN COMPLETE" if sim.active_account.level_idx==len(sim.level_paths)-1 else "NEXT SECTOR READY",.58,self.font_sm,(130,230,165),.66)
        self._center_text("ENTER: NEW LOOP  |  ESC: TITLE" if sim.active_account.level_idx==len(sim.level_paths)-1 else "ENTER: NEXT SECTOR  |  ESC: TITLE",.66,self.font_sm,(220,235,250),.66)

    def _draw_game_over_overlay(self, sim: Simulation) -> None:
        box = pygame.Rect(int(self.w * 0.22), int(self.h * 0.30), int(self.w * 0.56), int(self.h * 0.36))
        pygame.draw.rect(self.screen, (24, 12, 18), box)
        pygame.draw.rect(self.screen, (255, 90, 90), box, 3)

        t1 = self.font_lg.render("MISSION FAILED — ALL RAYS LOST", True, (255, 100, 100))
        if sim.player_mode != PlayerMode.ONE_PLAYER:
            t2 = self.font_md.render(
                f"P1 SCORE: {sim.accounts[0].score}   |   P2 SCORE: {sim.accounts[1].score}", True, (240, 240, 250)
            )
        else:
            t2 = self.font_md.render(f"FINAL SCORE: {sim.accounts[0].score}", True, (240, 240, 250))
        t3 = self.font_sm.render("ENTER / A: TITLE   |   F5 / X: RETRY", True, (210, 220, 235))
        self.screen.blit(t1, ((self.w - t1.get_width()) // 2, box.top + 30))
        self.screen.blit(t2, ((self.w - t2.get_width()) // 2, box.top + 86))
        self.screen.blit(t3, ((self.w - t3.get_width()) // 2, box.bottom - 44))

    def _draw_pause_overlay(self) -> None:
        box = pygame.Rect(int(self.w * .25), int(self.h * .37), int(self.w * .5), int(self.h * .26))
        pygame.draw.rect(self.screen, (10, 15, 25), box)
        pygame.draw.rect(self.screen, (120, 210, 255), box, 2)
        for i, label in enumerate(("PAUSED", "P — RESUME  |  F1 — HELP")):
            img = (self.font_lg if i == 0 else self.font_sm).render(label, True, (220, 240, 255))
            self.screen.blit(img, (box.centerx - img.get_width() // 2, box.top + 20 + i * int(box.height * .4)))

    def _draw_help_overlay(self) -> None:
        box = pygame.Rect(int(self.w * 0.14), int(self.h * 0.16), int(self.w * 0.72), int(self.h * 0.64))
        pygame.draw.rect(self.screen, (10, 15, 25), box)
        pygame.draw.rect(self.screen, (120, 210, 255), box, 2)
        lines = [
            "RAY NOVA — QUICK FLIGHT MANUAL (F1 TO CLOSE)",
            "",
            "• 1P / Hot-Seat : Arrows or WASD + Space/Z + Shift (Knife-Edge Roll)",
            "• 2P Co-Op      : P1 [WASD + Space + LShift] | P2 [Arrows + Enter + RShift]",
            "• [V]           : Switch Classic 2.5D <-> Oblique 3D Slant View live!",
            "• Shield        : Absorbs enemy hits; bulkheads are solid!",
            "• LAND NOW!     : Align with green RWY-01 & slow down to land",
            "• Reactor: release Fire, then press near center; escape toward HUD arrow!",
            "• [M] / [F11]   : Cycle Audio / Fullscreen",
            "• [F2] Audio mixer   [F3] FPS / frame diagnostics",
            "• Chain kills for x5; fly through SHIELD / RAPID / EMP capsules.",
            "• EMP: collect violet capsule to clear shots/mines and jam nearby fighters.",
            "• Near misses: dodge hostile bolts closely for bonus points.",
            "• Pad: stick/D-pad, A fire, B roll, Start pause; H scores.",
        ]
        for i, line in enumerate(lines):
            surf = self.font_sm.render(line, True, (230, 240, 255))
            self.screen.blit(surf, (box.left + 22, box.top + 12 + i * min(32, max(16,(box.height-24)//len(lines)))))

    def draw_diagnostics(self, label):
        img = self.font_sm.render(label, True, (155, 245, 190))
        rect = img.get_rect(bottomright=(self.w-8, self.h-8))
        pygame.draw.rect(self.screen, (10, 18, 25), rect.inflate(8, 6))
        self.screen.blit(img, rect)

    def draw_audio_settings(self, volumes, selected, audio_mode):
        box=pygame.Rect(int(self.w*.16),int(self.h*.20),int(self.w*.68),int(self.h*.60))
        pygame.draw.rect(self.screen,(12,18,30),box)
        pygame.draw.rect(self.screen,(108,191,218),box,2)
        def centered(label,y,font,color):
            img=font.render(label,True,color)
            self.screen.blit(img,(box.centerx-img.get_width()//2,y))
        centered('AUDIO MIXER',box.top+int(box.height*.06),self.font_lg,(205,238,250))
        centered('MASTER: '+audio_mode.value,box.top+int(box.height*.18),self.font_sm,(157,182,205))
        for i,(key,label) in enumerate(zip(('music','effects','engine','radio'),('MUSIC','SOUND FX','ENGINE','RADIO'))):
            y=box.top+int(box.height*(.31+i*.115)); value=volumes[key]
            color=(245,211,110) if selected==i else (180,198,216)
            img=self.font_sm.render(('> ' if selected==i else '  ')+label,True,color)
            self.screen.blit(img,(box.left+int(box.width*.06),y))
            bar=pygame.Rect(box.left+int(box.width*.40),y+3,int(box.width*.41),max(6,int(self.h*.014)))
            pygame.draw.rect(self.screen,(42,51,66),bar)
            if value: pygame.draw.rect(self.screen,color,(bar.x,bar.y,max(1,int(bar.width*value/100)),bar.height))
            img=self.font_sm.render(f'{value:3d}%',True,color); self.screen.blit(img,(box.right-img.get_width()-int(box.width*.04),y))
        centered('UP/DOWN SELECT  LEFT/RIGHT ADJUST',box.top+int(box.height*.81),self.font_sm,(198,214,226))
        centered('HOME RESET  F2 / ENTER / ESC CLOSE',box.top+int(box.height*.90),self.font_sm,(198,214,226))


    def _arcade_panel(self, title, subtitle):
        box = pygame.Rect(int(self.w*.09), int(self.h*.075), int(self.w*.82), int(self.h*.85))
        pygame.draw.rect(self.screen, (10,18,30), box)
        pygame.draw.rect(self.screen, (95,205,236), box, 2)
        self._center_text(title,.105,self.font_lg,(125,225,250),.78)
        self._center_text(subtitle,.18,self.font_sm,(175,195,215),.78)
        return box

    def draw_scores(self, rows, legacy_best=0):
        self._arcade_panel('HALL OF FAME', 'TOP 10 PILOT SCORES  //  ALL DIFFICULTIES & MODES')
        self._center_text('RANK  ID       SCORE  DIFF  MODE  PILOT',.25,self.font_sm,(160,195,210),.76)
        for i in range(10):
            if i < len(rows):
                r=rows[i]
                mode={'1 PLAYER':'1P','2P ALTERNATING (HOT-SEAT)':'2A','2P CO-OP WINGMEN':'2C'}[r['mode']]
                label=f"{i+1:>2}    {r['initials']}  {r['score']:>10,}  {r['difficulty'][:3]:>3}   {mode:>2}    P{r['pilot']}"
            else: label=f'{i+1:>2}    ---           -  ---   --    --'
            self._center_text(label,.302+i*.046,self.font_sm,(255,220,130) if i==0 and rows else (220,235,245),.76)
        self._center_text(f'LEGACY BEST (PRE-TABLE): {legacy_best:,}',.795,self.font_sm,(150,175,196),.76)
        self._center_text('H / ENTER / ESC: BACK',.865,self.font_sm,(126,235,172),.76)

    def draw_initials(self, record, editor):
        self._arcade_panel('NEW HIGH SCORE', f"P{record['pilot']}  //  {record['difficulty']}  //  {record['score']:,} POINTS")
        self._center_text('ENTER YOUR INITIALS',.30,self.font_md,(220,235,245),.76)
        for i,char in enumerate(editor.name):
            x=int(self.w*(.38+i*.12)); y=int(self.h*.47)
            rect=pygame.Rect(x-int(self.w*.045),y-int(self.h*.075),int(self.w*.09),int(self.h*.15))
            pygame.draw.rect(self.screen,(27,53,68) if i==editor.cursor else (21,30,43),rect)
            pygame.draw.rect(self.screen,(255,215,105) if i==editor.cursor else (100,145,170),rect,2)
            img=self.font_title.render(char,True,(255,225,130) if i==editor.cursor else (220,235,245))
            self.screen.blit(img,img.get_rect(center=rect.center))
        self._center_text('TYPE A-Z / 0-9 OR USE ARROWS / D-PAD',.64,self.font_sm,(190,215,232),.76)
        self._center_text('ENTER / A: SAVE   |   ESC / B: SKIP',.76,self.font_md,(130,235,170),.76)

    def draw_attract(self):
        box=pygame.Rect(0,int(self.h*.88),self.w,int(self.h*.12))
        pygame.draw.rect(self.screen,(10,19,30),box)
        pygame.draw.line(self.screen,(95,205,235),box.topleft,box.topright,2)
        self._center_text('DEMO // ATTRACT MODE',.895,self.font_md,(255,215,110),.95)
        self._center_text('PRESS ANY KEY OR GAMEPAD CONTROL TO RETURN',.94,self.font_sm,(220,235,245),.95)
