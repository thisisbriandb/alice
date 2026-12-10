"""Lignées plus longues (comme Sol : 3-4 époques sous un même mot, ~0,6 s chacune) + flashs du hook.
Chaque nouvelle époque est générée avec l'image « _a » comme référence de cadrage, pour garder le raccord."""
import base64, os, concurrent.futures as cf
from gen_paires import call, S

L = {
 'lumiere_0': "a hand holding a lit tallow candle on a small iron holder, medieval, flickering flame",
 'lumiere_m': "a hand holding a 1950s chrome metal flashlight switched on, the beam lighting the dark room",
 'carte_0': "two hands unrolling an antique hand-drawn parchment map, by candlelight, on a wooden table",
 'carte_m': "a hand touching a 2000s portable GPS unit stuck on the windscreen, small screen with a route, generic device without brand",
 'argent_0': "a hand placing small hammered silver medieval coins on a rough wooden counter",
 'argent_m': "a hand inserting a 1990s bank card into a beige card payment terminal with a keypad on the same counter",
 'musique_0': "a hand winding the crank of an old gramophone with a brass horn",
 'musique_m': "a hand pressing play on a 1980s portable cassette player with a cassette visible, generic without brand",
 'telephone_0': "a hand turning the crank of a 1900s wooden wall telephone and lifting its earpiece",
 'telephone_m': "a hand holding a 2000s small flip mobile phone, opened, tiny screen glowing, generic without brand",
 'ordi_0': "two hands pressing switches on the control panel of a 1960s room-sized mainframe computer with blinking lights",
 'ordi_m': "two hands typing on a thick grey 2000s laptop, chunky body, screen glow",
}
HOOK = {
 'hook_braise': "Macro photograph of a single glowing ember breaking into flame in total darkness, sparks.",
 'hook_cellule': "Microscope photograph of a cell dividing in two, glowing, dark field, scientific.",
 'hook_terre': "Photograph of planet Earth from orbit at night, city lights forming networks, black space.",
 'hook_main': "Extreme close-up of a human fingertip touching a glass surface that lights up, dark background.",
}
OUT = os.environ.get('OUT', 'png')
REFS = os.environ.get('REFS', 'png')

def epoque(k, desc):
    base = k.split('_')[0]
    ref = base64.b64encode(open(f'{REFS}/{base}_a.png', 'rb').read()).decode()
    return call([{"inlineData": {"mimeType": "image/png", "data": ref}},
                 {"text": "Reference image above: keep exactly the same camera angle, framing, lighting and hand position. "
                          f"The same framing, but now: {desc}." + S}], f'{OUT}/{k}.png')

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    with cf.ThreadPoolExecutor(6) as ex:
        jobs = [ex.submit(epoque, k, v) for k, v in L.items()]
        jobs += [ex.submit(call, [{"text": v + " No text, no watermark, no logo, no border."}], f'{OUT}/{k}.png') for k, v in HOOK.items()]
        for j in jobs: print(j.result(), flush=True)
