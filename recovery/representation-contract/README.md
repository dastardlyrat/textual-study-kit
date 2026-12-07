# Recovered representation contract and schema mappings

This is a procedural extraction of the historical construction profile and migration inventory. The original files remain preserved locally. The six named contracts retain their original values and proposed status; the eight ordered mapping arrays retain all 64 original field pairs. The extraction excludes manuscript contents, source-specific table digests, populated ledgers and other unrelated original fields. It is not a byte-exact copy of either complete original JSON file.

## Independent use

Each mapping JSON file is an ordered array accepted directly by the standalone representation qualification adapter. No original corpus is required to use a compatible caller-owned CSV; supply the independently established digest of that CSV.

From the repository root:

```sh
python instruments/textual-representation-qualification/standalone.py header caller-owned.csv recovery/representation-contract/mappings/occurrence_membership.json EXPECTED_SHA256
```

The adapter verifies a header projection and inverse digest; it returns a receipt, not a migrated table. Each mapping belongs to its specific historical table. Do not reuse by field-name resemblance alone. See [mapping index](MAPPING_INDEX.json) for historical names and qualification counts and [contract extract](CONTRACT_EXTRACT.json) for naming, sentinel, reference, resource, qualification and migration proposals.

## Fresh verification

The current local streaming adapter processed eight original archive CSV streams against their previously pinned digests: 155,970 data rows, 64 field positions, in both ordinary and optimized Python. No source or previous generation was changed. Record counts are across tables, not distinct words. This demonstrates header-only round-trip preservation, not semantic equivalence or consumer adoption.

The live tree was also checked against 28 exact original archive member Git identities. All matched. The seven procedural files in the populated corpus archive are byte-identical to the already restored forensic package and are not redundantly copied.

## Admission boundary

No canonical adoption, automatic sentinel translation, production authorization, corpus publication or legacy consumer replacement is implied. The recovered profile's exceptional-state vocabulary is proposed, not a replacement for the current registry. The user's subsequent streaming requirement is 250 MB (250,000,000 bytes); the historical resource contract remains unmodified in the extract. Generic mapping arrays and procedural documentation are MIT; original source, derived populated records and historical evidence retain their existing rights.
