> Trousse Équipe IA — gracieuseté de Sylvain Leduc, Constructo AI.

# Gabarit — Demande de prix aux sous-traitants

Un courriel **individuel par corps de métier**, tous préparés le même jour, chacun avec le plan joint. Tout courriel
reste en brouillon : la personne dont c'est la boîte le relit, puis clique « Envoyer » (règle 1 du `CLAUDE.md`).

> 🟢 **CE FICHIER EST LU PAR LE SCRIPT.** Les deux blocs encadrés ci-dessous — « Objet » et « Corps du message » — sont
> ce que `scripts/demande_soumission.py` (et `gabarits_projet.py`, pour le `.txt` d'un chantier) met réellement dans
> les brouillons Outlook. **Modifie-les ici et le prochain envoi les porte.** Pas besoin de toucher au Python.
>
> Ce qui reste hors de ce fichier : les **contacts**, le **`couvre`** et l'**`option`** de chaque volet, qui vivent dans
> `Generateurdemandesdeprix.html` (tableau `VOLETS`). Les **notes** — celles du volet, et celles d'un chantier dans son
> `notes_fournisseurs.md` — ne partent pas dans le courriel court : elles restent pour nous, à la relecture.

---

## Objet

```
Demande de prix — [Nom du projet] — [VOLET]
```

C'est l'objet du module Demandes de prix d'Entrepreneur Général : le suivi des réponses en dépend. `[Nom du projet]`
est le nom du client ou du chantier, **jamais notre numéro de projet**, qui ne dit rien au fournisseur.

## Corps du message

```
Bonjour [Prénom],

Pouvez-vous nous donner votre prix pour [Ce que couvre le volet] [Lieu du chantier] ? [Pièce jointe] Début des travaux vers [Début des travaux] ; votre prix en PDF joint, svp.

Merci.

[Signature]
```

> 🟢 **Le courriel court** : 40 mots au plus, la signature à part ; le même texte que le module Demandes de prix
> d'Entrepreneur Général et que le générateur HTML (à trois détails près : plus bas). Le lieu et le début se saisissent
> à l'écran au lancement. Au-delà de 40 mots, le script le dit dès le lieu tapé (un lieu plus court se tape, ou Entrée
> le garde) et le `.txt` d'un chantier le marque sur le volet ; puis il s'arrête sans rien créer (`--forcer` pour les
> créer quand même), aussi pour le `.txt`.

---

## Les crochets, et comment ils se remplissent

Chaque `[Crochet]` est remplacé au moment de créer le brouillon. **Tout le reste du bloc part tel quel** — la
ponctuation, les sauts de ligne, l'ordre des mots.

| Crochet | D'où vient la valeur |
|---|---|
| `[VOLET]` | le corps de métier — `volet` dans `Generateurdemandesdeprix.html` |
| `[Prénom]` | `prenom` du volet. **Vide, l'appel devient « Bonjour, »** |
| `[Nom du projet]` | le nom du dossier de projet, sans son numéro ni sa parenthèse, confirmé à l'écran |
| `[Ce que couvre le volet]` | `couvre` du volet : le travail ou le produit, tel qu'il entre dans la phrase (« pour l'excavation, le remblai et le terrassement ») ; sans `couvre`, « le volet [VOLET] » |
| `[Lieu du chantier]` | saisi à l'écran au lancement, avec sa préposition, comme le dit le module : « à Ville », « au 123 rue Exemple, à Ville » ; sans préposition, il est redemandé |
| `[Début des travaux]` | saisi à l'écran au lancement, au mois : « avril 2027 » (jamais au jour : un jour est averti) ; un « vers » tapé en tête est retiré, la phrase le dit déjà |
| `[Pièce jointe]` | « Le plan est joint. », toujours, même pour deux plans ou plus ; sans plan, rien |
| `[Signature]` | la signature du signataire choisi, bâtie du profil de l'entreprise : prénom, nom, titre, entreprise, adresse, téléphone, courriel ; le Dirigeant par défaut. **Aucune tant que le profil n'est pas rempli** : une signature d'exemple ne part jamais |

