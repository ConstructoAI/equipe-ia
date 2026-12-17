# Ordi <Prénom> — le poste de <Prénom> (<son rôle>)

> Trousse Équipe IA — gracieuseté de Sylvain Leduc, Constructo AI.

> **Le modèle d'une fiche de poste.** Le copier sous le nom `Ordi <Prénom>.md` (le prénom de la personne du poste, au
> profil de l'entreprise ; `Ordi Serveur local.md` pour le Serveur local), puis remplir chaque rubrique **depuis la
> machine elle-même**, avec les commandes du relevé du `LISEZ-MOI.md` de ce dossier. Les lignes en italique disent quoi
> écrire : les remplacer par ce qui a été mesuré, avec la date. Un champ inconnu reste `[à relever]` ; une rubrique sans
> objet se dit « sans objet ». Ce paragraphe et la section « Les leçons » ne se copient pas : ce paragraphe devient
> « **Dernier relevé : AAAA-MM-JJ, sur place.** ».
>
> ⚠️ `verifier_courriels.py` lit toutes les fiches de ce dossier : chaque adresse courriel écrite dans une fiche devient
> une adresse connue pour la règle 6 — n'y écrire que les boîtes du poste, exactes. ⚠️ Aucun secret dans une fiche : une
> clé se dit présente ou absente, avec son chemin, jamais sa valeur.

## Le poste

_Écrire : la personne du poste et son rôle ; la clé du poste au profil et son préfixe au fil ; la session Windows ; ses
sessions (`sessions` au profil) ; ce que ce poste tient — la veille de sa boîte par défaut, le relevé de son
`Courriels <Prénom>.md` et, au poste qui mène (le Serveur local, sinon le poste du Répondant), la carte `STRUCTURE.md`,
les nouveaux dossiers, le dossier `Scan`, le tableau du fil, le seul `JOURNAL.md`. Relevé :
`python scripts/entreprise.py --poste`, `python scripts/poste_local.py`, `echo %USERNAME%` dans cmd (`$env:USERNAME`
dans PowerShell)._

Au Serveur local seulement :
- **Son identité** : `%LOCALAPPDATA%\EquipeIA\poste.txt`, une ligne, la clé du Serveur local, écrite SEULEMENT par
  `python scripts/poste_local.py --poser serveur` (ASCII, sans BOM ; les scripts la lisent même avec un BOM, en UTF-16
  ou avec des espaces). S'il manque, le poste se prend pour celui de sa session Windows : le recréer aussitôt
  (`python scripts/entreprise.py --est-serveur` rend 0 quand tout est en place).
- **Son rythme**, réglé avec le Répondant (les valeurs par défaut : `Fichiers vivants\Le rythme du jour.md`) : _écrire
  ce qui est posé, avec sa date_ — le rallumage du matin (le BIOS, s'il le permet) ; la tâche « EquipeIA\Equipe IA -
  reveil » (`Equipe IA - reveil.bat`) ; les tournées de 6 h 30 et de 12 h 30 ; la séance neuve de midi, si elle est
  voulue ; la `FIN` et, s'il est voulu, l'arrêt du soir (« EquipeIA\Equipe IA - arret du soir ») ; sans lui, le poste
  reste allumé et la fin s'y fait sans éteindre.
- **Un redémarrage** ne se fait que par Eve, à une heure choisie avec le Répondant ; un redémarrage en attente se voit
  par `python scripts/reprise_equipe.py --poste`. À chaque démarrage, la reprise rouvre Eve seule (`/reprise`), et
  c'est elle qui rouvre celles qui travaillaient ; puis vérifier le lecteur du profil (`lecteur_partage`, s'il y en a
  un), OneDrive, Outlook, la veille, `poste.txt`, le fil et les surveillances. _Écrire : le réglage des mises à jour de
  Windows, et la date où il a été éprouvé._

## La racine du dossier partagé

