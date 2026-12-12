Set-StrictMode -Version Latest
$strictUtf8MetadataRoot = Split-Path -Parent (Split-Path -Parent $PSCommandPath)
. (Join-Path $strictUtf8MetadataRoot 'src/StrictUtf8StageMetadata.ps1')
. (Join-Path $strictUtf8MetadataRoot 'src/FrozenStage42MetadataComparator.ps1')
. (Join-Path $strictUtf8MetadataRoot 'src/StageMetadataState.ps1')

function New-StrictUtf8TestBytes {
    param([string]$Text, [switch]$WithBom)
    $encoding = [System.Text.UTF8Encoding]::new($false, $true)
    [byte[]]$body = $encoding.GetBytes($Text)
    if (-not $WithBom) { return ,$body }

    [byte[]]$combined = New-Object byte[] ($body.Length + 3)
    $combined[0] = 0xEF
    $combined[1] = 0xBB
    $combined[2] = 0xBF
    if ($body.Length -gt 0) {
        [System.Array]::Copy($body, 0, $combined, 3, $body.Length)
    }
    return ,$combined
}

function Assert-StrictUtf8Failure {
    param(
        [object]$Result,
        [string]$ReasonCode,
        [string]$Name,
        [object]$LineNumber = $null,
        [string]$Key = $null
    )
    Assert-StageTrue -Condition (-not [bool]$Result.Success) -Name ($Name + ' rejected')
    Assert-StageEqual -Expected $ReasonCode -Actual $Result.ReasonCode -Name ($Name + ' reason')
    if ($null -ne $LineNumber) {
        Assert-StageEqual -Expected $LineNumber -Actual $Result.LineNumber -Name ($Name + ' line')
    }
    if ($null -ne $Key) {
        Assert-StageEqual -Expected $Key -Actual $Result.Key -Name ($Name + ' key')
    }
    Assert-StageEqual -Expected 0 -Actual $Result.Values.Count -Name ($Name + ' exposes no partial map')
}

$lf = [string][char]10
$cr = [string][char]13
$validText = 'A=1' + $lf + 'B=two' + $lf
$validBytes = New-StrictUtf8TestBytes -Text $validText
$validBefore = [System.Convert]::ToBase64String($validBytes)
$valid = ConvertFrom-StrictStageMetadataBytes -Bytes $validBytes -RequiredKeys @('A', 'B')
Assert-StageTrue -Condition $valid.Success -Name 'Valid LF input accepted'
Assert-StageEqual -Expected 'OK' -Actual $valid.ReasonCode -Name 'Valid LF reason'
Assert-StageEqual -Expected 'LF' -Actual $valid.LineEnding -Name 'LF detected'
Assert-StageEqual -Expected '1' -Actual $valid.Values['A'] -Name 'First value preserved'
Assert-StageEqual -Expected 'two' -Actual $valid.Values['B'] -Name 'Second value preserved'
Assert-StageEqual -Expected $validBefore -Actual ([System.Convert]::ToBase64String($validBytes)) -Name 'Parser does not mutate input bytes'

$crlfText = 'A=1' + $cr + $lf + 'B=2' + $cr + $lf
$crlf = ConvertFrom-StrictStageMetadataBytes -Bytes (New-StrictUtf8TestBytes -Text $crlfText) -RequiredKeys @('A', 'B')
Assert-StageTrue -Condition $crlf.Success -Name 'Valid CRLF input accepted'
Assert-StageEqual -Expected 'CRLF' -Actual $crlf.LineEnding -Name 'CRLF detected'

$bom = ConvertFrom-StrictStageMetadataBytes -Bytes (New-StrictUtf8TestBytes -Text $validText -WithBom) -RequiredKeys @('A', 'B')
Assert-StageTrue -Condition $bom.Success -Name 'One leading UTF-8 BOM accepted'
Assert-StageTrue -Condition $bom.BomPresent -Name 'Leading BOM recorded'

$noFinalNewline = ConvertFrom-StrictStageMetadataBytes -Bytes (New-StrictUtf8TestBytes -Text 'A=1') -RequiredKeys @('A')
Assert-StageTrue -Condition $noFinalNewline.Success -Name 'Missing final newline accepted'
Assert-StageEqual -Expected 'NONE' -Actual $noFinalNewline.LineEnding -Name 'No line ending identified'

$blankLines = ConvertFrom-StrictStageMetadataBytes -Bytes (New-StrictUtf8TestBytes -Text ($lf + 'A=1' + $lf + $lf + 'B=2' + $lf)) -RequiredKeys @('A', 'B')
Assert-StageTrue -Condition $blankLines.Success -Name 'Empty lines ignored'
Assert-StageEqual -Expected 2 -Actual $blankLines.Values.Count -Name 'Blank lines add no keys'

$equalsText = 'VALUE=alpha=beta=gamma'
$equalsResult = ConvertFrom-StrictStageMetadataBytes -Bytes (New-StrictUtf8TestBytes -Text $equalsText) -RequiredKeys @('VALUE')
Assert-StageEqual -Expected 'alpha=beta=gamma' -Actual $equalsResult.Values['VALUE'] -Name 'Split only at first equals'

$spaceText = 'VALUE= leading and trailing '
$spaceResult = ConvertFrom-StrictStageMetadataBytes -Bytes (New-StrictUtf8TestBytes -Text $spaceText) -RequiredKeys @('VALUE')
Assert-StageEqual -Expected ' leading and trailing ' -Actual $spaceResult.Values['VALUE'] -Name 'Value whitespace preserved exactly'

