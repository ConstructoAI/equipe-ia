# Fichiers vivants — l'organigramme

> Trousse Équipe IA — gracieuseté de Sylvain Leduc, Constructo AI.

> **But.** Un seul endroit pour savoir où vit chaque information de l'entreprise, qui la tient à jour et depuis quel
> poste : **un fichier par sujet**, rangé par famille. Le lire avant de chercher. Ce fichier est tenu par l'Eve du
> poste qui mène (le Serveur local, sinon le poste du Répondant) ; une collègue qui y voit un manque le lui signale au
> fil.
>
> **L'équipe qui les tient** : Eve mène. Sous elle, Clara et Éric ; sous Clara, Jessica, Paul et Mathieu ; et, sur
> demande, Hélène et Gabriel, qui relèvent d'Eve (`Ordis\Équipe IA sur chaque poste.md`).

## L'arbre

```
Equipe_IA\Fichiers vivants\              les fichiers vivants de l'entreprise (ni montant ni heure, règle 5)
├─ 00 ORGANIGRAMME.md                    ce fichier
├─ Le rythme du jour.md                  les heures de l'équipe, le démarrage, le journal, la carte, le matin, la journée, le soir
├─ Les postes.md                         les postes au profil, le poste qui mène, le Serveur local
├─ Dossiers de projet.md                 l'arborescence, le nom, les chemins, les courriels et les pièces rangés
├─ Suivis datés.md                       la liste unique des suivis datés : une relance, une réponse attendue, une échéance
├─ Entreprise\
│  ├─ Clients.md                         la carte des dossiers de chantier, et les contacts des clients
│  ├─ Fournisseurs.md                    COPIE des fiches fournisseurs de la base : la source est la base
│  └─ Employés.md                        le bureau et l'équipe de chantier : rôles, coordonnées, cartes
├─ Courriels\
│  └─ Courriels <Prénom>.md              le relevé d'une boîte : un fichier par boîte
├─ Comptabilité\
│  ├─ LISEZ-MOI.md                       le renvoi : la comptabilité se tient dans la base
│  └─ Comptabilité dans la base.md       le mode d'emploi du module Comptabilité
├─ Base de données\
│  ├─ Carte de la base.md                LA CARTE de la base : modules, tables, routes, gestes, pièges — à lire au démarrage
│  ├─ Recettes au jeton.md               le code qui parle au logiciel au jeton d'Eve, une recette par geste
│  ├─ Le calendrier.md                   le calendrier en ligne : la page, les données, le geste
│  └─ Constructo AI.md                   l'ERP Constructo AI, s'il est branché : le connecteur d'Eve, le dépannage
├─ Soumissions\
│  ├─ Soumissions dans la base.md        le mode d'emploi des soumissions client ; la liste des soumissions
│  └─ Demandes de prix et fournisseurs.md   le carnet, les soumissions, le CRM, les demandes de prix
├─ CRM\
│  └─ CRM dans la base.md                le mode d'emploi du CRM (module Q&R)
└─ Ordis\
   ├─ LISEZ-MOI.md                       comment relever un poste ; le dépannage, par symptôme
   ├─ Ordi MODELE.md                     le modèle de la fiche d'un poste, et les leçons communes à tous
   ├─ Ordi <Prénom>.md                   la fiche d'un poste (Ordi Serveur local.md pour le Serveur local)
   ├─ Équipe IA sur chaque poste.md      l'organigramme de l'équipe, sa mise en place sur un poste, l'état de chaque poste
   ├─ Quand un poste ne répond plus.md   la fiche des personnes, quand Eve ne répond plus
   └─ Jessica - trousse à installer\     l'atelier de Jessica, à poser sur un poste

Equipe_IA\Clara\                         les fichiers de l'équipe IA
├─ CLAUDE.md, scripts\                   les consignes et les outils de Clara
├─ qui_fait_quoi.md                      le partage des tâches et les règles communes : la seule source
├─ parcours_client.md                    le parcours d'un client, du CRM à la facture
├─ consignes.md                          les consignes de métier des personnes, une ligne chacune (il porte des montants)
├─ besoins_base_EG.md                    les besoins, refus et erreurs du logiciel, pour son soutien
├─ projets_suivis.txt                    les projets que surveille la Clara du poste qui mène
├─ SAVOIR_DESSINATRICE.md                le savoir de Jessica
├─ SAVOIR_ESTIMATEUR.md                  le savoir de Mathieu
├─ journal_autonomie_<clé du poste>.md   les gestes faits seules, un journal par poste
├─ fil_du_parcours_<clé du poste>.log    les relais entre les sessions, un journal par poste
└─ fil_du_parcours.md                    le tableau du fil : l'en-cours, et ce qui attend le Répondant

Equipe_IA\Dessinateur\                   la trousse de Jessica ; son atelier, C:\Dev\Dessinateur, est propre à chaque poste
Equipe_IA\Ingenieur\                     les consignes, le fichier vivant et les notes de Paul
Equipe_IA\Estimateur\                    les consignes, les agents et les outils de Mathieu ; son atelier, C:\Dev\Metres, est
                                         propre à chaque poste
Equipe_IA\Eric\                          les consignes d'Éric ; Comptabilité.md : la comptabilité, le Scan, l'Inventaire
Equipe_IA\Avocat\, Notaire\              ceux d'Hélène et de Gabriel (sur demande)

Equipe_IA\
├─ profil_entreprise.json                le profil : l'entreprise, qui tient chaque rôle, les postes et leurs boîtes
├─ acces_base.env                        le jeton d'Eve : le seul secret
├─ JOURNAL.md                            les séances et les suspens : le récit de chaque journée (le poste qui mène l'écrit)
├─ JOURNAL_<clé du poste>.md             les lignes des autres postes, que le poste qui mène reporte dans JOURNAL.md
├─ Fichiers vivants comptables\
│  └─ Factures Fournisseurs.md           les factures reçues, tirées de la base, chaque pièce avec son lien OneDrive
├─ Generateurdemandesdeprix.html         les destinataires des demandes de prix (tableau VOLETS) ; ses cases ENTREPRISE
│                                        et SIGNATURES, pour l'usage à la main (la signature des scripts vient du profil)
├─ modeles\gabarit_projet\               la trousse d'un nouveau dossier de projet
└─ GCR - Fiches techniques\              la liste des fiches techniques de GCR, si l'entreprise est accréditée

<Partage>\                               le dossier partagé
├─ STRUCTURE.md                          la carte du dossier partagé
└─ Dossier Clients\<dossier>\
   ├─ 03. Soumission Client\fichier_vivant_projet.md    l'état réel du chantier : étendue, prix, décisions
   ├─ 03. Soumission Client\courriels_projet.md         le fil de courriels du chantier, résumé
   ├─ 04. Contrat\Extras\                le dossier de chaque extra (devis, approbation, relevés) ; l'extra lui-même : le module Extras d'EG
   └─ 05. Communication\                 chaque courriel du chantier, en .msg avec ses pièces jointes

Le poste de la Comptabilité, hors OneDrive, si l'entreprise le veut
└─ C:\Comptabilité (par exemple)         ce que la base ne porte pas (les heures, elles, viennent de la base)

Chaque poste, hors OneDrive
└─ %LOCALAPPDATA%\EquipeIA\              l'état propre au poste : journal de la veille, dates de rangement, poste.txt,
                                         fiches de reprise, rapports de cohérence

En ligne : la base de l'entreprise, dans Entrepreneur Général (§ En ligne)
```

