# Twin Suns — released textual fidelity fingerprints

**Owner-authorized public research distribution: 2026-12-07. Private direct-derivative testing only. All rights reserved except the expressly stated redistribution permission.**

These are historical manuscript-derived research records for *Twin Suns*, by Alia June (Michael Stuart). They are not MIT procedure material, author-identification tools, or original-work authentication instruments. See [the accompanying restricted license](LICENSE.md). Distribution of these records is not permission to publish the underlying manuscript, produce unauthorized derivatives, or distribute derivative works or test results.

| Record | Historical schema | Scope |
| --- | --- | --- |
| [Forensic textual fingerprint](forensic-textual-fingerprint-v0.1.0.json) | forensic-textual-reconstruction/0.1.0-candidate | Complete hybrid textual surface; 77,378 word occurrences, 5,319 distinct forms, 204,678 segments, and 15 stream profiles |
| [Dual granularity](dual-granularity-v0.3.json) | dual-granularity/0.3 | GP-H: 77,378 words; GP-P: 39,368 words, provisional unadjudicated literary selection |

Both identify the same source edition by SHA-256: `6ba2b7a95fa0b3e76218292575ad6ac2cc7466781169fa0f1f1f276a7ae1fb24`. The manuscript and corpus SQLite database are not part of this release. Source-specific vocabulary and word sequences embedded in these records are expressly admitted under the restricted license only. Third-party material, if any, remains subject to its own terms; no third-party dictionary or software is distributed here.

## Evidentiary limits

The JSON records retain historical identifiers, method versions and candidate classifications. They are descriptive and experimental: stop-list and grammatical candidates do not establish contextual linguistic truth, punctuation proxies do not certify clause or sentence segmentation, and pronunciation annotations do not establish performed meter. GP-P is not a human-adjudicated pure-prose edition; its complement is not a mechanics-only population. No automatic authority or independent attribution claim is made.

## Recovery and integrity

Recovered all lines of both stored JSON records, assembled them in original order with a final newline, checked UTF-8 sizes against Library metadata (197,908 and 39,434 bytes), parsed JSON, and checked shared source digest and complete-population word count. Bounded text screening did not identify obvious email addresses, local absolute paths or credential-like assignments. This is not an exhaustive rights or privacy audit, nor a fresh corpus execution. Original archive-byte equivalence is unverified.

SHA-256 of the published recovered representations:

- Forensic textual fingerprint: `01a115b4910f96f185ca25c9a687e7f6d9ddf114f165ac43e37781987c9b2e89`
- Dual granularity v0.3: `df2a56700c6e7e86957df0f9a80af2adc5c0abe3d585fd51cb4ae0e76691c97f`

The historical v0.2 intermediate, source manuscript, occurrence database and ancillary ledgers are not admitted by this release. Other fingerprints remain withheld absent explicit owner direction.

Return to the [Textual Study Kit](../../README.md).