Reconnus aussi, hors du bloc livré : `[PROJET EN MAJUSCULES]`, `[Nom du client]`, `[Adresse du chantier]`,
`[Type de travaux]` (saisi à l'écran), `[Notes spécifiques]` (la note du chantier, sinon celle du volet : elle ne part
que si on remet ce crochet dans le bloc) et `[Nom de l'entreprise]` (le nom au profil).

**Quatre règles à connaître avant de modifier le bloc :**

1. **Une ligne dont le crochet est vide disparaît en entier** — si elle n'a plus que son étiquette (« Adresse : »). Au
   milieu d'une phrase, un crochet vide ne laisse pas deux espaces (« ? [Pièce jointe] Début » sans plan donne « ?
   Début »).
2. ⚠️ **Ce qui fait disparaître une ligne, c'est le deux-points suivi de rien, sur la MÊME ligne que le crochet.** Une
   étiquette posée sur sa propre ligne au-dessus du crochet n'est jamais effacée : le script ne la voit pas comme liée,
   et un volet muet recevrait l'étiquette toute seule. **Garde l'étiquette et son crochet sur la même ligne.**
3. **Un crochet mal orthographié arrête l'envoi.** `[Prénon]` n'est pas reconnu : le script refuse de créer les
   brouillons et te dit lequel. C'est voulu — un courriel qui part chez un fournisseur avec `[Prénon]` dedans est pire
   qu'un envoi manqué.
4. **Tu peux retirer un crochet, en déplacer un, en répéter un.** Ce qui n'est pas dans le bloc ne part pas ; ce qui y
   est deux fois y est deux fois. Un bloc allongé se mesure : 40 mots au plus, la signature à part.

⚠️ **Le générateur HTML, lui, ne lit pas ce fichier.** Ouvert à la main dans le navigateur,
`Generateurdemandesdeprix.html` garde son propre texte : le même courriel court, à trois détails près. Il met « au »
devant le chantier, sauf s'il commence déjà par une préposition (« 123 rue Exemple » donne « au 123 rue Exemple » ;
« à Ville » reste « à Ville »), là où le script prend la préposition saisie. Il dit toujours « Le plan est joint. » : le
plan s'y joint à la main dans Outlook, là où le script joint lui-même les plans choisis. Et sa case « Tutoyer » tutoie
(seulement un fournisseur qui nous tutoie déjà), là où le script et le module vouvoient toujours. Le script fait foi
pour les envois en lot.

## Ce que le courriel ne porte pas

- **Aucun chiffre** — ni quantité, ni surface, ni longueur, ni cote : le plan joint suffit. Le fournisseur prend ses
  quantités au plan et en répond ; à la réception, Clara vérifie sa soumission contre le plan. Seule exception : la
  **demande de fourniture** (plus bas), dont la liste de quantités est la demande elle-même.
- **Ni question ni liste de demandes toute faite** : une seule question, celle du prix. Ce qui reste à éclaircir au plan
  va au fichier vivant du projet, pour le concepteur, jamais au fournisseur.
- **Rien de ce qui ne vient qu'à la commande.** On demande une soumission : le plan d'atelier scellé d'un fabricant de
  fermes ou de poutrelles vient à la commande, parce qu'il coûte de l'ingénierie. Le réclamer dans une demande de prix,
  c'est demander un travail que personne ne fera gratuitement. Les calculs d'une structure fournie (fermes, poutrelles,
  poutres, charges) sont au fournisseur et à son ingénieur : on lui donne le plan et ce qu'on va poser, rien de plus.