## Qui écrit quoi

**« L'Eve du poste qui mène »** : celle du Serveur local, sinon celle du poste du Répondant (de même pour Clara et pour
Éric). Un fichier commun tenu par Eve, par Clara ou par Éric n'a qu'elle (ou lui) pour écrivain ; les autres lui
passent leurs corrections au fil, Eve à Eve (règle 2).

### Dans `Equipe_IA\Fichiers vivants\`

| Fichier | Tenu par | Quand |
|---|---|---|
| `00 ORGANIGRAMME.md` | l'Eve du poste qui mène | à chaque fichier vivant qui naît, change de place ou d'écrivain |
| `Le rythme du jour.md`, `Les postes.md`, `Dossiers de projet.md` | l'Eve du poste qui mène ; les heures, avec le Répondant | à chaque règle qui change ; à chaque heure réglée par le Répondant |
| `Suivis datés.md` | l'Eve du poste qui mène, seule ; les autres Eve et les collègues lui passent leurs suivis au fil | à chaque suivi nouveau ou fermé ; à jour avant chaque revue du Répondant ; le vendredi, les lignes fermées vont à `Archives - Suivis datés.md`, à côté |
| `Entreprise\Clients.md` | le tableau, entre ses balises : `journal.py clients --ecrire`, depuis un poste qui sert la boîte du Dirigeant (ailleurs, il refuse) ; les contacts, à la main : l'Eve de ce même poste — un seul poste écrit ce fichier, et les autres Eve lui passent leurs contacts | à l'ouverture d'un chantier |
| `Entreprise\Fournisseurs.md` | l'Eve du poste qui mène : d'abord la base (`fournisseurs_base.py`, que toute Eve écrit), puis ce fichier. ⚠️ `verifier_courriels.py` y lit les adresses légitimes (règle 6) | à chaque fournisseur nouveau, à chaque coordonnée corrigée |
| `Entreprise\Employés.md` | l'Éric du poste de la Comptabilité, seul (sans lui, l'Eve du poste qui mène), d'après les dossiers de la Comptabilité, le Bon de travail et la feuille de temps ; jamais le NAS, la naissance, l'adresse, la banque, le taux, le salaire ni les heures | à une embauche, à un départ, à une carte ; une carte qui échoit dans les 30 jours : à la liste du Responsable de chantier |
| `Courriels\Courriels <Prénom>.md` | `journal.py courriels --ecrire`, **sur le poste dont c'est la boîte par défaut, et sur lui seul** ; ne rien écrire dans ses tableaux | à `/matin`, à `/quitte`, et toutes les heures de 7 h à 18 h par la veille du poste (`releve_horaire`). Il reprend à la dernière journée consignée, 14 jours au plus : un poste resté éteint rattrape ses journées |
| `Comptabilité\LISEZ-MOI.md`, `Comptabilité\Comptabilité dans la base.md` | l'Éric du poste qui mène, à la main, sans montant | à chaque changement du module |
| `Base de données\Carte de la base.md` | l'Eve du poste qui mène, seule, à la main ; une requête la vérifie (§ 10 de la carte) ; ailleurs, un changement de la base lui va au fil | à lire au démarrage ; à corriger dès qu'une table, une route ou une règle change |
| `Base de données\Recettes au jeton.md`, `Base de données\Le calendrier.md`, `Base de données\Constructo AI.md` | l'Eve du poste qui mène, à la main | à chaque recette ou geste ajouté ou corrigé |
| `Soumissions\Soumissions dans la base.md` | le mode d'emploi : l'Eve du poste qui mène, à la main ; la liste des soumissions, sans montant, entre ses balises : `soumission_base.py vivant --ecrire`, et le script de lui-même après chacune de ses écritures | à chaque soumission créée ou mise à jour |
| `Soumissions\Demandes de prix et fournisseurs.md` | l'Eve du poste qui mène, à la main | à chaque changement du carnet, des demandes ou du CRM |
| `CRM\CRM dans la base.md` | l'Eve du poste qui mène, à la main, sans montant ni donnée de client | à chaque changement du CRM |
| `Ordis\LISEZ-MOI.md`, `Ordis\Ordi MODELE.md`, `Ordis\Quand un poste ne répond plus.md` | l'Eve du poste qui mène | à chaque piège nouveau, commun aux postes |
| `Ordis\Ordi <Prénom>.md` | l'Eve du poste, à la main, **depuis le poste décrit** | après tout changement sur le poste |
| `Ordis\Équipe IA sur chaque poste.md` | l'Eve du poste qui mène, d'après les relais au fil | à chaque étape faite sur un poste |

