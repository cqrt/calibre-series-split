# Builds the installable plugin zip.
$ErrorActionPreference = 'Stop'

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$dist = Join-Path $root 'dist'
New-Item -ItemType Directory -Force -Path $dist | Out-Null

$zip = Join-Path $dist 'series-split.zip'
if (Test-Path $zip) { Remove-Item $zip }

# __init__.py has to sit at the root of the archive.
Compress-Archive -Path (Join-Path $root 'plugin\__init__.py') -DestinationPath $zip
Write-Host "Built $zip"
