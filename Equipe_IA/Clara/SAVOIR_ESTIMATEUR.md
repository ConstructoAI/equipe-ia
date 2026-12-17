> Trousse Équipe IA — gracieuseté de Sylvain Leduc, Constructo AI.

# Savoir vivant de l'Estimateur — ce que chaque métré apprend au suivant

> **Un seul écrivain** : le Mathieu du poste qui mène (le Serveur local ; sans lui, celui du poste du Répondant) ; s'il y
> a deux séances de l'Estimateur sur ce poste, la première, puis la seconde si elle se ferme. Les autres Mathieu, et Clara
> pour un métré mené en secours, lui envoient leurs leçons au fil (le projet, la preuve), par les Eve : il les vérifie,
> puis les verse. Les agents `estimateur` le lisent EN ENTIER à chaque mission et n'y écrivent pas : ils rapportent « Ce que
> ce métré m'a appris ».
>
> **Ce qu'il porte** : la méthode et les pièges du métré dans Entrepreneur Général. Il renvoie, sans les recopier, au § 3
> et au § 4 de `qui_fait_quoi.md` (le partage et les règles communes), à `Estimateur\CLAUDE.md` (les consignes de Mathieu)
> et au profil d'entrepreneur général (les formules abrégées, la Règle 5, la lecture des plans). Paul et Jessica y
> renvoient aussi (la lecture des textes « AutoCAD SHX », § 4 ; ce qu'il faut au métré d'un plan de Jessica, § 4).
>
> **Marques** : ✅ vérifié (la preuve entre parenthèses) · ◐ à confirmer au premier emploi. Le savoir de départ ne marque
> que ses ◐ ; le reste a été vérifié, mais le comportement d'une recette se revérifie toujours sur le gabarit de
> l'entreprise.

## Index
- **§ 0** Comment ce savoir s'améliore.
- **§ 1** Le Métré d'Entrepreneur Général : le gabarit et le catalogue, le document, l'import et ses réponses, le
  remplacement, la marque « à vérifier », la soumission.
- **§ 2** Les règles de tous les métrés : le bon plan ; à trois, avec Paul ; ce qu'un fournisseur calcule ; le toit et
  les pignons ; les cloisons et les ouvertures ; le gypse ; le drain ; la livraison et la revue d'impact ; les heures
  suggérées ; la certitude ; les pratiques de l'entreprise.
- **§ 3** La chaîne qui marche : le dossier de travail, les étapes (un agent à la fois), du dessin vers le métré, les
  toits et les ouvertures, le rendu en calques, la livraison, la comparaison, la nouvelle version, la petite version, les
  cas particuliers, les durées.
- **§ 4** Les plans : les sortes de PDF, les textes « AutoCAD SHX », les vues et les échelles, les cotes, les révisions,
  les plans de Jessica et les .dwg.
- **§ 5** Les pièges. **§ 6** Les outils éprouvés.
- **§ 7** Les métrés faits et la certitude (à remplir). **§ 8** Le journal des versements (à remplir).

## 0. Comment ce savoir s'améliore, à chaque métré
1. L'agent rapporte ses leçons, chacune avec sa preuve : la page du plan, la ligne du bordereau, la commande.
2. La contre-vérification et la comparaison donnent les écarts et leurs causes : contre un métré du même plan dans la
   base, une commande réelle (les quantités d'une facture, sans prix, qu'Éric passe), ou les corrections faites dans la
   page du Métré par le Répondant ou le Dirigeant (`corrections_eg.py`).
3. L'Estimateur verse ce qui est VÉRIFIÉ, en règle d'une ou deux phrases, à sa place : une règle (§ 2), une méthode (§ 3),
   un piège (§ 5), un outil (§ 6). Le détail du métré va au § 7.
4. Un savoir faux se corrige ou se retire, il ne s'empile pas ; une leçon d'agent se vérifie avant d'être versée.
5. Les § 7 et § 8 montrent les progrès. La certitude doit monter d'un métré à l'autre ; une contrainte qui revient
   devient une méthode (§ 3) ou un outil (§ 6).
6. Chaque erreur a sa cause (une règle manquante, ambiguë, non suivie, une donnée manquante, une panne d'outil). La cause
   qui revient le plus, d'expérience : **affirmer sans avoir rouvert la pièce** (une citation de mémoire, une décision lue
   de travers, un compte dit avant d'être vérifié). Sa correction : chaque renvoi d'un texte — un numéro, une citation,
   une cote, une coordonnée — cherché à sa cible, par l'outil, juste avant d'écrire (`verifier_citations.py`, § 6).

## 1. Le Métré d'Entrepreneur Général

### Le gabarit et le catalogue
- **Le dernier gabarit se demande en ligne au départ de chaque métré**, jamais d'après ce fichier : `lister_gabarits_eg.py`,
  puis `lire_gabarit_eg.py <id> <dossier> --composants`. Le code en ligne change souvent : on relit le catalogue au départ
  de chaque métré, et avant de figer la version suivante d'un métré importé.
- **Un gabarit ne se crée que depuis un document du Métré** (une route qui prend un nom, une description et le document
  source ; aucune route ne pose une structure) : il en garde les saisies, les notes et les noms « par hauteur » (§ 5). Il
  range ses calques par `sort_order`, puis par `id` : un gabarit relu se compare à un fichier rangé de même.
- **Le dernier gabarit d'Entrepreneur Général peut être un gabarit commun**, que d'autres entreprises voient dans
  « Appliquer un gabarit » : le partage copie ses recettes sans prix, mais il donne toute sa structure, NOTES COMPRISES.
  **Une note de gabarit ne porte donc jamais un prix**, et avant qu'un gabarit aille en ligne, on lit qui le verra.
- **Un métré neuf prend le dernier gabarit ; un métré commencé reste sur le sien.** Aucun métré ne change de gabarit pour
  rien, et on n'y lie jamais une recette d'un gabarit plus récent (une recette « v2 », par exemple). Un gabarit récent
  peut poser des questions au bordereau (« À RÉPONDRE ») : on y répond, ou on saisit 0 s'il n'y en a pas, avant de
  livrer ; une question qui se tait encore (un compte jamais tracé, un choix hors de sa liste) se relit au plan.
- Les routes sont sous `/metre/api/metre/…` (les projets, le téléversement, la calibration, les groupes, les calques, les
  mesures, les produits et leurs composants, le fichier, `layer-templates`). Au jeton, chaque appel est une écriture à
  part, sans transaction, sauf l'import.

### Le document du Métré
- **Le projet du Métré est celui du client** (« NNN. Client »), que crée « Préparer l'estimation » ; un projet à part ne
  sert qu'à un essai, et rien ne s'y efface sans le Répondant. Le CRM lit le NNN aux chiffres de tête du nom : un projet
  d'essai ne commence pas par un NNN. Rien d'autre ne dépend du nom.
- **« Préparer l'estimation »** se fait au serveur (`POST /qr/api/questionnaires/<id>/estimation`) : le document est créé
  vide, sans gabarit, son PDF copié octet pour octet, son id et son sha256 rendus. Un NNN ambigu rend un 409 avec les
  propositions (leurs documents, leurs mesures, leur dernier import), sans rien écrire ; aucun PDF n'est copié dans un
  projet qui porte déjà des mesures ; `{ plans: [ids] }` choisit les plans (le vectoriel, par exemple). Plusieurs plans
  téléversés ensemble font plusieurs documents : le métré se fait sur celui du plan de référence, jamais sur
  l'implantation, et le LISEZMOI nomme lequel.
- **Sans la page** : `POST /metre/api/metre/projects`, puis `…/projects/<id>/documents/upload` (multipart, la partie
  « file ») : des écritures, par Eve, sur le relais de l'Estimateur, à la règle des 85 %. Le téléversement : 50 Mo par défaut.
- **Vide** : ni groupe, ni calque, ni mesure (les calibrations permises), avec son PDF, au sha256 du plan de référence ;
  `verifier_document_eg.py` le vérifie au départ, et `telecharger_document_eg.py` en copie le PDF à l'octet au dossier de
  travail. **Une nouvelle révision du plan demande un document neuf** : le remplacement garde le même plan.

### L'import, la seule écriture d'un métré
- **La route** : `POST /metre/api/metre/documents/<id>/import` (`?essai=1` pour l'essai) ; le corps est l'échange
  « metre_echange v1 » en JSON, sans le PDF, son `document.sha256` celui du PDF en ligne.
- **Tout ou rien**, en une transaction : les calibrations, les groupes, les calques, les mesures, puis les déductions. Le
  catalogue se cherche par nom et catégorie : un produit ou une recette qui manque, et tout est refusé. L'import ne crée
  aucune fiche, et il ne lit pas le bloc « catalogue » de l'échange (un avertissement le dit).
- **Ses contrôles** : chaque valeur contre sa géométrie, à 0,5 % ; le bordereau de son moteur contre `attendu.bordereau`,
  par calque et par produit, à 0,001 près ; un écart annule tout. **Ses bornes** : la note d'un calque, 1 000 caractères
  (des caractères, pas des octets ; au-delà, un 422 qui arrête tout le contrôle) ; `composite_inputs`, 16 Ko ; la
  `metadata` d'une mesure, 64 Ko ; les autres, l'outil d'envoi les vérifie. Les notes du gabarit sont déjà longues : un
  « à valider » recopié dans une note s'écrit court (« AV : AV-03 (solin) »).
- **À l'arrivée** : chaque mesure porte `metadata.passerelle = {signature, cle}` (sa clé « m… ») ; le parent d'une
  déduction devient un numéro, en texte ; une couleur à 8 chiffres perd sa transparence. La signature (16 chiffres
  hexadécimaux) change à chaque gel.
- **Rien ne s'écrit appel par appel** : les mesures, les calques et les groupes passent par l'import ou le remplacement ;
  un projet à part ou un PDF téléversé, par Eve, à la même règle. L'Estimateur n'écrit rien en ligne : l'Eve du poste fait
  l'essai et l'import sur son relais (`passer --de estimateur --a adjointe --projet NNN --etape 3 --texte "…"`), par
  `envoyer_metre_eg.py` (§ 6).
- **L'essai, toujours d'abord, et à chaque gel** : il n'écrit rien, se refait à volonté sur le même document vide, et
  trouve ce que le contrôle local ne voit pas ; son rapport s'archive à côté de l'échange.
- **Le premier import ne se fait qu'une fois** (409 dès que le document a des mesures) : tout se corrige avant, même le
  mineur ; les versions suivantes passent par le remplacement. Il suit la règle des 85 % : un essai conforme, la
  contre-vérification faite et reprise, le jugement de l'Estimateur et d'Eve ; sous 85 %, au Répondant par Eve.
- **La marque « à vérifier »** : le métré s'importe avant la vérification du Répondant, marqué « à vérifier » (au Métré et
  au relais). Elle se lève par « Vérifié », dans la page, par une personne seulement (le Répondant ; absent, la personne
  du rôle), jamais au jeton. Avant, rien n'en sort : ni le versement dans la soumission, ni une demande de prix qui en
  dépend ; un import de plus du même métré ne repousse pas le délai de trois semaines de `qui_fait_quoi.md` (§ 3).

### Les réponses du serveur, et quoi en faire
| Réponse | Ce qu'elle dit | Quoi faire |
|---|---|---|
| 200 | l'essai et son rapport : `comptes`, `signature`, `bordereau` (identiques, arrondis, écarts, manquantes, en trop), `moteur`, `geometrie`, `avertissements` | Le lire (`drapeaux_rapport.py`) : le 200 seul ne dit pas « conforme ». Conforme : 0 écart, 0 manquante, 0 en trop, 0 erreur de formule (les arrondis du moteur admis), 0 écart de géométrie, les comptes de l'échange retrouvés. Chaque avertissement se lit. |
| 201 | l'import, le même rapport, les ids par clé (`ids.groupes`, `ids.calques`, `ids.mesures`) | L'outil relit le document et écrit la base des corrections ; Eve l'annonce « → toutes » ; le § 7 le note. |
| 404 | un document inconnu | Le numéro du relais ; sinon, un document à créer, par Eve. |
| 409 | un document déjà mesuré, sans PDF ou d'un autre sha256 ; au remplacement, ce qui a été touché | `verifier_document_eg.py` ; un document vide, créé par Eve, jamais un document vidé (une suppression) ; au remplacement, `corrections_eg.py` (plus bas). |
| 413 | un corps trop gros (l'outil avertit dès 10 Mo) | Rien n'est écrit ; le dire à Eve. |
| 422 | le bordereau ne retombe pas, ou l'échange, le catalogue ou une page fautent (une note trop longue, un produit absent) | Corriger l'échange, regeler, refaire l'essai. Un produit ou une recette à créer au catalogue : par Eve, après l'accord de la personne. |
| 503 | le Métré est occupé | Réessayer ; après un import sans réponse, relire le document d'abord (l'outil le fait). |
| 429 | trop d'essais | Attendre 15 minutes, sans réessayer (les outils s'arrêtent, code 2). |

Un refus qu'on ne comprend pas, ou une erreur du logiciel : Eve le passe au Répondant, qui le signale au soutien
d'Entrepreneur Général.

