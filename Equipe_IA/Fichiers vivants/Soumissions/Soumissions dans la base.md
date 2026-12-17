# Soumissions dans la base — mode d'emploi

> Trousse Équipe IA — gracieuseté de Sylvain Leduc, Constructo AI.

> **Fichier vivant.** Il dit comment une soumission client entre dans la base de l'entreprise, comment on la tient à
> jour, et ce qui piège ; les demandes de prix aux fournisseurs aussi. Le mode d'emploi est tenu par l'Eve du poste qui
> mène (le Serveur local, sinon le poste du Répondant), à la main ; le bloc « Les soumissions en ligne », en bas, est
> régénéré par `soumission_base.py vivant --ecrire` (et par le script après chacune de ses écritures). Les règles de
> travail (le gabarit, l'offre au client, les demandes de prix, le carnet) : `Demandes de prix et fournisseurs.md`, à
> côté ; les routes : `..\Base de données\Carte de la base.md`, § 2 bis.
>
> ⚠️ **Ni montant ici** (règle des fichiers vivants) : les prix se lisent dans la page, ou par
> `soumission_base.py liste`. Le partage des tâches : Clara crée la soumission et en tient la structure, les quantités,
> les textes et les révisions ; Eve y écrit le prix, le fournisseur et le libellé d'une ligne liée à une demande, et
> pose « Acceptée », le contrat signé en main ; une écriture à la fois (`Clara\qui_fait_quoi.md`).

## Où vit une soumission

| Quoi | Où |
|---|---|
| La page | `/soumission/` d'Entrepreneur Général, à l'adresse du logiciel au profil de l'entreprise — l'onglet « Soumissions » |
| L'accès | dans un navigateur, la connexion de l'entreprise, ou un employé au rôle « Admin » (un mot de passe se donne de vive voix) ; pour les scripts, le jeton d'Eve (§ L'accès) |
| Les données | la base : `bt_soumissions` (une rangée par soumission) et `bt_soumissions_versions` (les 100 dernières versions de chacune) |
| Le calcul | au serveur, le même que la page (§ Le calcul) |
| Le Résumé du dossier | `bt_resumes_dossiers` : un texte interne par dossier, montré en tête de la carte du CRM (`..\CRM\CRM dans la base.md`, § 4 quater) |

Une soumission porte un **numéro** qui ne change jamais, un **dossier** (`101`), une **révision** (`R00`, `R01`…) et un
**statut** (brouillon, envoyée, acceptée, refusée). **Une seule soumission par dossier et par révision.**

**Le numéro de dossier d'une nouvelle soumission vient de la base** : le bouton « Nouvelle soumission » le réserve
lui-même, et la page n'avertit d'un numéro inconnu, à l'enregistrement, que si on le change. Le dossier du disque de ce
numéro se crée ensuite seul (`dossiers_auto.py`, par la veille du poste qui mène). La page des Soumissions et celle des
Demandes de prix se **trient et se filtrent comme dans Excel**.

## 🔴 Le gabarit

- **Une nouvelle soumission part du « modèle »** que nomme le réglage des Soumissions (`soumissions-reglages.modele`) :
  une soumission vierge, sans client, sans projet et sans aucun prix, que l'entreprise crée une fois et nomme au
  réglage, et que le serveur refuse de convertir en chantier. « Nouvelle soumission », « Créer sa soumission » du CRM et
  « Préparer l'estimation » en partent. Sans « modèle » valable, la page part du **gabarit du classeur** (la fonction
  `gabarit()` du module de calcul de la page : 13 sections, aucun prix).
- **Les lignes budgétaires du modèle gardent leur prix** (`nature` « budgetaire », ou « budget » dans sa description) :
  un budget que l'entreprise a fixé passe ainsi à chaque soumission neuve, à la page comme à l'estimation et par
  `soumission_base.py creer` ; leurs marques (attente, vérifié, annexe) repartent comme les autres.
- ⚠️ Un « modèle » à la corbeille : la page le signale, mais le serveur ne rend aucun champ pour le dire
  (`GET /soumission/api/soumissions-reglages` donne `rev`, `v`, `app`, `modele`, `fournisseurs`) : un script lit la
  soumission nommée, champ `supprime`.
