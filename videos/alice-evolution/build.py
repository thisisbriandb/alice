"""« Tout évolue » : la mécanique de la pub Sol (108 s), en version Alice, sans voix ni musique.

Le texte de la voix s'affiche à l'écran au moment où elle le dirait (minutage de Sol).
Tout le film est décrit dans SCENES ; ce script écrit index.html.
Usage : python3 build.py
"""
from pathlib import Path
import html

ROOT = Path(__file__).parent
W, H = 1080, 1350
DUREE = 108.0

css, body, js = [], [], []
n = 0


def uid(p):
    global n
    n += 1
    return f"{p}{n}"


def clip(inner, start, dur, cls="", style="", track=0):
    i = uid("c")
    body.append(f'<div id="{i}" class="clip {cls}" style="{style}" data-start="{start:.3f}" data-duration="{dur:.3f}" data-track-index="{track}">{inner}</div>')
    return i


def photo(name, start, dur, zoom=(1.0, 1.06), drift=0, track=0, origine="50% 50%"):
    """Image plein cadre avec un mouvement lent (comme les archives de Sol)."""
    i = uid("p")
    clip(f'<img id="{i}" class="ph" style="transform-origin:{origine}" src="assets/jpg/{name}.jpg">', start, dur, track=track)
    js.append(f'tl.fromTo("#{i}", {{scale:{zoom[0]}, x:0}}, {{scale:{zoom[1]}, x:{drift}, duration:{dur}, ease:"none"}}, {start});')


def legende(texte, start, dur, pos="bas", taille=44, track=5, sombre=False):
    """Texte de la voix, mot par mot. pos : bas (légende) ou centre (sur noir)."""
    mots = texte.split(" ")
    ids = [uid("w") for _ in mots]
    spans = "".join(f'<span class="w" id="{w}">{html.escape(m)}</span> ' for w, m in zip(ids, mots))
    base = "cap" if pos == "bas" else "mid"
    cls = base + (" dark" if sombre else "")
    i = clip(f'<div class="{base}-in" style="font-size:{taille}px">{spans}</div>', start, dur, cls=cls, track=track)
    pas = min(0.28, (dur * 0.55) / max(len(mots), 1))
    for k, w in enumerate(ids):
        js.append(f'tl.fromTo("#{w}", {{opacity:0, y:8}}, {{opacity:1, y:0, duration:0.22, ease:"power2.out"}}, {start + 0.05 + k * pas:.3f});')
    return i


def grand_mot(mot, start, dur, track=6):
    i = uid("g")
    clip(f'<div id="{i}" class="big">{html.escape(mot)}</div>', start, dur, cls="center", track=track)
    js.append(f'tl.fromTo("#{i}", {{opacity:0, scale:0.92}}, {{opacity:1, scale:1, duration:0.35, ease:"expo.out"}}, {start});')


def ecran(video, start, dur, rate=1.0, track=2, masque=False):
    """Capture réelle d'Alice dans un écran flottant, halo vert (le halo arc-en-ciel de Sol, en couleurs d'Alice)."""
    i, h, v = uid("s"), uid("h"), uid("v")
    clip(f'<div id="{h}" class="halo"></div><div id="{i}" class="screen"></div>', start, dur, cls="light", track=track)
    body.append(f'<video id="{v}" class="scrvid{' fade' if masque else ''}" src="assets/video/{video}.mp4" muted playsinline '
                f'data-start="{start:.3f}" data-duration="{dur:.3f}" data-playback-rate="{rate}" data-track-index="{track + 1}"></video>')
    for el in (i, v):
        js.append(f'tl.fromTo("#{el}", {{opacity:0, y:40, scale:0.95}}, {{opacity:1, y:0, scale:1, duration:0.6, ease:"expo.out"}}, {start});')
    js.append(f'tl.fromTo("#{h}", {{opacity:0, scale:0.9, rotation:0}}, {{opacity:1, scale:1.05, rotation:40, duration:{dur}, ease:"none"}}, {start});')


def ui(inner, start, dur, fond="ui-dark", track=1):
    return clip(inner, start, dur, cls=f"uiwrap {fond}", track=track)


