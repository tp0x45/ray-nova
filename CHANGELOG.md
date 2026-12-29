# Changelog

## v0.9.1 — Public Preview

- Source-first MIT publication package, AI provenance, third-party notices, contribution/security guidance and public release gate.
- Manual-only GitHub workflows; native artifacts experimental and withheld pending licensing and platform acceptance.
- Sector IV display name IRIDIUM PRIME; legacy internal filename/ID preserved. Title tagline now independent; no mechanical or map-geometry change.
- Removed stale reference PNGs from clean source archive; capture script generates current gallery. No new SDL results claimed.
- No runtime dependency, save-format or flight/score changes.

## v0.9.0 — Release Candidate & Cross-Platform Distribution

- Added F3 FPS/frame-time/fixed-step overlay, conservative offscreen culling, reused escape tint surface, focus-loss pause and dual-pad menu edge merge.
- Raised extra-life interval from 10,000 to 20,000 points; provisional balancing, existing scores preserved.
- Native builds for Linux/Windows, Inno Setup, GitHub Actions artifact packaging, checksums and bundled smoke test. No Wine dependency; no binaries built locally.
- 63 pure checks passed; seven SDL checks skipped. 38 capture scenes supported; real captures, hardware tests and full playtest pending.

## v0.8.0 — Complete Arcade Experience

- Local top-ten leaderboard with three-character initials, individual pilot scores, difficulty and player-mode tags; stable tie ordering, validated records, preserved legacy best score.
- Two hot-pluggable joystick slots, stick/D-pad with deadzone, keyboard merging and edge-triggered menu controls. Common raw Xbox-style mapping; hardware validation pending.
- Real-simulation attract demo after 18 s idle, up to 24 s, without persistence or game radio; keyboard or pad action exits demo.
- Quick retry from game over (F5 / pad X), improved title hints and fitted text, score and initials overlays. No simulation, audio, map or combat-render changes.
- 60 tests passed, six SDL tests skipped; 37 capture scenes supported, actual captures pending pygame-ce.

## v0.7.3 — Volumetric 3D & Combat Feedback

- Oblique-only taller bulkheads, front ribs and base markings; volumetric procedural player/enemy hulls with yaw, roll, shading and projected shadows; rotating supply capsules with readable symbols. Ground collision and classic sprites unchanged.
- Automatic EMP now reports cleared hostile shots/mines and jammed fighters, postpones nearby fighters' next shot by at least two seconds, adds a short segmented pulse and distinct pickup audio. No damage or points.
- All eight maps and existing beam/particle renderer unchanged. 52 pure checks passed, five SDL checks skipped; 34 capture scenes supported, actual screenshots pending pygame-ce.

## v0.7.2 — Enemy Formations & Full Campaign

- Combined the planned v0.7.1 and v0.7.2 milestones; no separate v0.7.1 archive. Four deterministic five-ship formations, sector-dependent sequencing, bounded tracking/leading shots and slower two-bolt drone spread. Enemy fire requires on-screen horizontal position.
- Added OBSIDIAN (22 targets, 9600 units, left escape) and NOVA CORE (24 targets, 10000 units, right escape), distinct low-contrast deck motifs and campaign-complete debrief. The original six JSONs remain unchanged.
- Existing combo, power-ups, near misses, flight, reactor, sound and beam rendering retained. No new dependencies.
- 44 automated checks passed; four pygame-dependent checks skipped. Added seven capture scenes (30 total); actual new screenshots and local gameplay balance are pending pygame-ce.

## v0.7.0 — Arcade Gameplay

- Added per-pilot 2.5-second kill chains, x1–x5 combat multiplier, hit/timeout/landing resets, score popups and HUD.
- Added deterministic rotating SHIELD, RAPID and EMP automatic pickups, local safety checks, 12-second expiry and co-op ownership.
- Added hostile-plasma near misses with one award per projectile per pilot and a reward cooldown. Two synthesized feedback cues; existing music and explosions preserved.
- All six sector JSONs and existing beam/particle drawing unchanged. Existing score file and extra-life thresholds preserved; score inflation and pickup frequency need player balancing.
- 38 automated tests passed, four optional SDL tests skipped; 23-scene capture harness, current images pending pygame-ce runtime.


## v0.6.3 — Industrial 3D, Landing & Expanded Campaign (2026-11-28)

- Added oblique-only volumetric surface installations, wrecks, shadows and shared ground-object painter ordering; retained classic sprites and collision footprints.
- Added TITANIUM (18 targets, left runway) and NEXIUM (19 targets, right runway), unique deck motifs, and six-sector HUD/loop progression. Original four JSONs unchanged.
- Improved landing/takeoff presentation, touchdown radio, reactor UI with live sync/bonus, explicit result, pending versus awarded points, and brief geometric destruction finale. Timing bar remains a bonus challenge, not a pass/fail gate.
- Preserved combat beams, particle logic, flight controls, difficulty and audio mixer/loops.
- Added campaign/mission tests and expanded capture harness to 21 scenes; 25 checks passed and 3 pygame-dependent checks skipped. Actual rendered screenshots, audio and new-level balance require local playtest.

