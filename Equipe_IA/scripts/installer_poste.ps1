# installer_poste.ps1 - Equipe IA : les programmes dont un poste a besoin.
#
#   Adjointe.bat le lance de lui-meme quand il manque un programme au poste. A la main, depuis Equipe_IA :
#     powershell -NoProfile -ExecutionPolicy Bypass -File scripts\installer_poste.ps1            verifie, demande, installe
#     powershell -NoProfile -ExecutionPolicy Bypass -File scripts\installer_poste.ps1 -Voir      verifie seulement
#     ... -Oui          installe ce qui manque sans poser la question (un poste prepare par un technicien)
#     ... -AvecNode     installe aussi Node.js (facultatif)
#     ... -Simuler "python,git,claude,modules,node"   fait comme si ces elements manquaient, sans rien installer :
#                                                     montre les commandes qui seraient lancees (pour un essai)
#
# Ce qu'il installe, par winget (le gestionnaire de paquets de Windows), puis par pip :
#   - Python 3            : tous les outils de l'equipe
#   - Git pour Windows    : Claude Code s'en sert sous Windows (Git Bash)
#   - Claude Code         : les sessions de l'equipe
#   - les modules Python  : requirements.txt (pywin32, pypdf, openpyxl, pillow, pymupdf, extract-msg, python-docx,
#                           numpy, scipy)
#   - Node.js, sur demande : l'import d'un classeur dans une soumission
# Ce qu'il ne peut PAS installer, et qu'il verifie seulement :
#   - Outlook classique (Microsoft 365) : il faut la licence de l'entreprise ; la nouvelle application "Outlook" du
#     Microsoft Store ne convient pas ;
#   - OneDrive, qui vient avec Windows : il doit tourner et synchroniser le dossier partage.
# Il n'installe rien sans le dire, ne touche a aucun reglage de l'entreprise et n'ecrit aucun secret.
# Apres lui : ouvrir une NOUVELLE fenetre, taper "claude" pour se connecter au compte Claude, puis Adjointe.bat.
#
# ASCII seulement, sans accent : Windows PowerShell 5.1 lit un .ps1 sans BOM en ANSI.
# Compatible Windows PowerShell 5.1 : ni "&&", ni operateur ternaire.

param(
    [switch]$Voir,
    [switch]$Oui,
    [switch]$AvecNode,
    [string]$Simuler = ""
)

$ErrorActionPreference = "Continue"
$Racine = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$Faux = @($Simuler.ToLower().Split(",") | ForEach-Object { $_.Trim() } | Where-Object { $_ })
$Simulation = ($Faux.Count -gt 0)

# Les paquets winget. Un seul endroit a changer si un identifiant change.
$Paquets = @{
    python = @{ Id = "Python.Python.3.13"; Nom = "Python 3"
                Plus = @("--override", "/quiet InstallAllUsers=0 PrependPath=1 Include_launcher=1") }
    git    = @{ Id = "Git.Git"; Nom = "Git pour Windows"; Plus = @() }
    claude = @{ Id = "Anthropic.ClaudeCode"; Nom = "Claude Code"; Plus = @() }
    node   = @{ Id = "OpenJS.NodeJS.LTS"; Nom = "Node.js (facultatif)"; Plus = @() }
}
$PythonMinimum = [version]"3.10"

function Ecrire([string]$etat, [string]$quoi, [string]$detail = "") {
    $ligne = "  {0,-8} {1}" -f $etat, $quoi
    if ($detail) { $ligne = $ligne + " - " + $detail }
    Write-Host $ligne
}

function Rafraichir-Chemin {
    # Un programme installe a l'instant n'est pas encore dans le PATH de cette fenetre : on le relit au registre.
    $machine = [Environment]::GetEnvironmentVariable("Path", "Machine")
    $perso = [Environment]::GetEnvironmentVariable("Path", "User")
    $env:Path = (@($machine, $perso) | Where-Object { $_ }) -join ";"
}