# ---------------------------------------------------------------- 0:00 noir
legende("Tout ce qu'on fabrique évolue.", 0.3, 2.5, pos="centre", taille=64)
legende("Ce n'est pas un choix.", 3.0, 2.0, pos="centre", taille=64)

# ---------------------------------------------------------------- 0:05 la lignée
paires = [("Lumière", "lumiere"), ("Cartes", "carte"), ("Argent", "argent"),
          ("Musique", "musique"), ("Téléphone", "telephone"), ("Ordinateur", "ordi")]
t, d = 5.0, 14.0 / 6
for mot, img in paires:
    photo(img + "_a", t, d * 0.45, zoom=(1.0, 1.03))      # raccord : même cadrage, seul l'objet change
    photo(img + "_b", t + d * 0.45, d * 0.55, zoom=(1.03, 1.07))
    grand_mot(mot, t, d)
    t += d

# ---------------------------------------------------------------- 0:19 et ça ?
photo("lettre_main", 19.0, 2.0, zoom=(1.0, 1.1), origine="40% 30%")
legende("Et ça ?", 19.0, 2.0)
photo("lettre_machine", 21.0, 1.4)
legende("Oh, ça a évolué.", 21.0, 1.4)
photo("lettre_imprimee", 22.4, 1.6)
legende("Sans arrêt.", 22.4, 1.6)

# ---------------------------------------------------------------- 0:24 ce qu'elle a appris
mid_ = uid("mail")
ui(f'<div class="card" id="{mid_}"><div class="ftitle">Nouveau message</div><div class="lab">À</div><div class="field">recrutement@agence-lumen.fr</div>'
   f'<div class="lab">Objet</div><div class="field">Candidature — Assistant(e) marketing</div><div class="chips"><span>CV.pdf</span><span>Lettre.pdf</span></div>'
   f'<div class="btn" id="{mid_}b">Envoyer</div><div class="toast" id="{mid_}t">✓ Envoyé · Lyon → Paris en 0,4 s</div></div>', 24.0, 2.2, fond="ui-grey")
js.append(f'tl.fromTo("#{mid_}", {{y:60, opacity:0}}, {{y:0, opacity:1, duration:0.5, ease:"expo.out"}}, 24.0);')
js.append(f'tl.fromTo("#{mid_}b", {{scale:1}}, {{scale:0.94, duration:0.1, yoyo:true, repeat:1}}, 25.0);')
js.append(f'tl.fromTo("#{mid_}t", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:0.3}}, 25.25);')
legende("Elle a appris à traverser le pays en un clic.", 24.0, 2.2)

FORM = """<div class="card form" id="{id}"><div class="ftitle">Postuler · Assistant(e) marketing — alternance</div>
<div class="lab">Nom</div><div class="field">Camille Martin</div>
<div class="lab">E-mail</div><div class="field">camille.martin@mail.fr</div>
<div class="lab">Expériences professionnelles <b>*</b></div><div class="field tall"><span class="typed" id="{tid}">Stage de 6 mois chez une PME de cosmétiques : gestion des réseaux sociaux, création de contenus, suivi des indicateurs…</span></div>
<div class="lab">Lettre de motivation <b>*</b></div><div class="field up">Déposer un fichier</div>
<div class="btn">Envoyer ma candidature</div></div>"""
fid, tid = uid("f"), uid("t")
ui(FORM.format(id=fid, tid=tid), 26.2, 2.2, fond="ui-grey")
js.append(f'tl.fromTo("#{fid}", {{y:60, opacity:0}}, {{y:0, opacity:1, duration:0.5, ease:"expo.out"}}, 26.2);')
js.append(f'tl.fromTo("#{tid}", {{clipPath:"inset(0 100% 0 0)"}}, {{clipPath:"inset(0 0% 0 0)", duration:1.6, ease:"none"}}, 26.4);')
legende("À entrer dans des formulaires,", 26.2, 2.2)

