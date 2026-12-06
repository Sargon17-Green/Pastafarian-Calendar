# Public source-distribution preparation — decision record, 2026-12-06

Project: PC-BRANCH-V-AMHARIC. Owner selected alternative B (proceed toward public distribution, including version/license policy and distribution checks). This supersedes the internal-only scope restriction for preparation, but does not specify a replacement license, version, tag, main merge, repository visibility change, or release destination. No release has been published by this record.

## Verified baseline and gap analysis

- Existing GitHub repository is already public; default branch main. Do not change visibility or merge other branches.
- Verified live branch at 4ac0d627a0308f8a17bf9fd5ab6b031f96314001; source baseline 9d07aeff44a7461c8493883c7763f8a151966569. Historical internal package and its receipts remain immutable.
- Internal handoff artifact 15951913590, inner SHA256 2685c6df884557eba8ab78ebdd1736a40bedc5b589cb451cce82b5398fcac8c1; previously verified 47 entries, 46 manifest entries, 43 Git blob pins, 35 non-test source files, reproducible pack twice, consumer 5/5 and negative missing-module control. Do not present this INTERNAL package as a public release: it contains internal-scope instructions and release_authorized=false.
- LICENSE blob 121ab14bf688a5634ef7d32f86698c44dca5c4b3 is the existing customized permissive text. Preserve it byte-for-byte unless explicitly changed by the owner. Do not label it as standard MIT or claim OSI approval.
- v.mod blob 121dc7817c36c16b93bd7c60c2c071a01c5e2d27 still declares version 0.0.1-stage01 and license UNLICENSED. This is inconsistent with the intended public source distribution and the included permissive text.
- Proposed first public preview version: 0.1.0 (not a stability or SLA promise). Proposed license metadata: LicenseRef-Flying-Spaghetti-Monster, an explicit custom identifier for the unchanged included LICENSE; not a claim of recognized SPDX-list license or package-manager compatibility. Alternative: owner specifies a different version or expressly chooses another license text. No license substitution on inference.
- The current archive exposes only source import with explicit module path; v.mod package-manager installation has not been established. Public source ZIP is a distinct delivery route, not package registry publication.

## Admission gates after policy selection

1. Freeze exact version and license text/metadata; preserve the 35 pinned production blobs and historic manifests. Generate separate public-candidate metadata and documentation, without silently modifying the internal packager/pins or pretending the earlier package was a public candidate.
2. Produce Amharic public usage notes, release notes and source-only archive. Include unchanged license text if policy retains it; only explicit allowlisted paths, no credentials/private evidence paths/runner logs; scan contents and filenames. Distinguish sample envelope from guaranteed domain: 55 sampled pairs, 275 ordered fields; Ubuntu 24.04 x86_64/V 0.5.2 7647ce1, signed-i64 canonical BigInt via big_from_i64; no arbitrary malformed BigInt, continuous-domain/SLA, Windows/macOS or registry-installation claim.
3. Build candidate twice deterministically; CRC, complete SHA256SUMS, unique safe paths, exact pinned source hashes, version/license agreement, no test files in production modules. Independently inspect bytes; extract into a fresh directory and execute pinned external consumer five-field positive and missing-module negative. Use existing resource/watchdog policy; no re-run of 55-case corpus absent evidence of source or contract change.
4. Preserve immutable internal and public-candidate evidence separately. Only after candidate verification choose precise distribution endpoint (public source archive, not automatic registry/main/merge/tag). Connected repository tooling has not exposed a release/asset-publish operation; if required use a separately available authorized route, without claiming a release merely from a commit.

Current status: PUBLIC_DISTRIBUTION_PREPARATION_AUTHORIZED; VERSION_LICENSE_POLICY_PENDING; PUBLIC_CANDIDATE_NOT_BUILT; PUBLIC_RELEASE_NOT_PERFORMED. Stage29 PASS and Stage30–55 ACCEPTED unchanged. No Stage56.
