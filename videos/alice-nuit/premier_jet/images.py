# images : Nano Banana Pro, mêmes règles de style pour chaque plan (la « lignée »)
import json, base64, sys, urllib.request, time, os, concurrent.futures as cf
KEY = open('/tmp/claude-0/s/313037314181/scratchpad/secret/gemini_key').read().strip()
STYLE = ("Black and white analog film photograph, 35mm, Kodak Tri-X, heavy natural film grain, deep blacks, soft low-key night light, "
         "shallow depth of field, intimate and quiet, cinematic, slightly imperfect focus, documentary realism. No text, no watermark, no logo. Full-bleed image filling the whole frame, no border, no white frame, no film rebate.")
PERSON = "a young man around 21 years old, short dark curly hair, light stubble, plain white t-shirt"
PLANS = {
 1: f"{PERSON}, lying awake in his bed at night in a small student bedroom, eyes open staring at the ceiling, face half in shadow, seen from slightly above.",
 2: "Close-up of a pair of very old worn leather shoes walking on wet cobblestones at dawn, 1950s, trouser hems visible, nobody's face.",
 3: "Close-up of an old man's weathered hand knocking on a closed wooden door with peeling paint, 1950s.",
 4: "Close-up of an old hand writing a letter with a fountain pen on paper, an ink blot spreading on the page, desk lamp light.",
 5: "A long dim corridor of closed office doors, 1950s administration building, one single door at the end slightly ajar with light coming out.",
 6: "An old man seen from behind, sitting on a wooden chair by a window at night, his hands resting on his knees, his face not visible.",
 7: "Rain drops on a window at night, blurred city lights behind, time passing.",
 8: "Close-up of flames of a wood fire in the dark, embers, sparks.",
 9: "A single candle flame in complete darkness, close-up, a thin trail of smoke.",
 10: "Close-up of an old incandescent light bulb, its glowing filament, in darkness.",
 11: "An empty old armchair next to the last dying embers of a fireplace, dark room.",
 12: f"Close-up of the worn sneakers of {PERSON} walking alone on a wet pavement at night, street lights reflecting in puddles.",
 13: f"{PERSON}, sitting in the dark in his bedroom, his tired face lit only by the cold light of a laptop screen, late at night.",
 14: "Extreme close-up of the screen of a modern thin laptop in a dark bedroom, showing a cover letter document being written, the words 'Madame, Monsieur,' and a blinking text cursor, the rest of the text blurred, the edge of the keyboard visible.",
 15: f"Extreme close-up of the eyes of {PERSON}, half closed with exhaustion, lit by a screen, dark.",
 16: "The headlights of a metro train arriving in a dark tunnel, motion blur, light flooding the frame.",
 17: (f"{PERSON}, peacefully asleep in his bed at night, calm face. On the desk next to him a laptop is open and its screen emits a soft green glow. "
     "The whole image is black and white EXCEPT the soft green glow of the screen (green #2FBF86) and its faint green light on the sheets."),
}
NEEDS_REF = {12, 13, 15, 17}
def gen(n, ref=None, model='gemini-3-pro-image'):
    parts = [{"text": f"{PLANS[n]}\n\nStyle: {STYLE}" + (" Keep exactly the same young man as in the reference image (same face, same hair)." if ref else "")}]
    if ref: parts.insert(0, {"inlineData": {"mimeType": "image/png", "data": base64.b64encode(open(ref, 'rb').read()).decode()}})
    body = {"contents": [{"parts": parts}], "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": "4:5"}}}
    for k in range(4):
        try:
            req = urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent',
                                         data=json.dumps(body).encode(), headers={'x-goog-api-key': KEY, 'Content-Type': 'application/json'})
            d = json.load(urllib.request.urlopen(req, timeout=300))
            for p in d['candidates'][0]['content']['parts']:
                if 'inlineData' in p:
                    open(f'img/p{n:02d}.png', 'wb').write(base64.b64decode(p['inlineData']['data'])); return n, 'ok'
            return n, 'pas d’image : ' + str(d)[:200]
        except Exception as e:
            err = e; time.sleep(10*(k + 1))
    return n, f'ERREUR {err}'
if __name__ == '__main__':
    todo = [int(x) for x in sys.argv[1:]] or list(PLANS)
    if 1 in todo: print(*gen(1)); todo.remove(1)
    with cf.ThreadPoolExecutor(3) as ex:
        for n, r in ex.map(lambda n: gen(n, 'img/p01.png' if n in NEEDS_REF else None), todo): print(n, r)
