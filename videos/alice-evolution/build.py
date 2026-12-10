"""« Tout évolue » : la mécanique de la pub Sol (108 s), en version Alice.

v2 : la mise en mouvement. Ce que Sol fait et que la v1 n'avait pas :
  - un hook : 4 flashs de 0,2 s avant le premier mot, puis le texte qui tombe mot à mot AU RYTHME DE LA VOIX ;
  - la phrase qui se déforme (vague + flou) juste avant la coupe ;
  - sous chaque grand mot, 4 époques (~0,6 s chacune), chacune montrée avec le support de son époque ;
  - collages qui volent autour d'un texte centré, interfaces inclinées en 3D avec vignette, surligneur,
    compteur qui s'emballe puis pluie de CV, notifications qui s'empilent ;
  - le point de « Jusqu'à maintenant. » qui devient le premier œil d'Alice ; flash → logo tapé lettre à lettre ;
  - transitions en balayage flou entre les écrans, poussée dans l'écran du musée jusqu'au blanc.
Les mots apparaissent au moment où la voix les dit (table de placer_voix.py).
Usage : python3 build.py
"""
from pathlib import Path
import ast, html, random, re

ROOT = Path(__file__).parent
W, H = 1080, 1350
DUREE = 108.0

body, js = [], []
n = 0

# ------------------------------------------------------------------ voix : horaire de chaque mot
_src = (ROOT / "placer_voix.py").read_text()
CH = ast.literal_eval(re.search(r"CH = (\[.*?\n\])", _src, re.S).group(1))
MOTS_VOIX = []          # (temps dans le film, mot)
for t0, t1, at, txt in CH:
    ws = txt.split(" ")
    tot = sum(len(w) + 1 for w in ws)
    acc = 0
    for w in ws:
        MOTS_VOIX.append((at + acc / tot * (t1 - t0), w))
        acc += len(w) + 1


def _norm(w):
    return re.sub(r"[^\wà-ÿ']", "", w.lower().replace(" ", ""))


def temps_mots(texte, start, dur):
    """Heure d'apparition de chaque mot : celle où la voix le dit, sinon un pas régulier."""
    mots = texte.split(" ")
    for i, (t, w) in enumerate(MOTS_VOIX):
        if start - 0.7 <= t <= start + dur and _norm(w) == _norm(mots[0]):
            seg = MOTS_VOIX[i:i + len(mots)]
            if len(seg) == len(mots) and all(_norm(a) == _norm(b[1]) for a, b in zip(mots, seg)):
                return [min(max(start, t), start + dur - 0.2) for t, _ in seg]
    pas = min(0.28, (dur * 0.55) / max(len(mots), 1))
    return [start + 0.05 + k * pas for k in range(len(mots))]


# ------------------------------------------------------------------ briques
def uid(p):
    global n
    n += 1
    return f"{p}{n}"


def clip(inner, start, dur, cls="", style="", track=0):
    i = uid("c")
    start, dur = round(start, 3), round(start + dur, 3) - round(start, 3)   # arrondir début ET fin : pas d'image noire entre deux plans
    body.append(f'<div id="{i}" class="clip {cls}" style="{style}" data-start="{start:.3f}" data-duration="{dur:.3f}" data-track-index="{track}">{inner}</div>')
    return i


def photo(name, start, dur, zoom=(1.0, 1.06), drift=0, track=0, origine="50% 50%", ease="none"):
    """Image plein cadre avec un mouvement continu. Renvoie l'id du clip (pour les balayages)."""
    i = uid("p")
    c = clip(f'<img id="{i}" class="ph" style="transform-origin:{origine}" src="assets/jpg/{name}.jpg">', start, dur, track=track)
    js.append(f'tl.fromTo("#{i}", {{scale:{zoom[0]}, x:0}}, {{scale:{zoom[1]}, x:{drift}, duration:{dur}, ease:"{ease}"}}, {start});')
    return c


def balayage_sortie(sel, t, dx=-180):
    js.append(f'tl.to("#{sel}", {{x:{dx}, filter:"blur(22px)", duration:0.16, ease:"power2.in"}}, {t - 0.16:.3f});')


def balayage_entree(sel, t, dx=180):
    js.append(f'tl.fromTo("#{sel}", {{x:{dx}, filter:"blur(22px)"}}, {{x:0, filter:"blur(0px)", duration:0.26, ease:"power3.out"}}, {t:.3f});')


def legende(texte, start, dur, pos="bas", taille=44, track=5, sombre=False):
    """Texte de la voix, mot par mot, calé sur la voix.
    pos : bas (légende), haut, ou centre (sur noir : les mots tombent sec, sans fondu, comme chez Sol)."""
    mots = texte.split(" ")
    ids = [uid("w") for _ in mots]
    spans = "".join(f'<span class="w" id="{w}">{html.escape(m)}</span> ' for w, m in zip(ids, mots))
    base = {"bas": "cap", "haut": "cap top", "centre": "mid"}[pos]
    inner = "mid" if pos == "centre" else "cap"
    cls = base + (" dark" if sombre else "")
    clip(f'<div class="{inner}-in" style="font-size:{taille}px">{spans}</div>', start, dur, cls=cls, track=track)
    for w, t in zip(ids, temps_mots(texte, start, dur)):
        if pos == "centre":
            js.append(f'tl.fromTo("#{w}", {{display:"none", opacity:0}}, {{display:"inline-block", opacity:1, duration:0.03}}, {t:.3f});')
        else:
            js.append(f'tl.fromTo("#{w}", {{display:"none", opacity:0, y:8}}, {{display:"inline-block", opacity:1, y:0, duration:0.14, ease:"power2.out"}}, {t:.3f});')
    return ids


def deforme(ids, t, seed=3):
    """La phrase se tord (vague, étirement, flou) dans les 0,25 s avant la coupe."""
    r = random.Random(seed)
    for k, w in enumerate(ids):
        dy = (-1) ** k * r.uniform(18, 46)
        js.append(f'tl.to("#{w}", {{y:{dy:.0f}, rotation:{r.uniform(-9, 9):.1f}, scaleY:{r.uniform(1.1, 1.7):.2f}, scaleX:{r.uniform(1.2, 1.6):.2f}, '
                  f'filter:"blur({r.uniform(1.5, 4):.1f}px)", duration:0.24, ease:"power2.in"}}, {t:.3f});')


def grand_mot(mot, start, dur, track=6, pos="centre"):
    i = uid("g")
    clip(f'<div id="{i}" class="big">{html.escape(mot)}</div>', start, dur, cls=f"center mot-{pos}", track=track)
    js.append(f'tl.fromTo("#{i}", {{scale:1.07}}, {{scale:1, duration:0.35, ease:"expo.out"}}, {start});')


def ui(inner, start, dur, fond="ui-dark", track=1, vignette=True):
    return clip(inner + ('<div class="vig"></div>' if vignette else ""), start, dur, cls=f"uiwrap {fond}", track=track)


