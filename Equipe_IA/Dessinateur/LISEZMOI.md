# Trousse « Projet Claude CAO » — plans de maison, 3D et estimation (Québec)

Cette trousse donne à Claude le rôle d'un entrepreneur général québécois qui est aussi technologue en architecture et
dessinateur CAO. Elle a produit les deux exemples fournis : `4_EXEMPLE_FICTIF/` et `5_PLAN_TEST/`.

## Démarrage rapide (Windows, Claude Code)

1. Décompressez le .zip au complet, puis ouvrez le dossier.
2. Double-cliquez sur **`DEMARRER_CLAUDE.bat`**. Claude Code s'ouvre dans ce dossier avec Claude Opus 5.5 en effort maximal, lit
   les instructions et résume les priorités ouvertes.
3. À la première ouverture, Claude Code demande si vous faites confiance au dossier et applique vos réglages
   d'autorisation : le lanceur n'en contourne aucun.
4. Demandez votre plan, par exemple :

> Conçois une maison de plain-pied de 28 x 40 pieds avec garage simple attaché, trois chambres, toit à deux versants
> 6/12, revêtement de vinyle.

Il vous faut : [Claude Code](https://claude.com/claude-code) et un compte donnant accès à Opus 5.5 (sinon, remplacez
`claude-opus-5-5` par `opus` dans le lanceur, avec le Bloc-notes), Python 3, Node.js et Internet. Claude installe le
reste dans `_ENV/` à la première utilisation (quelques minutes, environ 1,2 Go).

## Ce que l'assistant sait faire

- **Reconstituer un PDF de plans** en DXF à calques structurés (lignes, remplissages, textes, cartouche remplacé),
  après avoir mesuré l'échelle réelle.
- **Concevoir une maison à partir d'une description ou d'une photo** : il pose d'abord quelques questions, puis
  propose un aménagement justifié du point de vue de la constructibilité.
- **Produire un jeu de feuilles de 22 x 17 po à 3/16" = 1'-0"** (neuf feuilles en plain-pied, onze avec étage) : page de
  garde avec perspectives, plans, fondations, toiture et charpente, élévations, coupes, détails et tableaux.
  - Les cotes sont en pieds-pouces au 1/16".
  - Les DXF comprennent une présentation en espace papier.
  - Le jeu est aussi livré en PDF multipage.
- **Construire le modèle 3D** en DXF (3DFACE) et en GLB, avec un matériau par calque.
- **Produire une page avec trois onglets** (Plan, 3D, Estimation).
- **Préparer une estimation budgétaire cost-plus** à partir du profil Entrepreneur général QC, sur demande :
  - gamme Économique par défaut ;
  - coût de base, majoré de l'administration (3 %), des contingences (12 %) et du profit (15 %) ;
  - TPS et TVQ calculées sur le sous-total HT.
  - ⚠️ **Dans l'équipe IA, Jessica ne chiffre pas** : ses plans sont sans prix (son profil, `_ENTREPRISE\JESSICA.md`).
    Les prix restent à Clara (la soumission client) et à Eve (les demandes de prix), les quantités à Mathieu ; cette
    estimation ne sert que si la trousse CAO est employée seule, hors de l'équipe.
