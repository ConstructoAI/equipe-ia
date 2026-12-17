# La Comptabilité dans la base — le mode d'emploi

> Trousse Équipe IA — gracieuseté de Sylvain Leduc, Constructo AI.

> **But.** Qu'une session sache lire et tenir la Comptabilité d'Entrepreneur Général sans la redécouvrir : ses onglets,
> ce que chaque accès peut faire, les routes, les outils, et ce qui piège. **Un lieu par sujet** : ici, le COMMENT ; les
> règles communes de la comptabilité : `Equipe_IA\Eric\Comptabilité.md` ; ce que fait Éric, pas à pas :
> `Equipe_IA\Eric\CLAUDE.md`.
>
> **Son seul écrivain : Éric** (le comptable des projets ; celui du poste qui mène : le Serveur local, sinon le poste du
> Répondant), à la main, à chaque changement du module ; les autres lui passent leurs corrections au fil. **La Comptabilité
> décide.** Un manque du logiciel se note dans `Equipe_IA\Clara\besoins_base_EG.md` (§ 10).
>
> ⚠️ **Ni montants ni données de client ici** (un fichier du dossier partagé) : des règles seulement. Les montants se
> lisent dans la base, par le numéro de la facture.

## 1. La page et ses onglets

`/comptabilite/` (à l'adresse du logiciel au profil de l'entreprise) ; aucune page ne s'ouvre au jeton. **Qui l'ouvre** :
la connexion de l'entreprise, ou un employé au rôle « Admin », en lecture ET en écriture ; le logiciel la refuse au rôle
« Employé », comme les Demandes de prix et le tableau du bureau. Les employés de chantier sont au rôle « Employé » : leur
tableau de bord ne montre rien d'argent. **Donner le rôle « Admin » à quelqu'un, c'est lui ouvrir l'argent** : une
décision d'accès, au Répondant.

| Onglet | Ce qu'il montre | Ses données |
|---|---|---|
| **Tableau de bord** | chiffres clés, dépenses par mois (contrat et extras), revenus, encaissé, à recevoir, en retard, marge par chantier | calculé DANS la page (§ 7) |
| **Factures reçues** | les factures des fournisseurs et des sous-traitants : corriger, ajouter, retirer, exporter, imprimer | `compta_factures` |
| **Factures clients** | les factures émises aux clients (acompte, progressive, finale, extra) et leur encaissement | `compta_revenus` |
| Sommaires | par mois, par fournisseur, par chantier, les taxes par trimestre | `GET …/sommaires` (les dépenses seulement) |
| **Extras** (`/comptabilite/extras/`) | les extras d'un chantier contre le contrat, « à présenter au client », le bilan | `ex_*` (§ 6) |
| **Facturation** (`/comptabilite/facturation/`) | les factures faites dans Entrepreneur Général, émises au client | `fac_documents` (§ 5) |
| **Bons de commande** (`/comptabilite/commandes/`) | les bons de commande aux fournisseurs | `fac_documents` (§ 5) |

## 2. Les accès — qui peut quoi

| Accès | Ce que c'est | Ce qu'il ouvre |
|---|---|---|
| **Le jeton d'Eve** | le seul jeton de l'entreprise (`Equipe_IA\acces_base.env`, lu par `acces_base.py`) ; les scripts le prennent seuls, il ne s'affiche jamais | toutes les routes de données ci-dessous, `/api/compta/*` comme `/comptabilite/*`, en lecture et en écriture, comme un administrateur ; jamais les pages HTML |
| **Une session du bureau** | la connexion de l'entreprise, ou un employé au rôle « Admin » (§ 1), dans un navigateur | les pages et toutes leurs routes |

- **L'auteur.** Au jeton, une écriture par `/comptabilite/api/…` demande `auteur` (le nom de la session :
  « Éric (comptable, <poste>) »), que la page montre marqué « (jeton) » ; un paramètre d'adresse inconnu ou répété, ou
  une clé de trop dans l'envoi, y est refusé (400), rien de fait. Une écriture par `/api/compta` (les imports et les
  pièces des scripts) garde `qui = "script"` : le nom de la session (`--qui "Éric (comptable, <poste>)"`) va dans le
  champ `source` de la facture.
