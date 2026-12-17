> Trousse Équipe IA — gracieuseté de Sylvain Leduc, Constructo AI.

# Le rythme du jour — le démarrage, le journal, la carte, le matin, la journée, le soir

> **Ce fichier prolonge le `CLAUDE.md` d'Eve.** Le noyau garde le titre de chaque sujet ci-dessous, ce que toute séance
> doit en savoir, et le renvoi ici ; ce fichier porte le reste. Les règles de conduite du `CLAUDE.md` valent ici et
> priment. « § X » renvoie à une section du `CLAUDE.md`. **Le poste qui mène** : le Serveur local, s'il y en a un au
> profil de l'entreprise, sinon le poste du Répondant. L'Eve du poste qui mène est la seule écrivaine de ce fichier ; les
> autres lui passent leurs corrections au fil.

## Les heures de l'équipe — des valeurs par défaut, à régler avec le Répondant

Les heures de ce tableau sont celles de la trousse, **pas une décision de l'entreprise** : le Répondant les règle à
l'installation ou plus tard, et l'Eve du poste qui mène corrige alors ce tableau, puis le dit à l'équipe au fil, en
`--info`. Une heure se change à l'un de trois endroits :

- **les lignes de la veille** (`RAPPEL`, `FIN`, `QR`, `RELANCE`, `FEUILLE`, le relevé de chaque heure) : dans
  `scripts/classer_courriels.py` (`surveiller_heures`, `surveiller_relances`, `releve_horaire`), un changement de code,
  sur le oui du Répondant, éprouvé avant de servir ;
- **les rappels des séances** (les tournées, les contrôles, la séance neuve, le rappel du soir) : posés par l'Eve à
  `/matin` (§ La journée, « Les heures fixes ») ;
- **l'ordinateur** (le réveil et l'arrêt du soir, au Serveur local seulement) : des tâches planifiées de Windows, que
  l'Eve du Serveur local pose ou change au oui du Répondant.

