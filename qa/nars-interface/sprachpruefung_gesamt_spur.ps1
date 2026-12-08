param([ValidateSet("B","D")][string]$Zustand="D")
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$ProgressPreference='SilentlyContinue'
$e='spur_nachweise'
New-Item -ItemType Directory -Force $e|Out-Null
$r=[ordered]@{status='VORBEREITUNG';stufe1='NICHT_ABGENOMMEN';quelle='1c8c708c0f0086d13c223be9ca635c3fb295b374';native_ausgefuehrt=$false;prozess_beendet=$false;spitzen_arbeitsspeicher_stichprobe=0;import_exakt=0;letzter_lueckenloser_import=0;suite_status='NICHT_AUSGEFUEHRT';abnahmemarke_erzeugt=$false;fehler=@()}
$anzahl=if($Zustand -ceq 'B'){95}else{114}
if($Zustand -ceq 'B'){$r.quelle='b93ba0b9e4e15ba8fa7903b8bff827763b39507c'}
$r['zustand']=$Zustand
$p=$null
$m=$null
try {
  $rt=(Resolve-Path 'verified_runtime').Path
  $exe=Join-Path $rt 'NARS2000.exe'
  if(@(Get-ChildItem -LiteralPath $rt -File).Count -ne 4 -or (Get-FileHash $exe -Algorithm SHA256).Hash.ToLowerInvariant() -cne '192b7bd3c06a64ef57bfe1ea7f04e5d5d511ae9cd07323cfd211710891e2069d'){throw 'Laufzeit stimmt nicht überein.'}
  $ws=Join-Path $env:RUNNER_TEMP 'gesamt_grund.ws.nars'
  Invoke-WebRequest -Uri 'https://www.nars2000.org/download/workspaces/2by2.ws.nars' -OutFile $ws -MaximumRedirection 3 -TimeoutSec 90
  $prefix=Join-Path $env:RUNNER_TEMP 'sprachpruefung_gesamt_spur'
  $candidate=$prefix+'.ws.nars';$marke=$prefix+'_marke.txt'
  if((Test-Path $candidate) -or (Test-Path $marke)){throw 'Alte Prüfergebnisse vorhanden.'}
  & python qa/nars-interface/sprachpruefung_gesamt_spur.py --quelle $ws --kandidat $candidate --nachweis "$e/kandidat.json" --marke $marke --zustand $Zustand
  if($LASTEXITCODE -ne 0){throw 'Kandidatenerzeugung fehlgeschlagen.'}
  $m=Get-Content "$e/kandidat.json" -Raw -Encoding utf8|ConvertFrom-Json
  if($m.quelle -cne $r.quelle -or $m.basis -cne 'b93ba0b9e4e15ba8fa7903b8bff827763b39507c' -or $m.funktionen -ne $anzahl -or $m.belege.Count -ne $anzahl -or $m.dateien.Count -ne 5 -or $m.abnahmemarke_erzeugt -ne $false -or $m.urspruengliche_abnahmemarke_bytes -ne 113 -or $m.stufe1 -cne 'NICHT_ABGENOMMEN' -or $m.native_ausgefuehrt -ne $false -or $m.suite -cne 'RunStage01Tests' -or (Get-FileHash $candidate -Algorithm SHA256).Hash.ToLowerInvariant() -cne $m.kandidat_sha256){throw 'Kandidatenvertrag verletzt.'}
  $r['kandidat_sha256']=$m.kandidat_sha256
  $alle=@($m.belege|ForEach-Object {$_.pfad})+@($m.beginn,$m.rueckkehr,$m.ec,$m.et,$m.marke,$m.spur)
  if(@($alle|Sort-Object -Unique).Count -ne ($anzahl+6) -or @($m.belege.name|Sort-Object -Unique).Count -ne $anzahl){throw 'Nachweisinventar weicht ab.'}
  foreach($f in $alle){if(Test-Path -LiteralPath $f){throw 'Alte Nachweise vorhanden.'}}
  $p=Start-Process -FilePath $exe -ArgumentList ('"'+$prefix+'"') -WorkingDirectory $rt -PassThru
  $r.native_ausgefuehrt=$true
  $deadline=[DateTime]::UtcNow.AddSeconds(600)
  while([DateTime]::UtcNow -lt $deadline){
    $p.Refresh()
    if($p.HasExited){break}
    $r.spitzen_arbeitsspeicher_stichprobe=[Math]::Max([long]$r.spitzen_arbeitsspeicher_stichprobe,[long]$p.WorkingSet64)
    if($p.WorkingSet64 -gt 2147483648){$r.fehler+='Arbeitsspeichergrenze überschritten.';break}
    if((Test-Path -LiteralPath $marke -PathType Leaf) -and (Get-Item -LiteralPath $marke).Length -ge $m.marke_token.Length){break}
    Start-Sleep -Milliseconds 250
  }
  $p.Refresh()
  if(-not $p.HasExited){& taskkill.exe /PID $p.Id /T /F 2>&1|Out-Null;try{Wait-Process -Id $p.Id -Timeout 8 -ErrorAction Stop}catch{};$p.Refresh()}
  $r.prozess_beendet=$p.HasExited
  if(-not $r.prozess_beendet){throw 'Prüfprozess nicht beendet.'}
  function Beleg([string]$Pfad,[string]$Token,[string]$Name){
    if(-not(Test-Path -LiteralPath $Pfad -PathType Leaf)){return $false}
    Copy-Item -LiteralPath $Pfad -Destination "$e/$Name"
    return ([Convert]::ToBase64String([IO.File]::ReadAllBytes($Pfad)) -ceq [Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes($Token)))
  }
  $rows=@();$gap=$false
  foreach($b in $m.belege){
    $i=[int]$b.nach
    if($i -ne $rows.Count+1){throw 'Importreihenfolge weicht ab.'}
    $exakt=Beleg $b.pfad $b.token ('nach_{0:D3}.txt' -f $i)
    if($exakt){$r.import_exakt++}else{$gap=$true}
    if($exakt -and -not $gap){$r.letzter_lueckenloser_import=$i}
    $rows+=@{nach=$i;name=$b.name;exakt=$exakt}
  }
  $r['importbelege']=$rows
  $r['beginn_exakt']=Beleg $m.beginn $m.beginn_token 'beginn.txt'
  $r['rueckkehr_exakt']=Beleg $m.rueckkehr $m.rueckkehr_token 'rueckkehr.txt'
  $r['marke_exakt']=Beleg $m.marke $m.marke_token 'marke.txt'
  foreach($feld in @('ec','et')){if(Test-Path -LiteralPath $m.$feld -PathType Leaf){Copy-Item -LiteralPath $m.$feld -Destination "$e/$feld.txt";$r[$feld]=[IO.File]::ReadAllText($m.$feld).Trim()}}
  if($r.import_exakt -ne $anzahl -or $r.letzter_lueckenloser_import -ne $anzahl){throw 'Gesamtimport nicht belegt.'}
  if(-not $r.beginn_exakt -or -not $r.marke_exakt -or -not $r.Contains('ec') -or -not $r.Contains('et')){throw 'Suite-Nachweise unvollständig.'}
  if($r.ec -ceq '0'){
    $r.suite_status='FEHLER'
    if($r.rueckkehr_exakt -or -not(Test-Path -LiteralPath $m.spur -PathType Leaf)){throw 'Fehlerpfad nicht belegt.'}
    Copy-Item -LiteralPath $m.spur -Destination "$e/spur.txt"
    & python qa/nars-interface/sprachpruefung_gesamt_spur.py auswerten "$e/kandidat.json" "$e/spur.txt" "$e/spurauswertung.json" $r.ec
    if($LASTEXITCODE -ne 0){throw 'Spurauswertung fehlgeschlagen.'}
    $r.status='FEHLERPFAD_ERFASST_NICHT_ABGENOMMEN'
    return
  }
  if($r.ec -cnotin @('1','2') -or -not $r.rueckkehr_exakt -or $r.et -cne '0 0' -or $r.fehler.Count -ne 0){throw 'Suite-Rückkehr nicht bestätigt.'}
  if(-not(Test-Path -LiteralPath $m.spur -PathType Leaf)){throw 'Ablaufspur fehlt.'}
  Copy-Item -LiteralPath $m.spur -Destination "$e/spur.txt"
  & python qa/nars-interface/sprachpruefung_gesamt_spur.py auswerten "$e/kandidat.json" "$e/spur.txt" "$e/spurauswertung.json" $r.ec
  if($LASTEXITCODE -ne 0){throw 'Spurauswertung fehlgeschlagen.'}
  $r.suite_status='ERFOLGREICH_ZURUECKGEKEHRT'
  $r.status='SUITE_MIT_SPUR_ZURUECKGEKEHRT_NICHT_ABGENOMMEN'
} catch {
  $r.fehler+=$_.Exception.Message;$r.status='NICHT_BESTAETIGT';throw
} finally {
  if($null -ne $p){$p.Refresh();if(-not $p.HasExited){& taskkill.exe /PID $p.Id /T /F 2>&1|Out-Null;try{Wait-Process -Id $p.Id -Timeout 8 -ErrorAction Stop}catch{};$p.Refresh()};$r.prozess_beendet=$p.HasExited}
  $r|ConvertTo-Json -Depth 12|Set-Content -Encoding utf8 "$e/native.json"
  if($null -ne $p -and -not $r.prozess_beendet){throw 'Prüfprozess nicht beendet.'}
}
