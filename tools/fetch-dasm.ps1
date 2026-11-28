# Download one pinned DASM release into tools/dasm/.
# The folder is tracked. dasm.exe, vcs.h, and macro.h are not.
# When all three are already there, the script stops. A partial set is fetched again.
# The headers ship in the source tree, not in the Windows zip, so they are fetched from the same tag.

$ErrorActionPreference = "Stop"

$Tag = "v2.20.18"
$Root = Split-Path -Parent $PSScriptRoot
$Dest = Join-Path $Root "tools\dasm"
$Required = @("dasm.exe", "vcs.h", "macro.h")
$ZipUrl = "https://github.com/dasm-assembler/dasm/releases/download/$Tag/dasm-$Tag-windows.zip"
$HeaderBase = "https://raw.githubusercontent.com/dasm-assembler/dasm/$Tag/machines/atari2600"

$Missing = @($Required | Where-Object { -not (Test-Path (Join-Path $Dest $_)) })
if ($Missing.Count -eq 0) {
    Write-Output "DASM $Tag is already in tools/dasm (dasm.exe, vcs.h, macro.h)."
    exit 0
}

New-Item -ItemType Directory -Force -Path $Dest | Out-Null

$Zip = Join-Path $Dest "dasm.zip"
$Unpack = Join-Path $Dest "_unpack"
if (Test-Path $Unpack) {
    Remove-Item -Recurse -Force $Unpack
}

Invoke-WebRequest -Uri $ZipUrl -OutFile $Zip
Expand-Archive -Path $Zip -DestinationPath $Unpack -Force

$Exe = Get-ChildItem -Path $Unpack -Filter "dasm.exe" -Recurse | Select-Object -First 1
if (-not $Exe) {
    throw "dasm.exe was not in $ZipUrl"
}

Copy-Item -Force $Exe.FullName (Join-Path $Dest "dasm.exe")
Invoke-WebRequest -Uri "$HeaderBase/vcs.h" -OutFile (Join-Path $Dest "vcs.h")
Invoke-WebRequest -Uri "$HeaderBase/macro.h" -OutFile (Join-Path $Dest "macro.h")

Remove-Item -Force $Zip
Remove-Item -Recurse -Force $Unpack

foreach ($Name in @("dasm.exe", "vcs.h", "macro.h")) {
    $Path = Join-Path $Dest $Name
    if (-not (Test-Path $Path)) {
        throw "Missing $Path after fetch"
    }
}

Write-Output "DASM $Tag is in tools/dasm (dasm.exe, vcs.h, macro.h)."
