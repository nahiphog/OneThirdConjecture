# Run a sharded tool (trackb or triples) for given n values, a few shards at a time, resumable.
#   run_tool.ps1 -Tool trackb -Ns "9,10,11" -Shards 8 -Parallel 8
# Output: data\<tool>\n<N>\n<N>_shard<k>.txt. A shard is finished when its file contains the "seconds" line.
param([Parameter(Mandatory)][string]$Tool, [Parameter(Mandatory)][string]$Ns, [int]$Shards = 8, [int]$Parallel = 8)
$code = Split-Path -Parent $MyInvocation.MyCommand.Path
$root = Split-Path -Parent $code
$exe  = Join-Path $code "bin\$Tool.exe"
$gen  = Join-Path $code 'bin\genposetg.exe'
$status = Join-Path $root "data\$Tool\queue_status.txt"
New-Item -ItemType Directory -Force (Split-Path $status) | Out-Null
function Done($f) { (Test-Path $f) -and ((Get-Content $f -Tail 5 | Select-String '^seconds ' -Quiet)) }
$todo = [System.Collections.Queue]::new()
foreach ($n in ($Ns -split ',' | ForEach-Object { [int]$_ })) {
  $dir = Join-Path $root "data\$Tool\n$n"
  New-Item -ItemType Directory -Force $dir | Out-Null
  $sh = if ($n -le 5) { 1 } else { $Shards }
  for ($k = 0; $k -lt $sh; $k++) {
    $f = Join-Path $dir ("n{0}_shard{1}.txt" -f $n, $k)
    if (-not (Done $f)) { $todo.Enqueue(@($n, $k, $sh, $f)) }
  }
}
$running = @{}
while ($todo.Count -gt 0 -or $running.Count -gt 0) {
  foreach ($key in @($running.Keys)) { if ($running[$key].HasExited) { $running.Remove($key) } }
  while ($todo.Count -gt 0 -and $running.Count -lt $Parallel) {
    $j = $todo.Dequeue()
    $p = Start-Process -FilePath $exe -ArgumentList $j[0], $j[1], $j[2], "`"$($j[3])`"", "`"$gen`"" -WindowStyle Hidden -PassThru `
         -RedirectStandardOutput "$($j[3]).log" -RedirectStandardError "$($j[3]).err"
    try { $p.PriorityClass = 'BelowNormal' } catch {}
    $running["$($j[0])_$($j[1])"] = $p
  }
  "$(Get-Date -Format s) running $($running.Count), queued $($todo.Count)" | Set-Content $status
  Start-Sleep -Seconds 4
}
"$(Get-Date -Format s) done" | Add-Content $status
