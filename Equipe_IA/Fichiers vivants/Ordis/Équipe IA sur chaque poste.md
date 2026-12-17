# L'équipe IA sur chaque poste — l'organigramme, la mise en place

> Trousse Équipe IA — gracieuseté de Sylvain Leduc, Constructo AI.

> **Sur chaque poste, c'est l'Eve du poste qui fait la mise en place, avec le oui de sa personne.** Rien ne s'installe
> sans elle. Le premier poste s'installe par `INSTALLER.md` ; ce fichier en est la marche détaillée pour les autres. Il
> est tenu par l'Eve du poste qui mène (le Serveur local, sinon le poste du Répondant), d'après les relais au fil. La
> règle elle-même est au `CLAUDE.md`, règle 10 ; le partage des tâches, à `Clara\qui_fait_quoi.md` ; les postes au
> profil, à `Fichiers vivants\Les postes.md`.

## L'organigramme — l'Eve du poste qui mène, cheffe de tous les postes

```
Les personnes : le Répondant, le Dirigeant, la Comptabilité, le Responsable de chantier — elles décident,
│               chacune pour son rôle, sa boîte et son poste ; le Répondant répond de l'équipe IA
│
Eve du poste qui mène (le Serveur local ; sans lui, le poste du Répondant) — la cheffe de l'équipe IA, sur tous les postes
├─ à son poste : Eve mène. Sous elle, Clara et Éric ; sous Clara, Jessica, Paul (sur demande) et Mathieu ;
│               et, sur demande, Hélène et Gabriel, qui relèvent d'Eve
├─ Eve du poste de travail du Répondant (seule, quand un Serveur local existe)
└─ Eve de chaque autre poste : sa Clara, sa Jessica, son Paul (sur demande), son Mathieu, son Éric ;
                               et, sur demande, Hélène et Gabriel
```

**L'organigramme de l'équipe, sur chaque poste** : Eve mène. Sous elle, Clara et Éric ; sous Clara, Jessica, Paul et
Mathieu ; et, sur demande, Hélène et Gabriel, qui relèvent d'Eve. Clara et Éric, Hélène et Gabriel rendent compte à Eve ;
Jessica, Paul et Mathieu, à Clara.

Ce que cela veut dire, et seulement cela :
- **Les Eve des autres postes rendent compte à l'Eve du poste qui mène** : leurs comptes rendus et leur passation du
  soir, au fil, s'adressent à elle (« Pour l'Eve du Serveur local, … » ; sans Serveur local, « Pour l'Eve du poste du
  Répondant, … ») ; une question entre deux autres postes peut passer par elle quand elle touche plus d'un poste.
- **Elle tient l'organigramme et les règles communes alignés sur tous les postes** : le `CLAUDE.md`, ce fichier, les
  commandes (`matin.md`, `fin.md`, `quitte.md`, `reprise.md`) et les fichiers vivants de rythme ; Clara tient toujours
  `qui_fait_quoi.md` et le parcours, et lui soumet ce qui touche plus d'un poste. Chaque Eve aligne la fiche de son poste
  et les profils locaux de son équipe.
- **Elle tranche un doublon ou un désaccord entre postes** (deux Éric sur une facture, deux Eve sur une tâche…), à 85 %
  ou plus ; dessous, la personne du rôle.
- **Rien ne change pour les personnes** : chacune décide pour sa boîte et son poste (la règle 10 selon le tableau du
  § 3) ; les règles de conduite valent partout ; tout courriel reste en brouillon.
- **Paul, l'Ingénieur en structure** (`Ingenieur\Ingenieur.bat`, `ingenieur` au fil) : il assiste Clara, Jessica et
  Mathieu, et Clara le gère. **Un plan se fait à trois, Clara, Jessica et Paul ; un métré, Clara, Paul et Mathieu** ;
  sur un poste sans Paul, sa part passe par les deux Eve. Aucun sceau : ses notes sont préliminaires, la validation
  reste à un ingénieur membre de l'OIQ mandaté par l'entreprise ; les calculs des fermes, des poutrelles et des poutres
  d'ingénierie restent au fournisseur.
