param([switch]$Installer, [switch]$UseBakedVoices)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$Python = 'python'
if (Test-Path '.venv\Scripts\python.exe') { $Python = '.venv\Scripts\python.exe' }
function Run-Python { & $Python @args; if ($LASTEXITCODE -ne 0) { throw "Python command failed: $args" } }
$env:SDL_VIDEODRIVER = 'dummy'
$env:SDL_AUDIODRIVER = 'dummy'
Run-Python -m pip install -r requirements-build.txt
Run-Python icon_gen.py
if (-not $UseBakedVoices) { Run-Python voice.py }
if (-not (Test-Path 'assets\voices\launch_0.wav')) { throw 'Missing baked radio assets' }
Run-Python -m PyInstaller --clean --noconfirm --onefile --windowed --name RayNova --icon assets/ray-nova.png --add-data 'levels:levels' --add-data 'assets:assets' main.py
$version = (Get-Content VERSION -Raw).Trim()
$marker = Join-Path ([System.IO.Path]::GetTempPath()) ("ray-nova-smoke-" + [guid]::NewGuid() + '.txt')
try {
    $proc = Start-Process -FilePath "$PSScriptRoot\dist\RayNova.exe" -ArgumentList @('--smoke-test', ('"' + $marker + '"')) -Wait -PassThru
    if ($proc.ExitCode -ne 0 -or -not (Test-Path $marker) -or (Get-Content $marker -Raw).Trim() -ne $version) { throw 'Bundled smoke test failed' }
} finally { Remove-Item $marker -ErrorAction SilentlyContinue }
New-Item -ItemType Directory -Force release | Out-Null
Compress-Archive -Path dist\RayNova.exe,README.md,MANUAL.md,LICENSE,THIRD_PARTY_NOTICES.md -DestinationPath "release\RayNova-v$version-Windows-x64.zip" -Force
if ($Installer) {
    $iscc = Get-Command ISCC.exe -ErrorAction SilentlyContinue
    $compiler = if ($iscc) { $iscc.Source } else { Join-Path ${env:ProgramFiles(x86)} 'Inno Setup 6\ISCC.exe' }
    if (-not (Test-Path $compiler)) { throw 'Install Inno Setup 6 or add ISCC.exe to PATH' }
    & $compiler "/DAppVersion=$version" 'installer\ray-nova.iss'
    if ($LASTEXITCODE -ne 0) { throw 'Inno Setup compilation failed' }
}
Write-Host "Build and bundled smoke test complete: dist\RayNova.exe"
