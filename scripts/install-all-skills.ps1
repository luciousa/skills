[CmdletBinding(SupportsShouldProcess)]
param(
    [ValidateSet('Global', 'Project')]
    [string]$Scope,
    [string]$ProjectRoot = (Get-Location).Path,
    [switch]$Force,
    [switch]$DryRun
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

function Resolve-InstallScope {
    param([string]$SelectedScope)

    if ($SelectedScope) {
        return $SelectedScope
    }

    do {
        $answer = (Read-Host 'Install all skills [G]lobally or for this [P]roject?').Trim()
        if ($answer -match '^(g|global)$') { return 'Global' }
        if ($answer -match '^(p|project)$') { return 'Project' }
        Write-Warning 'Enter G for Global or P for Project.'
    } while ($true)
}

function Test-CommandAvailable {
    param([string]$Name)
    return $null -ne (Get-Command $Name -ErrorAction SilentlyContinue)
}

function Get-SkillSources {
    param([string]$RepositoryRoot)

    $skillsRoot = Join-Path $RepositoryRoot 'skills'
    if (-not (Test-Path -LiteralPath $skillsRoot -PathType Container)) {
        throw "No skills directory found at $skillsRoot"
    }

    return @(Get-ChildItem -LiteralPath $skillsRoot -Directory | Where-Object {
        Test-Path -LiteralPath (Join-Path $_.FullName 'SKILL.md') -PathType Leaf
    })
}

function Test-SkillSource {
    param([System.IO.DirectoryInfo]$Skill)

    $header = @(Get-Content -LiteralPath (Join-Path $Skill.FullName 'SKILL.md') -TotalCount 5)
    if ($header.Count -lt 5 -or $header[0] -ne '---' -or $header[4] -ne '---') {
        throw "Invalid YAML front matter in $($Skill.FullName)"
    }
    if (-not ($header | Select-String -SimpleMatch 'name:' -Quiet) -or
        -not ($header | Select-String -SimpleMatch 'description:' -Quiet)) {
        throw "Missing required skill metadata in $($Skill.FullName)"
    }
}

function Copy-SkillDirectory {
    param(
        [string]$Source,
        [string]$Destination
    )

    $ignoredDirectories = @('.pytest_cache', '__pycache__')
    New-Item -ItemType Directory -Path $Destination -Force | Out-Null
    foreach ($item in Get-ChildItem -LiteralPath $Source -Force -ErrorAction Stop) {
        if ($item.PSIsContainer) {
            if ($ignoredDirectories -contains $item.Name) { continue }
            Copy-SkillDirectory -Source $item.FullName -Destination (Join-Path $Destination $item.Name)
            continue
        }
        if ($item.Extension -in @('.pyc', '.pyo')) { continue }
        Copy-Item -LiteralPath $item.FullName -Destination (Join-Path $Destination $item.Name) -Force
    }
}

function Copy-InstallationItem {
    param(
        [string]$Source,
        [string]$Destination,
        [string]$Kind,
        [string]$AgentName,
        [string]$BackupRoot
    )

    $exists = Test-Path -LiteralPath $Destination
    if ($exists -and -not $Force) {
        return [pscustomobject]@{ Agent = $AgentName; Kind = $Kind; Destination = $Destination; Result = 'Skipped (already exists)' }
    }

    if ($DryRun -or -not $PSCmdlet.ShouldProcess($Destination, "Install $Kind for $AgentName")) {
        return [pscustomobject]@{ Agent = $AgentName; Kind = $Kind; Destination = $Destination; Result = 'Planned' }
    }

    if ($exists) {
        $backup = Join-Path $BackupRoot (Join-Path $AgentName ($Destination.Substring($Destination.LastIndexOf([IO.Path]::DirectorySeparatorChar) + 1)))
        New-Item -ItemType Directory -Path (Split-Path -Parent $backup) -Force | Out-Null
        Copy-Item -LiteralPath $Destination -Destination $backup -Recurse -Force
    }

    New-Item -ItemType Directory -Path (Split-Path -Parent $Destination) -Force | Out-Null
    if (Test-Path -LiteralPath $Source -PathType Container) {
        Copy-SkillDirectory -Source $Source -Destination $Destination
    } else {
        Copy-Item -LiteralPath $Source -Destination $Destination -Force
    }

    $result = if ($exists) { 'Updated (backup created)' } else { 'Installed' }
    return [pscustomobject]@{ Agent = $AgentName; Kind = $Kind; Destination = $Destination; Result = $result }
}

function Install-CursorRule {
    param(
        [System.IO.DirectoryInfo]$Skill,
        [string]$RulesRoot,
        [string]$BackupRoot
    )

    $destination = Join-Path $RulesRoot "$($Skill.Name).mdc"
    $exists = Test-Path -LiteralPath $destination
    if ($exists -and -not $Force) {
        return [pscustomobject]@{ Agent = 'Cursor'; Kind = 'Project rule'; Destination = $destination; Result = 'Skipped (already exists)' }
    }
    if ($DryRun -or -not $PSCmdlet.ShouldProcess($destination, "Install Cursor rule for $($Skill.Name)")) {
        return [pscustomobject]@{ Agent = 'Cursor'; Kind = 'Project rule'; Destination = $destination; Result = 'Planned' }
    }

    if ($exists) {
        $backup = Join-Path $BackupRoot (Join-Path 'Cursor' (Split-Path -Leaf $destination))
        New-Item -ItemType Directory -Path (Split-Path -Parent $backup) -Force | Out-Null
        Copy-Item -LiteralPath $destination -Destination $backup -Force
    }

    $skillLines = @(Get-Content -LiteralPath (Join-Path $Skill.FullName 'SKILL.md'))
    $body = ($skillLines | Select-Object -Skip 5) -join [Environment]::NewLine
    $rule = @(
        '---',
        "description: Agent-requested workflow for $($Skill.Name)",
        'alwaysApply: false',
        '---',
        '',
        $body
    ) -join [Environment]::NewLine
    New-Item -ItemType Directory -Path $RulesRoot -Force | Out-Null
    Set-Content -LiteralPath $destination -Value $rule -Encoding utf8

    $result = if ($exists) { 'Updated (backup created)' } else { 'Installed' }
    return [pscustomobject]@{ Agent = 'Cursor'; Kind = 'Project rule'; Destination = $destination; Result = $result }
}

$repositoryRoot = Split-Path -Parent $PSScriptRoot
$scope = Resolve-InstallScope $Scope
if ($scope -eq 'Project') {
    $ProjectRoot = (Resolve-Path -LiteralPath $ProjectRoot).Path
}

$skillSources = Get-SkillSources $repositoryRoot
foreach ($skill in $skillSources) { Test-SkillSource $skill }
$agentSources = @(Get-ChildItem -LiteralPath (Join-Path $repositoryRoot 'agents') -Filter '*.agent.md' -File)

$homePath = $HOME
$agentDefinitions = @(
    [pscustomobject]@{
        Name = 'GitHub Copilot'
        Commands = @('copilot')
        Roots = @((Join-Path $homePath '.copilot'))
        GlobalSkillRoots = @((Join-Path $homePath '.copilot\skills'))
        ProjectSkillRoots = @('.github\skills')
        GlobalAgentRoots = @((Join-Path $homePath '.copilot\agents'))
        ProjectAgentRoots = @('.github\agents')
        SupportsProfiles = $true
    },
    [pscustomobject]@{
        Name = 'Claude Code'
        Commands = @('claude')
        Roots = @((Join-Path $homePath '.claude'))
        GlobalSkillRoots = @((Join-Path $homePath '.claude\skills'))
        ProjectSkillRoots = @('.claude\skills')
        GlobalAgentRoots = @((Join-Path $homePath '.claude\agents'))
        ProjectAgentRoots = @('.claude\agents')
        SupportsProfiles = $true
    },
    [pscustomobject]@{
        Name = 'Codex'
        Commands = @('codex')
        Roots = @((Join-Path $homePath '.codex'))
        GlobalSkillRoots = @((Join-Path $homePath '.codex\skills'))
        ProjectSkillRoots = @('.codex\skills')
        GlobalAgentRoots = @()
        ProjectAgentRoots = @()
        SupportsProfiles = $false
    },
    [pscustomobject]@{
        Name = 'Gemini CLI'
        Commands = @('gemini')
        Roots = @((Join-Path $homePath '.gemini'))
        GlobalSkillRoots = @((Join-Path $homePath '.gemini\skills'))
        ProjectSkillRoots = @('.gemini\skills')
        GlobalAgentRoots = @((Join-Path $homePath '.gemini\agents'))
        ProjectAgentRoots = @('.gemini\agents')
        SupportsProfiles = $true
    },
    [pscustomobject]@{
        Name = 'Cursor'
        Commands = @('cursor', 'cursor-agent')
        Roots = @((Join-Path $homePath '.cursor'))
        GlobalSkillRoots = @()
        ProjectSkillRoots = @()
        GlobalAgentRoots = @()
        ProjectAgentRoots = @()
        SupportsProfiles = $false
        Adapter = 'CursorRules'
    }
)

$detectedAgents = @($agentDefinitions | Where-Object {
    @($_.Commands | Where-Object { Test-CommandAvailable $_ }).Count -gt 0 -or
    @($_.Roots | Where-Object { Test-Path -LiteralPath $_ -PathType Container }).Count -gt 0
})

if ($detectedAgents.Count -eq 0) {
    throw 'No supported coding agents were detected. Install a supported CLI or create its configuration directory, then rerun this script.'
}

$backupRoot = if ($scope -eq 'Global') {
    Join-Path $repositoryRoot (Join-Path '.installer-backups' (Get-Date -Format 'yyyyMMdd-HHmmss'))
} else {
    Join-Path $ProjectRoot (Join-Path '.installer-backups' (Get-Date -Format 'yyyyMMdd-HHmmss'))
}

$results = @()
foreach ($agent in $detectedAgents) {
    if ($agent.PSObject.Properties.Name -contains 'Adapter' -and $agent.Adapter -eq 'CursorRules') {
        if ($scope -eq 'Global') {
            $results += [pscustomobject]@{ Agent = $agent.Name; Kind = 'Skills'; Destination = ''; Result = 'Skipped (global rules are managed in Cursor settings)' }
        } else {
            $cursorRulesRoot = Join-Path $ProjectRoot '.cursor\rules'
            foreach ($skill in $skillSources) {
                $results += Install-CursorRule -Skill $skill -RulesRoot $cursorRulesRoot -BackupRoot $backupRoot
            }
        }
        continue
    }

    $skillRoots = if ($scope -eq 'Global') { $agent.GlobalSkillRoots } else { $agent.ProjectSkillRoots | ForEach-Object { Join-Path $ProjectRoot $_ } }
    $profileRoots = if ($scope -eq 'Global') { $agent.GlobalAgentRoots } else { $agent.ProjectAgentRoots | ForEach-Object { Join-Path $ProjectRoot $_ } }

    if (@($skillRoots).Count -eq 0) {
        $results += [pscustomobject]@{ Agent = $agent.Name; Kind = 'Skills'; Destination = ''; Result = 'Skipped (no supported skill location)' }
        continue
    }

    foreach ($skill in $skillSources) {
        foreach ($skillRoot in $skillRoots) {
            $results += Copy-InstallationItem -Source $skill.FullName -Destination (Join-Path $skillRoot $skill.Name) -Kind 'Skill' -AgentName $agent.Name -BackupRoot $backupRoot
        }
    }

    if ($agent.SupportsProfiles) {
        foreach ($profile in $agentSources) {
            foreach ($profileRoot in $profileRoots) {
                $results += Copy-InstallationItem -Source $profile.FullName -Destination (Join-Path $profileRoot $profile.Name) -Kind 'Agent profile' -AgentName $agent.Name -BackupRoot $backupRoot
            }
        }
    } elseif ($agentSources.Count -gt 0) {
        $results += [pscustomobject]@{ Agent = $agent.Name; Kind = 'Agent profiles'; Destination = ''; Result = 'Skipped (no compatible profile target)' }
    }
}

Write-Host "`nInstalled from: $repositoryRoot"
Write-Host "Scope: $scope"
Write-Host "Detected agents: $($detectedAgents.Name -join ', ')`n"
$results | Format-Table -AutoSize
if ($DryRun) { Write-Host 'Dry run only: no files were changed.' }
elseif ($results.Result -contains 'Updated (backup created)') { Write-Host "Backups: $backupRoot" }
