"""Paires « avant → après » en raccord : même cadrage, même geste, seul l'objet change.
L'image « après » est générée avec l'« avant » comme référence de composition."""
import json, base64, sys, urllib.request, time, os, concurrent.futures as cf
from gen_images import KEY
S = " Authentic photograph, cinematic, shallow depth of field, close-up on the hand and the object, dark background. No text, no watermark, no logo, no border."
P = {
 'lumiere': ("A weathered hand holding a small brass oil lamp with a live flame in a pitch dark room, 19th century, warm light on the fingers.",
             "The same framing and the same hand pose, but now the hand holds a modern smartphone with its flashlight on, the beam lighting the dark room."),
 'carte':   ("Two hands unfolding a big paper road map of France on a car dashboard, 1970s car, daylight through the windscreen.",
             "The same framing, the same car dashboard angle, but now one hand holds a smartphone showing a GPS route, modern car."),
 'argent':  ("A hand placing old French franc coins on a zinc café counter, 1960s, close-up.",
             "The same framing on the same zinc counter, but now the hand taps a phone on a contactless payment terminal."),
 'musique': ("A hand gently placing the needle of a turntable on a spinning vinyl record, warm lamp light, close-up.",
             "The same framing and hand pose, but now a finger presses play on a music app on a smartphone lying in the same place."),
 'telephone': ("A hand lifting the heavy black receiver of a 1960s rotary telephone, close-up, side light.",
               "The same framing and hand pose, but now the hand picks up a modern smartphone, side light."),
 'ordi':    ("Two hands typing on the keyboard of a beige 1980s personal computer, green CRT text glowing, close-up from the side.",
             "The same framing and angle, but now two hands typing on a thin modern laptop keyboard, screen glow."),
}
ONE = {
 'lettre_main': "Close-up of an old hand writing with a fountain pen on cream paper, 1960s. Only two words are written, in elegant cursive at the top: 'Madame, Monsieur,' and nothing else on the page. Desk lamp light, dark background.",
 'musee_machine': "Photoreal 3D render, bright white minimalist modern gallery with skylight, completely empty walls: close-up of a 1950s black typewriter on a white pedestal, other white pedestals blurred in the background. No artworks, no statues, no paintings, no labels, no text.",
}
def call(parts, out):
    body = {"contents": [{"parts": parts}], "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": "4:5"}}}
    for n in range(4):
        try:
            req = urllib.request.Request('https://generativelanguage.googleapis.com/v1beta/models/gemini-3-pro-image:generateContent',
                  data=json.dumps(body).encode(), headers={'x-goog-api-key': KEY, 'Content-Type': 'application/json'})
            d = json.load(urllib.request.urlopen(req, timeout=300))
            for p in d['candidates'][0]['content']['parts']:
                if 'inlineData' in p: open(out, 'wb').write(base64.b64decode(p['inlineData']['data'])); return out + ' ok'
            return out + ' vide'
        except Exception as e: err = e; time.sleep(10 * (n + 1))
    return f'{out} {err}'
OUT = os.environ.get('OUT', 'png')
def paire(k):
    a, b = P[k]
    r1 = call([{"text": a + S}], f'{OUT}/{k}_a.png')
    ref = base64.b64encode(open(f'{OUT}/{k}_a.png', 'rb').read()).decode()
    r2 = call([{"inlineData": {"mimeType": "image/png", "data": ref}},
               {"text": "Reference image above: keep exactly the same camera angle, framing, lighting and hand position. " + b + S}], f'{OUT}/{k}_b.png')
    return r1 + ' | ' + r2
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    with cf.ThreadPoolExecutor(4) as ex:
        jobs = [ex.submit(paire, k) for k in P] + [ex.submit(call, [{"text": v}], f'{OUT}/{k}.png') for k, v in ONE.items()]
        for j in jobs: print(j.result(), flush=True)
