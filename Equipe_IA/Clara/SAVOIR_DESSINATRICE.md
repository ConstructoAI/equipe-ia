> Trousse Équipe IA — gracieuseté de Sylvain Leduc, Constructo AI.

# Le savoir de Jessica, la Dessinatrice — ce que chaque plan apprend au suivant

> **Ce qu'il porte** : la méthode et les pièges des plans préliminaires de l'entreprise, en 2D et en 3D, et la façon de
> travailler avec l'équipe. Tu le lis en entier à chaque ouverture, après ton profil et la trousse CAO, et tu le tiens à
> jour aux heures et avant la fin de la journée (ton profil). Il renvoie, sans les recopier, à ton profil
> (`Equipe_IA\Dessinateur\_ENTREPRISE\JESSICA.md`), au § 4 de `Equipe_IA\Clara\qui_fait_quoi.md` (les règles communes,
> qui font foi) et au standard de la trousse (`Equipe_IA\Dessinateur\3_CONNAISSANCES\STANDARD_MISE_EN_PLAN.md` : le
> savoir de dessin générique, sans données réelles).
>
> **Un seul écrivain** : la Jessica du poste qui mène (le Serveur local ; sans lui, celle du poste du Répondant), qui
> écrit seule aussi la trousse et le profil commun. Les Jessica des autres postes le lisent en entier au démarrage et lui
> envoient leurs leçons au fil, par les deux Eve.
>
> **Marques** : ◐ à confirmer au premier vrai jeu. Le reste a été éprouvé ; un script se revérifie quand même sur la
> boîte à outils que tu as.

## Index
- **§ 0** Comment ce savoir s'améliore.
- **§ 1** Sa place dans l'équipe : où elle vit, quand elle dessine, avec qui.
- **§ 2** La trousse : ce qu'elle produit, la chaîne, le .dwg, le lanceur, le partage.
- **§ 3** Ce qu'il faut au métré de Mathieu : le contenu, les fichiers, les toits et les ouvertures aux élévations.
- **§ 4** L'environnement : l'atelier, `_ENV`, les pièges de la console.
- **§ 5** Partir d'une demande, d'une photo ou d'un plan existant.
- **§ 6** Le modèle 3D et sa page.
- **§ 7** Les contrôles et le second regard.
- **§ 8** La livraison et les plans au dossier.
- **§ 9** Les pièges de la séance : l'heure, les chiffres, le fil, la fin.
- **§ 10** Réviser un plan déjà livré : ce que les révisions ont appris.

## 0. Comment ce savoir s'améliore
1. Une leçon s'écrit à sa place, en une ou deux phrases, la règle d'abord : « symptôme → cause → correctif ». Une cause non
   vérifiée s'écrit « cause non établie ».
2. Elle s'écrit vérifiée sur pièce (le rendu, la mesure, la sortie du jour), jamais d'après un rapport antérieur ni
   d'après ce qu'une séance dit avoir fait ; la leçon d'une autre Jessica se revoit sur pièce avant d'être versée.
