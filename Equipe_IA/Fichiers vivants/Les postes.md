> Trousse Équipe IA — gracieuseté de Sylvain Leduc, Constructo AI.

# Les postes — chaque poste, décrit par le profil

> **Ce fichier prolonge le `CLAUDE.md` d'Eve** (§ Les postes) : le noyau garde « savoir lequel AVANT de toucher aux
> courriels » et ce qui vaut sur tous les postes ; ce fichier porte le reste. Le particulier de chaque poste fait foi
> dans sa fiche, `Fichiers vivants\Ordis\Ordi <Prénom>.md`, sauf contre les règles de conduite, qui priment. Ce fichier
> vit hors d'`Ordis\` exprès : `verifier_courriels.py` lit les fiches de ce dossier-là comme un carnet d'adresses
> (règle 6), et aucune adresse n'a à s'y ajouter d'ici. L'Eve du poste qui mène en est la seule écrivaine.

## Savoir sur quel poste on est — AVANT de toucher aux courriels

Le dossier `Equipe_IA` vit dans le dossier partagé et **s'ouvre sur plusieurs postes** : mêmes consignes, mêmes
scripts, mais **la boîte Outlook change avec le poste**, et une commande écrite pour l'un échoue ou vise à côté sur
l'autre. Ne jamais supposer le poste d'après un fichier : le demander à Outlook.

```bash
python scripts/outlook_mail.py accounts     # la boîte servie : une ligne, et tout le reste en découle
python scripts/matin.py --poste             # l'essentiel du poste en une seconde, sans rien écrire
python scripts/entreprise.py --poste        # le poste au profil : sa clé, sa personne, ses boîtes, ses sessions
```

📄 **Chaque poste a sa fiche**, `Fichiers vivants\Ordis\Ordi <Prénom>.md` (le prénom de la personne du poste ;
`Ordi Serveur local.md` pour le Serveur local), tirée de `Ordi MODELE.md` : comptes Outlook et boîte par défaut, OST
actifs, racine du dossier partagé, imprimante, clés locales, Python, OneDrive, surveillances, équipe installée. **En cas
de désaccord, la fiche fait foi**, parce qu'elle se met à jour depuis la machine qu'elle décrit. Le `LISEZ-MOI.md` du
même dossier donne les commandes du relevé et le dépannage par symptôme.

## Un poste au profil de l'entreprise

Chaque ordinateur est **un bloc de `postes`** dans `profil_entreprise.json` (le seul fichier propre à l'entreprise ;
`scripts/entreprise.py` le lit) :

| Clé | Ce qu'elle dit |
|---|---|
| `cle` | le nom du poste pour les scripts, un mot en minuscules, sans accent : il nomme son journal du fil (`fil_du_parcours_<clé>.log`), son journal des gestes (`journal_autonomie_<clé>.md`), son `JOURNAL_<clé>.md` |
| `nom` | le nom lisible (« poste du Répondant », « Serveur local ») |
| `personne` | la clé de la personne du poste, dans `personnes` (le rôle : `repondant`, `dirigeant`, `comptabilite`, `chantier`) |
| `session_windows` | le nom de la session Windows (`echo %USERNAME%`), en minuscules : c'est par lui qu'un script reconnaît le poste où il tourne |
| `prefixe_fil` | deux lettres, uniques : le préfixe des numéros de relais de ce poste au fil |
| `boite_par_defaut` | la boîte qu'Outlook sert d'abord sur ce poste : celle que visent les commandes sans `--account`, que la veille range et que le relevé écrit |
| `autres_boites` | les autres boîtes qu'Outlook y sert, s'il y en a (une boîte partagée, par exemple) |
| `veille` | `true` : la veille des courriels tourne ici ; `false` : ni veille ni relevé (le poste de travail du Répondant, quand un Serveur local existe) |
| `serveur_local` | `true` pour le Serveur local seulement |
| `sessions` | facultatif : les sessions qu'`Equipe IA.bat` ouvre sur ce poste, parmi `eve`, `clara`, `dessinateur`, `ingenieur`, `estimateur`, `eric`, `avocat`, `notaire` ; sans elle, les sessions de base (Eve, Clara, Jessica, Mathieu, Éric) ; Eve s'ouvre toujours |
| `autonomie` | facultatif : `true` ou `false`, pour ce poste seulement ; elle l'emporte sur la clé `autonomie` de l'entreprise. Sans elle, le poste suit l'entreprise (et, sans l'une ni l'autre, les demandes de permission). `python scripts/entreprise.py --autonomie` dit « oui » ou « non » pour le poste où l'on est (`INSTALLER.md`, étape 7) |