- **Par script** : `soumission_base.py creer --depuis N` (la soumission N en ligne, vidée à la volée) ou `creer
  fichier.json` (un JSON déjà vidé ; `--vider` le vide) (§ Le geste, point 5).
- **On n'en copie jamais les prix, les fournisseurs ni les détails d'un autre chantier** : quantités, dimensions,
  modèles.

**Comment on range un chantier dans le gabarit** :
- **Ligne sans prix** : elle reste à 0 et **s'affiche sur la page client** ; on ne masque aucune ligne.
- **Ligne « comprise » ailleurs** : elle le dit et reste visible.
- **Plusieurs lignes d'un même poste** : elles s'additionnent dans la ligne du gabarit, et le libellé les énumère.
- **Ligne qui additionne plusieurs soumissions** : elle se scinde quand le gabarit les sépare (fondation et finition
  des dalles ; fenêtres et porte de garage ; plomberie brute et allocation d'appareils ; portes et escalier).
- **Les sections de main-d'œuvre** (3.xx) : chaque section de M.O. du chantier devient un groupe du gabarit, sous son
  ancien titre ; les heures se gardent, et quand deux sections fusionnent, les jours se recalculent.

Chaque ligne qui ne porte qu'une soumission peut alors être liée à sa demande de prix.

- ⚠️ **Les libellés d'un gabarit tiré d'une autre soumission** (fosse septique, puits, fondation…) : sur un chantier
  qui n'a pas ces postes, les masquer (page client) ou les réécrire. La page client affiche toujours les 13 sections,
  « Aucun élément détaillé » pour celles dont toutes les lignes sont masquées. Le champ « commentaire » d'une section
  **s'affiche aussi chez le client** : aucune note interne là.
- **Le contrat suit la page client** : un bloc « Inclusions » ou « Exclusions » éteint à la page client laisse sa place
  vide au contrat ; la phrase d'acceptation ne nomme que ce que la page montre. Avant l'envoi, l'état des deux blocs se
  vérifie à l'onglet « Contrat ».
- `importer` part d'un classeur Excel, pas du gabarit : la structure suit alors le classeur.

## Le geste — par le script, jamais en SQL

Passer par le serveur garde ses protections : chaque soumission est vérifiée par le module de calcul, chaque écriture
garde une version, et une écriture partie d'une version dépassée est refusée (409). **Tout passe donc par l'API du
serveur**, que `scripts/soumission_base.py` appelle. Il **simule par défaut** ; `--ecrire` écrit, puis relit la
soumission et refait le calcul.

```bash
python scripts/soumission_base.py liste                                   # les soumissions, avec leurs totaux
python scripts/soumission_base.py liste --corbeille
python scripts/soumission_base.py lire N                                  # le détail, ligne par ligne
python scripts/soumission_base.py lire N --json "%TEMP%\sN.json"          # une retouche à la main…
python scripts/soumission_base.py ecrire N "%TEMP%\sN.json"               # … simulation, puis --ecrire
python scripts/soumission_base.py importer "<classeur>.xlsx"              # une NOUVELLE soumission : simulation
python scripts/soumission_base.py importer "<classeur>.xlsx" --ecrire
python scripts/soumission_base.py creer --depuis N --dossier 101 --client "Client Exemple"            # simulation
python scripts/soumission_base.py creer --depuis N --dossier 101 --client "Client Exemple" --ecrire   # pour de vrai
python scripts/soumission_base.py vivant --ecrire                         # le bloc plus bas
```

1. **La soumission se travaille dans la base seulement** : dans la page, ou par `lire --json` puis `ecrire`.
   `mettre-a-jour` refuse : le classeur ne fait pas foi.
2. **`importer`, pour une soumission neuve tirée d'un classeur Excel.** Il lit le classeur par l'importeur de la page
   elle-même (par Node.js), exactement comme le bouton « Importer un classeur Excel ». Il refuse si le dossier a déjà
   cette révision en ligne (`--nouvelle` passe outre). Excel garde le classeur ouvert : le script en lit une copie, et ce
   qui n'est pas enregistré n'est pas lu ; il le signale. Un tableau collé dans la conversation sert à vérifier : la
   simulation doit en redonner les totaux (prix fournisseurs, prix client, profit) ; s'ils diffèrent, le classeur n'est
   peut-être pas **enregistré** — le dire, et ne rien écrire. Un poste sans Node.js : le bouton de la page fait le même
   import (il crée une **nouvelle** soumission).
3. **Une retouche** (un fournisseur, un libellé, un prix donné de vive voix) : `lire --json` dans le dossier temporaire,
   modifier le fichier, puis `ecrire`. Le fichier ne va jamais dans OneDrive : il porte des noms, des adresses et des
   montants — le script refuse.
4. **Après chaque écriture**, le script régénère le bloc « Les soumissions en ligne ». Consigner la séance au journal.
5. **`creer`, une soumission NEUVE depuis le gabarit.** `--depuis N` lit la soumission N en ligne et la **vide à la
   volée** : prix, taux de ligne, fournisseurs, heures, quantités, contrat et synthèse à zéro, taux globaux remis à ceux
   du logiciel (§ Le calcul), le reste de la charpente gardé (sections, lignes, sections de main-d'œuvre), les lignes
   budgétaires gardant leur prix. `--dossier` et `--client` sont obligatoires (`--adresse`, `--titre`, `--projet`,
   `--type`, `--superficie`, `--date`, `--revision` au besoin) ; le brouillon R00 prend la date du jour. Le module de
   calcul de la page contrôle le document ; **un dossier ne reçoit qu'une soumission par révision** (le serveur ne le
   vérifie pas : `creer` refuse, `--nouvelle` passe outre) ; le POST n'est tiré qu'une fois, jamais rejoué : après une
   coupure réseau, `liste` d'abord. Pour une soumission déjà REMPLIE (une estimation saisie à la main), préparer le
   JSON — `--vers-json` en écrit un, vidé, dans le dossier temporaire — puis `creer fichier.json --permettre-contenu`.
   Pour un dossier qui existe déjà, `--dossier NNN` reprend son numéro sans en réserver un.

La main-d'œuvre se saisit en hommes × heures par jour × jours, au taux horaire de la ligne (« Temps 2×2×9 » donne 36 h).

## L'accès — jamais écrit, jamais affiché

- **Pour les scripts : le jeton d'Eve** (`Equipe_IA\acces_base.env`, la source unique, lu par `acces_base.py`), en
  Bearer. `soumission_base.py`, `demandes_base.py` et `fournisseurs_base.py` passent par le même accès. Il ne part qu'à
  l'adresse de l'entreprise, jamais à un autre serveur.
- **Lecture** : `liste`, `liste --corbeille`, `lire`, `vivant`. **Écriture** : `importer`, `creer`, `ecrire --ecrire`.
- ⚠️ **Chaque refus compte : au jeton, 20 refus en 15 minutes bloquent l'adresse du bureau pour tout le monde** (429),
  comptabilité comprise ; dans un navigateur, 10 échecs au mot de passe. Un 401 veut dire jeton inconnu ou révoqué
  (`python scripts/acces_base.py --verifier`) : ne pas réessayer. Un refus (401, 403) arrête sans insister.

## Le calcul — celui du classeur

- **Prix client = prix fournisseur × 1,30** avec les taux par défaut du logiciel : majoration 15 %, administration
  3 %, contingence 12 %, **additionnés**, pas multipliés. Un taux propre à une ligne remplace le taux global ; les taux
  de l'entreprise, s'ils diffèrent, se posent dans la soumission (ou au modèle), jamais inventés.
- **La colonne « prix » est le prix fournisseur AVANT taxes.** Un montant taxes comprises reporté là gonfle le prix
  d'environ 15 %, et le client repaie les taxes par-dessus.
- **Toutes les lignes comptent** : celles marquées « optionnel », « fourni par client » ou « NON INCLUS », et même une
  ligne **masquée** — le masque ne la cache que sur la page client. Pour sortir une option du prix, la mettre à 0.
- **La ligne de main-d'œuvre de l'entreprise (3.A) est liée à l'onglet 4. M.O.** : son prix est les heures × le taux
  horaire, tirées des hommes, des heures et des jours de chaque tâche.
- Les sections marquées « Inclus » affichent « Inclus » sur la page client au lieu de leur montant, qui compte quand
  même au total.
- La TPS et la TVQ sont arrondies au cent : le total taxes comprises peut différer d'un cent de celui d'un classeur.
- Dans « 3. Détails », **« Vérifié » fige le prix fournisseur d'une ligne** : le serveur refuse (400) l'écriture qui le
  change sans mettre `"verifie": false` sur la ligne ; une ligne « Vérifiée » ne se change qu'après l'avoir dit au
  Répondant. Un prix peut être « en attente » (`"attente": true`, prix 0).
- Le calcul se lit au serveur sans rien écrire : `GET /soumission/api/soumissions/<id>/calcul`, ou `POST
  /soumission/api/calcul {doc}` pour un document pas encore enregistré (Carte de la base, § 2 bis).

## Les pièges mesurés

- **Les libellés restent quand on ne change que les montants.** Un classeur ou une soumission repris d'un autre
  chantier porte ses numéros de soumission, la mention « TTC », des produits et des marques qui ne sont pas ceux du
  chantier ; un montant peut être celui d'un autre dossier. **Chaque ligne cite la soumission reçue pour CE chantier.**
- **Une ligne peut additionner plusieurs soumissions d'un même fournisseur** (la charpente, le revêtement et la tôle du
  toit dans une seule ligne de matériaux), pendant que les sections qui devraient les porter restent à 0.
