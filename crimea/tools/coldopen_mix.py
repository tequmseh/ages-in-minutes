# Звук холодного открытия: голос vo00 (loudnorm −14, два прохода) + трек «Steppe of Empire», растянутый до 60,68 с.
# Голос сдвинут на 1 с (вступление музыки). Музыка под голосом −16 дБ, на паузах между абзацами −7 дБ, вступление и хвост −3 дБ
# (решение Рустама 4 дек: «чуть тише» после пробы −13/−4/0). Запуск: python3 coldopen_mix.py vo00.wav music.wav out.wav
import subprocess, numpy as np, json, sys, os
E_ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DUCK, GAP, OPEN, LEAD, SR = -16.0, -7.0, -3.0, 1.0, 48000
V, M, OUT = sys.argv[1:4]
def run(*a): return subprocess.run(a, capture_output=True, text=True)
r = run('ffmpeg', '-v', 'info', '-i', V, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-').stderr
d = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
mi = f"measured_I={d['input_i']}:measured_TP={d['input_tp']}:measured_LRA={d['input_lra']}:measured_thresh={d['input_thresh']}:offset={d['target_offset']}"
run('ffmpeg', '-v', 'error', '-y', '-i', V, '-af', f'loudnorm=I=-14:TP=-1.5:LRA=11:{mi}:linear=true,aresample=48000', '-ac', '2', '/tmp/co_v.wav')
dur = float(run('ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', M).stdout)
run('ffmpeg', '-v', 'error', '-y', '-i', M, '-af', f'atempo={dur / 60.68},volume=-1dB', '-ar', '48000', '-ac', '2', '/tmp/co_m.wav')
def rd(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).reshape(-1, 2)
v = np.vstack([np.zeros((int(LEAD * SR), 2), np.float32), rd('/tmp/co_v.wav')]); m = rd('/tmp/co_m.wav'); n = max(len(v), len(m))
v = np.pad(v, ((0, n - len(v)), (0, 0))); m = np.pad(m, ((0, n - len(m)), (0, 0)))
W = [(w['s'], w['e']) for w in json.load(open(f'{E_}/asr_ru/ru00.json'))]
def gap(t):
    for (s0, e0), (s1, e1) in zip(W, W[1:]):
        if e0 <= t + 0.3 and s1 >= t - 0.3: return e0, s1
    return t - 0.2, t + 0.2
g = np.full(n // 480 + 1, DUCK)
def up(a, b, val): g[int(a * 100):int(b * 100)] = np.maximum(g[int(a * 100):int(b * 100)], val)
up(0, LEAD, OPEN)
for t in (16.09, 28.08, 42.71, 48.22):        # границы абзацев открытия (timing.json, гл. 0)
    a, b = gap(t); up(LEAD + a - 0.1, LEAD + b + 0.05, GAP)
up(LEAD + W[-1][1] + 0.05, n / SR, OPEN)
o = np.empty_like(g); cur = g[0]
for i, x in enumerate(g):
    cur += (x - cur) * (1 - np.exp(-1 / (8 if x < cur else 14))); o[i] = cur
gain = 10 ** (np.repeat(o, 480)[:n] / 20)[:, None]
(v + m * gain).astype(np.float32).tofile('/tmp/co_mix.f32')
run('ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', '48000', '-ac', '2', '-i', '/tmp/co_mix.f32', '-af', 'alimiter=limit=0.84:level=false', OUT)
print(OUT, round(n / SR, 2), 'с')