def incline(sel, t, dur, de=(16, -12), a=(8, -5), y0=80):
    """Interface posée en perspective, la caméra continue de dériver (les écrans de Sol ne sont jamais à plat)."""
    js.append(f'tl.fromTo("#{sel}", {{rotationX:{de[0]}, rotationY:{de[1]}, y:{y0}, opacity:0, transformPerspective:1800}}, '
              f'{{rotationX:{(de[0] + a[0]) / 2}, rotationY:{(de[1] + a[1]) / 2}, y:0, opacity:1, duration:0.55, ease:"expo.out"}}, {t:.3f});')
    js.append(f'tl.to("#{sel}", {{rotationX:{a[0]}, rotationY:{a[1]}, scale:1.05, duration:{dur - 0.55:.3f}, ease:"none"}}, {t + 0.55:.3f});')


def surligne(texte, t, couleur="jaune"):
    """Coup de surligneur qui passe sur le texte au moment où on le dit."""
    i = uid("mk")
    js.append(f'tl.fromTo("#{i}", {{scaleX:0}}, {{scaleX:1, duration:0.28, ease:"power2.out"}}, {t:.3f});')
    return f'<span class="hl"><i class="mk {couleur}" id="{i}"></i><span class="hlt">{texte}</span></span>'


def ecran(video, start, dur, rate=1.0, track=2, masque=False, entree="bas", sortie=True):
    """Capture réelle d'Alice dans un écran flottant, halo vert ; entrée/sortie en balayage flou, caméra qui dérive."""
    i, h, v = uid("s"), uid("h"), uid("v")
    clip(f'<div id="{h}" class="halo"></div><div id="{i}" class="screen"></div>', start, dur, cls="light", track=track)
    body.append(f'<video id="{v}" class="scrvid{" fade" if masque else ""}" src="assets/video/{video}.mp4" muted playsinline '
                f'data-start="{start:.3f}" data-duration="{dur:.3f}" data-playback-rate="{rate}" data-track-index="{track + 1}"></video>')
    for el in (i, v):
        if entree == "bas":
            js.append(f'tl.fromTo("#{el}", {{opacity:0, y:60}}, {{opacity:1, y:0, duration:0.6, ease:"expo.out"}}, {start});')
        else:
            balayage_entree(el, start, dx=200)
        js.append(f'tl.fromTo("#{el}", {{scale:0.985}}, {{scale:1.025, duration:{dur}, ease:"none"}}, {start});')
        if sortie:
            balayage_sortie(el, start + dur, dx=-200)
    js.append(f'tl.fromTo("#{h}", {{opacity:0, scale:0.9, rotation:0}}, {{opacity:1, scale:1.05, rotation:40, duration:{dur}, ease:"none"}}, {start});')


# =================================================================== 0:00 le hook
# 0,2 s de trait lumineux, puis 4 flashs (feu, cellule, Terre, doigt) : l'évolution en une seconde, avant le moindre mot.
clip('<div class="strip" id="strip"></div>', 0.0, 0.18, track=1)
js.append('tl.fromTo("#strip", {scaleX:0.05, opacity:0}, {scaleX:1, opacity:1, duration:0.14, ease:"expo.out"}, 0.0);')
flashs = [("hook_braise", 0.18), ("hook_cellule", 0.38), ("hook_terre", 0.58), ("hook_main", 0.80)]
for k, (img, t) in enumerate(flashs):
    fin = flashs[k + 1][1] if k + 1 < len(flashs) else 1.0
    photo(img, t, fin - t, zoom=(1.22, 1.0), ease="power2.out")

legende("Tout ce qu'on fabrique évolue.", 1.0, 1.95, pos="centre", taille=56)
mots_choix = legende("Ce n'est pas un choix.", 3.0, 2.0, pos="centre", taille=56)
deforme(mots_choix, 4.76)

# =================================================================== 0:05 la lignée
# Comme chez Sol, chaque époque est montrée avec le SUPPORT de son époque : gravure ou peinture, photo d'archive N&B,
# couleur passée au flash, photo produit sur fond uni — et, pour la dernière, un vrai écran construit ici en HTML.
# Les cadrages changent (pleine page, objet détouré, collage) et le grand mot change de hauteur d'une lignée à l'autre.
ROUTE = '<polyline points="{p}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" pathLength="1" id="{i}"/>'


def plan_collage(t0, dur):
    """Cartes, années 70-2000 : plan papier, vue satellite, carte de randonnée posés en vrac, un trajet rouge se trace dessus."""
    i, r = uid("col"), uid("rt")
    pieces = [("piece_plan", 50, 360, 420, 520, -5), ("piece_sat", 360, 300, 380, 480, 3), ("piece_topo", 640, 420, 390, 470, -2)]
    html_p = "".join(f'<img class="piece" id="{i}{k}" src="assets/jpg/{n}.jpg" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;transform:rotate({a}deg)">'
                     for k, (n, x, y, w, h, a) in enumerate(pieces))
    svg = f'<svg class="route" viewBox="0 0 1080 1350">{ROUTE.format(p="110,820 260,700 330,760 520,560 600,640 760,520 900,690 980,610", c="#E5484D", w=12, i=r)}</svg>'
    clip(f'<div class="collage">{html_p}{svg}</div>', t0, dur, cls="noir", track=0)
    for k in range(3):
        js.append(f'tl.fromTo("#{i}{k}", {{opacity:0, y:40, scale:1.08}}, {{opacity:1, y:0, scale:1, duration:0.18, ease:"expo.out"}}, {t0 + k * 0.06:.3f});')
    js.append(f'tl.fromTo("#{r}", {{strokeDasharray:1, strokeDashoffset:1}}, {{strokeDashoffset:0, duration:{dur - 0.15:.2f}, ease:"power1.inOut"}}, {t0 + 0.12:.3f});')


def plan_gps(t0, dur):
    """Cartes, aujourd'hui : un téléphone, la vue satellite, l'itinéraire qui avance."""
    r, dot = uid("rt"), uid("dot")
    svg = f'<svg class="route" viewBox="0 0 560 1180">{ROUTE.format(p="280,1050 280,860 170,760 210,560 380,430 330,250", c="#2F7BF6", w=16, i=r)}<circle id="{dot}" cx="330" cy="250" r="20" fill="#fff" stroke="#2F7BF6" stroke-width="8"/></svg>'
    clip(f'<div class="phone"><img src="assets/jpg/piece_sat.jpg">{svg}<div class="eta"><b>14 min</b><span>Arrivée 18:42 · 6,2 km</span></div></div>', t0, dur, cls="center gris", track=0)
    js.append(f'tl.fromTo("#{r}", {{strokeDasharray:1, strokeDashoffset:1}}, {{strokeDashoffset:0, duration:0.4, ease:"power2.out"}}, {t0:.3f});')
    js.append(f'tl.fromTo("#{dot}", {{scale:0, transformOrigin:"50% 50%"}}, {{scale:1, duration:0.2, ease:"back.out(3)"}}, {t0 + 0.3:.3f});')


