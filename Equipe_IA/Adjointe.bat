@echo off
setlocal
title Eve, l'Adjointe - Equipe IA

REM ============================================================================
REM  Adjointe.bat - ouvre Eve, l'Adjointe, dans cette fenetre : Claude Code, sur
REM  ce dossier, en Opus 5.5, effort max, autonomie si le profil l'active.
REM
REM    [0]   Les programmes du poste : Python, Git, Claude Code, les modules Python.
REM          S'il en manque, l'installateur est lance : il demande, puis installe.
REM    [1/5] Qui est devant le poste ?  scripts\qui.bat, d'apres le profil
REM    [2/5] La mise a jour de Claude Code, sautee quand Equipe IA.bat l'a faite
REM    [3/5] Outlook, puis la veille des courriels, dans sa propre fenetre reduite
REM    [4/5] Le jeton d'Eve pour le serveur MCP du logiciel ; Clara, si ce poste le veut
REM    [5/5] Claude Code, avec /matin
REM
REM  Tant que le profil de l'entreprise reste a remplir (profil_entreprise.json,
REM  "a_remplir"), rien de tout cela ne tourne sur le profil d'exemple : ni veille,
REM  ni Clara, ni /matin. Eve ouvre l'installation, INSTALLER.md, avec les
REM  demandes de permission habituelles de Claude Code.
REM
REM  Adjointe.bat /essai : dit ce qu'il ferait, sans rien lancer ni installer ; s'il
REM  manque des programmes au poste, il montre lesquels.
REM
REM  A savoir avant de retoucher ce fichier :
REM  - Aucun caractere accentue : la page de codes de cmd.exe change selon le
REM    mode de lancement, 850 au double-clic, 65001 depuis PowerShell.
REM  - Fins de ligne CRLF obligatoires : en LF, goto ne retrouve aucune etiquette.
REM  - Aucun octet de controle. Pas de parenthese dans un echo a l'interieur d'un bloc.
REM  - Tout appel a claude passe par call : sans lui, quand claude se resout en
REM    claude.cmd, cmd ne revient jamais.
REM  - Ne pas modifier ce fichier pendant qu'une session qu'il a lancee est
REM    ouverte : cmd reprend un .bat a son ancien decalage en octets, et
REM    relancerait Claude a la fermeture.
REM  - Le lancer toujours par le meme chemin : Claude Code range sa memoire et
REM    ses conversations par chemin de projet.
REM ============================================================================

cd /d "%~dp0"
if not exist "scripts\outlook_mail.py" goto :introuvable
set "ESSAI="
if /i "%~1"=="/essai" set "ESSAI=1"

REM [0] Les programmes du poste : tout est-il la ? Sinon l'installateur, qui demande avant d'installer.
call :programmes
if errorlevel 1 goto :programmes_manquants

echo.
echo   ============================================================
echo      EVE, L'ADJOINTE - EQUIPE IA
echo.
echo      Courriels, dossiers de chantier, comptabilite, calendrier.
echo      Elle prepare et elle montre. C'est vous qui tranchez.
echo   ============================================================
echo.

REM Le profil de l'entreprise : entreprise.py --verifier rend 1 tant qu'il reste a remplir.
set "INSTALLATION="
python scripts\entreprise.py --verifier >nul 2>nul
if errorlevel 1 set "INSTALLATION=1"
if defined INSTALLATION goto :installation

echo   [1/5]
call "%~dp0scripts\qui.bat"
echo.
if defined QUI echo   Bonjour %QUI%.
if not defined QUI echo   Pas de reponse - Eve demandera elle-meme a qui elle parle.

echo.
echo   [2/5] Mise a jour de Claude Code...
if defined ESSAI goto :maj_faite
if defined EQUIPE_MAJ goto :maj_faite
call claude update
if errorlevel 1 echo   Mise a jour impossible - on continue quand meme. Une autre session Claude est peut-etre ouverte.
:maj_faite

