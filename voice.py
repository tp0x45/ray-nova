"""Tactical Commander Radio Comms synthesizer & WAV processor for Ray Nova."""

from dataclasses import dataclass
import io
import math
from pathlib import Path
import random
import shutil
import struct
import subprocess
import sys
import tempfile
import wave
import pygame


@dataclass(frozen=True)
class RadioCallout:
    key: str
    spoken: str
    hud_text: str


CALLOUT_VARIANTS: dict[str, list[RadioCallout]] = {
    "launch": [
        RadioCallout(key="launch_0", spoken="Ray One, cleared hot.", hud_text="RAY ONE — CLEARED HOT."),
        RadioCallout(key="launch_1", spoken="Engage target deck.", hud_text="ENGAGE TARGET DECK."),
    ],
    "bogeys": [
        RadioCallout(key="bogeys_0", spoken="Bogeys inbound!", hud_text="BOGEYS INBOUND!"),
        RadioCallout(key="bogeys_1", spoken="Scouts incoming!", hud_text="SCOUTS INCOMING!"),
    ],
    "bandits": [
        RadioCallout(key="bandits_0", spoken="Bandits incoming!", hud_text="BANDITS INCOMING!"),
        RadioCallout(key="bandits_1", spoken="Interceptors ahead!", hud_text="INTERCEPTORS AHEAD!"),
    ],
    "drones": [
        RadioCallout(key="drones_0", spoken="Drones inbound!", hud_text="DRONES INBOUND!"),
        RadioCallout(key="drones_1", spoken="Armored drones ahead!", hud_text="ARMORED DRONES AHEAD!"),
    ],
    "mine": [
        RadioCallout(key="mine_0", spoken="Mine deployed!", hud_text="MINE DEPLOYED!"),
        RadioCallout(key="mine_1", spoken="Homing mine!", hud_text="HOMING MINE!"),
    ],
    "shield_low": [
        RadioCallout(key="shield_low_0", spoken="Shields critical!", hud_text="SHIELDS CRITICAL!"),
        RadioCallout(key="shield_low_1", spoken="Hull critical!", hud_text="HULL CRITICAL!"),
    ],
    "last_ray": [
        RadioCallout(key="last_ray_0", spoken="Last Ray! Fly smart!", hud_text="LAST RAY — FLY SMART!"),
        RadioCallout(key="last_ray_1", spoken="Final reserve craft!", hud_text="FINAL RESERVE CRAFT!"),
    ],
    "land": [
        RadioCallout(key="land_0", spoken="Runway clear! Land now!", hud_text="RUNWAY CLEAR — LAND NOW!"),
        RadioCallout(key="land_1", spoken="Cleared to land!", hud_text="CLEARED TO LAND!"),
    ],
    "touchdown": [
        RadioCallout(key="touchdown_0", spoken="Touchdown. Sync the reactor.", hud_text="TOUCHDOWN — SYNC THE REACTOR."),
    ],
    "reactor_blown": [
        RadioCallout(key="reactor_blown_0", spoken="Core overload! Punch out!", hud_text="CORE OVERLOAD — PUNCH OUT!"),
        RadioCallout(key="reactor_blown_1", spoken="Reactor critical! Clear the deck!", hud_text="REACTOR CRITICAL — CLEAR THE DECK!"),
    ],
}


def _find_assets_dir() -> Path:
    if getattr(sys, "_MEIPASS", None):
        bundled = Path(sys._MEIPASS) / "assets"
        if bundled.is_dir():
            return bundled
    return Path(__file__).resolve().parent / "assets"


def _resample_linear(samples: list[float], src_rate: int, dst_rate: int = 44100) -> list[float]:
    if src_rate == dst_rate or len(samples) < 2:
        return samples
    ratio = src_rate / float(dst_rate)
    out_len = int(len(samples) / ratio)
    out: list[float] = []
    for i in range(out_len):
        pos = i * ratio
        idx = int(pos)
        frac = pos - idx
        if idx + 1 < len(samples):
            out.append(samples[idx] * (1.0 - frac) + samples[idx + 1] * frac)
        else:
            out.append(samples[idx])
    return out


def _apply_commander_radio_fx(
    mono_samples: list[float],
    sample_rate: int = 22050,
    pitch_factor: float = 0.87,
) -> bytes:
    """Crisp, fast military radio pass-band (260Hz-4800Hz) with clear consonant articulation."""
    target_sr = 44100
    effective_src_rate = max(8000, int(sample_rate * pitch_factor))
    samples = _resample_linear(mono_samples, effective_src_rate, target_sr)
    rng = random.Random(9001)

    dt = 1.0 / target_sr
    rc_hp = 1.0 / (2.0 * math.pi * 260.0)
    alpha_hp = rc_hp / (rc_hp + dt)

    rc_lp = 1.0 / (2.0 * math.pi * 4800.0)
    alpha_lp = dt / (rc_lp + dt)

    filtered: list[float] = []
    prev_x = 0.0
    prev_hp = 0.0
    prev_lp = 0.0
    for x in samples:
        hp = alpha_hp * (prev_hp + x - prev_x)
        prev_x = x
        prev_hp = hp
        lp = prev_lp + alpha_lp * (hp - prev_lp)
        prev_lp = lp
        filtered.append(lp)

    peak = max((abs(v) for v in filtered), default=1e-6)
    gain = 0.80 / max(peak, 1e-6)
    voiced = [
        math.tanh(v * gain * 1.08) * 0.82 + rng.uniform(-0.003, 0.003)
        for v in filtered
    ]

    squelch_len = int(target_sr * 0.022)
    pre_squelch = [
        rng.uniform(-0.12, 0.12) * math.sin(math.pi * (i / squelch_len))
        for i in range(squelch_len)
    ]
    post_squelch = [
        rng.uniform(-0.09, 0.09) * math.exp(-i / (squelch_len * 0.35))
        for i in range(squelch_len)
    ]

    full = pre_squelch + voiced + post_squelch
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(target_sr)
        frames = bytearray()
        for s in full:
            val = max(-32000, min(32000, int(s * 32000)))
            frames.extend(struct.pack("<hh", val, val))
        wf.writeframes(bytes(frames))
    return buf.getvalue()