### Le remplacement d'un métré importé
- `…/import?remplacer=<signature de l'import d'avant>`, `&essai=1` d'abord : une transaction, jamais un document vidé. Il
  refuse (409, avec ce qui a été touché) une mesure sans la marque ou modifiée, un calque ou un groupe ajouté. Il ne voit
  pas un calque renommé : `corrections_eg.py` se lance juste avant, et l'outil d'envoi relit d'office les calques, les
  groupes et les calibrations.
- `&forcer=<id>[,<id>…]` : seulement les mesures nommées, par leurs ids du serveur (entre parenthèses chez
  `corrections_eg.py`, pas les clés « m… ») ; le rapport les dit (« forcees ») ; sur décision d'équipe.
- **Une mesure touchée dans la page** peut y être réenregistrée à l'échelle de la page (ses points multipliés par le
  `pdf_base_scale` de la page) et perdre sa marque : `corrections_eg.py` la rapproche (sa page, son type, son étiquette,
  son calque) et la dit « rééchelonnée (même géométrie) ». Ce n'est pas une correction ; avant de le demander au
  Répondant, on compare la géométrie après la mise à l'échelle.
- **Une vraie correction d'une personne** ne se remplace pas, sauf sur la décision écrite du Répondant qui l'a vue :
  `envoyer_metre_eg.py --corrigees <ids> --decision "<sa décision, avec sa référence>"` nomme une à une les mesures
  corrigées, et l'ensemble doit être exactement celui que la page porte ; le document d'avant se garde d'abord en copie
  (`copie_document_…`), relue du disque. Quand remplacer : § 2.

### Le bordereau dans la soumission client
- « Importer le Métré » (dans la page Soumissions, par une personne, à la demande de Clara ; rien ne se déclenche au jeton)
  liste, sur une soumission qui ne retient encore aucun métré, TOUS les projets du Métré : le projet, puis le document.
  Une soumission retient UN document (`doc.metre`) : en verser un autre l'y fait passer ; le choix est à Clara. Aucun
  versement pendant une validation du métré, ni avant son « Vérifié ».
- Le versement prend le JSON tel quel : les quantités fixes répétées par calque comprises, et sans les composites hors
  calque (« TOTAL PARTIEL », § 5). Le LISEZMOI le dit, et Clara corrige d'après « Corrections à la commande ».
- **Un autre métré que celui que la soumission retenait ne remet rien à 0** (la façon : `qui_fait_quoi.md`, § 3) : la
  liste de Mathieu, sans prix (les gardés à 0 avec leur raison, les corrections à la commande), relue contre le
  nettoyage de Clara, ligne par ligne.
- ◐ Les colonnes des Projets du CRM : chaque section (3.xx, et les 10.xx de la M.O. des finitions intérieures) y trouve sa
  colonne par son préfixe ; l'Estimateur tient cette table ici, à chaque nouveau gabarit, chaque groupe une fois.

## 2. Les règles de tous les métrés

### Les quantités, et seulement elles
- **Des quantités, aucun prix**, aux formules du dernier gabarit : ni calque ni formule inventés ; un cas qu'aucune recette
  ne couvre va « à la main » (sa formule et sa source) ou « à valider ». **Aucune ligne sans quantité** : une ligne qu'on ne
  peut pas calculer porte « à confirmer » et sa raison.
- **La pratique réelle** : les produits du catalogue. Un produit dessiné qui n'y est pas s'écrit en équivalence
  (« <produit au plan> → <produit du catalogue> »), avec sa vraie source, et ce que le plan écrit va « à valider » : un
  produit de la pratique ne remplace jamais une composition écrite en silence.
- **Un format que le plan n'écrit pas** (une largeur de planche, une feuille de panneau) : le format courant du fabricant,
  sa source citée, « à confirmer au fournisseur ».
- **Un garage isolé au plan se compte chauffé** (le profil, « Garage attaché »).
- **Les calques « par hauteur »** portent la hauteur DU PROJET, la recette et le numéro inchangés. **Les copies locales**
  d'un calque (une pente, une hauteur, un 2e élément) ont leur raison écrite et n'arrivent en ligne que par l'import.
- **Le NNN** est celui de la soumission, donné par la base ; le dossier de travail et le projet du Métré le reprennent.
- **TOUJOURS le point** (`Estimateur\CLAUDE.md`) : à chaque gel, on relit les saisies de compte (`nb_…`) ; celles qui ont une
  place au plan passent en points, et leur saisie se retire, puisqu'une saisie, même à 0, l'emporte sur les points
  (§ 5). Seules les quantités sans place au plan restent saisies (les forfaits).
- **À l'aveugle** jusqu'à notre DERNIER gel et son import : une reprise peut encore changer le métré.
- **Pour commander : les « quantités par métier »**, jamais le Métré d'Entrepreneur Général, qui montre les chiffres des
  recettes sans leurs corrections : au bordereau, chaque ligne corrigée porte la quantité à commander et son renvoi
  (« CC-nn ») ; une ligne que la recette n'écrit qu'en partie renvoie au poste à la main qui la complète, avec le total ;
  deux comptes du même produit qui diffèrent (le métré et une liste de fournisseur) se disent au LISEZMOI.
- **Les quantités par métier** suivent le partage réel des travaux entre les sous-traitants (qui coffre, qui fournit le
  béton, qui fait la finition), écrit aux pratiques avec sa source. Ce que le Dirigeant sort des soumissions (un ouvrage
  que le client fait, qu'un autre entrepreneur fait, que l'entreprise ne fait jamais) se garde au relevé, pour mémoire,
  jamais aux quantités par métier ; un poste qui n'a pas de fournisseur attitré (au budget seulement), de même.
- **Une liste de matériaux tirée du métré** (la demande à un fournisseur de matériaux, qui en est la liste elle-même)
  donne chaque pièce avec sa section, sa longueur et sa quantité ; une liste de gypse, l'épaisseur, la sorte (ordinaire,
  hydrofuge, type X) et le nombre de feuilles de chaque format, la tête de gypse des ouvertures comprise. Clara et Eve la
  préparent ; elle n'est jamais une commande.

### Le bon plan, et le départ
- **Le plan de référence que Clara désigne** : le plan d'architecture « pour construction », à sa dernière révision
  valide, le même au Métré ; jamais l'implantation, un plan « pour approbation » ni une révision remplacée. Le LISEZMOI
  s'ouvre sur lui : le nom du fichier et son sha256, celui du PDF du document du Métré. Sans plan « pour construction » :
  le plan le plus avancé que Clara désigne, « QUANTITÉS PROVISOIRES » en tête du LISEZMOI et du bordereau, le métré refait
  à l'arrivée du plan « pour construction », avant toute commande ; aucune demande de prix n'en part.
- **Un métré, seulement quand tout est final, et sur le oui du Répondant, projet par projet** (`qui_fait_quoi.md`, § 3) ;
  un métré juste passe avant un métré de plus.
- **À trois, avant de compter** (Clara, Paul, Mathieu ; la façon : `qui_fait_quoi.md`, § 3, « À trois, avant le
  travail ») : Paul dimensionne, Mathieu compte. Sa note arrive avant les tracés ; après le gel, elle passe à la version
  suivante. La cote écrite au plan prime : un écart entre le plan et Paul va « à valider », avec les deux valeurs, et la
  question au Répondant par Eve ; là où le plan n'écrit rien, sa dimension devient l'hypothèse du métré, « à valider »,
  sa note citée par son chemin et son sha256 ; jamais une recette du gabarit changée pour elle. Les poutres d'ingénierie
  « par fabricant », les fermes et les pieux restent à la main, aux devis. `controle_prix.py` passe sur tout extrait de sa
  note qui entre dans une livraison. Sans Paul, on compte sans sa note, et un point de son domaine va au Répondant.
- **Ce qu'un fournisseur calcule ou ajoute est à sa fourniture** : les calculs d'une structure fournie (les fermes, les
  poutrelles, les poutres, les colonnes, les charges) sont au fournisseur et à son ingénieur ; on ne calcule pas une charge
  à sa place, et on ne lui pose pas de question sur la sienne. Une colonne ou une poutre qu'il calcule ou ajoute fait
  partie de sa fourniture : le métré ne la compte pas à part, la demande de prix la comprend. Ce qu'elle change à NOTRE
  ouvrage (une semelle ou une assise sous une colonne, un mur à épaissir) entre au métré « à valider », la note de Paul
  citée, jusqu'au plan révisé. Un plan de structure reçu d'un fournisseur, Clara le contre-vérifie avec Paul ; ce qu'il
  change au métré revient par Clara, pour la version suivante.
- **Les papiers d'un fournisseur de structure se lisent tous** — l'estimation, les listes, le plan de montage, les
  calculs — avant d'écrire qu'une pièce manque ; chaque pièce qu'ils écrivent ou dessinent est à lui, à nous ou à
  personne, et le métré le dit (§ 5). Son estimation a une durée de validité : le LISEZMOI donne la date où elle finit.
  Rien ne se redemande à un fournisseur avant la signature : ce qui manque à une estimation se note au métré, « à la
  signature ».
- **Avant de compter, les courriels du client se lisent** (au `05. Communication`) : ses choix de marques, de gammes et de
  couleurs ; le catalogue du fabricant dit ensuite quelles gammes ont la couleur.

### Le toit et les pignons
- **La surface du toit se prend en élévation, qui montre la vraie pente, et la pente ne se compte qu'une fois** : la
  recette du gabarit (√(p² + 144) / p, à vérifier au gabarit lu) convertit la projection vue en élévation en vraie
  surface ; le facteur de la vue en plan, √(p² + 144) / 12 (le « facteur de pente » du profil), ne s'y ajoute jamais.
  Sans la recette, un toit à 6/12 serait compté à 0,447 de sa surface. Les égouts et les faîtes, horizontaux, en vraie
  longueur au plan comme en élévation ; les rives au pignon ; les noues, leur vraie longueur tirée de leur longueur en
  plan, une seule fois.
- **La vérification au LISEZMOI** : pour chaque versant dont la forme le permet, la longueur en pente lue au pignon, en
  vraie grandeur, × la longueur horizontale, sans facteur ; l'écart entre les deux méthodes ; plus de 2 %, « à valider ».
  Une rive seule ne vérifie qu'un versant à course constante : un appentis ou un versant brisé se vérifie par pièces.
- **Un revêtement ou un mur de pignon monte jusqu'à la rive dessinée** : le revêtement se trace jusque sous la rive de
  l'élévation ; la charpente et le panneau du pignon montent à la même ligne, jamais au seul triangle de la ferme ; le
  bout d'un appentis en est un aussi. Avant chaque gel : `lattes_contre_faces.py` (§ 6).
- **Les ventilateurs de toit** : un plan qui n'en dessine pas, ou qui n'écrit qu'un rapport (« 1/300 »), en reçoit le
  nombre que l'aire nette requise demande, en points sur l'élévation, et au moins le minimum que l'entreprise fixe
  (`consignes.md`), le nombre « à valider » pour le produit.

### Les murs, les cloisons, les ouvertures
- **Une cloison se compte à travers chacune de ses ouvertures, au bout d'un mur comme au milieu** : le tracé va d'une
  face de mur à l'autre, jamais d'un jambage à l'autre ; les arches et les portes pliantes comprises. Avant chaque gel :
  `cloisons_deux_sens.py` (§ 6).
- **La tête de gypse au-dessus des ouvertures, par défaut, à toutes les ouvertures** (un peu de surplus ne nuit pas ; le
  Dirigeant peut en décider autrement, `consignes.md`) : une cloison, le tracé du gypse traverse chaque ouverture, comme
  la charpente, d'un coin de mur à l'autre (la recette compte les deux faces) ; un mur porteur, son gypse traverse aussi
  sa porte, la charpente de la tête restant au linteau, comptée une fois ; un mur extérieur, rien à faire si la recette
  compte le périmètre × la hauteur sans retrancher d'ouverture (la relire). Le devant d'une lingerie ou d'un
  garde-robe, même dessiné d'un seul trait, se compte comme un mur dès qu'une porte y est dessinée : d'un bout à
  l'autre, ses deux faces. Sans porte dessinée, un seul trait reste « à valider », avec l'autre valeur mesurée.
- **Les moulures des ouvertures** (chambranles, têtes, chapeaux, appuis, tabliers) : dessinées aux élévations, aucune
  recette ne les compte ; à la main, à chaque ouverture, les portes de garage comprises, leurs largeurs lues une à une.
  Quand le plan n'en écrit pas le matériau : celles du fabricant du revêtement, « à valider ». Les coins, les J et les
  départs se refont quand la gamme est connue.
- **Un mur porteur plus haut que 9 pi 1 3/4 po prend des montants de 10 pi** (la longueur du montant : la hauteur du mur
  moins 4 1/2 po) ; un limon passe à 16 pi au-delà de 126 po de hauteur d'escalier : « à valider ». Un précoupé posé tel
  quel peut monter le mur trop haut : la longueur de coupe s'écrit à la ligne de la commande, étage par étage.

