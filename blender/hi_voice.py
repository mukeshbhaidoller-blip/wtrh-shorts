import json, sys, numpy as np
from pathlib import Path
from scipy.io import wavfile
from kokoro_onnx import Kokoro
K = Path.home() / '.faceless-shorts/kokoro'
k = Kokoro(str(K / 'kokoro-v1.0.onnx'), str(K / 'voices-v1.0.bin'))
SR = 24000
HI, EN = Path(sys.argv[1]), Path(sys.argv[2])
hl = json.load(open(HI / 'hi_lines.json')); E = json.load(open(EN / 'data/lines.json'))
W = json.load(open(EN / 'data/words.json'))
words = W['words'] if isinstance(W, dict) else W
en_end = max(w['e'] for w in words) + 0.5
st = [l['start'] for l in E['lines']]
def say(t, sp):
    x = np.asarray(k.create(t, voice='hm_omega', speed=sp, lang='hi')[0], dtype=np.float64)
    i = np.where(np.abs(x) > 0.008)[0]; return x[max(0, i[0] - 240): i[-1] + 720]
out = []; prev_end = 0.0; res = []
for i, t in enumerate(hl):
    slot = (st[i + 1] if i + 1 < len(st) else en_end - 0.5) - st[i] - 0.12
    sp = 1.05; x = say(t, sp)
    while len(x) / SR > slot and sp < 1.45: sp = round(sp + 0.05, 3); x = say(t, sp)
    if len(x) / SR < slot - 0.3 and sp > 1.05:   # fill: try slower speeds between
        for s2 in np.arange(sp - 0.05, sp, 0.0125)[1:]:
            y = say(t, s2)
            if len(y) / SR <= slot: x, sp = y, round(float(s2), 3); break
    a = max(st[i], prev_end + 0.2) if i else st[0]
    prev_end = a + len(x) / SR; out.append((a, x)); res.append({'i': i, 'text': t, 'start': round(a, 3), 'end': round(prev_end, 3), 'speed': sp, 'slot': round(slot, 2)})
    print(i, sp, round(a, 2), round(prev_end, 2), 'slot', round(slot, 2), 'free', round(slot - len(x) / SR, 2))
END = prev_end + 0.5
y = np.zeros(int((END + 0.3) * SR))
for a, x in out: j = int(a * SR); y[j:j + len(x)] += x
y = y / (np.abs(y).max() + 1e-9) * 0.9
(HI / 'data').mkdir(exist_ok=True)
wavfile.write(HI / 'data/narration.wav', SR, (y * 32767).astype(np.int16))
json.dump({'duration': round(END + 0.3, 3), 'end': round(END, 2), 'lines': res}, open(HI / 'data/lines.json', 'w'), ensure_ascii=False, indent=1)
print('END', round(END, 2))
