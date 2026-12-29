"""Detailed multi-layered 2.5D procedural graphics for Ray Nova (Top-Down & Oblique 3D)."""

import math
import pygame
from config import FLIP_DURATION, MAX_SPEED_X
from entities import EnemyFighter, PlayerCraft, SurfaceTarget, WallBlock


def draw_xf14_ray(
    surf: pygame.Surface,
    cx: float,
    cy: float,
    gx: float,
    gy: float,
    p: PlayerCraft,
    scale: float,
    time_elapsed: float,
    oblique: bool = False,
) -> None:
    """Render detailed XF-14 Ray interceptor (Player 1 Cyan or Player 2 Gold)."""
    d = float(p.facing)
    roll_factor = max(0.22, 1.0 - 0.78 * p.edge_roll)
    if p.flip_timer > 0.0:
        roll_factor *= 1.0 - 0.75 * math.sin(math.pi * (1.0 - p.flip_timer / FLIP_DURATION))
    bank_shift = math.sin(p.bank_angle) * 5.0 * scale

    span = 24.0 * roll_factor * scale * (0.90 if oblique else 1.0)
    nose = 33.0 * d * scale
    tail = -25.0 * d * scale

    is_p2 = p.player_id == 2
    accent = (255, 210, 70) if is_p2 else (64, 210, 255)
    hull_main = (248, 232, 198) if is_p2 else (222, 238, 252)
    hull_inner = (214, 182, 118) if is_p2 else (165, 188, 212)
    hull_under = (128, 102, 64) if is_p2 else (78, 102, 128)

    # 1. Deck drop-shadow
    shadow_rect = pygame.Rect(
        int(gx - 25 * scale),
        int(gy - max(4.0, span * 0.72)),
        int(50 * scale),
        max(8, int(span * 1.44)),
    )
    pygame.draw.ellipse(surf, (10, 14, 22), shadow_rect)

    # 2. Twin engine afterburner glow
    thrust = min(1.0, abs(p.vx) / MAX_SPEED_X)
    pulse = 0.75 + 0.65 * thrust + 0.12 * math.sin(time_elapsed * 42.0)
    for sign in (() if p.z < 4.0 else (-1.0, 1.0)):
        ny = cy + sign * 6.5 * roll_factor * scale
        nx = cx + tail * 0.92
        flame_len = 15.0 * pulse * d * scale
        pygame.draw.polygon(
            surf,
            accent,
            [(nx, ny - 3.5 * scale), (nx - flame_len, ny), (nx, ny + 3.5 * scale)],
        )
        pygame.draw.polygon(
            surf,
            (245, 252, 255),
            [(nx, ny - 1.8 * scale), (nx - flame_len * 0.55, ny), (nx, ny + 1.8 * scale)],
        )

    # 3. Wingtip plasma cannon pods & navigation strobes
    if roll_factor > 0.35:
        for sign in (-1.0, 1.0):
            wy = cy + sign * (span * 0.72) + bank_shift * 0.4
            pygame.draw.line(
                surf,
                (150, 175, 200),
                (cx - 6.0 * d * scale, wy),
                (cx + 22.0 * d * scale, wy),
                max(2, int(3 * scale)),
            )
            pygame.draw.circle(surf, accent, (int(cx + 22.0 * d * scale), int(wy)), max(2, int(2.5 * scale)))
            nav_col = (255, 70, 70) if sign < 0 else (70, 255, 130)
            pygame.draw.circle(surf, nav_col, (int(cx - 10.0 * d * scale), int(cy + sign * span)), max(2, int(2.0 * scale)))

    # 4. Lower shaded under-hull layer (2.5D thickness)
    z_thick = (4.0 if oblique else 2.5) * scale
    under_pts = [
        (cx + nose, cy + z_thick),
        (cx + 2.0 * d * scale, cy - span * 0.96 + z_thick),
        (cx - 10.0 * d * scale, cy - span + z_thick),
        (cx + tail, cy - span * 0.52 + z_thick),
        (cx + tail * 0.72, cy + z_thick),
        (cx + tail, cy + span * 0.52 + z_thick),
        (cx - 10.0 * d * scale, cy + span + z_thick),
        (cx + 2.0 * d * scale, cy + span * 0.96 + z_thick),
    ]
    pygame.draw.polygon(surf, hull_under, under_pts)

    # 5. Main Manta swept-wing upper hull
    hull_pts = [
        (cx + nose, cy),
        (cx + 4.0 * d * scale, cy - span * 0.92 + bank_shift * 0.3),
        (cx - 10.0 * d * scale, cy - span + bank_shift * 0.4),
        (cx + tail, cy - span * 0.48),
        (cx + tail * 0.72, cy),
        (cx + tail, cy + span * 0.48),
        (cx - 10.0 * d * scale, cy + span + bank_shift * 0.4),
        (cx + 4.0 * d * scale, cy + span * 0.92 + bank_shift * 0.3),
    ]
    pygame.draw.polygon(surf, hull_main, hull_pts)
    pygame.draw.polygon(surf, accent, hull_pts, max(1, int(2 * scale)))

    # 6. Inner armor plate & panel seams
    inner_pts = [
        (cx + nose * 0.72, cy),
        (cx - 4.0 * d * scale, cy - span * 0.48),
        (cx + tail * 0.75, cy - span * 0.25),
        (cx + tail * 0.75, cy + span * 0.25),
        (cx - 4.0 * d * scale, cy + span * 0.48),
    ]
    pygame.draw.polygon(surf, hull_inner, inner_pts)
    pygame.draw.line(surf, (110, 140, 170), (cx - 12 * d * scale, cy), (cx + 18 * d * scale, cy), 1)

    # Recessed wing panels and short metallic leading-edge highlights.
    if roll_factor > .42:
        for sign in (-1,1):
            panel=[(cx-6*d*scale,cy+sign*span*.58),(cx-10*d*scale,cy+sign*span*.83),
                   (cx-19*d*scale,cy+sign*span*.48),(cx-15*d*scale,cy+sign*span*.38)]
            pygame.draw.polygon(surf,hull_under,panel)
            pygame.draw.line(surf,hull_main,panel[0],panel[1],max(1,int(scale)))
            pygame.draw.line(surf,accent,(cx-19*d*scale,cy+sign*5*scale),(cx-24*d*scale,cy+sign*5*scale),max(1,int(2*scale)))

    # 7. Dorsal spine when knife-edge rolled
    if p.edge_roll > 0.30:
        fin_h = 12.0 * p.edge_roll * scale
        pygame.draw.polygon(
            surf,
            accent,
            [(cx + 8 * d * scale, cy), (cx - 14 * d * scale, cy - fin_h), (cx - 20 * d * scale, cy)],
        )

    # 8. Glass cockpit canopy
    canopy_w = 18.0 * scale
    canopy_h = max(5.0, 9.5 * roll_factor * scale)
    canopy_rect = pygame.Rect(
        int(cx + 3.0 * d * scale - canopy_w * 0.5),
        int(cy - canopy_h * 0.5),
        int(canopy_w),
        int(canopy_h),
    )
    pygame.draw.ellipse(surf, (22, 130, 215), canopy_rect)
    pygame.draw.ellipse(surf, (185, 245, 255), canopy_rect.inflate(-int(5 * scale), -int(3 * scale)))

    # 9. Shield shimmer ring when hit
    if p.shield_flash > 0.0:
        pygame.draw.ellipse(
            surf,
            accent,
            (int(cx - 34 * scale), int(cy - max(12.0, span + 8.0 * scale)), int(68 * scale), int(max(24.0, (span + 8.0 * scale) * 2))),
            2,
        )


