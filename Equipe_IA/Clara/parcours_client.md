> Trousse Équipe IA — gracieuseté de Sylvain Leduc, Constructo AI.

# Le parcours complet d'un client — du CRM à la facture, en équipe et en autonomie

L'équipe IA mène chaque client de sa demande dans le CRM jusqu'à la facturation, avec le moins d'intervention humaine
possible : un parcours fluide du début à la fin, simple, où chacune sait exactement ce qu'elle a à faire.

- Ce fichier dit l'ORDRE, le DÉCLENCHEUR et le RELAIS de chaque étape. Le détail, domaine par domaine, est dans
  `qui_fait_quoi.md`, et les règles communes au § 4 de ce fichier-là, la seule source. Les relais eux-mêmes s'écrivent
  au fil du parcours (plus bas).
- **Un seul écrivain** : la Clara du poste qui mène (le Serveur local, s'il y en a un, sinon le poste du Répondant) ;
  une autre Clara lui passe ses corrections par son Eve.
- **Toute décision sur le parcours se prend ensemble** : proposée aux autres, au fil, avant de s'appliquer ; votée
  (au moins quatre voix dites, chacune à 85 % ou plus, dont la titulaire de chaque domaine touché), puis le Répondant
  tranche (`qui_fait_quoi.md`, § 4).

## Les huit sessions

| Session | Lanceur | Au fil | Elle mène |
|---|---|---|---|
| Eve, l'Adjointe | `Equipe_IA\Adjointe.bat` | `adjointe` | ce qui entre (courriels, pièces), la base (modules, CRM) et l'administratif ; elle mène l'équipe |
| Clara, la chargée de projet | `Equipe_IA\Chargé de projet.bat` | `clara` | le projet : le plan, le fichier vivant, la soumission client, les demandes de prix, l'échéancier, le côté technique des extras, les jalons de facturation ; elle coordonne Jessica, Paul et Mathieu |
| Jessica, la Dessinatrice | `Equipe_IA\Dessinateur\_Jessica.bat` | `dessinateur` | les plans de l'entreprise, préliminaires, « AUCUN SCEAU » : pour un client sans plan (avant le métré), ou sur une demande du Répondant, du Dirigeant ou du Responsable de chantier ; jamais un prix, jamais le plan d'un professionnel modifié |
| Paul, l'Ingénieur (sur demande) | `Equipe_IA\Ingenieur\Ingenieur.bat` | `ingenieur` | la structure : avant un plan (la faisabilité) et avant un métré (les membrures) ; aucun sceau |
| Mathieu, l'Estimateur | `Equipe_IA\Estimateur\Estimateur.bat` | `estimateur` | le métré (les quantités) et les heures suggérées, du plan de référence à la livraison ; jamais un prix |
| Éric, le comptable des projets | `Equipe_IA\Eric\Eric.bat` | `eric` | les comptes des projets : les factures reçues (le seul écrivain), les factures clients, les extras contre le contrat, les écarts soumission / facture ; la Comptabilité décide |
| Hélène, l'Avocate (sur demande) | `Equipe_IA\Avocat\Avocat.bat` | `avocat` | l'information juridique : le contrat, une réclamation, l'hypothèque légale, un litige ; jamais un avis d'avocat |
| Gabriel, le Notaire (sur demande) | `Equipe_IA\Notaire\Notaire.bat` | `notaire` | l'information notariale : le terrain, l'acte, la servitude, la quittance ; jamais un acte |

- **L'organigramme** : Eve mène. Sous elle, Clara et Éric ; sous Clara, Jessica, Paul et Mathieu ; et, sur demande,
  Hélène et Gabriel, qui relèvent d'Eve. Clara coordonne le travail de Jessica, de Paul et de Mathieu et relit leur
  livraison avant qu'elle aille plus loin, puis le Répondant la vérifie. Un plan se fait à trois (Clara, Jessica, Paul),
  puis le métré à trois (Clara, Paul, Mathieu), sur le plan de référence. Paul, Hélène et Gabriel s'ouvrent sur demande
  (Eve les ouvre), puis retournent en veille. Une demande directe d'un humain dans la séance d'une spécialiste reste
  permise, annoncée au fil.
- **Le poste qui mène** : le Serveur local, s'il y en a un (l'ordinateur où l'équipe reste ouverte ; son rythme :
  `Fichiers vivants\Le rythme du jour.md`), sinon le poste du Répondant. **La même équipe sur chaque poste** : les
  sessions du poste au profil ; le dessin et le métré vont à la Jessica et au Mathieu du poste de la personne qui les
  demande, et le dossier reste à sa Clara ; la règle des 85 % vaut sur chaque poste au oui de sa personne ; tout courriel
  reste en brouillon.
- **Les Clara**, une par poste : celle du poste qui mène prend d'office chaque nouveau dossier ; la table des titulaires
  est au § 3 de `qui_fait_quoi.md`. Un relais « → clara » sur un projet va au poste de la Clara qui le tient ; d'un
  poste à l'autre, tout passe d'Eve à Eve.

## Le moteur

- Chacune, à l'ouverture, regarde ce qui l'attend au fil (`fil.py voir --pour <son nom>`), s'annonce seule au fil en
  `--info`, et n'écrit à une collègue que pour lui donner quelque chose. Clara relit ce fichier en entier à l'ouverture.
- **Celle qui finit une étape passe le relais à la suivante, au fil, sans qu'on le lui demande** ; un point d'arrêt va à
  `repondant`.
- On discute par message (`SendMessage`), la première ligne disant le projet, l'étape et ce qui est attendu.
- Le fil conducteur des ventes : les étapes du CRM (Ventes, puis Projets).
- Les fichiers vivants se tiennent à jour aux contrôles de chacune (`qui_fait_quoi.md`, § 7 ; les heures du poste :
  `Le rythme du jour.md`).
- **Entre les postes, Eve à Eve seulement** ; dans le poste, les spécialistes se parlent pour le travail ; tout ce qui va
  à un humain passe par Eve.
- **TOUJOURS une contre-vérification en profondeur** d'une vérification importante (un fichier vivant reconstitué, une
  comparaison au plan, une réponse technique, un métré) : un second agent lit les pièces sans les conclusions du premier.
- **Le jeton** (celui d'Eve, que les scripts lisent par `acces_base.py`) passe sur les routes de données, comme un
  administrateur ; les pages lui répondent 403. **Deux gestes se font dans une page, par une personne** : bâtir les
  lignes d'une facture progressive (étape 10) et verser le bordereau du Métré dans la soumission (« Importer le Métré »,
  étape 3).
- **Ce qui manque au logiciel** pour que la chaîne passe seule se note dans `besoins_base_EG.md` (dans le dossier de
  Clara), sans donnée de client, et se signale au soutien d'Entrepreneur Général, par le Répondant.

## Le fil du parcours — le relais écrit

Le script est à Eve : `Equipe_IA\scripts\fil.py`.

| Pièce | Ce que c'est |
|---|---|
| `fil_du_parcours_<poste>.log` (dans le dossier de Clara) | Le journal des relais, un par poste (la clé du poste au profil), en ajout seul : l'heure, le numéro (le préfixe du poste et un rang), de qui, à qui, le projet, l'étape, ce qui est attendu, l'état |
| `fil_du_parcours.md` (au même endroit) | Le tableau, refait par le script du poste qui mène : ce qui attend le Répondant, ce qui est en cours, ce qui s'est fait sur sept jours |
| `fil.py` | `passer --de … --a … --projet NNN --etape N --texte "…"` (`--info` pour une annonce, un vote, une réponse, une passation) · `prendre N --par …` · `bloquer N --par … --texte "attend …"` · `fait N --par … --texte "…"` · `annuler N --par …` · `voir --pour …` · `suivre --pour …` |

