"""Camera projection abstraction supporting Classic Top-Down 2.5D and Oblique 3D Slant views."""

from abc import ABC, abstractmethod
import math
from config import LOGICAL_HEIGHT, ViewProjectionMode


class CameraProjection(ABC):
    mode: ViewProjectionMode

    def __init__(self, screen_w: int, screen_h: int) -> None:
        self.screen_w = screen_w
        self.screen_h = screen_h
        self.scale = screen_h / float(LOGICAL_HEIGHT)
        self.logical_view_w = screen_w / self.scale

    @abstractmethod
    def world_to_screen(self, wx: float, wy: float, wz: float, camera_x: float) -> tuple[float, float]:
        """Convert world (x, y, z) coordinates into screen pixel (sx, sy)."""

    def scale_len(self, length: float) -> float:
        return length * self.scale


class TopDown25DProjection(CameraProjection):
    """High-resolution top-down 2.5D projection with altitude lift & directional shadow support."""

    mode = ViewProjectionMode.CLASSIC_25D

    def world_to_screen(self, wx: float, wy: float, wz: float, camera_x: float) -> tuple[float, float]:
        sx = (wx - camera_x) * self.scale
        sy = (wy - wz * 0.45) * self.scale
        return sx, sy


class ObliqueSlantProjection(CameraProjection):
    """Oblique 3D cabinet/axonometric projection slanting the horizontal deck into depth."""

    mode = ViewProjectionMode.OBLIQUE_3D
    SLANT_ANGLE_RAD = math.radians(20.0)
    SLANT_TAN = math.tan(SLANT_ANGLE_RAD)
    Y_PIVOT = 375.0

    def world_to_screen(self, wx: float, wy: float, wz: float, camera_x: float) -> tuple[float, float]:
        # Horizontal shear shifts further-back deck lanes right and nearer lanes left
        y_offset = wy - self.Y_PIVOT
        sx = (wx - camera_x - y_offset * self.SLANT_TAN + wz * 0.28) * self.scale
        # Slight vertical foreshortening + stronger Z altitude separation
        sy = (self.Y_PIVOT + y_offset * 0.90 - wz * 0.72) * self.scale
        return sx, sy


def create_projection(mode: ViewProjectionMode, screen_w: int, screen_h: int) -> CameraProjection:
    if mode == ViewProjectionMode.OBLIQUE_3D:
        return ObliqueSlantProjection(screen_w, screen_h)
    return TopDown25DProjection(screen_w, screen_h)
