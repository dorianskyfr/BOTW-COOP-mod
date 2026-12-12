<#
Session pilotee pas a pas : build, relais, une instance du jeu (dossier de test
neuf ou existant), puis rend la main. Le jeu se pilote ensuite avec
  python tools\drive.py <Name> <commandes...>
Arret : powershell -File tools\run-live.ps1 -Name <Name> -Stop

Usage :
  powershell -File tools\run-live.ps1 -Name live1 [-Dir t_live1] [-NoBuild] [-Defines '-DCOOP_REMOTE_PAD']
Sorties : build\runs\<Name>_game.txt, <Name>_relay.log, <Name>_pilot.log (hors git).
#>
param(
    [Parameter(Mandatory = $true)][string]$Name,
    [string]$Dir = '',
    # Second joueur : nom de son dossier de test (vide = une seule instance).
    [string]$Dir2 = '',
    # Troisieme et quatrieme joueurs (session a 3 ou 4, relais --max-players). Chaque dossier garde son profil coop.
    [string]$Dir3 = '',
    [string]$Dir4 = '',
    # Dossier de test dont on reprend la sauvegarde quand un dossier doit etre cree.
    [string]$From = '',
    [switch]$NoBuild,
    [string]$Defines = '-DCOOP_REMOTE_PAD',
    # Ecran ou ranger les fenetres de jeu (1 = principal, 0 = ne pas y toucher).
    [int]$Screen = 0,
    # Options d'essai du relais, par exemple '--lag 150 --jitter 50' ou '--pretend-version 99'.
    [string]$RelayArgs = '',
    # Mot de passe de session ecrit dans la configuration du mod de chaque joueur (password=) ;
    # -Password2 : celui du second joueur, s'il doit differer. Le relais le recoit par -RelayArgs '--password ...'.
    [string]$Password = '',
    [string]$Password2 = $null,
    # Emulateur : ryujinx (dossiers build\ryu\<Dir>) ou eden (dossiers build\eden\<Dir>, tools\new-eden-dir.ps1).
    # Avec eden, -From peut nommer un dossier de test Ryujinx (sa sauvegarde est recopiee) ou Eden.
    [ValidateSet('ryujinx', 'eden')][string]$Emu = 'ryujinx',
    # Port UDP local du panneau partenaire (desktop_hud_port=) : joueur 1 sur HudPort, joueur 2 sur HudPort+1.
    # 0 = ligne retiree. Ecoute : python tools\hud_listen.py <port>.
    [int]$HudPort = 0,
    # Pseudonymes des joueurs dans l'ordre (J1, J2...), ecrits en nickname_hex= (UTF-8) ; absent = ligne inchangee.
    [string[]]$Nicknames = @(),
    # Lignes cle=valeur de botw-coop.txt pour tous les joueurs (ex. loot_share=0) ; remplacent la meme cle.
    [string[]]$Config = @(),
    [switch]$Stop
)

$ErrorActionPreference = 'Stop'
$project = Split-Path -Parent $PSScriptRoot
# Emplacement de Ryujinx : variable d'environnement COOP_RYUJINX, sinon Documents\Emu-switch.
$ryujinx = if ($env:COOP_RYUJINX) { $env:COOP_RYUJINX } else { Join-Path $env:USERPROFILE 'Documents\Emu-switch\Ryujinx.exe' }
$game    = 'F:\Jeux-Console\Jeux Switch\The Legend of Zelda Breath of the Wild\The Legend of Zelda Breath of the Wild [01007EF00011E000][v0].nsp'
$python  = Join-Path $env:LOCALAPPDATA 'Programs\Python\Python312\python.exe'
$runs    = Join-Path $project 'build\runs'
$pidFile = Join-Path $runs "${Name}_pids.txt"
New-Item -ItemType Directory -Force $runs | Out-Null

if ($Stop) {
    if (Test-Path $pidFile) {
        foreach ($id in (Get-Content $pidFile)) {
            $proc = Get-Process -Id ([int]$id) -ErrorAction SilentlyContinue
            if ($proc -and $proc.ProcessName -match 'Ryujinx|python|eden') {
                Stop-Process -Id $proc.Id -Confirm:$false
                Write-Output "arrete : $($proc.ProcessName) $($proc.Id)"
            }
        }
        Clear-Content $pidFile
    }
    exit 0
}

