# Build every C++ tool into code\bin (genposetg is built separately by build_genposetg.ps1).
# Flags are recorded in data\MANIFEST.md. A tool that is currently running cannot be overwritten on Windows;
# stop it (or build only the others by passing names) first:   build.ps1 census trackb
param([string[]]$Only)
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$out = Join-Path $root 'bin'
New-Item -ItemType Directory -Force $out | Out-Null
$flags = @('-O2', '-std=c++17', '-Wall', '-Wextra')
$all = 'tests', 'census', 'balance_cli', 'trackb', 'triples', 'width2', 'anneal', 'widthcensus', 'findwidth', 'cpc', 'cpcsearch'
$targets = if ($Only) { $Only } else { $all }
foreach ($name in $targets) {
  & g++ @flags "$root\cpp\$name.cpp" -o "$out\$name.exe"
  if ($LASTEXITCODE -ne 0) { throw "build failed: $name" }
  Write-Host "built $name"
}
