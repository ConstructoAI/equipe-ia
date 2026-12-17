# Les ordis — une fiche par machine

> Trousse Équipe IA — gracieuseté de Sylvain Leduc, Constructo AI.

Ce dossier vit dans le dossier partagé et s'ouvre sur plusieurs postes. Mêmes consignes, mêmes scripts — mais **la
boîte Outlook, les imprimantes, les clés et la racine des chemins changent avec le poste** : une commande écrite pour
l'un échoue, ou vise à côté, sur l'autre. Chaque fiche est **l'état réel de sa machine**, et elle fait autorité pour ce
qui lui est propre, sauf contre les règles de conduite du `CLAUDE.md`, qui priment.

- `Ordi MODELE.md` : le modèle d'une fiche — ses rubriques, ses cases « en suspens » de départ, et les leçons communes à
  tous les postes.
- `Ordi <Prénom>.md` : la fiche d'un poste, au prénom de la personne du poste (profil de l'entreprise) ;
  `Ordi Serveur local.md` pour le Serveur local.
- `Équipe IA sur chaque poste.md` : l'organigramme de l'équipe sur les postes, sa mise en place sur un poste, et l'état
  de chaque poste.
- `Quand un poste ne répond plus.md` : la fiche des personnes, quand Eve ne répond plus — à leur donner, imprimée ou au
  Bureau.
