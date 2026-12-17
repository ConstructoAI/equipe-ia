# Installer l'équipe IA — à lire et suivre

> Trousse Équipe IA — gracieuseté de Sylvain Leduc, Constructo AI.

Ce fichier s'adresse à **Claude**, qui deviendra Eve, et à la personne qui installe : **le Répondant**, celui ou celle
qui répondra de l'équipe IA dans l'entreprise. Claude exécute les étapes dans l'ordre, sans en sauter, et s'arrête à
chaque « attendre » : rien ne s'installe sans le oui de la personne.

🔴 **Une installation neuve commence ici, et seulement ici.** Tant que `python scripts/entreprise.py --verifier` dit
qu'il reste à remplir, `Adjointe.bat` ouvre lui-même la séance sur « lis et suis INSTALLER.md », sans veille ni
`/matin`, avec les demandes de permission habituelles de Claude Code. `DEMARRER.md` ne sert qu'à une trousse déjà
installée.

Pendant l'installation, les règles de `CLAUDE.md` valent déjà : aucun envoi de courriel, aucune suppression
définitive, rien d'inventé, aucun secret affiché.

---

## Avant d'ouvrir Claude — le Répondant

1. **Poser le dossier `Equipe_IA` dans le dossier partagé** de l'entreprise (OneDrive ou SharePoint), à côté de
   `Dossier Clients`, de `Scan`, d'`Inventaire` et de `Logo` (les créer s'ils manquent). Garder un chemin court :
   au-delà de 260 caractères, un fichier devient inaccessible sans un mot, et les noms des dossiers de projet
   s'ajoutent à la racine. **Le dossier garde son nom, `Equipe_IA`** : les réglages des autres membres (Clara,
   Paul, Mathieu, Éric, Hélène, Gabriel) s'en servent pour ne pas charger les consignes d'Eve dans leurs sessions, et
   les lanceurs pour retrouver les scripts.
2. **Sur le poste** : Outlook classique (Microsoft 365), ouvert et connecté à la boîte de la personne. C'est le seul
   programme que la trousse ne peut pas installer : il vient avec la licence de l'entreprise.
