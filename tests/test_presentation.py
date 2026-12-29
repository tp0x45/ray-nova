"""Headless tests for procedural geometry and audio assets; optional SDL mixer smoke."""
import io
import math
import os
import unittest
import wave
from array import array
from pathlib import Path
from types import SimpleNamespace
from music import soundtrack, turbine, normalize_volumes, DEFAULT_VOLUMES, audio_scene
from deck_art import panel_geometry, visible_bays
from loader import load_level
from config import DECK_TOP_Y, DECK_BOTTOM_Y

ROOT=Path(__file__).resolve().parents[1]

class PresentationTests(unittest.TestCase):
    def test_settings_backward_compatibility(self):
        self.assertEqual(normalize_volumes(None),DEFAULT_VOLUMES)
        self.assertEqual(normalize_volumes({'music':-10,'engine':120,'radio':'bad'}),{'music':0,'effects':80,'engine':100,'radio':85})

    def test_scene_logic(self):
        self.assertEqual(audio_scene('TITLE',False,[],650),('title',0))
        self.assertEqual(audio_scene('PLAYING',False,[325,-650],650),('combat',1))
        self.assertEqual(audio_scene('SELF_DESTRUCT',False,[100],650),('escape',.55))
        self.assertEqual(audio_scene('REACTOR_MINIGAME',False,[650],650),('reactor',0))
        self.assertEqual(audio_scene('PLAYING',True,[650],650),(None,0))
        self.assertEqual(audio_scene('STAGE_CLEAR',False,[650],650),(None,0))

    def test_audio_wav(self):
        all_data=[soundtrack(k) for k in ('title','combat','reactor','escape')]+[turbine(False),turbine(True)]
        self.assertEqual(len(set(all_data)),6)
        for data in all_data:
            with wave.open(io.BytesIO(data),'rb') as f:
                self.assertEqual((f.getnchannels(),f.getsampwidth(),f.getframerate()),(2,2,44100))
                self.assertGreaterEqual(f.getnframes(),44100)
                pcm=array('h',f.readframes(f.getnframes()))
                self.assertGreater(max(pcm),1000);self.assertLess(max(map(abs,pcm)),30000)
        for data in all_data[:4]:
            with wave.open(io.BytesIO(data),'rb') as f:
                self.assertEqual(f.readframes(1),b'\0'*4)
                f.setpos(f.getnframes()-1);self.assertEqual(f.readframes(1),b'\0'*4)

    def test_deck_geometry_bounded_and_distinct(self):
        geometries=[]
        for path in sorted((ROOT/'levels').glob('*.json')):
            lv=load_level(path);t=lv.theme
            geom=panel_geometry(lv.sector,0,t['deck_primary'],t['deck_trim'],t['deck_secondary'],t['accent'])
            self.assertIs(geom,panel_geometry(lv.sector,0,t['deck_primary'],t['deck_trim'],t['deck_secondary'],t['accent']))
            geometries.append(geom)
            for color,pts in geom:
                self.assertTrue(all(0<=v<=255 for v in color))
                self.assertTrue(all(0<=x<=160 and DECK_TOP_Y<=y<=DECK_BOTTOM_Y for x,y in pts))
            for camera in (-600,0,3000,lv.deck_length-600,lv.deck_length+60):
                bays=list(visible_bays(camera,1280,lv.deck_length))
                self.assertTrue(all(0<=i and (i+1)*160<=lv.deck_length for i in bays))
                self.assertLessEqual(len(bays),12)
        self.assertEqual(len(set(geometries)),8)

os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
try: import pygame
except ImportError: pygame=None

@unittest.skipIf(pygame is None,'pygame-ce unavailable')
class AudioMixerTests(unittest.TestCase):
    def test_reserved_loops_and_mute(self):
        from sound import SoundEngine
        from simulation import GamePhase
        pygame.mixer.init(frequency=44100,size=-16,channels=2,buffer=512)
        try:
            snd=SoundEngine();self.assertTrue(snd.ready);snd.prepare_loops()
            sim=SimpleNamespace(phase=GamePhase.PLAYING,players=[SimpleNamespace(alive=True,escaped=False,vx=650)],MAX_SPEED_X=650,destruct_timer=4.)
            snd.update(sim,False,.016)
            self.assertEqual(snd.track,'combat');self.assertTrue(snd.music_channel.get_busy())
            self.assertTrue(all(c.get_busy() for c in snd.engines))
            sim.phase=GamePhase.SELF_DESTRUCT;snd.update(sim,False,.016)
            self.assertEqual(snd.track,'escape');self.assertTrue(snd.alarm_channel.get_busy())
            snd.update(sim,True,.016);self.assertIsNone(snd.track);self.assertFalse(any(c.get_busy() for c in snd.engines))
            snd.set_enabled(False);self.assertFalse(snd.music_channel.get_busy())
        finally: pygame.mixer.quit()
