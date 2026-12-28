"""Align Burmese subtitle phrases to voice.wav (no pitch change, keeps natural Charon pacing).
usage: python3 align_mm.py voice.wav work/script.json work/timing.json
"""
import json, re, subprocess, sys
import numpy as np

audio, script, out = sys.argv[1], sys.argv[2], sys.argv[3]
dur = float(subprocess.run(
    ['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', audio],
    capture_output=True, text=True, check=True
).stdout.strip())

phrases = [txt.strip() for txt in json.load(open(script, encoding='utf-8')) if txt.strip()]
def weight(text):
    clean = re.sub(r'[\s\u200b\u200c\u200d.,?!။၊"\'“”‘’()\-]+', '', text)
    return max(2, len(clean))

weights = np.array([weight(t) for t in phrases], dtype=float)

sd = subprocess.run(
    ['ffmpeg', '-i', audio, '-af', 'silencedetect=noise=-38dB:d=0.18', '-f', 'null', '-'],
    capture_output=True, text=True
).stderr
starts = [float(m) for m in re.findall(r'silence_start:\s*([\d.]+)', sd)]
ends = [float(m) for m in re.findall(r'silence_end:\s*([\d.]+)', sd)]
silences = [(st, ends[i] if i < len(ends) else dur) for i, st in enumerate(starts) if (ends[i] if i < len(ends) else dur) > st]

speech_segs, pos = [], 0.0
for st, en in silences:
    if st > pos + 0.08: speech_segs.append((pos, st))
    pos = max(pos, en)
if dur > pos + 0.08: speech_segs.append((pos, dur))
if not speech_segs: speech_segs = [(0.0, dur)]

speech_durs = np.array([b - a for a, b in speech_segs], dtype=float)
total_speech = float(speech_durs.sum())
cum_speech = np.concatenate([[0.0], np.cumsum(speech_durs)])

def sp_to_t(sp):
    sp = max(0.0, min(total_speech, sp))
    for i, (a, b) in enumerate(speech_segs):
        if sp <= cum_speech[i + 1] or i == len(speech_segs) - 1:
            return a + (sp - cum_speech[i])
    return dur

cum_w = np.concatenate([[0.0], np.cumsum(weights)]) / float(weights.sum())
items = []
for i, txt in enumerate(phrases):
    t0, t1 = sp_to_t(cum_w[i] * total_speech), sp_to_t(cum_w[i + 1] * total_speech)
    if i > 0:
        for _, se_end in silences:
            if abs(se_end - t0) < 0.35:
                t0 = se_end
                break
    items.append([round(t0, 2), round(max(t0 + 0.25, t1), 2), txt])

for i in range(1, len(items)):
    if items[i][0] < items[i - 1][0] + 0.15:
        items[i][0] = round(items[i - 1][0] + 0.15, 2)
    if items[i][0] - 0.02 > items[i - 1][0]:
        items[i - 1][1] = round(min(items[i - 1][1], items[i][0] - 0.02), 2)

json.dump({"audio_dur": round(dur, 2), "phrases": items}, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print(f'{len(items)} Burmese phrases aligned over {dur:.2f}s -> {out}')
