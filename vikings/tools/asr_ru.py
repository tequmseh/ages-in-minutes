# Распознавание русской озвучки со словными таймкодами (faster-whisper small, CPU).
# Запуск: python3 tools/asr_ru.py vo_ru asr_ru   → asr_ru/<имя>.json для каждого vo_ru/*.wav
import sys, json, subprocess, numpy as np, os, glob
from faster_whisper import WhisperModel
vod, out = sys.argv[1:3]; m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=2)
for p in sorted(glob.glob(f"{vod}/*.wav")):
    o = f"{out}/{os.path.basename(p)[:-4]}.json"
    if os.path.exists(o): continue
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, dtype=np.float32)
    seg, _ = m.transcribe(a, language="ru", word_timestamps=True, vad_filter=False, beam_size=5, condition_on_previous_text=True)
    W = [{"w": w.word, "s": round(w.start, 3), "e": round(w.end, 3)} for s in seg for w in s.words]
    json.dump(W, open(o, "w"), ensure_ascii=False); print(os.path.basename(p), len(W), flush=True)
