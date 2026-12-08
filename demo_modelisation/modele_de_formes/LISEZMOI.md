# Tête pilotée par un modèle de formes appris

`tete_makehuman.py` charge le maillage de base et les cibles de déformation de MakeHuman
(données CC0, dépôt `makehumancommunity/mpfb2`, dossier `src/mpfb/data`) et les mélange
selon des paramètres JSON : macros (`age`, `gender`, `weight`, `muscle`, `height`) et curseurs
de détail (`"details": {"chin/chin-prominent-incr": 0.7, ...}`).

    git clone --depth 1 https://github.com/makehumancommunity/mpfb2.git
    export MH_DATA=$PWD/mpfb2/src/mpfb/data
    pip install bpy
    python3 tete_makehuman.py -- '{"age":0.19}' enfant.png 450

`variantes.sh` génère les 6 têtes de `variantes.png` (définir `BPY_PATH` si `bpy` est installé
hors du chemin Python standard).