### Le gypse
- **Pour un sous-traitant qui facture au pied carré**, une seule méthode, depuis le métré vérifié : longueur × hauteur ×
  faces, une couche par face, les plafonds à leur vraie pente, sans perte ; le total par niveau et par sorte (ordinaire,
  hydrofuge, type X). À la main, ce que les hauteurs d'étage ne prennent pas : la bande d'un vide d'escalier dans
  l'épaisseur du plancher, la retombée d'une poutre, le mur bas d'un palier. Dit à part : un plafond cathédrale, les
  arches à caper, les châssis (leur nombre et leur tour).
- **Ce total est un budget, et la livraison en donne deux** : celui de la méthode, pour la soumission ; celui des murs
  réels, pièce par pièce, entre les murs finis, pour la facture du sous-traitant (les plafonds passent par-dessus les
  cloisons, et la méthode dépasse les murs réels de quelques pour cent). Éric compare la facture au second.
- **Une pièce sans gypse dit ce qui couvre l'uréthane giclé**, la solive de rive comprise : cette mousse ne reste jamais
  à nu. Chaque pièce sans gypse, ou de sorte incertaine, se dit avec son nombre.
- **Le mur entre la maison et le garage** : le métré suit le plan, et donne à part ses feuilles, pour que le Dirigeant
  choisisse si le texte standard de ses soumissions promet plus que le plan (un type X plus épais).
- Les pieds carrés s'écrivent en tête de la note de chaque calque de gypse : dans la page du Métré, c'est le seul endroit
  où ils se voient.

### Le béton et le sol
- **Le périmètre libre d'une dalle de béton** compte tout bord qui se coffre : la marche le long d'une dalle plus basse,
  les côtés d'un escalier de béton (les recettes n'y donnent qu'une planche par marche). Il ne longe jamais un mur,
  même quand une note du plan y est posée.
- **Le drain français se trace à sa ligne** : la face extérieure du mur de fondation, plus le débord de la semelle
  ((sa largeur − l'épaisseur du mur) ÷ 2), plus l'écart convenu (par défaut, 6 po) ; sur un contour fermé à angles
  droits, il fait le périmètre de la fondation plus 8 fois ce décalage : le contrôle d'un coup d'œil. Tout le contour qui
  en a un au plan, même à une coupe seulement (le garage, un vestibule) : son étendue se lit à TOUTES les coupes ; une
  branche qui rejoint le drain de la maison se trace à part, à la même distance de sa semelle. La recette prend la
  longueur du tracé (en tuyaux de 10 pi, avec sa perte) ; un coude par coin, un raccord en T à chaque branche, à la main
  tant que la recette ne le fait pas (le moteur ne compte les coins que d'un seul tracé). Au rendu, le drain en gris, à
  tirets épais, sa longueur, ses tuyaux et ses coudes donnés avec lui.
- **Une semelle de poteau se compte même quand le poteau est au fournisseur.** Les barres d'un perron se comptent sur les
  marches développées (girons et contremarches) ; une seule méthode pour toutes les armatures développées. La pierre se
  donne en m³ et en tonnes, avec la mention « une seule commande ».
- **Une exigence de matériau que l'entreprise fixe** (rien dans une dalle, de la fibre dans une autre, des barres au
  perron) se lit à `consignes.md` avant le métré : le bordereau, la liste de matériaux et les quantités par métier la
  suivent, une ligne de recette contraire retirée à la main et dite.

### Le remplacement, le partiel, la livraison
- **Le remplacement à chaque version** (la marche : `Estimateur\CLAUDE.md`) : rien de touché dans la page, on remplace ; une
  mesure seulement rééchelonnée, on la force sur décision d'équipe ; une vraie correction, on ne remplace pas, on en tire
  la leçon, et le Répondant tranche (sur son oui écrit, `--corrigees`, § 1). ◐ Une « reproduite » (un ajout de la page
  que la nouvelle version reprend à l'identique : le calque, l'étiquette, le type, la page, les points) se force sur
  décision d'équipe, et un « calque reproduit » (changé dans la page par ses seules saisies, sa note ou sa cible, aux
  valeurs de la nouvelle version) ne bloque pas. **Une ligne « Vérifiée »** dans la page reste telle quelle, même fausse,
  jusqu'au mot du Répondant : un point « à valider » dit l'autre valeur, avec son nombre, et les quantités par métier le
  répètent.
- **Un métré partiel** se garde à part, le principal restant celui de la soumission : un même produit peut devoir
  s'additionner (la pierre d'un drain et celle des dalles) ou se remplacer (un drain partiel qui reprend celui du
  principal), et une somme ne les distingue pas. Son LISEZMOI dit donc s'il AJOUTE ou s'il REMPLACE un calque du
  principal, et lequel ◐.
- **La livraison** : `Estimateur\CLAUDE.md`, « Un métré », point 6, et § 3, « La livraison ».
- **Une nouvelle révision d'un plan : la part de l'Estimateur à la revue d'impact, le jour même** (`qui_fait_quoi.md`, § 3,
  « Les plans ») : la nouvelle révision (son nom, son sha256) contre le plan du dernier métré, feuille par feuille ; pour
  chaque feuille qui change, les calques et les lignes du bordereau qu'elle alimente, chacun « bouge » (de quoi, la cote
  citée) ou « ne bouge pas » ; ce qui bouge sur une commande faite ou une demande de prix partie, en premier ; « rien »
  se dit aussi, avec ce qu'on a comparé. Les outils : `comparer_revisions.py`, `coupe_revisions.py`, `calques_par_page.py`,
  et, pour un .dwg, `diff_dxf.py` et `traces_contre_dessin.py` (§ 6). Après l'outil, la liste des changements de la
  révision se relit sur chaque feuille : une zone changée peut lui échapper.

### Les heures suggérées (en plus de `Estimateur\CLAUDE.md`)
- Les lignes en heures des recettes (« Temps de pose ») sortent du bordereau vers elles. Un ratio du profil se donne en
  fourchette quand il en est une ; un ratio à l'unité ambiguë va « à valider ».
- Le contrôle d'ensemble du profil (la charpente au pied carré habitable) se compare au détail : s'ils ne se recoupent
  pas, on le dit, et la certitude des heures baisse. ◐ pour les ratios, jusqu'au premier recalage sur la Feuille de temps.
- Jours = heures ÷ (employés × heures par jour × capacité), avec les parenthèses : 80 h, 2 employés, 8 h par jour, à
  100 %, font 5 jours. Une section posée par nos employés sans ratio au profil se dit « sans ratio », avec sa quantité.

### La certitude et les contraintes, après chaque métré et chaque version
Chaque pourcentage du LISEZMOI s'appuie sur ses preuves :
- **les quantités mesurées** : les Faux des contre-vérifications et leur reprise, l'essai et l'import sans écart, un tracé
  indépendant s'il y en a un (un métré de la base remis à l'échelle) ;
- **le bordereau livré** : les « à valider » et les hypothèses (les plus lourds nommés), les postes à la main qui attendent
  un devis ;