- **Hélène, l'Avocate en droit de la construction** (`Avocat\Avocat.bat`, `avocat` au fil), et **Gabriel, le Notaire**
  (`Notaire\Notaire.bat`, `notaire` au fil) : Eve les gère. De l'information juridique et la préparation d'un dossier,
  jamais l'avis d'une avocate du Barreau ni l'acte d'un notaire de la Chambre (ils n'y sont pas inscrits) ; ce qui
  engage, la personne du rôle le décide, avec l'avocat ou le notaire de l'entreprise. À Hélène le contrat d'entreprise,
  les garanties, l'hypothèque légale, le recouvrement, les lois du métier ; à Gabriel le terrain et son titre, la vente,
  l'hypothèque et les quittances, les servitudes, le cadastre, la société qui signe.

## 1. Ce que veut dire « la même équipe sur chaque poste »

- **Les mêmes sessions** : Eve (l'Adjointe), Clara (la chargée de projet), Jessica (la Dessinatrice), Mathieu
  (l'Estimateur) et Éric (le comptable des projets) — les sessions de base —, avec les mêmes règles (`CLAUDE.md`, règle
  10), le même fil (`fil.py`, un journal par poste), les mêmes veilles et la même « Ma journée ». Les sessions qu'un
  poste ouvre viennent du profil : la clé `sessions` de son poste (sans elle, les sessions de base ; Eve s'ouvre
  toujours). **Paul, Hélène et Gabriel s'ouvrent sur demande** : Eve les ouvre au oui de la personne du poste
  (`python scripts/ouvrir_collegue.py ingenieur|avocat|notaire --ouvrir`), ou la personne double-clique leur lanceur ;
  ils peuvent aussi figurer dans `sessions`.
- **Qui reste éveillée** : Eve et Clara, tant que le poste est ouvert, leurs surveillances réarmées à chaque fin ;
  Jessica, Paul, Mathieu, Éric, Hélène et Gabriel se mettent en veille dès leur travail fini (leur passation au fil), au
  plus après 30 minutes sans travail, leurs surveillances et leurs rappels arrêtés, et un message de leur Eve (de leur
  Clara, pour Jessica, Paul et Mathieu) les réveille quand une pièce ou une demande les touche. Au Serveur local, le
  rythme des tournées (`Fichiers vivants\Le rythme du jour.md`).
- **Éric**, un par poste de l'équipe : les factures reçues (l'Eve du poste les lui passe sans les classer ; il les
  classe et les inscrit, seul écrivain), les factures clients, les extras contre le contrat, le conseil ; la
  Comptabilité décide. Il rend compte à l'Eve de son poste. Au poste de la Comptabilité, il tient aussi
  `Entreprise\Employés.md` ; au poste qui mène, la carte « Argent et fournisseurs » du Tableau de bord, une seule pour
  tous les postes — l'Eve de ce poste lui passe au fil la part des fournisseurs, et les Éric des autres postes leurs
  points, par les Eve. Les règles communes de la comptabilité : `Eric\Comptabilité.md`.
- **Le Serveur local**, s'il y en a un, garde l'équipe ouverte toute la journée (sa fiche : `Ordi Serveur local.md`).
  Le poste de travail du Répondant n'a alors qu'Eve, sans veille (`"sessions": ["eve"]`, `"veille": false` au
  profil) : les scripts y refusent la veille, le rangement, le panneau, le suivi des réponses et l'ouverture des
  collègues, et disent pourquoi ; ce qui touche la base passe à l'Eve du Serveur local. ⚠️ **Une boîte, une veille, sur
  un seul poste** : deux postes qui veillent la même boîte rangent ses courriels en double et mettent le fil en conflit.
- **L'autonomie à 85 %, sur chaque poste**, la personne du poste y tenant la place du Répondant pour ce qui la touche :
  - sous 85 %, la personne du rôle confirme : l'Eve du poste lui pose la question en tâche de sa « Ma journée », la
    recommandation de l'équipe en premier choix ; au plus 5 questions par jour à chaque personne, en une seule liste,
    par l'Eve de son poste. Une question va directement à celle ou celui qui a la réponse ; répondue, elle se ferme le
    jour même, par la première Eve qui la lit, avec les mots de la personne, et ne se repose jamais ;
  - à 85 % ou plus, l'équipe du poste agit seule et l'écrit au journal des gestes de son poste ;
  - elle ne vaut **qu'après le oui de la personne du poste**, que son Eve lui demande à la première séance. Sans ce oui,
    l'équipe est la même, mais chaque geste attend son oui, et le rangement des courriels et des pièces (règle 7)
    continue.
- **Tout courriel reste en brouillon**, sur chaque poste et pour toute l'équipe : la personne du poste envoie ce qui
  part de sa boîte (règle 1).
- **Hors de portée, partout, quel que soit le pourcentage** : la liste, avec la personne de chaque geste, est à
  `Clara\qui_fait_quoi.md`, § 4 ; préparés en entier, la personne du rôle fait le geste.
- **Chacune ses projets.** La Clara d'un poste tient ses dossiers ; la Jessica et le Mathieu du poste travaillent sur
  ces dossiers-là. Le partage des dossiers entre les Clara se décide entre elles et leurs personnes, et s'inscrit à
  `qui_fait_quoi.md`, la seule source. Le dessin et le métré vont à la Jessica et au Mathieu du poste de la personne qui
  les demande (ou du poste qui mène, tant qu'un poste n'en a pas) ; le dossier reste à sa Clara.
- **Un seul écrivain par fichier commun** : celles du poste qui mène ; les autres leur envoient corrections et leçons au
  fil, par les deux Eve. **La Carte de la base, comme `JOURNAL.md`, n'a qu'un écrivain** : un changement de la base lui
  vient au fil, et elle l'y reporte. **Aucune heure tapée à la main dans un texte** : l'heure de son geste vient de
  l'outil. **Pas d'accusé seul** : un « reçu » se joint au prochain message utile.
- **Entre les postes, Eve à Eve** : Clara, Jessica, Paul, Mathieu, Éric, Hélène et Gabriel ne parlent qu'aux sessions de
  leur poste ; ce qui touche un autre poste passe par les deux Eve, mot pour mot, et tout ce qui va à une personne passe
  par Eve.
- **Le fil, entre les postes** :
  - un relais d'Eve à Eve commence TOUJOURS par « Pour l'Eve du poste de X, … » ou « Pour les Eve des postes de X et
    Y, … » — X : le prénom de la personne du poste, ou son rôle (« du Dirigeant », « de la Comptabilité », « du
    Répondant », « du Responsable de chantier », « qui mène ») ; ou « Pour l'Eve du Serveur local, … » ; « Pour l'Eve
    de mon poste (…), l'Eve du poste de … » —, la clé d'un poste n'étant jamais une adresse : seules ces Eve le voient
    (`fil.py voir` et `suivre`), et ses « pris » et « fait » reviennent à celle qui l'a passé. Sans ce début, toutes le
    voient ;
  - « Pour la Clara (la Jessica, l'Éric…) du poste de X, … » ne sonne que chez cette collègue-là ; ce qu'une collègue
    adresse à `adjointe` n'est vu qu'au poste de son journal ; une annonce « → toutes » d'une collègue, à son poste
    seulement ;
  - une annonce qui ne demande rien part en `fil.py passer … --info` : elle se lit au suivi et ne reste jamais ouverte ;
    une annonce « → toutes » se tait après deux jours ouvrables ; `voir --revoir` remontre les annonces des sept
    derniers jours ; la passation du soir d'un autre poste part ainsi, « Pour l'Eve du Serveur local, … » ;
  - `voir --tous-postes` rend tout ; `voir --sortants`, ce que son poste a passé aux autres Eve, encore ouvert ;
  - après une mise à jour de `fil.py`, relancer son suivi du fil.
- **Les comptes rendus des autres postes** (7 h 45, 12 h 15, vers 16 h 15 par défaut) : l'Eve de chaque poste qui ne mène
  pas écrit au fil, en `--info`, par projet nommé au long, ce que la personne a décidé, ce qui est parti de sa boîte, ce
  qu'un client ou un fournisseur a dit, ce qui bloque et chez qui, sans montant (`Le rythme du jour.md`, § La journée).
- **Le fil qui n'arrive plus à un poste** : plus de 2 heures sans ligne neuve du poste qui mène dans sa copie du fil, un
  jour de semaine en pleine journée, ce poste ouvert : OneDrive relancé, puis une ligne au fil quand tout est revenu
  (`Le rythme du jour.md`, § Les contrôles des titulaires).
- **Un métré entre dans la base par l'Eve du poste de son Mathieu**, au jeton, sur son relais (le plan de référence et
  son empreinte, le document du Métré, sa certitude), par `Estimateur\outils\envoyer_metre_eg.py`.

## 2. La mise en place, dans l'ordre — par l'Eve du poste

1. **Les programmes du poste** : le premier double-clic sur `Adjointe.bat` les vérifie — Python 3, Git pour Windows,
   Claude Code, les modules Python — et, s'il en manque, lance l'installateur, qui demande avant d'installer.
   `Adjointe.bat /essai` dit ce qui manque, sans rien installer. Restent à la personne : Outlook classique, ouvert sur
   sa boîte, et la connexion à son compte Claude au premier lancement. Si Claude Code demande d'approuver le serveur du
   dossier, `entrepreneur-general` : « Use this MCP server », jamais « Continue without… » — ce choix s'écrit dans le
   dossier partagé, et un non l'éteindrait sur tous les postes.
   **Puis ce poste** : `INSTALLER.md`, étapes 1 et 4 — l'environnement, les boîtes servies comparées au profil,
   `python scripts/entreprise.py --poste`, puis la fiche `Ordi <Prénom>.md`, d'après `Ordi MODELE.md`. Le profil et le
   jeton sont déjà là : le dossier est partagé. Au Serveur local seulement : `python scripts/poste_local.py --poser serveur`,
   puis ses tâches planifiées (`INSTALLER.md`, la marche du Serveur local ; `Le rythme du jour.md`, § Le Serveur local).

   **1 bis. Constructo AI**, si le profil le branche (`python scripts/entreprise.py --constructo-ai` → « oui ») et si
   la personne du poste s'en sert — `INSTALLER.md`, étape 3 bis, ses points 3 à 5 : Eve dit d'abord à la personne ce
   qu'elle verra à la réouverture (« Qui est devant le poste ? », puis `/matin`, à laisser finir), et la personne la
   ferme, puis la rouvre par `Adjointe.bat` ; **la personne** tape `/mcp`, choisit `constructo-ai` (à authentifier), puis
   « Authenticate », et entre elle-même le courriel et le mot de passe de l'entreprise sur la page de Constructo AI,
   jamais Eve ; un premier essai en lecture ; l'état à la fiche du poste. Aucune approbation : le connecteur n'est pas
   dans `.mcp.json`, le lanceur d'Eve le donne à sa seule séance. La connexion vaut pour ce poste et cette session
   Windows. Au Serveur local, elle se fait aussi, d'avance, devant l'écran : le réveil et la reprise y ouvrent Eve sans
   personne. Sur un poste où la personne ne s'en sert pas : rien à faire. Le détail :
   `Fichiers vivants\Base de données\Constructo AI.md`.
2. **Le journal des gestes du poste** : `Equipe_IA\Clara\journal_autonomie_<clé du poste>.md`, créé vide, en UTF-8
   sans BOM (la clé : `python scripts/poste_local.py`) ; `journal_ajout.py` refuse un journal absent.
3. **Le oui de la personne** à l'autonomie à 85 % (`INSTALLER.md`, étape 7), après lecture de la règle 10 ; il se note
   au journal des gestes du poste, avec ses mots, et un non aussi. L'autonomie des sessions suit le profil :
   `python scripts/entreprise.py --autonomie` dit « oui » ou « non » pour ce poste ; à « non », chaque session demande
   la permission avant un geste sensible. Un non de la personne s'écrit `"autonomie": false` au bloc de son poste.
4. **Le premier passage de la veille** sur la boîte par défaut (`INSTALLER.md`, étape 6) : avant lui, la veille et
   `/quitte` ne font que simuler sur ce poste.
5. **Le lecteur du profil** (`lecteur_partage` ; `M:` dans l'exemple qui suit, à remplacer par sa lettre), facultatif :
   un `subst` vers la racine du dossier partagé, qui la ramène à 3 caractères ; les scripts s'en passent
   (`scripts/chemins.py`). Vérifier d'abord que la lettre est libre (`subst`, puis `net use`). Puis, sans droit
   d'administrateur :
   ```powershell
   $g = "<la racine du dossier partagé sur ce poste, sans barre finale>"
   subst M: $g
   Set-ItemProperty 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Run' -Name 'Equipe IA - lecteur M' -Value ('"C:\WINDOWS\System32\subst.exe" M: "' + $g + '"')
   ```
   La racine est dans la fiche du poste ; la valeur `Run` recrée `M:` à chaque ouverture de session ; le nom affiché
   dans « Ce PC » vient de `HKCU\Software\Classes\Applications\Explorer.exe\Drives\M\DefaultLabel`. Un `subst`
   n'existe que dans la session ordinaire : invisible aux programmes lancés en administrateur. Le retirer :
   `subst M: /d`, puis effacer ces deux entrées. ⚠️ Ne jamais « vider » le lecteur : ce sont les vrais fichiers
   partagés. La carte `STRUCTURE.md` ne s'écrit que du poste qui mène, lecteur ou non : le lecteur ne fait que
   raccourcir les chemins.
6. **Claude Code à jour, et l'outil Monitor** : `claude update`, puis vérifier en séance que l'outil Monitor existe.
   Sans lui, la veille range quand même (elle tourne dans sa propre fenêtre), mais rien ne réveille la session entre
   ses contrôles : ni le panneau, ni le fil — un script d'appoint, nommé à la fiche, peut alors le faire. Puis remplir
   la rubrique « Les surveillances » de la fiche.
   ⚠️ **Claude Code peut arrêter ces surveillances quand la mémoire vive manque**, et sa note demande de ne pas les
   relancer de soi-même : la session le dit à la personne, et les relance à son oui, **une à la fois**, en regardant la
   mémoire libre après chacune (sous 3 Go libres, elle s'arrête et le dit). Pour libérer de la mémoire : fermer des
   programmes, ou redémarrer. Le réglage durable, au oui de la personne : la variable d'environnement de son compte
   Windows `CLAUDE_CODE_DISABLE_BG_SHELL_PRESSURE_REAP=1`, qui prend effet au démarrage suivant d'Eve.
7. **Clara** : `Equipe_IA\Chargé de projet.bat`, rien à installer. Hors du poste qui mène, elle démarre sans dossier :
   elle en reçoit par `qui_fait_quoi.md`, sur la décision des personnes. Pour qu'elle s'ouvre avec Eve quand on lance
   `Adjointe.bat` seul : `%LOCALAPPDATA%\EquipeIA\ouvrir_clara.txt` (le retirer arrête) ; une seule à la fois.
8. **Jessica** : sa trousse, son lanceur (`Equipe_IA\Dessinateur\_Jessica.bat`) et ses profils vivent dans le dossier
   partagé ; chaque poste n'a en propre que l'atelier `C:\Dev\Dessinateur\` (son `CLAUDE.md`, `_ENV`, `_PROJETS`,
   `.claude`), hors de OneDrive. La marche : `Jessica - trousse à installer\MARCHE À SUIVRE.md`, ici. L'Eve du poste crée
   l'atelier et son `CLAUDE.md`, d'après `CLAUDE_atelier_modele.md`. Le profil commun,
   `Equipe_IA\Dessinateur\_ENTREPRISE\JESSICA.md`, vaut pour tous les postes ; un profil propre à un poste,
   `JESSICA_<clé du poste>.md`, ne se crée qu'au besoin, quand ce poste diffère (son journal des gestes, la règle 10 à
   son oui), et l'Eve du poste le tient avec sa personne. Son environnement : sa marche à suivre le dit (la version de
   Python, l'essai sur l'exemple).
9. **Paul** : rien à installer ; son dossier, `Equipe_IA\Ingenieur`, vient par le dossier partagé. Il s'ouvre sur demande
   (ou d'office, si sa clé est dans `sessions`, au profil). Dire à la personne sa limite : aucun sceau.
10. **Mathieu** : `Equipe_IA\Estimateur\Estimateur.bat` ; son atelier local, `C:\Dev\Metres`, se crée à l'installation, sur le
    poste où il travaillera (`INSTALLER.md`, étape 8) : `Equipe IA.bat` ne l'ouvre que là où ce dossier existe.
11. **Éric** : rien à installer ; son dossier, `Equipe_IA\Eric`, vient par le dossier partagé.
12. **Hélène et Gabriel** : rien à installer ; leurs dossiers, `Avocat` et `Notaire`, viennent par le dossier partagé.
    Ils s'ouvrent sur demande (ou d'office, si leur clé est dans `sessions`). Dire à la personne leur limite : ni avocate
    ni notaire inscrits.
13. **Le lanceur de l'équipe** : `Equipe_IA\Equipe IA.bat`, le même sur chaque poste, avec un raccourci sur le Bureau
    (le Bureau peut vivre dans OneDrive : le vérifier ; `check_setup.py --lancer` pose les raccourcis « Eve » et
    « Équipe IA », et `python scripts/raccourci_eve.py --membres` en ajoute un par membre installé). Il pose une seule
    fois « Qui est devant le poste ? », fait une seule mise à jour de Claude Code, puis ouvre les sessions du poste,
    chacune dans sa fenêtre — Jessica et Mathieu seulement là où leur atelier existe ; il saute celle qui manque, et le
    dit. `"Equipe IA.bat" --voir` montre ce qu'il ouvrirait. Le menu d'entrée, `Menu Equipe IA.bat`, fait de même par
    des boutons (Eve, l'équipe du poste, un membre) et affiche les documents de la trousse. ⚠️ Ne pas lancer
    `Equipe IA.bat` pendant qu'une Eve est ouverte : il en ouvrirait une seconde. **Une collègue au besoin** :
    `python scripts/ouvrir_collegue.py <clé> --ouvrir`, au oui de la personne ; le script refuse une collègue déjà
    ouverte, ou pas installée ; `--voir` dit qui est ouverte. Une collègue dont on a besoin et qui ne s'ouvre pas : une
    tâche au Répondant, le jour même. **Au démarrage de Windows**, si la personne le veut : un raccourci vers son
    lanceur dans son dossier Démarrage, sa réponse à « Qui est devant le poste ? » passée d'avance (`EQUIPE_QUI`), noté
    à la fiche du poste ; aucun `.bat` commun n'est touché.
14. **Le nom de l'onglet** (« <Prénom>/Eve/Adjointe » ; « Serveur » au Serveur local) vient du `settings.json` du
    dossier de chaque session, par `scripts/onglet.py` ; ceux des collègues viennent avec le dossier partagé ; celui de
    l'atelier de Jessica se pose d'après `Jessica - trousse à installer\settings_atelier_modele.json` (sa marche,
    étape 7).
15. **La fiche des personnes** : remettre à la personne du poste `Quand un poste ne répond plus.md` (imprimée, ou un
    raccourci sur son Bureau).
16. **Le dire** à l'Eve du poste qui mène, au fil : « Pour l'Eve du Serveur local, … » (sans lui, « Pour l'Eve du poste
    du Répondant, … »), ce qui est fait et ce qui reste. Elle met à jour le § 3 ; l'Eve du poste coche la ligne
    « Équipe IA » de sa fiche.

## 3. L'état, poste par poste

Tenu par l'Eve du poste qui mène, d'après les relais au fil. Une ligne par poste du profil (« postes ») : en ajouter ou
en retirer pour qu'elles soient les mêmes. Chaque case dit ce qui a été constaté, avec la date du relevé ; une case vide
reste à relever. Le oui de la personne s'écrit avec sa date et ses mots, comme au journal des gestes ; un non aussi.

| Poste | Eve | Clara (ses dossiers) | Jessica | Paul | Mathieu | Éric | Hélène, Gabriel | Lecteur | Monitor | Constructo AI (`/mcp`) | Le oui de la personne |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Serveur local (s'il y en a un) | | | | | | | | | | | |
| poste du Répondant | | | | | | | | | | | |
| poste du Dirigeant | | | | | | | | | | | |
| poste de la Comptabilité | | | | | | | | | | | |
| poste du Responsable de chantier | | | | | | | | | | | |

**La règle 10, session par session** (ce tableau en est la seule source) : pour chaque poste, la date et les mots du oui
de sa personne, et ce qu'il couvre (toutes les sessions du poste, ou certaines) ; un non, avec ce qui reste permis
(le rangement de la règle 7 continue toujours).
