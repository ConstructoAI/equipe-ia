---
description: Fin de journée — consigner la séance, mettre les fichiers vivants à jour, puis éteindre
---

> Trousse Équipe IA — gracieuseté de Sylvain Leduc, Constructo AI. L'auteur de la trousse n'est pas l'entreprise que l'équipe sert : son
> nom, ses personnes et ses postes se lisent dans `profil_entreprise.json`, et nulle part ailleurs.

> ⚠️ **Cette commande est celle d'Eve (l'Adjointe), dont le dossier de travail est `Equipe_IA` lui-même.** Si ton
> dossier de travail est un sous-dossier (Clara, Dessinateur, Ingenieur, Estimateur, Eric, Avocat, Notaire…), tu n'es pas
> Eve : ne rien faire, et le dire.

Le pendant de `/matin`. Pour la fin de toute l'équipe du poste, c'est `/fin` (`.claude/commands/fin.md`). 🔴 L'arrêt
(`--fermer`) ne se fait que sur un « quitte » ou un « fin » dit par la personne du poste elle-même. Au Serveur local,
`ranger` se fait toujours sans `--fermer` : l'arrêt du soir, s'il est posé, est celui de sa tâche planifiée
(`Fichiers vivants\Le rythme du jour.md`, § Le Serveur local).

## 1. Consigner la séance — AVANT de ranger

C'est la seule étape qu'un script ne peut pas faire : il faut savoir ce qui s'est passé. Reprendre la journée et
écrire, dans cet ordre :

```bash
python scripts/journal.py seance  "ce qui a été fait"
python scripts/journal.py suspens "ce qui reste à faire"
python scripts/journal.py suspens --fait "ce qui s'est réglé"
```

`suspens --fait` sans `--date` cherche dans les suspens ouverts de **tous les jours**, du plus récent au plus ancien,
et coche **le premier** qui correspond ; avec `--date AAAA-MM-JJ`, il se limite à ce jour. Donner un texte assez précis
pour ne pas cocher un voisin. Hors du poste qui mène, ces lignes vont à `JOURNAL_<clé du poste>.md`, que le poste qui
mène reporte dans `JOURNAL.md` : rien ne change pour écrire.

**Des faits, pas des impressions** : « Devis D-0001 relancé auprès de Fournisseur Exemple inc. », jamais « suivi du
dossier Fournisseur Exemple ». Une ligne `seance` par chose faite, en nommant le projet au long et le correspondant ;
une ligne `suspens` par chose qui attend, avec l'échéance si elle existe — et un suivi daté passe aussi à
`Fichiers vivants\Suivis datés.md` (l'Eve du poste qui mène l'écrit ; ailleurs, il lui va au fil).

Si la séance a changé la base — une table, une route, une règle, un chantier ajouté —, la Carte de la base se corrige
(`Fichiers vivants\Base de données\Carte de la base.md`, § 5 pour un chantier, § 10 pour le compte de tables) : par
l'Eve du poste qui mène, sa seule écrivaine ; ailleurs, la correction lui passe au fil, Eve à Eve.

Si la séance n'a rien produit — une question, une lecture —, ne rien inventer : le dire, et passer à la suite.

**Puis la passation à l'équipe** (règle 10 du `CLAUDE.md` : TOUJOURS en équipe) : au fil, en `--info` — pas un message
à chacune —, ce qui est en cours, ce qui attend le Répondant, ce qui revient à chacune ; hors du poste qui mène, elle
commence par « Pour l'Eve du Serveur local, … » (sans Serveur local : « Pour l'Eve du poste du Répondant, … »). Une
collègue ouverte à qui revient un geste ce soir reçoit en plus un message. Chaque relais qui reste ouvert s'écrit au fil
du parcours (`python scripts/fil.py passer --de adjointe --a … --projet NNN --etape N --texte "…"`), pour qu'une session
fermée le retrouve à l'ouverture ; `fil.py voir --pour adjointe` ne doit laisser que ce qui attend vraiment.

**Puis, sur CHAQUE poste, le Bilan de la journée** — la ligne `FIN` ne part que du poste qui mène, et chaque poste a
son bilan. C'est le même geste qu'à `/fin`, § 4 :
- le résumé numéroté de la journée, signé Eve, au « Bilan de la journée » du Tableau de bord d'EG ;
- au jeton : `POST /qr/api/bilans` `{poste, texte, auteur}` (Carte de la base, § 2 bis), en ajout seul ;
- tiré de `JOURNAL.md` (Séance ; au poste qui mène, sans les lignes reportées des autres postes ; ailleurs, de
  `JOURNAL_<clé du poste>.md`) et du journal des gestes du poste ;
- avec les erreurs de la journée et leur cause (règle 10, « La trace ») ;
- sans montant ni heure d'employé ;
- aucun courriel.

Un bilan déjà posé ce jour-là pour le poste ne se double pas : `GET /qr/api/bilans?depuis=<aujourd'hui>`.

## 2. Ranger

**Au Serveur local, ni arrêt de la veille ni des surveillances** : `ranger` y saute les courriels de chantier, que la
veille range déjà, et passe juste après un de ses tours, sans `--fermer`. **Ailleurs, d'abord, arrêter la veille du
poste** — le processus `classer_courriels.py veille`, dans sa fenêtre « Veille courriels » — et les Monitors de la
séance (TaskStop) : un tour de veille ne doit pas croiser celui de `ranger`. La commande (PowerShell), puis
`python scripts\classer_courriels.py veille --statut`, qui ne doit plus la voir :
`Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object { $_.CommandLine -like '*classer_courriels.py*veille*' -and $_.CommandLine -notlike '*--statut*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }`

