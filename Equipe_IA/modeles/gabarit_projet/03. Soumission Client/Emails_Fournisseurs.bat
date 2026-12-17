@echo off
title Estimation - pipeline complet - Equipe IA

REM ===================================================================
REM  EMAILS_FOURNISSEURS.BAT - ESTIMATION ET DEMANDES DE PRIX
REM
REM  Un seul point d'entree pour tout le flow d'un chantier :
REM    1. Le pipeline en 5 etapes, mene par Claude
REM    2. Le releve brut des plans (script Python)
REM    3. La redaction des notes fournisseurs par l'IA
REM    4. La preparation des courriels de demande de prix
REM    5. Quitter
REM
REM  Ce fichier vit dans le 03. Soumission Client de chaque chantier, avec
REM  le profil metier : nouveau_projet.py l'y pose depuis le gabarit
REM  Equipe_IA\modeles\gabarit_projet. Il prend son dossier par son propre
REM  chemin : aucune ligne a remplir. La soumission et son bordereau sont
REM  dans Entrepreneur General : ce lanceur ne cherche aucun classeur.
REM
REM  Prepare des BROUILLONS de courriels. N'ENVOIE JAMAIS : la personne
REM  dont c'est la boite les relit et clique Envoyer.
REM
REM  Aucun caractere accentue dans ce fichier : la page de codes de
REM  cmd.exe change selon le mode de lancement (double-clic = 850,
REM  PowerShell = 65001). Un accent mal decode rend un chemin
REM  introuvable et fait perdre a cmd ses etiquettes de goto.
REM  Fins de ligne CRLF obligatoires, pour la meme raison.
REM  Et AUCUN octet de controle : un seul NUL suffit a faire cesser
REM  l'analyse du fichier en silence. Tout appel a claude passe par call ;
REM  un set /p compte ses tentatives ; pas de parenthese dans un echo a
REM  l'interieur d'un bloc.
REM ===================================================================

setlocal

set "PYTHONIOENCODING=utf-8"

REM -------------------------------------------------------------------
REM  Ou sommes-nous
REM -------------------------------------------------------------------
cd /d "%~dp0"
set "TRAVAIL=%CD%"
set "ICI=%~dp0"

REM Le chantier est le dossier parent de celui-ci.
for %%D in ("%ICI%..") do set "CHANTIER=%%~fD"
for %%D in ("%CHANTIER%") do set "NOMCHANTIER=%%~nxD"

REM -------------------------------------------------------------------
REM  Les scripts Python restent dans Equipe_IA, le central : on ne les
REM  duplique pas, un script duplique est un script qui diverge. On
REM  remonte l'arborescence pour trouver Equipe_IA, d'abord dans le
REM  dossier partage, a cote de Dossier Clients.
REM -------------------------------------------------------------------
set "CENTRAL="
call :chercher_central "%ICI%..\..\..\Equipe_IA"
if not defined CENTRAL call :chercher_central "%ICI%..\..\Equipe_IA"
if not defined CENTRAL call :chercher_central "%ICI%..\..\..\..\Equipe_IA"

REM -------------------------------------------------------------------
REM  Le profil metier porte un accent dans son nom, que ce fichier ne
REM  peut pas ecrire. On le retrouve par un joker en ASCII pur, puis on
REM  le passe en argument : Windows transmet les arguments en UTF-16, ils
REM  arrivent intacts quelle que soit la page de codes.
REM  On prend celui du dossier du chantier s'il y est, sinon celui
REM  d'Equipe_IA.
REM -------------------------------------------------------------------
set "PROFIL="
set "PROFILDIR=%TRAVAIL%\"
for /f "usebackq delims=" %%F in (`dir /b /a-d "Profile_Entrepreneur_G*.txt" 2^>nul`) do if not defined PROFIL set "PROFIL=%%F"
REM dir /b rend Profile_..._General.txt AVANT Profile_..._General_lege.txt
REM (verifie). Si les deux cohabitent, le premier trouve serait celui AVEC
REM les prix. On repasse donc pour donner la priorite a la version allegee.
for /f "usebackq delims=" %%F in (`dir /b /a-d "Profile_Entrepreneur_G*_leg*.txt" 2^>nul`) do set "PROFIL=%%F"
if defined PROFIL goto :profil_ok
if not defined CENTRAL goto :profil_ok
set "PROFILDIR=%CENTRAL%"
for /f "usebackq delims=" %%F in (`dir /b /a-d "%CENTRAL%Profile_Entrepreneur_G*.txt" 2^>nul`) do if not defined PROFIL set "PROFIL=%%F"
:profil_ok

REM -------------------------------------------------------------------
REM  Etat des pieces
REM -------------------------------------------------------------------
echo.
echo   ============================================================
echo      ESTIMATION - PIPELINE COMPLET
echo.
echo      Les PDF entrent, l'information sort.
echo      Aucun prix invente : on va chercher les vrais.
echo   ============================================================
echo.
echo   Chantier : %NOMCHANTIER%
if defined PROFIL     echo   Profil   : %PROFIL%
if not defined PROFIL echo   Profil   : ABSENT - les etapes 1 et 3 liraient les plans en generaliste.
echo   Soumission : dans Entrepreneur General - aucun classeur.
if defined CENTRAL     echo   Scripts  : %CENTRAL%scripts\
if not defined CENTRAL echo   Scripts  : Equipe_IA introuvable - les choix 2 et 4 sont indisponibles.
echo.
echo      1. PIPELINE COMPLET - les 5 etapes, menees par Claude
echo         Preparation, analyse du plan, resume, liste des manques,
echo         demandes de prix.
echo.
echo      2. Analyser les plans - releve brut, script Python
echo         Mecanique. Depose releve_plan.md dans 03. Soumission Client.
echo.
echo      3. Rediger les notes fournisseurs avec l'IA
echo         Une note par corps de metier, d'apres le plan.
echo.
echo      4. Preparer les courriels de demande de prix
echo         1er passage : ecrit le .txt que tu relis et corriges.
echo         2e passage  : les brouillons Outlook. N'envoie rien.
echo.
echo      5. Quitter
echo.