def draw_enemy_ship(
    surf: pygame.Surface,
    cx: float,
    cy: float,
    gx: float,
    gy: float,
    e: EnemyFighter,
    scale: float,
    time_elapsed: float,
) -> None:
    """Render 3 distinct enemy classes: Scout, Interceptor, and Armored Drone."""
    d = -1.0 if e.vx < 0 else 1.0
    s = scale
    flash = e.hit_flash > 0.0

    def p(x,y): return (cx+x*d*s,cy+y*s)
    def poly(c, pts, width=0): pygame.draw.polygon(surf,c,[p(x,y) for x,y in pts],width)
    def line(c,a,b,w=1): pygame.draw.line(surf,c,p(*a),p(*b),max(1,int(w*s)))
    pygame.draw.ellipse(surf, (14,18,26), (gx-17*s,gy-7*s,34*s,14*s))
    if e.kind == "scout":
        hull=[(20,0),(-6,-14),(-16,-9),(-9,0),(-16,9),(-6,14)]
        body, trim, dark=(207,70,57),(255,186,124),(102,43,43)
        engines=[(-13,-6),(-13,6)]
    elif e.kind == "interceptor":
        hull=[(20,-5),(5,-3),(20,5),(-8,16),(-18,8),(-12,0),(-18,-8),(-8,-16)]
        body,trim,dark=(196,101,45),(255,200,118),(102,60,38)
        engines=[(-16,-8),(-16,8)]
    else:
        hull=[(17,-9),(10,-16),(-11,-16),(-19,-9),(-19,9),(-11,16),(10,16),(17,9),(22,0)]
        body,trim,dark=(135,79,190),(216,175,239),(65,39,103)
        engines=[(-19,-8),(-19,8)]
    for ex,ey in engines:
        length=6+2*math.sin(time_elapsed*28+ey)
        poly((228,116,55),[(ex,ey-2),(ex-length,ey),(ex,ey+2)])
    poly(dark,[(x,y+2) for x,y in hull]); poly((255,255,255) if flash else body,hull)
    poly(trim,hull,max(1,int(s)))
    if not flash:
        for sign in (-1,1):
            poly(dark,[(-4,sign*5),(-10,sign*12),(-14,sign*8),(-7,sign*3)])
            line(trim,(-5,sign*5),(-10,sign*11))
        poly((29,35,51),[(11,0),(2,-4),(-5,-3),(-5,3),(2,4)])
        line((172,232,246),(2,-2),(8,0))
        if e.kind == "drone":
            for yy in (-10,10):
                poly(dark,[(4,yy-3),(-13,yy-3),(-13,yy+3),(4,yy+3)])
                line(trim,(-11,yy),(1,yy),2)


