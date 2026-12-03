# Распознавание русской озвучки со словными таймкодами: python3 crimea/tools/asr_ru.py crimea/vo_ru crimea/asr_ru
import sys, json, subprocess, numpy as np, os
from faster_whisper import WhisperModel
vod, out = sys.argv[1:3]; m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=2)
for k in range(13):
    o = f"{out}/ru{k:02d}.json"
    if os.path.exists(o): continue
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{vod}/vo{k:02d}.wav", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, dtype=np.float32)
    seg, _ = m.transcribe(a, language="ru", word_timestamps=True, vad_filter=False, beam_size=5, condition_on_previous_text=True)
    W = [{"w": w.word, "s": round(w.start, 3), "e": round(w.end, 3)} for s in seg for w in s.words]
    json.dump(W, open(o, "w"), ensure_ascii=False); print(k, len(W), flush=True)