if (-not $NoBuild) {
    $env:MSYSTEM = 'MSYS'
    $env:COOP_PROJECT = $project
    $env:COOP_DEFINES = $Defines
    & C:\msys64\usr\bin\bash.exe -lc 'IFS=; P=$(cygpath -u $COOP_PROJECT); bash $P/plugin/build.sh $COOP_PROJECT > /tmp/coop_build.log 2>&1; r=$?; grep -E -A6 error: /tmp/coop_build.log | head -n 40; exit $r'
    $rc = $LASTEXITCODE
    Remove-Item Env:COOP_DEFINES -ErrorAction SilentlyContinue
    if ($rc -ne 0) { Write-Output "BUILD ECHOUE ($rc)"; exit 1 }
}

if ($Dir -eq '') { $Dir = "t_$Name" }
. (Join-Path $PSScriptRoot 'new-test-dir.ps1')
. (Join-Path $PSScriptRoot 'new-eden-dir.ps1')

$relayLog = Join-Path $runs "${Name}_relay.log"
# Memoire du serveur : un fichier par essai, garde d'un lancement a l'autre du meme nom.
$stateFile = Join-Path $runs "${Name}_state.json"
$relay = Start-Process $python -ArgumentList ('-u "' + (Join-Path $project 'tools\relay.py') + '" --log "' + $relayLog + '" --state "' + $stateFile + '" ' + $RelayArgs) -PassThru -WindowStyle Hidden
Start-Sleep -Seconds 2
if ($relay.HasExited) { Write-Output 'LE RELAIS NE DEMARRE PAS (port 47800 deja pris ?)'; exit 1 }

