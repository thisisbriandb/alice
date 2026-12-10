# piste voix + horodatage de chaque mot (sans Whisper) :
# 1) on coupe les silences de début/fin de chaque phrase  2) on repère les pauses internes
# 3) on répartit les groupes de mots (séparés par la ponctuation) sur les morceaux de parole, puis les mots au prorata des syllabes
import json, re, subprocess, wave, numpy as np
L = json.load(open('texte.json')); SR = 24000
def load(f):
    with wave.open(f) as w: return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)/32768
def speech_runs(x, thr_db=-38, min_gap=0.16, win=0.02):
    n = int(SR*win); e = np.array([np.sqrt(np.mean(x[i:i+n]**2) + 1e-12) for i in range(0, len(x)-n, n)])
    on = 20*np.log10(e) > thr_db; runs = []; i = 0
    while i < len(on):
        if on[i]:
            j = i
            while j < len(on) and on[j]: j += 1
            runs.append([i*win, j*win]); i = j
        else: i += 1
    merged = []
    for r in runs:
        if merged and r[0] - merged[-1][1] < min_gap: merged[-1][1] = r[1]
        else: merged.append(r)
    return [r for r in merged if r[1] - r[0] > 0.06]
syl = lambda w: max(1, len(re.findall(r'[aeiouyàâéèêëîïôûùü]+', w.lower())))
voice = []; t = 0.6; out_lines = []
for i, l in enumerate(L):
    x = load(f'voix/l{i:02d}.wav'); runs = speech_runs(x)
    a, b = runs[0][0], runs[-1][1]; seg = x[int(a*SR):int(b*SR)]
    runs = [[r0 - a, r1 - a] for r0, r1 in runs]
    words = l['t'].split()
    groups, cur = [], []
    for w in words:
        cur.append(w)
        if re.search(r'[,.…;:!?]$', w.replace('*', '')): groups.append(cur); cur = []
    if cur: groups.append(cur)
    # associe groupes et morceaux de parole : si autant de pauses que de groupes, alignement direct ; sinon répartition globale
    if len(runs) == len(groups): spans = runs
    else:
        tot = sum(syl(w) for w in words); spans = []; acc = 0; dur = b - a
        for g in groups:
            s = sum(syl(w) for w in g); spans.append([dur*acc/tot, dur*(acc + s)/tot]); acc += s
    W = []
    for g, (g0, g1) in zip(groups, spans):
        tot = sum(syl(w) for w in g); acc = 0
        for w in g:
            W.append({'w': w, 't': round(t + g0 + (g1 - g0)*acc/tot, 3)}); acc += syl(w)
    voice.append((t, seg)); out_lines.append({'i': i, 'plan': l['plan'], 'start': round(t, 3), 'end': round(t + len(seg)/SR, 3), 'mots': W,
                                              'pauses_detectees': len(runs), 'groupes': len(groups)})
    t += len(seg)/SR + l['pause']
total = t
buf = np.zeros(int(total*SR) + SR)
for t0, seg in voice: buf[int(t0*SR):int(t0*SR) + len(seg)] += seg
with wave.open('out/voix.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(buf, -1, 1)*32767).astype(np.int16).tobytes())
json.dump({'duree': round(total + 0.5, 2), 'lignes': out_lines}, open('out/timeline.json', 'w'), ensure_ascii=False, indent=1)
print('durée', round(total, 1), 's'); print('alignement direct :', sum(l['pauses_detectees'] == l['groupes'] for l in out_lines), '/', len(out_lines))