- **Une ligne « INCLUS » à 0 n'est pas incluse : elle est absente du prix** (un poste qui n'a jamais été demandé, comme
  l'excavation ou la fosse septique).
- **Excel garde le classeur ouvert** : le script en lit une copie, et ce qui n'est pas enregistré n'est pas lu. Il le
  signale.
- **PostgreSQL réordonne les clés** des objets JSON : comparer sans tenir compte de l'ordre — le script le fait.
- **409** : quelqu'un a enregistré depuis la page entre la lecture et l'écriture. Relire, refaire, réécrire ; jamais
  forcer.
- **423 : la soumission est FIGÉE.** Une soumission « en attente de signature » ou « Acceptée » refuse toute écriture —
  `soumission_base.py`, mais aussi le bouton « Reporter » d'une demande de prix. Ne pas réessayer : le Répondant (ou la
  personne qui mène le dossier) fait un avenant (« Modifier (avenant) », dans la page) s'il faut la changer. Les annexes
  figées des soumissions envoyées comptent dans l'espace des pièces.
- **Une soumission envoyée au client peut rester « brouillon » dans la base** : son statut se tient à la main. La base
  porte toujours ce que le client a reçu : une offre partie hors de la base (un Word, un PDF) devient, le jour de
  l'envoi, une révision de la soumission, au oui de la personne qui mène le dossier — c'est la soumission de la base
  qui crée le chantier à « Acceptée ».
