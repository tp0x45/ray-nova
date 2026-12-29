# Ray Nova — Software & Game Design Specification (v0.9.1)

## 1. Vision & Scope
**Ray Nova** is a cross-platform desktop arcade super-scroller built with Python 3.11+ and `pygame-ce`. It modernizes the bi-directional deck-skimming loop of *Uridium* (1986) with high-resolution layered 2.5D visuals, swappable camera projections (Top-Down 2.5D and Oblique 3D Slant), procedural 16-bit audio, 2-player shared-keyboard modes, and an 8-sector campaign.

## 2. Campaign & World Sectors
| Sector | Dreadnought | Theme & Palette | Deck Length | Surface Targets |
| :--- | :--- | :--- | :--- | :--- |
| **Sector I** | *FERRUM* | Orbital Foundry Platforms (Steel & Cyan) | `6400` | 12 |
| **Sector II** | *GLACIUM* | Cryo-Glacier Harvesters (Ice Blue & Frost) | `7200` | 13 |
| **Sector III** | *PYRIUM* | Magma Smelter Barges (Basalt & Molten Amber) | `7800` | 14 |
| **Sector IV** | *IRIDIUM PRIME* | Deep-Space Core Armada (Obsidian & Gold) | `8400` | 16 |
| **Sector V** | *TITANIUM* | Mining Armada (Green Steel) | `8800` | 18 |
| **Sector VI** | *NEXIUM* | Relay Fleet (Silver Blue) | `9200` | 19 |
| **Sector VII** | *OBSIDIAN* | Military Launch Carrier (Charcoal & Red) | `9600` | 22 |
| **Sector VIII** | *NOVA CORE* | Central Orbital Fortress (Violet & Silver) | `10000` | 24 |

Clearing Sector VIII displays campaign completion; Enter starts **Loop 2+** with retained score and escalating enemy speed.

## 3. Gameplay State Machine
1. `TITLE` — Configure Difficulty (`EASY`/`MEDIUM`/`HARD`), Player Mode (`1P`, `2P ALTERNATING`, `2P CO-OP`), Video Mode (`640x400` to `1920x1080`), Projection (`CLASSIC 2.5D` / `OBLIQUE 3D`), and Audio Mode (`SFX + RADIO VOICE` / `OFF (MUTED)` / `SFX ONLY`).
2. `BRIEFING` — Pre-sortie tactical card identifying active pilot (`PLAYER 1` / `PLAYER 2` / `CO-OP WINGMEN`) and sector intel.
3. `PLAYING` — Bi-directional horizontal flight, 180° reverse-flip lift boost, 90° knife-edge roll, aerial wave combat, surface target destruction, and indestructible homing mine evasion.
4. `REACTOR_MINIGAME` — Unlocked when `LAND NOW!` triggers; landing on `RWY-01` opens the reactor timing bar (1,000–10,000 base points). A fresh Fire press after 0.5 s is required; timeout selects the minimum.
5. `SELF_DESTRUCT` — 4.5-second chain-explosion escape run requiring the indicated carrier edge plus 60 logical units; timeout costs a life for each unescaped living pilot. A successful escape awards the reactor bonus.
6. `STAGE_CLEAR` / `GAME_OVER` — Debrief summary and progression or turn handoff.

## 4. Controls & Player Modes
- **1P & 2P Alternating:** `Arrows` or `WASD` to move/flip, `Space` or `Z` to fire, `Shift` / `X` / `C` (or `Fire + Up/Down`) for 90° knife-edge roll.
- **2P Co-Op Wingmen (Simultaneous):**
  - **Player 1 (Cyan Ray):** `WASD` move, `Space` fire, `Left Shift` edge-roll.
  - **Player 2 (Gold Ray):** `Arrow Keys` move, `Enter` or `Right Ctrl` fire, `Right Shift` edge-roll.
- **Hotkeys:** `V` (Toggle Classic 2.5D / Oblique 3D Slant live), `M` (Cycle master audio modes), `F2` (Audio mixer), `P` (Pause), `F1` (Manual Overlay), `F11` (Fullscreen), `Esc` (Menu/Quit).

## 5. Tactical Commander Radio Comms
- Multi-choice rotating radio callouts (`CALLOUT_VARIANTS` in `voice.py`) for stage launch, `1.1s` advance enemy wave warnings (*Bogeys*, *Bandits*, *Armored Drones*), homing mine launches, critical shield (`1 HP`), final reserve life (`last_ray`), runway unlock (`land`), and reactor overload detonation (`reactor_blown`).
- Processed at `44.1 kHz` stereo through a `240 Hz – 4800 Hz` cockpit band-pass filter with peak normalization (`0.72` target peak) and `28 ms` squelch clicks (`pico2wave` / `espeak-ng` / clean tone-cadence fallback).