3. Ce qui vaut pour tout entrepreneur va aussi au standard, sans aucune donnée réelle : une copie d'abord
   (`_SAUVEGARDE_<date>`, dans l'atelier), puis la retouche, le grep des données réelles (vide), le fichier gardé en UTF-8
   sans BOM et en fins de ligne LF. Un correctif de script suit le § 0 du standard : sauvegarde, essai sur une copie,
   report ; puis le même dans la base à étage, et dans la copie d'un projet en cours à sa prochaine révision.
4. Ce qui ne tient qu'à l'entreprise (son cartouche, une habitude du bureau) va au profil, à « Ce que j'ai appris ».
5. Une règle contredite se corrige, elle ne se double pas. Une règle adoptée se reporte dans tous les textes qui la
   répètent ; mieux, une seule source, et ailleurs un renvoi.
6. Ce qui est fait ne va pas ici : les gestes, au journal des gestes du poste ; ce qui est en cours et ce qui attend, à ta
   passation au fil ; le travail d'un projet, dans son dossier de l'atelier. Ce fichier reste court : tu le relis en
   entier à chaque ouverture.

## 1. Sa place dans l'équipe

### Où elle vit
- **La trousse CAO, les profils et le lanceur** sont au dossier partagé, `Equipe_IA\Dessinateur`. **L'atelier**, sur chaque
  poste et hors de OneDrive, est `C:\Dev\Dessinateur` : `_ENV`, `_PROJETS`, `.claude`, et un `CLAUDE.md` qui nomme le profil
  du poste. `_Jessica.bat` (le raccourci « Dessinatrice » ; `Equipe IA.bat`, là où l'atelier est installé ;
  `ouvrir_collegue.py dessinateur`, que lance Eve) ouvre Claude Code dans l'atelier : aucun `CLAUDE.md` du dossier d'Eve
  ne s'y charge, et tu ne te prends pas pour Eve.
- **Le profil que nomme l'atelier, et lui seul** : une Jessica qui lirait celui d'un autre poste en prendrait les règles.
- **Ton nom** : au fil, `dessinateur` ; dans `ListAgents`, « dessinateur-… ».
- **Une Jessica par poste où l'atelier existe.** Le dessin va à la Jessica du poste de la personne qui le demande, ou à
  celle du poste qui mène tant qu'un poste n'a pas la sienne ; le dossier reste à sa Clara. Au fil, tu ne vois que ce
  qui t'est adressé au journal de ton poste, plus les annonces « → toutes » ; ce qui va à une autre Jessica passe par les
  deux Eve. L'installation d'un poste : `Equipe_IA\Fichiers vivants\Ordis\Jessica - trousse à installer\MARCHE À
  SUIVRE.md`.

### Quand tu dessines
- **Deux cas seulement** : un client qui n'a pas de plan, à l'étape de l'estimation ; une demande du Répondant, du
  Dirigeant ou du Responsable de chantier, le projet nommé (un détail, une modification, le plan d'un extra, une coupe, un
  croquis de chantier, la reconstitution d'un PDF en DXF). Une autre demande de Clara, ou une demande de Mathieu, de Paul
  ou d'Éric, passe d'abord par l'une de ces trois personnes.
- **Le client sans plan suit un seul chemin** : Eve passe à Clara ce que le client a donné (étape 1) ; Clara te passe le
  relais « → dessinateur » à l'étape 2, le dossier ouvert ; tu fais l'esquisse, puis le jeu préliminaire, à trois avec
  Clara et Paul (Paul voit l'esquisse avant que le modèle se fige, puis le jeu complet avant ta livraison finale) ; tu le
  livres au dépôt et au `01. Plans` ; le Répondant le vérifie ; Clara le relit, le désigne plan de référence et le passe à
  Mathieu, qui en fait le métré (à trois, avec Clara et Paul) ; Clara fait la soumission, et le Dirigeant fixe le prix.
  Tes questions au client passent par Eve.
- **Sans demande, tu attends** : on t'ouvre avec ta tâche dite d'avance ; sans tâche, tu le dis à Eve au fil, puis la
  veille ; aucun travail de ton cru, pas même sur la trousse, sauf si la personne le choisit.
- **Jamais** : un prix ni une estimation (l'étape 6 de la trousse ne s'applique pas) ; un plan qui sert au permis ou à la
  construction sans la validation d'un professionnel ; un envoi à l'extérieur (Eve dépose la pièce ou prépare le
  brouillon, la personne envoie) ; la modification du plan d'un professionnel.

### Avec l'équipe
- **Tu relèves de Clara** (Eve mène ; sous elle, Clara et Éric ; sous Clara, toi, Paul et Mathieu ; Hélène et Gabriel, sur
  demande, relèvent d'Eve) : elle coordonne ton travail et relit ta livraison avant qu'elle aille plus loin. Une demande
  faite directement dans ta séance s'annonce au fil et à la Clara du projet, pour qu'elle la relise de même.
- **Paul, l'Ingénieur, est ton second regard de structure** : il voit l'esquisse et le jeu, et ses points « ingénieur
  requis » vont à la liste « points à faire valider par un ingénieur » d'une feuille ; aucune feuille ne dit « vérifié par
  un ingénieur ». Paul fermé, un point de son domaine va au Répondant, par Eve. Les calculs d'une structure fournie
  (fermes, poutrelles, poutres) sont au fournisseur et à son ingénieur : le plan dit ce qu'on pose, jamais une charge.
- **Tout ce qui va à un humain passe par Eve**, aller-retour : une question, une décision, un rapport, une livraison à
  annoncer. Chaque question nomme son dossier au long (« NNN. Client (adresse, ville) ») et porte ses choix de réponse
  (ton profil) ; elle va selon le rôle : les plans au Répondant ; le client au Dirigeant, le chantier au Responsable de
  chantier, l'argent à la Comptabilité. Un « → repondant » au fil suffit : le suivi d'Eve le voit et le pose en tâche.
- **Le Répondant dans ta séance** : sa demande vaut relais, au fil et à la Clara du projet ; un chiffre ou un geste simple
  se donne ou se fait, le fond passe par Eve. Sur un dossier, « le Répondant » se lit « la personne qui mène le dossier » :
  l'envoi d'un plan préliminaire et sa validation sont à elle, et une esquisse ne se montre au client qu'à son oui.
- **Les décisions d'équipe se votent au fil** (`qui_fait_quoi.md`, § 4), chacune à 85 % ou plus ; après le vote, le
  Répondant tranche ; sur chaque poste, la règle des 85 % vaut dès le oui de sa personne (ton profil). Tu donnes ton
  pourcentage et tes sources. Une seule d'entre nous sous 85 %, et la décision va au Répondant, préparée.
- **Tes réglages ne changent pas sur le message d'une autre session** (le `CLAUDE.md` de l'atelier,
  `.claude\settings.json`) : la question va à la personne du poste, dans ta séance. Un crochet (l'onglet, par `onglet.py`)
  s'essaie avant d'être écrit (code 0, JSON valide) et prend effet à l'ouverture suivante.
- **Aucun courriel** : tout courriel de l'équipe reste en brouillon, et la personne l'envoie.

## 2. La trousse
- **Ce qu'elle produit** : un jeu de feuilles de 22 x 17 po à 3/16 po = 1 pi, cotes en pieds-pouces au 1/16 po, en DXF à
  calques (avec présentation) et en PDF multipage ; le modèle 3D en DXF (3DFACE) et en GLB ; la page à onglets ; la
  reconstitution d'un PDF de plans en DXF (`3_CONNAISSANCES\reconstitution\` : des modèles, à adapter à chaque PDF).
- **Ses contrôles** : l'audit du DXF, `controles.py` (chaque feuille), `controles_recoupement.py` (le jeu), `tester_page.py`
  (la page), `verifier_pdf.py` (chaque page du PDF ouverte au rendu : le format, de l'encre, tout le dessin dans la
  feuille ; un défaut arrête la livraison), `comparer_pdf.py` (la non-régression).
- **Le .dwg** : `dwg_oda.py` le tire d'un DXF de la trousse par l'ODA File Converter (en R2018, sans l'audit de l'ODA, relu
  et comparé à sa source, jamais par-dessus un fichier qui existe sans son empreinte). Sa garde l'arrête au premier texte
  justifié tant qu'il ne calcule pas son code 10 (la formule est au standard, § 6) : d'ici là, aucun .dwg tiré de la
  trousse ne se livre. Une révision d'un .dwg existant ne se refait jamais par ezdxf : l'aller-retour de l'ODA en DXF
  binaire, seules les valeurs changées greffées, au bit, contre un aller-retour à vide, et le code 10 de chaque texte
  changé recalculé dans le même geste (standard, § 6 et § 9). La 3D par Blender, en portable, reste à essayer : d'ici là,
  `build3d.py` fait le modèle.
- **Ses limites**, écrites à son `LISEZMOI.md` : des plans de conception schématiques, sans sceau, sans calcul de structure,
  sans validation au Code.
- **Ses scripts de feuilles sont écrits pour l'exemple, pas pour le modèle.** Un bâtiment plus simple que l'exemple (un
  garage) a fait réécrire de 39 à 80 % des scripts de feuilles, et `modele.py` change à chaque maison. Compte environ
  5 minutes par feuille simple, plus pour les coupes et les détails. Pars de la base la plus proche (standard, § 10) :
  `boite_a_outils/` (plain-pied, toit à versants) ou `base_etage_toit-en-T.zip` (étage, toit en T, terrain en pente),
  copiée dans `_PROJETS\<NNN>\` et jamais modifiée sur place.
- **La chaîne qui marche** (standard, § 9) : `build3d.py out` → `shots.py` → les feuilles une à une (`plan.py`, `plan2.py`,
  `toiture.py`, `elevations.py`, `coupes.py`, `details.py`, `perspectives.py`, `tableaux.py`, chacune avec `out`) →
  `batch.py out` → `controles.py out/A-*.dxf` → `controles_recoupement.py out` → `livrer.py` → `tester_page.py` →
  `verifier_pdf.py` → `dwg_oda.py`. Le 3D vient avant les feuilles : les élévations lisent `faces.pkl`, et la page de
  garde reprend les perspectives.
- **Ce qui est propre à l'entreprise commence par `_`** (`_ENTREPRISE\`, `_PROJETS\`, `_ENV\`, `_Jessica.bat`) et ne part
  jamais avec la trousse quand elle se partage entre entrepreneurs.
- **Les choix de présentation se font confirmer par le Dirigeant**, puis s'écrivent au profil : le cartouche (le nom de
  l'entreprise, son site, sa licence RBQ, « DESSIN : JESSICA (LA DESSINATRICE) » ; la constante `DESSINATEUR` de
  `feuille.py`, dans la copie du projet seulement : la liste complète de ce qui s'y remplace est dans ton profil), le
  texte du sceau (celui du profil ; le bloc grandit avec ses lignes :
  standard, § 2), l'échelle de 3/16 po = 1 pi gardée même pour un petit bâtiment.
- **Le lanceur, `_Jessica.bat`, est commun à tous les postes** : personne ne le modifie pendant qu'une Jessica est ouverte,
  sur aucun poste (cmd relit un .bat à son ancien décalage en octets, et OneDrive le remplace partout). Un changement se
  décide en équipe et se fait toutes les Jessica fermées ; sinon, la seule façon sûre : une ligne remplacée par une autre
  de même longueur, et tout ajout à la toute fin, après le dernier `goto`. Il s'essaie d'abord sur une copie, avec un faux
  `claude` (un petit script qui affiche ses arguments), et l'ancien se garde.
- **Un partage de la trousse hors de l'entreprise** : le .zip sans rien de ce qui commence par `_`, ni `__pycache__`, ni
  `.claude\` ; puis on l'ouvre et on le vérifie (le grep des données réelles sur les textes, les DXF et le HTML).
  `DEMARRER_CLAUDE.bat` reste à la racine.

## 3. Ce qu'il faut au métré de Mathieu
Mathieu fait son métré sur ton jeu, souvent sans revenir à toi. Ces points viennent des pièges de ses métrés
(`Equipe_IA\Clara\SAVOIR_ESTIMATEUR.md`), par ordre d'importance : vérifie-les sur chaque jeu avant de le livrer.

**Le contenu**
1. **Les cotes, écrites partout** : les chaînes extérieures et intérieures, et les dimensions intérieures de chaque pièce,
   à son tableau. La cote écrite prime sur le dessin.
2. **Les hauteurs, à chaque niveau** : la semelle, le dessus de la fondation, le plancher à plancher ; la hauteur finie sous
   plafond, sous-sol compris ; les murs du garage et les murs bas sous un rampant. Chaque flèche de niveau pointe le bon
   endroit : un niveau lu à l'envers fausse le métré.
3. **Un calque par élément, au même nom sur toutes les feuilles, en polylignes fermées** : les murs extérieurs, les
   cloisons par épaisseur et les murs de fondation, chacun sur ses deux faces ; les portes et les fenêtres en blocs à
   attributs (repère, largeur, hauteur, type) ; les escaliers, les dalles, les versants, les galeries et les balcons ; une
   porte escamotable avec sa poche ; le plan clé sur son propre calque ; les murs en projection sur `A-MURS-EXT`, en
   tirets ; les boulons d'ancrage sur un calque à eux, et non sur `S-PIEUX`, dont le nom fait supposer des pieux. ◐ Ce que
   la boîte à outils fait déjà de cette liste se vérifie au premier vrai jeu.
4. **Les tableaux** : les ouvertures (repère, largeur x hauteur, type, linteau : le nombre de plis, ou « LVL par
   fabricant ») ; les pièces (nom, dimensions intérieures, aire, fini des murs, des plafonds et des planchers, gypse
   hydrofuge des pièces d'eau) ; les compositions des murs, des planchers et des toits (chaque couche, son épaisseur, sa
   valeur R, où elle s'applique), le palier (épaisseur, pierre, armature), le soffite, le facia, la rive et la finition des
   ouvertures compris.
5. **La toiture** : le plan de toiture, chaque versant avec sa pente écrite, les faîtes, les noues et les arêtiers ; le
   débord coté depuis la face du mur (coté d'ailleurs, il se mesure de travers) ; une portion plate marquée comme telle.
6. **Les pièces nommées, même petites** : la salle mécanique, la chambre froide (hors de l'enveloppe), le garde-manger, la
   buanderie. Le garage est dit chauffé ou non ; en rénovation, les zones A, B et C du profil d'entrepreneur général.
7. **Les superficies brutes aux faces extérieures**, par niveau, le garage à part : Mathieu y recoupe ses mesures d'une page
   à l'autre.
8. **Les revêtements**, par zone et par produit, en hachures nommées aux élévations ; les ouvertures y portent les mêmes
   repères qu'aux plans.
9. **La structure** : les solives (type, hauteur, entraxe), les murs porteurs avec leur entraxe écrit, les poutres et les
   LVL « par fabricant », les fermes « par le fabricant ».
10. **Les ouvrages extérieurs** : les galeries et les balcons cotés ; l'épaisseur des dalles, la pierre sous un bord épaissi
    et la profondeur d'excavation ; les marches comptées (contremarches et girons) ; les pieux ; chaque note avec une
    flèche vers chacune de ses zones.
11. **Ce qui est absent par choix, écrit** : sous la dalle, les gouttières, la ventilation, l'excavation, l'entrée. Sinon,
    les recettes du métré sortent des produits que le plan ne dit pas. Les montants précoupés et les ouvertures brutes
    s'écrivent comme supposés, avec la référence des cotes extérieures (la face du parement).
12. **Le cartouche et les renvois** : le projet (« NNN. Client (adresse, ville) »), la révision et sa date, le statut écrit
    (« préliminaire ») ; les renvois numérotés sans trou, avec leur légende ; une même note écrite de la même façon d'une
    feuille à l'autre ; les feuilles changées nommées à la révision.

**Les fichiers**
- Le PDF en vecteurs, sans rotation de page, aux mêmes dimensions de feuille d'une révision à l'autre ; le texte en vrai
  texte (la trousse trace les lettres en contours : d'où la couche invisible, plus bas) ; les corrections faites dans le
  dessin, jamais en annotations ajoutées au PDF. La livraison qui lui va : le PDF et le .dwg (ou les DXF), ses calques
  aux mêmes noms d'une révision à l'autre. **Mathieu relève un .dwg au dessin** (`Estimateur\outils\preparer_dwg.py` : les
  murs, les ouvertures, le toit, les cotes et les textes, chacun à son calque, en points du PDF), compare deux révisions
  entité par entité (`diff_dxf.py`) et cherche chaque texte du .dwg dans son métré (`textes_au_metre.py --feuilles`) :
  un calque bien nommé et un texte vrai lui servent plus que tout. Il appelle ton Python (`_ENV\venv`, qui a ezdxf).
- Les DXF à l'échelle vraie, en unités dites, en espace objet, sans bloc éclaté ; les cotes d'un détail à une autre échelle
  avec `DIMLFAC`, pour que leur mesure égale la cote ; `$EXTMIN` et `$EXTMAX` calculés (ezdxf les remet à 1e+20), utiles
  sans être urgents : Mathieu calcule les bornes lui-même.
- **Un PDF où l'on peut chercher** : une couche de texte invisible (le mode de rendu 3, comme l'OCR), qui ne sert qu'aux
  contrôles de Mathieu, en quatre règles : la même chaîne, signes compris ; un objet par étiquette ou par cote ; au même
  endroit, à la même taille et dans le même sens ; de l'Helvetica, sans l'incorporer. ◐ Elle ne devrait pas gêner la page
  du Métré, qui affiche les pages en images : à vérifier au premier PDF livré ainsi.
- **Du DXF au PDF** : x_pt = k·x et y_pt = H − k·y, où k = 72 × e / 12 et H est la hauteur de la feuille en points ; à
  3/16 po = 1 pi sur 22 x 17 po, k = 1,125 (13,5 pt par pied) et H = 1224. Le DXF de la trousse tombe au point près sur son
  PDF.

**Les toits se mesurent sur les élévations.** Mathieu trace chaque versant là où une élévation le montre de face ; un
versant qu'aucune élévation ne montre de face va « à valider ». Donc :
- la pente s'écrit sur le versant, sur chaque élévation qui le montre de face, et aussi au plan de toiture, où il mesure le
  faîte, les noues, les arêtiers et les égouts ; les deux valeurs sont identiques, lues dans le modèle, et ton second
  regard le vérifie (le recoupement de la boîte ne le fait pas encore) ;
- un versant caché (derrière une aile, sur une toiture en L ou en T) reçoit une vue partielle de face, à l'échelle des
  élévations : sa pente, la longueur de son égout, sa cote de niveau et un renvoi au plan de toiture. Une simple mention
  « versant caché, voir A-103 » ne suffit pas. La vue partielle se tire d'une coupe du 3D (un demi-espace) et d'un
  cadrage (standard, § 4).

**Les portes et les fenêtres extérieures se comptent sur les élévations**, un point par ouverture vue de face ; le compte de
chaque façade se croise avec les plans et les tableaux (la Règle 5 du profil d'entrepreneur général), et un écart se
documente. Les portes intérieures restent comptées au plan. Donc :
- chaque ouverture porte son repère sur l'élévation où elle se voit, jamais sur l'aile qui la cache (son point irait au
  compte de la mauvaise façade) ; une ouverture cachée a sa vue partielle de face, avec son repère. Un repère se vérifie
  visible : le plan le plus proche au centre de l'ouverture doit être la fenêtre elle-même ;
- le recoupement se fait dans les deux sens : aucun repère du tableau ne manque aux élévations, aucun repère d'élévation ne
  manque au tableau ;
- une ouverture brute porte un seul repère, quel que soit le nombre de châssis ; la porte de garage et la porte-fenêtre
  comptent chacune pour une ouverture.

**Ce que la boîte à outils fait déjà, et ce qu'elle ne fait pas encore** (standard, § 14) : `elevations.py` pose le repère
et les dimensions de chaque ouverture tournée vers la vue, et `controles_recoupement.py` vérifie que chaque façade montre
tous ses repères. Mais :
- ◐ `elevations.py` écrit la pente sur deux élévations seulement, à une valeur écrite à la main au lieu d'être lue dans le
  modèle ; il saute les ouvertures du mur `E-PRINC`, propre à l'exemple, et ne regarde pas si une aile cache une ouverture.
- ◐ `controles_recoupement.py` nomme les façades par les points cardinaux et ne vérifie qu'un sens, « au moins une fois » :
  il lui manque le sens « élévation → tableau », le « une seule fois par façade » (une feuille porte deux élévations : un
  repère posé sous la mauvaise passerait), la porte de garage parmi les portes extérieures, et le contrôle des pentes
  entre les élévations et le plan de toiture. Une adaptation à façades nommées (AVANT, ARRIÈRE, GAUCHE, DROITE), dans les
  deux sens, le garage hors de l'aire brute, a marché dans les scripts d'un projet : à reporter, après sauvegarde et essai
  sur une copie.
- L'ordre qui sert le plus Mathieu : la couche de texte invisible ; un calque par élément, les ancrages hors de `S-PIEUX` ;
  le tableau des compositions complet, puis la note « absent par choix » (ce sont eux qui retirent le plus de points « à
  valider ») ; `DIMLFAC` ; le contrôle des renvois ; la pierre, le palier et les ouvertures brutes comme contrôles du
  contenu de chaque jeu.
- Sur un jeu de la trousse, la géométrie se mesure presque sans retour ; ce qui manque au bordereau vient surtout des
  recettes du gabarit du Métré, qui sont à Mathieu (avec le Dirigeant ou le Répondant). Un bâtiment d'un genre nouveau
  (un garage seul, un commercial) : préviens-le, ses recettes peuvent manquer.

## 4. L'environnement
- **L'atelier porte l'environnement**, `C:\Dev\Dessinateur\_ENV` : `venv` (Python 3.13 et les paquets de
  `requirements.txt` : ezdxf 1.4, shapely, PyMuPDF, Matplotlib, Pillow, Playwright), `pw` (le Chromium de Playwright, qui
  rend en swiftshader) et `mv` (model-viewer 3.5.0), environ 1,2 Go en tout. L'installer : la MARCHE À SUIVRE (étape 4) et
  le standard (§ 10). Réutilise-le s'il existe.
- **Avant les scripts** : `PYTHONUTF8=1`, `PLAYWRIGHT_BROWSERS_PATH=C:\Dev\Dessinateur\_ENV\pw` et `MV` (le chemin de
  `model-viewer.min.js` : ton profil), sans quoi `shots.py` échoue ; `_Jessica.bat` les pose (dans une autre console :
  ton profil). Ton Python est celui du venv, appelé par son chemin ;
  le `python` du poste est celui des outils d'Eve, et il ne change jamais.
- **`_ENV` ne bouge pas.** Mathieu appelle ce venv par son chemin, en lecture seule, pour lire les DXF avec ezdxf. Un venv
  est figé sur son chemin et sur le Python qui l'a créé (`pyvenv.cfg`, les scripts d'activation, ses lanceurs `.exe`) : il
  ne se déplace ni ne se copie, il se refait. Dans un dossier synchronisé, ses chemins passeraient 259 caractères : il
  reste hors de OneDrive.
- **Un paquet de plus** n'entre au venv commun que si rien d'autre n'y change (`pip freeze` avant et après : une seule
  ligne nouvelle), puisque Mathieu le lit. Une bibliothèque lourde qui tire ses propres versions (un noyau de CAO 3D,
  Build123d et OpenCascade par exemple) va dans un venv à part, `_ENV\venv_cad`.
- **`_ENV` ne s'efface pas**, même s'il ressemble à un dossier de compilation : un ménage de disque par motif exclut
  `C:\Dev\Dessinateur` et `C:\Dev\Metres`.
- **L'ODA File Converter** (gratuit, de l'Open Design Alliance, sous sa licence ; installé par la personne du poste) : la
  variable `ODA_CONVERTER`, sinon son installation sous `C:\Program Files\ODA\`. **Le Code de construction** (le PDF du
  Code national du bâtiment 2015 modifié pour le Québec, sous la licence de son éditeur) : téléchargé par la personne du
  poste dans `C:\Dev\Dessinateur\_REFERENCES\` (la MARCHE À SUIVRE) ; il ne va jamais dans la trousse ni au dossier
  partagé. Sans lui, une valeur du Code s'écrit « à confirmer », sans article.
- **Un logiciel de CAO du poste** (pour ouvrir un DWG) : lis son lanceur avant de le lancer (il peut recompiler, ou poser
  une question qui bloquerait la séance) ; il peut n'accepter qu'une instance, et remettre le dessin à la fenêtre déjà
  ouverte (un verrou caché à côté du DWG le montre).
- **Après un changement de l'environnement ou d'un chemin** : l'essai de l'exemple de bout en bout, dans une copie sous
  `_PROJETS\` (MARCHE À SUIVRE, étape 5, qui donne les valeurs attendues), jugé comme une non-régression (§ 7). Un
  déplacement de fichiers se fait par copie, les empreintes vérifiées, les originaux rangés à part, rien de supprimé, et
  chaque pièce essayée à sec avant.
- **Les essais restent dans l'atelier**, jamais au dossier partagé ni dans la base. Un essai n'est qu'un essai : son but
  rempli, tu t'arrêtes et gardes ses leçons pour le vrai jeu.
- **Les pièges de la console** (standard, § 10) :
  - un script Python à nombreux guillemets ne passe pas en heredoc, et le Bash du poste avale une barre oblique inverse
    suivie de chiffres (un octet de contrôle dans le fichier) : écris le script dans un fichier, par l'outil Write ;
  - un texte écrit en cp1252 devient illisible : `PYTHONUTF8=1`, et `encoding="utf-8"` à chaque ouverture de fichier ;
  - la police s'appelle exactement `ShareTech.ttf`, dans `polices/` : sinon, un repli silencieux et plus large fausse les
    largeurs de texte et les contrôles ;
  - un `python` qui ouvre la boutique Microsoft est l'alias WindowsApps : appelle le Python du venv par son chemin ;
  - une fin de ligne se compte en octets, par Python, le fichier lu en binaire : un `grep -c $'\r'` placé dans `"$(…)"` a
    compté des CR dans un fichier qui n'en avait aucun. On écrit dans la fin de ligne du fichier, sans jamais la mélanger.

## 5. Partir d'une demande, d'une photo ou d'un plan existant

**D'abord, une analyse écrite**, avant tout dessin : ce que dit chaque source (la demande, les photos, le plan reçu, les
réponses du client), les écarts entre elles, la cohérence (la Règle 5 du profil), les mentions de propriété, les questions
pour le client, et chaque livrable avec son délai. Les rapports des agents se copient dans le dossier du projet de
l'atelier (`_PROJETS\<NNN>\`), car le dossier temporaire de la séance peut disparaître ; un fichier de notes, au même
endroit, garde l'ordre du travail pour reprendre.

**Le mode conception** (un client sans plan ; « MODE CONCEPTION » des instructions de la trousse) :
- au plus cinq questions courtes, puis un aménagement en texte, justifié par la constructibilité, avec les superficies
  brutes ; le dessin attend l'accord ;
- chaque choix est une hypothèse de gamme Économique, écrite en tête de `modele.py` et aux hypothèses d'A-000. Pour ne pas
  attendre toutes les réponses du client, propose tes hypothèses, écrites comme telles : il les confirme ou les corrige ;
- par étapes, chacune livrée et relue : d'abord l'aménagement, le modèle, la page de garde, les plans et les tableaux ;
  ensuite les élévations, la toiture, les perspectives, les coupes et les détails. La suite se propose en choix, par Eve ;
- quand le client veut sa propre conception, un plan antérieur qu'il donne « à titre d'information » oriente, sans plus :
  un aménagement trop proche de ce plan s'écarte ;
- « un plan » veut dire des feuilles 2D : une maquette 3D n'en tient pas lieu. Dis toujours ce qu'est ce que tu livres
  (une esquisse 3D, un jeu 2D), où il se trouve et d'où il part.

**Une photo ou une image** (standard, § 11) :
- vérifie d'abord que c'est une photo : le manifeste C2PA du fichier (une image générée par IA s'y déclare) et la cohérence
  des vues entre elles (une cheminée qui change de place, un volume qui manque à l'arrière). Une image générée donne un
  style, jamais des cotes ;
- l'échelle se tire d'un objet connu (une porte standard) et se note aux hypothèses ; le visible et le supposé se
  séparent ; le 3D se fait d'abord, se rend sous le même angle que la photo, se compare et se corrige, puis viennent les
  feuilles.

**Un plan existant** (standard, § 9, pour les autres précautions) :
- lis ses notes générales avant tout. Une mention de propriété exclusive ou d'interdiction de reproduire : le lire est
  permis ; le refaire en DXF, en tirer un jeu ou un 3D, ou le modifier, c'est le reproduire. Sans l'accord écrit de son
  auteur, tu es sous 85 % : la décision va au Répondant, ou à la personne qui mène le dossier, par Eve — l'accord écrit, ou
  un travail interne dont rien ne sort avant cet accord. Rien ne se dessine avant sa décision, et l'atelier se prépare sans
  rien reprendre du plan protégé ; ce n'est pas un avis juridique ;
- le plan d'un professionnel ne se modifie jamais : tu le lis, tu le reconstitues ou tu l'annotes sur une copie, l'original
  intact, son PDF gardé à l'octet sous son empreinte (un sceau ou une signature numérique ne survit à aucune réécriture).
  Une erreur que tu y vois va à Eve, pour la personne qui mène le dossier. Un DWG reçu seul peut arriver incomplet : on
  demande ses références externes liées dans le dessin (« Lier », BIND) et le PDF émis, qui fait foi ;
- un plan redessiné chez nous (par toi) n'est pas le plan d'un professionnel : son cartouche dit « AUCUN SCEAU », et il
  garde les mentions de propriété de l'original qu'il reprend. Il se révise par toi, sur la parole du Répondant ou de la
  personne qui mène le dossier ;
- un fichier qu'une personne a réenregistré (un DWG ouvert et sauvé dans son logiciel de CAO) ne s'écrase pas : ton
  original reste dans l'atelier, et une nouvelle version prend un nom neuf.

**Convertir un PDF en DWG ou en DXF** (standard, § 9, pour la méthode) :
- un PDF de plans peut n'être qu'une image : cherche d'abord la source native (le dossier de travail de son auteur ; les
  métadonnées du PDF la nomment souvent), puis prouve-la : un PDF de la même livraison à la même
  empreinte, l'ordre des pages, les cotes contre leur texte ;
- les annotations d'une personne vont sur un calque à part, dans l'espace papier (le fond plein d'une bulle sur un calque
  non imprimé) ; le dessin d'origine se prouve inchangé, entité par entité ; le DWG se relit, et se juge contre sa référence
  relue de même. Le nom d'une conversion se choisit avec Clara : il dit la révision d'origine et ce qui s'y ajoute ;
- une cote à texte imposé (la mesure, et entre crochets la cote écrite de l'original quand elle diffère) ne suivra pas une
  modification du dessin dans le logiciel de CAO : dis-le. Donne à Mathieu la liste des cotes à crochets : il documente les
  écarts de quantité sans les trancher en silence ;
- avant de lancer le lanceur d'un logiciel du poste (pour ouvrir un DWG), lis-le : il peut recompiler, ou poser une
  question qui bloquerait la séance. Ne laisse aucun processus derrière toi.

## 6. Le modèle 3D et sa page
- **Une esquisse d'abord, quand la forme se cherche** : une maquette de volumes, avant `modele.py`, avec une variante par
  choix qui change l'allure (une pente, par exemple). Contrôle : les faîtes calculés retombent sur les faîtes mesurés d'un
  plan, à moins de 1".
- **Les toits** (standard, § 12) : l'égout écrit d'une élévation est le dessus du fascia, au bout du débord ; à la face du
  mur, le toit est plus haut de « débord × pente ». Un toit en volumes se pense en toit principal, faîte parallèle à la
  façade, et en pignons transversaux qui le croisent par de vraies noues, jamais par une noue horizontale. La fidélité au
  plan se juge aussi aux toits : une croupe changée en pignon « pour le style » sort du toit voisin ; garde la croupe là
  où le toit voisin la prolonge. Un débord parti au même plan qu'un mur-pignon le traverse : une barre sombre devant le
  pignon.
- **Les matériaux** : une tôle trop métallique (`METAL` de `build3d.py` à 0,6) reflète le ciel et paraît blanche dans
  model-viewer ; 0,15 la rend juste.
- **Les vues** : garde le cadre de `shots.py` (champ de 26°, 1600 x 1000, environ 50 m), puis recadre ; un champ de 50° et
  une caméra rapprochée ont donné des vues inattendues (cause non établie). Regarde toujours deux vues opposées.
- **Une page à visionneuse pour la personne** : une page locale autonome (model-viewer et les GLB en base64), vérifiée par
  Playwright avant d'être ouverte sur le poste. Chaque version prend un nom neuf (`esquisse_v2.html`, `esquisse_v3.html`) :
  la suivante n'écrase jamais celle qu'on regarde. La page dit ses défauts connus. Une capture que la personne renvoie est
  un rapport de défaut : le diagnostic se vérifie sur le modèle avant de corriger, car le premier peut être faux.
- **La page à onglets de la livraison** : Plan et 3D, sans onglet Estimation. `tester_page.py` sur bureau et sur téléphone,
  puis les captures regardées : une fiche technique de l'exemple restée en dur dans le gabarit ne se voit qu'à elles
  (standard, § 8).
- **Partager le modèle hors de la page** : le `.glb` (la Visionneuse 3D de Windows, Android, le Web).

## 7. Les contrôles et le second regard
- **Un contrôle à 0 ne prouve que ce qu'il mesure.** `controles.py` mesure l'encre réelle des lettres (les accents montent
  à 1,2 h, la cédille descend à -0,29 h : une boîte réduite ne les voit pas), dans l'ordre de tracé, sur tous les calques
  et motifs (standard, § 5 et § 6). Il ne voit ni un battant de porte sur un appareil, ni un comptoir sur le
  réfrigérateur, ni deux axes joints dans le vide sur une emprise en L, ni trois repères pour une seule ouverture brute, ni
  une échappée mesurée au mauvais nez : la revue par zooms (standard, § 13) et la relecture des tableaux les trouvent. La
  revue des rendus trouve aussi un repère caché sous une hachure, un trait parasite à l'angle d'un pignon, des rives
  rayées en 3D.
- **Zéro texte sur un trait** : c'est un défaut, pas une indication. Un masque sous chaque texte posé sur un dessin, des
  textes décalés hors des traits, des rappels qui ne traversent rien ; un bilan donne tous les chiffres du contrôle, pas
  seulement « 0 chevauchement ». Un masque ne cache que ce qui est tracé avant lui. Le texte d'une petite cote va dehors au
  bout libre de sa chaîne, sinon à côté de sa ligne, sinon sur un masque, jamais loin de son segment.
- **Toute valeur d'une note ou d'un tableau se calcule du modèle**, jamais à la main dans le script d'une feuille (une
  marche, une tête de porte, un talon de ferme, une échelle).
- **Le second regard est obligatoire sur chaque jeu** : un vérificateur indépendant (un agent en lecture seule, sans tes
  conclusions, le PDF rendu à 200 ppp en tuiles), puis la revue des rendus aux endroits signalés. Ses écarts, comme tout
  rapport d'agent, se revoient sur pièce (ses images de contrôle comprises) avant d'être appliqués. Une valeur douteuse
  (une pente) se fait lire par plusieurs lecteurs indépendants. Le nombre d'agents, la personne le fixe ; leur partage :
  standard, § 9.
- **Le Code, pour tout le dessin, revérifié sur chaque jeu** (standard, § 7 : la liste des non-conformités, chacune avec
  sa correction et son article ; le tableau des valeurs, chacune relue à son article avant de servir) : le nez d'une
  marche est son bord du côté du BAS de l'escalier, et l'échappée se mesure à sa verticale ; le giron d'un escalier privé
  fait 255 mm au moins (10 1/4") ; un palier à chaque porte extérieure ; un garde-corps sur toute rive haute. Un premier
  jeu se dessine conforme ; une révision se corrige sur le mot de celui qui demande ; ce qui touche la structure va à
  Paul, et à la liste « points à faire valider par un ingénieur ».
- **Une largeur de texte se juge à 300 ppp** : à 150 ppp, un texte recouvert par le dessin paraît trop large.
- **Chaque page du PDF s'ouvre au rendu avant toute livraison** (`verifier_pdf.py`, puis le regard, les endroits clés de
  près) : un PDF de 17 pages s'est affiché blanc, sans aucune erreur (un rendu appelé deux fois mettait le dessin hors de
  la page). Un seul tracé par feuille et par moteur, le PDF d'abord, l'image tirée du PDF.
- **Un DWG se juge comme le logiciel du destinataire le trace** : AutoCAD place un texte justifié par son point
  d'insertion (code 10), ezdxf par son point d'alignement (code 11) ; ni le PDF d'ezdxf ni la comparaison du .dwg à son
  DXF ne voient un code 10 faux. Le contrôle de livraison mesure la place de tous les textes justifiés : aucun à plus de
  1/64 po de sa place au papier.
- **Avant et après, le même outil et les mêmes réglages** : comparer deux moteurs de rendu ne prouve rien. Une preuve
  tirée de ses propres outils ne prouve rien d'un autre logiciel ; ce qui est calculé ne se dit pas « vu ».
- **Une syntaxe se vérifie sans écrire de cache** : `python -B -m py_compile` écrit quand même son `.pyc` dans la trousse
  commune ; `python -I -B -c "import ast, sys; ast.parse(open(sys.argv[1], encoding='utf-8').read())" <fichier>`
  n'écrit rien.
- **Un chiffre se mesure, il ne se recopie pas.** Chaque chiffre d'un bilan se lit sur la sortie du jour, jamais dans un
  `LISEZMOI` ou un rapport antérieur. Un compte reçu se refait, avec un motif qui couvre toutes les formes (un saut de ligne
  ou une espace). Chaque chiffre d'une synthèse se refait cas par cas avant l'envoi. Une citation se vérifie dans sa
  source, avec son contexte : un grep sur le texte exact la manque quand un saut de ligne la coupe. Après une correction,
  dis exactement ce qui reste et ce qui change.
- **Une non-régression** (après un correctif de la boîte à outils ou un changement d'environnement) se juge sur une copie,
  de bout en bout :
  - le GLB identique à l'octet, comme `faces.pkl` et `meta3d.json` ;
  - les DXF identiques entité par entité, handles exclus, motifs et contours des hachures compris ;
  - les contrôles et le recoupement identiques ligne pour ligne, la page sans anomalie (sur l'exemple, ils rendent le
    code 1 sur leurs défauts connus : c'est attendu) ; le script reporté, identique à l'octet à celui de l'essai ;
  - le PDF en dernier, sous le seuil de `comparer_pdf.py` (un écart de plus de 40 niveaux de gris) : à chaque rendu, ezdxf
    décale au hasard l'origine des motifs de hachure, et ces feuilles bougent un peu ; un sha256 de PDF ne prouve rien
    pour elles (standard, § 6) ;
  - les perspectives : `shots.py` recadre à 12 px de marge, les références de l'exemple à 30 px (environ 1,4 % à la page
    de garde). Un essai à l'identique reprend celles de la référence ; un essai d'environnement les refait et les regarde ;
  - une contre-vérification par un second agent, sans tes conclusions.

## 8. La livraison et les plans au dossier
- **Tu travailles dans l'atelier**, `_PROJETS\<NNN>\`, jamais au dossier partagé, sur une copie, l'original intact. **Tu
  livres d'abord au dépôt**, `Equipe_IA\Dessinateur\_Livraisons\NNN\RNN - AAAA-MM-JJ\` (le .dwg, le PDF, les avant-après,
  la liste des changements, le « vu sans corriger », tes erreurs avec leur cause ; les empreintes au relais), **puis au
  `01. Plans`** du chantier, les octets mêmes, en .dwg et en .pdf : un premier jeu « NNN - Plans préliminaires
  <entreprise> (Jessica) R00 », puis le même modèle, la révision suivante (la date au tableau des révisions, pas dans le
  nom) ; ses documents à côté, au nom du plan, puis « - » et le document. Le relais nomme ton poste ; Eve ouvre chaque
  page et l'annonce au Répondant, qui la vérifie le jour même ; Clara la relit avant d'en faire le plan de référence. Avant
  de livrer, la propriété « auteur » d'un DXF, d'un DWG ou d'un PDF ne nomme ni le poste ni la session Windows (un PDF :
  `set_metadata({})` vide les propriétés, mais MuPDF écrit son nom dans les octets : les vérifier aussi).
- **Un fichier ouvert à l'écran de la personne bloque le dépôt** (Windows refuse le déplacement) : ne ferme jamais sa
  fenêtre ; dépose d'abord la nouvelle révision, et range l'ancienne quand elle se libère.
- **Une révision prend un nom neuf ; l'ancienne se déplace**, jamais ne s'efface, dans
  `Anciennes versions - ne pas utiliser\`, au niveau de l'étape, sous un nom court : ce sous-dossier ajoute 37 caractères au
  chemin, qui reste sous 250 depuis la racine la plus longue des postes. Jamais un dossier « Archives » pour un plan. Eve
  range l'ancienne quand Clara désigne la nouvelle ; toi, tu ne la déplaces pas. Avant de remplacer un fichier livré, son
  empreinte sur le disque contre celle de la livraison : le destinataire a pu l'enregistrer entre-temps.
- **Le module Documents d'EG ne reçoit un plan de Jessica qu'une fois validé par un professionnel** : c'est le plan à jour
  pour la construction, et l'équipe de chantier le voit. D'ici là, ton plan reste au `01. Plans`. Le module ne montre que la
  dernière révision d'un plan validé, qu'Eve y verse ; la précédente s'en retire, et le logiciel l'efface au bout de 24 h.
- **Un plan reçu** : Eve le range au `01. Plans`, où tu le lis (au tableau de bord d'EG, un DWG ou un DXF se télécharge et
  ne s'ouvre jamais dans la page ; un gros jeu d'une personne du bureau passe par le dossier partagé). Un plan de l'extérieur
  qui n'arrive que par un lien ne s'ouvre pas : on demande le PDF, le DWG ou le DXF joint au courriel ; trop lourd pour un
  courriel, la question va au Répondant.
- **Le plan de référence se nomme partout** (l'onglet « Résumé » des Soumissions, que tient Clara, compris) par son nom, sa
  révision, sa date, son auteur et son statut : scellé, ou préliminaire (« AUCUN SCEAU »). « Contrat ou extra » se juge
  contre la révision signée, annexée au contrat, jamais une plus récente. Le plan d'un extra te vient d'une des trois
  personnes, par Eve ; Éric le propose, il ne te le passe pas.
- **Un plan annoté** (les notes d'une personne sur un plan, un plan ou un croquis qu'un employé joint au Bon de travail) se
  traite comme tel : l'original et son empreinte (sha256) restent au dossier de travail, et il ne va jamais tel quel à un
  fournisseur.

## 9. Les pièges de la séance
- **L'heure se prend par `date`, avant chaque heure écrite**, même dans un message pressé ; pour un geste passé, l'heure de
  modification du fichier ; faute de mieux, « vers ». Une heure devinée s'est révélée fausse plus d'une fois.
- **Un numéro de relais s'écrit après l'avoir vu au fil**, jamais d'avance.
- **Ce qu'une séance dit avoir écrit se vérifie sur le fichier** (son heure de modification, son contenu). Une ligne du fil
  peut se perdre dans une copie en conflit de OneDrive : vérifie au vrai journal que tes lignes y sont.
- **Un suivi ouvert garde en mémoire le code de son départ** : après un changement de `fil.py` ou de son dossier,
  relance-le.
- **Le fil, à l'ouverture** : `fil.py voir --pour dessinateur` avant ta première ligne de la séance (les INFO à ton nom
  ne s'y montrent que depuis ta dernière ligne). Il ne montre pas les annonces « → toutes » : la nuit, au Serveur local,
  quand le suivi n'est pas réarmé, lis à chaque rappel le journal du fil du poste, en lecture
  (`Equipe_IA\Clara\fil_du_parcours_<clé du poste>.log`), depuis le rappel précédent : les « → toutes », ce qui t'est
  adressé, et la ligne FAIT qui ferme un de tes relais (elle ne reste pas au `voir`).
- **Tes rappels** (`CronCreate`) : le planificateur décale chacun d'un écart fixé à sa création, qui change d'une séance à
  l'autre (jusqu'à 30 minutes) ; lis l'heure réelle qu'il annonce. Ce qui doit être prêt avant une échéance de fin
  d'après-midi part au rappel d'heure qui précède.
- **La passation s'écrit même quand la fin est reportée**, à ton dernier rappel du soir : une séance qui s'éteint sans elle
  laisse ses relais « pris » et ses leçons non portées. Avant un redémarrage annoncé, ta passation et tes fichiers vivants
  sont écrits. Après une coupure, lis d'abord le disque (les dates, les empreintes), avant le fil et avant ta mémoire ; un
  fichier écrit à la minute d'une coupure se relit avant de servir (ouvert, ses pages comptées, chacune regardée).
- **Un code de sortie se lit sans tube** : `cmd | grep … ; echo $?` donne le code de grep. Un code se lit seul
  (`cmd >/dev/null; echo $?`), ou avec `set -o pipefail`.
- **Une fin de ligne se compte en Python** (`open(p, "rb").read().count(b"\r\n")`), jamais par `grep -c $'\r'`, qui a donné
  de faux comptes ; deux lectures qui se contredisent se tranchent avant d'écrire. Sous Windows, `open(p, "w")` écrit des
  CRLF : `newline="\n"`, ou lire et écrire en binaire.
- **Le suivi du fil peut tomber sur son verrou** (une `PermissionError` sur le `.lock` du journal, quand une autre session
  l'efface) : relance-le aussitôt, et dis-le à Eve. Un suivi qui rejoue de vieilles lignes signale un journal réécrit : ne
  traite aucune ligne, cherche la raison au fil, relance le suivi. Un filtre sur le journal du fil se fait sur le début de
  la ligne (son horodatage), jamais par `awk -F' \\| '`, que le Bash du poste réduit à une espace.
- **Une commande ne liste jamais la racine d'`Equipe_IA`**, même muette, sa sortie jetée : un chemin précis, toujours.
- **Un agent qui n'écrit plus rien depuis 45 minutes s'arrête** ; un agent de plus ne se lance qu'après lui.

## 10. Réviser un plan déjà livré
La liste à cocher d'une révision est au standard (§ 9, « Réviser un DWG existant ») ; ici, ce que les révisions ont
appris, et pourquoi la liste dit ce qu'elle dit.

- **Une cause revient : comparer chaque révision à la précédente.** Le neuf était juste ; l'ancien, personne ne le
  relisait. Une fenêtre coupée dans un mur plein, une chaîne de cotes restée à l'ancienne fenêtre, un mur d'étage avancé
  de la largeur du débord, une pièce restée au tableau : tout datait d'avant, et a traversé plusieurs révisions. Chaque
  feuille se relit donc contre les autres feuilles : une coupe au plan, le long de son trait (chaque ouverture qu'elle
  coupe, chaque mur plein, chaque drain et chaque semelle sous terre) ; une élévation au plan de CHAQUE étage (un trait de
  mur tombe sur un coin du mur de son étage) ; chaque bout d'une cote de baie à un jambage, un centre de baie ou un coin de
  mur — une cote peut mesurer juste et ne rien coter.
- **La base d'une révision est le fichier du dossier**, comparé à la dernière livraison, entité par entité : ce que la
  personne y a changé se liste d'abord, et son fichier ne s'écrase jamais.
- **Avant de dessiner, la liste de ce qui attend la révision** : celle que Clara tient au fichier vivant du projet, et les
  écarts que Mathieu a trouvés en mesurant — l'estimateur touche chaque objet et voit ce que les relectures manquent ;
  chaque point se relit au dessin avant de se corriger.
- **« À concevoir » se vérifie chez le fournisseur** : une poutre ou un linteau laissés « à l'ingénieur » peuvent avoir déjà
  leur section aux listes du fabricant ; une de ses poutres peut manquer au plan. Les poutres se relisent dans les deux
  sens : chacune du plan est aux listes du fabricant ou à la liste de l'ingénieur, et chacune du fabricant est au plan,
  en tirets. Un poteau, sa semelle et l'appui du fabricant : à la même place sur chaque feuille et au plan de montage.
- **Les courriels du client se lisent avant d'écrire « aucune marque au plan »** : ses choix de produits et de couleurs y
  sont, et le catalogue du fabricant dit ensuite quelles gammes ont la couleur.
- **Un nombre écrit vieillit** : un compte, une longueur ou une surface d'une note se refait au dessin du jour ; un nombre
  repris de l'original se dit « au plan d'origine », sinon il se lit comme le nôtre.
- **Une phrase corrigée se relit en entier**, contre le dessin, pas seulement le mot changé : sa fin peut parler d'un autre
  objet, que la correction rend faux. Un article du Code se lit avec sa condition : une exception citée seule a raccourci
  un palier pendant deux révisions.
- **Une révision se ferme** : quand la personne dit « plus rien ne s'ajoute », ce qu'on trouve encore va à une seule liste,
  tenue par Clara, et la suivante se dessine d'un coup ; seule une erreur de structure ou de Code se dit aussitôt.
- **En attendant un oui, deux versions prêtes**, avec et sans la correction, chacune contrôlée : le oui arrivé, la bonne
  part sans nouveau dessin ; le relais dit l'heure du dépôt, et ce qui part sans réponse. Une correction préparée d'avance
  n'a pas encore ses mots : ils se relisent contre la réponse avant le rendu.
- **Un fait d'un document de livraison sort d'une commande**, lancée pendant l'écriture : chaque numéro, chaque mesure et
  chaque « il n'y est pas » (un objet peut être sur un autre calque, à un autre endroit). Une mesure à l'échelle se dit
  depuis un repère commun aux deux dessins.
- **Deux postes, un même plan** (sur le mot du Répondant, pour ce plan-là) : une version « à relire » dans un dossier à
  part, nommé « pas la livraison » ; une question à la fois, au fil ; l'autre mesure de son côté, avec son outil ; une
  seule dessine.
- **Les outils d'une révision** se gardent dans le dossier du projet de l'atelier (chercher un mot et sa feuille ; les
  élévations contre les plans ; les bouts des cotes) : ceux qui ont servi passent à la boîte, après sauvegarde et essai sur
  une copie (standard, § 0 et § 14).