def draw_projected_wall(
    surf: pygame.Surface,
    base_quad: list[tuple[float, float]],
    top_quad: list[tuple[float, float]],
    theme: dict[str, tuple[int, int, int]],
    scale: float,
) -> None:
    """Render 2.5D/3D beveled armored bulkhead from projected base and top quads."""
    # Drop shadow offset
    shadow_quad = [(x + 9 * scale, y + 11 * scale) for (x, y) in base_quad]
    pygame.draw.polygon(surf, (12, 16, 24), shadow_quad)

    # Extruded front face (bottom edge of base -> bottom edge of top)
    front_face = [base_quad[3], base_quad[2], top_quad[2], top_quad[3]]
    pygame.draw.polygon(surf, theme["wall_side"], front_face)

    # Extruded right side face (right edge of base -> right edge of top)
    right_face = [base_quad[1], base_quad[2], top_quad[2], top_quad[1]]
    darker_side = tuple(max(0, c - 18) for c in theme["wall_side"])
    pygame.draw.polygon(surf, darker_side, right_face)

    # Top armor plate
    pygame.draw.polygon(surf, theme["wall_top"], top_quad)

    # Inner recessed panel & cross bracing
    cx = sum(p[0] for p in top_quad) * 0.25
    cy = sum(p[1] for p in top_quad) * 0.25
    inner_quad = [(cx + (x - cx) * 0.76, cy + (y - cy) * 0.76) for (x, y) in top_quad]
    pygame.draw.polygon(surf, theme["deck_secondary"], inner_quad)
    pygame.draw.polygon(surf, theme["deck_trim"], inner_quad, 1)
    pygame.draw.line(surf, theme["deck_trim"], inner_quad[0], inner_quad[2], 1)
    pygame.draw.line(surf, theme["deck_trim"], inner_quad[1], inner_quad[3], 1)

    def at(u,v):
        a,b,c,d=top_quad
        return ((1-v)*(a[0]+u*(b[0]-a[0]))+v*(d[0]+u*(c[0]-d[0])),
                (1-v)*(a[1]+u*(b[1]-a[1]))+v*(d[1]+u*(c[1]-d[1])))
    for v in (.2,.38,.62,.8):
        pygame.draw.line(surf,theme["deck_trim"],at(.14,v),at(.86,v),max(1,int(scale)))
        for u in (.07,.93):
            x,y=at(u,v); pygame.draw.rect(surf,theme["wall_side"],(int(x),int(y),max(1,int(3*scale)),max(1,int(3*scale))))

    # Hazard stripe along front-bottom lip
    pygame.draw.line(surf, (235, 185, 50), top_quad[3], top_quad[2], max(2, int(3 * scale)))
    pygame.draw.polygon(surf, theme["accent"], top_quad, max(1, int(2 * scale)))