pid = uid("pdf")
ui(f'<div class="pdf" id="{pid}"><div class="pdfdoc"><img src="assets/cv-camille.png"></div><div class="pdfname">CV_Camille_final_v3_DEF.pdf</div></div>', 28.4, 2.2, fond="ui-dark")
js.append(f'tl.fromTo("#{pid}", {{scale:1.3, opacity:0}}, {{scale:0.9, opacity:1, duration:2.2, ease:"power2.out"}}, 28.4);')
legende("à tenir dans un PDF,", 28.4, 2.2)

rows = "".join(f'<div class="row"><span>Candidat·e {k}</span><span class="bar"><i style="width:{s}%"></i></span><span>{s} %</span></div>'
               for k, s in [(1281, 88), (1282, 76), (1283, 63)])
aid = uid("ats")
ui(f'<div class="card ats" id="{aid}"><div class="ftitle">Tri automatique · 1 284 candidatures</div>{rows}'
   f'<div class="row rej" id="{aid}r"><span>Camille M.</span><span class="bar"><i style="width:41%"></i></span><span>Rejeté automatiquement</span></div></div>', 30.6, 2.2, fond="ui-grey")
js.append(f'tl.fromTo("#{aid}", {{y:60, opacity:0}}, {{y:0, opacity:1, duration:0.5, ease:"expo.out"}}, 30.6);')
js.append(f'tl.fromTo("#{aid}r", {{backgroundColor:"rgba(220,60,60,0)"}}, {{backgroundColor:"rgba(220,60,60,0.16)", duration:0.4}}, 31.5);')
legende("à se faire trier par des logiciels,", 30.6, 2.2)

entreprises = ["Agence Lumen", "Groupe Vernet", "Studio Alto", "Maison Ferrand", "Kélia Conseil", "Nordis", "Atelier Brume", "Orféa", "Cap Horizon"]
mails = "".join(f'<div class="mail" id="m{k}x"><b>{e}</b><span>Suite à votre candidature — Nous avons le regret de vous informer…</span></div>'
                for k, e in enumerate(entreprises))
ui(f'<div class="card inbox">{mails}</div>', 32.8, 2.2, fond="ui-grey")
for k in range(len(entreprises)):
    js.append(f'tl.fromTo("#m{k}x", {{opacity:0, x:-30}}, {{opacity:1, x:0, duration:0.25}}, {32.8 + k * 0.13:.3f});')
legende("à se faire refuser sans un mot.", 32.8, 2.2)

# ---------------------------------------------------------------- 0:35 la thèse
photo("bureau_rh", 35.0, 4.0)
legende("Chaque étape l'a rendue plus facile à trier.", 35.0, 4.0)
photo("jeune_nuit", 39.0, 2.4, zoom=(1.0, 1.05))
photo("jeune_nuit", 41.4, 3.6, zoom=(1.9, 2.05), origine="52% 50%")
legende("Aucune, en cinquante ans,", 39.0, 2.4)
legende("ne l'a rendue plus facile à faire.", 41.4, 3.6)

# ---------------------------------------------------------------- 0:45 tout existe déjà
offres = [("Assistant(e) marketing", "Lyon · Alternance"), ("Chargé(e) RH", "Paris · CDD"), ("Business developer junior", "Lille · CDI"),
          ("Assistant(e) communication", "Nantes · Stage"), ("Data analyst junior", "Toulouse · CDI"), ("Chargé(e) de projet", "Bordeaux · Alternance"),
          ("Community manager", "Paris · Stage"), ("Assistant(e) commercial", "Rennes · Alternance"), ("Chef(fe) de produit junior", "Lyon · CDI")]
cards = "".join(f'<div class="offre" id="o{k}x"><b>{a}</b><span>{b}</span></div>' for k, (a, b) in enumerate(offres))
ui(f'<div class="grid">{cards}</div>', 45.0, 8.0, fond="ui-violet")
for k in range(len(offres)):
    js.append(f'tl.fromTo("#o{k}x", {{opacity:0, y:30}}, {{opacity:1, y:0, duration:0.35, ease:"power2.out"}}, {45.1 + k * 0.12:.3f});')
