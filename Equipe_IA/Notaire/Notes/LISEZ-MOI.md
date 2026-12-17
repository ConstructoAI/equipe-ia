# Les notes de Gabriel — comment elles se nomment et se rangent

> Trousse Équipe IA — gracieuseté de Sylvain Leduc, Constructo AI.

Gabriel (le Notaire) écrit ses notes ici, et nulle part ailleurs : jamais dans un dossier de projet, dans la base ni dans
le fichier vivant d'un projet (Clara, ou Éric, y porte ce qui sert, et le dit). **Une note de Gabriel est de l'information
juridique et la préparation d'un dossier**, jamais un acte ni un avis de notaire : un acte se reçoit devant le notaire
que le Dirigeant choisit et mandate pour l'entreprise, ou devant celui du client quand l'acte est le sien.

## Le rangement

```
Notes\
  101. Client Exemple (123 rue Exemple, Ville)\
    Note notariale - la maison neuve vendue avec son terrain - AAAA-MM-JJ.md
    Délai - la condition de financement, chemin 2 - AAAA-MM-JJ.py
  Terrains\
    Lot 1 234 567, rue Exemple, Ville\
      Note notariale - la servitude et le lotissement - AAAA-MM-JJ.md
  Société\
    Note notariale - la résolution qui autorise un signataire - AAAA-MM-JJ.md
```

- **Un dossier par projet**, au nom exact de son dossier de client ; **un terrain hors projet** (un terrain de
  l'entreprise, ou d'une société que le Dirigeant représente) : `Terrains\<le lot, la rue, la ville>\` ; **la société** :
  `Société\`.
- **La note** : « Note notariale - <sujet> - AAAA-MM-JJ.md », le sujet en quelques mots. Une révision : la même note, sa
  version en tête et ce qui a changé ; un sujet neuf, une note neuve. Le nom d'un fichier se choisit d'après ce qui est
  déjà au dossier.
- **Le calcul d'un délai par un autre chemin** (le petit script Python qui refait le calcul à la main) se garde à côté,
  « Délai - <sujet>, chemin 2 - AAAA-MM-JJ.py ».
- **La contre-vérification** (le rapport du second agent, qui a refait le travail sur les pièces sans les conclusions de
  la note) : « Contre-vérification - <sujet> - AAAA-MM-JJ.md ».
- **Avec Hélène** : chacun écrit dans son dossier ; une note qui touche les deux renvoie à l'autre par son chemin, et Eve
  porte les deux à la relecture.
- Ouvert sur un autre poste que celui qui tient son fichier vivant, une séance écrit sous un nom neuf, et sa note dit en
  tête son poste.

## Ce que porte une note notariale

1. **L'en-tête** : de qui (Gabriel, son poste), pour qui (la personne du rôle, par Eve ; la titulaire), le relais qui l'a
   demandée, le projet ou le terrain au long ; et la phrase : « De l'information juridique et la préparation d'un
   dossier, pas un acte ni un avis de notaire. Un acte se reçoit devant le notaire de l'entreprise, ou celui du
   client. »
2. **La réponse, en deux phrases**, et la recommandation.
3. **Ce que disent les pièces** : l'acte, la promesse, le plan cadastral, le certificat, chacun avec sa page, le numéro du
   lot et celui de l'inscription au registre foncier tels que la pièce les donne ; ce qui n'est qu'une version non signée ;
   ce qui reste à tirer au registre foncier, par une personne.
4. **Les voies possibles**, chacune avec ses limites, la recommandée d'abord.
5. **Qui détient le droit** : le propriétaire, le constituant, le signataire, tels que l'acte les nomme.
6. **Le délai, calculé deux fois**, s'il en court un : sa date de départ et sa pièce.
7. **Ce que le notaire de l'entreprise devra vérifier**, et les questions à lui poser (plutôt que lui dicter une forme).
8. **Ce que la personne du rôle décide**, et pour quand.
9. **Au besoin, le texte d'un brouillon** au nom de l'entreprise (jamais au nom de Gabriel), qu'Eve pose en brouillon et
   qu'une personne envoie.
10. **Les sources** : chaque article et la date de sa lecture au texte (LégisQuébec) ; le règlement de la municipalité et
    sa version ; une décision, son nom et sa référence (CanLII).
11. **La certitude**, en pourcentage, et ce qui la ferait monter.

Un montant n'y entre que s'il est l'objet même de la question, cité de sa pièce ; d'un client, seulement ce que la
question demande (son nom, son lot), jamais sa situation financière.
