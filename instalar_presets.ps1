# Instala os IRs de sax no M-VAVE IR BOX.
# Uso: .\instalar_presets.ps1            -> slots 1 a 32
#      .\instalar_presets.ps1 -De 23     -> so slots 23 a 32
# Feche o CubeSuite antes: no Windows so um programa por vez usa a porta MIDI.
# 1) backup completo dos 32 slots; 2) grava cada IR com nome;
# 3) desliga a EQ interna do slot (a EQ ja esta no IR), volume 100, salva.
param([int]$De = 1, [int]$Ate = 32)
$ErrorActionPreference = 'Continue'
$root  = $PSScriptRoot
$py    = Join-Path $root 'tools\.venv\Scripts\python.exe'
$tool  = Join-Path $root 'tools\scripts\irbox_tool.py'
$irs   = Join-Path $root 'IRs_SAX'

if (Get-Process -Name CubeSuite -ErrorAction SilentlyContinue) {
    throw 'Feche o CubeSuite antes de rodar este script.'
}

$backup = Join-Path $root ("backups\antes_sax_" + (Get-Date -Format 'yyyyMMdd-HHmmss'))
& $py $tool backup $backup
if ($LASTEXITCODE -ne 0) { throw 'Backup falhou; nada foi gravado.' }
Write-Host "Backup salvo em $backup"

$presets = Get-Content (Join-Path $irs 'presets.json') -Raw -Encoding UTF8 | ConvertFrom-Json
for ($slot = $De; $slot -le [Math]::Min($Ate, $presets.Count); $slot++) {
    $p = $presets[$slot - 1]
    $wav = Join-Path $irs $p.arquivo
    Write-Host "Slot $slot <- $($p.nome)"
    & $py $tool ir-upload $wav --slot $slot --name $p.nome --normalize none --yes --no-backup
    if ($LASTEXITCODE -ne 0) { throw "Falhou no slot $slot" }
    & $py $tool eq off;       if ($LASTEXITCODE -ne 0) { throw "eq off falhou no slot $slot" }
    & $py $tool volume 100;   if ($LASTEXITCODE -ne 0) { throw "volume falhou no slot $slot" }
    & $py $tool save --name $p.nome --yes --no-backup
    if ($LASTEXITCODE -ne 0) { throw "save falhou no slot $slot" }
}
& $py $tool select 1
& $py $tool info
Write-Host "Pronto. Para desfazer: tools\.venv\Scripts\python tools\scripts\irbox_tool.py restore `"$backup`" --yes"
