$d='c:\Users\user\Desktop\Kiro\OneThirdConjecture'
$j=Get-Content "$d\raw\citing_all.json" -Raw | ConvertFrom-Json
$ids=@($j | ? { ($_.cited_seeds | ? {$_ -ne 'Fredman1976'}).Count -gt 0 } | % { $_.id -replace 'https://openalex.org/','' })
$ids+=@('W2072370430','W2057647623','W2007732780','W2118192091','W2061329886','W1984115717','W2000348430','W2077568529','W1735124671','W2529205146','W2899242329','W3028902302','W192584734','W2019922946','W2761423259','W2091505308','W2962861651','W4415088586','W3155029394','W4391029864','W2293908793','W1974745849','W2075164088')
$ids=$ids | select -Unique
$res=@()
foreach($id in $ids){
  $u="https://api.openalex.org/works/${id}?select=id,title,publication_year,doi,abstract_inverted_index,authorships,primary_location,cited_by_count"
  try{ $w=Invoke-RestMethod -Uri $u -TimeoutSec 60 }catch{ "FAIL $id $_"; continue }
  $abs=''
  if($w.abstract_inverted_index){
    $pairs=@(); foreach($p in $w.abstract_inverted_index.PSObject.Properties){ foreach($pos in $p.Value){ $pairs+=[pscustomobject]@{pos=[int]$pos;w=$p.Name} } }
    $abs=(($pairs | sort pos | % {$_.w}) -join ' ')
  }
  $res+=[pscustomobject]@{id=$w.id;year=$w.publication_year;title=$w.title;authors=(($w.authorships | % {$_.author.display_name}) -join '; ');doi=$w.doi;venue=$w.primary_location.source.display_name;cited_by=$w.cited_by_count;abstract=$abs}
  Start-Sleep -Milliseconds 300
}
$res | sort year | ConvertTo-Json -Depth 3 | Out-File "$d\raw\openalex_abstracts.json" -Encoding utf8
"saved $($res.Count)"
