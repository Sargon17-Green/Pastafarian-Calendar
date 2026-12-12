[CmdletBinding()]
param([switch]$SukatinAngDati)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$ugat = Split-Path -Parent $PSScriptRoot
. (Join-Path $ugat 'src/MonsterSkeleton.ps1')
. (Join-Path $ugat 'oracle/NormativeCore.ps1')
# Ibalik sa wakas ang mismong lumang tungkulin. Hindi binabago ng tala ang sagot.
$script:orihinal13 = (Get-Command oldFirstAnswerModuloRank -CommandType Function).ScriptBlock
$script:tawag13 = New-Object 'System.Collections.Generic.List[string]'
function oldFirstAnswerModuloRank {
    param([System.Numerics.BigInteger]$First,[System.Numerics.BigInteger]$N)
    $script:tawag13.Add(('{0}/{1}' -f $First,$N))
    & $script:orihinal13 -First $First -N $N
}
try {
    $modulo = Get-NormM
    $bilang = 0
    $salungat = 0
    $tinanggihan = 0
    $pataas = 0
    $pababa = 0
    foreach ($dami in @(1,2,3,7,10,97,720,($modulo - 1),$modulo)) {
        [System.Numerics.BigInteger]$n13 = $dami
        $hangganan = $modulo - ($modulo % $n13)
        $simula = @([System.Numerics.BigInteger]::One,$hangganan,$modulo)
        if ($hangganan -lt $modulo) { $simula += ($hangganan + 1) }
        foreach ($una in ($simula | Select-Object -Unique)) {
            foreach ($hakbang in @(-1,1)) {
                $script:tawag13.Clear()
                $aktuwal = Get-Patch13AcceptedRank -First $una -Step $hakbang -N $n13
                $daloy = [pscustomobject]@{First=$una;Step=$hakbang}
                $ranggo = Get-NormChooseRankShort -Stream $daloy -N $n13
                $pos = [System.Numerics.BigInteger]::Zero
                do {
                    $sagot = Get-NormAnswerAt -Stream $daloy -K $pos
                    if ($sagot -le $hangganan) { break }
                    $pos += 1
                    if ($pos -gt 720) { throw 'Labas sa hangganan ng tuwirang pagsusuri' }
                } while ($true)
                if ($aktuwal.Rank -ne $ranggo -or $aktuwal.Accepted -ne $sagot -or $aktuwal.Limit -ne $hangganan -or $aktuwal.RejectedAnswers -ne $pos) { throw 'Hindi tugma ang ranggo o bilang ng hakbang' }
                if ($pos -gt 0) {
                    $tinanggihan++
                    if ($hakbang -eq 1) { $pataas++ } else { $pababa++ }
                }
                if ($script:tawag13.Count -ne 1 -or $script:tawag13[0] -cne ('{0}/{1}' -f $sagot,$n13)) { $salungat++ }
                $bilang++
            }
        }
    }
    Write-Host "TUGMANG_RANGGO=$bilang"
    Write-Host "PAGTANGGI=$tinanggihan PATAAS=$pataas PABABA=$pababa"
    Write-Host "MALING_TAWAG_SA_TUWIRANG_PAGSUBOK=$salungat"
    if ($bilang -ne 56 -or $tinanggihan -ne 20 -or $pataas -ne 10 -or $pababa -ne 10) { throw 'Kulang ang mga kaso' }
    $f13 = Get-NormFoundationDay
    $tunay = 0
    $maaga = 0
    foreach ($delta in @(0,3,11)) {
        $t13 = $f13 + $delta
        $sarsa = Invoke-NormSauce -CalculationDay $f13 -TargetDay $t13
        $pili = 0
        foreach ($selyo in 1..10) {
            $agos = Get-NormAnswerStream -SauceResult $sarsa -QueriedBowlId 1 -Seal $selyo
            if (($agos.First - 1) * 2 -gt $modulo) { $pili=$selyo; break }
        }
        if ($pili -eq 0) { throw 'Walang angkop na selyo' }
        # Ang unang sagot ay N+1 at N>M/2. N ang huling tatanggapin.
        # Sa -1, tatama agad sa N. Sa +1, laktawan ang natitirang dulo hanggang 1.
        $n13 = $agos.First - 1
        $dapat = if ($agos.Step -eq -1) { $n13 } else { [System.Numerics.BigInteger]::One }
        $layo = if ($agos.Step -eq -1) { [System.Numerics.BigInteger]::One } else { $modulo - $n13 }
        $script:tawag13.Clear()
        $r13 = Invoke-Patch13RejectionRank -CalculationDay $f13 -TargetDay $t13 -N $n13 -Seal $pili
        if ($r13.Stream.First -ne $agos.First -or $r13.Stream.Step -ne $agos.Step -or $r13.Accepted -ne $dapat -or $r13.Rank -ne $dapat -or $r13.LegacyRank -ne 1 -or $r13.RejectedAnswers -ne $layo -or $r13.Context.legacyOrderMemoryWriteCount -ne 58 -or $r13.Context.patch12InvocationCount -ne 1) { throw 'Maling sukat sa tunay na daloy' }
        if ($script:tawag13.Count -ne 1) { throw 'Dapat isang beses lamang ang lumang tawag' }
        if ($script:tawag13[0] -ceq ('{0}/{1}' -f $agos.First,$n13)) { $maaga++ }
        elseif ($script:tawag13[0] -cne ('{0}/{1}' -f $dapat,$n13)) { throw 'Maling sagot sa modulo' }
        Write-Host "DELTA=$delta SELYO=$pili UNA=$($agos.First) N=$n13 HAKBANG=$($agos.Step) TAWAG=$($script:tawag13[0]) TINANGGAP=$dapat"
        $tunay++
    }
    Write-Host "TUNAY=$tunay MAAGA=$maaga"
    if ($tunay -ne 3) { throw 'Kulang ang tunay na daloy' }
    if ($SukatinAngDati) {
        if ($maaga -ne 3 -or $salungat -ne 56) { throw 'Hindi napatunayan ang lumang pagkakasunod' }
        Write-Host 'PATCH13_ORDER=VIOLATION_CONFIRMED'
    } else {
        if ($maaga -ne 0 -or $salungat -ne 0) { throw 'Hindi tinanggap muna ang sagot' }
        Write-Host 'PATCH13_ORDER=PASS'
    }
} finally {
    Set-Item -LiteralPath Function:oldFirstAnswerModuloRank -Value $script:orihinal13
}
