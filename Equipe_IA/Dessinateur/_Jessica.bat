@echo off
setlocal
title Jessica, la Dessinatrice - Equipe IA

REM ============================================================================
REM  _Jessica.bat - ouvre Jessica, la Dessinatrice, dans cette fenetre : une
REM  session Claude Code a part, pour les plans 2D et le 3D. Ce lanceur vit avec
REM  la trousse CAO, dans le dossier partage. Il ouvre Claude Code dans l'atelier
REM  local du poste, C:\Dev\Dessinateur : _ENV, _PROJETS et .claude y restent, et
REM  son CLAUDE.md local renvoie a la trousse et au profil de l'entreprise,
REM  _ENTREPRISE\JESSICA.md. Ainsi, aucun CLAUDE.md, skill ni serveur MCP du
REM  dossier d'Eve ne se charge dans la session de Jessica.
REM  Opus 5.5, effort max, autonomie si le profil l'active.
REM
REM  Ce fichier commence par _ : il ne part jamais avec la trousse CAO partagee.
REM  _Jessica.bat /essai : dit ce qui est en place, sans rien lancer.
REM
REM  Aucun caractere accentue dans ce fichier, fins de ligne CRLF, aucun octet de
REM  controle. Tout appel a claude passe par call. Ne pas modifier ce fichier
REM  pendant qu'une session qu'il a lancee est ouverte, sur aucun poste : cmd
REM  reprend un .bat a son ancien decalage en octets.
REM ============================================================================

set "TROUSSE=%~dp0"
set "EQUIPE_IA=%~dp0.."
set "ATELIER=C:\Dev\Dessinateur"
if not exist "%TROUSSE%_ENTREPRISE\JESSICA.md" goto :pas_de_trousse
if not exist "%TROUSSE%CLAUDE.md" goto :pas_de_trousse
if not exist "%ATELIER%\CLAUDE.md" goto :pas_d_atelier
cd /d "%ATELIER%"
if errorlevel 1 goto :pas_d_atelier

if /i "%~1"=="/essai" goto :essai

where claude >nul 2>nul
if errorlevel 1 goto :pas_de_claude

set "PYTHONUTF8=1"
REM Les deux variables que les scripts de dessin attendent, posees ici quand l'atelier
REM a son environnement : le navigateur de Playwright et la bibliotheque model-viewer.
if exist "%ATELIER%\_ENV\pw" set "PLAYWRIGHT_BROWSERS_PATH=%ATELIER%\_ENV\pw"
if exist "%ATELIER%\_ENV\mv\node_modules\@google\model-viewer\dist\model-viewer.min.js" set "MV=%ATELIER%\_ENV\mv\node_modules\@google\model-viewer\dist\model-viewer.min.js"
set "CLAUDE_CODE_EFFORT_LEVEL=max"
set "CLAUDE_CODE_SUBAGENT_MODEL=claude-opus-5-5"

echo.
echo   ============================================================
echo      JESSICA, LA DESSINATRICE - EQUIPE IA
echo.
echo      Les plans 2D et le 3D : pour un client sans plan, ou a la
echo      demande du bureau. Des plans preliminaires, sans sceau.
echo   ============================================================
echo.

echo   [1/3]
call "%~dp0..\scripts\qui.bat"
echo.
if defined QUI echo   Bonjour %QUI%.
if not defined QUI echo   Pas de reponse - la session demarre sans identification.

echo.
echo   [2/3] Mise a jour de Claude Code...
if defined EQUIPE_MAJ goto :maj_faite
call claude update
if errorlevel 1 echo   Mise a jour impossible - on continue quand meme. Une autre session Claude est peut-etre ouverte.
:maj_faite

echo.
set "AUTONOMIE="
REM L'autonomie (sans demande de permission) : seulement si le profil l'active, "autonomie": true.
python "%~dp0..\scripts\entreprise.py" --autonomie >nul 2>nul
if not errorlevel 1 set "AUTONOMIE=--dangerously-skip-permissions"
if defined AUTONOMIE echo   [3/3] Demarrage : Opus 5.5, effort MAX, autonomie complete.
if not defined AUTONOMIE echo   [3/3] Demarrage : Opus 5.5, effort MAX, avec les demandes de permission.
echo        Atelier : %ATELIER%
echo        Trousse : %TROUSSE%
echo.

if not defined QUI goto :sans_nom
call claude %AUTONOMIE% --model claude-opus-5-5 --effort max "Bonjour Jessica, c'est %QUI%. Lis ton CLAUDE.md, puis le profil qu'il nomme en entier, la trousse et ton savoir vivant, annonce-toi a l'equipe, lis le fil, fais la tache qui t'y est dite d'avance ; rien pour toi, dis-le a Eve au fil, puis mets-toi en veille."
goto :fin

:sans_nom
call claude %AUTONOMIE% --model claude-opus-5-5 --effort max "Bonjour Jessica. Lis ton CLAUDE.md, puis le profil qu'il nomme en entier, la trousse et ton savoir vivant, annonce-toi a l'equipe, lis le fil, fais la tache qui t'y est dite d'avance ; rien pour toi, dis-le a Eve au fil, puis mets-toi en veille."

:fin
echo.
echo   Session terminee.
echo.
echo   Avant de fermer : la passation au fil, et le savoir de la
echo   dessinatrice ont-ils ete mis a jour ?
echo.
pause
exit /b 0

:essai
echo.
echo   ESSAI - rien n'est lance.
echo        Trousse : %TROUSSE%
echo        Atelier : %CD%
if exist "%ATELIER%\_ENV\venv\Scripts\python.exe" echo        _ENV     : present
if not exist "%ATELIER%\_ENV\venv\Scripts\python.exe" echo        _ENV     : ABSENT
if exist "%ATELIER%\_PROJETS" echo        _PROJETS : present
if not exist "%ATELIER%\_PROJETS" echo        _PROJETS : ABSENT
if exist "%ATELIER%\.claude\settings.json" echo        .claude  : present
if not exist "%ATELIER%\.claude\settings.json" echo        .claude  : ABSENT
where claude >nul 2>nul
if errorlevel 1 echo        claude   : INTROUVABLE
if not errorlevel 1 echo        claude   : present
echo   ESSAI termine.
exit /b 0

:pas_de_trousse
echo.
echo   La trousse de la Dessinatrice est introuvable ou incomplete :
echo   il lui faut CLAUDE.md et _ENTREPRISE\JESSICA.md, dans %TROUSSE%
echo.
pause
exit /b 1

:pas_d_atelier
echo.
echo   L'atelier local de la Dessinatrice est introuvable : il faut
echo   %ATELIER%, avec son CLAUDE.md - voir la MARCHE A SUIVRE, dans
echo   Fichiers vivants\Ordis\Jessica - trousse a installer.
echo.
pause
exit /b 1

:pas_de_claude
echo.
echo   La commande claude est introuvable : Claude Code n'est pas installe sur ce poste,
echo   ou le PATH n'est pas a jour - ouvrir une nouvelle session Windows, ou reinstaller.
echo.
pause
exit /b 1
