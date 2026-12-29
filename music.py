"""Original procedural stereo soundtrack and turbine loops, standard-library synthesis."""
import io
import math
import random
import wave
from array import array
import sys
from functools import lru_cache

RATE=44100
DEFAULT_VOLUMES={'music':40,'effects':80,'engine':35,'radio':85}


def normalize_volumes(values):
    values=values if isinstance(values,dict) else {}
    return {k:max(0,min(100,values[k])) if type(values.get(k)) is int else v for k,v in DEFAULT_VOLUMES.items()}


def audio_scene(phase, paused, speeds, max_speed):
    """Pure phase mapping: track, turbine thrust; paused/help silence continuous layers."""
    if paused: return None,0.
    thrust=max((abs(v)/max_speed for v in speeds),default=0.) if max_speed>0 else 0.
    if phase=='PLAYING': return 'combat', min(1.,thrust) if speeds else 0.
    if phase=='SELF_DESTRUCT': return 'escape',min(1.,max(.55,thrust)) if speeds else 0.
    if phase=='REACTOR_MINIGAME': return 'reactor',0.
    if phase in ('TITLE','BRIEFING'): return 'title',0.
    return None,0.


def _wav(samples,rate=RATE):
    if sys.byteorder!='little': samples.byteswap()
    out=io.BytesIO()
    with wave.open(out,'wb') as w:
        w.setnchannels(2);w.setsampwidth(2);w.setframerate(rate);w.writeframes(samples.tobytes())
    return out.getvalue()


def _freq(midi): return 440*2**((midi-69)/12)


@lru_cache(maxsize=4)
def soundtrack(name):
    """Four original four-bar loops; no samples or third-party compositions."""
    if name not in ('title','combat','reactor','escape'): raise ValueError(name)
    bpm={'title':100,'combat':132,'reactor':120,'escape':164}[name]
    roots={'title':(45,41,48,43),'combat':(40,43,45,38),'reactor':(45,46,45,43),'escape':(40,41,43,38)}[name]
    # 4 bars, 16 sixteenth notes each. The small motif is an original sequence.
    step=round(RATE*60/bpm/4)
    samples=array('h'); rng=random.Random(181+len(name)); tau=math.tau
    for k in range(64):
        root=roots[k//16]; minor=k//16 in (0,2)
        third=3 if minor else 4
        pattern=(0,7,12,third,0,12,7,third,0,7,14,12,third,7,12,7)
        bass=_freq(root+(0 if k%8<6 else 7)-12)
        lead=_freq(root+12+pattern[k%16]); chord=_freq(root+third+12)
        for i in range(step):
            t=i/RATE; q=i/step
            env=min(1.,q*22,(1-q)*12)*math.exp(-q*1.5)
            b=(math.sin(tau*bass*t)+.28*math.sin(tau*2*bass*t))*.21*env
            melody=(math.sin(tau*lead*t)+.20*math.sin(tau*3*lead*t))*.11*env
            if name=='reactor' and k%2: melody*=.3
            harmony=math.sin(tau*chord*t)*.045*env
            drum=0.
            if k%4==0: drum=.18*math.sin(tau*(85*t-180*t*t))*math.exp(-t*42)
            if k%8==4: drum+=rng.uniform(-1,1)*.10*math.exp(-t*48)
            if k%2==1: drum+=rng.uniform(-1,1)*.035*math.exp(-t*75)
            fade=min(1.,(k*step+i)/220,((64-k)*step-i-1)/220)
            for v in (b+drum+melody+harmony*.65,b+drum+melody*.70+harmony):
                samples.append(round(max(-1.,min(1.,v*fade))*28000))
    return _wav(samples)


@lru_cache(maxsize=2)
def turbine(high=False):
    """Two phase-continuous harmonic engine beds; crossfade follows thrust."""
    samples=array('h'); base=86 if high else 48
    for i in range(RATE):
        t=i/RATE; tau=math.tau
        wobble=.72+.20*math.sin(tau*4*t)+.08*math.sin(tau*7*t)
        signal=(math.sin(tau*base*t)*.22+math.sin(tau*base*2*t)*.08+math.sin(tau*base*5*t)*.035)*wobble
        air=math.sin(tau*(base*7)*t)*math.sin(tau*19*t)*(.065 if high else .026)
        samples.append(round((signal+air)*23000));samples.append(round((signal-air)*23000))
    return _wav(samples)
