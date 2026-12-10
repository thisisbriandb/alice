"""Lignées v3 : chaque époque montrée avec le SUPPORT de son époque (gravure, photo d'archive N&B,
photo couleur passée, photo produit sur fond uni), cadrages variés (objet détouré, pleine page, morceaux de collage).
Les époques modernes « écran » (GPS, lecteur de musique) sont construites en HTML dans build.py, pas générées."""
import os, concurrent.futures as cf
from gen_paires import call

NO = " No text, no letters, no words, no logo, no brand, no watermark, no border, no frame."
GRAV = " Antique engraving / woodcut illustration, black ink cross-hatching on aged cream paper, museum archive scan."
PEINT = " Classical oil painting, visible brushstrokes and varnish craquelure, museum reproduction."
NB = " Authentic black and white archival photograph, 1930s-1950s, film grain, slight blur, faded contrast."
C70 = " Authentic faded colour snapshot from the 1970s-1990s, on-camera flash, warm cast, film grain."
PROD = " Clean modern product photograph, object isolated on a seamless light grey studio background, soft shadow, centered."
NOIR = " Object isolated and centered on a pure black background, macro, dramatic side light."
E = {
 'lumiere_0': "A medieval monk copying a manuscript by the light of a single candle, dark scriptorium." + GRAV,
 'lumiere_a': "A lamplighter on a ladder lighting a gas street lamp on a Paris boulevard at dusk." + NB,
 'lumiere_m': "A small café terrace at night lit by a glowing neon tube and bare bulbs, people at tables." + C70,
 'lumiere_b': "A modern slim LED desk lamp switched on, casting a clean beam." + PROD,
 'carte_0': "A hand-drawn antique map of a coastline with sea monsters and a compass rose, flat top-down scan." + PEINT,
 'carte_a': "A man in a 1950s car unfolding a huge paper road map over the steering wheel." + NB,
 'piece_plan': "Flat top-down scan of an old printed city street plan, beige paper, streets and blocks, no labels.",
 'piece_sat': "Flat top-down satellite aerial photograph of a dense European city, rooftops and streets.",
 'piece_topo': "Flat top-down scan of a colourful topographic hiking map with contour lines, green forests, blue rivers, no labels.",
 'argent_0': "An ancient Gaulish gold coin with a stylised horse, worn relief." + NOIR,
 'argent_a': "A woman at a market stall counting paper banknotes into a customer's hand, 1950s France." + NB,
 'argent_m': "A hand inserting a bank card with a gold chip into a beige card terminal with a keypad on a shop counter." + C70,
 'argent_b': "A hand holding a modern smartphone near a small contactless payment terminal." + PROD,
 'musique_0': "A gramophone with a large flower-shaped brass horn." + GRAV,
 'musique_a': "A vinyl record seen from directly above, spinning on a turntable platter, red center label without text." + NOIR,
 'musique_m': "A colourful audio cassette tape with a hand-drawn felt-tip doodle label of stars and flames, scribbles only." + NOIR,
 'telephone_0': "A wooden wall-mounted crank telephone with two bells, catalogue illustration." + GRAV,
 'telephone_a': "A row of women telephone switchboard operators plugging cables into a large switchboard." + NB,
 'telephone_m': "An open silver flip mobile phone from the early 2000s with a small glowing screen." + PROD,
 'telephone_b': "A hand holding a modern thin black smartphone, screen dark, seen from the side." + PROD,
 'ordi_0': "Two engineers operating a room-sized 1950s computer with walls of switches and reels of magnetic tape." + NB,
 'ordi_a': "A beige 1980s personal computer with a bulky CRT monitor showing green text lines, keyboard in front." + PROD,
 'ordi_m': "A teenager in a bedroom in front of a bulky grey CRT computer and a chunky 2000s keyboard, posters on wall." + C70,
 'ordi_b': "A modern thin aluminium laptop, open, screen showing a soft green gradient." + PROD,
}
OUT = os.environ.get('OUT', 'png')
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    with cf.ThreadPoolExecutor(8) as ex:
        for r in ex.map(lambda kv: call([{"text": kv[1] + NO}], f'{OUT}/{kv[0]}.png'), E.items()):
            print(r, flush=True)