_Écrire : le chemin complet sur ce poste ; un dossier direct (chez le propriétaire du partage) ou un raccourci OneDrive
(`…\Shortcuts\…`, plus long) ; la longueur, en caractères, de `<racine>\Dossier Clients\`, que chaque chemin de
chantier paie avant le nom de son dossier. Chez le propriétaire du partage : l'adresse de sa corbeille en ligne
(§ Les leçons). Relevé : `python scripts/chemins.py`._

## Le lecteur du profil (`lecteur_partage`, facultatif)

_Écrire : présent ou non, et sa lettre ; ce qu'il vise ; la valeur `Run` qui le recrée ; le nom affiché dans « Ce PC ».
La pose : `Équipe IA sur chaque poste.md`, § 2, étape 5. Relevé : `subst`._

## Outlook

_Écrire : le ou les profils, et celui qu'Outlook ouvre ; les comptes servis par MAPI ; la boîte par défaut, et si
`--account` est nécessaire pour viser une autre boîte servie (sans lui, on lit la boîte par défaut en croyant lire
l'autre) ; les boîtes que ce poste ne sert pas — toute commande qui les vise s'arrête sur `compte introuvable` ; une
grosse boîte (`thread` peut y demander plus de 3 minutes) ; les règles qui transfèrent ou déplacent, avec leurs
exceptions ; la signature des brouillons partis d'ici (`profiles/signature_<nom>.html` : la personne et l'entreprise de
la boîte qui envoie). Relevé : `python scripts/outlook_mail.py accounts`, et les profils (le `LISEZ-MOI.md`)._

| Compte | Rôle | `--account` |
|---|---|---|
| [la boîte par défaut] | boîte par défaut du profil | inutile |
| [une autre boîte servie, s'il y en a] | [à relever] | **avant** la sous-commande |

Ce poste est le seul rédacteur de `Courriels <Prénom>.md`, le relevé de sa boîte par défaut.

### Les fichiers OST

_Écrire : chaque OST de `%LOCALAPPDATA%\Microsoft\Outlook\`, sa taille, ses données valides, et s'il est l'actif ou un
dormant (un compte retiré du profil, une vieille coquille). Relevé : la commande des OST du `LISEZ-MOI.md`._

| Fichier | Taille | Données valides | Actif ou dormant |
|---|---:|---:|---|
| [à relever] | | | |

## Les imprimantes

_Écrire : chaque imprimante, son pilote, son port, et la date d'une vraie page sortie ; celle par défaut ; le numériseur
et l'application qui le pilote. Ne pas appliquer la recette d'un autre poste : un port ou un pilote peut « réussir » sans
rien imprimer (§ Les leçons). Relevé : `Get-Printer | Select-Object Name, DriverName, PortName, PrinterStatus`._

| Imprimante | Pilote | Port | Éprouvée |
|---|---|---|---|
| [à relever] | | | une vraie page sortie, le AAAA-MM-JJ |

## Les écrans

_Écrire : le nombre d'écrans, le mode (« Étendre » ou « Dupliquer »), l'écran principal, et où la personne veut Claude
Code et Outlook. Relevé : Windows + P ; Paramètres ▸ Système ▸ Écran (« Identifier » numérote les écrans)._

## Python et ses modules

_Écrire : la version de Python et sa portée (utilisateur ou machine) ; `pip install -r requirements.txt` fait (pywin32,
pypdf, openpyxl, pillow, pymupdf, extract_msg, python-docx, numpy, scipy) ; s'il y a une autre version (celle de Jessica), ce que
répondent `python` et `py`. Relevé : `python --version`, `python scripts/check_setup.py` (tout au vert : il vérifie
chacun de ces modules)._

## Claude Code et les autres logiciels

_Écrire : la version de Claude Code, et si l'outil Monitor existe en séance ; l'extension Claude du navigateur, si elle
sert (sans elle, la session ne peut rien faire dans un navigateur) ; Microsoft Teams, s'il sert. Relevé :
`claude --version`, `Get-AppxPackage -Name MSTeams | Select-Object Name, Version`._

## Le dossier partagé et sa synchronisation

_Écrire : OneDrive en marche, et le compte qu'il synchronise ; `LongPathsEnabled` ; où vit le Bureau (il peut être dans
OneDrive). Relevé : `Get-Process OneDrive -ErrorAction SilentlyContinue`, la clé `LongPathsEnabled` (le `LISEZ-MOI.md`)._

## Les clés et les fichiers d'état locaux

_Écrire : le jeton d'Eve vu de ce poste — il est partagé (`Equipe_IA\acces_base.env`) : valable ou non, jamais sa
valeur ; Constructo AI, s'il est branché : ce que répond `python scripts/entreprise.py --constructo-ai`, et l'état de
`constructo-ai` dans `/mcp`, dans la séance d'Eve ouverte par `Adjointe.bat` (connecté, à authentifier, ou absent de
la liste ; sans objet si personne ne s'en sert sur ce poste), avec la date — jamais le courriel ni le mot de passe de
l'entreprise ; toute autre clé propre au poste : présente ou absente, et son chemin, hors du dossier partagé ; les
fichiers d'état de `%LOCALAPPDATA%\EquipeIA`, et ce qu'ils disent. Relevé : `python scripts/acces_base.py --verifier`,
`python scripts/entreprise.py --constructo-ai`, `/mcp` (par la personne, dans la séance d'Eve),
`Get-ChildItem "$env:LOCALAPPDATA\EquipeIA"`._

| Fichier | Ce qu'il dit |
|---|---|
| `poste.txt` | au Serveur local seulement : ce poste est le Serveur local |
| `ouvrir_clara.txt` | Clara s'ouvre avec Eve sur ce poste (`Adjointe.bat`) ; le retirer arrête |
| `veille_courriels.log` | le journal de la veille des courriels |
| `classer_courriels.json` | la date du dernier rangement : présent, le premier passage de la veille est fait |
| `classer_courriels_pieces.json`, `reponses_vues.json`, `conversation_vue*.json`… | ce que les scripts ont déjà traité ici |
| `reprise\` | au Serveur local : les fiches de reprise, une par démarrage (`/reprise`) |
| `constructo_ai\` | l'avant des écritures d'Eve dans Constructo AI, un fichier par geste (`CLAUDE.md`, règle 8 bis) : il peut porter des montants, il reste hors du dossier partagé |
| `coherence_AAAA-MM-JJ.txt` | au poste qui mène : le rapport du contrôle de cohérence du soir, lu au `/matin` suivant |
| les exports du registre (`*.reg`) | pris avant un geste risqué sur Outlook ou sur les comptes (§ Les leçons) |

## Les comptes professionnels joints au poste

_Écrire : si le poste est joint à Azure AD (`AzureAdJoined`), et chaque compte professionnel joint (Workplace Join),
avec ce qu'on en garde. Relevé : `dsregcmd /status`._

## Les surveillances

_Écrire : si chaque séance d'Eve arme ses surveillances dès son début, même sans `/matin`, et à la demande de qui ;
lesquelles ; comment : l'outil Monitor, un rappel aux 30 minutes, ou un script d'appoint propre au poste (son chemin,
sous `%LOCALAPPDATA%\EquipeIA`) là où l'outil manque. Au poste de travail du Répondant, quand un Serveur local existe :
aucune._

Par défaut (`Fichiers vivants\Le rythme du jour.md`, § La journée), depuis `Equipe_IA` :
- **en continu**, le panneau « Eve » du Tableau de bord : `PYTHONIOENCODING=utf-8 python -u scripts/conversation.py suivre`,
  un Monitor relancé à chaque fin (chaque message reçoit sa réponse dans le panneau : `conversation.py repondre`) ;
- **à chaque contrôle** — un rappel aux 30 minutes de la séance ; au Serveur local, ses tournées de 6 h 30 et de
  12 h 30 — : le journal de la veille (sinon, un Monitor de 30 minutes, réarmé :
  `tail -n 0 -F "$(cygpath "$LOCALAPPDATA")/EquipeIA/veille_courriels.log"`) ; le fil
  (`python -u scripts/fil.py suivre --pour adjointe`) ; les réponses sous les tâches de « Ma journée »
  (`python -u scripts/reponses_taches.py suivre`) ; puis le contrôle du rangement
  (`python scripts/audit_courriels.py --nouveaux`) et les fichiers vivants (`.claude\commands\matin.md`, § 1).

À la personne, dire « surveillance », jamais « Monitor ». Si Claude Code les arrête faute de mémoire :
`Équipe IA sur chaque poste.md`, § 2, étape 6.

## L'équipe installée

_Écrire : pour chaque session, son état sur ce poste et sa date ; le oui ou le non de la personne à l'autonomie à 85 %,
avec sa date et ses mots, et ce que répond `python scripts/entreprise.py --autonomie` ; la clé `sessions` du poste au
profil ; les raccourcis du Bureau. La marche :
`Équipe IA sur chaque poste.md`. Relevé : `"Equipe IA.bat" --voir`, `python scripts/ouvrir_collegue.py --voir`._

| Session | Sur ce poste | Note |
|---|---|---|
| Eve | [à relever] | |
| Clara | [à relever] | ses dossiers |
| Jessica | [à relever] | l'atelier `C:\Dev\Dessinateur`, le profil `JESSICA_<clé du poste>.md` |
| Paul | [à relever] | sur demande (ou dans `sessions`) |
| Mathieu | [à relever] | l'atelier `C:\Dev\Metres` |
| Éric | [à relever] | |
| Hélène | [à relever] | sur demande (ou dans `sessions`) |
| Gabriel | [à relever] | sur demande (ou dans `sessions`) |

## En suspens sur ce poste

_Une case par geste qui attend ; cochée quand il est fait, avec sa date. `matin.py --poste` lit les cases ouvertes de
cette section : garder son titre exact, et la forme `- [ ] …`._

- [ ] Le relevé complet du poste, depuis la machine (`LISEZ-MOI.md`, § Les commandes du relevé).
- [ ] Le jeton d'Eve vu de ce poste : `python scripts/acces_base.py --verifier`.
- [ ] Le premier passage de `classer_courriels.py` sur la boîte par défaut : `voir --tout`, relu avec la personne, puis `ecrire --tout` une fois.
- [ ] La veille dans sa propre fenêtre : `python scripts/classer_courriels.py veille --statut`.
- [ ] L'imprimante du bureau, éprouvée par une vraie page sortie.
- [ ] Microsoft Teams, s'il sert.
- [ ] Le raccourci du lanceur sur le Bureau.
- [ ] Équipe IA : la mise en place sur ce poste (`Équipe IA sur chaque poste.md`, § 2).
- [ ] Constructo AI, si le profil le branche (`python scripts/entreprise.py --constructo-ai`) et si la personne s'en
  sert — au Serveur local, toujours : la connexion par `/mcp`, faite par la personne, puis un essai en lecture
  (`Équipe IA sur chaque poste.md`, § 2, étape 1 bis) ; sans objet sinon.
- [ ] La fiche des personnes, `Quand un poste ne répond plus.md`, remise à la personne du poste.
- [ ] Au Serveur local seulement : la tâche du réveil, éprouvée (`"Equipe IA - reveil.bat" --voir`) ; celle de la
  reprise (`python scripts/reprise_equipe.py --voir`) ; l'arrêt du soir, s'il est voulu ; le réglage des mises à jour
  de Windows.

## Les leçons — communes à tous les postes

_Cette section reste dans le modèle : elle ne se copie pas dans une fiche._

### Outlook et les comptes

- ⚠️ **Ne jamais retirer un compte Outlook en éditant le registre du profil.** La suppression retire bien le compte de
  MAPI, mais Outlook ne démarre plus : « un fichier de données permettant d'envoyer et de recevoir des messages est
  introuvable ». Le pointeur du magasin par défaut est une valeur multi-binaire du profil, qui ne se rafistole pas à la
  main, et `Namespace.Accounts` est en lecture seule. **La bonne voie : un profil neuf, additif**, sans toucher à
  l'existant — créer la clé sous `…\Outlook\Profiles\<nom>`, poser `DefaultProfile`, lancer Outlook et laisser son
  assistant ajouter le compte —, ou la fenêtre `control.exe "%ProgramFiles%\Microsoft Office\root\Office16\MLCFG32.CPL"`.
  Avant tout geste, exporter les profils (`reg export`) dans `%LOCALAPPDATA%\EquipeIA\`, hors du dossier partagé.
- **L'OST actif ne porte pas toujours le nom simple** : un suffixe (`(2)`, le nom du profil…) marque souvent le cache
  en service ; les autres sont des caches antérieurs ou des boîtes dormantes, qu'Outlook n'ouvre plus. Interroger
  l'actif : un `fsutil` sur un vieux cache ne dit rien de la synchronisation. Le cache local d'une grosse boîte peut être
  plus petit que la boîte : c'est normal. Un `.nst` n'est pas un OST. Un OST dormant se lit hors d'Outlook par
  `scripts/ost_reader.py` (l'inventaire, jamais les corps).
- **`Problèmes de synchronisation` n'est pas une panne** : ce dossier porte des journaux ; ce qui compte, ce sont
  `Échecs locaux`, `Échecs du serveur` et `Conflits`.
- **La fenêtre « Choix d'un profil »** : sur un poste à deux profils, Outlook peut demander lequel à chaque ouverture
  (`PickLogonProfile` à `1`, sous `HKCU:\Software\Microsoft\Exchange\Client\Options`) ; il attend alors à l'écran, et
  MAPI reste muet. À la demande de la personne : la valeur à `0` (texte), « Toujours utiliser ce profil » — aucun profil
  n'est touché. `outlook.exe /profiles` montre la fenêtre une fois, quel que soit ce réglage ; pour remettre la
  question : Panneau de configuration ▸ Courrier ▸ Afficher les profils ▸ « Demander un profil à utiliser », ou la
  valeur à `1`.
- **Une règle de transfert côté serveur** (`IsLocalRule = False`) tourne PC éteint, et n'est pas rétroactive ; un
  « TR: » reçu d'une autre boîte de l'entreprise peut venir d'elle. ⚠️ Ne jamais lancer « Exécuter les règles
  maintenant » sur la boîte de réception : la règle partirait sur tout l'historique, des centaines de courriels d'un
  coup. La lire sans rien changer : `Store.GetRules()` par COM, puis `IsLocalRule`, `Actions.Forward` et `Exceptions` ;
  la couper : Fichier ▸ Gérer les règles et alertes.
- **Un mot de passe Microsoft se saisit par la personne**, jamais par un script : pour rattacher une boîte à un profil,
  comme pour Teams. **Teams** : `Microsoft.Teams`, jamais `Microsoft.Teams.Free`, la version personnelle —
  `winget install --id Microsoft.Teams --exact --accept-package-agreements --accept-source-agreements`.
- **Un compte professionnel joint au poste se déconnecte par l'interface, jamais par le registre** (Paramètres ▸
  Comptes ▸ Accès Professionnel ou Scolaire ▸ Déconnecter, ou `ms-settings:workplace`) : il porte un certificat
  d'appareil et des jetons que seule l'interface nettoie, et aucune cmdlet officielle n'en retire un seul parmi
  plusieurs (`dsregcmd /leave` agit sur l'appareil entier). Avant, exporter les clés, hors du dossier partagé :
  ```powershell
  reg export "HKCU\SOFTWARE\Microsoft\Windows NT\CurrentVersion\WorkplaceJoin" "$env:LOCALAPPDATA\EquipeIA\workplacejoin.reg" /y
  reg export "HKCU\SOFTWARE\Microsoft\Office\16.0\Common\Identity" "$env:LOCALAPPDATA\EquipeIA\identites_office.reg" /y
  reg export "HKCU\SOFTWARE\Microsoft\IdentityCRL" "$env:LOCALAPPDATA\EquipeIA\aad_broker.reg" /y
  ```
  Ne pas confondre une identité Google/IMAP d'Outlook et un compte Microsoft 365 au nom voisin : deux choses, deux
  gestes, et se tromper de cible retire le mauvais accès.

### Les imprimantes

- **Une imprimante réseau qui n'annonce ni PCL, ni PostScript, ni PDF** (seulement du raster : PWG, URF, JPEG, ou le
  format de son fabricant), sur un poste **sans le pilote du fabricant** : un port IPP et le pilote **Microsoft PWG
  Raster Class Driver**, rien d'autre. Un port RAW 9100 s'ajoute sans erreur, l'imprimante s'affiche « Normal », le
  travail quitte la file — et rien ne sort ; le pilote Microsoft IPP Class Driver, sur un port `http://`, envoie un PDF,
  que l'imprimante déclare réussi en une seconde, et jette. Le PWG Raster est livré avec Windows et s'installe sans
  droit d'administrateur, comme la file :
  ```powershell
  Add-PrinterDriver -Name "Microsoft PWG Raster Class Driver"
  Add-PrinterPort -Name "http://<adresse de l'imprimante>:631/ipp/print"
  Add-Printer -Name "<nom>" -DriverName "Microsoft PWG Raster Class Driver" -PortName "http://<adresse de l'imprimante>:631/ipp/print"
  ```
