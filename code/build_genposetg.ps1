# Build genposetg (nauty 2.9.3, Apache-2.0) with MinGW gcc, without autoconf.
#
# nauty ships nauty.h and gtools.h with Linux feature switches already filled in
# (normally ./configure rewrites them). MinGW lacks several POSIX calls, so this script
# copies the pristine source to third_party\nauty_build_mingw and switches those features
# off in the COPY. The downloaded original is never modified.
#
# Compile flags follow nauty's makefile.in:
#   S  = -DWORDSIZE=16            S1 = -DMAXN=WORDSIZE -DWORDSIZE=16
# genposetg only supports WORDSIZE 16, i.e. posets with at most 16 elements.
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$orig = Join-Path $root 'third_party\nauty2_9_3'
$src  = Join-Path $root 'third_party\nauty_build_mingw'
$out  = Join-Path $root 'bin'
$obj  = Join-Path $out 'obj'

if (Test-Path $src) { Remove-Item -Recurse -Force $src }
Copy-Item -Recurse $orig $src
New-Item -ItemType Directory -Force $obj | Out-Null

function Switch-Off([string]$file, [string[]]$names) {
  $t = [IO.File]::ReadAllText($file)
  foreach ($n in $names) {
    $new = [regex]::Replace($t, "(?m)^(#define\s+$n\s+)1\b", '${1}0')
    if ($new -eq $t) { throw "macro $n not found as '1' in $file" }
    $t = $new
  }
  [IO.File]::WriteAllText($file, $t)
}
Switch-Off "$src\nauty.h" @('HAVE_FLOCKFILE','HAS_STDIO_UNLOCK','STDIO_UNLOCK_DECL','STDIO_FLOCKFILE_DECL')
Switch-Off "$src\gtools.h" @('HAVE_PIPE','HAVE_WAIT','HAVE_WAIT_H','HAVE_POPEN','POPEN_DEC','HAVE_FORK',
  'HAVE_SETENV','SETENV_DEC','HAVE_ENDIAN_H','HAVE_FSEEKO','FSEEKO_DEC','HAVE_SIGACTION',
  'HAVE_SIGPROCMASK','ALLOW_INTERRUPT','HAVE_GUNZIP','SIGALTSTACK_DEC')
$g = [IO.File]::ReadAllText("$src\gtools.h").Replace('@have_crypto@','0')
[IO.File]::WriteAllText("$src\gtools.h", $g)

function Run([string[]]$cmdArgs) {
  & gcc @cmdArgs
  if ($LASTEXITCODE -ne 0) { Pop-Location; throw "gcc failed: $($cmdArgs -join ' ')" }
}
Push-Location $src
$S  = @('-DWORDSIZE=16')
$S1 = @('-DMAXN=WORDSIZE','-DWORDSIZE=16')
Run (@('-O3','-c') + $S  + @('gtools.c',    '-o', "$obj\gtoolsS.o"))
Run (@('-O3','-c') + $S1 + @('nauty.c',     '-o', "$obj\nautyS1.o"))
Run (@('-O3','-c') + $S1 + @('nautil.c',    '-o', "$obj\nautilS1.o"))
Run (@('-O3','-c') + $S1 + @('naugraph.c',  '-o', "$obj\naugraphS1.o"))
Run (@('-O3','-c') + $S  + @('nausparse.c', '-o', "$obj\nausparseS.o"))
Run (@('-O3','-c') + $S  + @('schreier.c',  '-o', "$obj\schreierS.o"))
Run (@('-O3','-c') +       @('naurng.c',    '-o', "$obj\naurng.o"))
Run (@('-O3') + $S1 + @('genposetg.c', '-o', "$out\genposetg.exe",
     "$obj\gtoolsS.o","$obj\nautyS1.o","$obj\nautilS1.o","$obj\naugraphS1.o",
     "$obj\nausparseS.o","$obj\schreierS.o","$obj\naurng.o"))
Pop-Location
Write-Host "built $out\genposetg.exe"
