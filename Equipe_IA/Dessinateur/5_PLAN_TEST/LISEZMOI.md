# Plan test : chalet à pignon

Jeu de plans de conception schématique tiré d'une seule photographie, produit avec les scripts de la trousse
« Entrepreneur général » adaptés à cette maison.

**Données fictives : plans d'exemple, non valides pour permis ni pour chantier. Aucun sceau, aucun calcul de structure,
aucune validation au Code : un professionnel doit valider le tout avant tout permis ou chantier.**

## Contenu

- `plan-test_feuilles.pdf` : les 11 feuilles (22 x 17 po, 3/16" = 1'-0").
- `plan-test.html` : page à onglets Plan, 3D et Estimation ; l'onglet 3D charge model-viewer et demande donc Internet.
- `dxf/` : une feuille DXF par dessin, le DXF combiné et les deux perspectives.
- `3d/plan-test.glb` : maquette 3D (Visionneuse 3D de Windows ou https://gltf-viewer.donmccurdy.com).
- `3d/plan-test_3d.dxf` : même maquette en 3DFACE, par calques.
- `sources/` : modèle paramétrique et scripts qui régénèrent le jeu, avec la police Share Tech (licence OFL).

## Ce qui vient de la photo et ce qui est supposé

Estimé sur la photo :
- pignon principal revêtu de cèdre, porche en retrait et auvent, grand vitrage au-dessus de la porte ;
- deux groupes de fenêtres superposés, séparés par un bandeau noir ;
- mur latéral d'acier noir avec deux fenêtres étroites ;
- aile en retrait, cheminée revêtue de pierre, terrasse sur poteaux de bois ;
- fondation de béton apparente et terrain en pente.

Choix de conception, sans appui sur la photo :
- toutes les dimensions, dont l'échelle générale déduite de la largeur de la porte ;
- l'orientation (pignon à l'ouest, terrasse au sud) ;
- tout l'aménagement intérieur, le sous-sol et les façades sud et est ;
- les pentes de 10:12 et de 5:12, le mur nain de 5'-0" et les fermes à ciseaux.

Une photo ne donne aucune cote réelle : le modèle est à valider avant tout usage.

## Régénérer le jeu

Depuis le dossier `sources/`, avec Python 3 et les paquets `ezdxf`, `shapely`, `pymupdf`, `matplotlib`, `pillow` et `playwright`.
Sous Windows, régler d'abord `PYTHONUTF8=1`.

1. `python build3d.py out`
2. `python shots.py` : variable `MV` = chemin de `model-viewer.min.js` 3.5.0 (perspectives recadrées)
3. Une à une, avec l'argument `out` : `plan.py`, `plan2.py`, `toiture.py`, `elevations.py`, `coupes.py`, `details.py`,
   `perspectives.py`, `tableaux.py`
4. `python batch.py out`
5. `python controles.py` suivi des fichiers `out/A-*.dxf` (textes et cotes), puis `python controles_recoupement.py out` (recoupement)
6. `python livrer.py`
