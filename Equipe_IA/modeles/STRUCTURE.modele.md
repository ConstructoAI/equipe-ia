# La carte du dossier partagé

> Où trouver quoi dans le dossier partagé de l'entreprise : le rôle de chaque zone, l'arborescence d'un dossier de
> projet, et les pièges. Une recherche de fichier part de cette carte plutôt que d'un balayage.
>
> Ce fichier a deux parties. Le **relevé automatique**, entre ses deux balises, est réécrit en entier par
> `python scripts/structure.py ecrire`, au poste qui mène (le Serveur local, sinon le poste du Répondant) : ne rien y
> écrire à la main. **Tout le reste** se rédige à la main, et le script n'y touche jamais. Les comptes de fichiers
> n'ont rien à faire dans le texte rédigé : ils bougent à chaque ajout, et le relevé les porte.
>
> ⚠️ Si une arborescence brute paraît un jour en tête de ce fichier, à la place de ce texte, c'est qu'un outil a écrit
> au mauvais endroit : rétablir le texte depuis l'historique des versions de OneDrive, ne jamais « corriger » la liste.

## Où chercher, en une page

| Je cherche… | Où |
|---|---|
| Qui écrit quoi, depuis quel poste | `Equipe_IA\Fichiers vivants\00 ORGANIGRAMME.md` |
| Un plan de chantier | `Dossier Clients\<NNN. Client (adresse)>\01. Plans\`, à plat ; le plan de référence, au fichier vivant du projet |
| Le contexte rédigé d'un projet | `…\03. Soumission Client\fichier_vivant_projet.md` |
| Un devis **reçu** d'un fournisseur | `…\02. Soumissions fournisseurs\SECTION N — <métier>\` ; sa demande et son prix, au module Demandes de prix |
| Les demandes de prix d'un chantier, prêtes à corriger | `…\03. Soumission Client\Gabarits_demandes_de_prix.txt` |
| La soumission envoyée au client | dans Entrepreneur Général (module Soumissions) |
| Un contrat signé, une Modification | `…\04. Contrat\` |
| Un extra | au module Extras d'Entrepreneur Général ; ses pièces sous `…\04. Contrat\Extras\NN - <nom court>\` |
| Courriels, photos, pièces à classer | `…\05. Communication\` (et son `PDF à classer`) |
| Une facture **reçue** | `…\07. Facture\SECTION N — <métier>\` ; la base (la Comptabilité d'Entrepreneur Général) fait foi |
| Les factures reçues d'un coup d'œil | `Equipe_IA\Fichiers vivants comptables\Factures Fournisseurs.md`, tiré de la base |
| Un acompte facturé au client | `…\08. Acompte client\` ; la facture émise, dans la base (Factures clients) |
| L'horaire des chantiers | en ligne, le calendrier d'Entrepreneur Général |
| Un fournisseur, ses coordonnées | le carnet de la base (module Demandes de prix) ; sa copie, `Equipe_IA\Fichiers vivants\Entreprise\Fournisseurs.md` |
| Un client, son dossier | `Equipe_IA\Fichiers vivants\Entreprise\Clients.md` ; le suivi, au CRM de la base |
| Une exigence du Code ou une bonne pratique GCR | `Equipe_IA\GCR - Fiches techniques\` |
| Un script | `Equipe_IA\scripts\` |
| Le récit des journées : séances, suspens | `Equipe_IA\JOURNAL.md` (long : chercher par date, ne pas le charger en entier) |

## Les zones

| Zone | Ce qu'on y trouve | Qui y écrit |
|---|---|---|
| `Dossier Clients\` | un dossier par projet, avec l'arborescence type | l'équipe IA (le classement) et le bureau |
| `Equipe_IA\` | l'équipe IA : ses consignes, ses outils, ses fichiers vivants | l'équipe IA |
| `Scan\` | la boîte d'entrée du numériseur : ce qui y arrive se classe, puis se retire | le numériseur ; Éric la vide |
| `Inventaire\` | les factures d'achat de stock, sans chantier attitré | le bureau ; Éric les inscrit |
| `Logo\` | le logo de l'entreprise, pour les documents remis à l'extérieur | le bureau |
| [ à compléter : les autres dossiers du dossier partagé ] | | |

## Un dossier de projet

L'arborescence type, posée par `python scripts/nouveau_projet.py` (jamais à la main) : `01. Plans`,
`02. Soumissions fournisseurs` (par section de métier), `03. Soumission Client` (et `Archives`), `04. Contrat` (et
`Extras`), `05. Communication`, `06. Échéancier sous-traitant`, `07. Facture` (par section de métier),
`08. Acompte client`. Les sections de métier sont les mêmes sous `02` et sous `07` — quatorze, de `SECTION 1` à
`SECTION 13`, avec `SECTION 10A — GYPSE, JOINTS ET PEINTURE` : le prix annoncé d'un côté, le prix facturé de l'autre.
Le nom d'un dossier : `NNN. Client (adresse)`, le numéro venu de la base, 40 caractères au plus.

## Les pièges

- [ à compléter au fil des recherches : un dossier nommé hors de la règle, une zone en double, un fichier que l'on
  cherche toujours au mauvais endroit ]

---

<!-- RELEVÉ AUTOMATIQUE — début. Ne rien écrire ici. -->
(le relevé s'écrit ici au premier passage de `structure.py ecrire`)
<!-- RELEVÉ AUTOMATIQUE — fin -->