def plan_lecteur(t0, dur):
    """Musique, aujourd'hui : un lecteur, la pochette, la barre qui avance."""
    b = uid("bar")
    clip(f'<div class="player"><div class="cover"><img src="assets/jpg/musique_m.jpg"></div><div class="ttl"><b>Mix 98 — face A</b><span>Lecture en cours</span></div>'
         f'<div class="prog"><i id="{b}"></i></div><div class="tm"><span>1:22</span><span>-1:51</span></div>'
         f'<div class="ctl"><span class="prev"></span><span class="pp"><i></i><i></i></span><span class="next"></span></div></div>', t0, dur, cls="center lecteur", track=0)
    js.append(f'tl.fromTo("#{b}", {{width:"42%"}}, {{width:"47%", duration:{dur}, ease:"none"}}, {t0:.3f});')


# (nom ou fonction, zoom de départ→arrivée, origine, rotation) ; position du grand mot
LIGNEES = [
    ("Lumière", "haut", [("lumiere_0", (1.0, 1.05)), ("lumiere_a", (1.04, 1.09)), ("lumiere_m", (1.0, 1.06)), ("lumiere_b", (1.0, 1.04))]),
    ("Cartes", "haut", [("carte_0", (1.0, 1.06)), ("carte_a", (1.05, 1.1)), (plan_collage,), (plan_gps,)]),
    ("Argent", "centre", [("argent_0", (1.25, 1.35)), ("argent_a", (1.0, 1.06)), ("argent_m", (1.05, 1.1)), ("argent_b", (1.1, 1.15))]),
    ("Musique", "centre", [("musique_0", (1.0, 1.05)), ("musique_a", (1.05, 1.05), "50% 50%", 50), ("musique_m", (1.2, 1.28)), (plan_lecteur,)]),
    ("Téléphone", "bas", [("telephone_0", (1.0, 1.05)), ("telephone_a", (1.04, 1.1)), ("telephone_m", (1.6, 1.7)), ("telephone_b", (1.1, 1.16))]),
    ("Ordinateur", "bas", [("ordi_0", (1.0, 1.06)), ("ordi_a", (1.15, 1.22)), ("ordi_m", (1.0, 1.06)), ("ordi_b", (1.1, 1.18))]),
]
t, d = 5.0, 14.0 / 6
for mot, pos, plans in LIGNEES:
    for j, pl in enumerate(plans):
        t0, dj = t + j * d / 4, d / 4
        if callable(pl[0]):
            pl[0](t0, dj)
            continue
        nom, zoom = pl[0], pl[1]
        origine = pl[2] if len(pl) > 2 else "50% 50%"
        c = photo(nom, t0, dj, zoom=zoom, origine=origine)
        if len(pl) > 3:   # le vinyle tourne
            js.append(f'tl.fromTo("#{c} img", {{rotation:0}}, {{rotation:{pl[3]}, duration:{dj:.3f}, ease:"none"}}, {t0:.3f});')
    grand_mot(mot, t, d, pos=pos)
    t += d

# =================================================================== 0:19 et ça ?
c_lettre = photo("lettre_main", 19.0, 2.0, zoom=(1.0, 1.32), origine="62% 24%", ease="power1.in")
legende("Et ça ?", 19.0, 2.0)
balayage_sortie(c_lettre, 21.0)

# Oh, ça a évolué. Sans arrêt. — texte centré, et les époques de la candidature volent autour (collage de Sol).
clip("", 21.0, 3.0, cls="noir", track=0)
legende("Oh, ça a évolué. Sans arrêt.", 21.0, 3.0, pos="centre", taille=56)
COLLAGE = [
    ('<img src="assets/jpg/lettre_machine.jpg">', 40, 70, 300, -7, 21.15, (-500, -100)),
    ('<div class="mini"><b>Objet : Candidature spontanée</b><span>Madame, Monsieur, veuillez trouver ci-joint mon CV et ma lettre…</span><em>CV.pdf · Lettre.pdf</em></div>', 610, 70, 420, 5, 21.45, (500, -80)),
    ('<img src="assets/jpg/lettre_imprimee.jpg">', 60, 880, 280, 6, 21.8, (-400, 300)),
    ('<div class="mini"><b>Postuler · Étape 3 sur 7</b><span class="bars"><i></i><i></i><i class="s"></i></span><em>Expériences professionnelles *</em></div>', 590, 900, 430, -5, 22.1, (500, 250)),
    ('<img src="assets/jpg/lettre_main.jpg">', 400, 180, 240, 3, 22.45, (0, -500)),
    ('<img src="assets/cv-camille.png">', 360, 960, 250, -3, 22.8, (0, 500)),
    ('<div class="mini"><b>Offres d\'emploi · 2 341 résultats</b><span>Assistant(e) marketing — Lyon</span><span>Chargé(e) RH — Paris</span></div>', 740, 400, 320, 8, 23.1, (500, 0)),
    ('<div class="mini ok"><b>✓ Votre candidature a bien été reçue.</b><span>Nous reviendrons vers vous si votre profil…</span></div>', -20, 430, 360, -4, 23.35, (-500, 0)),
]
for inner, x, y, w, rot, t0, (dx, dy) in COLLAGE:
    i = uid("pc")
    clip(f'<div class="pc" id="{i}" style="left:{x}px;top:{y}px;width:{w}px">{inner}</div>', t0, 24.0 - t0, track=4)
    js.append(f'tl.fromTo("#{i}", {{x:{dx}, y:{dy}, rotation:{rot * 3}, opacity:0}}, {{x:0, y:0, rotation:{rot}, opacity:1, duration:0.45, ease:"expo.out"}}, {t0});')
    js.append(f'tl.to("#{i}", {{y:"-=14", duration:{24.0 - t0 - 0.45:.2f}, ease:"none"}}, {t0 + 0.45:.2f});')

# =================================================================== 0:24 ce qu'elle a appris — interfaces inclinées
mid_ = uid("mail")
ui(f'<div class="card" id="{mid_}"><div class="ftitle">Nouveau message</div><div class="lab">À</div><div class="field">recrutement@agence-lumen.fr</div>'
   f'<div class="lab">Objet</div><div class="field">Candidature — Assistant(e) marketing</div><div class="chips"><span>CV.pdf</span><span>Lettre.pdf</span></div>'
   f'<div class="btn" id="{mid_}b">Envoyer</div><div class="toast" id="{mid_}t">✓ Envoyé · Lyon → Paris en 0,4 s</div>'
   f'<svg class="cur" id="{mid_}c" viewBox="0 0 24 24"><path d="M3 2l7 19 2.5-7.5L20 11z" fill="#111" stroke="#fff" stroke-width="1.5"/></svg></div>',
   24.0, 2.3, fond="ui-grey")
