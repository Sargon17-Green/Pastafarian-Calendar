Set-StrictMode -Version Latest
# Stage29 / Patch14: bounded deterministic wide-composite compatibility.
# The previous short rejection Patch13 and legacy modulo Discovery13 remain untouched.
# This is NOT a guarantee of statistical-uniformity over a deterministic stream.

function Get-Patch14WideAcceptedRank {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory)][System.Numerics.BigInteger]$First,
        [Parameter(Mandatory)][int]$Step,
        [Parameter(Mandatory)][System.Numerics.BigInteger]$N
    )
    $m = [System.Numerics.BigInteger]$script:Discovery01M
    $space = [System.Numerics.BigInteger]($m * $m)
    if ($First -lt 1 -or $First -gt $m) {
        throw 'Ang unang sagot ay dapat nasa 1..M.'
    }
    if ($Step -ne -1 -and $Step -ne 1) {
        throw 'Ang hakbang ay dapat +1 o -1.'
    }
    if ($N -le $m -or $N -gt $space) {
        throw 'Ang malawak na N ay dapat nasa M+1..M^2.'
    }

    $second = [System.Numerics.BigInteger](1 + (($First - 1 + $Step + $m) % $m))
    $composite = [System.Numerics.BigInteger](1 + ($First - 1) + $m * ($second - 1))
    $limit = [System.Numerics.BigInteger](($space / $N) * $N)
    $accepted = [System.Numerics.BigInteger]$composite
    $skipped = [System.Numerics.BigInteger]::Zero
    if ($composite -gt $limit) {
        # The rejected suffix is contiguous. Skip directly to its cyclic edge.
        if ($Step -eq -1) {
            $accepted = [System.Numerics.BigInteger]$limit
            $skipped = [System.Numerics.BigInteger]($composite - $limit)
        } else {
            $accepted = [System.Numerics.BigInteger]::One
            $skipped = [System.Numerics.BigInteger]($space - $composite + 1)
        }
    }
    return [pscustomobject]@{
        Rank = [System.Numerics.BigInteger](1 + (($accepted - 1) % $N))
        Accepted = [System.Numerics.BigInteger]$accepted
        RejectedCompositeWords = [System.Numerics.BigInteger]$skipped
        Limit = [System.Numerics.BigInteger]$limit
        Composite = [System.Numerics.BigInteger]$composite
        Space = [System.Numerics.BigInteger]$space
    }
}

function Invoke-Patch14WideRank {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory)][System.Numerics.BigInteger]$CalculationDay,
        [Parameter(Mandatory)][System.Numerics.BigInteger]$TargetDay,
        [Parameter(Mandatory)][System.Numerics.BigInteger]$N,
        [Parameter(Mandatory)][int]$Seal
    )
    $m = [System.Numerics.BigInteger]$script:Discovery01M
    if ($N -le $m -or $N -gt ($m * $m) -or $Seal -lt 1 -or $Seal -gt 10) {
        throw 'Hindi wasto ang wide family o seal sa Patch14.'
    }

    # Run the single established Stage25 predecessor, no second context.
    $context = Invoke-CalendarDateSpaghetti -CalculationDay $CalculationDay -TargetDay $TargetDay
    $stream = Get-Discovery13AnswerStreamFromContext -Context $context -QueriedBowlId 1 -Seal $Seal
    $fixed = Get-Patch14WideAcceptedRank -First $stream.First -Step $stream.Step -N $N
    Add-BaseMetric -Context $context -Name 'patch14.wideCompatibility.calls'
    Add-BaseLog -Context $context -Code 'monster.patch14.wideCompatibility' -Data ([pscustomobject]@{
        n = $N
        first = $stream.First
        step = $stream.Step
        composite = $fixed.Composite
        acceptedComposite = $fixed.Accepted
        rejectedCompositeWords = $fixed.RejectedCompositeWords
        patchedRank = $fixed.Rank
        statisticalUniformityClaimed = $false
    })
    return [pscustomobject]@{
        Context = $context
        Stream = $stream
        Rank = $fixed.Rank
        Accepted = $fixed.Accepted
        RejectedCompositeWords = $fixed.RejectedCompositeWords
        Status = 'PATCH14_WIDE_DETERMINISTIC_COMPATIBILITY'
    }
}

# Hiwalay ang mga dating tungkulin sa itaas para sa makasaysayang dalawang digit.
function Get-Patch14Digit {
    param(
        [Parameter(Mandatory)][System.Numerics.BigInteger]$First,
        [Parameter(Mandatory)][int]$Step,
        [Parameter(Mandatory)][System.Numerics.BigInteger]$Index
    )
    # Ang digit ay ang sagot sa singsing na binawasan ng isa.
    return Get-Discovery01RegularMod -X ($First - 1 + $Index * $Step)
}

