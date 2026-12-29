"""Reactor presentation helpers; retain the original scoring rule."""
from config import REACTOR_ARM_DELAY, ESCAPE_SECONDS


def reactor_accuracy(cursor):
    return max(0., 1.-abs(cursor-.5)*2.)


def reactor_bonus(accuracy):
    return int((1000+max(0.,min(1.,accuracy))*9000)//100*100)


def rating(accuracy):
    return 'PERFECT' if accuracy>=.9 else 'GOOD' if accuracy>=.72 else 'LOW SYNC'


def landing_altitude(remaining, start_z=26.):
    return 3.+(start_z-3.)*max(0.,min(1.,remaining/REACTOR_ARM_DELAY))


def takeoff_altitude(remaining, normal_z=26.):
    t=max(0.,min(1.,(ESCAPE_SECONDS-remaining)/.45))
    return 3.+(normal_z-3.)*t
