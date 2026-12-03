# Тайминги фраз русской озвучки Persia по готовому распознаванию (asr_ru/ruNN.json) и
# соответствие времени EN→RU по абзацам и фразам (timing.json ↔ timing_ru.json).
# Запуск: python3 tools/timing_ru.py   → timing_ru.json, timemap_ru.json
# Глава 12: основной файл обрезан на CUT12 с, затем пауза GAP12 и отдельный файл концовки (ru13).
import re, json, difflib, subprocess, os
from num2words import num2words
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CUT12, GAP12 = 81.75, 0.5
# ручные якоря (EN, RU) там, где в абзаце разное число фраз и важная надпись иначе уезжает
EXTRA = {0: [(52.9, 58.2)]}          # «220 лет»: русская фраза идёт после «из конца в конец»; сравнения с США нет

def chapters(path):
    t = open(path).read(); ch = {}
    for s in re.split(r'^### ', t, flags=re.M)[1:]:
        title, body = s.split('\n', 1); m = re.match(r'(\d+)\.', title)
        ch[int(m.group(1)) if m else 'end'] = [re.sub(r'\[[^\]]+\]\s*', '', p).strip() for p in body.strip().split('\n\n') if p.strip()]
    ch[12] = ch[12] + ch.pop('end'); return ch

def sentences(para):
    return [p for p in re.split(r'(?<=[.!?…»])\s+(?=[А-ЯЁA-Z0-9«"—])', para) if p]

def norm(s): return s.lower().replace('́', '').replace('ё', 'е')
def letters(s): return re.sub(r'[^а-яa-z]', '', s)

def asr(k):
    def load(n, off=0.0, upto=None):
        out = []
        for w in json.load(open(f'{P}/asr_ru/ru{n:02d}.json')):
            if upto is not None and w['s'] >= upto: continue
            x = norm(w['w']).strip(); x = re.sub(r'(\d)[ ,](?=\d{3})', r'\1', x)
            x = re.sub(r'\d+', lambda m: num2words(int(m.group()), lang='ru'), x)
            out.append((letters(x), w['s'] + off, w['e'] + off))
        return out
    if k == 12: return load(12, upto=CUT12) + load(13, off=CUT12 + GAP12)
    return load(k)

def dur(f): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))

def align(paras, A):
    """sentences of the chapter (with paragraph index) → start/end on the ASR words"""
    a_chars = ''.join(w for w, _, _ in A); a_word = [i for i, (w, _, _) in enumerate(A) for _ in w]
    S = [(pi, s) for pi, p in enumerate(paras) for s in sentences(p)]
    s_chars = ''; spans = []
    for _, s in S:
        c = letters(norm(s)); spans.append((len(s_chars), len(c))); s_chars += c
    sm = difflib.SequenceMatcher(None, s_chars, a_chars, autojunk=False); m = {}
    for b in sm.get_matching_blocks():
        for q in range(b.size): m[b.a + q] = b.b + q
    rows = []
    for (pi, s), (p0, n) in zip(S, spans):
        idx = [m[p] for p in range(p0, p0 + n) if p in m]
        if len(idx) >= max(2, n // 3):
            w0, w1 = a_word[idx[0]], a_word[idx[-1]]; rows.append(dict(p=pi, t0=A[w0][1], t1=A[w1][2], text=s, ok=len(idx) / n))
        else: rows.append(dict(p=pi, t0=None, t1=None, text=s, ok=len(idx) / max(1, n)))
    for j, r in enumerate(rows):
        if r['t0'] is None:
            r['t0'] = rows[j - 1]['t1'] if j else 0.0
            r['t1'] = next((x['t0'] for x in rows[j + 1:] if x['t0'] is not None), r['t0'] + 1)
    for j in range(1, len(rows)): rows[j]['t0'] = max(rows[j]['t0'], rows[j - 1]['t1'])
    for r in rows: r['t0'] = round(r['t0'], 2); r['t1'] = round(r['t1'], 2); r['ok'] = round(r['ok'], 2)
    return rows

def en_paras(k, EN, ENT):
    """paragraph index for each English timing sentence (character alignment to script_v2_tagged)"""
    paras = EN[k]; pc = ''; owner = []
    for pi, p in enumerate(paras):
        c = letters(p.lower()); pc += c; owner += [pi] * len(c)
    rows = ENT[f'{k:02d}']['sentences']; sc = ''; spans = []
    for r in rows:
        c = letters(r['text'].lower()); spans.append((len(sc), len(c))); sc += c
    sm = difflib.SequenceMatcher(None, sc, pc, autojunk=False); m = {}
    for b in sm.get_matching_blocks():
        for q in range(b.size): m[b.a + q] = b.b + q
    out = []
    for r, (p0, n) in zip(rows, spans):
        hit = [owner[m[p]] for p in range(p0, p0 + n) if p in m]
        out.append(dict(p=max(set(hit), key=hit.count) if hit else None, t0=r['t0'], t1=r['t1'], text=r['text']))
    for j, r in enumerate(out):
        if r['p'] is None: r['p'] = out[j - 1]['p'] if j else 0
    for j in range(1, len(out)): out[j]['p'] = max(out[j]['p'], out[j - 1]['p'])
    return out

def anchors(en, ru, Den, Dru, EXTRA_K=()):
    """(en_t, ru_t) anchor pairs: paragraph starts/ends; inside a paragraph sentence starts/ends when the counts match"""
    A = [(0.0, 0.0)]
    for p in sorted(set(r['p'] for r in en) & set(r['p'] for r in ru)):
        e = [r for r in en if r['p'] == p]; q = [r for r in ru if r['p'] == p]
        if len(e) == len(q):
            for a, b in zip(e, q): A += [(a['t0'], b['t0']), (a['t1'], b['t1'])]
        else: A += [(e[0]['t0'], q[0]['t0']), (e[-1]['t1'], q[-1]['t1'])]
    A.append((Den, Dru)); A += EXTRA_K; A.sort(); B = [A[0]]
    for a in A[1:]:
        if a[0] > B[-1][0] + 1e-3 and a[1] > B[-1][1] + 1e-3: B.append(a)
    return B

if __name__ == '__main__':
    RU = chapters(f'{P}/script_ru.md'); EN = chapters(f'{P}/script_v2_tagged.md'); ENT = json.load(open(f'{P}/timing.json'))
    T = {}; MAP = {}
    for k in range(13):
        D = dur(f'{P}/film/vo_ru/{k:02d}.mp3'); rows = align(RU[k], asr(k))
        T[f'{k:02d}'] = dict(duration=round(D, 3), sentences=rows)
        en = en_paras(k, EN, ENT); Den = ENT[f'{k:02d}']['duration']
        assert len(EN[k]) == len(RU[k]), (k, len(EN[k]), len(RU[k]))
        MAP[f'{k:02d}'] = dict(en=Den, ru=round(D, 3), anchors=[[round(a, 3), round(b, 3)] for a, b in anchors(en, rows, Den, D, list(EXTRA.get(k, [])))])
        low = [(i, r['ok']) for i, r in enumerate(rows) if r['ok'] < 0.7]
        print(k, 'en', Den, 'ru', round(D, 1), 'paras', len(RU[k]), 'sent', len(rows), 'anchors', len(MAP[f'{k:02d}']['anchors']), 'low', low)
    json.dump(T, open(f'{P}/timing_ru.json', 'w'), indent=1, ensure_ascii=False)
    json.dump(MAP, open(f'{P}/timemap_ru.json', 'w'), indent=1)