- **« Importer le Métré »** (la page) n'écrit que la main-d'œuvre et le métré de la soumission, en nouvelle version :
  jamais dans une soumission à la corbeille, signée ou « Acceptée ».

## Avant d'envoyer une soumission au client

La page produit le document client. L'envoi est hors de portée d'une session (l'offre d'un contrat) : tout part en
brouillon, et la personne qui mène le dossier l'envoie (règle 1). Avant :
- la clause « DURÉE » ne porte plus « [X] mois » ;
- chaque ligne cite la bonne soumission, avant taxes ;
- chaque ligne à 0 est soit exclue par écrit, soit chiffrée ;
- la vérification des soumissions fournisseurs du chantier est faite : qui a répondu, qui n'a pas répondu ;
- le rapprochement du métré et de la soumission est au fichier vivant du projet, à zéro manquante, et l'onglet
  « Contrat » montre ce qu'il faut (`Demandes de prix et fournisseurs.md`, § Les soumissions client).

## Les demandes de prix

Le suivi des soumissions demandées aux fournisseurs vit à côté : `/demandes/`, sous le même accès que les Soumissions.
Tables `dp_demandes`, `dp_fournisseurs` (le carnet) et `dp_journal` (qui a changé quoi). **Rien ne s'efface** : une
demande « supprimée » sort des listes et se restaure. Eve est seule à écrire au module (au poste du Dirigeant, l'Eve de
ce poste inscrit les demandes parties de sa boîte).

