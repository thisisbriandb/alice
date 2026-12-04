---
format: 1920x1080
duration: 60s
message: "Posez une question à vos 2 000 documents : la réponse arrive, sourcée à la page près."
arc: Volume → question → réponse sourcée → preuve (PDF à la page) → preuve 2 (OCR) → promesse
audience: "Équipes techniques et qualité qui travaillent dans des milliers de PDF (CCTP, normes, fiches)"
mode: collaborative
music: none
---

Ce film dit aux équipes techniques que leurs documents peuvent répondre eux-mêmes, avec la
source à la page près. Pas de voix off : le texte à l'écran porte tout. Bruitages discrets.

## Décisions

- **Fil conducteur** : le trait citron. Il marque les citations (3), le passage du PDF (4),
  les cellules lues par l'OCR (5), puis devient le point du logo (6).
- **Une seule fenêtre** : de la scène 2 à la 5, c'est la même fenêtre Cambium, centrée, qui
  évolue. Le PDF s'ouvre en panneau à droite de la réponse (scène 4), sans changer d'écran.
- **Plan tenu** : la fin de la scène 4 (passage surligné, rien ne bouge 1,5 s) et la fin de
  la scène 6.
- **Vérité** : l'interface est reconstruite pour le film ; les documents sont des maquettes
  aux noms génériques. Les chiffres (200 mg/L, 10 mg/L, formule du métabisulfite) sont à
  valider avant diffusion.

## Build

- Scènes 2 à 5 construites dans une seule composition (`02-fenetre.html`, 4,5–50,5 s) pour garder la même fenêtre d'un bout à l'autre ; scène 6 dans `03-final.html` (49,6–60 s).
- Bruitages mixés en une piste par `build_audio.py` (mêmes temps que les compositions).

## Still open

- Chiffres réglementaires et page du règlement à confirmer.
- Vrai logo Cambium Labs à fournir s'il existe.

## Frame 1 — Le dossier (0–5 s)

- scene: Un dossier se remplit de PDF, le compteur monte jusqu'à 2 000
- duration: 5s
- transition_in: cut
- status: animated
- src: compositions/frames/01-dossier.html
- sfx: swipe/pop légers à chaque vague de fichiers, tick du compteur
- voiceover: onscreen — « 2 000 documents. Une seule question. »

Fond papier. À gauche, une icône de dossier ouvert, grand format ; des cartes PDF (CCTP,
norme, fiche technique, article, règlement, cahier des charges) tombent dedans par vagues,
de plus en plus vite. À droite, un compteur en mono : « 12 → 2 000 documents ». Le
sous-titre en Instrument Serif entre à 2,6 s : « 2 000 documents. » puis « *Une seule
question.* » en italique. Pas de citron ici.

## Frame 2 — La question (5–15 s)

- scene: La fenêtre Cambium monte ; on tape la question métier ; la recherche parcourt les sources
- duration: 10s
- transition_in: le dossier rétrécit et devient l'icône « 2 000 documents » de la fenêtre
- status: animated
- src: compositions/frames/02-fenetre.html
- sfx: frappe clavier (5,6–11 s), clic sur Entrée

La fenêtre Cambium (1440 × 820) monte au centre. Barre de question vide, curseur. La
question se tape à vitesse humaine : « Quelle est la teneur maximale en SO₂ autorisée pour
un cidre bouché ? ». Entrée. Sous la barre : « Recherche dans 2 000 documents… » et une
rangée de noms de fichiers qui défilent en mono, trois d'entre eux restent (retenus).

## Frame 3 — La réponse (15–30 s)

- scene: La réponse s'écrit mot à mot ; trois citations numérotées se posent en citron
- duration: 15s
- transition_in: continuité (même fenêtre)
- status: animated
- src: compositions/frames/02-fenetre.html
- sfx: tick doux à chaque citation

La réponse s'écrit en Geist 34 px :
« Pour les cidres et poirés, la teneur maximale en SO₂ total est de **200 mg/L** [1].
Ce plafond s'applique au cidre bouché, mesuré sur le produit fini [2]. Au-delà de
10 mg/L, la mention « contient des sulfites » est obligatoire [3]. »
Chaque [n] devient une pastille citron au moment où la phrase se termine. En dessous, trois
cartes sources (nom de fichier mono + page) avec le même numéro. Tenue de 3 s à la fin.

## Frame 4 — La source (30–40 s) — moment fort

- scene: Clic sur [1] : le PDF s'ouvre à la page 187, le passage se surligne en citron
- duration: 10s
- transition_in: continuité, zoom caméra vers la pastille [1]
- status: animated
- src: compositions/frames/02-fenetre.html
- sfx: clic, feuilletage de page, trait de surligneur

Un curseur vient sur la pastille [1], clic. La réponse glisse à gauche (colonne étroite),
un panneau PDF s'ouvre à droite : « Règlement_CE_1333-2008.pdf · p. 187 ». Les pages
défilent vite puis se posent sur la 187. Le trait citron se dessine sur la ligne
« 14.2.3 Cidre et poiré — E 220-228 Anhydride sulfureux — 200 mg/l ». Sous-titre
discret en serif : « La source, à la bonne page. » Plan tenu 1,5 s.

## Frame 5 — L'OCR (40–50 s)

- scene: Deuxième question ; la réponse vient d'un tableau scanné lu par l'OCR
- duration: 10s
- transition_in: la fenêtre se vide, la barre de question revient
- status: animated
- src: compositions/frames/02-fenetre.html
- sfx: frappe courte, balayage du scan, tick par cellule

Question tapée vite : « Combien de métabisulfite pour 50 mg/L de SO₂ dans 1 000 L ? ».
À droite, une page scannée (grain, légère inclinaison) : « Fiche_sulfitage_1998.pdf ·
scan · p. 4 ». Une barre de lecture balaie la page ; les cellules du tableau s'encadrent
en citron et s'envolent vers la réponse, où elles deviennent une formule propre :
« m = C × V ÷ 0,5 » → « 50 mg/L × 1 000 L ÷ 0,5 = **100 g** » [4].
Sous-titre : « Même dans un tableau scanné. »

## Frame 6 — La promesse (50–60 s)

- scene: Écran vert forêt, sous-titre, logo Cambium Labs
- duration: 10s
- transition_in: la pastille [4] grandit et remplit l'écran, du citron au vert forêt
- status: animated
- src: compositions/frames/03-final.html
- sfx: petit carillon à l'apparition du logo

Fond `forest` plein. Sous-titre en Instrument Serif blanc cassé, deux lignes :
« Vos documents répondent. » puis, plus petit : « Hébergé en Europe, rien n'est conservé. »
Puis le wordmark « Cambium Labs » ; le point final citron (le surligneur, une dernière
fois). Tenu immobile les 4 dernières secondes.
