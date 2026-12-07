# Textual forensic representation qualification — candidate

## Purpose and disposition

Read-only examination of the five historical archives recorded in `textual_forensic_profile_candidate/migration_inventory.json`. No production permission, migration adoption, consumer replacement, or publication is implied. The new five-character naming requirement applies to authored identifiers, not to preserved source literals and externally mandated interfaces.

## Results

- Original manuscript and five archive digests verified before and after processing.
- Eight existing proposed CSV header mappings exercised in memory; 64 field positions, 155,970 data rows across the eight tables. The original body bytes are untouched and inverse mapping reconstructs the exact original archived bytes. These counts are not distinct manuscript words. No migrated table was installed.
- One positive and six negative synthetic controls exercised. Negative controls: wrong digest, target collision, missing field, short target, reordered fields, duplicate source field.
- All 22 archived CSV members inspected for header length; 147 field positions, 21 short candidates.
- Seven JavaScript modules/test files parsed using installed TypeScript 5.8.3 (recorded in JavaScript inventory); 308 binding declarations, 185 short binding occurrences and 207 short property-name occurrences. The scan is syntactic: no symbol resolution, imported/runtime property ownership, computed string-key inventory, or complete lexical-scope conflict analysis is established. External names and duplicate declarations remain review candidates.
- Eleven JSON/JSONL archive members parsed with duplicate-key rejection; 2,972 grouped key paths, 1,075 short key paths (7,327 occurrences), 2,474 short string occurrences, zero native null values in these members. Some keys and strings are vocabulary and punctuation, not schema identifiers. Grouping uses an ARRAY_ELEMENT path marker; counts refer to paths within individual members. SQLite contents and JSON encoded inside CSV cells are outside this structured scan.

## Reproduction

Run `python qualify_representation.py` in the current local layout, with the five original archives, manuscript and prior profile inventory present at `/mnt/data`. It reads the archives directly without extracting or executing their code. Node.js and an available TypeScript package are necessary for the JavaScript parser. The script writes only analytical receipts in its own directory. It does not enforce a resource ceiling beyond the subprocess timeout. The raw source data is not in this package; the inventory includes historical key names that may be corpus-derived and is for private review.

## Hardwall

The proposed project profile expressly limits the next work to read-only inventory and proposed migration checks. Replacement of consumers or installation of migrated schemas needs adoption of the applicable mappings and contract. In particular, classify schema fields versus lexical keys, define context-specific sentinel mappings, resolve binding ownership and scope, enumerate dependent consumers, and qualify round-trip semantics and interaction behavior. Browser qualification remains blocked by the previously reported environment restriction; no new browser test was run. Passing header checks establishes exact positional preservation only, not correct field semantics or operational compatibility. The previous pure-prose profile is provisional; no linguistic measurements were changed.

Decisions in this candidate: count alphanumeric characters for the length scan, retain duplicate file instances, preserve row bodies as exact bytes, and treat all unclassified short strings/properties as candidates rather than violations. These are audit choices, not adopted universal policies.