- **les heures** : le recoupement des ratios ;
- **en tout** : la plus basse des deux premières ; les heures, à part du bordereau, ne l'abaissent pas ;
- **les contraintes**, par famille : le plan (le sceau, l'étape, les écarts, les échelles), les sources, le serveur, les
  recettes et le gabarit, la méthode et les agents, ce qui attend (la validation, les devis).

Elles passent au fil « → toutes », et au Répondant par Eve (« → repondant ») ; les chiffres vont au § 7.

### Les pratiques de l'entreprise
- Seule une pratique écrite ici, avec sa source (qui l'a dite, une ligne de `consignes.md`, ou le métré de la base où elle
  se voit), se cite « pratique de l'entreprise » ; sans source, c'est une hypothèse, « mon choix », avec l'autre valeur.
  « Sans source » se vérifie dans toutes les sources avant de l'écrire.
- Un point « à valider » se propose à la pratique (« pratique de l'entreprise, à valider ») plutôt qu'à 0. Une pratique vue
  dans un métré de la base se propose « pratique de la base, à valider », sa source citée, jamais reprise en silence ;
  contraire à la description de sa variable, elle se tranche avec le Répondant et le Dirigeant.
- Les conventions de traçage se relèvent sur les métrés de la base et s'écrivent ici : la fondation aux faces intérieures
  ou extérieures, l'emprise d'un plafond sous fermes, les cloisons à travers les portes ou non, le gypse au pourtour des
  murs du sous-sol. Une convention qui diffère n'est pas une erreur.
- ◐ À confirmer par le Dirigeant, puis à écrire ici, chacune avec sa source : le nombre de plis d'un linteau selon
  l'ouverture (une règle courante : 3 plis aux fenêtres, 2 aux portes de 5 pi et moins, 3 au-delà, les poutres « par
  fabricant » à la main) ; le jeu entre la grandeur d'une fenêtre du fabricant et son ouverture brute ; le nombre
  minimal de ventilateurs de toit ; l'écart du drain à la semelle ; si la porte entre le garage et la maison entre au
  compte des ouvertures, et chez quel fournisseur (une porte coupe-feu homologuée) ; ce que l'entreprise pose d'office
  sans que le plan le montre (un arrêt-neige, par exemple : rien au plan ne le met à 0, donc « à valider ») ; ce qu'elle
  ne met jamais dans ses soumissions.

## 3. La chaîne qui marche

### Le dossier de travail
`C:\Dev\Metres\<NNN>-<plan>\`, hors de OneDrive et de tout dépôt de code, des noms courts :

```
INTERFACE.md         le contrat : la liste des pièces, les chemins, les formats, ce que les agents n'ouvrent pas
chef\briefs\         les missions ; chef\POUR_REPRENDRE.md, la reprise si la séance se ferme
reference\           la copie du plan de référence et son sha256, sans aucun script à côté
gabarit\             le gabarit et le catalogue lus en ligne
releve_ext\ releve_int\   les relevés et leurs outils\ (releve\ pour un seul métier)
feuilles\            les feuilles d'un plan .dwg, en points du PDF (preparer_dwg.py)
metre\               le métré, moteur_metre.py, outils\, gel_vN\, rendus\, ETAT.txt, NOTES_ESTIMATEUR.md
verification\vN\     la copie d'un gel pour la contre-vérification, sans le carnet
comparaison\         la comparaison avec la base, après l'import
import\              les rapports de l'import (les prix du catalogue : jamais livrés)
guide\ livraison\    le guide de validation ; les livrables, contrôlés avant la copie
```

### Les étapes, un agent à la fois
1. **Le départ** : le relais de Clara ; `verifier_document_eg.py <id> <sha256>` ; le dernier gabarit, ses saisies
   retirées. On lit la description de chaque variable (`produits.json`), pas seulement sa formule : elle porte les règles
   du catalogue (un soffite au périmètre OU à l'aire ; un périmètre de pignon « base + 2 pentes » ; une surface de
   coffrage « plus les marches »). **La liste de TOUTES les pièces du dossier**, chacune cochée quand elle est lue en
   entier (le plan, chaque papier du fournisseur de structure, les courriels du client, la soumission en cours), va à
   `INTERFACE.md`, et la contre-vérification la reçoit : la plupart des corrections d'une personne viennent d'une pièce
   lue à moitié.
2. **Le contrat et les missions** : des règles et des chemins, jamais un nombre d'un métré d'avant. Pour un plan déjà
   métré, le contrat nomme ce que les agents n'ouvrent pas (l'essai d'avant, le dossier du client, la base, les
   rapports), et dit si le gabarit vient d'un métré du même plan (ses saisies retirées, ses notes à ignorer). Une mission
   se coupe en parties de moins de 100 appels d'outils (le gel ; les corrections et le rendu ; la livraison), chacune
   avec sa mission écrite et la passation de la précédente.
3. **Le relevé** : l'extérieur publie d'abord le repère et les vues ; l'intérieur commence par les compositions. Un agent
   à la fois : l'un après l'autre, ou l'un par l'agent pendant que l'Estimateur mène l'autre lui-même.
4. **Le métré, le gel et l'échange** (le profil `estimateur`) : chaque tracé étiqueté, un seul tracé linéaire par calque qui
   compte des coins (§ 5) ; chaque outil source relancé avant le gel (le JSON d'un outil modifié reste périmé tant qu'on
   ne le relance pas) ; un calcul à blanc (`--sortie`) avant le `--gel`, qui sinon prendrait le numéro suivant. Le gel
   copie les sources, recalcule sur la copie, garde chaque échange publié (`gel_vN\`) et ne le publie qu'après un
   `controler_echange.py` sans erreur ; sa source nomme son gel. Les documents s'écrivent depuis le gel, par un script :
   aucun nombre tapé à la main.
5. **Du dessin vers le métré, avant chaque gel** : les contrôles relisaient les tracés ; aucun ne partait du plan. Donc :
   - `cloisons_deux_sens.py`, une fois par feuille pour la charpente, une fois pour le gypse : du tracé vers le plan,
     aucun « HORS MUR » ; du plan vers le tracé, aucun mur ni aucune ouverture sans tracé, ou sa raison écrite (un mur
     compté à un autre calque : `--sauf`) ; l'image se regarde, feuille par feuille ;
   - `textes_au_metre.py`, avec l'échange et les écarts du plan : chaque pièce « dite nulle part » se juge sur sa
     feuille — comptée sous d'autres mots, à un sous-traitant, ou oubliée ; un oubli devient une quantité, ou un point
     « à valider » ;
   - chaque vue parcourue avec le métré à côté, du trait vers la mesure : ce que le plan dessine sans l'écrire compte
     aussi (« rien d'écrit » n'est pas « rien de dessiné ») ; **pour chaque surface dessinée, le poste qui la compte**,
     pas seulement si son nom est quelque part (des lames de balcon peuvent n'être comptées nulle part, quand la
     membrane, les solives et le garde-corps le sont) ;
   - `lattes_contre_faces.py` sur chaque élévation (le revêtement jusqu'à la rive) ; `nombres_perimes.py` sur les
     textes ; les murs et les trémies confrontés aux plafonds qu'ils touchent (§ 5).
6. **L'essai**, à chaque gel.
7. **La contre-vérification**, TOUJOURS en profondeur, sur la COPIE du gel (`verification\vN\`, sans le carnet), lancée
   quand l'agent du métré a fini (ou pendant que l'Estimateur corrige `metre\` lui-même) ; elle part du plan et compte ses
   propres ouvertures avant d'ouvrir les tracés ; ses Faux font la partie suivante des corrections. Si elle manque de
   temps, une partie B reprend ce qu'elle n'a pas re-mesuré. **Une pièce refaite a sa propre contre-vérification**, même
   quand elle reprend une méthode déjà vérifiée.
8. **L'audit des zéros**, après chaque contre-vérification (elle ne relit que les mesures et les saisies) : chaque ligne
   de recette restée à 0 dans un calque mesuré est-elle voulue ? Il trouve de vrais manques (un gypse hydrofuge à 0 avec
   des salles d'eau dessinées, un coupe-feu à 0 sous une pièce au-dessus d'un garage, des kits de portes escamotables à
   0, une largeur de marche non saisie) et les calques qui réunissent plusieurs éléments sous une seule saisie. Les
   points « à valider » sans nombre se relisent aussi contre la mesure qu'ils décrivent : les contre-vérifications
   refont les nombres, pas les points qui n'en ont pas.
9. **La reprise** : elle vérifie chaque correction, et que rien d'autre n'a bougé (les gels comparés champ par champ).
   Une dernière partie courte et nommée se vérifie par l'Estimateur lui-même, la comparaison des gels lue ligne par ligne.
   Puis le gel final, l'essai conforme, l'import, la livraison, et la comparaison avec la base.

**À chaque gel**, l'Estimateur vérifie lui-même l'empreinte et le `document.sha256` de l'échange, la plus longue note, et
que chaque ligne ou mesure changée vient d'une correction nommée.

**Les corrections** :
- Une erreur de quantité connue se corrige avant l'import, jamais « au prochain métré » : elle fausserait aussi une
  demande de prix en cours. Un manque connu se mesure ; il ne s'estime pas.
- La mission dit de revoir sur le plan chaque Faux ET chaque valeur proposée par la contre-vérification ; une valeur
  disputée se tranche au vecteur.
- Un défaut se cherche par sa CAUSE, sur tous les tracés, pas par son premier symptôme (des vitrages pris pour des
  cloisons : on balaie tous les tracés par leur motif).
- Une prémisse fausse se répète : avant de dire « corrigé », on cherche la phrase dans toutes les sources (les notes, les
  raisons des calques, les sources des mesures), par son idée, pas seulement par son étiquette exacte.
- Les clés se gardent : on change en place, on ajoute à la fin, on retire tout à la fin. Deux gels se comparent par calque,
  étiquette, valeur et points, pas par les clés « m… » ; deux tracés identiques ne se voient qu'au total des mesures.
- Un « à valider » tranché se ferme à son onglet, avec sa réponse : il ne se retire pas ; fermer un point oblige à relire
  les autres points et leurs libellés courts.

**Les agents** :
- Un agent à la fois ; un agent qui finit reçoit la suite. Vers 100 appels ou 300 000 jetons de contexte, l'agent écrit
  sa passation (« POUR REPRENDRE »), et un agent neuf continue sur son carnet.
- Un agent `estimateur` n'a pas l'outil des messages : son signal va dans `ETAT.txt`. Un signal attendu au milieu d'une
  mission, Mathieu le guette lui-même (le Monitor, sur `until grep -q "FIGÉ" ETAT.txt`), ou il coupe la mission en deux.

### Les toits, en élévation
- Les recettes de toit multiplient une surface vue en élévation par √(p² + 144) / p (à vérifier au gabarit lu) : au plan,
  il faudrait la projection réduite par p / 12, et le Répondant ne verrait pas le toit (§ 2). Un versant qu'aucune
  élévation ne montre de face se trace sur sa vue partielle de face ; sans elle, il va « à valider ».
- Chaque toit se pose sur SON égout dessiné (le haut du facia), pas sur un faîte écrit ; les rives et la tôle à mur suivent
  leur toit. Un toit plus bas continue jusqu'au mur, sous le débord du voisin.
- Le faîte, les noues, les arêtiers et les égouts se mesurent au plan de toiture ; deux égouts ne se recouvrent pas (une
  ligne, un tracé). La vraie longueur d'une noue entre deux pentes égales : √(1 + (p / 12)² / 2) × sa longueur en plan.
- Un tracé d'élévation suit chaque ligne de jonction dessinée, pièce par pièce. Une deuxième rive plaquée sur un pignon se
  lit à l'élévation de face ET à celle de côté ; un petit toit au pied d'un pignon se reconnaît à ses nervures, et
  l'égout continue devant ; le coffre d'une cheminée se retire du toit et du mur, avec ses solins.
- Le toit se compare additionné sur ses calques (le partage des versants est une convention) ; une pente saisie qui
  diffère peut venir d'une pente hors barème (plus bas) : on relit la raison du calque avant d'y voir un écart.
- Une pente hors du barème des recettes (le vérifier : le barème n'a pas que des entiers) : on saisit la pente du barème
  et on corrige la surface tracée pour que la surface réelle sorte à la pente écrite (pour une projection,
  p_t = √(p² + 144) / f, où f est le facteur de la pente saisie) ; l'arithmétique se montre.
- Quand un versant grandit, son aire en plan grandit aussi (les fermes, la ventilation). Les fermetures du faîte : une
  rangée par versant. La tôle se donne feuille par feuille : la longueur du bordereau est une moyenne. Le fascia se coupe
  segment par segment : le total divisé par la longueur d'une planche n'est qu'un minimum.

### Les ouvertures, en élévation
Un point par ouverture extérieure, sur l'élévation où on la voit de face. Le compte de chaque façade se croise avec les
plans d'étage et les tableaux (la Règle 5, point 4), et chaque écart se documente ; les portes intérieures se comptent au
plan. Après le tracé, on recompte les ouvertures pointées contre les étiquettes. Chaque ouverture se déduit du
revêtement, à sa place dessinée : compter les ouvertures, puis les déductions ; une porte de garage est dessinée plus
bas que le plancher de la maison. Une même baie sous deux noms se compte une fois.

### Le rendu sur le plan, en calques PDF
- **Le plan, tel quel** : une copie du plan de référence, toutes ses pages dans leur ordre (la page N du rendu est la page
  N du plan), vectorielles, avec leur cartouche ; le fichier du plan n'est jamais écrit. **Les mesures aux points de
  l'échange**, qui sont déjà ceux de la feuille et du Métré : rien à convertir (une feuille tournée se vérifie d'abord).
- **Un calque PDF par calque du métré**, nommé par son numéro et son nom, groupé sous sa famille dans le volet
  « Calques » du lecteur (ouvert à l'ouverture du fichier), tout allumé ; sur chaque mesure, une étiquette
  « 3.14.02 · 94,7 pi² », dans son calque ; **une couleur par calque**, distincte dans sa famille ; deux calques sur un
  même tracé : un trait large sous un trait fin, ou un aplat sous des hachures ; **la légende et les totaux de la
  feuille**, dans une bande ajoutée à droite, hors du plan.
- **Les couleurs** (aucune norme ne fixe celles d'un métré : chaque entreprise a sa légende ; celles-ci suivent les repères
  du métier) : le gypse des pièces d'eau en vert (ses plafonds en vert pâle) ; le type X (coupe-feu) en rouge, et aussi en
  tirets sur un mur et en hachures sur un plafond — le rouge et le vert se confondent pour un daltonien, environ 1 homme
  sur 12 ; au gypse, les murs extérieurs (une face) en bleu, à trait simple, les cloisons (deux faces) en brun, à trait
  double ; les plafonds plats en aplat bleu pâle ; les plafonds cathédrale en aplat jaune, hachurés dans le sens de la
  pente ; le mitoyen côté garage en orange (l'orange lui est réservé) ; les autres murs du garage en violet ; les
  déductions en tirets gris foncé ; le drain en gris moyen, à tirets épais ; les corrections en rouge, dans leur propre
  calque. La légende reste sur chaque page. Le Dirigeant ou le Répondant peut changer ces couleurs : on l'écrit ici.
- **Ses contrôles**, imprimés par l'outil (`rendu_calques.py`, § 6) : le sha256 du plan et de l'échange, avant et après ;
  chaque mesure tracée une fois ; les étiquettes relues dans le PDF ; tous les calques cachés, chaque page identique au
  plan, pixel pour pixel ; les totaux des bandes contre l'échange ; les tracés à leur place, relus ; aucun prix. Puis
  **chaque page s'ouvre avant la livraison**, chaque image regardée (de l'encre, tout le dessin dans la feuille).
- **Ses limites** : le poids est celui du plan (le fichier s'ouvre au dossier, pas en pièce jointe) ; un navigateur
  montre tous les calques allumés, sans cases. Un métré déjà livré se rend depuis l'échange de son `03`, tel quel.
- **Le rendu d'une version corrigée commence par « ce qui change »** : une page par étage, chaque changement numéroté sur
  le plan et dit en clair dessous, avec sa longueur ; l'ajout en magenta, le retrait en tirets (jamais le vert ni le
  rouge, réservés) ; les pastilles posées dans un vide du dessin. Puis les pages du métré entier. Les cercles des
  corrections vivent dans un fichier à part, et chaque cercle se regarde au rendu, posé SUR ce qu'il corrige.
- **Un rendu en images échappe au contrôle des prix** (ses pages n'ont aucun texte) : ses légendes se tirent en texte du
  même code, et le contrôle passe sur elles.
- Le rendu d'un relevé d'un seul métier (`rendu_sur_plan_modele.py`) se fait par l'agent du relevé, à partir de ses
  données ; ses nombres sont ceux du relevé : s'ils diffèrent des quantités retenues, le LISEZMOI le dit.

### La livraison
- Préparée au dossier de travail ; le contrôle des prix (§ 5) ; puis une copie à l'octet, le sha256 vérifié (l'échange
  garde celui du gel) ; un texte se nettoie dans sa copie seulement (« [retiré] »), et le contrôle se relance sur chaque
  copie. Un script de livraison assemble, dépose aux deux endroits (le dépôt `Estimateur\_Livraisons\NNN\vN - AAAA-MM-JJ\`
  et le `03. Soumission Client\Metre\`), range la version d'avant sans rien effacer et vérifie chaque copie à l'octet ;
  une pièce refaite après lui n'y entre pas d'elle-même : sa liste de sources se relit.
- Elle porte : l'échange et son sha256 ; le classeur (les onglets du profil `estimateur`, plus « Corrections à la
  commande ») ; le rendu ; `heures_suggerees_NNN` ; le `LISEZMOI.md` (le plan de référence en tête, son nom et son
  sha256) ; les quantités par métier des demandes de prix en cours ; `VALIDATION_vN.md`. Chaque quantité dit la révision
  du plan sur laquelle elle a été faite ; chaque en-tête nomme chaque empreinte qu'il porte.
- **Le guide de validation** : où cliquer, ce qu'on tranche seul, les points d'abord, puis tous, page par page ; quelles
  valeurs sont des SAISIES et où les changer (dans les saisies du calque, pas par un tracé) ; où chaque poste est tracé
  quand ce n'est pas là où la base le trace (la page, le calque, le total qui se compare) ; qu'un tracé sans étiquette
  compte dans la seule variable de son type (§ 5) ; qu'un plan est préliminaire ou sans sceau. Avant de livrer, ses
  saisies et ses points se relisent contre l'échange FINAL, par un script. Quand une validation s'annonce, il se remet à
  jour sans toucher aux quantités, la copie d'avant gardée.
- Une nouvelle version : l'ancienne passe dans « Anciennes versions - ne pas utiliser\vN\ », déplacée, jamais effacée. Un
  chemin qui change se cherche aussi dans les livrables en vigueur (les LISEZMOI portent des commandes). Chaque
  changement d'une version se dit, même ceux que personne n'a demandés.

### La comparaison avec la base, après l'import
1. **Valider la base** : vérifier qu'elle est tracée sur le même plan (le sha256 du PDF de son document, puis les pages ;
   elle peut avoir été tracée sur une révision plus ancienne) et à l'échelle (`echelles_eg.py`), puis la rejouer par
   notre moteur, avec ses mesures, ses saisies et sa cible (ses déductions : `metadata_json.is_deduction`), sur LE MÊME
   catalogue, celui relu en ligne : ses lignes doivent retomber.
2. **Comparer aux MÊMES recettes**, par recette et par produit, zone par zone, et par ce que mesure chaque calque, pas par
   son nom (la base renumérote ; un calque « plafonds » peut porter les fourrures et le pare-vapeur). Chaque cause se
   prouve sur le plan. Un métré plus ancien que le gabarit : dater d'abord les recettes (`created_at`), pour séparer
   « gabarit différent » d'« oublié ».
3. **Contre-vérifier** les affirmations clés une à une, sur les pièces, sans le rapport.
4. Elle dit « la base a tort », jamais le nom d'une personne (l'auteur d'un métré de la base se demande, par Eve, ou se lit
   au document) ; ce qu'elle apprend va aux fichiers vivants, jamais dans le métré livré. Un point repris d'un métré de
   la base se pose sur NOTRE dessin : on reprend son nombre, pas sa place.
- Sans les tracés d'un métré, ses valeurs (un périmètre, une hauteur, une saisie) se retrouvent en balayant les formules
  de chaque calque : on garde l'intervalle qui redonne toutes ses lignes. ◐ Pour voir où deux surfaces diffèrent :
  rastériser chacune, retrancher ses déductions, peindre sur le plan les pi² « chez l'un seulement ».
- Une pièce d'avant (un takeoff, une liste, une facture) se lit après le compte de ses signes de prix (`signes_prix.py`,
  puis `mots_prix_masques.py`) ; elle sert à comparer, jamais aux agents.

### Une nouvelle version, une révision
- Une version suivante se relit d'abord contre les leçons apprises depuis la précédente (un audit, sur le plan, sans le
  carnet). Ses constats se trient en trois : ce que le plan prouve, à appliquer ; ce qu'il écrit sans quantité, à
  ajouter ; ce qu'il ne tranche pas, un choix provisoire et l'autre valeur, « à valider ».
- Une règle neuve se vérifie d'abord sur le métré existant : un diff prouve ce qu'elle ne change pas.
- **Une correction demandée par une personne se fait sur une copie de la version qu'elle a vérifiée** : la copie entière,
  vérifiée à l'octet, puis recalculée SANS rien changer — le même résultat, ligne pour ligne, sinon un écart de la version
  neuve ne s'explique pas ; les corrections dans une seule fonction, chacune avec son point de départ, son point
  d'arrivée et ce que le plan dessine (un ancien bout qu'elle ne retrouve pas arrête tout) ; la version d'avant et la
  neuve comparées champ par champ, l'échange et le classeur : ces corrections, et rien d'autre, **un script le prouve**.
- **Une correction se suit par son numéro** : une seule liste numérotée, dans un fichier que tous les scripts lisent, la
  même sur le plan (les repères), au LISEZMOI (« avant → maintenant »), aux changements et à la contre-vérification. Quand
  notre nombre n'est pas celui de la personne, l'écart se démonte morceau par morceau.
- Une retouche de texte après la vérification (un renvoi, une note) ne refait ni le gel ni l'échange : un petit script
  garde les fichiers d'avant, écrit les neufs, compare les classeurs cellule par cellule.
- Sur une révision dont chaque vue a bougé, on reporte chaque vue par son vecteur (§ 4) : les valeurs et le bordereau
  restent identiques ; les points translatés tombent sur le dessin, les autres non. Une révision qui se superpose au
  pixel près garde ses tracés.
- Une question sur un relevé se rend sur la dernière révision, même quand le relais dit qu'elle ne touche pas la zone.

### La petite version, un métier ajouté
- **Une petite version** (des corrections nommées, sur un métré déjà vérifié) : une seule contre-vérification, ciblée,
  une mission d'une ligne par changement, sur une copie du gel, les pièces du fournisseur et les courriels compris ; son
  rapport s'écrit au fur et à mesure. Pendant ce temps, l'Estimateur relit les pièces que ses premiers verdicts touchent.
  Ses écarts, revus sur pièce, se corrigent en un seul gel, et un fichier court dit la suite donnée à chacun. Elle coûte
  peu quand les scripts de la grande restent. Un métré neuf garde sa contre-vérification entière, et la reprise.
- **Un seul métier ajouté à une version vérifiée** (le gypse au pied carré, par exemple) : un dossier neuf, la version
  vérifiée copiée entière et jamais réécrite ; un script qui compare l'échange et le classeur, champ par champ, et
  s'arrête si autre chose que ce métier bouge ; les documents inchangés recopiés à l'octet. La livraison tient en un
  document des surfaces, un dessin par étage (chaque mur avec sa longueur, chaque ligne avec son numéro sur le dessin) et
  un guide d'une page, les choix qui pèsent le plus d'abord.

### Les cas particuliers
- **Un relevé pressé d'un seul métier, ou une révision qui arrive avant une question pressée** : deux relevés (ou deux
  comparaisons) indépendants, l'un après l'autre, par l'agent `estimateur` et l'agent `contre-verification`, à l'aveugle l'un
  de l'autre, avec les mêmes règles écrites et la même formule. Ils concordent à quelques pour cent près, chaque écart
  avec sa cause ; l'Estimateur refait le calcul depuis leurs surfaces et vérifie au vecteur.
- **Le seuil d'une feuille se calcule avant de conclure** (8 feuilles de 4 x 8 à 10 % de perte : 8 × 32 ÷ 1,10 =
  232,7 pi² nets) : si deux lectures du plan l'encadrent, la réponse donne les deux valeurs, avec le choix provisoire.
- **Un métré avec les produits d'une facture réelle** : la facture se lit par ses colonnes (Produit, Description, Qté,
  U/M ; rien à droite de « Prix » ; un mot qui porte « $ » masqué), et les agents ne reçoivent que la liste sans prix. Une
  RECETTE PROPOSÉE, dans un catalogue LOCAL calculé par notre moteur, sort ces produits ; le classeur a les onglets
  « Comparaison » (la recette actuelle, la proposée, la facture) et « Produits à créer » ; la concordance se donne en
  produits et en unités. La mise en ligne suit l'accord de la personne (par Eve). Une recette NOUVELLE vaut mieux qu'une
  recette changée ; une recette du gabarit qu'on change se chiffre d'abord document par document, puis, une fois écrite,
  se relit au serveur, et notre moteur doit redonner sans écart chaque calque qui l'emploie. Une recette changée en
  ligne rend aussi fausses les NOTES des calques qui l'emploient : un point « à valider ».

### Les durées, en ordre de grandeur
Un agent à la fois : les relevés, 35 à 60 min l'un après l'autre ; le métré et son gel, 30 à 40 min ; la
contre-vérification, environ 25 min ; chaque partie de corrections, 10 à 25 min ; la reprise, 5 à 15 min ; l'essai et
l'import, une minute chacun. Du relais à la livraison : de 2 h à 4 h pour une maison ; une nouvelle version, environ
2 h ; une petite version, une soirée ; un seul métier ajouté, environ 45 min ; un relevé pressé d'un seul métier, une
demi-heure. À recaler sur les tiens (§ 7).

## 4. Les plans, avant de relever

### Les sortes de PDF
- **Un plan allégé est une image** (0 mot par page) : on relève sur le vectoriel aux mêmes feuilles, la géométrie des
  pages vérifiée (la taille, la rotation), et « pour approbation » se cherche sur lui. Avant de conclure « pas au plan »,
  on compte les mots ET les annotations : 0 veut dire une image, où une recherche de texte ne prouve rien.
- **Le PDF du document du Métré** se choisit avant le premier import : le vectoriel, s'il tient sous la limite du
  téléversement, donne au Répondant et au Dirigeant des traits où s'accrocher en corrigeant ; l'allégé, aucun.
- **Le texte de la CAO** peut perdre ses chiffres à l'extraction : on lit l'image. Des textes en contours n'ont pas de
  texte : on lit le rendu, ou le DXF. Le Métré d'EG ne lit jamais le texte d'un PDF : il rend des images, et les mesures
  sont des tracés. Un texte doublé dans un PDF compte une fois.
- **Les pages tournées** : PyMuPDF donne `get_text` et `get_drawings` dans le repère NON tourné, celui des points de
  l'échange et de la page du Métré, quel que soit le /Rotate (l'origine en haut à gauche, y vers le bas) ; seul
  l'affichage tourne, et un rendu passe par `page.rotation_matrix`. La CropBox doit égaler la MediaBox ; sur une
  MediaBox dont y0 n'est pas 0, PyMuPDF peut tracer décalé : le rendu se relit. ◐ L'import ne vérifie pas qu'un tracé
  tombe sur le dessin : après un import sur un plan tourné, une personne ouvre la page.
- ◐ Des tirets dessinés en segments séparés se regroupent par leur motif (le trait, l'espace). Des murs dessinés par paires
  de faces, sans poché, se relèvent en appariant les faces ; remplir les pièces entre les traits ne marche que si les murs
  ont leur épaisseur de trait.

### Les textes « AutoCAD SHX »
Un plan exporté d'AutoCAD peut porter ses textes dans des annotations dont l'auteur (/T) est « AutoCAD SHX Text » : leur
texte est dans /Contents, et `get_text` ne les voit pas (un plan de 8 pages : 21 mots au texte, 368 annotations SHX). ✅
- Avant de conclure qu'un PDF est une image, on compte aussi ses annotations (`page.annots()`) ; une recherche de texte
  (« LVL », « septique ») se fait aussi dans leurs /Contents. Les cotes s'y lisent exactement, mieux qu'à l'image (un
  « 5 5/16 » à l'œil était un 5 1/16).
- **Une fraction empilée y perd sa barre**, entre guillemets : `18'-5 "116"` se lit 18'-5 1/16", `"38"` 3/8, `"1516"`
  15/16. La lecture est unique : le dénominateur est 2, 4, 8, 16 ou 32, et le numérateur, impair, est plus petit.
- Le rectangle d'une annotation est dans le repère NON tourné de la page, comme `get_drawings`.
- **Une cote peut n'être qu'un dessin**, sans texte ni annotation : elle se lit à l'image et se mesure au vecteur,
  « à valider ».

### Les vues, les échelles, la calibration
- Une vue par vue dessinée, vérifiée sur deux longues cotes écrites (le profil `estimateur`) ; l'échelle se lit vue par vue.
  Le Métré n'a qu'une calibration par page : sur une page à deux échelles, ce qui est à l'autre échelle se trace converti
  dans le repère calibré, puis se vérifie contre ses cotes écrites.
- Le titre d'une vue peut mentir sur son échelle : les cotes écrites priment. La borne d'une page vient du plan, jamais
  d'un modèle tiré d'un autre plan. Les lignes de cote peuvent dépasser leur repère de quelques points : on mesure aux
  traits du dessin, pas aux bouts des lignes de cote.
- Les points PDF par pouce réel : 72 × e / 12, à e pouces de papier par pied ; 1,5 pt au 1/4" = 1'-0" (15 pt = 10 po),
  1,125 pt au 3/16".

### Les cotes, les niveaux, les notes
- Les tableaux des pièces écrivent les dimensions INTÉRIEURES, alors que les cotes de chaîne vont souvent aux axes : une
  pièce d'eau se trace sur son tableau.
- Une étiquette de niveau se lit au bout de sa flèche, pas là où elle est posée ; « (TYPE) » ne vaut pas partout. Un niveau
  non coté se retrouve par deux chaînes écrites qui se referment, et le dessin le confirme.
- Un débord écrit aux élévations peut se mesurer depuis l'intérieur du mur : le vrai se lit au plan et à la coupe. Chaque
  concepteur a ses conventions : on les note ici. Le reculement écrit, divisé par le giron écrit, donne le nombre de
  marches.
- Une note à plusieurs flèches vaut pour chaque élément qu'elle pointe ; la coupe le confirme. Une note de plan annoté se
  place en la projetant sur la vue en plan (sa cote, puis l'axe qu'elle touche), pas par son seul texte.
- « Rien d'écrit » se cherche aussi aux pages des décisions, des recommandations et des écarts. Un élément que le plan nomme
  sans le dessiner ni le décrire reste hors du métré, et se dit à Clara pour la soumission ; ce que le dessin ne nomme
  pas, une note peut l'écrire : on cherche aux textes avant de le dire. Une citation du plan se cherche avant de
  s'écrire entre guillemets ; une feuille qui a deux listes de notes se cite avec le nom de la liste.

### Les révisions et les plans annotés
- **Deux révisions se comparent page par page** : les mots avec leur position (`get_text("words")`) et les dessins
  (`get_drawings`), dans le même repère ; chaque différence se classe (touche-t-elle le métier relevé ?). Pour la revue
  d'impact : `comparer_revisions.py` superpose les feuilles et marque l'encre de l'une sans l'autre ; une révision faite
  sur le DWG d'origine se superpose au pixel ; un plan redessiné ou mis en page autrement se compare côte à côte ; les
  cartouches changent sur toutes les feuilles (la ligne de révision) : ce n'est pas du dessin.
- **Une révision réexportée peut être décalée en bloc** de quelques dixièmes de point : on retire le décalage médian des
  mots uniques, puis on apparie à 0,35 pt ; un mur déplacé se mesure par translation pure et retombe sur une cote écrite.
  ◐ Si chaque VUE a son propre vecteur (le cartouche restant en place), on groupe les mots uniques par vecteur ; des
  tirets redessinés ressortent comme des différences sans changement de géométrie (une superposition le montre).
- **Le plan de référence change de sha256 quand on l'annote** : sa copie et son sha256 restent au dossier de travail, et
  l'import se fait sur le PDF du document, jamais sur le fichier du `01. Plans`. Un plan se nomme par son sha256 : son
  nom peut changer.
- **Un plan annoté n'est pas une révision** : des annotations PDF (un auteur, une heure) sur le même contenu, parfois une
  note dans la page même. On compare le contenu, puis on lit les annotations ; le cartouche garde sa révision. Une note
  de conception ne passe pas au métré : elle attend un plan révisé et coté.
- **Le DXF ou le DWG natif**, s'il existe, vérifie une cote douteuse, en lecture seule ; un DXF qui porte des notes sur un
  calque à part n'est pas une révision.

### Les plans de Jessica, et les .dwg
- **Son jeu préliminaire** (des feuilles de 22 x 17 po au 3/16" = 1'-0", des DXF et des .dwg à calques, en pouces réels, et
  un PDF) : on mesure sur le dessin (les cotes, les calques, les textes) ; son PDF sert à voir et n'a souvent aucun mot
  (des lettres en traits). Du DXF au PDF : x_pt = k·x et y_pt = H − k·y, où k = 72 × e / 12 et H est la hauteur de la
  feuille en points (au 3/16", k = 1,125 et H = 1224). Préliminaire et sans sceau : le guide le dit, et le plan de
  référence vient du relais de Clara.
- **Un plan en .dwg se relève au dessin, pas au PDF** : `preparer_dwg.py` vérifie les deux empreintes, convertit le .dwg
  par l'ODA File Converter et sort chaque feuille en points du PDF (`feuilles\A-103.json`, `repere.json`), les murs, les
  ouvertures, le toit, les cotes et les textes chacun à son calque ; il dit l'écart entre le dessin et le PDF livré (à
  quelques millièmes de point sur un jeu de Jessica). D'une révision à la suivante, `diff_dxf.py` dit chaque entité
  changée, et `traces_contre_dessin.py` quels tracés du métré d'avant tiennent ; `textes_au_metre.py --feuilles` lit les
  textes du .dwg, et `--avant` les seuls textes neufs. Le PDF de référence reste celui du relais, avec son sha256.
- **Le lecteur de DXF (`ezdxf`) est dans l'environnement de Jessica** (`C:\Dev\Dessinateur\_ENV\venv`, son atelier) : par
  son chemin, en lecture seule ; sans son atelier sur le poste, un Python où l'on a installé `ezdxf` (la variable
  `PYTHON_EZDXF`).
