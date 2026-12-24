import hashlib
import io
import unittest
import wave
from audio_embed import embed_audio

class AudioEmbedTests(unittest.TestCase):
    def setUp(self):
        buf = io.BytesIO()
        with wave.open(buf,"wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(8000)
            w.writeframes(b"\x00\x00"*800)
        self.data = buf.getvalue()
        self.request = {"scene_id":"scene-01","language":"en","text":"Roots & water","request_sha256":"a"*64}
        self.review = {"review_status":"approved","audio_sha256":hashlib.sha256(self.data).hexdigest(),"request_sha256":"a"*64}

    def test_local_asset(self):
        html, assets = embed_audio(self.request,self.data,self.review)
        path = next(iter(assets))
        self.assertIn(path,html)
        self.assertEqual(assets[path],self.data)
        self.assertIn("Roots &amp; water",html)
        self.assertNotIn("autoplay",html)

    def test_changed_audio(self):
        with self.assertRaises(PermissionError):
            embed_audio(self.request,self.data+b"x",self.review)

    def test_pending_review(self):
        self.review["review_status"]="pending"
        with self.assertRaises(PermissionError):
            embed_audio(self.request,self.data,self.review)

    def test_invalid_scene(self):
        self.request["scene_id"]="../escape"
        with self.assertRaises(ValueError):
            embed_audio(self.request,self.data,self.review)

    def test_arabic_label(self):
        self.request["language"]="ar"
        html,_=embed_audio(self.request,self.data,self.review)
        self.assertIn("استمع إلى المشهد",html)
