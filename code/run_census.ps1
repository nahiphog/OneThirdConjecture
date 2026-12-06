# Launch one detached census process per shard.
#   run_census.ps1 -N 10 -Shards 8
# Output: data\census\n10\n10_shard<k>.txt (and .gen.err). Poll with:  Get-Process census
param([Parameter(Mandatory)][int]$N, [int]$Shards = 8)
$code = Split-Path -Parent $MyInvocation.MyCommand.Path
$out  = Join-Path (Split-Path -Parent $code) "data\census\n$N"
New-Item -ItemType Directory -Force $out | Out-Null
$gen = Join-Path $code 'bin\genposetg.exe'
$exe = Join-Path $code 'bin\census.exe'
for ($k = 0; $k -lt $Shards; $k++) {
  $f = Join-Path $out ("n{0}_shard{1}.txt" -f $N, $k)
  $log = Join-Path $out ("n{0}_shard{1}.log" -f $N, $k)
  Start-Process -FilePath $exe -ArgumentList $N, $k, $Shards, "`"$f`"", "`"$gen`"" `
    -RedirectStandardOutput $log -RedirectStandardError "$log.err" -WindowStyle Hidden | Out-Null
}
Write-Host "started $Shards shards for n=$N at $(Get-Date -Format s); output in $out"