REM Un choix passe en argument court-circuite le menu, ce qui rend ce
REM lanceur testable et scriptable : Emails_Fournisseurs.bat 1
REM ESSAIS doit etre initialise AVANT le court-circuit par argument :
REM sinon un choix passe en argument saute cette ligne, la garde ne
REM compte plus rien et un choix invalide boucle sans fin sur le set /p.
set "ESSAIS=0"
set "CHOIX=%~1"
set "PARARG="
if defined CHOIX set "PARARG=1"
if defined CHOIX goto :aiguiller

REM Trois tentatives, puis on rend la main. Sans ce compteur, un .bat
REM dont l'entree standard est fermee - lance par un script ou par un
REM tuyau - boucle sans fin sur un set /p qui ne lira jamais rien.

:menu_choix
set "CHOIX="
set /p "CHOIX=   Ton choix - tape 1, 2, 3, 4 ou 5 : "
REM AUCUN DEFAUT IMPLICITE. Si l entree est fermee - lancement par un
REM script, par un tuyau - set /p ne lit RIEN et un defaut ferait demarrer
REM le pipeline complet tout seul. On recompte plutot une tentative.
if not defined CHOIX goto :choix_vide

:aiguiller
if "%CHOIX%"=="1" goto :pipeline
if "%CHOIX%"=="2" goto :analyser
if "%CHOIX%"=="3" goto :rediger
if "%CHOIX%"=="4" goto :courriels
if "%CHOIX%"=="5" goto :quitter
echo      Choix inconnu : %CHOIX%. Tapez 1, 2, 3, 4 ou 5.
REM Un choix INVALIDE passe en argument s arrete ici. Sans ca, il
REM retomberait dans le menu, dont le set /p ne lit rien quand l entree
REM est fermee.
if defined PARARG goto :choix_argument_invalide
set /a ESSAIS+=1
if %ESSAIS% GEQ 3 goto :abandon
goto :menu_choix

REM ATTENTION : le passage en UTF-8 se fait APRES la lecture du choix.
REM Sous chcp 65001, un set /p dont l'entree est redirigee ne lit RIEN.
REM Le menu ci-dessus est en ASCII pur : il s'affiche correctement dans
REM n'importe quelle page de codes. Seule la sortie des scripts Python
REM a besoin d'UTF-8.

REM ===================================================================
REM  CHOIX 1 - LE PIPELINE COMPLET
REM ===================================================================

:pipeline
where claude >nul 2>nul
if errorlevel 1 goto :pas_de_claude
if not defined PROFIL goto :pas_de_profil

echo.
echo   [1/3] Les PDF a analyser...
echo.

set "DEJACOPIE="

:compte_pdf
REM Compter et lister sans find ni findstr : ces deux-la sont des .exe de
REM System32, et un PATH qui commence par un Git Bash ou un MSYS les remplace
REM par leurs homonymes Unix, qui ne parlent pas les memes options - le
REM comptage sort alors faux sans un mot. Le for de cmd, lui, ne depend
REM d'aucun programme externe.
set "NBP=0"
for %%F in ("*.pdf") do set /a NBP+=1
if not "%NBP%"=="0" goto :pdf_ok

REM Aucun PDF ici. Les plans d'un projet vivent dans 01. Plans, le dossier
REM frere. On propose de les COPIER, pas de les lire sur place : la PREPARATION
REM renomme les PDF en 0(1).pdf, 0(2).pdf... et ce renommage doit tomber sur
REM des copies, jamais sur les originaux dont le nom porte la date et l'auteur.
if defined DEJACOPIE goto :abandon
set "DEJACOPIE=1"

set "PLANS=%CHANTIER%\01. Plans"

echo      Aucun PDF dans ce dossier.
if exist "%PLANS%\" goto :plans_existe
echo      Et pas de dossier 01. Plans a cote pour en chercher.
echo.
echo      Deposez les PDF a analyser ici, puis relancez.
goto :abandon

:plans_existe
set "NBS=0"
for %%F in ("%PLANS%\*.pdf") do set /a NBS+=1
if not "%NBS%"=="0" goto :plans_ont_pdf
echo      Le dossier 01. Plans voisin n'a pas de PDF non plus.
echo.
echo      Deposez les PDF a analyser ici, puis relancez.
goto :abandon