### Dans `Equipe_IA\Clara\`

| Fichier | Tenu par | Quand |
|---|---|---|
| Le `CLAUDE.md` et les scripts de Clara, `qui_fait_quoi.md`, `parcours_client.md` | la Clara du poste qui mène ; les autres les corrigent par message, ou d'un autre poste par le fil, Eve à Eve | à chaque décision de l'équipe, votée puis tranchée par le Répondant |
| `consignes.md` | la Clara du poste qui mène le tient ; une consigne neuve y entre le jour même, en ajout, par l'Eve du poste qui mène ; une consigne remplacée se barre, rien ne s'efface | à chaque consigne d'une personne ; relu avant tout ce qui va à un fournisseur, avant une soumission et un métré |
| `besoins_base_EG.md` | la Clara du poste qui mène ; les autres sessions, Eve comprise, lui passent les leurs (d'un autre poste, au fil, Eve à Eve) ; Eve les passe au Répondant, qui les signale au soutien d'Entrepreneur Général ; aucune donnée de client | à chaque besoin, refus ou erreur du logiciel |
| `projets_suivis.txt` | la Clara du poste qui mène ; ailleurs, les projets suivis passent en arguments de son outil de surveillance | quand elle prend ou passe un dossier |
| `SAVOIR_DESSINATRICE.md` · `SAVOIR_ESTIMATEUR.md` | la Jessica · le Mathieu du poste qui mène ; les autres leur envoient leurs leçons au fil, par les Eve | à chaque leçon |
| `journal_autonomie_<clé du poste>.md` | chaque session du poste, en ajout seulement, par `journal_ajout.py` ; l'Eve du poste le crée | à chaque geste fait seule, à chaque courriel envoyé et à chaque geste hors de portée préparé : quand, qui, projet, geste, source vérifiée, pourcentage |
| `fil_du_parcours_<clé du poste>.log` | `fil.py`, en ajout seul, chaque poste le sien ; jamais à la main | à chaque relais |
| `fil_du_parcours.md` | `fil.py`, au poste qui mène ; jamais à la main | à chaque relais |

### Ailleurs

| Fichier | Tenu par | Quand |
|---|---|---|
| `Equipe_IA\profil_entreprise.json` | l'Eve du poste qui mène, avec le Répondant (`python scripts/entreprise.py --verifier`) | à l'installation ; à un poste, une boîte ou un rôle qui change |
| `Equipe_IA\acces_base.env` | le Répondant le pose ; aucune session ne l'ouvre, ne l'affiche ni ne le recopie (`python scripts/acces_base.py --verifier` le contrôle). Il ouvre tout le logiciel, en lecture et en écriture, aux scripts et, par `.mcp.json` et `Adjointe.bat`, au serveur MCP | perdu ou révoqué : il se remplace là, et là seulement |
| `Equipe_IA\JOURNAL.md` | le poste qui mène, seul (`journal.py seance`, `suspens`, `suspens --fait`) ; les autres postes écrivent leur `JOURNAL_<clé du poste>.md`, que `journal.py` reporte dans `JOURNAL.md` au poste qui mène (`journal.py reporter --ecrire`, à la main) | à la fin de toute séance qui a produit quelque chose |
| `Equipe_IA\Fichiers vivants comptables\Factures Fournisseurs.md` | `fichiers_vivants_compta.py --ecrire`, par l'Éric du poste qui mène seul, **depuis la base seule** ; un fichier inchangé n'est jamais réécrit. ⚠️ Jamais de dossier nommé `Equipe_IA\Comptabilité` | après chaque facture inscrite, à ses contrôles et à sa passation |
| `Equipe_IA\Generateurdemandesdeprix.html` | à la main ; les demandes de prix partent de son tableau `VOLETS`, pas des fiches de la base : un contact de volet changé dans la base s'y reporte, sinon la demande part à l'ancienne adresse | à chaque contact de volet changé |
| `Equipe_IA\modeles\gabarit_projet\` | le texte, la Clara du poste qui mène ; la pose et les scripts qui la lisent (`nouveau_projet.py`), l'Eve du poste qui mène | à chaque retouche |
| `<Partage>\STRUCTURE.md` | le texte, à la main, sur le modèle de la trousse (`modeles\STRUCTURE.modele.md`), que `structure.py ecrire` pose s'il manque ; le relevé automatique, entre ses balises : `structure.py ecrire`, du seul poste qui mène — les autres sautent l'étape | à `/matin` et à `/quitte` |
| `03. Soumission Client\fichier_vivant_projet.md` | la Clara qui tient le projet ; il fait autorité | à chaque pièce qui change l'état du projet, le jour même |
| `03. Soumission Client\courriels_projet.md` | `courriels_projet.py ecrire` pose le squelette, Claude écrit les résumés ; pour un fil complet, depuis un poste qui sert la boîte des courriels de chantier | à la demande |
| `04. Contrat\Extras\` | le dossier de chaque extra, à la main ; l'extra, sa main-d'œuvre et son matériel : le module Extras d'EG, par Éric, le seul écrivain | à chaque extra, crédit, heure extra ou facture liée |
| `05. Communication\` | la veille de chaque poste (`classer_courriels.py`, une seule par poste, dans sa propre fenêtre), pour sa boîte par défaut ; un courriel échangé entre deux boîtes de l'entreprise revient d'abord à une seule, celle de l'expéditeur s'il est de l'entreprise (`Dossiers de projet.md`). Les pièces jointes sortent dans `PDF à classer`, puis la session les classe (une facture reçue : Éric, sur le relais d'Eve) | dès qu'un courriel arrive (toutes les 10 minutes), et à `/quitte` |
| Un dossier hors OneDrive au poste de la Comptabilité (`C:\Comptabilité`, par exemple), si l'entreprise le veut | la Comptabilité, à son poste seulement, pour ce que la base ne porte pas ; jamais une copie dans OneDrive ; aucune sauvegarde automatique | — |

## En ligne — la base de l'entreprise, dans Entrepreneur Général : TOUT SE PASSE LÀ

La base de données de l'entreprise est servie par **Entrepreneur Général** (l'adresse de l'entreprise : le profil,
`logiciel.adresse`). Les personnes y entrent par la page (« Connexion Entreprise ») ; les scripts, par le jeton d'Eve.
Le détail de chaque module — tables, routes, gestes, pièges — est dans `Base de données\Carte de la base.md`. Un
besoin, un refus ou une erreur du logiciel se note à `Clara\besoins_base_EG.md`, et se signale au soutien
d'Entrepreneur Général, par le Répondant. **Le logiciel est facultatif** : une entreprise qui ne l'a pas (ou pas encore
de jeton) n'a pas cette section ; l'équipe tient alors les courriels, le journal, le fil et les dossiers de projet
(`CLAUDE.md`, § Le rôle).

- 🔴 **TOUJOURS dans la base** : une mise à jour du calendrier, de la comptabilité, d'une soumission, d'une demande de
  prix ou d'un extra qui n'y arrive pas n'est pas faite.
- 🔴 **Chaque pièce va aussi dans la base, en plus de sa copie locale**, qui reste telle quelle (les `.msg` au
  `05. Communication`, les pièces classées aux dossiers, le `Scan`). C'est en place pour les pièces des demandes de prix
  et des factures : chaque `--ecrire` de `demandes_base.py` et de `compta_base.py` les envoie, et `pieces` (simulation,
  puis `--ecrire`) copie ce qui manque, la première fois avec l'accord du Répondant. Les autres courriels rangés, les
  autres PDF et le `Scan` restent en copie locale tant que le Répondant n'a pas décidé de les y porter, et la session le
  dit.

| Module (page) | Ce qu'il porte | Qui y écrit |
|---|---|---|
| Bon de travail (`/`) | les chantiers, leurs sections, les heures des employés par chantier et par semaine, les pièces que les employés y joignent | les employés (la Feuille de temps) et la Comptabilité, par la page ; l'équipe le lit, et l'Eve du poste qui mène traite les pièces jointes (`pieces_bt.py`) |
| Calendrier (`/calendrier`) | l'horaire de tous les chantiers, avec la météo | chacune sa part (`qui_fait_quoi.md`) : Clara, les échéanciers et les dates suggérées ; Eve, « confirmé » et ce qui vient par courriel — par la page ou `calendrier_en_ligne.py`, la révision relue juste avant d'écrire |
| Soumissions (`/soumission/`) | les soumissions client | Clara : la création, la structure, les quantités, les textes ; Eve : le prix, le fournisseur et le libellé d'une ligne liée à une demande, et « Acceptée », le contrat signé en main ; une écriture à la fois (`soumission_base.py`) |
| Demandes de prix (`/demandes/`) | les demandes de prix aux fournisseurs — toute demande envoyée s'y inscrit — et le carnet des fournisseurs, la source des coordonnées | Eve, seule (`demandes_base.py`, `fournisseurs_base.py`) |
| Comptabilité (`/comptabilite/`) | les factures reçues ; à part, les factures clients (les revenus) ; la Facturation ; les Extras ; le tableau de bord | Éric, le seul écrivain des factures (il classe et inscrit les factures reçues : `compta_base.py` ; `revenus_base.py`) et des Extras ; « vérifié », la Comptabilité, à la main ; l'émission d'une facture client, une personne |
| Q&R et CRM (`/qr/`) | les questionnaires des clients, le CRM (Ventes et Projets), les tâches de « Ma journée », le Tableau de bord, ses urgences et leurs commentaires, son Bilan de la journée, le panneau « Eve » | Eve : les cartes du CRM, et seule les tâches des personnes ; une écrivaine par carte du Tableau de bord (`qui_fait_quoi.md`) ; le Bilan de chaque poste, son Eve, en fin de journée (`/fin`, `/quitte`) ; le panneau, l'Eve du poste de la personne (`conversation.py`) |
| Documents (`/documents/` ; les pages `/plans/` et `/photos/`) | ce que voit l'équipe de chantier : le plan à jour pour la construction, les détails techniques, les fiches de pose, le permis ; les liens de dépôt des professionnels | Eve (`documents_base.py`, `depots_base.py`), sur le plan de référence que Clara désigne ; la dernière révision seule ; jamais un prix ni un plan « pour approbation » |
| Métré (`/metre/`) | les métrés | Mathieu ; l'import, l'Eve de son poste, au jeton, par son outil (`Estimateur\outils\envoyer_metre_eg.py`) |
| Pièces (liées aux fiches) | la copie des pièces des demandes de prix et des factures | les `--ecrire` de `demandes_base.py` et de `compta_base.py` ; `pieces` |
| Questions entre postes (tables `adj_messages`, `adj_pieces`) | les questions d'un poste à un autre, et leurs réponses | `entre_postes.py` seulement (règle 9 du `CLAUDE.md`) |

## Les règles

1. **Un sujet, un fichier.** Une information ne s'écrit qu'à un endroit ; les autres fichiers y renvoient. Deux copies
   d'un même contenu finissent toujours par diverger.
2. **Un fichier écrit de deux postes fait une copie en conflit** dans OneDrive, et les lignes de l'un n'y sont plus. Ce
   qui s'écrit de plusieurs postes a donc un fichier par poste, ou un seul écrivain : le relevé d'une boîte (une boîte,
   un fichier, un seul poste rédacteur — chaque poste ne relève que sa boîte par défaut, même s'il en sert d'autres), le
   fil, le journal des gestes, les projets suivis, `JOURNAL.md` (le poste qui mène l'écrit ; les autres, leur
   `JOURNAL_<clé du poste>.md`). Une copie en conflit (`<fichier>-<poste>-….md`) porte des lignes perdues :
   `journal_conflits.py` les liste, sans rien écrire, et `fusion_journal.py` les remet (simulation, puis `--ecrire`,
   qui met les copies fusionnées à la corbeille), sur le oui du Répondant.
3. **Les blocs entre balises `<!-- … -->` sont régénérés** : ne rien y écrire à la main, ce serait perdu au passage
   suivant. Ce qui doit durer s'écrit à la source, jamais dans une copie qu'on régénère.
4. **Ne rien inventer.** Une case vide avec « à confirmer » vaut mieux qu'une valeur plausible. Chaque coordonnée porte
   sa source.
5. **Ni montants ni heures dans `Equipe_IA\Fichiers vivants`.** Les montants des factures vont à
   `Fichiers vivants comptables`, tirés de la base ; les heures restent dans la base (le Bon de travail). Le relevé des
   courriels s'y plie de lui-même : dans les objets, un montant s'écrit « [montant] » et une quantité d'heures
   « [heures] » ; une heure d'horloge reste. **Pour une question d'heures : TOUJOURS le Bon de travail d'abord
   (`feuille_temps.py` pour une semaine), puis ce que la Comptabilité garde hors de la base, s'il y a lieu — jamais
   l'inverse.**
6. **Aucun secret dans le dossier partagé** : ni clé, ni jeton, ni mot de passe dans un fichier vivant ; un mot de passe
   se donne de vive voix. Seule exception : le jeton d'Eve, dans `Equipe_IA\acces_base.env`, jamais affiché ni recopié.
7. **Rien ne s'efface d'une liste qu'on tient** (les suivis datés, les consignes) : une ligne remplacée se barre, une
   ligne finie se déplace aux archives, avec sa date.

Un fichier vivant écrasé se rétablit par l'historique des versions de OneDrive.
