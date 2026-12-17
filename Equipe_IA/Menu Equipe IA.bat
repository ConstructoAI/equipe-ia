@echo off
setlocal
title Equipe IA - le menu

REM ============================================================================
REM  Menu Equipe IA.bat - ouvre le menu d'entree de l'equipe dans le navigateur :
REM  Menu Equipe IA.html, servi sur CE poste seulement par scripts\menu_equipe.py.
REM  Ses boutons ouvrent Eve, l'equipe du poste ou un membre, chacun dans sa
REM  fenetre, et affichent les documents de la trousse.
REM
REM  - Garder cette fenetre ouverte tant qu'on se sert du menu ; la fermer
REM    l'arrete. Il s'arrete seul apres quatre heures sans demande.
REM  - Sans Python sur le poste, la page s'ouvre seule : elle dit de
REM    double-cliquer sur Adjointe.bat, qui installe ce qui manque.
REM  - "Menu Equipe IA.bat" --voir : ce qu'il servirait, sans rien ouvrir.
REM  - Aucun caractere accentue, fins de ligne CRLF, aucun octet de controle.
REM ============================================================================

cd /d "%~dp0"
if not exist "Menu Equipe IA.html" goto :introuvable
python -c "import sys" >nul 2>nul
if errorlevel 1 goto :sans_python
python scripts\menu_equipe.py %*
exit /b 0

:sans_python
echo.
echo   Python manque sur ce poste : le menu s'ouvre sans ses boutons.
echo   Double-cliquer sur Adjointe.bat : il installe ce qui manque.
echo.
start "" "%~dp0Menu Equipe IA.html"
timeout /t 8 >nul
exit /b 1

:introuvable
echo.
echo   Menu Equipe IA.html est introuvable a cote de ce fichier.
echo.
pause
exit /b 1
