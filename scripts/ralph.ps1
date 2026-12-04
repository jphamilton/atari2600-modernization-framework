<#
.SYNOPSIS
  Run discovery or implement until that phase is finished.

.DESCRIPTION
  Starts a new agent for each step. The agent reads the state files, does one
  discovery specialist or one implementation story, and exits. This script
  starts the next agent only when that step says to continue.

  /discovery and /implement in chat are unchanged. They still do one step.

.EXAMPLE
  ./scripts/ralph.ps1 discovery

.EXAMPLE
  ./scripts/ralph.ps1 implement -MaxSteps 50

.EXAMPLE
  ./scripts/ralph.ps1 discovery -ContinuePastFriction
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true, Position = 0)]
    [ValidateSet("discovery", "implement")]
    [string]$Phase,

    [int]$MaxSteps = 30,

    [switch]$ContinuePastFriction,

    [string]$Model = "auto"
)

$ErrorActionPreference = "Stop"

if ($MaxSteps -lt 1) {
    Write-Error "-MaxSteps must be at least 1."
}

$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$ResultPath = Join-Path $RepoRoot ".cursor\ralph-result.md"
$Runner = Join-Path $PSScriptRoot "ralph\run.mjs"
$DriverDir = Join-Path $PSScriptRoot "ralph"
$StatePath = if ($Phase -eq "discovery") {
    Join-Path $RepoRoot "discovery-state.md"
} else {
    Join-Path $RepoRoot "stories\implementation-state.md"
}

function Get-StateFingerprint {
    param([string]$Path)

    if (-not (Test-Path -LiteralPath $Path)) {
        return "missing"
    }

    return (Get-FileHash -Algorithm SHA256 -LiteralPath $Path).Hash
}

function Read-RalphResult {
    param([string]$Path)

    if (-not (Test-Path -LiteralPath $Path)) {
        return $null
    }

    $text = Get-Content -LiteralPath $Path -Raw
    $status = if ($text -match '(?m)^- Status: (continue|stop)\s*$') { $Matches[1] } else { $null }
    $reason = if ($text -match '(?m)^- Reason: (continue|question|friction|failed|complete)\s*$') { $Matches[1] } else { $null }

    $valid = ($status -eq "continue" -and $reason -eq "continue") -or
        ($status -eq "stop" -and $reason -in @("question", "friction", "failed", "complete"))

    if (-not $valid) {
        return $null
    }

    return [pscustomobject]@{
        Status = $status
        Reason = $reason
    }
}

if (-not (Get-Command node -ErrorAction SilentlyContinue)) {
    Write-Error "Node.js is required to run the until-done loop. Install Node.js, then run this script again."
}

if ([string]::IsNullOrWhiteSpace($env:CURSOR_API_KEY)) {
    Write-Error "Set CURSOR_API_KEY to a Cursor user API key from the dashboard Integrations page, then run this script again."
}

if (-not (Test-Path -LiteralPath (Join-Path $DriverDir "node_modules\@cursor\sdk"))) {
    Write-Host "Installing the Cursor SDK for the until-done runner..."
    Push-Location $DriverDir
    try {
        & npm install
        if ($LASTEXITCODE -ne 0) {
            Write-Error "npm install failed in scripts/ralph."
        }
    } finally {
        Pop-Location
    }
}

$pastFriction = [bool]$ContinuePastFriction

for ($step = 1; $step -le $MaxSteps; $step++) {
    $before = Get-StateFingerprint $StatePath

    if (Test-Path -LiteralPath $ResultPath) {
        Remove-Item -LiteralPath $ResultPath -Force
    }

    $prompt = if ($Phase -eq "discovery") {
        "RALPH_DRIVER`nRun /discovery for one turn. Read .cursor/skills/discovery/SKILL.md and follow it. Delegate one specialist, update discovery state, close with the Slice Completion Report, and write .cursor/ralph-result.md as that skill's Ralph driver section requires. Do not start a second specialist. Do not start implement or verify."
    } else {
        "RALPH_DRIVER`nRun /implement for one turn. Read .cursor/skills/implement/SKILL.md and follow it. The story cap for this prompt is one story. Close with the Slice Completion Report when the run returns, and write .cursor/ralph-result.md as that skill's Ralph driver section requires. Do not start a second story."
    }

    if ($pastFriction) {
        $prompt = "RALPH_CONTINUE_PAST_FRICTION`n$prompt"
        $pastFriction = $false
    }

    Write-Host ""
    Write-Host "Step $step of ${MaxSteps}: $Phase"
    Write-Host ""

    $env:RALPH_CWD = $RepoRoot
    $env:RALPH_MODEL = $Model
    & node $Runner $prompt
    $runExit = $LASTEXITCODE

    if ($runExit -ne 0) {
        Write-Host ""
        Write-Host "Stopped: the agent run failed before it could finish this step."
        exit 1
    }

    $result = Read-RalphResult $ResultPath

    if ($null -eq $result) {
        Write-Host ""
        Write-Host "Stopped: the agent finished without a usable .cursor/ralph-result.md. The loop did not guess."
        exit 1
    }

    if ($result.Status -eq "stop") {
        Write-Host ""
        switch ($result.Reason) {
            "question" {
                Write-Host "Stopped: the agent has a question."
                Write-Host "Answer it in a normal Cursor chat, then run this script again."
            }
            "friction" {
                Write-Host "Stopped: this step reported friction."
                Write-Host "Read the note above and in .cursor/tooling-notes.md."
                Write-Host "To continue past friction already recorded there, run this script again with -ContinuePastFriction."
            }
            "failed" {
                Write-Host "Stopped: this step failed."
            }
            "complete" {
                Write-Host "Stopped: $Phase is finished."
            }
        }
        exit $(if ($result.Reason -eq "failed") { 1 } else { 0 })
    }

    $after = Get-StateFingerprint $StatePath
    if ($before -eq $after) {
        Write-Host ""
        Write-Host "Stopped: the state file did not change, so this step made no progress."
        exit 1
    }
}

Write-Host ""
Write-Host "Stopped: reached the step cap of $MaxSteps. Run the script again to continue. Pass -MaxSteps to raise the cap."
exit 1
