[CmdletBinding()]
param(
    [switch]$Inventory,
    [switch]$Foundations,
    [switch]$Deploy,
    [switch]$Activate,
    [string]$OnlyWorkflow,
    [string]$WorkflowDirectory = (Join-Path (Split-Path $PSScriptRoot -Parent) 'workflows'),
    [string]$KeyFile = (Join-Path (Split-Path $PSScriptRoot -Parent) '.n8n-key')
)

$ErrorActionPreference = 'Stop'
$BaseUrl = 'http://localhost:5678/api/v1'

# The key stays in memory only. It is never written to a file or emitted.
$ApiKey = $env:N8N_API_KEY
if ([string]::IsNullOrWhiteSpace($ApiKey)) {
    if (-not (Test-Path -LiteralPath $KeyFile -PathType Leaf)) {
        throw 'N8N_API_KEY is unavailable and the configured local key file was not found.'
    }
    $ApiKey = (Get-Content -Raw -LiteralPath $KeyFile).Trim()
}
if ([string]::IsNullOrWhiteSpace($ApiKey)) {
    throw 'The n8n API key source is empty.'
}

$Headers = @{ 'X-N8N-API-KEY' = $ApiKey }

function Invoke-N8nApi {
    param(
        [Parameter(Mandatory = $true)][ValidateSet('GET','POST','PUT','PATCH','DELETE')][string]$Method,
        [Parameter(Mandatory = $true)][string]$Path,
        [object]$Body
    )

    $Request = @{
        Uri        = "$BaseUrl$Path"
        Method     = $Method
        Headers    = $Headers
        TimeoutSec = 45
    }
    if ($PSBoundParameters.ContainsKey('Body')) {
        $Request.ContentType = 'application/json'
        $Request.Body = ConvertTo-Json -InputObject $Body -Depth 100 -Compress
    }

    try {
        return Invoke-RestMethod @Request
    }
    catch {
        $Status = $null
        if ($_.Exception.Response -and $_.Exception.Response.StatusCode) {
            $Status = [int]$_.Exception.Response.StatusCode
        }
        $SafeMessage = $null
        if ($_.ErrorDetails -and $_.ErrorDetails.Message) {
            try {
                $ParsedResponse = $_.ErrorDetails.Message | ConvertFrom-Json -ErrorAction Stop
                $SafeMessage = [string]$ParsedResponse.message
                if (-not $SafeMessage -and $ParsedResponse.error) {
                    if ($ParsedResponse.error -is [string]) { $SafeMessage = [string]$ParsedResponse.error }
                    else { $SafeMessage = [string]$ParsedResponse.error.message }
                }
            } catch { $SafeMessage = $null }
        }
        if ($_.Exception.Response) {
            try {
                if ($_.Exception.Response -is [System.Net.Http.HttpResponseMessage]) {
                    $ResponseText = $_.Exception.Response.Content.ReadAsStringAsync().GetAwaiter().GetResult()
                } else {
                    $Reader = [System.IO.StreamReader]::new($_.Exception.Response.GetResponseStream())
                    $ResponseText = $Reader.ReadToEnd()
                    $Reader.Dispose()
                }
                $ParsedResponse = $ResponseText | ConvertFrom-Json -ErrorAction Stop
                if (-not $SafeMessage) { $SafeMessage = [string]$ParsedResponse.message }
                if (-not $SafeMessage -and $ParsedResponse.error) {
                    if ($ParsedResponse.error -is [string]) { $SafeMessage = [string]$ParsedResponse.error }
                    else { $SafeMessage = [string]$ParsedResponse.error.message }
                }
                if ($SafeMessage) {
                    $SafeMessage = $SafeMessage.Replace($ApiKey, '[REDACTED]')
                    $SafeMessage = [regex]::Replace($SafeMessage, '(?i)(x-n8n-api-key|authorization)\s*[:=]\s*\S+', '$1: [REDACTED]')
                    if ($SafeMessage.Length -gt 500) { $SafeMessage = $SafeMessage.Substring(0,500) }
                }
            } catch { $SafeMessage = $null }
        }
        if ($Status) {
            if ($SafeMessage) { throw "n8n API request failed on $Method $Path with HTTP ${Status}: $SafeMessage" }
            throw "n8n API request failed on $Method $Path with HTTP $Status."
        }
        throw 'n8n API request failed. Details suppressed to avoid exposing request credentials.'
    }
}

