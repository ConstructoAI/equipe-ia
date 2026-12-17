# [ À REMPLIR — Nom du client ] — [ Type de projet ], [ Ville ] · Fichier vivant

> **But.** Garder l'état complet du dossier au même endroit : scope, prix, décisions
> prises, et surtout **ce qui reste à valider**. À mettre à jour à chaque session.
>
> Client : **[ À REMPLIR ]** · Bâtiment : **[ adresse, ville ]**
> **Lot [ numéro ]** · Entrepreneur : l'entreprise du profil (`Equipe_IA\profil_entreprise.json` : son nom, sa licence RBQ)
> Dernière mise à jour : **[ AAAA-MM-JJ ]**
> Dossier au disque : **`Dossier Clients\[ NNN. Nom du client (adresse) ]`**
> Soumissions client, calendrier et factures reçues : **dans la base de données** d'Entrepreneur Général — ses pages
> `/soumission/`, `/calendrier` et `/comptabilite/`, à l'adresse du profil de l'entreprise
> Restent au disque : `02. Soumissions fournisseurs` (les soumissions reçues) et `08. Acompte client`.

---

## 1. Le projet

- **[ Construction neuve / Rénovation / Agrandissement ]** — [ description en une ligne ].
<!-- Garder UN des trois mots en gras, seul : Construction neuve, Rénovation ou Agrandissement. Cette puce devient la ligne « Travaux » de chaque courriel fournisseur : rien que ce que le plan porte, aucune mise en garde interne. -->

