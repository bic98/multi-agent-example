param(
    [string]$WorkspaceRoot = ''
)

$ErrorActionPreference = 'Stop'

if ([string]::IsNullOrWhiteSpace($WorkspaceRoot)) {
    $WorkspaceRoot = Split-Path -Parent $PSScriptRoot
}

Write-Warning 'Kroki render steps send diagram source text to https://kroki.io. Do not include sensitive data.'

$assetRoot = Join-Path $WorkspaceRoot 'assets\agent-orchestration-handbook'
$sourceRoot = Join-Path $assetRoot 'src'

New-Item -ItemType Directory -Force -Path $assetRoot, $sourceRoot | Out-Null

function Invoke-KrokiRender {
    param(
        [Parameter(Mandatory)] [string]$DiagramType,
        [Parameter(Mandatory)] [string]$SourceName,
        [Parameter(Mandatory)] [string]$OutputName,
        [ValidateSet('png', 'svg')] [string]$Format = 'png',
        [string]$ContentType = 'text/plain; charset=utf-8'
    )

    $sourcePath = Join-Path $sourceRoot $SourceName
    $outputPath = Join-Path $assetRoot $OutputName
    $sourceText = Get-Content -LiteralPath $sourcePath -Raw
    $payload = [Text.Encoding]::UTF8.GetBytes($sourceText)
    $uri = "https://kroki.io/$DiagramType/$Format"

    Invoke-WebRequest -Uri $uri -Method Post -Body $payload -ContentType $ContentType -OutFile $outputPath
    Write-Output "Rendered $OutputName"
}

Invoke-KrokiRender -DiagramType 'graphviz' -SourceName 'taxonomy.dot' -OutputName 'taxonomy-graphviz.png'
Invoke-KrokiRender -DiagramType 'plantuml' -SourceName 'tool-calling-sequence.puml' -OutputName 'tool-calling-sequence.png'
Invoke-KrokiRender -DiagramType 'd2' -SourceName 'manager-worker.d2' -OutputName 'manager-worker-d2.svg' -Format 'svg'
Invoke-KrokiRender -DiagramType 'plantuml' -SourceName 'handoff-sequence.puml' -OutputName 'handoff-sequence.png'
Invoke-KrokiRender -DiagramType 'd2' -SourceName 'blackboard.d2' -OutputName 'blackboard-d2.svg' -Format 'svg'
Invoke-KrokiRender -DiagramType 'plantuml' -SourceName 'debate-jury.puml' -OutputName 'debate-jury.png'
Invoke-KrokiRender -DiagramType 'd2' -SourceName 'magentic.d2' -OutputName 'magentic-d2.svg' -Format 'svg'
Invoke-KrokiRender -DiagramType 'graphviz' -SourceName 'workflow-search.dot' -OutputName 'workflow-search-graphviz.png'
Invoke-KrokiRender -DiagramType 'vegalite' -SourceName 'pattern-matrix.vl.json' -OutputName 'pattern-matrix-vegalite.png'

$browserCandidates = @(
    'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
    'C:\Program Files\Microsoft\Edge\Application\msedge.exe',
    'C:\Program Files\Google\Chrome\Application\chrome.exe',
    'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe'
)
$browserPath = $browserCandidates | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
if (-not $browserPath) {
    throw 'A Chromium-based browser is required to capture SVG diagrams.'
}

foreach ($svgName in @('manager-worker-d2.svg', 'blackboard-d2.svg', 'magentic-d2.svg')) {
    $svgPath = Join-Path $assetRoot $svgName
    $pngName = [IO.Path]::ChangeExtension($svgName, '.png')
    $pngPath = Join-Path $assetRoot $pngName
    $svgUri = ([Uri]$svgPath).AbsoluteUri
    & $browserPath --headless=new --disable-gpu --hide-scrollbars --window-size=1600,900 --virtual-time-budget=1000 --screenshot=$pngPath $svgUri | Out-Null
    if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath $pngPath)) {
        throw "D2 screenshot capture failed for $svgName."
    }
    Write-Output "Captured $pngName"
}

$kitchenSvgSpecs = [ordered]@{
    'kitchen-multi-agent-overview.svg' = @{ Width = 1600; Height = 900 }
    'kitchen-agent-anatomy.svg' = @{ Width = 1600; Height = 900 }
    'kitchen-orchestration-patterns.svg' = @{ Width = 1600; Height = 900 }
    'kitchen-advanced-patterns.svg' = @{ Width = 1600; Height = 900 }
    'kitchen-tool-calling.svg' = @{ Width = 1600; Height = 720 }
    'kitchen-capability-selection.svg' = @{ Width = 1600; Height = 900 }
    'kitchen-agent-invocation.svg' = @{ Width = 1600; Height = 900 }
    'kitchen-pattern-selection-guide.svg' = @{ Width = 1600; Height = 900 }
    'kitchen-agent-roster-guide.svg' = @{ Width = 1600; Height = 900 }
    'kitchen-handoff-context-policy.svg' = @{ Width = 1600; Height = 900 }
    'kitchen-context-memory-layers.svg' = @{ Width = 1600; Height = 900 }
    'kitchen-production-guardrails.svg' = @{ Width = 1600; Height = 900 }
    'kitchen-same-task-different-orchestration.svg' = @{ Width = 1600; Height = 900 }
    'kitchen-observability-evaluation.svg' = @{ Width = 1600; Height = 900 }
    'kitchen-multi-agent-boundary-guide.svg' = @{ Width = 1600; Height = 900 }
    'kitchen-agent-runtime-lifecycle.svg' = @{ Width = 1600; Height = 900 }
    'kitchen-ilabmedia-project-stage-gate.svg' = @{ Width = 1600; Height = 900 }
}

foreach ($entry in $kitchenSvgSpecs.GetEnumerator()) {
    $svgPath = Join-Path $sourceRoot $entry.Key
    $pngName = [IO.Path]::ChangeExtension($entry.Key, '.png')
    $pngPath = Join-Path $assetRoot $pngName
    $svgUri = ([Uri]$svgPath).AbsoluteUri
    $windowSize = "--window-size=$($entry.Value.Width),$($entry.Value.Height)"
    & $browserPath --headless=new --disable-gpu --hide-scrollbars $windowSize --virtual-time-budget=1000 --screenshot=$pngPath $svgUri | Out-Null
    if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath $pngPath)) {
        throw "Kitchen diagram capture failed for $($entry.Key)."
    }
    Write-Output "Captured $pngName"
}

$patternSourceRoot = Join-Path $sourceRoot 'patterns'
$patternOutputRoot = Join-Path $assetRoot 'patterns'
if (Test-Path -LiteralPath $patternSourceRoot) {
    New-Item -ItemType Directory -Force -Path $patternOutputRoot | Out-Null
    foreach ($patternSvg in Get-ChildItem -LiteralPath $patternSourceRoot -Filter '*.svg' -File) {
        $patternPng = Join-Path $patternOutputRoot ([IO.Path]::ChangeExtension($patternSvg.Name, '.png'))
        $patternUri = ([Uri]$patternSvg.FullName).AbsoluteUri
        & $browserPath --headless=new --disable-gpu --hide-scrollbars --window-size=1600,900 --virtual-time-budget=1000 --screenshot=$patternPng $patternUri | Out-Null
        if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath $patternPng)) {
            throw "Pattern diagram capture failed for $($patternSvg.Name)."
        }
        Write-Output "Captured patterns\$([IO.Path]::GetFileName($patternPng))"
    }
}

Write-Output "Assets written to $assetRoot"
