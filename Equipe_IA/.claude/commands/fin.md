---
description: « fin » — toute l'équipe du poste met à jour ses fichiers vivants et écrit sa passation, puis l'ordinateur s'éteint (au poste qui mène, la FIN de la veille ; au Serveur local, l'arrêt du soir s'il est posé)
---

> Trousse Équipe IA — gracieuseté de Sylvain Leduc, Constructo AI. L'auteur de la trousse n'est pas l'entreprise que l'équipe sert : son
> nom, ses personnes et ses postes se lisent dans `profil_entreprise.json`, et nulle part ailleurs.

> ⚠️ **Cette commande est celle d'Eve (l'Adjointe), dont le dossier de travail est `Equipe_IA` lui-même.** Si ton
> dossier de travail est un sous-dossier (Clara, Dessinateur, Ingenieur, Estimateur, Eric, Avocat, Notaire…), tu n'es pas
> Eve : ne rien faire, et le dire.

Quand la personne du poste écrit « fin » (ou `/fin`) dans la séance de l'Adjointe, qu'une collègue du poste relaie
son « fin », **ou que la veille écrit la ligne `FIN`** (chaque jour de semaine, au poste qui mène seulement : le
Serveur local, sinon le poste du Répondant ; 17 h par défaut, `Fichiers vivants\Le rythme du jour.md`), l'Adjointe
(Eve) mène la fin de journée de toute l'équipe du poste : chacune met à jour ses fichiers vivants et écrit sa
passation, puis le Bilan, puis l'arrêt. C'est `/quitte` (`.claude/commands/quitte.md`), avec l'équipe autour.

## Qui s'éteint, et comment

- **Un poste de travail** ne s'éteint que si sa personne a dit elle-même « fin » ou « quitte » : alors `ranger --fermer`
  (§ 4). La ligne `FIN` n'éteint par elle-même aucun poste de travail : sur elle, l'Adjointe mène la fin de journée de
  l'équipe, sans attendre le Répondant, puis `ranger` sans `--fermer`.
