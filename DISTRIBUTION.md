# Distribution — Ray Nova v0.9.1

## Source-first public preview

The official initial release is source only, MIT, AS IS. No executable, installer or AppImage is supplied or validated. See [Public release](PUBLIC_RELEASE.md) and [Third-party notices](THIRD_PARTY_NOTICES.md). Wine is not required. The following native build recipes are retained for experiments and local testing; binary publication requires a separate dependency-license review and platform acceptance.

## Linux development and local standalone

Use the source setup in [README](README.md). To build locally, run `bash build.sh` from the project directory (prefers `.venv/bin/python`; `PYTHON` overrides). It installs build requirements in that environment, generates icons/radio assets and runs a frozen-executable smoke test. Optional `espeak-ng` or other supported local TTS produces speech; otherwise generated chimes and HUD text are used. `bash install_desktop.sh` installs the built binary and desktop entry per user, without sudo. It preserves saves. Linux binaries depend on architecture and libc; portability to older distributions is not established.

## Windows x64 (native, no Wine)

On Windows install Python 3.12 x64. For an experimental installer also install Inno Setup 6. In PowerShell:

```powershell
py -3.12 -m venv .venv
.\build_windows.ps1
.\build_windows.ps1 -Installer
```

If script execution is blocked, inspect the script and use `powershell -ExecutionPolicy Bypass -File .\build_windows.ps1 -Installer` only for that invocation. Output is `dist\RayNova.exe`, a portable ZIP under `release/`, and optionally an installer. `-UseBakedVoices` uses preexisting locally generated WAVs. Otherwise local speech tools or chimes are used. The native workflow below may transfer Linux-generated voices for testing. The installer uses a stable AppId, per-user location, Start Menu and optional desktop shortcut. It does not intentionally delete player data on uninstall. Unsigned binaries can trigger security warnings; do not advise users to bypass warnings for unverified binaries.

## Opt-in GitHub workflows

Both workflows use only `workflow_dispatch` and `contents: read`: no push, pull request or tag trigger. No workflow writes a GitHub release. After the source has been pushed to the default branch, and only if native artifacts are wanted, choose **Experimental native builds (manual)** in Actions or run `gh workflow run release.yml --ref main`. A manual test-only workflow is also provided. The native recipe builds Linux x64 then Windows x64, runs regressions, generates actual captures and transfers optional radio assets. It produces an `experimental-release-bundle` artifact with source archive, Linux tarball, Windows portable ZIP, setup EXE and SHA-256 file. Names include the version. These are evaluation artifacts, not public binary releases; the workflow has not been executed for v0.9.1. Review runner/tool versions at execution time.

Do not attach the artifacts to the initial release. Before any later binary release, review exact packaged library versions, full license texts, redistribution/relinking/source obligations and generated voice provenance; test native build, actual Windows install/upgrade/uninstall, Linux target compatibility, launch, both views, audio, input and persistence. The included project LICENSE and notice inventory are only a starting point. See THIRD_PARTY_NOTICES.md. Verify checksums using `sha256sum -c SHA256SUMS.txt` or PowerShell `Get-FileHash -Algorithm SHA256`. Signing, AppImage and native macOS builds are deferred.

## Data and acceptance

Save JSON is at `$XDG_DATA_HOME/ray-nova/save_data.json` (default `~/.local/share/ray-nova/save_data.json`) or `%APPDATA%\ray-nova\save_data.json`; `RAY_NOVA_SAVE_PATH` overrides. Back up before downgrade; installers are not intended to erase saves. There is no online account or score service.

The frozen smoke test loads all eight maps, renders both views and checks a bundled radio asset. It is not an interactive test. See [Testing](TESTING.md) for real-window and hardware acceptance.

References: [PyInstaller usage](https://pyinstaller.org/en/stable/usage.html), [manual GitHub workflows](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow), [Inno Setup](https://jrsoftware.org/isinfo.php).