:plans_ont_pdf
REM Un nom contenant %% ou & casse la copie : call fait une SECONDE passe
REM d expansion sur son argument, donc "Plan 100%% final.pdf" arrive comme
REM "Plan 100 final.pdf" et la copie echoue en silence ; un & fait executer
REM un fragment du chemin. On refuse d avance plutot que de perdre un plan.
set "SALE="
REM LA DETECTION SE FAIT ICI, PAS DANS UN SOUS-PROGRAMME : call refait une
REM passe d'expansion sur ses arguments, donc un POURCENT dans le nom est
REM mange AVANT que le sous-programme ne voie quoi que ce soit. Teste
REM la-bas, il comparerait deux fois la meme chaine deja nettoyee et ne
REM pourrait jamais etre vrai. Seul l'appelant, qui tient encore le nom
REM brut dans %%~nxF, peut le voir.
REM
REM L'expansion differee est activee POUR CE SEUL BALAYAGE, puis refermee :
REM ailleurs, elle mangerait les points d'exclamation des noms de fichiers.
REM Ici le risque est borne - un nom portant un ! serait mal lu pendant le
REM balayage, ce qui donnerait une fausse alerte, jamais un silence.
REM
REM Le nom est AFFECTE ("set N=...") avant d'etre teste : sa valeur n'est
REM plus analysee par cmd, donc ni les parentheses des noms de plans ni
REM l'et-commercial ne peuvent refermer le bloc ou couper la ligne.
REM UN BLOC ENTRE PARENTHESES, et non deux lignes chainees par & : dans le
REM corps d un for, le & FERME le corps - le set tournerait a chaque tour,
REM le if une seule fois, apres la boucle.
REM ^& echappe l et-commercial a l analyse de la ligne ; %%%% est la facon
REM d ecrire UN pourcent litteral dans un .bat.
setlocal enabledelayedexpansion
set "PROPRE=1"
for %%F in ("%PLANS%\*.pdf") do (
  set "NOM=%%~nxF"
  if not "!NOM!"=="!NOM:^&=!" set "PROPRE="
  if not "!NOM!"=="!NOM:%%=!" set "PROPRE="
)
endlocal & if not "%PROPRE%"=="1" set "SALE=1"
if not defined SALE goto :noms_ok
echo.
echo      ARRET : un ou plusieurs plans portent un caractere qui casse la
echo      copie automatique. Renommez-les dans 01. Plans, puis relancez :
echo        - retirez les %% (pourcent)
echo        - retirez les ^& (et-commercial)
goto :abandon
:noms_ok
echo      Mais 01. Plans, a cote, en contient %NBS% :
echo.
set "N=0"
for %%F in ("%PLANS%\*.pdf") do call :lister "%%~nxF"
echo.
echo      Les copier ici laisse les originaux intacts : c'est sur les copies
echo      que la PREPARATION ecrasera les noms en 0(1).pdf, 0(2).pdf...
echo      Seuls les PDF sont copies - images et croquis restent la-bas.

set "ESSAIS=0"

:demande_pdf
echo.
set "CHOIXP="
set /p "CHOIXP=  Lesquels ? Un ou plusieurs numeros, 0 pour tous, n pour aucun : "
if defined CHOIXP goto :choix_saisi
goto :choix_refuse

:choix_saisi
REM La saisie n'est jamais developpee hors guillemets tant qu'elle n'est pas
REM validee : une entree comme 1^)^&echo quelquechose serait sinon coupee
REM par cmd sur le ^&, et la fin de la ligne executee comme une commande a
REM part entiere. Toute la verification se fait dans le sous-programme
REM valider, en expansion differee.
call :valider
if "%VERDICT%"=="aucun" goto :copie_refusee
if not "%VERDICT%"=="ok" goto :choix_invalide

set "VISES=0"
set "COPIES=0"
set "N=0"
echo.
for %%F in ("%PLANS%\*.pdf") do call :copier "%%~fF"
if "%VISES%"=="0" goto :choix_invalide
if not "%COPIES%"=="%VISES%" goto :copie_ratee
REM Le menu propose de choisir QUELQUES plans. Sans cette marque, le
REM garde-fou de pdf_ok comparerait le compte d'ici a celui de 01. Plans
REM et ABANDONNERAIT : le choix selectif ne marcherait que si on prenait
REM tout. On note que le jeu partiel est VOULU ; le garde-fou previent
REM alors au lieu d'arreter.
if not "%COPIES%"=="%NBS%" set "PARTIEL=1"
goto :compte_pdf

:choix_invalide
echo.
echo      Entree non comprise. Tapez un ou plusieurs numeros entre 1 et %NBS%,
echo      separes par un espace - ou 0 pour tous, ou n pour ne rien copier.

:choix_refuse
set /a ESSAIS+=1
if %ESSAIS% GEQ 3 goto :abandon
goto :demande_pdf

:copie_ratee
echo      %COPIES% PDF copies sur %VISES% demandes - la copie a echoue.
echo      Copiez les manquants a la main, puis relancez.
goto :abandon

:copie_refusee
echo.
echo      Rien copie - il n'y a donc aucun PDF a analyser ici.
goto :abandon

:pdf_ok
REM Garde-fou de relance : si une copie a echoue au tour precedent, les PDF
REM restants sont bien la et le pipeline demarrerait sur un jeu AMPUTE sans
REM que rien ne le signale. On recompte 01. Plans et on compare.
REM MAIS un jeu partiel peut etre VOULU - le menu le propose. PARTIEL le
REM dit : on previent alors, on n'arrete pas.
set "NBREF=0"
if exist "%CHANTIER%\01. Plans\" for %%F in ("%CHANTIER%\01. Plans\*.pdf") do set /a NBREF+=1
if "%NBREF%"=="0" goto :compte_ok
if %NBP% GEQ %NBREF% goto :compte_ok
set /a MANQUANTS=%NBREF%-%NBP%
if defined PARTIEL goto :partiel_voulu
echo.
echo      ATTENTION : %NBP% PDF ici, mais %NBREF% dans 01. Plans.
echo      Il en manque %MANQUANTS%. Une soumission batie sur un jeu de plans
echo      incomplet a l air complete - c est le pire des cas.
echo      Completez la copie a la main, puis relancez.
goto :abandon
:partiel_voulu
echo.
echo      Jeu PARTIEL, comme demande : %NBP% PDF sur les %NBREF% de 01. Plans.
echo      Les %MANQUANTS% autres ne seront pas analyses. Si ce n est pas ce que
echo      vous voulez, quittez et relancez en tapant 0 pour tous.
:compte_ok
if "%NBP%"=="1" echo      1 PDF a analyser, soit 1 agent a l'etape 2 :
if not "%NBP%"=="1" echo      %NBP% PDF a analyser, soit %NBP% agents a l'etape 2 :
echo.
for %%F in ("*.pdf") do echo        %%~nxF