cvid = uid("cv")
clip(f'<img id="{cvid}" class="cvfloat" src="assets/cv-camille.png">', 48.0, 5.0, track=2)
js.append(f'tl.fromTo("#{cvid}", {{opacity:0, y:80, rotation:-4}}, {{opacity:1, y:0, rotation:-2, duration:0.6, ease:"expo.out"}}, 48.0);')
legende("Les offres sont là.", 45.0, 3.0)
legende("Ton CV aussi.", 48.0, 2.0)
legende("Tout ce qu'il faut existe déjà.", 50.0, 3.0)

fid2 = uid("f")
champs = []
for k in range(3):
    champs.append(f'<span class="typed rep" id="{fid2}t{k}">Stage de 6 mois chez une PME de cosmétiques : gestion des réseaux sociaux…</span>')
ui(f'<div class="card form" id="{fid2}"><div class="ftitle">Candidature <span class="count" id="{fid2}c0">47</span><span class="count" id="{fid2}c1">48</span><span class="count" id="{fid2}c2">49</span></div>'
   f'<div class="lab">Expériences professionnelles <b>*</b></div><div class="field tall">{"".join(champs)}</div><div class="btn">Envoyer</div></div>', 53.0, 3.0, fond="ui-violet")
for k in range(3):
    t0 = 53.0 + k * 1.0
    js.append(f'tl.fromTo("#{fid2}t{k}", {{clipPath:"inset(0 100% 0 0)", opacity:1}}, {{clipPath:"inset(0 0% 0 0)", duration:0.8, ease:"none"}}, {t0});')
    js.append(f'tl.fromTo("#{fid2}c{k}", {{opacity:0}}, {{opacity:1, duration:0.05}}, {t0});')
    if k < 2:
        js.append(f'tl.to("#{fid2}t{k}", {{opacity:0, duration:0.05}}, {t0 + 0.95});')
        js.append(f'tl.to("#{fid2}c{k}", {{opacity:0, duration:0.05}}, {t0 + 0.95});')
legende("Et c'est encore toi qui recopies. Une par une.", 53.0, 3.0)

# ---------------------------------------------------------------- 0:56 la bascule
legende("Jusqu'à maintenant.", 56.3, 2.7, pos="centre", taille=72)

# ---------------------------------------------------------------- 0:59 Alice
EYES = ('<svg viewBox="0 0 60 30"><circle id="e1" cx="15" cy="15" r="10" fill="none" stroke="#006045" stroke-width="4" pathLength="1"/>'
        '<circle id="e2" cx="45" cy="15" r="10" fill="none" stroke="#006045" stroke-width="4" pathLength="1"/></svg>')
clip(f'<div class="eyesbig" id="eyes0">{EYES.replace("e1", "e1a").replace("e2", "e2a").replace("#006045", "#2FBF86")}</div>', 59.0, 5.0, cls="center", track=2)
js.append('tl.fromTo(["#e1a","#e2a"], {strokeDasharray:1, strokeDashoffset:1}, {strokeDashoffset:0, duration:2.2, ease:"power2.inOut", stagger:0.3}, 59.2);')
js.append('tl.fromTo("#eyes0", {scale:0.8, opacity:0.4}, {scale:1.15, opacity:1, duration:5, ease:"none"}, 59.0);')
legende("Voici la première évolution de l'autre moitié de la candidature :", 59.0, 3.0, taille=40)
legende("celle de celui qui cherche.", 62.0, 2.0, taille=40)
lid = uid("logo")
clip(f'<div class="logo" id="{lid}"><div class="eyes">{EYES}</div><div class="name">Alice</div></div>', 64.0, 2.0, cls="center light", track=3)
js.append(f'tl.fromTo("#{lid}", {{opacity:0, scale:0.92}}, {{opacity:1, scale:1, duration:0.6, ease:"expo.out"}}, 64.0);')

