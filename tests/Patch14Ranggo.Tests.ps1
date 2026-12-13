[CmdletBinding()]
param([string]$Talaan)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$ugat = Split-Path -Parent $PSScriptRoot
. (Join-Path $ugat 'src/MonsterSkeleton.ps1')
. (Join-Path $ugat 'oracle/NormativeCore.ps1')

# Itala ang tunay na pagkakasunod, pati ang pagkuha ng bawat digit.
$script:pauna14 = (Get-Command Get-Patch14Digit).ScriptBlock
$script:lumang14 = (Get-Command Get-Discovery13LumangModulo).ScriptBlock
$script:agos14 = (Get-Command Get-Discovery13AnswerStreamFromContext).ScriptBlock
$script:mgaTawag14 = New-Object 'System.Collections.Generic.List[string]'
$script:mgaTanong14 = 0
function Get-Patch14Digit {
    param($First,$Step,$Index)
    $script:mgaTawag14.Add("D/$First/$Step/$Index")
    & $script:pauna14 -First $First -Step $Step -Index $Index
}
function Get-Discovery13LumangModulo {
    param($First,$N)
    $script:mgaTawag14.Add("R/$First/$N")
    & $script:lumang14 -First $First -N $N
}
function Get-Discovery13AnswerStreamFromContext {
    param($Context,$QueriedBowlId,$Seal)
    $script:mgaTanong14++
    & $script:agos14 -Context $Context -QueriedBowlId $QueriedBowlId -Seal $Seal
}
function Sukatin-Salita14($Daloy,$K) {
    # Mula sa pinakamataas na puwesto pababa, gamit ang mga sagot ng orakulo.
    $v = [System.Numerics.BigInteger]::Zero
    for ($i = $K - 1; $i -ge 0; $i--) {
        $v = $v * $script:M + (Get-NormAnswerAt -Stream $Daloy -K $i) - 1
    }
    return ($v + 1)
}
function Suriin-Tawag14($Daloy,$N,$K,$X) {
    $d = if ($K -gt 1) { $K } else { 0 }
    if ($script:mgaTawag14.Count -ne ($d + 1)) { throw 'Sobra o kulang ang tawag.' }
    for ($i = 0; $i -lt $d; $i++) {
        if ($script:mgaTawag14[$i] -cne "D/$($Daloy.First)/$($Daloy.Step)/$i") { throw 'Maling digit o pagkakasunod.' }
    }
    if ($script:mgaTawag14[$d] -cne "R/$X/$N") { throw 'Mali ang oras o argumento ng modulo.' }
}
function Sukatin-Inaasahan14($Daloy,$N) {
    $k = 1
    while ([System.Numerics.BigInteger]::Pow($script:M,$k) -lt $N) { $k++ }
    $p = [System.Numerics.BigInteger]::Pow($script:M,$k)
    $w = Sukatin-Salita14 $Daloy $k
    $l = $p - ($p % $N)
    $x = $w
    if ($w -gt $l) {
        $x = if ($Daloy.Step -eq 1) { [System.Numerics.BigInteger]::One } else { $l }
    }
    $t = Get-NormRegularMod (($x - $w) * $Daloy.Step) $p
    if ($t -gt 0) {
        $bago = (Get-NormRegularMod ($w - 1 + ($t - 1) * $Daloy.Step) $p) + 1
        if ($bago -le $l) { throw 'May naunang tinanggap.' }
    }
    $r = (Get-NormRegularMod ($x - 1) $N) + 1
    if ($t -le 4096) {
        if ((Get-NormChooseRank -Stream $Daloy -N $N) -ne $r) { throw 'Salungat sa tuwirang orakulo.' }
    }
    return [pscustomobject]@{ K=$k; P=$p; W=$w; L=$l; X=$x; T=$t; R=$r }
}
try {
    $b = Get-NormM
    $isa = [System.Numerics.BigInteger]::One
    $kaso = New-Object 'System.Collections.Generic.List[object]'
    $tala = New-Object 'System.Collections.Generic.List[string]'
    foreach ($n14 in @($isa,($b-1),$b,($b+1),($b*$b-1),($b*$b),($b*$b+1),($b*$b*$b-1),($b*$b*$b),($b*$b*$b+1),([System.Numerics.BigInteger]::Pow($b,4)+1),([System.Numerics.BigInteger]::Pow($b,5)+1),([System.Numerics.BigInteger]::Pow($b,9)+1))) {
        foreach ($f14 in @($isa,($isa+1),([System.Numerics.BigInteger]::Divide($b,2)),($b-1),$b)) {
            foreach ($s14 in @(-1,1)) {
                $kaso.Add([pscustomobject]@{First=$f14;Step=$s14;N=$n14})
            }
        }
    }
    foreach ($k14 in 2..4) {
        foreach ($s14 in @(-1,1)) {
            $f14 = if ($s14 -eq 1) { $b - $k14 + 1 } else { $isa }
            $w14 = Sukatin-Salita14 ([pscustomobject]@{First=$f14;Step=$s14}) $k14
            foreach ($d14 in @(0,1,4096,4097,$b)) {
                $kaso.Add([pscustomobject]@{First=$f14;Step=$s14;N=($w14-$d14)})
            }
        }
    }
    $malawak=0; $lampas=0; $pataas=0; $pababa=0; $mahaba=0; $digit=0
    foreach ($a14 in $kaso) {
        $e14 = Sukatin-Inaasahan14 $a14 $a14.N
        $script:mgaTawag14.Clear()
        $v14 = Get-Patch14Ranggo -First $a14.First -Step $a14.Step -N $a14.N
        Suriin-Tawag14 $a14 $a14.N $e14.K $e14.X
        if ($v14.Rank -ne $e14.R -or $v14.Accepted -ne $e14.X -or $v14.Limit -ne $e14.L) { throw "Maling pagpili sa kaso $($tala.Count+1)" }
        if ($e14.K -gt 1) {
            if ($v14.Places -ne $e14.K -or $v14.Space -ne $e14.P -or $v14.Composite -ne $e14.W) { throw 'Maling bilang ng digit o malawak na salita.' }
            $t14 = $v14.RejectedCompositeWords
            $malawak++; $digit += $e14.K
            if ($e14.K -gt 2) { $lampas++ }
            $tala.Add((@($a14.First,$a14.Step,$a14.N,$v14.Places,$v14.Space,$v14.Composite,$v14.Limit,$v14.Accepted,$t14,$v14.Rank) -join ','))
        } else {
            $t14 = $v14.RejectedAnswers
            $tala.Add((@($a14.First,$a14.Step,$a14.N,1,$b,$a14.First,$v14.Limit,$v14.Accepted,$t14,$v14.Rank) -join ','))
        }
        if ($t14 -isnot [System.Numerics.BigInteger] -or $t14 -ne $e14.T) { throw 'Maling bilang ng pagtanggi.' }
        if ($t14 -gt 4096) { $mahaba++ }
        if ($t14 -gt 0) { if ($a14.Step -eq 1) { $pataas++ } else { $pababa++ } }
    }
    if ($tala.Count -ne 160 -or $malawak -ne 130 -or $lampas -ne 90 -or $digit -ne 490 -or $mahaba -ne 14 -or $pataas -ne 13 -or $pababa -ne 13) { throw 'Hindi kumpleto ang saklaw.' }
    Write-Host 'KASO=160 MAIKLI=30 MALAWAK=130 LAMPAS_M2=90 DIGIT=490 MODULO=160'
    Write-Host 'TUWIRANG_ORAKULO=146 MAHABA=14 PATAAS=13 PABABA=13'
    $mali = 0
    foreach ($subok in @(
        { Get-Patch14Ranggo 1 1 0 }, { Get-Patch14Ranggo 1 1 -1 },
        { Get-Patch14Ranggo 0 1 $b }, { Get-Patch14Ranggo 1 2 $b },
        { Get-Patch14Ranggo 0 1 ($b+1) }, { Get-Patch14Ranggo ($b+1) -1 ($b+1) },
        { Get-Patch14Ranggo 1 0 ($b+1) }, { Get-Patch14Ranggo 1 -2 ($b*$b+1) },
        { Get-Patch14MalawakNaRanggo 1 1 $b }, { oldFirstAnswerModuloRank 1 ($b+1) },
        { oldFirstAnswerModuloRank ($b+1) 1 }, { Get-Patch14WideAcceptedRank 1 1 ($b*$b+1) },
        { Invoke-Patch14Ranggo 1 1 0 1 }, { Invoke-Patch14Ranggo 1 1 $b 0 },
        { Invoke-Patch14Ranggo 1 1 ($b+1) 11 }
    )) {
        $script:mgaTawag14.Clear()
        try { [void](& $subok) }
        catch {
            if ($_.Exception -isnot [System.Management.Automation.RuntimeException] -or $_.FullyQualifiedErrorId -cne $_.Exception.Message) { throw }
            $mali++
        }
        if ($script:mgaTawag14.Count -ne 0 -or $script:mgaTanong14 -ne 0) { throw 'Nagtanong bago suriin ang saklaw.' }
    }
    if ($mali -ne 15) { throw 'Hindi tumanggi sa lahat ng maling datos.' }
    Write-Host "BANTAY=$mali"
    $araw = Get-NormFoundationDay
    $tunay = 0
    foreach ($layo14 in @(0,3,11)) {
        $pakay = $araw + $layo14
        $sarsa = Invoke-NormSauce -CalculationDay $araw -TargetDay $pakay
        $selyo = if ($layo14 -eq 0) { 1 } elseif ($layo14 -eq 3) { 6 } else { 10 }
        $daloy = Get-NormAnswerStream -SauceResult $sarsa -QueriedBowlId 1 -Seal $selyo
        foreach ($n14 in @($b,($b+1),($b*$b+1))) {
            $e14 = Sukatin-Inaasahan14 $daloy $n14
            $script:mgaTawag14.Clear()
            $script:mgaTanong14 = 0
            $r14 = Invoke-Patch14Ranggo -CalculationDay $araw -TargetDay $pakay -N $n14 -Seal $selyo
            Suriin-Tawag14 $daloy $n14 $e14.K $e14.X
            if ($script:mgaTanong14 -ne 1 -or $r14.Context.patch12InvocationCount -ne 1 -or $r14.Context.legacyOrderMemoryWriteCount -ne 58 -or $r14.Stream.First -ne $daloy.First -or $r14.Stream.Step -ne $daloy.Step -or $r14.Rank -ne $e14.R -or $r14.Accepted -ne $e14.X) { throw 'Mali ang tunay na daloy.' }
            if ($n14 -le $b) {
                if ($r14.Status -cne 'PATCH13_SHORT_REJECTION_ACTIVE' -or $r14.RejectedAnswers -ne $e14.T) { throw 'Maling maikling landas.' }
            } else {
                if ($r14.Status -cne 'PATCH14_MALAWAK' -or $r14.RejectedCompositeWords -ne $e14.T -or $r14.Places -ne $e14.K -or $r14.Context.metrics['patch14.malawak'] -ne 1) { throw 'Maling malawak na landas.' }
            }
            Write-Host "LAYO=$layo14 SELYO=$selyo K=$($e14.K) HAKBANG=$($daloy.Step) RANGGO=$($r14.Rank)"
            $tunay++
        }
    }
    if ($tunay -ne 9) { throw 'Kulang ang tunay na daloy.' }
    if ($Talaan) { [IO.File]::WriteAllLines($Talaan,$tala.ToArray(),[Text.Encoding]::ASCII) }
    Write-Host 'TUNAY=9'
    Write-Host 'PATCH14=PUMASA'
} finally {
    Set-Item Function:Get-Patch14Digit $script:pauna14
    Set-Item Function:Get-Discovery13LumangModulo $script:lumang14
    Set-Item Function:Get-Discovery13AnswerStreamFromContext $script:agos14
}