function Sortie-De([string]$programme, [string[]]$arguments) {
    # La premiere ligne que rend un programme, ou $null s'il manque ou echoue. Rien ne s'affiche.
    if (-not (Get-Command $programme -ErrorAction SilentlyContinue)) { return $null }
    try {
        $s = & $programme @arguments 2>$null
        if ($LASTEXITCODE -ne 0) { return $null }
        if ($s -is [array]) { $s = $s[0] }
        if ($s) { return ([string]$s).Trim() }
        return $null
    } catch { return $null }
}

function Version-Python {
    # Le vrai Python, pas l'alias du Microsoft Store (qui repond a "where python" sans rien executer).
    if ($Faux -contains "python") { return $null }
    $v = Sortie-De "python" @("-c", "import sys; print('%d.%d.%d' % sys.version_info[:3])")
    if ($v -and ($v -match "^\d+\.\d+\.\d+$")) { return $v }
    return $null
}

function Etat-Des-Programmes {
    $e = [ordered]@{}
    $e.winget = [bool](Get-Command winget -ErrorAction SilentlyContinue)
    $e.python = Version-Python
    $e.pythonTropVieux = $false
    if ($e.python) { $e.pythonTropVieux = ([version]$e.python -lt $PythonMinimum) }
    $e.git = $null
    if (-not ($Faux -contains "git")) { $e.git = Sortie-De "git" @("--version") }
    $e.claude = $null
    if (-not ($Faux -contains "claude")) { $e.claude = Sortie-De "claude" @("--version") }
    $e.node = $null
    if (-not ($Faux -contains "node")) { $e.node = Sortie-De "node" @("--version") }
    # Les modules Python de requirements.txt : ceux que python ne trouve pas.
    $e.modulesAbsents = @()
    if ($Faux -contains "modules") {
        $e.modulesAbsents = @("(simulation)")
    } elseif ($e.python) {
        $code = "import importlib.util as u; m={'win32com':'pywin32','pypdf':'pypdf','openpyxl':'openpyxl','PIL':'pillow','fitz':'pymupdf','extract_msg':'extract-msg','docx':'python-docx','numpy':'numpy','scipy':'scipy'}; print(','.join(p for k,p in m.items() if u.find_spec(k) is None))"
        $absents = Sortie-De "python" @("-c", $code)
        if ($absents) { $e.modulesAbsents = @($absents.Split(",") | Where-Object { $_ }) }
    }
    # Outlook classique : son executable, aux emplacements habituels ou au registre.
    $e.outlook = $null
    $candidats = @()
    foreach ($base in @($env:ProgramFiles, ${env:ProgramFiles(x86)})) {
        if ($base) {
            $candidats += (Join-Path $base "Microsoft Office\root\Office16\OUTLOOK.EXE")
            $candidats += (Join-Path $base "Microsoft Office\Office16\OUTLOOK.EXE")
        }
    }
    try {
        $cle = Get-ItemProperty "HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\OUTLOOK.EXE" -ErrorAction Stop
        if ($cle.'(default)') { $candidats += $cle.'(default)' }
    } catch { }
    foreach ($c in $candidats) { if ($c -and (Test-Path -LiteralPath $c)) { $e.outlook = $c; break } }
    $e.onedrive = [bool](Get-Process OneDrive -ErrorAction SilentlyContinue)
    return $e
}

