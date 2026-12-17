# Recettes au jeton — parler à Entrepreneur Général depuis un script

> Trousse Équipe IA — gracieuseté de Sylvain Leduc, Constructo AI.

> **Entrepreneur Général seulement.** L'ERP Constructo AI n'a ni jeton ni recette : Eve seule s'en sert, par son
> connecteur (`Constructo AI.md`, à côté).

> **But.** Du code qui marche pour les scripts Python de l'équipe qui parlent à Entrepreneur Général (EG) au jeton
> d'Eve : un socle, une recette par geste, et quoi faire de chaque réponse. Ce que chaque route contient :
> `Carte de la base.md` (§ 2 bis, § 6, § 7) et `..\CRM\CRM dans la base.md`.
>
> **Qui la tient** : l'Eve du poste qui mène (le Serveur local, sinon le poste du Répondant), à la main, à chaque
> recette ajoutée ou corrigée. Une correction se demande au fil, depuis le dossier `Equipe_IA` :
> `python scripts/fil.py passer --de <vous> --a adjointe --projet équipe --etape — --texte "…"` (depuis un dossier de
> membre, `Clara` ou `Eric` par exemple : `python ../scripts/fil.py …`). Un manque du logiciel se note dans
> `Equipe_IA\Clara\besoins_base_EG.md`.
>
> **Qui écrit quoi au jeton** : Éric, le comptable des projets, inscrit les factures des fournisseurs et des clients
> (`--qui` : « Éric (comptable, <poste>) ») ; Eve ne les inscrit pas — un seul écrivain, et la clé d'une facture est son
> numéro, jamais son montant. Ses gestes passent par `compta_base.py` et `revenus_base.py`
> (`..\Comptabilité\Comptabilité dans la base.md`).
>
> **La règle des écritures.**
> - Chaque écriture suit la règle 10 du `CLAUDE.md` de chacune (la règle des 85 %) : simulée d'abord, puis faite. À
>   85 % ou plus, elle se fait seule et se note au journal des gestes. Sous 85 %, elle va au Répondant, par Eve.
> - Restent au Répondant (ou à la personne qui mène le dossier), quel que soit le pourcentage : l'envoi d'un courriel
>   (tout courriel reste en brouillon, règle 1) ; la sécurité, les accès et les jetons ; l'effacement de données ; un
>   paiement, un contrat, une commande, une signature ; le prix au client ; ce qui contredirait une de ses décisions.
> - Les règles d'équipe : seule l'Eve du poste pose les tâches des humains et affecte une sous-tâche à quelqu'un du
>   bureau ; le NNN d'une carte, Eve seule. Aucun essai en ligne qui crée : il prendrait un vrai numéro.
>
> ⚠️ Aucune donnée de client ici. Le jeton ne s'écrit jamais dans un fichier, une commande ou une sortie.

## 1. Le socle : `eg.py`

Copier ce bloc dans `eg.py`, à côté de son script, et y remplacer `<Partage>` par la racine du dossier partagé du poste
(`python scripts/matin.py --poste` la donne).
- Le jeton se lit par `acces_base.py` (la variable `EG_JETON`, sinon `Equipe_IA\acces_base.env`). Il ne s'affiche
  jamais.
- L'adresse est celle du profil de l'entreprise (`acces_base.site()`).
- Aucune redirection n'est suivie : le jeton partirait avec.
- Chaque recette commence par `from eg import eg` (et `Arret`, au besoin).
- Lancer : `python -X utf8 mon_script.py`. Avec `-I`, le dossier du script sort du chemin, et `import eg` échoue.

```python
"""eg.py — le socle des recettes au jeton : un appel à EG, la bibliothèque standard seulement."""
import json
import sys
import time
import urllib.error
import urllib.request

sys.path.insert(0, r"<Partage>\Equipe_IA\scripts")   # le dossier des scripts de la trousse
import acces_base  # noqa: E402  site(), jeton() et OUVREUR (sans redirection) ; le jeton ne s'affiche jamais

SITE = acces_base.site()   # l'adresse de l'entreprise dans le logiciel (profil de l'entreprise)


class Arret(Exception):
    """401, 403 ou 429 : on s'arrête, on n'insiste pas."""

    def __init__(self, code, erreur):
        super().__init__("%s : %s" % (code, erreur))
        self.code, self.erreur = code, erreur


def eg(methode, chemin, corps=None, delai=60):
    """(code, réponse). Un refus revient tel quel : {erreur, champ?, …} ; un refus en texte, {erreur: texte}."""
    jeton = acces_base.jeton()
    if not jeton:
        raise Arret(0, "aucun jeton (acces_base.env) : rien n'est tenté")
    entetes = {"Authorization": "Bearer " + jeton, "Accept": "application/json"}
    donnees = None
    if corps is not None:
        donnees = json.dumps(corps, ensure_ascii=False).encode("utf-8")
        entetes["Content-Type"] = "application/json; charset=utf-8"
    for essai in range(4):                      # le premier envoi, puis 3 au plus sur un 503
        req = urllib.request.Request(SITE + chemin, data=donnees, headers=entetes, method=methode)
        try:
            with acces_base.OUVREUR.open(req, timeout=delai) as r:
                brut = r.read().decode("utf-8")
                return r.status, (json.loads(brut) if brut else {})
        except urllib.error.HTTPError as e:
            brut = e.read().decode("utf-8", "replace")
            try:
                rep = json.loads(brut)
            except ValueError:
                rep = None
            if not isinstance(rep, dict):
                rep = {"erreur": brut.strip()}
            if e.code == 503 and essai < 3:
                try:
                    attente = int(e.headers.get("Retry-After") or 5)
                except ValueError:
                    attente = 5
                time.sleep(min(max(attente, 1), 30))
                continue
            if e.code in (401, 403, 429):
                raise Arret(e.code, rep.get("erreur", ""))
            return e.code, rep
```

