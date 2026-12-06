# Run the exhaustive width-2 enumeration for the given n values, sharded, at lower priority.
#   run_width2.ps1 -Ns "15,16,17" -Shards 8   (comma-separated string)
# Resumable: a shard whose output file already contains the final "seconds" line is skipped.
param([Parameter(Mandatory)][string]$Ns, [int]$Shards = 8, [int]$Parallel = 8)
$code = Split-Path -Parent $MyInvocation.MyCommand.Path
$out  = Join-Path (Split-Path -Parent $code) 'data\width2'
New-Item -ItemType Directory -Force $out | Out-Null
$exe = Join-Path $code 'bin\width2.exe'
function Done($f) { (Test-Path $f) -and ((Get-Content $f -Tail 20 | Select-String '^seconds ' -Quiet)) }
$running = @{}
$todo = [System.Collections.Queue]::new()
foreach ($n in ($Ns -split ',' | ForEach-Object { [int]$_ })) { for ($k = 0; $k -lt $Shards; $k++) {
  $f = Join-Path $out ("n{0}_s{1}of{2}.txt" -f $n, $k, $Shards)
  if (-not (Done $f)) { $todo.Enqueue(@($n, $k, $f)) } } }
$status = Join-Path $out 'queue_status.txt'
while ($todo.Count -gt 0 -or $running.Count -gt 0) {
  foreach ($key in @($running.Keys)) { if ($running[$key].HasExited) { $running.Remove($key) } }
  while ($todo.Count -gt 0 -and $running.Count -lt $Parallel) {
    $j = $todo.Dequeue()
    $p = Start-Process -FilePath $exe -ArgumentList $j[0], $j[1], $Shards, "`"$($j[2])`"" -WindowStyle Hidden -PassThru `
         -RedirectStandardOutput "$($j[2]).log" -RedirectStandardError "$($j[2]).err"
    try { $p.PriorityClass = 'BelowNormal' } catch {}
    $running["$($j[0])_$($j[1])"] = $p
  }
  "$(Get-Date -Format s) running $($running.Count), queued $($todo.Count)" | Set-Content $status
  Start-Sleep -Seconds 5
}
"$(Get-Date -Format s) done" | Add-Content $status

