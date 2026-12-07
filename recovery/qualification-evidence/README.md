# Historical qualification evidence — 2026-12-07

The exact recovered historical implementations were executed locally against the recovered source and archives. This is a fresh historical reproducibility check, not a new engine or a production qualification.

## Forensic replay

Using Python 3.13.5 and the original pinned provider versions (scikit-learn 1.8.0, spaCy 3.8.11, TextBlob 0.19.0, CMUdict 1.1.3), run the original forensic extraction, constructions and independent validator in a fresh caller-owned results directory. Nineteen regenerated files matched the original archived files byte for byte, including the SQLite database and fingerprint. Four administrative files were outside the replay. All 22 original corpus manifest entries matched their archive bytes. All twelve extraction checks passed. The separate read-only validator was also executed on the original archived corpus in normal and optimized Python, twelve checks passing in each mode with receipts identical to the original.

## Representation replay

The original qualification runner and original JavaScript inspection script were executed against the five recovered archives, original source, construction profile and migration inventory. Node 22.16.0 and TypeScript 5.8.3 were available. All five output files matched their archived bytes: aggregate qualification receipt, table round-trip receipts, structured inventory, JavaScript inventory and table inventory. This includes eight historical CSV projections, 64 field positions, 155,970 rows, seven JavaScript members, eleven structured members, one positive control and six refusal controls. The full historical replay was ordinary Python; only the separate corpus validator was re-executed in optimized mode in this tranche.

## Restored evidence

- [Extraction receipt](EXTRACTION_VALIDATION.json): original twelve-check aggregate record, exact archive bytes.
- [Independent validator receipt](INDEPENDENT_VALIDATION.json): original twelve-check aggregate record, exact archive bytes.
- [Fresh reproducibility receipt](REPRODUCIBILITY_RECEIPT.json): newly recorded execution and comparison results.

The live Git blob identities of both previously published Twin Suns fingerprints match their original archived bytes. The earlier staged representation mapping and contract extraction digests were recomputed from the original local records and matched. No private manuscript, populated inventory, reconstructed database or new fingerprint is included. Historical administrative logs and full inventories remain private. Do not interpret these reproductions as linguistic validation, generic 250 MB streaming admission or proof of production safety. Existing rights and historical source remain unchanged.