$hebrewValue = ([char]0x05D8).ToString() + [char]0x05D2 + [char]0x05DC + [char]0x05D5 + [char]0x05D2 + ' / Filipino'
$unicodeResult = ConvertFrom-StrictStageMetadataBytes -Bytes (New-StrictUtf8TestBytes -Text ('NATURAL_LANGUAGE=' + $hebrewValue)) -RequiredKeys @('NATURAL_LANGUAGE')
Assert-StageTrue -Condition $unicodeResult.Success -Name 'Unicode value accepted'
Assert-StageEqual -Expected $hebrewValue -Actual $unicodeResult.Values['NATURAL_LANGUAGE'] -Name 'Unicode value preserved ordinally'

$duplicateSame = ConvertFrom-StrictStageMetadataBytes -Bytes (New-StrictUtf8TestBytes -Text ('A=1' + $lf + 'A=1' + $lf)) -RequiredKeys @()
Assert-StrictUtf8Failure -Result $duplicateSame -ReasonCode 'DUPLICATE_KEY' -Name 'Identical duplicate' -LineNumber 2 -Key 'A'

$duplicateDifferent = ConvertFrom-StrictStageMetadataBytes -Bytes (New-StrictUtf8TestBytes -Text ('A=1' + $lf + 'A=2')) -RequiredKeys @()
Assert-StrictUtf8Failure -Result $duplicateDifferent -ReasonCode 'DUPLICATE_KEY' -Name 'Contradictory duplicate' -LineNumber 2 -Key 'A'

$malformed = ConvertFrom-StrictStageMetadataBytes -Bytes (New-StrictUtf8TestBytes -Text ('A=1' + $lf + 'not a pair' + $lf + 'B=2')) -RequiredKeys @()
Assert-StrictUtf8Failure -Result $malformed -ReasonCode 'MALFORMED_LINE' -Name 'Missing equals' -LineNumber 2

$leadingSpace = ConvertFrom-StrictStageMetadataBytes -Bytes (New-StrictUtf8TestBytes -Text ' A=1') -RequiredKeys @()
Assert-StrictUtf8Failure -Result $leadingSpace -ReasonCode 'MALFORMED_LINE' -Name 'Leading key whitespace' -LineNumber 1

$colon = ConvertFrom-StrictStageMetadataBytes -Bytes (New-StrictUtf8TestBytes -Text 'A:1') -RequiredKeys @()
Assert-StrictUtf8Failure -Result $colon -ReasonCode 'MALFORMED_LINE' -Name 'Colon separator' -LineNumber 1

$lowerKey = ConvertFrom-StrictStageMetadataBytes -Bytes (New-StrictUtf8TestBytes -Text 'lower=1') -RequiredKeys @()
Assert-StrictUtf8Failure -Result $lowerKey -ReasonCode 'MALFORMED_LINE' -Name 'Lowercase key rejected' -LineNumber 1

$missing = ConvertFrom-StrictStageMetadataBytes -Bytes (New-StrictUtf8TestBytes -Text 'A=1') -RequiredKeys @('A', 'B')
Assert-StrictUtf8Failure -Result $missing -ReasonCode 'MISSING_REQUIRED_KEY' -Name 'Required key missing' -Key 'B'

$invalidRequired = ConvertFrom-StrictStageMetadataBytes -Bytes (New-StrictUtf8TestBytes -Text 'A=1') -RequiredKeys @('bad-key')
Assert-StrictUtf8Failure -Result $invalidRequired -ReasonCode 'INVALID_REQUIRED_KEY' -Name 'Invalid required-key contract' -Key 'bad-key'

$empty = ConvertFrom-StrictStageMetadataBytes -Bytes ([byte[]]@()) -RequiredKeys @()
Assert-StrictUtf8Failure -Result $empty -ReasonCode 'EMPTY_INPUT' -Name 'Empty input'

$mixedText = 'A=1' + $cr + $lf + 'B=2' + $lf
$mixed = ConvertFrom-StrictStageMetadataBytes -Bytes (New-StrictUtf8TestBytes -Text $mixedText) -RequiredKeys @()
Assert-StrictUtf8Failure -Result $mixed -ReasonCode 'MIXED_LINE_ENDINGS' -Name 'Mixed LF and CRLF'

$standaloneCr = ConvertFrom-StrictStageMetadataBytes -Bytes (New-StrictUtf8TestBytes -Text ('A=1' + $cr + 'B=2')) -RequiredKeys @()
Assert-StrictUtf8Failure -Result $standaloneCr -ReasonCode 'STANDALONE_CR' -Name 'Standalone CR' -LineNumber 1

$standaloneCrAfterCrlf = ConvertFrom-StrictStageMetadataBytes -Bytes (New-StrictUtf8TestBytes -Text ('A=1' + $cr + $lf + 'B=2' + $cr + 'C=3')) -RequiredKeys @()
Assert-StrictUtf8Failure -Result $standaloneCrAfterCrlf -ReasonCode 'STANDALONE_CR' -Name 'Standalone CR after CRLF' -LineNumber 2

$standaloneCrAfterTwoCrlf = ConvertFrom-StrictStageMetadataBytes -Bytes (New-StrictUtf8TestBytes -Text ('A=1' + $cr + $lf + 'B=2' + $cr + $lf + 'C=3' + $cr + 'D=4')) -RequiredKeys @()
Assert-StrictUtf8Failure -Result $standaloneCrAfterTwoCrlf -ReasonCode 'STANDALONE_CR' -Name 'Standalone CR after two CRLF lines' -LineNumber 3

$tab = ConvertFrom-StrictStageMetadataBytes -Bytes (New-StrictUtf8TestBytes -Text ('A=1' + [char]9 + 'B=2')) -RequiredKeys @()
Assert-StrictUtf8Failure -Result $tab -ReasonCode 'FORBIDDEN_CONTROL' -Name 'Tab control rejected'

