# Testing v0.9.1

## Automated checks

```bash
python -m compileall -q *.py tests
python -m unittest discover -s tests -v
```

The core tests use Python standard library only and require no pygame. Coverage: fixed-step frame partition, pause backlog, reverse flip, reactor Fire release and timeout, all eight sectors at all three difficulties, escape failure, co-op escape and exhausted pilots, viewport tether, hot-seat progress, last-life callout, scoring/storage and version consistency.

**Previous v0.6.3 release preparation result:** 25 checks passed (14 core + 4 presentation + 7 campaign/mission checks); 3 optional pygame tests skipped. Python compilation passed. Tests cover new sector geometry, left escape (solo failure and co-op success), precise reactor score/timeout, stage-clear no duplicate scoring, six-sector looping and projected prism/altitude math. No actual renderer, mixer, screenshot capture or CI execution here: pygame-ce installation was unavailable. The first four level JSONs, sound/music modules and beam/particle draw method were checked unchanged against v0.6.2. Full new-level balance and visual prominence require player acceptance.

## Actual screenshots / rendering smoke test

Install runtime dependencies, then run:

```bash
python -m pip install -r requirements.txt
python capture_screenshots.py
```

The script uses SDL dummy video/audio and the real renderer at 1920x1080, not AI artwork. It captures staged, reproducible game states. 38 PNGs and CAPTURE_VERSION.txt should be written. Use `--out /tmp/ray-shots` to avoid modifying documentation screenshots. Use `--width 1280 --height 720` for alternate dimensions. The clean source archive contains no old screenshots. The capture script creates GALLERY.md and CAPTURE_VERSION.txt only after completion. Headless SDL and CI have not been run in this preparation environment.

## Manual acceptance before a stable/binary release

- Title: cycle options, open/close F1, exit and reopen; verify selected options and record persist.
- Solo: fly and reverse at full speed; test narrow gaps, firing, roll, collisions, pause and focus changes.
- Both views at 640x480 and 1920x1080: inspect HUD readability, camera behavior and particles.
- All sectors: unlock runway, hold Fire during landing, release and press, then escape in indicated direction; test wrong direction and timer expiration.
- Hot-seat: alternate after death; verify target progress, scores and independent sector progression.
- Co-op: split directions, lose one player's last life, enter reactor, escape with both/one/neither; verify no unintended resurrection.
- Audio: all modes, radio fallback, flip, explosions and stage clear; verify no clipping or excessive overlap.
- Run `python capture_screenshots.py` and inspect the actual images before publication.

Known limitations: one shared local leaderboard across modes/difficulties, raw gamepad mapping without remapping UI or hardware verification, no complete save-game, visual-only touchdown and brief geometric finale, escape obstacles are non-damaging by design, co-op tether during ordinary combat only. HUD fitting and control feel need real-window playtesting.

## Rendering hotfix acceptance
- Hold Fire in both projections and check that cyan/gold bolts are thin beams without rings.
- Check exhaust, moving particles, both co-op colors, shield-hit feedback and escape overlay.
- Inspect `09_plasma_beams.png` after capture. The optional pygame test checks beam dimensions against the actual renderer.

## v0.6.2 presentation acceptance
- Compare deck readability in both projections and all six sectors. Confirm decorative panels and ports do not resemble raised obstacles, and plasma beams remain thin without halos. Check sprite silhouette, wrecks and frame pacing at 1280x720 and 1920x1080.
- Listen to title, flight, reactor and escape music; verify stronger turbine at speed, alarm cadence, stage-clear fanfare and voice ducking. Check mute, pause, return to title and F2 adjustment in active flight and title.
- Verify F2 volume persistence after restart, M master modes, and all four layers at 0 and 100. Confirm no clipping, stutter or unwanted overlap on real audio hardware. The optional dummy-mixer test is not a listening test.
- Inspect capture scenes 10–14 and refresh screenshots before GitHub release.

## v0.6.3 acceptance
- Compare scenes 19 and 20 at identical size: radar, turret, fuel and core should stand out in oblique view; check no apparent new physical barriers. Ensure wrecks, HP bars and barrel rotation read clearly.
- On landing, release Fire and observe touchdown; aim at the middle and check that the displayed timing grade and awarded points agree with difficulty. A missed press/timeout still activates overload; hold the escape direction immediately.
- Play TITANIUM (left) and NEXIUM (right) on each difficulty, especially new wall lanes and target threshold. Simulation tests use staged landings and do not establish full playthrough balance.
- Verify finale lasts less than a second and Enter advances; check radio, co-op and F2. Review screenshots 15–21. Optional SDL smoke test exercises both projections at 640x400 and 1280x720, all six sectors and mission states.


## v0.7.0 results and acceptance

38 tests passed (25 previous pure tests plus 13 arcade tests), four optional pygame tests skipped, zero failures. Compile check passed. Arcade checks cover multiplier cap, timeout, real hit, drop cycle/clearance, shield/full shield, rapid expiry, EMP range, co-op ownership, near-miss eligibility and collision, landing cleanup, dead pilot/expiry, actual projectile kills and extra-life popup. The SDL check for capsules and HUD in both projections was added but not executed. Actual capture, sound playback and balancing still require pygame-ce locally.

