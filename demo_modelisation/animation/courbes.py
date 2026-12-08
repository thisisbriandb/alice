import json, math, sys
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({'font.size': 11, 'axes.spines.top': False, 'axes.spines.right': False})
fig, ax = plt.subplots(2, 2, figsize=(13, 6.5), dpi=110)
GREY, ORANGE, BLUE = '#8a8f98', '#d9661f', '#2a6fb0'
# --- lampe
for mode, col, lab in (('brut', GREY, 'IK brute'), ('ressorts', ORANGE, 'IK + ressorts')):
    F = json.load(open(f'lampe_{mode}/courbes.json')); t = [i/24 for i in range(len(F))]
    ax[0][0].plot(t, [math.degrees(f['P']['yaw']) for f in F], color=col, lw=2.2, label=lab)
    ax[1][0].plot(t, [math.degrees(f['P']['a1']) for f in F], color=col, lw=2.2, label=lab)
ax[0][0].set_title("Lampe — rotation de la base (°)"); ax[1][0].set_title("Lampe — inclinaison du bras inférieur (°)")
ax[0][0].legend(frameon=False); ax[1][0].set_xlabel('temps (s)')
# --- personnage
for mode, col, lab in (('brut', GREY, 'interpolation linéaire'), ('principes', BLUE, 'principes en formules')):
    P = json.load(open(f'perso_{mode}/courbes.json')); t = [i/24 for i in range(len(P))]
    ax[0][1].plot(t, [p['sh'] + p['el'] + p['wave'] for p in P], color=col, lw=2.2, label=lab)
P = json.load(open('perso_principes/courbes.json')); t = [i/24 for i in range(len(P))]
ax[1][1].plot(t, [p['wave'] for p in P], color=BLUE, lw=2.2, label='avant-bras (balancement)')
ax[1][1].plot(t, [p['wr'] for p in P], color=BLUE, lw=1.6, ls='--', label='main (suit avec retard)')
ax[1][1].plot(t, [p['lean']*4 for p in P], color='#7a4bb0', lw=1.4, ls=':', label='buste ×4 (contrepoids)')
ax[0][1].set_title("Coucou — angle de l'avant-bras (°)"); ax[1][1].set_ylim(-34, 26); ax[1][1].set_title("Coucou (principes) — chaîne de retards (°)")
ax[0][1].legend(frameon=False); ax[1][1].legend(frameon=False, fontsize=9, loc='lower left', ncol=3, bbox_to_anchor=(0, -0.02)); ax[1][1].set_xlabel('temps (s)')
ax[0][1].annotate('anticipation', xy=(0.46, 13), xytext=(0.05, 90), arrowprops=dict(arrowstyle='->', color='#444'))
ax[0][1].annotate('dépassement', xy=(1.17, 190), xytext=(1.5, 110), arrowprops=dict(arrowstyle='->', color='#444'))
ax[0][0].annotate('dépasse puis\nse stabilise', xy=(3.95, 7.5), xytext=(4.3, 35), arrowprops=dict(arrowstyle='->', color='#444'))
plt.tight_layout(); plt.savefig(sys.argv[1])
