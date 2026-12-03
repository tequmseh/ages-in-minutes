# Пересчёт времени EN→RU по timemap_ru.json (кусочно-линейно между якорями фраз): fwd(ch, t_en) → t_ru, inv(ch, t_ru) → t_en.
import json, os, bisect
_M = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "timemap_ru.json")))
def _interp(xs, ys, x):
    if x <= xs[0]: return ys[0] + (x - xs[0])
    if x >= xs[-1]: return ys[-1] + (x - xs[-1])
    i = bisect.bisect_right(xs, x) - 1; return ys[i] + (ys[i + 1] - ys[i]) * (x - xs[i]) / (xs[i + 1] - xs[i])
def _ax(ch): A = _M[f"{int(ch):02d}"]["anchors"]; return [a for a, b in A], [b for a, b in A]
def fwd(ch, t): e, r = _ax(ch); return _interp(e, r, t)
def inv(ch, t): e, r = _ax(ch); return _interp(r, e, t)
def dur(ch): return _M[f"{int(ch):02d}"]["ru"]