$nul = ConvertFrom-StrictStageMetadataBytes -Bytes (New-StrictUtf8TestBytes -Text ('A=1' + [char]0 + 'B=2')) -RequiredKeys @()
Assert-StrictUtf8Failure -Result $nul -ReasonCode 'FORBIDDEN_CONTROL' -Name 'NUL control rejected'

$del = ConvertFrom-StrictStageMetadataBytes -Bytes (New-StrictUtf8TestBytes -Text ('A=1' + [char]0x007F + 'B=2')) -RequiredKeys @()
Assert-StrictUtf8Failure -Result $del -ReasonCode 'FORBIDDEN_CONTROL' -Name 'DEL control rejected'

$nel = ConvertFrom-StrictStageMetadataBytes -Bytes (New-StrictUtf8TestBytes -Text ('A=1' + [char]0x0085 + 'B=2')) -RequiredKeys @()
Assert-StrictUtf8Failure -Result $nel -ReasonCode 'FORBIDDEN_CONTROL' -Name 'NEL separator rejected'

$lineSeparator = ConvertFrom-StrictStageMetadataBytes -Bytes (New-StrictUtf8TestBytes -Text ('A=1' + [char]0x2028 + 'B=2')) -RequiredKeys @()
Assert-StrictUtf8Failure -Result $lineSeparator -ReasonCode 'FORBIDDEN_CONTROL' -Name 'Unicode line separator rejected'

$paragraphSeparator = ConvertFrom-StrictStageMetadataBytes -Bytes (New-StrictUtf8TestBytes -Text ('A=1' + [char]0x2029 + 'B=2')) -RequiredKeys @()
Assert-StrictUtf8Failure -Result $paragraphSeparator -ReasonCode 'FORBIDDEN_CONTROL' -Name 'Unicode paragraph separator rejected'

$interiorBom = ConvertFrom-StrictStageMetadataBytes -Bytes (New-StrictUtf8TestBytes -Text ('A=1' + [char]0xFEFF + 'B=2')) -RequiredKeys @()
Assert-StrictUtf8Failure -Result $interiorBom -ReasonCode 'INTERIOR_BOM' -Name 'Interior BOM rejected'

$doubleBom = ConvertFrom-StrictStageMetadataBytes -Bytes (New-StrictUtf8TestBytes -Text ([char]0xFEFF + 'A=1') -WithBom) -RequiredKeys @()
Assert-StrictUtf8Failure -Result $doubleBom -ReasonCode 'INTERIOR_BOM' -Name 'Second leading BOM rejected'

$invalidSequences = @(
    [byte[]](0x80),
    [byte[]](0xE2, 0x82),
    [byte[]](0xC0, 0xAF),
    [byte[]](0xED, 0xA0, 0x80),
    [byte[]](0xF4, 0x90, 0x80, 0x80)
)
$invalidNames = @('Lone continuation byte', 'Truncated multibyte sequence', 'Overlong sequence', 'UTF-8 encoded surrogate', 'Code point above U+10FFFF')
for ($i = 0; $i -lt $invalidSequences.Count; $i++) {
    $invalidResult = ConvertFrom-StrictStageMetadataBytes -Bytes $invalidSequences[$i] -RequiredKeys @()
    Assert-StrictUtf8Failure -Result $invalidResult -ReasonCode 'INVALID_UTF8' -Name $invalidNames[$i]
}

$invalidAfterLf = [byte[]](0x41, 0x3D, 0x31, 0x0A, 0xFF)
$invalidLineResult = ConvertFrom-StrictStageMetadataBytes -Bytes $invalidAfterLf -RequiredKeys @()
Assert-StrictUtf8Failure -Result $invalidLineResult -ReasonCode 'INVALID_UTF8' -Name 'Invalid UTF-8 line location' -LineNumber 2

$invalidAfterTwoLines = [byte[]](0x41, 0x3D, 0x31, 0x0A, 0x42, 0x3D, 0x32, 0x0A, 0xFF)
$invalidThird = ConvertFrom-StrictStageMetadataBytes -Bytes $invalidAfterTwoLines -RequiredKeys @()
Assert-StrictUtf8Failure -Result $invalidThird -ReasonCode 'INVALID_UTF8' -Name 'Invalid UTF-8 after two lines' -LineNumber 3

$invalidFirst = ConvertFrom-StrictStageMetadataBytes -Bytes ([byte[]](0xFF, 0x0A, 0x41, 0x3D, 0x31)) -RequiredKeys @()
Assert-StrictUtf8Failure -Result $invalidFirst -ReasonCode 'INVALID_UTF8' -Name 'Invalid UTF-8 first line' -LineNumber 1

