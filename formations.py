"""Deterministic five-ship enemy formations and bounded attack profiles."""
from dataclasses import dataclass
import math
from config import DECK_TOP_Y, DECK_BOTTOM_Y


@dataclass(frozen=True)
class Profile:
    name: str
    kind: str
    hp: int
    speed: float
    amplitude: float
    frequency: float
    fire_interval: float
    tracking: float = 0.0
    lead: float = 0.0
    spread: float = 0.0


PROFILES = {
    'sweep': Profile('SCOUT SWEEP', 'scout', 1, 1.0, 62, 2.8, 1.15),
    'wedge': Profile('INTERCEPTOR WEDGE', 'interceptor', 1, 1.22, 22, 2.2, .95, 52, .16),
    'column': Profile('ARMORED COLUMN', 'drone', 2, .78, 16, 1.7, 1.75, 0, 0, .15),
    'split': Profile('SPLIT FLANK', 'interceptor', 1, 1.08, 36, 2.5, 1.15, 24, .08),
}
# Early sectors introduce three patterns before the split flank; late sectors
# change the ordering rather than increasing bullet count without a bound.
ORDERS = {1: ('sweep','wedge','column'), 2: ('sweep','column','wedge','split'),
          3: ('wedge','sweep','split','column'), 4: ('column','wedge','split','sweep'),
          5: ('split','column','sweep','wedge'), 6: ('wedge','split','column','sweep'),
          7: ('split','wedge','column','split','sweep'), 8: ('column','split','wedge','column','sweep')}


def pattern_for(sector, wave):
    order = ORDERS.get(sector, ORDERS[8])
    return order[(max(1,wave)-1) % len(order)]


def slots(pattern):
    """(distance behind leader, lateral offset, phase) for each ship."""
    if pattern == 'sweep':
        return [(i*64., 0., i*.65) for i in range(5)]
    if pattern == 'wedge':
        return [(0.,0.,0.),(66.,-54.,0.),(66.,54.,0.),(132.,-108.,0.),(132.,108.,0.)]
    if pattern == 'column':
        return [(i*70., (i%2)*48.-24., 0.) for i in range(5)]
    if pattern == 'split':
        return [(0.,-112.,0.),(72.,-112.,.6),(0.,112.,math.pi),(72.,112.,math.pi+.6),(150.,0.,0.)]
    raise ValueError(pattern)


def center_y(pattern, requested):
    profile=PROFILES[pattern]
    margin=max(abs(y) for _,y,_ in slots(pattern))+profile.amplitude+28
    return max(DECK_TOP_Y+margin,min(DECK_BOTTOM_Y-margin,requested))


def track_y(base, target, offset, speed, dt):
    """Limited tracking; no teleporting, preserve individual slot spacing."""
    delta=target+offset-base
    return base+max(-speed*dt,min(speed*dt,delta))


def shot_vectors(pattern, x, y, target_x, target_y, target_vx, target_vy, speed):
    p=PROFILES[pattern]
    # Short, capped lead rather than perfect intercept. Two drone bolts have
    # a modest spread and a slower cadence to leave readable escape lanes.
    dx=target_x-x+max(-90.,min(90.,target_vx*p.lead))
    dy=target_y-y+max(-55.,min(55.,target_vy*p.lead))
    angle=math.atan2(dy,dx)
    angles=(angle-p.spread,angle+p.spread) if p.spread else (angle,)
    return [(math.cos(a)*speed,math.sin(a)*speed) for a in angles]
