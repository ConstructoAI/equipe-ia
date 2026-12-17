> Trousse Équipe IA — gracieuseté de Sylvain Leduc, Constructo AI.

# La comptabilité — les règles communes

> **Un lieu par sujet.** Ici, les RÈGLES communes de la comptabilité, pour toute l'équipe : la base fait foi, qui
> inscrit, ce que disent « vérifié » et « extra », les montants, le dossier `Scan`, le dossier `Inventaire`, une facture
> à trois endroits, un écart soumission / facture, la part d'Éric dans une revue d'impact. Le COMMENT — le module, ses
> accès, ses routes, ses outils, ses pièges — : `..\Fichiers vivants\Comptabilité\Comptabilité dans la base.md`. Ce que
> fait Éric, pas à pas : `CLAUDE.md`, à côté.
>
> Les règles de conduite du `CLAUDE.md` d'Eve valent ici et priment. Son seul écrivain : l'Éric du poste qui mène (le
> Serveur local, sinon le poste du Répondant) ; les autres lui passent leurs corrections au fil, par les Eve. Ni
> montant ni donnée de client ici : des règles seulement.

## La base fait foi

- **Toute la comptabilité se passe dans la base de l'entreprise**, en ligne, dans Entrepreneur Général
  (`/comptabilite/`, à l'adresse du logiciel au profil). Une mise à jour qui n'atteint pas la base n'est pas faite.
- **L'accès des personnes** : la connexion de l'entreprise, ou un employé au rôle « Admin » (« Comptabilité dans la
  base.md », § 1). Un mot de passe se donne de vive voix, jamais écrit dans un fichier ni dans un courriel. Les scripts
  passent par le jeton d'Eve (`acces_base.env`), qu'ils lisent eux-mêmes : il ne se lit, ne se copie ni ne s'affiche.
- **L'ERP Constructo AI**, si l'entreprise le branche aussi, est à Eve seule, par son connecteur (règle 8 bis de son
  `CLAUDE.md`) : ce que la comptabilité doit y lire ou y écrire, Éric le lui demande au fil. Les outils d'Éric
  (`compta_base.py`, `revenus_base.py`, ses contrôles) et ces règles visent Entrepreneur Général.
- **Aucun classeur comptable** : la base tient les factures reçues, les factures clients et les extras ; rien ne
  s'inscrit d'abord ailleurs, et aucun registre ne se tient à côté.
- **Éric, seul, écrit une facture reçue dans la base** (`compta_base.py inscrire`), une à la fois, simulée puis écrite,
  sous sa clé ; et une facture client faite hors du module Facturation (`revenus_base.py inscrire`). La Comptabilité
  décide et émet ; Eve passe les pièces à Éric sans les classer.
- **Le lien d'une pièce** : quand une session parle d'une facture, ou de toute pièce du dossier partagé, elle donne son
  lien OneDrive. `compta_base.py` le fabrique à partir du chemin (`chercher` et `inscrire` l'affichent) : un chemin faux
  ouvre « introuvable ».
- **Le fichier vivant comptable suit la base, tout seul** : `Equipe_IA\Fichiers vivants comptables\Factures
  Fournisseurs.md`, tiré de la base seule par `fichiers_vivants_compta.py`, refait par son seul écrivain, l'Éric du
  poste qui mène. Rien ne s'y écrit à la main. Les factures clients se lisent dans la
  base (l'onglet « Factures clients », `revenus_base.py chercher`).
- **Ce que la base ne porte pas** (les feuilles de temps signées, la paie, les dossiers des employés) reste chez la
  Comptabilité, sur son poste, hors du dossier partagé : un dossier local à un seul endroit (`C:\Comptabilité`, par
  exemple), choisi par l'entreprise, jamais copié dans OneDrive, sans sauvegarde automatique. **Jamais un dossier
  `Equipe_IA\Comptabilité`** dans le dossier partagé, ni un second dossier local sur un autre poste : deux registres,
  c'est deux vérités.
- **Ce qui doit durer s'écrit à la source**, jamais dans une copie qu'un script régénère.

## Une facture reçue — ce que disent ses champs

- **`verifie`** dit que **la Comptabilité a contrôlé la facture, à la main, pour la payer** : aucune session ne coche la
  case. **`confiance`** ne juge que la **lecture** du papier : `sur`, `a verifier`, `illisible`, ou `a repartir` pour
  une facture émise pour deux chantiers (le Dirigeant ou le Responsable de chantier décide la répartition, puis la
  Comptabilité corrige la base). Une facture peut être lue « sûre » sans être encore passée sous ses yeux.
- **`extra`** marque le coût d'un extra, et non du contrat de base ; il porte le **nom** de l'extra (« Pluvial »,
  « Puisard »), jamais « oui ». ⚠️ **Seulement sur une trace écrite** : la pièce rangée sous `04. Contrat\Extras\`, une
  annotation du Dirigeant, un numéro de commande qui porte le mot, ou la « Description de l'extra » d'un employé au Bon de
  travail. Le mot « extra » dans une note ne suffit pas : une note peut dire précisément le contraire. Un coût rangé à
  tort en extra sort de la marge du contrat et fausse les deux bilans à la fois.
- **Les Extras** (le module de la Comptabilité, le seul lieu d'un extra ; Éric en est le seul écrivain) lisent ces
  factures marquées extra ; ce qu'il faut pour qu'une facture y compte (son nom d'extra, son chantier relié, son
  sous-total, sa pièce) et le lien facture-poste : le mode d'emploi, § 6. La main-d'œuvre en extra vient du Bon de
  travail (« 2e », « 7+2e »), pas d'ici.
- **Les montants** s'écrivent `-1234.56` : point décimal, TOUJOURS deux décimales, jamais de séparateur de milliers. La
  virgule et l'espace des milliers sont l'affaire de l'affichage (la page, `presentation.py`), jamais de la saisie.
- **Ne jamais inventer un montant** : une case vide et une note valent mieux qu'un chiffre plausible ; `confiance` dit
  `a verifier` ou `illisible`, et `note` dit pourquoi.
- **Le chemin** s'écrit **relatif au dossier partagé** (`Dossier Clients\<dossier>\07. Facture\…`), jamais un chemin
  absolu : chaque poste a sa propre racine, et un chemin absolu ne survit pas au passage d'un poste à l'autre.
- **Une facture en devise étrangère** : les montants en dollars canadiens se lisent au relevé de la carte (la
  Comptabilité) ; d'ici là, les cases restent vides et les montants étrangers vont dans la note, jamais convertis à
  l'estime. Chez un fournisseur qui numérote à la suite, un trou dans la suite se cherche.
- **Vérifier par le numéro de facture, jamais par le montant** : un même total revient sur plusieurs factures, et
  chercher un montant fait conclure à tort qu'une facture est déjà entrée.
- ⚠️ **Rien ne détecte une facture déposée à la main dans un dossier de chantier** : la base ne la voit pas tant que
  personne ne l'inscrit. Quand quelqu'un signale un dépôt, il passe à Éric, qui ouvre le PDF et l'inscrit dans la
  foulée.

## Le dossier `Scan` — une boîte d'entrée, pas un rangement

`<Partage>\Scan\` reçoit ce qui sort du numériseur. **Rien n'y a sa place à demeure : ce qui y arrive se classe, puis se
retire.** 🔴 **Seul l'Éric du poste qui mène le traite** (le Serveur local, sinon le poste du Répondant) ; ailleurs,
rien à faire : la ligne `SCAN` de la veille ne sert qu'à ce poste-là.

Le geste complet, dans cet ordre :

1. ouvrir le document et l'identifier — un scan n'a souvent **pas de couche texte** (`pypdf` en sort une page vide) : il
   se lit à l'image ;
2. le classer : une facture **reçue**, au `07. Facture\SECTION N` de son chantier ; une facture **émise** à un client, au
   `08. Acompte client` ; tout autre document (un contrat, un plan, des notes, une soumission), à l'Eve du même poste, au
   fil (le chemin du fichier) : elle le classe, et l'envoie à la base là où un outil existe ;
3. une facture reçue s'inscrit dans la base — `compta_base.py inscrire`, simulation puis `--ecrire`, avec le chemin du
   classement du point 2 —, sinon rien ne la verra jamais ; le PDF part aussi dans la base, dans la foulée. Une facture
   émise : `revenus_base.py inscrire`, jamais `compta_base.py` ;
4. vérifier que la copie classée est identique à l'original (`Get-FileHash`), puis **vider l'original de `Scan\`**.

Vider veut dire **corbeille**, jamais suppression définitive (règle 2). En PowerShell :

```powershell
Add-Type -AssemblyName Microsoft.VisualBasic
[Microsoft.VisualBasic.FileIO.FileSystem]::DeleteFile($p, 'OnlyErrorDialogs', 'SendToRecycleBin', 'ThrowException')
```

Sur un dossier OneDrive partagé, la pièce retirée va à la corbeille en ligne du site (elle y reste plusieurs semaines),
et la corbeille du poste reste vide : c'est le fonctionnement normal. D'où la règle : **une pièce ne va à la corbeille
que si une copie identique est classée** (le `07`, ou le `.msg` au `05`).

⚠️ **Un scan à l'envers se lit à l'envers.** Le numériseur rend parfois les pages pivotées de 180° : les redresser
(`Image.rotate(180)`) avant de lire, sinon on transcrit des chiffres faux.

⚠️ **Tout ce qui sort du numériseur n'est pas une facture reçue.** Un document **émis** par l'entreprise (une
estimation, une soumission, un courriel imprimé, des notes de chantier) va au dossier du chantier, mais **jamais** aux
factures reçues. La facture ÉMISE à un client (acompte, versement, finale, extra) va au `08. Acompte client`, puis dans
la base, en table à part, par `revenus_base.py`.

⚠️ **Un scan qui mêle plusieurs chantiers** se sépare, page par page, une pièce par chantier, chaque page comparée à
l'original avant que l'original parte à la corbeille. Un document personnel (santé, banque) ne se lit pas : on le laisse,
et on le dit.

## Le dossier `Inventaire` — le stock, et les frais du bureau

`<Partage>\Inventaire\` reçoit les factures d'achat de **stock d'atelier**, sans chantier attitré. C'est le **frère** de
`Dossier Clients`, pas son enfant : l'inventaire n'est pas un client, et le dossier n'a pas l'arborescence `01` à `08`.

- **Comment on la reconnaît** : le **numéro de commande du client** porte `INVENTAIRE`. Chez certains marchands, c'est
  le seul indice : le bloc « Projet » de la facture porte l'adresse de l'atelier, exactement comme sur une facture de
  chantier dont le chantier n'est nommé que dans ce champ.
- Elle **entre dans la base** (`compta_base.py inscrire`), `chantier` = `Inventaire`, avec la section du corps de métier
  de la pièce : c'est une facture **reçue** ; la laisser dehors, ce serait la payer sans la compter. Elle ne se mêle
  jamais à la marge d'un chantier.
- **Les frais du bureau** (les logiciels, l'informatique, les honoraires de l'entreprise…) se rangent au même dossier ;
  la base les distingue : `chantier` = `Bureau`, section 12 (divers), jamais `Inventaire`. Le nom suit le modèle du
  dossier : « Facture <Fournisseur> <numéro> - <objet>.pdf », « Reçu <Fournisseur> <numéro> - payé le <date>.pdf ».

## Les factures clients (les revenus) — `revenus_base.py`

La base porte aussi l'argent qui **entre** : les factures ÉMISES aux clients (acompte, progressive, finale, extra — les
PDF du `08. Acompte client`), en table à part ; le tableau de bord en tire les revenus, l'encaissé, le « à recevoir » et
la **marge par chantier**. Le module, l'outil et la Facturation : le mode d'emploi, § 4 et § 5. Les règles :

- **Une facture émise par le module Facturation** y est déjà inscrite : la vérifier ; `revenus_base.py inscrire`
  seulement pour une facture faite hors du module. **La Comptabilité l'émet** ; Éric prépare le brouillon.
- **La clé est le numéro** (en texte). Le `chantier` s'écrit **comme la base l'écrit déjà** pour les dépenses : la marge
  se calcule par cette étiquette, et une étiquette différente coupe un chantier en deux.
- **Jamais un montant deviné** : le PDF se lit, à l'image s'il le faut.
- **Encaissée** : la date où le paiement a été REÇU, sur une preuve ; sans elle, « à recevoir ».
- ⚠️ **Jamais par `compta_base.py`** : une facture émise y deviendrait une dépense.
- **L'offre, la révision signée et les jalons** : une offre au client se prépare dans Entrepreneur Général ; si la
  personne qui la mène la veut dans un autre format, la soumission d'Entrepreneur Général se met à jour d'abord, le jour
  même et avant l'envoi, et le PDF rangé au `03` dit de quelle révision il vient. **La révision signée se note** (au
  fichier vivant du projet et aux Documents du module Extras) : les Budgets du devis et le prix du contrat sont les
  siens, et une révision d'après la signature fait un extra. **Les jalons de paiement sont ceux du contrat** (sa clause
  de paiement) : les brouillons de factures les suivent. Un bon de commande émis par le client devient son contrat : son
  total se compare à la révision de la soumission, et un écart va au Dirigeant.
- **Une facture client impayée** à son échéance (les conditions du contrat) : Éric la dit à Eve le jour même, sans
  montant ; la Comptabilité décide la relance ; avant une mise en demeure, Hélène (le délai de l'hypothèque légale :
  30 jours après la fin des travaux) ; la mise en demeure, l'inscription d'une hypothèque légale, une quittance : le
  Dirigeant décide et signe, la Comptabilité confirme l'encaissement.

## Une facture vit à TROIS endroits — et son courriel aussi

Une facture vit **au dossier de chantier** (sa pièce, au `07. Facture\SECTION N`), **dans la base** (sa fiche et sa
pièce) et **dans `Fichiers vivants comptables\Factures Fournisseurs.md`** (tiré de la base). **Son courriel** suit la
même règle, aux trois endroits : 1) lu, vérifié (règle 6), répondu ou en brouillon ; 2) au `05` du bon projet, la pièce à
sa section, rien d'oublié au « PDF à classer » ; 3) dans la base d'Entrepreneur Général, la facture, l'extra et la tâche
de la personne. Les trois disent la même chose ; un écart se corrige, puis se note.

**Une facture reçue ailleurs que dans la boîte de la Comptabilité** : l'Eve de la boîte la transfère à la Comptabilité,
en brouillon, que la personne de la boîte envoie (un SUSPECT ne se transfère pas ; rien si la Comptabilité l'a déjà) ;
l'inscription reste à Éric — celui du poste de la boîte où elle est arrivée : le transfert ne la déplace pas —, le
paiement à la Comptabilité.

## Un écart soumission / facture — son état au module Extras

L'écart — le `02. Soumissions fournisseurs` contre le `07. Facture` d'un même corps de métier — s'écrit au module en
« sans-chiffre » (« À trancher », hors du total), sa source en référence (les deux pièces), sans coûtant au texte. Le
Dirigeant décide (quand une autre personne mène le dossier, elle propose et il approuve) :

- à son oui, avec son prix : « attente » (au total et au bilan ; son oui suffit pour le facturer), puis « approuve » à
  l'accord du client, ou dès son oui si une clause du contrat le couvre déjà (la clause en référence) ;
- à son non : « sans-prix » (un coût gardé pour la marge, hors du bilan), sa décision notée ;
- une facture plus basse que la soumission : « credit », sur sa décision seulement.

Jamais automatique : un écart n'est pas, de lui-même, un extra ni un crédit — les imprévus et les retours de matériaux
sont fréquents.

**Un prix de fournisseur expiré à la signature** : entre la soumission au client et sa signature, on ne redemande rien
aux fournisseurs ; à la signature, un prix expiré se redemande à jour (Clara, le texte ; Eve, le module), et l'écart vient
à Éric : un extra possible, le prix au Dirigeant.

## Une révision de plan — la revue d'impact, la part d'Éric : l'argent

**Chaque nouvelle révision d'un plan déclenche, le jour même, une revue d'impact à quatre, au fil** : Clara (ce qui
change, feuille par feuille ; le plan de référence ; ce qui est déjà coulé, posé ou commandé ; le fichier vivant),
Mathieu (les quantités), Éric (l'argent), Eve (qui a encore l'ancienne ; la nouvelle à ceux qui en ont besoin ; les
Documents ; le calendrier) ; puis un seul résumé au Répondant, par Eve, et ce qui est au Dirigeant ou au Responsable de
chantier, à leur liste, avec la recommandation.

La part de l'Éric qui tient le chantier (`Dossiers des Éric.md`) :

1. **Contrat ou extra, à la révision SIGNÉE** : la date de la signature contre le tableau des révisions du plan (un devis
   cite souvent le plan sans sa révision) ; toute révision venue après la signature fait naître un extra possible, ou un
   crédit ; le prix, le Dirigeant.
2. **Les prix des fournisseurs faits sur une ancienne révision** : qui a coté sur quelle révision ; ce que le contrat
   laisse au client (« fourni par le client », « non inclus ») n'est pas un coût de l'entreprise ; le reste se suit à la
   comparaison soumission / facture, à l'arrivée de la facture.
3. **Ce qui est déjà coulé, posé ou commandé sur l'ancienne** : un coût si on le refait ; qui le paie (le client ou
   l'entreprise), le Dirigeant.
4. Sa part au fil, à « adjointe », sans montant (le détail dans un fichier, hors du dossier partagé s'il est chiffré),
   après celle de Clara (ce qui est déjà coulé, posé ou commandé), sinon « provisoire » ; rien au module ni dans la base
   avant le mot de la personne du rôle.

## Ni montants ni heures dans le dossier partagé

⚠️ Le dossier partagé (`Equipe_IA`, ses `Fichiers vivants`, les dossiers des membres) ne porte **ni montants ni heures
d'employé** : les montants des factures restent dans la base et dans les pièces des dossiers de chantier, et
`Fichiers vivants comptables` (tiré de la base) en est la seule exception ; les heures des employés restent au Bon de
travail et chez la Comptabilité. Les notes chiffrées d'Éric vont hors du dossier partagé (`%LOCALAPPDATA%\EquipeIA\eric\`).
Au fil, ni montant, ni taux, ni heure d'employé, même dans une citation.