Un poste se reconnaît **par sa session Windows** ; le Serveur local, lui, par `%LOCALAPPDATA%\EquipeIA\poste.txt`
(`python scripts/poste_local.py --poser serveur`), parce que deux ordinateurs clonés l'un de l'autre peuvent ouvrir la
même session. `python scripts/poste_local.py` dit la clé du poste où l'on est ; `python scripts/entreprise.py
--verifier` contrôle le profil (des clés et des préfixes uniques, une personne et une boîte par poste, la session
Windows) ; `python scripts/entreprise.py --est-serveur` rend 0 sur le Serveur local.

## Le poste qui mène

**Le poste qui mène** : le Serveur local, s'il y en a un au profil, sinon le poste du Répondant. Les scripts suivent la
même règle (`poste_local.poste_qui_mene()` ; `python scripts/poste_local.py --qui-mene` dit sa clé). Il tient ce que
l'entreprise n'a qu'en un exemplaire :

- la carte `STRUCTURE.md`, le tableau du fil (`fil_du_parcours.md`), le seul `JOURNAL.md` (les autres postes écrivent
  leur `JOURNAL_<clé>.md`, qu'il reporte) ;
- les lignes de la veille qui ne viennent que de lui : `FIN`, `QR`, `RELANCE`, `CRM` traité, `PIÈCE`, `DÉPÔT`,
  `COMMENTAIRE`, `DOSSIER` (la création des nouveaux dossiers, `dossiers_auto.py`) ;
- le dossier `Scan` (son Éric seul) et les fichiers vivants comptables (son Éric seul) ;
- les fichiers communs à un seul écrivain : la Carte de la base, l'organigramme, ces consignes de rythme, les suivis
  datés (son Eve) ; `qui_fait_quoi.md`, le parcours, les savoirs (sa Clara, sa Jessica, son Mathieu).

Un fichier commun tenu par « Eve » (ou par « Clara ») n'a qu'un écrivain, l'Eve (la Clara) du poste qui mène ; les
autres lui passent leurs corrections au fil, Eve à Eve. 🔴 **L'Eve du Serveur local est la cheffe de tous les postes**,
quand il y en a un (sinon, l'Eve du poste du Répondant) : les Eve des autres postes lui rendent compte (leur passation
et leurs comptes rendus, au fil, « Pour l'Eve du Serveur local, … ») ; elle tient l'organigramme et les règles communes
alignés sur tous les postes, et tranche un doublon ou un désaccord entre postes, à 85 % ou plus, sinon la personne du
rôle. Chaque personne garde la décision pour sa boîte et son poste (`Ordis\Équipe IA sur chaque poste.md`).

## Le Serveur local

Facultatif (`serveur_local: true`) : l'ordinateur où l'équipe reste ouverte toute la journée, avec son propre préfixe
au fil. Il tient la veille de la boîte du Répondant (`boite_par_defaut` de son bloc), l'équipe, la base, la « Ma
journée » et le panneau du Répondant, et **la relève des panneaux** des postes fermés (§ La relève). Le poste de travail
du Répondant est alors son autre ordinateur : `"sessions": ["eve"]` et `"veille": false` à son bloc — son Eve seule,
sans veille, ni relevé, ni panneau, ni suivi des réponses, ni ouverture des collègues : les scripts y refusent ces
gestes et disent pourquoi, et ce qui touche la base passe à l'Eve du Serveur local. Son rythme — le réveil, les
tournées, l'arrêt du soir, la reprise après un démarrage — : `Le rythme du jour.md`, § Le Serveur local ; sa fiche :
`Ordi Serveur local.md`.

🔴 **Sans Serveur local, c'est le poste du Répondant qui mène** : tout ce que ces consignes confient « au Serveur local »
lui revient, avec son équipe.

### La relève — les panneaux des postes fermés

Chaque poste suit le panneau « Eve » de SA personne (`conversation.py suivre`). Quand ce poste est fermé, personne ne
répond : au Serveur local, la relève suit les panneaux des autres personnes, et des employés si le réglage « Eve pour les
employés » est allumé (`python -u scripts/releve_conversations.py suivre`, en continu ; `voir` dit l'état de chaque
panneau), et ne dit que les messages restés sans réponse **pendant que l'Eve de leur poste est fermée** — jamais deux
réponses ; elle n'écrit rien. Sans Serveur local, elle ne tourne pas. L'Eve du Serveur local répond alors elle-même
(`python scripts/conversation.py --avec "<Prénom Nom>" repondre --texte "… — Eve (Serveur local)" --ecrire`), fait
d'ici ce qui se fait dans EG (les heures, les tâches, le calendrier, le CRM), et laisse au fil, pour l'Eve du poste, ce
qu'elle a répondu et ce qui demande ce poste (sa boîte Outlook, ses fichiers). Ouvert, le poste se sert lui-même : elle
passe par son Eve.

## Ce qui change d'un poste à l'autre

- **La boîte par défaut.** Sans `--account`, les commandes visent la boîte par défaut du profil Outlook ; sur un poste
  qui ne sert qu'une boîte, `--account` est inutile (le passer ne nuit pas). Sur un poste qui en sert deux — celle du
  Dirigeant et celle de la Comptabilité, par exemple —, `--account "prenom@exemple.ca"` vise l'autre. ⚠️ **Le piège** :
  sans lui, on lit la boîte par défaut en croyant lire l'autre — une petite boîte de comptabilité au lieu de celle du
  Dirigeant, qui porte l'essentiel des courriels de chantier. Une boîte que le poste ne sert pas : toute commande qui la
  vise s'arrête net sur `compte introuvable : <adresse>`. Une grosse boîte (plusieurs Go) : `thread` peut y demander
  plus de 3 minutes ; laisser un délai large plutôt que de conclure au plantage.
- **Un brouillon part de la boîte du poste** : les brouillons au nom d'une personne se préparent depuis un poste qui
  sert sa boîte, sinon le courriel partirait d'une autre adresse. La signature suit la boîte qui envoie (§ Demandes de
  prix aux fournisseurs) ; ce qui part d'une autre boîte passe par l'Eve du poste qui la sert, Eve à Eve.
- **Les OST** vivent dans `%LOCALAPPDATA%\Microsoft\Outlook\`, sous le nom de la session Windows : écrire
  `C:\Users\<session>\AppData\Local\...` en dur casse la commande sur l'autre poste. ⚠️ L'OST actif ne porte pas
  toujours le nom simple : un suffixe comme `(2)` marque souvent le cache en service, et le fichier au nom simple est
  un cache antérieur qu'Outlook n'ouvre plus — un `fsutil` sur lui ne dit rien de la synchronisation. Les OST dormants
  (comptes retirés du profil, vieilles coquilles) ne se confondent pas avec les actifs ; `scripts/ost_reader.py` les
  lit hors d'Outlook. La fiche nomme les actifs.
- **Le dossier partagé** a une racine par poste : un dossier direct chez son **propriétaire** (le compte qui l'a
  partagé), un raccourci OneDrive (`…\Shortcuts\…`), plus long, ailleurs ; la fiche donne la sienne
  (`python scripts/chemins.py`). Sa longueur se paie sur chaque chemin de chantier (`Dossiers de projet.md`, § La
  longueur des chemins). ⚠️ **Une suppression faite depuis un autre poste tombe dans la corbeille EN LIGNE du
  propriétaire** (93 jours de rétention), jamais dans celle du poste qui a supprimé ni dans sa corbeille Windows : c'est
  là qu'on cherche ce qui a disparu.
- **Le lecteur du profil** (`lecteur_partage`, `M:` par exemple), facultatif : un `subst` vers la racine, recréé à
  chaque ouverture de session, par lequel on classe dans l'Explorateur là où la racine est longue — par l'arborescence
  OneDrive, un chemin passe vite 259 caractères, et l'Explorateur le refuse (« Le nom … est incorrect »). Les scripts
  s'en passent (`scripts/chemins.py`). La pose : `Ordis\Équipe IA sur chaque poste.md`, § 2.
- ⚠️ **OneDrive doit tourner, sinon les plans sont illisibles** : les fichiers de `01. Plans` sont souvent des espaces
  réservés « en ligne seulement ». OneDrive arrêté, toute lecture échoue sur « Le fournisseur de fichier cloud n'est
  pas en cours d'exécution », et Python lève un `OSError: [Errno 22] Invalid argument` qui ne dit rien du vrai motif.
  Vérifier avant de joindre un plan : `Get-Process OneDrive -ErrorAction SilentlyContinue`.
- **L'imprimante** se règle poste par poste ; la recette est dans la fiche. Ne pas appliquer celle d'un poste à un
  autre : un port ou un pilote peut « réussir » sans rien imprimer (`Ordi MODELE.md`, § Les leçons).
- ⚠️ **Ne JAMAIS retirer un compte Outlook en éditant le registre du profil** : Outlook ne démarre plus. Passer par un
  profil neuf, additif, ou par `control.exe "%ProgramFiles%\Microsoft Office\root\Office16\MLCFG32.CPL"`
  (`.claude/skills/courriels-outlook/references/depannage.md`).
- **Les surveillances** dépendent de l'outil Monitor de Claude Code : un poste qui ne l'a pas passe par un script
  d'appoint, que sa fiche nomme ; et Claude Code peut les arrêter faute de mémoire (`Le rythme du jour.md`, § La
  journée).

## Ce qui vaut sur tous les postes

- **`--account` et `--json` se placent AVANT la sous-commande** — après, l'argument est rejeté
  (`unrecognized arguments`).
- **L'état propre au poste** (le journal de la veille, les dates de rangement, `poste.txt`, les fiches de reprise, ce
  que les scripts ont déjà traité) vit hors OneDrive, dans `%LOCALAPPDATA%\EquipeIA\`.
- **Un chemin inscrit dans la base s'écrit relatif au dossier partagé** (`Dossier Clients\…`), jamais absolu, puisque
  chaque poste a sa racine.
- **Une boîte, une veille, sur un seul poste** : deux postes qui veillent la même boîte rangent ses courriels en double
  et mettent le fil en conflit.
- **Quand un poste ne répond plus** (Eve muette au panneau, Windows redémarré, Outlook qui attend un profil, OneDrive en
  pause, EG qui redemande la connexion) : la fiche des personnes, `Ordis\Quand un poste ne répond plus.md`.
