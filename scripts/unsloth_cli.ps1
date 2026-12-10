# Full script to run a local model with tool-calling ability using Unsloth CLI in Powershell
#
# Usage:  powershell -File scripts/unsloth_cli.ps1 [-Model <name>] [-AutoApprove] [-MaxToolOutputChars 6000]
# Config is read from .env in the workspace root (see .env.example):
#   UNSLOTH_AUTH_TOKEN, OPENAI_COMPATIBLE_ENDPOINT, UNSLOTH_MODEL
# Every command the model proposes is shown and needs your approval unless -AutoApprove is set.

param(
    [string]$Model = "",
    [switch]$AutoApprove,
    [int]$MaxToolOutputChars = 6000
)

# Load KEY=VALUE pairs from the workspace .env into this process's environment (never printed).
$EnvFile = Join-Path (Split-Path -Parent $PSScriptRoot) ".env"
if (Test-Path $EnvFile) {
    foreach ($Line in Get-Content $EnvFile) {
        if ($Line -match '^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*?)\s*$' -and -not $Line.TrimStart().StartsWith('#')) {
            $Val = $Matches[2].Trim('"').Trim("'")
            if ($Val) { Set-Item -Path "Env:$($Matches[1])" -Value $Val }
        }
    }
}

if (-not $Model) { $Model = $env:UNSLOTH_MODEL }
$Missing = @()
if (-not $env:UNSLOTH_AUTH_TOKEN)         { $Missing += "UNSLOTH_AUTH_TOKEN" }
if (-not $env:OPENAI_COMPATIBLE_ENDPOINT) { $Missing += "OPENAI_COMPATIBLE_ENDPOINT" }
if (-not $Model)                          { $Missing += "UNSLOTH_MODEL (or -Model)" }
if ($Missing.Count -gt 0) {
    Write-Host "Missing configuration: $($Missing -join ', '). Set it in .env (see .env.example)." -ForegroundColor Red
    exit 1
}

$ApiKey  = $env:UNSLOTH_AUTH_TOKEN
$Model   = "unsloth/$Model"
$BaseUrl = $env:OPENAI_COMPATIBLE_ENDPOINT.TrimEnd('/')
$Url     = "$BaseUrl/chat/completions"

# Runs a model-proposed command only after the user approves it; output is truncated to protect the context window.
function Invoke-ModelCommand([string]$Command) {
    Write-Host "[Tool] Proposed: $Command" -ForegroundColor Yellow
    if (-not $AutoApprove) {
        $Answer = Read-Host "Run this command? [y/N]"
        if ($Answer -notmatch '^(y|yes)$') { return "(The user declined to run this command.)" }
    }
    $Output = Invoke-Expression $Command 2>&1 | Out-String
    if ([string]::IsNullOrWhiteSpace($Output)) { return "(Command completed with no output)" }
    if ($Output.Length -gt $MaxToolOutputChars) {
        $Output = $Output.Substring(0, $MaxToolOutputChars) + "`n...[output truncated at $MaxToolOutputChars characters]"
    }
    return $Output
}

$Headers = @{
    "Authorization" = "Bearer $ApiKey"
    "Content-Type"  = "application/json"
}

$Tools = @(
    @{
        type = "function"
        function = @{
            name = "run_command"
            description = "Execute a PowerShell command in the user's current working directory ($PWD). Only call this when the user explicitly asks to inspect, create, edit, or run files."
            parameters = @{
                type = "object"
                properties = @{
                    command = @{ type = "string"; description = "The PowerShell command to run" }
                }
                required = @("command")
            }
        }
    }
)

# Initialize fresh conversation history with a general, non-intrusive system prompt
$Messages = New-Object System.Collections.Generic.List[object]
$Messages.Add(@{
    role    = "system"
    content = @"
You are a helpful AI assistant running inside a local PowerShell session.
Your current working directory is: $PWD

Guidelines:
1. Respond naturally in plain text for greetings, general questions, and conversation.
2. Do NOT run any commands or list directory contents automatically at the start of a session.
3. Only invoke the 'run_command' tool when the user explicitly asks you to check files, run scripts, or perform actions in their directory.

You may initially use the 'run_command' tool for one purpose: reading agents/AGENTS.md from the workspace root.
It contains the necessary briefing for what the workspace is for and your role there.
"@
})

Write-Host "Connected to $Model in $PWD (type 'exit' to quit)" -ForegroundColor Green

while ($true) {
    $UserInput = Read-Host "`nYou"
    if ($UserInput -eq "exit") { break }
    if ([string]::IsNullOrWhiteSpace($UserInput)) { continue }

    $Messages.Add(@{ role = "user"; content = $UserInput })

    while ($true) {
        $Payload = @{
            model    = $Model
            messages = $Messages.ToArray()
            tools    = $Tools
        }
        $Body = $Payload | ConvertTo-Json -Depth 10 -Compress

        try {
            $Res = Invoke-RestMethod -Uri $Url -Method Post -Headers $Headers -Body ([System.Text.Encoding]::UTF8.GetBytes($Body))
        } catch {
            Write-Host "`nRequest failed: $($_.Exception.Message)" -ForegroundColor Red
            break
        }
        $Msg = $Res.choices[0].message

        # 1. Handle native OpenAI tool_calls
        if ($Msg.tool_calls) {
            $CallList = New-Object System.Collections.Generic.List[object]
            foreach ($Call in $Msg.tool_calls) {
                $CallList.Add(@{
                    id       = [string]$Call.id
                    type     = "function"
                    function = @{
                        name      = [string]$Call.function.name
                        arguments = [string]$Call.function.arguments
                    }
                })
            }

            $Messages.Add(@{
                role       = "assistant"
                content    = if ($Msg.content) { [string]$Msg.content } else { $null }
                tool_calls = $CallList.ToArray()
            })

            foreach ($Call in $Msg.tool_calls) {
                $ArgsObj = $Call.function.arguments | ConvertFrom-Json
                $Output = Invoke-ModelCommand $ArgsObj.command

                $Messages.Add(@{
                    role         = "tool"
                    tool_call_id = [string]$Call.id
                    content      = [string]$Output
                })
            }
        }
        # 2. Fallback: Handle markdown/raw JSON tool calls emitted in content
        elseif ($Msg.content -match '(?s)```json\s*(\{.*?\})\s*```' -or $Msg.content -match '(?s)(\{\s*"name"\s*:\s*"run_command".*\})') {
            $JsonText = $Matches[1]
            try {
                $Parsed = $JsonText | ConvertFrom-Json
                if ($Parsed.name -eq "run_command" -and $Parsed.arguments.command) {
                    $Messages.Add(@{ role = "assistant"; content = [string]$Msg.content })

                    $Output = Invoke-ModelCommand $Parsed.arguments.command

                    $Messages.Add(@{
                        role    = "user"
                        content = "Tool output for ``$($Parsed.arguments.command)``:`n$Output`nNow answer my previous request based on this output."
                    })
                    continue
                }
            } catch {
                # Fall through to normal text output if JSON parsing fails
            }
            $Messages.Add(@{ role = "assistant"; content = [string]$Msg.content })
            Write-Host "`nAssistant: $($Msg.content)" -ForegroundColor Cyan
            break
        }
        # 3. Standard text response
        else {
            $Messages.Add(@{ role = "assistant"; content = [string]$Msg.content })
            Write-Host "`nAssistant: $($Msg.content)" -ForegroundColor Cyan
            break
        }
    }
}