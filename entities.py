"""Pure data structures for Ray Nova simulation entities."""

from dataclasses import dataclass, field
from config import EXTRA_LIFE_INTERVAL


@dataclass
class PlayerInput:
    up: bool = False
    down: bool = False
    left: bool = False
    right: bool = False
    fire: bool = False
    roll: bool = False


@dataclass
class PlayerCraft:
    player_id: int = 1  # 1 (Cyan) or 2 (Gold)
    x: float = 320.0
    y: float = 375.0
    z: float = 26.0
    vx: float = 220.0
    vy: float = 0.0
    facing: int = 1
    flip_timer: float = 0.0
    flip_target: int = 1
    flip_start_vx: float = 0.0
    escaped: bool = False
    edge_roll: float = 0.0
    bank_angle: float = 0.0
    fire_cooldown: float = 0.0
    invuln_timer: float = 2.5
    shield: int = 3
    max_shield: int = 3
    shield_flash: float = 0.0
    alive: bool = True
    respawn_timer: float = 0.0
    combo_chain: int = 0
    combo_timer: float = 0.0
    rapid_timer: float = 0.0
    near_cooldown: float = 0.0

    @property
    def half_length(self) -> float:
        return 25.0

    @property
    def half_width(self) -> float:
        return 18.0 * (1.0 - 0.65 * self.edge_roll)


@dataclass
class PlayerAccount:
    """Persistent state per player in 1P and 2P Alternating modes."""
    player_id: int
    score: int = 0
    lives: int = 4
    next_extra_life: int = EXTRA_LIFE_INTERVAL
    level_idx: int = 0
    loop_count: int = 1


@dataclass
class WallBlock:
    x: float
    y: float
    w: float
    h: float
    z_height: float = 32.0


@dataclass
class SurfaceTarget:
    x: float
    y: float
    kind: str  # "radar", "fuel", "turret", "core"
    hp: int
    max_hp: int
    points: int
    alive: bool = True
    fire_timer: float = 1.8
    aim_angle: float = 0.0
    hit_flash: float = 0.0


@dataclass
class EnemyFighter:
    x: float
    y: float
    vx: float
    base_y: float
    phase: float
    amp: float
    freq: float
    wave_id: int
    fire_timer: float
    kind: str = "scout"  # "scout", "interceptor", "drone"
    hp: int = 1
    hit_flash: float = 0.0
    alive: bool = True
    pattern: str = "sweep"
    slot_y: float = 0.0


@dataclass
class HomingMine:
    x: float
    y: float
    vx: float = 0.0
    vy: float = 0.0
    fuse: float = 8.0
    pulse: float = 0.0
    alive: bool = True


@dataclass
class Projectile:
    x: float
    y: float
    vx: float
    vy: float
    from_player: bool
    owner_id: int = 1
    ttl: float = 1.6
    alive: bool = True
    near_candidates: set[int] = field(default_factory=set)
    near_done: set[int] = field(default_factory=set)


@dataclass
class Particle:
    x: float
    y: float
    vx: float
    vy: float
    life: float
    max_life: float
    color: tuple[int, int, int]
    size: float = 3.0


@dataclass
class FloatingText:
    x: float
    y: float
    text: str
    color: tuple[int, int, int]
    life: float = 0.95


@dataclass
class LevelSpec:
    level_id: str
    sector: int
    sector_name: str
    dreadnought_name: str
    briefing: list[str]
    theme: dict[str, tuple[int, int, int]]
    deck_length: float
    runway_x: float
    runway_y: float
    runway_w: float
    runway_h: float
    land_threshold_ratio: float
    walls: list[WallBlock] = field(default_factory=list)
    surface_targets: list[SurfaceTarget] = field(default_factory=list)
    mine_ports: list[tuple[float, float]] = field(default_factory=list)