function Montrer-Etat($e) {
    if ($e.winget) { Ecrire "[ OK ]" "winget" "le gestionnaire de paquets de Windows" }
    else { Ecrire "[manque]" "winget" "installer App Installer depuis le Microsoft Store (https://aka.ms/getwinget)" }
    if ($e.python -and -not $e.pythonTropVieux) { Ecrire "[ OK ]" "Python" $e.python }
    elseif ($e.python) { Ecrire "[ancien]" "Python" ($e.python + " - il faut " + $PythonMinimum + " ou plus recent") }
    else { Ecrire "[manque]" "Python 3" "tous les outils de l'equipe en ont besoin" }
    if ($e.git) { Ecrire "[ OK ]" "Git pour Windows" $e.git } else { Ecrire "[manque]" "Git pour Windows" "Claude Code s'en sert sous Windows" }
    if ($e.claude) { Ecrire "[ OK ]" "Claude Code" $e.claude } else { Ecrire "[manque]" "Claude Code" "les sessions de l'equipe" }
    if ($e.python) {
        if ($e.modulesAbsents.Count -eq 0) { Ecrire "[ OK ]" "Modules Python" "requirements.txt" }
        else { Ecrire "[manque]" "Modules Python" ($e.modulesAbsents -join ", ") }
    } else { Ecrire "[ ... ]" "Modules Python" "apres Python" }
    if ($e.node) { Ecrire "[ OK ]" "Node.js" ($e.node + " (facultatif)") }
    else { Ecrire "[  -  ]" "Node.js" "facultatif : l'import d'un classeur dans une soumission (-AvecNode pour l'installer)" }
    if ($e.outlook) { Ecrire "[ OK ]" "Outlook classique" $e.outlook }
    else { Ecrire "[manque]" "Outlook classique" "il vient avec Microsoft 365 : l'installer avec le compte de l'entreprise" }
    if ($e.onedrive) { Ecrire "[ OK ]" "OneDrive" "il tourne" }
    else { Ecrire "[  !  ]" "OneDrive" "il ne tourne pas : le demarrer et attendre la fin de la synchronisation" }
}

function Lancer-Winget([string]$cle) {
    $p = $Paquets[$cle]
    $arguments = @("install", "-e", "--id", $p.Id, "--source", "winget", "--accept-package-agreements", "--accept-source-agreements") + $p.Plus
    Write-Host ""
    Write-Host ("  >> " + $p.Nom + " : winget " + ($arguments -join " "))
    if ($Simulation) { Write-Host "     (simulation : rien n'est lance)"; return $true }
    & winget @arguments
    $code = $LASTEXITCODE
    Rafraichir-Chemin
    if ($code -ne 0) {
        Write-Host ("     winget a rendu le code " + $code + " pour " + $p.Nom + ".")
        return $false
    }
    return $true
}

function Installer-Modules {
    $req = Join-Path $Racine "requirements.txt"
    Write-Host ""
    Write-Host ("  >> Modules Python : python -m pip install -r " + $req)
    if ($Simulation) { Write-Host "     (simulation : rien n'est lance)"; return $true }
    if (-not (Test-Path -LiteralPath $req)) { Write-Host "     requirements.txt est introuvable."; return $false }
    & python -m pip install --disable-pip-version-check -r $req
    return ($LASTEXITCODE -eq 0)
}

# ------------------------------------------------------------------------------------------------------------------
Write-Host ""
Write-Host "  ============================================================"
Write-Host "     EQUIPE IA - LES PROGRAMMES DE CE POSTE"
Write-Host "  ============================================================"
Write-Host ("  Dossier : " + $Racine)
if ($Simulation) { Write-Host ("  SIMULATION : on fait comme s'il manquait : " + ($Faux -join ", ") + ". Rien ne sera installe.") }
Write-Host ""
Write-Host "  Ce qui est sur ce poste :"
$etat = Etat-Des-Programmes
Montrer-Etat $etat

$aInstaller = @()
if (-not $etat.python -or $etat.pythonTropVieux) { $aInstaller += "python" }
if (-not $etat.git) { $aInstaller += "git" }
if (-not $etat.claude) { $aInstaller += "claude" }
if ($AvecNode -and -not $etat.node) { $aInstaller += "node" }
$modules = ($aInstaller -contains "python") -or ($etat.modulesAbsents.Count -gt 0)

