"""Speech via the Ses Stüdyosu, against a stand-in studio. Run: python3 tests/test_speech_studio.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import speech_standin as standins

server, url = standins.start()
os.environ["SPEECH_SERVICE_URL"] = url
import app
a, sr, w = app.synth_en("hello big world", "af_heart")
assert sr == 24000 and len(a) > 1000 and a.dtype.kind == "f", (sr, a.dtype)
assert [x["text"] for x in w] == ["hello", "big", "world"]
path, body = standins.Studios.seen[-1]
assert body["voice"] == "kokoro:af_heart" and body["language"] == "en"
a, sr, w = app.synth_tr("merhaba dünya")
assert "voice" not in standins.Studios.seen[-1][1] and standins.Studios.seen[-1][1]["language"] == "tr"
standins.Studios.fail = (503, "engine_unavailable", "kokoro down")
try: app.synth_en("x"); raise SystemExit("no error")
except app.SpeechError as e: assert "kokoro down" in str(e)
server.shutdown()
app.SPEECH_URL = "http://127.0.0.1:9"
try: app.synth_tr("x"); raise SystemExit("no error")
except app.SpeechError as e: assert "çalışmıyor" in str(e)
print("lang-practice studio TTS ok")