- **Les notes** (`notes` du volet, `notes_fournisseurs.md` du chantier) : elles disent ce qu'il faut savoir pour lire
  la soumission qui reviendra — ce qui est dans le prix, ce qu'on veut voir à part, ce que l'entreprise fournit, un choix
  par défaut. Elles servent à la relecture. Une précision qui doit vraiment partir s'ajoute à la main au brouillon, en
  une ligne, et le compte des mots suit.

## Le plan joint

**Toujours le plan « pour construction » désigné par Clara, à sa dernière révision**, et rien d'autre. Sans lui,
aucune demande de prix ne part. Deux pièges :

- un plan de technologue peut porter la mention « CES PLANS SONT POUR APPROBATION AU CLIENT SEULEMENT ET NE DOIVENT
  PAS SERVIR À LA CONSTRUCTION NI POUR L'OBTENTION DU PERMIS ». Celui-là ne part jamais chez un fournisseur : le script
  le lit dans chaque PDF et arrête l'envoi qui le joint ;
- la date de fichier ne suffit pas à trancher : c'est la mention d'approbation et l'indice de révision (`R01`) qui
  disent laquelle est la bonne. Le mot « approbation » seul, que le script signale, ne fait jamais partir un plan.

Le nom du fichier joint porte l'indice de révision, ce qui suffit à identifier la version. Nommer la révision dans le
texte n'est utile que si une version corrigée est envoyée **après** une première soumission — sinon deux prix peuvent
porter sur deux plans différents sans qu'on s'en aperçoive.

## 🟢 Une demande de FOURNITURE : la liste de quantités

Le courriel court vaut pour un **sous-traitant**, qui chiffre sur le plan. Un **fournisseur de matériaux** (gypse, bois,
quincaillerie) chiffre plutôt une liste : ses volets portent l'option « après le métré » au générateur, et le script ne
les propose jamais. Le geste :

1. **Les quantités viennent de l'Estimateur (Mathieu), aux recettes de l'entreprise** (celles de son gabarit du Métré, avec
   leur perte) — jamais la formule abrégée du profil métier.
   - Les quantités se donnent par type et par format (gypse : 54 po x 12 pi, 4 x 12, 4 x 8 hydrofuge, 5/8 po type X) ;
     à chaque format son nombre.
   - Elles se donnent **par option quand le plan laisse un choix** (le garage en contreplaqué ou en gypse).
   - Deux relevés à l'aveugle, puis la comparaison avec la base, avant d'écrire.
2. **Le prix unitaire de chaque article**, et **la tenue des prix jusqu'à la livraison**.
3. **La livraison**, avec l'adresse et la date :
   - l'adresse du **chantier**, avec son vrai code postal, et non celle du bureau ;
   - la date tirée du **calendrier** du chantier, jamais devinée. La CCQ compte ses jours chômés : le jour du
     Souvenir, le congé des Fêtes, Pâques et les vacances de la construction. On l'écrit « prévue [au début du mois] ;
     la date exacte confirmée deux semaines d'avance ».
4. **Une demande de soumission, jamais une commande** : une commande est un geste réservé, que la personne du rôle fait.
5. **Une liste corrigée répond au fil de la première soumission** (« RE: … »), et nomme la révision du plan jointe.
   - ⚠️ **La révision des quantités n'est pas celle du plan joint** tant que l'Estimateur n'a pas relevé ce plan. Un plan
     remplacé dans un brouillon ne change que la pièce jointe : écrire « relevées sur la rév. N ; la rév. M, ci-jointe,
     ne change pas … ».
6. **Les questions sur la soumission précédente** se mettent sous « Quelques précisions », numérotées. Exemples :
   un produit offert à la place de celui qu'on a demandé, un renvoi à un message qu'on n'a pas reçu, un article proposé
   en option.
7. **La copie lisible du brouillon** va dans `03. Soumission Client\Metre` du chantier. Les choix laissés au Répondant
   (la perte, la date) vont en tâche dans sa « Ma journée ». Le brouillon se prépare dans la boîte d'où la demande part,
   par l'Eve du poste qui sert cette boîte ; la personne dont c'est la boîte l'envoie.