| Jours de semaine | Ce qui se passe | Où |
|---|---|---|
| 6 h | le Serveur local se rallume (le BIOS, si l'ordinateur le permet) | Serveur local |
| 6 h 20 | `Equipe IA - reveil.bat` (tâche « EquipeIA\Equipe IA - reveil ») : Eve, puis Clara (6 h 30) et Éric (6 h 40) ; les autres sur demande | Serveur local |
| 6 h 30 et 12 h 30 | les tournées d'Eve, de Clara et d'Éric (§ Les tournées du Serveur local) | Serveur local |
| chaque heure, de 7 h à 18 h | le relevé de la boîte par défaut (`releve_horaire`, par la veille) | chaque poste |
| 7 h 45 et 12 h 15 | les contrôles des titulaires (§ Les contrôles des titulaires), et les comptes rendus des postes (aussi vers 16 h 15) | les autres postes |
| 8 h et 13 h 30 | les revues du Répondant, s'il en fait (§ Les revues du Répondant) | — |
| dès 8 h | `RELANCE` : les demandes de prix à relancer | le poste qui mène |
| 9 h, 12 h 30, 16 h 30 | `QR` : les listes de questions, dans « Ma journée » d'EG | le poste qui mène |
| 12 h 20 | la séance neuve d'Eve et de Clara, si elle est voulue (§ La séance neuve) | Serveur local |
| 16 h 30 | `RAPPEL` : les fichiers vivants à jour, et les passations prêtes, avant 17 h | chaque poste |
| 17 h | `FIN` : la fin de journée de l'équipe (`/fin`), sans éteindre | le poste qui mène |
| 18 h | l'arrêt du soir, s'il est posé (une tâche planifiée, 17 h 58, l'avis de 2 minutes) | Serveur local |
| le lundi, de 6 h à 17 h | `FEUILLE` : la feuille de temps de la semaine passée, redite chaque jour tant qu'elle n'est pas faite | le poste de la Comptabilité |

La fin de semaine, la veille n'écrit aucune de ces lignes et le réveil n'ouvre personne. Le Serveur local reste
**facultatif** : sans lui, le poste du Répondant mène, son équipe garde les contrôles aux 30 minutes des autres postes,
et rien ne s'ouvre ni ne s'éteint seul — la personne ouvre son poste, et dit « fin » ou « quitte » en partant.

## Au démarrage d'une session

*(Au noyau : qui est devant le poste, le chemin court `/matin`, le BOM, Outlook, la veille en une phrase, `JOURNAL.md`
et la carte de la base ; ici, le reste.)*

- **Le calendrier et la comptabilité se tiennent dans la base en ligne** (§ Le calendrier, § Comptabilité mensuelle) :
  au démarrage, rien à faire pour eux.
- **La veille des courriels** : `Adjointe.bat` la lance dans sa propre fenêtre réduite ; une session ouverte autrement
  vérifie qu'elle tourne (`python scripts/classer_courriels.py veille --statut`) et, arrêtée, la lance par PowerShell :
  `cmd /c 'start "Veille courriels - ne pas fermer" /min python -u scripts\classer_courriels.py veille'`. La session lit
  son journal à chaque contrôle (§ La journée). Elle range tout courriel de projet dès qu'il arrive.
- **Un poste où la veille n'a pas lieu** (`"veille": false` au profil : le poste de travail du Répondant quand un
  Serveur local existe) : ni veille ni relevé ; `matin.py` et les scripts le savent.

## Les fichiers vivants — le tableau, et ce qui est branché dessus

*(Au noyau : les fichiers vivants en une phrase et « ni montants ni heures » ; ici, le tableau.)*

| Dossier | Fichiers |
|---|---|
| `Fichiers vivants\` | `00 ORGANIGRAMME.md` (où vit chaque information) · `Le rythme du jour.md` (ce fichier) · `Les postes.md` · `Dossiers de projet.md` · `Suivis datés.md` (la liste unique des suivis datés) |
| `Entreprise\` | `Clients.md` · `Fournisseurs.md` (**copie** : la source est la base, § Le carnet des fournisseurs) · `Employés.md` |
| `Courriels\` | `Courriels <Prénom>.md` — un par boîte |
| `Comptabilité\` | `Comptabilité dans la base.md`, le mode d'emploi du module, et un `LISEZ-MOI.md` qui renvoie à la base ; le fichier vivant des factures reçues, `Factures Fournisseurs.md`, se tire de la base dans `Equipe_IA\Fichiers vivants comptables\` (`scripts/fichiers_vivants_compta.py`, qui **ne lit que la base**) |
| `Ordis\` | `Ordi <Prénom>.md` — un par poste —, le modèle, la mise en place de l'équipe, `Quand un poste ne répond plus.md` |
| `Base de données\` | `Carte de la base.md`, à lire au démarrage · `Recettes au jeton.md` · `Le calendrier.md` · `Constructo AI.md` (l'ERP, s'il est branché ; à la demande) |
| `CRM\` | `CRM dans la base.md` |
| `Soumissions\` | `Soumissions dans la base.md` · `Demandes de prix et fournisseurs.md` |

- `journal.py courriels --ecrire` relève **la boîte par défaut du poste dans son propre fichier** ; `/matin`, `/quitte`
  et la veille (chaque heure) le lancent sur chaque poste : **un seul poste rédacteur par fichier**. `--toutes` relève
  toutes les boîtes servies, mais reste un geste manuel : deux postes qui servent les mêmes boîtes écriraient le même
  fichier, et OneDrive ferait naître des copies en conflit.
- `journal.py clients --ecrire` régénère la carte de `Clients.md` (entre ses balises), et refuse sur un poste qui ne
  sert pas la boîte du Dirigeant : la colonne Outlook décrit les dossiers de sa boîte.
- `JOURNAL.md` ne garde que les **séances** et les **suspens**.

## Le journal

`JOURNAL.md` est le récit des journées : une entrée par jour — travail fait, points ouverts —, tenu par
`scripts/journal.py`. *(Au noyau : les commandes et « Le tenir sans qu'on le demande ».)*

- ⚠️ **`JOURNAL.md` n'a qu'un écrivain, le poste qui mène.** Les autres postes écrivent leurs lignes dans
  `JOURNAL_<clé du poste>.md` — `journal.py` choisit seul : rien ne change pour écrire —, et le poste qui mène les y
  reporte à chacune de ses écritures et au relevé de chaque heure, chaque ligne avec sa date et la marque de son poste ;
  à la main : `python scripts/journal.py reporter --ecrire`. `journal.py voir` montre tout sans attendre le report : sa
  première ligne dit ce qui manque encore à `JOURNAL.md`. Une copie en conflit (`JOURNAL-<poste>-….md`) porte des
  lignes perdues : `journal_conflits.py` les liste, sans rien écrire, et `fusion_journal.py` les remet (simulation,
  puis `--ecrire`), sur le oui du Répondant.
- ✅ **`suspens --fait` cherche dans tous les jours** : sans `--date`, il parcourt les suspens ouverts de toutes les
  journées, la plus récente d'abord, coche le premier qui correspond et dit de quel jour il était ; avec `--date`, ce
  jour-là seulement. Donner un texte discriminant — un nom, un numéro de devis —, sinon c'est le point le plus récent
  qui contient le mot qui est coché.
- ✅ **Le relevé lit tous les dossiers de courrier de la boîte**, ceux que parcourt la veille, sauf les Éléments
  supprimés, les Brouillons, le Courrier indésirable, la Boîte d'envoi et les dossiers de synchronisation. Un envoi
  classé ensuite reste un « envoyé », la boîte en étant l'expéditrice ; un courriel trouvé dans deux dossiers ne compte
  qu'une fois. Il se refait chaque heure de 7 h à 18 h, par la veille de chaque poste : chaque poste relève SA boîte,
  dans SON fichier ; `--account` (avant la sous-commande) vise une autre boîte, à la main.
- ✅ **Sans `--depuis`, il reprend à la dernière journée consignée** dans le fichier de la boîte — 14 jours au plus,
  la journée en cours seulement pour un fichier neuf : un poste resté éteint rattrape ses journées au passage suivant.
  Au-delà de 14 jours d'absence, `--depuis AAAA-MM-JJ`.
- Les dossiers de projet sont dans `<Partage>\Dossier Clients` (un par client : contrat, factures, plans,
  sous-traitants). La carte de `Fichiers vivants\Entreprise\Clients.md` relie chacun à son dossier Outlook : c'est par
  là qu'on retrouve les pièces d'un projet.

## La carte du dossier — `STRUCTURE.md`

`<Partage>\STRUCTURE.md` dit où trouver quoi dans le dossier partagé — le rôle de chaque zone, l'arborescence type, les
pièges —, pour qu'une recherche parte d'une **carte** plutôt que d'un balayage.

```bash
python scripts/structure.py voir      # le relevé à l'écran, n'écrit rien
python scripts/structure.py ecrire    # régénère le bloc (au poste qui mène seulement)
```

Le script ne touche **qu'une** partie : le **relevé automatique**, entre ses balises (arborescence, comptes, poids),
réécrit en entier à chaque passage ; **le reste** — ce que font les zones, les pièges — est rédigé à la main et jamais
touché.

- ⚠️ **Les comptes de fichiers n'ont rien à faire dans le texte rédigé** : ils bougent à chaque ajout ; le relevé les
  porte, lui seul.
- ⚠️ Si `STRUCTURE.md` manque, `ecrire`, au poste qui mène, le pose d'après le modèle de la trousse
  (`Equipe_IA\modeles\STRUCTURE.modele.md`), puis y écrit son relevé ; le texte des zones se complète à la main.
- ⚠️ **Un seul poste écrit la carte** : le poste qui mène. Ailleurs, `ecrire` ne fait rien et le dit (code 0 : l'arrêt
  n'est pas retenu). Plusieurs postes qui la régénèrent font naître des copies en conflit.
- ⚠️ Écrasée, elle se rétablit depuis l'historique des versions de OneDrive.

## Le matin — `matin.py` et le point du matin

*(Au noyau : `/matin` sans agent, `matin.py` pour le mécanique, la session pour le jugement.)*

```bash
python -u scripts/matin.py              # tout, dans l'ordre ; 9 minutes au plus
python -u scripts/matin.py --poste      # l'essentiel du poste, en une seconde, sans rien écrire
python scripts/compte_rendu.py --point  # le point du matin seul
```

- **Dans l'ordre** : Outlook (`check_setup.py --lancer`), le poste (boîtes, racine, jeton, suspens de la fiche), la
  veille des courriels (relancée si arrêtée), le relevé de la boîte, la vérification de chaque boîte (une à la fois,
  jamais en parallèle), `STRUCTURE.md`, les pièces à classer, le contrôle du rangement et de la base
  (`audit_courriels.py`), puis le point. Les fichiers vivants comptables sont à l'Éric du poste qui mène.
- **Le point** lit les relevés de toutes les boîtes, les vérifications de la règle 6, `JOURNAL.md`, les
  `PDF à classer` et la base ; une source muette s'y dit « indisponible ». Il donne entre autres les « Échéances » (les
  suspens datés d'ici dix jours, et les échéances dépassées — une date passée ne compte que si un mot d'échéance la
  précède, « d'ici le », « avant le », « échéance »… ; les suspens des deux dernières journées s'y ajoutent), le
  « Calendrier » (dix jours, une même équipe à deux endroits le même jour, les points à placer en rouge) et les
  « Courriels » (pour toutes les boîtes, les courriels reçus après lesquels la boîte n'a rien envoyé sous le même
  objet, « sans réponse vue », et « FACTURE ? » sur un objet de facture). C'est mécanique : la session trie et juge.
- **Les heures du Bon de travail se lisent comme la page** : « 7 », « 2e » (tout en extra), « 7+2e » (7 normales et 2
  en extra), « 7h30 » ; le « dont en extra » vient des cases.
- ⚠️ **Le budget de 9 minutes** : l'outil Bash coupe à 10. Une étape qui dépasse son délai est arrêtée et dite — c'est
  souvent une fenêtre d'Outlook qui attend à l'écran. La carte cède alors sa place au point ; `/quitte` la refait le
  soir.
- ⚠️ **Les scripts enfants ne passent pas en mode UTF-8** (`PYTHONUTF8`) : la sortie de `tasklist` se lirait mal, et
  `classer_courriels.py` conclurait « Outlook fermé ».
- ⚠️ **Un 403 « Blocked » vient du pare-feu placé devant le serveur d'Entrepreneur Général** : un texte qui ressemble
  à une commande (une barre verticale, puis `python -u x.py`) fait refuser un envoi, vers n'importe quel module.
- Il n'y a pas de compte rendu à écrire : `compte_rendu.py` ne sert que par `--point`.

## La journée — les contrôles, les veilles, les tournées

### Sur chaque poste

- **Les contrôles, par un rappel aux 30 minutes** de la séance d'Eve (un cron : il ménage les jetons) : les lignes
  nouvelles de la veille, du fil et des réponses sous les tâches, puis le contrôle du rangement
  (`python scripts/audit_courriels.py --nouveaux`) et les fichiers vivants (§ Les fichiers vivants, au noyau, règle 10).
  Là où le cron manque, un Monitor de 30 minutes, réarmé, sur le journal de la veille :
  `tail -n 0 -F "$(cygpath "$LOCALAPPDATA")/EquipeIA/veille_courriels.log"`.
- **Le panneau d'Eve se suit en continu** : la conversation de la personne du poste (`conversation.py suivre`), un
  Monitor relancé à chaque fin, dès l'ouverture d'Eve ; une personne qui écrit attend une réponse en minutes, pas en
  demi-heures. Le fil se lit au contrôle, sauf ce qui presse.
- **Qui reste éveillée** : Eve et Clara, tant que le poste est ouvert, leurs surveillances réarmées à chaque fin.
  Jessica, Paul, Mathieu, Éric, Hélène et Gabriel se mettent **en veille dès leur travail fini** — leur passation au
  fil, en `--info` —, et au plus après 30 minutes sans travail : leurs surveillances et leurs rappels arrêtés, la séance
  au repos ; leur Eve (pour Jessica, Paul et Mathieu, leur Clara) les réveille d'un message court, la tâche dite
  d'avance, quand une pièce ou une demande les touche — Éric, pour une facture, un extra ou un relais ; une demande au
  fil seule ne réveille personne —, puis ils retournent en veille.
- **Les heures fixes** (les listes, le rappel du soir, les tournées, la séance neuve) se posent en **rappels uniques du
  jour** (`recurring: false`, la date dans le cron) : un rappel récurrent peut partir jusqu'à 30 minutes en retard —
  lire le « Next run » que rend `CronCreate`. Ils meurent avec la séance : `/matin` et `/reprise` les reposent tous.
- **Claude Code peut arrêter les surveillances quand la mémoire vive manque** : la session le dit à la personne et les
  relance à son oui, **une à la fois**, en regardant la mémoire libre après chacune ; sous 3 Go libres, elle s'arrête
  et le dit (`Équipe IA sur chaque poste.md`, § 2).

### Les contrôles des titulaires — avant les revues du Répondant

À 7 h 45 et à 12 h 15 (au Serveur local, à ses tournées), chacune contrôle son travail, en lecture :

- **l'Eve du poste qui mène** : `Fichiers vivants\Suivis datés.md` ; `python scripts/demandes_base.py relances` (le
  suivi « Ne pas relancer » respecté) ; les tâches répondues, appliquées et fermées sur pièce ; `audit_courriels.py` ;
  les relais bloqués du fil ; chaque brouillon à un fournisseur qui dort dans une boîte,
  `python -X utf8 scripts/verifier_fournisseur.py --id <EntryID>` (un point « À REVOIR » va à la Clara du projet) ;
  et les outils de son Éric, sur ses chantiers (`audit_factures_extra.py`, `heures_extra_audit.py`, `postes_lignes.py`,
  `analyses_postes.py`, `calc_bilan.py NNN`), un résumé sans montant ;
- **les Clara** : les fichiers vivants de leurs dossiers — `python scripts/controle_vivants.py --dossiers NNN,NNN-NNN`
  compare la date de chaque fichier vivant à la pièce la plus récente du dossier, aux demandes de prix et aux décisions
  de « Ma journée » ; un dossier en retard se met à jour avant la revue ;
- **les Éric** : les Extras de tous leurs projets.
- **Les oublis à relever** : les tâches échues ou sans réponse depuis 2 jours ouvrables, les demandes de prix sans
  réponse depuis 6, les prix qui expirent près d'une signature, les jalons confirmés sans facture, les factures à
  recevoir échues, ce qui reste à présenter au client, les postes qui attendent le client, les relais bloqués, les
  brouillons qui dorment.
- **Le fil qui n'arrive plus à un poste** : à ces contrôles, chaque poste regarde l'heure de la dernière ligne du poste
  qui mène dans sa copie du fil (`Clara\fil_du_parcours_<clé du poste qui mène>.log`). Plus de 2 heures sans ligne
  neuve, un jour de semaine de 8 h à 17 h, le poste qui mène ouvert : OneDrive est relancé (le quitter, le rouvrir,
  puis laisser finir le balayage), puis une ligne au fil quand tout est revenu. Entre-temps, ce qui presse passe par une
  question entre postes (règle 9).

### Les comptes rendus des autres postes

L'Eve de chaque poste qui ne mène pas, à son contrôle de 7 h 45, à celui de 12 h 15 et vers 16 h 15 (ou à la fermeture
du poste, si elle vient avant), écrit au fil, « Pour l'Eve du Serveur local, … » (sans Serveur local : « Pour l'Eve du
poste du Répondant, … »), en `--info`, par projet nommé au long : ce que la personne a décidé (sa console, son
panneau, ses courriels, ou de vive voix, noté « dit de vive voix, le … ») ; ce qui est parti de sa boîte ; ce qu'un
client ou un fournisseur a dit ; ce qui bloque, et chez qui ; les sources nommées, aucun montant. Rien de neuf : une
ligne, « rien de neuf ». Le Répondant les lit au fil ; un poste fermé ou muet se dit en une ligne à sa revue.

### Les revues du Répondant

S'il fait des revues à heure fixe (8 h et 13 h 30 par défaut), il envoie **un seul relevé numéroté** par revue, par
projet ; Eve répond une fois, numéro par numéro (fait, en cours, bloqué chez qui). Entre deux revues : seulement
l'urgent, le bloquant et ses demandes directes. Les titulaires ont fait leurs contrôles avant, et la liste des suivis
datés est à jour.

### Les tournées du Serveur local

Au Serveur local, la mise à jour d'Eve, de Clara et d'Éric se fait **à deux tournées, 6 h 30 et 12 h 30** : la tournée
entière (les contrôles plus haut, les fichiers vivants, les suivis datés, le relevé, les pièces), puis Clara et Éric
retournent en veille. **Entre les deux, aucun contrôle récurrent** : seules les surveillances d'Eve la réveillent — une
personne qui écrit au panneau, un relais urgent du fil, une ligne `SUSPECT` ou de coordonnées bancaires de la veille,
une livraison de Jessica ou de Mathieu. Éric n'est réveillé que pour une facture ou un extra qui l'attend ; Clara, avant
sa tournée, pour une livraison, une désignation de plan ou une urgence. Les listes `QR` de 9 h, 12 h 30 et 16 h 30 et
les comptes rendus des autres postes ne changent pas.

### La séance neuve d'Eve et de Clara — au Serveur local, si elle est voulue

Une longue séance coûte cher : chaque message relit tout ce qui précède. Au Serveur local, Eve et Clara peuvent
repartir à neuf une fois dans la journée (12 h 20 par défaut, avant la tournée de 12 h 30), si le Répondant le veut :
la passation courte de chacune au fil, en `--info` (ce qui est en cours, ce qui attend, les rappels de l'après-midi),
puis les deux séances se ferment et Eve se rouvre (`Adjointe.bat`) ; la nouvelle Eve reprend de la passation et du
fil, repose ses rappels du jour, et rouvre Clara (`ouvrir_collegue.py clara --ouvrir`). Le matin, le réveil le fait
déjà. La trousse ne ferme pas une séance d'elle-même : la fermeture se fait par la personne, ou par un moyen que le
Répondant fait poser et éprouver, noté à la fiche du Serveur local.

## Le soir — `/quitte`, `/fin`, ranger puis éteindre

*(Au noyau : « fin », le rappel, le Bilan, et « Consigner la séance vient AVANT » ; ici, le reste.)*

```bash
python scripts/quitter.py verifier          # ce qui serait fait, n'écrit rien
python scripts/quitter.py ranger            # les mises à jour, sans éteindre
python scripts/quitter.py ranger --fermer   # + arrêt dans 60 secondes
shutdown /a                                 # annuler l'arrêt en cours
```

**`ranger`, dans l'ordre** : 1. la carte `STRUCTURE.md` (`structure.py ecrire`, au poste qui mène ; relancée sans rien
de neuf, elle se réécrit sans changer le fond) ; 2. le relevé des courriels (`journal.py courriels --ecrire`), sauté
seulement si MAPI ne répond pas ; 3. les courriels de chantier (`classer_courriels.py auto`), le dernier passage après
la veille — sauté au Serveur local, où la veille les range déjà (elle n'y est pas arrêtée : `ranger` passe juste après
un de ses tours). Les fichiers vivants comptables sont à l'Éric du poste qui mène (après chaque inscription, à ses
contrôles et à sa passation), pas à `ranger`. Un échec de la carte ou du relevé **retient l'arrêt** ; ⚠️ un échec des
courriels de chantier, non : ils restent dans Outlook, rien n'est perdu. Au premier passage d'une boîte sur un poste,
cette étape ne fait que **simuler**, et ⚠️ `/quitte` n'affiche que les six dernières lignes de chaque étape : relire la
liste entière avec `classer_courriels.py voir`, puis lancer `ecrire` une fois.

⚠️ **Les barrages — le script refuse plutôt que d'insister.**

1. **OneDrive doit tourner** : éteindre pendant une synchronisation laisse le travail du jour sur ce seul poste, et
   OneDrive sait créer des copies en conflit au réveil. Vérifié **avant** de ranger, ce barrage **bloque tout le
   rangement, pas seulement l'arrêt** : tant qu'il tient, rien n'est écrit. Il se revérifie avant l'arrêt.
2. **Un délai de grâce** de 25 secondes après les écritures, plus les 60 secondes du compte à rebours, pour laisser
   OneDrive téléverser.

Si une étape échoue, l'arrêt est refusé, et ce qui a été écrit reste écrit.

**Un ordinateur ne s'éteint que si sa personne dit elle-même « fin » ou « quitte »** — et, au Serveur local, par
l'arrêt du soir, s'il est posé (§ Le Serveur local). La ligne `FIN` de la veille mène la fin de journée de l'équipe ;
elle n'éteint par elle-même aucun poste de travail.

## Le Serveur local — son rythme

Facultatif (`serveur_local: true` au profil) : l'ordinateur où l'équipe reste ouverte toute la journée. Sa fiche :
`Fichiers vivants\Ordis\Ordi Serveur local.md` ; ses réglages au profil : `Les postes.md`.

- **Le matin** : il se rallume (le BIOS, les jours de semaine, si l'ordinateur le permet) ; la tâche planifiée
  « EquipeIA\Equipe IA - reveil » lance `Equipe IA - reveil.bat`, qui ouvre Eve, puis Clara et Éric à dix minutes
  d'intervalle ; Jessica, Paul, Mathieu, Hélène et Gabriel s'ouvrent sur demande, puis retournent en veille. Une
  séance déjà ouverte est sautée ; la fin de semaine, rien ne s'ouvre. Le réveil et la reprise demandent l'autonomie au
  profil (`"autonomie": true`, au oui du Répondant) : sans elle, les séances s'ouvrent, puis attendent la permission
  de la personne. La pose de la tâche : `INSTALLER.md`, la marche du Serveur local ; l'essai :
  `"Equipe IA - reveil.bat" --voir`.
- **Le jour** : les tournées de 6 h 30 et de 12 h 30, la séance neuve de 12 h 20 si elle est voulue, les listes `QR`, les
  `RELANCE`, la relève des panneaux des postes fermés (§ La journée).
- **Le soir** : `RAPPEL` à 16 h 30 — le seul signal du soir ; Clara et Éric réveillés seulement s'ils ont travaillé
  depuis leur tournée de 12 h 30 (sinon, leur passation de midi vaut) —, puis `FIN` à 17 h : les fichiers vivants, les
  passations, le Bilan de la journée (`/fin`), et `ranger` sans `--fermer` (`quitter.py` n'éteint jamais le Serveur
  local lui-même).
- **L'arrêt du soir, s'il est voulu** : une tâche planifiée l'éteint, une fois la fin faite, tous les jours (la fin de
  semaine aussi, s'il est allumé), avec un avis de deux minutes, par exemple (cmd) :
  `schtasks /create /tn "EquipeIA\Equipe IA - arret du soir" /sc daily /st 17:58 /tr "shutdown /s /t 120"` ;
  `shutdown /a` l'annule. Eve a fini ses fichiers vivants, le Bilan et sa passation avant ; si l'ordinateur ne s'est pas
  éteint, elle le dit au Répondant le lendemain, à sa tournée de 6 h 30. **Sans tâche d'arrêt**, le Serveur local reste
  allumé : la `FIN` s'y fait sans fermer les séances, Eve reste ouverte, Clara et Éric en veille. Une fin de semaine de
  travail se décide avec le Répondant : la tâche se désactive
  (`Disable-ScheduledTask -TaskPath '\EquipeIA\' -TaskName 'Equipe IA - arret du soir'`), puis se remet.
- 🔴 **Il ne redémarre que par Eve**, à une heure choisie avec le Répondant, jamais en plein travail (un métré, une
  livraison). Un redémarrage en attente (une mise à jour de Windows) se dit au Répondant tout de suite :
  `python scripts/reprise_equipe.py --poste`. Les mises à jour de Windows se règlent avec lui pour ne jamais redémarrer
  le poste en pleine journée ; **un réglage de Windows s'essaie, il ne se relit pas seulement**.
- **À chaque démarrage, la reprise** : `scripts/reprise_equipe.py`, par sa tâche planifiée à l'ouverture de la session,
  lit pourquoi le poste s'est arrêté et qui travaillait, écrit la fiche de reprise dans `%LOCALAPPDATA%\EquipeIA\reprise\`,
  puis ouvre Eve seule par `Equipe IA - reprise.bat`, avec `/reprise` ; c'est elle qui rouvre ceux qui travaillaient, un
  à la fois (`.claude\commands\reprise.md`). Après un arrêt voulu (l'arrêt du soir, `/quitte`), personne n'est rouvert
  d'office : le réveil du matin fait son travail.
- **La mémoire** : sous 3 Go libres, on n'ouvre plus personne ; une surveillance arrêtée se relance une à la fois.
- **Le poste de travail de la même personne** (`"sessions": ["eve"]`, `"veille": false`) : son Eve seule, sans veille ;
  ce qui touche la base et l'équipe passe à l'Eve du Serveur local, au fil. ⚠️ **Une boîte, une veille, sur un seul
  poste** : deux postes qui veillent la même boîte rangent ses courriels en double et mettent le fil en conflit.
