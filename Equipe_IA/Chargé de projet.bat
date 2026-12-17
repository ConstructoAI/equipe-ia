@echo off
setlocal
title Clara, la chargee de projet - Equipe IA

REM ============================================================================
REM  Charge de projet.bat - ouvre Clara, la chargee de projet, dans cette
REM  fenetre : Claude Code, sur le dossier Clara a cote de ce fichier - son
REM  CLAUDE.md, ses scripts -, en Opus 5.5, effort max, autonomie si le profil l'active.
REM  Une Clara par poste, une seule a la fois sur un poste : on lui nomme le projet.
REM
REM    [1/4] Qui est devant le poste ?  scripts\qui.bat, d'apres le profil
REM    [2/4] La mise a jour de Claude Code, sautee quand un autre lanceur l'a faite
REM    [3/4] Outlook, pour les brouillons des demandes de prix
REM    [4/4] Claude Code
REM
REM  Ses courriels sortent en BROUILLONS Outlook : la personne relit et clique
REM  Envoyer. Rien ne part par script.
REM
REM  "Charge de projet.bat" /essai : dit ce qu'il ferait, sans rien lancer.
REM
REM  Aucun caractere accentue dans ce fichier, fins de ligne CRLF, aucun octet de
REM  controle, pas de parenthese dans un echo a l'interieur d'un bloc. Tout appel
REM  a claude passe par call. Ne pas modifier ce fichier pendant qu'une session
REM  qu'il a lancee est ouverte : cmd reprend un .bat a son ancien decalage en
REM  octets. Le lancer toujours par le meme chemin : Claude Code range sa memoire
REM  et ses conversations par chemin de projet.
REM ============================================================================

for %%D in ("%~dp0Clara") do set "CLARA=%%~fD"
if not exist "%CLARA%\CLAUDE.md" goto :pas_de_clara
cd /d "%CLARA%"
if errorlevel 1 goto :pas_de_clara
set "ESSAI="
if /i "%~1"=="/essai" set "ESSAI=1"

if defined ESSAI goto :claude_ok
where claude >nul 2>nul
if errorlevel 1 goto :pas_de_claude
:claude_ok

echo.
echo   ============================================================
echo      CLARA, LA CHARGEE DE PROJET - EQUIPE IA
echo.
echo      Clara tient les dossiers de chantier, un a la fois :
echo      nommez-lui le projet. Elle lit et propose ; vous tranchez.
echo   ============================================================
echo.

echo   [1/4]
call "%~dp0scripts\qui.bat"
echo.
if defined QUI echo   Bonjour %QUI%.
if not defined QUI echo   Pas de reponse - Clara demandera elle-meme a qui elle parle.

echo.
echo   [2/4] Mise a jour de Claude Code...
if defined ESSAI goto :maj_faite
if defined EQUIPE_MAJ goto :maj_faite
call claude update
if errorlevel 1 echo   Mise a jour impossible - on continue quand meme. Une autre session Claude est peut-etre ouverte.
:maj_faite

echo.
echo   [3/4] Ouverture d'Outlook, pour les brouillons des demandes de prix...
if defined ESSAI goto :outlook_fait
python "%~dp0scripts\check_setup.py" --lancer
if errorlevel 1 echo   Outlook n'a pas repondu - on continue quand meme. Une fenetre attend peut-etre une action a l'ecran.
:outlook_fait

echo.
set "AUTONOMIE="
REM L'autonomie (sans demande de permission) : seulement si le profil l'active, "autonomie": true.
python "%~dp0scripts\entreprise.py" --autonomie >nul 2>nul
if not errorlevel 1 set "AUTONOMIE=--dangerously-skip-permissions"
if defined AUTONOMIE echo   [4/4] Demarrage : Opus 5.5, effort MAX, autonomie complete.
if not defined AUTONOMIE echo   [4/4] Demarrage : Opus 5.5, effort MAX, avec les demandes de permission.
echo        Dossier : %CLARA%
echo.
if defined ESSAI goto :fin_essai
if not defined QUI goto :sans_nom
call claude %AUTONOMIE% --model claude-opus-5-5 --effort max "Bonjour Clara, c'est %QUI%."
goto :fin

:sans_nom
call claude %AUTONOMIE% --model claude-opus-5-5 --effort max "Bonjour Clara."

:fin
echo.
echo   Session terminee.
echo.
echo   Avant de fermer : la mise a jour du fichier vivant du projet,
echo   avec ce qui s'est decide aujourd'hui, a-t-elle ete demandee ?
echo.
pause
exit /b 0

:fin_essai
echo   /essai : rien n'a ete lance.
exit /b 0

:pas_de_clara
echo.
echo   Le dossier de travail de Clara est introuvable ou incomplet :
echo   il lui faut CLAUDE.md, dans %CLARA%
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