- Ce qu'on lui demande, pour nos contrôles : la pente écrite sur chaque versant vu de face, aux élévations et au plan de
  toiture ; pour chaque versant caché, une vue partielle de face (sa pente, son égout, son niveau, un renvoi au plan de
  toiture) ; une couche de texte invisible sur ses PDF ; une liste des changements à chaque révision (la feuille, le
  changement, qui l'a demandé). Ses jeux le font (`Clara\SAVOIR_DESSINATRICE.md`, § 3).
- Avant un métré d'un genre nouveau (un garage seul, un bâtiment commercial), on vérifie que le gabarit a les recettes
  qu'il faut (une recette de vinyle, un mur 2x4 non isolé) : ce qui manque va « à la main », ou à une recette proposée.

## 5. Les pièges

### Les recettes et le gabarit
- **Un gabarit porte les saisies du document dont il est tiré** (des pentes, des hauteurs, un type de laine) : on n'en
  garde JAMAIS une ; on la retire, puis on la remplit d'après le plan, avec sa source, ou « à valider ». Ses notes et ses
  noms « par hauteur » portent aussi les valeurs de ce projet-là : seul le plan compte.
- **La formule abrégée du profil n'est pas la recette** (sa perte, ses formats de feuilles) : une quantité « aux formules
  de l'entreprise » se calcule par les recettes du gabarit, lues à `attendu.bordereau[].formule`.
- **Un défaut de recette n'est pas une cote** (un porteur à 12 po c/c quand le plan écrit 16 po ; une épaisseur de pierre
  que rien n'écrit) : la cote écrite prime ; sinon, le défaut va « à valider, sans source ». Un produit de la recette qui
  n'a pas l'épaisseur du plan prend sa correction, même à quantité égale.
- **Une quantité fixe de recette sort une fois PAR CALQUE** (des clous sur deux calques de revêtement, des planches sur
  quatre copies de toit) : on la ramène à une fois par projet dans « Corrections à la commande », sans la retirer de
  l'échange (l'import compare). Partager un calque répète aussi les termes fixes d'une formule et double les arrondis :
  la recette se reprend sur la somme, au même onglet. Une recette qui ne retire pas une ligne sur une partie de son
  périmètre se corrige là aussi. Une correction qui couvre plusieurs métiers se compte une seule fois ; une correction
  neuve s'ajoute à la fin, pour que les renvois « CC-nn » d'avant tiennent.
