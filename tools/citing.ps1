$d='c:\Users\user\Desktop\Kiro\OneThirdConjecture'
$seeds=[ordered]@{
 'KahnSaks1984'='W2072370430'; 'BFT1995'='W2057647623'; 'Linial1984'='W2007732780'; 'Peczarski2006'='W2118192091'
 'Brightwell1999'='W2061329886'; 'KahnLinial1991'='W1984115717'; 'Brightwell1989'='W2000348430'; 'TGF1992'='W2077568529'
 'ZaguiaNfree'='W1735124671'; 'ZaguiaForest'='W2529205146'; 'Sah2021'='W2899242329'; 'CatalanPosets'='W3028902302'
 'Aigner1985'='W192584734'; 'Peczarski2008'='W2019922946'; 'Peczarski2019'='W2761423259'; 'Fredman1976'='W2091505308'
 'SmallBalance2018'='W2962861651'; 'LargeWidth2025'='W4415088586'; 'CrossProduct2022'='W3155029394'; 'CrossProduct2024'='W4391029864'
 'LinExtCompPairs2017'='W2293908793'
}
$all=@{}
foreach($k in $seeds.Keys){
  $id=$seeds[$k]; $cursor='*'; $n=0
  while($cursor){
    $u="https://api.openalex.org/works?filter=cites:$id&per-page=200&cursor=$cursor&select=id,title,publication_year,doi,cited_by_count,authorships,primary_location"
    try{ $r=Invoke-RestMethod -Uri $u -TimeoutSec 90 }catch{ "FAIL $k $_"; break }
    foreach($w in $r.results){
      $n++
      if(-not $all.ContainsKey($w.id)){
        $au=($w.authorships | % { $_.author.display_name }) -join '; '
        $all[$w.id]=[pscustomobject]@{id=$w.id;year=$w.publication_year;title=$w.title;authors=$au;doi=$w.doi;cites=$w.cited_by_count;venue=$w.primary_location.source.display_name;cited_seeds=@()}
      }
      $all[$w.id].cited_seeds+=$k
    }
    $cursor=$r.meta.next_cursor
    Start-Sleep -Milliseconds 700
  }
  "$k : $n citing"
}
$all.Values | Sort-Object @{e={$_.cited_seeds.Count};Descending=$true},year | ConvertTo-Json -Depth 4 | Out-File "$d\raw\citing_all.json" -Encoding utf8
"total unique: $($all.Count)"
