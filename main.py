"""Main entry point and event loop for Ray Nova."""

import os
from pathlib import Path
import sys
import pygame
from config import (
    ALL_DISPLAY_MODES,
    VERSION,
    AudioMode,
    DIFFICULTY_PRESETS,
    Difficulty,
    DisplayMode,
    PlayerMode,
    ViewProjectionMode,
)
from entities import PlayerInput
from icon_gen import create_icon_surface
from renderer import Renderer
from simulation import GamePhase, Simulation
from sound import SoundEngine
from music import normalize_volumes, DEFAULT_VOLUMES
from voice import RadioComms
from timing import FixedStepper
from persistence import load_data, save_data, best_score
from arcade_frontend import (AttractDemo, IDLE_SECONDS, InitialsEditor, candidates,
                             insert_score, qualifies, score_table, merge_input)
from gamepad import Gamepads
from diagnostics import FrameStats


def _find_levels_dir() -> Path:
    if getattr(sys, "_MEIPASS", None):
        bundled = Path(sys._MEIPASS) / "levels"
        if bundled.is_dir():
            return bundled
    here = Path(__file__).resolve()
    for parent in here.parents:
        candidate = parent / "levels"
        if candidate.is_dir() and any(candidate.glob("*.json")):
            return candidate
    raise FileNotFoundError("Could not locate levels directory")


def _get_available_modes() -> list[DisplayMode]:
    info = pygame.display.Info()
    max_w = info.current_w if info.current_w > 0 else 1920
    max_h = info.current_h if info.current_h > 0 else 1080
    modes = [m for m in ALL_DISPLAY_MODES if m.width <= max_w and m.height <= max_h]
    return modes if modes else [DisplayMode(800, 600, "800x600 (SVGA 4:3)")]


def _apply_video_mode(mode: DisplayMode, fullscreen: bool, icon_surf: pygame.Surface) -> pygame.Surface:
    os.environ["SDL_VIDEO_CENTERED"] = "1"
    flags = pygame.FULLSCREEN if fullscreen else pygame.RESIZABLE
    screen = pygame.display.set_mode((mode.width, mode.height), flags)
    pygame.display.set_caption(f"Ray Nova (v{VERSION})")
    pygame.display.set_icon(icon_surf)
    return screen


