# Native Windows installer for run-watch. Preserve other installations.
$ErrorActionPreference = 'Stop'
$source = (Resolve-Path (Join-Path $PSScriptRoot 'skills/run-watch')).Path
$roots = @((Join-Path $HOME '.agents/skills'), (Join-Path $HOME '.claude/skills'))
foreach ($root in $roots) {
    $dest = Join-Path $root 'run-watch'
    $existing = Get-Item -LiteralPath $dest -Force -ErrorAction SilentlyContinue
    if ($existing -and ($existing.LinkType -ne 'Junction' -or $existing.Target -notcontains $source)) {
        throw "Existing installation preserved: $dest"
    }
}
& (Join-Path $source 'scripts/python.ps1')
if ($LASTEXITCODE -ne 0) { throw 'Runtime check failed' }
foreach ($root in $roots) {
    New-Item -ItemType Directory -Force -Path $root | Out-Null
    $dest = Join-Path $root 'run-watch'
    if (!(Test-Path -LiteralPath $dest)) {
        New-Item -ItemType Junction -Path $dest -Target $source | Out-Null
    }
    if (!(Test-Path -LiteralPath (Join-Path $dest 'SKILL.md'))) { throw "Invalid link: $dest" }
}