Ce qu'il fait de chaque réponse :
- un succès, ou un refus de données (400, 404, 405, 409, 413, 415, 422, 423) : `(code, réponse)`, le refus tel quel,
  `{erreur, champ?, …}`. Un refus en texte (la couche des entreprises, le calendrier, le Bon de travail) devient
  `{erreur: <le texte>}` ;
- 503 : il attend `Retry-After` (5 s s'il manque, 30 s au plus) et réessaie, trois fois au plus ;
- 401, 403, 429 : il lève `Arret(code, erreur)`. Le script s'arrête, sans réessayer.

Un fichier se lit tel quel, pas en JSON : `/documents/fichier/…`, `…/octets`, `…/pieces/<id>`. Pour ceux-là, la même
requête (le même `OUVREUR`), et `r.read()` gardé en octets.

## 2. Lire sans rien marquer

```python
from eg import eg

code, etat = eg("GET", "/qr/api/etat")                        # ne marque rien
nouvelles = [q["id"] for q in etat["questionnaires"]
             if q["origine"] == "site" and q["vu"] is None]    # le « Nouveau » de la page
code, fiche = eg("GET", "/qr/api/questionnaires/%d?lecture=1" % qid)   # TOUJOURS ?lecture=1
```

- `etat` : `questionnaires`, `soumissions`, `representants`, `nouveaux` (le compte des « Nouveau »). Chaque carte :
  `id`, `client`, `statut`, `origine`, `vu`, `crm`, `pieces`, `sousTaches`…
- `?corbeille=1` ne rend QUE la corbeille. `GET /qr/api/questionnaires` n'est pas une liste (404) : la liste des cartes,
  c'est `etat`.
- La fiche : `{questionnaire, sections, pieces}` ; chaque question, `{id, question, reponse, valeur}`.
- ⚠️ Sans `?lecture=1`, la fiche est marquée vue (`vu`) : son « Nouveau » s'efface pour tout le bureau.
- Ne marquent rien : `GET /qr/api/nouveaux`, les sous-tâches, `GET /qr/api/taches`.

## 3. Écrire avec `rev`

Une écriture part de la révision LUE. Sur un 409, on relit et on décide de nouveau : jamais renvoyer à l'aveugle.

```python
def changer_sous_tache(n, champs, auteur):
    """Change les champs nommés, à la révision lue. Sur un 409 : relit, et ne renvoie que si personne n'a touché ces
    champs entre-temps ; sinon, rend le 409 (une personne décide)."""
    code, r = eg("GET", "/qr/api/sous-taches/%d" % n)
    if code != 200:
        return code, r
    lue = r["sousTache"]
    code, r = eg("PATCH", "/qr/api/sous-taches/%d" % n, dict(champs, rev=lue["rev"], auteur=auteur))
    if code == 409:
        neuve = r["sousTache"]                          # le 409 rend la sous-tâche telle qu'elle est
        if any(neuve.get(k) != lue.get(k) for k in champs):
            return code, r                              # quelqu'un a changé les mêmes champs : ne pas écraser
        code, r = eg("PATCH", "/qr/api/sous-taches/%d" % n, dict(champs, rev=neuve["rev"], auteur=auteur))
    return code, r


def regler_a_placer(id_, fait, qui):
    """Coche (ou rouvre) un « à placer » du calendrier, à la révision lue."""
    code, r = eg("GET", "/api/calendrier/aplacer/" + id_)
    if code != 200:
        return code, r                                  # 404 : {erreur: « À placer » introuvable…}
    code, r = eg("PATCH", "/api/calendrier/aplacer/" + id_, {"rev": r["rev"], "fait": fait, "qui": qui})
    return code, r      # 200 {rev, aplacer, deja?} ; 409 {rev} seulement : relire et décider de nouveau
```

- Le 409 d'une sous-tâche : `{erreur, sousTache}`, la sous-tâche telle qu'elle est.
- Le 409 d'un « à placer » : `{rev}` seulement. Relire l'élément, puis décider.
- `deja: true` : l'« à placer » l'était déjà ; rien n'est écrit, même sur une révision dépassée.

## 4. Le CRM

`PUT /qr/api/questionnaires/<id>/crm`. Seuls les champs que l'envoi NOMME s'écrivent, sur la carte relue : un envoi
`{note}` ne remet pas une étape lue avant. Un nom de champ inconnu (`etap` pour `etape`) est refusé (400 : le message
nomme la clé et les clés admises) ; la recette le refuse déjà avant l'envoi.

```python
CHAMPS_CRM = {"priorite", "etape", "note", "rappel", "montant", "dossier", "representant", "rang"}


def tenir_la_carte(qid, auteur=None, **champs):
    """PUT …/crm : seuls les champs nommés s'écrivent. Un nom mal écrit est refusé ici, avant l'envoi."""
    inconnus = set(champs) - CHAMPS_CRM
    if inconnus:
        raise ValueError("champ inconnu du CRM : " + ", ".join(sorted(inconnus)))
    if auteur:
        champs["auteur"] = auteur        # le nom des sous-tâches par défaut ajoutées au passage aux Projets
    return eg("PUT", "/qr/api/questionnaires/%d/crm" % qid, champs)


code, r = tenir_la_carte(qid, note="AAAA-MM-JJ : rencontre au terrain")
code, r = tenir_la_carte(qid, etape="signe", auteur="Clara")     # r["sousTachesDefaut"] : {ajoutees, deja}
```

| Champ | Valeurs |
|---|---|
| `etape` | Ventes : `nouveau`, `a_rappeler`, `rencontre`, `estimation`, `soumission`, `perdu` ; Projets : `signe`, `permis`, `preparation`, `construction`, `livraison` (« Comptabilité »), `garantie`, `ferme` (« Archive ») |
| `priorite` | `A`, `B`, `C`, `evaluer` ; `auto`, `null` ou `""` : le calcul |
| `note` | 2 000 caractères au plus ; `null` la vide |
| `rappel` | `AAAA-MM-JJ` ; `null` ou `""` l'efface |
| `montant` | en dollars, `1234.5` ou `"1 234,50"` ; rendu en texte (`"1234.5"`) |
| `representant` | un nom de `representants` (`GET /qr/api/etat`), sans casse ni accents ; `null` : « À attribuer » |
| `dossier` | `"101"` ; `""` l'efface. Eve seule (la règle d'équipe ; le serveur ne la vérifie pas) |
| `rang` | l'ordre de la carte dans sa colonne ; une colonne entière : `PUT /qr/api/crm/ordre {etape, ids}` (Carte de la base, § 2 bis) |

