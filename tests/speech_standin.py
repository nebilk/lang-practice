"""Stand-in studios served by the standard library (the real ones load models)."""
import base64
import io
import json
import math
import threading
import wave
from http.server import BaseHTTPRequestHandler, HTTPServer

SCRIPT = (
    "Denizci dalgalarda yüzer.\nKöpekbalığı ona yaklaşır.\nDenizci hızla kaçar.\n"
    "Uzakta bir fener parlar.\nDenizci kayaya tırmanır.\nSonunda güvende nefes alır."
)
ELEMENTS = {
    "characters": [{"role": "protagonist", "description": "stickman", "traits": [], "accessories": []}],
    "setting": "sea_storm", "actions": ["yüz", "kaç"], "objects": ["fener"], "animals": ["köpekbalık"],
    "conflict": "saldırı", "resolution": "kurtuluş", "emotional_beats": ["korku"],
}


def tone(seconds: float, rate: int = 24000) -> bytes:
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(rate)
        out.writeframes(b"".join(
            int(8000 * math.sin(2 * math.pi * 220 * i / rate)).to_bytes(2, "little", signed=True)
            for i in range(int(seconds * rate))
        ))
    return buffer.getvalue()


class Studios(BaseHTTPRequestHandler):
    seen = []          # (path, body) of every POST
    words = True       # does the speech engine give word timings?
    fail = None        # (status, code, message) to answer every POST with

    def log_message(self, *args):
        pass

    def _send(self, status, body):
        raw = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        self._send(200, {"status": "ok"}) if self.path == "/health" else self._send(404, {})

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        Studios.seen.append((self.path, body))
        if Studios.fail:
            status, code, message = Studios.fail
            return self._send(status, {"error": {"code": code, "message": message}})
        if self.path == "/v1/tasks/stickman_elements":
            return self._send(200, {"result": ELEMENTS, "task": "stickman_elements"})
        if self.path == "/v1/tasks/stickman_script":
            return self._send(200, {"result": {"script": SCRIPT}, "task": "stickman_script"})
        if self.path == "/v1/synthesize":
            count = len(body["text"].split())
            seconds = max(0.5, count * 0.3)
            words = [{"text": w, "start": round(i * 0.3, 3), "end": round(i * 0.3 + 0.25, 3)}
                     for i, w in enumerate(body["text"].split())] if Studios.words else None
            return self._send(200, {
                "audio_wav_base64": base64.b64encode(tone(seconds)).decode(), "duration_s": seconds,
                "sample_rate": 24000, "channels": 1, "voice": "test:v", "commercial_use": True, "words": words,
            })
        self._send(404, {"error": {"code": "not_found", "message": self.path}})


def start():
    """One server answering as both studios; returns (server, url)."""
    Studios.seen, Studios.words, Studios.fail = [], True, None
    server = HTTPServer(("127.0.0.1", 0), Studios)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, "http://127.0.0.1:%d" % server.server_port