## 6. Runtime contracts

- `timing.FixedStepper` advances at 60 Hz, with at most 250 ms frame catch-up; paused/help states discard backlog. Rendering remains independent of simulation ticks. Keyboard is sampled per render frame; very short taps between frames are not guaranteed.
- Flight tuning in config.py: 650 maximum horizontal speed, 180 cruise, 1600 acceleration, 360 vertical strafe, 0.22 s flip with 18-unit altitude pulse.
- Co-op uses viewport-width tether in combat, and surviving wingmen rally at the runway for escape. Exhausted pilots stay dead at stage progression. Hot-seat retains target HP, cleared waves and runway state, not transient entities.
- Persistence stores one global best individual score and selected settings as atomic JSON outside the repository. No save-game or per-mode leaderboard.
- Current rendering uses procedural geometry, directional spark particles, narrow plasma beams, speed-dependent triangular exhaust flames, detailed deck paneling and wreck marks. No circular glow compositing. v0.6.2 adds cached world-coordinate industrial panel templates and distinct static/animated sprite details. Decorative geometry is not part of collision or simulation state.

## 7. Audio presentation contracts (v0.6.2)

- `music.py` generates original stereo 44.1 kHz signed 16-bit WAV loops using Python standard library; four phase-specific tracks plus two one-second harmonic engine beds. The high/low engine mix follows the fastest surviving craft, not actual sample-rate pitch modulation.
- Mixer channels 0–4 are reserved: music, low engine, high engine, escape alarm and radio. Other channels play transient SFX. WAV bytes are decoded through file-like streams, not passed as raw PCM.
- Independent persisted integer levels (music 40, effects 80, engine 35, radio 85 by default); M preserves its three legacy enum values. Music and engine are enabled in both non-muted modes, unless set to zero. F2 pauses active gameplay. Continuous layers stop while paused/help; previous short one-shot cues may finish.
- Music and engine are attenuated while radio is active. Escape alarm cadence increases near timeout. Stage-clear uses the existing fanfare rather than overlapping both success cues. No third-party recorded music or external synth dependency.
- The audio synthesis/mixer is unchanged in v0.6.3; touchdown adds a radio group with the existing speech/fallback path. Audio and rendering runtime behavior require pygame-ce validation; see TESTING.md.

## 8. Expanded campaign and mission presentation (v0.6.3)

- Existing four JSONs are byte-identical. Two new levels use the same schema; TITANIUM has runway x=700 and length 8800, NEXIUM x=8120 and length 9200. Nearest-end escape remains based on landing position. At v0.6.3 Sector VI wrapped to Sector I; v0.7.2 moves that boundary to Sector VIII. New layouts/thresholds are provisional pending actual play balancing.
- `structures.py` renders solid prism footprints using the oblique world projection, with visible near/left faces, layered meshes, radar mast animation, rotating turret aim, cylindrical fuel tanks, core energy accents and low wrecks. Ground installations and walls share near-edge painter ordering. This is a 2.5D approximation, not a full depth-buffer 3D engine. Classic sprites and collision rules are unchanged.
- `mission.py` shares the reactor accuracy and base bonus formula between renderer and simulation. The selected cursor is sampled before the tick's movement when Fire is pressed. Timeout yields minimum. State stores result, precision and actual awarded points; the bonus is paid once on successful escape. The visual landing and takeoff use 0.5 s arming and 0.45 s lift without extending the escape deadline or changing craft physics. Touchdown uses existing radio and camera centering.
- Stage clear advances an approximately 0.85 s geometric burst, scorch marks, particle decay and camera movement, then shows the debrief; Enter can skip. No alteration of ordinary combat particle/explosion mechanics, projectile rendering, soundtrack or input mapping. Full carrier destruction is a presentation cue rather than a physical simulation.


## 9. Arcade rules (v0.7.0)

Pure constants and helpers live in `arcade.py`; `Simulation` owns the transient pickup list and stage-wide kill/drop counters. PlayerCraft owns chain, chain timer, rapid timer and near-miss cooldown. Projectile tracks candidate and completed near misses by pilot ID. Kill multipliers apply to credited projectile kills only; the existing difficulty rounding, extra-life thresholds and score persistence remain unchanged. Drop cadence is deterministic, checks bounds, wall clearance and nearby live targets/capsules, and skips a drop if no valid point exists. The type rotates only after a successful spawn. At most three active pickups, 12-second TTL, automatic nearest-living-player collection within 37 units. Rapid interval 0.075 s vs 0.13 s nominal; 60 Hz quantization applies. EMP clears hostile bullets and mines within 250 units, without awards; v0.7.3 also sets nearby living fighter fire timers to max(current, 2 seconds). Near miss uses discrete 60 Hz hitbox-gap samples (18-unit entry, 30-unit exit); no collision geometry changes. Once per projectile per pilot, 0.8 s cooldown, 100 base points. New HUD is independent of projection; v0.7.3 uses volumetric capsules only in oblique view and do not modify beam rendering. See MANUAL for gameplay semantics and TESTING for limitations.