echo.
echo   [3/5] Ouverture d'Outlook et veille des courriels...
if defined ESSAI goto :veille_faite
python scripts\check_setup.py --lancer
if errorlevel 1 echo   L'environnement n'est pas au vert - lire le detail ci-dessus. On continue quand meme.
REM La veille range chaque courriel de projet dans le dossier de son chantier, tant
REM que le poste est ouvert. Une seule par poste : une seconde le dit et se referme.
REM Elle ne lance jamais Outlook : Outlook ferme, elle saute ses tours.
REM Savoir si elle tourne : python scripts\classer_courriels.py veille --statut
start "Veille courriels - ne pas fermer" /min python -u scripts\classer_courriels.py veille
echo   Veille des courriels : lancee dans sa propre fenetre, reduite. La laisser ouverte.
:veille_faite

echo.
echo   [4/5] La base de l'entreprise et l'equipe...
call :mcp
call :clara

echo.
set "AUTONOMIE="
REM L'autonomie (sans demande de permission) : seulement si le profil l'active, "autonomie": true.
python "%~dp0scripts\entreprise.py" --autonomie >nul 2>nul
if not errorlevel 1 set "AUTONOMIE=--dangerously-skip-permissions"
if defined AUTONOMIE echo   [5/5] Demarrage : Opus 5.5, effort MAX, autonomie complete.
if not defined AUTONOMIE echo   [5/5] Demarrage : Opus 5.5, effort MAX, avec les demandes de permission.
echo.
if defined ESSAI goto :fin_essai
if not defined QUI goto :sans_nom
call claude %AUTONOMIE% --model claude-opus-5-5 --effort max %SANSMCP% "/matin Bonjour Claude, c'est %QUI%."
goto :fin

:sans_nom
call claude %AUTONOMIE% --model claude-opus-5-5 --effort max %SANSMCP% "/matin"

:fin
exit /b 0

:fin_essai
echo   /essai : rien n'a ete lance.
exit /b 0

