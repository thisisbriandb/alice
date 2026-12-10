# v2 : un seul garçon, une seule nuit, plans très serrés, le noir domine (règles tirées de @mocshotit)
import json, base64, sys, urllib.request, time, concurrent.futures as cf
KEY = open('/tmp/claude-0/s/313037314181/scratchpad/secret/gemini_key').read().strip()
STYLE = ("Black and white 35mm film still, Ilford HP5 pushed two stops, coarse grain, crushed blacks: at least two thirds of the frame is pure black shadow. "
         "One single soft light source. Extremely tight framing, the face is cut by the frame edges. Real skin texture, pores, imperfect. "
         "Slightly missed focus, a little motion blur, nothing staged, no decor, no props, no background details, no books, no posters. "
         "Not a stock photo, not polished, not symmetrical. No text, no watermark. Full-bleed image, no border.")
BOY = "the same young Black French man, about 21, short coiled hair, thin face, tired"
P = {
 'a': f"Extreme close-up of one eye of {BOY}, wide open in the dark, lying in bed at night, a thin line of light from a window across the eye.",
 'b': f"Profile of {BOY} lying on his back on a white pillow at night, eyes open, staring at the ceiling, only the edge of his face catches the light.",
 'c': f"Close-up of the lips and chin of {BOY} in the dark, mouth slightly open, breathing slowly, white sheet.",
 'd': f"Close-up of the hand of {BOY} lying open on a white bedsheet at night, fingers relaxed, a phone face down next to it.",
 'e': f"Close-up of the cheek and eye of {BOY} lit from below by the cold light of a phone screen held close, in a completely dark room, the screen not visible.",
 'f': f"Extreme close-up of one eye of {BOY}, half closed, falling asleep, a thin line of light across it.",
 'g': f"Extreme close-up of one eye of {BOY}, fully closed, asleep, peaceful, a thin line of light across it.",
 'h': (f"{BOY} asleep on his side, face half in the pillow, peaceful, at night. A soft green glow (#2FBF86) falls on his skin from a screen out of frame. "
       "The whole image is black and white EXCEPT that soft green light on his face and the sheet."),
 'i': "An old man's hands, very wrinkled, resting folded on his knees in the dark, a single warm light from the side, nothing else visible.",
}
def gen(k, ref=None):
    parts = [{"text": f"{P[k]}\n\nStyle: {STYLE}" + (" It must be exactly the same young man as in the reference image." if ref else "")}]
    if ref: parts.insert(0, {"inlineData": {"mimeType": "image/png", "data": base64.b64encode(open(ref, 'rb').read()).decode()}})
    body = {"contents": [{"parts": parts}], "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": "4:5"}}}
    for n in range(4):
        try:
            req = urllib.request.Request('https://generativelanguage.googleapis.com/v1beta/models/gemini-3-pro-image:generateContent',
                  data=json.dumps(body).encode(), headers={'x-goog-api-key': KEY, 'Content-Type': 'application/json'})
            d = json.load(urllib.request.urlopen(req, timeout=300))
            for p in d['candidates'][0]['content']['parts']:
                if 'inlineData' in p: open(f'img2/{k}.png', 'wb').write(base64.b64decode(p['inlineData']['data'])); return k, 'ok'
            return k, 'vide'
        except Exception as e: err = e; time.sleep(10 * (n + 1))
    return k, str(err)
if __name__ == '__main__':
    todo = sys.argv[1:] or list(P)
    if 'b' in todo: print(*gen('b')); todo.remove('b')
    with cf.ThreadPoolExecutor(3) as ex:
        for r in ex.map(lambda k: gen(k, None if k == 'i' else 'img2/b.png'), todo): print(*r)
