# Development & release standard

- Keep the flat Python/pygame-ce architecture, `ray-nova/` archive root, JSON schema and existing controls unless explicitly documented otherwise.
- Work incrementally; keep a clean Git baseline and review diffs. Never include `.git`, environments, bytecode caches or player data in release ZIPs.
- Update README, MANUAL, SPEC, CONTEXT, CHANGELOG, VERSION, ROADMAP, UPGRADE and TESTING for every release; keep config.VERSION synchronized (tested).
- Do not describe planned functionality as implemented. Record known limitations and distinguish automated tests from manual playtesting.
- Regenerate real renderer screenshots using `capture_screenshots.py` after visual/UI changes. If capture cannot be run, omit outdated images from the public source archive.
- Run compile checks, core tests, headless rendering, manual playtest and audio checks where available. Keep the existing original project separately for rollback.
- Do not add mandatory controls unnecessarily; optimize readability, responsiveness and quick replay.

- Visual acceptance criterion (v0.6.1): no decorative circular halos on moving beams or exhaust; maintain silhouette and hazard readability.

- v0.6.2 presentation rule: keep new deck decorations outside the simulation and collision geometry. Maintain separate audio synthesis and runtime routing. Verify both projections, thin beams and the mixer; never infer visual quality from core test success alone.

- v0.6.3: keep six-sector discovery dynamic, verify both escape directions and preserve collision footprints independently from elevated visual meshes. Live reactor preview and awarded score must use shared scoring helpers. Capture matched classic/oblique scenes and the landing/escape/debrief states before tagging.

- v0.7.0: keep arcade effects per pilot, deterministic and bounded. Separate pure tests from SDL smoke tests; do not alter base flight or beam visuals for arcade bonuses. Treat combo and extra-life economy as provisional until real playtesting.

- v0.7.2: keep formation profile logic pure and test actual spawning/firing, five-kill wave wipe and all eight sector escapes. Preserve original six maps, player flight, beam visuals and audio. New levels and attack balance require playtesting.

- v0.7.3: preserve the classic sprite path and use render-only geometry for oblique walls, craft and capsules. Keep EMP local/automatic; test timer semantics and transient effects without adding gameplay RNG. Validate actual appearance and performance with SDL before release.

- v0.8.0: isolate shell and input adapter from the simulation. Preserve the legacy score and never submit demo scores; validate table size, initials and ties. Check hardware controller mapping and disconnect/reconnect with real pads, all modes, keyboard fallback and initials entry before stable release. Keep DEVELOPMENT.md and the screenshot index current alongside all nine core documents.


- v0.9.0: retain unchanged runtime dependencies; build-only dependencies live in requirements-build.txt. Verify F3 and focus-loss pause, both controllers and extra-life thresholds. Use native CI runners and smoke-test markers; never claim a binary was built until the workflow succeeds. Review installer upgrades, saves, signatures and checksums before publication. Maintain DISTRIBUTION.md as an additional core document.

- v0.9.1: source-only release by default; run `python tools/release_check.py` locally, `--full` with pygame. Never trigger CI on pushes, tags or PRs by default. Maintain licensing/provenance, release and security documents; review binary dependencies separately. Do not commit stale screenshots, generated voice/icon assets, local saves or build output.
