# Alice — « La nuit », premier jet IA

`alice_nuit_v1.mp4` — 83 s, 4:5, voix + musique.

Fusion : la **narration** de la vidéo Sol (« tout évolue, ce n'est pas un choix ») + le **rythme et le grain** de la vidéo @mocshotit (N&B, gros plans intimes, texte mot à mot sur la voix).

## Chaîne (tout est régénérable)
| Étape | Outil | Fichier |
|---|---|---|
| Texte du grand-père, 19 phrases, mots appuyés entre `*` | à la main | `texte.json` |
| Voix (vieil homme, voix « Algenib ») | Gemini 2.5 Pro TTS, une prise par phrase, vérifiée par transcription | `tts.py`, `ecoute.py` |
| Calage de chaque mot | énergie du signal + ponctuation | `aligne.py` → `timeline.json` |
| 17 plans | Nano Banana Pro, même suffixe de style pour tous, image du jeune homme réutilisée comme référence | `images.py`, `plans/` |
| Musique (piano + cordes) | Lyria 3 Pro | `musique.py` |
| Montage : poussée lente, grain, vignette, texte mot à mot, carton final | Python + ffmpeg | `montage.py` |

## Règles d'identité tenues
- Noir et blanc partout ; **le vert d'Alice n'apparaît qu'une fois** : l'écran du dernier plan, et les mots appuyés.
- Texte en serif (Cormorant Garamond), mot par mot, au rythme de la voix.
- Le son guide : chaque coupe tombe juste avant la phrase de son plan.

La clé API n'est pas dans le dépôt : les scripts la lisent depuis un fichier local.
