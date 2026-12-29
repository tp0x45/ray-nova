"""Procedural 44.1kHz stereo arcade sound synthesizer for Ray Nova."""

import io
import math
import random
import struct
import wave
import pygame
from music import soundtrack, turbine, normalize_volumes, audio_scene


def _build_stereo_wav(
    left_samples: list[float],
    right_samples: list[float],
    sample_rate: int = 44100,
) -> bytes:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        frames = bytearray()
        for l_val, r_val in zip(left_samples, right_samples):
            ls = math.tanh(l_val)
            rs = math.tanh(r_val)
            frames.extend(struct.pack("<hh", int(ls * 32000), int(rs * 32000)))
        wf.writeframes(bytes(frames))
    return buf.getvalue()


class SoundEngine:
    def __init__(self) -> None:
        self.enabled = True
        self.ready = False
        self.volumes = normalize_volumes({})
        self.loops = {}
        self.loops_ready = False
        self.track = None
        self.thrust = 0.0
        self.alarm_wait = 0.0
        self.sounds: dict[str, pygame.mixer.Sound] = {}
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=2048)
            pygame.mixer.set_num_channels(16)
            pygame.mixer.set_reserved(5)
            self._synthesize_all()
            self.music_channel = pygame.mixer.Channel(0)
            self.engines = [pygame.mixer.Channel(1), pygame.mixer.Channel(2)]
            self.alarm_channel = pygame.mixer.Channel(3)
            self.ready = True
        except pygame.error:
            self.enabled = False

    def _synthesize_all(self) -> None:
        sr = 44100
        rng = random.Random(1337)

        # 1. Crisp Arcade Twin Plasma Laser
        l_buf, r_buf = [], []
        n = int(sr * 0.095)
        phase = 0.0
        for i in range(n):
            t = i / sr
            env = (1.0 - (i / n)) ** 1.6
            freq = 210.0 + 1450.0 * math.exp(-t * 32.0)
            phase += math.tau * freq / sr
            s1 = math.sin(phase)
            s2 = 0.45 * (1.0 if math.sin(phase * 2.0) >= 0 else -1.0)
            sig = (s1 + s2) * env * 0.26
            l_buf.append(sig)
            r_buf.append(sig * 0.94)
        self.sounds["laser"] = pygame.mixer.Sound(file=io.BytesIO(_build_stereo_wav(l_buf, r_buf, sr)))

        # 2. 180-degree Reverse-Flip Turbine Whoosh
        l_buf, r_buf = [], []
        n = int(sr * 0.18)
        lp = 0.0
        phase = 0.0
        for i in range(n):
            t = i / sr
            env = math.sin(math.pi * (i / n))
            freq = 180.0 + 340.0 * math.sin(math.pi * (i / n))
            phase += math.tau * freq / sr
            lp = lp * 0.65 + rng.uniform(-1.0, 1.0) * 0.35
            tone = (0.45 * math.sin(phase) + 0.65 * lp) * env * 0.30
            pan = 0.22 * math.cos(math.pi * (i / n))
            l_buf.append(tone * (1.0 + pan))
            r_buf.append(tone * (1.0 - pan))
        self.sounds["flip"] = pygame.mixer.Sound(file=io.BytesIO(_build_stereo_wav(l_buf, r_buf, sr)))

        # 3. Non-lethal Collision / Shield Deflection (tactile hull thud + brief shield buzz)
        l_buf, r_buf = [], []
        n = int(sr * 0.22)
        phase = 0.0
        lp = 0.0
        for i in range(n):
            t = i / sr
            attack = min(1.0, t / 0.008)
            env = attack * math.exp(-t * 14.0)
            # Low-mid mechanical hull thud (210 Hz -> 72 Hz)
            inst_freq = 72.0 + 138.0 * math.exp(-t * 22.0)
            phase += math.tau * inst_freq / sr
            thud = math.sin(phase) * 0.85
            # Brief filtered metallic scrape
            lp = lp * 0.72 + rng.uniform(-1.0, 1.0) * 0.28
            scrape = lp * math.exp(-t * 18.0) * 0.55
            # Subtle shield harmonic shimmer
            shimmer = math.sin(math.tau * 330.0 * t) * 0.22 * math.exp(-t * 16.0)
            l_buf.append((thud + scrape + shimmer) * env * 0.52)
            r_buf.append((thud - scrape * 0.8 + shimmer) * env * 0.52)
        self.sounds["shield_hit"] = pygame.mixer.Sound(file=io.BytesIO(_build_stereo_wav(l_buf, r_buf, sr)))

        # 4. Enemy Fighter Explosion
        l_buf, r_buf = [], []
        n = int(sr * 0.42)
        phase = 0.0
        held_l = 0.0
        held_r = 0.0
        lp_l = 0.0
        lp_r = 0.0
        for i in range(n):
            t = i / sr
            hold_len = max(1, int(2 + 28 * (t / 0.42) ** 1.4))
            if i % hold_len == 0:
                held_l = rng.uniform(-1.0, 1.0)
                held_r = rng.uniform(-1.0, 1.0)

            alpha = max(0.06, 0.55 * math.exp(-t * 5.5))
            lp_l += alpha * (held_l - lp_l)
            lp_r += alpha * (held_r - lp_r)

            inst_freq = 52.0 + 133.0 * math.exp(-t * 16.0)
            phase += math.tau * inst_freq / sr
            punch = math.sin(phase) * math.exp(-t * 9.5) * 0.70

            env = math.exp(-t * 7.2)
            l_buf.append((lp_l * 1.10 + punch) * env * 0.62)
            r_buf.append((lp_r * 1.10 + punch) * env * 0.62)
        self.sounds["boom_small"] = pygame.mixer.Sound(file=io.BytesIO(_build_stereo_wav(l_buf, r_buf, sr)))

        # 5. Surface Structure / Dreadnought Explosion
        l_buf, r_buf = [], []
        n = int(sr * 0.85)
        phase1 = 0.0
        phase2 = 0.0
        held_l = 0.0
        held_r = 0.0
        lp_l = 0.0
        lp_r = 0.0
        for i in range(n):
            t = i / sr
            hold_len = max(1, int(2 + 42 * (t / 0.85) ** 1.3))
            if i % hold_len == 0:
                held_l = rng.uniform(-1.0, 1.0)
                held_r = rng.uniform(-1.0, 1.0)

            flare = 1.0 + 0.65 * math.exp(-((t - 0.14) ** 2) / 0.003)
            alpha = min(0.70, max(0.05, 0.48 * math.exp(-t * 3.4) * flare))
            lp_l += alpha * (held_l - lp_l)
            lp_r += alpha * (held_r - lp_r)

            f1 = 44.0 + 115.0 * math.exp(-t * 10.0)
            f2 = 78.0 + 160.0 * math.exp(-t * 13.0)
            phase1 += math.tau * f1 / sr
            phase2 += math.tau * f2 / sr
            body = (math.sin(phase1) * 0.75 + math.sin(phase2) * 0.40) * math.exp(-t * 5.0)

            attack = min(1.0, t / 0.012)
            env = attack * math.exp(-t * 3.8)
            l_buf.append((lp_l * 1.25 * flare + body) * env * 0.68)
            r_buf.append((lp_r * 1.25 * flare + body) * env * 0.68)
        self.sounds["boom_large"] = pygame.mixer.Sound(file=io.BytesIO(_build_stereo_wav(l_buf, r_buf, sr)))

        # 6. Player Ship Lost Explosion (longer 1.35s rolling rumble, soft 35ms attack so it is never a harsh bang)
        l_buf, r_buf = [], []
        n = int(sr * 1.35)
        phase1 = 0.0
        phase2 = 0.0
        held_l = 0.0
        held_r = 0.0
        lp_l = 0.0
        lp_r = 0.0
        for i in range(n):
            t = i / sr
            # Smooth 35ms fade-in prevents jump-scare transient click/bang
            attack = min(1.0, (t / 0.035) ** 1.5)
            hold_len = max(2, int(4 + 54 * (t / 1.35) ** 1.25))
            if i % hold_len == 0:
                held_l = rng.uniform(-1.0, 1.0)
                held_r = rng.uniform(-1.0, 1.0)

            # Gentle secondary debris swells at 0.22s and 0.48s
            swell = (
                1.0
                + 0.42 * math.exp(-((t - 0.22) ** 2) / 0.006)
                + 0.28 * math.exp(-((t - 0.48) ** 2) / 0.010)
            )
            alpha = min(0.42, max(0.035, 0.34 * math.exp(-t * 2.2) * swell))
            lp_l += alpha * (held_l - lp_l)
            lp_r += alpha * (held_r - lp_r)

            f1 = 38.0 + 82.0 * math.exp(-t * 6.0)
            f2 = 64.0 + 115.0 * math.exp(-t * 7.5)
            phase1 += math.tau * f1 / sr
            phase2 += math.tau * f2 / sr
            rumble = (math.sin(phase1) * 0.72 + math.sin(phase2) * 0.36) * math.exp(-t * 3.1)

            env = attack * math.exp(-t * 2.35)
            l_buf.append((lp_l * 1.15 * swell + rumble) * env * 0.56)
            r_buf.append((lp_r * 1.15 * swell + rumble) * env * 0.56)
        self.sounds["player_death"] = pygame.mixer.Sound(file=io.BytesIO(_build_stereo_wav(l_buf, r_buf, sr)))

        # 7. Mine launch warning chirp
        l_buf, r_buf = [], []
        n = int(sr * 0.20)
        for i in range(n):
            t = i / sr
            env = math.exp(-t * 10.0)
            freq = 520.0 + 390.0 * ((i * 8) // n % 2)
            sig = math.sin(math.tau * freq * t) * env * 0.26
            l_buf.append(sig)
            r_buf.append(sig)
        self.sounds["mine_launch"] = pygame.mixer.Sound(file=io.BytesIO(_build_stereo_wav(l_buf, r_buf, sr)))

        # 8. LAND NOW! beacon chime
        l_buf, r_buf = [], []
        n = int(sr * 0.34)
        for i in range(n):
            t = i / sr
            freq = 660.0 if t < 0.16 else 880.0
            env = math.exp(-((t % 0.16) * 12.0))
            sig = (math.sin(math.tau * freq * t) + 0.25 * math.sin(math.tau * freq * 2.0 * t)) * env * 0.34
            l_buf.append(sig)
            r_buf.append(sig)
        self.sounds["land_ready"] = pygame.mixer.Sound(file=io.BytesIO(_build_stereo_wav(l_buf, r_buf, sr)))

        # 9. Stage clear fanfare
        l_buf, r_buf = [], []
        notes = [523.25, 659.25, 783.99, 1046.50]
        note_len = int(sr * 0.12)
        for idx, freq in enumerate(notes):
            for i in range(note_len):
                t = i / sr
                env = math.exp(-t * 8.0)
                sig = (math.sin(math.tau * freq * t) + 0.25 * math.sin(math.tau * freq * 2.0 * t)) * env * 0.36
                l_buf.append(sig * (1.0 if idx % 2 == 0 else 0.85))
                r_buf.append(sig * (0.85 if idx % 2 == 0 else 1.0))
        self.sounds["stage_clear"] = pygame.mixer.Sound(file=io.BytesIO(_build_stereo_wav(l_buf, r_buf, sr)))


        # 10. Self-destruct alarm
        l_buf, r_buf = [], []
        n = int(sr * 0.42)
        for i in range(n):
            t = i / sr
            phase_t = (t * 4.8) % 1.0
            env = 0.70 * math.exp(-t * 0.9)
            freq = 740.0 if phase_t < 0.5 else 520.0
            sig = (math.sin(math.tau * freq * t) + 0.35 * math.sin(math.tau * freq * 2.0 * t)) * env * 0.24
            l_buf.append(sig)
            r_buf.append(sig * 0.95)
        self.sounds["alarm"] = pygame.mixer.Sound(file=io.BytesIO(_build_stereo_wav(l_buf, r_buf, sr)))

        # 11. Escape success sting
        l_buf, r_buf = [], []
        notes = [659.25, 783.99, 987.77]
        note_len = int(sr * 0.09)
        for idx, freq in enumerate(notes):
            for i in range(note_len):
                t = i / sr
                env = math.exp(-t * 8.5)
                sig = (math.sin(math.tau * freq * t) + 0.20 * math.sin(math.tau * freq * 2.0 * t)) * env * 0.24
                l_buf.append(sig * (1.0 if idx % 2 == 0 else 0.82))
                r_buf.append(sig * (0.82 if idx % 2 == 0 else 1.0))
        self.sounds["escape_ok"] = pygame.mixer.Sound(file=io.BytesIO(_build_stereo_wav(l_buf, r_buf, sr)))

        # Short original feedback cues, routed through the existing effects mixer.
        for name, notes in [('pickup',(660.,880.,1100.)), ('pickup_shield',(520.,780.,1040.)), ('pickup_rapid',(880.,1100.,1320.,1760.)), ('near_miss',(420.,620.))]:
            samples=[]
            for freq in notes:
                for i in range(int(sr*.045)):
                    t=i/sr
                    env=min(1.,t/.004)*max(0.,1.-t/.045)
                    samples.append(.19*math.sin(math.tau*freq*t)*env)
            self.sounds[name]=pygame.mixer.Sound(file=io.BytesIO(_build_stereo_wav(samples,samples,sr)))

        # Distinct, original descending electric pulse with tapered envelope.
        l_buf,r_buf=[],[]
        for i in range(int(sr*.34)):
            t=i/sr; env=min(1.,t/.008)*max(0.,1-t/.34)**1.8
            phase=math.tau*(760*t-780*t*t)
            signal=(math.sin(phase)+.35*math.sin(phase*2.7+2*math.sin(90*t)))*env*.23
            l_buf.append(signal);r_buf.append(signal*.92+.035*math.sin(phase*1.8)*env)
        self.sounds['pickup_emp']=pygame.mixer.Sound(file=io.BytesIO(_build_stereo_wav(l_buf,r_buf,sr)))

    def set_volumes(self, values):
        self.volumes = normalize_volumes(values)

    def set_enabled(self, enabled):
        self.enabled = bool(enabled) and self.ready
        if self.ready and not self.enabled:
            pygame.mixer.stop()
            self.track = None
            self.thrust = 0.0
            self.alarm_wait = 0.0

    def _loop(self, name):
        if name not in self.loops:
            data = turbine(name == 'engine_high') if name.startswith('engine_') else soundtrack(name)
            self.loops[name] = pygame.mixer.Sound(file=io.BytesIO(data))
        return self.loops[name]

    def prepare_loops(self):
        # Generate once at startup, never on the render/simulation hot path.
        if self.ready:
            try:
                for name in ('title','combat','reactor','escape','engine_low','engine_high'):
                    self._loop(name)
                self.loops_ready = True
            except pygame.error:
                # Keep transient SFX available if a mixer cannot load continuous beds.
                self.loops_ready = False

    def update(self, sim, paused, dt, radio_busy=False):
        if not self.ready or not self.enabled:
            return
        speeds=[p.vx for p in sim.players if p.alive and not p.escaped]
        track,thrust=audio_scene(sim.phase.value,paused,speeds,sim.MAX_SPEED_X)
        music_gain=self.volumes['music']/100*.52*(.38 if radio_busy else 1.)
        engine_gain=self.volumes['engine']/100*.60*(.45 if radio_busy else 1.)
        if self.volumes['music']==0 or not self.loops_ready: track=None
        if track != self.track:
            self.music_channel.stop(); self.track=track
            if track is not None:
                self.music_channel.set_volume(music_gain)
                self.music_channel.play(self._loop(track), loops=-1, fade_ms=160)
        self.music_channel.set_volume(music_gain)
        active=self.loops_ready and not paused and bool(speeds) and sim.phase.value in ('PLAYING','SELF_DESTRUCT') and engine_gain>0
        self.thrust+=(thrust-self.thrust)*min(1.,max(0.,dt)*9)
        for ch,name,gain in zip(self.engines,('engine_low','engine_high'),(.30+.40*(1-self.thrust),self.thrust*.9)):
            if active:
                if not ch.get_busy(): ch.play(self._loop(name),loops=-1,fade_ms=100)
                ch.set_volume(engine_gain*gain)
            else: ch.stop()
        if paused or sim.phase.value!='SELF_DESTRUCT' or not self.volumes['effects']:
            self.alarm_channel.stop(); self.alarm_wait=0.0
        else:
            self.alarm_wait-=max(0.,dt)
            if self.alarm_wait<=0 and not self.alarm_channel.get_busy():
                self.alarm_channel.play(self.sounds['alarm'])
                self.alarm_wait=.55 if sim.destruct_timer<1.8 else .88
            self.alarm_channel.set_volume(self.volumes['effects']/100*.48*(.6 if radio_busy else 1.))

    def play(self, name: str) -> None:
        if not self.enabled or not self.ready or name=='alarm': return
        snd=self.sounds.get(name)
        if snd is not None and self.volumes['effects']:
            gain={'laser':.65,'boom_small':.83,'boom_large':.84,'player_death':.88,'escape_ok':.55,'stage_clear':.84}.get(name,.8)
            snd.set_volume(self.volumes['effects']/100*gain)
            snd.play()

    def toggle_mute(self) -> bool:
        self.set_enabled(not self.enabled)
        return self.enabled