- **Une demande** = un fournisseur, un corps de métier, une soumission et, si possible, sa ligne. États : rédigée,
  envoyée, promise, reçue, retenue, non retenue, déclinée, annulée. La page signale une relance 6 jours ouvrables après
  l'envoi ou la dernière relance, et une soumission reçue qui expire dans 7 jours. Les montants s'écrivent en texte,
  `"1234.56"` ; les pièces (60 au plus) sont des chemins relatifs au dossier partagé, ouverts par leur lien OneDrive.
- **La page** : la vue « Projets », une carte par numéro de projet, au nom du dossier ; trier (numéro de projet, plus
  récent, client), filtrer (corps de métier, projet ; Tous, À relancer, En attente, Tout reçu, Commandé, Sans date de
  commande) ; chercher aussi par numéro de demande, numéro de soumission du fournisseur, contact, ville. « Préparer le
  courriel (.eml) » écrit le courriel court d'une demande (`Demandes de prix et fournisseurs.md`).
- 🔴 **Relancer après 6 jours ouvrables sans réponse, pour la première demande d'un nouveau projet, et l'inscrire au
  module** : `python scripts/demandes_base.py relances` dit les demandes dues, par la règle même de la page (6 jours
  ouvrables après l'envoi ou la dernière relance, les fériés du Québec ; une promesse non tenue, le lendemain) ; un
  suivi « … relancer le … » avec une date garde sa date, et « Ne pas relancer » écarte la demande. La veille du poste qui
  mène écrit `RELANCE` chaque jour de semaine dès 8 h. Avant de relancer, vérifier que la demande sert encore
  (`Demandes de prix et fournisseurs.md`). La relance répond au courriel d'origine (remettre le destinataire : répondre
  à un envoyé s'adresse à soi-même) ; elle se prépare en brouillon dans la boîte d'où la demande est partie, par l'Eve
  du poste qui sert cette boîte, et la personne dont c'est la boîte l'envoie ; une fois envoyée, `modifier ID --relance
  AAAA-MM-JJ:note --piece "Relance du …=<le .msg rangé>" --suivi "… ; sans nouvelles, relancer le …" --suivi-quand …`.
- **Une soumission révisée** : `modifier ID --remplacer --partie "libellé=montant" …` remplace toutes ses parties (sans
  `--remplacer`, les parties s'ajoutent, et deux versions s'additionneraient).
- **Par l'API** : `POST /demandes/api/import?simulation=1` avec `{fournisseurs, demandes}`. Le carnet est complété sans
  rien retirer ; une demande en double (même soumission, même fournisseur, même corps de métier) est ignorée. ⚠️
  **L'import garde les demandes valides même si d'autres sont refusées** : la simulation doit rendre `erreurs: []`
  avant la vraie écriture. Une correction : `PUT /demandes/api/demandes/<n>` avec `{demande, rev}`.
- ⚠️ **« Reporter »** (le bouton de la page) écrit le prix **et** le fournisseur de la demande dans la ligne liée de la
  soumission. Ne jamais lier une demande à une ligne qui additionne plusieurs soumissions. Des demandes concurrentes
  pour le même travail partagent la même ligne (c'est ainsi que la page les compare) : **seul le prix retenu s'y
  reporte**.
- ⚠️ **« Retenir »** propose de fermer les autres offres du même corps de métier (état « annulée ») : une case par
  offre, cochée d'office seulement pour une soumission reçue du même groupe ; une demande sans réponse ne s'annule
  jamais d'office. Relire les cases avant de valider, et écrire le corps de métier avec soin (`demandes_base.py liste`
  montre ceux en usage).

### 🔴 TOUJOURS — chaque demande de prix entre dans le module

**Toute demande de prix qui part — courriel à un fournisseur ou à un sous-traitant — s'inscrit ici, et chaque suite s'y
reporte.** Le geste passe par `scripts\demandes_base.py`, qui simule par défaut ; `--ecrire` écrit, puis relit.

1. **Une demande envoyée.** Vérifier d'abord qu'elle est aux Éléments envoyés (on n'inscrit pas un brouillon) ; la
   veille la range au `05. Communication` du projet. Puis :
   `ajouter --soumission N --volet … --section … --fournisseur … --contact … --telephone … --courriel …
   --envoi AAAA-MM-JJ --piece "Demande du …=<le .msg rangé>"`. Un fournisseur neuf entre au carnet dans le même geste
   (`--carnet-note` : licence RBQ, site). Un nom voisin, le même courriel ou le même téléphone déjà au carnet font
   refuser : on n'y fait pas deux fiches de la même entreprise (`--nouveau-fournisseur` si c'est bien une autre).
2. **Une relance** : `modifier ID --relance AAAA-MM-JJ[:note]`.
3. **Une réponse** : `modifier ID --statut promise|recue|declinee --reponse AAAA-MM-JJ` ; pour une soumission reçue,
   aussi `--numero`, `--montant` (avant taxes), `--tps`, `--tvq`, `--total`, `--validite`, et la pièce classée sous
   `02. Soumissions fournisseurs\SECTION N` (`--piece`).
4. **Une commande passée** : `modifier ID --commande AAAA-MM-JJ --commande-par "Prénom Nom" --piece "Commande du …=<le
   courriel ou le bon>"`. Le jour et la personne se lisent sur la pièce ; sans pièce, on n'écrit rien (la page montre un
   tiret, jamais « pas commandé »). Une commande est le geste d'une personne : jamais notre nom.