$ids = @($relay.Id)
$gamePids = @()
$n = 0
# Liste blanche des drapeaux du banc : regeneree si elle est plus ancienne que ses regles ou que le catalogue.
# (2026-12-12 : celle de build\deploy datait du 2026-11-20 et partageait 811 drapeaux exclus depuis,
# dont les terminaux d'entree et de telechargement.) Le catalogue peut venir du depot principal (worktree).
$sfOut = Join-Path $project 'build\deploy\romfs\botw-coop\sync-flags.bin'
$gd = @((Join-Path $project 'build\gamedata'), (Join-Path $project '..\..\build\gamedata')) | Where-Object { Test-Path (Join-Path $_ 'flags.tsv') } | Select-Object -First 1
if ($gd) {
    $sources = @((Join-Path $PSScriptRoot 'build_sync_flags.py'), (Join-Path $gd 'flags.tsv'), (Join-Path $gd 'quest-local.tsv')) | Where-Object { Test-Path $_ }
    $newest = ($sources | ForEach-Object { (Get-Item $_).LastWriteTime } | Measure-Object -Maximum).Maximum
    if (-not (Test-Path $sfOut) -or (Get-Item $sfOut).LastWriteTime -lt $newest) {
        & python -I (Join-Path $PSScriptRoot 'build_sync_flags.py') (Join-Path $gd 'flags.tsv') $sfOut | Out-Null
        if ($LASTEXITCODE -ne 0) { Write-Output 'LISTE BLANCHE NON REGENEREE (build_sync_flags.py en echec)'; exit 1 }
        Write-Output "liste blanche regeneree : $sfOut"
    }
}
$dirs = @($Dir, $Dir2, $Dir3, $Dir4) | Where-Object { $_ -ne '' }
foreach ($d in $dirs) {
    if ($d -eq '') { continue }
    $n++
    if ($Emu -eq 'eden') {
        $dataDir = Join-Path $project "build\eden\$d"
        if (-not (Test-Path $dataDir)) {
            $dataDir = New-EdenTestDir -Project $project -Name $d
            if ($From -ne '') { Import-EdenSave -Project $project -Dir $dataDir -From $From }
        }
        $modDir = Join-Path $dataDir 'user\load\01007EF00011E000\botw-coop\exefs'
    } else {
        $dataDir = Join-Path $project "build\ryu\$d"
        if (-not (Test-Path $dataDir)) {
            if ($From -ne '') { $dataDir = New-CoopTestDirFromSave -Project $project -Name $d -From $From }
            else { $dataDir = New-CoopTestDir -Project $project -Name $d }
        }
        $modDir = Join-Path $dataDir 'mods\contents\01007ef00011e000\botw-coop\exefs'
    }
    New-Item -ItemType Directory -Force $modDir | Out-Null
    Copy-Item (Join-Path $project 'build\deploy\subsdk9') (Join-Path $modDir 'subsdk9') -Force
    # Fichiers generes depuis la RomFS de l'utilisateur (liste blanche des drapeaux...), hors git.
    $romfsSrc = Join-Path $project 'build\deploy\romfs'
    if (Test-Path $romfsSrc) {
        $romfsDst = Join-Path (Split-Path $modDir -Parent) 'romfs'
        New-Item -ItemType Directory -Force $romfsDst | Out-Null
        Copy-Item (Join-Path $romfsSrc '*') $romfsDst -Recurse -Force
    }
    # Mot de passe de session : remplace la ligne password= de la configuration du mod (aucune si vide).
    $pw = if ($n -eq 2 -and $PSBoundParameters.ContainsKey('Password2')) { $Password2 } else { $Password }
    $cfgDir = Join-Path (Split-Path $modDir -Parent) 'romfs'
    $cfg = Join-Path $cfgDir 'botw-coop.txt'
    $lines = @()
    if (Test-Path $cfg) { $lines = @(Get-Content $cfg | Where-Object { $_ -notmatch '^(password|desktop_hud_port)=' }) }
    if ($pw -ne '') { $lines += "password=$pw" }
    if ($HudPort -gt 0) { $lines += "desktop_hud_port=$($HudPort + $n - 1)" }
    # Avec powershell -File, la liste arrive en une seule chaine « A,B,C » : on la decoupe ici.
    $Nicknames = @($Nicknames | ForEach-Object { $_ -split ',' })
    if ($Nicknames.Count -ge $n -and $Nicknames[$n - 1] -ne '') {
        $hex = -join ([Text.Encoding]::UTF8.GetBytes($Nicknames[$n - 1]) | ForEach-Object { $_.ToString('x2') })
        $lines = @($lines | Where-Object { $_ -notmatch '^nickname_hex=' }) + "nickname_hex=$hex"
    }
    foreach ($kv in @($Config | ForEach-Object { $_ -split ',' } | Where-Object { $_ -match '^[a-z_]+=' })) {
        $key = $kv.Split('=')[0]
        $lines = @($lines | Where-Object { $_ -notmatch "^$key=" }) + $kv
    }
    if ($lines.Count -gt 0) {
        New-Item -ItemType Directory -Force $cfgDir | Out-Null
        $lines | Set-Content $cfg -Encoding ascii
    } elseif (Test-Path $cfg) {
        Clear-Content $cfg
    }
    $suffix = if ($n -eq 1) { '' } else { "$n" }
    $gameOut = Join-Path $runs "${Name}_game$suffix.txt"
    if ($Emu -eq 'eden') {
        # Eden ecrit son journal (avec celui du mod) dans user\log\eden_log.txt : <Name>_game.txt en est
        # un lien dur, pour que les outils lisent le meme fichier qu'avec Ryujinx.
        $edenLog = Join-Path $dataDir 'user\log\eden_log.txt'
        $launched = Get-Date
        # Sorties standard redirigees : lance sans console (hote PowerShell non interactif), Eden fait
        # abort() (0x40000015) avant meme d'ouvrir son journal.
        $p = Start-Process -FilePath (Join-Path $dataDir 'eden.exe') -ArgumentList ('-g "' + $game + '"') -PassThru -RedirectStandardOutput (Join-Path $runs "${Name}_eden$suffix.out.txt") -RedirectStandardError (Join-Path $runs "${Name}_eden$suffix.err.txt")
        # Dossier deja utilise : Eden renomme l'ancien journal et en cree un neuf ; on attend le neuf.
        for ($k = 0; $k -lt 60 -and -not ((Test-Path $edenLog) -and (Get-Item $edenLog).CreationTime -ge $launched.AddSeconds(-1)); $k++) { Start-Sleep -Milliseconds 250 }
        if (Test-Path $gameOut) { Remove-Item $gameOut -Confirm:$false }
        New-Item -ItemType HardLink -Path $gameOut -Target $edenLog | Out-Null
    } else {
        $p = Start-Process -FilePath $ryujinx -ArgumentList ('--root-data-dir "' + $dataDir + '" "' + $game + '"') -PassThru -RedirectStandardOutput $gameOut -RedirectStandardError (Join-Path $runs "${Name}_game$suffix.err.txt")
    }
    $ids += $p.Id
    $gamePids += $p.Id
    if ($Screen -gt 0) { & $python (Join-Path $project 'tools\place_windows.py') $Screen $p.Id | Out-Null }
    Write-Output "joueur $n : PID $($p.Id), donnees $d"
    # Chaque jeu se connecte au relais avant le suivant (identifiants 1, 2, 3, 4 dans l'ordre des dossiers).
    if ($n -lt $dirs.Count) { Start-Sleep -Seconds 12 }
}
if ($Screen -gt 0) { & $python (Join-Path $project 'tools\place_windows.py') $Screen @gamePids }
$ids | Set-Content $pidFile
'{"pid": ' + $gamePids[0] + ', "pids": [' + ($gamePids -join ', ') + ']}' | Set-Content (Join-Path $runs "${Name}_drive.json") -Encoding ascii
Remove-Item (Join-Path $runs "${Name}_pilot.log") -ErrorAction SilentlyContinue -Confirm:$false