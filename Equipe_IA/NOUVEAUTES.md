# Les nouveautés de la version R261216

> Trousse Équipe IA — gracieuseté de Sylvain Leduc, Constructo AI.

Ce qui a changé depuis la trousse précédente (novembre 2026). Pour une installation neuve, lire `INSTALLER.md` ou le
manuel d'installation ; pour mettre à jour une trousse déjà installée, voir la fin de ce fichier.

## L'équipe passe de cinq à huit

| Qui | Nouveau ? | Quand il s'ouvre |
|---|---|---|
| **Eve**, l'Adjointe | — | toujours |
| **Clara**, la chargée de projet | — | avec l'équipe |
| **Jessica**, la Dessinatrice | — | avec l'équipe, là où son atelier existe |
| **Paul**, l'Ingénieur en structure | **nouveau** | sur demande |
| **Mathieu**, l'Estimateur | — | avec l'équipe, là où son atelier existe |
| **Éric**, le comptable des projets | — | avec l'équipe |
| **Hélène**, l'Avocate en droit de la construction | **nouvelle** | sur demande |
| **Gabriel**, le Notaire | **nouveau** | sur demande |

- **L'organigramme** : Eve mène ; sous elle, Clara et Éric ; sous Clara, Jessica, Paul et Mathieu (on dessine, on
  calcule, puis on fait le métré) ; et, sur demande, Hélène et Gabriel, qui relèvent d'Eve.
- **Paul** assiste Clara, Jessica et Mathieu sur la structure ; ses notes sont préliminaires, sans sceau. Un plan se
  fait à trois (Clara, Jessica, Paul), puis le métré à trois (Clara, Paul, Mathieu).
- **Hélène** (contrat d'entreprise, réclamation, hypothèque légale, litige) et **Gabriel** (terrain, vente, acte,
  hypothèque, servitude) informent et préparent le dossier ; ce qui engage se décide avec l'avocat ou le notaire de
  l'entreprise.
- Ils s'ouvrent quand la personne le demande à Eve (`python scripts/ouvrir_collegue.py ingenieur --ouvrir`, `avocat`,
  `notaire`), par leur lanceur (`Ingenieur\Ingenieur.bat`, `Avocat\Avocat.bat`, `Notaire\Notaire.bat`), ou d'office si
  le poste les nomme dans `sessions`, au profil.
- **Mathieu** est l'Estimateur jusque dans la mécanique : son dossier et son lanceur (`Estimateur\Estimateur.bat`), sa
  clé et son nom au fil (`estimateur`), son savoir (`Clara\SAVOIR_ESTIMATEUR.md`).

## Un menu d'entrée et deux manuels

- **`Menu Equipe IA.html`** — la porte d'entrée : l'équipe, l'organigramme, les étapes pour démarrer, les documents et
  les garde-fous. Ouvert par **`Menu Equipe IA.bat`**, ses boutons ouvrent Eve, l'équipe ou un membre, chacun dans sa
  fenêtre (un petit serveur sur ce poste seulement, `scripts\menu_equipe.py`). Un raccourci « Menu Équipe IA » se pose
  sur le Bureau, avec l'icône de la trousse.
- **`Manuel d'utilisation.html`** — chaque membre, ce qu'il fait et comment lui parler, les schémas logiques (l'équipe,
  le parcours d'un client, la journée type, où vit quoi), les garde-fous, le dépannage, le glossaire.
- **`Manuel d'installation.html`** — du premier poste au Serveur local, pas à pas, avec la fiche à remplir avant de
  commencer, les vérifications et le dépannage.

## L'autonomie, éteinte au départ