- `Jessica - trousse à installer\` : l'atelier de Jessica, à poser sur un poste.

Ce que chaque poste est **au profil** (sa clé, sa personne, sa session Windows, son préfixe au fil, sa boîte par défaut,
ses sessions) et ce qu'est le poste qui mène : `Fichiers vivants\Les postes.md`.

## Les postes

Une ligne par poste du profil (`profil_entreprise.json`, « postes »). Le tableau a un seul écrivain : l'Eve du poste qui
mène (le Serveur local, sinon le poste du Répondant), d'après ce que l'Eve de chaque poste lui passe au fil (le dernier
relevé de son poste).

| Poste | Personne | Session Windows | Fiche | Dernier relevé |
|---|---|---|---|---|
| Serveur local (s'il y en a un) | | | `Ordi Serveur local.md` | |
| poste du Répondant | | | | |
| poste du Dirigeant | | | | |
| poste de la Comptabilité | | | | |
| poste du Responsable de chantier | | | | |

## Savoir sur quel poste on est — AVANT de toucher aux courriels

Ne jamais le déduire d'un fichier : le demander à Outlook, `python scripts/outlook_mail.py accounts` — une ligne à lire,
et tout le reste en découle. `python scripts/matin.py --poste` donne l'essentiel du poste en une seconde, sans rien
écrire. Ouvrir ensuite sa fiche.

Trois pièges valent pour **tous** les postes, et ne se répètent pas dans les fiches : `--account` et `--json` se placent
**avant** la sous-commande ; les OST vivent sous `%LOCALAPPDATA%`, donc sous le nom de la session Windows — ne jamais
écrire `C:\Users\<session>\` en dur ; un chemin inscrit dans la base s'écrit **relatif au dossier partagé**.

## Dépannage — partir du symptôme

Quelqu'un dit « ça ne marche pas » : chercher la ligne, pas le poste. Aucune de ces pannes ne dit son vrai motif dans
son message d'erreur. Pour la personne devant le poste, la fiche simple : `Quand un poste ne répond plus.md`.

| Symptôme | Cause, et le geste | Où c'est écrit |
|---|---|---|
| **Rien ne sort de l'imprimante**, mais la file se vide et l'état dit « Normal » | un port RAW 9100 au lieu d'IPP, ou le pilote Microsoft IPP Class Driver (un PDF, que l'imprimante jette) : prendre le Microsoft PWG Raster Class Driver. ⚠️ Sauf là où le pilote du fabricant est installé : le port RAW y est le montage normal | `Ordi MODELE.md`, § Les leçons |
| **Outlook ne démarre plus** : « un fichier de données … est introuvable » | un compte a été retiré **par le registre** du profil | idem |
| **Outlook attend à chaque ouverture**, MAPI muet | la fenêtre « Choix d'un profil » attend une réponse | idem |
| **Un plan refuse de s'ouvrir** : `OSError: [Errno 22] Invalid argument` | OneDrive est arrêté : les plans sont « en ligne seulement » | `Les postes.md` |
| **Des fichiers « disparaissent »** : `Test-Path` → `False`, `FileNotFoundError` | un chemin de plus de 260 caractères : vérifier `LongPathsEnabled`. L'Explorateur refuse plus de 259 caractères même avec la clé à 1 (« Le nom … est incorrect ») : passer par le lecteur court du profil (`lecteur_partage`) | `Dossiers de projet.md`, § La longueur des chemins |
| **Un fichier a disparu** du dossier partagé | supprimé d'un autre poste : il est dans la corbeille EN LIGNE du propriétaire du partage | `Ordi MODELE.md`, § Les leçons |
| **Une copie `<fichier>-<poste>-….md`** apparaît à côté d'un fichier | deux postes ont écrit le même fichier, et OneDrive a gardé les deux | `00 ORGANIGRAMME.md`, règle 2 |
| **Le fil n'arrive plus à un poste** : plus de 2 heures sans ligne neuve du poste qui mène dans sa copie, en pleine journée | OneDrive ne télécharge plus, sans erreur : le quitter, le rouvrir, laisser finir le balayage ; ce qui presse passe entre-temps par une question entre postes | `Le rythme du jour.md`, § Les contrôles des titulaires |
| **Un classeur du dossier partagé a reculé** de plusieurs jours | une copie restée ouverte sur un autre poste a été enregistrée par-dessus | `Ordi MODELE.md`, § Les leçons |
| `compte introuvable : <adresse>` | le poste ne sert pas cette boîte | la fiche, § Outlook |
| `unrecognized arguments` sur `--account` | l'option se place **avant** la sous-commande | `.claude\skills\courriels-outlook\references\regles_du_dossier.md` |
| `UnicodeEncodeError: … character …` | une console en cp1252 : `journal.py` passe sa sortie en UTF-8 lui-même ; si l'erreur revient, `PYTHONIOENCODING=utf-8` devant la commande | ici |
| **`thread` semble planté** | une grosse boîte (plusieurs Go) : plus de 3 minutes ; lui laisser le temps | `Les postes.md` |
| **Une boîte semble vide**, ou ne synchronise pas | un OST jamais synchronisé : `fsutil file queryvaliddata`, par PowerShell, le chemin dans une variable ; quelques centaines de Ko, c'est une coquille vide | `regles_du_dossier.md`, § Diagnostic |
| **La veille écrit `PAUSE`** | Outlook est fermé, et elle ne le lance jamais : `Get-Process OUTLOOK`, puis `python scripts/check_setup.py --lancer` | `Dossiers de projet.md`, § Les courriels rangés |
| **Les surveillances d'une séance s'arrêtent** | Claude Code les arrête quand la mémoire vive manque : les relancer une à la fois, au oui de la personne | `Équipe IA sur chaque poste.md`, § 2 |
| **Une session demande la permission à chaque geste** | l'autonomie est éteinte pour ce poste : c'est le réglage de départ. `python scripts/entreprise.py --autonomie` le dit ; elle ne s'active qu'au oui du Répondant, `"autonomie": true` au profil, puis rouvrir la session | `INSTALLER.md`, étape 7 |
| **Le réveil ou la reprise reste bloqué** au Serveur local : les fenêtres sont ouvertes, mais rien n'avance | l'autonomie y est éteinte : chaque séance attend une permission. Même geste que la ligne précédente, au Serveur local | `Le rythme du jour.md`, § Le Serveur local |
| **Le Serveur local a redémarré seul** | une mise à jour de Windows, une coupure : la reprise rouvre Eve (`/reprise`) ; `python scripts/reprise_equipe.py --poste` dit ce qui attend encore | `Le rythme du jour.md`, § Le Serveur local |
| **Eve dit que Constructo AI demande de se reconnecter**, ou ne trouve aucun de ses outils | la connexion de ce poste manque ou a expiré (elle vit dans Claude Code, poste par poste) : la personne tape `/mcp` dans la séance d'Eve, choisit `constructo-ai`, puis « Authenticate », et entre elle-même le courriel et le mot de passe de l'entreprise ; un refus répété : le Répondant. Si `Adjointe.bat` dit « pas branche au profil » : `python scripts/entreprise.py --constructo-ai` | `Base de données\Constructo AI.md`, § 6 |
| **Eve n'a pas les outils d'Entrepreneur Général** (`schema`, `sql`, `api`), le jeton valable (`python scripts/acces_base.py --verifier`) | la question d'approbation du serveur `entrepreneur-general` a reçu un non (« Continue without… ») : ce choix s'écrit dans le dossier partagé (`Equipe_IA\.claude\settings.local.json`) et vaut pour tous les postes. Dans `/mcp`, choisir `entrepreneur-general` et le réactiver ; à défaut, dans `Equipe_IA`, `claude mcp reset-project-choices`, puis rouvrir Eve par `Adjointe.bat` et choisir « Use this MCP server » | `INSTALLER.md`, étape 3 |
| **`/mcp` ne montre pas `constructo-ai`** dans la séance d'Eve | le profil ne le branche pas (`python scripts/entreprise.py --constructo-ai` dit « non »), ou la séance n'a pas été ouverte par le lanceur d'Eve : le connecteur n'est déclaré nulle part dans le dossier, et seuls `Adjointe.bat` et la reprise du Serveur local le donnent à la séance d'Eve. La rouvrir par `Adjointe.bat` (le raccourci « Eve ») | `Base de données\Constructo AI.md`, § 6 |
| **`Adjointe.bat` ou `Equipe IA.bat` avertit qu'un ancien dossier `Metreur` est resté** à côté d'`Estimateur` | une mise à jour de la trousse n'est pas finie : l'ancien dossier porte l'ancien lanceur de Mathieu, qui ne doit plus servir. N'ouvrir ni Mathieu ni l'équipe ; finir le point de Mathieu de la mise à jour (ses notes et ses leçons reportées, l'ancien dossier à la corbeille, les raccourcis refaits), Eve avec la personne | `NOUVEAUTES.md`, § Mettre à jour une trousse déjà installée |
| `PermissionError: [Errno 13]` en écrivant un classeur | il est ouvert dans Excel : le fermer, puis refaire | ici |
| `has no attribute 'CLSIDToClassMap'` en pilotant Excel par Python | le cache COM d'Excel est vide | `Ordi MODELE.md`, § Les leçons |
| **Un `.bat` perd ses étiquettes `goto`** | des caractères non ASCII, ou des fins de ligne LF au lieu de CRLF | `regles_du_dossier.md`, § Écrire un `.bat` |
| **Une `/commande` perd sa description** | un BOM devant le `---`, posé par `Set-Content -Encoding utf8` | `CLAUDE.md`, § Au démarrage d'une session |

## Ce qui reste à faire sur chaque poste

Ces gestes se font **depuis la machine**, un poste à la fois : le relevé complet, le jeton vu du poste, la connexion à
Constructo AI s'il est branché et si la personne s'en sert, le premier passage de la veille, la veille dans sa propre
fenêtre, l'imprimante éprouvée, Teams s'il sert, le raccourci du lanceur, l'équipe IA ; au Serveur local, ses tâches
planifiées (le réveil, la reprise, l'arrêt du soir s'il est voulu) et, s'il est branché, la connexion à Constructo AI.
Chaque fiche les porte en cases à cocher, à sa section « En suspens sur ce poste » — `Ordi MODELE.md` les y met déjà —,
et `matin.py --poste` en lit les cases ouvertes.

## Comment tenir ces fichiers

1. **Écrire ce qui a été mesuré, avec la date du relevé.** « OneDrive en marche, relevé le AAAA-MM-JJ », et non
   « OneDrive devrait tourner ». Un relevé daté qui a vieilli se corrige ; une supposition, on ne sait même pas qu'elle
   est fausse.
2. **Ne jamais inventer un chemin, un compte, une adresse IP.** Un champ inconnu s'écrit `[à relever]`, et le reste
   jusqu'à ce que quelqu'un ouvre la machine (règle 4 du `CLAUDE.md`, appliquée au matériel).
3. **Un poste se relève depuis SA machine.** Les OST, le profil Outlook, les imprimantes et les clés locales ne se
   lisent que sur place — jamais à distance depuis un autre poste.
4. **Ce qui vaut pour tous les postes reste dans le `CLAUDE.md`, dans `Les postes.md` et dans les leçons de
   `Ordi MODELE.md`** : une fiche ne porte que le particulier. Dupliquer la règle commune dans une fiche, c'est la voir
   diverger.
5. **Aucun secret dans une fiche** : une clé se dit « présente » ou « absente », avec son chemin, jamais sa valeur ; un
   mot de passe, jamais.
6. ⚠️ **`verifier_courriels.py` lit toutes les fiches de ce dossier** : chaque adresse courriel qu'on y écrit devient une
   adresse connue pour la règle 6. N'y écrire que les boîtes du poste, exactes.
7. **La section « En suspens sur ce poste » garde ce titre exact**, et ses cases la forme `- [ ] …` : `matin.py --poste`
   les lit là.

## Les commandes du relevé

De quoi refaire le portrait d'un poste en deux minutes, sur place, depuis le dossier `Equipe_IA` (PowerShell) :

```powershell
# Le poste au profil, sa clé, l'environnement, la racine du dossier partagé
python scripts/entreprise.py --poste
python scripts/poste_local.py
python scripts/check_setup.py
python scripts/chemins.py

