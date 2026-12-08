R(){ PYTHONPATH=${BPY_PATH:-.} python3 tete_makehuman.py -- "$1" "$2" 450 2>&1 | grep -E "Error|Traceback" -A4; }
R '{}' 1_defaut.png &
R '{"age":0.19}' 2_enfant.png &
wait
R '{"gender":1,"age":0.93,"weight":0.65,"skin":[0.62,0.4,0.31]}' 3_homme_age.png &
R '{"gender":0,"age":0.42,"skin":[0.45,0.27,0.18],"iris":[0.15,0.08,0.03]}' 4_femme.png &
wait
R '{"age":0.19,"details":{"chin/chin-prominent-incr":0.7,"nose/nose-point-up":0.7,"mouth/mouth-angles-up":0.9,"cheek/l-cheek-volume-incr":0.6,"cheek/r-cheek-volume-incr":0.6}}' 5_enfant_curseurs.png &
R '{"age":0.19,"dist":1.05,"details":{"head/head-round":1.0,"eyes/l-eye-scale-incr":1.6,"eyes/r-eye-scale-incr":1.6,"nose/nose-scale-vert-decr":0.8,"nose/nose-scale-horiz-decr":0.5,"nose/nose-point-up":1.0,"mouth/mouth-angles-up":1.5,"mouth/mouth-scale-horiz-incr":0.5,"chin/chin-height-decr":0.8,"cheek/l-cheek-volume-incr":1.0,"cheek/r-cheek-volume-incr":1.0,"ears/l-ear-scale-incr":0.8,"ears/r-ear-scale-incr":0.8}}' 6_stylise.png &
wait