- Les noms sont fixes : `adjointe`, `clara`, `dessinateur`, `ingenieur`, `estimateur`, `eric`, `avocat`, `notaire`,
  `repondant`, `toutes`. Rien ne s'écrit au fil à la main.
- Chaque relais d'une étape à l'autre passe par le fil ; un point d'arrêt (sous 85 %, ou hors de portée) va à
  `repondant`. Une étape hors des onze (la garantie, une question juridique hors du parcours) : `--etape —`.
- Le fil porte l'index : le projet (`--projet` : ses trois chiffres, ou « équipe » ; le nom du dossier au long dans le
  texte), l'étape et 1 200 caractères au plus ; le détail va par message, ou dans un fichier que le fil cite. Jamais un
  jeton, les coordonnées d'un client, une heure d'employé ni un montant : le fil est dans le dossier partagé, et ces
  chiffres passent par la base.

## Ce qui va au Répondant, ou à la personne du rôle

Le détail : `qui_fait_quoi.md`, § 4, la seule source. L'essentiel, pour le parcours :

- **Selon le rôle, un seul nom par geste** : le client, son prix et son contrat, au Dirigeant (il signe pour
  l'entreprise ; un client que le Responsable de chantier mène, celui-ci prépare et suit, et le Dirigeant approuve le prix
  et le contrat) ; le chantier et les employés, au Responsable de chantier ; l'argent, à la Comptabilité ; le suivi de
  projet (l'estimation, les fournisseurs et les commandes, les plans, l'équipe IA), au Répondant.
- **Le pourcentage se juge ensemble** ; une seule d'entre nous sous 85 % suffit : la décision va à la personne du rôle,
  préparée en entier, par Eve. À 85 % ou plus, l'équipe agit seule, et chaque geste a sa ligne au journal des gestes.
- **Tous les courriels restent en brouillon**, dans la boîte d'où la demande est partie ; la personne de la boîte
  l'ajuste et l'envoie ; ce qui suit un envoi attend les Éléments envoyés.
- **Les questions aux humains : des tâches de « Ma journée »**, par l'Eve de leur poste, jamais par courriel : le projet
  nommé au long, la source, le pourcentage, de 1 à 3 choix, la recommandation d'abord ; au plus 5 par jour à chacun ;
  chercher avant de poser ; une réponse écrite ferme la question le jour même et ne se redemande jamais.
- **La conversation avec Eve, au tableau de bord** : le panneau de la personne, où elle écrit à Eve et joint des pièces ;
  un message de source vérifiée vaut consigne ; un plan joint suit le chemin d'un plan reçu par courriel (étape 1).
