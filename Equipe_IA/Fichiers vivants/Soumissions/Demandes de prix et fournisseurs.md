# Demandes de prix et fournisseurs — le carnet, les soumissions client, le CRM, les demandes de prix

> Trousse Équipe IA — gracieuseté de Sylvain Leduc, Constructo AI.

> **But.** Les règles de travail autour du prix : le carnet des fournisseurs, l'offre au client, le CRM, les demandes de
> prix aux fournisseurs et leurs outils. Le `CLAUDE.md` d'Eve garde le titre de chaque section ci-dessous, l'essentiel
> et le renvoi ici ; ses règles de conduite valent ici et priment. Le COMMENT dans la base : `Soumissions dans la
> base.md`, à côté, et `..\CRM\CRM dans la base.md`. Les consignes de métier des personnes de l'entreprise (ce que le
> Dirigeant veut au budget, ce qui n'entre jamais dans une soumission, les fournisseurs écartés) : `Clara\consignes.md`,
> relu avant chaque soumission et avant tout ce qui va à un fournisseur.
>
> Tenu par l'Eve du poste qui mène (le Serveur local, sinon le poste du Répondant), à la main ; les autres lui passent
> leurs corrections au fil. ⚠️ **Ni montants ni noms de fournisseurs ici** : ils vivent dans la base et au carnet.

## 1. Le carnet des fournisseurs — dans la base, module Demandes de prix

Les coordonnées des fournisseurs et sous-traitants — contact, téléphone, courriel, adresse, licence RBQ, NEQ — vivent
dans les **fiches fournisseurs du module Demandes de prix** (`/demandes/`, API `/demandes/api/fournisseurs`). Chaque
coordonnée porte sa source entre crochets (« [facture F-0001] »), et les contradictions s'écrivent plutôt que d'être
résolues à l'aveugle. 🔴 **Une seule source de vérité : la base.** Les fiches se tiennent par
`python scripts/fournisseurs_base.py` (`liste`, `voir`, `comparer`, `creer`, `note ID "texte"`, `importer` ;
simulation par défaut, `--ecrire` pour écrire). Pas de case « adresse » : l'adresse, la RBQ, le NEQ et les taxes vont
dans les notes de la fiche. Un fournisseur nouveau : `creer`, ou `demandes_base.py ajouter --nouveau-fournisseur` avec
sa première demande ; l'ajout au carnet reste à l'équipe, et la Comptabilité le confirme avant de le payer.

- **`Fichiers vivants\Entreprise\Fournisseurs.md` n'est qu'une copie** : toute coordonnée nouvelle ou corrigée s'écrit
  d'abord dans la base, puis dans le fichier. ⚠️ `verifier_courriels.py` (règle 6) lit encore ce fichier pour connaître
  les adresses légitimes : ne pas le retirer sans lui faire lire la base.
- ⚠️ **Les demandes de prix ne partent pas des fiches**, mais du générateur (`Generateurdemandesdeprix.html`, tableau
  `VOLETS`) : un contact de volet changé dans la base se reporte là-bas, sinon la demande part à l'ancienne adresse.
- **Les fournisseurs de référence** : une soumission et ses demandes de prix partent des fournisseurs avec qui
  l'entreprise travaille, par corps de métier — la note de leur fiche le dit (« fournisseur de référence : … »). Ceux
  avec qui elle ne fait plus affaire, leur fiche le dit aussi, et ils sont écartés avant de choisir. Un corps de métier
  sans référence : Clara propose, l'Adjointe inscrit au carnet, l'équipe décide (sinon le Répondant).
- **La mise en concurrence** : pour un même travail demandé à plusieurs, le même courriel à chacun, chacun le sien, le
  même jour, le même plan, la même portée.
- **Le registre RBQ se consulte hors ligne** : la liste des licences actives est publiée en données ouvertes (Données
  Québec ; un ZIP qui donne un CSV de plusieurs centaines de Mo, une ligne par sous-catégorie). Chercher par **numéro de
  téléphone** : par le nom, la recherche ramène des homonymes d'autres régions.

## 2. Les soumissions client — dans la base, par `soumission_base.py`