incline(mid_, 24.0, 2.3, de=(18, 14), a=(9, 6))
js.append(f'tl.fromTo("#{mid_}c", {{x:-420, y:-300}}, {{x:0, y:0, duration:0.6, ease:"power2.inOut"}}, 24.3);')
js.append(f'tl.fromTo("#{mid_}b", {{scale:1}}, {{scale:0.94, duration:0.08, yoyo:true, repeat:1}}, 24.92);')
js.append(f'tl.fromTo("#{mid_}t", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:0.3}}, 25.1);')
legende("Elle a appris à traverser le pays en un clic.", 24.0, 2.3)

# « à entrer dans des formulaires » : 4 formulaires en 2 s, le même champ surligné à chaque fois (la répétition = l'ennui).
for k, (boite, poste) in enumerate([("Agence Lumen", "Assistant(e) marketing"), ("Groupe Vernet", "Chargé(e) RH"),
                                     ("Studio Alto", "Assistant(e) communication"), ("Maison Ferrand", "Business developer junior")]):
    t0 = 26.3 + k * 0.525
    fid, tid = uid("f"), uid("t")
    ui(f'<div class="card form" id="{fid}"><div class="ftitle">Postuler · {poste} — {boite}</div>'
       f'<div class="lab">Nom</div><div class="field">Camille Martin</div>'
       f'<div class="lab">{surligne("Expériences professionnelles <b>*</b>", t0 + 0.08)}</div>'
       f'<div class="field tall"><span class="typed" id="{tid}">Stage de 6 mois chez une PME de cosmétiques : gestion des réseaux sociaux, création de contenus…</span></div>'
       f'<div class="lab">Lettre de motivation <b>*</b></div><div class="field up">Déposer un fichier</div></div>', t0, 0.525, fond="ui-grey")
    sgn = 1 if k % 2 == 0 else -1
    js.append(f'tl.fromTo("#{fid}", {{rotationX:14, rotationY:{-12 * sgn}, scale:1.0, transformPerspective:1800}}, '
              f'{{rotationX:10, rotationY:{-8 * sgn}, scale:1.06, duration:0.525, ease:"none"}}, {t0:.3f});')
    js.append(f'tl.fromTo("#{tid}", {{clipPath:"inset(0 100% 0 0)"}}, {{clipPath:"inset(0 35% 0 0)", duration:0.45, ease:"none"}}, {t0 + 0.05:.3f});')
legende("À entrer dans des formulaires,", 26.3, 2.1)

pid = uid("pdf")
ui(f'<div class="pdf" id="{pid}"><div class="pdfdoc"><img src="assets/cv-camille.png"></div><div class="pdfname">CV_Camille_final_v3_DEF.pdf</div></div>', 28.4, 2.2, fond="ui-dark")
js.append(f'tl.fromTo("#{pid}", {{scale:1.35, opacity:0, rotationY:-24, transformPerspective:1800}}, {{scale:0.92, opacity:1, rotationY:-6, duration:2.2, ease:"power2.out"}}, 28.4);')
legende("à tenir dans un PDF,", 28.4, 2.2)

rows = "".join(f'<div class="row"><span>Candidat·e {k}</span><span class="bar"><i style="width:{s}%"></i></span><span>{s} %</span></div>'
               for k, s in [(1281, 88), (1282, 76), (1283, 63)])
aid = uid("ats")
ui(f'<div class="card ats" id="{aid}"><div class="ftitle">Tri automatique · 1 284 candidatures</div>{rows}'
   f'<div class="row rej"><span>Camille M.</span><span class="bar"><i style="width:41%"></i></span><span>{surligne("Rejeté automatiquement", 31.5, "rouge")}</span></div></div>', 30.6, 2.2, fond="ui-grey")
incline(aid, 30.6, 2.2, de=(22, -16), a=(12, -8))
legende("à se faire trier par des logiciels,", 30.6, 2.2)

entreprises = ["Agence Lumen", "Groupe Vernet", "Studio Alto", "Maison Ferrand", "Kélia Conseil", "Nordis", "Atelier Brume", "Orféa", "Cap Horizon"]
mails = "".join(f'<div class="mail" id="m{k}x"><b>{e}</b><span>Suite à votre candidature — Nous avons le regret de vous informer…</span></div>'
                for k, e in enumerate(entreprises))
iid = uid("inb")
ui(f'<div class="card inbox" id="{iid}">{mails}</div>', 32.8, 2.4, fond="ui-grey")
incline(iid, 32.8, 2.4, de=(20, 14), a=(14, 8))
for k in range(len(entreprises)):
    js.append(f'tl.fromTo("#m{k}x", {{opacity:0, x:-30}}, {{opacity:1, x:0, duration:0.2}}, {32.8 + k * 0.12:.3f});')
legende("à se faire refuser sans un mot.", 32.8, 2.4)

# =================================================================== 0:35 la thèse — compteur, puis pluie de CV
icid = uid("ic")
badges = [("12", 35.2), ("87", 35.75), ("340", 36.3), ("1 284", 36.85)]
bhtml = "".join(f'<div class="badge" id="{icid}b{k}">{v}</div>' for k, (v, _) in enumerate(badges))
clip(f'<div class="appicon" id="{icid}"><div class="doc"><i></i><i></i><i></i><i class="s"></i></div>{bhtml}</div>', 35.2, 2.3, cls="center noir", track=1)
js.append(f'tl.fromTo("#{icid}", {{scale:0.7, opacity:0}}, {{scale:1, opacity:1, duration:0.4, ease:"back.out(2)"}}, 35.2);')
js.append(f'tl.to("#{icid}", {{scale:1.55, duration:1.7, ease:"power1.in"}}, 35.6);')
for k, (v, t0) in enumerate(badges):
    js.append(f'tl.fromTo("#{icid}b{k}", {{opacity:0, scale:0.4}}, {{opacity:1, scale:1, duration:0.18, ease:"back.out(3)"}}, {t0});')
    if k + 1 < len(badges):
        js.append(f'tl.to("#{icid}b{k}", {{opacity:0, duration:0.02}}, {badges[k + 1][1]});')
js.append(f'tl.to("#{icid}", {{scale:2.6, opacity:0, filter:"blur(16px)", duration:0.2, ease:"power2.in"}}, 37.3);')

r = random.Random(7)
papiers = []
for k in range(58):
    i = uid("pp")
    couche = k // 12
    x, y = r.uniform(-30, 1020), 1350 - 120 - couche * 62 - r.uniform(0, 30)
    t0 = 37.5 + k * 0.026 + r.uniform(0, 0.05)
    papiers.append(f'<div class="paper" id="{i}" style="left:{x:.0f}px;top:{y:.0f}px"></div>')
    js.append(f'tl.fromTo("#{i}", {{y:{-y - 200:.0f}, rotation:{r.uniform(-90, 90):.0f}, opacity:1}}, {{y:0, rotation:{r.uniform(-25, 25):.0f}, duration:{r.uniform(0.45, 0.7):.2f}, ease:"power2.in"}}, {t0:.3f});')
