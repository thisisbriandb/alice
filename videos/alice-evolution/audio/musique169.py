"""Bande-son du film 16:9 : musique libre de droits « Synthed » (grand_project) montée sur la structure du film,
voix placée (placer_voix.py), habillage des transitions (sfx169.py).
Le morceau (mesuré ici) : 4/4 à 80 BPM, mesure = 3,0016 s, motif d'arpège en double-croches groupées par 3,
premières barres de mesure à 2,861 s + n × 3,0016 s, dernier grand coup à 63,14 s puis 6 s d'extinction.
Structure (comme chez Sol) :
  0 → 56,6 s    partie 1, calée pour qu'une barre de mesure tombe sur 5,0 s (« La lumière », la lignée commence) ;
  56,6 s        coupe nette : « Jusqu'à maintenant. » sur le silence ;
  58,95 s       la musique repart sur une barre de mesure, quand le premier œil apparaît ;
  ~101,2 s      le dernier coup du morceau tombe quand le blanc envahit l'écran et s'éteint sur le carton.
La musique s'efface sous la voix (compression déclenchée par la voix). Pas d'étirement du morceau : son pas ne
se marie pas avec celui des coupes de la lignée (0,58 s) sans le déformer.
Usage : python3 audio/sfx169.py && python3 audio/musique169.py  → audio/bande_son169.wav"""
import subprocess
from pathlib import Path
R = Path(__file__).parent
M, V, S = R / "musique_synthed.mp3", R / "voix_placee.wav", R / "sfx169.wav"
MESURE, BARRE0 = 3.0016, 2.861
DEBUT1 = BARRE0 + MESURE - 5.0                 # 0,863 s : point du morceau joué à 0 s pour que la barre suivante tombe sur 5,0 s
DEBUT2, REPRISE = BARRE0 + 6 * MESURE, 58.95   # 20,87 s : barre de mesure rejouée à 58,95 s
f = (
    f"[0:a]atrim={DEBUT1:.3f}:{DEBUT1 + 56.6:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.3,afade=t=out:st=56.52:d=0.08[p1];"
    f"[0:a]atrim={DEBUT2:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,adelay={REPRISE * 1000:.0f}|{REPRISE * 1000:.0f}[p2];"
    f"[p1][p2]amix=inputs=2:normalize=0:duration=longest,apad=whole_dur=108,atrim=0:108,afade=t=out:st=107.5:d=0.5,volume=-9dB[mus];"
    f"[1:a]aresample=44100,pan=stereo|c0=c0|c1=c0,asplit=2[v1][v2];"
    f"[mus][v1]sidechaincompress=threshold=0.03:ratio=5:attack=20:release=350:makeup=1[musd];"
    f"[2:a]aresample=44100,volume=-8dB[sfx];"
    f"[musd][v2][sfx]amix=inputs=3:normalize=0:duration=first,aformat=sample_rates=48000,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,alimiter=limit=0.84:level=false[a]"
)
dst = R / "bande_son169.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(M), "-i", str(V), "-i", str(S), "-filter_complex", f, "-map", "[a]", "-t", "108", str(dst)], check=True)
print(dst, f"partie 1 depuis {DEBUT1:.3f} s ; partie 2 depuis {DEBUT2:.2f} s à {REPRISE} s ; dernier coup à {REPRISE + 63.14 - DEBUT2:.2f} s du film")
