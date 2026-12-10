"""Images de « Tout évolue » (Nano Banana Pro, 4:5). La clé est lue dans un fichier local, hors du dépôt.
Usage : python3 gen_images.py [noms...]"""
import json, base64, sys, urllib.request, time, os, concurrent.futures as cf
KEY = open(os.environ.get('GEMINI_KEY_FILE', '/tmp/claude-0/s/313037314181/scratchpad/secret/gemini_key')).read().strip()
PHOTO = " Authentic documentary photograph, natural light, realistic, slightly imperfect. No text, no watermark, no logo. Full-bleed, no border."
IMG = {
 'lumiere_a': "Oil painting in the style of the Dutch Golden Age, a woman holding a small oil lamp in a dark room, warm chiaroscuro, visible brush strokes, craquelure. No text, no frame, full-bleed.",
 'lumiere_b': "Warm LED filament bulbs glowing above a modern kitchen table at night." + PHOTO,
 'carte_a': "Antique hand-drawn map of France on aged parchment, 18th century, sepia ink, compass rose, close-up, the map fills the frame. No modern text.",
 'carte_b': "Close-up of a hand holding a smartphone showing a GPS navigation route, inside a car at dusk, city lights blurred." + PHOTO,
 'argent_a': "Old French franc coins and worn paper banknotes on a wooden kitchen table, 1950s, close-up." + PHOTO,
 'argent_b': "Close-up of a hand holding a phone near a contactless payment terminal in a Parisian café." + PHOTO,
 'musique_a': "A vinyl record spinning on a 1970s turntable, needle on the groove, warm lamp light, close-up." + PHOTO,
 'musique_b': "A young woman with white wireless earbuds, eyes closed, in a Paris metro carriage." + PHOTO,
 'telephone_a': "A black rotary telephone from the 1960s on a lace doily on a small wooden table, close-up." + PHOTO,
 'telephone_b': "A hand holding a modern smartphone with a dark screen, close-up, shallow depth of field." + PHOTO,
 'ordi_a': "1970s room-sized mainframe computer with magnetic tape reels and an operator in a white shirt, archival black and white photograph with grain.",
 'ordi_b': "A thin modern laptop open on a light wooden desk next to a window, daylight, minimal." + PHOTO,
 'lettre_main': "Close-up of a handwritten letter in French in elegant cursive with a fountain pen on cream paper, 1960s. The first line reads exactly 'Madame, Monsieur,'. An old hand holds the pen. Desk lamp light. No other legible words.",
 'lettre_machine': "Close-up of a typewriter in the 1980s typing a job application letter on white paper, the letter starts with 'Madame, Monsieur,'.",
 'lettre_imprimee': "A printed job application letter in French with a CV stapled behind it, on a desk next to an envelope, 2000s, the letter starts with 'Madame, Monsieur,'.",
 'traverser': "A high-speed train crossing the French countryside at dusk, long exposure light trails, strong motion blur." + PHOTO,
 'bureau_rh': "1970s recruitment office, a man in a suit and tie sitting behind a desk buried under tall stacks of paper job applications and envelopes, archival black and white photograph, grain.",
 'jeune_nuit': "A young French student, around 21, sitting alone at a small kitchen table at night in front of a laptop, tired, chin in hand, lit only by the screen, small student flat." + PHOTO,
 'musee_large': "Photoreal 3D render of a bright minimalist white museum gallery with a large skylight, polished grey concrete floor. White pedestals display, one per pedestal: a handwritten letter under a glass cover, a 1950s typewriter, a fax machine, a stack of printed CVs, and at the far end a laptop whose screen glows soft green. Wide angle, eye level, clean, calm.",
 'musee_machine': "Photoreal 3D render, white minimalist museum gallery with skylight: close-up of a 1950s black typewriter displayed on a white pedestal with a small label, other pedestals blurred in the background.",
 'musee_alice': "Photoreal 3D render, white minimalist museum gallery with skylight: a modern laptop displayed on a white pedestal at the end of the room, its screen emitting a soft green glow (#2FBF86) on the white pedestal, other pedestals with old objects (typewriter, letter under glass) blurred in the foreground.",
}
def gen(k, model='gemini-3-pro-image'):
    body = {"contents": [{"parts": [{"text": IMG[k]}]}], "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": "4:5"}}}
    for n in range(4):
        try:
            req = urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent',
                  data=json.dumps(body).encode(), headers={'x-goog-api-key': KEY, 'Content-Type': 'application/json'})
            d = json.load(urllib.request.urlopen(req, timeout=300))
            for p in d['candidates'][0]['content']['parts']:
                if 'inlineData' in p:
                    open(f'assets/img/{k}.png', 'wb').write(base64.b64decode(p['inlineData']['data'])); return k, 'ok'
            return k, 'vide'
        except Exception as e: err = e; time.sleep(10 * (n + 1))
    return k, str(err)
if __name__ == '__main__':
    with cf.ThreadPoolExecutor(4) as ex:
        for r in ex.map(gen, sys.argv[1:] or list(IMG)): print(*r, flush=True)
