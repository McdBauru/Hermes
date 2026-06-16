<#
setup_task.ps1  -- cria/atualiza a tarefa agendada que dispara RUN.bat

Uso: executar uma vez manualmente (ou por script) para garantir que a
agenda esteja definida. O próprio script pode ser reexecutado sem riscos,
pois o Register-ScheduledTask com -Force altera a tarefa existente.

Ele configura dois gatilhos:
  * AtStartup  (chama-se ao ligar o PC)
  * Horário fixo na hora e 01 minutos de cada hora, com repetição a cada 1 hora
    durante 24h. Isso evita a execução inesperada no horário "cheio" (00:00, 01:00,
    etc.) que ocorria quando o agendamento era inicializado no momento da criação.

A ação não depende de credenciais do usuário: roda sob SYSTEM em nível elevado.
#>

[CmdletBinding()]
param(
    [string]$TaskName = "HerculesAutoGitPush"
)

# determine directory of this script; when invoked with -File the path
# appears in $MyInvocation.MyCommand.Definition, not .Path, so fall back if needed
$invokedPath = $MyInvocation.MyCommand.Path
if (-not $invokedPath) { $invokedPath = $MyInvocation.MyCommand.Definition }
$scriptDir = Split-Path -Path $invokedPath -Parent
$batPath = Join-Path $scriptDir "RUN.bat"

if (-not (Test-Path -LiteralPath $batPath)) {
    Write-Error "Arquivo de ação não encontrado: $batPath"
    exit 1
}

Write-Output "Criando/atualizando tarefas agendadas '$TaskName' e '${TaskName}-Hourly'..."

# delete old tasks if they exist
foreach ($n in @($TaskName, "${TaskName}-Hourly")) {
    schtasks /Query /TN $n > $null 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Output "Removendo tarefa existente '$n'..."
        schtasks /Delete /TN $n /F | Out-Null
    }
}

# create ONSTART task (run as SYSTEM so it fires even without user logon)
schtasks /Create /TN $TaskName /TR "`"$batPath`"" /SC ONSTART /RU SYSTEM /RL HIGHEST /F | Out-Null
# create hourly task (run at :01 past each hour)
# using /SC HOURLY with a fixed start time ensures the trigger always fires on
# the same minute instead of depending on the time the helper is invoked.
# we choose 00:01 as the start; repetition interval of 1 hour covers the full
# day (24 occurrences).
schtasks /Create /TN "${TaskName}-Hourly" /TR "`"$batPath`"" /SC HOURLY /MO 1 /ST 00:01 /RU SYSTEM /RL HIGHEST /F | Out-Null

Write-Output "Tarefas criadas com sucesso."

# mostrar configuração para ambas
foreach ($n in @($TaskName, "${TaskName}-Hourly")) {
    Write-Output "Configuração atual da tarefa '$n':"
    schtasks /Query /TN $n /V /FO LIST
}
