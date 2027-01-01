# Build de Android a 1080p (APK ligero para testers): reescala las texturas a
# 1080p temporalmente, exporta el APK y REVIERTE a 4K. Así el APK pesa/consume
# poco en móvil mientras Windows y el editor conservan el 4K nativo.
# Uso:  pwsh tools/build_android.ps1
param([string]$Out = "build/sOCNeonYCeniza.apk")
$ErrorActionPreference = "Stop"
$root  = Split-Path -Parent $PSScriptRoot
$godot = "D:\dev\godot47\Godot_v4.7-stable_win64_console.exe"
if (-not (Test-Path $godot)) { throw "No está Godot 4.7 en $godot" }

# --import espera a que acabe; si falta memoria, Godot sigue como si nada y hay que mirar lo que dice.
function Invoke-Reimport {
    $log = & $godot --headless --path $root --import 2>&1 | ForEach-Object { "$_" }
    $bad = $log | Where-Object { $_ -match 'WebP packing failed|Parameter "mem|Error importing' }
    if ($bad) { $bad | Select-Object -Unique; throw "Reimportación con errores (¿falta memoria?)" }
}

try {
    Write-Host "1/4  Reescalando texturas a 1080p (size_limit=1920)..."
    & python (Join-Path $root "tools/set_texture_size_limit.py") 1920
    Write-Host "2/4  Reimportando a 1080p..."
    Invoke-Reimport
    Write-Host "3/4  Exportando APK Android (debug)..."
    & pwsh -NoProfile -File (Join-Path $root "tools/build.ps1") -Preset "Android" -Out $Out -Debug
    if ($LASTEXITCODE -ne 0) { throw "No se ha podido exportar" }

    # Firma con la clave común de sOCratic; la contraseña viene de SOC_KEYSTORE_PASS y no se escribe en ningún sitio.
    if (-not $env:SOC_KEYSTORE_PASS) { throw "Falta SOC_KEYSTORE_PASS para firmar" }
    $signer = "D:\dev\android-sdk\build-tools\36.0.0\apksigner.bat"
    $apk = Join-Path $root $Out
    & $signer sign --ks (Join-Path $root "..\..\Mobile\Shared\socratic.keystore") --ks-key-alias smsforwarder --ks-pass env:SOC_KEYSTORE_PASS $apk
    if ($LASTEXITCODE -ne 0) { throw "La firma ha fallado" }
    & $signer verify $apk
    if ($LASTEXITCODE -ne 0) { throw "La firma no se verifica" }
}
finally {
    Write-Host "4/4  Revirtiendo a 4K (size_limit=0) + reimport..."
    & python (Join-Path $root "tools/set_texture_size_limit.py") 0
    Invoke-Reimport
    Write-Host "Proyecto restaurado a 4K. Build en: $Out"
}
