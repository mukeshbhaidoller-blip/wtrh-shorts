# Word timings without Whisper (cloud can't download the model): spread each line's words over its voiced span.
# usage: python3 words_from_lines.py <project>   (after voice.py) -> data/words.json
import json, re, sys
P = sys.argv[1]; L = json.load(open(f'{P}/data/lines.json')); W = []
for i, l in enumerate(L['lines']):
    ws = l['text'].split(); wt = [len(re.sub(r'\W', '', w)) + 1.5 + (2.5 if re.search(r'[,.!?:]$', w) else 0) for w in ws]
    tot = sum(wt); t = l['start']; span = l['end'] - l['start']
    for w, x in zip(ws, wt):
        d = span * x / tot; W.append({'w': w, 'line': i, 's': round(t, 3), 'e': round(t + d * 0.92, 3)}); t += d
json.dump(W, open(f'{P}/data/words.json', 'w')); print(len(W), 'words')
