@echo off
setlocal
title Eve, l'Adjointe - la reprise apres un demarrage

REM ============================================================================
REM  Equipe IA - reprise.bat - Eve se rouvre seule apres un demarrage du Serveur
REM  local. Ce lanceur est appele par scripts\reprise_equipe.py - jamais a la
REM  main : le raccourci d'Eve reste Adjointe.bat. Il reprend ses etapes -
REM  Outlook, la veille, les serveurs MCP des bases, le meme modele et le meme
REM  effort -, sans la question "Qui est devant le poste ?" ni la mise a jour de
REM  Claude Code, et appelle /reprise avec la fiche ecrite par le script
REM  - variable REPRISE_FICHE.
REM
REM  Facultatif : au Serveur local seulement, et jamais une deuxieme Eve. La tache
REM  planifiee qui lance reprise_equipe.py a l'ouverture de la session Windows :
REM  INSTALLER.md, la marche du Serveur local.
REM
REM  - "Equipe IA - reprise.bat" --voir : montre ce qu'il lancerait - l'autonomie,
REM    les bases -, sans rien ouvrir.
REM  - REPRISE_ESSAI=1 : un essai du lanceur, Eve deja ouverte.
REM  - Aucun caractere accentue, fins de ligne CRLF, aucun octet de controle.
REM    Tout appel a claude passe par call.
REM ============================================================================

cd /d "%~dp0"
if not exist "scripts\reprise_equipe.py" goto :introuvable
python scripts\entreprise.py --est-serveur >nul 2>nul
if errorlevel 1 goto :pas_serveur
set "EQUIPE_QUI="
for /f "usebackq delims=" %%Q in (`python scripts\entreprise.py --qui-du-serveur 2^>nul`) do set "EQUIPE_QUI=%%Q"
set "EQUIPE_MAJ=1"
if /i "%~1"=="--voir" goto :voir
if defined REPRISE_ESSAI goto :ouvrir
python -c "import sys; sys.path.insert(0, 'scripts'); import ouvrir_collegue as o; sys.exit(3 if o.deja_ouverte(o.RACINE) else 0)"
if errorlevel 3 goto :deja

:ouvrir
echo.
echo   ============================================================
echo      EVE, L'ADJOINTE - LA REPRISE APRES UN DEMARRAGE
echo.
echo      Eve se rouvre seule, puis elle rouvre ceux qui travaillaient.
echo      Ne pas ouvrir une deuxieme fenetre d'Eve.
echo   ============================================================
echo.
echo   [1/3] Outlook...
python scripts\check_setup.py --lancer
if errorlevel 1 echo   Outlook n'a pas repondu - on continue quand meme.
echo.
echo   [2/3] La veille des courriels, dans sa propre fenetre, reduite.
start "Veille courriels - ne pas fermer" /min python -u scripts\classer_courriels.py veille
call :mcp
echo.
set "AUTONOMIE="
REM La reprise attend l'autonomie au profil, "autonomie": true ; sans elle, Eve demande la permission.
python scripts\entreprise.py --autonomie >nul 2>nul
if not errorlevel 1 set "AUTONOMIE=--dangerously-skip-permissions"
if defined AUTONOMIE echo   [3/3] Eve : Opus 5.5, effort max, autonomie complete.
if not defined AUTONOMIE echo   [3/3] Eve : Opus 5.5, effort max, avec les demandes de permission.
echo.
call claude %AUTONOMIE% %MCPCAI% --model claude-opus-5-5 --effort max %SANSMCP% "/reprise %REPRISE_FICHE%"
exit /b 0

:mcp
REM Les deux bases facultatives, comme Adjointe.bat - le detail y est, a son
REM etiquette :mcp. Entrepreneur General, le seul serveur de .mcp.json, au jeton
REM d'Eve ; sans jeton valable, SANSMCP le desactive pour la seance. Constructo
REM AI n'est pas dans .mcp.json : si le profil le branche, MCPCAI le passe a
REM cette seule seance par --mcp-config, a l'adresse que rend
REM scripts\entreprise.py --url-constructo-ai. --mcp-config prend plusieurs
REM valeurs : MCPCAI vient avant --model, jamais juste avant le message.
set "SANSMCP="
set "MCPCAI="
set "SANS_EG="
set "URLCAI="
set "JETONMCP="
for /f "usebackq delims=" %%J in (`python scripts\acces_base.py --jeton-mcp 2^>nul`) do set "JETONMCP=%%J"
if defined JETONMCP set "EG_JETON=%JETONMCP%"
if not defined JETONMCP set "SANS_EG=1"
set "JETONMCP="
for /f "usebackq delims=" %%U in (`python scripts\entreprise.py --url-constructo-ai 2^>nul`) do set "URLCAI=%%U"
if defined SANS_EG set "SANSMCP=--settings {\"disabledMcpjsonServers\":[\"entrepreneur-general\"]}"
if defined URLCAI set "MCPCAI=--mcp-config {\"mcpServers\":{\"constructo-ai\":{\"type\":\"http\",\"url\":\"%URLCAI%\"}}}"
if defined SANS_EG echo   Entrepreneur General : aucun jeton d'Eve valable sur ce poste - Eve demarre sans lui.
if not defined SANS_EG echo   Entrepreneur General : la base de l'entreprise, avec le jeton d'Eve.
if not defined URLCAI echo   Constructo AI : pas branche au profil.
if defined URLCAI echo   Constructo AI : le connecteur de l'ERP - la connexion se fait une fois, par /mcp.
set "SANS_EG="
set "URLCAI="
exit /b 0

:voir
echo   La reprise ouvrirait Eve ici : %CD%
echo   Modele : claude-opus-5-5 ; effort : max ; commande : /reprise %REPRISE_FICHE%
python scripts\entreprise.py --autonomie >nul 2>nul
if errorlevel 1 echo   L'autonomie est eteinte au profil : Eve attendrait la permission de la personne.
if not errorlevel 1 echo   L'autonomie est active au profil : Eve travaillerait seule.
echo   Entrepreneur General : le jeton d'Eve serait lu par scripts\acces_base.py.
python scripts\entreprise.py --url-constructo-ai >nul 2>nul
if errorlevel 1 echo   Constructo AI : pas branche au profil.
if not errorlevel 1 echo   Constructo AI : le connecteur de l'ERP serait ouvert ; la connexion se fait par /mcp.
echo   --voir : rien n'est ouvert.
exit /b 0

:deja
echo   Eve est deja ouverte sur ce poste : rien a faire.
exit /b 0

:introuvable
echo   Dossier de l'equipe introuvable : scripts\reprise_equipe.py manque a cote de ce fichier.
exit /b 1

:pas_serveur
echo   Ce poste n'est pas le Serveur local - ou le profil n'en nomme aucun : la reprise n'y est
echo   pas. Rien n'est ouvert.
exit /b 0
