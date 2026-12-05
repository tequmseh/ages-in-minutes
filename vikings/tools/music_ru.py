"""Куски музыки глав из трёх треков (music_ru_plan.json) → music_ru/NN.wav; начало куска притянуто к ближайшей доле (music_ru/beats.json)."""
import json, os, subprocess
V = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); M = f"{V}/music_ru"
TRK = {"A": "A_Edge_of_the_World", "B": "B_Dragon_Ships", "C": "C_Silver_and_Kings"}
P = json.load(open(f"{V}/music_ru_plan.json")); B = json.load(open(f"{M}/beats.json")); VO = json.load(open(f"{V}/vo_measure_ru.json"))
def vdur(n): return next(x["dur"] for x in VO if x["f"] == f"vo{n:02d}.wav")
use = {}
for n in range(1, 13):
    k, off = P[str(n)]; t = TRK[k]; L = vdur(n) + 3.5 + 0.3; T = B[t]["dur"]
    if off is None: off = T - L
    else: off = min(B[t]["beats"], key=lambda b: abs(b - off)) if off > 0 else 0.0
    assert off >= 0 and off + L <= T + 0.05, (n, off, L, T)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{off:.3f}", "-t", f"{L:.3f}", "-i", f"{M}/{t}.wav", "-ar", "48000", f"{M}/{n:02d}.wav"], check=True)
    use[n] = (k, round(off, 1), round(off + L, 1)); print(n, k, round(off, 1), "-", round(off + L, 1))
for n, (k, a, b) in use.items():
    for m, (k2, a2, b2) in use.items():
        if m > n and k == k2 and min(b, b2) - max(a, a2) > 0: print(f"  повтор: гл.{n} и гл.{m}, трек {k}, {max(a, a2)}–{min(b, b2)} с (через {m - n} гл.)")