- **Contrôler son travail** : cotes, textes touchés par un trait (mesurés sur l'encre réelle des lettres, accents compris,
  dans l'ordre de tracé), flèches qui croisent une cote, chevauchements, recoupement entre tableau, plans, élévations et 3D,
  test de la page.

## Une trousse qui s'améliore d'une session à l'autre

Le savoir vit dans le dossier, pas dans la mémoire de Claude : il suit donc la trousse quand elle est copiée.

- `CLAUDE.md` : lu automatiquement à chaque session ; il renvoie aux fichiers ci-dessous.
- `1_INSTRUCTIONS_DU_PROJET.txt` : rôle, étapes et règles.
- `3_CONNAISSANCES/STANDARD_MISE_EN_PLAN.md` : le document vivant. Pièges déjà payés, grille de revue visuelle, priorités
  de qualité pour les plans et le rendu 3D, journal des sessions.
- `3_CONNAISSANCES/boite_a_outils/` et `base_etage_toit-en-T.zip` : les scripts, qui reçoivent les correctifs génériques.

À chaque session, Claude choisit 1 à 3 priorités, note les défauts vus et, à la fin, ajoute les leçons, reporte les
correctifs éprouvés sur une copie, consigne les mesures au journal et met les priorités à jour.

## Partager la trousse

Partagez le .zip du dossier, en laissant de côté tout ce qui commence par `_` :

| Élément | Contenu | Partagé |
|---|---|---|
| `_PROJETS/` | vos maisons et les données de vos clients | jamais |
| `_ENV/` | Python et model-viewer installés sur ce poste | jamais |
| `_SAUVEGARDE_*.zip` | vos sauvegardes | jamais |
| tout le reste, exemples compris | la trousse | oui |

Pour refaire l'archive après d'autres sessions, demandez simplement à Claude de préparer un partage.

Chaque entrepreneur qui la reçoit doit :
1. mettre le nom de son entreprise au cartouche (`DESSINATEUR` et `PROJET` en tête de `feuille.py`, paramètres du haut des
   instructions) : l'exemple porte le nom de l'entreprise qui a créé la trousse ;
2. valider les tarifs, les taux CCQ et les articles du Code du profil avant de s'en servir : ils n'ont pas été comparés à
   une source externe.

Chaque copie évolue ensuite de son côté. Pour transmettre vos améliorations, envoyez le standard et les scripts modifiés.

## Utiliser plutôt un projet Claude (sans Claude Code)

1. Créez un projet dans Claude, par exemple sous le nom « CAO ».
2. Collez le contenu de `2_DESCRIPTION_DU_PROJET.txt` dans la description du projet.
3. Collez le contenu de `1_INSTRUCTIONS_DU_PROJET.txt` dans les instructions du projet. Remplacez ensuite les
   paramètres du haut, notamment le nom de votre entreprise comme dessinateur.
4. Ajoutez à la base de connaissances tous les fichiers du dossier `3_CONNAISSANCES/` : 39 fichiers, soit le profil, le
   standard, `base_etage_toit-en-T.zip`, 29 fichiers dans `boite_a_outils` (dont la police) et 7 dans `reconstitution`.
   Si l'interface aplatit les dossiers, ce n'est pas grave : les instructions désignent chaque fichier par son nom.
5. Facultatif : ajoutez `4_EXEMPLE_FICTIF/maison-exemple_feuilles.pdf` comme référence de qualité. N'importez pas
   `5_PLAN_TEST/`, trop lourd.
6. Vérifiez que les instructions sont bien enregistrées : le bouton « Enregistrer » redevient grisé une fois le texte
   sauvegardé.

Ce projet doit pouvoir exécuter du code Python et installer des paquets. Sans exécution de code, l'assistant se limite à
l'analyse, à l'aménagement et à l'estimation. Cette voie n'a pas été réessayée depuis l'ajout de la police et du .zip :
si l'interface refuse un de ces fichiers, dites-le à Claude. Comme la base de connaissances n'est pas modifiable par Claude,
il vous livre à la fin le standard mis à jour, à remplacer vous-même.

## Déroulement attendu

1. L'assistant pose au plus cinq questions courtes.
2. Il propose un aménagement en texte avec les superficies brutes, puis attend votre accord.
3. Il produit le modèle 3D, le jeu de feuilles et la page à onglets, puis demande si vous souhaitez une estimation.

## Personnaliser

- **Cartouche** : le nom du projet, les clients et le dessinateur se trouvent en tête de `feuille.py`, dans les
  constantes `PROJET` et `DESSINATEUR`.
- **Page web** : l'en-tête se trouve dans `page.html.tpl`, sous le sur-titre et les métadonnées.
- **Image d'ambiance** (facultative) : déposez-la sous le nom `out/illustration_soumission_web.jpg` et elle s'affichera
  en tête de l'onglet Estimation. Sans image, la page se construit sans elle. Adaptez sa légende dans `page.html.tpl`.

## Ordre de génération

Depuis le dossier de travail, avec le Python de `_ENV` (standard, section 10) et `estimation.py` dans `scripts/` :

1. `python build3d.py out`
2. `python shots.py` (perspectives, recadrées)
3. Les feuilles, l'une après l'autre : `python plan.py out`, puis `plan2`, `toiture`, `elevations`, `coupes`,
   `details`, `perspectives` et `tableaux` (même commande pour chacune)
4. `python batch.py out`
5. `python controles.py out/A-*.dxf`, puis `python controles_recoupement.py out`
6. `python livrer.py` (dossier de livraison, archives .zip et page HTML)
7. `python tester_page.py chalet-exemple.html captures`
8. Sur demande : `python scripts/estimation.py out --rdc … --etage … --garage … --sous-sol … --toit-plat …` (les cinq
   sont obligatoires, 0 compris), puis de nouveau `python livrer.py`

**Vérifié sous Windows 11**, dans un dossier vierge décompressé de l'archive, avec un environnement neuf : la chaîne
complète, `shots.py` compris, avec un audit DXF à 0 erreur et une page sans erreur, avec ou sans estimation. Sur
l'exemple, le GLB est identique à l'octet et l'estimation identique ; le PDF ne diffère visiblement que par les
perspectives, rendues de nouveau (recadrées à 12 px de marge, contre 30 px à la référence).

Sur l'exemple, `controles.py` signale 25 textes touchés par un trait, 14 flèches qui croisent une cote et 2 chevauchements.
`controles_recoupement.py` y signale 2 écarts. Ce sont des défauts connus des scripts de feuilles de l'exemple, listés au
standard (sections 6 et 14). Ne les reproduisez pas.

Le PDF et le GLB de référence de l'exemple sont ceux de la boîte à outils telle qu'elle est livrée : deux rendus du
même jeu ne diffèrent, sous le seuil de `comparer_pdf.py`, qu'aux quelques motifs de hachure qu'ezdxf décale au hasard
(standard, section 6). Avant de livrer un jeu, `verifier_pdf.py` ouvre chaque page du PDF au rendu ; le .dwg se tire
par `dwg_oda.py` (l'ODA File Converter, facultatif), une fois sa garde des textes justifiés levée (standard, section 6).

## Limites à connaître

- Les plans produits sont des **plans de conception schématiques**. Ils ne comportent ni sceau, ni calcul de structure,
  ni validation au Code de construction. Un professionnel (technologue, architecte ou ingénieur) doit les valider
  avant tout permis ou chantier. Les contrôles automatiques repèrent des incohérences : ils ne valident rien au Code.
- L'estimation est **indicative**. Elle ne comprend aucune plus-value (hiver, Novoclimat, terrain, raccordements) et
  ne remplace pas une soumission. `estimation.py` ne gère que le neuf en gamme Économique et refuse de chiffrer si
  une des cinq superficies manque : indiquez 0 s'il n'y en a pas.
- Le profil mentionne des outils propres à un logiciel de gestion : `calculer_prix_construction`, `creer_lignes_devis`
  et le module métré. Dans un autre environnement, l'assistant applique la même méthode avec `estimation.py`.
- `modele.py` décrit une maison précise. Pour une nouvelle maison, il faut l'adapter, ainsi que `plan.py` : une maison à
  étage a demandé de changer 39 % des lignes. C'est la première priorité du standard.
- Les scripts de `reconstitution/` sont des modèles écrits pour un jeu de cinq feuilles, lus mais non réexécutés lors des
  dernières modifications. La liste des feuilles, l'échelle et la zone du cartouche sont à adapter à chaque PDF.

## Contenu

- `DEMARRER_CLAUDE.bat` : le lanceur ; `CLAUDE.md` : la consigne lue à chaque session.
- `1_INSTRUCTIONS_DU_PROJET.txt`, `2_DESCRIPTION_DU_PROJET.txt` : rôle et description du projet.
- `3_CONNAISSANCES/` : profil, standard de mise en plan et scripts.
  - `boite_a_outils/` : jeu de plans, 3D, contrôles, page et estimation (base de plain-pied).
  - `base_etage_toit-en-T.zip` : mêmes scripts, adaptés à une maison à étage, un toit en T et un terrain en pente.
  - `reconstitution/` : passage d'un PDF au DXF.
- `4_EXEMPLE_FICTIF/` : jeu de neuf feuilles d'exemple en PDF, modèle GLB, deux perspectives et estimation.
- `5_PLAN_TEST/` : jeu de onze feuilles tiré d'une seule photo, avec DXF, modèle 3D, page HTML et sources.

La police ShareTech (`polices/`) est distribuée sous la licence SIL Open Font License, jointe (`OFL.txt`).

Toutes les données des exemples sont fictives (Marie Tremblay et Jean Gagnon, 123 rue des Érables, Ville-Exemple (QC)).
Elles ne sont valides ni pour un permis ni pour un chantier.
