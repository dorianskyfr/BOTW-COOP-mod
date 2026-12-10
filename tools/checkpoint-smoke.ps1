# Outil de developpement (jamais distribue) : charge un point de reprise de la bibliotheque
# (tools/checkpoint_lib.py) dans deux instances Eden locales et capture le resultat.
#
#   powershell -NoProfile -File tools\checkpoint-smoke.ps1 -Id medoh-depart-equipe
#
# Arrete le duo <Name>, installe le point dans <Dir1>/<Dir2> (emplacement coop 0, sauvegardes solo
# non touchees), relance, passe l'ecran titre (Continue, emplacement, Start), ferme les tutoriels
# et ecrit position + captures dans build/runs/<Name>_<Id>_j1/j2.png. Ne valide rien seul :
# relire les captures puis lancer checkpoint_lib.py validate.
param(
    [Parameter(Mandatory = $true)][string]$Id,
    [string]$Name = 'lib',
    [string]$Dir1 = 't_lib_1',
    [string]$Dir2 = 't_lib_2',
    [int]$LoadSeconds = 75,
    [string]$RelayArgs = ''
)
$ErrorActionPreference = 'Stop'
$project = Split-Path -Parent $PSScriptRoot
Set-Location $project
$python = 'python'

& powershell -NoProfile -File (Join-Path $PSScriptRoot 'run-live.ps1') -Name $Name -Stop 2>$null | Out-Null
Get-Process eden -ErrorAction SilentlyContinue | Where-Object { $_.Path -like "*\build\eden\$Dir1\*" -or $_.Path -like "*\build\eden\$Dir2\*" } | Stop-Process -Confirm:$false
Start-Sleep -Seconds 2

& $python tools\checkpoint_lib.py install --id $Id --player 1 --dir $Dir1 --replace
if ($LASTEXITCODE -ne 0) { throw "installation J1 impossible" }
& $python tools\checkpoint_lib.py install --id $Id --player 2 --dir $Dir2 --replace
if ($LASTEXITCODE -ne 0) { throw "installation J2 impossible" }

# -RelayArgs n'est transmis que s'il est renseigne : une chaine vide passee a powershell -File
# devient un argument manquant et run-live.ps1 refuse de demarrer.
$live = @('-NoProfile', '-File', (Join-Path $PSScriptRoot 'run-live.ps1'), '-Name', $Name, '-Dir', $Dir1, '-Dir2', $Dir2,
    '-Emu', 'eden', '-Screen', '1', '-NoBuild', '-Defines', '-DCOOP_REMOTE_PAD -DCOOP_TEST_RUTA')
if ($RelayArgs -ne '') { $live += @('-RelayArgs', $RelayArgs) }
& powershell @live
if ($LASTEXITCODE -ne 0) { throw "lancement impossible" }
Start-Sleep -Seconds 30

# Ecran titre -> liste des emplacements -> confirmation -> chargement.
foreach ($step in @(4, 4, 0)) {
    foreach ($n in 1, 2) { & $python tools\drive.py $Name to $n ',' press A | Out-Null }
    if ($step -gt 0) { Start-Sleep -Seconds $step }
}
Start-Sleep -Seconds $LoadSeconds
foreach ($n in 1, 2) {
    & $python tools\drive.py $Name to $n ',' clear 15 ',' pos ',' shot "${Id}_j$n"
}