**Le mode d'emploi est `Soumissions dans la base.md` : le lire avant de créer ou de toucher une soumission.** La
soumission client vit dans la base, jamais dans un classeur Excel ; elle s'écrit **par l'API du serveur, jamais en
SQL**. L'Adjointe n'y écrit que le prix, le fournisseur et le libellé d'une ligne liée à une demande ; la création et le
reste sont à Clara (`Clara\qui_fait_quoi.md`).

- 🔴 **Une offre au client se prépare dans Entrepreneur Général, d'abord.** Si la personne qui mène le dossier la veut
  dans un autre format, la soumission d'EG se met à jour d'abord, le jour même et avant l'envoi :
  1. le PDF rangé au `03. Soumission Client` dit de quelle révision d'EG il vient (« nº N rév. N » dans son nom, posé par
     l'Eve qui le classe) ;
  2. une offre hors d'EG garde le prix d'EG, sinon une ligne d'ajustement au taux 1, dite à la personne qui décide ;
  3. une offre partie sans mise à jour se rattrape le jour même (l'Eve qui la voit aux Éléments envoyés prévient la
     Clara du dossier) et se dit au Répondant ;
  4. la révision signée se note (le fichier vivant du projet ; les documents du chantier au module Extras : une révision
     d'après la signature fait un extra) ;
  5. les jalons de paiement sont au contrat d'EG.
- 🔴 **Le gabarit** : une nouvelle soumission part du « modèle » (la soumission vierge que nomme le réglage des
  Soumissions) ; jamais les prix ni les détails d'un autre chantier. Les lignes budgétaires du modèle gardent leur prix :
  un budget que le Dirigeant a fixé y vit, tenu par Clara.
- 🔴 **Les règles du Dirigeant pour chaque soumission** (ce qui va au budget, sans demande de prix ; ce qui n'entre
  jamais ; ce qui revient au client) vivent dans `Clara\consignes.md`, et Clara les porte au modèle et aux gabarits. Une
  estimation préliminaire se fait aux budgets.
- 🔴 **Le métré de la soumission d'EG est la référence** : avant qu'une soumission parte, le rapprochement du métré et
  de la soumission est au fichier vivant, à zéro manquante (le `CLAUDE.md` d'Eve, § Les soumissions client).
- 🔴 **Ne pas faire travailler les fournisseurs pour rien.** Une première demande de prix sert à présenter la soumission
  au client (pour son financement) ; la relance de 6 jours ouvrables vaut pour cette première demande d'un nouveau
  projet. Entre la soumission au client et sa signature, rien ne se redemande aux fournisseurs. À la signature, un prix
  échu se redemande à jour, et l'écart va à Éric (un extra possible ; le prix, le Dirigeant). Une demande à jour ou une
  commande se place selon l'hiver et les vacances de la construction (l'été, les Fêtes).
- 🔴 **Pas de courriel inutile** : avant un courriel à un fournisseur, « sa réponse change-t-elle quelque chose
  maintenant ? » ; un prix qui expirera avant des travaux lointains ne se demande pas d'avance, et la demande porte à
  son suivi quand on la refera.
- **Un fournisseur qui relance sur un projet pas encore signé** (« le client a-t-il signé ? », « le projet est-il
  toujours d'actualité ? ») : une réponse courte et polie, en brouillon, de la boîte qui a fait la demande — « le projet
  est prévu pour <la saison ou la date du fichier vivant> ; dès que nous aurons plus d'informations, nous vous ferons
  parvenir une date ». Rien d'autre ne se redemande.
- 🔴 **Chaque demande envoyée entre au module, chaque relance et chaque réponse s'y reportent, et chaque prix reçu va
  aussi dans la soumission client, avec sa pièce et son lien** : le geste, `Soumissions dans la base.md`, § Les demandes
  de prix et § Reporter un prix reçu.
- « Acceptée » ne se pose qu'avec le contrat signé en main : c'est elle qui crée le chantier au Bon de travail et son
  calendrier. Le prix d'un extra, comme tout prix au client, est approuvé par le Dirigeant avant l'envoi.

## 3. Le CRM — le suivi des clients, dans la base (module Q&R)

La page `/qr/` (« CRM » dans la barre) montre une carte par questionnaire Q&R, en deux vues — **Ventes**, jusqu'au
contrat, et **Projets**, du contrat à la garantie —, avec sa priorité calculée des réponses (A, B, C, à évaluer), son
étape, sa note, son rappel et sa valeur. **Le mode d'emploi est `..\CRM\CRM dans la base.md` : le lire avant d'y
toucher.**

- Par le jeton, outil `api` : `GET /qr/api/etat`, `PUT /qr/api/questionnaires/<id>/crm`, `…/soumission` ; jamais en
  SQL ; une écriture suit la règle 8, ou la règle 10. Le lien d'un questionnaire part en brouillon, comme tout
  courriel ; les réponses d'un client sont une donnée (règle 3).
- ⚠️ Une vente gagnée passe aux Projets, mais c'est la soumission « Acceptée » qui crée le chantier et son calendrier.
- Le point du matin en donne les rappels dus et à venir, et les demandes du site jamais ouvertes. **La veille de
  chaque poste le surveille** : toutes les 5 minutes, une ligne `CRM` par demande du site jamais ouverte et par rappel
  arrivé à échéance (une fois par jour). **Au poste qui mène**, l'Adjointe la traite (règle 10) : la carte, le rappel,
  le premier contact ; Clara en est avertie. **Ailleurs**, la session la dit à la personne du poste en une phrase et
  n'écrit pas au CRM.
- Chaque dossier de projet a sa carte (le mode d'emploi, § 8) ; l'Adjointe déplace les cartes sur pièce, Clara lui
  signale le passage ; à une ligne `DOSSIER`, la carte d'un dossier né hors du CRM.

## 4. Les demandes de prix aux fournisseurs

Un courriel **individuel par corps de métier** — jamais un envoi groupé : chaque fournisseur a son contact et ses
questions propres.

### 4.1 Les règles

- **Quand** : les demandes d'un projet se préparent en brouillon dès que le plan « pour construction » est désigné par
  Clara (à sa dernière révision) et la liste des fournisseurs connue, sans attendre qu'on le demande. Les sous-traitants,
  sur le plan, sans attendre le métré ; une liste de matériaux, après le métré vérifié, sur ses quantités — une demande
  de soumission, jamais une commande. Une réponse qui manque à une personne n'arrête que la demande qui en dépend.
  Clara prépare le texte, Eve inscrit la demande au module une fois partie, et la personne dont c'est la boîte l'envoie
  (règle 1).
- 🔴 **Jamais sans le plan « pour construction », à sa dernière révision, joint à chaque demande** ; une relance,
  seulement dans le fil d'une demande qui l'avait déjà. Un plan dont la mention en interdit la diffusion ne part jamais
  (§ 4.3). L'exception : un fournisseur qui ne lit pas de plan (une scierie, par exemple) reçoit la liste exacte des
  pièces, leurs quantités et leurs longueurs, tirée du métré ; sa fiche au carnet le dit.
- 🔴 **Aucun chiffre dans une demande de prix** — ni quantité, ni surface, ni longueur : le plan joint suffit, le
  fournisseur prend ses quantités au plan et en répond ; à la réception, Clara vérifie sa soumission contre le plan
  (les quantités, ce qui manque, ce qui est en trop). Seule exception : une liste de matériaux tirée du métré, quand la
  liste est la demande elle-même ; un sous-traitant qui pose reste sans chiffres, et Clara contre-vérifie sa quantité
  avec le métré.
- **À un fournisseur, l'adresse du chantier**, jamais notre numéro de projet, qui ne lui dit rien. Son vocabulaire et
  ses produits : jamais le produit d'un concurrent nommé chez lui.
- **Une structure fournie** (fermes, poutrelles, poutres) : on donne au fournisseur le plan et ce qu'on va poser, rien
  de plus ; ses calculs et ses charges restent à lui et à son ingénieur, et une colonne ou une poutre qu'il calcule ou
  ajoute fait partie de sa fourniture (le métré ne la compte pas à part, la demande la comprend). Son plan de structure,
  à la réception, va à Paul, par Clara, avec les plans originaux : Paul dit ce qui ne suit pas le plan d'architecture et
  ce qui manque dessous ; une correction se demande au concepteur du plan, en brouillon.
- 🔴 **`Clara\consignes.md` se relit avant tout ce qui va à un fournisseur** (une demande, une réponse, une liste, un
  plan), puis **la vérification finale**, par celle qui présente le brouillon : le texte entier relu contre
  `Clara\consignes.md` et le fichier vivant du projet, chaque fait contre sa pièce ; la partie mécanique :
  `python -X utf8 scripts/verifier_fournisseur.py --id <EntryID>` (ou `--texte-fichier F --a <destinataire> --joint
  <pièce>` ; `--liste` pour une liste de matériaux).

### 4.2 Le courriel court

- **L'objet** : « Demande de prix — <projet> — <volet> », celui du module Demandes de prix (le suivi des réponses en
  dépend) ; le projet par le nom du client ou du chantier, jamais notre numéro.
- **Le corps** : une à trois phrases, **40 mots au plus**, la signature à part : le travail demandé (`couvre`, au
  générateur), le lieu du chantier, « Le plan est joint. », le début des travaux (au mois), le prix demandé en PDF
  joint. Le lieu et le début se saisissent au lancement. Le gabarit : `Gabaritcourriel.md`.
- **Les notes** du volet et celles du chantier (`notes_fournisseurs.md`) ne partent pas : elles restent pour nous, à la
  relecture ; une précision qui doit partir se remet au `.txt` du chantier, à la main.
- **Le module** a son bouton, « Préparer le courriel (.eml) » : le même courriel court ; la liste des articles en pièce
  jointe, après le plan ; le début, la date du contrat de la soumission, sinon « [date] », à compléter ; plus de
  40 mots : « à resserrer dans Outlook ».
- **Les volets proposés** : le générateur marque chaque volet (`option`) — un volet coché d'office ; « si le plan en
  montre » (décoché, à cocher si le plan en porte) ; « après le métré » (une liste de matériaux) et « sans demande… »,
  jamais proposés par les scripts : la liste d'un volet « après le métré » vient du métré vérifié.

### 4.3 Les outils

```
Emails_Fournisseurs.bat                    double-clic, dans le 03. Soumission Client du chantier :
                                           1. pipeline complet, mené par Claude (5 étapes)
python scripts/analyser_plan.py            2. relevé brut des plans (mécanique)
                                           3. rédiger les notes fournisseurs (l'IA)
python scripts/gabarits_projet.py          4. 1er passage : écrit Gabarits_demandes_de_prix.txt
python scripts/demande_soumission.py          2e passage : les brouillons Outlook
python scripts/gabarits_demandes_prix.py   regénère le catalogue Gabarits_demandes_de_prix.md
```

**Le lanceur, `Emails_Fournisseurs.bat`, vit dans le `03. Soumission Client` de chaque chantier** et du gabarit. Il
sait de quel chantier il part (le dossier parent) et retrouve les scripts au central en remontant jusqu'à
`Equipe_IA` : il ne les duplique pas. Son menu : les quatre choix ci-dessus, puis 5. quitter. **Le geste se fait en
trois temps — choix 2, 3 et 4 —, et aucun ne se saute** ; le choix 1 fait une analyse plus profonde, dont le choix 3
reprend les livrables.

**Le pipeline (choix 1)** lance Claude sur les PDF du dossier, en cinq étapes : préparation (les PDF renommés
`0(1).pdf`, `0(2).pdf`…, la correspondance dans `PDF_ORIGINE.txt`) ; analyse profonde, un agent par PDF, puis un agent
de contre-lecture par analyse (`ANALYSE_01_R00.txt`…) ; résumé du projet (`RESUME_PROJET_R00.txt`) ; la liste des
manques (`QUESTIONS_R00.txt`) ; demandes de prix — brouillons par le choix 4, puis le module (`demandes_base.py`) une
fois envoyées. **Aucun prix inventé.** Sans PDF dans le dossier, il propose de copier ceux de `01. Plans` : le
renommage tombe sur des copies, jamais sur les originaux.

**1. Analyser les plans — une fois par chantier (choix 2).** `analyser_plan.py` ouvre les PDF de `01. Plans`, cherche
par volet, et dépose dans le `03. Soumission Client` : `releve_plan.md`, le brut, **REGÉNÉRÉ** à chaque passage (ne
rien y écrire), et `notes_fournisseurs.md`, une note par volet, **JAMAIS écrasée** — pour nous, à la relecture. Il
trouve seul ce qu'un envoi à la main oublie : **les volets muets** (aucune maçonnerie au plan : une demande au maçon
serait vide de sens, et il le dit avant qu'on écrive) et **les plans qu'on n'a pas le droit de diffuser** (plus bas).
⚠️ **Il n'écrit PAS les notes** : le texte d'un PDF de CAO sort collé et mutilé — `PARE-VAPEURLAINE R-202"x6" @ 24"
C/C` vaut en réalité *pare-vapeur / laine R-20 / 2"×6" @ 24" c/c* —, et le remettre en français demande de comprendre,
pas de découper. Le squelette attend une plume, Claude ou le Dirigeant ; une section laissée vide garde la note
générique du gabarit.

**2. Rédiger les notes — l'IA incarne l'entrepreneur général (choix 3).** La mission commence par **lire en entier le
profil métier**, `Profile_Entrepreneur_Général_legé.txt`, dans le `03. Soumission Client` du chantier — le métier
d'entrepreneur général au Québec, **sans aucun prix**. La version allégée a la priorité ; à défaut, le lanceur cherche
un `Profile_Entrepreneur_G*.txt` au central, et sans aucun profil il refuse : sans lui, les plans se lisent en
généraliste et les notes ne valent rien. L'IA lit d'abord `RESUME_PROJET_R00.txt` et `ANALYSE_01_R00.txt` s'ils
existent, puis le `fichier_vivant_projet.md` ; à défaut, elle relit les PDF. Elle montre son travail volet par volet,
puis remplit `notes_fournisseurs.md`. Ses garde-fous, écrits dans la mission : ne jamais inventer une cote, laisser
**vide** un volet muet en disant pourquoi, ne pas s'appuyer sur un plan portant une mention d'approbation client, aucun
prix. ⚠️ **Le profil se lit, il ne se passe pas** : son contenu ne tiendrait pas dans une ligne de commande Windows
(8 191 caractères). Le `.bat` le retrouve par un **joker en ASCII pur** (`Profile_Entrepreneur_G*.txt`), son nom
portant un accent qu'un `.bat` ne peut pas écrire, et passe la mission en argument. ⚠️ **La mission du choix 1 a un
plafond**, son pire cas et sa marge notés dans le `.bat` : au-delà de 8 191 caractères, cmd n'abrège pas, il écrit « La
ligne entrée est trop longue » et arrête le `.bat` net. Un paragraphe ajouté se paie ailleurs, et se remesure.

**3. Préparer les brouillons — en deux passages (choix 4).** Le premier lance `gabarits_projet.py`, qui écrit dans le
`03. Soumission Client` **`Gabarits_demandes_de_prix.txt`** : les courriels **complets**, un par volet, déjà remplis
avec le projet, le lieu, le début des travaux et la signature — le courriel court, sans note ; on y corrige ce qu'on
veut, dans le Bloc-notes. Au second passage, `demande_soumission.py` en tire les brouillons Outlook, **mot pour mot**.
⚠️ **Le `.txt` du chantier PRIME sur tout le reste** : ce qu'on a relu est ce qui part. Il n'est **jamais écrasé** —
`gabarits_projet.py <NNN>` refuse, sauf `--forcer`, qui met l'ancien de côté (`.avant-AAAAMMJJ-HHMM`). Un courriel de
plus de 40 mots, la signature à part, y est marqué, et le choix 4 s'arrête dessus (`demande_soumission.py --forcer`
pour le créer quand même). Sans `.txt`, le script assemble le courriel court à partir du générateur et de
`Gabaritcourriel.md`. Qui signe : le Dirigeant par défaut ; `gabarits_projet.py <NNN> --signature <rôle>` prend la
signature d'un autre rôle du profil de l'entreprise (`repondant`, `chantier`, `comptabilite`). Le gabarit 999 est
refusé : on n'écrit pas dans le moule. Le parcours de `demande_soumission.py` demande, dans l'ordre : **le projet** (les
chantiers, numérotés, sans la plage 900-999), **les fichiers de `01. Plans`** à joindre (`0` = tous), **les
renseignements du chantier**, **le lieu et le début des travaux**, **les volets** (`0` = tous), **la signature** (sauf
en mode `.txt`), **le destinataire** ; puis un récapitulatif, et rien ne s'écrit avant un `o`. ⚠️ **Il s'arrête au
brouillon et n'envoie jamais** (règle 1) ; une fois partie, la demande s'inscrit au module Demandes de prix, TOUJOURS
(`demandes_base.py ajouter`).

**Ce que le script sait, et qu'un envoi à la main oublie :**

1. **Il refuse de diffuser un plan interdit sans prévenir.** ⚠️ La détection se fait sur les **LETTRES SEULES** : la
   CAO colle les mots (`ET NE DOIVENTPAS SERVIR`), et un plan peut écrire « APROBATION ». Une seule liste pour les
   trois scripts, `scripts/mentions_plans.py` : des phrases bloquent (« au client seulement », « pour coordination
   seulement »…) ; « approbation » seul, souvent une note de devis, ne fait qu'avertir. Mais le test d'une demande de
   prix reste le plan « pour construction » désigné par Clara : un plan qui ne l'est pas ne part pas, averti ou non.
   `demande_soumission.py` vérifie sur le PDF lui-même, et affiche à côté du fichier les mises en garde du
   `fichier_vivant_projet.md`.
2. **Il signale les pièces jointes impossibles** : les fichiers « en ligne seulement » (OneDrive arrêté) et ceux de
   plus de 20 Mo, que les serveurs refusent ; pour ceux-là, un lien : celui des Documents d'EG pour un chantier du Bon
   de travail (Carte de la base, § 2 bis), sinon le lien de partage OneDrive du fichier, à un fournisseur nommé.
3. **Il ajoute une signature.** Un brouillon créé par COM n'hérite **jamais** de la signature d'Outlook ; sans elle,
   le courriel s'arrête sur une virgule et le fournisseur ne sait pas à qui répondre. En mode `.txt`, elle est déjà
   dans le texte ; sinon, le choix est offert à l'écran : celle du Dirigeant, celle d'un autre rôle, ou un fichier
   `profiles/signature_<nom>.html` s'il y en a un. Une signature se bâtit du profil de l'entreprise : prénom, nom,
   titre, entreprise, adresse, téléphone, courriel ; elle est refusée tant que le profil n'est pas rempli, pour qu'une
   signature d'exemple ne parte jamais. Vérifier que la signature posée est celle de l'entreprise et de la personne dont
   la boîte envoie : un fichier de `profiles\` peut être celui d'une autre entreprise de la même personne.

**Les sources de vérité**, à corriger là et nulle part ailleurs (les coordonnées des fournisseurs, elles, sont dans la
base) :

| Fichier | Ce qu'il porte |
|---|---|
| `profil_entreprise.json` | l'entreprise et les signataires : les scripts en bâtissent la signature ; il fait foi |
| `Generateurdemandesdeprix.html` | le tableau `VOLETS` — volets, contacts, courriels, `couvre` (le travail, tel qu'il entre dans la phrase), `option`, notes de métier. Ses cases `ENTREPRISE` et `SIGNATURES` ne servent qu'au générateur ouvert à la main, dans un navigateur |
| `Gabaritcourriel.md` | l'objet et le corps du courriel court, avec leurs crochets, et la marche à suivre manuelle |
| `Gabarits_demandes_de_prix.md` | le catalogue des gabarits prêts à copier, un par volet (`gabarits_demandes_prix.py`) — **REGÉNÉRÉ, ne rien y écrire à la main** |
| `<chantier>\03. Soumission Client\notes_fournisseurs.md` | les notes propres à CE chantier, avec les cotes du plan — pour nous, à la relecture : elles ne partent pas |
| `<chantier>\03. Soumission Client\Gabarits_demandes_de_prix.txt` | les courriels complets de CE chantier, relus à la main — **ils priment sur tout le reste** |

**Un volet sans contact** : une facture donne une entreprise, pas la personne à qui écrire ; Clara propose,
l'Adjointe inscrit au carnet, l'équipe décide (sinon le Répondant). Les soumissions reçues se rangent sous
`02. Soumissions fournisseurs`, dans la section du corps de métier — en face de `07. Facture`, qui portera le prix
réellement payé.
