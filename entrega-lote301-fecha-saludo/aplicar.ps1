param(
  [string]$Proyecto = (Get-Location).Path
)
$ErrorActionPreference = 'Stop'
$Origen = $PSScriptRoot
if (-not (Test-Path (Join-Path $Proyecto 'manage.py'))) { throw "No encuentro manage.py en $Proyecto. Corre el script desde la raíz del repositorio o usa -Proyecto." }
if (-not (Test-Path (Join-Path $Proyecto 'finanzas/tests/test_restos_2c.py'))) { throw 'Falta el lote 299. Aplícalo primero.' }

$copiados = 0
Get-ChildItem -Path $Origen -Recurse -File -Force | Where-Object { $_.Name -notin @('LEER-PRIMERO.md', 'aplicar.ps1') } | ForEach-Object {
  $relativo = $_.FullName.Substring($Origen.Length).TrimStart('\', '/')
  $destino = Join-Path $Proyecto $relativo
  New-Item -ItemType Directory -Force -Path (Split-Path $destino) | Out-Null
  Copy-Item -LiteralPath $_.FullName -Destination $destino -Force
  $copiados++
}
Write-Host "Copiados $copiados archivos."

$sw = Join-Path $Proyecto 'static/js/sw.js'
$texto = [IO.File]::ReadAllText($sw)
$m = [regex]::Match($texto, "const VERSION = 'v(\d+)';")
if (-not $m.Success) { throw 'No encontré la versión en static/js/sw.js.' }
$nueva = [int]$m.Groups[1].Value + 1
$texto = $texto.Replace($m.Value, "const VERSION = 'v$nueva';")
[IO.File]::WriteAllText($sw, $texto, (New-Object Text.UTF8Encoding $false))
Write-Host "sw.js: v$($m.Groups[1].Value) -> v$nueva"

Write-Host 'Listo. Corre las pruebas de LEER-PRIMERO.md antes de subir.'
