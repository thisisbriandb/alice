# Cambium Labs — charte du film

Concept : **le surligneur.** Un seul geste traverse le film : le trait citron qui marque une
citation dans la réponse, puis le passage dans le PDF, puis les cellules lues par l'OCR, et
enfin le point du logo. Le citron est réservé à la preuve ; il n'apparaît jamais en décor.

## Palette (par rôle)

| Rôle        | Hex       | Usage                                                          |
| ----------- | --------- | -------------------------------------------------------------- |
| `paper`     | `#F5F3EC` | fond de toutes les scènes 1–5 (papier chaud)                    |
| `surface`   | `#FFFFFF` | fenêtre de l'application, pages PDF                             |
| `ink`       | `#14201A` | texte principal                                                 |
| `ink-soft`  | `#5E6862` | méta, noms de fichiers, numéros de page                         |
| `rule`      | `#DEDBD0` | filets, bordures de cartes                                      |
| `forest`    | `#1E3B2C` | accent de marque : bouton, pastilles, écran final (fond plein)  |
| `forest-2`  | `#2C5640` | survol, deuxième ton du vert                                    |
| `lemon`     | `#E9F35B` | surlignage des preuves UNIQUEMENT (citations, passage, cellules)|
| `lemon-ink` | `#3A4010` | texte posé sur citron (numéros de citation)                     |

## Typographie

- **Affiche / sous-titres** : Geist 600, interlettrage −0,035 em, 92–132 px ; sous-titres
  secondaires en Geist 400/500. « Une seule question. » se distingue par le vert `forest-2`.
- **Interface** : Geist 400/500/600 — question 44 px, réponse 34 px / interligne 1.5.
- **Références** : JetBrains Mono 400/500 — noms de fichiers, « p. 187 », 20–24 px.
- Typographie française : espace insécable avant « ? : ; » et dans « 2 000 », « 200 mg/L ».
  SO₂ écrit avec un vrai indice.

## Formes

- Fenêtre application : 1440 × 820, coins 22 px, filet `rule`, ombre longue et douce.
- Pastille de citation : 30 px, coins 8 px, fond `lemon`, chiffre `lemon-ink` en Geist 600.
- Surlignage : bande `lemon` qui se dessine de gauche à droite (scaleX), légèrement inclinée
  de −0,6°, coins 3 px — un vrai trait de surligneur, pas un fond de texte.

## Mouvement

- Easings : `power3.out` pour les entrées, `expo.inOut` pour les changements de plan,
  `none` pour la frappe. Pas de rebond, pas d'élastique.
- Caméra : un seul mouvement fort — le zoom de la citation [1] vers la page PDF (scène 4).

## Interdits

- Pas de dégradé violet/bleu « IA », pas d'étincelles ✨, pas d'emoji, pas de robot.
- Pas de faux logos tiers ; noms de documents génériques.
- Ni diaporama (chaque plan une carte neuve) ni économiseur d'écran (mouvement sans sens).
- Rien d'important dans les 90 px du haut et du bas.