5. **Retenir et supprimer** se font dans la page : ils touchent les autres demandes du même corps de métier.
   **Reporter** le prix dans la soumission client : TOUJOURS (§ suivant).

`liste --projet 101`, `voir N` et `carnet --cherche …` lisent sans rien écrire.

**Plusieurs demandes d'un coup — `lot`.** Pour tout un chantier : un fichier JSON dans le dossier temporaire, jamais
dans OneDrive — `{"soumission": N, "demandes": [ … ]}`, chaque demande avec les champs de la page (fournisseur, volet,
section, ligne par son CODE, statut, envoi, relances, réponse, numéro, montant avant taxes, taxes, validité, parties,
conditions, exclusions, à vérifier, notes, pièces, suivi). `lot fichier.json` simule, `--ecrire` inscrit puis relit.
Mêmes contrôles qu'`ajouter`, un nom voisin comparé aussi aux fiches du même lot ; une seule demande refusée bloque tout
le lot (`--malgre-refus` pour passer outre).

⚠️ **Les numéros sautent** : chaque simulation du serveur réserve des numéros que la base ne rend pas. C'est sans
conséquence.

### 🔴 TOUJOURS — Reporter un prix reçu : la demande, la soumission client, la pièce et son lien

**Chaque soumission de fournisseur reçue va, sans redemander, à trois endroits de la base : sa demande de prix, la ligne
de la soumission client, et la copie de la pièce, avec son lien.**

**Quand** : à chaque soumission de fournisseur reçue — ligne `PDF` de la veille, `/matin`, `/quitte`, une pièce déposée
à la main ou par le dépôt chez nous —, une fois la pièce lue et classée sous `02. Soumissions fournisseurs\SECTION N`,
son courriel OK ou vérifié par la personne (règle 6), et Clara ayant dit la soumission client libre (Eve le lui demande
avant de reporter).

**Tout courriel qui entre, même sans PDF** : une réponse de fournisseur arrive aussi par une ligne `RANGÉ` ou
`À CONFIRMER` de la veille, le prix dans le corps du courriel (au pied carré, par exemple). Même geste. 🔴 **Un prix qui
n'arrive que par un lien** (un portail, un partage, un téléchargement) ne s'ouvre pas et ne donne aucun prix : on demande
au fournisseur sa soumission en PDF joint, en brouillon (règle 6), ou on lui ouvre un lien de dépôt (`depots_base.py`).

**Le geste** — simulation d'abord, `--ecrire` ensuite, à chaque étape :
1. **La demande** : `demandes_base.py modifier ID --statut recue --reponse … --numero … --montant … [--tps … --tvq …
   --total …] --validite … --piece "Soumission … (PDF)=<la pièce classée>" --piece "Réponse du …=<le .msg rangé>"`.
   Le `--ecrire` copie chaque pièce dans la base (`pc_pieces`, ligne « Pièce »). Une demande pas encore inscrite
   s'inscrit d'abord (`ajouter`).
2. **La ligne** : dans la soumission **vivante** du dossier (`soumission_base.py liste` ; une demande encore liée à une
   soumission à la corbeille se relie à la vivante), la ligne du gabarit pour ce poste.
