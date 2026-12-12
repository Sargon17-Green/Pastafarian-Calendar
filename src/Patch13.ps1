Set-StrictMode -Version Latest
# Stage27 Patch13: short SAVE stream rejection; Discovery13 historic modulo remains intact.
# Wide N and the five canonical date components are outside this patch.
function Get-Patch13AcceptedRank {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory)][System.Numerics.BigInteger]$First,
        [Parameter(Mandatory)][int]$Step,
        [Parameter(Mandatory)][System.Numerics.BigInteger]$N
    )
    $m = [System.Numerics.BigInteger]$script:Discovery01M
    if ($N -lt 1 -or $N -gt $m -or $First -lt 1 -or $First -gt $m) {
        throw 'Ang N at unang sagot ay dapat nasa 1..M sa Patch13.'
    }
    if ($Step -ne -1 -and $Step -ne 1) {
        throw 'Ang hakbang ng stream ay dapat +1 o -1.'
    }
    $limit = [System.Numerics.BigInteger](($m / $N) * $N)
    $accepted = [System.Numerics.BigInteger]$First
    $skipped = [System.Numerics.BigInteger]::Zero
    if ($First -gt $limit) {
        # Arithmetic skipping is identical to iterating a contiguous rejected suffix.
        if ($Step -eq -1) {
            $skipped = [System.Numerics.BigInteger]($First - $limit)
            $accepted = $limit
        } else {
            $skipped = [System.Numerics.BigInteger]($m - $First + 1)
            $accepted = [System.Numerics.BigInteger]::One
        }
    }
    # Sa dating daloy, nailalapat ang modulo sa sagot na maaari pang tanggihan.
    # Panatilihin ang lumang pormula. Tawagin lamang ito sa unang tinanggap
    # na sagot. Tuloy-tuloy ang tinatanggihang dulo kaya tama ang pagtalon.
    $rank = oldFirstAnswerModuloRank -First $accepted -N $N
    return [pscustomobject]@{
        Rank = $rank
        Accepted = [System.Numerics.BigInteger]$accepted
        RejectedAnswers = [System.Numerics.BigInteger]$skipped
        Limit = [System.Numerics.BigInteger]$limit
    }
}
function Invoke-Patch13RejectionRank {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory)][System.Numerics.BigInteger]$CalculationDay,
        [Parameter(Mandatory)][System.Numerics.BigInteger]$TargetDay,
        [Parameter(Mandatory)][System.Numerics.BigInteger]$N,
        [Parameter(Mandatory)][int]$Seal
    )
    if ($N -lt 1 -or $N -gt $script:Discovery01M -or $Seal -lt 1 -or $Seal -gt 10) {
        throw 'Hindi wasto ang laki ng pamilya o selyo sa Patch13.'
    }
    # Iisang tunay na konteksto. Bukod ang tanong ng Discovery13 sa pagsusuri ng kasaysayan.
    $context = Invoke-CalendarDateSpaghetti -CalculationDay $CalculationDay -TargetDay $TargetDay
    $stream = Get-Discovery13AnswerStreamFromContext -Context $context -QueriedBowlId 1 -Seal $Seal
    $fixed = Get-Patch13AcceptedRank -First $stream.First -Step $stream.Step -N $N
    # Impormasyon lamang ang dating ranggo. Hindi ito gagamitin sa pagpapasya.
    $historic = [System.Numerics.BigInteger](1 + (($stream.First - 1) % $N))
    Add-BaseMetric -Context $context -Name 'discovery13.oldModulo.calls'
    Add-BaseLog -Context $context -Code 'monster.discovery13.historicalModulo' -Data ([pscustomobject]@{
        n = $N
        first = $stream.First
        step = $stream.Step
        oldRank = $historic
        rejectionSamplingApplied = $false
    })
    Add-BaseMetric -Context $context -Name 'patch13.rejectionSampling.calls'
    Add-BaseLog -Context $context -Code 'monster.patch13.shortRejection' -Data ([pscustomobject]@{
        n = $N
        historicalFirstAnswerRank = $historic
        acceptedAnswer = $fixed.Accepted
        rejectedAnswers = $fixed.RejectedAnswers
        patchedRank = $fixed.Rank
        rejectionSamplingApplied = $true
    })
    return [pscustomobject]@{
        Context = $context
        Stream = $stream
        LegacyRank = $historic
        Rank = $fixed.Rank
        Accepted = $fixed.Accepted
        RejectedAnswers = $fixed.RejectedAnswers
        Status = 'PATCH13_SHORT_REJECTION_ACTIVE'
    }
}