clip("".join(papiers), 37.5, 1.9, cls="pluie", track=1)
legende("Chaque étape l'a rendue plus facile à trier.", 35.2, 4.2, pos="haut", taille=46)

# L'image IA reste petite, encadrée sur noir, comme une archive : le cerveau la scrute moins.
fr1, fr2 = uid("fr"), uid("fr")
clip(f'<div class="frame" id="{fr1}"><img src="assets/jpg/jeune_nuit.jpg"></div>', 39.4, 2.1, cls="noir", track=0)
js.append(f'tl.fromTo("#{fr1} img", {{scale:1.0}}, {{scale:1.06, duration:2.1, ease:"none"}}, 39.4);')
clip(f'<div class="frame" id="{fr2}"><img src="assets/jpg/jeune_nuit.jpg" style="transform-origin:52% 50%"></div>', 41.5, 3.5, cls="noir", track=0)
js.append(f'tl.fromTo("#{fr2} img", {{scale:1.9}}, {{scale:2.05, duration:3.5, ease:"none"}}, 41.5);')
js.append(f'tl.fromTo("#{fr2}", {{scale:1.0}}, {{scale:1.04, duration:3.5, ease:"none"}}, 41.5);')
legende("Aucune, en cinquante ans,", 39.4, 2.1)
legende("ne l'a rendue plus facile à faire.", 41.5, 3.5)

# =================================================================== 0:45 tout existe déjà — les offres s'empilent
offres = [("Assistant(e) marketing", "Agence Lumen · Lyon · Alternance"), ("Chargé(e) RH", "Groupe Vernet · Paris · CDD"),
          ("Business developer junior", "Nordis · Lille · CDI"), ("Assistant(e) communication", "Studio Alto · Nantes · Stage"),
          ("Data analyst junior", "Orféa · Toulouse · CDI"), ("Chargé(e) de projet", "Cap Horizon · Bordeaux · Alternance"),
          ("Community manager", "Atelier Brume · Paris · Stage"), ("Assistant(e) commercial", "Kélia Conseil · Rennes · Alternance")]
stk = uid("stk")
notifs = "".join(f'<div class="notif" id="{stk}n{k}"><div class="nic">{b[0]}</div><div><b>Nouvelle offre · {a}</b><span>{b}</span></div><em>maintenant</em></div>'
                 for k, (a, b) in enumerate(offres))
ui(f'<div class="stack" id="{stk}">{notifs}</div>', 45.0, 8.0, fond="ui-violet", vignette=False)
js.append(f'tl.fromTo("#{stk}", {{rotationY:-14, rotationX:8, scale:0.96, transformPerspective:1800}}, {{rotationY:-6, rotationX:4, scale:1.05, duration:8, ease:"none"}}, 45.0);')
for k in range(len(offres)):
    js.append(f'tl.fromTo("#{stk}n{k}", {{opacity:0, x:260}}, {{opacity:1, x:0, duration:0.4, ease:"expo.out"}}, {45.15 + k * 0.3:.3f});')
cvid = uid("cv")
clip(f'<img id="{cvid}" class="cvfloat" src="assets/cv-camille.png">', 48.1, 4.9, track=2)
js.append(f'tl.fromTo("#{cvid}", {{opacity:0, y:420, rotation:-14}}, {{opacity:1, y:0, rotation:-3, duration:0.6, ease:"expo.out"}}, 48.1);')
js.append(f'tl.to("#{cvid}", {{y:-30, rotation:-1, duration:4.3, ease:"none"}}, 48.7);')
legende("Les offres sont là.", 45.0, 3.1)
legende("Ton CV aussi.", 48.1, 2.0)
legende("Tout ce qu'il faut existe déjà.", 50.1, 2.9)

fid2 = uid("f")
champs = "".join(f'<span class="typed rep" id="{fid2}t{k}">Stage de 6 mois chez une PME de cosmétiques : gestion des réseaux sociaux…</span>' for k in range(3))
ui(f'<div class="card form" id="{fid2}"><div class="ftitle">Candidature <span class="count" id="{fid2}c0">47</span><span class="count" id="{fid2}c1">48</span><span class="count" id="{fid2}c2">49</span></div>'
   f'<div class="lab">{surligne("Expériences professionnelles <b>*</b>", 53.15)}</div><div class="field tall">{champs}</div><div class="btn">Envoyer</div></div>', 53.0, 3.6, fond="ui-violet")
incline(fid2, 53.0, 3.6, de=(16, 12), a=(8, 5))
for k in range(3):
    t0 = 53.0 + k * 1.1
    js.append(f'tl.fromTo("#{fid2}t{k}", {{clipPath:"inset(0 100% 0 0)", opacity:1}}, {{clipPath:"inset(0 0% 0 0)", duration:0.85, ease:"none"}}, {t0});')
    js.append(f'tl.fromTo("#{fid2}c{k}", {{opacity:0, scale:1.6}}, {{opacity:1, scale:1, duration:0.15}}, {t0});')
    if k < 2:
        js.append(f'tl.to(["#{fid2}t{k}", "#{fid2}c{k}"], {{opacity:0, duration:0.04}}, {t0 + 1.05});')
legende("Et c'est encore toi qui recopies. Une par une.", 53.0, 3.6)

# =================================================================== 0:56 la bascule : le point devient un œil
# Centre du point mesuré une fois dans Chromium (Geist 500, 72 px, centré) par mesure_point.cjs → point.json.
POINT = (540, 675)
if (ROOT / "point.json").exists():
    POINT = tuple(ast.literal_eval((ROOT / "point.json").read_text()))
OEIL1 = (410, 675)       # centre du premier œil de .eyesbig (svg 520 px centré, cx = 15/60)
jm = uid("jm")
tj = temps_mots("Jusqu'à maintenant.", 56.6, 2.4)
clip(f'<div class="mid-in jm" style="font-size:72px"><span class="w" id="{jm}a">Jusqu\'à</span> <span class="w" id="{jm}b">maintenant</span><span class="dot" id="{jm}d"></span></div>',
     56.6, 2.5, cls="mid", track=5)
js.append(f'tl.fromTo("#{jm}a", {{display:"none", opacity:0}}, {{display:"inline-block", opacity:1, duration:0.03}}, {tj[0]:.3f});')
js.append(f'tl.fromTo(["#{jm}b", "#{jm}d"], {{display:"none", opacity:0}}, {{display:"inline-block", opacity:1, duration:0.03}}, {tj[1]:.3f});')
js.append(f'tl.to(["#{jm}a", "#{jm}b"], {{opacity:0, filter:"blur(14px)", y:-10, duration:0.35, ease:"power2.in"}}, 58.25);')
js.append(f'tl.to("#{jm}d", {{x:{OEIL1[0] - POINT[0]:.1f}, y:{OEIL1[1] - POINT[1]:.1f}, scale:5, backgroundColor:"#2FBF86", duration:0.6, ease:"power3.inOut"}}, 58.3);')

