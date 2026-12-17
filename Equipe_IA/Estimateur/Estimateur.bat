@echo off
setlocal
title Mathieu, l'Estimateur - Equipe IA

REM ============================================================================
REM  Estimateur.bat - ouvre Mathieu, l'Estimateur, dans cette fenetre : Claude Code,
REM  sur ce dossier - son CLAUDE.md, ses profils d'agents dans .claude\agents,
REM  ses outils -, en Opus 5.5, effort max, autonomie si le profil l'active. Les metres, en
REM  QUANTITES seulement : jamais un prix. Son savoir vivant, qu'il lit en
REM  entier au demarrage : ..\Clara\SAVOIR_ESTIMATEUR.md.
REM
REM  Estimateur.bat /essai : dit ce qu'il ferait, sans rien lancer.
REM
REM  Aucun caractere accentue dans ce fichier, fins de ligne CRLF, aucun octet de
REM  controle. Tout appel a claude passe par call. Ne pas modifier ce fichier
REM  pendant qu'une session qu'il a lancee est ouverte : cmd reprend un .bat a
REM  son ancien decalage en octets.
REM ============================================================================

set "ESTIMATEUR=%~dp0"
if not exist "%ESTIMATEUR%CLAUDE.md" goto :pas_d_estimateur
cd /d "%ESTIMATEUR%"
if errorlevel 1 goto :pas_d_estimateur
set "ESSAI="
if /i "%~1"=="/essai" set "ESSAI=1"

if defined ESSAI goto :claude_ok
where claude >nul 2>nul
if errorlevel 1 goto :pas_de_claude
:claude_ok

echo.
echo   ============================================================
echo      MATHIEU, L'ESTIMATEUR - EQUIPE IA
echo.
echo      Les metres, en QUANTITES seulement, aux formules de
echo      l'entreprise : sa tache lui est dite au fil, par Clara.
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
echo        Dossier : %ESTIMATEUR%
echo.
if defined ESSAI goto :fin_essai
if not defined QUI goto :sans_nom
call claude %AUTONOMIE% --model claude-opus-5-5 --effort max "Bonjour, c'est %QUI%. Lis ton savoir vivant, puis suis Au demarrage de ton CLAUDE.md : annonce-toi a l'equipe, lis le fil, fais la tache qui t'y est dite d'avance ; rien pour toi, dis-le a Eve au fil, puis mets-toi en veille."
goto :fin

:sans_nom
call claude %AUTONOMIE% --model claude-opus-5-5 --effort max "Bonjour. Lis ton savoir vivant, puis suis Au demarrage de ton CLAUDE.md : annonce-toi a l'equipe, lis le fil, fais la tache qui t'y est dite d'avance ; rien pour toi, dis-le a Eve au fil, puis mets-toi en veille."

:fin
echo.
echo   Session terminee.
echo.
pause
exit /b 0

:fin_essai
echo   /essai : rien n'a ete lance.
exit /b 0

:pas_d_estimateur
echo.
echo   Le dossier de Mathieu, l'Estimateur, est introuvable ou incomplet :
echo   il lui faut CLAUDE.md, dans %ESTIMATEUR%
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