function Get-Patch14MalawakNaRanggo {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory)][System.Numerics.BigInteger]$First,
        [Parameter(Mandatory)][int]$Step,
        [Parameter(Mandatory)][System.Numerics.BigInteger]$N
    )
    $batayan = $script:Discovery01M
    if ($N -le $batayan) { throw 'Ang malawak na landas ay para sa N na higit sa M.' }
    if ($First -lt 1 -or $First -gt $batayan) { throw 'Labas sa 1..M ang unang sagot.' }
    if ($Step -ne 1 -and $Step -ne -1) { throw 'Ang hakbang ay dapat +1 o -1.' }

    $saklaw = $batayan
    $dami = [System.Numerics.BigInteger]::One
    while ($saklaw -lt $N) {
        $saklaw *= $batayan
        $dami += 1
    }
    $salita = [System.Numerics.BigInteger]::One
    $bigat = [System.Numerics.BigInteger]::One
    $puwesto = [System.Numerics.BigInteger]::Zero
    while ($puwesto -lt $dami) {
        $digit = Get-Patch14Digit -First $First -Step $Step -Index $puwesto
        $salita += $bigat * $digit
        $bigat *= $batayan
        $puwesto += 1
    }
    $hangganan = [System.Numerics.BigInteger]::Divide($saklaw,$N) * $N
    $sagot = $salita
    $bilang = [System.Numerics.BigInteger]::Zero
    if ($salita -gt $hangganan) {
        # Pagtitipid: iwasan ang napakahabang paglakad, walang bagong digit.
        # Pagkakatumbas: lahat sa [L+1,P] ay tinatanggihan. Pababa, L ang una.
        # Pataas, tanging pagkatapos ng P babalik sa 1. Kasama ang P sa bilang.
        # Mga gilid: L, L+1, pagbalik sa 1, M^k at M^k+1 sa dalawang direksiyon.
        # Kaligtasan: walang tinatanggap sa pagitan. Bilang lamang ang 4096
        # para sa tuwirang paglakad, hindi hangganan ng N o ng mga pagtanggi.
        $layo = if ($Step -eq 1) { $saklaw - $salita + 1 } else { $salita - $hangganan }
        if ($layo -le 4096) {
            while ($sagot -gt $hangganan) {
                $sagot += $Step
                if ($sagot -gt $saklaw) { $sagot = [System.Numerics.BigInteger]::One }
                $bilang += 1
            }
        } else {
            $bilang = $layo
            $sagot = if ($Step -eq 1) { [System.Numerics.BigInteger]::One } else { $hangganan }
        }
    }
    if ($sagot -lt 1 -or $sagot -gt $hangganan) { throw 'Hindi tinanggap ang sagot.' }
    $ranggo = Get-Discovery13LumangModulo -First $sagot -N $N
    return [pscustomobject]@{
        Rank = $ranggo
        Accepted = $sagot
        RejectedCompositeWords = $bilang
        Limit = $hangganan
        Composite = $salita
        Space = $saklaw
        Places = $puwesto
    }
}

function Get-Patch14Ranggo {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory)][System.Numerics.BigInteger]$First,
        [Parameter(Mandatory)][int]$Step,
        [Parameter(Mandatory)][System.Numerics.BigInteger]$N
    )
    if ($N -lt 1) { throw 'Kailangan ang positibong N.' }
    if ($N -le $script:Discovery01M) {
        return Get-Patch13AcceptedRank -First $First -Step $Step -N $N
    }
    return Get-Patch14MalawakNaRanggo -First $First -Step $Step -N $N
}

function Invoke-Patch14Ranggo {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory)][System.Numerics.BigInteger]$CalculationDay,
        [Parameter(Mandatory)][System.Numerics.BigInteger]$TargetDay,
        [Parameter(Mandatory)][System.Numerics.BigInteger]$N,
        [Parameter(Mandatory)][int]$Seal
    )
    if ($N -lt 1 -or $Seal -lt 1 -or $Seal -gt 10) { throw 'Mali ang laki o selyo sa PATCH14.' }
    if ($N -le $script:Discovery01M) {
        return Invoke-Patch13RejectionRank -CalculationDay $CalculationDay -TargetDay $TargetDay -N $N -Seal $Seal
    }
    $konteksto = Invoke-CalendarDateSpaghetti -CalculationDay $CalculationDay -TargetDay $TargetDay
    $daloy = Get-Discovery13AnswerStreamFromContext -Context $konteksto -QueriedBowlId 1 -Seal $Seal
    $pili = Get-Patch14Ranggo -First $daloy.First -Step $daloy.Step -N $N
    Add-BaseMetric -Context $konteksto -Name 'patch14.malawak'
    Add-BaseLog -Context $konteksto -Code 'monster.patch14.malawak' -Data ([pscustomobject]@{
        n = $N
        first = $daloy.First
        step = $daloy.Step
        places = $pili.Places
        composite = $pili.Composite
        acceptedComposite = $pili.Accepted
        rejectedCompositeWords = $pili.RejectedCompositeWords
        patchedRank = $pili.Rank
        statisticalUniformityClaimed = $false
    })
    return [pscustomobject]@{
        Context = $konteksto
        Stream = $daloy
        Rank = $pili.Rank
        Accepted = $pili.Accepted
        RejectedCompositeWords = $pili.RejectedCompositeWords
        Places = $pili.Places
        Status = 'PATCH14_MALAWAK'
    }
}
