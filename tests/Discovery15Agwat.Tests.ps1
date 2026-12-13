[CmdletBinding()]
param([ValidateSet(0,1,2)][int]$Laki=0)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$ugat15 = Split-Path -Parent $PSScriptRoot
. (Join-Path $ugat15 'src/MonsterSkeleton.ps1')
. (Join-Path $ugat15 'oracle/NormativeScroll.ps1')
$f15 = Get-NormFoundationDay
if ($script:Discovery02FoundationDay -ne $f15 -or $f15 -ne -15055671) { throw 'Maling pundasyon.' }
$bantay15 = 0
foreach ($kaso15 in @({ oldGateQuestionDay -Magnitude 0 },{ oldGateQuestionDay -Magnitude -1 },{ Invoke-Discovery15Agwat -SignedGateStep 0 })) {
    try { [void](& $kaso15) } catch {
        if ($_.FullyQualifiedErrorId -cne $_.Exception.Message -or $_.Exception.Message -cnotin @('Dapat positibo ang laki ng hakbang sa tarangkahan.','Ang sero ay pundasyon at walang agwat.')) { throw }
        $bantay15++
    }
}
if ($bantay15 -ne 3) { throw 'Kulang ang pagsusuri ng mga bantay.' }
$script:tanong15 = (Get-Command oldGateQuestionDay).ScriptBlock
$script:sukat15 = New-Object 'System.Collections.Generic.List[System.Numerics.BigInteger]'
function oldGateQuestionDay {
    param([System.Numerics.BigInteger]$Magnitude)
    $script:sukat15.Add($Magnitude)
    & $script:tanong15 -Magnitude $Magnitude
}
$mgaLaki = if ($Laki -eq 0) { 1,2 } else { $Laki }
$tama15 = 0
$lihis15 = 0
$kaiba15 = 0
try {
    foreach ($n15 in $mgaLaki) {
        $positibo = Get-NormPositiveGateGap -N $n15
        $negatibo = Get-NormNegativeGateGap -N $n15
        foreach ($s15 in @($n15,(-$n15))) {
            $script:sukat15.Clear()
            $a15 = Invoke-Discovery15Agwat -SignedGateStep $s15
            $dapat15 = if ($s15 -gt 0) { $positibo } else { $negatibo }
            $q15 = $f15 + $s15
            $c15 = $a15.Context
            if ($script:sukat15.Count -ne 1 -or $script:sukat15[0] -ne $n15 -or $a15.SignedGateStep -ne $s15) { throw 'Maling bilang o laki ng lumang tanong.' }
            if ($c15.calculationDay -ne $f15 -or $c15.targetDay -ne $a15.QuestionDay -or $c15.legacyOrderMemoryWriteCount -ne 58 -or $c15.patch12InvocationCount -ne 1 -or $c15.patch12QueriedBowlId -ne 1 -or $c15.metrics['discovery15.tanong'] -ne 1 -or $c15.metrics['patch13.rejectionSampling.calls'] -ne 1) { throw 'Nagbago ang tunay na daloy.' }
            if ($a15.Gap -ne ($a15.Rank + 41) -or $a15.Gap -lt 42 -or $a15.Gap -gt 963 -or $dapat15 -lt 42 -or $dapat15 -gt 963) { throw 'Maling ranggo o agwat.' }
            Write-Host "HAKBANG=$s15 ARAW=$($a15.QuestionDay) TAMA=$q15 AGWAT=$($a15.Gap) ORAKULO=$dapat15"
            if ($a15.QuestionDay -eq $q15) {
                if ($a15.Gap -ne $dapat15) { throw 'Tamang araw ngunit maling agwat.' }
                $tama15++
            } else {
                if ($s15 -gt 0 -or $a15.QuestionDay -ne ($f15 + $n15) -or ($a15.QuestionDay - $q15) -ne 2*$n15 -or $a15.Gap -ne $positibo) { throw 'Ibang dahilan ng paglihis.' }
                $lihis15++
                if ($a15.Gap -ne $negatibo) { $kaiba15++ }
            }
        }
    }
} finally {
    Set-Item Function:oldGateQuestionDay $script:tanong15
}
if ($lihis15 + $tama15 -ne 2*@($mgaLaki).Count) { throw 'Kulang ang mga kaso.' }
Write-Host "BANTAY=$bantay15 TUGMA=$tama15 LIHIS_ARAW=$lihis15 LIHIS_AGWAT=$kaiba15"
if ($lihis15 -gt 0) { exit 15 }
exit 0
