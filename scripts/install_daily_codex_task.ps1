$ErrorActionPreference = 'Stop'
$runner = Join-Path $PSScriptRoot 'run_daily_codex.ps1'
$action = New-ScheduledTaskAction -Execute 'pwsh.exe' -Argument "-NoProfile -NonInteractive -File `"$runner`""
$trigger = New-ScheduledTaskTrigger -Daily -At '03:30'
$settings = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -StartWhenAvailable:$false
Register-ScheduledTask -TaskName 'Breakout Forge Daily Codex CLI' -Action $action -Trigger $trigger -Settings $settings -Description 'Daily 03:30 local time, Codex Luna CLI' -Force
