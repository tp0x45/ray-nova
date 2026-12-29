# Third-party notices

The MIT license covers original project materials only, to the extent licensable. Third-party software, fonts, libraries, names and any separately licensed material retain their own terms. This is a source-level inventory, not a complete binary compliance report.

| Component | Role / license reference |
|---|---|
| [Python](https://docs.python.org/3/license.html) | External interpreter; PSF and associated licenses. |
| [pygame-ce](https://github.com/pygame-community/pygame-ce) | Runtime dependency; upstream LGPL-2.1; its wheels include additional libraries and potentially fonts. See upstream `docs/licenses` and exact installed distribution notices. |
| [SDL](https://www.libsdl.org/) and related libraries | Transitive pygame-ce dependencies; SDL2 uses zlib license; mixer, image, font and other libraries have separate terms. Inventory actual wheel/bundle contents. |
| [PyInstaller](https://pyinstaller.org/en/stable/license.html) | Optional packaging tool; GPL with distribution exception, plus its dependency terms. |
| [Pillow](https://github.com/python-pillow/Pillow/blob/main/LICENSE) | Optional build dependency; upstream license and bundled component terms. |
| [Inno Setup](https://jrsoftware.org/isinfo.php) | Optional installer compiler; separate upstream terms, not included here. |
| [eSpeak NG](https://github.com/espeak-ng/espeak-ng), eSpeak, Pico TTS | Optional locally installed speech generators, invoked as subprocesses; not distributed in the source archive. eSpeak NG is GPL-3.0-or-later; other engines/voice data have separate terms. |

Source archive: no external wheels, native executables, third-party audio recordings, pre-baked voice files or downloaded font files are included. Visuals, maps, sound/music and icon generators are project materials; fonts are resolved via pygame at runtime (including its fallback). Optional local speech generation falls back to procedural chimes and HUD text. Generated icon/voice assets are ignored by Git. Verify any additional locally held assets before distribution.

Before publishing a frozen executable, identify all bundled files and exact versions, include applicable copyright/license texts and notices, and satisfy any source availability, relinking/replacement or other obligations (particularly LGPL components). A PyInstaller one-file archive and a copy of this notice alone are not sufficient evidence. Review speech output/voice-data terms if shipping baked WAVs. Retain the project LICENSE with all redistributions. Until that review and runtime acceptance, artifacts are for local evaluation only, not approved public binaries. No Wine requirement.

Game and tool names are used for identification and historical credit only; no endorsement or trademark license is asserted. Report suspected provenance or licensing issues via the channels in [SECURITY.md](SECURITY.md) or [CONTRIBUTING.md](CONTRIBUTING.md).
