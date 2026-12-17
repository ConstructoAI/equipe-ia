# Clients et chantiers

> Trousse Équipe IA — gracieuseté de Sylvain Leduc, Constructo AI.

> **Fichier vivant.** Le tableau entre les balises est régénéré par
> `scripts/journal.py clients --ecrire` : ne rien y écrire à la main. Le reste
> du fichier se tient à la main.
>
> - **Un seul poste l'écrit** : un poste qui sert la boîte du Dirigeant (ailleurs, `journal.py` refuse : la colonne
>   Outlook décrit les dossiers de sa boîte) ; l'Eve de ce poste tient aussi les contacts, et les autres Eve lui passent
>   les leurs au fil.
> - **La référence pour le détail d'un chantier est son fichier vivant**,
>   `Dossier Clients\<chantier>\03. Soumission Client\fichier_vivant_projet.md` : ce fichier n'en garde que la carte et
>   les contacts.
> - **Tout terme d'adresse porte son numéro civique** : deux chantiers sur la même rue se confondent sans lui.
> - Ne rien inventer : « à compléter » plutôt qu'un numéro deviné ; chaque coordonnée porte sa source entre crochets
>   (« [courriel du client, AAAA-MM-JJ] », « [contrat] »). Ni montant ni heure ici.

## Carte des dossiers

<!-- clients -->
_Pas encore relevé — `python scripts/journal.py clients --ecrire`._
<!-- /clients -->

## Contacts des clients

Un bloc par chantier, au nom de son dossier, tiré de son fichier vivant et des pièces du dossier.

### 101. Client Exemple (123 rue Exemple, Ville) — exemple fictif, à remplacer

| Personne | Coordonnées |
|---|---|
| **Prénom Nom**, client principal | 450 555-0199 · client@exemple.ca [courriel du client, AAAA-MM-JJ] |

## Tenir ce fichier

- À l'ouverture d'un chantier : régénérer la carte, puis ajouter son bloc de contacts.
- Un contact qui change : corriger la ligne, garder l'ancienne valeur en remarque si elle circule encore, et dater.
- Un dossier qui manque à la carte : il manque d'abord à la table `PROJETS` de `courriels_projet.py`, ou son nom porte un
  patronyme trop courant (`Fichiers vivants\Dossiers de projet.md`, § Le nom).