- **Le Serveur local** : la fin s'y fait à la `FIN`, sans éteindre ni fermer les séances — les § 1 à 3 et le Bilan du
  § 4 ; au `RAPPEL`, Clara et Éric ne sont réveillés que s'ils ont travaillé depuis leur tournée de 12 h 30 (sinon,
  leur passation de midi vaut). À l'étape 2 du § 4, ni `conversation.py fermer`, ni l'arrêt de la veille ou des
  surveillances : `ranger` y saute les courriels de chantier, que la veille range déjà, et passe juste après un de ses
  tours, sans `--fermer` (`quitter.py` n'éteint jamais le Serveur local) ; Eve reste ouverte, Clara et Éric en veille.
  **Avec un arrêt du soir posé** (une tâche planifiée, 17 h 58 par défaut, l'avis de deux minutes), c'est la tâche qui
  éteint, une fois la fin faite, tous les jours — la fin de semaine aussi s'il est allumé ; si l'ordinateur ne s'est pas
  éteint, je le dis au Répondant le lendemain, à la tournée de 6 h 30. **Sans lui**, la nuit, ce qui demande une
  personne attend sa liste du matin, et aucune collègue n'est réveillée sauf une urgence.
- **Le poste de travail du Répondant**, quand un Serveur local existe, garde la fin ordinaire (son Eve seule), quand il
  dit « fin » dans sa console.

**Quand la personne garde le poste ouvert** :
- l'heure de la fin vient d'Eve, ou d'un signal convenu ;
- chacune a sa passation prête 10 minutes avant ;
- au départ de la dernière personne, on lance `/fin` ; à défaut, chaque séance écrit sa passation au fil à son dernier
  rappel du soir ;
- Eve ne laisse jamais une question ouverte à l'écran en fin de journée : elle bloquerait sa séance jusqu'à la réponse,
  toute la nuit s'il le faut.

## 1. Prévenir l'équipe du poste — tout de suite

**La FIN de la veille, au poste qui mène** : aucun message de plus. Le `RAPPEL` a été le seul signal du soir ; après
lui, chacune a mis ses fichiers vivants à jour et écrit sa passation au fil, en `--info` : elle vaut « prête ». Qui l'a
écrite : les lignes `INFO` du journal du fil de ce poste depuis le `RAPPEL`, une par collègue (pas `fil.py voir`, qui
cache ce qui précède la dernière ligne d'Eve). À une session ouverte dont elle manque, un seul message court
(`ListAgents`, puis `SendMessage`).

**Une FIN demandée par la personne en cours de journée** (sans `RAPPEL` avant) : `ListAgents`, puis un message à chacune
des autres sessions ouvertes **sur ce poste** (Clara, Jessica, Paul, Mathieu, Éric, Hélène, Gabriel ; jamais celles d'un
autre poste) :

> FIN demandée par <prénom>. Mets à jour tes fichiers vivants, puis écris ta passation au fil, en `--info` : elle vaut
> « prête ». L'ordinateur s'éteint quand toutes l'ont écrite, ou dans 15 minutes au plus.

(Au Serveur local sans arrêt du soir, la dernière phrase devient : « L'ordinateur reste allumé. »)

Si la personne l'a dit à une collègue, celle-ci m'en prévient, et je fais la même chose.

## 2. Ma propre fin — pendant que les autres font la leur

Le `/quitte` complet, **sauf l'arrêt** :
- consigner la séance (`journal.py seance` et `suspens`, et le journal des gestes du poste,
  `Clara\journal_autonomie_<clé du poste>.md`) ;
- mes fichiers vivants : au poste qui mène, la Carte de la base, les modes d'emploi touchés (CRM, Soumissions), les
  suivis datés ; ailleurs, ces corrections passent au fil à son Eve ; le relevé (`journal.py courriels --ecrire`) ; les
  fichiers vivants comptables sont à l'Éric du poste qui mène ;
- classer les pièces de `PDF à classer` (une facture reçue ou émise : le relais à Éric, qui la classe et l'inscrit), le
  `Scan\` (au poste qui mène seulement : Éric, et l'Eve pour ce qui n'est pas une facture), trancher les courriels « à
  confirmer » ;
- au poste qui mène, le contrôle de cohérence : `python scripts/coherence.py --resume`, en lecture seule, sans jeton ;
  sa ligne « COHÉRENCE : n écart(s), m décision(s) à voir » entre dans la passation, et le rapport se lit au `/matin`
  suivant ;
- la passation au fil, en `--info` : ce qui reste ouvert, pour qui, et ce qui attend le Répondant ; hors du poste qui
  mène, elle commence par « Pour l'Eve du Serveur local, … » (sans Serveur local : « Pour l'Eve du poste du
  Répondant, … ») — les autres postes lui rendent compte.

## 3. Attendre les passations

Quinze minutes au plus (depuis la `FIN`, ou depuis le message de l'étape 1). Une session fermée ne compte pas. Une
session qui n'a pas écrit sa passation se nomme dans le Bilan : elle reprendra de ses fichiers à sa prochaine séance.

## 4. Éteindre

1. **TOUJOURS, le résumé numéroté de la journée, au « Bilan de la journée » du Tableau de bord d'EG, jamais par
   courriel** : un journal quotidien, par date, pour tous les postes, que les personnes peuvent consulter le soir.
   - Le contenu, signé Eve : tout ce que l'Adjointe a fait, un geste par numéro, tiré de `JOURNAL.md` (Séance ; au
     poste qui mène, sans les lignes reportées des autres postes ; ailleurs, de `JOURNAL_<clé du poste>.md`) et du
     journal des gestes du poste.
   - Puis ce que chacune de l'équipe a mis à jour, ce qui reste ouvert pour demain, et les erreurs de la journée avec
     leur cause.
   - Sans montant d'employé ni heure de feuille de temps.
   - Il s'écrit au jeton : `POST /qr/api/bilans` `{poste, texte, auteur}`, en ajout seul (Carte de la base, § 2 bis).
     Un bilan déjà posé ce jour-là pour le poste ne se double pas.
   - Relu dans la page avant d'éteindre. Aucun courriel.
2. Dire au panneau de la conversation qu'Eve ferme (`python scripts/conversation.py fermer`, sur chaque poste qui
   s'éteint : la présence de la personne du poste). Arrêter la veille du poste (le processus `classer_courriels.py
   veille`, sa fenêtre « Veille courriels ») et les Monitors de la séance (TaskStop) : un tour de veille ne doit pas
   croiser `ranger` (au Serveur local, la veille reste : § « Qui s'éteint, et comment »). La veille, en PowerShell, puis
   `python scripts\classer_courriels.py veille --statut`, qui ne doit plus la voir :
   `Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object { $_.CommandLine -like '*classer_courriels.py*veille*' -and $_.CommandLine -notlike '*--statut*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }`
3. **Laisser OneDrive téléverser** : deux minutes au moins après la dernière écriture de l'équipe (la dernière
   passation). Sinon, les autres postes ne verront nos fichiers qu'au redémarrage de celui-ci.
4. `python scripts/quitter.py ranger --fermer` : les barrages de `/quitte` valent (OneDrive qui tourne, le délai de
   grâce de 25 secondes). L'arrêt est différé de 60 secondes (`shutdown /s /t 60`) ; rappeler `shutdown /a`, qui
   l'annule. Si un barrage refuse l'arrêt, le dire : rien ne s'éteint. Sur la ligne `FIN` d'un poste de travail, et au
   Serveur local : `ranger` sans `--fermer` (§ « Qui s'éteint, et comment »).

⚠️ **Seule l'Adjointe éteint, et seulement le poste où la personne a dit elle-même « fin »** ; au Serveur local, la
tâche de l'arrêt du soir. Jamais d'arrêt avant l'étape 2 : la séance non consignée serait perdue.

$ARGUMENTS