# ---------------------------------------------------------------- 1:06 le produit
# Extraits préparés par prep_ecrans.py : cadre fixe qui ne coupe aucun texte, chaque extrait = une action entière.
ecran("e_demande", 66.0, 3.1)                     # elle tape sa demande
ecran("e_reponse", 69.1, 3.5)                     # Alice répond : 4 offres, 92 %
legende("Elle cherche les offres faites pour toi, et prépare tout.", 66.0, 6.6, taille=40, sombre=True)
ecran("e_offres", 72.6, 2.6, masque=True)         # la liste, à valider
legende("L'offre, trouvée.", 72.6, 2.6, sombre=True)
ecran("e_cv", 75.2, 3.0)                          # CV adapté (PDF), la lettre
legende("Le CV, adapté.", 75.2, 3.0, sombre=True)
ecran("e_formulaire", 78.2, 3.0)                  # l'extension remplit le formulaire
legende("Le formulaire, rempli.", 78.2, 3.0, sombre=True)
ecran("e_accord", 81.2, 3.0)                      # « Je postule chez Atelier Nord ? » → Vas-y
legende("Tout est prêt.", 81.2, 1.4, sombre=True)
legende("Rien ne part sans ton accord.", 82.6, 3.0, sombre=True)
ecran("e_envoye", 84.2, 3.0)                      # « Candidature envoyée à Atelier Nord. »
clip('<div class="halo still"></div>', 87.2, 0.8, cls="light", track=2)

# ---------------------------------------------------------------- 1:28 le musée
photo("musee_large", 88.0, 2.3, zoom=(1.0, 1.05))
photo("musee_large", 90.3, 2.2, zoom=(1.35, 1.42), origine="62% 52%")
legende("Tout ce qu'on fabrique trouve sa forme suivante.", 88.0, 4.5)
photo("musee_machine", 92.5, 2.0, zoom=(1.0, 1.04))
photo("musee_machine", 94.5, 2.0, zoom=(1.4, 1.48), origine="40% 55%")
legende("Le recrutement a mis cinquante ans à évoluer.", 92.5, 4.0)
photo("musee_alice", 96.5, 2.5, zoom=(1.0, 1.06))
photo("musee_alice", 99.0, 4.0, zoom=(1.15, 1.45), origine="50% 42%")
blanc = uid("blanc")
clip(f'<div id="{blanc}" class="blanc"></div>', 101.6, 1.4, track=7)
js.append(f'tl.fromTo("#{blanc}", {{opacity:0}}, {{opacity:1, duration:1.4, ease:"power2.in"}}, 101.6);')
legende("La recherche commence aujourd'hui.", 96.5, 6.5)

# ---------------------------------------------------------------- 1:43 carton
fid3 = uid("fin")
clip(f'<div class="fin" id="{fid3}"><div class="eyes small">{EYES.replace("e1", "e1b").replace("e2", "e2b")}</div><div class="url">alice-agent.fr</div>'
     f'<div class="sub">Gratuit pour commencer</div></div>', 103.0, 5.0, cls="center light", track=3)