$strictMetadataPath = Join-Path $strictUtf8MetadataRoot 'DEVELOPMENT_STAGE.md'
[byte[]]$strictMetadataBytes = [System.IO.File]::ReadAllBytes($strictMetadataPath)
$strictMetadataResult = ConvertFrom-StrictStageMetadataBytes -Bytes $strictMetadataBytes -RequiredKeys @(
    'TOTAL_STAGES', 'CURRENT_STAGE', 'CURRENT_KIND', 'CURRENT_DISCOVERY',
    'LAST_COMPLETED_STAGE', 'NATURAL_LANGUAGE', 'STAGE42_RUNTIME_VERIFICATION'
)
Assert-StageTrue -Condition $strictMetadataResult.Success -Name 'Live metadata parses with strict UTF-8'
Assert-StageTrue -Condition ($strictMetadataResult.Values.Count -ge 728) -Name 'Live metadata retains the complete Stage42 predecessor map'
Assert-StageEqual -Expected '55' -Actual $strictMetadataResult.Values['TOTAL_STAGES'] -Name 'Live total stage count'
Assert-StageEqual -Expected 'DISCOVERY' -Actual $strictMetadataResult.Values['CURRENT_KIND'] -Name 'Live current kind'
Assert-StageEqual -Expected 'EVIDENCE_ONLY_CONFIRMED' -Actual $strictMetadataResult.Values['STAGE42_RUNTIME_VERIFICATION'] -Name 'Live Stage42 predecessor state'
$strictStage46Exact = (Get-Stage46MetadataRoute -Bytes $strictMetadataBytes) -cin @('RESEARCH_PREFLIGHT','EVIDENCE_ONLY_CANDIDATE','SEAL_PENDING_CANDIDATE','SEALED_RECHECK_CANDIDATE')
$strictFinal46 = (Get-Stage46MetadataRoute -Bytes $strictMetadataBytes) -ceq 'SEALED_RECHECK_CANDIDATE'
$strictCurrentStage = $strictMetadataResult.Values['CURRENT_STAGE']
$strictCurrentStageAllowed = (@('42','43','44','45') -ccontains $strictCurrentStage) -or ($strictCurrentStage -ceq '46' -and $strictStage46Exact)
Assert-StageTrue -Condition $strictCurrentStageAllowed -Name 'Live current stage is Stage42-45 or exact Stage46 route'
$strictCurrentDiscovery = $strictMetadataResult.Values['CURRENT_DISCOVERY']
$strictCurrentDiscoveryAllowed = (@('27','28','29','30') -ccontains $strictCurrentDiscovery) -or ($strictCurrentStage -ceq '46' -and $strictCurrentDiscovery -ceq '31' -and $strictStage46Exact)
Assert-StageTrue -Condition $strictCurrentDiscoveryAllowed -Name 'Live discovery pointer is Stage42-45 or exact Stage46 route'
$strictLast45 = $strictMetadataResult.Values['LAST_COMPLETED_STAGE']
$strictStage45AcceptedRoute = (Get-Stage45MetadataRoute -Bytes $strictMetadataBytes) -cin @('IMPLEMENTING_SEAL_CANDIDATE','SEALED_RECHECK_CANDIDATE')
$strictLastAllowed45 = (@('42','43','44') -ccontains $strictLast45) -or ($strictLast45 -ceq '45' -and ($strictStage45AcceptedRoute -or ($strictCurrentStage -ceq '46' -and $strictStage46Exact)))
$strictLastAllowed45 = $strictLastAllowed45 -or ($strictFinal46 -and $strictCurrentStage -ceq '46' -and $strictLast45 -ceq '46')
Assert-StageTrue -Condition $strictLastAllowed45 -Name 'Pinananatili ang Stage45 seal o ang eksaktong Stage46 na ninuno'
Assert-StageEqual -Expected $hebrewValue -Actual $strictMetadataResult.Values['NATURAL_LANGUAGE'] -Name 'Live non-ASCII language value'


# Mga lifecycle check na hiwalay sa nakapirming 45187 assertion ng numerikal na matrix.
if ($strictStage46Exact -and (Get-Stage46MetadataRoute -Bytes $strictMetadataBytes) -ceq 'EVIDENCE_ONLY_CANDIDATE') {
    $candidateUtf8 = [Text.UTF8Encoding]::new($false,$true)
    $candidateText = $candidateUtf8.GetString($strictMetadataBytes)
    $candidateLf = [string][char]10
    if ($strictMetadataResult.Values.Count -ne 981) { throw 'Hindi eksakto ang 981 key' }
    [byte[]]$candidateAncestor = Get-Stage46AncestorMetadataBytes -Bytes $strictMetadataBytes
    if ((Get-Stage45MetadataRoute -Bytes $candidateAncestor) -cne 'SEALED_RECHECK_CANDIDATE') { throw 'Hindi eksakto ang projection ng kandidato' }
    $candidateCompat = Get-Stage43PredecessorCompatibilityState -Bytes $strictMetadataBytes -RepositoryRoot $strictUtf8MetadataRoot
    if (-not $candidateCompat.Success -or $candidateCompat.Stage46Profile -cne 'EVIDENCE_ONLY_CANDIDATE_ANCESTOR_ONLY') { throw 'Hindi eksakto ang compatibility ng kandidato' }
    $candidateMutations = @(
        @('maagang LAST','LAST_COMPLETED_STAGE=45<LF>','LAST_COMPLETED_STAGE=46<LF>'),
        @('activation','STAGE46_ACTIVATION=NOT_ACTIVATED<LF>','STAGE46_ACTIVATION=EVIDENCE_ONLY_CONFIRMED<LF>'),
        @('acceptance','STAGE46_NATIVE_ACCEPTANCE=NOT_CLAIMED<LF>','STAGE46_NATIVE_ACCEPTANCE=IMPLEMENTING_SHA_ACCEPTED<LF>'),
        @('seal','STAGE46_SEAL_COMMIT_NATIVE_RECHECK=NOT_RUN<LF>','STAGE46_SEAL_COMMIT_NATIVE_RECHECK=PASS<LF>'),
        @('ninuno','CURRENT_PATCH=14<LF>','CURRENT_PATCH=15<LF>'),
        @('digest','STAGE46_RESEARCH_ARTIFACT_SHA256=2c84','STAGE46_RESEARCH_ARTIFACT_SHA256=3c84'),
        @('duplicate','STAGE46_G2_OWNER_DECISION=2026-12-11_A_EVIDENCE_ONLY<LF>','STAGE46_G2_OWNER_DECISION=2026-12-11_A_EVIDENCE_ONLY<LF>STAGE46_G2_OWNER_DECISION=2026-12-11_A_EVIDENCE_ONLY<LF>'),
        @('dagdag','STAGE46_G2_OWNER_DECISION=2026-12-11_A_EVIDENCE_ONLY<LF>','STAGE46_G2_OWNER_DECISION=2026-12-11_A_EVIDENCE_ONLY<LF>STAGE46_UNEXPECTED=1<LF>'),
        @('kulang','STAGE46_G2_OWNER_DECISION=2026-12-11_A_EVIDENCE_ONLY<LF>',''),
        @('isolated','STAGE46_RESEARCH_STAGE44_DEPENDENCY=NOT_RUN_QA_ISOLATED<LF>','STAGE46_RESEARCH_STAGE44_DEPENDENCY=SUCCESS<LF>'),
        @('maagang G3','STAGE46_G3_CANDIDATE_REGRESSION=PENDING_NEW_SHA<LF>','STAGE46_G3_CANDIDATE_REGRESSION=PASS<LF>')
    )
    $candidateRejected = 0
    foreach ($mutation in $candidateMutations) {
        $old = $mutation[1].Replace('<LF>',$candidateLf)
        $new = $mutation[2].Replace('<LF>',$candidateLf)
        if ($candidateText.IndexOf($old,[StringComparison]::Ordinal) -lt 0 -or $candidateText.LastIndexOf($old,[StringComparison]::Ordinal) -ne $candidateText.IndexOf($old,[StringComparison]::Ordinal)) { throw ('Hindi iisa ang mutation anchor: ' + $mutation[0]) }
        [byte[]]$mutated = $candidateUtf8.GetBytes($candidateText.Replace($old,$new))
        if ((Get-Stage46MetadataRoute -Bytes $mutated) -cne 'REJECT_STATE') { throw ('Hindi tinanggihan ang mutation: ' + $mutation[0]) }
        $candidateRejected++
    }
    [byte[]]$candidateBom = $candidateUtf8.GetBytes(([string][char]0xFEFF) + $candidateText)
    if ((Get-Stage46MetadataRoute -Bytes $candidateBom) -cne 'REJECT_STATE') { throw 'Hindi tinanggihan ang BOM' }
    $candidateRejected++
    if ($candidateRejected -ne 12) { throw 'Hindi eksakto ang bilang ng tinanggihang mutation' }
    Write-Host 'STAGE46_CANDIDATE_CLASSIFIER=1_POSITIVE_12_REJECTED'
}


