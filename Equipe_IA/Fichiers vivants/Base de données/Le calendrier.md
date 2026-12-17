# Le calendrier — en ligne, dans la base

> Trousse Équipe IA — gracieuseté de Sylvain Leduc, Constructo AI.

> **Le calendrier d'Entrepreneur Général**, au jeton d'Eve. L'ERP Constructo AI, s'il est branché : `Constructo AI.md`,
> à côté — Eve seule, à la demande.

> **But.** Lire et tenir l'horaire des chantiers sans se tromper de source : où il vit, qui y écrit quoi, comment
> l'écrire par le jeton, ce qui piège. Le `CLAUDE.md` d'Eve garde le titre « Le calendrier » et renvoie ici ; ses
> règles de conduite valent ici et priment. Le format des données : `Carte de la base.md`, § 4 ; les routes des
> opérations et des « à placer » : son § 2 bis ; le code : `Recettes au jeton.md`, § 3 et § 7.
>
> Tenu par l'Eve du poste qui mène (le Serveur local, sinon le poste du Répondant), à la main ; les autres lui passent
> leurs corrections au fil. ⚠️ **Ni montants ni heures ici.**

## 1. Où il vit

- **La page** : `/calendrier` d'Entrepreneur Général (EG), à l'adresse du logiciel au profil de l'entreprise ; le Bon de
  travail est à la racine. Le Gantt et l'Agenda sont des vues de la même page. Elle s'enregistre elle-même et demande
  une connexion.
- **Les données** : la base de l'entreprise — événements, opérations, « à placer », notes, lieux et équipes —, dans
  `bt_document` (id 2). Le serveur garde les 60 dernières versions (`bt_calendrier_versions`) et refuse un
  enregistrement parti d'une version dépassée (409). Les pages ouvertes voient une nouvelle révision en moins d'une
  minute (« Le calendrier a été modifié ailleurs »).
- 🔴 **Toute mise à jour du calendrier se fait dans la base, TOUJOURS par le jeton d'Eve.** Outlook n'est ni la source
  ni une copie tenue de l'horaire : un rendez-vous d'Outlook ne suit rien.
- ⚠️ **Jamais de copie locale de la page** (un `.html` dans un dossier) : elle ferait un second calendrier. Un lien vers
  la page en ligne suffit.
- **Les employés** (rôle « Employé ») lisent le calendrier, sans rien y écrire ; une proposition de leur part passe par
  le bureau. Le mode hors ligne d'EG garde sur leur appareil le calendrier en lecture (« à jour au … ») et les plans des
  chantiers qui ont une opération dans les 14 jours.
- **L'horaire partagé d'une équipe** (un sous-traitant qui voit ses dates) : un lien de `/api/calendrier/partages` ;
  son jeton est un secret (`cal_partages`), jamais écrit dans un fichier ni au fil.

## 2. Les règles

- 🔴 **Jamais un montant dans un texte du calendrier** — une opération, une note, un « à placer » : une facture, un
  acompte ou un prix s'y nomment, sans leur montant. Le mode hors ligne porterait le texte sur l'appareil des employés ;
  leur vue masque un montant (« [montant] »), mais le bureau, le jeton et les copies le lisent tel quel.
- 🔴 **Aucun projet pas signé au calendrier** : ni travaux, ni livraison, ni rendez-vous, ni suggestion de Clara. Ce
  qu'on en retire se garde au dossier du projet (`03. Soumission Client`), pour le remettre à la signature. À la
  signature (le contrat signé en main), on le place, les dates revues.
- **Qui écrit quoi** : Clara tient les sections, les affectations et les dates suggérées (« attente », « À
  confirmer ») ; Eve porte les dates confirmées (`confirme`), sur pièce : la parole d'une personne du rôle (le
  Responsable de chantier pour le chantier et les employés), ou la confirmation écrite d'un fournisseur. Une date
  suggérée reste « attente » jusqu'à cette reconfirmation. Une seule écriture à la fois ; la révision se relit juste
  avant d'écrire.
- **Une date confirmée** porte `confirme_par` (le nom de qui a confirmé), un `ou` sans « approx. » et une ligne
  d'`historique` ; le serveur y ajoute `confirme_source`. Elle fait foi par `confirme_par` et `confirme_source` ; une
  source envoyée ne compte jamais, et l'historique n'est qu'un récit.
