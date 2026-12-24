import hashlib
import io
import shutil
import unittest
import wave
from tts_baseline import synthesize

class TTSBaselineTests(unittest.TestCase):
    def test_invalid_input(self):
        for text,language in [("","en"),("hello","xx"),("x"*5001,"en")]:
            with self.subTest(language=language):
                with self.assertRaises(ValueError):
                    synthesize(text,language)

    @unittest.skipUnless(shutil.which("espeak-ng"),"eSpeak NG unavailable")
    def test_bilingual_wav(self):
        for language,text in [("en","Roots absorb water."),("ar","تمتص الجذور الماء.")]:
            with self.subTest(language=language):
                data,report = synthesize(text,language)
                with wave.open(io.BytesIO(data),"rb") as audio:
                    self.assertGreater(audio.getnframes(),0)
                self.assertGreater(report["duration_seconds"],0)
                self.assertEqual(report["sha256"],hashlib.sha256(data).hexdigest())
                self.assertEqual(report["review_status"],"pending")
