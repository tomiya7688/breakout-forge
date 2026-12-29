# Daily development

Windows Task Scheduler runs Breakout Forge Daily Codex CLI once daily at 03:30 local time. The host uses Japan Standard Time. The task ignores overlapping launches and does not catch up missed starts.

The runner is scripts/run_daily_codex.ps1. It invokes codex exec with gpt-6-luna, medium reasoning and the workspace-write sandbox. Logs are written under E:/program_files/soft/claude/tmp/breakout-forge-daily. The default worktree is the Issue 66 integration worktree. Update the runner and re-register the task when the handoff changes location.

Run scripts/install_daily_codex_task.ps1 in PowerShell to register the task. Inspect it with Get-ScheduledTask and Get-ScheduledTaskInfo. The old Codex app automation must remain paused to avoid duplicate execution. A registered task does not establish successful execution. Check the next run's task result and log.

The runner instructs Codex to follow the project procedures for commit, branch push, PR creation or update, and merging eligible PRs. Required checks, approvals and dependency order remain in force. No direct push to main or force push is permitted. An unchanged workspace needs no empty commit or duplicate PR.
