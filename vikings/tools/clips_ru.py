"""Окна роликов под русскую озвучку и проверка длины файлов. Пишет ../clips_ru.json, печатает таблицу.
Ролик можно замедлить не больше чем на 10 % (скорость 0,90)."""
import json, os, re, subprocess, sys
V = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, f"{V}/tools")
from tmap_ru import fwd
L = json.load(open(f"{V}/layout_clips.json"))["clips"]
src = open(f"{V}/film/chapters.py").read()
PART = eval(re.search(r"^PART = (\{.*?\})\n", src, re.S | re.M).group(1))
def dur(n): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{V}/rec/{n}.mp4"]))
OUT = []; rows = []; ADJ = {}; SC = json.load(open(f"{V}/film/scenes.json"))
for n, c in L.items():
    for u in c["use"]:
        ch, a, b = u[0], u[1], u[2]
        f, ss = PART.get((n, ch, a), (n, 0.0))
        if ch == 0 and n == "R04": f = "R04"
        ra, rb = round(fwd(ch, a), 2), round(fwd(ch, b), 2); need = rb - ra; have = dur(f) - ss
        sp = min(1.0, have / need); ok = sp >= 0.90 - 1e-6; fix = ""
        if not ok and ch == 0: fix = "cold open: the clip before it runs longer, this one starts later"
        elif not ok:
            cut = need - have / 0.90 + 0.05; aft = [x for x, c_, s0, s1 in SC if c_ == ch and abs(s0 - b) < 1.0]; bef = [x for x, c_, s0, s1 in SC if c_ == ch and abs(s1 - a) < 1.0]
            if aft: ADJ.setdefault(aft[0], {})["start"] = round(rb - cut, 2); fix = f"end {rb:.2f} -> {rb - cut:.2f}, map {aft[0]} starts {cut:.2f} s earlier (first frame held)"; rb = round(rb - cut, 2)
            else: ADJ.setdefault(bef[0], {})["end"] = round(ra + cut, 2); fix = f"start {ra:.2f} -> {ra + cut:.2f}, map {bef[0]} ends {cut:.2f} s later (last frame held)"; ra = round(ra + cut, 2)
            sp = 0.90
        OUT.append(dict(clip=n, file=f, ch=ch, en=[a, b], ru=[ra, rb], start=ss, speed=round(max(sp, 0.90), 3), ok=ok, fix=fix, people=c.get("people")))
        rows.append((n, f, ch, f"{a:.1f}–{b:.1f}", f"{ra:.1f}–{rb:.1f}", round(b - a, 1), round(need, 1), round(have, 1), round(sp, 3), "ok" if sp >= 0.999 else ("slow" if ok else f"SHORT {need*0.9-have:.1f}s")))
json.dump({"clips": OUT, "scene_adjust_ru": ADJ}, open(f"{V}/clips_ru.json", "w"), indent=1, ensure_ascii=False)
for r in rows: print(*r, sep="\t")
en = sum(o["en"][1] - o["en"][0] for o in OUT); ru = sum(o["ru"][1] - o["ru"][0] for o in OUT)
print("files", len({o["file"] for o in OUT}), "shows", len(OUT), "sec EN", round(en, 1), "RU", round(ru, 1))