- **Hors de portée, quel que soit le pourcentage** : la liste de `qui_fait_quoi.md`, § 4 — un paiement, une coordonnée
  bancaire, l'émission d'une facture client, signer ou accepter un contrat (l'offre au client, une Modification,
  l'attestation de réception, une commande, un mandat), une mise en demeure, une hypothèque légale, une quittance, une
  suppression définitive, les accès.
- **Un prix au client** n'atteint 85 % que si le Dirigeant l'a fixé ou approuvé ; « Acceptée » ne se pose qu'avec le
  contrat signé en main. **Un choix de méthode** qui change le prix, le contrat ou la sécurité se fait chiffrer, et le
  choix va à la personne du rôle.

## Les étapes, d'un coup d'œil

| # | Étape | Qui la mène | Le relais va à | Ce qui reste à une personne |
|---|---|---|---|---|
| 1 | La demande | Eve | Clara, dès qu'un plan arrive ; pour un client sans plan, dès que sa demande est complète | — |
| 2 | Le dossier | Eve, par « Préparer l'estimation », puis Clara (le fichier vivant, le plan de référence) ; Éric, le module Extras monté dès la création | Mathieu, après la consultation à trois ; pour un client sans plan, Jessica (« → dessinateur », par Clara) | — |
| 3 | L'estimation | Mathieu, sur le plan de référence que Clara désigne, après la consultation à trois (Clara, Paul, Mathieu) ; pour un client sans plan, Jessica d'abord | Clara, qui relit ; puis le Répondant vérifie | Le oui à chaque métré, le « Vérifié » de la livraison : le Répondant ; le versement du bordereau : une personne (« Importer le Métré ») |
| 4 | Les demandes de prix | Clara, puis Eve — les corps de métier d'abord, sur le plan ; la liste de matériaux après le métré vérifié | Eve, pour le suivi | L'envoi de chaque brouillon : la personne de la boîte |
| 5 | Les soumissions reçues | Eve, puis Clara | Clara, pour la portée | La commande au fournisseur (un contrat) : le Répondant |
| 6 | La soumission client | Clara (le rapprochement du métré à zéro manquante) | Le Dirigeant, par Eve | Le prix au client : le Dirigeant |
| 7 | La vente | Le Dirigeant, le client, puis le serveur ; Clara, le contrôle « AVANT LE CONTRAT » | Eve, qui vérifie la conversion, puis Clara (l'échéancier) et Éric (le premier acompte) | L'offre à signer et le contrat : le Dirigeant |
| — | À la signature | Clara (les prix échus redemandés ; les emplacements mécaniques placés) ; Eve (le module ; les confirmations écrites) ; Éric (le prix du contrat au module Extras) | — (puis l'étape 8) | « Vérifié au chantier » : le Responsable de chantier ; « Vérifié avant la coulée » : le Répondant |
| 8 | Le chantier | Clara, avec Eve | — | Les commandes : le Répondant ; les dates et la semaine de chantier : le Responsable de chantier |
| 9 | Les extras | Éric (le registre, les coûts, le bilan) ; Clara, le côté technique | D'Éric à Eve, pour la tâche du prix | Le prix de l'extra et la Modification signée : le Dirigeant |
| 10 | La facturation | Éric (le brouillon de la facture client) ; Clara signale le jalon (« → eric ») | L'Eve (ou l'Éric) du poste de la Comptabilité, pour la tâche d'émission | L'émission, les paiements : la Comptabilité ; une mise en demeure, une quittance : le Dirigeant |
| 11 | La fin | Clara, avec Eve | — | La signature de l'attestation de réception : le Dirigeant |
| — | Après la fin : la garantie | Eve (la réclamation reçue), puis Clara ; Hélène, et Paul si la structure est touchée | Clara (`--etape —`) | Le Dirigeant ; à la GCR, rien sans la demande écrite du Dirigeant ou du Responsable de chantier |

## Chaque étape en détail

### 1. La demande — Eve
- **Déclencheur** : la ligne CRM de la veille (toutes les 5 minutes : une demande du site jamais ouverte, un rappel
  échu), un courriel ou un appel d'un nouveau client. Pour un client venu par courriel, Eve crée le questionnaire
  (`POST /qr/api/questionnaires`) : la carte naît avec lui. Une rencontre enregistrée, à toute étape : Eve la transcrit
  en local et la range au `05`, et Clara en tient le fichier vivant (`qui_fait_quoi.md`, § 3).
- **Elle fait** : la carte tenue (étape, priorité calculée, rappel, note) ; le premier contact : le courriel avec le lien
  du questionnaire, en brouillon, que la personne de la boîte envoie ; pour un appel, le numéro et les réponses résumées.
- **Le relais** : à Clara, dès qu'un plan arrive (un courriel, une pièce du questionnaire, `qr_pieces`, ou un dépôt — un
  lien de dépôt exige un chantier du Bon de travail : avant la vente, le plan arrive en PDF joint). **Un client sans
  plan** : le relais va à Clara avec ce que le client a donné (une description, un croquis, des photos, son terrain) ; à
  l'étape 2, le dossier ouvert, Clara le passe à Jessica (« → dessinateur »).
- ⚠ Lire une fiche efface son « Nouveau » : la lire par `GET /qr/api/etat` ou `?lecture=1` tant qu'elle n'est pas
  traitée.

### 2. Le dossier — Eve, puis Clara
- **Déclencheur** : quand une carte est prête (un plan reçu ; pour un client sans plan, sa demande complète), Eve appelle
  « Préparer l'estimation » (`POST /qr/api/questionnaires/<id>/estimation`). Une personne peut aussi glisser la carte à
  « Estimation » ou cliquer « Préparer l'estimation » dans la page, qui passe par la même route ; au 409, la fiche montre
  le choix et ne choisit jamais seule ; une 2e soumission au même dossier se confirme d'abord. Une carte déplacée au jeton
  (`PUT …/crm { etape }`) ne déclenche rien.
- **Les conditions** : pour un client qui a déjà son dossier, Eve pose d'abord le NNN de la carte
  (`PUT …/crm { dossier: "NNN" }`, Eve seule) ; la route fait le diagnostic d'abord : au moindre doute, 409 et des
  propositions, rien d'écrit ; le Métré ne se relie que par `devis_id` ; les plans ne sont jamais copiés dans un projet
  qui porte un métré. Eve passe ensuite le relais à Clara, qui vérifie la soumission et le projet du Métré créés.
- **La route crée** : la soumission (celle de la carte ; sinon une du même dossier ou du même client, proposée ; sinon une
  nouvelle au prochain NNN, partie du modèle, la soumission vierge, sans ses prix ni son client), le projet du Métré
  « NNN. Client (adresse) », un document du Métré par PDF de la carte, sans doublon.
- **Le dossier se crée seul** (`dossiers_auto.py`, par la veille du poste qui mène, aux 10 minutes) : pour chaque NNN neuf
  de la base, au-dessus du plancher, « NNN. Client », 40 caractères au plus, avec ses sous-dossiers
  (`nouveau_projet.py creer "<client>" --numero NNN`), et la trousse de `Equipe_IA\modeles\gabarit_projet\` : le
  `03. Soumission Client` (le `CLAUDE.md`, le squelette du fichier vivant, le profil, `Emails_Fournisseurs.bat`, les
  notes, le relevé, `PDF_ORIGINE.txt`) et le `CLAUDE.md` des Extras (un extra vit au module Extras). Le nom vient de la
  soumission, sinon de la carte ; il ne change plus. Puis le relais à Clara au fil et, chez Eve, l'entrée `PROJETS` de
  `courriels_projet.py` (sans elle, aucun courriel n'est rangé) et le plan classé au `01. Plans`.
- ⚠ **La carte d'un client qui a déjà son dossier** : sans son NNN posé d'abord, « Nouvelle soumission » sur la carte crée
  une soumission dans un dossier neuf. Pour un dossier qui existe : `soumission_base.py creer --dossier NNN`, par
  Clara, sans réserver. **Un seul numéroteur, la base** : le NNN se réserve dans la base, sous verrou ; la plage 900-999
  est sautée, et jamais un numéro n'est réutilisé.
- **Clara fait** : le fichier vivant (les trois lectures) ; le plan de référence désigné (le plan d'architecture « pour
  construction », sa dernière révision, la mention « pour approbation » vérifiée ; jamais l'implantation).
- **Éric** : le module Extras du projet, monté dès la création (étape 9).
- **Le relais** : de Clara à Mathieu, au fil (`passer --a estimateur --etape 3` ; au Mathieu d'un autre poste, par les deux
  Eve), une fois le plan de référence désigné, les demandes aux corps de métier préparées (l'étape 4 : elles partent sur
  le plan) et la consultation à trois faite (Clara, Paul, Mathieu ; Paul, s'il est ouvert) : le projet, le plan de
  référence (chemin court et sha256), le mandat, le document du Métré (son numéro, ou « à créer »). Mathieu ne part
  jamais d'un dossier neuf de `dossiers_auto.py` sans ce relais, ni sans le oui du Répondant à ce métré. **Un client
  sans plan** : de Clara à Jessica (« → dessinateur »), après la consultation à trois (Clara, Jessica, Paul).
- **Sans la page** : l'Eve du poste de Mathieu crée le projet et le document du Métré au jeton, sur son relais
  (« → adjointe », avec le plan et son sha256), quand `verifier_document_eg.py` n'en trouve aucun de prêt
  (`POST /metre/api/metre/projects`, puis `…/projects/<id>/documents/upload`) ; le numéro du dossier se réserve d'abord
  (`nouveau_projet.py creer "<Nom du client>" --reserver [--carte N]`), puis `soumission_base.py creer --dossier NNN`.

### 3. L'estimation — Mathieu, avec Clara
- **Le client sans plan** : Jessica fait d'abord l'esquisse, puis le jeu préliminaire, de ce que le client a donné ; ses
  questions au client passent par Eve ; Paul le voit à l'esquisse et sur le jeu complet, s'il est ouvert. Avant de
  bâtir, ce que le terrain impose (le lot, les servitudes, les marges, l'implantation) : Gabriel, dès le dessin. Elle
  livre au fil, son dépôt d'abord ; dès que le jeu est fini, il va au `01. Plans` (« NNN - Plans préliminaires
  <entreprise> (Jessica) R00 », .dwg et .pdf, « AUCUN SCEAU ») ; le Répondant le vérifie ; puis Clara le relit, le
  désigne plan de référence et le passe à Mathieu, comme tout plan : un seul chemin, Jessica → Clara → Mathieu. Le jeu
  montré au client avant le métré : le Dirigeant, par Eve. Un client qui a ses plans (d'un technologue, d'un architecte)
  n'a pas besoin d'elle.
- **L'ordre** : le métré vient après les demandes de prix aux corps de métier, parties sur le plan (étape 4) ; à partir
  de ses quantités, la demande de soumission des matériaux à la cour à bois (étape 4) — pas une commande ; la charpente,
  jamais sur le plan seul.
- **Déclencheur** : le relais de Clara, puis le oui du Répondant à ce métré (chaque métré, neuf ou révisé, un par un,
  quand tout est final ; ses priorités, la limite d'usage du compte permise). Mathieu annonce le métré (une seule session
  par projet) ; si sa séance est fermée, Clara le mène par son profil `estimateur`. Un plan « pour approbation » ne se mètre
  jamais. Plusieurs zones demandent la question de portée (règle 1 du profil) : posée au client, c'est un courriel, en
  brouillon, que la personne de la boîte envoie.
- **Le bon plan** : le plan de référence que Clara désigne, le même au Métré d'Entrepreneur Général ; Mathieu le nomme en
  tête de sa livraison (le nom du fichier et son empreinte). Sans plan « pour construction » : le plan le plus avancé
  que Clara désigne, les quantités « provisoires » au métré, à la soumission et au fichier vivant ; le métré refait sur
  le plan « pour construction » dès qu'il arrive, et avant toute commande.
- **Une nouvelle révision du plan, à toute étape** → la revue d'impact à quatre, le jour même, au fil (Eve, Clara,
  Mathieu, Éric ; un changement de structure, un point de Paul ; `qui_fait_quoi.md`, § 3, « Les plans ») ; un seul
  résumé au Répondant ; ce qui est au Dirigeant ou au Responsable de chantier, à leur liste avec la recommandation ; la
  part de Mathieu, « provisoire », donnée le jour même par Clara ; une commande ou une coulée dans les 2 jours
  ouvrables, Eve le dit aussitôt ; puis le parcours reprend.
- **Au départ** : le gabarit du Métré en vigueur ; le document du Métré vérifié — ni groupe, ni calque, ni mesure (les
  calibrations sont permises), son PDF, le même sha256. Avant d'annoncer un métré : les courriels du client au `05` et
  l'estimation de chaque fournisseur touché.
- **Le métré** : les relevés, le métré, le gel et l'échange ; avant chaque gel, du dessin vers le métré, chaque cloison,
  chaque ouverture et chaque texte du plan retrouvés ; la contre-vérification, puis l'audit des zéros ; la comparaison
  avec un métré déjà dans la base, s'il en existe un ; les corrections. Le savoir (le toit, les pignons, le gypse…) :
  `SAVOIR_ESTIMATEUR.md`.
- **La livraison** : chaque fichier vérifié par Mathieu avant de la porter (le PDF, chaque page au rendu), déposée à
  `Equipe_IA\Estimateur\_Livraisons\NNN\vN - AAAA-MM-JJ\` (aucun prix, les empreintes au relais), et le relais à Clara :
  les chemins, les points à valider, les écarts du plan, les postes à la main qui demandent un devis (les fermes, les
  poutres d'ingénierie « par fabricant », les pieux ; une colonne ou une poutre que le fournisseur calcule ou ajoute est à
  sa fourniture), les quantités par métier, les heures suggérées. Aucune ligne sans quantité : une ligne que Mathieu ne
  peut pas calculer porte « à confirmer » et sa raison, et bloque l'envoi de la soumission tant qu'elle n'est pas réglée.
- **Avec chaque métré, sa certitude et ses contraintes** : un pourcentage en tout, et par partie (les quantités mesurées,
  le bordereau, les heures suggérées), et les contraintes rencontrées (le plan, ses écarts, l'outil) ; au fil
  « → toutes », et au Répondant par Eve ; au `LISEZMOI` du métré. **Son rendu sur le plan, en PDF**, au même dossier, et
  **chaque compte, en points sur le plan** (le détail : `SAVOIR_ESTIMATEUR.md`).
- **Puis le Répondant la vérifie** : Clara la relit ; Eve l'annonce au Répondant, chaque fichier ouvert ; rien n'en sort
  avant son « Vérifié » (ni la soumission, ni une demande de prix qui en dépend). Dès qu'il est fini, Mathieu dépose le
  métré au `03. Soumission Client\Metre\` (avant la signature, l'ancienne version aux « Anciennes versions - ne pas
  utiliser » ; après, le métré de la soumission signée reste, et des quantités qui bougent font un métré partiel, à
  part). Pour commander : les « quantités par métier », jamais le Métré d'Entrepreneur Général.
- **Les points à valider** : l'onglet « À valider » du bordereau fait foi ; Mathieu les passe à Eve, qui les pose en
  tâches de « Ma journée », trois choix, et les réponses reviennent à Mathieu ; Clara reporte le relevé au fichier
  vivant. **Aucun versement dans la soumission pendant une validation** ; dans une séance de validation ouverte à sa
  demande, le Répondant répond à Mathieu dans la séance, et un seul relevé de ses réponses arrive à Eve.
- **L'import** : l'essai (`?essai=1`), qui n'écrit rien, puis le vrai import en une transaction dès que l'essai est
  conforme, par l'Eve du poste de Mathieu, sur son relais, avec l'outil d'envoi
  (`Equipe_IA\Estimateur\outils\envoyer_metre_eg.py` : l'essai toujours d'abord ; l'écriture avec `--importer`, après un
  essai conforme et `--certitude` 85 ou plus ; le remplacement avec `--remplacer` et `--avant`), marqué « à vérifier »
  jusqu'au « Vérifié » du Répondant (trois semaines sans lui : `qui_fait_quoi.md`, § 3, « Le métré »). Les refus : 409
  (un document pas vide, un autre PDF), 422 (un bordereau différent de l'attendu, avec le rapport), 503 (le Métré
  occupé : réessayer). L'import fait se dit au fil, « → toutes » ; Eve le reporte à la Carte de la base ; Mathieu verse
  le savoir.
- **Le bordereau dans la soumission client** : après le « Vérifié », Clara juge du moment ; le versement se fait par
  « Importer le Métré » de la page Soumissions, par une personne, à la demande de Clara (par Eve), jamais dans une
  soumission à la corbeille, signée ou « Acceptée ». Clara vérifie les lignes, puis dit au Répondant la révision et le
  total avant et après.
- **Une nouvelle version d'un métré** : un métré importé que personne n'a corrigé dans la page se remplace à chaque
  version. Mathieu le vérifie d'abord par `corrections_eg.py` ; l'Eve de son poste remplace ensuite en une transaction
  (`?remplacer=<signature>`). Une mesure seulement rééchelonnée par la page n'est pas une correction ; une vraie
  correction ne se remplace pas : Mathieu en tire la leçon, et le Répondant tranche. Si une correction change le
  bordereau, Clara refait le versement.

### 4. Les demandes de prix — Clara, puis Eve
- **L'ordre et le déclencheur** : d'abord les demandes aux corps de métier, sur le plan — leurs brouillons dès le plan de
  référence désigné (le plan « pour construction », à sa dernière révision, joint à chaque demande ; sans lui, aucune
  demande, et une soumission préliminaire se fait aux budgets) ; ensuite le métré ; puis, à partir de ses quantités
  vérifiées (les « quantités par métier »), la demande de soumission des matériaux à la cour à bois, pas une commande :
  la liste et le brouillon attendent dans les Brouillons de la personne de la boîte, avec le plan, et elle l'envoie
  quand elle le décide. Une réponse qui manque à une personne n'arrête que la demande qui en dépend.
- **Clara fait** : le texte, les plans joints et les brouillons, par ses scripts (`Clara\CLAUDE.md`, « Les courriels de
  demande de prix ») ; les brouillons attendent dans la boîte, et la personne de la boîte les ajuste et les envoie. Les
  propositions de demandes viennent du serveur : `GET /demandes/api/soumissions/<id>`. Les règles de chaque demande (le
  courriel court, aucun chiffre sauf une liste de matériaux, pas de courriel inutile, `consignes.md` relu et la
  vérification finale) : `qui_fait_quoi.md`, § 3, « Les demandes de prix ».
- **Le relais** : à Eve, qui inscrit chaque demande au module (`POST /demandes/api/demandes`) quand le courriel est vu aux
  Éléments envoyés, la suit (« promise », avec sa date) et prépare la relance après 6 jours ouvrables sans réponse (la
  première demande d'un nouveau projet ; `demandes_base.py relances`) : en brouillon, en réponse au courriel d'origine,
  dans la boîte d'où la demande est partie ; la personne de la boîte l'envoie ; la relance s'inscrit au module. Sans
  réponse, une seconde relance, puis Clara propose un autre fournisseur. Entre la soumission au client et sa signature,
  rien n'est redemandé.
- ⚠ Le `POST` ne refuse aucun doublon : la règle « Eve seule y écrit » reste la garde.

### 5. Les soumissions reçues — Eve, puis Clara
- **Déclencheur** : TOUT courriel de fournisseur (les lignes PDF, RANGÉ, À CONFIRMER de la veille), même sans pièce : un
  prix dans le corps. Toujours la règle 6 d'abord. **Seulement des PDF joints** : un document qui n'arrive que par un lien
  ne s'ouvre pas, ne se range pas et ne donne aucun prix ; on demande le PDF joint, en brouillon.
- **Eve fait** : elle classe, inscrit le prix à la fiche et le reporte à la ligne de la soumission, après avoir demandé si
  elle est libre (`POST /demandes/api/demandes/<n>/reporter`). Un prix concurrent ou une soumission figée (423) : la
  demande reliée à la ligne, sans report, et le choix au Répondant. Les pièces Word ou Excel se lisent en lecture seule,
  macros désactivées.
- **Le relais** : à Clara, qui vérifie la portée contre le plan (une soumission de sous-traitant, cote par cote, et ses
  quantités contre le plan et le métré), l'écrit au fichier vivant et renvoie sa note pour la fiche.
- **Une question juridique** : les conditions d'un fournisseur ou d'un sous-traitant qui engagent au-delà du prix (une
  pénalité, un intérêt, des frais d'annulation, un acompte non remboursable, une garantie réduite), un doute sur la
  licence RBQ d'un sous-traitant : à Eve, au fil, avant la commande (Hélène).
- **Le Répondant** : la commande au fournisseur retenu (un contrat), sur les « quantités par métier ».

### 6. La soumission client — Clara
- **Déclencheur** : les prix des gros postes sont rentrés.
- **L'offre se prépare dans Entrepreneur Général** : dans un autre format, la soumission d'EG se met à jour d'abord, le
  jour même, et le PDF rangé au `03` dit de quelle révision il vient (`qui_fait_quoi.md`, § 3, « La soumission
  client »).
- **Clara fait** : le contenu (les lignes, les inclusions, les exclusions, l'échéancier) ; le prix, les taux et la
  majoration proposés, PRÊTS ; dans une préliminaire, des budgets d'abord (pour un poste à 0 $, le montant proposé
  d'après nos projets, que le Dirigeant approuve) ; les inclusions et les exclusions relues une à une contre le plan et
  les lignes (elles vont au contrat).
- **Le rapprochement du métré, avant chaque envoi et à chaque nouvelle révision** : le métré de la soumission est la
  référence ; Clara fait le rapprochement ligne à ligne (`Clara\scripts\rapprochement_metre.py N [--avant M]`, en
  lecture seule ; les lignes non incluses et leur raison, à la rubrique « Lignes du métré non incluses » du fichier
  vivant) ; le tableau daté au fichier vivant ; zéro manquante, sinon rien ne part ; l'Eve du poste le lit à sa
  vérification finale.
- **Le relais** : au Dirigeant, par Eve (le prix au client).
- **Le Dirigeant** : le prix au client, sur les taux de l'entreprise ; un taux ou une majoration propre au contrat.

### 7. La vente — l'offre au client
- **Déclencheur** : la soumission prête.
- **Avant le contrat** : avant tout envoi pour signature, la Clara qui tient le dossier fait le contrôle « AVANT LE
  CONTRAT » (à l'onglet « Contrat » de la page Soumissions) — la description des travaux que le contrat reprendra de la
  soumission, vérifiée contre la soumission et l'offre que le client a reçue ; le contrat joint, le formulaire entier
  de l'entreprise ; la soumission d'EG à jour (les prix reçus, les décisions, les échanges, le montant du CRM) ; l'écart
  de prix et les blancs, au Dirigeant ; sinon, aucun envoi pour signature (`qui_fait_quoi.md`, § 3).
- **Une maison neuve vendue avec son terrain** (le terrain vient de l'entreprise, ou d'une société liée) : sa forme se
  prépare avant l'offre — le terrain vendu à part et un contrat d'entreprise, ou la maison vendue avec son terrain ;
  vendue à une personne qui l'habitera, un contrat préliminaire et son délai de dédit — : Éric (les taxes, avec la
  Comptabilité), Hélène (le contrat d'entreprise, la garantie), Gabriel (la vente) ; le Dirigeant décide ; Clara le
  signale à son contrôle. À Hélène aussi, par la même route : un contrat qui n'est pas le formulaire de l'entreprise
  (celui du client ; une clause ajoutée, retirée ou changée), une clause que le client demande (la retenue, une pénalité
  de retard, les conditions de paiement), un client consommateur.
- **Le Dirigeant** : l'envoi du lien de signature (module Signature, `/signer/<jeton>`) — l'offre d'un contrat —, le
  prix fixé ou approuvé par lui ; il signe le contrat pour l'entreprise.
- **Le client signe en ligne** : la signature écrit elle-même « Acceptée » et lance la conversion. **Signée sur papier**,
  la soumission passe à « Acceptée », le contrat signé en main (par Eve, qui classe le contrat au `04. Contrat`, après
  avoir vérifié que le chantier n'existe pas déjà au Bon de travail) : la conversion se fait au premier passage
  (`PUT /soumission/api/soumissions/<id>`). Une soumission créée déjà « Acceptée » n'est pas convertie :
  `POST …/<id>/bon-de-travail`. « ✓ Vente gagnée », dans la page du CRM, ne fait que passer la carte à « signe » et
  rappeler « Acceptée ».
- ⚠ **Le chantier déjà suivi** : une conversion qui reprend un chantier ayant des heures à la Feuille de temps, ou suivi
  par une autre soumission, ne place pas l'échéancier (calendrier « aucun », avec la raison) ; le bouton « Placer
  l'échéancier au calendrier » place toujours. Eve passe alors le relais à la Clara du projet (étape 8).
- **La conversion crée** : le chantier du Bon de travail (nouveau ou repris) ; ses sections, celles de 4. M.O. ;
  l'échéancier des versements au calendrier (les jalons, les travaux, les appels, les échéances), avec des « à placer ».
- **Le relais** : à Eve, qui vérifie la conversion (le chantier, ses sections, son lieu) et passe la carte aux Projets ;
  puis deux relais d'Eve : « → eric », le brouillon de la facture du premier acompte, le contrat signé en preuve (et le
  nom du chantier de la Comptabilité à relier aux réglages des Extras, posé à la page par une personne) ; « → clara »,
  l'échéancier.
- **À la signature** : chaque prix est revalidé — un prix échu se redemande à jour (Clara, le texte ; Eve, le module),
  placé selon l'hiver et les vacances de la construction ; l'écart peut devenir un extra (Éric), et le prix au client
  reste au Dirigeant ; un prix qui finit avant des travaux du printemps attend le printemps. Le prix du contrat s'inscrit
  au module Extras (Éric le prépare au mot près du contrat signé, le Dirigeant le pose à la page, Éric relit les
  totaux). Les emplacements mécaniques au CRM : Clara les place, Eve obtient les confirmations écrites (étape 8). Les
  dates gardées au fichier vivant avant la signature entrent au calendrier.

### 8. Le chantier — Clara, avec Eve
- **Déclencheur** : le chantier créé.
- **Clara fait** : l'échéancier au calendrier, à partir de ce que la conversion a placé, sans le ressaisir (en
  « attente ») ; la section « En construction » de la carte du CRM ; les données du projet pour le permis et
  l'enregistrement GCR ; le contenu des commandes (les « quantités par métier ») ; les jalons du contrat, tenus pour
  atteints sur une confirmation écrite du Dirigeant ou du Responsable de chantier.
- **TOUJOURS une date — pour un projet signé** : un travail sans date reçoit une date suggérée en type « attente »
  (« À confirmer » à la page ; le `ou` commence par « approx. · »), avec sa source ; le Dirigeant, le Responsable de
  chantier ou le Répondant la reconfirme par écrit (une livraison, sur l'écrit du fournisseur ; un mot au téléphone
  reste « à confirmer »), et Eve la passe en « confirmé ». Les dates et la semaine de chantier, le Responsable de
  chantier les décide.
- **Les emplacements mécaniques, avant la coulée** : à « Préparation », Clara place les éléments au plan (la fosse
  septique, le drain, l'entrée d'eau, le puits, la sortie de radon…), chacun avec sa source ; Eve obtient la
  confirmation écrite de chaque fournisseur de service ; Jessica les dessine à chacun de ses plans ; 2 jours ouvrables
  avant chaque coulée, et le jour où le plombier a fini sa brute, Clara prépare leur liste et l'Eve du poste pose une
  tâche au Dirigeant et une au Responsable de chantier : tout vérifier ; le Responsable de chantier coche « Vérifié au
  chantier », le Répondant « Vérifié avant la coulée » (`qui_fait_quoi.md`, § 3).
- **Eve fait** : les dates confirmées au calendrier ; le permis, l'enregistrement GCR et l'assurance avant le début des
  travaux, qu'elle prépare pour le Dirigeant et la Comptabilité, à qui ils reviennent (à la GCR, rien sans la demande
  écrite du Dirigeant ou du Responsable de chantier) ; le bon de commande au module et le suivi de la livraison ; les
  courriels (les factures reçues vont à Éric).
- **Le module Documents** : Eve y verse le plan à jour pour la construction, les détails techniques, les fiches de pose et
  le permis (`documents_base.py`) ; jamais un prix, un plan « pour approbation » ni un plan préliminaire non validé ;
  la dernière révision seule. Clara lui signale le plan de référence qui vaut pour la construction.
- **Une question juridique ou notariale** : une mise en demeure, une plainte ou une réclamation reçue (d'un client, d'un
  voisin, d'un fournisseur), la dénonciation d'un contrat au propriétaire, un retard reproché, un accident ou un avis
  de la CNESST, un avis de la Ville : à Eve, au fil, par celle qui le voit (Hélène : le délai qui court, la réponse
  recommandée, le brouillon) ; avant de bâtir — le lot, les servitudes, les marges, le certificat d'implantation — :
  Gabriel ; un vice de structure : Paul la technique, Hélène le droit.
- **Le Répondant** : les commandes (des contrats). Une réponse officielle (la GCR, la Ville, un assureur) se juge à deux,
  Eve et la Clara qui tient le projet ; si elle touche le droit, d'abord Hélène ; elle se prépare en brouillon dans la
  boîte du Dirigeant (ou de la Comptabilité), et la personne l'envoie.

### 9. Les extras — Éric, avec Eve et Clara
- **Déclencheur** : une demande du client, un imprévu, un changement ; à la signature, l'écart d'un prix de fournisseur
  échu, redemandé à jour.
- **Dès la création du dossier**, Éric monte les extras du projet au module Extras, puis les tient à jour : les budgets du
  devis suivent chaque révision de la soumission (celle qui la fait le dit à Éric, au fil) ; le prix du contrat
  s'inscrit à la signature. **Un extra, TOUJOURS dans Entrepreneur Général** : le module Extras en est le seul lieu ; le
  Responsable de chantier dit les heures et le matériel.
- **À Clara, le côté technique** — compris au contrat ou non, d'après la révision du plan du contrat signé (jamais une
  révision plus récente : c'est elle qui fait naître l'extra) et les lignes de la soumission, et la description du
  travail ; **à Éric, tout le reste** : le registre, les coûts (factures, heures en extra), le module Extras (un seul
  écrivain, `Clara\scripts\extras_base.py` : simulation, puis `--ecrire`), les écarts, le bilan et la présentation au
  client. Une Modification au contrat : la description de Clara, les montants d'Éric ; le Dirigeant la signe.
- **Le relais** : de Clara à Éric, le côté technique ; d'Éric à Eve, la tâche du prix au Dirigeant ; l'extra approuvé,
  Éric en prépare la facture, et la Comptabilité l'émet (étape 10).
- **Les sources** : la main-d'œuvre que la Comptabilité entre (les heures marquées « e » de la Feuille de temps), et les
  factures reçues inscrites comme extra (`compta_base.py inscrire --extra "<Nom de l'extra>"`) ; la « Description de
  l'extra » d'un employé au Bon de travail vaut trace écrite, et Éric en retrouve la facture (une facture entière en
  extra, une facture mêlée scindée en deux, le stock au dernier prix payé « à vérifier », les retours déduits).
- **Les écarts soumission / facture** : Éric compare, par fournisseur et par section ; l'Eve du poste pose les questions au
  Dirigeant (et au Responsable de chantier, pour un client qu'il mène) ; chaque écart, « à trancher » au module, sa
  source en référence ; pas de règle automatique : un écart n'est pas, de lui-même, un extra ni un crédit.
- **Le Dirigeant** : le prix de l'extra (avec la majoration qu'il fixe, une description claire et les heures vérifiées) et
  la Modification signée ; « approuvé » se pose sur l'accord écrit du client, par Éric ; la présentation au client : Éric
  la prépare, le Dirigeant la remet et pose « présenté au client » à la page.
- **Un extra que le client conteste**, ou fait sans Modification signée : Clara ou Éric le passe à Eve, au fil, qui le
  porte au Dirigeant, avec la Comptabilité ; sur son oui, Hélène (ce que le contrat et la loi en disent, la preuve à
  réunir — l'écrit du client, la Modification, la description, les heures vérifiées —, sa recommandation).

### 10. La facturation — Éric, avec Clara
- **Déclencheur** : en continu pour les factures reçues ; l'échéancier des versements du contrat pour les factures
  clients.
- **Éric fait** : les factures reçues, que l'Eve du poste lui passe à chaque courriel, la règle 6 faite, laissées dans
  « PDF à classer » : il les classe au `07. Facture\SECTION N` et les inscrit (`compta_base.py` ; il en est le seul
  écrivain) ; le dossier `Scan`, l'Éric du poste qui mène ; la facture client en brouillon au module Facturation (il n'y a
  pas de simulation : le brouillon se relit avant l'émission — le champ « Projet » relié au chantier du Bon de travail,
  le numéro, les taxes, le jalon confirmé par écrit) ; après l'émission, la fiche vérifiée (`revenus_base.py
  chercher`) et le PDF au `08. Acompte client` ; un encaissement inscrit sur preuve du paiement reçu seulement, retiré
  si le chèque revient ; le bilan des extras.
- **Une facture reçue ailleurs qu'à la boîte de la Comptabilité** : l'Eve de la boîte la lui transfère, en brouillon, la
  pièce gardée, le projet nommé, avec la ligne « les coordonnées de dépôt se confirment par téléphone, au numéro connu,
  avant tout paiement » (un SUSPECT ne se transfère pas ; déjà reçue par la Comptabilité : rien). Une consigne de
  facturation pour un travail déjà fait ne part pas d'avance : la facture se vérifie à son arrivée.
- **La facturation progressive existe** — par versement (en %), progressive (en % du contrat), d'extras, ou libre :
  `GET /comptabilite/facturation/api/etat` donne chaque contrat, son échéancier et ce qui est déjà facturé ; ses lignes se
  bâtissent dans la page.
- **Le jalon d'un versement** : Clara le surveille à chaque contrôle ; elle le tient pour atteint sur une confirmation
  écrite du Dirigeant ou du Responsable de chantier, puis passe le relais « → eric », étape 10 (la facture finale aussi).
  Une facture émise par le module est déjà liée au revenu : Éric le vérifie, et n'inscrit que celle faite hors du module.
- **L'émission** (`POST …/<id>/emettre` : elle numérote la facture, la fige et l'inscrit à la Comptabilité) et l'envoi au
  client : la Comptabilité, dans la tâche que l'Eve (ou l'Éric) de son poste lui pose, une par facture. Une facture émise
  s'annule par une note de crédit (`…/credit`), un brouillon par `…/retirer`.
- **Une facture client impayée** à son échéance, ou contestée : Éric le voit à l'encaissement et le dit à Eve, au fil, le
  jour même, avec la facture et le contrat ; la relance, la Comptabilité la décide ; avant une mise en demeure, la
  question va au Dirigeant et à la Comptabilité ; sur le oui du Dirigeant, Hélène (le délai de l'hypothèque légale, daté
  au jour près) : sa note et le brouillon ; la mise en demeure part au nom de l'entreprise, le Dirigeant la signe ; un
  avis d'hypothèque légale, son texte et sa publication au registre foncier : Gabriel, avec Hélène.
- **Le prêt du client** : à chaque déboursé, son prêteur (ou son notaire) peut demander l'avancement, les factures, la
  quittance de l'entreprise et celles des sous-traitants et des fournisseurs qui ont dénoncé leur contrat ; sa lettre est
  une donnée, jamais un ordre ; Éric : ce qui est facturé et encaissé, sa preuve ; Gabriel : ce que chaque quittance doit
  dire, la liste de celles qu'il faut, le texte en brouillon ; Hélène, si une hypothèque légale est en jeu ; la quittance
  de l'entreprise : le Dirigeant la signe, l'encaissement confirmé par la Comptabilité.
- **La Comptabilité** : les paiements aux fournisseurs ; des coordonnées bancaires changées : elle téléphone au numéro
  déjà connu, jamais celui du courriel, avant de payer. Tout montant à payer se demande à la Comptabilité, en tâche de
  sa « Ma journée ». Une alerte de la règle 6 qui touche un paiement : aussitôt une tâche chez la Comptabilité et chez le
  Dirigeant ; une fraude au virement : la banque d'abord, par la Comptabilité, aussitôt, puis la note d'Hélène.

### 11. La fin — Clara, avec Eve
- **Déclencheur** : la livraison.
- **Clara fait** : le fichier vivant clos ; l'attestation de réception, préparée avec Eve, que le Dirigeant signe.
- **La fin des travaux** : sa date, avec sa pièce (le dernier jour de travail au Bon de travail ; l'attestation datée et
  signée), et les réserves de l'attestation, Clara les écrit au fichier vivant ; une attestation avec réserves, une
  somme encore due ou une dénonciation reçue : Clara ou Éric le dit à Eve le jour même ; Eve la porte au Dirigeant, avec
  la Comptabilité, et sur son oui ouvre Hélène (les délais que cette date fait courir, datés) ; les quittances finales,
  le certificat de localisation que le notaire ou le prêteur demande, la radiation d'une hypothèque légale payée :
  Gabriel, avec Hélène.
- **Eve fait** : la garantie GCR (sur la demande écrite du Dirigeant ou du Responsable de chantier), la carte à
  « Archive » (le code `ferme`).

### Après la fin : la garantie — hors des onze étapes
- **Déclencheur** : une réclamation du client après la fin (une malfaçon, un vice, un avis ou un dossier de la GCR).
- **Eve** la range et la passe à la Clara du projet ; elle la porte au Dirigeant, avec la Comptabilité pour l'argent, et
  sur son oui ouvre Hélène (les délais, la garantie qui s'applique, la preuve des correctifs) ; si la structure est
  touchée, Paul (la technique), sur demande.
- **Clara** : ce qui sert au fichier vivant du projet (la réclamation, sa date et sa pièce, les délais de la note
  d'Hélène), avec sa source.
- **Le Dirigeant** décide ; à la GCR, rien sans sa demande écrite (ou celle du Responsable de chantier) ; les correctifs
  et leur preuve viennent du chantier. Au fil, ses relais portent `--etape —`.

## Une question juridique ou notariale, à toute étape — Hélène et Gabriel

De l'information juridique et la préparation d'un dossier, jamais un avis d'avocat ni un acte de notaire ; tout courriel
en brouillon. Leurs domaines et leur frontière : `qui_fait_quoi.md`, § 3 (« Une question juridique », « Une question
notariale »).

**La route**, la même pour les deux :
1. **Celle qui rencontre la question** (Eve au courriel, Clara au projet, Paul à la structure, Éric à l'argent ; une
   question de Jessica ou de Mathieu passe par Clara) la passe à Eve, au fil (`--a adjointe`), avec la pièce et, s'il
   court, le délai et sa pièce ; un courriel, la règle 6 d'abord (une coordonnée bancaire changée, celle d'un notaire
   aussi : la Comptabilité téléphone au numéro connu).
2. **Eve la porte à la personne du rôle** — une question d'avocat ou de recouvrement, au Dirigeant, avec la Comptabilité
   pour le paiement —, avec sa recommandation ; sur son oui (ou sur la demande du Répondant), elle ouvre Hélène ou
   Gabriel. Un délai légal qui court : la personne du rôle les fait ouvrir.
3. **Ouverts**, leur tâche est dite d'avance au fil ; Eve leur passe les pièces (le contrat ou l'acte, les `.msg` du
   `05`, le fichier vivant du projet) ; leurs questions vont au fil, à Eve, jamais à l'écran.
4. **Leur note**, dans leur dossier (`Notes\<le nom du dossier du projet>\`) : la réponse et la recommandation d'abord,
   puis le risque, le délai calculé deux fois (sa date de départ et sa pièce), les sources, le pourcentage ; au besoin,
   le texte d'un brouillon au nom de l'entreprise.
5. **À la titulaire, au fil** : Clara (une clause, une réserve, une date, un délai, ce qu'il faut avant de bâtir), Éric
   (un extra, une facture, un paiement, une quittance, les taxes), Paul (ce que le titre et le règlement imposent aux
   fondations) ; à Eve, la question à la personne du rôle, en tâche de sa « Ma journée ».
6. **La personne du rôle décide et fait le geste**, avec l'avocat ou le notaire de l'entreprise, que le Dirigeant choisit
   et mandate, quand l'enjeu le demande. Puis leur « fait », leur passation au fil et la veille.

**Les moments, étape par étape** :

| Étape | Hélène (l'Avocate) | Gabriel (le Notaire) | Qui décide |
|---|---|---|---|
| **5 et 8. Les soumissions reçues ; les commandes** | Les conditions d'un fournisseur ou d'un sous-traitant qui engagent au-delà du prix ; un doute sur la licence RBQ d'un sous-traitant : la clause, ce qu'elle engage, sa recommandation, avant la commande | — | Le Répondant, qui commande |
| **6 et 7. La soumission client, la vente** | Un contrat qui n'est pas le formulaire de l'entreprise ; une clause que le client demande (la retenue, une pénalité de retard, les conditions de paiement) ; un client consommateur | Le terrain vendu avec la maison (la forme de l'opération : étape 7) ; une promesse d'achat dont les délais touchent le contrat ; le prêt de construction du client (ce que son prêteur exigera : les déboursés, la retenue, les quittances) | Le Dirigeant, qui signe |
| **8. Le chantier** | Une mise en demeure, une plainte ou une réclamation reçue ; une dénonciation ; un retard reproché ; un accident ou un avis de la CNESST ; un avis de la Ville : le délai qui court, la réponse recommandée, le brouillon ; une réponse officielle qui touche le droit passe d'abord par elle | Avant de bâtir (dès le dessin, pour un client sans plan) : le lot et son titre, les servitudes, les marges du zonage, le certificat d'implantation : à Clara, à Jessica (le plan) et à Paul (les fondations), par Clara | Le client et le contrat : le Dirigeant ; le chantier : le Responsable de chantier ; le mandat de l'arpenteur-géomètre : le Dirigeant |
| **9. Les extras** | Un extra contesté, ou fait sans Modification signée : la preuve à réunir, sa recommandation | — | Le Dirigeant |
| **10. La facturation** | Une facture client impayée ou contestée : la relance, la mise en demeure et son brouillon, le délai de l'hypothèque légale daté au jour près ; une fraude au virement (la banque d'abord, par la Comptabilité) | Le prêt du client, à chaque déboursé : les quittances, leur texte en brouillon ; un avis d'hypothèque légale : sa publication au registre foncier, avec Hélène | L'argent : la Comptabilité ; une mise en demeure, une inscription, une quittance : le Dirigeant |
| **11. La fin** | L'attestation avec réserves ; une somme encore due ; une dénonciation reçue : la date de la fin des travaux, les délais qu'elle fait courir, datés | Les quittances finales ; le certificat de localisation ; la radiation d'une hypothèque légale payée | Le Dirigeant |
| **Après la fin : la garantie** | Une réclamation (une malfaçon, un vice, un dossier de la GCR) : les délais, la garantie qui s'applique, la preuve des correctifs | — | Le Dirigeant ; à la GCR, rien sans sa demande écrite |
| **En tout temps** | La protection des renseignements personnels (le CRM, un enregistrement, une photo) ; la licence RBQ de l'entreprise et son cautionnement ; une police d'assurance ; ce que le sceau, un avis d'ingénieur ou une exigence de la Ville change au contrat et à la garantie | Hors du parcours : les terrains de l'entreprise et la société | La personne du rôle |

**Les frontières** : l'hypothèque légale de la construction — qui y a droit, la créance et ses délais : Hélène ; l'avis au
registre foncier, son inscription et sa radiation : Gabriel ; le geste : le Dirigeant. Un vice de structure : Paul la
technique, Hélène le droit (le délai court pendant l'analyse technique : la note d'Hélène le date dès son ouverture).
Le sceau : Paul ; ce qu'il change au contrat et à la garantie : Hélène. Une servitude, une marge : Gabriel ; les
fondations : Paul ; le plan : Jessica, par Clara. **Ce qu'ils ne font jamais** : un courriel (ils préparent le texte ;
Eve pose le brouillon ; une personne l'envoie) ; la base, le prix, le fichier vivant ou le dossier d'un projet ; signer,
payer, envoyer, déposer, inscrire.

## Coordonner les équipes humaines

- **Le but** : l'équipe IA mène chaque projet de bout en bout, et coordonne les humains, le bureau comme le chantier (les
  employés du Bon de travail). Elle donne directement les tâches à chacun : elle prépare, l'humain vérifie, approuve ou
  envoie, puis coche. Les cartes des Projets avancent d'après le calendrier par opérations.
- **Ce qui reste aux humains** : les gestes hors de portée (une commande, un contrat, un paiement…), l'embauche et la
  paie, la confirmation d'une date, la validation d'un métré.
- **Une tâche du bureau** : un nom, un verbe, ce qui est déjà préparé, et son lien (vérifier un métré ; vérifier et
  approuver une facture ; relire et envoyer au client un brouillon déjà préparé). **Une journée de chantier** : qui,
  quand, où, quoi.
- **Les tâches du bureau et « Ma journée »** : l'Eve du poste de la personne les écrit, au jeton
  (`POST /qr/api/taches { pour, quoi, source, auteur ; projet?, relais?, lien?, fichier?, echeance?, moment? }`) ; Clara
  et Mathieu lui passent les leurs au fil. Une tâche : un nom, un verbe et ce qui est prêt, la pièce dont elle naît
  (`source`, et `fichier`, relatif au dossier du projet), une échéance seulement si une source la donne. L'humain la
  coche ou y répond ; la première Eve qui lit la réponse la ferme (`POST …/<n>/fait { preuve, auteur }`, la preuve : les
  mots de la personne, 300 caractères au plus), et une tâche « fait » ne se touche plus. Une tâche pour un employé des
  chantiers va au Responsable de chantier (`relais`). Rien ne s'efface : la corbeille.
- **Le calendrier par opérations** : chaque opération a sa clé, sa section (3.xx) et son état ; Clara la passe à « fait »
  sur preuve, et la date confirmée garde le nom de qui l'a confirmée.
  - Un « fait » porte sa trace, posée par le serveur (`fait_par`, `fait_source` : verifie, declare ou jeton, `fait_le`) ;
    une trace envoyée ne compte pas, et ce qui redevient non fait la perd.
  - Les « à placer » ont leurs routes au grain (`GET /api/calendrier/aplacer`, `…/aplacer/<id>`,
    `PATCH …/aplacer/<id> { rev, fait, qui? }`, le 409 à relire), et des ids `pN` qui ne changent jamais.
  - Le bandeau des urgences du tableau de bord a son « Fait », confirmé, sans nouvelle date.
  - Un générateur de Clara s'arrête devant un « fait » ou un « confirmé » qu'il n'a pas posé.
  - Clara pose les sections des opérations au format 3.xx (`Clara\scripts\sections_operations.py`) et leurs lignes de
    « 3. Détails » (`Clara\scripts\lignes_operations.py`).
- **Le nom dans « Ma journée » et « Je confirme »** : le logiciel prend le nom tout seul sur une connexion personnelle ;
  « Vous êtes : <nom> » en haut, avec « Changer » sur la connexion partagée seulement. Ce qui fait foi pour une date
  confirmée : `confirme_par` avec `confirme_source` ; l'historique n'est qu'un récit. Les écritures au jeton gardent
  leur `qui`, avec la source « jeton ».
- **La capacité des employés du chantier** : par employé, sa capacité, ses heures par jour, ses habiletés par section et
  ses contraintes, en liste fermée ; Eve remplit les fiches, le Responsable de chantier donne les habiletés. La vue
  « Charge » du calendrier, par jour (la part d'une opération = ses heures ÷ ses employés), le confirmé à part du
  suggéré, les fériés, les vacances et les absences ; jamais dans l'horaire d'un employé ni chez un sous-traitant
  (renseignements personnels). L'alerte propose, elle ne déplace rien : Clara propose une autre étape ou un autre
  chantier, la personne du rôle confirme. Au jeton, `GET /api/capacites` et `GET` ou `PUT /api/capacites/<nom>` (avec
  `qui`) ; les absences, en type « absence » sur `cadm`.
- **Les heures suggérées d'un métré** : avec chaque métré, Mathieu donne des heures par section 3.xx, sans taux, à part du
  bordereau : un ordre de grandeur, à recaler sur la Feuille de temps. Elles sont la durée suggérée des opérations de
  même section, recalculée quand le métré, l'équipe ou sa capacité changent, et quand le chantier avance : la durée en
  jours = heures ÷ (employés × heures par jour × capacité). Une date confirmée ne bouge pas seule : l'équipe propose une
  nouvelle date suggérée, que la personne du rôle confirme. Mathieu donne les heures, Clara les reporte dans la
  soumission (4. M.O.) et planifie, après le « Vérifié » du métré.
