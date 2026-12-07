# Forensic textual reconstruction v0.1.0 — recovered original package

The complete eight-member historical archive has been transferred, preserving the original payload bytes. The original README is stored as HISTORICAL_README.md and original manifest as ARCHIVE_MANIFEST.sha256; all other archive member names are unchanged. The manifest uses the original names and must be checked with this mapping. No original source manuscript or populated corpus is bundled.

## Run the recovered research implementation independently

Copy this directory, use a caller-supplied UTF-8 source and a fresh, dedicated output directory. No shared runtime, AI service, network access or private Twin Suns manuscript is required for basic execution. Optional linguistic provider versions are recorded in requirements-qualification.txt; provision independently if needed. The original implementation withholds provider annotations when providers are unavailable; it does not qualify contextual dependency parsing or linguistic accuracy.

```sh
python -B -m unittest -v test_workflow
python -OB -m unittest -v test_workflow
python forensic_text.py source.md fresh-results
python constructions.py fresh-results
python validate_corpus.py source.md fresh-results
```

The construction stage writes CSVs and updates the derived fingerprint in the supplied results directory. Run only on disposable, caller-owned results. See [historical documentation](HISTORICAL_README.md) for full output inventory and analytical boundaries.

## Qualification

All eight original archive members have matching Git blob identities, including the archive manifest. Fresh local execution of the original three fixture methods passed in ordinary and optimized Python. The optional TextBlob provider again emitted an unclosed-file ResourceWarning. The tests were run on exact local archive members, not on a remote checkout.

## Admission boundary

This is a complete, independently runnable historical research candidate, not yet a qualified 250 MB streaming implementation. The original core and validator read the whole input into memory, retain corpus-wide data, use historical identifiers, and the core relies on an assertion that is disabled by optimized Python. Do not rely on this historical candidate for untrusted or large inputs. Preserve the original; the next engineering tranche must qualify streaming ingestion, bounded retained state, explicit validation, output ownership and resource cleanup separately. No production admission, newly qualified full-corpus replay, or author attribution is asserted.

The generic recovered procedures are MIT under the explicit repository rights filter. The historical test fixture's source-specific literals and protected original creative material are excluded from that grant; historical documentation and qualification records retain their recorded disposition.