def draw_surface_installation(
    surf: pygame.Surface,
    t: SurfaceTarget,
    cx: int,
    cy: int,
    scale: float,
    time_elapsed: float,
) -> None:
    """Render distinct 2.5D surface installations + HP bar when damaged."""
    s=scale; flash=t.hit_flash>0
    def p(x,y): return (round(cx+x*s),round(cy+y*s))
    def poly(c,pts,w=0): pygame.draw.polygon(surf,c,[p(x,y) for x,y in pts],w)
    def line(c,a,b,w=1): pygame.draw.line(surf,c,p(*a),p(*b),max(1,int(w*s)))
    def rect(c,x,y,w,h): poly(c,[(x,y),(x+w,y),(x+w,y+h),(x,y+h)])
    rim=[(-16,-21),(16,-21),(22,-15),(22,15),(16,21),(-16,21),(-22,15),(-22,-15)]
    poly((15,19,27),[(x+4,y+6) for x,y in rim]); poly((61,70,85),rim); poly((122,137,151),rim,1)
    rect((32,39,50),-15,-15,30,30)
    for x in (-17,14):
        for y in (-15,12): rect((155,163,170),x,y,3,3)
    white=(255,255,255)
    if t.kind=="radar":
        angle=time_elapsed*2.4+t.x*.01
        def r(x,y): return (x*math.cos(angle)-y*math.sin(angle),x*math.sin(angle)+y*math.cos(angle))
        poly((110,131,148),[(-9,-9),(9,-9),(9,9),(-9,9)])
        poly(white if flash else (94,184,205),[r(x,y) for x,y in [(-17,-6),(-10,-9),(10,-9),(17,-6),(13,5),(0,9),(-13,5)]])
        line((218,238,239),r(-16,-5),r(16,-5),2)
        line((34,77,94),r(-11,2),r(11,2),2)
        line((210,224,226),r(0,-2),r(0,12),2)
    elif t.kind=="fuel":
        for y in (-11,3):
            rect((76,57,39),-16,y,32,12); rect(white if flash else (209,141,62),-13,y,26,11)
            line((249,198,116),(-12,y+2),(12,y+2),2)
            for x in (-8,7): rect((88,92,99),x,y,4,12)
        line((169,179,189),(17,-5),(17,10),3); line((169,179,189),(17,10),(12,10),2)
    elif t.kind=="turret":
        a=t.aim_angle
        def r(x,y): return (x*math.cos(a)-y*math.sin(a),x*math.sin(a)+y*math.cos(a))
        poly(white if flash else (166,69,76),[r(x,y) for x,y in [(-13,-11),(8,-11),(13,-6),(13,6),(8,11),(-13,11)]])
        for y in (-5,5):
            line((45,49,60),r(1,y),r(24,y),6); line((189,202,212),r(5,y),r(23,y),3)
            line((242,155,99),r(21,y),r(25,y),2)
        line((243,163,163),r(-10,-8),r(5,-8),2)
    else:
        for x in (-15,10):
            for y in (-15,10): rect((125,139,158),x,y,5,5)
        poly((93,72,137),[(-10,-13),(10,-13),(14,0),(10,13),(-10,13),(-14,0)])
        pulse=.5+.5*math.sin(time_elapsed*5)
        col=white if flash else (int(155+45*pulse),100,int(205+35*pulse))
        poly(col,[(-6,-10),(6,-10),(9,0),(6,10),(-6,10),(-9,0)])
        line((237,215,250),(0,-7),(0,7),3)
        for y in (-12,12): line((180,187,199),(-14,y),(14,y),2)
    if t.hp<t.max_hp:
        rect((20,24,32),-16,-28,32,3); rect((255,190,70),-16,-28,32*t.hp/t.max_hp,3)


def draw_wreck(surf,t,cx,cy,s,time_elapsed):
    """Angular remains, specific to the original installation; never collidable."""
    def p(x,y): return (round(cx+x*s),round(cy+y*s))
    def poly(c,pts): pygame.draw.polygon(surf,c,[p(x,y) for x,y in pts])
    poly((30,28,29),[(-22,-12),(-12,-20),(9,-16),(21,-7),(17,14),(2,19),(-18,13)])
    fragments={"radar":[(-13,-10),(6,-14),(3,-3),(-3,5)],"fuel":[(-16,-9),(3,-9),(11,-3),(4,0),(-14,-2)],"turret":[(-10,-11),(4,-11),(7,3),(20,7),(18,11),(0,4)],"core":[(-10,-13),(3,-10),(12,-4),(7,12),(-3,5),(-9,12)]}
    poly((83,74,69),fragments.get(t.kind,fragments['core']))
    poly((65,57,52),[(-16,6),(-8,4),(-1,13),(-13,15)])
    if int(time_elapsed*4+t.x)%5==0:
        pygame.draw.line(surf,(207,133,65),p(3,0),p(8,-5),max(1,int(s)))
