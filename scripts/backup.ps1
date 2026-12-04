[CmdletBinding()]
param([string]$ProjectRoot=(Split-Path $PSScriptRoot -Parent))
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.IO.Compression.FileSystem
$stamp=Get-Date -Format 'yyyyMMdd-HHmmss'
$backupDir=Join-Path $ProjectRoot 'backups'
New-Item -ItemType Directory -Path $backupDir -Force|Out-Null
$zipPath=Join-Path $backupDir "depi-agency-$stamp.zip"
$include=@('workflows','docs','scripts','tests')
$excludeName='(?i)(^\.n8n-key$|^\.env($|\.)|\.env$|^\.git$|\.pem$|\.key$|secret|password|token)'
$secretPattern='(?im)(?:api[_-]?key|access[_-]?token|password|app[_-]?password|client[_-]?secret)\s*[:=]\s*["'']?[A-Za-z0-9._\-+/=]{20,}|\b\d{8,10}:[A-Za-z0-9_-]{30,}\b|\bsk-[A-Za-z0-9_-]{20,}\b|\bBearer\s+[A-Za-z0-9._\-]{20,}'
$files=New-Object System.Collections.Generic.List[object]
foreach($dir in $include){$root=Join-Path $ProjectRoot $dir;if(Test-Path -LiteralPath $root -PathType Container){foreach($f in Get-ChildItem -LiteralPath $root -File -Recurse){$rel=$f.FullName.Substring($ProjectRoot.Length).TrimStart('\','/');if($rel -match $excludeName){continue};$text=Get-Content -LiteralPath $f.FullName -Raw -ErrorAction SilentlyContinue;if($text -and $text -match $secretPattern){throw "Backup stopped: secret-like pattern detected in $rel; matching content suppressed."};$files.Add([pscustomobject]@{File=$f;Relative=$rel})|Out-Null}}
}
if($files.Count -eq 0){throw 'No project files found to back up.'}
$archive=[System.IO.Compression.ZipFile]::Open($zipPath,[System.IO.Compression.ZipArchiveMode]::Create)
try{foreach($item in $files){[System.IO.Compression.ZipFileExtensions]::CreateEntryFromFile($archive,$item.File.FullName,$item.Relative,[System.IO.Compression.CompressionLevel]::Optimal)|Out-Null}}finally{$archive.Dispose()}
$check=[System.IO.Compression.ZipFile]::OpenRead($zipPath);$hits=0
try{foreach($entry in $check.Entries){if($entry.FullName -match $excludeName){$hits++;continue};$reader=New-Object System.IO.StreamReader($entry.Open());try{$text=$reader.ReadToEnd();if($text -match $secretPattern){$hits++}}finally{$reader.Dispose()}}}finally{$check.Dispose()}
if($hits -gt 0){Remove-Item -LiteralPath $zipPath -Force;throw "Backup secret scan failed ($hits matches); archive removed and matching content suppressed."}
$info=Get-Item -LiteralPath $zipPath
"BACKUP=$($info.FullName)"
"SIZE_BYTES=$($info.Length)"
"FILES=$($files.Count)"
'SECRET_SCAN=PASS (0 matches; excluded .n8n-key, .env files, .git, and secret-pattern filenames)'

