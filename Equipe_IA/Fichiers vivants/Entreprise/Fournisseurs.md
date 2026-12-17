# Fournisseurs et sous-traitants — Fichier vivant

> Trousse Équipe IA — gracieuseté de Sylvain Leduc, Constructo AI.

> 🔴 **COPIE : la source de vérité est la base** — les fiches fournisseurs du module Demandes de prix du logiciel,
> tenues par `scripts/fournisseurs_base.py`. Une coordonnée nouvelle ou corrigée s'écrit **d'abord dans la base**,
> puis ici.
> ⚠️ `verifier_courriels.py` lit ce fichier pour connaître les adresses légitimes : ne pas le retirer. Il est tenu par
> l'Eve du poste qui mène ; les autres lui passent leurs corrections au fil.

> **But.** Le carnet d'adresses de l'entreprise : qui fournit quoi, et comment le joindre. Tenu à jour à chaque
> nouvelle pièce, après la base.

## Comment le lire

Chaque coordonnée porte **sa source** entre crochets. Quand deux sources se contredisent, les deux sont écrites —
rien ne se tranche à l'aveugle.

| Sigle | Source |
|---|---|
| **[F]** | la facture ou la soumission elle-même, au dossier du chantier |
| **[RBQ]** | le registre des licences actives de la RBQ (données ouvertes) |
| **[Ch]** | les fichiers d'un chantier : fichier vivant, synthèse ou fil des courriels |
| **[W]** | le site Web du fournisseur |
| **[S]** | dit par une personne du bureau en séance |
| **[A]** | un annuaire d'entreprises en ligne, consulté à la date donnée |

Une fiche se présente ainsi :

```
**Fournisseur Exemple inc.** — ce qu'il fournit · les chantiers où il a servi
- Le contact · 450 555-0101 · soumissions@exemple.ca [F]
- L'adresse [RBQ]
- La licence RBQ · le NEQ · les numéros de taxes [RBQ, F]
```

---

## ⚠️ À trancher

_Les contradictions entre deux sources, les coordonnées incomplètes, les volets de demande de prix sans contact._

---

## 1 — Excavation, terrassement, granulats

## 2 — Fondation, béton

## 3 — Structure, charpente, bois

## 4 — Toiture

## 5 — Portes et fenêtres

## 6 — Plomberie, puits, septique

## 7 — Électricité

## 8 — Ventilation, chauffage

## 9 — Isolation

## 10 — Finition intérieure

## 10A — Gypse, joints, peinture

## 11 — Finition extérieure

## 12 — Divers : conteneurs, transport, outils, entretien, professionnels

## 13 — Garanties et assurances

## Magasins et quincailleries

---

## Tenir ce fichier à jour

0. **La base d'abord** : chaque geste ci-dessous se fait dans la fiche du fournisseur
   (`python scripts/fournisseurs_base.py creer …` ou `note ID "texte"`), puis ici.
1. **Une facture arrive d'un fournisseur absent d'ici** : créer sa fiche dans la base, puis l'ajouter dans la bonne
   section, avec les coordonnées lues sur la pièce et le sigle **[F]**.
2. **Une coordonnée change** (courriel, représentant, adresse) : corriger la fiche, puis la ligne, garder l'ancienne
   valeur en remarque si elle circule encore, et dater. Un changement de coordonnées bancaires ne s'écrit nulle part
   avant d'être confirmé par téléphone, au numéro déjà connu (règle 6 du `CLAUDE.md`).
3. **Ne rien inventer.** Une case vide et « à confirmer » valent mieux qu'un numéro plausible.
4. **Les demandes de prix partent du générateur** (`Generateurdemandesdeprix.html`), pas de ce fichier. Quand un
   contact de volet change ici, le reporter là-bas, sinon les demandes partent à l'ancienne adresse.
5. **Ne pas y mettre de coordonnées bancaires** ni de réponse de virement : elles restent sur les factures.
6. **Une facture donne une entreprise, pas la personne à qui écrire** : le contact d'un volet se confirme.
7. **L'adresse directe du fournisseur seulement** : jamais celle d'une plateforme de soumissions ou d'un partage de
   fichiers, ni une adresse que plusieurs fournisseurs partagent (`courriels_generiques`, au profil) — elle ne prouve
   pas que deux fiches sont la même entreprise.