## v0.6.2 — Industrial Visuals & Immersive Audio (2026-11-28)

- Added four sector-specific industrial panel motifs, edge service bays, extruded side armor, animated mine-port shutters, detailed bulkheads, installations, wrecks and differentiated enemy silhouettes. Subtle player wing details preserve the original shape.
- Added four original procedural synth music loops, two thrust-responsive turbine beds, repeating escape alarm, reserved mixer channels and radio ducking. Corrected WAV decoding for synthesized SFX and fallback radio. Existing SFX retained and rebalanced; no third-party soundtrack.
- Added F2 audio mixer with four independent saved volumes; legacy M modes and save data remain compatible.
- Simulation, level definitions and narrow beam renderer unchanged from v0.6.1. No circular glow halos.
- Added pure geometry/audio tests and optional pygame mixer test; capture script now generates 14 real-renderer scenes. 18 tests passed; 2 SDL-dependent tests skipped. No fresh screenshots or live audio/visual playtest here because pygame-ce is unavailable.

## v0.6.1 — Rendering Hotfix (2026-11-28)

- Removed circular glow halos and incorrect premultiplied-alpha compositing after player feedback on v0.6.0.
- Restored crisp twin plasma beams and enemy diamonds; replaced particle dots with short directional sparks.
- Restored v0.5.5 exhaust emission density; speed-dependent triangular engine flames retain visual motion.
- Removed circular nebula blobs; retained deck details, wrecks, parallax stars, escape alarms and progression. Reduced escape tint and kept HUD above it.
- Added optional pygame pixel-level beam regression check and a ninth screenshot scene for plasma beams.
- Core tests passed; graphical check skipped locally because pygame-ce is unavailable. No fresh screenshots or audio playtest performed.

## v0.6.0 — Visual & Audio Overhaul (2026-11-28)

### Changed
- Upgraded procedural rendering with richer parallax space backgrounds, nebula haze, streaking stars during self-destruct, stronger deck paneling, hazard striping and brighter accent beacons.
- Improved runway readability with glow cues and carrier-surface details intended to make the dreadnought feel more alive.
- Added visible destruction remnants for eliminated surface targets, stronger projectile/particle glow, more dramatic engine exhaust and a more energetic escape sequence presentation.
- Added self-destruct warning tint/stripe overlay and stronger end-of-level presentation with score feedback.
- Added two new synthesized cues: self-destruct alarm and escape-success sting.
- Kept gameplay rules from v0.5.5 stable so the improved look-and-feel does not break progression, co-op or hot-seat behavior.

### Verification and limitations
- Core simulation regression tests passed locally (14/14).
- The release-preparation environment still lacked pygame/pygame-ce, so interactive rendering, audio playback and screenshot regeneration were not executed here. Use the included capture script locally after installing requirements.

## v0.5.5 — Core Stabilization (2026-11-28)

### Changed
- Fixed 60 Hz simulation accumulator with a 250 ms catch-up cap.
- Faster flight tuning (650 maximum speed, 180 cruise, 1600 acceleration, 360 strafe); 220 ms reverse with synchronized facing, velocity and altitude pulse. Fire is suspended during reversal.
- Reactor requires a fresh Fire press after a 0.5 s arming delay; timeout gives the minimum base bonus.
- Escape requires crossing the indicated end of the carrier within 4.5 s. Failure costs a craft; all survivors failing causes a sector retry or game over. A surviving co-op pilot can complete the sector; reactor points are awarded only after successful escape.
- Co-op tether accounts for viewport width; exhausted players remain dead across stage changes. Living wingmen rally at the runway on takeoff.
- Hot-seat preserves each pilot's surface target HP, cleared waves and runway unlock across ordinary turn handoffs. Transient combat entities reset.
- Persistent global best score, difficulty, player mode, projection, selected resolution and audio mode; local JSON outside the repository.
- Scanner target markers, target/wave counts, escape countdown and direction, pause and title help overlays; final-life radio trigger corrected.
- Added automated regression tests, headless screenshot capture, GitHub workflow, release and upgrade documentation.

### Verification and limitations
- Core simulation tests passed locally (see TESTING.md). pygame-ce was unavailable in the release preparation environment, so rendering/audio, interactive play, screenshot capture and CI have not yet been executed there.
- Included four screenshots are unchanged v0.5.4 references. Regenerate with `python capture_screenshots.py` after installing dependencies.
- No new music, glow system, controller support, combo mechanic, or elaborate landing animation in this stabilization release.

## v0.5.4 — Gemini baseline

Imported original archive: four sectors, difficulty presets, classic/oblique projection, solo/hot-seat/co-op, procedural graphics/audio and commander radio. Earlier detailed release history was not supplied; no invented entries.
