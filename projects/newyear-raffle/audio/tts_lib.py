"""Обёртки: TTS через инструмент OpenMontage elevenlabs_tts, STT (scribe) для проверки произношения и таймкодов."""
import json, os, subprocess, urllib.error, urllib.request, uuid
from pathlib import Path
from tools.tool_registry import registry
registry.discover(); _tts = registry.get("elevenlabs_tts")
def tts(text, voice, lang, out, stability=.3, seed=7, prev=None, nxt=None):
    r = dict(text=text, voice_id=voice, model_id="eleven_v4", language_code=lang, stability=stability, similarity_boost=.8, seed=seed, output_path=str(out))
    if prev: r["previous_text"] = prev[-100:]
    if nxt: r["next_text"] = nxt[:100]
    x = _tts.execute(r)
    if not x.success: raise SystemExit(f"{out}: {x.error}")
def stt(path, lang):
    b = uuid.uuid4().hex; body = b""
    for k, v in dict(model_id="scribe_v1", language_code=lang, timestamps_granularity="word").items():
        body += f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    body += f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="a.mp3"\r\nContent-Type: audio/mpeg\r\n\r\n'.encode() + Path(path).read_bytes() + f"\r\n--{b}--\r\n".encode()
    q = urllib.request.Request("https://api.elevenlabs.io/v1/speech-to-text", data=body, headers={"xi-api-key": os.environ["ELEVENLABS_API_KEY"], "Content-Type": f"multipart/form-data; boundary={b}"})
    try: return json.load(urllib.request.urlopen(q, timeout=90))
    except urllib.error.HTTPError as e: return {"text": f"STT {e.code}: " + e.read().decode()[:160], "words": []}