- Chain several kills, confirm x1–x5, timer depletion and reset after shield damage.
- Collect all three capsule types, check eight-second rapid duration and clear radius; no need for new keys. Confirm color/symbol readability and no beam halos.
- Dodge hostile bolts, check one reward per pass and no reward for hits/invulnerability. Near-miss detection samples at 60 Hz and is not a continuous swept collision test.
- Check score/life inflation and pickup frequency in an ordinary playthrough, both solo and co-op. Compare with v0.6.3, and play the six sectors including leftward TITANIUM escape.
- Generate screenshots 22/23 and review the new HUD at both low and high resolution. Confirm short cues do not overpower combat sounds.


## v0.7.2 results and acceptance

44 checks passed (38 previous + 6 formation/finale tests); 4 optional pygame tests skipped. The updated campaign tests verify eight maps, escape in both directions and looping after VIII. New tests cover slot spacing/bounds, sector order, spawn direction and health, enemy-count gate, shot speed/spread, actual tracking and fire cadence, five-kill wave wipe with combo, and co-op final escape at all difficulties. Pygame-ce installation was unavailable; actual renderer/mixer, capture and GitHub Actions were not executed locally.

- Play all patterns at each difficulty; confirm wedge and split tracking are dodgeable, drones' double bolts readable, and waves can be wiped. Test both projections, solo and co-op.
- Play OBSIDIAN and NOVA CORE from briefing through actual runway unlock. Verify target reachability, left/right escape, final debrief and new loop. Automated escape tests stage the landing, not a full human run.
- Capture scenes 24–30; inspect new deck motifs and compare beam clarity. Balance the new formations and eight-sector score/life economy before a stable release.


## v0.7.3 results and acceptance

52 pure checks passed (44 previous + 8 new); five optional pygame-dependent tests skipped. New checks verify visual-only wall height, distinct finite hull geometry, yaw/roll transforms, constant-radius capsule rotation, EMP inclusive range and no points/RNG changes, real fighter firing delay, pulse expiry/reset and co-op collector center. The optional SDL test renders both views and EMP at two resolutions. Compile check passed. Pygame-ce installation was unavailable, so actual new images, audio playback and frame rate are unverified.

Local acceptance: compare 31/32; verify higher bulkheads still clearly show their footprint, ships bank and reverse without odd artifacts, capsule icons stay readable, and no persistent halos appear. Collect each type; EMP should clear nearby hostile shots/mines, display counts and delay fighter fire without stopping movement. Compare 33/34, check HUD at 640x400 and 1920x1080, and play both perspectives through a sector.

## v0.8.0 results and acceptance

60 pure tests passed (52 previous + 8 new); six optional SDL tests skipped. Compilation passed. New tests cover top-ten ordering/ties, malformed rows, initials editing, legacy save roundtrip, gamepad deadzone and merged directions, per-pilot candidates, bounded isolated demo, and restart semantics. Optional SDL test draws the three new overlays at 640x400 and 1280x720 and polls without a controller. The SDL event loop, actual gamepad mapping and runtime images/audio are not verified in this environment. All eight JSON maps and simulation, audio, sprites and volumetric modules were checked byte-identical to v0.7.3.

Local acceptance: H opens and closes the scoreboard; finish a game, enter initials, exit/reopen and verify record persistence and old best. Test Esc skip and F5 retry; test co-op and hot-seat entries. Connect two physical pads and verify axes, A/B, Start/Back, X/Y, menu edges and hot-unplug without stuck input; test simultaneous keyboard and gamepad. Leave title for 18 seconds, observe demo, interrupt it, verify table and pilot state unchanged. Generate scenes 35–37. Full balance and long-session performance remain v0.9.0 acceptance tasks.


## v0.9.0 results and acceptance

63 pure tests passed (60 previous plus 3 new); seven optional SDL tests skipped, including the new smoke test. Compilation and Bash syntax checks passed. New tests exercise FPS averaging, culling boundaries, per-account and multi-threshold extra lives. Eight maps and audio assets/code, volumetric meshes, projectile drawing and flight parameters remain unchanged. No measured FPS gain or real Windows installer build/installation is claimed.

- F3 in both views and multiple resolutions; compare FPS and frame time before/after, inspect edge culling and escape tint. Alt-Tab during combat/reactor/escape; resume manually. Verify both pads and keyboard still work.
- Play all eight maps with the 20,000-point extra-life rule; assess deaths, rewards, combo and difficulty. Existing records are retained but not directly comparable.
- Execute `python main.py --smoke-test /tmp/ray-smoke.txt` with pygame installed; verify version marker. Before any binary publication, optionally run the native build workflow, review third-party licenses and checksummed packages, and test actual Windows install/upgrade/uninstall and Linux target compatibility.
- Capture 38 scenes (scene 38 includes illustrative diagnostic values); inspect actual images. See DISTRIBUTION.md.

## v0.9.1 public source gate — 2026-12-29

Local verification: 70 tests discovered, 63 passed, seven skipped because pygame-ce could not be installed in the preparation environment. The source gate passed on the clean staged Git index, including Python compilation, Bash syntax, version consistency, eight-map count, manual-only workflow declarations, documentation links, screenshot index and Git staged whitespace checks. Actual SDL, `--full`, hardware, performance and binary acceptance are NOT confirmed. The first, second, third and fifth through eighth maps are unchanged; Sector IV changes three descriptive JSON fields only. Simulation, persistence, event loop, audio, geometry, input and runtime dependency files are unchanged. See RELEASE_REVIEW.md.

Before making the repository public, run `python tools/release_check.py --full` in a pygame-ce environment and test the real application. If publishing without images, retain the source-only gallery placeholder; if publishing images, regenerate all 38 and review them. Source preview does not certify any executable or installer.
