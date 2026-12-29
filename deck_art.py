"""World-aligned, decorative-only carrier geometry. No gameplay or random-state changes."""
from functools import lru_cache
from config import DECK_TOP_Y, DECK_BOTTOM_Y


def mix(a, b, t):
    return tuple(round(x + (y-x)*t) for x,y in zip(a,b))


@lru_cache(maxsize=256)
def panel_geometry(sector, index, base, trim, secondary, accent):
    """Cached immutable polygons in local 160-unit bay coordinates."""
    dark = mix(base, secondary, .75)
    edge = mix(base, trim, .35)
    light = mix(base, trim, .57)
    muted = mix(base, accent, .24)
    shapes = []
    def rect(x,y,w,h,c):
        shapes.append((c, ((x,y),(x+w,y),(x+w,y+h),(x,y+h))))
    for y in (DECK_TOP_Y+23, DECK_BOTTOM_Y-65):
        # Flat, inset service bays with bevels, fasteners, and a sector-specific motif.
        rect(9,y,142,42,dark)
        rect(10,y,140,1.5,light)
        rect(12,y+3,136,35,mix(base, secondary, .32))
        for x in (15,143):
            for yy in (y+6,y+34):
                rect(x,yy,3,3,edge)
        if sector == 1: # Foundry: louvered ventilation and conduit
            for i in range(7): rect(27+i*7,y+10,4,23,dark)
            rect(84,y+12,48,6,edge); rect(84,y+14,48,2,muted)
            rect(84,y+25,48,6,dark)
        elif sector == 2: # Cryogenic: parallel pipe channels and clamps
            for i in range(3):
                rect(25,y+8+i*10,112,6,edge)
                rect(25,y+8+i*10,112,2,light)
                for x in (50,105): rect(x,y+6+i*10,5,9,dark)
        elif sector == 3: # Smelter: recessed heat exchange fins
            rect(25,y+7,110,29,dark)
            for i in range(9): rect(29+i*12,y+10,5,23,muted if i%2==0 else edge)
        elif sector == 5: # Mining: armored tracks and staggered machinery
            for x in (24,82):
                rect(x,y+8,52,25,dark); rect(x+3,y+11,46,19,edge)
                for j in range(5): rect(x+6+j*8,y+13,3,15,muted if j==2 else dark)
        elif sector == 6: # Relay: data conduits and inset junctions
            for j in range(3):
                rect(24,y+8+j*8,112,3,muted)
                rect(35+j*35,y+6+j*8,12,7,light)
            rect(24,y+33,112,2,dark)
        elif sector == 7: # Launch carrier: recessed blast shutters and rails
            rect(23,y+7,112,28,dark)
            for j in range(6):
                rect(27+j*17,y+10,12,22,edge)
                rect(29+j*17,y+13,8,2,muted)
            for yy in (y+7,y+33): rect(23,yy,112,2,light)
        elif sector == 8: # Fortress: armored energy channels
            for x in (25,86):
                rect(x,y+8,49,26,dark); rect(x+4,y+11,41,20,edge)
                for j in range(3): rect(x+8+j*11,y+15,7,12,muted)
            rect(74,y+7,9,28,light); rect(77,y+9,3,24,dark)
        else: # Flagship: symmetrical armored electrical bays
            for x in (25,81):
                rect(x,y+9,49,24,dark); rect(x+3,y+12,43,18,edge)
                rect(x+8,y+17,33,3,muted); rect(x+8,y+23,18,3,dark)
        # Small inlaid marker; never bright enough to look like a projectile.
        for k in range(3): rect(112+k*7,y+37,4,2,muted)
    # Broad low-contrast inset plates across the central lanes.
    for y in (204, 292, 405, 493):
        x = 17 if (index+int(y))%2 else 25
        rect(x,y,119,55,mix(base, secondary,.12 if index%2 else .23))
        rect(x,y,119,1,edge)
        rect(x,y+54,119,1,dark)
        for xx in (x+4,x+111): rect(xx,y+5,3,3,edge)
    return tuple(shapes)


def visible_bays(camera_x, view_width, length):
    return range(max(0,int((camera_x-200)//160)), min(int(length//160),int((camera_x+view_width+200)//160)+1))


def draw_deck_details(renderer, sim, ox, oy):
    import pygame
    lv=sim.level; th=lv.theme; surf=renderer.screen; proj=renderer.proj
    def point(x,y,z=0):
        a,b=proj.world_to_screen(x,y,z,sim.camera_x)
        return (round(a+ox),round(b+oy))
    for i in visible_bays(sim.camera_x,proj.logical_view_w,lv.deck_length):
        origin=i*160
        for color,vertices in panel_geometry(lv.sector,i%2,th['deck_primary'],th['deck_trim'],th['deck_secondary'],th['accent']):
            pygame.draw.polygon(surf,color,[point(origin+x,y) for x,y in vertices])
        # Recessed side armor, mapped onto the extruded near face.
        y=DECK_BOTTOM_Y
        c=mix(th['deck_secondary'],th['deck_trim'],.28)
        pygame.draw.polygon(surf,c,[point(origin+13,y,-7),point(origin+144,y,-7),point(origin+144,y,-20),point(origin+13,y,-20)],1)
        for dx in (28,76,124):
            pygame.draw.line(surf,c,point(origin+dx,y,-9),point(origin+dx,y,-18),max(1,int(proj.scale)))


def draw_mine_ports(renderer, sim, ox, oy):
    import pygame, math
    proj=renderer.proj; surf=renderer.screen
    for x,y in sim.level.mine_ports:
        if not sim.camera_x-120 <= x <= sim.camera_x+proj.logical_view_w+120: continue
        def p(a,b):
            sx,sy=proj.world_to_screen(x+a,y+b,1,sim.camera_x); return (round(sx+ox),round(sy+oy))
        def poly(color,pts,width=0): pygame.draw.polygon(surf,color,[p(a,b) for a,b in pts],width)
        rim=[(-24,-17),(24,-17),(30,-10),(30,10),(24,17),(-24,17),(-30,10),(-30,-10)]
        poly((48,52,62),rim); poly((132,127,108),rim,1)
        poly((13,17,23),[(-20,-12),(20,-12),(20,12),(-20,12)])
        # Door segments open visually just before a scheduled mine launch. Decorative only.
        opening=max(0.,min(1.,1-sim.mine_spawn_timer/.8))
        gap=3+9*opening
        for sign in (-1,1):
            poly((94,98,107),[(-19,sign*gap),(19,sign*gap),(19,sign*12),(-19,sign*12)])
            for a in (-13,0,13): pygame.draw.line(surf,(47,51,58),p(a,sign*gap),p(a,sign*12),1)
        lamp=(205,137,48) if opening>.1 and math.sin(sim.time_elapsed*9)>0 else (111,92,52)
        for sign in (-1,1):
            poly(lamp,[(sign*25-2,-3),(sign*25+2,-3),(sign*25+2,3),(sign*25-2,3)])