- Empreinte au sol d'environ [ __ ] × [ __ ] pi ([ source : feuille du plan ]).
- Fondation : [ type, épaisseurs de dalle, parties non excavées ].
- Structure : [ poutrelles, poutres, poteaux, entraxes ].
- Niveaux : [ ce qu'il y a à chaque étage ].
- Revêtements prévus au plan : [ marques et modèles relevés ].

**Le plan de référence — `01. Plans\[ nom exact du PDF ]`.** C'est avec celui-là qu'on
travaille, sauf avis contraire de la personne qui mène le dossier : demandes de prix,
commandes et soumissions s'y rapportent.

⚠ **Vérifier la mention portée par le plan.** Un jeu marqué **« POUR APPROBATION AU CLIENT
SEULEMENT ET NE DOIT PAS SERVIR À LA CONSTRUCTION NI POUR L'OBTENTION DU PERMIS »** sert à
estimer, jamais à bâtir, et ne part jamais chez un fournisseur. C'est cette mention —
présente ou absente — qui distingue deux jeux par ailleurs identiques. L'indice de révision
dans le NOM du fichier ne prouve rien.

<!-- Après la vérification (par recherche plein texte, puis au rendu), écrire à la place de ce commentaire un paragraphe qui commence par « ✔ **Vérifié le [ date ] sur le plan de référence : la mention est absente.** » (ou « ⚠ **… : la mention est présente.** ») : les scripts le lisent. Une révision vérifiée plus tard : son paragraphe au-dessus des anciens, car la première ligne trouvée fait foi. -->


**Interlocuteurs**

| Rôle | Nom | Coordonnées |
|---|---|---|
| Clients | [ À REMPLIR ] | [ téléphone, courriels, adresses en copie ] |
| Signataire des soumissions | le Dirigeant (profil de l'entreprise) | |
| Concepteur (technologue / architecte) | [ À REMPLIR ] | |
| Arpenteur-géomètre | [ À REMPLIR ] | |
| Génie, septique | [ À REMPLIR ] | |
| Puisatier | [ À REMPLIR ] | |

---

## 1b. Révisions de plan reçues

> Une révision arrive souvent par le client, pas par le concepteur. Noter **qui l'a
> envoyée, quand, et ce qu'elle change** — et vérifier que le PDF au dossier la contient
> vraiment, par recherche plein texte. Un cartouche inchangé ne prouve rien.

| Date | Reçue de | Fichier | Ce que ça change | Classée dans `01. Plans` ? |
|---|---|---|---|---|
| | | | | |

---

## 1c. LES PERMIS — la marche à suivre

> Pour un terrain sans services municipaux, il faut **TROIS demandes liées** :
> construction nouvelle, installation septique, prélèvement des eaux (le puits).
> **On les dépose ensemble, jamais au fur et à mesure.**

**Les cinq documents exigés :**

| # | Document | Qui le fournit | Où il en est |
|---:|---|---|---|
| 1 | Plan de construction à l'étape « pour permis » ou « pour construction » | Concepteur | |
| 2 | Plan d'implantation par arpenteur-géomètre | Arpenteur | |
| 3 | Étude de caractérisation du sol (test de percolation) | Firme de génie | |
| 4 | Coupe type du puits projeté | **Puisatier** | |
| 5 | Approbation de l'emplacement du puits | **Puisatier** | |

**La chaîne à respecter :** le plan de percolation débloque le plan d'implantation final,
qui débloque les trois permis. Le puisatier est le maillon qu'on oublie et qui bloque tout.

**Contact à la municipalité** : [ inspecteur en bâtiment, courriel, téléphone ]

- [ ] **Confirmer si le lot est desservi** (aqueduc, égout) — décide si cette section s'applique : elle suppose un
      terrain sans services municipaux
- [ ] Trouver un puisatier — si le lot n'est pas desservi
- [ ] Obtenir le plan à l'étape « pour permis »
- [ ] Déposer les trois demandes ENSEMBLE — si le lot n'est pas desservi

---

## 2. Estimation — méthode

⚠️ **On ne produit pas de prix budgétaire** tant que les soumissions des sous-traitants ne
sont pas rentrées. Un prix au pi² inventé ne sert qu'à devenir une fausse ancre. Ce qu'on
produit à la place, c'est l'**information** — le plan analysé en profondeur, la soumission
remplie de son contenu, et la liste des manques à envoyer pour obtenir de vrais prix.

**Chantier visé : [ saison, année ].**

**Les livrables de la pipeline**, dans `03. Soumission Client` :

| Livrable | Rôle | État |
|---|---|---|
| `PDF_ORIGINE.txt` | Traçabilité du renommage des plans — taille, MD5, contenu feuille par feuille | Gabarit vierge |
| `ANALYSE_01_R00.txt` | Extraction exhaustive du plan | Pas encore écrit |
| `RESUME_PROJET_R00.txt` | Consolidation par corps de métier, dans l'ordre des 13 sections | Pas encore écrit |
| `QUESTIONS_R00.txt` | La liste des manques (l'étape 4 d'`Emails_Fournisseurs.bat`) | Pas encore écrit |
| `notes_fournisseurs.md` | Les notes par corps de métier, à la méthode de son en-tête | Gabarit vierge |
| `releve_plan.md` | Le brut d'`analyser_plan.py` — ⚠️ **régénéré à chaque passage**, ne rien y écrire | Gabarit vierge |
| `Gabarits_demandes_de_prix.txt` | Les courriels courts des demandes de prix (le choix 4), relus par la personne qui signe | Pas encore écrit |

**Le bordereau du module Métré va dans la soumission, dans Entrepreneur Général.** Ses prix
restent vides : ils attendent les soumissions des sous-traitants.

**Le métré — pas encore fait.** Mathieu (l'Estimateur) le mène du plan de référence à l'import : des quantités, aucun
prix ; la livraison au `03. Soumission Client\Metre\`, et ses points à valider.

**Prochaine étape :** [ à écrire à la première séance ]

---

## 2b. Ce que le plan a livré

**Superficies** :

| | Inscrit au plan | Recalculé | Écart |
|---|---:|---:|---:|
| Empreinte hors-tout | | | |
| Rez-de-chaussée | | | |
| Sous-sol | | | |
| Garage | | | |

**Points bloquants à trancher avec le concepteur avant toute commande :**

1. [ ]
2. [ ]
3. [ ]

---

## 3. Professionnels mandatés

| Mandat | Qui | État |
|---|---|---|
| Plan d'implantation | | |
| Test de percolation, plans et devis septiques | | |
| Puits | | |
| Fermes et poutrelles | | |
| Structure (ingénieur) | | |

### Demandes de prix parties

| Volet | Fournisseur | Envoyée le | État |
|---|---|---|---|
| | | | |

### Soumissions reçues

| Volet | Fournisseur — numéro | Reçue | Montant écrit (avant taxes ou taxes comprises) | Ce qu'elle couvre | Validité |
|---|---|---|---|---|---|
| | | | | | |

---

## 4. ⚠ Ce qui reste à valider — AVANT SIGNATURE

- [ ] **Étendue du mandat.** Ce que l'entreprise prend en charge et ce qui reste au
      client (excavation, services, finitions, cuisine, aménagement extérieur).
- [ ] **Plans « pour construction ».** Tant qu'ils ne le sont pas, les quantités tirées de
      ces feuilles sont provisoires.
- [ ] **Superficies exactes** par étage, à relever sur plan coté définitif.
- [ ] **Version du plan** (§ 1b) : le plan de référence désigné, sa mention vérifiée.
- [ ] **Services municipaux** (§ 1c) : le lot desservi ou non.
- [ ] **Facteur de prix et taux horaire** du dossier : fixés par le Répondant, ou par la personne qui mène le dossier ;
      aucun taux recopié ici.
- [ ] **Choix des revêtements et des couleurs** — change le prix du parement.
- [ ] **Système de chauffage** — souvent absent du plan, entièrement une décision client.
- [ ] **Foyer et cheminée** : modèle, dégagements, qui fournit, qui installe.
- [ ] **Sous-traitants à consulter** pour les gros postes : excavation-fondation, charpente,
      toiture, portes et fenêtres, plomberie, électricité, ventilation. Les fournisseurs : le carnet de la base (Eve) et
      les volets du générateur des demandes de prix ; la copie du carnet, `Equipe_IA\Fichiers vivants\Entreprise\Fournisseurs.md`.
- [ ] **Les choix des notes génériques venus d'autres chantiers** (couleurs, modèles, fibre, vinyle…) : les signaler, ne
      pas les retirer seule.
- [ ] **Ce qui n'a pas reçu de demande de prix** : les corps de métier sans volet ou sans adresse au générateur des
      demandes de prix — leurs demandes, à la main.
- [ ] **Garantie de maison neuve (GCR)** — enregistrement du bâtiment **avant** le début
      des travaux.

### Notes techniques à ne pas oublier au chantier

- [ ]

---

## 4b. La fin des travaux

> Clara écrit ici, avec sa pièce, la date de la fin des travaux (le dernier jour de travail au Bon de travail ;
> l'attestation de réception, datée et signée) et les réserves de l'attestation. Une attestation avec réserves, une
> somme encore due ou une dénonciation reçue : Clara ou Éric le dit à Eve le jour même ; Eve porte la question à la
> personne du rôle, qui fait ouvrir Hélène, l'Avocate.

| La fin des travaux | Sa pièce | L'attestation de réception (signée par le Dirigeant) | Ses réserves | Les délais qu'elle fait courir (la note d'Hélène) |
|---|---|---|---|---|
| pas encore | — | — | — | — |

**Après la fin : la garantie** — les réclamations reçues, chacune avec sa date et sa pièce : aucune.

---

## 5. Principe d'estimation (établi et non négociable)

> **Ce qui est fiable** : l'arithmétique une fois les vrais chiffres fournis, l'organisation
> des documents, la cascade des corrections, et lever les drapeaux.
>
> **Ce qui ne l'est pas** : les prix unitaires estimés et les quantités approximées.
> Une addition parfaite de chiffres croches donne une soumission croche.
>
> **La recette** : gros postes = vraies soumissions fournisseurs · valider les quantités ·
> passer le total au gros bon sens · garder la contingence · relire avant de signer.

---

## 6. Fichiers du dossier

| Fichier | Rôle |
|---|---|
| `03. Soumission Client\CLAUDE.md` · `fichier_vivant_projet.md` | Les règles du dossier · son état, qui fait autorité |
| `03. Soumission Client\Profile_Entrepreneur_Général_legé.txt` | Le profil métier, copie du profil d'`Equipe_IA` |
| `03. Soumission Client\Emails_Fournisseurs.bat` | La pipeline en 5 étapes, jusqu'aux demandes de prix |
| `03. Soumission Client\PDF_ORIGINE.txt` · `releve_plan.md` · `notes_fournisseurs.md` | Le renommage des plans · le relevé brut · les notes aux fournisseurs |
| `04. Contrat\Extras\CLAUDE.md` | Le mode d'emploi des extras : ils se tiennent au module Extras d'Entrepreneur Général |

> ⚠ **Manque au dossier** : [ à tenir à jour ]

---

## Historique

- **v1 ([ AAAA-MM-JJ ])** — Création du dossier à partir du gabarit `Equipe_IA\modeles\gabarit_projet`.