EYES = ('<svg viewBox="0 0 60 30"><circle id="e1" cx="15" cy="15" r="10" fill="none" stroke="#006045" stroke-width="4" pathLength="1"/>'
        '<circle id="e2" cx="45" cy="15" r="10" fill="none" stroke="#006045" stroke-width="4" pathLength="1"/></svg>')
clip(f'<div class="eyesbig" id="eyes0">{EYES.replace("e1", "e1a").replace("e2", "e2a").replace("#006045", "#2FBF86")}</div>', 58.9, 4.8, cls="center", track=2)
js.append('tl.fromTo("#e1a", {scale:0.12, transformOrigin:"50% 50%"}, {scale:1, duration:0.4, ease:"back.out(1.6)"}, 58.9);')
js.append(f'tl.to("#{jm}d", {{opacity:0, duration:0.12}}, 58.92);')
js.append('tl.fromTo("#e2a", {opacity:0}, {opacity:1, duration:0.01}, 59.4);')
js.append('tl.fromTo("#e2a", {strokeDasharray:1, strokeDashoffset:1}, {strokeDashoffset:0, duration:1.6, ease:"power2.inOut"}, 59.4);')
js.append('tl.fromTo("#eyes0", {scale:1.0}, {scale:1.14, duration:4.8, ease:"none"}, 58.9);')
legende("Voici la première évolution de l'autre moitié de la candidature :", 59.0, 3.2, taille=40)
legende("celle de celui qui cherche.", 62.3, 1.4, taille=40)

# 1:03.5 flash blanc → logo, le nom tapé lettre à lettre à côté des yeux
fl = uid("fl")
clip(f'<div class="flare" id="{fl}"></div>', 63.5, 0.5, track=7)
js.append(f'tl.fromTo("#{fl}", {{scale:0.05, opacity:1}}, {{scale:3.2, opacity:1, duration:0.42, ease:"expo.in"}}, 63.5);')
lid = uid("logo")
lettres = "".join(f'<span class="w" id="{lid}l{k}">{c}</span>' for k, c in enumerate("Alice"))
clip(f'<div class="lock" id="{lid}"><div class="eyes" id="{lid}e">{EYES}</div><div class="name">{lettres}</div></div>', 64.0, 2.0, cls="center light", track=3)
js.append(f'tl.fromTo("#{lid}", {{scale:1.25}}, {{scale:1, duration:0.6, ease:"expo.out"}}, 64.0);')
for k in range(5):
    js.append(f'tl.fromTo("#{lid}l{k}", {{opacity:0}}, {{opacity:1, duration:0.02}}, {64.35 + k * 0.07:.2f});')
js.append(f'tl.to("#{lid}", {{y:-380, scale:0.55, opacity:0, duration:0.4, ease:"power3.in"}}, 65.6);')

# =================================================================== 1:06 le produit
# Extraits préparés par prep_ecrans.py : cadre fixe qui ne coupe aucun texte, chaque extrait = une action entière.
ecran("e_demande", 66.0, 3.1, entree="bas")
ecran("e_reponse", 69.1, 3.5, entree="droite")
legende("Elle cherche les offres faites pour toi, et prépare tout.", 66.0, 6.6, taille=40, sombre=True)
ecran("e_offres", 72.6, 2.6, masque=True, entree="droite")
legende("L'offre, trouvée.", 72.6, 2.6, sombre=True)
ecran("e_cv", 75.2, 3.0, entree="droite")
legende("Le CV, adapté.", 75.2, 3.0, sombre=True)
ecran("e_formulaire", 78.2, 3.0, entree="droite")
legende("Le formulaire, rempli.", 78.2, 3.0, sombre=True)
ecran("e_accord", 81.2, 3.0, entree="droite")
legende("Tout est prêt.", 81.2, 1.4, sombre=True)
legende("Rien ne part sans ton accord.", 82.6, 3.0, sombre=True)
ecran("e_envoye", 84.2, 3.0, entree="droite", sortie=False)
clip('<div class="halo still"></div>', 87.2, 0.8, cls="light", track=2)

# =================================================================== 1:28 le musée
photo("musee_large", 88.0, 2.3, zoom=(1.0, 1.12))
photo("musee_large", 90.3, 2.2, zoom=(1.35, 1.48), origine="62% 52%")
legende("Tout ce qu'on fabrique trouve sa forme suivante.", 88.0, 4.5)
photo("musee_machine", 92.5, 2.0, zoom=(1.0, 1.1))
photo("musee_machine", 94.5, 2.0, zoom=(1.4, 1.55), origine="40% 55%")
legende("Le recrutement a mis cinquante ans à évoluer.", 92.5, 4.0)
photo("musee_alice", 96.5, 2.5, zoom=(1.0, 1.12), origine="50% 48%")
# on entre dans l'écran vert de l'ordinateur posé sur le socle, jusqu'au blanc du carton
photo("musee_alice", 99.0, 4.0, zoom=(1.12, 3.4), origine="50% 47%", ease="power2.in")
blanc = uid("blanc")
clip(f'<div id="{blanc}" class="blanc"></div>', 101.4, 1.6, track=7)
js.append(f'tl.fromTo("#{blanc}", {{opacity:0}}, {{opacity:1, duration:1.5, ease:"power2.in"}}, 101.4);')
legende("La recherche commence aujourd'hui.", 96.5, 4.9)

# =================================================================== 1:43 carton : les yeux d'abord, puis l'adresse, puis un clin d'œil
fid3 = uid("fin")
clip(f'<div class="fin"><div class="eyes small" id="{fid3}e">{EYES.replace("e1", "e1b").replace("e2", "e2b")}</div>'
     f'<div class="url" id="{fid3}u">alice-agent.fr</div><div class="sub" id="{fid3}s">Gratuit pour commencer</div></div>', 103.0, 5.0, cls="center light", track=3)
js.append(f'tl.fromTo("#{fid3}e", {{scale:0.5, opacity:0}}, {{scale:1, opacity:1, duration:0.5, ease:"back.out(1.8)"}}, 103.0);')
js.append(f'tl.fromTo("#{fid3}u", {{opacity:0, y:-60}}, {{opacity:1, y:0, duration:0.5, ease:"expo.out"}}, 103.4);')
js.append(f'tl.fromTo("#{fid3}s", {{opacity:0, y:-30}}, {{opacity:1, y:0, duration:0.5, ease:"expo.out"}}, 105.3);')
js.append(f'tl.to("#{fid3}e svg", {{scaleY:0.12, duration:0.08, yoyo:true, repeat:1, ease:"power1.inOut"}}, 106.4);')

FONTS = "".join(f'@font-face {{ font-family: "Geist"; src: url("assets/fonts/Geist-{n}.woff2") format("woff2"); font-weight: {w}; }}\n'
                for n, w in [("Regular", 400), ("Medium", 500), ("SemiBold", 600), ("Bold", 700)])

