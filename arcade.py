"""Small, deterministic arcade rules; no pygame dependency."""
from dataclasses import dataclass
import math

COMBO_WINDOW = 2.5
MAX_COMBO = 5
DROP_EVERY = 4
PICKUP_TTL = 12.0
RAPID_SECONDS = 8.0
RAPID_INTERVAL = .075
EMP_RADIUS = 250.0
EMP_JAM_SECONDS = 2.0
EMP_EFFECT_SECONDS = .48
NEAR_MARGIN = 18.0
NEAR_EXIT = 30.0
NEAR_COOLDOWN = .8
NEAR_POINTS = 100
PICKUP_RADIUS = 37.0
KINDS = ('shield', 'rapid', 'emp')
COLORS = {'shield': (100, 235, 150), 'rapid': (255, 210, 90), 'emp': (190, 155, 255)}
LABELS = {'shield': 'SHIELD', 'rapid': 'RAPID', 'emp': 'EMP'}

@dataclass
class PowerUp:
    x: float
    y: float
    kind: str
    ttl: float = PICKUP_TTL


def multiplier(chain: int) -> int:
    return min(MAX_COMBO, 1 + max(0, chain - 1) // 2)


def hull_gap(p, x, y):
    """Distance outside the existing rectangular projectile hitbox."""
    return math.hypot(max(0., abs(x-p.x)-p.half_length), max(0., abs(y-p.y)-p.half_width))


@dataclass
class EmpPulse:
    x: float
    y: float
    cleared: tuple[tuple[float, float], ...]
    jammed: int
    age: float = 0.0
