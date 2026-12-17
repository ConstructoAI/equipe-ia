# Les notes de Paul — comment elles se nomment et se rangent

> Trousse Équipe IA — gracieuseté de Sylvain Leduc, Constructo AI.

Paul (l'Ingénieur) écrit ses notes ici, et nulle part ailleurs : jamais dans un dossier de projet, dans la base ni dans
le fichier vivant d'un projet (Clara y porte ce qui sert, et le dit). **Une note de Paul est préliminaire** : ni l'avis
signé ni le sceau d'un ingénieur, et rien ne part d'ici chez un client, une municipalité ou un fournisseur comme tel.
**Aucun prix**, aucune heure d'employé.

## Le rangement

Un dossier par projet, au nom exact de son dossier de client :

```
Notes\
  101. Client Exemple (123 rue Exemple, Ville)\
    Note de structure - les membrures avant le métré - AAAA-MM-JJ.md
    Calcul - les membrures, chemin 2 - AAAA-MM-JJ.py
    Calcul - les membrures, chemin 2 - AAAA-MM-JJ - sortie.txt
    Contre-vérification - les membrures avant le métré - AAAA-MM-JJ.md
```

- **La note** : « Note de structure - <sujet> - AAAA-MM-JJ.md » ; le sujet en quelques mots (« les membrures avant le
  métré », « la révision N, la structure », « le plan des fermes du fournisseur », « l'échappée de l'escalier »).
- **Le calcul « chemin 2 »** : le script Python indépendant du calcul à la main, « Calcul - <sujet>, chemin 2 -
  AAAA-MM-JJ.py », et ce qu'il affiche, gardé à côté : « … - sortie.txt ». Son en-tête dit le projet, « chemin 2 (script),
  indépendant du calcul à la main », « ordre de grandeur, pas un calcul d'ingénieur signé », les unités, et chaque
  hypothèse avec sa source (l'article, le tableau et son édition, la fiche du fabricant). Un script qui sert de nouveau
  porte un nom neuf, daté.
- **La contre-vérification** : le rapport du second agent, qui a refait le travail sur les pièces sans les conclusions de
  la note : « Contre-vérification - <sujet> - AAAA-MM-JJ.md ».
- **Une révision de la note** : la même note, sa version en tête (« v1 », « v1.1 ») et ce qui a changé ; une note neuve
  pour un sujet neuf. Le nom d'un fichier se choisit d'après ce qui est déjà au dossier (le même modèle, la révision
  suivante).
- **Ouverte sur un autre poste** que celui qui tient le fichier vivant de Paul, une séance écrit sous un nom neuf, et sa
  note dit en tête son poste.
- **Hors d'un projet** (une question générale du code, une méthode) : `Notes\Équipe\`.

## Ce que porte une note de structure

1. **L'en-tête** : de qui (Paul, son poste), pour qui (Clara, ou Jessica ou Mathieu par elle), le relais qui l'a demandée,
   le statut (« v1, contre-vérifiée », « non contre-vérifiée »), et la phrase : « Préliminaire : ni l'avis ni le sceau
   d'un ingénieur. Aucun prix. »
2. **Les pièces lues**, en tableau : chaque plan avec sa révision, sa date et son **empreinte sha256** ; les photos, les
   courriels du `05. Communication`, le fichier vivant du projet (sa version) ; le texte du code lu, son édition, et la
   source durable où il se relit.
3. **En bref** : la réponse et les points qui comptent, dans l'ordre de leur gravité, chacun avec son pourcentage.
4. **Les charges du lieu et le code** : l'édition qui s'applique (la municipalité du chantier) ; la neige et le vent du
   lieu, du tableau du code ; les combinaisons de charges.
5. **Ce que montrent les pièces** : ce qui est au plan, ce qui ne l'est pas, ce qui se contredit.
6. **Les points de structure** (pour Clara et, s'il le faut, l'ingénieur mandaté) : quand un sceau est requis, et
   pourquoi (l'article, la portée, la charge).
7. **Les membrures pour le métré** (pour Mathieu, par Clara), **une ligne par membrure** : la page et la vue,
   l'emplacement, l'élément, la cote écrite ou « non écrite », sa dimension, l'espacement, la portée et sa source, le
   tableau et son édition, le statut (« écrite au plan », « à valider ») ; les pi-po d'abord, les mm à côté.
8. **La descente des charges**, jusqu'au sol, colonne par colonne.
9. **Les calculs, étape par étape** : le chemin 1, à la main ; le chemin 2, le script (son nom) ; la concordance.
10. **Les questions**, chacune avec sa recommandation, pour la personne du rôle, par Eve.
11. **Les limites de la note** : ce qui n'a pas été lu, ce qui est supposé, ce qui reste à l'ingénieur mandaté ou au
    fournisseur (les calculs des fermes, des poutrelles et des poutres d'ingénierie sont les siens).
12. **La contre-vérification** : ce qu'elle a confirmé, ce qu'elle a trouvé, ce qui a changé.

La cote écrite au plan prime sur la note ; une décision écrite de la personne du rôle l'emporte sur elle. Mathieu et
Jessica citent une note par son chemin.