echo.
echo   [2/3] Mise a jour de Claude Code...
echo.

call claude update
if errorlevel 1 (
  echo.
  echo   Mise a jour impossible - on continue quand meme.
  echo   Cause frequente : une autre session Claude est ouverte,
  echo   Windows verrouille alors le fichier en cours d'utilisation.
)

REM -------------------------------------------------------------------
REM  La mission, passee en ARGUMENT et jamais par un fichier ecrit avec
REM  echo : un chemin accentue ecrit par echo sort en mojibake selon la
REM  page de codes active. Les arguments, eux, sont transmis en UTF-16
REM  par Windows et arrivent intacts.
REM
REM  PLAFOND A SURVEILLER : cmd coupe une ligne de commande a 8191
REM  caracteres. Le piege est SOURNOIS : ce n'est pas la consigne finale
REM  qui compte, c'est CHAQUE ligne set, une fois la variable developpee,
REM  et la ligne call claude qui la porte. Passe le plafond, cmd N ABREGE
REM  PAS : il ecrit "La ligne entree est trop longue" sur la sortie
REM  d erreur et ARRETE le .bat net.
REM  Pire cas calcule, chaque variable developpee : un dossier partage de
REM  122 caracteres, plus \Dossier Clients\, un nom de dossier de projet de
REM  40 caracteres - le plafond de nouveau_projet.py -, le profil
REM  Profile_Entrepreneur_General_lege.txt, 37 caracteres, pris dans ce
REM  dossier, et 999 PDF. Choix 1 : 5489 caracteres de mission, 5571 sur
REM  la ligne call claude, soit 2620 de marge sous 8191. Choix 3 : 3707 de
REM  mission, 3758 sur sa ligne call claude, soit 4433 de marge. Garder au
REM  moins 1500 de marge sur chacune.
REM  Si vous ajoutez un paragraphe, coupez ailleurs - et RECALCULEZ. Le
REM  compte ne pardonne pas.
REM -------------------------------------------------------------------