# G4: eksaktong nakapirming seal-pending profile; hiwalay sa numerikal na matrix.
if ($strictStage46Exact -and (Get-Stage46MetadataRoute -Bytes $strictMetadataBytes) -cin @('SEAL_PENDING_CANDIDATE','SEALED_RECHECK_CANDIDATE')) {
    [byte[]]$g4Bytes = $strictMetadataBytes
    if ($strictFinal46) { $g4Bytes = Get-Stage46PendingBytesFromSeal -Bytes $strictMetadataBytes }
    if ((Get-Stage46MetadataRoute -Bytes $g4Bytes) -cne 'SEAL_PENDING_CANDIDATE') { throw 'Hindi napanatili ang eksaktong G4' }
    $g4Utf8 = [Text.UTF8Encoding]::new($false,$true)
    $g4Text = $g4Utf8.GetString($g4Bytes)
    $g4Lf = [string][char]10
    [byte[]]$g4Ancestor = Get-Stage46AncestorMetadataBytes -Bytes $g4Bytes
    if ((Get-Stage45MetadataRoute -Bytes $g4Ancestor) -cne 'SEALED_RECHECK_CANDIDATE') { throw 'Hindi eksakto ang G4 ancestor' }
    [byte[]]$g4LegacyAncestor = Get-Stage45AncestorMetadataBytes -Bytes $g4Bytes
    [byte[]]$g4ExpectedLegacyAncestor = Get-Stage45AncestorMetadataBytes -Bytes $g4Ancestor
    if ((Get-Stage45MetadataRoute -Bytes $g4ExpectedLegacyAncestor) -cne 'PRODUCTION_READINESS_CANDIDATE' -or [Convert]::ToBase64String($g4LegacyAncestor) -cne [Convert]::ToBase64String($g4ExpectedLegacyAncestor)) { throw 'Hindi eksakto ang tuwirang G4 projection para sa lumang regression' }
    $g4Compat = Get-Stage43PredecessorCompatibilityState -Bytes $g4Bytes -RepositoryRoot $strictUtf8MetadataRoot
    if (-not $g4Compat.Success -or $g4Compat.Stage46Profile -cne 'SEAL_PENDING_CANDIDATE_ANCESTOR_ONLY') { throw 'Hindi eksakto ang G4 compatibility' }
    $g4Changes = @(
        @('STAGE46_PLANNING_STATUS','IMPLEMENTED_PREFLIGHT_VERIFIED','EVIDENCE_ONLY_CANDIDATE'),
        @('STAGE46_RUNTIME_VERIFICATION','EVIDENCE_ONLY_CONFIRMED','RESEARCH_PREFLIGHT_VERIFIED'),
        @('STAGE46_G3_CANDIDATE_REGRESSION','PASS','PENDING_NEW_SHA'),
        @('STAGE46_ACTIVATION','EVIDENCE_ONLY_CONFIRMED','NOT_ACTIVATED'),
        @('STAGE46_NATIVE_ACCEPTANCE','IMPLEMENTING_SHA_ACCEPTED','NOT_CLAIMED'),
        @('STAGE46_SEAL_COMMIT_NATIVE_RECHECK','PENDING_NEW_SHA','NOT_RUN'),
        @('LAST_COMPLETED_STAGE','45','46'),
        @('STAGE46_RESEARCH_STAGE44_DEPENDENCY','NOT_RUN_QA_ISOLATED','SUCCESS')
    )
    $g4Mutations = New-Object 'System.Collections.Generic.List[string]'
    foreach ($change in $g4Changes) {
        $old = $change[0]+'='+$change[1]+$g4Lf
        if ($g4Text.IndexOf($old,[StringComparison]::Ordinal) -lt 0 -or $g4Text.IndexOf($old,[StringComparison]::Ordinal) -ne $g4Text.LastIndexOf($old,[StringComparison]::Ordinal)) { throw 'Hindi iisa ang G4 mutation anchor' }
        $g4Mutations.Add($g4Text.Replace($old,($change[0]+'='+$change[2]+$g4Lf)))
    }
    $g4Marker = 'STAGE46_G3_RECEIPT_SHA256=1ea7b6b670f49b8d2dc6104dab6075f21e20cb700ead572abe08267bdf6ba050' + $g4Lf
    $g4Start = $g4Text.IndexOf($g4Marker,[StringComparison]::Ordinal)
    if ($g4Start -lt 1 -or $g4Start -ne $g4Text.LastIndexOf($g4Marker,[StringComparison]::Ordinal)) { throw 'Hindi eksakto ang G3 receipt marker' }
    $g4ReceiptLines = $g4Text.Substring($g4Start).TrimEnd([char]10).Split([char]10)
    if ($g4ReceiptLines.Count -ne 25) { throw 'Hindi eksakto ang G3 receipt inventory' }
    foreach ($line in $g4ReceiptLines) {
        $anchor = $line+$g4Lf
        if ($g4Text.IndexOf($anchor,[StringComparison]::Ordinal) -ne $g4Text.LastIndexOf($anchor,[StringComparison]::Ordinal)) { throw 'Nadoble ang G3 receipt field' }
        $g4Mutations.Add($g4Text.Replace($anchor,($line+'x'+$g4Lf)))
    }
    $g4Mutations.Add($g4Text+'EXTRA=1'+$g4Lf)
    $g4Mutations.Add($g4Text+'STAGE46_G3_RESULT=G3_PASS'+$g4Lf)
    $g4Mutations.Add($g4Text.Substring(0,$g4Text.Length-1))
    $g4Mutations.Add(([string][char]0xFEFF)+$g4Text)
    $g4Mutations.Add($g4Text.Replace($g4Lf,([string][char]13+$g4Lf)))
    $g4Mutations.Add($g4Text.Replace(('STAGE46_G3_RESULT=G3_PASS'+$g4Lf),''))
    $g4Rejected = 0
    foreach ($mutation in $g4Mutations) {
        [byte[]]$mutated = $g4Utf8.GetBytes($mutation)
        if ((Get-Stage46MetadataRoute -Bytes $mutated) -cne 'REJECT_STATE') { throw ('Tinanggap ang G4 mutation: '+$g4Rejected) }
        $rejected = $false
        try { $null = Get-Stage46AncestorMetadataBytes -Bytes $mutated } catch { $rejected = $true }
        if (-not $rejected) { throw ('Tinanggap ang G4 mutation projection: '+$g4Rejected) }
        $legacyRejected = $false
        try { $null = Get-Stage45AncestorMetadataBytes -Bytes $mutated } catch { $legacyRejected = $true }
        if (-not $legacyRejected) { throw ('Tinanggap ng lumang bridge ang G4 mutation: '+$g4Rejected) }
        $g4Rejected++
    }
    if ($g4Rejected -ne 39) { throw 'Hindi eksaktong 39 ang tinanggihang G4 mutation' }
    $g3Text = $g4Text.Substring(0,$g4Start)
    foreach ($change in $g4Changes[0..5]) { $g3Text = $g3Text.Replace(($change[0]+'='+$change[1]+$g4Lf),($change[0]+'='+$change[2]+$g4Lf)) }
    [byte[]]$g3Bytes = $g4Utf8.GetBytes($g3Text)
    if ((Get-Stage46MetadataRoute -Bytes $g3Bytes) -cne 'EVIDENCE_ONLY_CANDIDATE') { throw 'Hindi napanatili ang eksaktong G3 route' }
    [byte[]]$g3Ancestor = Get-Stage46AncestorMetadataBytes -Bytes $g3Bytes
    if ([Convert]::ToBase64String($g3Ancestor) -cne [Convert]::ToBase64String($g4Ancestor)) { throw 'Hindi magkapareho ang G3 at G4 ancestor' }
    [byte[]]$g3LegacyAncestor = Get-Stage45AncestorMetadataBytes -Bytes $g3Bytes
    if ([Convert]::ToBase64String($g3LegacyAncestor) -cne [Convert]::ToBase64String($g4LegacyAncestor)) { throw 'Hindi magkapareho ang lumang G3 at G4 projection' }
    Write-Host 'STAGE46_LEGACY_BRIDGE=G3_G4_EXACT_39_REJECTED'
    Write-Host 'STAGE46_SEAL_PENDING_CLASSIFIER=1_POSITIVE_39_REJECTED'
}

