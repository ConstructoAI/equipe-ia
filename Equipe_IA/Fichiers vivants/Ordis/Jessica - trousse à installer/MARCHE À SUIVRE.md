> Trousse Équipe IA — gracieuseté de Sylvain Leduc, Constructo AI.

# Installer Jessica (la Dessinatrice) sur un poste

Une Jessica par poste où son atelier est installé (les sessions du poste : profil de l'entreprise). Le guide de l'équipe
sur chaque poste : `Fichiers vivants\Ordis\Équipe IA sur chaque poste.md`.

## Le principe : la trousse au dossier partagé, l'atelier sur le poste

| Où | Ce qu'on y trouve | Qui l'écrit |
|---|---|---|
| `Equipe_IA\Dessinateur\`, dans le dossier partagé, que OneDrive tient à jour sur chaque poste | La trousse (instructions, standard, boîte à outils, exemples), le lanceur `_Jessica.bat`, les profils (`_ENTREPRISE\JESSICA.md`, pour tous les postes, et `_ENTREPRISE\JESSICA_<clé du poste>.md`, pour un poste qui a le sien) et le dépôt des livraisons (`_Livraisons\`) | La trousse, le lanceur et `JESSICA.md` : la Jessica du poste qui mène (le Serveur local ; sans lui, celle du poste du Répondant), seule. Le profil d'un poste : l'Eve de ce poste, avec sa personne |
| `C:\Dev\Dessinateur\`, l'atelier, hors de OneDrive, sur chaque poste | `CLAUDE.md` (le chemin d'`Equipe_IA` et le profil du poste), `_ENV\` (Python, Chromium, model-viewer), `_PROJETS\` (le travail), `_REFERENCES\` (le Code, s'il est installé), `.claude\` (l'onglet) | L'Eve du poste à l'installation, puis la Jessica du poste |

Claude Code s'ouvre dans l'atelier : aucun `CLAUDE.md`, skill ni serveur MCP du dossier d'Eve ne se charge dans la session
de Jessica. Aucune copie de la trousse à tenir à jour : chaque poste lit la même, et une nouvelle version arrive par
OneDrive, sans rien à installer. `Equipe IA.bat` n'ouvre Jessica que là où l'atelier a son `CLAUDE.md`.

Ce dossier porte cette marche, `CLAUDE_atelier_modele.md` (le modèle du `CLAUDE.md` de l'atelier, étape 2),
`settings_atelier_modele.json` (le modèle de ses réglages, étape 7) et `model-viewer 3.5.0\` (`model-viewer.min.js` et sa
licence Apache 2.0 : Node.js n'est pas nécessaire, étape 4).

## Avant, au oui de la personne du poste

- **Claude Code à jour**, et le dossier partagé synchronisé par OneDrive. Ci-dessous, `<Equipe_IA>` est le chemin complet
  du dossier `Equipe_IA` sur ce poste : la fiche du poste donne la racine du dossier partagé (avec le lecteur court du
  profil, `lecteur_partage`, facultatif : `<lettre>:\Equipe_IA`).
- **Python 3.13**, de python.org ; pas l'alias de la boutique Microsoft, dont le `python.exe` ouvre la boutique (standard,
  section 10). Le `python` du poste est celui des outils d'Eve et ne change jamais : s'il n'est pas un 3.13, Python 3.13
  s'installe à côté, sans toucher au PATH, et l'étape 4 passe par `py -3.13`.
- **Environ 1,5 Go** libres sur `C:` (l'environnement, environ 1,2 Go ; le Code, environ 20 Mo).

## L'installation, par l'Eve du poste

1. **L'atelier** : créer `C:\Dev\Dessinateur\`, `C:\Dev\Dessinateur\_PROJETS\` et `C:\Dev\Dessinateur\_REFERENCES\`. Rien
   d'autre de la trousse n'y va.
2. **Son `CLAUDE.md`** : copier `CLAUDE_atelier_modele.md` en `C:\Dev\Dessinateur\CLAUDE.md`, y remplacer `<nom du poste>`
   (au profil : « poste du Dirigeant », par exemple) et `<Equipe_IA>`, nommer `JESSICA_<clé du poste>.md` si le poste a son
   profil, puis retirer le commentaire du haut. Sans ce fichier, le lanceur refuse de démarrer, et `Equipe IA.bat`
   n'ouvre pas Jessica.
3. **Le profil du poste, au besoin seulement** : d'office, l'atelier nomme `_ENTREPRISE\JESSICA.md`. Pour un poste qui a
   besoin du sien, copier `JESSICA.md` en `JESSICA_<clé du poste>.md`, dans le même dossier, puis l'ajuster avec la
   personne du poste. Le reste vaut partout (les deux cas où Jessica dessine, « AUCUN SCEAU », ni prix ni envoi, tout ce
   qui va à un humain par l'Eve du poste). À ajuster : l'en-tête (le poste et sa personne) ; la façon dont ce poste porte
   à sa personne une question sous 85 % ; son oui ou son non à la règle des 85 %, daté ; le journal des gestes du poste
   (`journal_autonomie_<clé du poste>.md`, dans sa fin de ligne) ; les dossiers que tient la Clara du poste ; les sessions
   du poste ; ce qui est propre à la personne (la langue de ce qui lui va, par exemple).
4. **L'environnement**, que Jessica fait à sa première séance (ou l'Eve du poste à l'installation), selon le standard,
   section 10. Son chemin ne change jamais : le Mathieu du poste appelle ce Python pour lire les DXF et les .dwg. En
   PowerShell :
   ```powershell
   Set-Location C:\Dev\Dessinateur
   python -m venv _ENV\venv
   .\_ENV\venv\Scripts\python.exe -m pip install -r "<Equipe_IA>\Dessinateur\3_CONNAISSANCES\boite_a_outils\requirements.txt"
   $env:PLAYWRIGHT_BROWSERS_PATH = "C:\Dev\Dessinateur\_ENV\pw"
   .\_ENV\venv\Scripts\python.exe -m playwright install chromium
   ```
   Si le `python` du poste n'est pas un 3.13 : `py -3.13 -m venv _ENV\venv`, à la deuxième ligne. model-viewer :
   copier `model-viewer.min.js` et `LICENSE` de ce dossier dans `C:\Dev\Dessinateur\_ENV\mv\node_modules\@google\model-viewer\dist\`,
   en créant les dossiers. Les variables des scripts (`PYTHONUTF8=1`, `PLAYWRIGHT_BROWSERS_PATH` et `MV`) :
   `_Jessica.bat` les pose ; dans une autre console, PowerShell :
   ```powershell
   $env:PYTHONUTF8 = "1"
   $env:PLAYWRIGHT_BROWSERS_PATH = "C:\Dev\Dessinateur\_ENV\pw"
   $env:MV = "C:\Dev\Dessinateur\_ENV\mv\node_modules\@google\model-viewer\dist\model-viewer.min.js"
   ```
5. **L'ODA File Converter, pour le .dwg** (facultatif ; sans lui, Jessica livre le PDF et les DXF, et Mathieu ne relève
   pas un .dwg) : un logiciel gratuit de l'Open Design Alliance, sous sa propre licence, que la personne du poste
   télécharge de son site (opendesign.com, « ODA File Converter ») et installe elle-même, en acceptant sa licence ; il
   s'installe sous `C:\Program Files\ODA\ODAFileConverter <version>\`, où `dwg_oda.py` (Jessica) et `preparer_dwg.py`
   (Mathieu) le trouvent seuls ; ailleurs, la variable d'environnement `ODA_CONVERTER` (le chemin complet de
   `ODAFileConverter.exe`) le leur nomme. Il ne vient jamais avec la trousse.
6. **Le Code de construction** (facultatif, mais Jessica revoit tout dessin contre lui : standard, section 7) : le Code
   national du bâtiment – Canada 2015 modifié pour le Québec (le Code de construction du Québec, chapitre I – Bâtiment),
   en PDF, que le Conseil national de recherches Canada (CNRC) publie et offre gratuitement, sous sa licence, à ses
   publications des codes. La personne du poste le télécharge elle-même et le range dans
   `C:\Dev\Dessinateur\_REFERENCES\` ; il ne va jamais dans la trousse, au dossier partagé ni dans un envoi. L'édition qui
   s'applique se confirme auprès de la municipalité. Sans lui, une valeur du Code s'écrit « à confirmer », sans article.
7. **L'onglet** : `C:\Dev\Dessinateur\.claude\settings.json`, posé au oui de la personne du poste, donné dans la séance de
   Jessica : une copie de `settings_atelier_modele.json` de ce dossier, telle quelle. Il fait trois choses :
   - `CLAUDE_CODE_DISABLE_TERMINAL_TITLE` : Claude Code ne récrit plus le titre de l'onglet ;
   - le crochet `SessionStart` lance `<Equipe_IA>\scripts\onglet.py dessinateur` (« <Personne>/Jessica/Dessinatrice »)
     **sans aucun chemin écrit dans le fichier, donc sans lettre de lecteur** : `_Jessica.bat` (que lancent le raccourci,
     `Equipe IA.bat` et `ouvrir_collegue.py`) pose la variable `TROUSSE` (le dossier `Dessinateur\` de la trousse) avant
     d'ouvrir Claude Code ; le crochet en tire le dossier `Equipe_IA` (son parent ; la variable `EQUIPE_IA`, si elle est
     posée, passe avant) et y lance `scripts\onglet.py`. Il lit ces variables par Python (`os.environ`), et non par le
     shell : il marche sous cmd comme sous Bash, et le même fichier vaut sur tous les postes, quels que soient la racine
     OneDrive et le lecteur. Une séance ouverte autrement n'a pas ces variables : le crochet ne fait rien, sans erreur ;
   - il coupe tout connecteur du compte Claude, quel que soit son nom (`ENABLE_CLAUDEAI_MCP_SERVERS` à `false`), et
     refuse en double garde ceux des deux bases (Entrepreneur Général, Constructo AI) et d'Outlook, et les outils de
     `constructo-ai` (`permissions.deny`) : Jessica n'en a pas l'usage.

   Il prend effet à l'ouverture suivante. Avant de l'écrire : `python -m json.tool settings.json` (un JSON valide).
8. **L'essai**, par Jessica, avant tout vrai plan : elle copie `<Equipe_IA>\Dessinateur\3_CONNAISSANCES\boite_a_outils`
   dans `C:\Dev\Dessinateur\_PROJETS\_essai_exemple`, puis y lance la chaîne de l'exemple (standard, section 9). Elle doit
   obtenir :
   - le GLB identique à l'octet à `4_EXEMPLE_FICTIF\maison-exemple.glb` (sha256 5f9fb659…) ;
   - à `controles.py`, 25 textes sur trait, 14 rappels croisés, 2 chevauchements et 0 écart sur 151 cotes (standard,
     section 6) ; au recoupement, 2 écarts : la porte 32 sans palier, et la fenêtre de sous-sol O 60-92 ;
   - à `tester_page.py`, aucune anomalie, sur bureau et sur téléphone ;
   - au PDF, comparé à `4_EXEMPLE_FICTIF\maison-exemple_feuilles.pdf` par `comparer_pdf.py` : les pages 2 à 9 sous le
     seuil, ou à quelques motifs de hachure près (l'aléa d'ezdxf, standard, section 6 : ils bougent d'un rendu à
     l'autre) ; un écart plus large se regarde page par page avant de conclure, et se dit à la Jessica du poste qui
     mène ; environ 1,4 % à la page 1, dont `shots.py` refait les perspectives avec une marge de recadrage de 12 px,
     contre 30 px à la référence (pour un essai à l'identique, reprendre `4_EXEMPLE_FICTIF\persp_*_c.png`). Elles montrent
     la même maison, sous le même angle ;
   - à `verifier_pdf.py`, les 9 pages bonnes.

   On ne dessine jamais dans le dossier partagé, pas même pour un essai.
9. **Le lancement** :
   - le raccourci « Dessinatrice » du Bureau vise `<Equipe_IA>\Dessinateur\_Jessica.bat` et démarre dans
     `C:\Dev\Dessinateur` ; sinon, `Equipe IA.bat`, ou `ouvrir_collegue.py dessinateur`, que lance Eve ;
   - `_Jessica.bat /essai` vérifie sans rien lancer : la trousse, l'atelier, `_ENV`, `_PROJETS`, `.claude` et `claude` ;
   - **le lanceur est commun à tous les postes** : personne ne le modifie pendant qu'une Jessica est ouverte, sur aucun
     poste (cmd reprend un .bat à son ancien décalage en octets, et OneDrive le remplace partout). Un changement passe par
     la Jessica du poste qui mène, décidé en équipe, quand toutes les Jessica sont fermées ; sinon, par la seule façon
     sûre : une ligne remplacée par une autre de même longueur, et tout ajout à la toute fin, après le dernier `goto`.

## Comment elle travaille avec les autres

- **Au fil, elle s'appelle `dessinateur`, sur chaque poste**, et ne voit que ce qui lui est adressé au journal de son
  poste, plus les annonces « → toutes » d'Eve ; ce qui va à la Jessica d'un autre poste passe par les deux Eve.
- **Ses projets** : le dessin va à la Jessica du poste de la personne qui le demande, ou à celle du poste qui mène tant
  qu'un poste n'a pas la sienne ; le dossier reste à sa Clara (`Clara\qui_fait_quoi.md`, § 1, qui fait foi). Un plan se
  fait à trois, Clara, Jessica et Paul ; puis le métré, à trois, Clara, Paul et Mathieu, sur le plan de référence.
- **Un seul écrivain par fichier commun** : la Jessica du poste qui mène écrit seule
  `Equipe_IA\Clara\SAVOIR_DESSINATRICE.md` (que les autres lisent en entier au démarrage), la trousse (le standard, la
  boîte à outils, la base à étage, le lanceur) et `_ENTREPRISE\JESSICA.md`. Les autres lui envoient leurs leçons au fil,
  par les deux Eve, sans donnée réelle pour la trousse.
