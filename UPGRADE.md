# Upgrade Guide

## Upgrading to v0.9.1

1. Back up or commit your current project folder.
2. Unpack `ray-nova-v0.9.1.zip` over the existing `ray-nova/` folder and allow file replacement.
3. Activate your existing virtual environment and run:

```bash
python -m pip install -r requirements.txt
python main.py
```

4. Optional validation:

```bash
python -m unittest discover -s tests -v
python capture_screenshots.py
```

## Compatibility notes

- The archive is prepared for direct overwrite-style updates, just like v0.5.5.
- Keep your existing `.git/`, `.venv/`, `assets/`, `build/`, `dist/` and other local folders.
- `levels/` remain compatible; all eight v0.8.0 JSONs are byte-identical.
- If you distribute a refreshed manual or GitHub release, regenerate screenshots locally after installing pygame/pygame-ce.

No new runtime dependencies and no asset rebuild required when running `python main.py`. Rebuild only if using the packaged executable. The clean archive omits old PNGs. Overlay does not remove existing files; preserve local screenshots outside the public staging tree and generate fresh captures. For the initial public import use a fresh directory rather than publishing the development folder/history.

The mixer reads old settings transparently; new volume defaults apply only where values are absent. New modules structures.py and mission.py must be copied together with the modified source. If the first launch takes slightly longer, the soundtrack is being synthesized. Use F2 to adjust audio; music/engine can be independently disabled.

Existing assets/voices need not be deleted. The new touchdown callout uses runtime TTS or the existing fallback when its WAV is absent. Rebuilding the executable also bakes the new radio clip.

Copy the new `arcade.py` together with the updated modules. No migration is needed. The previous high score is retained but the new kill multipliers mean scores are not directly comparable across releases. No rebuild is needed for Python execution.

Copy `formations.py` and both new level JSONs along with the rest of the archive. No new migration, dependencies or asset rebuild. Existing record remains readable; changed enemy mix and longer campaign affect score comparability.

Copy `volumetric.py` with all updated modules. No new dependencies, data migrations or asset rebuild required. The EMP improvement changes combat balance slightly; prior high scores are retained.

Copy `arcade_frontend.py` and `gamepad.py` together with `main.py` and `renderer.py`. No new dependencies. The existing save JSON is migrated on normal persistence: old `high_score` and settings are retained; `legacy_best` records the pre-table best, and `scores` starts empty unless already present. Back up the save file if rollback matters (`RAY_NOVA_SAVE_PATH` override, otherwise APPDATA or XDG_DATA_HOME / ~/.local/share under ray-nova/save_data.json). Running older versions after v0.8.0 may overwrite the new fields. No rebuild is required for Python execution; rebuild the executable if using the desktop launcher.

## v0.9.0 changes

Copy diagnostics.py and the new build/distribution files together with the rest. F3 is optional; runtime dependencies and save schema are unchanged. Extra lives now occur every 20,000 points, so the retained scores are not strictly comparable. Build-only requirements are in requirements-build.txt. No Wine. Rebuild only for the installed executable; see [Distribution](DISTRIBUTION.md).

## v0.9.1 public preparation

Sector IV keeps its filename and internal ID; do not rename/delete the old JSON. Only public display names change. No save migration. Preserve the working tree separately and use the fresh ZIP for a clean Git import. See [Public release](PUBLIC_RELEASE.md).