REM ---------------------------------------------------------------------------
REM L'installation : le profil de l'entreprise reste a remplir. Aucune veille,
REM aucune equipe, aucun /matin sur un profil d'exemple, et le serveur MCP reste
REM coupe pour cette seance. Claude Code s'ouvre avec ses demandes de permission
REM habituelles, sur la marche a suivre de l'installation.
:installation
echo   Le profil de l'entreprise reste a remplir : profil_entreprise.json.
echo   Eve ouvre l'installation - INSTALLER.md -, sans veille ni /matin.
echo   Ce qui manque au profil : python scripts\entreprise.py --verifier
echo.
if defined ESSAI goto :fin_essai
call claude --model claude-opus-5-5 --effort max --settings {\"disabledMcpjsonServers\":[\"entrepreneur-general\"]} "lis et suis INSTALLER.md"
exit /b 0

:introuvable
echo.
echo   Dossier de travail introuvable : scripts\outlook_mail.py manque a cote de ce fichier.
echo.
pause
exit /b 1

:programmes_manquants
if defined ESSAI exit /b 1
echo.
echo   Il manque encore des programmes sur ce poste.
echo   - Si l'installation vient de se faire : fermer cette fenetre, puis double-cliquer de nouveau
echo     sur Adjointe.bat. Windows ne montre pas toujours un programme neuf a une fenetre deja ouverte.
echo   - Pour voir ce qui manque, sans rien installer : Adjointe.bat /essai
echo.
pause
exit /b 1

REM ---------------------------------------------------------------------------
REM Les programmes du poste. Rend 0 quand Python, Git pour Windows, Claude Code
REM et les modules Python requis sont la. S'il en manque, l'installateur est
REM lance, scripts\installer_poste.ps1 : il dit ce qui manque, demande, puis
REM installe par winget et par pip. Le PATH est ensuite relu au registre, car un
REM programme installe a l'instant n'est pas encore visible de cette fenetre, et
REM tout est reverifie.
:programmes
call :verifier_programmes
if not errorlevel 1 exit /b 0
if defined ESSAI goto :programmes_essai
echo.
echo   Il manque des programmes sur ce poste : l'installateur s'en occupe.
if not exist "scripts\installer_poste.ps1" exit /b 1
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\installer_poste.ps1"
call :relire_path
call :verifier_programmes
exit /b
:programmes_essai
echo.
echo   /essai : il manque des programmes sur ce poste - l'installateur serait lance. Voici ce qu'il voit,
echo   sans rien installer :
if exist "scripts\installer_poste.ps1" powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\installer_poste.ps1" -Voir
exit /b 1

:verifier_programmes
REM Le vrai Python, pas l'alias du Microsoft Store : celui-la repond a "where python" sans rien executer.
python -c "import sys" >nul 2>nul
if errorlevel 1 exit /b 1
where git >nul 2>nul
if errorlevel 1 exit /b 1
where claude >nul 2>nul
if errorlevel 1 exit /b 1
python -c "import win32com.client, pypdf, openpyxl, PIL" >nul 2>nul
if errorlevel 1 exit /b 1
exit /b 0

:relire_path
for /f "usebackq delims=" %%P in (`powershell -NoProfile -Command "[Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User')"`) do set "PATH=%%P"
exit /b 0

REM ---------------------------------------------------------------------------
REM Le serveur MCP du logiciel : .mcp.json le declare, et Claude Code y entre
REM avec le jeton d'Eve, variable EG_JETON, lu dans acces_base.env par
REM scripts\acces_base.py --jeton-mcp : la seule source, jamais affichee. Elle
REM n'est posee que pour cette seance. Sans jeton valable, le serveur est
REM desactive pour la seance, sans rien demander. Au premier lancement avec un
REM jeton, Claude Code demande d'approuver le serveur : choisir "Use this MCP
REM server". Ce serveur peut ECRIRE dans la base : ses regles sont dans CLAUDE.md.
:mcp
set "SANSMCP="
if defined ESSAI goto :mcp_essai
set "JETONMCP="
for /f "usebackq delims=" %%J in (`python scripts\acces_base.py --jeton-mcp 2^>nul`) do set "JETONMCP=%%J"
if defined JETONMCP set "EG_JETON=%JETONMCP%"
if not defined JETONMCP set "SANSMCP=--settings {\"disabledMcpjsonServers\":[\"entrepreneur-general\"]}"
set "JETONMCP="
if defined SANSMCP echo        Serveur MCP : aucun jeton d'Eve valable sur ce poste - Claude demarre sans lui.
if not defined SANSMCP echo        Serveur MCP : la base de l'entreprise, avec le jeton d'Eve.
exit /b
:mcp_essai
echo        Serveur MCP : le jeton d'Eve serait lu par scripts\acces_base.py.
exit /b

REM ---------------------------------------------------------------------------
REM Clara avec Eve : sur les postes qui le veulent, ceux ou existe le fichier
REM LOCALAPPDATA\EquipeIA\ouvrir_clara.txt - un par poste, hors du dossier
REM partage ; le retirer arrete -, l'Adjointe ouvre Clara dans sa propre fenetre
REM juste avant de demarrer. Le nom choisi a l'etape [1/5] lui passe par
REM EQUIPE_QUI. Une seule Clara a la fois sur un poste.
:clara
if not exist "%LOCALAPPDATA%\EquipeIA\ouvrir_clara.txt" exit /b
set "CLARA_BAT="
for %%F in ("Charg* de projet.bat") do set "CLARA_BAT=%%~fF"
if not defined CLARA_BAT exit /b
if defined ESSAI goto :clara_essai
powershell -NoProfile -Command "if (Get-CimInstance Win32_Process | Where-Object { $_.Name -eq 'cmd.exe' -and $_.CommandLine -like '*de projet.bat*' }) { exit 3 } else { exit 0 }"
if errorlevel 3 goto :clara_deja
setlocal
if defined QUI set "EQUIPE_QUI=%QUI%"
set "EQUIPE_MAJ=1"
start "Charge de projet" "%CLARA_BAT%"
endlocal
echo        Clara : ouverte dans sa propre fenetre.
exit /b
:clara_deja
echo        Clara : une fenetre de Clara est deja ouverte sur ce poste.
exit /b
:clara_essai
echo        Clara : serait ouverte dans sa propre fenetre.
exit /b
