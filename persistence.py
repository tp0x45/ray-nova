"""Local, atomic settings and best-score storage (outside the repository)."""
import json
import os
from pathlib import Path


def save_path():
    if os.environ.get('RAY_NOVA_SAVE_PATH'):
        return Path(os.environ['RAY_NOVA_SAVE_PATH']).expanduser()
    root = Path(os.environ.get('APPDATA') or os.environ.get('XDG_DATA_HOME') or Path.home() / '.local/share')
    return root / 'ray-nova' / 'save_data.json'


def load_data(path=None):
    try:
        data = json.loads(Path(path or save_path()).read_text(encoding='utf-8'))
        if not isinstance(data, dict):
            return {}
        return data
    except (OSError, ValueError):
        return {}


def save_data(data, path=None):
    path = Path(path or save_path())
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        temp = path.with_suffix('.tmp')
        temp.write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8')
        temp.replace(path)
        return True
    except OSError:
        return False


def best_score(data):
    value = data.get('high_score', 0)
    return max(0, value) if type(value) is int else 0
