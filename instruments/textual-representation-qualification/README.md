# Recovered textual forensic representation qualification

**Historical candidate, recovered December 7, 2026.** The original procedural Python and JavaScript files and historical README are preserved byte for byte. See [historical documentation](HISTORICAL_README.md) and [historical qualification receipt](qualification_receipt.json). The historical archive did not grant publication itself; the owner subsequently authorized incremental staging of recovered work.

## Standalone execution — Python 3.13.5 qualified

Copy this entire directory, including the adjacent historical `qualify_representation.py`. No installation, private manuscript, previous archive, network access, AI service or external Python package is needed for these operations. The original archival runner is preserved; use the new adapter rather than calling that runner.

```sh
python -B -m unittest -v test_standalone
python -OB -m unittest -v test_standalone
python standalone.py structure sample.json
python standalone.py header sample.csv mapping.json EXPECTED_SHA256
```

The mapping input is an ordered JSON array of records containing exactly `historical_field` and `proposed_field` string fields, e.g. `[{"historical_field":"first","proposed_field":"first_value"}]`. Supply the independently established SHA-256 of the source CSV. The header operation returns a qualification receipt, not a migrated CSV file. The structure operation returns aggregate JSON inventory counts, including native-null and short-string candidates; it does not transform data or certify all JSON semantics. Duplicate keys are refused. Input is read only; receipts are written to standard output; refusal diagnostics to standard error, with exit status 2 for the covered failures. The library functions can also be called directly.

The standalone adapter limits reads to 1 MiB per input, mapping records to 256 and mapping field strings to 256 characters. These are candidate operating limits, not proof of bounded process memory, time, or hostile filesystem isolation. Header grammar retains the original simple unquoted ASCII header convention. The historical JSON loader is not a full strict-JSON conformance validator.

**Optional JavaScript inspection:** `inspect_javascript.cjs` accepts a JSON array of records with `member_filename` and `source_text` on standard input. It needs Node.js and separately provisioned TypeScript (historically 5.8.3); nothing downloads dependencies automatically. Its execution was not requalified in this tranche. The full five-archive historical replay remains separately dependent on its original private inputs.

Fresh tests: seven methods passed under both ordinary and optimized Python 3.13.5, including an execution from an unrelated working directory, source preservation, digest refusal, duplicate-key refusal, and oversize input refusal. No production admission implied.

## Recovery evidence

Original supplied archive SHA-256: `eac874af6ee820dc9ac3bf355a23bdb79c45a71d8d852f31b525997b8461f9f4`. ZIP CRC and all eight payload digests matched its internal manifest. Fresh isolated execution of the historical Python header-mapping function passed one positive and six negative controls; no new complete five-archive qualification or browser qualification was performed.

## What this instrument does

- Reversible CSV header projection preserving all original row bytes; checks digest, coverage, order, collision, identifier constraints and parsed row equivalence.
- Structured JSON/JSONL inspection with duplicate-key rejection and candidate short-name/native-null accounting.
- JavaScript syntactic binding and property inventory using an externally provisioned TypeScript parser.

These are representation qualification instruments, not a replacement lexical analyzer. The historical runner depends on the private local archive layout and migration inventory; it is not a self-contained demonstration or a production migration tool. It has no general hostile-input resource isolation. The historical source code is retained without renaming identifiers or silently changing its behavior.

## Recovering the earlier work

The separate historical migration inventory identifies the following predecessors. Their archive identities are known; their executable payloads have not yet been recovered in this session.

| Historical package | SHA-256 |
| --- | --- |
| Twin-Suns-Textual-Forensics-0.1.0.zip | ecdd2388381d9c794a26642b95d5aca96be02439c33f38ffbc8da45bc14b5ca8 |
| forensic-textual-reconstruction-0.1.0-candidate.zip | 1c9715418b5d550079a9670767ba0fc303497f1fa8b65b7f161690cd587095ef |
| lexical-compendium-0.1.0-candidate.zip | aa2ccbcc5671e9c378739b86ff4570e10fa9cc9b11d2ac9f0aa5e31543731117 |
| Twin-Suns-Dual-Granularity-v0.2.zip | a0be7560608aebaf2da79e0fc288ef97b496e175e9225788a85b0654ad874906 |
| Twin-Suns-Dual-Granularity-v0.3.zip | 6a1b4dd1c3ac2554a69a0992cbeada4f22602e2031b97e638aca31e339b8d2bb |

The populated structured inventory, JavaScript inventory, table inventory and table round-trip receipts from the supplied archive remain withheld from the public repository because they may contain private corpus-derived names or source-specific evidence. The original archive and its manifest are retained separately. Only the aggregate historical qualification receipt is admitted here. No manuscript, new populated fingerprint, or protected corpus is relicensed. No migration, consumer replacement, or production admission is implied.
