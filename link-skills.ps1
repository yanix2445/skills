# Keep the user installation independent from the checkout.
$ErrorActionPreference = 'Stop'
$launcher = Join-Path $PSScriptRoot 'skills/run-watch/scripts/python.ps1'
$python = & $launcher | Select-Object -Last 1
if ($LASTEXITCODE -ne 0 -or !$python) { throw 'Runtime check failed' }
& $python -B (Join-Path $PSScriptRoot 'install-skill.py') run-watch
if ($LASTEXITCODE -ne 0) { throw 'Installation stopped' }
$target = Join-Path $HOME '.agents/skills/run-watch'
$aliasRoot = Join-Path $HOME '.claude/skills'
$aliasPath = Join-Path $aliasRoot 'run-watch'
if (!(Test-Path -LiteralPath $aliasPath)) {
    New-Item -ItemType Directory -Force -Path $aliasRoot | Out-Null
    New-Item -ItemType Junction -Path $aliasPath -Target $target | Out-Null
}
if (!(Test-Path -LiteralPath (Join-Path $aliasPath 'SKILL.md'))) { throw 'Invalid junction' }
