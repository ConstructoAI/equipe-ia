# Employés — Fichier vivant

> Trousse Équipe IA — gracieuseté de Sylvain Leduc, Constructo AI.

> **Fichier vivant**, lu de tous les postes : qui fait quoi dans l'entreprise, comment le joindre, et ses cartes. **Son
> seul titulaire : l'Éric du poste de la Comptabilité** (sans lui, l'Eve du poste qui mène) ; les autres lui passent
> leurs corrections au fil (« Pour l'Éric du poste de la Comptabilité, … »). Ses sources : les dossiers de la
> Comptabilité, le Bon de travail d'EG (les employés), la feuille de temps.
> 🔴 **Jamais ici** : le NAS, la date de naissance, l'adresse personnelle, les coordonnées bancaires, le taux, le
> salaire, les heures. Ce dossier est partagé entre les postes ; ces données restent chez la Comptabilité.
> Ne rien inventer : « à compléter » plutôt qu'un numéro deviné ; chaque ligne dit sa source.

## L'entreprise

Son nom, son adresse, sa licence RBQ, son accréditation GCR, ses rôles et ses boîtes sont dans
`Equipe_IA\profil_entreprise.json` (le profil de l'entreprise) : ne pas les recopier ici (un sujet, un fichier). Ici,
ce que le profil ne porte pas :

| | |
|---|---|
| Numéros de TPS et de TVQ | où se trouve le document qui les porte |

## Le bureau

Les quatre rôles (le Répondant, le Dirigeant, la Comptabilité, le Responsable de chantier), avec le courriel et le
téléphone de chacun, sont au profil. Ici, les autres personnes du bureau, s'il y en a.

| Personne | Rôle | Téléphone | Courriel | Source |
|---|---|---|---|---|
| à compléter | | | | |

## L'équipe de chantier

Les employés du Bon de travail d'EG (`GET /api/employes`), au rôle « Employé ». Le chantier habituel : ceux où chacun a
le plus de jours au Bon de travail ces dernières semaines, dans l'ordre ; ni heures ni jours ici.

| Personne | Métier et classe | Téléphone | Courriel | Carte de compétence CCQ (métier, échéance) | Carte santé-sécurité (échéance) | Chantier habituel | Arrivée | Source |
|---|---|---|---|---|---|---|---|---|
| à compléter | | | | | | | | |

## Ce qui manque, et qui le donne

- **Une seule question groupée à la Comptabilité** (au plus 5 questions par jour), pour les champs « à compléter » de
  tous les employés à la fois : le métier et la classe (compagnon, apprenti), le téléphone, le courriel s'il en a un, la
  carte de compétence (le métier et l'échéance), la carte santé-sécurité (l'échéance), la date d'arrivée ;
  recommandation : montrer la liste ou les cartes, seuls ces champs en sont tirés.
- **Une carte qui échoit dans les 30 jours** : à la liste du Responsable de chantier, par les Eve, avec la
  recommandation (la faire renouveler avant l'échéance).

## Tenir ce fichier

- Une embauche, un départ, un changement de rôle : corriger la ligne, dater, nommer la source.
- Le chantier habituel se relit au Bon de travail, de temps en temps ; les cartes, à leur échéance.
- Les taux horaires, les salaires, les heures, le NAS, la date de naissance, l'adresse personnelle et les coordonnées
  bancaires : **jamais**.
