#!/usr/bin/env python3
"""Озвучка реплик из cues.json, у которых ещё нет файла (или --force <id>).
Запуск из корня репозитория OpenMontage:
  python3 projects/<id>/assets/audio/make_voice.py projects/<id>/assets/audio/cues.json [--force E2]
Использует инструмент OpenMontage elevenlabs_tts (ключ ELEVENLABS_API_KEY). Соседние реплики идут
как контекст (previous_text / next_text), чтобы интонация совпадала. Тишина по краям обрезается."""
import json, subprocess, sys
from pathlib import Path
from tools.tool_registry import registry
def post(mp3, wav, ln, v):
    """Обрезка тишины с запасом: голос в конце затухает сам, без обрыва (порог -55 дБ, хвост 0.18 с, плавный fade)."""
    tempo = ln.get('atempo', v.get('atempo', 1.0))
    af = ("silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.03,"
          "areverse,silenceremove=start_periods=1:start_threshold=-55dB:start_silence=0.18,afade=t=in:d=0.12,areverse,"
          f"afade=t=in:d=0.02,atempo={tempo},apad=pad_dur=0.05")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(mp3), "-af", af, "-ar", "44100", "-ac", "1", str(wav)], check=True)
cfg_path = Path(sys.argv[1]); base = cfg_path.parent
REPOST = "--repost" in sys.argv
force = set(a for a in sys.argv[sys.argv.index("--force")+1:] if not a.startswith("--")) if "--force" in sys.argv else set()
cfg = json.load(open(cfg_path)); v = cfg["voice"]
registry.discover(); tts = registry.get("elevenlabs_tts")
lines = cfg["lines"]
for i, ln in enumerate(lines):
    wav = base / ln["file"]
    if REPOST and wav.with_suffix(".mp3").exists() and ln["id"] not in force:
        post(wav.with_suffix(".mp3"), wav, ln, v); continue
    if wav.exists() and ln["id"] not in force:
        continue
    mp3 = wav.with_suffix(".mp3")
    req = {"text": ln["text"], "voice_id": v["voice_id"], "model_id": v["model_id"], "language_code": ln.get("language_code", v["language_code"]),
           "stability": ln.get("stability", v["stability"]), "similarity_boost": v["similarity_boost"], "seed": ln.get("seed", v["seed"]), "output_path": str(mp3)}
    if i > 0: req["previous_text"] = lines[i-1]["text"][-100:]
    if i + 1 < len(lines): req["next_text"] = lines[i+1]["text"][:100]
    r = tts.execute(req)
    if not r.success:
        sys.exit(f"{ln['id']}: {r.error}")
    post(mp3, wav, ln, v)
    dur = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(wav)], capture_output=True, text=True).stdout.strip()
    print(f"{ln['id']}: {wav} ({dur} s) — проверьте, что start + длительность не наезжает на следующую реплику")
