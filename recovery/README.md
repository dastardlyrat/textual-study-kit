# Historical textual recovery — 2026-12-07

All five predecessor ZIPs were recovered from the owner's file library and materialized in a local research environment. Each complete archive SHA-256 matched its historical migration inventory, and all ZIP CRC checks passed. No private corpus or source-specific ledger is admitted by this recovery record.

| Archive | Bytes | SHA-256 | Internal manifest |
| --- | ---: | --- | --- |
| forensic-textual-reconstruction-0.1.0-candidate.zip | 17664 | 1c9715418b5d550079a9670767ba0fc303497f1fa8b65b7f161690cd587095ef | 7/7 |
| lexical-compendium-0.1.0-candidate.zip | 21148 | aa2ccbcc5671e9c378739b86ff4570e10fa9cc9b11d2ac9f0aa5e31543731117 | 13/13 |
| Twin-Suns-Textual-Forensics-0.1.0.zip | 10339220 | ecdd2388381d9c794a26642b95d5aca96be02439c33f38ffbc8da45bc14b5ca8 | results 22/22 |
| Twin-Suns-Dual-Granularity-v0.2.zip | 1627418 | a0be7560608aebaf2da79e0fc288ef97b496e175e9225788a85b0654ad874906 | Not supplied |
| Twin-Suns-Dual-Granularity-v0.3.zip | 1032689 | 6a1b4dd1c3ac2554a69a0992cbeada4f22602e2031b97e638aca31e339b8d2bb | 13/13 |

Total archive size: 13,038,139 bytes.

## Fresh local qualification

- Original forensic reconstruction fixture suite: three test methods passed in ordinary and optimized Python. An optional TextBlob provider emitted an unclosed-file ResourceWarning in both runs.
- Original lexical compendium engine/worker suite: seven Node test methods passed. The worker uses a message shim, not a real browser. Browser and hosted-equivalence tests were not rerun.
- Internal manifest checks: 55 listed members matched across four manifests. The v0.2 archive has no internal manifest; its complete archive digest and ZIP CRC were checked.
- No new private full-corpus replay was performed in this recovery tranche.

## Remote transfer status

The GitHub host cannot be resolved from the local runtime; the connected repository interface permits incremental text transfer. The original construction and independent corpus validator source files are staged in [forensic reconstruction v0.1.0](forensic-textual-reconstruction-v0.1.0/README.md). Their exact original SHA-256 values were checked before staging. Original manifests are retained as archive inventories, not as claims that all listed files are present remotely. Remaining executable files are recovered locally but not transferred in this tranche.

These files are preserved historical code, not the new standalone streaming contract. The original forensic implementation reads the source as a whole and retains multiple corpus-wide collections; some validation relies on assert. The original lexical browser engine has a 2,000,000-byte input cap and record ceilings. The original construction module modifies output fingerprint JSON and writes construction CSVs. None of those behaviors is silently represented as the approved 250 MB streaming policy.

Next: complete exact transfer of generic code and tests; qualify standalone source ingestion, bounded retained state, output ownership and explicit checks that remain enabled under optimized Python. Keep the original implementations and separate adapters. No Lexicon Atlas integration, private corpus publication or automatic adoption of proposed historical mappings.

## Recovery tranche 03 — forensic package transfer complete

All eight original forensic reconstruction archive members have now been transferred byte-exactly. The historical README and manifest have separate archival filenames; the original manifest hashes are unchanged. Fresh local fixture tests: 3/3 ordinary and 3/3 optimized Python, with the previously observed TextBlob resource warning. See [complete historical package](forensic-textual-reconstruction-v0.1.0/README.md). The lexical compendium transfer remains incomplete; its archive is recovered locally. The earlier partial-transfer record above remains historical evidence.

## Recovery tranche 03 continuation — lexical package transfer complete

All fourteen original lexical-compendium archive members now have exact Git blob matches. The original core, registry, worker, browser assets, tests and historical documentation are retained under [lexical-compendium-v0.1.0](lexical-compendium-v0.1.0/README.md). The historical manifest is stored under its archival name. The original navigation patch was preserved but not applied. Fresh local Node.js 22.16.0 tests passed 7/7 (engine and message shim), not real-browser qualification. No new corpus replay or streaming admission. Dual-granularity generic source transfer remains pending.

## Recovery tranche 04 — dual-granularity source transfer and historical replay

All four original v0.2/v0.3 procedural scripts and both historical readmes have exact archived identities. The original source and corpus database were recovered locally and the four scripts rerun in their required layout. Thirteen generated analytical files reproduced byte-for-byte (four v0.2 and nine v0.3); two additional v0.2 historical artifacts were not regenerated. See [dual-granularity recovery](dual-granularity/README.md) and its replay receipt. No private corpus, new fingerprint or derived ledger is staged. Source-specific historical code is not a standalone streaming qualification. Earlier partial-transfer notes above remain historical records.

## Recovery tranche 05 — representation contract and migration mapping recovery

Recovered the original construction profile and migration inventory. The live tree matches all 28 previously restored original archive members. The populated corpus archive contains seven exact duplicate workflow files, so no duplicate implementation is added. The current local streaming header adapter verified all eight historical CSV mappings against the archived pinned digests in ordinary and optimized Python: 155,970 data rows and 64 field positions in each mode. See [recovered representation contracts and standalone mappings](representation-contract/README.md). Only the procedural extract, mapping arrays and aggregate qualification record are staged; original private files remain preserved locally. No semantic migration or consumer replacement is adopted.

## Recovery tranche 06 — full historical reproducibility

The original forensic extraction, construction and independent validation scripts reproduced all nineteen regenerated analytical files byte for byte, including the original SQLite corpus. All 22 original corpus manifest entries matched. The original independent corpus validator passed twelve checks in each Python mode with byte-exact historical receipts. The complete historical representation qualification reproduced all five output files, including the JavaScript inventory using TypeScript 5.8.3. Both already published fingerprints match their original Git blob identities. The original mapping and contract extraction digests match the previously staged extraction digests. See [qualification evidence](qualification-evidence/README.md). Private analytical outputs remain withheld. Historical replay is not standalone streaming qualification.
