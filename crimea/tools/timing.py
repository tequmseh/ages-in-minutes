# Фразовая разметка русской озвучки Крыма по распознаванию (asr_ru/ruNN.json) и тексту script_ru.md.
# Выход: timing.json = {глава: [[t0, t1, фраза], ...]}; t0 — середина паузы перед фразой.
# Функция at(ch, i, words=None) — время начала фразы i (с 1) или слов внутри неё.
import json, re, difflib, os
E = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def norm(s):
    s = s.replace('́', '').lower().replace('ё', 'е')
    return re.findall(r"[а-яa-z0-9]+", re.sub(r'\[[^\]]*\]', ' ', s))
def chapters():
    t = open(f'{E}/script_ru.md').read()
    p = re.split(r'^### .*$', t, flags=re.M)[1:]
    return p[:12] + [p[12] + '\n' + p[13]]
def sentences(txt):
    txt = re.sub(r'\[[^\]]*\]', ' ', txt).replace('\n', ' ')
    s = re.split(r'(?<=[.!?…])\s+(?=[«А-ЯЁA-Z])', txt)
    return [x.strip() for x in s if norm(x)]
DUR = {}
def build():
    out = {}
    for k, ch in enumerate(chapters()):
        W = json.load(open(f'{E}/asr_ru/ru{k:02d}.json'))
        hyp, hs, he = [], [], []
        for w in W:
            for x in norm(w['w']): hyp.append(x); hs.append(w['s']); he.append(w['e'])
        S = sentences(ch); ref, sid = [], []
        for i, s in enumerate(S):
            for x in norm(s): ref.append(x); sid.append(i)
        m = [None] * len(ref)
        for a, b, n in difflib.SequenceMatcher(None, ref, hyp, autojunk=False).get_matching_blocks():
            for j in range(n): m[a + j] = b + j
        def st(r):   # start time of ref token r (interpolated)
            if m[r] is not None: return hs[m[r]]
            p = next((q for q in range(r, -1, -1) if m[q] is not None), None)
            n_ = next((q for q in range(r, len(ref)) if m[q] is not None), None)
            if p is None: return hs[m[n_]] if n_ is not None else 0.0
            if n_ is None: return he[m[p]]
            return he[m[p]] + (hs[m[n_]] - he[m[p]]) * (r - p) / max(1, n_ - p)
        def en(r):
            return he[m[r]] if m[r] is not None else st(r)
        rows = []
        for i, s in enumerate(S):
            r0 = sid.index(i); rows.append([st(r0), s, r0])
        dur = float(os.popen(f'ffprobe -v error -show_entries format=duration -of csv=p=0 {E}/vo_ru/vo{k:02d}.wav').read() or 0) or he[-1] + 0.3
        res = []
        for i, (t, s, r0) in enumerate(rows):
            t0 = 0.0 if i == 0 else (en(r0 - 1) + t) / 2
            res.append([round(t0, 2), None, s, r0])
        for i in range(len(res)): res[i][1] = res[i + 1][0] if i + 1 < len(res) else round(dur, 2)
        out[k] = {'dur': round(dur, 2), 'ph': [[a, b, c] for a, b, c, _ in res],
                  'tok': [[x, round(st(r), 2)] for r, x in enumerate(ref)], 'sid': sid}
    json.dump(out, open(f'{E}/timing.json', 'w'), ensure_ascii=False)
    return out
if __name__ == '__main__':
    o = build()
    for k, v in o.items():
        print(f'== гл. {k}  {v["dur"]} с, {len(v["ph"])} фраз')
        for i, (a, b, s) in enumerate(v['ph'], 1): print(f'{i:3d} {a:6.2f}–{b:6.2f}  {s[:110]}')