- **Toute écriture** veut du JSON (sinon 415), aucun en-tête `Origin` étranger (403), et le `maj` courant (sinon 409).
- **Rien ne s'efface pour de bon** : « retirer » et « annuler » posent une marque ; une pièce remplacée est purgée
  30 jours après.
- **Un 401 ou un 403 arrête** : on n'insiste pas (des jetons refusés en série bloquent l'adresse du bureau : 429).
- **Dans Git Bash**, une route qui commence par « / » devient un chemin Windows : `MSYS_NO_PATHCONV=1` devant la
  commande.

## 3. Les factures reçues — `compta_factures`

- **La fiche** : `date`, `fournisseur`, `numero`, `chantier` (texte libre : l'étiquette de la comptabilité), `section`
  (1 à 13, 10A), `sous_total`, `tps`, `tvq`, `total`, `extra` (le **nom** de l'extra), `verifie` (« oui » : **la
  Comptabilité** l'a contrôlée à la main, pour la payer ; une session ne coche jamais la case), `confiance` (`sur`,
  `a verifier`, `illisible`, `a repartir`), `note`, `chemin` (relatif au dossier partagé), `source`, `retiree`. **La
  clé : `date|numéro|chemin`.**
- **`source`** dit qui l'a écrite en dernier : une saisie par `compta_base.py inscrire` (le nom donné à `--qui`), ou
  **`page`** (écrite ou corrigée en dernier dans la page, ou par `/comptabilite/api`).
- **Lire** : `python scripts/compta_base.py chercher --numero …` (le numéro d'abord : un doublon se cherche par lui,
  jamais par le montant ; aussi `--fournisseur`, `--chantier`, `--date`, `--retirees`). `chercher` ne montre ni le
  sous-total, ni les taxes, ni l'extra, ni la note : la fiche entière se lit par `compta_base.factures_de_la_base()`
  (`GET /api/compta/factures`), par un petit lecteur gardé hors du dossier partagé, qui n'affiche jamais le jeton ; avec
  l'identifiant, le `maj` et la marque « retirée » : `GET /comptabilite/api/factures?retirees=1`.
- **Inscrire, ou corriger sous la même clé** : `compta_base.py inscrire --qui "Éric (comptable, <poste>)" --date
  AAAA-MM-JJ --fournisseur "…" --numero "…" --chantier "…" --section N --sous-total … --tps … --tvq … --total …
  --confiance sur --chemin "Dossier Clients\…\07. Facture\SECTION N — …\x.pdf" [--extra "Nom de l'extra"] [--note "…"]`.
  Par défaut il simule (`POST /api/compta/import?simulation=1` : l'import entier, puis annulé) et dit ce qui bloquerait ;
  avec `--ecrire`, il écrit, relit la facture en base et envoie la pièce. Il refuse, sauf option expresse : une pièce
  introuvable (`--sans-piece`) ; un fournisseur ou un chantier écrit autrement que dans la base (`--nouveau-fournisseur`,
  `--nouveau-chantier` : les sommaires en feraient deux) ; le même fournisseur et le même numéro sous une autre clé
  (`--jumelle` : une facture répartie sur deux chantiers). L'import :
  - **ne retire jamais** rien ;
  - **protège** une facture écrite en dernier par la page (`protegees`) : il ne la modifie plus ;
  - **ne change jamais une clé** : changer le numéro, la date ou le chemin d'une fiche crée une fiche NOUVELLE (et
    laisse l'ancienne : un doublon). Changer une clé se fait dans la page ;
  - refuse une source « page » ou « facturation » (400).
- **Une répartition entre deux chantiers dont un côté est « page »** : la fiche « page » refuse le script ; si un seul
  côté est « page », tout se fait dans la page (écrire seul l'autre côté compterait double). Éric prépare la feuille,
  fiche par fiche, les montants hors du dossier partagé.
- **Déplacer la pièce d'une facture déjà inscrite casse son lien** (le chemin est dans la clé) : le chemin se change dans
  la page d'abord ; une note qui dit où est la pièce se corrige avec `--sans-piece`.
- **Une fiche sans numéro** échappe à la recherche du doublon ; le numéro et la date sont dans la clé : à la page. Les
  taxes, elles, se corrigent au script (une fiche libre, la même clé).
- **Corriger une fiche « page », ou changer sa clé, par script** : techniquement, `PUT /comptabilite/api/factures/<id>`
  `{facture, maj}` le permet au jeton, avec son `auteur` (§ 2) ; son essai, `?essai=1`, vérifie tout sans rien écrire
  (la réponse porte `X-Essai: 1`), et la fiche écrite devient « page ». **Règle de l'équipe : pas sans une décision
  prise en équipe** ; d'ici là, ces corrections se font dans la page, par une personne.
- **Retirer** : `POST /comptabilite/api/factures/<id>/retirer` `{raison, maj}` (et `…/retablir`). **Une facture se
  retire dans la page, par une personne, jamais par une session** (règle 2).
- **Les pièces** : `POST /api/compta/pieces?chemin=…&nom=…` (les octets tels quels ; un même chemin remplace l'ancienne
  pièce) ; `compta_base.py pieces` (ce qui manque, puis `--ecrire`) ; `GET /comptabilite/pieces/<id>` (le fichier).
  `inscrire --ecrire` envoie la pièce dans la foulée. La page ouvre le PDF ; le nom du fichier d'origine est un lien
  OneDrive : la pièce reste dans son dossier de chantier.
- **Le lien OneDrive d'une pièce** : celui de la page « Partagés » du OneDrive qui porte le dossier partagé, codé comme
  SharePoint le code ; `compta_base.py` le fabrique à partir du chemin et du profil de l'entreprise (son bloc
  `microsoft365`), et `chercher` et `inscrire` l'affichent.
- **Le journal** : `GET /comptabilite/api/changements[?id=…&limite=…]` (ses heures en UTC : § 9, piège 12).
- **Après chaque `--ecrire`** : le fichier vivant comptable suit la base (§ 8), par son seul écrivain.

## 4. Les factures clients — `compta_revenus`

- **La fiche** : `numero` (**la clé**, en texte), `date`, `chantier`, `sorte` (acompte, progressive, finale, extra,
  autre), `objet`, `sous_total`, `tps`, `tvq`, `total`, **`encaissee`** (une date, ou vide = à recevoir), `verifie`,
  `confiance`, `note`, `chemin` (le PDF du `08. Acompte client`), `source`.
- **Le chantier s'écrit comme les dépenses l'écrivent** : la marge par chantier se calcule par cette étiquette. Une
  étiquette différente coupe un chantier en deux au tableau de bord.
- **Lire et inscrire** : `python scripts/revenus_base.py chercher --numero …`, puis `inscrire --qui "Éric (comptable,
  <poste>)" --numero … --date … --chantier "…" --sorte acompte|progressive|finale|extra --objet "…" --sous-total … --tps
  … --tvq … --total … --confiance sur --chemin "Dossier Clients\…\08. Acompte client\x.pdf"` (simulation, puis
  `--ecrire`, qui écrit, relit et envoie le PDF ; l'outil contrôle sous-total + TPS + TVQ = total) ;
  `--encaissee AAAA-MM-JJ` seulement sur une preuve du paiement reçu. **Jamais par `compta_base.py`** : une facture
  émise y deviendrait une dépense.
- **Une facture émise par la Facturation** y entre seule, à l'émission (§ 5) : `source = facturation`, `verifie = oui`,
  `confiance = émise ici`, `encaissee` vide. L'import (`revenus_base.py`) ne la touche pas ; la page ne peut plus en
  changer le numéro, la date ni les montants. L'encaissement se note dans l'onglet Factures clients.
- **Ni paiement partiel ni retenue** : une seule date `encaissee`. Une facture payée moins une retenue (la retenue d'un
  chantier commercial, par exemple) ne peut pas s'y dire : à noter en `note`, la décision à la Comptabilité (§ 10).

## 5. La Facturation et les bons de commande — `fac_documents`

- **Les routes** (au jeton ou au bureau) : `GET /comptabilite/facturation/api/etat` (documents, projets, chantiers,
  soumissions, réglages, entreprise) et la même sous `/comptabilite/commandes/` (avec `fournisseurs`) ; `POST
  …/api/documents` (un brouillon), dans une enveloppe : `{"document": {…}, "cle": "…"}` — le document seul est refusé
  (400) ; la clé, au niveau de l'envoi et non dans le document, empêche un double ; `PUT …/api/documents/<id>` (un
  brouillon seulement, sinon 423) ; `POST …/<id>/emettre`, `…/retirer`, `…/retablir` ; la Facturation : `…/<id>/credit` ;
  les commandes : `…/<id>/recu`, `…/annuler` ; `PUT …/api/reglages` ; `GET …/api/journal` ;
  `GET /comptabilite/facturation/api/liens` (`{revenuId: docId}`). La lecture de l'état se fait par `…/api/etat`,
  jamais par `…/api/documents`, qui ne fait que créer.
- **Au jeton, les montants sont en cents** ; le serveur recalcule les totaux et les taxes à partir des lignes ; le numéro
  se donne à l'émission.
- **Émettre une facture** crée sa fiche dans `compta_revenus`, en une seule transaction, au prochain numéro. **Son
  `chantier` est le champ « Projet » du document** (`projet.nom`), prérempli depuis le lien des Extras, le nom du
  chantier au Bon de travail, ou la soumission. Un « Projet » écrit autrement que l'étiquette des dépenses, ou relié à
  aucun chantier (`projet.chantier` vide), sort de la marge du chantier : **vérifier le « Projet » AVANT l'émission**.
- **Le champ `paye`** (« DÉJÀ PAYÉ ») ne vit que sur la facture imprimée : il n'est pas copié dans les factures clients.
- **Émettre un bon de commande** ne crée rien dans la comptabilité.
- **Hors de portée d'une session** : émettre une facture ou un bon de commande. Éric prépare le brouillon d'une facture
  (le brouillon est la préparation : il n'y a pas de simulation) ; la Comptabilité l'émet. Après l'émission, la fiche
  créée seule dans les factures clients se vérifie (`revenus_base.py chercher`). Un bon de commande à un fournisseur :
  une commande, donc un engagement, que la personne du rôle fait.

## 6. Les Extras — `/comptabilite/extras`

- **Les routes** (au jeton ou au bureau) : `GET …/api/donnees[?chantier=<id>]` (tout ce que la page montre ; il n'y a ni
  `…/etat`, ni `GET …/reglages`, ni `GET …/presentations` : 405) ; `GET …/api/traces` (les dessins des signatures, et non
  l'historique des écritures) ; `PUT …/api/reglages` et `…/classeur` `{chantier, …, maj}` ; `POST …/api/presentations` et
  `…/presentations/<id>/annuler` ; `POST …/api/importer` ; les fiches : `POST …/api/<sorte>`, `PUT …/api/<sorte>/<id>`,
  `POST …/api/<sorte>/<id>/retirer` (sorte : postes, questions, references, documents, lignes, analyses). Chaque écriture
  garde `qui`. Au `GET …/api/donnees`, les postes et les analyses sont rangés sous leur chantier
  (`chantiers[].postes`, `chantiers[].analyses`).
- **L'outil** : `Equipe_IA\Clara\scripts\extras_base.py` (rangé avec les scripts de Clara) : `chantiers`, `voir NNN`,
  `fiche`, `modifier`, `ajouter`, en simulation d'abord. **Un `PUT` remplace la fiche entière** : l'outil la relit, la
  fusionne et la renvoie entière. **Un seul écrivain du module : Éric** ; les autres sessions le lisent. L'outil connaît
  aussi les rangées d'heures (`heures`, une par employé et par semaine) : internes, jamais au fil, dans un fichier du
  dossier partagé ni dans un document du client.
- **Les limites d'un poste** (le serveur refuse au-delà, et la simulation ne les vérifie pas) : le titre, 300 caractères ;
  le texte et la référence, 4 000 ; le « calcul », 500 ; le « quand » (« Date » à la page), 120 ; le dossier, 500 ; la
  ligne, 60. Un état omis vaut « attente ».
- **Une facture compte comme extra** quand son `extra` n'est ni vide, ni « non », « 0 » ou « faux », qu'elle n'est pas
  retirée, et que son `chantier` est relié, dans les « Réglages du chantier » des Extras, à un chantier du Bon de
  travail. Un nom de la comptabilité relié à deux chantiers n'est relié à aucun. Pour qu'elle y arrive juste :
  `inscrire --extra "Nom de l'extra"`, le `chantier` écrit comme les autres factures du client, le `--sous-total` avant
  taxes (sans lui, le module prend le total, taxes comprises, pour l'avant-taxes), et la pièce.
- **Le lien facture-poste** : une facture qui est le coûtant d'un poste au prix fixé se lie à ce poste (son champ
  `factures`, les identifiants de la Comptabilité, 50 au plus) ; elle sort de « À présenter au client » et reste extra
  partout ailleurs. Au jeton : `extras_base.py modifier poste <id> --champ factures+=<id>` (`factures-=…` pour délier,
  `factures=aucune` pour tout délier) ; l'id se lit dans `facturesExtra` de `…/api/donnees`. Le serveur refuse une
  facture inconnue, retirée, d'un autre chantier, déjà liée, pas marquée extra ou sans sous-total. Un poste retiré libère
  ses factures, avec leur raison. La marge ne se montre que pour un poste « approuve » ou « attente » ; ailleurs, ses
  factures liées ne sont présentées nulle part : à trancher par le Dirigeant.
- **« À présenter au client »** (`aPresenter`) se calcule au serveur : les heures en extra du Bon de travail et les
  factures marquées extra, **moins ce qui a déjà été présenté**. « Présenté » se note par `POST …/api/presentations`
  `{chantier, au, base, maj, lignes[…]}` (409 si quelque chose a changé depuis la lecture) — dans la page, par la
  personne qui présente. **À savoir** : un chantier dont aucune présentation n'est notée garde tout « à présenter », même
  ce qui a déjà été présenté et approuvé par courriel.
- **Les lignes signées et leur signal** : un chantier lit les lignes de sa soumission telles que signées (la dernière
  version « Acceptée » ; sa dernière signature électronique, sinon sa première version, l'acceptation sur papier).
  `GET …/api/donnees?chantier=<id>` porte `lignesVives` (`lues`, `raison`, `reenregistree`, `revision`, `signee`,
  `soumission`, `statut`) ; `lignesVives.reenregistree` dit si la soumission a été réenregistrée depuis la signature, et
  la page montre alors un avis et ses liens (« Voir la version signée · Voir la version du jour »). Une lecture en panne :
  « illisible », jamais les lignes du jour. **Ces lignes et leur signal ne se lisent qu'à la demande d'un chantier**
  (`?chantier=`), pas dans la vue générale : une vérification avant/après les lit chantier par chantier. Un chantier
  d'avant sa vente reste « sans soumission » jusqu'à sa conversion « Acceptée ». Un changement déjà aux lignes signées
  (une Modification signée en ligne) ne reste pas aussi en poste au bilan.
- **Le prix du contrat** : la case `classeur.sousTotalDevis`, « Prix du contrat — le sous-total du devis signé, avant
  taxes », au Sommaire du devis (avec `dateDevis`) ; vide, la page écrit « à inscrire », et le prix ajusté ne compte que
  les écarts et les ajoutés (`ajusté = prix + écarts + ajoutés`). **Ce n'est pas `classeur.remis`** : ce bloc
  (`remis.prix`, `dateRemis`, `ecartRemis`) est le dernier bilan remis au client. Un prix signé à la vente (`prixSigne`,
  un chantier converti par Entrepreneur Général) s'inscrit d'un geste, « Inscrire le prix signé » ; sinon, à la page,
  « Modifier le sommaire du devis », par le Dirigeant ; Éric le prépare, puis relit les totaux. Au jeton, `PUT
  …/api/classeur` remplace le bloc entier (`maj` nul quand le bloc n'existe pas encore, 409 s'il existe) : un classeur qui
  existe se relit et se renvoie entier ; sa `notePrix` est lisible par le client à la page 1 du bilan : aucun numéro
  interne.
- **Les documents d'un chantier** (la sorte `documents`) : le plan, la soumission et le contrat que le chantier suit,
  chacun avec sa révision et son chemin. Contrat ou extra se juge à la révision signée : un document en retard fait
  juger un extra au mauvais plan. Ils se comparent à la soumission et au dossier du client à chaque révision signée.
- **Où un poste compte au prix ajusté** (le calcul de la page) : un poste au bilan « sans ligne » compte aux ajoutés ; un
  poste qui porte une ligne (`ligne` = « l. N », le numéro de la ligne du devis : « sur une ligne », « budget »,
  « déduit ») compte par l'écart de cette ligne, **seulement si elle additionne ses postes** (`reelPostes` vrai) ; sinon,
  il ne compte pas au prix ajusté (il reste au total de son état). Une ligne au réel « fixe » qui n'additionne pas ses
  postes porte elle-même le montant : le poste ne fait que l'expliquer. Un « sans ligne » ne porte pas de ligne : une
  ligne qui additionne ses postes le compterait aussi, deux fois. La clé se compare sans espaces : « l. 4 et 5 » ne
  vise aucune ligne, et seul le numéro de la ligne perd son zéro. Avant de ranger un poste sur une ligne, lire son
  `reelPostes`. Les contrôles d'Éric le vérifient (`scripts\postes_lignes.py`, `scripts\calc_bilan.py`).
- **Jamais un coûtant dans le texte, la référence ni le calcul d'un poste** : ni un prix de fournisseur, ni une somme de
  ses factures ; sa place est le lien facture-poste. Le calcul dit d'où vient le prix sans le chiffrer (« le coûtant + la
  majoration », les numéros des factures). Une recherche de montants lit tous les nombres décimaux et les formules (+, ×,
  −), pas seulement ceux suivis de « $ ».

## 7. Le tableau de bord

- **Il est calculé dans la page** : elle lit `GET /comptabilite/api/factures?retirees=1` et `…/revenus?retirees=1`,
  écarte les retirées, filtre par chantier et par période. `…/sommaires` ne nourrit que les autres onglets.
- **Encaissé** = `encaissee` remplie ; **à recevoir** = vide ; **en retard** = non payée un mois après sa date. Une date
  d'encaissement fausse (un chèque revenu) ou absente (une facture payée mais jamais marquée) fausse directement le
  tableau de bord.
- **La marge par chantier** = les revenus contre les dépenses, **par l'étiquette du chantier** (§ 4) : une étiquette
  différente des deux côtés, et la marge est fausse.

## 8. Les fichiers vivants comptables

`Equipe_IA\Fichiers vivants comptables\Factures Fournisseurs.md`, tiré de la base seule par
`python scripts/fichiers_vivants_compta.py` (l'aperçu), puis `--ecrire` : par chantier, à vérifier, par fournisseur, le
détail, chaque pièce avec son lien OneDrive. Le script ne lit rien d'autre que la base. **Son seul écrivain : l'Éric du
poste qui mène** (le Serveur local, sinon le poste du Répondant), après ses inscriptions, à ses tours et à sa
passation : plusieurs écrivains d'un même fichier du dossier partagé en feraient des copies en conflit. Une facture
inscrite à un autre poste paraît aussitôt dans la base, et ici au plus tard au tour suivant. Un fichier inchangé n'est
pas réécrit ; rien ne s'écrit si la base rend zéro facture. Les factures clients se lisent dans la base (§ 4) : aucun
fichier vivant ne les copie.

## 9. Les pièges — mesurés sur les pièces

Les leçons d'Éric, devenues des règles : `Equipe_IA\Eric\CLAUDE.md`, « La méthode ».

1. **Le doublon se cherche par le numéro, jamais par le montant** (un même total revient sur plusieurs factures).
2. **Une fiche dont le total vient d'une lecture automatique** est souvent la COPIE d'une facture déjà inscrite juste,
   sous un autre nom de fichier, et son total est faux : la quantité et le prix unitaire collés en un seul nombre, ou le
   « montant à payer » (le solde du compte) au lieu du « total de la facture ». Pour chacune : chercher la même date, le
   même fournisseur, une autre fiche.
3. **Deux impressions d'une même facture** (« RÉIMPRESSION #1 », « #2 ») ont des octets différents : l'empreinte ne
   suffit pas ; comparer le texte.
4. **Chez certains marchands, le chantier ne se lit qu'au numéro de commande du client** (« Votre no de commande ») ; le
   bloc « Projet » peut porter une autre adresse. Un nom de client qui a plusieurs chantiers ne dit pas lequel : sans
   décision écrite, la question va à la Comptabilité.
5. **La TVQ** se calcule souvent ligne à ligne : un cent de plus que sur le sous-total n'est pas une erreur. Refaire les
   deux calculs (ligne à ligne et au total) avant de signaler un écart d'un cent.
6. **Les dates** : les factures de l'entreprise s'écrivent jour/mois/année ; certains fournisseurs écrivent
   mois/jour/année (« 04/18/2026 ») : lire le jour qui dépasse 12 ; au doute, la question.
7. **Une facture écrite en dernier par la page** (`source` = `page`) ne se corrige plus par `inscrire` (§ 3).
8. **Une soumission ou un bon de commande** n'est pas une facture : au `02. Soumissions fournisseurs`, pas dans la base
   (un bon de commande inscrit à côté de sa facture compte deux fois).
9. **Une facture sans le numéro de TPS du fournisseur** peut ne pas donner droit au crédit de taxe : la signaler à la
   Comptabilité.
10. **Un loueur d'outils peut ajouter une surcharge non taxée** (une « assurance dommage », en pourcentage des articles
    loués) : la somme sous-total + TPS + TVQ tombe alors sous le total de cette surcharge. Ce n'est pas une erreur : la
    base n'a pas de case pour une troisième charge ; la dire dans la note.
11. **Un PDF peut porter deux pièces** (la facture en page 1, un bon de commande en page 2), et deux fiches le même
    chemin : chaque page se lit avant de crier au doublon ; le « No commande » de la facture et le numéro du bon le disent.
12. **Les heures de la base sont en UTC** (le « Z ») : le `quand` du journal et le `maj` des fiches ; au Québec,
    retrancher 5 heures en hiver, 4 en été. Lue comme locale, une inscription du matin paraît une seconde inscription de
    l'après-midi.

## 10. Ce qui manque au logiciel — à `besoins_base_EG.md`

L'équipe ne programme pas le logiciel : ces manques sont notés dans `Equipe_IA\Clara\besoins_base_EG.md` (sa seule
écrivaine : Clara), et Eve les passe au Répondant, qui les signale au soutien d'Entrepreneur Général.

1. **L'encaissé partiel et la retenue** d'une facture client (un champ et une route) : un client qui paie moins une
   retenue ne peut pas s'inscrire.
2. **À l'émission d'une facture** (la Facturation) : avertir si le « Projet » n'est relié à aucun chantier, ou s'il
   s'écrit autrement que l'étiquette des dépenses.
3. **Une note de crédit** reçue d'un fournisseur se range comme une facture à montants négatifs : un type « crédit » la
   rendrait lisible.

## 11. Le ménage du module

Un tour du module, en lecture seule, cherche : les factures « a verifier » et « a repartir » ; celles que la
Comptabilité n'a pas vérifiées ; les extras « oui » sans nom ; les groupes « même fournisseur, même numéro » (certains
voulus : une facture répartie sur deux chantiers, `--jumelle`) ; les totaux qui ne tombent pas juste (§ 9) ; les factures
du `08. Acompte client` absentes de la base. Les constats chiffrés ne vont dans aucun fichier du dossier partagé ; ce qui
touche l'argent va à la Comptabilité, en tâche, par Eve ; « vérifié » reste son geste (la liste des non vérifiées l'aide
à payer) ; un retrait se fait dans la page, par une personne.

## 12. Les comptes du jour

Ils changent chaque jour : la carte « Argent et fournisseurs » du Tableau de bord d'Entrepreneur Général (l'Éric du
poste qui mène, à son ouverture et à sa passation), et le point du matin d'Eve.
