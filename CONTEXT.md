# Ray Nova — Developer & Architecture Context (v0.9.1)

## Module Map (Flat Repository Layout)
- `main.py` — Event loop, Linux/X11/Cinnamon display mode re-initialization, window icon setup, input polling for 1P and 2P modes, and frame pacing (`60 FPS`).
- `config.py` — Difficulty presets (`EASY`, `MEDIUM`, `HARD`), classic DOS & modern widescreen `DisplayMode` definitions, `PlayerMode` enum, and logical playfield constants (`LOGICAL_HEIGHT = 720`).
- `entities.py` — Pure dataclasses (`PlayerCraft`, `EnemyFighter`, `HomingMine`, `SurfaceTarget`, `WallBlock`, `Projectile`, `Particle`, `FloatingText`, `LevelSpec`) with zero rendering dependencies.
- `loader.py` — JSON parser loading sector definitions from `levels/*.json`.
- `simulation.py` — Seeded simulation core driven by timing.FixedStepper supporting 1P, 2P Alternating (per-player `PlayerAccount` and target-progress snapshots), and 2P Co-Op Wingmen, emitting symbolic sound events (`sound_events`).
- `projection.py` — `CameraProjection` strategy pattern with `TopDown25DProjection` and `ObliqueSlantProjection` (live-swappable via `V` key).
- `sprites.py` — Multi-layered procedural 2.5D aircraft renderer (supporting P1 Cyan and P2 Gold liveries), 3 enemy classes, beveled/extruded 3D bulkhead walls, and animated surface installations.
- `renderer.py` — Procedural deck geometry, shaded planet, directional spark particles, narrow beam rendering, wreck marks, scanner HUD and overlays. Do not reintroduce circular glow on moving entities.
- `voice.py` — Tactical Commander radio voice generator (`espeak-ng` + band-pass radio FX with tone-cadence fallback) and `RadioComms` playback manager.
- `sound.py` — SFX synthesis, reserved mixer channels, phase-specific music, engine mix and radio ducking.
- `music.py` — Pure standard-library stereo loop synthesis, phase routing and volume normalization.
- `deck_art.py` — Cached immutable world-coordinate industrial panel geometry, sector motifs, projected mine-port doors and side armor.
- `icon_gen.py` — Generates `assets/ray-nova.svg` and `assets/ray-nova.png` for the runtime window icon and Linux desktop launcher.

## Extending the Project
- **Adding New Levels:** Drop a new `sectorX_YY_name.json` file into `levels/`; `main.py` automatically discovers and sorts all `*.json` files.
- **Future v2.0 LAN Netplay:** Serialize `PlayerInput` structs over UDP/WebSockets and feed into `Simulation.step()` on lockstep or authoritative host.


## v0.5.5 additions
- `timing.py`: fixed-step accumulator, independent of pygame.
- `persistence.py`: local best score and settings, atomic JSON.
- `capture_screenshots.py`: SDL dummy real-renderer capture harness.
- `tests/test_core.py`: standard-library regression suite.
- `.github/workflows/test.yml`: opt-in manual test workflow; no automatic runs.
- Escape now requires reaching a boundary; bonus is pending until successful escape. No extra controls were introduced.
- Original JSONs unchanged. Keep stable paths for in-place ZIP upgrades. See DEVELOPMENT.md and TESTING.md for release contracts and verification status.

## v0.6.1 rendering decision
Player feedback rejected the v0.6.0 circular halos. Keep projectiles narrow and exhaust directional. Avoid premultiplied blending on straight-alpha surfaces. Add visual effects only after checking real renderer captures and player readability.

## v0.6.2 implementation constraints
Simulation and level JSONs are byte-identical to accepted v0.6.1. The beam-rendering method is unchanged. Keep decorative geometry separate from collision and use muted colors. New audio uses procedural WAV decoded through BytesIO; channels 0–4 reserved (radio now 4). F2 mixer settings persist under settings.volumes; old saves use defaults. Music is prepared at startup, not during frame rendering. No new dependencies; pygame runtime and captures remain unverified in the release environment.

