@echo off
setlocal
title Paul, l'Ingenieur en structure - Equipe IA

REM ============================================================================
REM  Ingenieur.bat - ouvre Paul, l'Ingenieur en structure du batiment, dans cette fenetre :
REM  Claude Code, sur ce dossier - son CLAUDE.md, ses reglages -, en Opus 5.5,
REM  effort max, autonomie si le profil l'active.
REM  Il assiste Clara, Jessica et Mathieu : la structure du batiment, etape
REM  par etape, et les calculs reverifies. Ses notes sont preliminaires : aucun
REM  sceau ; la validation reste a un ingenieur mandate par l'entreprise.
REM
REM  Il s'ouvre sur demande : Eve l'ouvre au oui de la personne du poste
REM  - python scripts\ouvrir_collegue.py ingenieur --ouvrir -, ou la personne
REM  double-clique ce fichier. Equipe IA.bat ne l'ouvre que si le poste le
REM  nomme dans ses sessions, au profil de l'entreprise.
REM
REM  Ingenieur.bat /essai : dit ce qu'il ferait, sans rien lancer.
REM
REM  Aucun caractere accentue dans ce fichier, fins de ligne CRLF, aucun octet de
REM  controle. Tout appel a claude passe par call. Ne pas modifier ce fichier
REM  pendant qu'une session qu'il a lancee est ouverte : cmd reprend un .bat a
REM  son ancien decalage en octets.
REM ============================================================================

set "DOSSIER=%~dp0"
if not exist "%DOSSIER%CLAUDE.md" goto :introuvable
cd /d "%DOSSIER%"
if errorlevel 1 goto :introuvable
set "ESSAI="
if /i "%~1"=="/essai" set "ESSAI=1"

if defined ESSAI goto :claude_ok
where claude >nul 2>nul
if errorlevel 1 goto :pas_de_claude
:claude_ok

echo.
echo   ============================================================
echo      PAUL, L'INGENIEUR EN STRUCTURE - EQUIPE IA
echo.
echo      Assiste Clara, Jessica et Mathieu : la structure, etape par
echo      etape, et les calculs reverifies. Notes preliminaires, sans sceau.
echo   ============================================================
echo.

echo   [1/3]
call "%~dp0..\scripts\qui.bat"
echo.
if defined QUI echo   Bonjour %QUI%.
if not defined QUI echo   Pas de reponse - la session demarre sans identification.

echo.
echo   [2/3] Mise a jour de Claude Code...
if defined ESSAI goto :maj_faite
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
echo        Dossier : %DOSSIER%
echo.
if defined ESSAI goto :fin_essai
if not defined QUI goto :sans_nom
call claude %AUTONOMIE% --model claude-opus-5-5 --effort max "Bonjour, c'est %QUI%. Lis ton CLAUDE.md, lis le fil : ta tache y est dite d'avance ; puis annonce-toi a l'equipe de ton poste. Une question passe par Eve, au fil, jamais a l'ecran."
goto :fin

:sans_nom
call claude %AUTONOMIE% --model claude-opus-5-5 --effort max "Bonjour. Lis ton CLAUDE.md, lis le fil : ta tache y est dite d'avance ; puis annonce-toi a l'equipe de ton poste. Une question passe par Eve, au fil, jamais a l'ecran."

:fin
echo.
echo   Session terminee.
echo.
echo   Avant de fermer : la passation au fil, a l'Eve du poste, est-elle faite ?
echo.
pause
exit /b 0

:fin_essai
echo   /essai : rien n'a ete lance.
exit /b 0

:introuvable
echo.
echo   Le dossier est introuvable ou incomplet :
echo   il lui faut CLAUDE.md, dans %DOSSIER%
echo.
pause
exit /b 1

:pas_de_claude
echo.
echo   La commande claude est introuvable : Claude Code n'est pas installe sur ce poste,
echo   ou le PATH n'est pas a jour - ouvrir une nouvelle session Windows, ou lancer
echo   Adjointe.bat, qui installe ce qui manque.
echo.
pause
exit /b 1
