# Comptabilité — dans la base en ligne

> Trousse Équipe IA — gracieuseté de Sylvain Leduc, Constructo AI.

🔴 **Toute la comptabilité se passe dans la base de l'entreprise**, en ligne, dans Entrepreneur Général :
`/comptabilite/`, à l'adresse du logiciel au profil de l'entreprise (https://entrepreneur-general.ca par défaut). **La
base fait foi** : une mise à jour qui ne l'atteint pas n'est pas faite.

**Un lieu par sujet** :

| Le sujet | Son seul lieu | Son écrivain |
|---|---|---|
| Le module : ses onglets, ses accès, ses outils, ses routes, ses pièges (le COMMENT) | `Comptabilité dans la base.md`, à côté | Éric (celui du poste qui mène : le Serveur local, sinon le poste du Répondant) |
| Les règles communes : la base fait foi, qui inscrit, « vérifié », « extra », les montants, le dossier `Scan`, le dossier `Inventaire`, une facture à trois endroits, un écart soumission / facture | `Equipe_IA\Eric\Comptabilité.md` | le même Éric |
| Ce que fait Éric, pas à pas : une facture reçue, une facture client, les extras, la carte « Argent et fournisseurs » | `Equipe_IA\Eric\CLAUDE.md` | le même Éric |
| Qui tient quoi entre les Éric des postes (les extras de chaque chantier, ce qui attend) | `Equipe_IA\Eric\Dossiers des Éric.md` | le même Éric |
| Les factures reçues, par chantier et par fournisseur, tirées de la base | `Equipe_IA\Fichiers vivants comptables\Factures Fournisseurs.md` | le script `fichiers_vivants_compta.py`, lancé par ce même Éric seul, jamais à la main |
| Les comptes du jour | la carte « Argent et fournisseurs » du Tableau de bord d'Entrepreneur Général | le même Éric |

- **Qui écrit dans la base** : Éric, le comptable des projets (un par poste), classe et inscrit les factures reçues — il
  en est le seul écrivain ; l'Eve du poste les lui passe sans les classer — et inscrit les factures clients faites hors
  du module Facturation ; l'Éric du poste qui mène traite aussi le dossier `Scan`.
  **La Comptabilité décide et émet.** « Vérifié » est son geste, à la main, quand elle contrôle une facture pour la
  payer : aucune session ne le coche.
- **Les heures des employés viennent de la base** (le Bon de travail ; `feuille_temps.py` pour la semaine). Ce que la
  base ne porte pas (les feuilles signées, la paie), la Comptabilité le garde hors du dossier partagé, dans un dossier de
  son poste (`C:\Comptabilité`, par exemple) : un choix de l'entreprise, à un seul endroit, jamais copié dans OneDrive,
  sans sauvegarde automatique.
- ⚠️ **Ni montants ni heures dans ce dossier** (`Equipe_IA\Fichiers vivants`) : les montants des factures vont à
  `Fichiers vivants comptables`, tiré de la base — un dossier qui ne s'appelle jamais `Equipe_IA\Comptabilité`.
