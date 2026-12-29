"""Pure low-poly mesh construction and oblique painter rendering.
Visual geometry never participates in collision or consumes simulation RNG.
"""
import math
from config import FLIP_DURATION
from deck_art import mix

# Viewer direction (kernel of the oblique projection), positive y and z.
VIEW = (.011176, .8, 1.)


def wall_height(w):
    """Render-only rise; retain the original footprint and collision rules."""
    return min(96., max(52., w.z_height * 1.70))


def prism(footprint, bottom, top, color):
    """A convex XY polygon, optionally with nonuniform roof heights."""
    lo = tuple((x,y,bottom) for x,y in footprint)
    hi = tuple((x,y,top if isinstance(top,(int,float)) else top[i]) for i,(x,y) in enumerate(footprint))
    return solid(lo,hi,color)


def solid(lo, hi, color):
    center=tuple(sum(v[k] for v in lo+hi)/len(lo+hi) for k in range(3))
    raw=[lo,hi]+[(lo[i],lo[(i+1)%len(lo)],hi[(i+1)%len(lo)],hi[i]) for i in range(len(lo))]
    out=[]
    for pts in raw:
        n=_normal(pts)
        offset=tuple(pts[0][k]-center[k] for k in range(3))
        if sum(a*b for a,b in zip(n,offset))<0: pts=tuple(reversed(pts))
        out.append((pts,color))
    return out


def box(x,y,w,h,z0,z1,c):
    return prism(((x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2)),z0,z1,c)


def transform(faces, yaw=0., roll=0., pitch=0.):
    cy,sy=math.cos(yaw),math.sin(yaw); cr,sr=math.cos(roll),math.sin(roll); cp,sp=math.cos(pitch),math.sin(pitch)
    def point(v):
        x,y,z=v; y,z=y*cr-z*sr,y*sr+z*cr
        x,z=x*cp-z*sp,x*sp+z*cp
        return (x*cy-y*sy,x*sy+y*cy,z)
    return [(tuple(point(v) for v in pts),c) for pts,c in faces]


def craft_mesh(kind, accent, hull, yaw=0., roll=0., pitch=0.):
    """Distinct hulls, wing extrusions, canopy and twin drive housings."""
    if kind=='ray':
        length,span,body=32.,23.,8.; tail=-25.
    elif kind=='scout':
        length,span,body=19.,14.,5.; tail=-15.
    elif kind=='interceptor':
        length,span,body=23.,16.,6.; tail=-18.
    else:
        length,span,body=18.,15.,10.; tail=-18.
    dark=mix(hull,(24,33,45),.55); light=mix(hull,(245,252,255),.27)
    faces=[]
    for s in (-1,1):
        if kind=='drone': fp=((-15,s*5),(12,s*5),(14,s*span),(-15,s*span))
        else: fp=((-length*.60,s*body),(length*.60,s*body),(-length*.24,s*span),(-length*.70,s*span))
        faces+=prism(fp,-3.,1.5,dark)
        faces+=prism(((-length*.58,s*(span-3)),(-length*.24,s*(span-3)),(-length*.28,s*span),(-length*.60,s*span)),1.5,3.,accent)
        faces+=box(tail+5,s*body*.8,12,6,-3,5,dark)
        faces+=box(tail-1,s*body*.8,2,5,-2,4,accent)
    fp=((tail,-body),(length*.25,-body),(length,0),(length*.25,body),(tail,body))
    faces+=prism(fp,-5.,(5,8,0,8,5),hull)
    faces+=prism(((-length*.22,-body*.55),(length*.39,-body*.42),(length*.50,0),(length*.39,body*.42),(-length*.22,body*.55)),6.,(10,11,8,11,10),mix(accent,(18,39,68),.38))
    faces+=box(-length*.40,0,5,body*.7,5,8,light)
    return transform(faces,yaw,roll,pitch)


