<#
.SYNOPSIS
  Create an isolated, gitignored client workspace under clients/<slug>/.
.DESCRIPTION
  Writes DRAFT profile files only. CLAUDE.md and entity-profile.json are created
  later by the client-intake skill, after a human confirms the facts.
.EXAMPLE
  .\scripts\init_client.ps1 -Slug apex-plumbing -Domain apexvalleyplumbing.example
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)][string]$Slug,
    [string]$Domain = ''
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

function Stop-Init([string]$Message) {
    [Console]::Error.WriteLine("ERROR: $Message")
    exit 2
}

# -cnotmatch is case-sensitive, and \z rejects a trailing newline that $ would accept.
if ($Slug.Length -gt 63 -or $Slug -cnotmatch '^[a-z0-9]+(-[a-z0-9]+)*\z') {
    Stop-Init 'Slug must be lowercase letters, digits and single hyphens, 63 characters or fewer.'
}
if ($Slug -match '^(con|prn|aux|nul|com[0-9]|lpt[0-9])\z') {
    Stop-Init 'Slug is a reserved Windows device name.'
}
if ($Domain -and $Domain -cnotmatch '^[a-z0-9]([a-z0-9-]*[a-z0-9])?(\.[a-z0-9]([a-z0-9-]*[a-z0-9])?)+\z') {
    Stop-Init 'Domain must be a bare lowercase hostname such as apexvalleyplumbing.example.'
}

$root = Split-Path -Parent $PSScriptRoot
$template = Join-Path (Join-Path $root 'templates') 'client-workspace'
$target = Join-Path (Join-Path $root 'clients') $Slug
if (-not (Test-Path -LiteralPath $template)) { Stop-Init "Template folder not found: $template" }
if (Test-Path -LiteralPath $target) { Stop-Init "clients/$Slug already exists. Nothing was changed." }

$domainValue = if ($Domain) { $Domain } else { '[MISSING_DATA: domain]' }
$websiteValue = if ($Domain) { "https://$Domain" } else { '[MISSING_DATA: website]' }
$utf8 = New-Object System.Text.UTF8Encoding($false)

foreach ($folder in 'evidence', 'drafts', 'approvals', 'reports') {
    New-Item -ItemType Directory -Force -Path (Join-Path $target $folder) | Out-Null
}

$files = [ordered]@{
    'CLAUDE.md'                         = 'CLAUDE.draft.md'
    'entity-profile.example.json'       = 'entity-profile.draft.json'
    'content-map.template.csv'          = 'content-map.csv'
    'url-prune-approval.template.csv'   = 'approvals/url-prune-approval.csv'
    'redirect-map.template.csv'         = 'approvals/redirect-map.csv'
    'onpage-audit.template.csv'         = 'evidence/onpage-audit.csv'
    'weekly-report.template.md'         = 'reports/weekly-report.md'
}
foreach ($name in $files.Keys) {
    $text = [System.IO.File]::ReadAllText((Join-Path $template $name), $utf8)
    $text = $text.Replace('{{CLIENT_SLUG}}', $Slug).Replace('{{DOMAIN}}', $domainValue).Replace('{{WEBSITE}}', $websiteValue)
    [System.IO.File]::WriteAllText((Join-Path $target $files[$name]), $text, $utf8)
}

Write-Output "Created clients/$Slug (gitignored)."
Write-Output "Next: open Claude Code here and ask: Run client-intake for $Slug"
exit 0
