Set-StrictMode -Version Latest

# DISCOVERY15. Laki lamang ang natatanggap ng lumang tanong.
function oldGateQuestionDay {
    [CmdletBinding()]
    param([Parameter(Mandatory)][System.Numerics.BigInteger]$Magnitude)
    if ($Magnitude -lt 1) { throw 'Dapat positibo ang laki ng hakbang sa tarangkahan.' }
    return ($script:Discovery02FoundationDay + $Magnitude)
}

function Invoke-Discovery15Agwat {
    [CmdletBinding()]
    param([Parameter(Mandatory)][System.Numerics.BigInteger]$SignedGateStep)
    if ($SignedGateStep -eq 0) { throw 'Ang sero ay pundasyon at walang agwat.' }
    # Sa lumang landas, nawawala ang tanda bago itanong ang araw.
    $araw = oldGateQuestionDay -Magnitude ([System.Numerics.BigInteger]::Abs($SignedGateStep))
    $pili = Invoke-Patch14Ranggo -CalculationDay $script:Discovery02FoundationDay -TargetDay $araw -N 922 -Seal 1
    $agwat = $pili.Rank + 41
    if ($agwat -lt 42 -or $agwat -gt 963) { throw 'Labas sa saklaw ang agwat ng tarangkahan.' }
    Add-BaseMetric -Context $pili.Context -Name 'discovery15.tanong'
    Add-BaseLog -Context $pili.Context -Code 'monster.discovery15.tarangkahan' -Data ([pscustomobject]@{
        hakbang = $SignedGateStep
        araw = $araw
        ranggo = $pili.Rank
        agwat = $agwat
    })
    return [pscustomobject]@{
        Context = $pili.Context
        SignedGateStep = $SignedGateStep
        QuestionDay = $araw
        Rank = $pili.Rank
        Gap = $agwat
    }
}