3. **Facultatif — les bases de l'entreprise**, l'une, l'autre, les deux ou aucune :
   - **le logiciel [Entrepreneur Général](https://entrepreneur-general.ca)**, si l'entreprise veut brancher sa base de
     données : avoir sous la main un compte d'administrateur de l'entreprise ; le jeton d'Eve se créera à l'étape 3 ;
   - **l'ERP [Constructo AI](https://app.constructoai.ca)**, par son connecteur MCP, pour Eve seule : avoir sous la
     main le courriel et le mot de passe de l'entreprise dans l'ERP — la personne les tapera elle-même, à l'étape
     3 bis, sur la page de Constructo AI, jamais Claude.

   Sans elles, l'installation se fait quand même : l'équipe tient les courriels, le journal, le fil et les dossiers de
   projet (créés sans numéro), et les étapes 3 et 3 bis se sautent.
4. **Double-cliquer sur `Adjointe.bat`.** Il fait tout le reste, dans l'ordre :
   - il vérifie les programmes du poste — Python 3, Git pour Windows, Claude Code, les modules Python de
     `requirements.txt`. S'il en manque, il lance l'installateur (`scripts\installer_poste.ps1`), qui dit ce qui
     manque, **demande**, puis installe par `winget` et par `pip` ; Windows peut demander une autorisation. Si un
     programme tout juste installé n'est pas encore vu de la fenêtre, le lanceur le dit : la fermer, puis double-cliquer
     de nouveau sur `Adjointe.bat` ;
   - au premier lancement de Claude Code, la personne se connecte à son compte Claude, en suivant l'écran ;
   - tant que le profil reste à remplir, il ouvre l'installation, sur ce fichier. Si la séance s'ouvre sans rien
     faire, y écrire : `lis et suis INSTALLER.md`.

   `Adjointe.bat /essai` dit ce qui manque sur un poste, sans rien installer ni ouvrir.

---

## Étape 1 — Vérifier l'environnement

```bash
python scripts/check_setup.py
```

- Si **un module manque** (`check_setup.py` les vérifie tous : pywin32, pypdf, openpyxl, pillow, pymupdf,
  extract_msg, python-docx, numpy, scipy ; l'installateur les a posés) : proposer `pip install -r requirements.txt` et attendre
  l'accord.
- Si **Outlook n'est pas lancé** : le dire et demander à la personne de l'ouvrir. Ne pas le démarrer d'autorité à
  cette étape.
- Si **la boîte de réception est vide** : ne pas conclure qu'il n'y a pas de courriels. C'est presque toujours un
  défaut de synchronisation : lire `.claude/skills/courriels-outlook/references/depannage.md`.

Ne pas continuer tant que cette étape n'est pas au vert.

## Étape 2 — Le profil de l'entreprise

Tout ce qui est propre à l'entreprise tient dans `profil_entreprise.json`. Il arrive rempli d'un exemple fictif.
Poser les questions au Répondant, une famille à la fois, puis écrire ses réponses dans le fichier. Ne rien deviner :
ce qu'il ne sait pas reste vide.

1. **L'entreprise** : son nom, son nom court, son métier, sa ville, sa licence RBQ, son accréditation GCR si elle en a
   une, son téléphone, le domaine de ses courriels.
2. **Microsoft 365** : le locataire (ce qui précède `-my.sharepoint.com` dans l'adresse de OneDrive), le compte dont le
   OneDrive porte le dossier partagé, et le nom de ce dossier. Ils servent à bâtir le lien qui ouvre une pièce.
3. **Les bases** (si elles sont branchées) : pour Entrepreneur Général (`logiciel`), l'adresse de l'entreprise dans le
   logiciel, et celle de son serveur MCP ; si l'adresse du serveur MCP de l'entreprise diffère de celle du profil
   d'exemple, la reporter aussi dans `.mcp.json` (la ligne `url` d'`entrepreneur-general`). Pour Constructo AI
   (`constructo_ai`) : demander au Répondant si l'entreprise s'en sert ; `"actif"` reste à `false` ici, et l'étape
   3 bis le branche, avec son oui.
4. **Les personnes du bureau, et leurs rôles** :
   - **le Répondant** : il répond de l'équipe IA, tient le suivi de projet, confirme ce qui est sous 85 % ;
   - **le Dirigeant** : la relation avec le client, le prix au client ;
   - **la Comptabilité** : l'argent ; elle décide ce qu'Éric prépare ;
   - **le Responsable de chantier** : le chantier et les employés.
   Une même personne peut tenir deux rôles : l'inscrire deux fois, une par rôle. Le prénom et le nom de chacune
   s'écrivent exactement comme au registre des employés du logiciel : c'est ainsi que les outils retrouvent ses tâches
   et sa conversation avec Eve.
5. **Les postes** : un par ordinateur. Pour chacun : la personne, le nom de la session Windows (`echo %USERNAME%` dans
   cmd, `$env:USERNAME` dans PowerShell), la boîte par défaut de son Outlook, ses autres boîtes, deux lettres pour son
   préfixe au fil. S'il y a un ordinateur où l'équipe complète restera ouverte, c'est le Serveur local : le bloc
   `_serveur_local_facultatif` du profil dit comment l'ajouter. Sans lui, ce qui lui revient va au poste du Répondant.
6. **Les chemins** : la longueur de la plus longue racine du dossier partagé parmi les postes
   (`racine_la_plus_longue`), l'adresse de l'entreprise sur une ligne, et, s'il y en a un, le lecteur court qui mène au
   dossier partagé (`lecteur_partage`).
7. **Facultatif** : les deux couleurs de l'entreprise (`couleurs`), pour les documents remis à l'extérieur ; vides,
   la palette de la trousse.

Puis vérifier, et corriger jusqu'à ce qu'il ne reste que la dernière ligne (le script contrôle aussi le locataire
Microsoft 365, le propriétaire du partage et la session Windows de chaque poste) :

```bash
python scripts/entreprise.py --verifier
```

Quand tout y est, mettre `"a_remplir"` à `false`. **Attendre** que le Répondant ait relu le profil.

## Étape 3 — Le jeton d'Eve

Le jeton ouvre la base de l'entreprise, en lecture et en écriture. C'est le seul secret de la trousse.

1. Le Répondant le crée dans le logiciel : « Mon entreprise » → « Adjointe » → « Créer un jeton ».
2. **Il le pose lui-même** : copier `acces_base.env.exemple` sous le nom `acces_base.env`, et coller le jeton après
   `EG_JETON=`. Claude ne lit pas ce fichier, ne l'affiche pas et ne demande jamais le jeton dans la conversation.
3. Vérifier :

```bash
python scripts/acces_base.py --verifier
```

4. Le jeton vérifié, lire la carte de la base (`Fichiers vivants\Base de données\Carte de la base.md`), lancer la
   requête de son § 10 par l'outil `sql` du serveur MCP (à la séance suivante, ouverte par `Adjointe.bat` : c'est le
   lanceur qui branche le serveur ; la première fois, Claude Code y demande d'approuver ce serveur du dossier,
   `entrepreneur-general` : choisir « Use this MCP server »), et écrire dans ce § 10 le nombre de tables relevé, avec
   la date. Les deux tables des questions entre postes se créent ensuite, avec le oui du Répondant :
   `python scripts/entre_postes.py tables` (simulation), puis `--ecrire` ; de même, les deux tables des courriels
   rangés dans la base : `python scripts/courriels_base.py tables`, puis `--ecrire`. Si la base refuse de les créer (l'abonnement
   ne le permet pas), la création se demande au soutien d'Entrepreneur Général, par le Répondant ; en attendant, les
   questions entre postes passent par le fil.

Sans jeton, l'installation continue : les courriels et le journal marchent sans la base, et un dossier de projet se
crée sans numéro (étape 5) — le numéro, lui, vient de la base. Le dire, et y revenir.

## Étape 3 bis — Constructo AI (facultatif)

L'ERP Constructo AI se branche par son connecteur MCP, **pour Eve seule**, en lecture et en écriture, sous les règles
de `CLAUDE.md` (règle 8 bis). Il n'est pas déclaré dans `.mcp.json` : quand le profil le branche, le lanceur d'Eve
(`Adjointe.bat`) le donne à sa seule séance, à l'adresse du profil — aucune autre séance ne le voit, et Claude Code ne
demande aucune approbation pour lui. Il n'y a aucun jeton à poser : l'autorisation se fait dans Claude Code, sur la page
de Constructo AI, **par la personne**. Si l'entreprise ne s'en sert pas, cette étape se saute. Avec le oui du
Répondant :

1. Dans l'ERP, page « Configuration › MCP » : vérifier l'adresse du connecteur (celle du profil d'exemple :
   `https://constructo-mcp.onrender.com/mcp`). La même page choisit ce que verra la connexion (le profil d'outils : les
   modules ouverts ; sans profil, jusqu'à 470 outils) : un profil réduit aux modules dont l'entreprise se sert est
   recommandé ; le Répondant le règle lui-même.
2. Au profil, dans le bloc `constructo_ai` : `"actif": true`, et, si la page montre une autre adresse, celle-ci à
   `serveur_mcp` (le lanceur la prend là, et nulle part ailleurs). Puis :

   ```bash
   python scripts/entreprise.py --constructo-ai
   ```

   Il répond `oui` (il faut le profil rempli : étape 2).
3. **Rouvrir Eve, la personne prévenue d'avance.** Une fois fermée, Eve ne peut plus guider la personne : avant que
   celle-ci la ferme, Eve lui dit, pas à pas, ce qu'elle va voir et quoi faire, puis attend son « compris » :
   - fermer cette séance : taper `/exit`, ou fermer la fenêtre ;
   - double-cliquer sur `Adjointe.bat` (ou le raccourci « Eve » du Bureau) ; à « Qui est devant le poste ? », taper le
     numéro de son nom, puis Entrée ; le lanceur ouvre Outlook et la veille des courriels (une fenêtre réduite, à
     laisser ouverte), puis affiche, à son étape [4/5],
     `Constructo AI : le connecteur de l'ERP - la connexion se fait une fois, par /mcp.` ;
   - si le jeton d'Eve vient d'être posé (étape 3), Claude Code demande d'abord, une fois, d'approuver le serveur du
     dossier, `entrepreneur-general` : choisir « Use this MCP server ». Pour Constructo AI, aucune question ;
   - la séance rouverte commence d'elle-même par `/matin` — Outlook, la veille, le point du matin, et peut-être des
     demandes de permission, auxquelles répondre comme d'habitude : le laisser finir, ou appuyer sur Échap pour
     l'arrêter ;
   - puis écrire à Eve : « reprends INSTALLER.md, étape 3 bis, point 4 ».
4. Dans la séance rouverte, **la personne** tape `/mcp` : `constructo-ai` y paraît, à authentifier. Elle le choisit,
   puis « Authenticate » : le navigateur ouvre la page d'autorisation de Constructo AI, où elle entre le courriel et le
   mot de passe de l'entreprise (les mêmes que pour l'ERP). 🔴 **Jamais Claude** : il ne les demande pas, ne les tape
   pas et ne les lit pas ; un mot de passe écrit dans la conversation ne sert pas, et la personne le change. De retour,
   `/mcp` montre `constructo-ai` connecté. S'il n'est pas dans la liste de `/mcp` : le profil (point 2), et Eve
   ouverte par `Adjointe.bat`, pas autrement (`Fichiers vivants\Base de données\Constructo AI.md`, § 6).
5. Un premier essai, en lecture : « liste les projets en cours dans Constructo AI ». Rien ne s'écrit à cette étape.
   Si le jeton d'Eve est posé, la requête du § 10 de la carte de la base, laissée pour cette séance (étape 3, point 4),
   se fait aussi maintenant.
6. Sur chaque autre poste où Eve doit s'en servir (étape 9), et au Serveur local s'il y en a un, pour le réveil et la
   reprise (étape 8 bis) : les points 3 à 5, une fois. La connexion reste dans Claude Code, pour cette session
   Windows ; expirée, la personne refait `/mcp`. Un poste où personne ne s'en sert n'a rien à faire : sans la
   connexion, son Eve n'a pas l'ERP.

**Le débrancher**, au oui du Répondant : d'abord, sur chaque poste où la connexion a été faite (et au Serveur local),
dans la séance d'Eve, `/mcp`, `constructo-ai`, puis « Clear authentication » (effacer l'authentification) ; ensuite,
`"actif": false` au bloc `constructo_ai` du profil, et rouvrir Eve par `Adjointe.bat` : `constructo-ai` ne paraît plus
dans `/mcp`.

