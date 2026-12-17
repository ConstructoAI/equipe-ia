@echo off
REM ============================================================================
REM  qui.bat - "Qui est devant le poste ?" : pose QUI pour le lanceur qui l'appelle.
REM
REM      call "%~dp0scripts\qui.bat"
REM
REM  - EQUIPE_QUI deja posee (par Equipe IA.bat) : on la reprend, sans rien demander.
REM  - Sinon, le menu des personnes du profil (profil_entreprise.json), lu par
REM    scripts\entreprise.py ; sans profil lisible, on demande le prenom.
REM  - Trois essais, puis on rend la main sans nom : un .bat dont l'entree
REM    standard est fermee - lance par un script ou par un tuyau - bouclerait
REM    sans fin sur une invite qui ne lira jamais rien.
REM  - Le prenom rendu ne porte que des lettres et des traits d'union.
REM
REM  Aucun caractere accentue, fins de ligne CRLF, aucun octet de controle.
REM ============================================================================
set "QUI="
if defined EQUIPE_QUI set "QUI=%EQUIPE_QUI%"
if defined QUI goto :eof

setlocal EnableDelayedExpansion
set /a NB=0
for /f "usebackq delims=" %%P in (`python "%~dp0entreprise.py" --personnes-ascii 2^>nul`) do (
  set /a NB+=1
  set "P!NB!=%%P"
)
set "CHOIX="
set /a ESSAIS=0

:demander
set /a ESSAIS+=1
if !ESSAIS! GTR 3 goto :rendre
echo   Qui est devant le poste ?
echo.
if !NB! EQU 0 goto :libre
for /l %%I in (1,1,!NB!) do echo        [%%I] !P%%I!
echo.
set "REP="
set /p "REP=  Votre choix, de 1 a !NB! : "
if not defined REP goto :mauvais
for /l %%I in (1,1,!NB!) do if "!REP!"=="%%I" set "CHOIX=!P%%I!"
if defined CHOIX goto :rendre

:mauvais
echo.
echo   Choix non reconnu.
echo.
goto :demander

:libre
set "REP="
set /p "REP=  Votre prenom : "
if not defined REP goto :mauvais
echo(!REP!| findstr /r /x "[A-Za-z][A-Za-z-]*" >nul
if errorlevel 1 goto :mauvais
set "CHOIX=!REP!"

:rendre
endlocal & set "QUI=%CHOIX%"
goto :eof
