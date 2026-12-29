#!/usr/bin/env python3
"""Local source-release gate. --full requires real pygame under dummy SDL."""
import argparse
import ast
import importlib.util
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
DOCS = ('README.md', 'MANUAL.md', 'SPEC.md', 'CONTEXT.md', 'CHANGELOG.md', 'ROADMAP.md',
        'UPGRADE.md', 'TESTING.md', 'DEVELOPMENT.md', 'DISTRIBUTION.md', 'LICENSE',
        'AI_DEVELOPMENT.md', 'THIRD_PARTY_NOTICES.md', 'PUBLIC_RELEASE.md', 'RELEASE_REVIEW.md',
        'RELEASE_NOTES.md', 'CONTRIBUTING.md', 'CODE_OF_CONDUCT.md', 'SECURITY.md')

def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def run(*args, env=None):
    subprocess.run(args, cwd=ROOT, env=env, check=True)


def source_checks():
    version = (ROOT / 'VERSION').read_text().strip()
    tree = ast.parse((ROOT / 'config.py').read_text())
    code_version = next(ast.literal_eval(node.value) for node in tree.body
                        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'VERSION' for t in node.targets))
    require(version == code_version, 'VERSION/config.py mismatch')
    require(f'#define AppVersion "{version}"' in (ROOT / 'installer/ray-nova.iss').read_text(), 'Installer version mismatch')
    require(all((ROOT / p).is_file() for p in DOCS), 'Missing public documentation')
    require('MIT License' in (ROOT / 'LICENSE').read_text() and 'AS IS' in (ROOT / 'LICENSE').read_text(), 'Missing MIT license/disclaimer')
    require(len(list((ROOT / 'levels').glob('*.json'))) == 8, 'Expected exactly eight level JSONs')
    for file in sorted((ROOT / '.github/workflows').glob('*.yml')):
        text = file.read_text()
        event = re.search(r'^on:\s*\n((?:[ \t]+[^\n]*\n)*)', text, flags=re.M)
        require(event and event.group(1).strip() == 'workflow_dispatch:', f'Non-manual workflow: {file.name}')
        require('contents: read' in text, f'Missing read-only permissions: {file.name}')
    for f in list(ROOT.glob('*.py')) + list((ROOT / 'tests').glob('*.py')) + list((ROOT / 'tools').glob('*.py')):
        compile(f.read_bytes(), str(f), 'exec')
    if shutil.which('bash'):
        for f in ('build.sh', 'install_desktop.sh'):
            run('bash','-n',f)
    # Check the actual Git index, if present. No claim of exhaustive secret detection.
    if shutil.which('git') and (ROOT / '.git').exists():
        paths = subprocess.check_output(['git','ls-files','-z'], cwd=ROOT).decode().split('\0')
        forbidden = {'.venv','venv','build','dist','release','__pycache__','private','local','replays','.pytest_cache'}
        for p in filter(None, paths):
            q = Path(p)
            require(not (set(q.parts) & forbidden or q.name in ('save_data.json', '.env') or
                        q.name.startswith('.env.') and q.name != '.env.example' or
                        q.suffix.lower() in ('.exe','.zip','.wav','.key','.pem','.pfx','.p12','.pyc','.log','.tmp') or
                        p.startswith('assets/voices/') or p in ('assets/ray-nova.png','assets/ray-nova.svg')),
                    f'Unexpected tracked private/generated file: {p}')
        run('git','diff','--cached','--check')
    # Validate documentation links that point to repository files (not external URLs or anchors).
    for f in [ROOT/p for p in DOCS] + list((ROOT/'docs/screenshots').glob('*.md')):
        for target in re.findall(r'\]\(([^)\s]+)\)', f.read_text(encoding='utf-8')):
            if '://' in target or target.startswith('#') or target.startswith('mailto:'):
                continue
            require((f.parent / target.split('#',1)[0]).exists(), f'Broken link {f.relative_to(ROOT)}: {target}')
    return version


def capture_check(folder, version, required=False):
    expected = set(re.findall(r'\| (\d\d_[\w]+\.png) \|', (ROOT/'docs/screenshots/README.md').read_text()))
    require(len(expected)==38, 'Screenshot index must list 38 scenes')
    actual = {p.name for p in folder.glob('*.png')}
    marker = folder/'CAPTURE_VERSION.txt'
    if not actual and not marker.exists() and not required:
        print('NOTE: source-only edition; no in-engine screenshots bundled.', flush=True)
        return
    require(marker.is_file() and marker.read_text().strip()==version, 'Stale/missing screenshot version marker; regenerate in a clean folder')
    require(actual==expected, f'Screenshot set mismatch: missing {sorted(expected-actual)}, extra {sorted(actual-expected)}')
    for f in folder.glob('*.png'):
        with f.open('rb') as h:
            header=h.read(24)
        require(len(header)==24 and header[:8]==b'\x89PNG\r\n\x1a\n' and header[12:16]==b'IHDR' and all(struct.unpack('>II',header[16:24])), f'Invalid PNG header: {f.name}')
    require((folder/'GALLERY.md').is_file(), 'Missing generated gallery')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--full', action='store_true')
    parser.add_argument('--capture-out', type=Path, help='Keep fresh headless captures here; requires --full')
    args=parser.parse_args()
    if args.capture_out and not args.full: parser.error('--capture-out requires --full')
    try:
        version=source_checks()
        capture_check(ROOT/'docs/screenshots',version)
        env=dict(os.environ, SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy', PYTHONDONTWRITEBYTECODE='1')
        run(sys.executable,'-m','unittest','discover','-s','tests','-v',env=env)
        if args.full:
            require(importlib.util.find_spec('pygame') is not None, '--full requires pygame-ce (install requirements.txt)')
            with tempfile.TemporaryDirectory(prefix='ray-nova-check-') as tmp:
                marker=Path(tmp)/'smoke.txt'
                run(sys.executable,'main.py','--smoke-test',str(marker),env=env)
                require(marker.read_text().strip()==version,'Smoke marker mismatch')
                folder=args.capture_out.resolve() if args.capture_out else Path(tmp)/'captures'
                run(sys.executable,'capture_screenshots.py','--out',str(folder),env=env)
                capture_check(folder,version,required=True)
        print(f'PASS: v{version} {"full headless" if args.full else "source"} gate. Manual playtest and binary compliance not certified.',flush=True)
    except (RuntimeError, subprocess.CalledProcessError, OSError, ValueError) as exc:
        print(f'FAIL: {exc}',file=sys.stderr)
        return 1
    return 0

if __name__=='__main__':
    raise SystemExit(main())