def main() -> None:
    os.environ["SDL_VIDEO_CENTERED"] = "1"
    pygame.mixer.pre_init(frequency=44100, size=-16, channels=2, buffer=2048)
    pygame.init()
    icon_surf = create_icon_surface(128)
    pygame.display.set_caption(f"Ray Nova (v{VERSION})")
    pygame.display.set_icon(icon_surf)

    sound = SoundEngine()
    radio = RadioComms()
    audio_modes = [AudioMode.SFX_AND_VOICE, AudioMode.OFF, AudioMode.SFX_ONLY]
    saved = load_data()
    settings = saved.get("settings", {})
    if not isinstance(settings, dict):
        settings = {}

    def pick(options, key, default):
        return next((i for i, value in enumerate(options) if value.value == settings.get(key)), default)

    audio_idx = pick(audio_modes, "audio", 0)
    volumes = normalize_volumes(settings.get("volumes"))
    audio_keys = tuple(DEFAULT_VOLUMES)
    audio_menu = False
    audio_selection = 0

    def sync_volumes():
        sound.set_volumes(volumes)
        radio.volume=volumes["radio"]/100
        if radio.channel is not None:
            radio.channel.set_volume(volumes["radio"]/100)
            if not volumes["radio"]: radio.channel.stop()

    def _sync_audio_mode() -> AudioMode:
        cur = audio_modes[audio_idx]
        sound.set_enabled(cur != AudioMode.OFF)
        radio.enabled = cur == AudioMode.SFX_AND_VOICE
        if radio.channel is not None and not radio.enabled: radio.channel.stop()
        return cur

    _sync_audio_mode()
    sync_volumes()
    sound.prepare_loops()
    modes = _get_available_modes()
    mode_idx = next((i for i, m in enumerate(modes) if (m.width, m.height) == (1280, 720)), min(2, len(modes) - 1))
    mode_idx = next((i for i, m in enumerate(modes) if [m.width, m.height] == settings.get("resolution")), mode_idx)
    fullscreen = False

    proj_modes = [ViewProjectionMode.CLASSIC_25D, ViewProjectionMode.OBLIQUE_3D]
    proj_idx = pick(proj_modes, "projection", 0)

    screen = pygame.display.set_mode((modes[mode_idx].width, modes[mode_idx].height), pygame.RESIZABLE)
    renderer = Renderer(screen, proj_modes[proj_idx])

    difficulties = [Difficulty.EASY, Difficulty.MEDIUM, Difficulty.HARD]
    diff_idx = pick(difficulties, "difficulty", 1)

    player_modes = [PlayerMode.ONE_PLAYER, PlayerMode.TWO_ALTERNATING, PlayerMode.TWO_COOP]
    pmode_idx = pick(player_modes, "player_mode", 0)

    levels_dir = _find_levels_dir()
    level_files = sorted(levels_dir.glob("*.json"))

    sim = Simulation(level_files, difficulty=difficulties[diff_idx])

    sim.player_mode = player_modes[pmode_idx]
    sim.high_score = best_score(saved)
    stepper = FixedStepper()
    last_saved = None
    scores = score_table(saved.get("scores"))
    sim.high_score = max([sim.high_score] + [r["score"] for r in scores])
    legacy_best = best_score({"high_score": saved.get("legacy_best", best_score(saved))})
    pending = []
    editor = InitialsEditor()
    recorded = False
    show_scores = False
    demo = None
    title_idle = 0.
    pads = Gamepads()

    def persist():
        nonlocal last_saved
        data = {"high_score": sim.high_score, "scores": scores, "legacy_best": legacy_best, "settings": {
            "audio": audio_modes[audio_idx].value, "volumes": dict(volumes), "projection": proj_modes[proj_idx].value,
            "difficulty": difficulties[diff_idx].value, "player_mode": player_modes[pmode_idx].value,
            "resolution": [modes[mode_idx].width, modes[mode_idx].height]}}
        if data != last_saved and save_data(data):
            last_saved = data

    clock = pygame.time.Clock()
    paused = False
    show_help = False
    show_stats = False
    stats = FrameStats()

    def begin_run():
        nonlocal paused, recorded, show_scores, title_idle, demo
        paused = False
        recorded = False
        show_scores = False
        demo = None
        title_idle = 0.
        pending.clear()
        stepper.reset()
        sim.start_new_game(difficulties[diff_idx], player_modes[pmode_idx])

    def queue_records():
        nonlocal recorded, editor
        if recorded: return
        recorded = True
        pending.extend(row for row in candidates(sim) if qualifies(scores, row['score']))
        editor = InitialsEditor()

    def finish_entry(save):
        nonlocal scores, editor
        row = pending.pop(0)
        if save: scores = insert_score(scores, row, editor.name)
        while pending and not qualifies(scores, pending[0]['score']): pending.pop(0)
        editor = InitialsEditor()
        persist()

    while True:
        dt = clock.tick(60) / 1000.0
        if sim.phase == GamePhase.GAME_OVER: queue_records()
        events = pygame.event.get()
        for event in events: pads.event(event)
        pad_inputs, pad_edges = pads.poll()
        edges = pad_edges[0] | pad_edges[1]
        menu = (pending or show_scores or show_help or audio_menu or paused or
                sim.phase not in (GamePhase.PLAYING, GamePhase.REACTOR_MINIGAME, GamePhase.SELF_DESTRUCT))
        pad_key = None
        if demo is not None and edges: pad_key = pygame.K_RETURN
        elif menu:
            mapping = [('back',pygame.K_ESCAPE),('roll',pygame.K_ESCAPE),('fire',pygame.K_RETURN),
                       ('start',pygame.K_p if paused else pygame.K_RETURN),('up',pygame.K_UP),
                       ('down',pygame.K_DOWN),('left',pygame.K_LEFT),('right',pygame.K_RIGHT),
                       ('scores',pygame.K_F5 if sim.phase == GamePhase.GAME_OVER else pygame.K_h),('view',pygame.K_v)]
            pad_key = next((key for name,key in mapping if name in edges), None)
        else:
            if 'start' in edges: pad_key = pygame.K_p
            elif 'back' in edges: pad_key = pygame.K_ESCAPE
            elif 'view' in edges: pad_key = pygame.K_v
        if pad_key is not None:
            events.append(pygame.event.Event(pygame.KEYDOWN, key=pad_key, unicode=''))

        for event in events:
            if event.type == pygame.QUIT:
                persist()
                pygame.quit()
                sys.exit(0)

            elif event.type == pygame.WINDOWFOCUSLOST:
                if sim.phase in (GamePhase.PLAYING, GamePhase.REACTOR_MINIGAME, GamePhase.SELF_DESTRUCT):
                    paused = True
                    stepper.reset()

            elif event.type == pygame.VIDEORESIZE and not fullscreen:
                screen = pygame.display.set_mode((max(640, event.w), max(400, event.h)), pygame.RESIZABLE)
                renderer.resize(screen)

            elif event.type == pygame.KEYDOWN:
                title_idle = 0.
                if demo is not None:
                    demo = None
                    stepper.reset()
                    continue
                if pending:
                    if event.key == pygame.K_RETURN: finish_entry(True)
                    elif event.key == pygame.K_ESCAPE: finish_entry(False)
                    elif event.key == pygame.K_LEFT: editor.move(-1)
                    elif event.key == pygame.K_RIGHT: editor.move(1)
                    elif event.key == pygame.K_UP: editor.cycle(1)
                    elif event.key == pygame.K_DOWN: editor.cycle(-1)
                    else: editor.set_char(getattr(event,'unicode',''))
                    continue
                if show_scores:
                    if event.key in (pygame.K_h, pygame.K_ESCAPE, pygame.K_RETURN): show_scores = False
                    continue
                if sim.phase == GamePhase.TITLE and event.key == pygame.K_h:
                    show_scores = True
                    continue
                if sim.phase == GamePhase.GAME_OVER and event.key == pygame.K_F5:
                    begin_run()
                    continue
                if event.key == pygame.K_F3:
                    show_stats = not show_stats
                    continue
                if event.key == pygame.K_F2:
                    audio_menu = not audio_menu
                    show_help = False
                    stepper.reset()
                    continue
                if audio_menu:
                    if event.key in (pygame.K_ESCAPE, pygame.K_RETURN): audio_menu = False
                    elif event.key == pygame.K_UP: audio_selection = (audio_selection-1)%len(audio_keys)
                    elif event.key == pygame.K_DOWN: audio_selection = (audio_selection+1)%len(audio_keys)
                    elif event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                        key = audio_keys[audio_selection]
                        volumes[key] = max(0,min(100,volumes[key]+(5 if event.key==pygame.K_RIGHT else -5)))
                        sync_volumes()
                    elif event.key == pygame.K_HOME:
                        volumes.update(DEFAULT_VOLUMES); sync_volumes()
                    continue
                if event.key == pygame.K_F1:
                    show_help = not show_help
                    stepper.reset()
                    continue
                elif show_help:
                    if event.key == pygame.K_ESCAPE:
                        show_help = False
                    continue
                elif event.key == pygame.K_m:
                    audio_idx = (audio_idx + 1) % len(audio_modes)
                    _sync_audio_mode()
                elif event.key == pygame.K_v:
                    proj_idx = (proj_idx + 1) % len(proj_modes)
                    renderer.set_projection_mode(proj_modes[proj_idx])
                elif event.key == pygame.K_F11:
                    fullscreen = not fullscreen
                    screen = _apply_video_mode(modes[mode_idx], fullscreen, icon_surf)
                    renderer.resize(screen)
                elif event.key == pygame.K_p and sim.phase in (GamePhase.PLAYING, GamePhase.REACTOR_MINIGAME, GamePhase.SELF_DESTRUCT):
                    paused = not paused
                    stepper.reset()
                elif event.key == pygame.K_ESCAPE:
                    if sim.phase != GamePhase.TITLE:
                        if sim.phase == GamePhase.STAGE_CLEAR: queue_records()
                        sim.phase = GamePhase.TITLE
                        paused = False
                    else:
                        persist()
                        pygame.quit()
                        sys.exit(0)

                if sim.phase == GamePhase.TITLE:
                    if event.key == pygame.K_p:
                        pmode_idx = (pmode_idx + 1) % len(player_modes)
                        sim.player_mode = player_modes[pmode_idx]
                    elif event.key == pygame.K_d:
                        diff_idx = (diff_idx + 1) % len(difficulties)
                        sim.difficulty = difficulties[diff_idx]
                        sim.diff_params = DIFFICULTY_PRESETS[sim.difficulty]
                    elif event.key == pygame.K_r:
                        mode_idx = (mode_idx + 1) % len(modes)
                        screen = _apply_video_mode(modes[mode_idx], fullscreen, icon_surf)
                        renderer.resize(screen)
                    elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        begin_run()

                elif sim.phase == GamePhase.BRIEFING:
                    if event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_z):
                        sim.phase = GamePhase.PLAYING
                        banner = radio.transmit("launch", radio.enabled and volumes["radio"]>0)
                        if banner:
                            sim.set_radio_banner(banner, 2.8)

                elif sim.phase == GamePhase.STAGE_CLEAR:
                    if event.key == pygame.K_RETURN:
                        sim.advance_after_stage_clear()

                elif sim.phase == GamePhase.GAME_OVER:
                    if event.key == pygame.K_RETURN:
                        sim.phase = GamePhase.TITLE

        keys = pygame.key.get_pressed()
        if sim.player_mode == PlayerMode.TWO_COOP:
            p1_input = PlayerInput(
                up=bool(keys[pygame.K_w]),
                down=bool(keys[pygame.K_s]),
                left=bool(keys[pygame.K_a]),
                right=bool(keys[pygame.K_d]),
                fire=bool(keys[pygame.K_SPACE] or keys[pygame.K_f]),
                roll=bool(keys[pygame.K_LSHIFT] or keys[pygame.K_q]),
            )
            p2_input = PlayerInput(
                up=bool(keys[pygame.K_UP]),
                down=bool(keys[pygame.K_DOWN]),
                left=bool(keys[pygame.K_LEFT]),
                right=bool(keys[pygame.K_RIGHT]),
                fire=bool(keys[pygame.K_RETURN] or keys[pygame.K_RCTRL] or keys[pygame.K_SLASH]),
                roll=bool(keys[pygame.K_RSHIFT]),
            )
        else:
            p1_input = PlayerInput(
                up=bool(keys[pygame.K_UP] or keys[pygame.K_w]),
                down=bool(keys[pygame.K_DOWN] or keys[pygame.K_s]),
                left=bool(keys[pygame.K_LEFT] or keys[pygame.K_a]),
                right=bool(keys[pygame.K_RIGHT] or keys[pygame.K_d]),
                fire=bool(keys[pygame.K_SPACE] or keys[pygame.K_z]),
                roll=bool(keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT] or keys[pygame.K_x] or keys[pygame.K_c]),
            )
            p2_input = PlayerInput()

        if sim.player_mode == PlayerMode.TWO_COOP:
            p1_input = merge_input(p1_input, pad_inputs[0])
            p2_input = merge_input(p2_input, pad_inputs[1])
        else:
            p1_input = merge_input(p1_input, merge_input(*pad_inputs))

        if sim.phase == GamePhase.TITLE and not (show_help or audio_menu or show_scores or pending):
            title_idle += dt
            if demo is None and title_idle >= IDLE_SECONDS:
                demo = AttractDemo(level_files)
                stepper.reset()
        else: title_idle = 0.
        steps = 0
        if demo is not None:
            steps = stepper.advance(dt, lambda fixed_dt: demo.step(fixed_dt, renderer.proj.logical_view_w))
            if demo.finished:
                demo = None; title_idle = 0.; stepper.reset()
        elif not paused and not show_help and not audio_menu and not show_scores and not pending:
            steps = stepper.advance(dt, lambda fixed_dt: sim.step(fixed_dt, p1_input, p2_input, renderer.proj.logical_view_w))
            events = sim.consume_sounds()
            for sfx in events:
                if sfx == "escape_ok" and "stage_clear" in events: continue
                sound.play(sfx)
            for r_key in sim.consume_radio():
                banner = radio.transmit(r_key, radio.enabled and volumes["radio"]>0)
                if banner:
                    sim.set_radio_banner(banner, 2.8)
        else:
            stepper.reset()

        sound.update(sim, paused or show_help or (audio_menu and sim.phase != GamePhase.TITLE), dt,
                     radio_busy=bool(radio.enabled and volumes['radio'] and radio.channel is not None and radio.channel.get_busy()))
        persist()
        renderer.render(demo.sim if demo else sim, mode_idx, modes, show_help, audio_modes[audio_idx], paused=paused)
        if demo: renderer.draw_attract()
        elif pending: renderer.draw_initials(pending[0], editor)
        elif show_scores: renderer.draw_scores(scores, legacy_best)
        if audio_menu: renderer.draw_audio_settings(volumes, audio_selection, audio_modes[audio_idx])
        stats.add(dt, steps)
        if show_stats: renderer.draw_diagnostics(stats.label())
        pygame.display.flip()


