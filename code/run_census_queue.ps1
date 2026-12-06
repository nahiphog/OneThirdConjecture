# Resumable census: many small shards, a few running at a time, lower priority.
#   run_census_queue.ps1 -N 12 -Shards 64 -Parallel 8
# A shard counts as finished when its output file exists AND contains the final "seconds" line, so a
# killed process never leaves a shard that looks complete. Re-running the script skips finished shards.
param([Parameter(Mandatory)][int]$N, [int]$Shards = 64, [int]$Parallel = 8)
$code = Split-Path -Parent $MyInvocation.MyCommand.Path
$out  = Join-Path (Split-Path -Parent $code) "data\census\n$N"
New-Item -ItemType Directory -Force $out | Out-Null
$gen = Join-Path $code 'bin\genposetg.exe'
$exe = Join-Path $code 'bin\census.exe'
$status = Join-Path $out 'queue_status.txt'

function Done($k) {
  $f = Join-Path $out ("n{0}_shard{1}.txt" -f $N, $k)
  (Test-Path $f) -and ((Get-Content $f -Tail 400 | Select-String '^seconds ' -Quiet))
}
$running = @{}
$todo = [System.Collections.Queue]::new()
for ($k = 0; $k -lt $Shards; $k++) { if (-not (Done $k)) { $todo.Enqueue($k) } }
"queue start $(Get-Date -Format s): $($todo.Count) of $Shards shards to run" | Set-Content $status
while ($todo.Count -gt 0 -or $running.Count -gt 0) {
  foreach ($k in @($running.Keys)) {
    if ($running[$k].HasExited) {
      if (-not (Done $k)) { "shard $k exited without a complete result (exit $($running[$k].ExitCode))" | Add-Content $status }
      $running.Remove($k)
    }
  }
  while ($todo.Count -gt 0 -and $running.Count -lt $Parallel) {
    $k = $todo.Dequeue()
    $f = Join-Path $out ("n{0}_shard{1}.txt" -f $N, $k)
    $log = Join-Path $out ("n{0}_shard{1}.log" -f $N, $k)
    $p = Start-Process -FilePath $exe -ArgumentList $N, $k, $Shards, "`"$f`"", "`"$gen`"" `
      -RedirectStandardOutput $log -RedirectStandardError "$log.err" -WindowStyle Hidden -PassThru
    try { $p.PriorityClass = 'BelowNormal' } catch {}
    $running[$k] = $p
  }
  $finished = 0; for ($k = 0; $k -lt $Shards; $k++) { if (Done $k) { $finished++ } }
  "$(Get-Date -Format s) finished $finished/$Shards, running $($running.Count), queued $($todo.Count)" | Set-Content $status
  Start-Sleep -Seconds 5
}
$finished = 0; for ($k = 0; $k -lt $Shards; $k++) { if (Done $k) { $finished++ } }
"queue end $(Get-Date -Format s): finished $finished/$Shards" | Add-Content $status