- Deux voies fermées : `Set-Printer -DriverName` refuse de changer le pilote d'une file existante (« invalid value ») —
  la retirer et la recréer ; `Add-Printer -IppURL` exige des droits d'administrateur (« Access was denied »). Après une
  recréation, Excel peut garder l'ancien réglage : resélectionner l'imprimante dans Fichier ▸ Imprimer.
- **La preuve qu'une page est sortie, c'est `job-impressions-completed`**, lu à l'imprimante en IPP, pas l'état du
  travail dans la file de Windows : `job-completed-successfully` avec 0 page en une seconde, c'est un document jeté ;
  une page imprimée compte 1 et prend quelques secondes.
- ⚠️ **Là où le pilote du fabricant est installé, le port RAW (TCP/IP standard) est le montage normal** : ne pas y
  appliquer la recette IPP, ne pas « corriger » ce qui marche.
- Windows peut gérer seul l'imprimante par défaut : imprimer sur une autre file en fait la nouvelle par défaut ; après
  un essai, remettre la bonne. Le numériseur d'une multifonction peut passer par l'application du fabricant, par le
  réseau : que Windows n'y voie aucun numériseur en WIA est alors normal.

### Le dossier partagé et OneDrive

- **OneDrive doit tourner** : les plans « en ligne seulement » sont illisibles sans lui (`CLAUDE.md`, § Les postes).
- **Une suppression faite d'un autre poste tombe dans la corbeille EN LIGNE du propriétaire du partage** (93 jours de
  rétention pour un compte d'entreprise), jamais dans la corbeille Windows du poste qui a supprimé : OneDrive propage le
  retrait sans passer par elle. C'est là qu'on cherche :
  `https://<locataire>-my.sharepoint.com/personal/<compte>/_layouts/15/recyclebin.aspx` (`<compte>` : l'adresse du
  propriétaire, des `_` à la place de `@` et des points).
