# MELHORIAS FUTURAS PARA auto_git_push.ps1:
# - Adicionar notificações (email/Slack) em caso de falhas no script ou Git.
# - Suporte a múltiplos repositórios Git (configurável).
# - Melhorar logs com tempo de execução e métricas de performance.
# - Adicionar opção para dry-run (simular sem commit/push).
# - Verificar conflitos de merge antes do push e resolver automaticamente se possível.
# - Suporte a branches diferentes (não só main).

$ErrorActionPreference = "Stop"

# Always run from the repo root (script location)
Set-Location -LiteralPath $PSScriptRoot

# special argument to install/verify scheduled task without executing the main logic
if ($args -contains 'ensure-schedule') {
    & "$PSScriptRoot\setup_task.ps1"
    exit 0
}

$logPath = Join-Path $PSScriptRoot "auto_git_push.log"

function Write-Log {
    param([string]$Message)
    $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    "$timestamp $Message" | Add-Content -LiteralPath $logPath -Encoding UTF8
}

# add a visual separator so multiple executions are preserved in the log
# (we previously cleared the file on every run for testing, but that removed
# scheduled entries when a manual invocation followed; keeping history avoids
# confusion)
Write-Log "----------------------------------------"

# record who/what invoked the script and whether it was the scheduler
$invoker = "$($host.Name) (user $env:USERNAME)"
$scheduled = $args -contains 'scheduled'
$invokerMsg = if ($scheduled) { "$invoker - agendado" } else { $invoker }
Write-Log "Invocado por $invokerMsg"

# ensure scheduled task exists (unless we are running as part of the schedule itself)
if (-not $scheduled) {
    $taskName = 'HerculesAutoGitPush'
    try {
        schtasks /Query /TN $taskName > $null 2>&1
        if ($LASTEXITCODE -ne 0) {
            Write-Log "Tarefa agendada '$taskName' não encontrada; executando setup."
            & "$PSScriptRoot\setup_task.ps1"
        } else {
            Write-Log "Tarefa agendada '$taskName' verificada."  
        }
    } catch {
        # avoid script crash if user lacks permission to query SYSTEM tasks
        Write-Log "Não foi possível verificar tarefa agendada: $($_.Exception.Message)"
        # attempt a setup anyway; it will only succeed if run elevated
        try { & "$PSScriptRoot\setup_task.ps1" } catch {}
    }
}

$lockPath = Join-Path $PSScriptRoot ".auto_git_push.lock"
if (Test-Path -LiteralPath $lockPath) {
    $lockTime = (Get-Item -LiteralPath $lockPath).LastWriteTime
    $now = Get-Date
    $diff = $now - $lockTime
    if ($diff.TotalHours -gt 2) {
        Write-Log "Lock is old ($($diff.TotalHours) hours), removing and proceeding."
        Remove-Item -LiteralPath $lockPath -Force -ErrorAction SilentlyContinue
    } else {
        Write-Log "Lock exists, exiting."
        exit 0
    }
}

New-Item -ItemType File -Path $lockPath -Force | Out-Null
try {
    Write-Log "Start."

    $startTime = Get-Date
    Write-Log "Script iniciado em $startTime"

    $pythonPath = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
    $scriptPath = Join-Path $PSScriptRoot "gerar.py"

    Write-Log "Executando gerar.py..."
    $executionStart = Get-Date

    & $pythonPath $scriptPath
    if ($LASTEXITCODE -ne 0) {
        Write-Log "gerar.py falhou com código de saída $LASTEXITCODE"
        throw "gerar.py falhou com código de saída $LASTEXITCODE"
    }

    $executionEnd = Get-Date
    $executionTime = $executionEnd - $executionStart
    Write-Log "gerar.py concluído em $executionTime segundos."

    $indexTime = (Get-Item -LiteralPath (Join-Path $PSScriptRoot "index.html")).LastWriteTime
    $cssIndexTime = (Get-Item -LiteralPath (Join-Path $PSScriptRoot "css\index.css")).LastWriteTime
    Write-Log "index.html LastWriteTime: $indexTime"
    Write-Log "css/index.css LastWriteTime: $cssIndexTime"

    # Only add and commit the HTML/CSS files and vercel.json (if present)
    & git add "index.html" "css/*.css"
    if (Test-Path -LiteralPath (Join-Path $PSScriptRoot "vercel.json")) {
        & git add "vercel.json"
    } else {
        Write-Log "vercel.json not found, skipping add."
    }

    Write-Log "Verificando mudanças no Git..."
    & git diff --cached --quiet
    if ($LASTEXITCODE -ne 0) {
        Write-Log "Mudanças detectadas, preparando commit."
        $commitStart = Get-Date

        & git commit -m "Atualiza index e css (auto) $timestamp"
        if ($LASTEXITCODE -ne 0) {
            Write-Log "Falha no git commit com código de saída $LASTEXITCODE"
            throw "Falha no git commit com código de saída $LASTEXITCODE"
        }

        $commitEnd = Get-Date
        $commitTime = $commitEnd - $commitStart
        Write-Log "Commit concluído em $commitTime segundos."

        Write-Log "Realizando push para o repositório..."
        & git push origin main
        if ($LASTEXITCODE -ne 0) {
            Write-Log "Falha no git push com código de saída $LASTEXITCODE"
            throw "Falha no git push com código de saída $LASTEXITCODE"
        }
        Write-Log "Push concluído com sucesso."
    }
    else {
        Write-Log "Nenhuma mudança detectada para commit."
    }
}
catch {
    Write-Log "Erro capturado: $($_.Exception.Message)"
    throw
} finally {
    $endTime = Get-Date
    $totalTime = $endTime - $startTime
    Write-Log "Script finalizado em $endTime (Duração total: $totalTime segundos)."
    Remove-Item -LiteralPath $lockPath -Force -ErrorAction SilentlyContinue
    Write-Log "End."
}
