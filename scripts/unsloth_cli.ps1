# Full script to run a local model with tool-calling ability using Unsloth CLI in Powershell

$ApiKey  = "$UNSLOTH_AUTH_TOKEN"
$Model   = "unsloth/$MODEL"
$BaseUrl = "$OPENAI_COMPATIBLE_ENDPOINT"
$Url     = "$BaseUrl/chat/completions"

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

        $Res = Invoke-RestMethod -Uri $Url -Method Post -Headers $Headers -Body ([System.Text.Encoding]::UTF8.GetBytes($Body))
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
                Write-Host "[Tool] Running: $($ArgsObj.command)" -ForegroundColor Yellow
                $Output = Invoke-Expression $ArgsObj.command 2>&1 | Out-String
                if ([string]::IsNullOrWhiteSpace($Output)) { $Output = "(Command completed with no output)" }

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

                    Write-Host "[Tool] Running: $($Parsed.arguments.command)" -ForegroundColor Yellow
                    $Output = Invoke-Expression $Parsed.arguments.command 2>&1 | Out-String
                    if ([string]::IsNullOrWhiteSpace($Output)) { $Output = "(Command completed with no output)" }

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