@echo off
setlocal
title Equipe IA

REM ============================================================================
REM  Equipe IA.bat - ouvre l'equipe de CE poste, chacun dans sa fenetre : Eve
REM  (l'Adjointe), Clara (la chargee de projet), Jessica (la Dessinatrice),
REM  Mathieu (l'Estimateur) et Eric (le comptable des projets). Paul
REM  (l'Ingenieur), Helene (l'Avocate) et Gabriel (le Notaire) s'ouvrent sur
REM  demande - Eve les ouvre au oui de la personne du poste -, sauf si le poste
REM  les nomme dans ses sessions. L'ordre est celui du travail : on dessine,
REM  on calcule, puis on metre.
REM
REM  - Le meme fichier sur tous les postes : les chemins se tirent de son propre
REM    dossier.
REM  - Les sessions de ce poste viennent du profil (profil_entreprise.json, la
REM    cle "sessions" du poste) ; sans elle, les sessions de base.
REM  - Mathieu ne s'ouvre que la ou son atelier existe, C:\Dev\Metres ; Jessica,
REM    la ou le sien existe, C:\Dev\Dessinateur avec son CLAUDE.md. Une session
REM    qui manque sur ce poste est sautee, et dite.
REM  - Tant que le profil de l'entreprise reste a remplir, seule Eve s'ouvre, sur
REM    l'installation : INSTALLER.md.
REM  - Une seule question "Qui est devant le poste ?", ici : la reponse passe a
REM    chaque lanceur par EQUIPE_QUI, et il ne la repose pas. Sans reponse apres
REM    trois essais, chaque fenetre la pose elle-meme.
REM  - Une seule mise a jour de Claude Code, ici, avant d'ouvrir les fenetres :
REM    EQUIPE_MAJ le dit aux lanceurs, qui ne la refont pas.
REM  - "Equipe IA.bat" --voir : montre ce qu'il ouvrirait, sans rien ouvrir.
REM
REM  Aucun caractere accentue, fins de ligne CRLF, aucun octet de controle :
REM  "Charge de projet.bat" porte un accent, on le trouve par un joker.
REM ============================================================================

set "RACINE=%~dp0"
if "%RACINE:~-1%"=="\" set "RACINE=%RACINE:~0,-1%"
if not exist "%RACINE%\Adjointe.bat" goto :introuvable

REM La garde de l'ancien dossier : une mise a jour copiee par-dessus laisse l'ancien Metreur\ a cote
REM d'Estimateur\, avec un lanceur qui ne lit pas le profil. Adjointe.bat le dit en detail.
if exist "%RACINE%\Metreur\Metreur.bat" echo   ATTENTION - ancien dossier Metreur : ne plus l'ouvrir ; ses notes deplacees, a la corbeille - NOUVEAUTES.md, etape 4.

REM Les programmes du poste : s'il en manque, c'est Adjointe.bat qui les installe - Eve s'ouvre alors seule.
REM Le vrai Python, pas l'alias du Microsoft Store : celui-la repond a "where python" sans rien executer.
python -c "import sys" >nul 2>nul
if errorlevel 1 goto :programmes
where claude >nul 2>nul
if errorlevel 1 goto :programmes

REM Le profil de l'entreprise : entreprise.py --verifier rend 1 tant qu'il reste a remplir.
python "%RACINE%\scripts\entreprise.py" --verifier >nul 2>nul
if errorlevel 1 goto :installation

set "S_EVE="
set "S_CLARA="
set "S_ESTIMATEUR="
set "S_DESSINATEUR="
set "S_ERIC="
set "S_INGENIEUR="
set "S_AVOCAT="
set "S_NOTAIRE="
for /f "usebackq delims=" %%S in (`python "%RACINE%\scripts\entreprise.py" --sessions 2^>nul`) do set "S_%%S=1"
if defined S_EVE goto :sessions_lues
set "S_EVE=1"
set "S_CLARA=1"
set "S_ESTIMATEUR=1"
set "S_DESSINATEUR=1"
set "S_ERIC=1"
:sessions_lues

set "CLARA_BAT="
if defined S_CLARA for %%F in ("%RACINE%\Charg* de projet.bat") do set "CLARA_BAT=%%~fF"
set "ESTIMATEUR="
if defined S_ESTIMATEUR if exist "C:\Dev\Metres" set "ESTIMATEUR=%RACINE%\Estimateur\Estimateur.bat"
set "JESSICA="
if defined S_DESSINATEUR if exist "C:\Dev\Dessinateur\CLAUDE.md" set "JESSICA=%RACINE%\Dessinateur\_Jessica.bat"
set "ERIC="
if defined S_ERIC set "ERIC=%RACINE%\Eric\Eric.bat"
set "PAUL="
if defined S_INGENIEUR set "PAUL=%RACINE%\Ingenieur\Ingenieur.bat"
set "HELENE="
if defined S_AVOCAT set "HELENE=%RACINE%\Avocat\Avocat.bat"
set "GABRIEL="
if defined S_NOTAIRE set "GABRIEL=%RACINE%\Notaire\Notaire.bat"

echo.
echo   Equipe IA - les sessions Claude de ce poste - %USERNAME%
echo   ------------------------------------------------------
call :ligne "Eve, l'Adjointe" "%RACINE%\Adjointe.bat"
call :ligne "Clara, la chargee de projet" "%CLARA_BAT%"
call :ligne "Jessica, la Dessinatrice" "%JESSICA%"
call :demande "Paul, l'Ingenieur en structure" "%PAUL%"
call :ligne "Mathieu, l'Estimateur" "%ESTIMATEUR%"
call :ligne "Eric, le comptable des projets" "%ERIC%"
call :demande "Helene, l'Avocate" "%HELENE%"
call :demande "Gabriel, le Notaire" "%GABRIEL%"
echo.
if /i "%~1"=="--voir" goto :fin_voir

echo   [1/3]
call "%RACINE%\scripts\qui.bat"
echo.
if defined QUI set "EQUIPE_QUI=%QUI%"
if defined QUI echo   Bonjour %QUI%. Chaque fenetre le saura, sans le redemander.
if not defined QUI echo   Pas de reponse - chaque fenetre demandera elle-meme qui est devant le poste.

echo.
echo   [2/3] Mise a jour de Claude Code, une seule fois pour toutes...
call claude update
set "EQUIPE_MAJ=1"

echo.
echo   [3/3] Ouverture des fenetres.
echo.

start "Adjointe" "%RACINE%\Adjointe.bat"
if not defined CLARA_BAT goto :sans_clara
if not exist "%CLARA_BAT%" goto :sans_clara
timeout /t 4 /nobreak >nul
start "Charge de projet" "%CLARA_BAT%"
:sans_clara
if not defined JESSICA goto :sans_jessica
if not exist "%JESSICA%" goto :sans_jessica
timeout /t 4 /nobreak >nul
start "Dessinatrice" "%JESSICA%"
:sans_jessica
if not defined PAUL goto :sans_paul
if not exist "%PAUL%" goto :sans_paul
timeout /t 4 /nobreak >nul
start "Ingenieur" "%PAUL%"
:sans_paul
if not defined ESTIMATEUR goto :sans_estimateur
if not exist "%ESTIMATEUR%" goto :sans_estimateur
timeout /t 4 /nobreak >nul
start "Estimateur" "%ESTIMATEUR%"
:sans_estimateur
if not defined ERIC goto :sans_eric
if not exist "%ERIC%" goto :sans_eric
timeout /t 4 /nobreak >nul
start "Eric" "%ERIC%"
:sans_eric
if not defined HELENE goto :sans_helene
if not exist "%HELENE%" goto :sans_helene
timeout /t 4 /nobreak >nul
start "Avocate" "%HELENE%"
:sans_helene
if not defined GABRIEL goto :sans_gabriel
if not exist "%GABRIEL%" goto :sans_gabriel
timeout /t 4 /nobreak >nul
start "Notaire" "%GABRIEL%"
:sans_gabriel

echo   Les fenetres sont ouvertes. Celle-ci se ferme dans 10 secondes.
timeout /t 10 >nul
exit /b 0

:ligne
if "%~2"=="" goto :ligne_absente
if not exist "%~2" goto :ligne_absente
echo     ouvre       : %~1
exit /b 0
:ligne_absente
echo     manque      : %~1 - pas sur ce poste
exit /b 0

:demande
if "%~2"=="" goto :demande_seulement
if not exist "%~2" goto :ligne_absente
echo     ouvre       : %~1
exit /b 0
:demande_seulement
echo     sur demande : %~1 - Eve l'ouvre quand on le lui demande
exit /b 0

:fin_voir
echo   --voir : rien n'est ouvert.
exit /b 0

REM ---------------------------------------------------------------------------
REM L'installation : le profil de l'entreprise reste a remplir. Seule Eve
REM s'ouvre, et son lanceur ouvre INSTALLER.md, sans veille ni /matin.
:installation
echo.
echo   Le profil de l'entreprise reste a remplir : profil_entreprise.json.
echo   Seule Eve s'ouvre, sur l'installation - INSTALLER.md. Le reste de
echo   l'equipe s'ouvrira une fois le profil rempli.
echo.
if /i "%~1"=="--voir" goto :fin_voir
start "Adjointe" "%RACINE%\Adjointe.bat"
exit /b 0

:introuvable
echo.
echo   Adjointe.bat est introuvable a cote de ce fichier :
echo   %RACINE%
echo.
pause
exit /b 1

REM ---------------------------------------------------------------------------
REM Il manque Python ou Claude Code : seule Eve s'ouvre. Son lanceur lance
REM l'installateur, qui demande avant d'installer, puis ouvre l'installation.
:programmes
echo.
echo   Il manque des programmes sur ce poste : Python ou Claude Code.
echo   Seule Eve s'ouvre : son lanceur les installe, puis ouvre l'installation
echo   de l'equipe. Le reste de l'equipe s'ouvrira ensuite.
echo.
if /i "%~1"=="--voir" goto :fin_voir
start "Adjointe" "%RACINE%\Adjointe.bat"
exit /b 0
