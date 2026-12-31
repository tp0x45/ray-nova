# Ray Nova

**Retro bidirectional arcade space combat in Python and pygame-ce.**

**v0.9.1 — Public Preview | Experimental work in progress | MIT**

[Manual](MANUAL.md) · [In-engine gallery](docs/screenshots/GALLERY.md) · [Changelog](CHANGELOG.md) · [Release notes](RELEASE_NOTES.md)

![Ray Nova - volumetric oblique 3D](docs/screenshots/32_volumetric_oblique.png)

*In-engine capture from v0.9.1.*

## About this project

Ray Nova is a personal experiment in human-directed, generative-AI-assisted game development, inspired by the deck-skimming gameplay of *Uridium* (1986) and the aesthetics of classic 8-bit and 16-bit space shooters. It grew from an initial Google Gemini prototype through iterative development with OpenAI ChatGPT, human design decisions, playtesting and review. The goal is to explore software rendering, arcade simulation, procedural geometry, sound synthesis and practical AI-assisted software engineering.

It is an independent game, not a remake or official sequel. The original game is a design reference only; no affiliation or endorsement is implied. The project does not intentionally include original Uridium assets or game code. See [AI development and provenance](AI_DEVELOPMENT.md) and [third-party notices](THIRD_PARTY_NOTICES.md).

## Features

- Eight fictional carriers, three difficulties, solo, hot-seat and local two-player co-op.
- Bidirectional low-altitude flight, reverse flips, knife-edge maneuvers and deck obstacles.
- Classic top-down and oblique low-poly software rendering; live view switching.
- Four attack formations, combo scoring, near-miss bonuses, shield, rapid-fire and automatic EMP pickups.
- Landing, reactor synchronization and timed escape; repeatable arcade campaign loops.
- Procedurally synthesized music and stereo effects, optional local radio speech or chime fallback, independent mixer controls.
- Local top-ten leaderboard, attract demo, quick retry and experimental two-controller support.

## Screenshots

| Classic 2.5D combat | Oblique 3D co-op |
|---|---|
| ![Classic combat](docs/screenshots/02_classic_25d_combat.png) | ![Oblique co-op](docs/screenshots/03_oblique_3d_2p_coop.png) |

In-engine captures from v0.9.1 (1920x1080).

See the [full gallery](docs/screenshots/GALLERY.md)
and [capture index](docs/screenshots/README.md)
for additional scenes. New captures can be generated
with `python capture_screenshots.py`.

Captures use staged in-engine scenes and do not constitute
full playthrough or performance validation.

## Quick start — source edition

Python 3.11+ is the project target; Python 3.12 is recommended for native builds. Use a graphical desktop with working SDL video/audio. Install **pygame-ce**, not both pygame and pygame-ce in the same environment.

### Linux / macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

Linux Mint/Ubuntu are the primary development targets. macOS source compatibility is intended, not validated in this release. On Linux, `espeak-ng` is optional for spoken radio; without a supported local TTS program the game uses chimes and HUD text.

### Windows (PowerShell)

Install native 64-bit Python 3.12, then:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

No execution-policy change is needed for source play. Windows is a target, not a validated binary release.

### Raspberry Pi (experimental)

Use a graphical 64-bit Raspberry Pi OS on a Pi 4/5 and a compatible Python/pygame-ce wheel if available; follow the Linux source commands. Start at 640×400 or 800×600 in Classic view. No Pi hardware or performance measurements have been made. A compatible distro Pygame may work, but pygame-ce is the declared dependency. Do not install both into the same environment.

## Play

| Key | Action |
|---|---|
| Enter | Start / continue |
| Arrows or WASD | Fly (solo) |
| Space or Z | Fire (solo); reactor synchronization |
| Shift / X / C | Knife-edge roll (solo) |
| D / P / R on title | Difficulty / player mode / resolution |
| V / F11 | Perspective / fullscreen |
| P / Esc | Pause / return to title (context-sensitive) |
| M / F2 | Audio mode / mixer |
| F1 / F3 | Help / FPS diagnostics |
| H on title / F5 at game over | High scores / quick retry |

See the [pilot manual](MANUAL.md) for co-op and gamepad mappings. Collect purple EMP capsules by flying through them: the effect is immediate, not a stored weapon. When LAND NOW appears, slow onto the runway, release Fire, then press Fire near the center of the synchronization bar. Follow the indicated escape direction before the countdown expires.

## Tests and development

```bash
python tools/release_check.py
python tools/release_check.py --full
```

**Validation result (29 December 2026): all 70 automated tests passed, including SDL tests, on Linux Mint with Python 3.12.3, pygame-ce 2.5.9 and SDL 2.32.10. The full headless release gate passed successfully.** The standard gate runs source checks and regression tests; `--full` additionally requires pygame, executes headless smoke/capture checks and validates output. Real-window graphics, audio, physical pads, complete campaign balance and platform installs still require practical testing. GitHub workflows are manual only; no push, PR or tag starts a build.

| Guide | Purpose |
|---|---|
| [Manual](MANUAL.md) | Controls, campaign, gameplay |
| [Specification](SPEC.md), [Context](CONTEXT.md) | Architecture and game design |
| [Development](DEVELOPMENT.md), [Testing](TESTING.md) | Development and evidence |
| [Roadmap](ROADMAP.md), [Changelog](CHANGELOG.md), [Upgrade](UPGRADE.md) | Versions and next steps |
| [Distribution](DISTRIBUTION.md), [Public release](PUBLIC_RELEASE.md), [Release review](RELEASE_REVIEW.md) | Source publication and optional native builds |
| [Contributing](CONTRIBUTING.md), [Security](SECURITY.md) | Issues, patches and responsible reporting |

## Distribution status

Source-first experimental pre-release. Linux and Windows build recipes are included for local/opt-in use; no verified executable or installer is included. Wine is not required. Binaries must not be presented as supported or published before reviewing bundled dependency licenses and testing installation and runtime behavior. See [Distribution](DISTRIBUTION.md).

## License and disclaimer

Original project code and documentation are offered under the [MIT License](LICENSE), Copyright (c) 2026 Tomo Popović, to the extent the maintainer has rights to license them. Third-party components remain under their respective licenses. This experimental software is supplied **AS IS**, without warranty or guarantee of fitness, reliability, compatibility or support. See the full license and [notices](THIRD_PARTY_NOTICES.md).