## v0.6.3 implementation constraints
- `structures.py`: visual-only projected installation meshes; do not couple geometry to collisions. `mission.py`: pure shared reactor accuracy, bonus, rating and visual altitude functions. Keep the classic sprite path available.
- `simulation.py`: added touchdown radio, reactor result/actual award state, camera centering, stage-clear age and particle decay. Existing combat update, movement, collision and escape duration remain unchanged. Presentation samples the current cursor before advancing it on the Fire tick. No new gameplay phases.
- Campaign expands from four to six JSON files; stock TITANIUM escapes left, NEXIUM right. Never hardcode four sectors or a right-only escape in tests or UI. All six are included in the existing lexicographic discovery order.
- User locally confirmed v0.6.2 works in both views; requested greater prominence of ground objects in oblique view, and approved existing explosions. Preserve the audio mixer, beam rendering and base combat effects. Runtime graphics for v0.6.3 still need validation.


## v0.7.0 implementation constraints

- Preserve v0.6.3 campaign, flight, installation rendering, mission flow and mixer. v0.6.3 player acceptance was not explicitly reported.
- `arcade.py` isolates tuning constants; simulation controls ownership, lifetimes and points. Renderer adds angular pickup glyphs and compact chain/rapid HUD; no circular glow or change to existing projectile/explosion draw path.
- Historical v0.7.0 note: the score format was backward-compatible; 10,000-point extra-life pacing required playtesting. v0.9.0 raises this to 20,000.
- Prefer simplicity and direct-overwrite compatibility. No new dependencies or controls; document any subsequent balance changes.


## v0.7.2 implementation constraints
- `formations.py` owns four immutable profiles and sector schedules; the simulation owns spawning, movement and firing. Keep five ships per wave unless wave-wipe accounting is explicitly redesigned. Use the same profile for warnings and spawning.
- Eight levels, ordered by filename; OBSIDIAN and TITANIUM escape left. Keep original six files intact; future extensions beyond nine require numeric sorting instead of current lexicographic convention. Final debrief is determined dynamically from level count.
- Capture actual formations and final debrief; do not reintroduce circular beam glow. Keep audio and player flight independent from enemy tuning.


## v0.7.3 implementation constraints

- `volumetric.py` is render-only geometry; do not mutate level walls or entity state. It uses the existing oblique projection and software painter with backface culling; classic sprite paths unchanged. Preserve the existing beam/particle routines. Aircraft intentionally remain visible above ground geometry.
- EMP stays automatic and local; feedback is transient and deterministic. Do not use the gameplay RNG for electrical sparks; fighter fire timers are delayed without changing movement or granting kill points. `emp_pulses` resets on landing/stage reset.
- Eight-sector layout, movement, music and reactor rules retained. Actual appearance and frame rate need local SDL validation.

## v0.8.0 arcade shell

- `arcade_frontend.py`: pure leaderboard validation/ranking, initials state, pad normalization and merge, independent `AttractDemo` simulation.
- `gamepad.py`: pygame joystick adapter with two stable device slots, hot-plug and menu button edges; raw common controller layout, not universal mapping.
- `main.py`: owns pending initials, per-run submission guard, title idle timer, demo lifetime and retry; persists `scores`/`legacy_best` with existing scalar/settings. Keep demo separate from player state and save calls.
- `renderer.py`: title hints, score/initials/attract overlays only; combat drawing unchanged. `tests/test_frontend.py` exercises pure shell and optional SDL panels. Capture scenes 35–37 show the new UI.


## v0.9.0 release candidate

`diagnostics.py` is SDL-independent; renderer culls offscreen ground/sprite geometry and caches the escape tint surface. `EXTRA_LIFE_INTERVAL` in config.py is 20,000. The main event loop pauses on focus loss, merges pad menu edges and exposes F3. `main.py --smoke-test MARKER` is a headless frozen-resource/renderer check. Native packaging uses build.sh, build_windows.ps1, installer/ray-nova.iss and .github/workflows/release.yml. No new runtime dependencies or Wine. See DISTRIBUTION.md.

## v0.9.1 public preview

Public project files include LICENSE, AI_DEVELOPMENT.md, THIRD_PARTY_NOTICES.md, PUBLIC_RELEASE.md, RELEASE_REVIEW.md, RELEASE_NOTES.md and tools/release_check.py. Source-first publication, manual-only workflows, no Wine. The sector4 legacy ID is retained despite its new display name. No new simulation changes.
