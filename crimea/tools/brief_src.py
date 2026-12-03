# Бриф реконструкций: окна и длины из layout.json (единственный источник), тексты из brief_data.py → ../brief.md
import json, math, os, sys
H = os.path.dirname(os.path.abspath(__file__)); E = os.path.dirname(H); sys.path.insert(0, H)
from brief_data import B
L = json.load(open(f'{E}/layout.json'))
W = {}
for k, v in L.items():
    for t0, t1, ty, i, tx in v['segs']:
        if ty == 'CLIP': W.setdefault(i, []).append((int(k), t0, t1))
f = lambda x: f"{x:.1f}".replace('.', ',')
assert set(W) == set(B), (set(W) ^ set(B))
o = ["# Бриф реконструкций R01–R19 — «Крымское ханство»\n",
     "Стартовые кадры — Nano Banana 2 (16:9, 2K; при референсах thinking high), движение — Grok Imagine Video. Длина файла = самое длинное окно + 1 с, вверх до целой секунды; окна — из раскладки. Повторные показы одного ролика берут разные куски.\n"]
for i in sorted(B):
    b = B[i]; ln = math.ceil(max(t1 - t0 for _, t0, t1 in W[i]) + 1)
    o.append(f"## {i}. {b['title']} — {ln} с\n")
    o.append("**Окна:** " + ' · '.join(f"гл. {k}: {f(t0)}–{f(t1)} ({f(t1-t0)} с)" for k, t0, t1 in W[i]) + "\n")
    o.append(f"**Проверка эпохи:** {b['epoch']}\n")
    o.append(f"**Референс:** {b['ref']}\n")
    o.append("**Стартовый кадр (Nano Banana 2, 16:9, 2K):**\n\n```\n" + b['img'] + "\n```\n")
    o.append(f"**Движение (Grok Imagine Video, {ln} с):**\n\n```\n" + b['mov'] + "\n```\n")
    o.append(f"**Кадр → движение:** {b['check']}\n")
open(f'{E}/brief.md', 'w').write('\n'.join(o))
print('ok', len(B), 'роликов;', sum(math.ceil(max(t1-t0 for _,t0,t1 in W[i])+1) for i in B), 'с генерации')