- La réponse : `{crm, sousTachesDefaut?}` ; `crm` porte les traces `dossierPose` et `representantPose` (`par` :
  « Adjointe » au jeton).
- Le passage des Ventes aux Projets (`signe` à `garantie`) ajoute les sous-tâches par défaut des Projets, au nom
  d'`auteur` (sans lui, « Adjointe ») ; jamais à `perdu` ni à `ferme`. La réponse le dit : `{ajoutees, deja}`.
- Les refus : 400 `{erreur, champ}` (et `personnes` pour un représentant hors du bureau) ; 404, la carte absente ou à
  la corbeille ; 409 `champ: "dossier"`, un NNN déjà à une autre carte (`carte`) ou pas encore pris (il se réserve
  d'abord, § 9).
- Rattacher une soumission : `PUT …/<id>/soumission {"soumission": N}` (`null` détache).

## 5. Les sous-tâches

La règle d'équipe (le serveur ne la vérifie pas) : au jeton, seule l'Eve du poste affecte une sous-tâche à quelqu'un
du bureau. Les autres la lui demandent au fil : la carte, le titre, la personne, l'échéance. Une sous-tâche sans
personne reste libre à toutes.

### 5.1 Créer

```python
code, r = eg("POST", "/qr/api/questionnaires/%d/sous-taches" % qid,
             {"titre": "Demander le permis", "priorite": "importante", "echeance": "AAAA-MM-JJ", "auteur": "Clara"})
```

- 201 `{sousTache}`. 200 `{sousTache, deja: true}` : le même titre est déjà ouvert sur la carte (au jeton, aux espaces
  près ; ni à la corbeille ni terminée). Rien de créé.
- `auteur` est obligatoire au jeton (400 `champ: "auteur"`) ; 80 caractères au plus.
- Sans `compartiment`, l'étape actuelle de la carte. La source : `creeSource: "jeton"`.
- Les champs : `titre`, `etat`, `priorite`, `debut`, `echeance`, `notes`, `ordre`, `affectes` (le bureau seulement),
  `liste`, `etiquettes`, `compartiment`, `surCarte`, `section`, `repetition` ; leurs valeurs et leurs bornes : Carte de
  la base, § 2 bis.
- Un champ inconnu : 400. `affectes` hors du bureau : 400, avec `personnes`. Un nom du bureau écrit autrement revient
  avec son orthographe.

### 5.2 Modifier, terminer, la liste de contrôle, les étiquettes

Toujours par `changer_sous_tache` (§ 3) :

```python
changer_sous_tache(n, {"etat": "terminee"}, "Clara")       # termineePar, termineeSource « jeton »
changer_sous_tache(n, {"liste": [{"texte": "Formulaire"}, {"texte": "Plan d'implantation"}]}, "Clara")
changer_sous_tache(n, {"etiquettes": ["e1"], "surCarte": True, "compartiment": "permis"}, "Clara")


def cocher_etape(n, texte, auteur):
    """Coche une étape de la liste de contrôle : la liste se renvoie ENTIÈRE, chaque étape avec son id."""
    code, r = eg("GET", "/qr/api/sous-taches/%d" % n)
    liste = [dict(p, fait=True) if p["texte"] == texte else p for p in r["sousTache"]["liste"]]
    return changer_sous_tache(n, {"liste": liste}, auteur)
```

- `rev` est requis (400 `champ: "rev"`). Un champ absent ne change pas ; `null` ou le vide vident une date, les notes,
  `affectes`.
- `liste` : 20 étapes au plus, `{id?, texte, fait?}`, 255 caractères. Une étape neuve reçoit son `id`, qu'elle garde.
- `etiquettes` : de `e1` à `e6`, chacune une fois, gardées dans l'ordre des codes. Leurs noms (40 caractères) :
  `PUT /qr/api/reglages {"etiquettes": {"e1": "Permis"}}` ; seuls les codes envoyés changent.
- `compartiment` : un code d'étape du CRM (§ 4). `surCarte` : vrai ou faux.
- Rien à changer : 200 `inchange: true`. Une sous-tâche à la corbeille, ou sa carte : 404.

### 5.3 La corbeille

```python
eg("POST", "/qr/api/sous-taches/%d/supprimer" % n, {"auteur": "Clara"})    # {rev?, auteur}
eg("POST", "/qr/api/sous-taches/%d/restaurer" % n, {"auteur": "Clara"})
```

Rien ne s'efface : `supprime`, `supprimePar`, `supprimeSource`. Déjà là : 200 `inchange`. Une `rev` dépassée : 409.

### 5.4 Les sous-tâches par défaut

```python
code, r = eg("POST", "/qr/api/questionnaires/%d/sous-taches/defaut" % qid, {"auteur": "Eve"})
# {crees, deja, cote, sousTaches} ; cote : "ventes", "projets", ou None à Perdu et à l'Archive (rien d'ajouté)
code, r = eg("POST", "/qr/api/questionnaires/%d/sous-taches/defaut" % qid, {"auteur": "Eve", "ids": [ident]})
# seulement ces éléments du modèle, même sur une carte de l'autre côté ; un id inconnu : 400
code, r = eg("GET", "/qr/api/reglages")
liste = r["reglages"]["sousTachesDefaut"]       # [{id, titre, compartiment, points}] ; sousTachesDefautDepart : vrai
```

- Ce qui manque à la carte, du côté de son étape ; un élément déjà porté (son id, ou son titre sans casse, accents ni
  espaces doubles), corbeille comprise, ne revient jamais. Rejouer n'ajoute rien. `auteur` est obligatoire au jeton.
- Une carte créée (au jeton aussi, `crm_creer.py` compris) reçoit d'elle-même les éléments des Ventes : au nom
  d'`auteur` s'il est dans l'envoi, sinon « Adjointe ». La réponse le dit (`sousTachesDefaut`). Les sous-tâches par
  défaut portent `defaut` (l'id de l'élément) et `creeSource: "defaut-jeton"`.
- La liste se change dans « Mon entreprise » → « Votre site web et le CRM » : un choix du Répondant. Au jeton, sur sa
  décision : `PUT /qr/api/reglages {"sousTachesDefaut": [...]}`, la liste ENTIÈRE, chaque élément avec son `id`
  (60 éléments au plus ; un compartiment des Ventes ou des Projets ; `null` : la liste de départ). Sans `rev` : relire
  juste avant. L'envoi entier : 4 Mo au plus (413 au-delà).
- Les cases d'un élément : `points`, une liste de TEXTES (jamais d'objets), de 0 à 20 cases d'une ligne, de 1 à
  255 caractères chacune. `[]` ou `null` les retire ; **`points` ABSENT garde les cases de l'élément** (retrouvé par son
  `id`) : un script qui ne renvoie que `{id, titre, compartiment}` ne les efface pas. Un élément neuf, sans `id`, reçoit
  un `id` neuf et seulement les cases envoyées. Une faute : 400, `champ: "sousTachesDefaut"`, qui nomme l'élément et la
  case ; rien n'est écrit. Une sous-tâche créée d'un élément reçoit ses cases (sa `liste`), décochées ; une case
  ajoutée plus tard à l'élément n'arrive pas sur une carte qui a déjà la sous-tâche.

