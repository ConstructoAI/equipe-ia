@echo off
setlocal
title Equipe IA - le reveil du matin

REM ============================================================================
REM  Equipe IA - reveil.bat - le reveil du matin, au Serveur local seulement.
REM
REM  Facultatif : il ne sert que la ou l'entreprise a un Serveur local, l'ordinateur
REM  ou l'equipe reste ouverte - le poste du profil qui porte "serveur_local". Une
REM  tache planifiee le lance les jours de semaine, a l'heure choisie avec le
REM  Repondant - INSTALLER.md, la marche du Serveur local :
REM
REM    schtasks /create /tn "EquipeIA\Equipe IA - reveil" /sc weekly
REM             /d MON,TUE,WED,THU,FRI /st 06:20 /tr "<ce fichier, entre guillemets>"
REM
REM  Ce qu'il ouvre : Eve, puis Clara, puis Eric, a dix minutes d'intervalle - le
REM  travail du matin. Les autres - Jessica, Paul, Mathieu, Helene, Gabriel -
REM  s'ouvrent sur la demande de la personne, par Eve : python
REM  scripts\ouvrir_collegue.py NOM --ouvrir.
REM
REM  - Sans question : EQUIPE_QUI est la personne dont le Serveur local tient le
REM    fond, d'apres le profil ; chaque lanceur la reprend sans redemander.
REM  - Une seule mise a jour de Claude Code, avant d'ouvrir Eve.
REM  - Une session deja ouverte est sautee, et dite.
REM  - Les jours de semaine seulement : la tache peut rattraper un reveil manque,
REM    et un vendredi manque ne doit pas ouvrir l'equipe le samedi.
REM  - "Equipe IA - reveil.bat" --voir : montre ce qu'il ouvrirait, sans rien ouvrir.
REM  - Il demande l'autonomie au profil, "autonomie": true : sans elle, il ouvre quand meme,
REM    et chaque session attend la permission de la personne - il le dit.
REM  - Aucun caractere accentue, fins de ligne CRLF, aucun octet de controle.
REM ============================================================================

set "RACINE=%~dp0"
if "%RACINE:~-1%"=="\" set "RACINE=%RACINE:~0,-1%"
if not exist "%RACINE%\scripts\entreprise.py" goto :introuvable

python "%RACINE%\scripts\entreprise.py" --est-serveur >nul 2>nul
if errorlevel 1 goto :pas_serveur

set "CLARA_BAT="
for %%F in ("%RACINE%\Charg* de projet.bat") do set "CLARA_BAT=%%~fF"
set "ERIC=%RACINE%\Eric\Eric.bat"
set "ATTENTE=600"
if /i "%~1"=="--voir" goto :voir

set "JOUR="
for /f "usebackq delims=" %%D in (`powershell -NoProfile -Command "[int](Get-Date).DayOfWeek"`) do set "JOUR=%%D"
if "%JOUR%"=="0" goto :fin_de_semaine
if "%JOUR%"=="6" goto :fin_de_semaine

set "EQUIPE_QUI="
for /f "usebackq delims=" %%Q in (`python "%RACINE%\scripts\entreprise.py" --qui-du-serveur 2^>nul`) do set "EQUIPE_QUI=%%Q"
set "EQUIPE_MAJ=1"

echo.
echo   Reveil de l'equipe IA - Serveur local : Eve, puis Clara et Eric, a 10 minutes d'intervalle.
echo   Les autres s'ouvrent sur demande, par Eve. Une session deja ouverte est sautee.
python "%RACINE%\scripts\entreprise.py" --autonomie >nul 2>nul
if errorlevel 1 echo   L'autonomie est eteinte au profil : chaque session attendra la permission de la personne.
echo.
call claude update
python -c "import sys; sys.path.insert(0, r'%RACINE%\scripts'); import ouvrir_collegue as o; sys.exit(3 if o.deja_ouverte(o.RACINE) else 0)"
if errorlevel 3 goto :eve_ouverte
call :ouvrir "Adjointe" "%RACINE%\Adjointe.bat"
goto :apres_eve
:eve_ouverte
echo   %TIME:~0,5%  Eve est deja ouverte : sautee.
:apres_eve
call :attendre
call :collegue clara
call :attendre
call :collegue eric
echo.
echo   Eve, Clara et Eric sont ouverts. Cette fenetre se ferme dans 10 secondes.
timeout /t 10 >nul
exit /b 0

:collegue
REM ouvrir_collegue.py saute une collegue deja ouverte et lui passe EQUIPE_QUI.
echo   %TIME:~0,5%  %~1 :
python "%RACINE%\scripts\ouvrir_collegue.py" %~1 --ouvrir
exit /b 0

:ouvrir
if "%~2"=="" goto :manque
if not exist "%~2" goto :manque
echo   %TIME:~0,5%  ouvre  : %~1
start "%~1" "%~2"
exit /b 0
:manque
echo   %TIME:~0,5%  manque : %~1 - pas sur ce poste
exit /b 0

:attendre
timeout /t %ATTENTE% /nobreak >nul
exit /b 0

:voir
echo.
echo   Le reveil ouvrirait, a 10 minutes d'intervalle :
call :ligne "Eve, l'Adjointe" "%RACINE%\Adjointe.bat"
call :ligne "Clara, la chargee de projet" "%CLARA_BAT%"
call :ligne "Eric, le comptable des projets" "%ERIC%"
echo   Les autres - Jessica, Paul, Mathieu, Helene, Gabriel : sur demande, par Eve.
python "%RACINE%\scripts\entreprise.py" --autonomie >nul 2>nul
if errorlevel 1 echo   L'autonomie est eteinte au profil : chaque session attendrait la permission de la personne.
if not errorlevel 1 echo   L'autonomie est active au profil : les sessions travailleront seules.
echo   --voir : rien n'est ouvert.
exit /b 0

:ligne
if "%~2"=="" goto :ligne_absente
if not exist "%~2" goto :ligne_absente
echo     ouvre   : %~1
exit /b 0
:ligne_absente
echo     manque  : %~1 - pas sur ce poste
exit /b 0

:pas_serveur
echo   Ce poste n'est pas le Serveur local - ou le profil n'en nomme aucun : le reveil
echo   de l'equipe n'y est pas. Rien n'est ouvert.
exit /b 0

:fin_de_semaine
echo   C'est la fin de semaine : le reveil de l'equipe ne se fait que du lundi au vendredi. Rien n'est ouvert.
timeout /t 10 >nul
exit /b 0

:introuvable
echo   Dossier de l'equipe introuvable : scripts\entreprise.py manque a cote de ce fichier.
exit /b 1