set "P=Estimation - analyse de plans, pipeline 5 etapes."
set "P=%P% Dossier de travail et racine de la mission : %TRAVAIL%"
set "P=%P% Tous les livrables s'ecrivent la, et nulle part ailleurs."
set "P=%P% %NBP% fichiers PDF y attendent d'etre analyses."
REM PAS de "dans ce dossier" : le profil peut venir d'Equipe_IA (voir la
REM recherche en tete de fichier), et l'annoncer ici enverrait Claude le
REM chercher ou il n'est pas. Le dossier de travail est deja nomme plus haut.
set "P=%P% Profil metier : %PROFIL%. Lis-le EN ENTIER avant tout."
set "P=%P% ==== CE QU'ON NE FAIT PAS ===="
set "P=%P% On ne produit AUCUN prix budgetaire. Les vraies soumissions des sous-traitants"
set "P=%P% s'en viennent, et un prix au pi2 invente maintenant ne servirait qu'a devenir"
set "P=%P% une fausse ancre. Aucun montant, aucun taux, aucune gamme, aucun total. Ce"
set "P=%P% qu'on veut a la place : l'information du projet, extraite et consolidee, assez"
set "P=%P% complete pour demander des prix precis aux sous-traitants et remplir la"
set "P=%P% soumission sans rouvrir le plan."
set "P=%P% ==== REGLES ABSOLUES ===="
set "P=%P% Les etapes vont dans l'ordre strict, aucune n'est sautee. Chaque livrable doit"
set "P=%P% exister sur disque avant de passer a la suivante : va le verifier toi-meme, ne"
set "P=%P% le suppose pas parce qu'un agent dit l'avoir ecrit. Double-verification"
set "P=%P% obligatoire a chaque etape. Aucune reponse generique : tout doit etre specifique"
set "P=%P% a ce projet. Ne devine jamais une quantite, une cote ou une structure de gabarit"
set "P=%P% qui manque - dis-le et attends ma reponse."
set "P=%P% MODELE : tous les agents que tu lances tournent sur Claude Opus 5.5"
set "P=%P% (claude-opus-5-5) a l'effort MAX. Pose-le explicitement a chaque lancement : un"
set "P=%P% sous-agent suit sa propre definition ou le defaut, pas forcement le modele de"
set "P=%P% cette session, et un agent tombe sur un modele plus leger analyse quand meme,"
set "P=%P% sans que rien ne le signale."
set "P=%P% ==== ETAPE 1 - PREPARATION ===="
set "P=%P% Renomme tous les PDF de ce dossier en 0(1).pdf, 0(2).pdf, et ainsi de suite."
set "P=%P% AVANT de renommer, ecris la correspondance ancien nom vers nouveau nom dans"
set "P=%P% PDF_ORIGINE.txt, avec pour chaque PDF sa taille, son empreinte MD5, son nombre"
set "P=%P% de feuilles et ce que chaque feuille contient : une fois renommes, plus rien ne"
set "P=%P% dit quel plan est lequel, et chaque analyse doit pouvoir citer sa source."
set "P=%P% ==== ETAPE 2 - ANALYSE PROFONDE DU PLAN ===="
set "P=%P% Cree une equipe d'agents, un par PDF, chacun incarnant le profil metier."
set "P=%P% Attribution : agent 1 sur 0(1).pdf, agent 2 sur 0(2).pdf, et ainsi de suite."
set "P=%P% Chaque agent lit son document feuille par feuille, en lecture exhaustive, et"
set "P=%P% extrait TOUTES les informations de construction sans omission. Categories :"
set "P=%P% structure, fondation, enveloppe, toiture, plomberie, electricite, ventilation et"
set "P=%P% CVAC, protection incendie, isolation, finition interieure, finition exterieure,"
set "P=%P% amenagement exterieur, systemes specialises, contaminants, superficies,"
set "P=%P% quantites, methodes, exigences, normes. Cite la feuille pour CHAQUE donnee et"
set "P=%P% qualifie-la : cotee au plan, relevee et mesuree, deduite, ou absente."
set "P=%P% Livrables : ANALYSE_01_R00.txt, ANALYSE_02_R00.txt, etc."
set "P=%P% Lance ensuite un AGENT DE CONTRE-LECTURE par analyse. Il relit le plan SANS"
set "P=%P% avoir lu l'analyse - sinon il ne verra plus que ce qu'elle contient - puis il"
set "P=%P% compare et ecrit ses constats HORS du dossier client. Applique enfin ses"
set "P=%P% corrections a l'analyse par remplacements chirurgicaux, jamais en la reecrivant."
set "P=%P% ==== ETAPE 3 - RESUME DETAILLE DU PROJET ===="
set "P=%P% Consolide les analyses en un document de travail unique, organise par corps de"
set "P=%P% metier dans l'ordre des 13 sections de soumission. Pour chaque"
set "P=%P% section : ce que le plan PRESCRIT, ce qu'il LAISSE OUVERT, ce qu'il NE DIT PAS."
set "P=%P% Ajoute les superficies et leur decomposition, les hauteurs, les quantites"
set "P=%P% relevees - ouvertures par type, par facade et par dimension, pieces, appareils,"
set "P=%P% elements structuraux - ce qui bloque et doit etre tranche avant de commander, ce"
set "P=%P% qui manque au plan, les points de conformite ouverts, et le degre de confiance"
set "P=%P% par domaine. Ce document doit permettre de chiffrer sans rouvrir le plan."
set "P=%P% Livrable etape 3 : RESUME_PROJET_R00.txt"
set "P=%P% ==== ETAPE 4 - LISTE DES MANQUES ===="
set "P=%P% Aucun classeur Excel, aucun template.html : la soumission et son bordereau"
set "P=%P% vont dans la soumission d'Entrepreneur General, sa base de donnees. N'y"
set "P=%P% ecris rien sans mon accord."
set "P=%P% Ecris QUESTIONS_R00.txt : la liste des manques, classee par corps de"
set "P=%P% metier, avec pour chacun qui peut le fournir - concepteur, ingenieur, arpenteur,"
set "P=%P% client, sous-traitant - et ce qu'il empeche tant qu'il manque. C'est le document"
set "P=%P% que j'envoie pour obtenir de vraies soumissions."
set "P=%P% Livrable etape 4 : QUESTIONS_R00.txt"
set "P=%P% ==== ETAPE 5 - DEMANDES DE PRIX AUX FOURNISSEURS ===="
set "P=%P% L aboutissement : sans vrais prix, le reste n est que preparation."
set "P=%P% Courriels : le choix 4 de ce lanceur prepare des BROUILLONS Outlook. Il"
set "P=%P% n envoie JAMAIS. Le choix 3 fait rediger les notes par volet au prealable."
set "P=%P% Une demande ENVOYEE s inscrit au module Demandes de prix de la base"
set "P=%P% (scripts/demandes_base.py), par Eve seule."
set "P=%P% Livrables : brouillons de courriels."
set "P=%P% ==== ACQUIS - APPLIQUE-LES SANS REDEMANDER ===="
set "P=%P% Lis fichier_vivant_projet.md EN ENTIER avant le reste s il"
set "P=%P% existe : il fait autorite. Signale tout ecart, ne tranche pas seul."
set "P=%P% Plans : si le rendu PDF manque, rends les feuilles en PNG (tuiles 400 dpi) et"
set "P=%P% lis-les VISUELLEMENT. Un plan reduit au format Lettre n est plus a l echelle du"
set "P=%P% cartouche : mesure par la geometrie vectorielle, jamais a la regle."
set "P=%P% Profil : s il existe une version _lege, c est elle qui fait foi (aucun prix)."
set "P=%P% ==== AVANT DE DEMARRER LA PREPARATION ===="
set "P=%P% Dis-moi ce qui te manque pour aller jusqu'au bout des 5 etapes, et attends ma"
set "P=%P% reponse."

echo.
set "AUTONOMIE="
REM L'autonomie (sans demande de permission) : seulement si le profil l'active, "autonomie": true.
if defined CENTRAL python "%CENTRAL%scripts\entreprise.py" --autonomie >nul 2>nul
if defined CENTRAL if not errorlevel 1 set "AUTONOMIE=--dangerously-skip-permissions"
if defined AUTONOMIE echo   [3/3] Demarrage : Opus 5.5, effort MAX, autonomie complete.
if not defined AUTONOMIE echo   [3/3] Demarrage : Opus 5.5, effort MAX, avec les demandes de permission.
echo.

