$d='c:\Users\user\Desktop\Kiro\OneThirdConjecture'
$all=@{}
Get-ChildItem "$d\raw\arxiv_q*.xml" | % {
  $q=$_.BaseName
  try{ [xml]$x=Get-Content $_.FullName -Raw -Encoding UTF8 }catch{ "bad $q"; return }
  foreach($e in $x.feed.entry){
    $id=($e.id -replace 'http://arxiv.org/abs/','')
    if(-not $all.ContainsKey($id)){
      $all[$id]=[pscustomobject]@{id=$id;published=$e.published.Substring(0,10);title=($e.title -replace '\s+',' ');authors=(($e.author | % {$_.name}) -join ', ');summary=($e.summary -replace '\s+',' ').Trim();queries=@()}
    }
    $all[$id].queries+=$q
  }
}
$all.Values | sort published | ConvertTo-Json -Depth 3 | Out-File "$d\raw\arxiv_all.json" -Encoding utf8
"unique: $($all.Count)"
$all.Values | sort published | % { "{0}|{1}|{2}|{3}" -f $_.published,$_.id,$_.title,(($_.authors -split ', ' | select -first 3) -join ', ') }
