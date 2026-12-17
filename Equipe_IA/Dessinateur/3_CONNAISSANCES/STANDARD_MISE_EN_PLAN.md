# Standard de mise en plan — document vivant

À lire AVANT tout jeu de plans 2D ou modèle 3D. Il complète les instructions du projet et la boîte à outils
`boite_a_outils/` (scripts Python, ezdxf 1.4, shapely, Matplotlib, Playwright). Sources de ce savoir : des fichiers de
savoir sur le dessin DAO et la lecture de plans (non inclus : ils contenaient des données réelles), un jeu de référence de dix feuilles (étude de style
seulement : AUCUNE de ses données n'est reprise), un vérificateur indépendant, un testeur de page, puis chaque session
consignée au journal (section 15).

## 0. Boucle d'amélioration : à appliquer à chaque session
**Au début.** Lire ce document, surtout les priorités (section 14) et le journal (section 15). Retenir 1 à 3 priorités
que le projet permet de traiter et les annoncer en une ligne.

**Pendant.** Noter chaque défaut vu sur un rendu ou signalé par un contrôle, avec sa cause quand elle est établie.
Chaque « texte sur un trait » de `controles.py` se corrige avant de livrer (masque, texte décalé ou rappel déplacé) : un
relecteur les voit tous. Le contrôle ne voit pas les textes posés sur des fermes, un revêtement ou une hachure (§ 6) :
ceux-là se cherchent sur le rendu. Chaque chiffre d'un bilan se lit sur la sortie du jour, jamais dans un rapport
antérieur : « 76 cotes », recopiées, en valaient 75 mesurées.

**À la fin, avant le message final.**
1. Ajouter chaque leçon dans sa section, sous la forme « symptôme → cause → correctif ». Une cause non vérifiée s'écrit
   « cause non établie ».
2. Reporter dans `boite_a_outils/` tout correctif générique. D'abord une sauvegarde (`_SAUVEGARDE_<date>.zip`), puis un
   essai sur une copie : le GLB de l'exemple reste identique à l'octet si la géométrie ne change pas, et
   `comparer_pdf.py` ne montre que des différences expliquées.
3. Ajouter une ligne au journal, avec des mesures et non des impressions.
4. Mettre à jour les priorités : retirer ce qui est réglé, ajouter ce qui a été découvert.
5. Garder ce document court : une règle que l'outil applique désormais seul se résume en une ligne ou disparaît ; une
   règle contredite se corrige, elle ne se double pas.
6. Aucune donnée réelle (client, adresse, plan d'origine, prix négocié, nom de personne) dans ce document, la boîte à
   outils ou le journal : ce dossier se partage entre entrepreneurs.

Si ces fichiers ne sont pas modifiables (base de connaissances d'un projet Claude), livrer à la fin le standard et les
scripts mis à jour, pour remplacement manuel.

## 1. Jeu de feuilles type (22 x 17 po, 3/16" = 1'-0", 1:64 ; 1408 x 1088 unités en pouces réels)
1. A-000 Page de garde : titre du projet, perspectives du 3D, index des feuilles AVEC échelles, notes générales encadrées
   (ombre portée), hypothèses retenues, plan clé (renvois d'élévations « É » et de coupes, bulles d'axes).
2. A-101 Rez-de-chaussée, puis une feuille A-1xx par niveau, fondations, toiture et charpente (versants, pentes, faîtage,
   toits plats et pente d'écoulement, dalots, fermes @ 24" en trait fin, solives, poutres, tableau des fermes et solives,
   liste « points à faire valider par un ingénieur »).
3. A-2xx Élévations, A-3xx Coupes et détails (coupe de mur type 1/2", fermes, solives, escalier développé, TABLEAU DES
   NIVEAUX avec l'origine de chaque valeur), A-401 Tableaux (ouvertures, ouvertures par façade, pièces, types de murs,
   index, légende des symboles).

Numérotation « N DE total » cohérente partout, tirée de `INDEX_FEUILLES` ; index identique sur A-000 et A-401.
Plain-pied : 9 feuilles (`boite_a_outils/`). Maison à étage : 11 feuilles (`base_etage_toit-en-T.zip`).

**Hauteur disponible.** Une demi-feuille offre 526 unités (y_haut = H/2 + 155, y_bas = MARGE + 155), axes à z = -146 sous
le sol. Une maison à étage dépasse cette hauteur en coupe : une coupe par feuille. Vérifier avant de dessiner.

## 2. Cartouche (colonne de droite)
Blocs du haut vers le bas : superficies, notes, légendes ; en bas : dessiné par, SCEAU (« AUCUN SCEAU — document non
scellé : à valider et à sceller par un professionnel »), mention données fictives, projet, révisions, dessin, date,
échelle et feuille. Aucune note interne (nom de fichier, nom de script, convention de prix) sur une feuille.
- Texte du sceau de plus de trois lignes qui déborde du bloc → hauteur fixe de 24 K → hauteur selon le nombre de lignes,
  `max(24, 19,4 + 4,6 × (n − 2)) K`, qui redonne 24 K pour trois lignes (essayé sur un garage d'essai, à reporter).

## 3. Plans d'étage
- Murs en double trait (pas de murs noirs pleins) ; mur porteur hachuré (légende de structure).
- GRILLE D'AXES commune à toutes les feuilles (1-4 en x, A-C en y ; faces extérieures, mur porteur, poutre), bulles aux
  deux bouts en plan, sous la semelle en élévation et en coupe. Les traits d'axe sont des obstacles pour le texte des cotes.
- Repères d'ouvertures encadrés F01…, P01…, B01, FS1… renvoyant au tableau ; dimensions « 120Lx90H » conservées.
- Types de murs en hexagones (M1, M2, C1, C2, F1) renvoyant aux compositions.
- Pièces : nom souligné, dimensions intérieures, aire (calculée = espace libre entre murs, portes fermées) et plafond.
  Dégagements et couloirs : le nom seul, leurs dimensions n'apportent rien et encombrent le plan.
- Cotes : 3 chaînes extérieures (ouvertures, murs et axes, hors tout) + chaînes intérieures de la face extérieure à
  l'axe des cloisons ; échelle graphique sous le titre ; nord.
- Escaliers : « E.B. 14 C.M. » à l'étage du haut, « E.H. 14 C.M. » en bas ; flèche de parcours depuis le niveau du plan.
- Repère de coupe : cercle partagé (numéro / feuille), flèche pleine qui SORT du cercle (jamais par-dessus le texte),
  court trait de coupe épais vers le bâtiment, placé hors des chaînes de cotes : son CENTRE à 31" au moins au-delà de la
  chaîne hors tout, car le rayon (8 K) et le trait (16 K) font 24 K, soit 30,7" à 1:64 (un « 10" » qui ne dit pas d'où
  mesurer ne suffit pas : mesuré au centre, il laisse le trait couper la chaîne).
- Une note qui vise un élément en dedans des chaînes de cotes se pose en dedans (dans la dalle, dans un versant). Venue du
  dehors, sa flèche croise une attache. C'est arrivé sur l'essai : les ancrages d'A-102 et l'avant-toit d'A-103.
- Un symbole de pente posé sur des fermes prend `pente(..., masque=True)`.

Pièges payés :
- Texte de cote illisible → segments trop courts côte à côte dans une chaîne → les fusionner ou repousser le détail sur
  une chaîne intérieure.
- Numéro de repère faux après renumérotation → numéro écrit à la main dans une note → le tirer de `ouvertures()`.
- Valeur fausse dans une note ou un tableau (une marche de 3" au lieu de 4" ; un talon de ferme qui ne donne pas le faîte
  du modèle ; une seule « tête des portes » pour deux hauteurs) → valeur écrite à la main dans le script de la feuille →
  la calculer du modèle (`Z_DALLE - Z_PERRON`, `toit_z`, `ouvertures()`). Trouvé par le vérificateur indépendant.
- Ouverture au mauvais endroit → liste écrite en coordonnées relatives (`X_A0 + 150`) alors que les autres sont absolues
  → une seule convention par liste. Une fraction inattendue dans une cote (ex. 7 3/16") signale souvent cette erreur.
- Attaches d'une chaîne intérieure qui traversent tout le plan → `att` laissé à 0 → une chaîne intérieure prend pour
  `att` sa propre ligne.
- Deux axes joints dans le vide sur une emprise en L → `f.grille` suppose une emprise rectangulaire → chaque axe tracé
  sur son intersection avec l'emprise (shapely), d'un bord à l'autre.

## 4. Élévations et coupes
- Élévations tirées du 3D : `build3d.py` écrit `faces.pkl`, à produire avant les feuilles. PIÈGES PAYÉS :
  1. Les hachures à motif avec îlots (fenêtres) laissent passer les planches dans les vitrages au rendu ezdxf : tracer
     les planches et les bardeaux comme des LINE découpées par shapely (Polygon avec trous), jamais en HATCH à motif.
  2. Ordre de tracé, réglé dans `elevations.py` (`ordre_de_trace`) : pour deux plans qui se recouvrent, le plus éloigné
     d'abord, mesuré à un point de leur recouvrement. Un tri par profondeur moyenne échoue sur une toiture en L ou en T.
     - Poteau et façade perdus → cycle tranché en prenant le plan le moins contraint → composantes fortement connexes :
       hors cycle, ordre strict ; dans un cycle, retour au tri par profondeur, versants après les murs.
     - Matériau qui change d'une génération à l'autre → faces coplanaires sans ordre → ordre stable, celui du tri.
  3. Masques blancs (HATCH plein sur E-REMPLISSAGE) sous les étiquettes et les renvois pour couper les traits.
  4. Terrain en pente : faces vues sous le sol → découper chaque face verticale par le sol à son pied (`region_sol` en
     vues ouest et est, `z_sol(y)` en vues sud et nord ; en vue nord, tout à `z_sol(Y_P1)`). Voir la base à étage.
- Niveaux d'un seul côté, en dehors des chaînes de cotes, avec la valeur depuis le SOL FINI (référence unique ±0'-0") ;
  hauteur du bâtiment cotée ; titres en bas à gauche avec échelle ; description numérotée des matériaux au cartouche.
- Coupes : éléments coupés en trait fort avec poché gris clair, béton en pointillé, vu au-delà en trait fin, caché en
  tirets ; niveaux des deux côtés « +13'-7" (PL. +10'-1") » ; étiquettes de composition ; poutre, colonnes, semelles,
  drain ; escalier vu.
- Coupes : niveaux trop serrés (dalle à +4", sol à 0, dessous du bord à -12") → le libellé du sol fini, sur deux lignes,
  tombait sur le symbole du niveau suivant → libellé sur une seule ligne (option « b1 » de `niveaux()` dans l'essai) et
  symboles décalés.
- Flèche d'une note qui traverse sa 2e ligne → pile « classique » avec une flèche venue d'en bas → pile « auto », qui met
  les lignes du côté opposé à la flèche. La « classique » reste pour la coupe de mur.
- Étiquettes (hexagones T1, M1, D1) posées hors des chaînes de cotes → leurs traits coupaient la chaîne → les poser en
  dedans des chaînes.
- Élévation : chaîne verticale partie du dessous du bord épaissi alors que la cote hors tout part du sol fini →
  incohérence, et petite cote de 4" sans place → la chaîne part du sol fini ; le dessous du bord s'écrit à son repère de
  niveau.
- Ferme en détail : appuis en doubles flèches posées sur les attaches de la cote de portée → triangle plein sous
  l'appui, attaches commencées dessous.
- Trait parasite à l'angle d'un pignon, à la hauteur des fenêtres → cadre de ± 2,4" dans un mur de 4,5" : il dépasse la
  face du mur et se voit de profil → demi-profondeur des cadres bornée à la demi-épaisseur du mur moins 0,1".
- Élévation vue en miroir (l'arrière) : un trait parasite à l'égout sur tout le pignon → le soffite reliait chaque bout
  d'égout au mur de l'autre côté → chaque bout d'égout avec le mur de son côté (à vérifier dans
  `elevations.py`).
- Ce qui rend les toits et les ouvertures mesurables aux élévations (essayé, à reporter) :
  - la pente se pose seule sur chaque versant vu de face (le plan visible, moins ce qui le cache), lue dans le modèle ;
  - un versant sans pente posée appelle une vue partielle, tirée d'une coupe du 3D (un demi-espace) et d'un cadrage ;
  - un repère d'ouverture se vérifie visible : le plan le plus proche au centre de l'ouverture doit être la fenêtre
    elle-même, sinon une aile la cache et l'ouverture va à une vue partielle ;
  - un texte sous un trait de niveau s'écrit à 3,6 K + h sous le trait (`TA.LEFT` pose la ligne de base).

## 5. DXF
- En-tête : $INSUNITS = 1, $LUNITS = 4, $LUPREC = 4, $MEASUREMENT = 0 (motifs impériaux), $DIMSTYLE courant,
  propriété EMPREINTE_MODELE = sha256 de modele.py (identique 2D et 3D).
- Cotes : style COTE64 à traits obliques d'architecte (bloc normalisé), texte en pieds-pouces au 1/16" (fractions
  réduites), posées à l'enregistrement par `poser_cotes`. Le texte évite tout ce qui est tracé : traits, motifs, textes,
  attaches et lignes des autres cotes.
  - Il reste au milieu de sa ligne s'il y tient, sinon il glisse entre ses attaches.
  - Pour une cote trop courte : dehors, au bout LIBRE de sa chaîne, sinon à côté de sa ligne.
  - À défaut, à côté de sa ligne, sur un masque blanc. Ce masque ne cache que le dessin (axes, niveaux, hachures), jamais
    une autre cote.

  Pièges payés :
  - Texte déplacé au-dessus de sa ligne alors qu'il y tenait (« 3'-0" » d'une fenêtre de 36") → ezdxf juge un texte
    « large » à len(texte) × hauteur + 2 flèches, puis le déplace lui-même sans voir ce qui s'y trouve → position
    explicite dès que la largeur réelle de la police tient.
  - Texte d'une petite cote posé sur la ligne de sa voisine → la pose ne voyait que les attaches et les axes → la pose
    voit tout le dessin.
  - Au premier correctif, texte parti à 30" de son segment, qu'on ne rattachait plus à sa cote → glissement sans limite
    → dehors seulement au bout libre d'une chaîne, glissement borné à une demi-largeur, puis masque.
- Calques en couleurs « écran CAO » (cotes cyan, titres jaunes, fenêtres vertes, mobilier magenta, structure orange,
  ACI 7 pour le noir/blanc) ; le PDF est imprimé en noir (tous les calques forcés à ACI 7, sauf les masques blancs).
- Présentation (espace papier) 22 x 17 po par feuille, fenêtre verrouillée à 1:64 sur le calque FENETRES-PRES non
  imprimé ; supprimer « Layout1 ». (Le cadre et le cartouche restent en espace objet : voir priorités.)
- Renvois : lignes de texte toujours du côté opposé à l'arrivée du rappel (option pile="classique" pour la coupe de mur).
- L'encre de la police dépasse sa hauteur : les accents montent à 1,2 h au-dessus de la ligne de base, la cédille descend
  à -0,29 h et les parenthèses à -0,17 h. Les positions de la boîte à outils en tiennent compte :
  - 1re ligne sous l'épaulement d'un renvoi : à 1,5 h ;
  - soulignement de `titre_vue` à 0,55 h, de `titre_local` à 1,05 h, et des titres d'élévation à 0,6 h, sous la ligne de
    base ;
  - interligne des notes du cartouche : 1,6 h ;
  - masque de -0,25 h à 1,25 h autour de la ligne de base.

  Pièges payés :
  - Épaulement d'un renvoi tracé sur le haut de la 2e ligne : 9 notes de la coupe de mur, la rive d'A-103 et le bord
    épaissi d'A-301 → ligne posée à 0,95 h sous le trait, accents à 1,2 h → à 1,5 h.
  - Cédille du Ç sur le soulignement de « FAÇADE SUD » → soulignement à 0,27 h, cédille à 0,29 h → plus bas.
  - Soulignement d'un titre de vue plus court que le titre → `titre_vue` estimait la largeur à 0,52 h par lettre → elle
    se mesure avec `_largeur` (reporté dans la boîte : sur l'exemple, le GLB reste identique à l'octet,
    9 traits de soulignement s'allongent de 21 à 27 %, les contrôles sont identiques ligne pour ligne et le PDF change
    de 0,008 % au plus par page). Reste la base à étage.
  - Texte d'une note caché par le masque de la ligne suivante → masque tracé après le texte du dessus → `renvoi` trace
    tous ses masques, puis tous ses textes.
  - Lettre d'une bulle d'axe coupée par le masque d'une cote → le masque ignorait les textes → un masque de cote ne
    couvre jamais un texte ni un cercle.

## 6. Contrôles automatiques : tous à lancer avant de livrer
`controles.py`, `controles_recoupement.py` et `tester_page.py` rendent un code de sortie non nul en cas d'écart. Un contrôle
réussi ne remplace pas la revue visuelle (section 13).
- `controles.py out/A-*.dxf` : un code de sortie non nul au moindre défaut. Viser 0 partout. Il cherche :
  - le trait visible, de tout calque et motifs de hachure compris (béton, terre, isolant), qui s'approche de l'ENCRE d'un
    texte à moins de 12 % de sa hauteur. L'encre est le contour réel des lettres, accents et cédilles compris, lu par
    `text2path` ; un texte de cote, qui est un MTEXT, passe par un TEXT équivalent. Un trait ne compte pas là où un masque
    blanc tracé après lui, et avant le texte, le cache : c'est l'ordre de tracé du rendu. De 12 à 25 %, le trait est
    signalé « à la limite », sans faire échouer ;
  - le texte caché par un masque tracé après lui ;
  - la flèche de rappel qui croise une cote ou une autre flèche, et tout trait des notes et des repères (C-COMPOSITIONS,
    A-REPERES, A-TEXTE) qui croise une cote ;
  - les textes dont les encres se touchent, et la valeur mesurée de chaque DIMENSION contre son texte forcé.

  Pièges payés :
  - Un contrôle à 0, puis un vérificateur indépendant qui trouve 16 défauts nets → la boîte de la police, réduite de 12 %,
    ne voyait ni un trait tangent au haut des capitales, ni les accents, ni la cédille → contrôle sur l'encre. Il retrouve
    les 16, plus 2 cas que le vérificateur jugeait à la limite ou n'avait pas vus. Une attribution douteuse (deux petites
    cotes voisines) ne se mesure pas : elle reste à la revue.
  - Un « texte sur trait » est un défaut, pas une indication. Un jeu d'essai à 0 chevauchement, mais à 34 textes sur trait,
    a été jugé concluant avec une réserve : « les lignes embarquent sur le texte ». L'ancien contrôle ignorait les masques,
    les fermes, les revêtements, le béton et les motifs. Le nouveau a trouvé sur ce jeu 30 textes sur trait et 9 rappels
    croisés ; ils ont tous été corrigés.
  - Un masque inutile → un trait tracé APRÈS lui (le faîte, sur le texte de la porte d'A-101) → tracer le texte masqué
    après les traits qu'il coupe. Le contrôle le voit désormais.
  - Limite connue : une cote fausse d'exactement × 2 ou × 4 passe (tolérance d'échelle).
- `controles_recoupement.py out` : police et caractères absents, repères et ouvertures entre tableau, plans, élévations
  et 3D, superficies, empreinte, numérotation, mentions, textes hors cadre, porte extérieure sans palier, fenêtre de
  sous-sol masquée ou enterrée, escalier. Il cherche les feuilles par leur titre dans `INDEX_FEUILLES`.
- `tester_page.py page.html captures/` : bureau clair 1200 x 900 et téléphone sombre 400 x 850 ; erreurs, débordements,
  feuilles, zoom, écran CAO, 3D, calques. Regarder ensuite les captures.
- `comparer_pdf.py nouveau.pdf reference.pdf` : non-régression après une modification de la boîte à outils.
  - Page à hachures à motif qui change d'un rendu à l'autre du même DXF (des points du béton décalés de moins de 0,1 pt,
    30 px à 300 ppp) → à chaque rendu, ezdxf 1.4.5 décale au hasard l'origine des lignes de motif (`render/hatching.py` :
    `jiggle_origin=True`, `random.random()`) ; aléa neutralisé, deux rendus sont identiques à l'octet → juger une
    non-régression d'abord aux DXF, entité par entité (handles exclus, motifs et contours des hachures compris), puis au
    PDF, sous le seuil. Un sha256 de PDF ne prouve rien pour ces feuilles.
  - Page de garde changée d'environ 1,4 % → les perspectives de la référence sont recadrées à 30 px de marge, et
    `shots.py` (l. 44-46) recadre à 12 px, la capture brute restant la même (établi par un essai ;
    recoupé ici sur les deux paires : 1692 px de large contre 1656) → un essai à l'identique reprend les perspectives de
    la référence ou recadre à 30 px, ou bien la référence se refait à 12 px. Un essai de l'environnement les refait,
    puis les regarde.
- `verifier_pdf.py jeu.pdf [--png dossier]` : chaque page du PDF ouverte au rendu, avant toute livraison (chaque
  fichier d'une livraison se vérifie). Pour chaque page :
  - le format, 22 x 17 po ;
  - de l'encre au rendu de MuPDF (au moins 0,2 % des pixels) ;
  - chaque tracé, texte et image dans la feuille (`get_bboxlog`, à 1 pt près).

  Un défaut arrête la livraison (code 1). Essayé : il arrête une page blanche, un dessin hors de la feuille et un
  mauvais format, et laisse passer les 9 pages de l'essai du garage. Il ne remplace pas le regard : chaque
  feuille se regarde encore (section 13), les endroits clés de près.
- `dwg_oda.py feuille.dxf feuille.dwg` : le .dwg par l'ODA File Converter (la 2D par l'ODA). Il fait quatre choses :
  - il trouve l'ODA (la variable `ODA_CONVERTER`, puis son installation sous `C:\Program Files\ODA\`) ; sans lui,
    rien ne se fait (code 2) ;
  - il convertit en R2018 sans l'audit de l'ODA ;
  - il n'écrit jamais par-dessus un fichier existant sans son sha256 (`--remplacer`) ;
  - il relit le DWG par l'ODA et compare ses entités à la source, présentation par présentation et type par type.

  **La garde des textes justifiés :** il s'arrête au premier TEXT justifié tant que son code 10 n'est pas calculé. La
  formule est trouvée (plus bas), mais l'outil ne l'applique pas encore : la garde reste. Essayé sur A-101 de l'essai
  du garage :
  - la garde arrête (60 textes justifiés) ;
  - forcé, pour l'essai seulement, la relecture donne 231 entités sur 231 ;
  - un 2e passage refuse d'écrire par-dessus.

  Pièges payés (sans donnée réelle) :
  - **Un PDF de 17 pages blanches, sans aucune erreur.**
    - Cause : avec ezdxf 1.4.5 et le moteur PyMuPDF, `get_replay` transforme l'enregistrement sur place. Un 2e appel
      (l'image, puis le PDF) met le dessin à 72 fois l'échelle, hors de la page.
    - Correctif : un seul tracé par feuille et par moteur, le PDF d'abord, l'image tirée du PDF ; `verifier_pdf.py`
      à chaque livraison.
    - Ici, `feuille.rendu` trace une seule figure Matplotlib (le PNG et le PDF) et le SVG une seule fois : la trousse
      n'est pas touchée. C'est désormais prouvé à chaque livraison.
  - **Un DWG fait d'un DXF d'ezdxf, puis converti par l'ODA, montre ses textes justifiés décalés dans AutoCAD.**
    - Cause : AutoCAD trace un TEXT justifié depuis son point d'insertion (code 10), ezdxf depuis son point
      d'alignement (code 11). `set_placement` met les deux égaux, et la trousse centre ses textes par défaut
      (`feuille.text`).
    - Correctif : calculer le code 10 à partir du code 11. La formule :
      - le long du texte, on recule de k fois la largeur : k = 0 à gauche (72 = 0), ½ au centre (72 = 1 ou 4), 1 à droite
        (72 = 2) ;
      - en travers, on descend de m fois la hauteur : m = 0 sur la ligne de base, ½ au milieu (73 = 2, ou 72 = 4), 1 en
        haut (73 = 3) ;
      - la largeur : `ezdxf.fonts.make_font(police, 1, 1).text_width(mot)`, fois la hauteur (code 40), fois le facteur
        (code 41).
    - Ce qui la soutient : elle redonne les points de 8 221 textes d'un jeu livré. Mais nos outils les avaient posés avec la
      même mesure : ce n'est pas une preuve d'AutoCAD. La preuve viendra d'un texte justifié, retouché puis enregistré
      dans AutoCAD.
    - La même faute revient à chaque révision. La greffe change le mot d'un texte justifié, et le code 10 reste celui de
      l'ancien mot (56 textes d'un jeu). Ni le PDF d'ezdxf, ni la comparaison du .dwg à son DXF ne la
      voient. Donc : le code 10 se recalcule dans le même geste, et le contrôle de livraison mesure celui de tous les
      textes justifiés. Aucun ne doit être à plus de 1/64 po
      de sa place au papier, le long du mot comme en travers ; un écart d'avant la révision se signale, sans y toucher.
    - Tant que `dwg_oda.py` ne fait pas ce calcul, aucun .dwg tiré de la trousse ne se livre.
  - **Un DWG réécrit en entier par ezdxf a ses styles de cote remplis de ses défauts.**
    - Correctif : une révision greffe ses seules valeurs changées dans le DXF binaire de l'ODA. On compare les
      étiquettes brutes à un aller-retour à vide.
    - Ce que l'aller-retour change toujours, même à vide :
      - une rotation nulle d'une insertion et une direction (1, 0, 0) d'un MTEXT sont omises ;
      - l'ordre des fenêtres (code 68) est renuméroté dans certaines présentations ;
      - les objets du style de tableau et un XRECORD de la racine prennent de nouvelles poignées ;
      - le bloc d'une cote retirée est purgé.

      De son côté, ezdxf numérote lui-même les SEQEND qu'il crée au chargement. Tout autre écart arrête la livraison.
    - La feuille active passe de BLOCKS à ENTITIES : deux jeux se comparent par poignée. `$TDUPDATE` d'un DXF sorti de
      l'ODA est l'heure de la conversion, pas celle du dessin.
  - **Une vérification d'existence pointée sur un dossier de réglages a dit « présent » pour un outil absent.**
    - Correctif : elle vise le fichier nommé (`os.path.isfile`), comme `verifier_pdf.py` et `dwg_oda.py`.
  - **Des traits cachés pleins au PDF, dans un plan rendu par ses fenêtres d'espace papier.**
    - Cause : `RenderPipeline2d.get_vp_ltype_scale` (ezdxf 1.4.5) multiplie le motif par 1/échelle. Or l'étape du
      découpage a déjà ramené le trait au papier. À 1:48 et à LTSCALE 0,5, les tirets font 6 po au papier : le trait
      sort plein.
    - Correctif, si PSLTSCALE = 1 sur la présentation : `RenderPipeline2d.get_vp_ltype_scale = lambda self: 1.0`, et
      `Configuration(min_dash_length=0.005)`.
  - **Un type de trait dont chaque élément porte 74 = 4, 75 = 0 et 340 = 0 (une forme vide).**
    - Ezdxf le juge « complexe » et le trace plein. Sa forme simple (49, puis 74 = 0) se rend.
  - **La preuve des tirets.** Avant de dire « des tirets », on fait un gros plan d'un trait caché à pleine résolution, et
    on mesure l'encre le long du trait : environ 64 % pour les TIRETS de la trousse (0,35 de trait sur 0,55), 100 % pour
    un trait plein.
  - **Ce qu'en dit la trousse**, vérifié sur l'essai du garage et sur un jeu livré :
    - `feuille.py` rend le PDF depuis l'espace objet (`draw_layout(msp)`), avec des types de trait simples
      (`linetypes.add(pattern=…)`) et $LTSCALE 12. La fenêtre de sa présentation (une seule, à $PSLTSCALE 0) ne sert
      qu'au DWG. Les deux défauts ne touchent donc pas ses PDF ;
    - mesures à 300 ppp :
      - l'essai du garage : 63,2 % sur un trait caché libre d'A-201, 65,7 % sur A-301 ;
      - le jeu livré : 61 à 64 % sur A-201 et A-202 ;
      - 100 % sur les contours pleins ;
    - les gros plans montrent des tirets nets ;
    - deux traits cachés d'A-201 mesurent 100 % parce qu'ils longent un trait plein : c'est un recouvrement, pas un
      défaut de rendu ;
    - un DWG ou un DXF reçu (une reconstitution, une révision par l'ODA) peut, lui, porter des fenêtres ou une forme
      vide : on le mesure avant de livrer.
- Recherche des données d'origine (grep) sur DXF, SVG, HTML, scripts et noms du .zip.

Résultat connu sur `4_EXEMPLE_FICTIF`, au contrôle par l'encre et à la pose des cotes :
- 25 textes sur trait (dont 16 sur A-103, sur les fermes), 14 rappels croisés (dont 7 sur A-102), 2 chevauchements
  (A-301 : l'accent de « SABLIÈRE » sous sa valeur) et 0 écart de cote ; au recoupement, 2 écarts.
- Ce sont des défauts de ses scripts de feuilles, pas une régression (voir priorités).
- Son PDF de référence date d'avant ces correctifs. `comparer_pdf.py` y montre, aux pages 2 à 9, de 0,08 à 0,8 % des
  pixels changés : les textes de cotes, les soulignements, les lignes des renvois et l'interligne des notes. Le GLB reste
  identique à l'octet.

Résultat connu sur l'exemple de `base_etage_toit-en-T.zip`, au même contrôle :
- avec l'ancienne pose : 94 textes sur trait (l'ancien contrôle en comptait 75) ;
- avec la nouvelle pose : 55 textes sur trait, 18 rappels croisés et 4 chevauchements, 0 écart de cote ; au recoupement,
  0 écart. Le GLB reste identique à l'octet, et les différences du PDF sont de 0,08 à 0,73 % par page.

## 7. Constructibilité relevée par la vérification (à refaire à chaque maison, à faire valider par un professionnel)
- **Le Code, pour tout le dessin.**
  - La règle : le dessin se fait tout entier selon le Code de construction du Québec (la partie 9 du CNB, telle
    qu'adoptée au Québec), pour tout dessin.
  - Avant de livrer, la Jessica revoit tout le dessin contre le Code :
    - les escaliers : la hauteur de marche, le giron, la largeur, l'échappée, les mains courantes ;
    - les garde-corps ;
    - les fenêtres d'évacuation des chambres ;
    - les hauteurs sous plafond ;
    - le reste de la partie 9 qui touche un plan.
  - Les fiches techniques de la GCR d'abord, si l'entreprise est accréditée (`Equipe_IA\GCR - Fiches techniques\`) ;
    l'énergie selon le permis (la partie 11 ; la 9.36).
  - La structure de la partie 9 (les portées, les linteaux, les appuis jusqu'au sol, les fermes et poutrelles au
    fabricant) ; hors des solutions prescrites, le sceau d'un ingénieur ; Paul, l'Ingénieur de l'équipe, quand il est
    ouvert.
  - La liste :
    - chaque non-conformité, avec sa correction et l'article du Code ;
    - une valeur sans article y reste « à confirmer ».
  - Ensuite :
    - un premier jeu se dessine conforme ;
    - une révision se corrige sur le mot de celui qui demande (P14) ;
    - ce qui touche la structure va à Paul, quand il est ouvert, et à la liste « points à faire valider par un ingénieur ».
  - **Les valeurs, avec leur article**, lues au texte : le Code national du bâtiment – Canada 2015 intégrant les
    modifications du Québec (CNRC), division B, partie 9, pour un seul logement. Ce PDF est sous la licence de son
    éditeur : il ne vient pas avec la trousse, il se télécharge (la marche d'installation de l'atelier). L'édition qui
    s'applique se confirme auprès de la municipalité ; une édition plus récente peut entrer en vigueur. Chaque valeur se
    relit à l'article avant de servir.

    | Point | La valeur | L'article (la page) |
    |---|---|---|
    | Escalier : la largeur | 860 mm au moins | 9.8.2.1. 2) et 4) (9-23) |
    | Escalier : l'échappée | 1 950 mm au moins, à la verticale des nez (6'-5" = 1 956 mm) | 9.8.2.2. 3) (9-23) |
    | Palier : la hauteur libre | 1 950 mm au moins | 9.8.6.4. 2) (9-28) |
    | Volée : la hauteur | 3,7 m au plus | 9.8.3.3 (9-24) |
    | Contremarche | 125 à 200 mm | tab. 9.8.4.1 (9-24) |
    | Giron | 255 à 355 mm | tab. 9.8.4.2 (9-25) |
    | L'uniformité | 5 mm entre deux marches voisines, 10 mm dans une volée | 9.8.4.4. 1) et 3) (9-25) |
    | L'escalier du garage d'un logement | les mêmes règles que dans le logement | 9.8.1.2. 1) (9-22) |
    | Palier | aussi large et aussi long que l'escalier | 9.8.6.3. 1) (9-28) |
    | Palier qui « tourne à moins de 90° » (un palier droit) | sa longueur peut s'arrêter à la largeur exigée | 9.8.6.3. 2) (9-28) |
    | Palier entre deux volées de largeurs différentes | la plus petite largeur réelle suffit, si les deux dépassent la largeur exigée | 9.8.6.3. 4) b) (9-28) |
    | Porte sur un escalier | son battant ne déborde pas le palier | 9.8.6.3. 5) (9-28) |
    | Main courante, dans un logement | d'un côté ; aucune jusqu'à 2 contremarches | tab. 9.8.7.1 ; 9.8.7.1. 3) (9-29) |
    | Main courante, dehors | une seule ; aucune jusqu'à 3 contremarches | 9.8.7.1. 3) et 4) (9-29) |
    | Main courante : la hauteur | 865 à 1 070 mm | 9.8.7.4. 2) (9-30) |
    | Main courante : le jeu au mur | 50 mm au moins | 9.8.7.5. 1) (9-30) |
    | Garde-corps : quand | plus de 600 mm de dénivellation | 9.8.8.1. 1) (9-31) |
    | Garde-corps : la hauteur | 900 mm dans le logement, le long des volées, et dehors jusqu'à 1 800 mm du sol ; 1 070 mm au-delà | 9.8.8.3 (9-33) |
    | Garde-corps : les jours | aucune sphère de 100 mm n'y passe, triangles des marches compris | 9.8.8.5. 1) (9-33) |
    | Garde-corps : l'escalade | à plus de 4,2 m, aucune prise entre 140 et 900 mm | 9.8.8.6. 1) (9-33) |
    | Fenêtre ouvrante | une ouverture limitée à 100 mm, sauf si l'appui est à plus de 900 mm, ou le bas de l'ouvrant à moins de 1 800 mm du sol | 9.8.8.1. 4) et 5) (9-31, 9-32) |
    | Évacuation d'une chambre | 0,35 m² dégagés, aucune dimension sous 380 mm | 9.9.10.1. 2) a) (9-47) |
    | Corridor d'entrée | 860 mm au moins | 9.5.4.1. 1) (9-12) |
    | Hauteur sous plafond : 2,1 m | sur l'aire de la pièce, ou au moins : séjour 10,0 m² ; salle à manger 5,2 ; cuisine 3,2 ; chambre des maîtres 4,9 ; autre chambre 3,5 ; salle de bains 2,2. Tout le corridor et toute l'entrée | tab. 9.5.3.1 (9-11, 9-12) |
    | Hauteur sous plafond : les autres pièces aménagées | 2,3 m, sur la pièce ou 2,2 m² | tab. 9.5.3.1 (9-12) |
    | Sous-sol non aménagé | 2,0 m, sous les poutres aussi | tab. 9.5.3.1 (9-12) |

  - **Un article se lit en entier, ses paragraphes voisins compris.** Une exception citée sans sa condition (9.8.6.3. 2),
    sans « à moins de 90° ») a traversé deux révisions ; le palier était 1 1/2" trop court.
  - Ce qui manque encore à ce tableau : les portes (9.5.5), la séparation du garage (9.10.9.16), les avertisseurs
    (9.10.19, 9.32.3.9), les trappes des combles (9.19.2.1). À lire au texte à la prochaine révision qui y touche.
- Un escalier droit doit avoir son palier au bas (le chalet : volée qui butait contre le mur) ; à défaut, escalier en U
  avec palier, murets de 36" autour de la trémie au RDC et murs de cage au sous-sol.
- Palier ou perron à chaque porte extérieure ; garde-corps sur toute rive à plus de 600 mm (23 5/8") : 36", ou 42 1/8"
  (1 070 mm) si la chute dépasse 5'-11" ; mains courantes à 35", d'un seul côté dans un logement, et
  dehors quand l'escalier ne dessert qu'un logement (tab. 9.8.7.1 et 9.8.7.1. 4), p. 9-29). Ailleurs, des deux côtés si
  l'escalier tourne, ou s'il a 1 100 mm de large ou plus.
- Chaque poteau repose sur une dalle ou un pieu sous lui ; battants de portes libres (appareils) ; fenêtres de sous-sol
  non masquées et au-dessus du sol local : sur terrain en pente, retirer celles que le sol enterrerait. Portées de
  solives et linteaux de grandes baies sur la liste de l'ingénieur.
- Une avancée du rez-de-chaussée (un vestibule) ouvre le mur extérieur, et le mur de l'étage passe au-dessus : une poutre
  y est à prévoir. Elle se montre en tirets au plan et va à la liste de l'ingénieur ; le fabricant des poutrelles peut la
  laisser au concepteur.
- Échappée sous une trémie : elle se mesure à la verticale du nez de chaque marche, et le nez est le bord de la marche du
  côté du BAS de l'escalier. Mis de l'autre côté, deux échappées trop basses (5'-9 3/4" et 6'-0 9/16" pour 6'-5")
  passaient pour bonnes ; le vérificateur indépendant les a trouvées. Giron d'un escalier privé : 255 mm au moins
  (CNB), donc 10 1/4" et non 10".
- Fenêtre d'évacuation (CNB 9.9.10.1 : 0,35 m² dégagés, aucune dimension sous 380 mm) : une coulissante n'ouvre qu'un
  volet, environ la moitié de sa largeur moins 3 1/2 à 4 1/2" ; à 36", environ 14 1/2", trop peu. Il en faut de 37 à 40"
  selon le profil, à confirmer chez le fabricant ; un battant passe dès 36".
- Estimation recalculée après chaque changement de superficie (toit plat compris).
- Prix gonflé sans avertissement → valeurs par défaut de l'exemple dans `estimation.py` (`--rdc 1120` seul donnait
  562 700,30 $ au lieu de 321 414,91 $, garage et sous-sol ajoutés) → les cinq superficies sont obligatoires, 0 compris.
  Ne jamais réintroduire de superficie supposée.

## 8. Page web (artéfact unique)
- Onglets Plan, 3D, Estimation ; `[hidden] { display: none !important; }` (sinon `.panneau { display: grid }` empile
  les panneaux et le 3D ne se charge pas) ; `.panneau { align-content: start }`.
- L'estimation reste facultative : sans `out/estimation.json`, la page se construit et l'onglet l'indique.
  Onglet « non produite » alors qu'une estimation existe → texte fixe dans le gabarit → affichage piloté par `EST`, contrôlé
  par `tester_page.py`.
- Bouton « Écran CAO » : CSS par classe SVG (couleurs des calques sur fond sombre, noir → clair, masques blancs → fond).
- Allègement : coordonnées SVG divisées par 10, tracés consécutifs de même classe fusionnés.
- Limite de 16 Mo : l'archive .zip (sans PDF) est intégrée ; le PDF est publié à côté de la page (fichier .pdf servi)
  et ajouté à l'archive au téléchargement avec JSZip 3.10.1 (cdnjs). Un .zip ne peut pas être joint tel quel.
- Hors de claude.ai, le bouton de téléchargement se désactive proprement. L'onglet 3D charge model-viewer : il faut Internet.
- Page d'un autre bâtiment qui affiche la fiche technique de l'exemple, avec un test « aucune anomalie » → fiche, titres
  et vues 3D écrits en dur dans `page.html.tpl` → des marques (`__FICHE__`, `__H1__`, `__VUES3D__`…) remplies par
  `build_page.py` depuis le modèle, et une assertion qu'aucune marque ne reste. Onglets lus dans la page (`TABS`), onglet
  Estimation facultatif ; `tester_page.py` le saute s'il est absent. Essayé sur le garage d'essai, à reporter.

## 9. Organisation du travail
- Trois agents en parallèle ont bien fonctionné : vérificateur indépendant en lecture seule (règle 5, Code, lisibilité),
  dessinateur limité à UN script (sorties dans un dossier séparé), testeur Playwright de la page. Les rapports sont
  vérifiés avant d'être appliqués ; aucun agent ne modifie feuille.py ni modele.py.
- Ordre de régénération : build3d.py out → shots.py (perspectives, recadrées) → plan, plan2, toiture, elevations,
  coupes, details, perspectives, tableaux → batch.py out → controles.py → controles_recoupement.py → livrer.py (archive
  et page) → tester_page.py → verifier_pdf.py (chaque page) → dwg_oda.py (le .dwg, une fois sa garde des textes justifiés levée) →
  publication au même lien.
- Avant de reconstituer ou d'adapter un plan reçu, lire ses notes générales. Une mention de propriété exclusive ou
  d'interdiction de reproduire va à la décision de l'entrepreneur, avant tout dessin : l'accord écrit de l'auteur, ou
  un travail interne dont rien ne sort avant cet accord. Ce n'est pas un avis juridique.
- Un plan reçu :
  - tiré d'un logiciel d'aménagement, il peut être à l'échelle de ses cotes avec des aires écrites plus petites (96 à
    97 %) : mesurer l'intérieur au pixel dans les deux sens contre les cotes, puis une pièce rectangulaire contre son
    aire ; les cotes priment, et l'écart s'écrit sur la feuille ;
  - il s'oriente par les mots de la soumission (« porte double de façade », « côté droit ») : tourné façade en bas, il
    rend lisibles « à droite » et « au fond » ;
  - avant un détail extérieur, lire toutes les feuilles de l'estimation qui touchent l'extérieur : un croquis y peut
    contredire le détail supposé, et le texte d'une soumission peut résumer trop court (une planche de facia, pour tout
    le tour) ;
  - une palette donnée pour une façade ne s'étend pas d'office aux autres murs : la question va à la personne, puisqu'elle
    touche le prix ;
  - le PDF d'un professionnel (architecte, ingénieur) se garde à l'octet près, sous son empreinte : un sceau ou une
    signature numérique ne survit à aucune réécriture (réduction, nettoyage, réenregistrement). On travaille sur une
    copie ;
  - un DWG reçu seul peut arriver incomplet : ses références externes (XREF) et ses polices restent chez son auteur. On
    demande les références liées dans le dessin (« Lier », BIND) et le PDF émis, qui fait foi.
- Livraison bloquée par un fichier ouvert dans une visionneuse de la personne (Windows refuse le déplacement) : déposer
  d'abord la nouvelle révision, ranger l'ancienne quand elle se libère, sans jamais fermer sa fenêtre.
- Un PDF à convertir en DWG ou en DXF :
  - Un PDF de plans peut n'être qu'une image, une version « allégée ». Ses métadonnées (titre, sujet) nomment souvent le
    jeu vectoriel, et le dossier de travail de son auteur peut garder le DWG et le DXF natifs. On les cherche avant de
    vectoriser, puis on les prouve : un PDF de la même livraison à la même empreinte, les présentations dans l'ordre
    des pages, la mesure des cotes contre leur texte.
  - Les annotations ajoutées au PDF (bulles, cotes) vont sur un calque à part, dans l'espace papier.
    - Chaque annotation s'isole (les autres retirées d'une copie), et son apparence se relève : PyMuPDF la donne par
      `get_drawings` et `get_text`.
    - Si le papier de la présentation est la page : x = X/72, y = H − Y/72. On le vérifie d'abord sur les textes du
      cartouche, alignement compris : un texte MIDDLE_LEFT est à une demi-hauteur au-dessus de sa ligne de base.
    - Le fond plein d'une bulle va sur un calque non imprimé. À l'écran, il masque comme au PDF ; imprimé en
      monochrome, il noircirait son texte.
  - Le dessin d'origine se prouve inchangé entité par entité (handles exclus, hachures et blocs compris), les calques
    ajoutés écartés.
  - Un DWG converti par l'ODA avec son audit, puis relu, avait 3 entités de l'espace objet changées et la fenêtre de
    l'espace papier (id 1) passée au calque 0. On convertit donc sans l'audit de l'ODA
    (`odafc.convert(..., audit=False)`), et on audite à la relecture. Le DWG se juge relu par l'ODA, contre le DWG de
    référence relu de même.
  - Dans le rendu d'ezdxf, une bulle pleine de l'espace papier semble ne rien masquer : il trace les fenêtres après
    tout l'espace papier (`_draw_entities`, puis `_draw_viewports`). AutoCAD suit l'ordre de tracé. Un masquage se
    juge donc dans le logiciel cible, pas dans ce rendu.
  - Une largeur de texte se juge à 300 ppp. À 150 ppp, un texte recouvert par le dessin a paru 26 % trop large, alors
    que `text2path` et la boîte du texte au PDF le donnaient juste (1,277 contre 1,287 po).
- **Avant de livrer un dessin** (vérifier en profondeur que tout est propre, professionnel et ordonné) :
  - le regarder comme le destinataire le verra, dans son logiciel. Un DWG se juge comme AutoCAD le trace (section 6,
    le code 10) ;
  - avant et après, le même outil et les mêmes réglages : comparer deux moteurs de rendu ne prouve rien ;
  - ne jamais réécrire un DWG entier par ezdxf. Une révision greffe ses seules valeurs changées dans le DXF binaire de
    l'ODA, au bit, contre un aller-retour à vide ;
  - avant de remplacer un fichier livré, comparer ce qui est sur le disque (son sha256 contre celui de la livraison) :
    le destinataire a pu l'enregistrer entre-temps (c'est arrivé : un DWG réenregistré le lendemain de sa livraison) ;
  - une contre-vérification indépendante avant de livrer : un agent seul, sans les conclusions de la dessinatrice.
    Chaque écart se revoit sur pièce, puis se corrige.
- **Réviser un DWG existant : la liste à cocher.** Elle se coche avant la
  livraison, et se remet à la contre-vérification, sans les conclusions de la dessinatrice.
  - Avant de commencer :
    - [ ] le fichier du dossier comparé à la dernière livraison, entité par entité ; ce que la personne y a changé se liste
          d'abord ;
    - [ ] la liste de ce qui attendait cette révision, chez qui la tient : ce que la précédente a laissé, ce que l'estimateur a
          trouvé en mesurant. Chaque point se relit au dessin avant de se corriger ;
    - [ ] les courriels du client (ses choix de produits et de couleurs) et les papiers du fournisseur (son estimation, ses
          listes, son plan de montage, ses calculs), lus avant d'écrire qu'une pièce manque ou qu'elle est « à concevoir ».
          Six poutres et linteaux sont restés à l'ingénieur (« à concevoir », « à dimensionner ») pendant au moins trois
          révisions, leur section déjà à ses listes ;
    - [ ] les règles qui attendaient « la prochaine révision » (un sceau, une note), recoupées avec la demande ;
    - [ ] une correction hors de la demande se propose avant de se faire ; une valeur ajoutée, même juste, se dit ;
    - [ ] une demande ne se découpe pas sans le mot de la personne : un découpage se propose.
  - Les textes :
    - [ ] l'ancien mot exact, une seule fois ; sinon le script s'arrête et n'écrit rien ;
    - [ ] le mot neuf mesuré dans sa police avant d'être écrit. S'il manque de place, on élargit la colonne ou on le dit :
          un mot dicté se reprend tel quel, et un texte raccourci peut perdre un renseignement ;
    - [ ] le code 10 d'un texte justifié, refait (section 6) ;
    - [ ] une valeur, un nom ou un numéro changé, cherché dans tout le DXF et sur chaque feuille qui le cite ;
    - [ ] un ajout, chaque libellé compris, passe aussi par le contrôle de place. Une place libre n'est pas toujours la
          bonne : on regarde autour, et sous la « dernière ligne » d'une légende ou d'un tableau ;
    - [ ] une phrase corrigée se relit en entier contre le dessin, pas seulement le mot changé : sa fin peut parler d'un
          autre objet, que la correction rend faux ;
    - [ ] un nombre écrit dans une note ou une liste (un compte, une longueur, une surface) se refait au dessin du jour. Un
          nombre repris de l'original se dit « au plan d'origine » : sans ces mots, il se lit comme le nôtre ;
    - [ ] une hauteur ou une largeur dit d'où elle part (dehors ou dedans, l'ossature ou le gypse) : le même mur, coté de deux
          façons sur deux feuilles, se lit comme deux murs ;
    - [ ] nos numéros internes (une tâche, un courriel, un relais) n'entrent sur aucune feuille : le plan va chez le
          fournisseur et à la Ville. On les cherche dans toutes les chaînes du fichier, les
          calques, les blocs et les propriétés compris. Les renvois d'une liste du plan à une autre restent ;
    - [ ] une forme remplacée (des marches devenues un palier, un muret devenu une cloison) : son ancien nom, dans les
          notes de toutes les feuilles, et son ancien trait.
  - Les objets :
    - [ ] un objet déplacé, fermé ou retiré, cherché sur chaque feuille qui le montre : plan, tirets d'un autre plan,
          plafond, coupe, élévation, détail, et aux tableaux (les pièces, les portes, les fenêtres) ;
    - [ ] une entité retirée est aussi citée ailleurs : la table d'ordre, la liste des insertions de son bloc ;
    - [ ] une hachure copiée garde ses anciens sommets ; un matériau partagé par deux objets les change tous les deux ;
    - [ ] une coupe qui passe à quelques pouces d'un faîte change avec le toit voisin ;
    - [ ] chaque coupe relue au plan, le long de son trait : chaque ouverture qu'elle coupe y est, et chaque mur plein du
          plan y est plein. Comparer une révision à la précédente ne le montre pas : une coupe a gardé une fenêtre disparue
          pendant au moins trois révisions. Sous terre aussi : chaque drain et chaque semelle qu'elle dessine
          est au plan des fondations ;
    - [ ] chaque fenêtre du plan porte son repère à l'élévation ;
    - [ ] chaque élévation relue au plan de CHAQUE étage : un trait de mur tombe sur un coin du mur de son étage, pas de
          celui d'en dessous, et le revêtement de chaque bande suit la légende et l'original. Un mur d'étage avancé de la
          largeur du débord est resté dans plusieurs révisions ; l'estimateur l'a trouvé ;
    - [ ] un toit bas qui passe sous le débord d'un toit plus haut se dessine jusqu'au mur, aux élévations : le plan des
          toits, vu de dessus, en cache le bout ;
    - [ ] un poteau, sa semelle et l'appui du fabricant : à la même place sur chaque feuille et au plan de montage ;
    - [ ] les poutres, dans les deux sens : chacune de celles du plan est aux listes du fabricant ou à la liste de
          l'ingénieur, et chacune de celles du fabricant est au plan, en tirets.
  - Les cotes :
    - [ ] chaque cote changée dit la distance qu'elle mesure ;
    - [ ] chaque bout d'une cote de baie tombe sur un jambage, un centre de baie ou un coin de mur du plan. Une cote peut
          mesurer juste et ne rien coter : une chaîne est restée à l'ancienne fenêtre pendant au moins trois révisions, au
          bon total. Après une baie déplacée ou remplacée, toutes les chaînes de son mur se relisent ;
    - [ ] aucune cote n'est restée accrochée à un trait déplacé : on cherche celles dont un point (10, 13 ou 14) tombe sur
          une coordonnée d'avant, sur toutes les feuilles ;
    - [ ] la chaîne de cotes d'un fabricant, lue jusqu'au bout : elle dit de quelle face part sa cote ;
    - [ ] une largeur entre murs, mesurée sur la feuille du niveau en cause.
  - Le rendu :
    - [ ] chaque texte et chaque trait changés, contre tout ce qu'ils touchent, presque contacts compris. La marge suit la
          hauteur du texte. Le contrôle s'essaie d'abord avec des pièges ;
    - [ ] un rappel mené dans un aplat noir ne se voit pas : on le regarde ;
    - [ ] un calque non imprimé (code 290 = 0), qu'ezdxf trace quand même : filtré, les fenêtres exemptées ;
    - [ ] les pages comparées à celles d'avant, rendues par le même moteur : rien ne change hors des endroits voulus.
  - Les comptes :
    - [ ] la liste des changements écrite avant la contre-vérification, et recoupée avec le journal de la greffe ;
    - [ ] un compte qui ne ferme pas est une alarme (`zip` avec `bbox.multi_flat` saute un TEXT vide et décale tout) ;
    - [ ] une cote se compare sans sa poignée, son propriétaire ni son bloc anonyme (`*Dn`) ; `doc.blocks` compte aussi les
          espaces (`is_any_layout`) ;
    - [ ] aucune barre inverse dans un heredoc ; les caractères de contrôle cherchés dans les textes écrits.
- **Le plan et la soumission disent la même chose** :
  - la charge d'une structure fournie (fermes, poutrelles, poutres) ne se chiffre pas au plan : il dit ce qu'on pose, et
    la charge est au fournisseur et à son ingénieur ;
  - un ouvrage que le client fait ou fournit ne s'efface pas du plan : il s'y écrit « par le client, non inclus ».
- **Autres leçons** :
  - Le jeu :
    - une révision de textes seulement se refait sans le 3D, puis se prouve au pixel, feuille par feuille ; un petit
      changement se rend seul, si les autres feuilles sont prouvées inchangées ;
    - les notes internes vivent dans un bloc qu'un drapeau retire avant la sortie ; ce qui sort du plan du client se liste ;
    - les fichiers au nom de l'ancienne révision se renomment avant la livraison ;
    - dans un tableau serré, une parenthèse descend sous la ligne de base et touche le trait du bas ;
    - une polyligne refaite par ses sommets sort ouverte si on oublie de la fermer ;
    - une greffe qui change avant d'ajouter se fait en temps : on ne change jamais une entité ajoutée dans la même passe.
      Deux constructions qui ajoutent des entités se comparent par leur contenu, sans leurs poignées ;
    - sur un avant-après, une teinte montre ce qui change ; un cadre barre les lignes voisines.
  - Les fichiers :
    - un .zip : `z.write(fichier)`, plutôt que `z.writestr` ;
    - sous Windows, `open(p, "w")` écrit des fins de ligne CRLF : `newline="\n"`, ou lire et écrire en binaire ;
    - un fichier écrit à la minute d'une panne ou d'une coupure se relit avant de servir : ouvert, ses pages comptées,
      chacune regardée ;
    - un PDF : `set_metadata({})` vide les propriétés, mais MuPDF écrit son nom dans les octets : les vérifier aussi.
  - La preuve et les mots :
    - une preuve tirée de ses propres outils ne prouve rien d'un autre logiciel ; ce qui est calculé ne se dit pas « vu » ;
    - une annonce dit ce qui est fait et lu, jamais ce qui est prévu ;
    - une correction qui attend un oui se prépare et s'essaie à part ; le oui arrivé, ses mots se relisent avant le rendu :
      la réponse peut en demander d'autres ;
    - en attendant une réponse, deux versions complètes, avec et sans la correction, chacune contrôlée : la réponse
      arrivée, la bonne part sans attendre ;
    - un numéro de note ou de point cité dans un document se relit au dessin, jamais de mémoire ;
    - un outil ne s'explique pas sans être relu ;
    - un agent qui n'écrit plus rien depuis 45 minutes s'arrête.
- **Les outils** :
  - la 2D par l'ODA : `dwg_oda.py` pour un jeu neuf ; l'aller-retour en DXF binaire pour une révision ;
  - la 3D par Blender, en portable (facultatif, à installer par la personne du poste). La recette
    de la trousse (le modèle et le GLB faits par Blender, model-viewer pour la page) reste à écrire et à essayer sur
    l'essai du garage. Jusque-là, `build3d.py` (build123d) reste la recette, et son GLB se dit « fait par build123d ».
- **La livraison finale** :
  - chaque fichier vérifié, le PDF page par page (`verifier_pdf.py`, puis le regard) ;
  - au fil, pour Eve : le .dwg, le PDF des plans, les images avant et après, la liste des changements (feuille par
    feuille, qui l'a demandé, sa source), ce qui a été vu sans être corrigé, les erreurs avec leur cause ;
  - **le dossier du client, dès que le plan est fini** : la
    révision dans le nom, en .dwg et en .pdf, en plus du dépôt. Le plan de référence ne change qu'à la désignation de la
    chargée de projet, après la vérification de l'entrepreneur ; d'ici là, l'ancien reste la référence :
    - les octets mêmes du dépôt, sans rien écraser ; le nom suit le modèle du dossier, à la révision suivante ;
    - les documents à côté du plan, sans sous-dossier, au nom du plan, puis « - » et le document ;
  - l'entrepreneur la vérifie le jour même ; s'il corrige, une nouvelle révision.

## 10. Démarrage de session (Windows et Claude Code)
Tout ce qui commence par `_` à la racine reste sur le poste et ne se partage jamais : `_ENV/` (environnement),
`_PROJETS/<nom>/` (chaque maison), `_SAUVEGARDE_*.zip`. Le dossier `.claude/` (les réglages de Claude Code propres au poste)
reste aussi sur le poste. Réutiliser `_ENV/` s'il existe déjà.
```
python -m venv _ENV\venv
_ENV\venv\Scripts\python -m pip install -r 3_CONNAISSANCES\boite_a_outils\requirements.txt
set PLAYWRIGHT_BROWSERS_PATH=<trousse>\_ENV\pw
_ENV\venv\Scripts\python -m playwright install chromium
mkdir _ENV\mv & cd _ENV\mv & npm init -y & npm install @google/model-viewer@3.5.0
set MV=<trousse>\_ENV\mv\node_modules\@google\model-viewer\dist\model-viewer.min.js
set PYTHONUTF8=1
```
Choix de la base, copiée dans `_PROJETS/<nom>/` et jamais modifiée sur place : `boite_a_outils/` (plain-pied, toit à
versants, `estimation.py` à placer dans `scripts/`) ou `base_etage_toit-en-T.zip` (étage, toit en T, terrain en pente).

Pièges payés :
- Installation hors du dossier, dans le profil de l'utilisateur → npm remonte jusqu'au premier `package.json` trouvé →
  `npm init -y` d'abord, dans `_ENV\mv`.
- Texte trop large, contrôles faussés → `ShareTech.ttf` absente, repli silencieux sur Arial (31 % plus large) → le
  fichier doit porter exactement ce nom, dans `polices/` ; `feuille.py` avertit, le recoupement échoue.
- Page au texte illisible (`Rez-de-chauss\xe9e`) → Python écrit en cp1252 sous Windows → `PYTHONUTF8=1` et
  `encoding="utf-8"` à chaque ouverture de fichier texte.
- `python3` introuvable ou boutique Microsoft → alias WindowsApps → appeler le Python du venv par son chemin.
- `unexpected EOF` dans le shell → script à nombreux guillemets dans un heredoc → l'écrire dans un fichier.
- Octet de contrôle dans un fichier en ajout seul → une barre oblique inverse suivie de chiffres (« \0NN ») avalée par un
  heredoc du Bash du poste, jusque dans le Python transporté → tout texte qui porte une barre oblique inverse s'écrit par
  un fichier (l'outil Write), ou avec des barres obliques.
- `page.goto` de Playwright en délai dépassé → un gestionnaire de route à deux paramètres (`async def route(r, orb=orb)`)
  reçoit (route, requête), et la page n'est jamais servie → une fermeture à un seul paramètre, comme `mk(orb)` dans
  `shots.py`.

## 11. Dessiner à partir d'une photo
- Échelle tirée d'un objet connu et notée aux hypothèses (porte de 36" : mesurer sa largeur en pixels, en déduire po/px).
  Une porte standard (30 x 80, rapport 2,67) donne aussi la hauteur des murs ; un chiffre écrit ailleurs qui la
  contredit (« 10' » pour environ 7'-10") va à la personne.
- Séparer le visible du supposé. A-000 le dit : dimensions, pentes et aménagement sont des choix de conception ; les
  façades cachées sont des propositions ; le terrain est estimé ; orientation supposée.
- Matériaux selon la photo, chiffrage en gamme Économique, indices de gamme supérieure listés.
- Faire le 3D d'abord, le rendre sous le même angle que la photo, comparer, corriger, puis seulement dessiner les feuilles.
- Vérifier d'abord que la photo en est une. Le piège : des « photos » des façades d'une même maison, où un élément
  change de place ou disparaît d'une vue à l'autre → des images générées par IA (le
  manifeste C2PA du fichier : `trainedAlgorithmicMedia`) → lire le manifeste (`c2pa`, `digitalSourceType`) et croiser
  les vues avant d'en tirer une échelle. Une image générée donne un style, jamais des cotes.

## 12. Modèle 3D
Orbite de model-viewer avec ce modèle : 0deg = sud, 90deg = est, 180deg = nord, -90deg = ouest ; le 2e angle part de la
verticale ; champ de 26deg, environ 45 m pour une maison de cette taille. Toujours contrôler deux vues opposées.

Pièges payés :
- Surfaces qui scintillent à l'orbite → faces coplanaires → un seul propriétaire par angle de mur ; planchers en retrait
  de 4,5" de la face extérieure sur TOUTES leurs rives, retraits de façade compris ; murs intérieurs arrêtés avant la face
  extérieure ; rives de toit à l'extérieur de la plaque (`for x in (r["x0"] - EP_R, r["x1"])`).
- Bande du mauvais matériau à un angle → l'about du mur perpendiculaire garde son revêtement (l'exemple : about de 9" en
  bois sur la façade de pierre) → même règle du propriétaire unique.
- Rayures au coin d'un porche → plaque de plancher affleurant un mur en retrait → la reculer de 4,5".
- Pan gris au bord du terrain → fondation vue sous le bord d'un terrain en feuille mince → terrain en bloc plein : jupes
  sur les quatre côtés et fond sous la semelle la plus basse.
- Toiture en T : plaques convexes sous la fonction du versant (`plaque(layer, pts, zf, e)`), aile bornée par la noue
  (`y_noue(x)`) : voir `build3d.py` de la base à étage.
- Rives rayées à l'orbite → planches de rive posées sur la face d'about du versant (`for x in (r["x0"], r["x1"] - 1.0)`
  dans la base de plain-pied) → les poser à l'extérieur (`r["x0"] - 1.0`, `r["x1"]`), comme dans la base à étage.
- GLB invalide → calque sans face : accesseur vide, min et max impossibles → omettre les calques vides du GLB.
- Planches de rive qui flottent quand la page masque le toit → posées sur un calque de cadres → calque `A-TOIT-RIVES` ;
  la page masque tout calque dont le nom commence par `A-TOIT`.
- Faîtes trop bas de 1 à 2 pi, garage trop bas de 30" → hauteur du toit tirée de la sablière → l'égout écrit d'une
  élévation est le dessus du fascia, au bout du débord : à la face du mur, le toit est plus haut de « débord x pente ».
  Lire l'égout de chaque toit sur l'élévation ; un toit à fermes habitables peut avoir son égout bien au-dessus de la
  sablière de son volume. Contrôle : les faîtes calculés retombent sur les faîtes mesurés, à moins de 1".
- Pignon qui sort du toit voisin, sans mur dessous → croupe d'origine changée en pignon à côté d'un volume dont le versant
  est dans son plan → garder la croupe là où le toit voisin la prolonge ; un pignon seulement où le mur monte dessous.
- Barre sombre devant un pignon (esquisse en prismes de toit superposés) → le débord d'un toit partait au même plan que
  le mur-pignon voisin et le traversait → faire partir ce toit derrière le pignon (au plan, son égout y est caché).
- Vues trop loin, puis trop près, en changeant le champ (50°) et la distance de model-viewer, puis `min-camera-orbit`
  (cause non établie) → garder le cadre de `shots.py` (26°, 1600 x 1000, environ 50 m) et recadrer sur le modèle sans
  terrain. Une piste : un grand bloc de terrain dans le GLB tient la caméra
  hors de sa sphère englobante (rayon minimal « auto »), et les vues restent minuscules quelle que soit la distance →
  pas de terrain dans le GLB des perspectives (ou un petit bloc), `camera-target` au centre du bâtiment.
- Toits en volumes (un moteur de toit, essayé) :
  - des pignons parallèles côte à côte font des noues horizontales, ou un toit qui s'égoutte contre le mur d'un volume
    plus haut → un toit principal à faîte parallèle à la façade, et des pignons transversaux qui le croisent par de
    vraies noues en pente ;
  - fausse corniche → un pignon transversal dont l'égout est dans le plan du mur-pignon du toit principal prolonge la
    dalle cachée sous le débord du toit plus haut → ce bout du toit principal en croupe, dans le plan du versant du
    pignon ;
  - bande de toit à travers un pignon transversal posé au nu de l'égout principal → son débord de rive plus court que
    celui de l'égout → pignon en saillie jusqu'au bout du débord (débord 0), ou débords égaux ;
  - pignon qui ressort derrière le faîte principal → son volume va plus loin que ce faîte → l'arrêter au faîte (débord
    arrière 0) ;
  - fascia de niveau entre deux pentes : débord à 12/12 = débord à 8/12 × (8/12) / (12/12), soit 18" → 12".

## 13. Revue visuelle : ouvrir les images à chaque génération
Feuilles, rasterisées à environ 110 ppp :
- [ ] Rien ne touche le cadre ; aucun texte coupé ; aucun carré vide (caractère absent de la police).
- [ ] Chaque cote se lit sans croiser un mur ; chaînes non serrées ; bulles d'axes alignées d'une feuille à l'autre.
- [ ] Chaque ouverture tombe au même endroit en plan et en élévation, avec le même repère.
- [ ] Élévations : sol continu, rien de visible sous le sol, aucun mur sur l'avant-toit, matériaux justes aux angles.
- [ ] Coupes : niveaux, semelles, escalier et palier cohérents avec le plan.
- [ ] Une porte extérieure donne sur un palier ; une rive haute a son garde-corps.
- [ ] Aucun battant de porte sur un appareil, un comptoir ou une autre porte ; un réfrigérateur libre de comptoir ; une
      ouverture brute, un seul repère (une porte et ses vitrages latéraux comprises). Le contrôle à 0 n'a vu aucun de ces
      cas déjà vu : la revue par zooms et la relecture des tableaux les ont trouvés.

Modèle 3D, en orbite complète et toit masqué :
- [ ] Silhouette, proportions, ouvertures et matériaux fidèles à la source, sous le même angle.
- [ ] Aucun scintillement, trou, face inversée, ni fondation visible sous le terrain.
- [ ] Intérieur plausible à travers les vitrages ; escaliers et planchers aux bons niveaux.

## 14. Priorités ouvertes
Plans :
- [ ] **D'abord : aucune ligne sur un texte** (la réserve faite à un jeu d'essai : « les lignes embarquent sur le texte »).
      - Le contrôle et la pose des cotes sont faits et reportés dans la boîte, et le jeu d'essai est à 0.
      - Reste les scripts de feuilles de l'exemple : 25 textes sur trait, 14 rappels croisés et 2 chevauchements
        (section 6). Ses `coupes.py` et `elevations.py` gardent les défauts corrigés sur l'essai : valeur de niveau trop
        près de son libellé, soulignement des titres d'élévation.
      - `base_etage_toit-en-T.zip` a reçu le même contrôle et la même pose. Il reste les défauts de ses scripts
        de feuilles : 55 textes sur trait, 18 rappels croisés et 4 chevauchements (section 6).
      - Faire tracer les textes masqués en dernier, juste avant les cotes, plutôt que d'en déplacer l'appel dans chaque
        script.
- [ ] Générer cotes et repères depuis le modèle. Une nouvelle maison à étage a exigé de changer 39 % des lignes
      (86 % de `plan.py`, 68 % de `modele.py`) : c'est le principal gain de temps et de qualité. Un garage d'essai, plus
      simple que l'exemple, a fait réécrire de 39 à 80 % des scripts de feuilles (`plan2.py` 80 %, `toiture.py` 52 %,
      `plan.py` 51 %, `coupes.py` 44 %) : les feuilles sont écrites pour l'exemple, pas pour le modèle.
- [ ] Reporter dans `boite_a_outils/` (sauvegarde, puis essai sur une copie) les correctifs génériques essayés sur le
      garage d'essai : rives hors du versant ; cadres bornés dans un mur mince ; calques vides omis du GLB ; hauteur du
      bloc du sceau ; `MUR_ABRI` et `CLOISONS` facultatifs (`plan_geom.py`) ; genre « garage » (3D, nomenclature,
      recoupement) ; noms des fichiers dans `feuille.py` (`NOM_PROJET`, `NOM_3D`) au lieu de six scripts. S'y ajoutent :
      `titre_vue` mesuré par `_largeur` dans la base à étage (fait dans la boîte, § 5) ; chaque bout
      d'égout avec le mur de son côté dans les
      élévations en miroir (§ 4, à vérifier) ; la marge de recadrage de `shots.py` contre celle de la référence (§ 6) ;
      le centre des repères de coupe à 31" au moins de la chaîne hors tout (§ 3), à vérifier sur l'exemple ; le moteur
      de toit écrit sur des volumes fictifs (volumes rectangulaires d'équerre, 156 contrôles sur 156), à joindre à la
      boîte.
- [ ] Rendre facultatif ce qui est propre à l'exemple : `bloc_legende_structure()` (« 2"X6" @ 16" C/C » en dur), les
      semelles et les pieux de `vue()` (élévations), les éléments du chalet dans `build3d.py` (terrasse, abri, cheminée).
- [ ] Mobilier piloté par les données : la liste `MOBILIER` de `modele.py` n'est lue par aucun script.
- [ ] Gabarit de page sans données en dur : `page.html.tpl` et les titres de `build_page.py` sont propres à l'exemple.
- [ ] `feuille.py` : le tableau des révisions a quatre lignes fixes. Au-delà : `rows = max(4, len(REVISIONS) + 1)` et
      `hr = 34 * K * rows / 4` (essayé sur un jeu livré). Sauvegarde, puis essai sur une copie.
- [ ] `dwg_oda.py` : poser lui-même le code 10 (la formule du § 6), puis lever sa garde des textes justifiés. Sauvegarde,
      puis essai sur une copie, et un texte justifié vérifié à l'écran d'AutoCAD.
- [ ] Le contrôle de tous les textes justifiés, dans la boîte (aujourd'hui, un script de projet).
- [ ] `controles.py` : refuser les cotes fausses de × 2 et × 4. Les masques, eux, sont déjà lus.
- [ ] Un `comparer_dxf.py` dans la boîte : les DXF comparés entité par entité, handles exclus, motifs et contours des
      hachures compris. Faite à la main, cette comparaison a départagé un écart de rendu PDF d'un vrai
      changement. Adaptée et essayée : un DXF à présentations contre sa source, les calques
      ajoutés écartés par leur préfixe. À reporter, après sauvegarde et essai sur une copie.
- [ ] Neutraliser l'aléa des hachures pendant un rendu de contrôle (une graine fixe pour `random` dans `rendu()`), pour
      que deux rendus du même DXF se comparent au pixel. Sauvegarde, puis essai sur une copie.
- [ ] Ce qu'un estimateur a demandé en relisant un jeu d'essai :
      - **Un PDF où l'on peut chercher.** Matplotlib trace les lettres en contours, et le PDF n'a aucun mot. Il faut y ajouter
        une couche de texte invisible (mode de rendu 3, comme l'OCR). La couche suit quatre règles :
        - la même chaîne, signes compris ;
        - un objet texte par étiquette ou par cote ;
        - le même endroit, la même taille et le même sens, cotes verticales comprises ;
        - de l'Helvetica, sans l'incorporer.
      - **`DIMLFAC` = 1/g pour les cotes des détails à une autre échelle**, pour que leur mesure égale la cote. Le contrôle
        s'en sert, ce qui règle aussi les × 2 et × 4 ; il lit les textes dérogés (« 24'-0" (PORTÉE) », « TALON ≈ 8" »).
      - **Un calque par élément, au même nom sur toutes les feuilles.** Les murs vont sur `A-MURS-EXT`, en tirets quand ils
        sont en projection, et non sur `A-TOIT-PROJ`. Le plan clé d'A-000, au 1/16", a son propre calque. Les boulons
        d'ancrage vont sur un calque à eux, pas sur `S-PIEUX` : son nom fait supposer des pieux.
      - **Écrire ce qui est absent par choix** : l'isolant et le pare-vapeur sous la dalle, les gouttières, la ventilation,
        l'excavation. Sinon, les défauts des recettes du métré sortent des produits que le plan ne dit pas.
      - Écrire aussi l'épaisseur de la pierre sous un bord épaissi, et la composition d'un palier (« 4" » se lisait comme
        une épaisseur ou comme la marche sous le seuil). Ajouter au tableau des compositions le soffite, le facia, la rive et
        la finition des ouvertures.
      - Écrire les montants précoupés et les ouvertures brutes, comme supposés, et la référence des cotes extérieures (la
        face du parement).
      - Numéroter les renvois des élévations sans trou, avec leur légende au cartouche. Écrire une même note de la même
        façon d'une feuille à l'autre. Nommer à la révision les feuilles qui changent.
      - Calculer `$EXTMIN` et `$EXTMAX` : ezdxf les remet à 1e+20 à l'enregistrement.
- [ ] **Mesurable aux élévations.** Un estimateur mesure désormais les toits et compte les ouvertures extérieures sur les
      élévations, un point par ouverture vue de face :
      - la pente de chaque versant, lue dans le modèle, s'écrit sur chaque élévation qui le montre de face, et au plan de
        toiture. Le recoupement vérifie que les deux concordent. Aujourd'hui, `elevations.py` ne l'écrit que sur deux
        élévations, à une valeur écrite à la main ;
      - un versant ou une ouverture qu'aucune élévation ne montre de face reçoit une vue partielle de face, à l'échelle des
        élévations : pente, égout, cote de niveau, repère, renvoi au plan de toiture. Jamais un repère posé sur l'aile qui
        cache l'ouverture : il irait au compte de la mauvaise façade ;
      - `controles_recoupement.py` vérifie aussi le sens « élévation → tableau » (chaque repère d'une élévation appartient
        à cette façade), « une seule fois » au lieu de « au moins une fois », et la porte de garage parmi les portes
        extérieures. Une ouverture brute porte un seul repère, quel que soit le nombre de châssis.
      - Fait une fois, dans les scripts d'un projet (à reporter après sauvegarde et essai sur une copie) :
        la pente posée sur chaque versant vu de face, deux vues partielles tirées d'une coupe du 3D, les repères vérifiés
        visibles (§ 4), et un recoupement à façades nommées (AVANT, ARRIÈRE, GAUCHE, DROITE), dans les deux sens, le
        garage hors de l'aire brute.
- [ ] Feuille d'implantation et cotes intérieures plus complètes.
- [ ] Cadre et cartouche en espace papier.
- [ ] Défauts de l'exemple, à ne pas reproduire : porte P03 donnant sur 3'-6" de vide sans marches ; FS6 sous la terrasse ;
      A-103 annonce 22 solives pour 19 dessinées et son PDF fourni imprime « ≈ » en carré vide ; A-302 : cotes de portée et de
      hors-tout superposées.

Rendu 3D :
- [ ] Textures et UV : planches, pierre, tôle. Les matériaux sont aujourd'hui de simples couleurs par calque.
- [ ] Relief des joints de tôle, fascias et soffites, porte vitrée, sentier de pierre.
- [ ] Éclairage HDR et rendu de présentation, en plus de la vue de contrôle.
- [ ] Image de comparaison côte à côte, source et modèle, produite automatiquement.
- [ ] Plan test : le pignon est modélisé symétrique alors qu'il est décentré sur la photo.

Hors plans et 3D, à signaler à l'utilisateur avant de corriger :
- [ ] `estimation.py` : seul le neuf en gamme Économique est géré.
- [ ] Profil : plusieurs notes périmées relevées (lignes 249, 1490, 1497, 1677, 1827, 1894, 2233, 2302, 2641, 3104, 3168-3171,
      3178, 3180, 3335-3356) ; tarifs, taux CCQ et articles du Code non comparés à une source externe.

## 15. Journal des sessions (une ligne par session, sans donnée réelle)
| Date | Projet | Résultats mesurés | Leçon principale |
|---|---|---|---|
| AAAA-MM-JJ | (le jeu de la session, sans donnée réelle) | (ce qui a été mesuré) | (la leçon) |