def capsule_mesh(color, angle):
    fp=tuple((13*math.cos(i*math.tau/6),13*math.sin(i*math.tau/6)) for i in range(6))
    small=tuple((x*.72,y*.72) for x,y in fp)
    rings=[tuple((x,y,z) for x,y in r) for r,z in ((small,-12),(fp,-8),(fp,8),(small,12))]
    faces=[]
    for i in range(3):
        faces+=solid(rings[i],rings[i+1],mix(color,(24,32,45),.38 if i==1 else .16))
    faces+=prism(small,12,14,color)
    return transform(faces,angle)


def _depth(pts):
    return sum(sum(a*b for a,b in zip(p,VIEW)) for p in pts)/len(pts)


def _normal(pts):
    a,b,d=pts[:3]; u=tuple(y-x for x,y in zip(a,b)); v=tuple(y-x for x,y in zip(a,d))
    nx=u[1]*v[2]-u[2]*v[1]; ny=u[2]*v[0]-u[0]*v[2]; nz=u[0]*v[1]-u[1]*v[0]
    return nx,ny,nz


def _shade(pts,c):
    nx,ny,nz=_normal(pts)
    norm=math.sqrt(nx*nx+ny*ny+nz*nz) or 1.
    # Orientation-independent material tint; strong top/side separation.
    light=.34+.66*abs(nz)/norm
    return mix(c,(12,18,27),1-light)


def draw_mesh(renderer,sim,faces,x,y,z,ox,oy):
    import pygame
    def p(v):
        a,b=renderer.proj.world_to_screen(x+v[0],y+v[1],z+v[2],sim.camera_x)
        return round(a+ox),round(b+oy)
    for pts,c in sorted(faces,key=lambda face:_depth(face[0])):
        if sum(a*b for a,b in zip(_normal(pts),VIEW))<=1e-6: continue
        q=[p(v) for v in pts]
        if len(set(q))<3: continue
        col=_shade(pts,c)
        pygame.draw.polygon(renderer.screen,col,q)
        pygame.draw.polygon(renderer.screen,mix(col,(10,15,24),.33),q,1)


def _shadow(r,sim,x,y,rx,ry,ox,oy):
    import pygame
    q=[r.proj.world_to_screen(x+rx*math.cos(i*math.tau/12),y+ry*math.sin(i*math.tau/12),0,sim.camera_x) for i in range(12)]
    pygame.draw.polygon(r.screen,(12,17,25),[(round(a+ox),round(b+oy)) for a,b in q])


def draw_craft(r,sim,p,ox,oy,player=True):
    import pygame
    sx,sy=r.proj.world_to_screen(p.x,p.y,0,sim.camera_x)
    if not (-110<sx+ox<r.w+110 and -100<sy+oy<r.h+100): return
    if player:
        kind='ray'; z=max(5.,p.z); accent=(64,210,255) if p.player_id==1 else (255,210,70)
        hull=(222,238,252) if p.player_id==1 else (248,232,198)
        yaw=0. if p.facing>0 else math.pi
        if p.flip_timer>0:
            progress=max(0.,min(1.,1-p.flip_timer/FLIP_DURATION))
            yaw=(math.pi*(1-progress) if p.flip_target>0 else math.pi*progress)
        roll=p.bank_angle+p.edge_roll*1.30
        if p.shield_flash>0: hull=mix(hull,accent,.65)
        thrust=min(1.,abs(p.vx)/650.)
        _shadow(r,sim,p.x,p.y,28,16,ox,oy)
    else:
        kind=p.kind; z=20.; yaw=0. if p.vx>0 else math.pi; roll=.13*math.sin(p.phase)
        accent={'scout':(247,103,85),'interceptor':(255,194,76),'drone':(191,144,249)}[kind]
        hull=mix(accent,(174,190,208),.52 if kind!='drone' else .27)
        if p.hit_flash>0: hull=(255,245,220)
        thrust=.45; _shadow(r,sim,p.x,p.y,18,11,ox,oy)
    # Narrow world-space engine triangles, no glow discs. Hidden while landed.
    if not player or p.z>=4:
        tail=-25 if player else (-15 if kind=='scout' else -18)
        span=6.5 if player else 4.5
        flame=9+12*thrust+2*math.sin(sim.time_elapsed*42)
        for sign in (-1,1):
            fp=((tail+1,sign*span-2,0),(tail-flame,sign*span,0),(tail+1,sign*span+2,0))
            pts=transform([(fp,accent)],yaw,roll)[0][0]
            q=[r.proj.world_to_screen(p.x+a,p.y+b,z+c,sim.camera_x) for a,b,c in pts]
            pygame.draw.polygon(r.screen,accent,[(round(a+ox),round(b+oy)) for a,b in q])
    # Center altitude remains tied to existing flight model.
    draw_mesh(r,sim,craft_mesh(kind,accent,hull,yaw,roll),p.x,p.y,z,ox,oy)


