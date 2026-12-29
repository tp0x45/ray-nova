import unittest
import tempfile
from pathlib import Path
from config import Difficulty, PlayerMode, FIXED_DT, FLIP_DURATION, ESCAPE_SECONDS, VERSION
from entities import PlayerInput
from simulation import Simulation, GamePhase
from timing import FixedStepper
from persistence import save_data, load_data, best_score

LEVELS = sorted((Path(__file__).resolve().parents[1] / 'levels').glob('*.json'))
EMPTY = PlayerInput()


def game(mode=PlayerMode.ONE_PLAYER, difficulty=Difficulty.MEDIUM):
    sim = Simulation(LEVELS, difficulty)
    sim.start_new_game(difficulty, mode)
    sim.phase = GamePhase.PLAYING
    return sim


def tick(sim, inp=EMPTY, p2=EMPTY, n=1, width=1280):
    for _ in range(n):
        sim.step(FIXED_DT, inp, p2, width)


def land(sim, held=True):
    p = sim.players[0]
    p.x = sim.level.runway_x + sim.level.runway_w / 2
    p.y = sim.level.runway_y
    p.vx = 150
    sim.land_now = True
    tick(sim, PlayerInput(fire=held))
    assert sim.phase == GamePhase.REACTOR_MINIGAME


def overload(sim):
    land(sim)
    tick(sim, n=40)
    tick(sim, PlayerInput(fire=True))
    assert sim.phase == GamePhase.SELF_DESTRUCT


class CoreTests(unittest.TestCase):
    def test_release(self):
        self.assertEqual(VERSION, (Path(__file__).resolve().parents[1]/'VERSION').read_text().strip())

    def test_fixed_step_partition(self):
        results = []
        for hz in (30, 60, 144):
            sim = game()
            stepper = FixedStepper()
            for _ in range(hz * 2):
                stepper.advance(1/hz, lambda dt: sim.step(dt, PlayerInput(right=True, fire=True), EMPTY, 1280))
            results.append((sim.players[0].x, len(sim.particles), sim.rng.getstate(), sim.time_elapsed))
        self.assertEqual(results[0], results[1])
        self.assertEqual(results[1], results[2])

    def test_pause_resets_backlog(self):
        s = FixedStepper(); s.advance(FIXED_DT/2, lambda _: self.fail())
        s.reset()
        self.assertEqual(s.advance(FIXED_DT/2, lambda _: self.fail()), 0)
        self.assertLessEqual(s.advance(10, lambda _: None), 15)

    def test_flip(self):
        sim = game(); p = sim.players[0]; p.x = 1500; p.vx = sim.MAX_SPEED_X
        tick(sim, PlayerInput(left=True))
        self.assertEqual(p.facing, 1); self.assertGreater(p.z, 26)
        tick(sim, PlayerInput(left=True), n=round(FLIP_DURATION/FIXED_DT)+1)
        self.assertEqual(p.facing, -1); self.assertLess(p.vx, 0); self.assertAlmostEqual(p.z, 26)
        self.assertEqual(sim.consume_sounds().count('flip'), 1)

    def test_hold_fire_cannot_overload(self):
        sim = game(); land(sim)
        tick(sim, PlayerInput(fire=True), n=90)
        self.assertEqual(sim.phase, GamePhase.REACTOR_MINIGAME)
        tick(sim); tick(sim, PlayerInput(fire=True))
        self.assertEqual(sim.phase, GamePhase.SELF_DESTRUCT)
        self.assertEqual(sim.active_account.score, 0)

    def test_reactor_timeout_minimum(self):
        sim = game(); land(sim)
        tick(sim, PlayerInput(fire=True), n=460)
        self.assertEqual(sim.phase, GamePhase.SELF_DESTRUCT)
        self.assertEqual(sim.reactor_bonus, 1000)

    def test_escape_all_levels_all_difficulties(self):
        for diff in Difficulty:
            for idx in range(len(LEVELS)):
                sim = game(difficulty=diff); sim.active_account.level_idx = idx; sim._load_current_account_stage(); sim.phase = GamePhase.PLAYING
                overload(sim)
                tick(sim, PlayerInput(right=sim.escape_direction>0,left=sim.escape_direction<0), n=round(ESCAPE_SECONDS/FIXED_DT)+1)
                self.assertEqual(sim.phase, GamePhase.STAGE_CLEAR, (diff, idx))
                self.assertGreater(sim.active_account.score, 0)
                sim.advance_after_stage_clear()
                self.assertEqual(sim.active_account.level_idx, (idx+1)%len(LEVELS))

    def test_escape_failure_costs_life(self):
        sim = game(); overload(sim); lives=sim.active_account.lives
        tick(sim, PlayerInput(left=True), n=280)
        self.assertEqual(sim.phase, GamePhase.BRIEFING)
        self.assertEqual(sim.active_account.lives, lives-1)
        self.assertEqual(sim.active_account.score, 0)

    def test_dead_wingman_stays_dead(self):
        sim = game(PlayerMode.TWO_COOP); p2=sim.players[1]; p2.alive=False; sim.accounts[1].lives=0
        overload(sim); self.assertFalse(p2.alive)
        tick(sim, PlayerInput(right=True), n=270)
        self.assertEqual(sim.phase, GamePhase.STAGE_CLEAR)
        sim.advance_after_stage_clear(); self.assertFalse(sim.players[1].alive)

    def test_coop_two_escape(self):
        sim=game(PlayerMode.TWO_COOP); overload(sim)
        tick(sim, PlayerInput(right=True), PlayerInput(right=True), n=270)
        self.assertEqual(sim.phase, GamePhase.STAGE_CLEAR)
        self.assertTrue(all(p.escaped for p in sim.players))

    def test_tether(self):
        for w in (800, 960, 1280, 1920):
            sim=game(PlayerMode.TWO_COOP); sim.players[0].x=2000; sim.players[1].x=3500
            sim._tether_players(w); sim._update_camera(FIXED_DT, w)
            for p in sim.players:
                self.assertGreaterEqual(p.x-sim.camera_x, 139.99)
                self.assertLessEqual(p.x-sim.camera_x, w-139.99)

    def test_hotseat_progress(self):
        sim=game(PlayerMode.TWO_ALTERNATING); sim.level.surface_targets[0].alive=False; sim.level.surface_targets[0].hp=0
        for _ in range(2):
            p=sim.players[0]; p.invuln_timer=0; sim._damage_player(p, True); p.respawn_timer=0; tick(sim); sim.phase=GamePhase.PLAYING
        self.assertEqual(sim.active_account.player_id, 1); self.assertFalse(sim.level.surface_targets[0].alive)

    def test_last_life_callout(self):
        sim=game(); sim.active_account.lives=2; p=sim.players[0]; p.invuln_timer=0; sim._damage_player(p, True); p.respawn_timer=0; tick(sim)
        self.assertIn('last_ray', sim.consume_radio())

    def test_score_and_storage(self):
        sim=game(); sim.award_points(25000); self.assertEqual(sim.active_account.lives, 5)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'save.json'; self.assertTrue(save_data({'high_score':sim.high_score},p)); self.assertEqual(best_score(load_data(p)),25000)
            p.write_text('broken'); self.assertEqual(load_data(p), {})


if __name__ == '__main__': unittest.main()
