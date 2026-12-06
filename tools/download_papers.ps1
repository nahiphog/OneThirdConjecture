$d='c:\Users\user\Desktop\Kiro\OneThirdConjecture\raw\papers'
New-Item -ItemType Directory -Force $d | Out-Null
$u=[ordered]@{
 'ACPP_2609.30888'='https://arxiv.org/html/2609.30888'
 'Aires_2609.30895'='https://arxiv.org/html/2609.30895v1'
 'AiresKahn_2509.11549'='https://arxiv.org/html/2509.11549'
 'AiresKahn_2510.26134'='https://arxiv.org/html/2510.26134v1'
 'Haqi_2608.12678'='https://arxiv.org/html/2608.12678'
 'Gupta_2607.23926'='https://arxiv.org/html/2607.23926'
 'ChanPak_survey_2311.02743'='https://arxiv.org/html/2311.02743v2'
 'Sah_1811.01500'='https://arxiv.org/html/1811.01500v2'
}
foreach($k in $u.Keys){
  curl.exe -s -L -m 90 -o "$d\$k.html" $u[$k]
  "$k $((Get-Item "$d\$k.html" -ErrorAction SilentlyContinue).Length)"
}
