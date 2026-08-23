$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
Push-Location $repoRoot
try {
    python -m compileall -q src examples frameworks agents
    python -m unittest discover -s tests -v
    python scripts/check_repo.py
}
finally {
    Pop-Location
}