Par défaut, chaque session demande la permission avant un geste sensible. L'équipe ne travaille seule qu'après le oui
explicite du Répondant (`INSTALLER.md`, étape 7) : `"autonomie": true` au profil (ou au bloc d'un poste), et les
lanceurs ouvrent alors Claude Code sans demande de permission. `python scripts/entreprise.py --autonomie` dit où en est
le poste.

## Le Serveur local, en option

- **`Equipe IA - reveil.bat`** — le réveil du matin, les jours de semaine : Eve, puis Clara et Éric.
- **`Equipe IA - reprise.bat`** et **`scripts\reprise_equipe.py`** — après un redémarrage de Windows, Eve se rouvre seule
  et rouvre ceux qui travaillaient (commande `/reprise`).
- L'arrêt du soir, facultatif. Les trois tâches planifiées : `INSTALLER.md`, étape 8 bis.
- `python scripts/entreprise.py --est-serveur` et `--qui-du-serveur` ; « le poste qui mène » (le Serveur local, sinon le
  poste du Répondant) tient les fichiers communs.

## Les consignes, réorganisées et à jour

- Le `CLAUDE.md` d'Eve est allégé : il garde les règles et renvoie aux fichiers vivants — `Dossiers de projet.md`,
  `Le rythme du jour.md`, `Les postes.md`, `Suivis datés.md` — et aux modes d'emploi de la base.
- Les règles de conduite communes, mises à jour : la certitude dite au bas d'une réponse qui donne un fait ou une
  recommandation ; une erreur dite avec sa cause ; la contre-vérification d'une vérification importante ; aucun lien
  externe d'un fournisseur ouvert (le PDF joint seulement) ; l'heure lue à l'horloge ; le nom du projet, toujours. Tout
  courriel reste en brouillon, sans exception.
- `Clara\qui_fait_quoi.md` et `Clara\parcours_client.md` couvrent les huit membres.
- Éric : `Eric\Comptabilité.md` réunit les règles communes de la comptabilité ; les extras se tiennent au module Extras
  du logiciel, seul registre (le classeur des extras et `extras_vivant.py` sont retirés) ; quatre contrôles du module
  Extras (`audit_factures_extra.py`, `heures_extra_audit.py`, `calc_bilan.py` avec `postes_lignes.py`,
  `analyses_postes.py`).

## Les outils

- **Nouveaux** : `menu_equipe.py`, `reprise_equipe.py`, `raccourci_eve.py`, `coherence.py` (les vieilles règles restées
  dans les consignes), `verifier_fournisseur.py` (la vérification finale avant un envoi à un fournisseur),
  `controle_vivants.py`, `depots_base.py` (le dépôt de fichiers par un professionnel), `crm_creer.py`, `crm_plan.py`,
  `courriels_base.py`, et les contrôles d'Éric.
- **Les demandes de prix** : un courriel court (40 mots au plus), l'objet « Demande de prix — projet — volet », 37 volets
  au générateur, la signature tirée du profil.
- **Mathieu** : 33 outils dans `Estimateur\outils\`. **Jessica** : son standard de mise en plan à jour, la vérification
  des PDF et la sortie DWG (`dwg_oda.py`), un modèle de réglages pour son atelier.
- **`scripts\entreprise.py`** connaît les huit membres (`MEMBRES`, `SESSIONS_DE_BASE`, `SESSIONS_SUR_DEMANDE`).

## Deux bases, facultatives : Entrepreneur Général et Constructo AI

Une entreprise branche l'une, l'autre, les deux, ou aucune.

- Le logiciel [Entrepreneur Général](https://entrepreneur-general.ca) reste la base de données de l'équipe, pour
  l'entreprise qui veut la brancher avec le jeton d'Eve : calendrier, comptabilité, soumissions, demandes de prix,
  extras, CRM. Les routines de la trousse sont les siennes : la veille de la base, « Ma journée », les questions entre
  postes, les scripts au jeton, la carte de la base et ses recettes.
- **Nouveau : l'ERP [Constructo AI](https://app.constructoai.ca)**, par son connecteur MCP, **pour Eve seule**, en
  lecture et en écriture, à la demande : la personne le lui demande, ou une collègue au fil. Il n'est pas déclaré dans
  `.mcp.json` : le lanceur d'Eve le donne à sa seule séance, à l'adresse du profil (celle de la page « Configuration ›
  MCP » de l'ERP), sans aucune approbation à donner ; aucune autre séance ne le voit. Une écriture suit la règle des
  85 % (l'avant montré et gardé ; dessous, le oui de la personne) ; une suppression attend toujours le oui de la
  personne, pour celle-là, montrée d'abord ; jamais un envoi, un paiement, une signature ni un contrat depuis l'ERP. La
  connexion se fait une fois par poste, dans la séance d'Eve, par `/mcp` : la personne entre elle-même le courriel et
  le mot de passe de l'entreprise, jamais Eve. Le brancher : `"actif": true` au bloc `constructo_ai` du profil, puis
  `INSTALLER.md`, étape 3 bis (qui dit aussi comment le débrancher) ; `python scripts/entreprise.py --constructo-ai`
  dit où en est le profil. La règle : `CLAUDE.md`, règle 8 bis ; le mode d'emploi :
  `Fichiers vivants\Base de données\Constructo AI.md`.
- **Aucun connecteur du compte Claude** (ajouté dans claude.ai) ne se charge dans les séances de la trousse, quel que
  soit son nom : leurs réglages les coupent (`ENABLE_CLAUDEAI_MCP_SERVERS` à `false`) ; seuls servent le serveur
  d'Entrepreneur Général, au jeton d'Eve, et le connecteur de Constructo AI que donne le lanceur d'Eve.
- Sans l'une ni l'autre, l'équipe tient les courriels, le journal, le fil et les dossiers de projet (créés sans
  numéro).

## Mettre à jour une trousse déjà installée

Une personne la fait — le Répondant, ou avec lui —, sur un seul poste, dans l'ordre ; le dossier partagé porte le
reste aux autres postes. Le détail, avec ses listes à cocher : le manuel d'installation, chapitre « Mettre à jour la
trousse ».

1. **Tout fermer, sur tous les postes** : Eve et ses collègues, le menu, et chaque fenêtre « Veille courriels - ne pas
   fermer ». Au Serveur local, éviter l'heure du réveil. Le dossier est partagé : un fichier remplacé l'est aussitôt
   partout.
2. **Garder une copie de l'ancien dossier, HORS du dossier partagé** : un clic droit sur `Equipe_IA`, « Compresser dans
   un fichier ZIP » (sous Windows 10 : « Envoyer vers », puis « Dossier compressé »), puis déplacer ce `.zip` hors du
   dossier partagé — par exemple dans `C:\Sauvegardes`, sur ce poste. Jamais une copie dans le dossier partagé : les
   postes y verraient l'ancien lanceur de Mathieu et les anciens réglages. La copie porte le jeton et les données : la
   garder privée, et l'effacer une fois la mise à jour vérifiée.
3. **Copier la nouvelle trousse par-dessus** :
   - décompresser la nouvelle trousse (`Equipe_IA.zip`) hors du dossier partagé ;
   - dans son dossier `Equipe_IA`, retirer d'abord les exemples des fichiers que l'entreprise garde tels quels, pour
     que la copie ne les remplace pas : `profil_entreprise.json`, `trieur_mode.txt`, le dossier
     `Fichiers vivants\Entreprise`, `Fichiers vivants\Suivis datés.md`, `Clara\projets_suivis.txt`,
     `Clara\besoins_base_EG.md`, le dossier `Dessinateur\_ENTREPRISE`, et, s'ils sont déjà chez vous,
     `Eric\Dossiers des Éric.md` et les fichiers vivants de Paul, d'Hélène et de Gabriel
     (`Ingenieur\fichier_vivant_paul.md`, `Avocat\fichier_vivant_helene.md`, `Notaire\fichier_vivant_gabriel.md`) ;
   - copier ce dossier `Equipe_IA` sur l'ancien, dans le dossier partagé, et, quand Windows le demande, choisir
     « Remplacer les fichiers dans la destination ». Rien ne se supprime : ce qui n'est qu'à l'entreprise reste où il
     est — `acces_base.env`, `JOURNAL*.md`, les fiches `Ordi <Prénom>.md`, les relevés de `Fichiers vivants\Courriels`,
     `Fichiers vivants comptables\`, dans `Clara\` le fil, les journaux des gestes et les passations, les `Notes\` de
     Paul, d'Hélène et de Gabriel ;
   - mettre à la corbeille ce que la nouvelle trousse retire : l'ancien `extras_vivant.py`, dans `scripts\`, et
     `modeles\gabarit_projet\04. Contrat\Extras\00 - Fichier vivant des extras.xlsx` (les extras se tiennent au module
     Extras du logiciel) ; l'ancien dossier de Mathieu, au point 4.
4. **Mathieu, l'Estimateur — avant tout lancement de l'équipe.** Son dossier `Metreur` devient `Estimateur` (son
   lanceur : `Estimateur\Estimateur.bat`), et son savoir, `Clara\SAVOIR_METREUR.md`, devient
   `Clara\SAVOIR_ESTIMATEUR.md`. La copie a posé les nouveaux à côté des anciens, qui restent là, avec l'ancien lanceur
   de Mathieu (`Metreur\Metreur.bat`, qui ne lit pas le profil) : il ne doit plus servir. D'ici la fin de ce point, ne
   lancer ni `Equipe IA.bat`, ni le menu, ni Mathieu, ni un ancien raccourci. On n'ouvre qu'Eve, par `Adjointe.bat` —
   il installe ce qui manque au poste, et avertit tant que l'ancien lanceur est là —, pour mener ce point avec la
   personne :
   1. ce que Mathieu a écrit dans l'ancien dossier — ses livraisons (`Metreur\_Livraisons\`), ses notes — se déplace
      dans `Estimateur\`, au même endroit (Eve n'y prend que ces fichiers : les consignes de l'ancien dossier,
      `Metreur\CLAUDE.md`, ne valent plus) ;
   2. les leçons qu'il avait versées à l'ancien savoir se reportent de `Clara\SAVOIR_METREUR.md` dans
      `Clara\SAVOIR_ESTIMATEUR.md` : une fusion de textes, qu'Eve fait et montre à la personne ;
   3. puis, à la corbeille : l'ancien dossier `Metreur\` en entier, `Clara\SAVOIR_METREUR.md` et
      `Clara\.claude\agents\metreur.md` ; l'avertissement d'`Adjointe.bat` disparaît ;
   4. sur chaque poste où un raccourci « Mathieu - Estimateur » est au Bureau, le refaire :
      `python scripts/raccourci_eve.py --membres estimateur --refaire` (`--voir` d'abord) ; il vise alors
      `Estimateur\Estimateur.bat`.

   À la première ouverture de Mathieu dans son nouveau dossier, Claude Code demande, une fois, de faire confiance au
   dossier : répondre oui. Un profil, un journal du fil ou une commande qui dit encore `metreur` vaut `estimateur` :
   le profil gardé n'a rien à changer.
5. **Ce que l'entreprise avait mis dans des fichiers de la trousse**, Eve le reporte dans leur nouvelle version, depuis
   la copie du point 2 (décompressée au besoin, hors du dossier partagé), avec la personne, fichier par fichier : la
   table `PROJETS` de `scripts\courriels_projet.py`
   (les chantiers en cours) ; les contacts des volets de `Generateurdemandesdeprix.html` et ses cases `ENTREPRISE` et
   `SIGNATURES`, puis `python scripts/gabarits_demandes_prix.py` ; dans `Fichiers vivants\`, le nombre de tables de la
   carte de la base (§ 10), les tableaux des postes (`Ordis\LISEZ-MOI.md`, `Ordis\Équipe IA sur chaque poste.md`) et
   les heures de `Le rythme du jour.md` ; dans `Clara\`, le partage des dossiers entre les Clara (`qui_fait_quoi.md`,
   § 1) et les leçons de Jessica (`SAVOIR_DESSINATRICE.md`) ; dans `.mcp.json`, l'adresse du serveur d'Entrepreneur
   Général, si elle avait été changée — la ligne seulement, jamais l'ancien fichier ; `opus` à la place de
   `claude-opus-5-5`, si c'était fait. Puis `python scripts/entreprise.py --verifier`, et l'équipe peut s'ouvrir.
6. **L'autonomie** : le profil gardé n'a pas la clé `"autonomie"` ; l'équipe s'ouvre donc avec les demandes de
   permission, et le réveil et la reprise du Serveur local attendent la personne, jusqu'au oui du Répondant et
   `"autonomie": true` (`INSTALLER.md`, étape 7).
7. **Constructo AI** : le profil gardé n'a pas le bloc `"constructo_ai"`, ce qui vaut « pas branché »
   (`python scripts/entreprise.py --constructo-ai` dit « non ») ; l'équipe s'ouvre sans lui. Pour le brancher :
   copier ce bloc du profil de la nouvelle trousse dans le sien, puis `INSTALLER.md`, étape 3 bis. Son adresse ne vit
   qu'au profil (`serveur_mcp`) : `.mcp.json` ne porte que le serveur d'Entrepreneur Général. Là où il était déjà
   branché, le profil n'a rien à changer ; si `/mcp` montre `constructo-ai` à authentifier, la personne refait la
   connexion (`INSTALLER.md`, étape 3 bis, point 4).
8. **L'atelier de Jessica**, sur chaque poste où il existe (`C:\Dev\Dessinateur`) : ses réglages se reprennent du
   nouveau modèle, Jessica fermée — copier
   `Fichiers vivants\Ordis\Jessica - trousse à installer\settings_atelier_modele.json` sur
   `C:\Dev\Dessinateur\.claude\settings.json` (sa marche à suivre, point 7) : il ferme à Jessica les connecteurs des
   bases, d'Outlook et du compte Claude.
9. **Les dossiers de projet déjà créés** gardent leur ancienne copie d'`Emails_Fournisseurs.bat`, qui passe encore
   l'autonomie sans lire le profil : la remplacer par celle du gabarit,
   `modeles\gabarit_projet\03. Soumission Client\Emails_Fournisseurs.bat`.
