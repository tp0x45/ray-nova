"""Projected installation meshes, independent of collision and simulation RNG."""
import math


def prism_faces(footprint, z0, z1):
    """Convex CCW XY footprint; visible near/left sides for oblique camera."""
    top = tuple((x,y,z1) for x,y in footprint)
    sides=[]
    for i,(x,y) in enumerate(footprint):
        X,Y=footprint[(i+1)%len(footprint)]
        # Outward normal (dy,-dx); viewing direction has negative x and positive y.
        if -(Y-y)*.40-(X-x) > 0:
            sides.append(((x,y,z0),(X,Y,z0),(X,Y,z1),(x,y,z1)))
    return tuple(sides),top


def box(x,y,w,h):
    return ((x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2))


def ring(x,y,r,n=8):
    return tuple((x+r*math.cos(i*math.tau/n),y+r*math.sin(i*math.tau/n)) for i in range(n))


def draw_installation(renderer,sim,t,ox,oy):
    import pygame
    from deck_art import mix
    surf=renderer.screen; proj=renderer.proj; theme=sim.level.theme
    x,y=t.x,t.y
    if not sim.camera_x-170 <= x <= sim.camera_x+proj.logical_view_w+170: return
    def p(a,b,z=0):
        u,v=proj.world_to_screen(x+a,y+b,z,sim.camera_x)
        return round(u+ox),round(v+oy)
    def poly(c,pts,width=0): pygame.draw.polygon(surf,c,[p(*v) for v in pts],width)
    def line(c,a,b,w=1): pygame.draw.line(surf,c,p(*a),p(*b),max(1,round(w*proj.scale)))
    def solid(fp,z0,z1,c):
        sides,top=prism_faces(fp,z0,z1)
        for face in sides:
            a,b=face[:2]; shade=.43 if abs(a[0]-b[0])>abs(a[1]-b[1]) else .59
            poly(mix(c,(16,21,30),shade),face)
            poly(mix(c,(16,21,30),.72),face,1)
        poly(c,top); poly(mix(c,(225,235,242),.28),top,1)
    def block(a,b,w,h,z0,z1,c): solid(box(a,b,w,h),z0,z1,c)
    steel=mix(theme['wall_top'],(155,170,184),.45)
    base=mix(steel,(39,46,57),.40); dark=(43,51,63); accent=theme['accent']
    hit=t.hit_flash>0
    if hit: steel=mix(steel,(255,250,218),.6)
    poly(mix(theme['deck_primary'],(8,12,18),.65),tuple((a+6,b+9,0) for a,b in box(0,0,54,46)))
    block(0,0,48,42,0,7,base)
    for a in (-20,20):
        for b in (-16,16): block(a,b,4,4,7,9,steel)
    if not t.alive:
        block(-7,0,24,24,7,13,dark)
        solid(((-17,-12),(4,-8),(11,9),(-13,15)),13,19,mix(base,(30,24,22),.6))
        for a,b in ((-18,9),(13,11),(7,-14)):
            line((117,87,65),(a,b,9),(a+5,b-4,17),2)
        if math.sin(sim.time_elapsed*9+t.x)>.5: line((255,164,65),(3,2,15),(8,-3,23),1)
        return
    if t.kind=='turret':
        solid(ring(0,0,19),7,25,steel)
        solid(ring(0,0,13),25,39,mix(steel,(119,75,65),.30))
        a=t.aim_angle; dx,dy=math.cos(a),math.sin(a)
        for sign in (-1,1):
            u,v=-dy*sign*5,dx*sign*5
            line((23,30,39),(u,v,36),(u+dx*28,v+dy*28,36),7)
            line(steel,(u,v,38),(u+dx*28,v+dy*28,38),4)
            line((220,139,91),(u+dx*25,v+dy*25,38),(u+dx*29,v+dy*29,38),3)
    elif t.kind=='radar':
        block(0,0,27,25,7,20,steel); block(0,0,10,10,20,49,base)
        a=sim.time_elapsed*1.7+t.x*.01; dx,dy=math.cos(a),math.sin(a)
        # Vertical rectangular phased-array antenna with ribs.
        poly(dark,((-dx*23,-dy*23,47),(dx*23,dy*23,47),(dx*23,dy*23,65),(-dx*23,-dy*23,65)))
        for k in (-20,-12,-4,4,12,20): line(steel,(dx*k,dy*k,49),(dx*k,dy*k,63),2)
        line(accent,(-dx*23,-dy*23,65),(dx*23,dy*23,65),2)
    elif t.kind=='fuel':
        for a in (-12,12):
            solid(ring(a,0,10,12),7,38,mix(steel,(211,153,78),.60))
            solid(ring(a,0,8,12),38,43,steel)
            line((242,196,119),(a-7,4,11),(a-7,4,35),2)
        line(dark,(-12,0,44),(12,0,44),4)
    else: # reactor core
        block(0,0,36,34,7,23,steel)
        solid(ring(0,0,15),23,48,dark)
        for a,b in ((-13,-9),(13,-9),(-13,9),(13,9)):
            block(a,b,5,5,23,51,steel)
        pulse=.35+.25*math.sin(sim.time_elapsed*5+t.x)
        solid(ring(0,0,9),48,55,mix(accent,(240,250,255),pulse))
    if t.hp<t.max_hp:
        sx,sy=p(0,0,70 if t.kind=='radar' else 59); w=max(16,round(34*proj.scale)); h=max(3,round(4*proj.scale))
        pygame.draw.rect(surf,(18,22,30),(sx-w//2,sy,w,h))
        pygame.draw.rect(surf,(247,183,76),(sx-w//2,sy,max(1,round(w*t.hp/t.max_hp)),h))
