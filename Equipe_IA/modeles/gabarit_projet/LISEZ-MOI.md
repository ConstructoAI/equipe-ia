> Trousse Équipe IA — gracieuseté de Sylvain Leduc, Constructo AI.

# La trousse d'un nouveau dossier — `Equipe_IA\modeles\gabarit_projet`

Le moule que `scripts/nouveau_projet.py creer` copie dans chaque nouveau dossier de chantier (et `dossiers_auto.py`,
qui l'appelle) : la trousse de `03. Soumission Client` et celle de `04. Contrat\Extras`. Les 38 sous-dossiers, eux,
viennent du script (`ETAPES`, `SECTIONS` : huit étapes, et les quatorze sections de métier, 10A comprise, sous `02` et
sous `07`), pas d'ici ; `nouveau_projet.py template` les bâtit aussi dans ce dossier.

**Ce fichier reste à la racine de la trousse : il ne se copie jamais dans un dossier.** La copie ne prend que
`03. Soumission Client` (sous-dossiers compris) et les fichiers de `04. Contrat\Extras`.

**Retoucher la trousse** : le texte, Clara, ici même, et elle dit à Eve chaque retouche (le fichier et son nouveau
sha256) ; les scripts qui la lisent (`nouveau_projet.py`, `analyser_plan.py`, `demande_soumission.py`) et la pose, Eve.
Un seul lieu : pas de copie de travail ailleurs. Les deux `CLAUDE.md` se retouchent sous leur nom d'ici,
`CLAUDE.md.modele`.

## Ce qu'elle contient — neuf fichiers

| Fichier | Ce que c'est, et ce qu'il faut savoir |
|---|---|
| `03. Soumission Client\CLAUDE.md.modele` | Les règles du dossier, posées sous le nom `CLAUDE.md`. Il importe le fichier vivant (`@fichier_vivant_projet.md`). |
| `03. Soumission Client\fichier_vivant_projet.md` | Le squelette du fichier vivant, qui fait autorité. Ses titres et ses formules sont lus par des scripts (plus bas). |
| `03. Soumission Client\notes_fournisseurs.md` | Une section par volet du générateur (`Generateurdemandesdeprix.html`, tableau `VOLETS`), à son nom exact ; l'en-tête porte la méthode d'une note. Les notes servent à la relecture : le courriel court n'en porte aucune. Jamais écrasé par `analyser_plan.py`. Un volet renommé ou ajouté au générateur change ici le même jour. |
| `03. Soumission Client\releve_plan.md` | Une place réservée, réécrite en entier par `analyser_plan.py` (le choix 2) : rien à y écrire. |
| `03. Soumission Client\PDF_ORIGINE.txt` | Le formulaire du renommage des plans, à remplir avant que le choix 1 renomme les PDF : sans lui, le renommage est irréversible. |
| `03. Soumission Client\Profile_Entrepreneur_Général_legé.txt` | Le profil métier, sans aucun prix : une copie de celui d'`Equipe_IA`, à reprendre de là quand il change. |
| `03. Soumission Client\Emails_Fournisseurs.bat` | Le lanceur (plus bas). Il prend son dossier par `%~dp0` et remonte jusqu'à `Equipe_IA` : aucune ligne à remplir. ASCII pur, CRLF : copie binaire seulement, jamais `sed`. |
| `03. Soumission Client\.claude\settings.local.json` | Le réglage local des séances ouvertes dans le dossier. Tel quel. |
| `04. Contrat\Extras\CLAUDE.md.modele` | Les règles des extras, posées sous le nom `CLAUDE.md` : un extra se tient TOUJOURS au module Extras d'Entrepreneur Général, jamais dans un classeur ; le dossier garde ses pièces. |

Les textes sont en UTF-8 sans BOM, fins de ligne LF, apostrophes droites ; `Emails_Fournisseurs.bat` est en ASCII, CRLF.

## Ce qui n'y va pas

- **`Gabarits_demandes_de_prix.txt`, jamais** : présent dans la trousse, il casserait l'aiguillage du choix 4 dans chaque
  nouveau dossier (les brouillons sortiraient d'un texte qui n'est pas celui du chantier). Ne jamais lancer le `.bat`
  depuis la trousse.
- **Rien qui ne doive descendre dans chaque dossier.** Tout fichier du `03. Soumission Client` d'ici, sous-dossiers
  compris, est copié dans chaque nouveau dossier ; seuls un `LISEZ-MOI.md` à sa racine et les copies mortes
  (`.avant-…`, `.bak`, `.old`, `.orig`, `.tmp`, `~$…`) sont écartés. Donc ni `Archives\`, ni sauvegarde, ni raccourci
  `.lnk` (son chemin est propre à un poste).
- **Aucun lanceur de pilotage par dossier** : Clara, une seule pour tous les dossiers, se lance par
  `Equipe_IA\Chargé de projet.bat`.
- **Ni classeur de soumission ni échéancier HTML** : la soumission, son bordereau, le calendrier et les factures sont
  dans Entrepreneur Général.
- **Aucun classeur d'extras** : les extras se tiennent au module Extras d'Entrepreneur Général. Un classeur nommé
  « … fichier vivant des extras ….xlsx » qui reviendrait dans `04. Contrat\Extras` ne serait jamais posé
  (`CLASSEUR_EXTRAS_RETIRE`, dans `nouveau_projet.py`).

## Les jetons

`nouveau_projet.py creer` remplit ce qu'il sait (`personnaliser`), fichier par fichier :

| Fichier | Les jetons remplis |
|---|---|
| `CLAUDE.md` | `[ À REMPLIR — Nom du client ]`, `\| Client \| [ À REMPLIR ] \|` ; si l'adresse est connue, `[ À REMPLIR — adresse, ville, numéro de lot ]` devient « <adresse> — lot [ à remplir ] » |
| `fichier_vivant_projet.md` | `[ À REMPLIR — Nom du client ]`, `Client : **[ À REMPLIR ]**`, `\| Clients \| [ À REMPLIR ] \|`, `[ NNN. Nom du client (adresse) ]`, `[ AAAA-MM-JJ ]` (le jour de la création) ; si l'adresse est connue, `[ adresse, ville ]` |
| `notes_fournisseurs.md` | `[ À REMPLIR — NNN. Nom du client (adresse) ]` seulement : « Rédigé le [ AAAA-MM-JJ ] d'après … » reste, exprès (rien n'est rédigé, aucun plan n'est lu) |
| `PDF_ORIGINE.txt` | `[ NNN. Nom du client (adresse, ville) ]` seulement : le reste se remplit à la main, AVANT le renommage des PDF |

- Chaque jeton est remplacé à **toutes** ses occurrences : dans le fichier vivant, `[ AAAA-MM-JJ ]` et
  `[ adresse, ville ]` le sont partout. Un trou neuf s'écrit donc autrement (« [ date ] », « [ à écrire à la première
  séance ] »).
- « [ À REMPLIR ] » nu ne se remplace jamais partout : il est aussi le concepteur, l'arpenteur, le génie et le puisatier.
  Le script le remplace ancré à sa ligne (`Client : **[ À REMPLIR ]**`, `| Clients | [ À REMPLIR ] |`,
  `| Client | [ À REMPLIR ] |`) : ces lignes ne changent pas.
- Les autres trous sont annoncés à la création par les sondes d'`A_LA_MAIN` : au `CLAUDE.md`, le type de projet, la
  ville, l'adresse et le lot (« lot [ à remplir ] », que `personnaliser` écrit quand l'adresse est connue), le
  concepteur et qui mène le dossier ; au fichier vivant, l'adresse et le lot ; puis `PDF_ORIGINE.txt`.
- ⚠️ **Les jetons sont cherchés mot pour mot** : un crochet retouché ici ne se remplit plus, en silence. Un crochet qui
  change ici change aussi dans `nouveau_projet.py` (`personnaliser`, `A_LA_MAIN`).
- Après la pose, `Clara\scripts\controle_vivant.py` dit « à corriger » sur un dossier neuf (le mot REMPLIR, la fiche des
  courriels vide) : c'est attendu.

## Le fichier vivant est lu par des scripts

`demande_soumission.py` et `gabarits_projet.py` y prennent la première ligne `Client : **…**`, la première
`Bâtiment : **…**` et la puce `- **Construction neuve** …` (ou `Rénovation`, `Agrandissement`), qui devient la ligne
« Travaux » des courriels fournisseurs ; `demande_soumission.py` y cherche aussi les mises en garde sur les plans, hors
de `## Historique`. `Clara\scripts\resume_projet.py` en lit les titres et les formules : « **Le plan de référence — `…`** »,
la ligne « la mention est absente » (ou présente), « **Prochaine étape :** », les points bloquants du § 2b, les cases du
§ 4, « Demandes de prix parties » et les tableaux du § 3. Garder ces titres et ces formules : une rubrique renommée leur
échappe (le `CLAUDE.md` de Clara, « Le fichier vivant est lu par des scripts »).

## Le lanceur

`Emails_Fournisseurs.bat`, son menu : 1. la pipeline complète, cinq étapes menées par Claude ; 2. le relevé brut des
plans ; 3. les notes fournisseurs, rédigées par l'IA, pour la relecture ; 4. les courriels de demande de prix, en deux
passages (le `.txt` du chantier, relu, puis les brouillons : le courriel court, 40 mots au plus) ; 5. quitter.

Le retoucher oblige à recalculer le plafond de 8 191 caractères de cmd (le calcul est dans ses commentaires), et à
garder ses règles, redites en tête du fichier : ASCII pur, fins de ligne CRLF, aucun octet de contrôle, tout appel à
Claude par `call`, un `set /p` qui compte ses tentatives, pas de parenthèse dans un `echo` à l'intérieur d'un bloc.

## Pourquoi « CLAUDE.md.modele »

Claude Code charge le `CLAUDE.md` d'un sous-dossier dès qu'une séance y lit un fichier. Sous leur vrai nom, ces deux
`CLAUDE.md` de chantier vierges (celui du `03` importe le squelette du fichier vivant) entreraient dans les consignes de
toute séance qui lit la trousse, celle d'Eve d'abord, puisqu'elle est sous `Equipe_IA`. La copie leur rend leur nom
(`nom_pose()`). C'est la trousse, pas un dossier : rien à « mettre à jour » ici en fin de séance, et aucun fichier de
chantier ne s'y écrit.
