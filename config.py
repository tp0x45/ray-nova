"""Configuration, difficulty presets, player modes, and display profiles for Ray Nova."""

from dataclasses import dataclass
from enum import Enum


class Difficulty(str, Enum):
    EASY = "EASY"
    MEDIUM = "MEDIUM"
    HARD = "HARD"


class PlayerMode(str, Enum):
    ONE_PLAYER = "1 PLAYER"
    TWO_ALTERNATING = "2P ALTERNATING (HOT-SEAT)"
    TWO_COOP = "2P CO-OP WINGMEN"


class ViewProjectionMode(str, Enum):
    CLASSIC_25D = "CLASSIC 2.5D TOP-DOWN"
    OBLIQUE_3D = "OBLIQUE 3D SLANT"


@dataclass(frozen=True)
class DifficultyParams:
    name: str
    enemy_speed_mult: float
    enemy_bullet_speed: float
    mine_speed_mult: float
    mine_fuse_sec: float
    enemy_fire_interval: float
    wave_interval_sec: float
    starting_lives: int
    max_shield: int
    score_mult: float


DIFFICULTY_PRESETS: dict[Difficulty, DifficultyParams] = {
    Difficulty.EASY: DifficultyParams(
        name="EASY (Cadet)",
        enemy_speed_mult=0.62,
        enemy_bullet_speed=205.0,
        mine_speed_mult=0.65,
        mine_fuse_sec=5.5,
        enemy_fire_interval=3.2,
        wave_interval_sec=5.8,
        starting_lives=5,
        max_shield=4,
        score_mult=0.8,
    ),
    Difficulty.MEDIUM: DifficultyParams(
        name="MEDIUM (Pilot)",
        enemy_speed_mult=0.85,
        enemy_bullet_speed=255.0,
        mine_speed_mult=0.85,
        mine_fuse_sec=7.5,
        enemy_fire_interval=2.2,
        wave_interval_sec=4.4,
        starting_lives=4,
        max_shield=3,
        score_mult=1.0,
    ),
    Difficulty.HARD: DifficultyParams(
        name="HARD (Ace)",
        enemy_speed_mult=1.18,
        enemy_bullet_speed=325.0,
        mine_speed_mult=1.15,
        mine_fuse_sec=10.5,
        enemy_fire_interval=1.35,
        wave_interval_sec=3.2,
        starting_lives=3,
        max_shield=2,
        score_mult=1.5,
    ),
}


@dataclass(frozen=True)
class DisplayMode:
    width: int
    height: int
    label: str


ALL_DISPLAY_MODES: list[DisplayMode] = [
    DisplayMode(640, 400, "640x400 (DOS Mode 13h / 16:10)"),
    DisplayMode(640, 480, "640x480 (VGA 4:3)"),
    DisplayMode(800, 600, "800x600 (SVGA 4:3)"),
    DisplayMode(1024, 768, "1024x768 (XGA 4:3)"),
    DisplayMode(1280, 720, "1280x720 (HD 16:9)"),
    DisplayMode(1280, 800, "1280x800 (WXGA 16:10)"),
    DisplayMode(1280, 960, "1280x960 (SXGA 4:3)"),
    DisplayMode(1440, 900, "1440x900 (WXGA+ 16:10)"),
    DisplayMode(1600, 900, "1600x900 (HD+ 16:9)"),
    DisplayMode(1920, 1080, "1920x1080 (Full HD 16:9)"),
]

LOGICAL_HEIGHT = 720
DECK_TOP_Y = 120.0
DECK_BOTTOM_Y = 630.0


class AudioMode(str, Enum):
    OFF = "OFF (MUTED)"
    SFX_ONLY = "SFX ONLY"
    SFX_AND_VOICE = "SFX + RADIO VOICE"

# Release and flight tuning (logical units / seconds)
VERSION = "0.9.1"
EXTRA_LIFE_INTERVAL = 20000
SIM_HZ = 60
FIXED_DT = 1.0 / SIM_HZ
MAX_FRAME_TIME = 0.25
MAX_SPEED_X = 650.0
CRUISE_SPEED_X = 180.0
ACCEL_X = 1600.0
STRAFE_SPEED_Y = 360.0
FLIP_DURATION = 0.22
FLIP_LIFT = 18.0
REACTOR_ARM_DELAY = 0.5
ESCAPE_SECONDS = 4.5
ESCAPE_MARGIN = 60.0
