param(
    [string]$Project = 'E:/projects/worktrees/issue-66-main-sync/breakout-forge',
    [string]$Codex = 'E:/program_files/soft/IDE/compiler/nodejs/codex.ps1'
)

$ErrorActionPreference = 'Stop'
$logDirectory = 'E:/program_files/soft/claude/tmp/breakout-forge-daily'
New-Item -ItemType Directory -Force -Path $logDirectory | Out-Null
$log = Join-Path $logDirectory ("daily-{0}-{1}.log" -f (Get-Date -Format 'yyyyMMdd-HHmmss'), $PID)
$prompt = @'
Breakout Forge の開発を進めてください。最新の引き継ぎ C:/Users/tomiy/Documents/ChatGPT/breakoutforge_codex/outputs/issue-66-next-chat-handoff-20261108.md を読み、作業先が変わっていれば最新記録を優先してください。
AGENTS.md と E:/projects/REVIEW_OPERATIONS.md、FORMATTER_OPERATIONS.md、PROJECT_PRACTICES.md を読み、lifecycle start/finish を実行してください。git worktree list、status、fetch origin、origin/main との関係、Issue、PR、CI、設計、依存関係を確認してください。既存変更を保護し、安全に main を取り込みます。reset、force push、main への直接 push は禁止です。
Issue と依存関係から次の優先単位を選び、実装または設計、対象限定の整形、関連テスト、自己レビュー、指定レビューを実施し、証跡と残件を引き継ぎに記録してください。
プロジェクト指定の手順に従い、作業変更を commit、作業ブランチを push、既存 PR を更新または PR を作成してください。必須チェック・承認・依存関係を確認し、条件を満たす PR は通常の経路で必ず merge してください。変更がない場合は空コミットや重複 PR を作りません。実行できない操作は具体的な障害と残件を報告してください。
最後に同期状態、変更、検証、PR と merge の結果を日本語で報告してください。
'@
Push-Location $Project
try {
    $gitDirectory = (& git rev-parse --path-format=absolute --git-common-dir).Trim()
    if ($LASTEXITCODE -ne 0 -or -not (Test-Path $gitDirectory)) { throw 'Git common directory unavailable' }
    $prompt | & $Codex exec --model gpt-6-luna -c 'model_reasoning_effort="medium"' --sandbox workspace-write --add-dir $gitDirectory -C $Project - *>&1 | Tee-Object -FilePath $log
    $result = $LASTEXITCODE
}
finally {
    Pop-Location
}
exit $result