def _synthesize_clean_chime_cadence(text: str, sample_rate: int = 22050) -> bytes:
    """Clean tactical comms tone-cadence fallback when no TTS binary is installed."""
    words = [w for w in text.split() if w]
    samples: list[float] = []
    phase = 0.0
    for idx, word in enumerate(words):
        dur = min(0.11, 0.055 + len(word) * 0.006)
        n = int(sample_rate * dur)
        freq = 480.0 + (idx % 3) * 85.0 + (95.0 if "!" in word else 0.0)
        for i in range(n):
            t = i / n
            env = math.sin(math.pi * t) ** 0.8
            phase += math.tau * freq / sample_rate
            sig = (math.sin(phase) * 0.75 + math.sin(phase * 1.5) * 0.25) * env * 0.55
            samples.append(sig)
        samples.extend([0.0] * int(sample_rate * 0.028))
    return _apply_commander_radio_fx(samples, sample_rate, pitch_factor=1.0)


def _generate_via_tts(text: str) -> bytes | None:
    """Generate crisp, snappy speech via pico2wave or espeak-ng."""
    pico_bin = shutil.which("pico2wave")
    espeak_bin = shutil.which("espeak-ng") or shutil.which("espeak")
    if not pico_bin and not espeak_bin:
        return None

    tmp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp_path = Path(tmp.name)

        if pico_bin:
            cmd = [pico_bin, "-l", "en-US", "-w", str(tmp_path), text]
            pitch_factor = 0.87
        else:
            cmd = [espeak_bin, "-s", "178", "-p", "28", "-a", "135", "-v", "en-us+m1", "-w", str(tmp_path), text]
            pitch_factor = 0.96

        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=4)
        with wave.open(str(tmp_path), "rb") as wf:
            sr = wf.getframerate()
            n_channels = wf.getnchannels()
            raw = wf.readframes(wf.getnframes())

        total_samples = len(raw) // 2
        unpacked = struct.unpack(f"<{total_samples}h", raw)
        mono = [unpacked[i] / 32768.0 for i in range(0, total_samples, n_channels)]
        return _apply_commander_radio_fx(mono, sr, pitch_factor=pitch_factor)
    except Exception:
        return None
    finally:
        if tmp_path is not None:
            tmp_path.unlink(missing_ok=True)


def bake_voice_assets(assets_dir: Path | None = None) -> dict[str, Path]:
    """Pre-generate all radio WAV variants into assets/voices/ for bundling."""
    target_dir = (assets_dir or _find_assets_dir()) / "voices"
    target_dir.mkdir(parents=True, exist_ok=True)
    generated: dict[str, Path] = {}

    for group_key, variants in CALLOUT_VARIANTS.items():
        for variant in variants:
            out_path = target_dir / f"{variant.key}.wav"
            wav_bytes = _generate_via_tts(variant.spoken)
            if wav_bytes is None:
                wav_bytes = _synthesize_clean_chime_cadence(variant.spoken)
            out_path.write_bytes(wav_bytes)
            generated[variant.key] = out_path
    return generated


class RadioComms:
    def __init__(self) -> None:
        self.enabled = True
        self.volume = .85
        self.clips: dict[str, pygame.mixer.Sound] = {}
        self.channel: pygame.mixer.Channel | None = None
        self.rng = random.Random()
        self.last_variant: dict[str, str] = {}
        try:
            if pygame.mixer.get_init():
                self.channel = pygame.mixer.Channel(4)
                self._load_or_build_clips()
        except pygame.error:
            self.enabled = False

    def _load_or_build_clips(self) -> None:
        voices_dir = _find_assets_dir() / "voices"
        for variants in CALLOUT_VARIANTS.values():
            for variant in variants:
                wav_file = voices_dir / f"{variant.key}.wav"
                if wav_file.exists():
                    self.clips[variant.key] = pygame.mixer.Sound(str(wav_file))
                else:
                    wav_bytes = _generate_via_tts(variant.spoken)
                    if wav_bytes is None:
                        wav_bytes = _synthesize_clean_chime_cadence(variant.spoken)
                    self.clips[variant.key] = pygame.mixer.Sound(file=io.BytesIO(wav_bytes))

    def transmit(self, group_key: str, audio_enabled: bool) -> str | None:
        variants = CALLOUT_VARIANTS.get(group_key)
        if not variants:
            return None

        # Never interrupt a currently speaking radio clip unless it's a critical priority event
        priority_keys = {"last_ray", "land", "touchdown", "reactor_blown"}
        if self.channel is not None and self.channel.get_busy() and group_key not in priority_keys:
            return None

        last_k = self.last_variant.get(group_key)
        choices = [v for v in variants if v.key != last_k] if len(variants) > 1 else variants
        chosen = self.rng.choice(choices)
        self.last_variant[group_key] = chosen.key

        if self.enabled and audio_enabled:
            snd = self.clips.get(chosen.key)
            if snd is not None:
                if self.channel is not None:
                    self.channel.play(snd)
                    self.channel.set_volume(self.volume)
                else:
                    snd.play()
        return chosen.hud_text


if __name__ == "__main__":
    paths = bake_voice_assets()
    print(f"Baked {len(paths)} snappy commander radio voice clips into assets/voices/")
