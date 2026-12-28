<#
.SYNOPSIS
  Install the privacy pre-commit hook and the self-test pre-push hook.
.DESCRIPTION
  Changes only this repository's own hooks folder, never global git config.
.EXAMPLE
  .\scripts\install_git_hooks.ps1
#>
[CmdletBinding()]
param()
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

function Stop-Install([string]$Message) {
    [Console]::Error.WriteLine("ERROR: $Message")
    exit 2
}

if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    Stop-Install 'git is not installed or not on PATH.'
}
$root = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $root

# An empty prefix means this folder is the top level. It also avoids comparing
# short and long Windows path spellings.
$ErrorActionPreference = 'Continue'
$prefix = git rev-parse --show-prefix 2>$null
$inside = $LASTEXITCODE -eq 0
$shared = git config --get core.hooksPath 2>$null
$hooks = git rev-parse --git-path hooks 2>$null
$ErrorActionPreference = 'Stop'
if (-not $inside) { Stop-Install 'Not a git repository. Run: git init' }
if ($prefix) { Stop-Install 'seo-lead-os must be the top level of its own git repository.' }
# A shared core.hooksPath points outside this repository. Never write there.
if ($shared) {
    Stop-Install 'core.hooksPath is set, so hooks may be shared with other repositories. Unset it or add the checks to that hook manually. Nothing was changed.'
}
if (-not [System.IO.Path]::IsPathRooted($hooks)) { $hooks = Join-Path $root $hooks }
New-Item -ItemType Directory -Force -Path $hooks | Out-Null

function Install-Hook([string]$Name, [string]$Command) {
    $file = Join-Path $hooks $Name
    if ((Test-Path -LiteralPath $file) -and -not (Select-String -LiteralPath $file -Pattern 'seo-lead-os hook' -Quiet)) {
        if (Test-Path -LiteralPath "$file.backup") {
            Stop-Install "$Name and $Name.backup both exist. Resolve them first."
        }
        Move-Item -LiteralPath $file -Destination "$file.backup"
        Write-Output "Existing $Name saved as $Name.backup"
    }
    $body = @'
#!/bin/sh
# seo-lead-os hook: @NAME@
cd "$(git rev-parse --show-toplevel)" || exit 1
for candidate in python3 python py; do
  if "$candidate" -c 'import sys; sys.exit(sys.version_info < (3, 10))' >/dev/null 2>&1; then
    exec "$candidate" @COMMAND@
  fi
done
echo "Blocked: Python 3.10 or newer is required for the seo-lead-os @NAME@ check." >&2
exit 1
'@
    $body = $body.Replace('@NAME@', $Name).Replace('@COMMAND@', $Command).Replace("`r`n", "`n") + "`n"
    # Git runs hooks with sh, which needs LF endings and no byte order mark.
    [System.IO.File]::WriteAllText($file, $body, (New-Object System.Text.UTF8Encoding($false)))
}

Install-Hook 'pre-commit' 'scripts/secret_scan.py --staged'
Install-Hook 'pre-push' 'tests/run_self_tests.py'
Write-Output 'Installed pre-commit and pre-push hooks for this repository only.'
exit 0