## Marche à suivre

1. Ouvrir `Generateurdemandesdeprix.html` (double-clic, s'ouvre dans le navigateur).
2. Remplir « Le chantier » : le projet (pour l'objet), le chantier en quelques mots, le début des travaux (au mois).
3. Lire ce qu'il faut savoir de chaque volet (« À savoir ») : c'est pour nous, ça ne part pas.
4. Décocher les volets non requis pour ce projet ; cocher un volet « si le plan en montre » que le plan montre.
5. Pour chaque volet : **Ouvrir dans Outlook** (crée le message pré-rempli) ou **Copier le courriel** et coller ; puis
   **joindre le plan à la main** (le texte dit « Le plan est joint. »).
6. **Exporter la configuration** en fin de séance : le fichier JSON permet de recharger le même envoi plus tard.

**Ou, pour un envoi en lot avec les plans en pièce jointe :** le choix 4 de `Emails_Fournisseurs.bat`, dans le
`03. Soumission Client` du chantier. Son premier passage écrit `Gabarits_demandes_de_prix.txt` (`gabarits_projet.py`) :
les courriels complets, qu'on relit et corrige dans le Bloc-notes ; le second en fait les brouillons, mot pour mot
(`demande_soumission.py`). Il s'arrête au brouillon, comme tout le reste. Une demande **envoyée** s'inscrit au module
Demandes de prix (`demandes_base.py`).

⚠️ **L'adresse d'essai.** Le script demande une « adresse d'essai » qui **remplace tous les destinataires**. Laissée
vide (Entrée), les courriels vont aux vrais fournisseurs ; remplie, ils vont tous à la même boîte. Un lot entier peut
ainsi être créé avec une boîte de l'entreprise en adresse d'essai, sans qu'**aucun sous-traitant ne le reçoive** —
alors que chaque corps dit pourtant « Bonjour <prénom du fournisseur> ». Vérifier le récapitulatif avant de confirmer,
et vérifier le champ **À** d'un brouillon avant d'envoyer le lot.

## Les contacts

Les contacts des volets sont dans le tableau `VOLETS` de `Generateurdemandesdeprix.html` ; les fiches des fournisseurs,
dans la base (`scripts/fournisseurs_base.py`), la seule source : une adresse changée au carnet se reporte au
générateur. Un volet sans contact ne s'invente pas : une facture donne une entreprise, pas la personne à qui écrire.
Un second fournisseur pour un même corps de métier : une entrée de plus au tableau, le même `volet`, son `entreprise`.

## Classement des soumissions reçues

Les réponses des fournisseurs se rangent dans le dossier du projet, sous `02. Soumissions fournisseurs`, dans la
section du corps de métier, et leur prix s'inscrit à leur demande, au module Demandes de prix. Le dossier de projet se
crée seul (`dossiers_auto.py`) ou par :

```bash
python scripts/nouveau_projet.py creer "Client Exemple" --numero 101
```

Une fois le prix retenu et les travaux facturés, la facture va sous `07. Facture`, dans **la même section**. Il n'y a
pas de division « Fournisseur / Sous-traitant » sous les sections — un sous-traitant est un fournisseur de service. Les
mêmes quatorze sections servent des deux côtés : le prix annoncé sous `02`, le prix facturé sous `07`. C'est ce qui
permet, deux ans plus tard, de remonter d'une facture à la soumission qui l'a fondée.

## Journal

Un envoi en lot se consigne — qui a été sollicité, quand, et pour quel projet :

```bash
python scripts/journal.py courriels --ecrire
python scripts/journal.py seance "Demandes de prix envoyées — 101. Client Exemple (123 rue Exemple, Ville), 12 volets"
python scripts/journal.py suspens "Relancer les volets sans réponse au [date]"
```
