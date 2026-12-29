$ErrorActionPreference = 'Stop'
$root = Join-Path $HOME '.local/share/run-watch/runtime/uv-0.14.0/bin'
$preference = Join-Path $HOME '.local/share/run-watch/runtime/method'
$method = $env:RUN_WATCH_UV_METHOD
if (!$method -and (Test-Path -LiteralPath $preference)) { $method = (Get-Content -LiteralPath $preference -Raw).Trim() }
if (!$method) { $method = 'auto' }
if ($method -cnotin @('auto','astral','path')) { throw 'Invalid RUN_WATCH_UV_METHOD' }
$file = $null
$action = 'reused'
$pythonAction = 'reused'
$uv = Join-Path $root 'uv.exe'
function Test-RunWatchUv([string]$Path) {
    return ($Path -and (Test-Path -LiteralPath $Path) -and ((& $Path --version) -match '^uv 0\.14\.0( |$)'))
}
if ($method -eq 'path' -or !(Test-RunWatchUv $uv)) {
    $available = (Get-Command uv.exe -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1).Source
    if ($method -ne 'astral' -and (Test-RunWatchUv $available)) {
        $uv = $available
    } else {
        if ($method -eq 'path') { throw 'Expected uv 0.14.0 on PATH' }
        $action = 'astral'
        New-Item -ItemType Directory -Force -Path $root | Out-Null
        $file = Join-Path $root ("install-" + [guid]::NewGuid() + ".ps1")
        Invoke-WebRequest -UseBasicParsing -Uri 'https://astral.sh/uv/0.14.0/install.ps1' -OutFile $file -TimeoutSec 90
        if ((Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash -ne 'e4ab7a4097f3b735d0b4bf472ef1887a25a383c5b244d966f090ac35530b1535') {
            throw 'Unexpected uv installer checksum'
        }
        $old = $env:UV_UNMANAGED_INSTALL
        try {
            $env:UV_UNMANAGED_INSTALL = $root
            & $file | Out-Host
        } finally { $env:UV_UNMANAGED_INSTALL = $old }
    }
}
if (!(Test-RunWatchUv $uv)) { throw 'Expected uv 0.14.0' }
$python = & $uv --no-config python find --managed-python --no-python-downloads 3.15.3 2>$null
if ($LASTEXITCODE -ne 0) {
    $pythonAction = 'installed'
    & $uv --no-config python install --no-bin 3.15.3
    if ($LASTEXITCODE -ne 0) { throw 'Python installation failed' }
    $python = & $uv --no-config python find --managed-python --no-python-downloads 3.15.3
    if ($LASTEXITCODE -ne 0) { throw 'Managed Python unavailable' }
}
$priorInstaller = $env:RUN_WATCH_INSTALLER
try {
    $env:RUN_WATCH_INSTALLER = $file
    & $python -B (Join-Path $PSScriptRoot 'runtime.py') $uv $action $pythonAction $method @args
} finally { $env:RUN_WATCH_INSTALLER = $priorInstaller }
exit $LASTEXITCODE