Ce qu'il fait, et ce qu'il ne fait pas : Eve s'en sert **à la demande** — la personne lui demande de lire ou d'écrire
dans l'ERP, ou une collègue le lui demande au fil. Une écriture suit la règle 10 (à 85 % ou plus, l'avant montré et
gardé ; dessous, le oui de la personne) ; une suppression attend toujours le oui de la personne, pour celle-là (montrée
d'abord ; jamais à 85 %, ni en lot sans la liste) ; jamais un envoi depuis l'ERP, un paiement, une signature ni un
contrat. Les routines de la trousse — la veille de la base, « Ma journée », les questions entre postes, les tables de
l'équipe, les scripts au jeton, la carte de la base et ses recettes — restent celles d'Entrepreneur Général. Le mode
d'emploi : `Fichiers vivants\Base de données\Constructo AI.md`.

## Étape 4 — Ce poste

```bash
python scripts/outlook_mail.py accounts
python scripts/outlook_mail.py folders
python scripts/entreprise.py --poste
```

- Comparer les boîtes que sert Outlook avec le profil ; corriger le profil s'ils diffèrent.
- Écrire la fiche du poste, `Fichiers vivants\Ordis\Ordi <Prénom>.md` (au Serveur local : `Ordi Serveur local.md`),
  d'après `Ordi MODELE.md` : comptes Outlook, fichiers OST, imprimantes, état de Python et du dossier partagé, et les
  bases vues du poste (le jeton d'Eve ; Constructo AI, connecté ou non). Le relevé se fait par les commandes de
  `Fichiers vivants\Ordis\LISEZ-MOI.md`.
- Sur le Serveur local seulement : `python scripts/poste_local.py --poser serveur`.

## Étape 5 — Les dossiers de projet

```bash
python scripts/chemins.py
python scripts/nouveau_projet.py voir
```

- Si `Dossier Clients` porte déjà des chantiers : les montrer, et demander lesquels sont en cours. Ne rien renommer ni
  déplacer sans accord : l'arborescence type s'ajoute par `nouveau_projet.py completer`, qui ne crée que ce qui manque.
- Un nouveau dossier prend le numéro de sa soumission dans la base (`creer … --numero NNN` : `CLAUDE.md`, § Dossiers
  de projet). Sans le logiciel, ou sans jeton, il se crée sans numéro :
  `python scripts/nouveau_projet.py creer "Nom du client" --sans-numero [--adresse "…"]`.
- Entrer chaque chantier en cours dans la table `PROJETS` de `scripts/courriels_projet.py` : sans son entrée, aucun de
  ses courriels n'est rangé. Tout terme d'adresse y porte son numéro civique.
- La carte du dossier partagé, au poste qui mène (le Serveur local, sinon le poste du Répondant) :
  `python scripts/structure.py ecrire` pose `<Partage>\STRUCTURE.md` d'après le modèle de la trousse
  (`modeles\STRUCTURE.modele.md`) s'il manque, puis y écrit son relevé. Compléter ensuite à la main, avec le Répondant,
  le texte des zones (ce que fait chaque dossier, les pièges).
- Remplir le contact de chaque volet dans `Generateurdemandesdeprix.html` (le tableau `VOLETS`), un volet à la fois,
  d'après les factures et les courriels. Une facture donne une entreprise, pas la personne à qui écrire : chaque
  contact se confirme avec le Répondant. Ses cases `ENTREPRISE` et `SIGNATURES` ne servent qu'au générateur ouvert à la
  main, dans un navigateur : les remplir d'après le profil pour cet usage. Les scripts, eux, bâtissent la signature du
  profil de l'entreprise, qui fait foi, et la refusent tant qu'il n'est pas rempli. Puis
  `python scripts/gabarits_demandes_prix.py`, qui écrit le catalogue `Gabarits_demandes_de_prix.md` à partir de ce
  tableau et du profil de l'entreprise ; le refaire à chaque changement d'un volet, d'un contact ou d'une signature.

## Étape 6 — La veille et le trieur, en simulation d'abord

La veille range chaque courriel de chantier dans le dossier de son projet. Tant que le premier passage d'une boîte
n'est pas fait sur un poste, elle ne fait que simuler.

```bash
python scripts/classer_courriels.py voir --tout      # la première liste : la relire en entier avec la personne
python scripts/classer_courriels.py ecrire --tout    # une fois, après son oui
```

Le trieur automatique démarre en simulation (`trieur_mode.txt`). Il passe en mode réel quand la personne a relu ce
qu'il aurait rangé : `python scripts/trieur_courriels.py rapport`, puis `python scripts/trieur_courriels.py mode reel`.

## Étape 7 — Le oui de la personne à l'autonomie

D'abord, s'il n'existe pas, créer le journal des gestes du poste : `Clara\journal_autonomie_<clé du poste>.md`, vide,
en UTF-8 sans BOM (la clé : `python scripts/poste_local.py`). `journal_ajout.py` refuse un journal absent.

Lire à la personne la règle 10 de `CLAUDE.md` : à 85 % de certitude ou plus, l'équipe agit seule et l'écrit à son
journal ; en dessous, elle demande ; tout courriel reste en brouillon ; un paiement, une signature, un contrat et un
mot de passe restent hors de portée. **Attendre son oui**, et le noter au journal des gestes du poste, avec ses mots :
la ligne écrite d'abord dans un fichier (outil Write), puis `python scripts/journal_ajout.py <fichier de la ligne>`.
Un non se note de même. Sans ce oui, l'équipe est la même, mais chaque geste attend le sien.

L'autonomie des sessions se décide au oui du Répondant, pour l'entreprise : son oui donné, mettre `"autonomie": true`
au bloc de l'entreprise du profil — ou, s'il ne la veut que pour certains postes, au bloc de ces postes —, puis
`python scripts/entreprise.py --autonomie` (« oui »). Sur un autre poste (étape 9), si la personne du poste n'en veut
pas pour le sien, `"autonomie": false` au bloc de ce poste : la clé du poste l'emporte. Avec l'autonomie, les lanceurs
ouvrent les sessions sans demande de permission (`--dangerously-skip-permissions`) ; sans elle, Claude Code demande
avant chaque geste sensible. Le réveil et la reprise du Serveur local demandent l'autonomie.

## Étape 8 — Le reste de l'équipe

Dans l'ordre du travail : on dessine, on calcule, puis on mètre.

- **Clara** : `Chargé de projet.bat`. Rien à installer.
- **Jessica** : son atelier local, `C:\Dev\Dessinateur`, s'installe par
  `Fichiers vivants\Ordis\Jessica - trousse à installer\MARCHE À SUIVRE.md`. `Equipe IA.bat` ne l'ouvre que là où
  `C:\Dev\Dessinateur\CLAUDE.md` existe ; son environnement (`_ENV`), elle le bâtit à sa première séance.
- **Paul** (`Ingenieur\Ingenieur.bat`) : rien à installer. Il s'ouvre **sur demande** : la personne le demande à Eve, qui
  l'ouvre (`python scripts/ouvrir_collegue.py ingenieur --ouvrir`), ou double-clique son lanceur. Dire sa limite à la
  personne : aucun sceau.
- **Mathieu** : `Estimateur\Estimateur.bat`. Sur le poste où il travaillera, créer son atelier local, hors du dossier
  partagé : `New-Item -ItemType Directory -Force C:\Dev\Metres` (PowerShell). `Equipe IA.bat` ne l'ouvre que là où ce
  dossier existe.
- **Éric** : `Eric\Eric.bat`. Rien à installer.
- **Hélène** (`Avocat\Avocat.bat`) et **Gabriel** (`Notaire\Notaire.bat`) : rien à installer. Ils s'ouvrent **sur
  demande**, comme Paul (`ouvrir_collegue.py avocat`, `notaire`). Dire leur limite à la personne : ni avocate ni notaire
  inscrits ; ce qui engage se décide avec l'avocat ou le notaire de l'entreprise.
- Pour qu'un poste ouvre d'office Paul, Hélène ou Gabriel avec l'équipe : ajouter leur clé (`ingenieur`, `avocat`,
  `notaire`) à `sessions`, dans le bloc du poste, au profil.
- Au poste qui écrit le tableau du fil (le poste qui mène), vérifier `python scripts/fil.py chemin`.
- Les raccourcis du Bureau : « Menu Équipe IA », « Eve » et « Équipe IA » se posent d'eux-mêmes au lancement
  d'`Adjointe.bat` (par `check_setup.py --lancer`) ; à la main : `python scripts/raccourci_eve.py` (`--voir` d'abord ;
  `--membres` pour un raccourci par membre). Le menu (`Menu Equipe IA.bat`) est la porte d'entrée de la personne : il
  présente l'équipe, ouvre les sessions et affiche les deux manuels. `"Equipe IA.bat" --voir` montre ce que l'équipe
  ouvrirait.

