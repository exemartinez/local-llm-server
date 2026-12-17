<#
.SYNOPSIS
Controls the configured Ollama model on Isengard.

.DESCRIPTION
Start preloads the model through Ollama's API and keeps it resident for the
chosen duration. Stop unloads it. Status reports the models currently loaded
by the server. This script does not start or stop the Ollama server itself.
#>
[CmdletBinding()]
param(
    [ValidateSet('Start', 'Stop', 'Status')]
    [string]$Action = 'Status',

    [string]$Endpoint = 'http://192.168.0.214:11434',

    [string]$Model = 'gemma4:26b',

    # Ollama accepts durations such as 5m/24h, 0 to unload, or -1 to retain.
    [string]$KeepAlive = '-1',

    [ValidateRange(1, 262144)]
    [int]$ContextLength = 4096
)

$ErrorActionPreference = 'Stop'
$baseUrl = $Endpoint.TrimEnd('/')

function Invoke-OllamaJson {
    param(
        [Parameter(Mandatory)] [string]$Path,
        [hashtable]$Body
    )

    $uri = "$baseUrl$Path"
    if ($null -eq $Body) {
        return Invoke-RestMethod -Uri $uri -Method Get
    }

    return Invoke-RestMethod -Uri $uri -Method Post -ContentType 'application/json' `
        -Body ($Body | ConvertTo-Json -Depth 8)
}

try {
    $version = Invoke-OllamaJson -Path '/api/version'
    Write-Host "Ollama $($version.version) at $baseUrl"

    switch ($Action) {
        'Status' {
            $loaded = Invoke-OllamaJson -Path '/api/ps'
            if (-not $loaded.models -or $loaded.models.Count -eq 0) {
                Write-Host 'No models are currently loaded.'
            }
            else {
                $loaded.models | Select-Object name, size_vram, size, expires_at, details | Format-List
            }
        }

        'Start' {
            $response = Invoke-OllamaJson -Path '/api/generate' -Body @{
                model = $Model
                stream = $false
                keep_alive = $KeepAlive
                options = @{ num_ctx = $ContextLength }
            }
            Write-Host "Loaded $Model (keep-alive: $KeepAlive; context: $ContextLength tokens)."
            $response | Select-Object model, done, done_reason, load_duration, total_duration | Format-List
        }

        'Stop' {
            [void](Invoke-OllamaJson -Path '/api/generate' -Body @{
                model = $Model
                keep_alive = 0
            })
            Write-Host "Unload requested for $Model."
        }
    }
}
catch {
    Write-Error "Ollama $Action failed for ${baseUrl}: $($_.Exception.Message)"
    exit 1
}