3. **Le report** : `soumission_base.py lire N --json F` (dossier temporaire, jamais OneDrive) ; dans la ligne, `prix` =
   le montant AVANT taxes, `fournisseur`, un libellé qui **cite la soumission reçue** (« Fournisseur Exemple inc.
   S-0001 — plomberie brute »), `attente` à faux ; `ecrire N F` : relire les changements et les totaux ; puis
   `--ecrire`, qui relit et refait le calcul. Une soumission qui tient dans une seule ligne peut aussi passer par le
   bouton « Reporter » de la page (ou `POST /demandes/api/demandes/<n>/reporter`), une fois la demande liée.
4. **Le lien** : `demandes_base.py modifier ID --ligne CODE` (la ligne principale). La page des Soumissions montre
   alors, sous les lignes de ce fournisseur, la pièce gardée dans la base et son lien
   (`/soumission/api/soumissions/N/annexes`) ; dans le module, chaque pièce s'ouvre par `/demandes/pieces/<id>`
   (l'`id` de `pc_pieces`). **Donner ce lien à la personne**, avec le lien OneDrive de la copie locale.

**Une soumission sur deux lignes du gabarit** (plomberie brute et budget d'appareils ; gouttières et grillage ; fenêtres
et porte de garage ; fondation et finition des dalles ; portes et escalier) : chaque part dans sa ligne, lue sur la
pièce, leur somme égale au montant de la demande ; sur la demande, `--partie` pour chaque part, et une note : **ne pas
se servir de « Reporter »**, qui mettrait le total dans la seule ligne liée.

**Ne pas reporter, mais le dire à la personne** :
- un **prix concurrent** : la ligne porte déjà le prix d'un autre fournisseur pour le même travail — lier la demande à
  la même ligne (la page les compare) et laisser la personne retenir ; seul le prix retenu va dans la ligne ;
- une soumission **figée** (423 : en attente de signature, acceptée) : un avenant, par le Répondant ; une ligne
  **« Vérifiée »** ;
- un courriel SUSPECT, ou « à vérifier » que la personne n'a pas vérifié (règle 6) ;
- une promesse ou une question du fournisseur : la demande seulement (`--statut promise`, `--suivi`).

Un prix « approximatif » se reporte, et la demande le dit : **le libellé et le commentaire de section s'affichent chez
le client**, aucune note interne là.

### À la réception d'une soumission par courriel — les leçons

1. **Lire chaque pièce jointe, page par page, avant d'écrire un prix.** Une offre séparée peut se cacher dans un scan
   qui a l'air d'être la suite d'un autre (un plancher radiant chiffré à part, par exemple). Un agent contre-lit les
   originaux, sans les conclusions de la première lecture.
2. **Une pièce qui porte un mot de passe ou un code d'accès** (un portail de fournisseur, sur une grille de choix du
   client) reste au dossier OneDrive, **jamais dans la base**. On ne recopie pas le code. Le contrôle des courriels est
   prévenu : `audit_courriels.py ignorer pj:<empreinte>:module --motif "…"`.
3. **Chaque courriel se vérifie (règle 6), même d'un fournisseur dont le précédent était OK.** Un courriel authentifié
   (SPF, DKIM et DMARC passent) peut être SUSPECT — des liens de signature réécrits par un service de sécurité, par
   exemple. On ne s'en sert qu'une fois la personne sûre que c'est un vrai courriel.
4. **Une question envoyée au fournisseur après la demande** (par Clara ou par Eve) devient une pièce de sa demande
   (`modifier ID --piece`). Sinon, le contrôle signale « DEMANDE HORS MODULE ».
5. **Une réponse partielle** (une partie du volet seulement) : le statut passe à « reçue » ; ce qui manque va dans « à
   vérifier » ; un suivi, avec sa date.
6. **Un prix pour ce que la soumission client marque « NON INCLUS » ou « fourni par le client »** ne se reporte pas :
   c'est une question de portée, en tâche dans la « Ma journée » de la personne qui mène le dossier.
7. **Une soumission en deux parties** (le brut et la finition) : ses parties vont en `--partie`. Une offre séparée prend
   sa propre ligne, créée par Clara. La demande se lie à la ligne principale.
8. **Le nom d'une pièce classée peut changer** : un nom trop long pour le chemin (259 caractères depuis la racine la
   plus longue), `classer_courriels.py pdf-classer` demande un `--nom`, ou le coupe par « … » avec `--couper`. Prendre
   le nom réel dans le dossier avant `--piece`, sinon « Pièce introuvable ».
