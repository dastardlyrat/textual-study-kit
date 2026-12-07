# Forensic reconstruction v0.1.0 — partial archival transfer

This directory is a recovery staging area, not a runnable complete package or an admitted standalone streaming instrument.

The original archive was recovered and its SHA-256 and all seven payload hashes verified. The two exact procedural files transferred here are:

- constructions.py — heuristic surface construction extraction from a caller-supplied historical corpus SQLite database; writes separate CSVs and updates the supplied results fingerprint.
- validate_corpus.py — independent source, ledger, and SQLite verification. The historical implementation reads the whole source and compendium into memory.

The original archive inventory is retained as ARCHIVE_MANIFEST.sha256; missing paths in that inventory are expected until transfer is complete. The core forensic_text.py, test_workflow.py, historical README, dependency version list and historical fixture log are not present here yet.

Do not claim 250 MB streaming conformance or production admission. The original suite was tested locally, not from this partial remote directory. No private data is bundled.