# Ihambing ang dalawang tuwirang pagbabalik sa G3 at G4 at subukin ang bawat susi ng mga resibo.
if ($strictFinal46) {
    if ($strictMetadataResult.Values.Count -ne 1031) { throw 'Hindi eksaktong 1031 ang mga susi ng selyo' }
    [byte[]]$finalAncestor = Get-Stage46AncestorMetadataBytes -Bytes $strictMetadataBytes
    [byte[]]$finalLegacyAncestor = Get-Stage45AncestorMetadataBytes -Bytes $strictMetadataBytes
    if ((Get-Stage45MetadataRoute -Bytes $finalAncestor) -cne 'SEALED_RECHECK_CANDIDATE' -or
        [Convert]::ToBase64String($finalAncestor) -cne [Convert]::ToBase64String($g4Ancestor) -or
        [Convert]::ToBase64String($finalLegacyAncestor) -cne [Convert]::ToBase64String($g4LegacyAncestor)) {
        throw 'Hindi eksakto ang pagbabalik ng pinal na selyo sa mga ninuno'
    }
    $finalCompat = Get-Stage43PredecessorCompatibilityState -Bytes $strictMetadataBytes -RepositoryRoot $strictUtf8MetadataRoot
    if (-not $finalCompat.Success -or $finalCompat.Stage46Profile -cne 'SEALED_RECHECK_CANDIDATE_ANCESTOR_ONLY') {
        throw 'Hindi napanatili ng pinal na selyo ang mga ninuno'
    }
    $finalText = $g4Utf8.GetString($strictMetadataBytes)
    $finalMutations = New-Object 'System.Collections.Generic.List[string]'
    $finalChanges = @(
        @('LAST_COMPLETED_STAGE','46','45'),
        @('STAGE46_SEAL_COMMIT_NATIVE_RECHECK','PASS','PENDING_NEW_SHA'),
        @('STAGE46_ACTIVATION','EVIDENCE_ONLY_CONFIRMED','NOT_ACTIVATED'),
        @('STAGE46_NATIVE_ACCEPTANCE','IMPLEMENTING_SHA_ACCEPTED','NOT_CLAIMED'),
        @('STAGE46_G3_CANDIDATE_REGRESSION','PASS','PENDING_NEW_SHA'),
        @('STAGE46_RESEARCH_STAGE44_DEPENDENCY','NOT_RUN_QA_ISOLATED','SUCCESS'),
        @('STAGE46_RUNTIME_VERIFICATION','EVIDENCE_ONLY_CONFIRMED','RESEARCH_PREFLIGHT_VERIFIED'),
        @('CURRENT_PATCH','14','15')
    )
    foreach ($change in $finalChanges) {
        $anchor = $change[0] + '=' + $change[1] + $g4Lf
        if ($finalText.IndexOf($anchor,[StringComparison]::Ordinal) -lt 0 -or
            $finalText.IndexOf($anchor,[StringComparison]::Ordinal) -ne $finalText.LastIndexOf($anchor,[StringComparison]::Ordinal)) {
            throw 'Hindi iisa ang papalitang linya sa pinal na selyo'
        }
        $finalMutations.Add($finalText.Replace($anchor,($change[0] + '=' + $change[2] + $g4Lf)))
    }
    $finalStart = $finalText.IndexOf(('STAGE46_G4_RECEIPT_SHA256=ff2ece03761fdda8bd19bf8a72adcf134c1ef17ed911bc0dceb35e01ed8c22a7' + $g4Lf),[StringComparison]::Ordinal)
    if ($finalStart -le $g4Start) { throw 'Hindi matagpuan ang resibo ng G4' }
    $finalReceiptLines = $finalText.Substring($finalStart).TrimEnd([char]10).Split([char]10)
    if ($finalReceiptLines.Count -ne 25) { throw 'Hindi eksaktong 25 ang linya sa selyo ng G4' }
    $finalPayload = foreach ($line in $finalReceiptLines[1..24]) {
        if (-not $line.StartsWith('STAGE46_G4_',[StringComparison]::Ordinal)) { throw 'Maling susi sa resibo ng G4' }
        $line.Substring('STAGE46_G4_'.Length)
    }
    [byte[]]$finalReceiptBytes = $g4Utf8.GetBytes((($finalPayload -join $g4Lf) + $g4Lf))
    $finalSha = [Security.Cryptography.SHA256]::Create()
    try { $finalDigest = [BitConverter]::ToString($finalSha.ComputeHash($finalReceiptBytes)).Replace('-','').ToLowerInvariant() }
    finally { $finalSha.Dispose() }
    if ($finalDigest -cne 'ff2ece03761fdda8bd19bf8a72adcf134c1ef17ed911bc0dceb35e01ed8c22a7') { throw 'Hindi tugma ang SHA256 ng resibo ng G4' }
    foreach ($line in ($g4ReceiptLines + $finalReceiptLines)) {
        $anchor = $line + $g4Lf
        if ($finalText.IndexOf($anchor,[StringComparison]::Ordinal) -lt 0 -or
            $finalText.IndexOf($anchor,[StringComparison]::Ordinal) -ne $finalText.LastIndexOf($anchor,[StringComparison]::Ordinal)) {
            throw 'Kulang o nadoble ang linya sa mga resibo ng G3 at G4'
        }
        $finalMutations.Add($finalText.Replace($anchor,($line + 'x' + $g4Lf)))
    }
    $finalMutations.Add($finalText + 'EXTRA=1' + $g4Lf)
    $finalMutations.Add($finalText + 'STAGE46_G4_RESULT=G4_PASS' + $g4Lf)
    $finalMutations.Add($finalText.Replace(('STAGE46_G4_RESULT=G4_PASS' + $g4Lf),''))
    $finalMutations.Add($finalText.Substring(0,$finalText.Length-1))
    $finalMutations.Add(([string][char]0xFEFF) + $finalText)
    $finalMutations.Add($finalText.Replace($g4Lf,([string][char]13 + $g4Lf)))
    $finalRejected = 0
    foreach ($mutation in $finalMutations) {
        [byte[]]$mutated = $g4Utf8.GetBytes($mutation)
        if ((Get-Stage46MetadataRoute -Bytes $mutated) -cne 'REJECT_STATE') { throw ('Tinanggap ang pagbabago sa selyo ' + $finalRejected) }
        $rejected = $false
        try { $null = Get-Stage46AncestorMetadataBytes -Bytes $mutated } catch { $rejected = $true }
        if (-not $rejected) { throw ('Tinanggap ng Stage46 ang binagong selyo ' + $finalRejected) }
        $legacyRejected = $false
        try { $null = Get-Stage45AncestorMetadataBytes -Bytes $mutated } catch { $legacyRejected = $true }
        if (-not $legacyRejected) { throw ('Tinanggap ng Stage45 ang binagong selyo ' + $finalRejected) }
        $finalRejected++
    }
    if ($finalRejected -ne 64) { throw 'Hindi eksaktong 64 ang tinanggihang pagbabago sa pinal na selyo' }
    Write-Host 'STAGE46_FINAL_LEGACY_BRIDGE=G3_G4_FINAL_EXACT_64_REJECTED'
    Write-Host 'STAGE46_FINAL_CLASSIFIER=1_POSITIVE_64_REJECTED'
}