## 10. Formation and campaign contracts (v0.7.2)

`formations.py` is pure standard-library logic: immutable profiles, deterministic sector schedules, five slot offsets, bounded formation centers, limited vertical tracking and shot vectors. Scout speed is 1.0, wedge 1.22, column .78, split 1.08 times the previous nominal enemy speed (difficulty and loop scaling remain). Relative shot intervals are 1.15, .95, 1.75, 1.15; only column emits two bolts, at ±.15 radians. Wedge/split track at at most 52/24 units per second; lead time .16/.08 seconds, capped at 90 horizontal and 55 vertical units. Fire is horizontally inside viewport and within the existing distance threshold. Spawn side follows lead pilot facing; current enemy-count spawn gate is retained (<8, at most 12 after spawn). Radio warnings use the same scheduled profile as spawns. All kills and five-ship wave wipes use existing scoring.

The first six JSONs are unchanged. OBSIDIAN runway x=480, NOVA CORE x=8900; both width 500. New motifs are decorative. No additional enemy type, new key, collision geometry, or boss-only rule. Last-sector debrief distinguishes the next loop from a new sector; final battle uses normal runway/reactor/escape. New attack tuning and maps are provisional pending playtest.


## 11. Volumetric rendering and EMP contracts (v0.7.3)

`volumetric.py` constructs procedural convex-part meshes, transforms local coordinates by yaw/roll, culls back faces and sorts visible faces by approximate oblique depth. Wall height is a render-only `min(96, max(52, 1.7 * z_height))`. Original wall footprint and collision fields remain authoritative. Aircraft are depth-sorted together in oblique mode, intentionally drawn above ground obstacles to keep player/threats visible. This is a software painter, not a z-buffer; intersecting faces may occasionally overlap imperfectly. Capsule body rotation/bob is visual only; the label and icon face the screen. No gameplay RNG is consumed by these features.

`Simulation.emp_pulses` holds immutable cleared positions plus age and jam count. Pulse lasts .48 s in simulation time, clears on stage reset and landing, and does not follow the craft. EMP range is inclusive, centered on the collecting pilot; hostile projectile and mine removal is immediate, nearby living enemy fighter timers are extended to at least 2 s. No changes to turret fire, movement, contact damage, friendly shots, points or collision geometry. The visual feedback is segmented line strokes only, not alpha glow disks. Distinct cues route through the existing effects mixer.

## 12. Arcade shell (v0.8.0)

`arcade_frontend.py` is pygame-independent: normalize and sort score records, limit to ten, reject malformed/nonpositive records, preserve stable ties, edit three uppercase alphanumeric initials, convert deadzoned pad inputs and merge conflicting directions. `main.py` owns the per-run submission guard and qualifying-player queue; a game-over event or debrief exit can submit individual scores once, but abandoning a live mission cannot. Persistent JSON now adds `scores` and `legacy_best` alongside `high_score` and settings. Score rows include initials, integer score, Difficulty and PlayerMode values, and pilot ID. The legacy scalar remains separate because old scoring differs; no synthetic historic entries. Single global leaderboard, not separate competitive ladders.

`gamepad.py` uses pygame joystick polling and device-added/removed events, stable instance IDs and two slots; digital input is thresholded at ±0.35. Menu actions use rising edges. Mapping assumes common raw axis/button indices rather than SDL standardized controller remapping, so device-specific verification is mandatory. `AttractDemo` instantiates an independent Simulation with its own accounts/RNG; simple lane steering and auto-fire run via the same fixed timestep. Title idle threshold 18 s, maximum demo duration 24 s. Demo sounds and radio events are discarded and title music remains. No changes to the actual simulation state machine or gameplay balance. Retry uses the existing start_new_game path.


## 13. Release candidate (v0.9.0)

Fixed-step simulation remains 60 Hz; frame diagnostics average up to 60 nonzero frame durations. Offscreen geometry is culled using conservative horizontal margins, without altering collisions. Extra lives are granted each 20,000 scored points per account. Focus loss pauses active phases. Native executable builds must load eight maps and render both projections before emitting a successful marker. See DISTRIBUTION.md.

## 14. Public preview (v0.9.1)

No simulation or collision changes. Sector IV display name is IRIDIUM PRIME; legacy filename/ID kept. Source-only public baseline, manual-only CI and no mandatory online service. See [Public release](PUBLIC_RELEASE.md).
