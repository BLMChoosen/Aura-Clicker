param(
    [string]$Python = 'python',
    [string]$Name = 'Aura Clicker T2'
)

$ErrorActionPreference = 'Stop'
$root = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
$assets = Join-Path $root 'assets'
$icon = Join-Path $assets 'images/goat_icon.png'
$dist = Join-Path $root 'dist'
$build = Join-Path $root 'build'
$buildArgs = @(
    '-m', 'PyInstaller', '--noconfirm', '--onefile', '--windowed', '--noupx',
    '--name', $Name, '--icon', $icon, '--add-data', "${assets}:assets",
    '--distpath', $dist, '--workpath', $build, '--specpath', $build, 'main.py'
)

Push-Location -LiteralPath $root
try {
    & $Python @buildArgs
    if ($LASTEXITCODE -ne 0) {
        throw "PyInstaller terminou com o código $LASTEXITCODE."
    }
} finally {
    Pop-Location
}
