# Trousse CAO : plans de maison, 3D et estimation (Québec)

Ce dossier est une trousse de travail qui se partage entre entrepreneurs généraux. Claude Code lit ce fichier à chaque session.

> **Sur un poste dont l'atelier nomme un profil** (`_ENTREPRISE/JESSICA.md`, ou `_ENTREPRISE/JESSICA_<clé du poste>.md`
> sur un poste qui a le sien), lis ce profil-là en entier avant toute chose, et lui seul. Il donne ton nom, ton entreprise,
> ton équipe et leurs règles. Pour ce poste, il prime sur la trousse quand ils diffèrent : les données réelles,
> l'estimation et le partage. Comme tout ce qui commence par `_`, il ne part jamais quand cette trousse CAO se partage
> seule (« Pour préparer un partage ») ; dans la trousse Équipe IA, `_ENTREPRISE/JESSICA.md` arrive comme un modèle
> neutre, que l'entreprise remplit.

## Au début de chaque session
1. Lis `1_INSTRUCTIONS_DU_PROJET.txt` : rôle, étapes et règles absolues. Applique-les toute la session.
2. Lis `3_CONNAISSANCES/STANDARD_MISE_EN_PLAN.md`, puis applique sa section 0 : retiens 1 à 3 priorités et annonce-les.
3. Consulte `3_CONNAISSANCES/PROFIL_ENTREPRENEUR_GENERAL_QC.txt` pour chiffrer ou trancher un choix de constructibilité.

Si les paramètres du haut des instructions sont encore entre crochets, demande le nom de l'entreprise et les autres
valeurs avant de dessiner le premier jeu. Ne les réécris pas dans les fichiers partagés sans accord.

## Où travailler
- Chaque maison va dans `_PROJETS/<nom>/`, à partir d'une copie de la base choisie (standard, section 10).
- L'environnement Python et model-viewer vont dans `_ENV/`. Réutilise-le s'il existe.
- Ne dessine jamais dans `3_CONNAISSANCES/`, `4_EXEMPLE_FICTIF/` ni `5_PLAN_TEST/` : ce sont les références.
- Ce qui commence par `_` ne sort jamais de l'entreprise : `_ENTREPRISE\` et `_Jessica.bat` vivent dans son dossier
  partagé ; `_ENV\` et `_PROJETS\` restent sur le poste. Rien de ce qui s'y trouve ne se copie ailleurs dans la trousse.

## À la fin de chaque session
Applique la fin de la section 0 du standard : leçons, correctifs génériques éprouvés sur une copie, journal, priorités.
Aucune donnée réelle dans le standard, la boîte à outils ou le journal.

## Pour préparer un partage
Crée un .zip du dossier sans rien de ce qui commence par `_`, ni les `__pycache__`, ni le dossier `.claude/` (les réglages du
poste), puis ouvre-le et vérifie qu'aucune donnée
de client ni chemin personnel ne s'y trouve (grep sur les textes, DXF et HTML). `DEMARRER_CLAUDE.bat` doit rester à la racine.