- **Les forfaits ajustables** (« à ajuster sur chaque soumission ») : leur défaut va « à valider », la valeur de la base en
  proposition.
- **Une copie « par hauteur » ne change rien si la recette n'a pas de hauteur** : on le dit. Une copie locale se fait sur
  la recette qui n'a pas le poste absent du plan.
- **Une recette se lit composant par composant** avant de retirer un tracé (une variable peut ne mener qu'un produit) et
  avant de dire un poste couvert. **Ses pièces et celles d'un fournisseur comptent deux fois le même ouvrage** si la
  recette reste (ses solives et notre plancher d'un toit plat ; son LVL et nos 2x10 au même linteau) : la ligne de la
  recette se ramène à 0 aux corrections à la commande.
- **Les lignes en heures des recettes** (« Temps de pose ») sortent du bordereau livré, vers les heures suggérées.
- **Le bordereau JSON d'EG est partiel** quand des étiquettes déclenchent un composite lié à aucun calque (celui d'un
  ancien gabarit, encore au catalogue) : le serveur ne le chiffre jamais, l'écran du Métré si ; le versement non plus
  (« TOTAL PARTIEL … ne sont liés à AUCUN calque »). On vérifie ce que le gabarit couvre déjà (le reprendre à la main
  serait un double compte) ; le reste va « à la main » ou « à valider », jamais par l'ancien composite. Détacher ces
  variables de l'ancien gabarit toucherait d'autres projets : c'est au Répondant.
- **La fourrure de la recette du revêtement** ne prend que ce qu'aucune autre recette ne fourre (les murs et les pignons ont
  la leur) ; elle se prend au net, ouverture par ouverture. Celle d'une fondation suit ses décrochés (pas une 2e fois en
  cloison), mais un trait plein le long du béton peut être un vrai mur.
- **Le soffite se compte au périmètre OU à l'aire, jamais les deux** (le contrôle 10 avertit) ; une surface de coffrage
  peut inclure les marches (lire sa description).
- **L'unité d'une ligne est le `price_unit` du catalogue**, chiffres compris (« pi2 », « x/12 », « m3 »).
- **Une ligne qu'aucune recette ne compte** (une bande vitrée dans une cloison, une retombée de plafond, les moulures des
  ouvertures) va à la main ; un poste à la main qui double une recette se dit « pour mémoire ».

### Les saisies
- **Une saisie l'emporte sur les tracés** dès qu'elle est un nombre fini, 0 compris (au serveur comme dans
  `moteur_metre.py`) : une variable traçable (un compte, une longueur, une aire) ne se met jamais à 0 dans
  `composite_inputs` ; on la laisse absente (le contrôle 6b avertit). Une saisie non nulle fait de même : un tracé de
  correction n'y change rien (la page en avertit ; `corrections_eg.py` classe ces mesures « ajoutées sans effet »). Le
  guide et la note du calque disent où changer chaque saisie.
- **Une saisie obligatoire peut rester à 0 sans erreur** : on relit « Variables résolues », saisie par saisie.
- **Une saisie hors barème met des lignes à 0 sans erreur** (une terrasse plus profonde que le barème des supports : aucun
  support) : « à valider » ne suffit pas. On partage en portées qui tiennent au barème (une copie du calque par portée,
  aux poutres dessinées ; chacune a besoin d'un tracé ; ses termes répétés vont à « Corrections à la commande »), sinon le
  poste va à la main.
- **Un tracé qui franchit d'un pouce un seuil de barème fait acheter la longueur suivante** : pour une variable qui choisit
  une longueur, on saisit la cote écrite.
- **Un calque à saisies de dimensions** (largeur, profondeur, hauteur) ne prend qu'un élément : une copie par élément.
- **Une saisie peut contredire les tracés** : à la comparaison d'un métré de la page, on lit les deux.

### Les étiquettes et les variables cibles
- **L'ordre de résolution** : la saisie, les dérivées de palier, puis `_nb_points` et `_perimetre`, l'auto-alimentation,
  l'étiquette, le défaut (`moteur_metre.py`). Un tracé sans étiquette va à la cible du calque, sinon à la SEULE variable de
  son type (une surface à la seule `surface_…`, une ligne à la seule `longueur_…` ou `perimetre_…`) ; la seule variable de
  surface prend toutes les surfaces du calque, sauf celles qui portent le nom d'une autre variable géométrique. Un compte
  sans étiquette ne va nulle part ; sans cible ni variable unique de son type, un tracé se voit mais ne compte pour rien.
  Chaque tracé porte donc son étiquette.
- **Une cible avale un tracé sans étiquette** (une cible de salle de bain, de hauteur, ou une qui fait compter une ligne
  comme des boîtes de fenêtre plutôt que comme un mur) : le guide dit la cible des calques où une personne pourrait
  tracer. Une cible que sa recette ne déclare plus est IGNORÉE (l'essai le dit), et le calque retombe sur
  l'auto-alimentation.
- **Une longueur se prend par sa variable**, jamais par la somme des traits du calque (les largeurs d'ouverture des têtes à
  côté du périmètre des murs ; les boîtes de fenêtre à côté de la fondation ; le départ anti-rongeur à côté du facia) :
  la formule de chaque ligne du bordereau dit quelle variable sert à quoi.
- **Les coins** (`…_nb_points`) : les sommets d'UN tracé linéaire, le point de fermeture une fois (13 points fermés font
  12 coins). Dès deux tracés, le moteur retombe sur l'étiquette (les points BRUTS des tracés étiquetés du nom de base,
  fermeture comprise), sinon sur 0, et le 2e tracé s'ajoute aussi au périmètre : un seul tracé linéaire par calque qui
  compte des coins. Une recette qui compte les coins par l'étiquette d'une polyligne ajoute le point de fermeture (9 pour
  8) : les coins qu'on peut montrer se mettent en points.
- **« Coins extérieurs »** se lit à la description de la variable et se confirme avec la personne : les coins saillants vus
  de l'intérieur (là où l'isolant tourne et prend un renfort) ne sont pas ceux vus du dehors, garage compris ou non ;
  l'écart peut doubler le compte. Tranché, il va aux pratiques (§ 2).
- **Le mécanisme d'un calque se lit dans le code** (`moteur_metre.py`, toute la chaîne d'une variable) et se vérifie à
  l'essai avant de s'écrire ici, jamais d'après le seul texte d'un avertissement. Ce qu'un changement fait à un essai se
  dit en refaisant l'essai, jamais par un classement à la main.

### Le tracé et le compte
- **Une cloison tracée en L, à l'axe de son poché, n'est pas sa géométrie** : on découpe chaque poché par épaisseur, on
  trace chaque mur SUR son poché, et on regarde TOUTES les superpositions. Pour découper par la grille des sommets, on
  regroupe d'abord les coordonnées presque égales (0,006 pi) et on rattache chaque jonction à son voisin, sinon naissent
  des bandes de 0 à 3 po.
- **Deux cloisons tracées sur des lignes de cote** comptent du vide, et laissent des murs sans tracé : seule la
  vérification dans les deux sens le voit (`cloisons_deux_sens.py`). Un petit écart sans explication se cherche jusqu'au
  bout (un retour de 9 po en biais, dont les deux faces ne se rencontraient pas).
- **Un retour dessiné dans le poché est un vrai coin**, qui garde son montant : le tracé suit l'oblique et le retour, rien
  dans les vides ; on regarde le gros plan avant de retirer un coin.
- **Des cloisons à travers les portes** : une porte se traverse si son vide a sa largeur écrite (± 0,4 pi), une porte par
  vide ; une étiquette proche ne suffit pas ; une porte au BOUT d'un mur se traverse comme une porte au milieu.
- **Un croisement de cloisons se compte une fois** ; couper un tracé ajoute des montants (la recette en compte un par
  point).
- **Un mur de 9 1/4 po n'est extérieur que sur le contour.** Une pièce « non légendée » se ferme sur son aire écrite (ses
  traits fins ne sont pas des murs) ; un texte peut masquer une face : chaque pièce se ferme sur sa cote écrite.
- **Un mur nain qui porte les fermes se lit à la coupe**, pas au plan d'étage. **Un mur mitoyen garage / maison** : ni
  panneau isolant ni fourrure du côté extérieur, mais son pare-air ; son isolant suit la coupe.
- **Un mur se confronte à ce qui passe au-dessus de lui, segment par segment** : une hauteur décidée pour un mur entier
  (« de la dalle aux solives ») peut faire traverser un escalier à l'un de ses segments ; sa hauteur, que le plan ne cote
  pas, est « à valider ».
