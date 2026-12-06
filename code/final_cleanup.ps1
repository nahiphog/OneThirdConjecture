# Final tidy-up, with a timer per step. Writes raw\final_cleanup_log.txt.
$root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $root
$log = Join-Path $root 'raw\final_cleanup_log.txt'
"start $(Get-Date -Format s)" | Set-Content $log
function Step($name, [scriptblock]$body) {
  $sw = [Diagnostics.Stopwatch]::StartNew()
  try { $out = & $body 2>&1 | Out-String; $ok = $true } catch { $out = "$_"; $ok = $false }
  $sw.Stop()
  "[{0}] {1}: {2:N1} s`n{3}" -f $(if ($ok) {'ok'} else {'FAILED'}), $name, $sw.Elapsed.TotalSeconds, $out.Trim() | Add-Content $log
}
Step 'remove scratch files' { Remove-Item data\cpcsearch\test_*, data\cpcsearch\timing_* -ErrorAction SilentlyContinue; 'done' }
Step 'leftover jobs before' { (Get-Process cpc,cpcsearch,census,trackb,triples,width2,anneal,widthcensus,genposetg,findwidth -ErrorAction SilentlyContinue | Measure-Object).Count }
Step 'build all tools' { powershell -NoProfile -File code\build.ps1 }
Step 'unit tests' { .\code\bin\tests.exe }
Step 'manifest' { $env:PYTHONIOENCODING = 'utf-8'; python code\py\make_manifest.py }
Step 'remove caches' { Get-ChildItem -Recurse -Directory -Filter __pycache__ | Remove-Item -Recurse -Force; 'done' }
Step 'leftover jobs after' { (Get-Process cpc,cpcsearch,census,trackb,triples,width2,anneal,widthcensus,genposetg,findwidth -ErrorAction SilentlyContinue | Measure-Object).Count }
"end $(Get-Date -Format s)" | Add-Content $log
