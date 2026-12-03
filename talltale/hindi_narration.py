# Place fitted Hindi line wavs (l0.wav..) at the English line starts -> <hi project>/data/narration.wav, then run tools/mix.py there.
# usage: venv python hindi_narration.py <dir with l*.wav> <english project> <hindi project copy>
import json, sys, wave, glob, numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly
D, EN, HI = sys.argv[1:4]
SR = wave.open(f'{EN}/data/narration.wav').getframerate()
E = json.load(open(f'{EN}/data/lines.json')); T = E['lines']; N = int(E['duration'] * SR); out = np.zeros(N); prev = 0
for i, l in enumerate(T):
    sr, a = wavfile.read(f'{D}/l{i}.wav'); a = a.astype(float) / 32768
    if sr != SR: a = resample_poly(a, SR, sr)
    s0 = max(l['start'], prev + 0.12); j = int(s0 * SR); n = min(len(a), N - j); out[j:j + n] += a[:n]; prev = s0 + len(a) / SR
wavfile.write(f'{HI}/data/narration.wav', SR, (np.clip(out, -1, 1) * 32767).astype(np.int16)); print('end', round(prev, 2), 'of', E['duration'])