### 5.5 Lire

- La carte : `GET /qr/api/questionnaires/<id>/sous-taches[?corbeille=1]` → `{sousTaches, aLaCorbeille, aujourdhui,
  defautCote, defautManquants}`.
- Une personne : `GET /qr/api/sous-taches?pour=<nom, encodé pour l'adresse>&ouvertes=1` ; tout le bureau :
  `?affectees=1`. Chacune porte `carte {id, client, dossier}`. Ni l'un ni l'autre : 400.

### 5.6 Le suivi de construction (au CRM)

Une sous-tâche par section de main-d'œuvre du chantier de la carte (« 3.NN — <nom de la section> », au compartiment
« En construction »), ses sous-sections en cases ; les heures LUES au Bon de travail, jamais tapées ni copiées. La
Clara qui tient le dossier, seule.

```python
# Les heures, en lecture (rien d'écrit) : GET …/<id>/construction — jamais …/sous-taches/construction, qui n'a que le
# POST (un GET y reçoit 404).
code, r = eg("GET", "/qr/api/questionnaires/%d/construction" % qid)
# {carte, dossier, chantier: {id, nom, source, soumission} ou None, sections: [{code, titre, heures,
#  sous: [{code, nom, heures}]}], hors: {heures, lignes}, total, aVerifier}
# chaque heures : {normales, extra, total} (les normales SANS l'extra), ou None sans aucune heure

# Les sous-tâches qui manquent (rejouer n'ajoute rien ; rien n'est retiré, ni un état ni une case ne changent) :
code, r = eg("POST", "/qr/api/questionnaires/%d/sous-taches/construction" % qid, {"auteur": "Clara"})
# {carte, dossier, chantier, sections, crees, completees, casesAjoutees, deja, aLaCorbeille, sansPlace, sousTaches}

# L'état d'une section (En attente, En cours, Terminé) : comme toute sous-tâche (§ 5.2).
changer_sous_tache(n, {"etat": "en_cours"}, "Clara")       # non_demarree, en_cours ou terminee
```