call claude %AUTONOMIE% --model claude-opus-5-5 --effort max "%P%"
exit /b 0

REM ===================================================================
REM  CHOIX 2 - RELEVE BRUT DES PLANS
REM ===================================================================

:analyser
if not defined CENTRAL goto :central_absent
where python >nul 2>nul
if errorlevel 1 goto :pas_de_python
chcp 65001 >nul 2>nul
echo.
REM analyser_plan.py accepte un filtre en premier argument : on lui donne
REM le chantier, pour qu il ne le demande pas dans sa liste.
cd /d "%CENTRAL%"
call python "%CENTRAL%scripts\analyser_plan.py" "%NOMCHANTIER%"
REM Le code de retour se capture AVANT le cd : cd le remet a zero, et
REM "Releve termine" s afficherait meme apres un plantage du script.
set "CODE=%ERRORLEVEL%"
cd /d "%TRAVAIL%"
echo.
if not "%CODE%"=="0" goto :releve_rate
echo   -- Releve termine.
echo.
echo   La suite : le choix 3, pour que l'IA redige les notes.
echo.
pause
exit /b 0

:releve_rate
echo   -- Le releve a echoue (code %CODE%).
echo      Lisez le detail ci-dessus : rien n a ete depose, ou seulement
echo      une partie. Ne passez pas au choix 3 sur un releve incomplet.
echo.
pause
exit /b %CODE%

REM ===================================================================
REM  CHOIX 3 - REDACTION DES NOTES FOURNISSEURS
REM ===================================================================

:rediger
if not defined PROFIL goto :pas_de_profil
where claude >nul 2>nul
if errorlevel 1 goto :pas_de_claude
chcp 65001 >nul 2>nul

REM La methode d'une note est celle de l'en-tete de notes_fournisseurs.md :
REM la mission la redit en bref. Les notes servent a la relecture : elles
REM ne partent pas.
set "PN=Redaction des notes fournisseurs."
set "PN=%PN% Chantier : %NOMCHANTIER%"
set "PN=%PN% Dossier du chantier : %CHANTIER%"
set "PN=%PN% ==== ETAPE 0 - INCARNER LE PROFIL ===="
set "PN=%PN% Lis EN ENTIER le fichier %PROFIL% qui se trouve dans %PROFILDIR%"
set "PN=%PN% C'est le profil d'un entrepreneur general chevronne au Quebec. Tu"
set "PN=%PN% l'incarnes pour tout ce qui suit. Sans lui tu lis les plans en"
set "PN=%PN% generaliste, et les notes du chantier ne valent rien."
set "PN=%PN% ==== ETAPE 1 - LE CHANTIER EST DEJA CONNU ===="
set "PN=%PN% C'est %NOMCHANTIER%. Ne demande pas lequel, ne presente aucune liste."
set "PN=%PN% ==== ETAPE 2 - LIRE CE QUI EXISTE DEJA ===="
set "PN=%PN% Ce chantier a peut-etre deja ete analyse en profondeur. Cherche dans"
set "PN=%PN% 03. Soumission Client les fichiers RESUME_PROJET_R00.txt et"
set "PN=%PN% ANALYSE_01_R00.txt : s'ils existent, LIS-LES EN ENTIER AVANT tout le"
set "PN=%PN% reste. Ils portent les superficies relevees, les quantites, les"
set "PN=%PN% compositions, ce qui bloque et ce qui manque - tout ce dont un"
set "PN=%PN% fournisseur a besoin, deja etabli et contre-verifie. Ne refais pas ce"
set "PN=%PN% travail. Lis aussi fichier_vivant_projet.md, qui porte"
set "PN=%PN% les decisions, les revisions de plan et les mises en garde."
REM Le chemin est COMPLET : la session demarre dans le dossier du chantier
REM (cd plus bas), ou aucun dossier scripts n'existe - les scripts vivent
REM dans Equipe_IA. Sans Equipe_IA, on ne promet rien.
if defined CENTRAL set "PN=%PN% Si ces fichiers n'existent pas, lance %CENTRAL%scripts\analyser_plan.py, le nom du dossier du chantier en argument,"
if not defined CENTRAL set "PN=%PN% Si ces fichiers n'existent pas, demande-moi ou trouver analyser_plan.py,"
set "PN=%PN% pour le releve brut, puis lis TOI-MEME chaque PDF de 01. Plans avec"
set "PN=%PN% pypdf, page par page. Le texte de CAO sort colle et mutile :"
set "PN=%PN% PARE-VAPEURLAINE R-202 pouces x6 vaut en realite pare-vapeur, laine"
set "PN=%PN% R-20, 2x6 au 24 pouces c/c. Le remettre en francais demande de"
set "PN=%PN% comprendre, pas de decouper."
set "PN=%PN% ==== ETAPE 3 - REDIGER ===="
set "PN=%PN% Remplis notes_fournisseurs.md du chantier a la methode de son en-tete :"
set "PN=%PN% pour chaque volet, la note generique actuelle du volet, mot pour mot - le"
set "PN=%PN% champ notes que rend demande_soumission.lire_volets(tous=True) -, plus"
set "PN=%PN% au plus TROIS lignes propres au projet, en francais lisible : ce que le"
set "PN=%PN% plan contredit, un element a chiffrer qui ne saute pas aux yeux, une"
set "PN=%PN% ligne de portee. Les cotes et les pages du plan s'y gardent. Chaque"
set "PN=%PN% note dit ce qu'il faut savoir pour chiffrer CE volet, et rien d'autre :"
set "PN=%PN% elle sert a la relecture, le courriel court ne la porte pas. Aucune"
set "PN=%PN% question sur un ecart du plan ni pour l'ingenieur : elles restent au"
set "PN=%PN% fichier vivant, pour le concepteur. Jamais a confirmer avec le client :"
set "PN=%PN% un choix par defaut a chiffrer. Le releve detaille du plan se garde en"
set "PN=%PN% commentaire sous le volet : il ne part pas."
set "PN=%PN% ==== REGLES ABSOLUES ===="
set "PN=%PN% 1. NE JAMAIS INVENTER une cote, une quantite ou un materiau. Ce qui"
set "PN=%PN% n'est pas au plan ne s'ecrit pas. En cas de doute, dis-le-moi : le doute"
set "PN=%PN% va au fichier vivant, jamais dans la note."
set "PN=%PN% 2. Un volet MUET - aucun mot au plan - se laisse VIDE, avec un"
set "PN=%PN% commentaire disant pourquoi. Une section vide ne change rien au"
set "PN=%PN% courriel : aucune note ne part. Propose de ne pas l'envoyer."
set "PN=%PN% 3. Un plan portant une mention d'approbation client seulement ne part"
set "PN=%PN% JAMAIS chez un fournisseur : ne t'appuie pas dessus pour les cotes."
set "PN=%PN% 4. Ne touche pas a releve_plan.md, il est regenere. N'ecrase pas une"
set "PN=%PN% note deja ecrite sans le dire a l'utilisateur."
set "PN=%PN% 5. AUCUN PRIX. Tu decris ce qu'il y a a faire, tu ne le chiffres pas -"
set "PN=%PN% c'est justement ce qu'on demande aux fournisseurs."
set "PN=%PN% Montre ton travail volet par volet avant d'ecrire le fichier."

