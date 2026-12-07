# Dump da flash de 1 MB do ZTU (TLSR8258) pelo SWS com um adaptador USB-serial.
# Lê duas vezes, confere tamanho, erros e SHA-256, e só então salva em backup/.
#
# Uso:  .\tools\dump-flash.ps1 -Port COM3
#       .\tools\dump-flash.ps1 -Port COM3 -Tact 5000   (sem RTS ligado ao RST: ligue o VCC durante a ativação)

param(
    [Parameter(Mandatory = $true)][string]$Port,
    [int]$Tact = 600,
    [int]$Baud = 230400
)

$ErrorActionPreference = 'Stop'
$root   = Split-Path -Parent $PSScriptRoot
$tool   = Join-Path $PSScriptRoot 'TlsrComProg825x'
$backup = Join-Path $root 'backup'
$size   = 0x100000   # 1 MB
$stamp  = Get-Date -Format 'yyyyMMdd-HHmmss'

if (-not (Test-Path (Join-Path $tool 'TlsrComProg.py'))) {
    throw "TlsrComProg825x não encontrado em $tool. Clone https://github.com/pvvx/TlsrComProg825x nessa pasta."
}
New-Item -ItemType Directory -Force $backup | Out-Null

function Read-Flash([string]$out) {
    Write-Host "`n=== Lendo flash para $out ===" -ForegroundColor Cyan
    Push-Location $tool
    try {
        $log = & python -I TlsrComProg.py -p $Port -t $Tact -b $Baud rf 0 $size $out 2>&1 | Out-String
    } finally { Pop-Location }
    Write-Host $log
    if ($LASTEXITCODE -ne 0) { throw "TlsrComProg terminou com código $LASTEXITCODE." }
    if ($log -match 'Error|Warning') { throw 'A leitura teve erro ou aviso (blocos podem estar corrompidos). Confira a ligação e tente de novo.' }
    $len = (Get-Item $out).Length
    if ($len -ne $size) { throw "Tamanho lido $len bytes, esperado $size." }
    return (Get-FileHash -Algorithm SHA256 $out).Hash.ToLower()
}

$f1 = Join-Path $backup "ztu-leitura1-$stamp.bin"
$f2 = Join-Path $backup "ztu-leitura2-$stamp.bin"
$h1 = Read-Flash $f1
Write-Host "`nDesligue e religue o VCC do módulo se o script pedir; repetindo a leitura..." -ForegroundColor Yellow
$h2 = Read-Flash $f2

if ($h1 -ne $h2) {
    throw "As duas leituras são diferentes:`n  $h1`n  $h2`nNão use estes arquivos. Confira a ligação e repita."
}

$final = Join-Path $backup 'ztu-firmware-original-1MB.bin'
if (Test-Path $final) {
    $old = (Get-FileHash -Algorithm SHA256 $final).Hash.ToLower()
    if ($old -ne $h1) { throw "Já existe $final com outro hash ($old). Não sobrescrevi; confira manualmente." }
} else {
    Copy-Item $f1 $final
}
"$h1 *ztu-firmware-original-1MB.bin" | Set-Content -Encoding ascii (Join-Path $backup 'ztu-firmware-original-1MB.sha256')
Remove-Item $f1, $f2

Write-Host "`nOK: as duas leituras conferem." -ForegroundColor Green
Write-Host "SHA-256: $h1"
Write-Host "Backup:  $final"