- **OneDrive peut ramener un dossier qu'on vient de retirer**, avec une version modifiée ailleurs qu'il n'avait pas
  encore apportée : comparer son contenu, ranger cette version à part, puis le remettre à la corbeille ; ne jamais le
  reprendre comme source.
- **Changer l'arborescence, c'est déplacer le contenu, pas seulement les scripts** : vérifier que chaque fichier est
  arrivé à sa place avant de retirer l'ancien dossier. `nettoyer_dossiers_vides.py` ne retire qu'un dossier déjà vide
  (`os.rmdir`), jamais les `01.` à `08.` ; un fichier qu'une session a lu peut se reconstituer de cette lecture.
- **L'Explorateur refuse tout chemin de plus de 259 caractères**, même avec `LongPathsEnabled` à 1, et le dit mal (« Le
  nom … est incorrect ») : classer par le lecteur court du profil (`lecteur_partage`), où un fichier « en ligne
  seulement » se télécharge normalement.
  `LongPathsEnabled` à 1 prend effet sans redémarrage ; ce n'est pas un permis de rallonger les noms : Excel et OneDrive
  gardent leurs propres limites.
- **Un classeur du dossier partagé ouvert sur deux postes** : une copie restée ouverte ailleurs, enregistrée
  par-dessus, peut le faire reculer de plusieurs jours (l'historique des versions de OneDrive le rétablit). Ouvrir un
  classeur par son chemin, ou un raccourci vers lui, jamais par la liste « Récents » d'Excel, qui peut proposer une
  vieille copie rangée ailleurs.
- **Le Bureau peut vivre dans OneDrive** (`OneDrive - <entreprise>\Bureau`), pas sous `C:\Users\<session>\Desktop` :
  le vérifier avant d'y poser un raccourci.

### Windows, Python et les écrans

- **Un poste sans Python** : `python` y ouvre parfois le leurre du Microsoft Store, et aucun script ne s'exécute.
  Installer Python, puis `pip install -r requirements.txt` (`python scripts/check_setup.py` dit ce qui manque).
- **Le cache COM d'Excel vide** : `win32com` échoue sur « has no attribute 'CLSIDToClassMap' ». Mettre de côté
  (renommer) le dossier `%LOCALAPPDATA%\Temp\gen_py\<version de Python>\00020813-0000-0000-C000-000000000046x0x1x9` :
  `win32com` le régénère au lancement suivant.
- **Deux ordinateurs clonés l'un de l'autre** portent le même nom réseau et le même MachineGuid de Windows, et peuvent
  ouvrir la même session : seul `poste.txt` dit lequel est le Serveur local.
- **Plusieurs écrans** : en mode « Dupliquer », Windows ne voit qu'un écran, et aucune fenêtre ne peut aller « à
  gauche » ; Windows + P passe en « Étendre ». Par script : `System.Windows.Forms.Screen` ne voit qu'un écran en mode
  Dupliquer ; lire les écrans et le mode par `QueryDisplayConfig`, rendre le processus sensible au DPI
  (`SetProcessDpiAwarenessContext(-4)`) avant de lire des coordonnées, puis placer la fenêtre par `SetWindowPos` ; le
  code du fabricant, lu par `EnumDisplayDevices` (`MONITOR\…`), dit quel `DISPLAYn` est quel écran. À montrer à la
  personne : tenir une fenêtre par sa barre du haut — pas par le bord, qui la redimensionne, ni par le bouton ▢, qui
  ouvre les dispositions d'ancrage d'un seul écran —, ou Windows + Maj + flèche ; un double-clic sur la barre du haut
  remplit l'écran.
