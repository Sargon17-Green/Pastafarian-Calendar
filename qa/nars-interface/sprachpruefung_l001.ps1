param([ValidateSet('C','D')][string]$Zustand,[ValidateSet('basis_ec','geteilt','direkt')][string]$Modus)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$ProgressPreference='SilentlyContinue'
$e='sprachpruefung_nachweise'
New-Item -ItemType Directory -Force $e | Out-Null
$r=[ordered]@{zustand=$Zustand;modus=$Modus;stufe1='NICHT_ABGENOMMEN';status='VORBEREITUNG';native_ausgefuehrt=$false;marke_exakt=$false;prozess_beendet=$false;spitzen_arbeitsspeicher_stichprobe=0;fehler=@()}
$p=$null
try {
  $rt=(Resolve-Path 'verified_runtime').Path
  $exe=Join-Path $rt 'NARS2000.exe'
  if(@(Get-ChildItem -LiteralPath $rt -File).Count -ne 4 -or (Get-FileHash -LiteralPath $exe -Algorithm SHA256).Hash.ToLowerInvariant() -cne '192b7bd3c06a64ef57bfe1ea7f04e5d5d511ae9cd07323cfd211710891e2069d'){throw 'Laufzeit stimmt nicht überein.'}
  $ws=Join-Path $env:RUNNER_TEMP 'sprachpruefung_grund.ws.nars'
  Invoke-WebRequest -Uri 'https://www.nars2000.org/download/workspaces/2by2.ws.nars' -OutFile $ws -MaximumRedirection 3 -TimeoutSec 90
  $prefix=Join-Path $env:RUNNER_TEMP ('sprachpruefung_'+$Zustand)
  $candidate=$prefix+'.ws.nars';$werte=$prefix+'_werte.txt';$marke=$prefix+'_marke.txt'
  foreach($f in @($candidate,$werte,$marke)){if(Test-Path -LiteralPath $f){throw 'Alte Prüfergebnisse vorhanden.'}}
  & python qa/nars-interface/sprachpruefung_l001.py --zustand $Zustand --modus $Modus --quelle $ws --kandidat $candidate --nachweis "$e/kandidat.json" --werte $werte --marke $marke
  if($LASTEXITCODE -ne 0){throw 'Kandidatenerzeugung fehlgeschlagen.'}
  $m=Get-Content "$e/kandidat.json" -Raw -Encoding utf8|ConvertFrom-Json
  if($m.stufe1 -cne 'NICHT_ABGENOMMEN' -or $m.zustand -cne $Zustand -or $m.modus -cne $Modus -or $m.native_ausgefuehrt -ne $false -or (Get-FileHash $candidate -Algorithm SHA256).Hash.ToLowerInvariant() -cne $m.kandidat_sha256){throw 'Kandidatenvertrag verletzt.'}
  $r['kandidat_sha256']=$m.kandidat_sha256
  $p=Start-Process -FilePath $exe -ArgumentList ('"'+$prefix+'"') -WorkingDirectory $rt -PassThru
  $r.native_ausgefuehrt=$true
  $deadline=[DateTime]::UtcNow.AddSeconds(60)
  while([DateTime]::UtcNow -lt $deadline){
    $p.Refresh()
    if($p.HasExited){break}
    $r.spitzen_arbeitsspeicher_stichprobe=[Math]::Max([long]$r.spitzen_arbeitsspeicher_stichprobe,[long]$p.WorkingSet64)
    if($p.WorkingSet64 -gt 2147483648){throw 'Arbeitsspeichergrenze überschritten.'}
    if((Test-Path -LiteralPath $marke -PathType Leaf) -and (Get-Item -LiteralPath $marke).Length -ge $m.marke.Length){break}
    Start-Sleep -Milliseconds 250
  }
  # Erst beenden, dann die von NARS gesperrten Dateien unverändert lesen.
  $p.Refresh()
  if(-not $p.HasExited){& taskkill.exe /PID $p.Id /T /F 2>&1|Out-Null;try{Wait-Process -Id $p.Id -Timeout 8 -ErrorAction Stop}catch{};$p.Refresh()}
  $r.prozess_beendet=$p.HasExited
  if(-not $r.prozess_beendet){throw 'Prüfprozess nicht beendet.'}
  if(Test-Path -LiteralPath $marke -PathType Leaf){
    Copy-Item $marke "$e/marke.txt"
    $r.marke_exakt=([Convert]::ToBase64String([IO.File]::ReadAllBytes($marke)) -ceq [Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes($m.marke)))
  }
  if(Test-Path -LiteralPath $werte -PathType Leaf){Copy-Item $werte "$e/werte.txt"}
  if(-not $r.marke_exakt -or -not(Test-Path "$e/werte.txt")){throw 'Exakter nativer Teilnachweis fehlt.'}
  $zeilen=[IO.File]::ReadAllLines((Join-Path (Get-Location).Path "$e/werte.txt"))
  foreach($i in 1..3){
    foreach($s in @("AUSDRUCK_VOR=$i","AUSDRUCK_NACH=$i")){
      if(@($zeilen|Where-Object {$_ -ceq $s}).Count -ne 1){throw ('Unvollständiger Teilnachweis: '+$s)}
    }
  }
  if(@($zeilen|Where-Object {$_ -ceq 'PRUEFUNG_ERREICHT_ENDE=1'}).Count -ne 1 -or @($zeilen|Where-Object {$_ -ceq 'PRUEF_WERT=1'}).Count -ne 1){throw 'Rückgabebeleg fehlt.'}
  $pflicht=@("MODUS=$Modus",'AUFRUF_VOR=1')
  switch($Modus){
    'basis_ec' {if(@($zeilen|Where-Object {$_ -cmatch '^EC1=[123]
} catch {
  $r.fehler+=$_.Exception.Message;$r.status='NICHT_BESTAETIGT';throw
} finally {
  if($null -ne $p){
    $p.Refresh()
    if(-not $p.HasExited){& taskkill.exe /PID $p.Id /T /F 2>&1|Out-Null;try{Wait-Process -Id $p.Id -Timeout 8 -ErrorAction Stop}catch{};$p.Refresh()}
    $r.prozess_beendet=$p.HasExited
  }
  $r|ConvertTo-Json -Depth 10|Set-Content -Encoding utf8 "$e/native.json"
  if($null -ne $p -and -not $r.prozess_beendet){throw 'Prüfprozess nicht beendet.'}
}
}).Count -ne 1){throw 'Basisrückgabe fehlt.'}}
    'geteilt' {$pflicht+=@('AUSWERTUNG_VOR=1','AUSWERTUNG_NACH=1','WERT=7','FORM=1','VERGLEICH_VOR=1','VERGLEICH_NACH=1')}
    'direkt' {$pflicht+=@('DIREKT_NACH=1')}
  }
  foreach($s in $pflicht){if(@($zeilen|Where-Object {$_ -ceq $s}).Count -ne 1){throw ('Nachweis fehlt: '+$s)}}
  $r.status='TEILPRUEFUNG_BESTANDEN'
} catch {
  $r.fehler+=$_.Exception.Message;$r.status='NICHT_BESTAETIGT';throw
} finally {
  if($null -ne $p){
    $p.Refresh()
    if(-not $p.HasExited){& taskkill.exe /PID $p.Id /T /F 2>&1|Out-Null;try{Wait-Process -Id $p.Id -Timeout 8 -ErrorAction Stop}catch{};$p.Refresh()}
    $r.prozess_beendet=$p.HasExited
  }
  $r|ConvertTo-Json -Depth 10|Set-Content -Encoding utf8 "$e/native.json"
  if($null -ne $p -and -not $r.prozess_beendet){throw 'Prüfprozess nicht beendet.'}
}