if ($Inventory) {
    $Workflows = Invoke-N8nApi -Method GET -Path '/workflows?limit=250'
    $Credentials = Invoke-N8nApi -Method GET -Path '/credentials?limit=250'
    $DataTables = Invoke-N8nApi -Method GET -Path '/data-tables'

    [pscustomobject]@{
        Workflows = @($Workflows.data | ForEach-Object {
            [pscustomobject]@{ id = $_.id; name = $_.name; active = $_.active; archived = $_.isArchived }
        })
        Credentials = @($Credentials.data | ForEach-Object {
            [pscustomobject]@{ name = $_.name; type = $_.type }
        })
        DataTables = @($DataTables.data | ForEach-Object {
            [pscustomobject]@{ id = $_.id; name = $_.name }
        })
    }
}

if ($Foundations) {
    $Schemas = @(
        [pscustomobject]@{ name = 'clients'; columns = @(
            @{ name = 'client_id'; type = 'string' }, @{ name = 'company'; type = 'string' },
            @{ name = 'industry'; type = 'string' }, @{ name = 'tone'; type = 'string' },
            @{ name = 'audience'; type = 'string' }, @{ name = 'goal'; type = 'string' },
            @{ name = 'platforms'; type = 'string' }, @{ name = 'contact_email'; type = 'string' },
            @{ name = 'telegram_chat_id'; type = 'string' }, @{ name = 'brand_keywords'; type = 'string' },
            @{ name = 'banned_words'; type = 'string' }, @{ name = 'status'; type = 'string' },
            @{ name = 'created_at'; type = 'date' }
        ) }
        [pscustomobject]@{ name = 'tasks'; columns = @(
            @{ name = 'task_id'; type = 'string' }, @{ name = 'client_id'; type = 'string' },
            @{ name = 'type'; type = 'string' }, @{ name = 'status'; type = 'string' },
            @{ name = 'current_step'; type = 'string' }, @{ name = 'error'; type = 'string' },
            @{ name = 'started_at'; type = 'date' }, @{ name = 'finished_at'; type = 'date' }
        ) }
        [pscustomobject]@{ name = 'content_calendar'; columns = @(
            @{ name = 'content_id'; type = 'string' }, @{ name = 'client_id'; type = 'string' },
            @{ name = 'task_id'; type = 'string' }, @{ name = 'platform'; type = 'string' },
            @{ name = 'title'; type = 'string' }, @{ name = 'body'; type = 'string' },
            @{ name = 'hashtags'; type = 'string' }, @{ name = 'seo_keywords'; type = 'string' },
            @{ name = 'image_prompt'; type = 'string' }, @{ name = 'image_url'; type = 'string' },
            @{ name = 'qa_score'; type = 'number' }, @{ name = 'qa_notes'; type = 'string' },
            @{ name = 'status'; type = 'string' }, @{ name = 'scheduled_at'; type = 'date' },
            @{ name = 'published_at'; type = 'date' }, @{ name = 'post_url'; type = 'string' }
        ) }
        [pscustomobject]@{ name = 'leads'; columns = @(
            @{ name = 'lead_id'; type = 'string' }, @{ name = 'client_id'; type = 'string' },
            @{ name = 'name'; type = 'string' }, @{ name = 'email'; type = 'string' },
            @{ name = 'company'; type = 'string' }, @{ name = 'message'; type = 'string' },
            @{ name = 'source'; type = 'string' }, @{ name = 'score'; type = 'string' },
            @{ name = 'score_reason'; type = 'string' }, @{ name = 'status'; type = 'string' },
            @{ name = 'unsubscribed'; type = 'boolean' }, @{ name = 'created_at'; type = 'date' }
        ) }
        [pscustomobject]@{ name = 'email_log'; columns = @(
            @{ name = 'email_id'; type = 'string' }, @{ name = 'lead_id'; type = 'string' },
            @{ name = 'client_id'; type = 'string' }, @{ name = 'type'; type = 'string' },
            @{ name = 'subject'; type = 'string' }, @{ name = 'status'; type = 'string' },
            @{ name = 'sent_at'; type = 'date' }
        ) }
        [pscustomobject]@{ name = 'reports'; columns = @(
            @{ name = 'report_id'; type = 'string' }, @{ name = 'client_id'; type = 'string' },
            @{ name = 'week'; type = 'string' }, @{ name = 'metrics_json'; type = 'string' },
            @{ name = 'summary'; type = 'string' }, @{ name = 'sent_at'; type = 'date' }
        ) }
    )

    $ExistingTables = Invoke-N8nApi -Method GET -Path '/data-tables'
    foreach ($Schema in $Schemas) {
        $Match = @($ExistingTables.data | Where-Object { $_.name -ceq $Schema.name }) | Select-Object -First 1
        if ($Match) {
            $CurrentColumns = @($Match.columns | ForEach-Object { $_.name })
            $MissingColumns = @($Schema.columns | Where-Object { $_.name -notin $CurrentColumns })
            if ($MissingColumns.Count -gt 0) {
                throw "Data table '$($Schema.name)' already exists with a different schema; no changes were made to it."
            }
            "EXISTS|$($Match.id)|$($Schema.name)"
            continue
        }

        $Result = Invoke-N8nApi -Method POST -Path '/data-tables' -Body @{ name = $Schema.name; columns = $Schema.columns }
        "CREATED_TABLE|$($Result.id)|$($Schema.name)|columns=$(@($Result.columns).Count)"
    }
}