echo.
echo   Lancement de Claude : profil %PROFIL%, lecture des plans, redaction.
echo.
cd /d "%CHANTIER%"
call claude --model claude-opus-5-5 --effort max "%PN%"
cd /d "%TRAVAIL%"
echo.
echo   -- Redaction terminee. Choix 4 pour preparer les courriels.
echo.
pause
exit /b 0

REM ===================================================================
REM  CHOIX 4 - COURRIELS DE DEMANDE DE PRIX
REM ===================================================================

:courriels
if not defined CENTRAL goto :central_absent
where python >nul 2>nul
if errorlevel 1 goto :pas_de_python
chcp 65001 >nul 2>nul

REM -------------------------------------------------------------------
REM  DEUX TEMPS, et c'est voulu.
REM
REM  Gabarits_demandes_de_prix.txt porte les courriels COMPLETS de ce
REM  chantier - un par corps de metier, deja remplis avec le vrai projet,
REM  le lieu, le debut des travaux et la signature - le courriel court :
REM  40 mots au plus, sans les notes. La personne qui signe l'ouvre dans le
REM  Bloc-notes et corrige ce qu'elle veut ; c'est ce texte-la qui part,
REM  mot pour mot.
REM
REM  Tant que ce fichier n'existe pas, ce choix l'ECRIT et s'arrete : on
REM  ne fabrique pas un brouillon par volet sur un texte que personne n'a
REM  relu. Au second passage le fichier est la, et les brouillons en
REM  sortent tels quels.
REM
REM  Le fichier n'est JAMAIS reecrit par-dessus les corrections : c'est
REM  gabarits_projet.py qui refuse, sauf --forcer, et qui met alors
REM  l'ancien de cote au lieu de le perdre. Sans --signature, il demande
REM  qui signe quand le profil de l'entreprise en donne plusieurs.
REM -------------------------------------------------------------------
if exist "%TRAVAIL%\Gabarits_demandes_de_prix.txt" goto :courriels_envoi

echo.
echo   Le fichier des courriels de ce chantier n'existe pas encore.
echo   On l'ecrit d'abord : les courriels complets, remplis, dans un .txt
echo   que tu relis avant que le moindre brouillon soit cree.
echo.
cd /d "%CENTRAL%"
call python "%CENTRAL%scripts\gabarits_projet.py" "%NOMCHANTIER%"
set "CODE=%ERRORLEVEL%"
cd /d "%TRAVAIL%"
if not "%CODE%"=="0" goto :avec_avertissements
if not exist "%TRAVAIL%\Gabarits_demandes_de_prix.txt" goto :txt_absent
echo.
echo   -- Fichier ecrit. Il s'ouvre dans le Bloc-notes.
echo.
echo      Corrige ce que tu veux : adresses, lieu, formules d'appel.
echo      C'est ce texte-la qui partira.
echo.
echo      Puis REVIENS ICI et reprends le choix 4 : les brouillons
echo      Outlook en sortiront mot pour mot.
echo.
start "" notepad "%TRAVAIL%\Gabarits_demandes_de_prix.txt"
pause
exit /b 0

