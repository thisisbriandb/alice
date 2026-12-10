# découpe la voix ElevenLabs en phrases (bornes = silences mesurés) et pose chaque phrase sur son plan du film
import numpy as np, subprocess, json, sys
SR = 44100
CH = [  # début, fin dans la voix ; temps de pose dans le film ; texte attendu
 (0.00, 1.56, 1.0, "Tout ce qu'on fabrique évolue."), (1.92, 2.68, 3.0, "Ce n'est pas un choix."),
 (3.22, 4.02, 5.1, "La lumière,"), (4.28, 4.88, 7.4, "les cartes,"), (5.34, 5.99, 9.7, "l'argent,"),
 (6.28, 7.06, 12.0, "la musique,"), (7.27, 8.08, 14.4, "le téléphone,"), (8.42, 9.06, 16.7, "l'ordinateur."),
 (9.63, 9.96, 19.2, "Et ça ?"), (10.39, 11.48, 21.0, "Oh, ça a évolué."), (11.82, 12.40, 22.5, "Sans arrêt."),
 (12.86, 15.02, 24.0, "Elle a appris à traverser le pays en un clic."),
 (15.35, 18.12, 26.3, "À entrer dans des formulaires, à tenir dans un PDF,"),
 (18.47, 20.24, 30.6, "à se faire trier par des logiciels,"), (20.45, 22.12, 32.8, "à se faire refuser sans un mot."),
 (22.52, 24.68, 35.2, "Chaque étape l'a rendue plus facile à trier."),
 (25.21, 26.66, 39.4, "Aucune, en cinquante ans,"), (26.82, 28.29, 41.5, "ne l'a rendue plus facile à faire."),
 (28.90, 29.73, 45.2, "Les offres sont là."), (30.10, 30.84, 48.1, "Ton CV aussi."), (31.27, 32.94, 50.1, "Tout ce qu'il faut existe déjà."),
 (33.34, 34.84, 53.0, "Et c'est encore toi qui recopies."), (35.26, 35.96, 54.9, "Une par une."),
 (36.31, 37.01, 56.8, "Jusqu'à maintenant."),
 (37.48, 40.64, 59.1, "Voici la première évolution de l'autre moitié de la candidature,"), (41.07, 42.48, 62.3, "celle de celui qui cherche."),
 (42.93, 43.41, 64.4, "Alice."),
 (43.82, 46.40, 66.4, "Elle cherche les offres faites pour toi, et prépare tout."),
 (46.85, 47.16, 72.7, "L'offre,"), (47.44, 47.79, 73.6, "trouvée."), (48.14, 48.69, 75.3, "Le CV,"), (48.88, 49.37, 76.2, "adapté."),
 (49.69, 50.38, 78.3, "Le formulaire,"), (50.62, 51.03, 79.4, "rempli."), (51.45, 51.97, 81.3, "Tout est prêt."),
 (52.31, 53.68, 82.7, "Rien ne part sans ton accord."),
 (54.17, 56.31, 88.2, "Tout ce qu'on fabrique trouve sa forme suivante."),
 (56.70, 58.78, 92.6, "Le recrutement a mis cinquante ans à évoluer."),
 (59.17, 60.85, 96.7, "La recherche commence aujourd'hui."),
 (61.33, 63.06, 103.4, "alice-agent.fr"), (63.39, 64.42, 105.3, "Gratuit pour commencer."),
]
raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', 'voix_el.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
a = np.frombuffer(raw, np.float32)
out = np.zeros(int(108 * SR), np.float32)
PAD, F = 0.04, int(0.012 * SR)
test = []
for t0, t1, at, txt in CH:
    s, e = max(0, int((t0 - PAD) * SR)), min(len(a), int((t1 + PAD) * SR))
    c = a[s:e].copy(); c[:F] *= np.linspace(0, 1, F); c[-F:] *= np.linspace(1, 0, F)
    p = int((at - PAD) * SR); out[p:p + len(c)] += c[:len(out) - p]
    test += [c, np.zeros(int(0.7 * SR), np.float32)]
    if len(sys.argv) > 1: pass
def wav(x, f):
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', f], input=x.astype(np.float32).tobytes())
wav(out, 'voix_placee.wav'); wav(np.concatenate(test), 'controle.wav')
json.dump([c[3] for c in CH], open('attendu.json', 'w'), ensure_ascii=False)
print(len(CH), 'phrases posées')
