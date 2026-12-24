import importlib.util
import io
import os
import unittest
import wave

HAS_NUMPY = importlib.util.find_spec("numpy") is not None
if HAS_NUMPY:
    import numpy as np
    from narrator import VOICE_ID, load_engine, narrate, narrator_voices, raise_pitch


class FakeEngine:
    def create(self, text, voice, speed, lang):
        self.voice = voice
        return np.sin(np.arange(24000) * 2 * np.pi * 200 / 24000), 24000


@unittest.skipUnless(HAS_NUMPY, "numpy unavailable")
class NarratorTests(unittest.TestCase):
    def request(self, **changes):
        return {"scene_id": "scene-01", "text": "Roots absorb water.", "language": "en",
                "voice_id": VOICE_ID, "request_sha256": "a" * 64, **changes}

    def test_pitch_rises(self):
        tone = FakeEngine().create("", "", 1, "")[0]
        out = raise_pitch(tone, 1.18)
        peak = np.argmax(np.abs(np.fft.rfft(out))) * 24000 / len(out)
        self.assertAlmostEqual(peak, 236, delta=2)

    def test_wav_fits_the_existing_player(self):
        from audio_embed import embed_audio
        request = self.request()
        data, report = narrate(request, FakeEngine())
        self.assertEqual(report["review_status"], "pending")
        html, assets = embed_audio(request, data, {"review_status": "approved", "audio_sha256": report["sha256"],
                                                   "request_sha256": report["request_sha256"]})
        self.assertIn("<audio", html)
        self.assertEqual(list(assets.values()), [data])

    def test_only_shosho_and_only_english(self):
        self.assertEqual({v["id"] for v in narrator_voices().values()}, {VOICE_ID})
        for changes in ({"language": "ar"}, {"voice_id": "other"}):
            with self.assertRaises(ValueError):
                narrate(self.request(**changes), FakeEngine())

    @unittest.skipUnless(os.environ.get("EDUCRAFT_VOICE_MODELS"), "voice models not downloaded")
    def test_real_voice(self):
        data, report = narrate(self.request(), load_engine())
        with wave.open(io.BytesIO(data)) as audio:
            self.assertGreater(audio.getnframes() / audio.getframerate(), 0.8)
