@echo off
rem Ouvre Claude Code dans ce dossier, avec Claude Opus 5.5 en effort maximal, et reprend le travail de la trousse.
rem Portable : le dossier peut etre copie, renomme ou partage, aucun chemin n'est ecrit en dur.
rem Aucune autorisation n'est contournee : Claude Code applique les reglages de la personne qui lance ce fichier.
chcp 65001 >nul
set PYTHONUTF8=1
pushd "%~dp0"
rem Dans la trousse Equipe IA, Jessica s'ouvre par _Jessica.bat, dans son atelier local : ouverte ici, la session
rem chargerait aussi les consignes d'Eve, le dossier parent, et travaillerait dans le dossier partage.
if exist "..\scripts\entreprise.py" (
  echo Ce dossier fait partie de la trousse Equipe IA : ouvrez Jessica par _Jessica.bat, dans ce meme dossier.
  echo Elle travaille dans son atelier local, C:\Dev\Dessinateur. La marche a suivre est dans
  echo Fichiers vivants\Ordis\Jessica - trousse a installer.
  pause
  popd
  exit /b 1
)
if not exist "3_CONNAISSANCES\STANDARD_MISE_EN_PLAN.md" (
  echo Les fichiers de la trousse sont introuvables a cote de ce lanceur.
  echo Si vous l'ouvrez depuis un .zip, decompressez d'abord toute l'archive, puis relancez-le.
  pause
  exit /b 1
)
where claude >nul 2>nul
if errorlevel 1 (
  echo Claude Code est introuvable sur cet ordinateur.
  echo Installez-le, par exemple avec : npm install -g @anthropic-ai/claude-code
  echo Puis relancez ce fichier.
  pause
  exit /b 1
)
python --version >nul 2>nul
if errorlevel 1 (
  echo Attention : Python 3 est introuvable. Le dessin des plans et du 3D en a besoin.
  echo Claude pourra vous guider pour l'installer.
)
call claude --model claude-opus-5-5 --effort max "Prends connaissance de la trousse en suivant CLAUDE.md. Resume ensuite en cinq lignes les priorites de qualite ouvertes et la derniere entree du journal, puis attends ma demande."
if errorlevel 1 (
  echo.
  echo Claude Code s'est arrete sur une erreur.
  echo Si ce modele n'est pas offert sur votre compte, remplacez claude-opus-5-5 par opus dans ce fichier, avec le Bloc-notes.
  pause
)
popd
