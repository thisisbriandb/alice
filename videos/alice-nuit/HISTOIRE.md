# Alice — « La nuit » (travail en cours)

Synthèse d'un échange en questions-réponses (méthode socratique), décembre 2026.
Première partie : les mots de Briand. Seconde partie : les propositions de Claude, à garder ou jeter.

---

## 1. Ce que Briand a dit

### L'émotion visée
- Que la personne se dise : **« Ah ouais, un truc comme ça existait ? Je vais vérifier. »**
- Si elle n'est pas concernée : qu'elle ressente le besoin de **republier**, parce que ça donne l'impression
  d'une innovation, de quelque chose qui facilite la vie et à côté duquel les gens passent.
- Image du **métro** : « Tous les jours je marche à pied pour aller au travail. Un matin, quelqu'un me fait
  prendre le métro. Je marchais parce que je ne savais pas que le métro existait. »

### Ce qui a captivé dans la vidéo de référence (« Everything we make evolves »)
- L'image de **l'évolution de l'homme**, le **flash** qui disparaît, le **son fort**, puis la **voix de femme**
  douce, qui raconte « comme si je te tenais la main ».
- La voix et les images avancent ensemble, avec un son de fond « de révolution ».
- **Le son guide la vidéo.** Sans le son, la vidéo n'est plus ce qu'elle est.

### Ce qui n'a pas marché avant
- Des vidéos de motion design où l'effort se voit, mais qui **ressemblent trop à des pubs**.
- L'animation 3D des enveloppes qui deviennent les yeux d'Alice : « tellement propre, mais aucune émotion,
  tellement lisse ».
- La voix générée pour Alice : « quand je la réécoute, j'ai mal […] c'est comme si je forçais quelque chose ».

### La voix
- Pas de la flemme : **la voix d'un sage qui va mourir**. Peu d'effort, mais de l'assurance et de la sagesse.
- « **Une voix à laquelle on a oublié de croire** » : même si ce qu'elle dit est faux, on la croit.
- Exemple : « Pendant les dix dernières décennies, mon fils, j'ai travaillé d'arrache-pied. À l'époque,
  la France, l'Europe, l'Asie n'étaient pas comme aujourd'hui. […] Il faut suivre ton époque. »
- C'est **un grand-père qui parle à son petit-enfant**, et l'enfant, c'est celui qui cherche et qui peine.

### Ce qu'on voit
1. **Le cauchemar** : des scènes très automatiques, qui montrent les tourments de l'enfant.
2. **La chambre** : l'enfant se réveille dans son lit après le cauchemar, essaie de se rendormir.
3. **Le vide** : la lumière s'éteint, la chambre se vide, tout devient **noir**. Il entend la voix de son grand-père.
4. **Le grand-père** n'a pas de visage : c'est **une lumière sous forme d'esprit, une lueur douce**.

### Encore ouvert
- Que se passe-t-il au réveil ? Qu'est-ce qui a changé pour l'enfant ?
- Où est Alice dans cette histoire ?
- Qui est exactement l'enfant, à quoi il ressemble ?

---

## 2. Propositions de Claude (à valider)

### Texte du grand-père (première version)
Lent, avec des silences. Quelqu'un qui n'a plus rien à prouver.

> Tu sais, petit…
> À ton âge, je marchais. Tous les matins.
> Je frappais aux portes. Une par une.
> J'écrivais mes lettres à la main… et je recommençais quand l'encre bavait.
> Cent portes. Parfois une qui s'ouvrait.
> On ne connaissait pas d'autre chemin. Alors on appelait ça du courage.
>
> Et puis le monde a changé.
> On avait le feu… puis la bougie… puis l'ampoule.
> Personne n'est resté près du feu par fierté.
>
> Toi, tu marches encore, petit.
> Tu frappes aux mêmes portes, la nuit, sur ton écran.
> Tu réécris la même lettre, cent fois.
> Ce n'est pas du courage, ça. C'est juste que personne ne t'a montré l'autre chemin.
>
> Suis ton époque.
> Laisse quelqu'un chercher avec toi…
> et dors.

### Images pendant la voix
Dans le vide noir, la lueur flotte et respire avec la voix. Des objets de son époque sortent de l'ombre,
éclairés seulement par elle : de vieilles chaussures usées, une lettre manuscrite tachée d'encre, une porte ;
puis le feu, la bougie, l'ampoule. Au « et dors », la lueur se pose sur l'enfant et s'éteint.

### Le réveil
Le matin, même chambre que pendant le cauchemar. L'écran sur le bureau brille d'une **lueur verte**, la même
que celle de la nuit, mais à la couleur d'Alice. On ne voit pas l'écran, seulement le visage de l'enfant éclairé
en vert, et son corps qui se détend. Carton final : « Suis ton époque. » — Alice · alice-agent.fr

Idée centrale : **la lueur du grand-père devient la lueur verte d'Alice.**
(À vérifier avant de l'affirmer : Alice travaille-t-elle réellement en autonomie pendant la nuit ?)

### Pourquoi ça tient techniquement
- Le grand-père est une lumière : c'est ce que le code rend le mieux.
- L'enfant joue peu (dort, se réveille, regarde, souffle), de loin ou de dos, jamais de gros plan sur les mains.
- Les objets sont simples. Le cauchemar peut être mécanique : c'est voulu.
- La voix porte l'émotion, pas la perfection de l'image.

### Format possible (la « lignée »)
La chambre, la nuit, le vide noir, une lueur, la voix d'un ancien qui raconte comment on faisait avant.
Chaque épisode : une autre nuit, une autre leçon. Même décor, même lumière, même rythme.

---

## 3. Tests réalisés
- `demo_modelisation/` : limites et forces de la 3D par le code (lampe, personnage, modèle de formes, animation).
- Scène du vide (lueur + chaussures + lettre + bougie) : voir `videos/alice-nuit/test_vide/`.
