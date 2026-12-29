# Release review — v0.9.1 public source preview

Baseline: v0.9.0 archive, 67 files. Reviewed source, documentation, manifests, build recipes and archive contents. Public references: [PolyRally 4x4](https://github.com/tp0x45/polyrally-4x4) (source-first experimental disclosure, release gate and documentation) and [Sol Vector](https://github.com/tp0x45/sol_vector) (retro inspiration and AI-development disclosure).

| Area | Finding / decision |
|---|---|
| Licensing | v0.9.0 lacked LICENSE and third-party notices; add standard MIT with maintainer name/year as in reference repositories. Rights confirmation remains the maintainer's responsibility. |
| Provenance | Acknowledge Gemini prototype, ChatGPT iterations and human direction; do not imply third-party endorsement, exclusive rights in AI output or exhaustive source audit. |
| Branding | Sector IV public labels changed to IRIDIUM PRIME; existing JSON file and ID retained. Original game credited in docs, not title-screen branding. No legal trademark clearance claimed. |
| Content hygiene | No credentials, private paths, save file, external binary or baked audio in inspected archive; old screenshots removed from the clean distribution. No claim about uninspected local folders or history. |
| Dependencies | pygame-ce runtime; optional build/TTS tools. MIT is not a substitute for third-party binary license compliance. |
| CI | Manual-only read-permission workflows; no automatic push/tag/PR builds or automatic release publication. |
| Packaging | Source-only preview; keep experimental native recipes, include project license and notice in optional archives/installers. No native build or installer validation here. |
| Game | No simulation, collision, scoring, input or audio logic changes; one level's display text and title tagline change only. Full gameplay/hardware acceptance remains open. |
| Screenshots | Previous four PNGs were v0.5.4, not v0.9.0. Omit them and generate current staged captures locally; clean gallery placeholder instead of broken links. |
| Documentation | All historical core documents retained and updated; add public policies, provenance, release notes, distribution guide and local gate. |

**Source release decision:** conditional GO as an explicitly experimental pre-release after local gate/playtest and rights review, using fresh Git history. **Stable/binary release decision:** NO-GO until SDL/manual acceptance and packaged-dependency compliance are established. Source publication does not require Wine or an executable.

## Verification evidence — 2026-12-29

- Source gate on fresh Git staging index: PASS; 70 unit tests discovered, 63 passed, 7 SDL-dependent tests skipped (pygame-ce unavailable). Python and Bash syntax, required docs and link checks, version alignment, eight maps, manual-only workflow declarations and staged whitespace checks passed.
- Source comparison: byte-identical `main.py`, `simulation.py`, `sound.py`, `music.py`, `arcade.py`, `arcade_frontend.py`, `formations.py`, `gamepad.py`, `volumetric.py`, `requirements.txt`, `persistence.py`, `sprites.py`, `projection.py` and `voice.py`. Only Sector IV's `sector_name`, `dreadnought_name` and `briefing` changed among level data; the other seven maps are unchanged.
- Basic text scan for common credential patterns, private absolute home paths and email addresses found no matches in the clean archive files. This is heuristic, not an exhaustive provenance or security audit. Local development history and untracked user files were not inspected.
- Actual SDL capture, real-window tests and native builds were not run. No confirmed Windows EXE or setup binary is included. No repository has been created or published by this preparation.