js.append(f'tl.fromTo("#{fid3}", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:0.8, ease:"power3.out"}}, 103.2);')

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
.big { font-size: 190px; font-weight: 600; letter-spacing: -0.05em; color: #fff; text-shadow: 0 6px 60px rgba(0,0,0,0.55); }
.cap { display: flex; align-items: flex-end; justify-content: center; padding: 0 80px 110px; pointer-events: none;
       background: linear-gradient(to top, rgba(0,0,0,0.55), rgba(0,0,0,0) 28%); }
.cap-in, .mid-in { text-align: center; font-weight: 500; letter-spacing: -0.01em; line-height: 1.25; text-shadow: 0 2px 16px rgba(0,0,0,0.6); }
.mid { display: flex; align-items: center; justify-content: center; padding: 0 110px; }
.mid-in { font-weight: 500; letter-spacing: -0.03em; }
.dark .cap-in, .dark .mid-in { color: #161616; text-shadow: none; }
.cap.dark { background: none; padding-bottom: 70px; }
.blanc { background: #F4F3EF; }
.chips { display: flex; gap: 12px; margin-top: 18px; } .chips span { background: #f0f0f0; border-radius: 8px; padding: 10px 16px; font-size: 22px; }
.toast { margin-top: 20px; text-align: center; color: #0E7A5A; font-weight: 600; font-size: 26px; }
.w { display: inline-block; opacity: 0; }
.uiwrap { display: flex; align-items: center; justify-content: center; }
.ui-dark { background: #0b0b0c; }
.ui-grey { background: #1b1c1e; }
.ui-violet { background: radial-gradient(ellipse at 30% 20%, #3a2b52, #120d1a 70%); }
.card { background: #fff; color: #1b1b1b; border-radius: 28px; padding: 48px; width: 940px; box-shadow: 0 40px 120px rgba(0,0,0,0.5); font-size: 28px; }
.ftitle { font-weight: 600; font-size: 30px; margin-bottom: 26px; position: relative; }
.lab { font-size: 22px; color: #555; margin: 18px 0 8px; } .lab b { color: #c33; }
.field { border: 1.5px solid #d6d6d6; border-radius: 12px; padding: 16px 18px; position: relative; min-height: 60px; }
.field.tall { min-height: 170px; line-height: 1.4; } .field.up { color: #888; border-style: dashed; }
.typed { display: block; } .rep { position: absolute; left: 18px; right: 18px; top: 16px; }
.btn { margin-top: 28px; background: #1b1b1b; color: #fff; border-radius: 12px; padding: 18px; text-align: center; font-weight: 600; }
.count { position: absolute; left: 190px; top: 0; opacity: 0; color: #c33; }
.pdf { display: flex; flex-direction: column; align-items: center; }
.pdfdoc { width: 560px; height: 790px; background: #fff; border-radius: 10px; overflow: hidden; box-shadow: 0 30px 100px rgba(0,0,0,0.6); }
.pdfdoc img { width: 100%; height: 100%; object-fit: cover; object-position: top; }
.pdfname { margin-top: 30px; font-size: 32px; font-weight: 500; color: #ddd; }
.ats .row { display: grid; grid-template-columns: 260px 1fr 260px; gap: 20px; align-items: center; padding: 16px 12px; border-radius: 10px; font-size: 24px; }
.bar { height: 12px; background: #eee; border-radius: 6px; overflow: hidden; } .bar i { display: block; height: 100%; background: #9aa; }
.rej { color: #b02a2a; font-weight: 600; } .rej .bar i { background: #d55; }
.inbox { padding: 18px 26px; } .mail { display: flex; flex-direction: column; padding: 14px 6px; border-bottom: 1px solid #eee; font-size: 22px; }
.mail span { color: #666; margin-top: 4px; }
.grid { display: grid; grid-template-columns: repeat(3, 300px); gap: 22px; }
.offre { background: rgba(255,255,255,0.95); color: #1b1b1b; border-radius: 18px; padding: 26px 22px; height: 180px; display: flex; flex-direction: column; justify-content: space-between; font-size: 24px; }
.offre span { color: #666; font-size: 20px; }
.cvfloat { position: absolute; left: 290px; top: 200px; width: 500px; border-radius: 8px; box-shadow: 0 40px 140px rgba(0,0,0,0.7); }
.halo { position: absolute; left: 110px; top: 40px; width: 860px; height: 1010px; border-radius: 50%;
        background: conic-gradient(from 0deg, #2FBF86, #9FE8C8, #0E7A5A, #CFF5E4, #2FBF86); filter: blur(70px); opacity: 0.8; }
.scrvid.fade { -webkit-mask-image: linear-gradient(to bottom, #000 88%, transparent); mask-image: linear-gradient(to bottom, #000 88%, transparent); }
.halo.still { opacity: 0.35; left: 170px; top: 180px; }
.screen { position: absolute; left: 160px; top: 70px; width: 760px; height: 950px; border-radius: 34px; overflow: hidden; background: #FAFAF8;
          box-shadow: 0 0 0 1.5px rgba(0,0,0,0.06), 0 50px 120px rgba(0,0,0,0.25); }
.scrvid { position: absolute; left: 160px; top: 70px; width: 760px; height: 950px; border-radius: 34px; object-fit: cover; z-index: 4; }
.eyesbig svg { width: 520px; height: 260px; }
.logo { display: flex; flex-direction: column; align-items: center; color: #111; }
.eyes { width: 220px; height: 220px; border-radius: 50%; background: #ECF4F0; display: flex; align-items: center; justify-content: center; }
.eyes svg { width: 150px; height: 75px; }
.name { margin-top: 36px; font-size: 140px; font-weight: 700; letter-spacing: -0.05em; line-height: 1; }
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
print(f"index.html : {len(body)} clips, {len(js)} animations")
