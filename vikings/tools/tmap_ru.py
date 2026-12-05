"""Пересчёт времени EN→RU для «Викингов».
Якоря: начало и конец каждого абзаца (абзацы сценариев 1:1), внутри абзаца — начала фраз, если число фраз совпадает.
Между якорями — линейно. fwd(ch, t_en) → t_ru, inv(ch, t_ru) → t_en.  Запуск без аргументов пишет ../timemap_ru.json и печатает сводку."""
import json, os, re, bisect
V = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def paras(path):
    t = open(path).read(); ch = {}
    for s in re.split(r"^### ", t, flags=re.M)[1:]:
        title, body = s.split("\n", 1); m = re.match(r"(\d+)\.", title); k = int(m.group(1)) if m else "o"
        ch[k] = [re.sub(r"\[[^\]]+\]\s*", "", p).strip() for p in body.strip().split("\n\n") if p.strip()]
    ch[12] += ch.pop("o"); return ch
def norm(s): return re.sub(r"\s+", " ", s.replace("́", "")).strip()
def group(rows, P):
    out = {}; pi = 0; pos = 0; Pn = [norm(p) for p in P]
    for r in rows:
        key = norm(r["text"])[:22]
        while Pn[pi].find(key, pos) < 0: pi += 1; pos = 0
        pos = Pn[pi].find(key, pos) + 1; out.setdefault(pi, []).append(r)
    return out
def build():
    TE = json.load(open(f"{V}/timing.json")); TR = json.load(open(f"{V}/timing_ru.json"))
    PE, PR = paras(f"{V}/script.md"), paras(f"{V}/script_ru.md"); M = {}
    for k in sorted(TE, key=int):
        c = int(k); assert len(PE[c]) == len(PR[c]), (c, len(PE[c]), len(PR[c]))
        ge, gr = group(TE[k]["rows"], PE[c]), group(TR[k]["rows"], PR[c]); A = [(0.0, 0.0)]
        for pi in range(len(PE[c])):
            e, r = ge.get(pi, []), gr.get(pi, [])
            if not e or not r: continue
            if len(e) == len(r): A += [(a["start"], b["start"]) for a, b in zip(e, r)]
            else: A.append((e[0]["start"], r[0]["start"]))
            A.append((e[-1]["end"], r[-1]["end"]))
        A.append((TE[k]["dur"], TR[k]["dur"]))
        B = []                                                   # strictly increasing in both axes
        for a, b in sorted(A):
            if not B or (a > B[-1][0] + 1e-3 and b > B[-1][1] + 1e-3): B.append((round(a, 3), round(b, 3)))
        M[f"{c:02d}"] = {"en": TE[k]["dur"], "ru": TR[k]["dur"], "anchors": B}
    json.dump(M, open(f"{V}/timemap_ru.json", "w"), indent=0); return M
_M = None
def _ax(ch):
    global _M
    if _M is None: _M = json.load(open(f"{V}/timemap_ru.json"))
    A = _M[f"{int(ch):02d}"]["anchors"]; return [a for a, b in A], [b for a, b in A]
def _interp(xs, ys, x):
    if x <= xs[0]: return ys[0] + (x - xs[0])
    if x >= xs[-1]: return ys[-1] + (x - xs[-1])
    i = bisect.bisect_right(xs, x) - 1; return ys[i] + (ys[i + 1] - ys[i]) * (x - xs[i]) / (xs[i + 1] - xs[i])
def fwd(ch, t): e, r = _ax(ch); return _interp(e, r, t)
def inv(ch, t): e, r = _ax(ch); return _interp(r, e, t)
if __name__ == "__main__":
    M = build()
    for k, v in M.items(): print(k, "anchors", len(v["anchors"]), "en", v["en"], "ru", v["ru"], "x", round(v["ru"] / v["en"], 3))