# The Stage42 fixture is read from its immutable Git blob, never from the live worktree.
[byte[]]$pinnedStage42Bytes = Get-FrozenStage42BlobBytes -RepositoryRoot $strictUtf8MetadataRoot
$pinnedStage42Result = ConvertFrom-StrictStageMetadataBytes -Bytes $pinnedStage42Bytes -RequiredKeys @(
    'TOTAL_STAGES', 'CURRENT_STAGE', 'CURRENT_KIND', 'CURRENT_DISCOVERY',
    'LAST_COMPLETED_STAGE', 'NATURAL_LANGUAGE', 'STAGE42_RUNTIME_VERIFICATION'
)
Assert-StageTrue -Condition $pinnedStage42Result.Success -Name 'Frozen Stage42 Git blob parses'
Assert-StageEqual -Expected 728 -Actual $pinnedStage42Result.Values.Count -Name 'Frozen Stage42 fixture has exactly 728 keys'
Assert-StageEqual -Expected '55' -Actual $pinnedStage42Result.Values['TOTAL_STAGES'] -Name 'Frozen Stage42 total stage count'
Assert-StageEqual -Expected '42' -Actual $pinnedStage42Result.Values['CURRENT_STAGE'] -Name 'Frozen Stage42 current stage'
Assert-StageEqual -Expected 'DISCOVERY' -Actual $pinnedStage42Result.Values['CURRENT_KIND'] -Name 'Frozen Stage42 current kind'
Assert-StageEqual -Expected '27' -Actual $pinnedStage42Result.Values['CURRENT_DISCOVERY'] -Name 'Frozen Stage42 current discovery'
Assert-StageEqual -Expected '42' -Actual $pinnedStage42Result.Values['LAST_COMPLETED_STAGE'] -Name 'Frozen Stage42 completed stage'
Assert-StageEqual -Expected 'EVIDENCE_ONLY_CONFIRMED' -Actual $pinnedStage42Result.Values['STAGE42_RUNTIME_VERIFICATION'] -Name 'Frozen Stage42 state'
Assert-StageEqual -Expected $hebrewValue -Actual $pinnedStage42Result.Values['NATURAL_LANGUAGE'] -Name 'Frozen Stage42 non-ASCII language value'
$stage43Keys = @($pinnedStage42Result.Values.Keys | Where-Object { $_.StartsWith('STAGE43_', [System.StringComparison]::Ordinal) })
Assert-StageEqual -Expected 0 -Actual $stage43Keys.Count -Name 'Frozen Stage42 has no Stage43 lifecycle keys'
$gitBlobType = @(& git -C $strictUtf8MetadataRoot cat-file -t 'a3f53b67e4445bdc835179cd484fe27b3e2648f7')
if ($LASTEXITCODE -ne 0 -or $gitBlobType.Count -ne 1) {
    throw 'Unable to read the immutable Stage42 metadata Git blob'
}
Assert-StageEqual -Expected 'blob' -Actual ([string]$gitBlobType[0]).Trim() -Name 'Pinned Stage42 Git object remains a blob'