- Le chantier de la carte se trouve au Bon de travail par sa soumission convertie, sinon par son NNN. Une carte sans
  chantier (pas de NNN, aucun chantier, plusieurs) : la lecture rend 200, `chantier: None`, avec `erreur` et `raison`
  (et `chantiers` s'il y en a plusieurs) ; la création, 422 et sa `raison`.
- La carte absente : 404 (la lecture lit encore une carte à la corbeille ; la création, non). Les refus de la création :
  400 (un champ inconnu, l'auteur, requis au jeton), 404, 413, 415, 422, 503.
- La route reconnaît une section par le CHAMP `section` (le code : « 3.NN »), jamais par le titre : une section sans
  heures créée à la main (§ 5.1) porte ce champ — `{"titre": "3.NN — <nom>", "compartiment": "construction",
  "section": "3.NN", "auteur": …}` — ; sinon, le jour où des heures y arrivent, la route en créerait un double. Une
  sous-tâche déjà créée sans lui se corrige par un `PATCH` (`{"section": "3.NN"}`). Deux pour la même section : la route
  complète la « principale » (la première pas terminée, par son rang).
- Une section dont la sous-tâche est à la corbeille ne revient pas. Aucun nom d'employé nulle part : des sommes
  seulement (tous les employés, toutes les semaines).

## 6. « Ma journée » : lire seulement

Seule Eve pose les tâches des humains (l'Eve de chaque poste). Les autres lui passent la question au fil.

```python
code, r = eg("GET", "/qr/api/taches?attente=1")      # répondues par leur personne : à l'équipe d'y revenir
for t in r["taches"]:
    print(t["id"], t["etat"], t["echeance"], len(t["reponses"]), t["attente"])
```

- La réponse : `{aujourdhui, taches, tronquee}` ; 1 000 tâches au plus.
- Les filtres, qui s'ajoutent : `pour`, `relais`, `qui` (pour OU relais), `etat` (`a_faire,bloquee,fait`), `projet`
  (NNN), `avant` et `fait_depuis` (`AAAA-MM-JJ`), `repondues_depuis`, `attente` (`1` ou `0`), `plus_tard` (`1` ou `0`),
  `corbeille=1`.
- Un filtre illisible : 400 et son nom (`champ`).
- Les sous-tâches de « Ma journée » : `GET /qr/api/sous-taches?affectees=1` (§ 5.5).
- Répondre sous une tâche, la reporter, ses trois choix : Carte de la base, § 2 bis ; le script : § 12.

## 7. Le calendrier : les « à placer »

- `GET /api/calendrier/aplacer` → `{rev, aplacer}`. Chaque élément : `id` (`pN`, stable), `quoi`, `lieu`, `pri`, `sous`,
  `fait`, et sa trace s'il est fait.
- `GET /api/calendrier/aplacer/<id>` → `{rev, aplacer}`.
- Cocher : `regler_a_placer(id_, True, "Clara")` (§ 3). `qui` : 60 caractères au plus ; sans lui, « Équipe IA ».
- La trace, posée par le serveur : `fait_par` (le `qui`), `fait_source` (« jeton »), `fait_le`. Une trace envoyée ne
  compte pas. Rouvert (`fait: false`), la trace part.
- Les refus : 400 et 404 en texte (le socle les rend `{erreur}`) ; 409 `{rev}`.
- Une date confirmée se pose par le document du calendrier : `calendrier_en_ligne.py` (`Le calendrier.md`).

## 8. Le Bon de travail : un lot

`POST /api/changes`. Exemple : renommer une section ajoutée, sans toucher à son id, à son code ni aux heures.

```python
import secrets


def renommer_section(sid, code_section, ancien, nouveau, ecrire=False):
    code, d = eg("GET", "/api/doc")
    secs = [s for s in d["doc"].get("sectionsAjoutees", []) if s.get("id") == sid]
    if len(secs) != 1 or secs[0].get("nom") != ancien or secs[0].get("code") != code_section:
        return 0, {"erreur": "la section n'est pas dans l'état attendu : rien d'envoyé"}
    envoi = {"id": d["id"], "base": d["rev"],
             "lots": [{"lot": "renommer-" + secrets.token_hex(8),
                       "changes": [{"t": "section", "id": sid, "code": code_section, "nom": nouveau}]}]}
    if not ecrire:
        return 0, {"envoi": envoi}                      # la simulation
    eg("POST", "/api/changes", envoi)                   # toujours 200 : un changement fautif est sauté sans un mot
    code, d = eg("GET", "/api/doc")                     # donc relire
    apres = [s for s in d["doc"]["sectionsAjoutees"] if s.get("id") == sid]
    return (200 if apres and apres[0].get("nom") == nouveau else 0), {"section": apres}
```

- ⚠️ La forme est `{lots: [{lot, changes}]}`. Un `lot` posé à côté de `changes` est ignoré. L'id du lot : 8 à 64
  lettres, chiffres ou « - ». Le même lot rejoué n'a aucun effet.
- ⚠️ La réponse est toujours 200 : un changement fautif (un id, un code, un nom vide) ou inconnu est sauté sans un mot.
  Relire.
- ⚠️ Un id de section inconnu AJOUTE une section. Une section appartient au chantier où elle naît : la créer TOUJOURS
  avec son chantier, `{"t": "section", "id": …, "code": …, "nom": …, "ch": <l'id du chantier>}`, le code étant le
  premier `3.00.NN` libre sur CE chantier. Sans `ch`, elle se montrerait partout jusqu'à son rattachement (Carte de la
  base, § 7).
- **Rattacher une section sans chantier** (`section-ch`, une fois ; un `ch` posé ne change jamais) : `{"t":
  "section-ch", "id": …, "code": …, "nom": …, "ch": <l'id du chantier>}`, **sans `emp`** (sinon une section commune
  deviendrait celle d'un seul employé). Relire : `ch` posé ; les heures ne bougent pas (elles se lisent par l'id de la
  section).
- Une section de la liste du logiciel, à un chantier venu d'une soumission : `POST /api/chantiers/<id>/sections`
  `{ajouter: <code>, auteur}` (Carte de la base, § 2 bis), pas un lot.
- `GET /api/doc` est lourd : le lire dans un script, sans l'afficher.

## 9. Le numéro de dossier

```python
code, r = eg("GET", "/soumission/api/dossiers/prochain")      # {"numero": "101"} : rien n'est réservé
```

- ⚠️ Réserver un numéro le BRÛLE à jamais, même à la corbeille. Jamais pour essayer.
- Réserver, quand un dossier neuf est décidé : `nouveau_projet.py creer "<client>" --reserver [--carte N]`. Il réserve
  aussitôt : il n'a pas de simulation. La route : `POST /soumission/api/dossiers/reserver` `{pour, questionnaire?}` →
  201 `{numero}` ; une carte qui a déjà le sien : 200, le sien.
- Plus de numéro libre sous 900 : 409.
- `GET /soumission/api/dossiers` → `{prochain, reserves}`.

## 10. Le Bilan de la journée

Au jeton seulement : l'Eve de chaque poste. Une session de la page reçoit 403.

```python
code, r = eg("POST", "/qr/api/bilans",
             {"poste": "<clé du poste>", "texte": "…", "auteur": "Eve"})   # date : aujourd'hui par défaut
```

- 201 `{bilan}`. La même entrée (le jour, le poste, l'auteur, le texte) : 200 `deja`, rien d'écrit.
- `poste` : la clé d'un poste que le logiciel connaît (400 sinon, avec la liste `postes`). `texte` : 1 à
  10 000 caractères, les lignes gardées. `auteur` : requis, 80 caractères. `date` : un jour passé est permis, un jour à
  venir refusé.
- Au-delà de 32 Ko : 413.
- Lire : `GET /qr/api/bilans?depuis=AAAA-MM-JJ` (sans lui, les 7 derniers jours).

## 10 bis. Le partage d'un fichier des Documents (un lien pour un fournisseur)

Un lien ouvre UN fichier des Documents, sans connexion, de 1 à 90 jours.

- Les liens actifs d'un document : `eg("GET", f"/documents/api/documents/{doc}/partages")` → `{partages: [{id, cree,
  creePar, expire, jours, ouvertures, derniere, fin, finRaison, finPar}]}`. Jamais le jeton du lien.
- Créer : `eg("POST", f"/documents/api/documents/{doc}/partages", {"jours": 14, "auteur": "Eve (<poste>)"})` → 201
  `{partage, lien}`. `lien` (`/partage/<jeton>`) ne sort QUE cette fois-là : le donner aussitôt au fournisseur, ne
  l'écrire ni au journal ni dans un fichier.
- Retirer : `eg("POST", f"/documents/api/partages/{id_lien}/retirer", {"auteur": "Eve (<poste>)"})` → 200
  `{partage}`, `finPar` le dit ; déjà retiré : tel quel ; inconnu : 404.
- `auteur` : requis au jeton pour créer et pour retirer (une ligne, de 1 à 80 caractères), sinon 400. `creePar` et
  `finPar` le gardent. Le `doc` vient de `GET /documents/api/etat`.
- Les bornes : 20 liens actifs par document (409 au-delà) ; `jours` de 1 à 90 (400).
- Un lien meurt seul quand son fichier est retiré, mis à la corbeille (même remis ensuite) ou changé. **Une révision
  neuve ajoutée à part est un document neuf** : le lien de l'ancienne vit tant qu'elle reste dans la liste ; retirer
  l'ancienne à l'ajout de la nouvelle (la dernière seule) coupe son lien. « Remplacer par la révision suivante »
  (§ 10 ter) garde le lien, qui montre alors la nouvelle.
- **Les règles d'usage** : un lien seulement pour un fournisseur nommé, `jours` toujours donné (14 par défaut, 30 au
  plus sauf demande), noté au journal des gestes ; jamais pour un document de prix, ni pour un plan « pour
  approbation ».
- **En cas de fuite du jeton** : le révoquer, puis couper aussi les liens qu'il a créés. Un lien créé au jeton reste
  valide après la révocation du jeton. La liste de chaque document les nomme par leur `auteur` (`creePar`) ; on les
  retire à la page des Documents, ou au nouveau jeton.

## 10 ter. « Partager le chantier » et « Remplacer par la révision suivante »

Un lien ouvre, sans connexion, de 1 à 90 jours, la liste des documents choisis d'un chantier : chacun à sa dernière
révision (un document remplacé se montre à sa suivante ; un retiré, grisé, « ne plus s'en servir »), à voir ou à
télécharger, et « Tout télécharger ». La liste est celle du jour : un document ajouté plus tard n'y entre pas.

- **Les liens actifs d'un chantier** : `eg("GET", f"/documents/api/partages-chantier?chantier={ch}")` → `{partages:
  [{id, destinataire, documents, remplaces, cree, creePar, expire, ouvertures, derniere, …}]}`. Jamais le jeton du lien.
- **Créer** : `eg("POST", "/documents/api/partages-chantier", {"chantier": ch, "documents": [doc, …], "destinataire":
  "<fournisseur>, <personne>", "jours": 14, "auteur": "Eve (<poste>)"})` → 201 `{partage, lien}`. `lien`
  (`/partage/<jeton>`) ne sort QUE cette fois-là : le donner aussitôt, ne l'écrire ni au journal ni dans un fichier.
  300 documents au plus, chacun dans la liste du chantier (409 sinon) ; le chantier au Bon de travail (404 sinon) ;
  20 liens actifs par chantier.
- **Retirer** : `eg("POST", f"/documents/api/partages-chantier/{id_lien}/retirer", {"auteur": "Eve (<poste>)"})` →
  200 `{partage}` (`finPar` le dit) ; déjà fini : tel quel ; inconnu : 404.
- **« Remplacer par la révision suivante »** : `POST /documents/api/documents/<id>/remplacer?nom=…&fichier=…&auteur=…`
  — le FICHIER EN CORPS, comme un envoi ; l'`auteur` DANS L'ADRESSE (400 sans lui, avant de lire le fichier). 201
  `{document, remplace, remis?}`. 409 : les mêmes octets que l'ancien ; un fichier déjà dans ce chantier ; une ancienne
  révision dont la suivante est listée ; une révision remplacée hors d'un retour à elle (elle se remet par sa route,
  ci-dessous).
- **« Annuler » un remplacement** : `POST /documents/api/documents/<nouveau>/annuler-remplacement` `{auteur}` → 200
  `{document, retire}` — l'ancienne remise, la nouvelle retirée « remplacée par » elle. 409 si le remplacement n'a pas
  ajouté une révision NEUVE : un retour à une révision d'avant ne s'annule pas, il se refait.
- **Remettre une révision REMPLACÉE** (au bureau) : d'abord `POST
  /documents/api/documents/<id>/remettre-remplacee?essai=1` `{auteur}` → 200 `{document, liens, regle, essai: true}`
  (`liens` : les destinataires des liens actifs qui la montreront ; rien ne change), puis la même sans `?essai=1`. Un
  seul paramètre, `essai=1` (400 sinon) ; 409 si une révision de sa chaîne est encore listée ; 404 passé 24 heures. La
  remise se trace (`pl_remises`).
- **Les règles d'usage** : celles du § 10 bis ; jamais un document de prix (une soumission, une facture), ni un plan
  « pour approbation », ni un préliminaire non validé. **En cas de fuite du jeton** : comme au § 10 bis.

## 10 quater. Les emplacements mécaniques d'une carte du CRM (l'étape « Préparation »)

Là où le logiciel offre ce bloc à l'entreprise. Pour chaque carte des Projets (de « Contrat signé » à « En
construction »), 13 éléments : l'emplacement et son renvoi au plan (Clara), la confirmation ÉCRITE du fournisseur de
service (Eve), la vérification au chantier (le Responsable de chantier), puis « Vérifié avant la coulée » (le Répondant,
ou la personne du rôle, à la page seulement). Les traces sont posées par le serveur ; au jeton, `auteur` est requis.

- **Lire le bloc** (à toute étape de la carte) : `eg("GET", f"/qr/api/questionnaires/{carte}/emplacements")` →
  `{emplacements: {rev, elements: [{code, nom, etat, emplacement, renvoi, revision_plan, place, confirme, verifie,
  sans_objet, historique}], faits, total, coulee, pret_pour_la_coulee, historique_coulee}}`. `etat` : `a_placer`,
  `place`, `confirme`, `verifie`, `sans_objet`. Les codes (ils ne changent jamais) : `fosse_septique`,
  `pompe_sanitaire`, `bassin_puisard`, `entree_eau`, `drain`, `reservoir_eau_chaude`, `adoucisseur`, `echangeur_air`,
  `drain_fondation`, `pluvial`, `drain_garage`, `puits`, `sortie_radon`. « Prêt pour la coulée » attend les 13.
- **Écrire** : seulement quand la carte est aux Projets, de « Contrat signé » à « En construction » (ailleurs : 422,
  `motif: "etape"`). Le geste s'écrit TEL QUEL (`"ecrire"`, sans espace : sinon 400), et chaque geste n'admet que SES
  champs, plus `rev`, `geste` et `auteur` (un autre champ : 400).
- **Placer** (Clara, d'après le plan mécanique et de plomberie) : `eg("PATCH",
  f"/qr/api/questionnaires/{carte}/emplacements/fosse_septique", {"rev": rev, "geste": "ecrire", "emplacement": "coin
  arrière gauche, à 10 m de la fondation", "renvoi": "plan mécanique, p. 2", "revision_plan": "rév. B", "auteur":
  "Clara (<poste>)"})`. Sans plan mécanique : le plan de référence (sa feuille) ou la pièce d'un fournisseur, dans
  `renvoi`. Un placement récrit garde l'ancien, et sa trace, à `historique`.
- **Confirmer par écrit** (Eve), sur un élément « Placé » — les champs `fournisseur`, `source` (`courriel`, `plan` ou
  `autre`), `reference`, `piece` : un PDF joint à la fiche du client PAR L'ENTREPRISE (son `id` ; tant qu'une
  confirmation la cite, elle ne se retire plus de la fiche : 409), ou le chemin du PDF ou du `.msg` rangé au dossier du
  client, sous la forme que le logiciel accepte (sans « .. »). Le courriel est vérifié OK selon la règle 6 avant ;
  jamais un lien. **Un appel seul est refusé** (422 : « un appel seul ne vaut pas une confirmation écrite ») ; une photo
  ou une pièce jointe par le client, une pièce d'une autre carte, un lien (même au milieu de la référence) : 422.
- **Sans objet** (la raison et sa source, jamais la seule absence au plan) : `{"geste": "sans_objet", "raison": "le
  réseau de la ville", "source_raison": "ville"}` — `ville`, `client`, `fournisseur` ou `professionnel`. `rouvrir` le
  retire.
- **Vérifié au chantier** (`verifier`) et la vérification avant la coulée : refusés au jeton (403), le geste d'une
  personne, à la page.
- **Ce qui tombe tout seul** : un emplacement ou une révision du plan changés font tomber la confirmation et la
  vérification au chantier, gardées EN ENTIER à `historique` ; toute écriture qui change quelque chose fait tomber
  « Vérifié avant la coulée », gardée à `historique_coulee`. Rien ne s'efface.
- **Les refus** : 409 `{rev}` (relire, puis refaire) ; 400 (un geste mal écrit, un champ d'un autre geste ou inconnu,
  `rev` ou `auteur` manquants, un texte trop long : 255 caractères pour `emplacement`, `renvoi`, `reference`, `piece`
  et `raison`, 120 pour `revision_plan` et `fournisseur`, 20 pour `source` et `source_raison`) ; 404 (une carte à la
  corbeille, un code hors de la liste) ; 422 (une règle, son champ dit ; un historique plein, 30 entrées : rien d'écrit,
  à signaler au soutien d'Entrepreneur Général par le Répondant).

## 11. Les refus

| Code | Ce que c'est | Quoi faire |
|---|---|---|
| 400 | l'envoi : un champ en faute (`champ`), inconnu, mal formé ; un `auteur` qui manque | corriger le champ nommé ; ne pas renvoyer tel quel |
| 401 | le jeton inconnu ou révoqué (`Arret`) | s'arrêter et le dire à Eve : 20 jetons refusés en 15 minutes bloquent l'adresse du bureau (429) ; `python scripts/acces_base.py --verifier` |
| 403 | une page HTML, le compte, la consultation seulement (abonnement), un geste réservé à une personne du bureau (la réponse d'une autre, l'adoption des Extras, une vérification au chantier) | s'arrêter : le jeton n'y a pas droit |
| 404 | une route, une carte, une sous-tâche, un « à placer » inconnu, ou à la corbeille | relire l'id (`GET /qr/api/etat`, la liste) |
| 405 | une méthode que la route n'a pas (`GET /demandes/api/demandes`) | prendre la bonne méthode ; l'en-tête `Allow` la dit |
| 409 | une révision dépassée (`rev`), un NNN déjà pris, un doublon (un fichier déjà là, une pièce prise) | relire, décider de nouveau (§ 3) ; jamais écraser |
| 413 | l'envoi trop gros : 8 Ko pour le CRM, 16 Ko pour les tâches, 32 Ko pour le Bilan, 256 Ko pour les sous-tâches, 4 Mo pour les réglages du module Q&R, 8 Mo pour le Bon de travail, le calendrier et le calcul d'une soumission ; tout corps de plus de 64 niveaux ou de 500 000 unités ; l'espace de 1 Go plein (`motif: "espace"`) | couper l'envoi ; l'espace, avec le Répondant |
| 415 | pas de `Content-Type: application/json`, ou un type de fichier refusé | passer par le socle ; un fichier permis |
| 422 | une règle du module : un lieu inconnu ou un jour chômé au calendrier, une carte hors de son étape, un chantier qui manque | changer la date, le lieu ou l'étape ; lire `raison` |
| 423 | une soumission figée : en attente de signature, ou acceptée | ne rien forcer ; c'est un avenant, à la personne qui mène le dossier |
| 429 | trop d'essais de cette adresse (`Arret`) ; aucun `Retry-After` | attendre 15 minutes, puis un seul essai |
| 503 | « L'espace de votre entreprise démarre » (`Retry-After: 5` ; un navigateur voit « Votre espace se prépare… ») ; un module momentanément indisponible | le socle réessaie trois fois ; ensuite, plus tard |

- Un refus d'avance (401, 403, 404, 405, 413…) arrive entier, avec sa raison : le lire avant de conclure à une panne.
- Le pare-feu placé devant le serveur peut répondre 403 « Blocked » à un texte qui ressemble à une commande (Carte de
  la base, § 7) : ce n'est pas EG.

## 12. Les scripts qui font déjà le geste

| Geste | Utiliser |
|---|---|
| Répondre sous une tâche, suivre les réponses | `reponses_taches.py voir [--depuis …]`, `suivre`, `ecrire N --texte "…" [--ecrire]` |
| La conversation avec Eve | `conversation.py voir`, `repondre --texte "…" [--joindre F]`, `piece`, `classee`, `archiver`, `ramener`, `suivre`, `fermer` |
| Créer des cartes du CRM | `crm_creer.py <cartes.json> [--ecrire]` |
| Joindre un plan à une carte | `crm_plan.py <plans.json> [--ecrire]` |
| La carte « chantiers » du tableau de bord | `Equipe_IA\Clara\scripts\carte_chantiers.py lire`, `ecrire [--ecrire]` (la Clara du poste qui mène) |
| Le Résumé d'un dossier | `Equipe_IA\Clara\scripts\resume_projet.py` (la Clara qui tient le dossier) |
| Le calendrier entier (une date confirmée, un échéancier) | `calendrier_en_ligne.py lire --json F`, puis `ecrire F [--ecrire]` |
| Les Documents d'un chantier | `documents_base.py etat`, `ajouter`, `retirer`, `remettre`, `renommer` |
| Le dépôt de fichiers chez nous | `depots_base.py voir`, `sortir`, `classer`, `refuser`, `rendre`, `liens`, `lien`, `couper` |
| Les pièces des employés au Bon de travail | `pieces_bt.py voir`, `sortir`, `classee`, `repondre`, `rendre` |
| Les descriptions d'extra du Bon de travail (les matériaux), en lecture | `extras_materiaux.py [--tout] [--depuis …] [--marquer]` |
| Un dossier neuf et son NNN | `nouveau_projet.py creer "<client>" --numero NNN`, ou `--reserver [--carte N]` ; `dossiers_auto.py voir` |
| Demandes de prix, fournisseurs, soumissions | `demandes_base.py`, `fournisseurs_base.py`, `soumission_base.py` |
| Factures reçues, factures clients (Éric) | `compta_base.py`, `revenus_base.py` |
| Le registre des Extras d'un chantier (postes, questions, références, documents, lignes, analyses) | `Equipe_IA\Clara\scripts\extras_base.py` : `chantiers`, `voir NNN`, `fiche` (lecture, pour toutes) ; `modifier`, `ajouter` (Éric seul, simulation puis `--ecrire`) |
| Les questions entre postes | `entre_postes.py` (`moi`, `demander`, `voir`, `lire`, `repondre`, `refuser`, `annuler`, `veille`, `tables`) |
| Les courriels des dossiers dans la base (facultatif) | `courriels_base.py voir`, `envoyer [--ecrire]`, `tables` |
| Le point du matin (CRM, tâches en attente) | `compte_rendu.py --point` |

Tous dans `Equipe_IA\scripts\`, sauf ceux de `Equipe_IA\Clara\scripts\`. Ceux qui écrivent simulent sans `--ecrire`,
sauf `nouveau_projet.py creer`, qui crée le dossier aussitôt (et, avec `--reserver`, brûle un numéro).
