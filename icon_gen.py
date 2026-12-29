"""Generates vector SVG and crisp RGBA PNG desktop icons for Ray Nova."""

from pathlib import Path
import pygame

SVG_ICON = """<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128" width="128" height="128">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0b1326"/>
      <stop offset="100%" stop-color="#16284c"/>
    </linearGradient>
    <linearGradient id="hull" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#8fb6d9"/>
      <stop offset="60%" stop-color="#e4f2ff"/>
      <stop offset="100%" stop-color="#64d2ff"/>
    </linearGradient>
  </defs>
  <rect x="6" y="6" width="116" height="116" rx="24" fill="url(#bg)" stroke="#40d2ff" stroke-width="4"/>
  <circle cx="92" cy="96" r="34" fill="#18427a" opacity="0.7"/>
  <!-- Engine trails -->
  <polygon points="28,53 10,50 28,58" fill="#40d2ff"/>
  <polygon points="28,75 10,78 28,70" fill="#40d2ff"/>
  <!-- Wing cannons -->
  <line x1="44" y1="34" x2="88" y2="34" stroke="#9ec5e6" stroke-width="4" stroke-linecap="round"/>
  <line x1="44" y1="94" x2="88" y2="94" stroke="#9ec5e6" stroke-width="4" stroke-linecap="round"/>
  <circle cx="90" cy="34" r="3.5" fill="#70f5ff"/>
  <circle cx="90" cy="94" r="3.5" fill="#70f5ff"/>
  <!-- Manta hull -->
  <polygon points="110,64 68,26 42,24 26,48 36,64 26,80 42,104 68,102" fill="url(#hull)" stroke="#40d2ff" stroke-width="3"/>
  <polygon points="94,64 56,44 38,54 38,74 56,84" fill="#a8c7e4"/>
  <!-- Cockpit -->
  <ellipse cx="68" cy="64" rx="16" ry="8" fill="#1582d8"/>
  <ellipse cx="70" cy="63" rx="10" ry="4" fill="#b8f4ff"/>
</svg>
"""


def create_icon_surface(size: int = 128) -> pygame.Surface:
    """Render a crisp anti-aliased RGBA icon surface using Pygame primitives."""
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    s = size / 128.0

    # Rounded dark-space badge
    pygame.draw.rect(surf, (12, 20, 40), (4 * s, 4 * s, 120 * s, 120 * s), border_radius=int(24 * s))
    pygame.draw.rect(surf, (64, 210, 255), (4 * s, 4 * s, 120 * s, 120 * s), width=max(2, int(4 * s)), border_radius=int(24 * s))

    # Thruster flames
    pygame.draw.polygon(surf, (64, 210, 255), [(28 * s, 52 * s), (10 * s, 49 * s), (28 * s, 58 * s)])
    pygame.draw.polygon(surf, (64, 210, 255), [(28 * s, 76 * s), (10 * s, 79 * s), (28 * s, 70 * s)])

    # Cannons
    pygame.draw.line(surf, (160, 200, 230), (44 * s, 34 * s), (88 * s, 34 * s), max(2, int(4 * s)))
    pygame.draw.line(surf, (160, 200, 230), (44 * s, 94 * s), (88 * s, 94 * s), max(2, int(4 * s)))

    # Manta fuselage
    hull = [
        (110 * s, 64 * s),
        (68 * s, 26 * s),
        (42 * s, 24 * s),
        (26 * s, 48 * s),
        (36 * s, 64 * s),
        (26 * s, 80 * s),
        (42 * s, 104 * s),
        (68 * s, 102 * s),
    ]
    pygame.draw.polygon(surf, (226, 240, 255), hull)
    pygame.draw.polygon(surf, (64, 210, 255), hull, max(2, int(3 * s)))

    inner = [(92 * s, 64 * s), (56 * s, 44 * s), (38 * s, 54 * s), (38 * s, 74 * s), (56 * s, 84 * s)]
    pygame.draw.polygon(surf, (165, 195, 224), inner)

    # Cockpit
    pygame.draw.ellipse(surf, (22, 130, 216), (52 * s, 56 * s, 32 * s, 16 * s))
    pygame.draw.ellipse(surf, (190, 245, 255), (58 * s, 59 * s, 20 * s, 8 * s))
    return surf


def ensure_icon_files(assets_dir: Path) -> tuple[Path, Path]:
    assets_dir.mkdir(parents=True, exist_ok=True)
    svg_path = assets_dir / "ray-nova.svg"
    png_path = assets_dir / "ray-nova.png"
    svg_path.write_text(SVG_ICON, encoding="utf-8")
    icon_surf = create_icon_surface(128)
    pygame.image.save(icon_surf, str(png_path))
    return svg_path, png_path


if __name__ == "__main__":
    pygame.init()
    ensure_icon_files(Path(__file__).resolve().parent / "assets")
    print("Generated assets/ray-nova.svg and assets/ray-nova.png")