- **Une tâche de plusieurs jours = un événement par jour ouvrable** (« — début », « — jour N », « — dernier jour »).
  Les jours ouvrables sautent les fins de semaine et les fériés du lieu `cadm` ; **une fête s'inscrit au calendrier en
  ligne**, type `ferie`.
- **Une commande ou une livraison** se place selon la saison : l'hiver, et les vacances de la construction (l'été, les
  Fêtes) ; un « gros » (une livraison) n'est jamais marqué en retard au Gantt.
- **L'export CSV du Gantt** porte des noms de clients et des adresses : jamais dans un dossier OneDrive partagé.

## 3. Le geste — `calendrier_en_ligne.py`

Le document entier, lu et écrit par le serveur (`GET /api/calendrier?donnees=1`, puis `POST /api/calendrier`
`{"base": <rev>, "donnees": …}`), avec son contrôle de révision et son historique :

```bash
python scripts/calendrier_en_ligne.py lire                        # le résumé : la révision, les événements
python scripts/calendrier_en_ligne.py lire --json "%TEMP%\cal.json"  # les données ET la révision de départ
python scripts/calendrier_en_ligne.py ecrire "%TEMP%\cal.json"     # la simulation : ce qui changerait
python scripts/calendrier_en_ligne.py ecrire "%TEMP%\cal.json" --ecrire
```

1. `lire --json F` — F dans le dossier temporaire, jamais dans OneDrive ni dans le dossier partagé : il porte des
   noms, des adresses et des textes de chantier.
2. Modifier F : le bloc `donnees` (les champs `t`, `h`, `ou`, `type`, `lieu`, `eq` d'un événement), `maj` à la date du
   jour, une ligne à `historique`.
3. `ecrire F` (la simulation), relire ce qui change, puis `ecrire F --ecrire`. Une révision qui a bougé depuis `lire`
   (quelqu'un a enregistré depuis la page) : REFUS, 409 — relire, refaire, réécrire ; personne ne perd son travail.

L'accès : le jeton d'Eve, en Bearer, lu par `acces_base.py`. Sans lui, l'outil s'arrête sur un 401 ou sur la
redirection vers la page de connexion (refusée : le jeton ne suit jamais une redirection) ; ne pas insister.

## 4. Les opérations et les « à placer », par l'API

- **Une opération** porte `op`, `section`, `etat`, `affectes`, ses `lignes` (les lignes de la soumission qu'elle couvre)
  et sa trace. `GET /api/calendrier/operations?lieu=&du=&au=` (ou `?nnn=<NNN>`) ; `PATCH …/operations/<op>` change la
  section, l'état (`fait`, `reporte`), les affectés, les jours ou les lignes ; `POST /api/calendrier/operations` pose
  une date suggérée (« attente ») d'un chantier déjà au calendrier avec son NNN. ⚠️ **Le `PATCH` ne confirme pas une
  date** : une date confirmée passe par le document entier (§ 3).
- **Les « à placer »** (`pN`) : `GET` et `PATCH /api/calendrier/aplacer/<id>` `{rev, fait, qui?}` ; le bandeau des
  urgences du tableau de bord les coche aussi, en deux temps.
- Le serveur pose lui-même `fait_par`, `fait_source` et `fait_le` quand une opération ou un « à placer » devient fait,
  et `deplace` quand ses jours changent ; une trace envoyée ne compte pas.
- Les routes en détail : `Carte de la base.md`, § 2 bis ; la recette d'un « à placer » : `Recettes au jeton.md`, § 7.

## 5. La conversion d'une soumission

- La soumission passée à « Acceptée » (le contrat signé en main) crée le chantier au Bon de travail et place son
  échéancier au calendrier. Pour un chantier déjà commencé (des heures à la Feuille de temps, ou suivi par une autre
  soumission), la conversion automatique ne place rien (`calendrier : aucun`, avec sa raison) ; le bouton « Placer
  l'échéancier au calendrier » place toujours. Décocher « Placer aussi l'échéancier au calendrier » pour un chantier
  déjà commencé.
- Quand une réponse dit « calendrier : aucun », Eve passe le relais à Clara : les opérations qui manquent.

## 6. La météo

`GET /api/meteo`, au jeton : la météo que montre le calendrier. Elle se lit, elle ne s'écrit pas.