STYLE = FONTS + """
* { margin: 0; padding: 0; box-sizing: border-box; }
body { background: #000; }
#root { position: relative; width: 100%; height: 100%; overflow: hidden; background: #000; font-family: "Geist", sans-serif; color: #F5F5F2; }
.clip { position: absolute; inset: 0; overflow: hidden; }
.ph { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }
.center { display: flex; align-items: center; justify-content: center; }
.light { background: #F4F3EF; }
.noir { background: #000; }
.strip { position: absolute; left: 0; right: 0; top: 660px; height: 30px; background: linear-gradient(90deg, transparent, #fff 30%, #cfe 50%, #fff 70%, transparent);
         filter: blur(6px); }
.mot-haut { align-items: flex-start; padding-top: 170px; } .mot-bas { align-items: flex-end; padding-bottom: 190px; }
.gris { background: #E9E9E6; } .lecteur { background: linear-gradient(180deg, #3B2A4A, #141018); }
.collage, .route { position: absolute; inset: 0; width: 100%; height: 100%; }
.piece { position: absolute; object-fit: cover; box-shadow: 0 20px 60px rgba(0,0,0,0.7); }
.phone { position: relative; width: 560px; height: 1180px; border-radius: 76px; border: 16px solid #111; overflow: hidden; box-shadow: 0 40px 100px rgba(0,0,0,0.35); }
.phone img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }
.eta { position: absolute; left: 22px; right: 22px; bottom: 22px; background: #fff; color: #111; border-radius: 30px; padding: 26px 30px; display: flex; flex-direction: column; gap: 6px; }
.eta b { font-size: 40px; } .eta span { font-size: 24px; color: #666; }
.player { width: 760px; display: flex; flex-direction: column; color: #fff; }
.cover { width: 760px; height: 760px; border-radius: 22px; overflow: hidden; box-shadow: 0 30px 90px rgba(0,0,0,0.6); }
.cover img { width: 100%; height: 100%; object-fit: cover; transform: scale(1.25); }
.ttl { margin-top: 44px; display: flex; flex-direction: column; gap: 8px; } .ttl b { font-size: 40px; } .ttl span { font-size: 26px; color: rgba(255,255,255,0.6); }
.prog { margin-top: 34px; height: 8px; border-radius: 4px; background: rgba(255,255,255,0.25); } .prog i { display: block; height: 100%; border-radius: 4px; background: #fff; }
.tm { display: flex; justify-content: space-between; margin-top: 12px; font-size: 20px; color: rgba(255,255,255,0.6); }
.ctl { margin-top: 30px; display: flex; align-items: center; justify-content: center; gap: 90px; }
.prev, .next { width: 0; height: 0; border-top: 22px solid transparent; border-bottom: 22px solid transparent; }
.prev { border-right: 34px solid #fff; } .next { border-left: 34px solid #fff; }
.pp { width: 130px; height: 130px; border-radius: 50%; background: #fff; display: flex; align-items: center; justify-content: center; gap: 16px; }
.pp i { display: block; width: 14px; height: 46px; background: #141018; border-radius: 3px; }
.big { font-size: 190px; font-weight: 600; letter-spacing: -0.05em; color: #fff; text-shadow: 0 6px 60px rgba(0,0,0,0.55); }
.cap { display: flex; align-items: flex-end; justify-content: center; padding: 0 80px 110px; pointer-events: none;
       background: linear-gradient(to top, rgba(0,0,0,0.55), rgba(0,0,0,0) 28%); }
.cap.top { align-items: flex-start; padding-top: 120px; background: none; }
.cap-in, .mid-in { text-align: center; font-weight: 500; letter-spacing: -0.01em; line-height: 1.25; text-shadow: 0 2px 16px rgba(0,0,0,0.6); }
.mid { display: flex; align-items: center; justify-content: center; padding: 0 110px; }
.mid-in { font-weight: 500; letter-spacing: -0.03em; }
.dark .cap-in, .dark .mid-in { color: #161616; text-shadow: none; }
.cap.dark { background: none; padding-bottom: 70px; }
.blanc { background: #F4F3EF; }
.w { display: inline-block; opacity: 0; }
.dot { display: inline-block; width: 14px; height: 14px; border-radius: 50%; background: #F5F5F2; margin-left: 4px; opacity: 0; }
/* collage */
.pc { position: absolute; }
.pc img { display: block; width: 100%; border: 10px solid #fff; box-shadow: 0 30px 80px rgba(0,0,0,0.6); }
.mini { background: #fff; color: #1b1b1b; border-radius: 14px; padding: 22px 24px; display: flex; flex-direction: column; gap: 10px; font-size: 20px;
        box-shadow: 0 30px 80px rgba(0,0,0,0.6); }
.mini span { color: #666; } .mini em { font-style: normal; color: #888; font-size: 18px; }
.mini.ok b { color: #0E7A5A; }
.bars { display: flex; flex-direction: column; gap: 8px; } .bars i { display: block; height: 16px; border-radius: 4px; background: #eee; } .bars i.s { width: 60%; }
/* interfaces */
.chips { display: flex; gap: 12px; margin-top: 18px; } .chips span { background: #f0f0f0; border-radius: 8px; padding: 10px 16px; font-size: 22px; }
.toast { margin-top: 20px; text-align: center; color: #0E7A5A; font-weight: 600; font-size: 26px; }
.uiwrap { display: flex; align-items: center; justify-content: center; }
.vig { position: absolute; inset: 0; background: radial-gradient(ellipse at 50% 48%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.6) 100%); pointer-events: none; }
.ui-dark { background: #0b0b0c; }
.ui-grey { background: #1b1c1e; }
.ui-violet { background: radial-gradient(ellipse at 30% 20%, #3a2b52, #120d1a 70%); }
.card { position: relative; background: #fff; color: #1b1b1b; border-radius: 28px; padding: 48px; width: 940px; box-shadow: 0 40px 120px rgba(0,0,0,0.5); font-size: 28px; }
.ftitle { font-weight: 600; font-size: 30px; margin-bottom: 26px; position: relative; }
.lab { font-size: 22px; color: #555; margin: 18px 0 8px; } .lab b { color: #c33; }
.field { border: 1.5px solid #d6d6d6; border-radius: 12px; padding: 16px 18px; position: relative; min-height: 60px; }
.field.tall { min-height: 170px; line-height: 1.4; } .field.up { color: #888; border-style: dashed; }
.typed { display: block; } .rep { position: absolute; left: 18px; right: 18px; top: 16px; }
.btn { margin-top: 28px; background: #1b1b1b; color: #fff; border-radius: 12px; padding: 18px; text-align: center; font-weight: 600; }
.cur { position: absolute; right: 300px; bottom: 96px; width: 50px; height: 50px; filter: drop-shadow(0 4px 8px rgba(0,0,0,0.35)); }
.hl { position: relative; display: inline-block; }
.mk { position: absolute; left: -6px; right: -6px; top: 8%; bottom: 0; border-radius: 4px; transform: scaleX(0); transform-origin: left center; }
.mk.jaune { background: #FFE36E; } .mk.rouge { background: rgba(230,70,70,0.28); }
.hlt { position: relative; }
.count { position: absolute; left: 190px; top: 0; opacity: 0; color: #c33; }
.pdf { display: flex; flex-direction: column; align-items: center; }
.pdfdoc { width: 560px; height: 790px; background: #fff; border-radius: 10px; overflow: hidden; box-shadow: 0 30px 100px rgba(0,0,0,0.6); }
.pdfdoc img { width: 100%; height: 100%; object-fit: cover; object-position: top; }
.pdfname { margin-top: 30px; font-size: 32px; font-weight: 500; color: #ddd; }
.ats .row { display: grid; grid-template-columns: 260px 1fr 300px; gap: 20px; align-items: center; padding: 16px 12px; border-radius: 10px; font-size: 24px; }
.bar { height: 12px; background: #eee; border-radius: 6px; overflow: hidden; } .bar i { display: block; height: 100%; background: #9aa; }
.rej { color: #b02a2a; font-weight: 600; } .rej .bar i { background: #d55; }
.inbox { padding: 18px 26px; } .mail { display: flex; flex-direction: column; padding: 14px 6px; border-bottom: 1px solid #eee; font-size: 22px; }
.mail span { color: #666; margin-top: 4px; }
/* compteur + pluie */
.appicon { position: relative; width: 250px; height: 250px; border-radius: 58px; background: linear-gradient(160deg, #4A5A70, #1E2733);
           box-shadow: 0 30px 90px rgba(0,0,0,0.6), inset 0 1px 0 rgba(255,255,255,0.25); display: flex; align-items: center; justify-content: center; }
.doc { width: 120px; height: 150px; background: #fff; border-radius: 10px; padding: 26px 18px; display: flex; flex-direction: column; gap: 14px; }
.doc i { display: block; height: 10px; border-radius: 5px; background: #c9ced6; } .doc i.s { width: 55%; }
.badge { position: absolute; top: -26px; right: -30px; min-width: 76px; height: 76px; padding: 0 20px; border-radius: 38px; background: #E5484D; color: #fff;
         font-weight: 600; font-size: 38px; display: flex; align-items: center; justify-content: center; opacity: 0; box-shadow: 0 6px 20px rgba(0,0,0,0.35); white-space: nowrap; }
.pluie { background: linear-gradient(180deg, #2B3646, #56677F); }
.paper { position: absolute; width: 86px; height: 112px; background-color: #fff; border-radius: 4px; box-shadow: 0 6px 18px rgba(0,0,0,0.3);
         background-image: repeating-linear-gradient(180deg, transparent 0 18px, #d5d9df 18px 22px); background-size: 64px 84px;
         background-position: 11px 14px; background-repeat: no-repeat; }
.frame { position: absolute; left: 200px; top: 150px; width: 680px; height: 850px; overflow: hidden; box-shadow: 0 0 0 1px rgba(255,255,255,0.08); }
.frame img { width: 100%; height: 100%; object-fit: cover; display: block; }
/* offres */
.stack { display: flex; flex-direction: column; gap: 18px; width: 900px; margin-top: -120px; }
.notif { display: grid; grid-template-columns: 70px 1fr auto; gap: 20px; align-items: center; background: rgba(245,243,250,0.92); color: #1b1b1b;
         border-radius: 24px; padding: 20px 24px; box-shadow: 0 18px 50px rgba(0,0,0,0.35); }
.notif b { display: block; font-size: 25px; font-weight: 600; } .notif span { color: #666; font-size: 21px; } .notif em { font-style: normal; color: #888; font-size: 19px; align-self: start; }
.nic { width: 70px; height: 70px; border-radius: 18px; background: #2a2236; color: #fff; font-weight: 600; font-size: 34px; display: flex; align-items: center; justify-content: center; }
.cvfloat { position: absolute; left: 290px; top: 230px; width: 500px; border-radius: 8px; box-shadow: 0 40px 140px rgba(0,0,0,0.7); }
/* produit */
.halo { position: absolute; left: 110px; top: 40px; width: 860px; height: 1010px; border-radius: 50%;
        background: conic-gradient(from 0deg, #2FBF86, #9FE8C8, #0E7A5A, #CFF5E4, #2FBF86); filter: blur(70px); opacity: 0.8; }
.scrvid.fade { -webkit-mask-image: linear-gradient(to bottom, #000 88%, transparent); mask-image: linear-gradient(to bottom, #000 88%, transparent); }
.halo.still { opacity: 0.35; left: 170px; top: 180px; }
.screen { position: absolute; left: 160px; top: 70px; width: 760px; height: 950px; border-radius: 34px; overflow: hidden; background: #FAFAF8;
          box-shadow: 0 0 0 1.5px rgba(0,0,0,0.06), 0 50px 120px rgba(0,0,0,0.25); }
.scrvid { position: absolute; left: 160px; top: 70px; width: 760px; height: 950px; border-radius: 34px; object-fit: cover; z-index: 4; }
/* Alice */
#e2a { stroke-dasharray: 1; stroke-dashoffset: 1; opacity: 0; }
.eyesbig svg { width: 520px; height: 260px; overflow: visible; }
.flare { position: absolute; left: 290px; top: 425px; width: 500px; height: 500px; border-radius: 50%;
         background: radial-gradient(circle, #fff 0%, #F4F3EF 45%, rgba(244,243,239,0.6) 60%, rgba(160,240,200,0) 72%); }
.lock { display: flex; align-items: center; gap: 44px; color: #111; }
.eyes { width: 220px; height: 220px; border-radius: 50%; background: #ECF4F0; display: flex; align-items: center; justify-content: center; }
.eyes svg { width: 150px; height: 75px; }
.name { font-size: 150px; font-weight: 700; letter-spacing: -0.05em; line-height: 1; }
.fin { display: flex; flex-direction: column; align-items: center; color: #111; }
.eyes.small { width: 160px; height: 160px; } .eyes.small svg { width: 110px; height: 55px; }
.url { margin-top: 40px; font-size: 72px; font-weight: 600; letter-spacing: -0.03em; }
.sub { margin-top: 18px; font-size: 30px; color: #666; }
"""

page = f"""<!doctype html>
<html lang="fr">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width={W}, height={H}" />
<title>Alice — Tout évolue</title>
<script src="assets/vendor/gsap.min.js"></script>
<style>{STYLE}</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUREE}" data-width="{W}" data-height="{H}">
{chr(10).join(body)}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
window.__timelines["main"] = tl;
</script>
</body>
</html>
"""
(ROOT / "index.html").write_text(page)
print(f"index.html : {len(body)} clips, {len(js)} animations, point={POINT}")