```bash
python scripts/quitter.py verifier          # ce qui serait fait, n'écrit rien
python scripts/quitter.py ranger            # les mises à jour, sans éteindre
python scripts/quitter.py ranger --fermer   # + arrêt dans 60 secondes
```

`ranger` fait, dans cet ordre :

1. **la carte `STRUCTURE.md`, en premier** (`structure.py ecrire`, au poste qui mène ; ailleurs, l'étape se saute) ;
   relancée sans rien de neuf, elle se réécrit sans en changer le fond ;
2. **le relevé des courriels** (`journal.py courriels --ecrire`) ;
3. **les courriels de chantier** (`classer_courriels.py auto`), sauté au Serveur local, où la veille les range déjà.

Les fichiers vivants comptables ne sont pas à `ranger` : l'Éric du poste qui mène, leur seul écrivain, les refait après
chaque inscription, à ses contrôles et à sa passation.

**Le relevé des courriels tourne sur chaque poste** : il relève la boîte par défaut du poste dans son fichier,
`Equipe_IA\Fichiers vivants\Courriels\Courriels <Prénom>.md`. Une boîte n'écrit jamais sur le relevé d'une autre, et un
seul poste écrit chaque fichier. Les montants et les heures que porte un objet y sont masqués. Le relevé n'est sauté
que si MAPI ne répond pas.

**Les courriels de chantier** : `classer_courriels.py auto` copie chaque courriel de projet, en `.msg` avec ses pièces
jointes, dans le `05. Communication` de son dossier. Outlook n'est pas touché. Un courriel n'est rangé qu'une fois **en
règle générale** : sa marque `[xxxxxxxx]` en fin de nom le suit d'un poste à l'autre, et un courriel échangé entre deux
boîtes de l'entreprise revient d'abord à une seule — les autres l'attendent 2 heures. Deux exceptions : deux postes qui
le rangeraient à la même minute peuvent en poser deux exemplaires, que rien ne retire ; et un `.msg` glissé à la main
depuis Outlook n'a pas de marque, le script ne le reconnaît pas. **La veille les range déjà au fil de la journée** ;
`/quitte` fait le dernier passage, une fois la veille arrêtée.

**Les pièces jointes sortent aussi** (TOUJOURS) : chacune est copiée dans `05. Communication\PDF à classer` de son
projet. **Avant d'éteindre, les classer** : `classer_courriels.py pdf --liste`, puis `pdf-classer … --ecrire` pour
chaque pièce (`Fichiers vivants\Dossiers de projet.md`, § Les pièces jointes) — celles d'un courriel « à vérifier »
aussi, lues et signalées, jamais celles d'un SUSPECT. Une facture reçue ne se classe pas : elle reste dans
`PDF à classer` et passe à Éric (« → eric »), qui la classe et l'inscrit. Celles que `ranger` sort au dernier passage
attendent la session suivante, de n'importe quel poste. Les pièces d'une demande de prix ou d'une facture partent aussi
dans la base ; les autres restent en copie locale (`CLAUDE.md`, § Le rôle).

**Et `Scan\`, et les courriels « à confirmer »** (règle 7, tous les postes) : avant d'éteindre, faire traiter ce qui se
trouve dans `Scan\` (l'Éric du poste qui mène seul, l'Eve de ce poste pour ce qui n'est pas une facture ; ailleurs, ne
pas y toucher) et trancher les courriels « à confirmer » de la boîte du poste (`classer_courriels.py voir`, puis
`ecrire --confirmer MARQUE=NNN`). Un fichier personnel : ne pas l'ouvrir. Un SUSPECT : jamais.

⚠️ **Au premier passage d'une boîte sur un poste, l'étape 3 ne fait que SIMULER** — l'état de chaque poste est dans sa
fiche (`Ordis\Ordi <Prénom>.md`). Et `/quitte` n'affiche que **la fin** de sa sortie : la liste entière se relit avec
`python scripts/classer_courriels.py voir`, puis on lance une fois `python scripts/classer_courriels.py ecrire`. Un
courriel dont le chantier n'est pas certain est **listé, jamais rangé** ; on le tranche avec
`--confirmer <marque>=<NNN>`.

⚠️ **Un échec de l'étape 3 ne retient PAS l'arrêt**, contrairement aux autres : les courriels restent dans Outlook,
rien n'est perdu.

## 3. Les barrages — ils ne se contournent pas

Le premier bloque **tout le rangement**, pas seulement l'arrêt : `ranger` n'écrit rien, le dit, et rend la main —
régler, puis relancer. Le second n'est qu'une attente avant l'arrêt.

1. **OneDrive doit tourner.** Éteindre pendant une synchronisation laisse le travail du jour sur ce seul poste, et
   OneDrive sait créer des copies en conflit au réveil.
2. **Un délai de grâce** de 25 secondes après les écritures, pour laisser OneDrive téléverser, puis les 60 secondes du
   compte à rebours. Avant d'éteindre, OneDrive est revérifié : arrêté pendant le rangement, il refuse encore l'arrêt.

Si une étape échoue (sauf les courriels de chantier, qui avertissent seulement), **l'arrêt est refusé**, et le travail
déjà fait reste écrit.

## 4. Le message final — puis l'arrêt

Avant de lancer `--fermer`, dire en quelques lignes : ce qui a été consigné, ce qui a été mis à jour, ce qui reste
ouvert pour demain. Puis annoncer l'arrêt et **rappeler `shutdown /a`**, qui l'annule pendant les 60 secondes.
`--fermer` seulement sur le « quitte » ou le « fin » de la personne du poste ; au Serveur local, `ranger` sans lui.

⚠️ **Ne jamais lancer `--fermer` sans avoir fait l'étape 1.** Éteindre sans avoir consigné la séance perd le seul récit
de la journée : la base et le calendrier survivent, mais ce qui a été décidé et ce qui attend, non.

$ARGUMENTS