$tempMetadataPath = Join-Path ([System.IO.Path]::GetTempPath()) ('strict-stage-metadata-' + [guid]::NewGuid().ToString('N') + '.bin')
$missingMetadataPath = $tempMetadataPath + '.missing'
try {
    [System.IO.File]::WriteAllBytes($tempMetadataPath, $validBytes)
    $beforeRead = [System.Convert]::ToBase64String([System.IO.File]::ReadAllBytes($tempMetadataPath))
    $fileRead = Read-StrictStageMetadataFile -Path $tempMetadataPath -RequiredKeys @('A', 'B')
    $afterRead = [System.Convert]::ToBase64String([System.IO.File]::ReadAllBytes($tempMetadataPath))
    Assert-StageTrue -Condition $fileRead.Success -Name 'File reader accepts valid file'
    Assert-StageEqual -Expected $beforeRead -Actual $afterRead -Name 'Valid file remains byte-identical after read'

    [System.IO.File]::WriteAllBytes($tempMetadataPath, $invalidAfterLf)
    $beforeBadRead = [System.Convert]::ToBase64String([System.IO.File]::ReadAllBytes($tempMetadataPath))
    $badFileRead = Read-StrictStageMetadataFile -Path $tempMetadataPath -RequiredKeys @()
    $afterBadRead = [System.Convert]::ToBase64String([System.IO.File]::ReadAllBytes($tempMetadataPath))
    Assert-StrictUtf8Failure -Result $badFileRead -ReasonCode 'INVALID_UTF8' -Name 'Invalid file read'
    Assert-StageEqual -Expected $beforeBadRead -Actual $afterBadRead -Name 'Invalid file remains byte-identical after read'

    $ioFailure = Read-StrictStageMetadataFile -Path $missingMetadataPath -RequiredKeys @()
    Assert-StrictUtf8Failure -Result $ioFailure -ReasonCode 'IO_ERROR' -Name 'Missing file fails closed'
} finally {
    if ([System.IO.File]::Exists($tempMetadataPath)) {
        [System.IO.File]::Delete($tempMetadataPath)
    }
}

