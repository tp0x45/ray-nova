"""Deterministic fixed-timestep game simulation supporting 1P, 2P Alternating, and 2P Co-Op."""

from enum import Enum
import math
import random
from pathlib import Path
from config import (DECK_BOTTOM_Y, DECK_TOP_Y, DIFFICULTY_PRESETS, Difficulty, PlayerMode,
    MAX_SPEED_X, CRUISE_SPEED_X, ACCEL_X, STRAFE_SPEED_Y, FLIP_DURATION, FLIP_LIFT,
    REACTOR_ARM_DELAY, ESCAPE_SECONDS, ESCAPE_MARGIN, EXTRA_LIFE_INTERVAL)
from entities import (
    EnemyFighter,
    FloatingText,
    HomingMine,
    LevelSpec,
    Particle,
    PlayerAccount,
    PlayerCraft,
    PlayerInput,
    Projectile,
)
from loader import load_level
from mission import reactor_accuracy, reactor_bonus, rating
import arcade
import formations


class GamePhase(str, Enum):
    TITLE = "TITLE"
    BRIEFING = "BRIEFING"
    PLAYING = "PLAYING"
    REACTOR_MINIGAME = "REACTOR_MINIGAME"
    SELF_DESTRUCT = "SELF_DESTRUCT"
    STAGE_CLEAR = "STAGE_CLEAR"
    GAME_OVER = "GAME_OVER"