if ($Deploy) {
    if (-not (Test-Path -LiteralPath $WorkflowDirectory -PathType Container)) {
        throw 'Workflow directory was not found.'
    }

    $Existing = Invoke-N8nApi -Method GET -Path '/workflows?limit=250'
    $Tags = Invoke-N8nApi -Method GET -Path '/tags?limit=250'
    $AgencyTag = @($Tags.data | Where-Object { $_.name -ceq 'ai-agency' }) | Select-Object -First 1
    if (-not $AgencyTag) {
        $AgencyTag = Invoke-N8nApi -Method POST -Path '/tags' -Body @{ name = 'ai-agency' }
    }
    $WorkflowFiles = @(Get-ChildItem -LiteralPath $WorkflowDirectory -Filter 'AGY-*.json' -File | Sort-Object Name)
    if ($OnlyWorkflow) {
        if (-not $OnlyWorkflow.StartsWith('AGY-', [System.StringComparison]::Ordinal)) {
            throw 'OnlyWorkflow must start with AGY-.'
        }
        $WorkflowFiles = @($WorkflowFiles | Where-Object {
            $Candidate = Get-Content -Raw -LiteralPath $_.FullName | ConvertFrom-Json
            $Candidate.name -ceq $OnlyWorkflow
        })
        if ($WorkflowFiles.Count -ne 1) { throw 'The selected AGY workflow file was not found uniquely.' }
    }
    foreach ($File in $WorkflowFiles) {
        $Workflow = Get-Content -Raw -LiteralPath $File.FullName | ConvertFrom-Json
        if (-not ([string]$Workflow.name).StartsWith('AGY-', [System.StringComparison]::Ordinal)) {
            throw 'Refusing to deploy a workflow whose name does not start with AGY-.'
        }

        $Payload = [ordered]@{
            name        = $Workflow.name
            nodes       = @($Workflow.nodes)
            connections = $Workflow.connections
            settings    = $Workflow.settings
        }
        $Match = @($Existing.data | Where-Object { $_.name -ceq $Workflow.name }) | Select-Object -First 1
        if ($Match) {
            if (-not ([string]$Match.name).StartsWith('AGY-', [System.StringComparison]::Ordinal)) {
                throw 'Refusing to update a workflow outside the AGY- namespace.'
            }
            $Result = Invoke-N8nApi -Method PUT -Path ("/workflows/{0}" -f [uri]::EscapeDataString([string]$Match.id)) -Body $Payload
            "UPDATED|$($Result.id)|$($Workflow.name)"
        }
        else {
            $Result = Invoke-N8nApi -Method POST -Path '/workflows' -Body $Payload
            "CREATED|$($Result.id)|$($Workflow.name)"
        }
        $WorkflowTags = Invoke-N8nApi -Method GET -Path ("/workflows/{0}/tags" -f [uri]::EscapeDataString([string]$Result.id))
        $TagRefs = @($WorkflowTags | ForEach-Object { @{ id = $_.id } })
        if (@($TagRefs | Where-Object { $_.id -ceq $AgencyTag.id }).Count -eq 0) {
            $TagRefs += @{ id = $AgencyTag.id }
            Invoke-N8nApi -Method PUT -Path ("/workflows/{0}/tags" -f [uri]::EscapeDataString([string]$Result.id)) -Body $TagRefs | Out-Null
        }
        "TAGGED|$($Result.id)|ai-agency"
        if ($Activate) {
            if (-not ([string]$Workflow.name).StartsWith('AGY-', [System.StringComparison]::Ordinal)) {
                throw 'Refusing to activate a workflow outside the AGY- namespace.'
            }
            Invoke-N8nApi -Method POST -Path ("/workflows/{0}/activate" -f [uri]::EscapeDataString([string]$Result.id)) -Body @{} | Out-Null
            "ACTIVATED|$($Result.id)|$($Workflow.name)"
        }
    }
}

Remove-Variable ApiKey, Headers -ErrorAction SilentlyContinue
