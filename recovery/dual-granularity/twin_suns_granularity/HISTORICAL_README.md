# Twin Suns — dual granularity research v0.2

GP-H retains the full hybrid manuscript; GP-P is a conservative prose candidate branch, not a human-adjudicated pure-prose edition. GP-H-BODY is an additional diagnostic excluding pages 1–22. The source and prior SQLite ledger remain unchanged.

The scan selects explicit presentation markers including embedded presentation, excludes detected directives, holds ambiguous symbol cuts and unfinished page boundaries, and does not automatically join across pages. The membership CSV accounts for all source word occurrences. Unmarked material is not automatically declared mechanics. The prose projection displays source-order spans separated by blank lines; it is not a single coherent traversal of the interactive narrative. JSONL retains exact original spans, offsets and hashes; projection trimming is for display only.

The profile reports word, block, punctuation-terminated sentence/clause/pause proxies, incomplete tails, lexical diversity and balanced quotation cohorts. No linguistic purity, sentence segmentation, dependency parsing, meter or authorial identity is certified. Quoted spans are not necessarily dialogue and unquoted spans are not necessarily narration.

Reproduce with Python standard library from a sibling directory of the original source and the earlier `twin_suns_forensics/results/corpus.sqlite` database. Run profile.py in a fresh output directory; existing results are not overwritten. The previous initial pass was tightened following spot checks of reread/pick-one-response directives and page-boundary detection. Validation.json records separate coordinate and conservation checks.

Contains manuscript-derived data; private working research, not a public code release.
