$ErrorActionPreference='Continue'
$d='c:\Users\user\Desktop\Kiro\OneThirdConjecture'
$t=@('Balancing poset extensions','Balancing pairs and the cross product conjecture','The information-theoretic bound is good for merging','The gold partition conjecture','Balanced pairs in partial orders','Balancing extensions via Brunn-Minkowski','Semiorders and the 1/3-2/3 conjecture','Balance theorems for height-2 posets','The 1/3-2/3 conjecture for N-free ordered sets','Improving the 1/3-2/3 conjecture for width two posets','Sorting probability of Catalan posets','A note on merging','Balancing linear extensions of ordered sets','How good is the information theory bound in sorting','Balancing pairs in partially ordered sets','Counting linear extensions','The worst balanced partially ordered sets ladders with broken rungs')
$out=@()
foreach($x in $t){
  $u='https://api.openalex.org/works?per-page=3&select=id,title,publication_year,doi,cited_by_count&search='+[uri]::EscapeDataString($x)
  try{ $r=Invoke-RestMethod -Uri $u -TimeoutSec 60 } catch { $out+="## $x FAILED $_"; continue }
  $out+="## $x"
  foreach($w in $r.results){ $out+="$($w.id) | $($w.publication_year) | $($w.cited_by_count) | $($w.title) | $($w.doi)" }
  Start-Sleep 1
}
$out | Out-File "$d\raw\seeds.txt" -Encoding utf8