9. **À la réception, Clara vérifie la soumission contre le plan** : les quantités, ce qui manque, ce qui est en trop
   (la demande ne portait aucun chiffre : le fournisseur a pris ses quantités au plan et en répond).

### Le carnet des fournisseurs — les fiches du module

🔴 **Une seule source de vérité** : les coordonnées des fournisseurs vivent dans les fiches du module ;
`Fichiers vivants\Entreprise\Fournisseurs.md` n'en est qu'une copie. Le script : `scripts/fournisseurs_base.py` —
`liste [--cherche X]`, `voir ID`, `comparer` (le fichier contre la base), `creer "Nom" --volet … --contact "Nom ; Rôle ;
Téléphone ; Courriel" --note "…"`, `note ID "texte"` (ajoute une ligne aux notes) et `importer` ; simulation par défaut,
`--ecrire` pour écrire. Une fiche : entreprise, corps de métier, contacts, notes, actif. Pas de case « adresse » :
l'adresse, la RBQ, le NEQ et les taxes vont dans les notes, avec leur source entre crochets. `ajouter` (une demande)
complète la fiche sans rien retirer et refuse un doublon ; `creer` refuse un nom déjà pris et une fiche voisine (même
courriel ou même téléphone ; `--malgre-voisines` passe outre). Une adresse que plusieurs fournisseurs partagent (celle
d'une plateforme de facturation) se déclare au profil de l'entreprise (`courriels_generiques`) et ne compte plus pour le
rapprochement.

⚠️ **Une demande reste liée à sa soumission même à la corbeille.** Avant d'inscrire une demande, `soumission_base.py
liste` dit laquelle est vivante ; sans certitude, l'inscrire sous `--projet « NNN — client — adresse »` plutôt que sous
une soumission. `demandes_base.py modifier ID --soumission N` fait le rattachement, et ses lignes doivent se retrouver
dans la soumission vivante.

### Les pièces dans la base — courriels, PDF et autres fichiers

🔴 **Tout va aussi dans la base.** La copie locale reste ; la base en garde une de plus, table `pc_pieces`, servie sous
l'accès de chaque module (`/demandes/pieces/…`, `/comptabilite/pieces/…`) : un clic ouvre le PDF, la photo ou le
courriel (`.msg`) depuis la page, sans passer par OneDrive.

- **Ce qui part tout seul** : chaque `--ecrire` de `demandes_base.py` (ajouter, modifier, lot) et de `compta_base.py`
  (inscrire) envoie aussi les pièces citées qui sont sur le poste ; la ligne « Pièce » le dit, et un échec ne défait pas
  l'écriture.
- **Ce qui manque** : `demandes_base.py pieces [--projet NNN | --soumission N]` et `compta_base.py pieces` simulent
  (les comptes), puis `--ecrire` envoie un fichier à la fois, en reprenant là où ils s'étaient arrêtés. **Jamais
  d'écrasement** : une pièce plus récente jointe par la page n'est pas remplacée (« conflit »). 40 Mo au plus par pièce.
- **Ailleurs** : un plan ou un fichier utile au chantier va aux Documents du chantier (`documents_base.py` ; Carte de la
  base, § 2 bis) ; les courriels rangés au `05. Communication`, par `courriels_base.py`, une fois ses tables créées avec
  l'accord du Répondant ; le `Scan`, une copie locale seulement. Tant qu'un document n'est pas dans la base, le dire :
  jamais laisser croire qu'il y est. Tout copier reste une dépense, à décider par le Répondant. `/plans/` et
  `/photos/` sont des pages, refusées au jeton (403).

## Les soumissions en ligne

Le bloc entre les deux balises est régénéré par `soumission_base.py vivant --ecrire` : ne rien écrire entre elles, ne
jamais les retirer (sans elles, le script ne touche pas au fichier).

<!-- soumissions -->
| N° | Dossier | Client ou titre | Révision | Statut | Date | Dernière mise à jour |
|---|---|---|---|---|---|---|

Aucune soumission relevée. Ni montant ici : ils se lisent dans la page, ou par `soumission_base.py liste`.
<!-- /soumissions -->