## Étape 8 bis — Le Serveur local (facultatif)

Un Serveur local est l'ordinateur où l'équipe reste ouverte toute la journée ; sans lui, ce qui lui revient va au poste
du Répondant. Le réveil et la reprise y demandent l'autonomie (étape 7 ; `python scripts/entreprise.py --autonomie`
y répond « oui ») : sans elle, les sessions s'ouvrent, puis attendent la permission de la personne. Pour en avoir un,
avec le oui du Répondant :

1. Au profil, copier le bloc `_serveur_local_facultatif.poste` dans `postes`, et le compléter (sa personne, sa boîte) ;
   puis `python scripts/entreprise.py --verifier`.
2. Sur cet ordinateur : `python scripts/poste_local.py --poser serveur` (la clé du bloc), puis
   `python scripts/entreprise.py --est-serveur` (code 0 : c'est bien lui).
3. **Le réveil du matin**, s'il est voulu : une tâche planifiée qui lance `Equipe IA - reveil.bat` les jours de semaine
   (Eve, puis Clara et Éric, à dix minutes d'intervalle ; les autres sur demande). L'heure se choisit avec le Répondant ;
   par exemple, dans cmd :
   `schtasks /create /tn "EquipeIA\Equipe IA - reveil" /sc weekly /d MON,TUE,WED,THU,FRI /st 06:20 /tr "\"<chemin d'Equipe_IA>\Equipe IA - reveil.bat\""`.
   L'essayer d'abord : `"Equipe IA - reveil.bat" --voir`.
4. **La reprise après un démarrage**, si elle est voulue : `scripts\reprise_equipe.py` rouvre Eve seule à l'ouverture
   de la session Windows (par `Equipe IA - reprise.bat`, avec `/reprise`), puis Eve rouvre ceux qui travaillaient.
   L'essayer d'abord : `python scripts/reprise_equipe.py --voir`. Puis la tâche, dans cmd :
   `schtasks /create /tn "EquipeIA\Equipe IA - reprise" /sc onlogon /delay 0001:00 /tr "python \"<chemin d'Equipe_IA>\scripts\reprise_equipe.py\" --ouvrir"`.
   Les deux tâches gardent ces noms exacts : la reprise lit l'heure du réveil dans la sienne.
5. **L'arrêt du soir**, s'il est voulu : une tâche planifiée éteint le Serveur local, une fois la fin de journée faite
   (le détail et les gardes : `Fichiers vivants\Le rythme du jour.md`, § Le Serveur local). Dans cmd :
   `schtasks /create /tn "EquipeIA\Equipe IA - arret du soir" /sc daily /st 17:58 /tr "shutdown /s /t 120"` ;
   `shutdown /a` annule un arrêt en cours.
6. Au poste de travail de la même personne : `"sessions": ["eve"]` et `"veille": false` dans son bloc ; son Eve y
   travaille seule, la veille et l'équipe tournent au Serveur local.
7. **Le premier lancement d'Eve au Serveur local se fait devant l'écran**, avant que le réveil et la reprise l'y
   ouvrent sans personne : ce que Claude Code demande à un premier lancement (faire confiance au dossier ; approuver le
   serveur `entrepreneur-general` du dossier, « Use this MCP server ») y reçoit sa réponse. Si Constructo AI est
   branché (étape 3 bis), la connexion s'y fait aussi, une fois, d'avance : `/mcp`, `constructo-ai`, « Authenticate »,
   la personne entrant elle-même le courriel et le mot de passe de l'entreprise ; sans elle, l'Eve du Serveur local
   n'a pas l'ERP. Expirée, Eve le dit, et la personne la refait.

## Étape 9 — Les autres postes

Sur chaque autre poste, l'Eve de ce poste refait les étapes 1, 4, 6 et 7 avec sa personne, et les points 3 à 5 de
l'étape 3 bis si la personne s'y sert de Constructo AI (sinon, rien à faire pour lui sur ce poste). Le profil et le
jeton sont déjà là : le dossier est partagé. La marche détaillée :
`Fichiers vivants\Ordis\Équipe IA sur chaque poste.md`.

## Étape 10 — Dire ce qui est fait

```bash
python scripts/journal.py seance  "Installation de l'équipe IA : ce qui est fait"
python scripts/journal.py suspens "ce qui reste à faire"
```

Puis se présenter à la personne, en quelques lignes : le compte détecté, les bases branchées (Entrepreneur Général :
`python scripts/acces_base.py --verifier` ; Constructo AI : `python scripts/entreprise.py --constructo-ai`, et `/mcp`
connecté), ce qui est installé, ce qui reste, et ce qu'elle peut demander maintenant. La séance suivante commence par
`Adjointe.bat` : le profil rempli (`a_remplir` à `false`), il ouvre la séance ordinaire, avec la veille et `/matin`.