- **Les murs et les trémies se confrontent aux plafonds qu'ils touchent** : une trémie restée dans un plafond (avec ses
  fourrures), les joues d'une lucarne au-dessus des rampants oubliées — chaque plafond mesuré seul ne les voit pas. Le
  dessous d'une volée se mesure à la pente d'une marche, √(giron² + contremarche²) ÷ giron, sur la projection en plan de
  la volée, au giron dessiné de CETTE volée (la hauteur totale sur la course totale est un peu trop raide).
- **Un plafond compté dans un calque d'isolation se compte aussi dans son voisin** (le pare-vapeur, le carton). Le plafond
  d'une petite avancée sous son propre toit est isolé lui aussi. Le gypse monte avec le plafond en pente sur TOUS les murs
  de la pièce, et le haut d'un pignon isolé a ses fourrures.
- **Une mesure copiée d'un autre calque se revoit à son contour, à la vue qui la borne** : elle en porte aussi l'erreur.
- **Pour retirer une face d'un mur compté à deux faces**, on déplace la face restante au périmètre plutôt que de diviser sa
  longueur : chacune tombe alors sur la bonne ligne.
- **Une face cachée à son élévation** se trace sur la vue où l'objet est dessiné, sa partie exposée seulement ; un mur
  caché, au contour dessiné du toit devant lui ; derrière le toit d'une galerie, aucun revêtement : on le trace jusqu'au
  plafond de la galerie, puis au-dessus de la rencontre de son toit avec le mur. Le bout d'un appentis est revêtu et
  charpenté ; le mur caché derrière lui, dans le comble, ne l'est pas.
- **Les traits du revêtement dessiné disent où une face s'arrête** ; une limite commune à deux faces se corrige des deux
  côtés.
- **Une hauteur écrite à un seul mur demande sa copie du calque.** Un garage plus haut que la maison touche aussi les murs
  du palier et de la cage d'escalier qui le longent (à relever, ou « à valider »). Les mitoyens se comptent pan par pan :
  un pan court peut faire passer à la feuille suivante. ◐ Le niveau dessiné d'un mur se contrôle contre les portes qui le
  traversent ; un écart se dit, avec les deux valeurs.
- **Une porte escamotable** se reconnaît à sa poche dessinée dans le mur : le vantail à moitié DANS le poché, passé par une
  fente du trait de bout du jambage, avec une flèche de glissement. Elle seule prend un kit.
- **On ne cape pas un seuil, et un J s'ouvre au seuil** d'une porte qui descend sous le revêtement.
- **« Dessiné d'un seul côté »** se vérifie en cherchant le même symbole au vecteur. Un linteau écrit sur un vide non coté
  se compte, sa largeur lue au bord du vecteur (`get_drawings`), pas à l'œil.
- **Un tracé dans le mauvais calque emporte sa surface** ; sa déduction, restée dans l'autre calque, retranche sans support.
- **Un tracé de l'échange a son axe vertical vers le bas** (y vers le bas, la page non tournée) : avant de compter des
  rangs sur un tracé, on repère le bas par une mesure connue (la moulure de départ, une cote), et on le dit.

### Les compositions et les pièces
- **Chaque couche de chaque composition, et chaque note écrite, a sa ligne**, son « à la main » ou son « à valider » (une
  jupe de galerie, une armature, un muret, des fourrures, un recouvrement de plancher « au choix du client », des
  déflecteurs).
- **« Pas au plan » se vérifie au plan** ; un rapport écrit (« 1/300 ») n'est pas un nombre : le nombre va « à valider ».
- **Une composition au nom double** (« plancher du rez-de-chaussée et de l'étage ») vaut pour les deux plafonds qu'elle
  porte.
- **Les recettes des murs ne retranchent pas les salles de bain** : au tracé, une cloison de salle de bain = 1 face
  hydrofuge + 1 face ordinaire, jamais dans les longueurs de cloisons, et la pièce se ferme sur ses murs, pas sur sa zone
  carrelée. Chaque face d'une salle mécanique se lit à sa composition (du contreplaqué, de l'OSB ou du gypse) ; sans
  composition écrite, les deux comptes se disent (l'un sur l'autre, ou l'un à la place de l'autre), et le mot d'un texte
  est celui de la ligne du bordereau.
- **Le fini d'une pièce peut venir de la soumission, pas du plan** : on le dit, et on donne les deux options.

### Les papiers d'un fournisseur
- **Ses quatre papiers se lisent avant d'écrire qu'une pièce manque** : l'estimation, les listes, le plan de montage, les
  calculs ; « à aucune de ses listes » peut être faux pour une pièce de la page 1 de son estimation.
- Une petite note de son plan de montage peut mettre une pièce à nous (« requis par client », « (3) 2X4 ») ; ses couleurs
  parlent aussi (une couleur pour les pièces « par client »). Ce qu'il dessine sans le mettre à ses listes n'est à
  personne, et se dit « à valider » ; un symbole repéré (un losange au bout d'une solive, un trait double pour une
  lambourde) se cherche sur tout le plan.
- La longueur d'un poteau se prend à son appui réel, lu à ses calculs, pas à la hauteur de l'étage. Son estimation et ses
  listes peuvent différer : les deux se disent. Une ferme de bout à entrait en pente laisse dessous un bout de mur à
  charpenter.

### Les textes et les nombres
- **Un nombre écrit dans un texte vient du gel** et se recalcule à chaque version (`nombres_perimes.py` avant chaque gel) ;
  un point « à ajouter » porte toujours son nombre ; un point « à valider » dit TOUTE l'autre valeur, avec son nombre.
- **Un poste qui change de sens emporte ses renvois** : chacun se relit. Une correction promise « à la prochaine version »
  s'écrit au contrat de cette version.
- **« Écrit au plan » n'est pas « dit au métré »** : deux pièces écrites au bout des trémies, au plan, peuvent n'être ni au
  bordereau, ni à la main, ni à valider, version après version (`textes_au_metre.py`).
- **Une source se rouvre avant d'être recopiée**, d'une mesure à un document : un mot cité à une feuille peut n'être écrit
  qu'à une autre ; le mot se cherche sur toutes les feuilles, en une seconde. **Les coordonnées citées dans un texte se
  relisent au plan, comme une quantité.**
- **« La pratique de l'entreprise » s'écrit avec sa source** (une recette, un métré vérifié, une consigne) ; sinon, c'est
  « mon choix », avec l'autre valeur.
- **L'état d'un ouvrage d'une autre** (une soumission, un document en ligne) se relit au fil juste avant de s'écrire.
  Deux faits d'un même message ne se fondent pas en un.
- **Une réponse à une personne sur une ligne du métré** se relit d'abord au bordereau (la ligne et sa CC) ou à l'onglet
  « À valider » ; une couleur proposée, à la légende.

### Les prix
- **Le catalogue lu en ligne porte les prix** : il se lit sans eux et ne se livre jamais ; le bloc « catalogue » de
  l'échange porte « prix » à null.
- **Une note de calque du gabarit peut porter un prix**, que l'échange et un carnet d'agent recopient : elle se nettoie
  dans l'échange même (« [retiré] »), pour que l'échange importé et la copie livrée soient un seul fichier.
- **Les rapports de l'import portent les prix du catalogue** (`cout`, `cout_total`, `prix_unitaire`) : jamais livrés, ni
  au dossier partagé ni dans OneDrive ; on les lit par `drapeaux_rapport.py`.
- **Le contrôle des prix passe AVANT la copie**, par `controle_prix.py`, sur chaque livrable texte et classeur, et ce qu'il
  trouve se nettoie ; jamais par un motif tapé dans le Bash, qui lit « $ » comme une fin de ligne. Il refuse aussi nos
  propres phrases (« sans aucune colonne de prix », « jamais un taux ») et un mot de prix dans un « à valider » (« au prix
  de … ») : on le passe sur ce qu'on écrit soi-même, et sur l'échange avant le signal ; on écrit « sans prix », « aucun
  taux ». Un rendu en images lui échappe (§ 3).

### Les comparaisons
- **Un métré tracé dans la page peut être hors d'échelle** (des calibrations sans `pdf_base_scale`, une page recalibrée
  sans recalcul des valeurs) : on recalcule chaque tracé depuis ses points (÷ `pdf_base_scale`) ; `echelles_eg.py` trouve
  ces pages ; le recalcul de ce métré est à son auteur, ou au Répondant.
- **Un vieux métré peut garder ses points dans le repère non tourné** : on essaie la rotation avant de dire un tracé « hors
  du dessin ».
- **Les erreurs types d'un métré tracé à la main**, à ne pas imiter : le départ anti-rongeur en aller-retour ; la noue trop
  longue (des tracés sans étiquette avalés) ; un plafond ou une isolation comptés deux fois ; une trémie non retranchée ;
  un pourtour qui entre dans une pièce non finie ; l'excavation, le drain ou le palier oubliés ; le porteur au défaut de
  la recette ; une hauteur « (TYPE) » là où une autre est écrite ; une hauteur obligatoire, la noue, le faîte, le bas de
  toit ou les ventilateurs à 0 ; un produit par défaut contre celui du plan ; les murs d'une salle de bain comptés deux
  fois.

### Les pièges techniques
- **Pillow** : `ImageChops.invert` sur une image « 1 » rend 254/255, et non 0/1 : on travaille en « L », avec `subtract`.
  ◐ Un bord de pièce peut tomber à 5 pt du trait du relevé : la tolérance d'un rendu se donne en travers du pan.
- **Une police ajoutée à un PDF** (Arial) peut servir le même glyphe à deux caractères (l'espace et l'espace insécable ;
  « · » et un autre point) : la table de relecture du PDF prend alors le mauvais, et un contrôle qui relit le texte ne le
  trouve plus. L'outil du rendu récrit cette table après le sous-ensemble des polices (`rendu_calques.py`).
