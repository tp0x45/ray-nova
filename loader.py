"""Level JSON loader for Ray Nova."""

import json
from pathlib import Path
from entities import LevelSpec, SurfaceTarget, WallBlock


def load_level(path: Path) -> LevelSpec:
    raw = json.loads(path.read_text(encoding="utf-8"))
    theme = {k: tuple(v) for k, v in raw["theme"].items()}
    runway = raw["runway"]

    walls = [
        WallBlock(
            x=float(w["x"]),
            y=float(w["y"]),
            w=float(w["w"]),
            h=float(w["h"]),
            z_height=float(w.get("z_height", 32.0)),
        )
        for w in raw.get("walls", [])
    ]

    targets = [
        SurfaceTarget(
            x=float(t["x"]),
            y=float(t["y"]),
            kind=str(t["kind"]),
            hp=int(t["hp"]),
            max_hp=int(t["hp"]),
            points=int(t["points"]),
        )
        for t in raw.get("surface_targets", [])
    ]

    ports = [(float(p["x"]), float(p["y"])) for p in raw.get("mine_ports", [])]

    return LevelSpec(
        level_id=raw["id"],
        sector=int(raw["sector"]),
        sector_name=raw["sector_name"],
        dreadnought_name=raw["dreadnought_name"],
        briefing=list(raw.get("briefing", [])),
        theme=theme,
        deck_length=float(raw["deck_length"]),
        runway_x=float(runway["x"]),
        runway_y=float(runway["y"]),
        runway_w=float(runway["width"]),
        runway_h=float(runway["height"]),
        land_threshold_ratio=float(raw.get("land_threshold_ratio", 0.35)),
        walls=walls,
        surface_targets=targets,
        mine_ports=ports,
    )