# Les comptes Outlook servis par MAPI : la question qui commande tout le reste
python scripts/outlook_mail.py accounts

# Les OST et leur taille réellement synchronisée
Get-ChildItem "$env:LOCALAPPDATA\Microsoft\Outlook" -Filter *.ost |
  ForEach-Object { "{0,-45} {1}" -f $_.Name, (fsutil file queryvaliddata $_.FullName) }

# Les profils Outlook du poste
Get-ChildItem 'HKCU:\SOFTWARE\Microsoft\Office\16.0\Outlook\Profiles' | Select-Object -Expand PSChildName

# Les imprimantes et leurs ports
Get-Printer | Select-Object Name, DriverName, PortName, PrinterStatus

# Python, Claude Code, OneDrive, chemins longs
python --version
claude --version
Get-Process OneDrive -ErrorAction SilentlyContinue
(Get-ItemProperty 'HKLM:\SYSTEM\CurrentControlSet\Control\FileSystem' -Name LongPathsEnabled).LongPathsEnabled

# Le jeton d'Eve, Constructo AI au profil (sa connexion se lit par /mcp, dans la séance d'Eve), la veille,
# l'équipe ouverte, l'état propre au poste
python scripts/acces_base.py --verifier
python scripts/entreprise.py --constructo-ai
python scripts/classer_courriels.py veille --statut
python scripts/ouvrir_collegue.py --voir
Get-ChildItem "$env:LOCALAPPDATA\EquipeIA"

# Au Serveur local : ses tâches planifiées, et l'état de la reprise
Get-ScheduledTask -TaskPath '\EquipeIA\' -ErrorAction SilentlyContinue | Select-Object TaskName, State
python scripts/reprise_equipe.py --poste

# Les comptes professionnels joints au poste, et Teams
dsregcmd /status
Get-AppxPackage -Name MSTeams | Select-Object Name, Version
```