:courriels_envoi
echo.
echo   Fichier des courriels trouve - les brouillons en sortiront mot
echo   pour mot, sans repasser par le gabarit.
echo.
echo   Pour repartir d'un texte neuf, l'ancien mis de cote :
echo     python "%CENTRAL%scripts\gabarits_projet.py" "%NOMCHANTIER%" --forcer
echo.
REM demande_soumission.py ne prend aucun projet en argument (seulement
REM --forcer, que ce lanceur ne passe pas) : il redemandera le projet dans
REM sa propre liste. On rappelle donc lequel choisir.
echo   Dans la liste qui suit, choisis : %NOMCHANTIER%
echo.
cd /d "%CENTRAL%"
call python "%CENTRAL%scripts\demande_soumission.py"
set "CODE=%ERRORLEVEL%"
cd /d "%TRAVAIL%"
echo.
if not "%CODE%"=="0" goto :avec_avertissements
echo   -- Termine. Les brouillons attendent dans Outlook.
echo      RIEN N'A ETE ENVOYE : relisez-les, puis cliquez Envoyer.
echo.
pause
exit /b 0

:avec_avertissements
echo   -- Termine avec des avertissements (code %CODE%).
echo      Lis le detail ci-dessus avant d'aller plus loin.
echo.
pause
exit /b %CODE%

REM ===================================================================
REM  Sorties et messages d'erreur
REM ===================================================================

:txt_absent
echo.
echo   Le script dit avoir ecrit Gabarits_demandes_de_prix.txt, mais il
echo   n'est pas dans ce dossier. Rien a relire, donc rien a envoyer.
echo   Regarde le detail ci-dessus : le chantier vise n'etait peut-etre
echo   pas celui-ci.
goto :abandon

:central_absent
echo.
echo   Le dossier Equipe_IA est introuvable en remontant depuis ici.
echo   C'est lui qui porte scripts\analyser_plan.py et
echo   scripts\demande_soumission.py. Ce lanceur ne les duplique pas
echo   volontairement : un script duplique est un script qui diverge.
goto :abandon

:pas_de_profil
echo.
echo   Aucun Profile_Entrepreneur_G...txt trouve, ni ici ni dans Equipe_IA.
echo   C'est le profil que l'IA incarne pour lire les plans en
echo   entrepreneur general. Sans lui, cette etape n'a pas de sens.
goto :abandon

:pas_de_claude
echo.
echo   La commande "claude" est introuvable dans le PATH.
echo   Ouvrez un nouveau terminal, ou reinstallez Claude Code.
goto :abandon

:pas_de_python
echo.
echo   La commande "python" est introuvable dans le PATH.
echo   Ouvrez un nouveau terminal, ou installez Python.
goto :abandon

:choix_vide
set /a ESSAIS+=1
if %ESSAIS% GEQ 3 goto :abandon
goto :menu_choix

:choix_argument_invalide
echo.
echo   Choix invalide passe en argument. Rien n a ete lance.
echo   Valeurs acceptees : 1, 2, 3, 4 ou 5.
exit /b 1

:quitter
echo.
echo   Rien n'a ete lance.
echo.
exit /b 0

:abandon
echo.
echo   Abandon - rien n'a ete lance.
echo.
pause
exit /b 1

REM ===================================================================
REM  Sous-programmes
REM ===================================================================

REM Appeles avec le nom entre guillemets, jamais depuis un bloc entre
REM parentheses : les noms de plans en contiennent souvent - un fichier
REM du genre Nom du client (Plan) R01.pdf - et une parenthese nue
REM refermerait le bloc en plein milieu. Un call avec argument entre
REM guillemets ne court pas ce risque.

:chercher_central
REM Normalise le chemin et ne retient Equipe_IA que si les DEUX scripts
REM y sont : un dossier Equipe_IA vide ne doit pas etre pris pour le bon.
for %%D in (%1) do set "SONDE=%%~fD"
if not exist "%SONDE%\scripts\analyser_plan.py" goto :eof
if not exist "%SONDE%\scripts\demande_soumission.py" goto :eof
set "CENTRAL=%SONDE%\"
goto :eof

:valider
REM Rend VERDICT : ok, aucun, ou invalide. Les points d exclamation sont de
REM l'expansion differee : le contenu de CHOIXP y est substitue APRES l'analyse
REM de la ligne, donc une parenthese ou un et-commercial dedans ne peut plus
REM rien couper. Elle n'est active que dans ce sous-programme : ailleurs, elle
REM mangerait les points d'exclamation des noms de fichiers.
setlocal enabledelayedexpansion
set "V=invalide"
if /i "!CHOIXP!"=="n" set "V=aucun"
REM Les x qui encadrent ne sont pas decoratifs : une variable videe cesse
REM d'etre substituee, et la substitution resterait telle quelle dans la
REM valeur - une saisie valide serait alors refusee. Encadree, la chaine
REM ne se vide jamais.
set "R=x!CHOIXP: =!x"
for %%D in (0 1 2 3 4 5 6 7 8 9) do set "R=!R:%%D=!"
if "!R!"=="xx" set "V=ok"
endlocal & set "VERDICT=%V%"
goto :eof


:lister
REM L'affichage passe par l'expansion differee : par un echo direct du
REM parametre, sans guillemets, un nom portant un et-commercial scinderait
REM la ligne, et la liste sortirait en miettes, deux erreurs cmd par-dessus :
REM on choisirait un numero dans une liste illisible.
set /a N+=1
setlocal enabledelayedexpansion
set "N1=%~1"
echo        %N%. !N1!
endlocal
goto :eof

:copier
set /a N+=1
set "PRENDRE="
if "%CHOIXP%"=="0" set "PRENDRE=1"
for %%A in (%CHOIXP%) do if "%%A"=="%N%" set "PRENDRE=1"
if not defined PRENDRE goto :eof
set /a VISES+=1
copy /y "%~1" "%TRAVAIL%\" >nul
if errorlevel 1 goto :eof
set /a COPIES+=1
echo        copie : %~nx1
goto :eof