class Simulation:
    MAX_SPEED_X = MAX_SPEED_X
    CRUISE_SPEED_X = CRUISE_SPEED_X
    ACCEL_X = ACCEL_X
    STRAFE_SPEED_Y = STRAFE_SPEED_Y

    def __init__(self, level_paths: list[Path], difficulty: Difficulty = Difficulty.MEDIUM) -> None:
        self.level_paths = level_paths
        self.difficulty = difficulty
        self.diff_params = DIFFICULTY_PRESETS[difficulty]
        self.player_mode = PlayerMode.ONE_PLAYER
        self.rng = random.Random(42)

        self.phase = GamePhase.TITLE
        self.high_score = 0

        # Accounts for 1P and 2P Alternating
        self.accounts: list[PlayerAccount] = [PlayerAccount(1), PlayerAccount(2)]
        self.active_account_idx = 0

        # Active stage entities
        self.level: LevelSpec = load_level(level_paths[0])
        self.players: list[PlayerCraft] = [PlayerCraft(player_id=1)]
        self.camera_x = 0.0
        self.enemies: list[EnemyFighter] = []
        self.mines: list[HomingMine] = []
        self.projectiles: list[Projectile] = []
        self.particles: list[Particle] = []
        self.powerups: list[arcade.PowerUp] = []
        self.emp_pulses: list[arcade.EmpPulse] = []
        self.arcade_kills = 0
        self.drop_index = 0
        self.floating_texts: list[FloatingText] = []
        self.sound_events: list[str] = []
        self.radio_events: list[str] = []
        self.radio_banner_text: str = ""
        self.radio_banner_timer: float = 0.0
        self.radio_cooldown: float = 0.0

        self.wave_timer = 2.6
        self.wave_warned = False
        self.wave_counter = 0
        self.wave_kills: dict[int, int] = {}
        self.mine_spawn_timer = 5.0
        self.waves_cleared = 0
        self.required_waves = 4

        self.land_now = False
        self.reactor_cursor = 0.0
        self.reactor_dir = 1.0
        self.reactor_timer = 7.0
        self.reactor_bonus = 0
        self.reactor_result = ""
        self.reactor_precision = 0.0
        self.reactor_awarded = 0
        self.stage_clear_age = 0.0
        self.reactor_arm_timer = REACTOR_ARM_DELAY
        self.reactor_previous_fire = [True, True]
        self.reactor_pilot_id = 1
        self.escape_direction = 1
        self.hotseat_progress = {}
        self.destruct_timer = 0.0
        self.screen_shake = 0.0
        self.time_elapsed = 0.0

    @property
    def active_account(self) -> PlayerAccount:
        return self.accounts[self.active_account_idx]

    @property
    def lead_player(self) -> PlayerCraft:
        for p in self.players:
            if p.alive:
                return p
        return self.players[0]

    def emit_sound(self, name: str) -> None:
        self.sound_events.append(name)

    def consume_sounds(self) -> list[str]:
        out = list(self.sound_events)
        self.sound_events.clear()
        return out

    def emit_radio(self, key: str) -> None:
        self.radio_events.append(key)

    def consume_radio(self) -> list[str]:
        out = list(self.radio_events)
        self.radio_events.clear()
        return out

    def set_radio_banner(self, text: str, duration: float = 2.8) -> None:
        if text:
            self.radio_banner_text = text
            self.radio_banner_timer = duration

    def start_new_game(self, difficulty: Difficulty, player_mode: PlayerMode) -> None:
        self.difficulty = difficulty
        self.diff_params = DIFFICULTY_PRESETS[difficulty]
        self.player_mode = player_mode

        lives = self.diff_params.starting_lives
        self.accounts = [
            PlayerAccount(player_id=1, score=0, lives=lives, next_extra_life=EXTRA_LIFE_INTERVAL, level_idx=0, loop_count=1),
            PlayerAccount(player_id=2, score=0, lives=lives, next_extra_life=EXTRA_LIFE_INTERVAL, level_idx=0, loop_count=1),
        ]
        self.active_account_idx = 0
        self.hotseat_progress.clear()
        self._load_current_account_stage()

    def _load_current_account_stage(self) -> None:
        acc = self.active_account
        lvl_path = self.level_paths[acc.level_idx % len(self.level_paths)]
        self.level = load_level(lvl_path)
        self._reset_stage_entities()
        if self.player_mode == PlayerMode.TWO_ALTERNATING:
            progress = self.hotseat_progress.get((acc.player_id, acc.level_idx, acc.loop_count))
            if progress:
                hp, self.waves_cleared, self.land_now = progress
                for target, remaining in zip(self.level.surface_targets, hp):
                    target.hp = remaining
                    target.alive = remaining > 0
        self.phase = GamePhase.BRIEFING

    def _remember_hotseat_progress(self):
        acc = self.active_account
        self.hotseat_progress[(acc.player_id, acc.level_idx, acc.loop_count)] = (
            [t.hp if t.alive else 0 for t in self.level.surface_targets], self.waves_cleared, self.land_now)

    def _reset_stage_entities(self) -> None:
        sh = self.diff_params.max_shield
        if self.player_mode == PlayerMode.TWO_COOP:
            self.players = [
                PlayerCraft(player_id=1, x=340.0, y=310.0, vx=200.0, facing=1, invuln_timer=2.5, shield=sh, max_shield=sh),
                PlayerCraft(player_id=2, x=340.0, y=440.0, vx=200.0, facing=1, invuln_timer=2.5, shield=sh, max_shield=sh),
            ]
        else:
            pid = self.active_account.player_id
            self.players = [
                PlayerCraft(player_id=pid, x=340.0, y=375.0, vx=200.0, facing=1, invuln_timer=2.5, shield=sh, max_shield=sh)
            ]

        if self.player_mode == PlayerMode.TWO_COOP:
            for craft in self.players:
                if self.accounts[craft.player_id - 1].lives <= 0:
                    craft.alive = False
                    craft.shield = 0
        self.camera_x = 0.0
        self.reactor_bonus = 0
        self.reactor_result = ""
        self.reactor_precision = 0.0
        self.reactor_awarded = 0
        self.stage_clear_age = 0.0
        self.destruct_timer = 0.0
        self.enemies.clear()
        self.mines.clear()
        self.projectiles.clear()
        self.particles.clear()
        self.powerups.clear()
        self.emp_pulses.clear()
        self.arcade_kills = 0
        self.drop_index = 0
        self.floating_texts.clear()
        self.sound_events.clear()
        self.radio_events.clear()
        self.radio_banner_text = ""
        self.radio_banner_timer = 0.0
        self.radio_cooldown = 0.0
        self.wave_timer = 2.8
        self.wave_warned = False
        self.wave_counter = 0
        self.wave_kills.clear()
        self.waves_cleared = 0
        self.mine_spawn_timer = 5.5
        self.land_now = False
        self.screen_shake = 0.0

    def advance_after_stage_clear(self) -> None:
        acc = self.active_account
        self.hotseat_progress.pop((acc.player_id, acc.level_idx, acc.loop_count), None)
        acc.level_idx += 1
        if acc.level_idx >= len(self.level_paths):
            acc.level_idx = 0
            acc.loop_count += 1

        if self.player_mode == PlayerMode.TWO_ALTERNATING:
            other_idx = 1 - self.active_account_idx
            if self.accounts[other_idx].lives > 0:
                self.active_account_idx = other_idx

        self._load_current_account_stage()

    def award_points(
        self,
        base_points: int,
        owner_id: int = 1,
        x: float | None = None,
        y: float | None = None,
        label: str | None = None,
    ) -> int:
        pts = int(round(base_points * self.diff_params.score_mult / 10.0) * 10)
        acc = self.accounts[owner_id - 1] if self.player_mode == PlayerMode.TWO_COOP else self.active_account
        acc.score += pts
        if acc.score > self.high_score:
            self.high_score = acc.score
        if x is not None and y is not None:
            txt = label if label else f"+{pts}"
            col = (110, 240, 255) if owner_id == 1 else (255, 220, 95)
            self.floating_texts.append(FloatingText(x=x, y=y - 12.0, text=txt, color=col))
        while acc.score >= acc.next_extra_life:
            acc.lives += 1
            acc.next_extra_life += EXTRA_LIFE_INTERVAL
            lp = self.lead_player
            self.floating_texts.append(
                FloatingText(x=lp.x, y=lp.y - 36.0, text=f"P{acc.player_id} 1UP!", color=(90, 255, 160), life=1.4)
            )
        return pts

    def step(self, dt: float, p1_input: PlayerInput, p2_input: PlayerInput, view_width: float) -> None:
        self.time_elapsed += dt
        for pulse in self.emp_pulses: pulse.age += dt
        self.emp_pulses = [pulse for pulse in self.emp_pulses if pulse.age < arcade.EMP_EFFECT_SECONDS]
        if self.screen_shake > 0.0:
            self.screen_shake = max(0.0, self.screen_shake - dt * 18.0)
        if self.radio_banner_timer > 0.0:
            self.radio_banner_timer = max(0.0, self.radio_banner_timer - dt)
        if self.radio_cooldown > 0.0:
            self.radio_cooldown = max(0.0, self.radio_cooldown - dt)

        inputs = [p1_input, p2_input] if self.player_mode == PlayerMode.TWO_COOP else [p1_input]

        if self.phase == GamePhase.PLAYING:
            self._step_playing(dt, inputs, view_width)
        elif self.phase == GamePhase.REACTOR_MINIGAME:
            self._step_reactor(dt, inputs)
            if self.phase == GamePhase.REACTOR_MINIGAME:
                pilot = next(p for p in self.players if p.player_id == self.reactor_pilot_id)
                target = max(0., min(self.level.deck_length-view_width, pilot.x-view_width*.5))
                self.camera_x += (target-self.camera_x)*min(1.,dt*8.)
        elif self.phase == GamePhase.SELF_DESTRUCT:
            self._step_self_destruct(dt, inputs, view_width)
        elif self.phase == GamePhase.STAGE_CLEAR:
            self.stage_clear_age += dt
            edge = self.level.deck_length if self.escape_direction > 0 else 0.
            target = edge-view_width*(.65 if self.escape_direction>0 else .35)
            self.camera_x += (target-self.camera_x)*min(1.,dt*5.)
            self._update_particles_and_text(dt)

    def _step_playing(self, dt: float, inputs: list[PlayerInput], view_width: float) -> None:
        for idx, p in enumerate(self.players):
            self._update_player(dt, p, inputs[idx], allow_landing=True)
            if self.phase != GamePhase.PLAYING:
                return
        self._tether_players(view_width)
        self._update_camera(dt, view_width)
        self._update_spawners(dt, view_width)
        self._update_enemies(dt, view_width)
        self._update_mines(dt)
        self._update_surface_targets(dt, view_width)
        self._update_projectiles(dt, view_width)
        self._update_powerups(dt)
        self._update_particles_and_text(dt)
        self._check_land_threshold()

    @property
    def escape_boundary(self) -> float:
        return self.level.deck_length + ESCAPE_MARGIN if self.escape_direction == 1 else -ESCAPE_MARGIN

    def _step_self_destruct(self, dt: float, inputs: list[PlayerInput], view_width: float) -> None:
        self.destruct_timer -= dt
        for idx, p in enumerate(self.players):
            if not p.alive or p.escaped:
                continue
            self._update_player(dt, p, inputs[idx], allow_landing=False)
            if (p.x - self.escape_boundary) * self.escape_direction >= -1e-6:
                p.escaped = True
                self.emit_sound("land_ready")
        self._update_camera(dt, view_width)
        self._update_particles_and_text(dt)
        urgency = 1.0 - max(0.0, self.destruct_timer) / max(ESCAPE_SECONDS, 0.001)
        if self.rng.random() < 1.0 - (1.0 - (0.16 + 0.44 * urgency)) ** (dt * 60):
            bias = 0.70 if self.escape_direction > 0 else 0.30
            ex = max(0.0, min(self.level.deck_length, self.camera_x + self.rng.uniform(40.0, view_width - 40.0) * (1.15 - urgency * 0.2)))
            if self.rng.random() < 0.55:
                ex = max(0.0, min(self.level.deck_length, self.camera_x + view_width * bias + self.rng.uniform(-140.0, 110.0)))
            ey = self.rng.uniform(DECK_TOP_Y + 20.0, DECK_BOTTOM_Y - 20.0)
            burst = int(12 + 18 * urgency)
            self._spawn_explosion(ex, ey, count=burst, palette=[(255, 210, 90), (255, 110, 40), (255, 255, 255)])
            if self.rng.random() < 0.30 + 0.35 * urgency:
                self._spawn_explosion(ex + self.rng.uniform(-18.0, 18.0), ey + self.rng.uniform(-18.0, 18.0), count=max(8, burst // 2), palette=[(255, 255, 255), (255, 190, 90), (255, 90, 40)])
            self.screen_shake = max(self.screen_shake, 4.0 + urgency * 4.5)
            if self.rng.random() < 0.20 + 0.40 * urgency:
                self.emit_sound("boom_small")
        survivors = [p for p in self.players if p.alive]
        if survivors and all(p.escaped for p in survivors):
            self._award_escape_bonus(survivors)
            self.emit_sound("escape_ok")
            self.emit_sound("stage_clear")
            self._finish_stage()
        elif self.destruct_timer <= 0.0:
            for p in survivors:
                if not p.escaped:
                    p.invuln_timer = 0.0
                    self._damage_player(p, fatal_wall=True)
            if any(p.escaped for p in survivors):
                self._award_escape_bonus([p for p in survivors if p.escaped])
                self.emit_sound("escape_ok")
                self.emit_sound("stage_clear")
                self._finish_stage()
            else:
                # Failed escape costs one craft; retry the sector (or hand off).
                if self.player_mode == PlayerMode.TWO_ALTERNATING:
                    acc = self.active_account
                    self.hotseat_progress.pop((acc.player_id, acc.level_idx, acc.loop_count), None)
                    other = 1 - self.active_account_idx
                    if self.accounts[other].lives > 0:
                        self.active_account_idx = other
                relevant = self.accounts if self.player_mode == PlayerMode.TWO_COOP else [self.active_account]
                if any(a.lives > 0 for a in relevant):
                    self._load_current_account_stage()
                else:
                    self.phase = GamePhase.GAME_OVER

    def _finish_stage(self):
        self.stage_clear_age = 0.0
        self.phase = GamePhase.STAGE_CLEAR
        self.screen_shake = max(self.screen_shake, 7.0)

    def _award_escape_bonus(self, escaped):
        pilot = next((p for p in escaped if p.player_id == self.reactor_pilot_id), escaped[0])
        self.reactor_awarded = self.award_points(self.reactor_bonus, owner_id=pilot.player_id)

    def _step_reactor(self, dt: float, inputs: list[PlayerInput]) -> None:
        pressed = [inp.fire for inp in inputs]
        edge = any(p.alive and f and not old for p, f, old in zip(self.players, pressed, self.reactor_previous_fire))
        self.reactor_previous_fire = pressed
        if self.reactor_arm_timer > 0.0:
            self.reactor_arm_timer = max(0.0, self.reactor_arm_timer - dt)
            return
        selected_cursor = self.reactor_cursor
        self.reactor_timer -= dt
        self.reactor_cursor += self.reactor_dir * dt * 1.65
        if self.reactor_cursor >= 1.0:
            self.reactor_cursor = 1.0
            self.reactor_dir = -1.0
        elif self.reactor_cursor <= 0.0:
            self.reactor_cursor = 0.0
            self.reactor_dir = 1.0
        if edge or self.reactor_timer <= 0.0:
            accuracy = reactor_accuracy(selected_cursor) if edge else 0.0
            self.reactor_bonus = reactor_bonus(accuracy)
            self.reactor_precision = accuracy
            self.reactor_result = rating(accuracy) if edge else "TIMEOUT"
            self.emit_sound("boom_large")
            self.emit_radio("reactor_blown")
            pilot = next(p for p in self.players if p.player_id == self.reactor_pilot_id)
            self.escape_direction = 1 if pilot.x >= self.level.deck_length / 2 else -1
            # Rally living wingmen at the runway so both have a fair escape.
            for p in self.players:
                if p.alive:
                    p.x = pilot.x
                    p.facing = self.escape_direction
                    p.vx = 440.0 * p.facing
                    p.flip_timer = 0.0
                    p.z = 26.0
                    p.invuln_timer = ESCAPE_SECONDS + 1.0
                    p.escaped = False
            self.projectiles.clear()
            self.destruct_timer = ESCAPE_SECONDS
            self.emit_sound("alarm")
            self.phase = GamePhase.SELF_DESTRUCT

    def _update_player(self, dt: float, p: PlayerCraft, inp: PlayerInput, allow_landing: bool) -> None:
        if not p.alive:
            p.respawn_timer -= dt
            if p.respawn_timer <= 0.0:
                if self.player_mode == PlayerMode.TWO_COOP:
                    acc = self.accounts[p.player_id - 1]
                    if acc.lives <= 0:
                        if all(a.lives <= 0 for a in self.accounts) and all(not pl.alive for pl in self.players):
                            self.phase = GamePhase.GAME_OVER
                        return
                    p.alive = True
                    p.x = self.lead_player.x if any(pl.alive for pl in self.players) else p.x
                    p.y = 320.0 if p.player_id == 1 else 430.0
                    p.vx = 200.0 * p.facing
                    p.vy = 0.0
                    p.edge_roll = 0.0
                    p.shield = p.max_shield
                    p.invuln_timer = 2.8
                    if acc.lives == 1:
                        self.emit_radio("last_ray")
                    return

                # 1P or 2P Alternating turn logic
                acc = self.active_account
                if self.player_mode == PlayerMode.TWO_ALTERNATING:
                    other_idx = 1 - self.active_account_idx
                    if self.accounts[other_idx].lives > 0:
                        self._remember_hotseat_progress()
                        self.active_account_idx = other_idx
                        self._load_current_account_stage()
                        return
                if acc.lives <= 0:
                    self.phase = GamePhase.GAME_OVER
                    return

                p.alive = True
                p.y = 375.0
                p.vx = 200.0 * p.facing
                p.vy = 0.0
                p.edge_roll = 0.0
                p.shield = p.max_shield
                p.invuln_timer = 2.8
                self.mines.clear()
                if acc.lives == 1:
                    self.emit_radio("last_ray")
            return

        if self.phase == GamePhase.PLAYING:
            p.combo_timer = max(0., p.combo_timer - dt)
            if p.combo_timer <= 0.: p.combo_chain = 0
            p.rapid_timer = max(0., p.rapid_timer - dt)
            p.near_cooldown = max(0., p.near_cooldown - dt)
        if p.invuln_timer > 0.0:
            p.invuln_timer = max(0.0, p.invuln_timer - dt)
        if p.fire_cooldown > 0.0:
            p.fire_cooldown = max(0.0, p.fire_cooldown - dt)
        if p.shield_flash > 0.0:
            p.shield_flash = max(0.0, p.shield_flash - dt)

        desired_dir = 0
        if inp.right and not inp.left:
            desired_dir = 1
        elif inp.left and not inp.right:
            desired_dir = -1

        if p.flip_timer <= 0.0 and desired_dir and desired_dir != p.facing:
            p.flip_target = desired_dir
            p.flip_start_vx = p.vx
            p.flip_timer = FLIP_DURATION
            self.emit_sound("flip")
        if p.flip_timer > 0.0:
            p.flip_timer = max(0.0, p.flip_timer - dt)
            progress = 1.0 - p.flip_timer / FLIP_DURATION
            target_vx = p.flip_target * max(self.CRUISE_SPEED_X, abs(p.flip_start_vx) * 0.75)
            p.vx = p.flip_start_vx + (target_vx - p.flip_start_vx) * progress
            if p.vx * p.flip_target >= 0 or p.flip_timer <= 0:
                p.facing = p.flip_target
            p.z = 26.0 + FLIP_LIFT * math.sin(math.pi * progress)
        elif desired_dir:
            p.vx += desired_dir * self.ACCEL_X * dt
        else:
            target_vx = p.facing * self.CRUISE_SPEED_X
            p.vx += (target_vx - p.vx) * min(1.0, dt * 2.8)

        p.vx = max(-self.MAX_SPEED_X, min(self.MAX_SPEED_X, p.vx))

        move_y = (-1.0 if inp.up else 0.0) + (1.0 if inp.down else 0.0)
        p.vy = move_y * self.STRAFE_SPEED_Y
        target_bank = move_y * 0.55
        p.bank_angle += (target_bank - p.bank_angle) * min(1.0, dt * 12.0)

        wants_roll = inp.roll or (inp.fire and move_y != 0.0)
        target_roll = 1.0 if wants_roll else 0.0
        p.edge_roll += (target_roll - p.edge_roll) * min(1.0, dt * 15.0)

        p.x += p.vx * dt
        p.y += p.vy * dt

        if self.phase == GamePhase.SELF_DESTRUCT:
            p.x = max(-ESCAPE_MARGIN, min(self.level.deck_length + ESCAPE_MARGIN, p.x))
        else:
            p.x = max(80.0, min(self.level.deck_length - 80.0, p.x))
        p.y = max(DECK_TOP_Y + 26.0, min(DECK_BOTTOM_Y - 26.0, p.y))

        # Rate-normalized exhaust probability (baseline at 60 simulation Hz).
        if self.rng.random() < 1.0 - (1.0 - 0.85) ** (dt * 60):
            trail_cols = [(90, 225, 255), (180, 245, 255)] if p.player_id == 1 else [(255, 200, 75), (255, 240, 175)]
            for nozzle_offset in (-6.0, 6.0):
                self.particles.append(
                    Particle(
                        x=p.x - p.facing * 27.0,
                        y=p.y + nozzle_offset * (1.0 - 0.7 * p.edge_roll) + self.rng.uniform(-2.0, 2.0),
                        vx=-p.facing * self.rng.uniform(95.0, 190.0),
                        vy=self.rng.uniform(-14.0, 14.0),
                        life=0.20,
                        max_life=0.20,
                        color=self.rng.choice(trail_cols),
                        size=3.2,
                    )
                )

        if inp.fire and p.fire_cooldown <= 0.0 and p.flip_timer <= 0.0:
            p.fire_cooldown = arcade.RAPID_INTERVAL if p.rapid_timer > 0. and self.phase == GamePhase.PLAYING else 0.13
            self.emit_sound("laser")
            bolt_vx = p.vx + p.facing * 800.0
            wing_offset = 12.0 * (1.0 - 0.7 * p.edge_roll)
            self.projectiles.append(
                Projectile(x=p.x + p.facing * 26.0, y=p.y - wing_offset, vx=bolt_vx, vy=0.0, from_player=True, owner_id=p.player_id)
            )
            self.projectiles.append(
                Projectile(x=p.x + p.facing * 26.0, y=p.y + wing_offset, vx=bolt_vx, vy=0.0, from_player=True, owner_id=p.player_id)
            )

        if allow_landing and self.land_now:
            rw_x1 = self.level.runway_x - 20.0
            rw_x2 = self.level.runway_x + self.level.runway_w + 20.0
            rw_y1 = self.level.runway_y - self.level.runway_h * 0.55
            rw_y2 = self.level.runway_y + self.level.runway_h * 0.55
            if rw_x1 <= p.x <= rw_x2 and rw_y1 <= p.y <= rw_y2 and abs(p.vx) < 480.0:
                self.reactor_cursor = 0.20
                self.reactor_dir = 1.0
                self.reactor_timer = 7.0
                self.reactor_arm_timer = REACTOR_ARM_DELAY
                self.reactor_previous_fire = [True, True]
                self.reactor_pilot_id = p.player_id
                self.powerups.clear()
                self.emp_pulses.clear()
                for craft in self.players:
                    craft.combo_chain = 0; craft.combo_timer = 0.; craft.rapid_timer = 0.
                self.emit_radio("touchdown")
                self.phase = GamePhase.REACTOR_MINIGAME
                return

        if p.invuln_timer <= 0.0:
            for wall in self.level.walls:
                if self._aabb_overlap(
                    p.x - p.half_length,
                    p.y - p.half_width,
                    p.half_length * 2.0,
                    p.half_width * 2.0,
                    wall.x,
                    wall.y,
                    wall.w,
                    wall.h,
                ):
                    self._damage_player(p, fatal_wall=True)
                    return

    def _damage_player(self, p: PlayerCraft, fatal_wall: bool = False) -> None:
        if not p.alive or p.invuln_timer > 0.0:
            return
        p.combo_chain = 0
        p.combo_timer = 0.
        if not fatal_wall and p.shield > 1:
            p.shield -= 1
            p.shield_flash = 0.45
            p.invuln_timer = 1.1
            self.screen_shake = max(self.screen_shake, 6.0)
            self.emit_sound("shield_hit")
            if p.shield == 1:
                self.emit_radio("shield_low")
            self.floating_texts.append(
                FloatingText(x=p.x, y=p.y - 26.0, text=f"P{p.player_id} SHIELD {p.shield}/{p.max_shield}", color=(110, 225, 255))
            )
            self._spawn_explosion(p.x, p.y, count=10, palette=[(90, 225, 255), (200, 245, 255)])
            return

        p.shield = 0
        p.rapid_timer = 0.
        p.near_cooldown = 0.
        p.alive = False
        p.respawn_timer = 1.8
        acc = self.accounts[p.player_id - 1] if self.player_mode == PlayerMode.TWO_COOP else self.active_account
        acc.lives = max(0, acc.lives - 1)
        self.screen_shake = 10.0
        self.emit_sound("player_death")
        self._spawn_explosion(p.x, p.y, count=36, palette=[(255, 240, 160), (255, 130, 50), (90, 210, 255)])

    def _tether_players(self, view_width: float) -> None:
        alive = [p for p in self.players if p.alive]
        if self.player_mode != PlayerMode.TWO_COOP or len(alive) < 2:
            return
        left, right = sorted(alive, key=lambda p: p.x)
        # Margin accommodates oblique projection shear as well as ship width.
        max_span = max(80.0, view_width - 280.0)
        excess = right.x - left.x - max_span
        if excess > 0:
            left.x += excess / 2
            right.x -= excess / 2

    def _update_camera(self, dt: float, view_width: float) -> None:
        alive = [p for p in self.players if p.alive and not p.escaped] or [p for p in self.players if p.alive] or self.players[:1]
        avg_x = sum(p.x for p in alive) / len(alive)
        lead = alive[0]
        lookahead = lead.facing * view_width * (0.12 + 0.16 * min(1.0, abs(lead.vx) / self.MAX_SPEED_X))
        target = avg_x - view_width * 0.5 + lookahead
        escaping = self.phase == GamePhase.SELF_DESTRUCT
        low = -view_width * 0.5 if escaping else 0.0
        high = max(low, self.level.deck_length - view_width * (0.5 if escaping else 1.0))
        target = max(low, min(high, target))
        self.camera_x += (target - self.camera_x) * min(1.0, dt * 8.0)
        if len(alive) > 1 and not escaping:
            self.camera_x = max(max(p.x for p in alive) - view_width + 140.0, min(min(p.x for p in alive) - 140.0, self.camera_x))
            self.camera_x = max(low, min(high, self.camera_x))

    def _update_spawners(self, dt: float, view_width: float) -> None:
        lp = self.lead_player
        self.wave_timer -= dt

        # Commander radio early-warning 1.1s before every 2nd wave (respecting cooldown so comms stay crisp)
        if self.wave_timer <= 1.1 and not self.wave_warned and len(self.enemies) < 8:
            self.wave_warned = True
            next_wave = self.wave_counter + 1
            if next_wave % 2 == 1 and self.radio_cooldown <= 0.0:
                self.radio_cooldown = 10.0
                profile = formations.PROFILES[formations.pattern_for(self.level.sector, next_wave)]
                self.emit_radio({'scout':'bogeys','interceptor':'bandits','drone':'drones'}[profile.kind])

        if self.wave_timer <= 0.0 and len(self.enemies) < 8:
            self.wave_timer = self.diff_params.wave_interval_sec
            self.wave_warned = False
            self.wave_counter += 1
            self.wave_kills[self.wave_counter] = 0
            pattern = formations.pattern_for(self.level.sector, self.wave_counter)
            profile = formations.PROFILES[pattern]
            spawn_right = lp.facing >= 0
            direction = 1 if spawn_right else -1
            base_x = self.camera_x + (view_width + 60.0 if spawn_right else -60.0)
            loop_mult = 1.0 + 0.12 * (self.active_account.loop_count - 1)
            vx = -direction * 205.0 * self.diff_params.enemy_speed_mult * loop_mult * profile.speed
            base_y = formations.center_y(pattern, self.rng.uniform(DECK_TOP_Y + 95., DECK_BOTTOM_Y - 95.))
            for i, (offset_x, offset_y, phase) in enumerate(formations.slots(pattern)):
                self.enemies.append(EnemyFighter(
                    x=base_x+direction*offset_x, y=base_y+offset_y+math.sin(phase)*profile.amplitude,
                    vx=vx, base_y=base_y+offset_y, phase=phase,
                    amp=profile.amplitude, freq=profile.frequency,
                    wave_id=self.wave_counter, fire_timer=self.diff_params.enemy_fire_interval+i*.45,
                    kind=profile.kind, hp=profile.hp, pattern=pattern, slot_y=offset_y))

        self.mine_spawn_timer -= dt
        if self.mine_spawn_timer <= 0.0 and len(self.mines) < 2:
            self.mine_spawn_timer = 7.5
            for px, py in self.level.mine_ports:
                if abs(px - lp.x) < view_width * 0.72:
                    self.mines.append(HomingMine(x=px, y=py, fuse=self.diff_params.mine_fuse_sec))
                    self.emit_sound("mine_launch")
                    if self.radio_cooldown <= 0.0:
                        self.radio_cooldown = 10.0
                        self.emit_radio("mine")
                    break

    def _nearest_alive_player(self, x: float, y: float) -> PlayerCraft | None:
        alive = [p for p in self.players if p.alive]
        if not alive:
            return None
        return min(alive, key=lambda p: math.hypot(p.x - x, p.y - y))

    def _update_enemies(self, dt: float, view_width: float) -> None:
        for e in self.enemies:
            if not e.alive:
                continue
            if e.hit_flash > 0.0:
                e.hit_flash = max(0.0, e.hit_flash - dt)
            profile = formations.PROFILES[e.pattern]
            e.phase += e.freq * dt
            e.x += e.vx * dt
            target = self._nearest_alive_player(e.x, e.y)
            if target is not None and profile.tracking and abs(e.x-target.x)<view_width*.65:
                center = formations.center_y(e.pattern, target.y)
                e.base_y = formations.track_y(e.base_y,center,e.slot_y,profile.tracking,dt)
            e.y = max(DECK_TOP_Y+28.,min(DECK_BOTTOM_Y-28.,e.base_y+math.sin(e.phase)*e.amp))
            e.fire_timer -= dt
            if (target is not None and e.fire_timer <= 0.0
                    and abs(e.x-target.x)<view_width*.52
                    and self.camera_x <= e.x <= self.camera_x+view_width):
                e.fire_timer = self.diff_params.enemy_fire_interval*profile.fire_interval
                for vx,vy in formations.shot_vectors(e.pattern,e.x,e.y,target.x,target.y,target.vx,target.vy,self.diff_params.enemy_bullet_speed):
                    self.projectiles.append(Projectile(x=e.x,y=e.y,vx=vx,vy=vy,from_player=False))

            if abs(e.x - self.camera_x - view_width * 0.5) > view_width * 1.4:
                e.alive = False

            for p in self.players:
                if p.alive and p.invuln_timer <= 0.0:
                    if abs(e.x - p.x) < (p.half_length + 14.0) and abs(e.y - p.y) < (p.half_width + 12.0):
                        e.alive = False
                        self._spawn_explosion(e.x, e.y, count=14)
                        self._damage_player(p, fatal_wall=False)
                        break

        self.enemies = [e for e in self.enemies if e.alive]

    def _update_mines(self, dt: float) -> None:
        max_mine_speed = 175.0 * self.diff_params.mine_speed_mult
        for m in self.mines:
            if not m.alive:
                continue
            m.fuse -= dt
            m.pulse += dt * 8.0
            if m.fuse <= 0.0:
                m.alive = False
                self.emit_sound("boom_small")
                self._spawn_explosion(m.x, m.y, count=12, palette=[(255, 90, 140), (255, 220, 120)])
                continue

            target = self._nearest_alive_player(m.x, m.y)
            if target is not None:
                dx = target.x - m.x
                dy = target.y - m.y
                dist = max(1.0, math.hypot(dx, dy))
                m.vx += (dx / dist) * 235.0 * dt
                m.vy += (dy / dist) * 235.0 * dt
                spd = math.hypot(m.vx, m.vy)
                if spd > max_mine_speed:
                    m.vx = (m.vx / spd) * max_mine_speed
                    m.vy = (m.vy / spd) * max_mine_speed

            m.x += m.vx * dt
            m.y += m.vy * dt

            for p in self.players:
                if p.alive and p.invuln_timer <= 0.0:
                    if math.hypot(m.x - p.x, m.y - p.y) < (p.half_width + 11.0):
                        m.alive = False
                        self._spawn_explosion(m.x, m.y, count=16)
                        self._damage_player(p, fatal_wall=False)
                        break

        self.mines = [m for m in self.mines if m.alive]

    def _update_surface_targets(self, dt: float, view_width: float) -> None:
        for t in self.level.surface_targets:
            if not t.alive:
                continue
            if t.hit_flash > 0.0:
                t.hit_flash = max(0.0, t.hit_flash - dt)
            if t.kind == "turret":
                target = self._nearest_alive_player(t.x, t.y)
                if target is not None:
                    t.aim_angle = math.atan2(target.y - t.y, target.x - t.x)
                    t.fire_timer -= dt
                    if t.fire_timer <= 0.0 and abs(t.x - target.x) < view_width * 0.44:
                        t.fire_timer = self.diff_params.enemy_fire_interval * 1.35
                        spd = self.diff_params.enemy_bullet_speed * 0.90
                        self.projectiles.append(
                            Projectile(
                                x=t.x + math.cos(t.aim_angle) * 18.0,
                                y=t.y + math.sin(t.aim_angle) * 18.0,
                                vx=math.cos(t.aim_angle) * spd,
                                vy=math.sin(t.aim_angle) * spd,
                                from_player=False,
                            )
                        )

    def _update_projectiles(self, dt: float, view_width: float) -> None:
        for proj in self.projectiles:
            if not proj.alive:
                continue
            proj.ttl -= dt
            proj.x += proj.vx * dt
            proj.y += proj.vy * dt
            if proj.ttl <= 0.0 or abs(proj.x - self.camera_x - view_width * 0.5) > view_width * 0.8:
                proj.alive = False
                continue

            if proj.from_player:
                for w in self.level.walls:
                    if w.x <= proj.x <= w.x + w.w and w.y <= proj.y <= w.y + w.h:
                        proj.alive = False
                        self._spawn_explosion(proj.x, proj.y, count=4, palette=[(120, 230, 255)])
                        break
                if not proj.alive:
                    continue

                for e in self.enemies:
                    if e.alive and abs(proj.x - e.x) < 25.0 and abs(proj.y - e.y) < 21.0:
                        proj.alive = False
                        e.hp -= 1
                        e.hit_flash = 0.09
                        if e.hp <= 0:
                            e.alive = False
                            self.emit_sound("boom_small")
                            self._combat_kill(220 if e.kind == "drone" else 150, proj.owner_id, e.x, e.y)
                            self._spawn_explosion(e.x, e.y, count=15)
                            self.wave_kills[e.wave_id] = self.wave_kills.get(e.wave_id, 0) + 1
                            if self.wave_kills[e.wave_id] >= 5:
                                self.waves_cleared += 1
                                self.award_points(500, proj.owner_id, e.x, e.y - 18.0, "WAVE WIPE!")
                        else:
                            self._spawn_explosion(proj.x, proj.y, count=5, palette=[(160, 240, 255)])
                        break

                if not proj.alive:
                    continue

                for t in self.level.surface_targets:
                    if t.alive and abs(proj.x - t.x) < 27.0 and abs(proj.y - t.y) < 27.0:
                        proj.alive = False
                        t.hp -= 1
                        t.hit_flash = 0.10
                        if t.hp <= 0:
                            t.alive = False
                            self.emit_sound("boom_large")
                            self._combat_kill(t.points, proj.owner_id, t.x, t.y)
                            self._spawn_explosion(t.x, t.y, count=22)
                            self.screen_shake = max(self.screen_shake, 4.5)
                        else:
                            self._spawn_explosion(proj.x, proj.y, count=5, palette=[(255, 220, 120)])
                        break
            else:
                for p in self.players:
                    if p.alive and p.invuln_timer <= 0.0:
                        if abs(proj.x - p.x) < p.half_length and abs(proj.y - p.y) < p.half_width:
                            proj.alive = False
                            self._damage_player(p, fatal_wall=False)
                            break
                if proj.alive:
                    self._check_near_miss(proj)

        self.projectiles = [pr for pr in self.projectiles if pr.alive]

    def _combat_kill(self, base, owner_id, x, y):
        p = next((p for p in self.players if p.player_id == owner_id and p.alive), None)
        mult = 1
        if p is not None and self.phase == GamePhase.PLAYING:
            p.combo_chain = p.combo_chain + 1 if p.combo_timer > 0. else 1
            p.combo_timer = arcade.COMBO_WINDOW
            mult = arcade.multiplier(p.combo_chain)
        text_idx = len(self.floating_texts)
        pts = self.award_points(base * mult, owner_id, x, y)
        if mult > 1:
            self.floating_texts[text_idx].text = f"+{pts} x{mult}"
        if p is not None and self.phase == GamePhase.PLAYING:
            self.arcade_kills += 1
            if self.arcade_kills % arcade.DROP_EVERY == 0:
                self._drop_powerup(p, x, y)
        return pts

    def _drop_powerup(self, p, x, y):
        # Prefer a safe point ahead of the pilot. No random draws or collision changes.
        candidates = [(p.x + p.facing * dx, p.y + dy)
                      for dx in (145., 85., 0., -85.) for dy in (0., -55., 55., -105., 105.)]
        candidates.append((x, y))
        for px, py in candidates:
            if not (80 <= px <= self.level.deck_length-80 and DECK_TOP_Y+40 <= py <= DECK_BOTTOM_Y-40):
                continue
            if any(self._aabb_overlap(px-42,py-35,84,70,w.x,w.y,w.w,w.h) for w in self.level.walls):
                continue
            if any(math.hypot(px-t.x,py-t.y)<65 for t in self.level.surface_targets if t.alive):
                continue
            if any(math.hypot(px-u.x,py-u.y)<75 for u in self.powerups):
                continue
            if len(self.powerups) >= 3: self.powerups.pop(0)
            self.powerups.append(arcade.PowerUp(px, py, arcade.KINDS[self.drop_index % len(arcade.KINDS)]))
            self.drop_index += 1
            return

    def _update_powerups(self, dt):
        for u in self.powerups:
            u.ttl -= dt
            if u.ttl <= 0.: continue
            eligible = [p for p in self.players if p.alive and math.hypot(p.x-u.x,p.y-u.y) <= arcade.PICKUP_RADIUS]
            if not eligible: continue
            p = min(eligible, key=lambda p: (math.hypot(p.x-u.x,p.y-u.y),p.player_id))
            u.ttl = 0.
            if u.kind == 'shield':
                if p.shield < p.max_shield:
                    p.shield += 1; label = 'SHIELD +1'
                else:
                    pts = self.award_points(150, p.player_id); label = f'SHIELD FULL +{pts}'
            elif u.kind == 'rapid':
                p.rapid_timer = arcade.RAPID_SECONDS
                p.fire_cooldown = min(p.fire_cooldown, arcade.RAPID_INTERVAL)
                label = 'RAPID FIRE 8s'
            else:
                def in_range(q): return math.hypot(q.x-p.x,q.y-p.y)<=arcade.EMP_RADIUS
                cleared=tuple((q.x,q.y) for q in self.projectiles if not q.from_player and in_range(q))
                cleared+=tuple((m.x,m.y) for m in self.mines if in_range(m))
                self.projectiles = [q for q in self.projectiles if q.from_player or not in_range(q)]
                self.mines = [m for m in self.mines if not in_range(m)]
                jammed=0
                for e in self.enemies:
                    if e.alive and in_range(e):
                        e.fire_timer=max(e.fire_timer,arcade.EMP_JAM_SECONDS)
                        jammed+=1
                self.emp_pulses.append(arcade.EmpPulse(p.x,p.y,cleared,jammed))
                label = f'EMP: {len(cleared)} CLEAR / {jammed} JAM'
            self.emit_sound({'shield':'pickup_shield','rapid':'pickup_rapid','emp':'pickup_emp'}[u.kind])
            self.floating_texts.append(FloatingText(p.x,p.y-36,label,arcade.COLORS[u.kind],1.4))
        self.powerups = [u for u in self.powerups if u.ttl > 0.]

    def _check_near_miss(self, proj):
        # Count a close approach only after the hostile bolt has moved away.
        for p in self.players:
            pid = p.player_id
            if pid in proj.near_done: continue
            if not p.alive or p.invuln_timer > 0.:
                proj.near_candidates.discard(pid)
                continue
            gap = arcade.hull_gap(p, proj.x, proj.y)
            if 0. < gap <= arcade.NEAR_MARGIN:
                proj.near_candidates.add(pid)
            elif gap > arcade.NEAR_EXIT and pid in proj.near_candidates:
                proj.near_candidates.discard(pid)
                proj.near_done.add(pid)
                if p.near_cooldown <= 0.:
                    p.near_cooldown = arcade.NEAR_COOLDOWN
                    text_idx = len(self.floating_texts)
                    pts = self.award_points(arcade.NEAR_POINTS, pid, p.x, p.y-24)
                    self.floating_texts[text_idx].text = f'NEAR MISS +{pts}'
                    self.emit_sound('near_miss')

    def _update_particles_and_text(self, dt: float) -> None:
        for pt in self.particles:
            pt.life -= dt
            pt.x += pt.vx * dt
            pt.y += pt.vy * dt
        self.particles = [pt for pt in self.particles if pt.life > 0.0]

        for ft in self.floating_texts:
            ft.life -= dt
            ft.y -= 28.0 * dt
        self.floating_texts = [ft for ft in self.floating_texts if ft.life > 0.0]

    def _check_land_threshold(self) -> None:
        if self.land_now:
            return
        total_targets = max(1, len(self.level.surface_targets))
        alive_targets = sum(1 for t in self.level.surface_targets if t.alive)
        targets_ratio = alive_targets / total_targets
        if targets_ratio <= self.level.land_threshold_ratio or self.waves_cleared >= self.required_waves:
            self.land_now = True
            self.emit_sound("land_ready")
            self.emit_radio("land")
            lp = self.lead_player
            self.floating_texts.append(
                FloatingText(x=lp.x, y=lp.y - 40.0, text="RUNWAY UNLOCKED — LAND NOW!", color=(90, 255, 160), life=1.8)
            )

    def _spawn_explosion(
        self,
        x: float,
        y: float,
        count: int = 16,
        palette: list[tuple[int, int, int]] | None = None,
    ) -> None:
        colors = palette or [(255, 230, 120), (255, 130, 40), (240, 70, 50)]
        for _ in range(count):
            ang = self.rng.uniform(0.0, math.tau)
            spd = self.rng.uniform(40.0, 260.0)
            life = self.rng.uniform(0.25, 0.55)
            self.particles.append(
                Particle(
                    x=x,
                    y=y,
                    vx=math.cos(ang) * spd,
                    vy=math.sin(ang) * spd,
                    life=life,
                    max_life=life,
                    color=self.rng.choice(colors),
                    size=self.rng.uniform(2.5, 5.0),
                )
            )

    @staticmethod
    def _aabb_overlap(
        ax: float, ay: float, aw: float, ah: float, bx: float, by: float, bw: float, bh: float
    ) -> bool:
        return ax < bx + bw and ax + aw > bx and ay < by + bh and ay + ah > by