if ($aInstaller.Count -eq 0 -and -not $modules) {
    Write-Host ""
    Write-Host "  Tous les programmes sont la."
} elseif ($Voir) {
    Write-Host ""
    Write-Host "  -Voir : rien n'est installe. Il manque :"
    foreach ($c in $aInstaller) { Write-Host ("    - " + $Paquets[$c].Nom + "   (winget install -e --id " + $Paquets[$c].Id + ")") }
    if ($modules) { Write-Host "    - les modules Python   (python -m pip install -r requirements.txt)" }
} else {
    Write-Host ""
    Write-Host "  A installer :"
    foreach ($c in $aInstaller) { Write-Host ("    - " + $Paquets[$c].Nom) }
    if ($modules) { Write-Host "    - les modules Python de requirements.txt" }
    if ($aInstaller.Count -gt 0 -and -not $etat.winget -and -not $Simulation) {
        Write-Host ""
        Write-Host "  winget manque sur ce poste : rien ne peut s'installer d'ici."
        Write-Host "  1. Installer App Installer depuis le Microsoft Store : https://aka.ms/getwinget"
        Write-Host "  2. Double-cliquer de nouveau sur Adjointe.bat."
        Write-Host "  Ou installer a la main : Python (https://www.python.org/downloads/, en cochant Add python.exe to PATH),"
        Write-Host "  Git (https://git-scm.com/download/win), Claude Code (https://claude.com/claude-code)."
        exit 1
    }
    $accord = $Oui -or $Simulation
    if (-not $accord) {
        Write-Host ""
        $r = Read-Host "  Installer maintenant ? Windows peut demander une autorisation. (o/n)"
        $accord = ($r -match "^(o|oui|y|yes)$")
    }
    if (-not $accord) {
        Write-Host "  Rien n'est installe."
        exit 1
    }
    foreach ($c in $aInstaller) { [void](Lancer-Winget $c) }
    if (-not $Simulation) { Rafraichir-Chemin }
    if ($modules) {
        if ($Simulation -or (Version-Python)) { [void](Installer-Modules) }
        else {
            Write-Host ""
            Write-Host "  Python n'est pas encore visible de cette fenetre : la fermer, puis double-cliquer de nouveau"
            Write-Host "  sur Adjointe.bat pour installer les modules Python."
        }
    }
    if (-not $Simulation) {
        Write-Host ""
        Write-Host "  Apres l'installation :"
        $etat = Etat-Des-Programmes
        Montrer-Etat $etat
    }
}

# ------------------------------------------------------------------------------------------------------------------
$reste = @()
if (-not $Simulation) {
    if (-not $etat.python -or $etat.pythonTropVieux) { $reste += "Python" }
    if (-not $etat.git) { $reste += "Git pour Windows" }
    if (-not $etat.claude) { $reste += "Claude Code" }
    if ($etat.python -and $etat.modulesAbsents.Count -gt 0) { $reste += "des modules Python" }
}
Write-Host ""
if ($reste.Count -gt 0 -and $Voir) {
    Write-Host ("  Il manque : " + ($reste -join ", ") + ". Double-cliquer sur Adjointe.bat pour l'installer.")
} elseif ($reste.Count -gt 0) {
    Write-Host ("  Il manque encore : " + ($reste -join ", ") + ".")
    Write-Host "  Fermer cette fenetre, puis double-cliquer de nouveau sur Adjointe.bat."
} else {
    Write-Host "  La suite :"
    if (-not $etat.outlook -and -not $Simulation) {
        Write-Host "    - installer Outlook classique (Microsoft 365), et l'ouvrir une fois sur la boite de la personne ;"
    }
    Write-Host "    - Adjointe.bat continue de lui-meme (lance a la main : double-cliquer sur Adjointe.bat) ;"
    Write-Host "    - au premier lancement, Claude Code demande de se connecter au compte Claude : suivre l'ecran ;"
    Write-Host "    - tant que le profil de l'entreprise reste a remplir, Eve ouvre l'installation (INSTALLER.md)."
}
Write-Host ""
if ($reste.Count -gt 0) { exit 1 }
exit 0