def draw_capsule(r,sim,u,ox,oy,color,label):
    import pygame
    z=25+3*math.sin(sim.time_elapsed*3+u.x*.01)
    x,y=r.proj.world_to_screen(u.x,u.y,z,sim.camera_x)
    if not (-65<x+ox<r.w+65 and -65<y+oy<r.h+65): return
    _shadow(r,sim,u.x,u.y,13,10,ox,oy)
    draw_mesh(r,sim,capsule_mesh(color,sim.time_elapsed*1.5+u.x*.01),u.x,u.y,z,ox,oy)
    # Fixed readable screen-facing glyph and label over the rotating body.
    cx,cy=round(x+ox),round(y+oy); a=max(4,round(6*r.proj.scale)); line=max(2,round(2*r.proj.scale))
    pygame.draw.rect(r.screen,(18,23,34),(cx-a-2,cy-a-2,2*a+4,2*a+4),border_radius=2)
    if u.kind=='shield':
        pygame.draw.line(r.screen,color,(cx-a,cy),(cx+a,cy),line)
        pygame.draw.line(r.screen,color,(cx,cy-a),(cx,cy+a),line)
    elif u.kind=='rapid':
        for k in (-a//2,a//2): pygame.draw.lines(r.screen,color,False,[(cx+k-2,cy-a),(cx+k+2,cy),(cx+k-2,cy+a)],line)
    else:
        pygame.draw.lines(r.screen,color,False,[(cx+a//2,cy-a),(cx-a//2,cy),(cx+a//2,cy),(cx-a//2,cy+a)],line)
    txt=r.font_sm.render(label,True,color);r.screen.blit(txt,(round(x+ox-txt.get_width()/2),round(y+oy+18*r.proj.scale)))


def draw_wall(r,sim,w,ox,oy):
    import pygame
    theme=sim.level.theme; h=wall_height(w)
    base=r._quad(w.x,w.y,w.w,w.h,0,sim.camera_x,ox,oy)
    top=r._quad(w.x,w.y,w.w,w.h,h,sim.camera_x,ox,oy)
    from sprites import draw_projected_wall
    draw_projected_wall(r.screen,base,top,theme,r.proj.scale)
    # Front-face structural ribs, lower footprint hazard stripe and inset band.
    def at(u,v):
        a,b=base[3],base[2]; c,d=top[3],top[2]
        return ((1-v)*(a[0]+u*(b[0]-a[0]))+v*(c[0]+u*(d[0]-c[0])),(1-v)*(a[1]+u*(b[1]-a[1]))+v*(c[1]+u*(d[1]-c[1])))
    for i in range(1,max(2,int(w.w/32))):
        u=i/max(2,int(w.w/32))
        pygame.draw.line(r.screen,mix(theme['wall_side'],(12,18,27),.45),at(u,.12),at(u,.83),max(2,round(5*r.proj.scale)))
        pygame.draw.line(r.screen,mix(theme['wall_top'],(205,218,231),.30),at(u,.23),at(u,.80),max(1,round(r.proj.scale)))
    pygame.draw.line(r.screen,(235,185,50),base[3],base[2],max(1,round(2*r.proj.scale)))
    pygame.draw.line(r.screen,theme['deck_trim'],at(.04,.48),at(.96,.48),max(1,round(r.proj.scale)))
