# Public release — v0.9.1

## Scope and go/no-go

Public preview, source only, MIT, AS IS, personal GenAI experiment. Do not describe it as stable, fully tested or production-ready. Maintainer confirms ownership/permission to license initial and later contributions and approves the copyright line. Read [Release review](RELEASE_REVIEW.md) and [Third-party notices](THIRD_PARTY_NOTICES.md). No binary upload by default.

## 1. Fresh source staging on Linux

Keep the development folder and its .git, .venv, builds and saves separately. Extract the v0.9.1 archive into a NEW empty parent directory; never publish the old working tree wholesale. The archive contains `ray-nova/`. Do not copy local `.git`, `.env`, archives, generated voices, old PNGs, logs, notes or user saves. The legacy sector4 JSON filename is intentional. A suggested workflow (adjust paths first):

```bash
mkdir -p ~/ray-nova-public
cd ~/ray-nova-public
unzip /path/to/ray-nova-v0.9.1.zip
cd ray-nova
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python tools/release_check.py
python tools/release_check.py --full
python main.py
```

Use the manual acceptance checks in TESTING.md. Current gallery is optional for a source preview but strongly recommended. Generate in the fresh tree only:

```bash
python capture_screenshots.py
python tools/release_check.py
```

Review the 38 PNGs visually and the generated `docs/screenshots/GALLERY.md`. Do not copy old images or alter CAPTURE_VERSION.txt by hand. If headless capture fails, fix the issue or keep the clean placeholder; never publish stale captures as current.

## 2. Fresh Git import and private repository

Run from the fresh source tree only. Confirm `git status` and `gh auth status`. If the proposed remote exists, STOP and inspect it; these commands assume a new repository, no old history. Do not force-push or overwrite an existing repository. Replace owner if needed. Choose GitHub no-reply email if desired.

```bash
git init -b main
git config user.name "Tomo Popovic"
git config user.email "$(gh api user --jq '(.id | tostring) + "+" + .login + "@users.noreply.github.com"')"
git add .
git diff --cached --check
git status --short
git ls-files
python tools/release_check.py
git commit -m "Initial public preview v0.9.1 [skip ci]"
gh repo create tp0x45/ray-nova --private --source=. --remote=origin --push --description "Retro bidirectional arcade space combat in Python/pygame-ce; a generative AI development experiment."
```

Verify the actual remote and branch, file list, readme, license recognition, absence of credentials and unrelated private material. The index check is a safeguard, not an exhaustive secret scan. If there is doubt about a file or the rights to it, leave the repository private.

## 3. Draft, review and publish

```bash
R=tp0x45/ray-nova
gh repo edit "$R" --add-topic python,pygame-ce,retro-gaming,space-shooter,open-source-game,ai-assisted-development,procedural-generation
gh release create v0.9.1 -R "$R" --target main --draft --prerelease --title "Ray Nova v0.9.1 — Public Preview" --notes-file RELEASE_NOTES.md
gh release view v0.9.1 -R "$R"
gh repo view "$R" --json visibility,url,defaultBranchRef
```

No custom ZIP or binary assets are necessary: GitHub provides source downloads for the tag. Verify the draft and exact commit. Only after maintainer acceptance:

```bash
gh release edit v0.9.1 -R "$R" --draft=false --prerelease=true
gh repo edit "$R" --visibility public --accept-visibility-change-consequences
gh repo view "$R" --json visibility,url
gh release view v0.9.1 -R "$R" --json isDraft,isPrerelease,url,tagName,assets
```

Visibility exposes the entire committed history and repository contents. Review before the public change. Both workflows are manual; there is no automatic CI cost from the initial push/tag. Optionally leave Actions disabled entirely until needed. After publication, open the repository and release in a logged-out browser; verify source download, MIT label, links and gallery, and ensure release is a pre-release. Enable private vulnerability reporting if desired. Do not upload local saves or binaries.

See [Distribution](DISTRIBUTION.md) for later explicit native builds. No Wine or Windows installer is needed for this first release.
