"""Flashs du hook, v4 : des images qui parlent à tout le monde (l'évolution de l'homme), pas des cellules."""
import os, concurrent.futures as cf
from gen_paires import call
NO = " No text, no letters, no logo, no watermark, no border."
H = {
 'hook_mains': "Prehistoric red ochre hand stencils on a cave wall, lit by a flickering torch, close-up, deep shadows, real photograph.",
 'hook_cranes': "A row of hominid skulls on black, from early ape-like skull to modern human skull, museum evolution display, dramatic side light, real photograph.",
 'hook_marche': "Silhouettes walking left to right against a glowing orange dawn sky, from a crouched early hominid to an upright modern human, the classic evolution of man sequence, cinematic.",
 'hook_regard': "Extreme close-up of a human eye opening, iris reflecting light, real photograph, dark background.",
}
OUT = os.environ.get('OUT', 'png')
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    with cf.ThreadPoolExecutor(4) as ex:
        for r in ex.map(lambda kv: call([{"text": kv[1] + NO}], f'{OUT}/{kv[0]}.png'), H.items()):
            print(r, flush=True)
