"""Темп и сильные доли треков music_ru/*.wav → music_ru/beats.json (для привязки начала куска главы к такту)."""
import librosa, json, glob, os, numpy as np
R = {}
for f in sorted(glob.glob(os.path.join(os.path.dirname(__file__), "..", "music_ru", "*.wav"))):
    y, sr = librosa.load(f, sr=22050, mono=True)
    tempo, bt = librosa.beat.beat_track(y=y, sr=sr, units="time")
    rms = librosa.feature.rms(y=y, hop_length=2205)[0]; db = 20 * np.log10(rms + 1e-9)
    R[os.path.basename(f)[:-4]] = dict(tempo=float(np.atleast_1d(tempo)[0]), beats=[round(float(b), 3) for b in bt], dur=len(y) / sr,
                                     loud_10s=[round(float(db[i:i + 100].mean()), 1) for i in range(0, len(db), 100)])
json.dump(R, open(os.path.join(os.path.dirname(__file__), "..", "music_ru", "beats.json"), "w"))
for k, v in R.items(): print(k, round(v["tempo"], 1), round(v["dur"], 1), v["loud_10s"])
