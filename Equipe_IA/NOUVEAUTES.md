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
- **Mathieu** : 33 outils dans `Metreur\outils\`. **Jessica** : son standard de mise en plan à jour, la vérification
  des PDF et la sortie DWG (`dwg_oda.py`), un modèle de réglages pour son atelier.
- **`scripts\entreprise.py`** connaît les huit membres (`MEMBRES`, `SESSIONS_DE_BASE`, `SESSIONS_SUR_DEMANDE`).

## Entrepreneur Général : facultatif

Le logiciel [Entrepreneur Général](https://entrepreneur-general.ca) reste la base de données de l'équipe, pour
l'entreprise qui veut la brancher avec le jeton d'Eve : calendrier, comptabilité, soumissions, demandes de prix, extras,
CRM. Sans lui, l'équipe tient les courriels, le journal, le fil et les dossiers de projet (créés sans numéro).

## Mettre à jour une trousse déjà installée

1. Fermer toutes les sessions de l'équipe sur tous les postes.
2. Garder une copie de l'ancien dossier `Equipe_IA`.
3. Remplacer le contenu par la nouvelle trousse, **en gardant** : `profil_entreprise.json`, `acces_base.env`,
   `JOURNAL*.md`, `trieur_mode.txt`, `Generateurdemandesdeprix.html` s'il porte vos contacts, la table `PROJETS` de
   `scripts\courriels_projet.py` (vos chantiers : la reporter dans la nouvelle version), et ce que l'équipe a
   rempli dans `Fichiers vivants\` (Entreprise, Courriels, Ordis, Suivis datés), `Fichiers vivants comptables\`, et dans
   `Clara\` (le fil, les journaux, les passations) ; les fichiers vivants et les `Notes\` de Paul, d'Hélène et de
   Gabriel n'existaient pas avant.
4. Lancer `Adjointe.bat` : il installe ce qui manque ; puis `python scripts/entreprise.py --verifier`.
5. **L'autonomie** : le profil gardé n'a pas la clé `"autonomie"` ; l'équipe s'ouvre donc avec les demandes de
   permission, et le réveil et la reprise du Serveur local attendent la personne, jusqu'au oui du Répondant et
   `"autonomie": true` (`INSTALLER.md`, étape 7).
6. **Les dossiers de projet déjà créés** gardent leur ancienne copie d'`Emails_Fournisseurs.bat`, qui passe encore
   l'autonomie sans lire le profil : la remplacer par celle du gabarit,
   `modeles\gabarit_projet\03. Soumission Client\Emails_Fournisseurs.bat`.
7. Le manuel d'installation, chapitre « Mettre à jour la trousse », donne le détail.
