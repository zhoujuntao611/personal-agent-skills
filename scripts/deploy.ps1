param(
    [ValidateSet('plan','deploy','verify','restore')][string]$Command = 'plan',
    [ValidateSet('global','research','product')][string]$Profile = 'global',
    [string]$Project,
    [string]$SkillsRoot,
    [ValidateSet('copy','junction','link')][string]$Mode = 'copy',
    [string]$Manifest,
    [switch]$Apply
)
$ErrorActionPreference = 'Stop'
$scriptPath = Join-Path $PSScriptRoot 'manage.py'
$managerArguments = @($scriptPath, $Command, '--profile', $Profile, '--mode', $Mode)
if ($Project) { $managerArguments += @('--project', $Project) }
if ($SkillsRoot) { $managerArguments += @('--skills-root', $SkillsRoot) }
if ($Manifest) { $managerArguments += @('--manifest', $Manifest) }
if ($Apply) { $managerArguments += '--apply' }
& python @managerArguments
exit $LASTEXITCODE