- **Le Bash du poste** : un motif y lit « $ » comme une fin de ligne ; une cote en pouces (« 6'-8" ») casse une commande
  (un texte de relais passe par un fichier : `fil_passer.py`, `fil_fait.py`) ; un heredoc perd un niveau de barres
  obliques inverses (tout ce qui en porte s'écrit par l'outil Write) ; `grep -c $'\r$'` compte des CRLF qui n'existent
  pas (les fins de ligne se comptent à l'octet, en Python) ; une chaîne `… | cut … && …` cache le code d'une commande
  coupée.
- **Un remplacement de texte par script** se vérifie avant d'écrire (le motif trouvé exactement une fois) ; **un outil qui
  contrôle un sha256 s'arrête quand il est faux**, il ne continue pas en le signalant.
- **Les fichiers** : UTF-8 sans BOM, sans octet de contrôle ; un journal garde sa fin de ligne (`journal_ajout.py` la
  suit) ; Python en `-X utf8 -s -B` (`-I` sur une pièce reçue), sans `__pycache__` dans le dossier partagé.
- **Un `.bat` dont la séance tourne** ne se retouche qu'à longueur égale, ou tous fermés (cmd reprend le fichier à l'octet
  où il s'était arrêté) : une ligne remplacée à longueur égale, et le nouveau bloc après la fin, derrière un `exit /b`.
- **Les chemins** : les données du client au dossier de travail, hors de OneDrive et de tout dépôt de code ; les rapports
  hors du dossier partagé ; sous `Dossier Clients\`, 250 caractères au plus depuis la racine la plus longue des postes.
- **Mes limites valent pour mes propres fichiers** : rien ne s'efface, pas même un fichier en trop de mon dossier de
  travail (une relecture de gabarit n'écrit pas une copie du catalogue de plus : `lire_gabarit_eg.py --sans-catalogue`).
- **Le fil** : après un changement de poste (`poste.txt`), on relance son suivi du fil et on vérifie que `voir` montre
  encore chacun de ses relais ouverts. Juste avant d'envoyer une voix ou une réponse, on relit le fil depuis sa dernière
  lecture, dans un appel à part.

## 6. Les outils éprouvés — `Estimateur\outils\`
Leurs en-têtes font foi ; `--help` (ou sans argument) les dit. Les lectures en ligne se lancent depuis le dossier de
Mathieu, avec des barres obliques : des GET, au jeton d'Eve qu'`acces_base.py` lit lui-même (il ne s'affiche jamais), sans
suivre aucune redirection, à l'adresse du logiciel au profil de l'entreprise ; un 429 les arrête (code 2) : attendre
15 minutes.

**Les modèles, copiés au dossier de travail, jamais lancés en place**
- `moteur_metre.py` → `metre\` : les formules (CEIL, FLOOR, ROUND « half-up », MIN, MAX, SUM, ABS, IF) et la résolution des
  variables, comme le serveur ; seule différence voulue, CEIL tolère un dépassement de moins d'un milliardième. Une
  division par zéro ou une variable absente donne NaN ; une quantité nulle n'apparaît pas ; une négative est écartée et
  dite.
- `controler_echange.py` → `metre\outils\` (il cherche le moteur dans le dossier parent) :
  `python controler_echange.py <échange.json> [--instantane <instantané.json> | --sans-instantane] [--sans-rejeu]` ;
  l'échange se nomme toujours ; code 0 sans ERREUR. Il contrôle le format, les clés et les noms uniques, les parents (une
  déduction : même calque, étiquette, page et type), les pages (calibrées, les points dans la page non tournée,
  `pdf_base_scale` 1), les valeurs contre la géométrie, ce que la recette déclare, 6b (une saisie qui passe avant des
  tracés), l'attendu, le rejeu par le moteur, 9 (le repère contre un instantané des mesures de l'entreprise, l'aveugle
  levé) et 10 (le soffite aux deux) ; une note de plus de 1 000 caractères est une ERREUR.
- `controle_prix.py` → `metre\outils\` : `python -X utf8 -s -B outils/controle_prix.py FICHIER [FICHIER …]`, depuis
  `metre\` ; un chiffre collé à « $ », ou « prix », « coût », « taux », « price », « cost » hors des formes admises ;
  code 0 si rien.
- `rendu_calques.py` (§ 3, « Le rendu sur le plan, en calques PDF ») :
  `python -I -B -X utf8 rendu_calques.py --echange <échange> --plan <plan.pdf> --sortie <rendu.pdf> --titre "<projet —
  version>" [--feuilles <json>] [--corrections <json>] [--mitoyen <json>] [--controle <dossier>]` ; il lit l'échange et le
  plan, n'écrit que sa sortie et ses contrôles (code 0 s'ils sont tous bons) ; les pages droites et tournées de 270°,
  une autre rotation l'arrête ; un calque hors de ses familles va au groupe de l'échange, et la légende le nomme. Avec
  `outils_zoom.py` (un agrandissement d'une zone du rendu, pour la regarder).
- `rendu_sur_plan_modele.py` → `releve\outils\`, réécrit (les chemins, le titre, les pages, les données) : le rendu d'un
  relevé d'un seul métier ; il s'arrête tant que ses chemins portent « NNN ».

**Du dessin vers le métré, avant chaque gel** (en place, en lecture seule ; aucun prix)
- `cloisons_deux_sens.py --plan … --echange … --page N --zone x0,y0,x1,y1 --calques … [--trait …] [--epaisseurs …]
  [--image …]` : les cloisons d'une feuille, au vecteur, dans les deux sens : « HORS MUR » (un tracé sur une ligne de
  cote), « MUR SANS TRACÉ », « OUVERTURE NON TRAVERSÉE ». À régler pour chaque plan : la largeur du trait des faces
  (`--largeurs` les compte), les épaisseurs (4 po = 6,0 pt au 1/4" = 1'-0"), la zone ; `--etiquettes` pour le gypse (les
  murs intérieurs seulement) ; `--sauf` pour un mur compté ailleurs, qui se dit toujours ; `--dxf <feuille>.json` pour un
  plan de Jessica (les murs lus à leur calque, chaque porte battante à traverser). Ses longueurs sont ce qui reste à
  regarder, pas une mesure ; il ne voit pas un mur en trait fin ni une face coupée par un texte : l'image se regarde.
- `textes_au_metre.py --plan … --echange … [--documents …] [--feuilles <dossier> [--avant <dossier>]]` : chaque ligne de
  texte du plan, cherchée dans tout ce que le métré dit ; ce qui n'est dit nulle part, les pièces d'abord, avec leur
  feuille. « Pas dit » n'est pas « pas compté » : chacune se juge. Un plan sans texte ni dessin : il le dit (code 2).
- `lattes_contre_faces.py <plan.pdf> <échange> <dossier> <variable> <page>:<zone> …` : chaque latte dessinée aux
  élévations est-elle dans une mesure du revêtement ? Une image par page (vert : mesuré ; rouge : dessiné sans mesure ;
  bleu : le tracé) et la liste des amas rouges, avec leur aire approchée. La couleur et le trait des lattes se règlent
  pour chaque plan.
- `nombres_perimes.py <échange> [--bordereau <classeur>]` : chaque nombre écrit dans un texte (les notes, les points, les
  postes à la main, les hypothèses, les corrections), cherché parmi les mesures, leurs sommes, les saisies et le
  bordereau ; ce qui ne s'y trouve pas se relit à la main.

**Les révisions et les plans .dwg** (en lecture seule)
- `comparer_revisions.py <A.pdf> <B.pdf> <dossier> [ppp]` : les feuilles rendues en gris (36 ppp suffisent), recalées
  (± 24 px), puis, par feuille, l'encre de l'une sans l'autre, ses zones changées (en pouces) et une image de
  différence. `coupe_revisions.py <A.pdf> <B.pdf> <page> <x0> <y0> <x1> <y1> <ppp> <sortie.png>` : une zone, A au-dessus
  de B, leur différence au milieu (40 à 70 ppp pour une feuille entière ; plus fin pour une cote).
  `calques_par_page.py <échange>` : les calques du métré, page par page, avec leurs sommes et leur boîte : la feuille qui
  alimente chaque calque.
- `preparer_dwg.py --dwg … --pdf … --sha-dwg … --sha-pdf … --dossier C:/Dev/Metres/<NNN>-<plan> --nom R00 [--avant
  <révision d'avant>.dxf]` : la seule à lancer ; elle copie et vérifie, convertit par l'ODA File Converter (la variable
  `ODA_CONVERTER`, sinon son installation sous `C:\Program Files\ODA\`), puis appelle `lire_dxf.py` (chaque feuille en
  points du PDF) et, avec `--avant`, `diff_dxf.py` (les entités ajoutées, retirées, modifiées, feuille par feuille). Il
  lui faut un Python qui a `ezdxf` : `PYTHON_EZDXF`, sinon celui de l'atelier de Jessica. `traces_contre_dessin.py
  --echange … --avant … --apres …` : les tracés du métré d'avant, « TIENT » ou « À REVOIR » ; il ne voit pas un texte
  changé (une hauteur, une composition) : la liste de la révision le dit.

**Les lectures en ligne**
- `lister_gabarits_eg.py` : les gabarits (l'id, le nom, la date, les groupes, les calques).
- `lire_gabarit_eg.py <id> <dossier> [--composants | --sans-catalogue]` : `gabarit_<id>.json`, `produits.json` (avec les
  prix : § 5) et, avec `--composants`, `composants.json` ; `--sans-catalogue`, le gabarit seul.
- `verifier_document_eg.py <id> [<sha256>] [--json]` : le document existe, a son PDF, de ce sha256, sans mesure, calque ni
  groupe (les calibrations dites). 0 prêt, 1 pas prêt, 2 erreur.
- `telecharger_document_eg.py <id> <sha256 attendu> <fichier de sortie>` : le PDF du document, copié à l'octet sous
  `C:\Dev\Metres\` ; rien d'écrit si l'empreinte diffère, et rien d'écrasé.
- `corrections_eg.py <id> "<échange.json>" [<sortie.json>]` : ce qui a changé dans la page depuis l'import, d'après la
  marque : inchangées, rééchelonnées (même géométrie), corrigées, valeur seule (sous 0,5 %, pas une correction), ajoutées,
  ajoutées sans effet (la saisie gagne, ou, sans étiquette, aucune variable), retirées, et où compte une mesure ajoutée
  sans étiquette (`comptent`). Il lit le catalogue sans les prix ; il ne voit pas une couleur changée. 0 fait, 2 erreur.
  C'est la boucle d'apprentissage.
- `echelles_eg.py` : les pages incohérentes (à 0,5 %) des documents tracés dans la page, par numéros seulement. 0
  cohérent, 1 non.
- `lire_tache_eg.py <nº> [<nº> …] [--depuis AAAA-MM-JJ]` : la question et les réponses de tâches de « Ma journée », pour
  vérifier à la source une décision qu'une collègue relaie, avant de changer ses consignes. N'écrit rien.

**L'envoi**, lancé par l'Eve du poste sur le relais de l'Estimateur, depuis `Equipe_IA` :
`python -I -X utf8 Estimateur/outils/envoyer_metre_eg.py --echange <échange> --sha256 <64 hex> --document <id> --pdf <64 hex>
[--certitude N --importer] [--remplacer <16 hex> --avant <échange importé d'avant>] [--forcer <id,…>] [--corrigees <id,…>
--decision "<texte>"] [--rapport <dossier>]` ; sans `--importer`, l'essai seul.
- Il garantit que ce qui part est l'échange du relais, sur le bon plan ; vérifie toutes les bornes d'un coup ; fait
  toujours l'essai d'abord et dit « conforme » en clair ; n'écrit rien sans `--importer` ni sous 85 (`--certitude`) ;
  relit d'office les corrections de la page avant un remplacement (calques, groupes et calibrations compris), et encore
  juste avant d'écrire ; relit le document après le 201, ou sur un 503 avant une seule autre tentative.
- `--avant` est l'échange réellement importé, l'original : sa garde compare aussi les notes des calques.
- `--forcer` : des rééchelonnées, des « touchées sans écart » (seul `updated_at` a bougé), des « couleur seule » (leur
  couleur perdue ; le rapport n'en garde que les ids) et des reproduites ; 50 au plus, sur décision d'équipe. La couleur
  est le geste d'une personne (le Dirigeant peut marquer ainsi ce qu'il a vérifié) : changée avec autre chose, c'est une
  correction.
- `--corrigees` et `--decision` : les mesures corrigées dans la page que la nouvelle version remplace, sur la décision
  écrite du Répondant (mot pour mot, avec sa référence) : toutes, et elles seules ; le document d'avant gardé en copie,
  relue du disque, avant l'essai.
- Ses rapports, horodatés, jamais écrasés, vont au `import\` du dossier de travail, jamais dans OneDrive, le dossier
  partagé ou « Dossier Clients ». 0 fait, 1 refusé (rien d'écrit), 2 erreur. Il ne crée ni projet ni document.

**Les essais hors ligne** : `python -I -X utf8 outils/essais_envoyer_metre_eg.py` et
`python -I -B -X utf8 outils/essais_corrections_eg.py`, contre un faux Métré, sur des données inventées ; à relancer après
tout changement d'un outil, avant de s'y fier.

**Lire sans voir les prix** : `signes_prix.py <pièce>` (les montants et les mots de prix, comptés sans rien afficher) ;
`mots_prix_masques.py <pièce>` (les lignes d'un mot de prix, les chiffres masqués : un « Total » de feuilles n'est pas un
prix) ; `drapeaux_rapport.py <rapport.json>` (un rapport d'envoi, par ses drapeaux et ses comptes).

**Le fil, le journal, les citations** : `fil_passer.py <de> <a> <projet> <etape> <fichier> [--info] [--vu]` et
`fil_fait.py <numéro> <par> <fichier>` (`python -I -B -X utf8 outils/…`) : le texte d'un fichier, 1 200 caractères au
plus ; `--info`, une annonce qui ne demande rien. `fil_passer.py` lance d'abord `verifier_citations.py <texte> [autre
source …] [--moi estimateur]` : chaque citation de quatre mots ou plus, chaque relais (le préfixe d'un poste et son numéro)
et chaque décision numérotée (« nº … »), retrouvés à leur source (le fil de tous les postes, `qui_fait_quoi.md`, le
parcours, ce savoir, les consignes de Mathieu) ; les lignes de celui qui écrit ne prouvent rien ; une chose introuvable
arrête l'envoi, et `--vu` le relance une fois la source relue. Le journal des gestes : `..\scripts\journal_ajout.py`.

**Les outils d'un métré** : ceux qui ont tiré d'affaire passent aux modèles d'`outils\`, sans nom de client, leurs entrées
en arguments, avec leurs essais, et s'écrivent ici (à se faire d'abord au dossier de travail : le gel, la comparaison de
deux gels — une différence sans cause est une erreur —, la chaîne de livraison, l'ouverture de chaque page du rendu).

## 7. Les métrés faits
Une ligne par métré et par version : le document et le dossier de travail de chaque métré importé (pour relire les
corrections faites dans la page), et l'état du métré en cours.

| Projet | Plan de référence | Gabarit | Par | Quand | Dossier de travail | Document du Métré | État | Comparé à |
|---|---|---|---|---|---|---|---|---|
| *(exemple)* 101. Client Exemple (123 rue Exemple, Ville) | `<plan>.pdf`, sha256 `…`, vectoriel, … feuilles | le dernier (id …), ses saisies retirées | Mathieu, un agent à la fois | AAAA-MM-JJ : gel v… ; essai conforme ; importé « à vérifier » ; livré (… h du relais à la livraison) | `C:\Dev\Metres\101-plan\` | projet « 101. Client Exemple », document … (signature …) | livré ; attend le « Vérifié » du Répondant | aucun métré du même plan dans la base |

### La certitude, d'un métré à l'autre (§ 2 ; elle doit monter)
| Métré | Quantités mesurées | Bordereau livré | Heures suggérées | En tout | Les contraintes principales | Ce qui les lève, ou les lèvera |
|---|---|---|---|---|---|---|
| *(exemple)* 101 v1 (AAAA-MM-JJ) | … % (les Faux corrigés ; l'essai sans écart) | … % (… à valider ; … à la main) | … % (le contrôle d'ensemble se recoupe, ou non) | **… %** | le plan sans sceau ; … | le « Vérifié » du Répondant ; … |

## 8. Journal des versements
Une ligne par versement : la date, le métré d'où vient la leçon, les sections touchées, ce qui a été corrigé ou retiré.