def smoke_test():
    """Exercise bundled resources and both render paths, without a real display."""
    os.environ['SDL_VIDEODRIVER'] = 'dummy'
    os.environ['SDL_AUDIODRIVER'] = 'dummy'
    pygame.init()
    try:
        screen = pygame.display.set_mode((640, 400))
        levels = sorted(_find_levels_dir().glob('*.json'))
        if len(levels) != 8: raise RuntimeError('Expected eight bundled levels')
        from loader import load_level
        for path in levels: load_level(path)
        if getattr(sys, 'frozen', False):
            from voice import _find_assets_dir
            if not (_find_assets_dir() / 'voices' / 'launch_0.wav').is_file():
                raise RuntimeError('Missing bundled radio assets')
        sim = Simulation(levels)
        sim.start_new_game(Difficulty.MEDIUM, PlayerMode.ONE_PLAYER)
        sim.phase = GamePhase.PLAYING
        for mode in ViewProjectionMode:
            renderer = Renderer(screen, mode)
            sim.step(1/60, PlayerInput(fire=True), PlayerInput(), renderer.proj.logical_view_w)
            renderer.render(sim, 0, ALL_DISPLAY_MODES, False, AudioMode.OFF)
            renderer.draw_diagnostics('SMOKE OK')
            pygame.display.flip()
    finally:
        pygame.quit()


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == '--smoke-test':
        smoke_test()
        Path(sys.argv[2]).write_text(VERSION + '\n', encoding='utf-8')
    else:
        main()
