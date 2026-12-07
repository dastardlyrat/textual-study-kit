# Forensic textual reconstruction — 0.1.0 candidate

Proposed reusable workflow for `dastardlyrat/workflows/forensic-textual-reconstruction`.

## Contract

Keep the source unchanged. Partition all bytes into ordered, source-addressable segments; create separate derivative ledgers. Never treat annotations or model outputs as source facts. No network access, LLM, execution of source contents, or publication is required. A passing test does not confer authority. This version targets ASCII English Markdown with Twin Suns-style brace symbols; it is not a general CommonMark parser or Unicode word-break implementation. Unicode text can be losslessly retained but its word classification is not qualified. Register assignments and quote spans are heuristic. Cross-page continuation is deliberately unresolved rather than silently joined. The literal `Page` labels and all navigational labels are included in the complete surface inventory, but have separate streams. Link destinations and symbol payloads are preserved in distinct segment kinds, not counted as English surface words. The numeric sentinel 0 denotes a neighbor boundary; -1 denotes unknown syllable count.

## Run offline

Python 3.13 was used in qualification. Optional linguistic dependencies and their exact observed versions are in requirements-qualification.txt. Provision them separately; no tool downloads resources automatically. Missing providers reduce coverage rather than inventing annotations. Use a fresh output directory. Never run in an original source directory if you intend to overwrite existing data.

```sh
python forensic_text.py source.md results
python constructions.py results
python validate_corpus.py source.md results
python -m unittest -v test_workflow.py
```

The SQLite `segment` table holds the original source exactly. The `word` table stores every surface occurrence with its original segment ID; `grammar` stores POS and phrase candidates, and `rhythm` stores lexical stress variants. Recover the original using ordered segment text encoded as UTF-8. The validator independently checks its byte slices and SHA-256, occurrence and compendium agreement, markers, counts and reciprocal edges. This is an implementation-independent check of the produced database, not external third-party linguistic validation.

### Example queries

```sql
SELECT w.surface, w.line, w.page, w.stream, w.markers, w.prev_markers, w.next_markers
FROM word w WHERE normalized='that' ORDER BY id;
SELECT w.surface, s.start_byte, s.end_byte, g.pos, g.chunk
FROM word w JOIN segment s ON w.segment_id=s.id
LEFT JOIN grammar g ON w.id=g.word_id WHERE w.normalized='player';
```

## Outputs

| File | Contents |
|---|---|
| corpus.sqlite | Lossless source segments, lexical occurrence table, grammar and rhythm candidates |
| compendium.csv | All normalized lexical types, surface forms, counts, marker classes, page dispersion and per-stream counts |
| occurrences.csv | Every word occurrence with location and neighboring markers |
| stop_marker_registry.json | Curated lexical marker taxonomy, domain candidates and exact provider stop lists |
| stop_relations.csv | Neighbor word and marker co-occurrence counts by stream |
| function_marker_bigrams.csv | Marker sequence counts by stream |
| grammar_candidates.csv | Aligned Penn-style POS and phrase chunk labels, unresolved relation field |
| construction_occurrences.csv | Exact surface-pattern hits with occurrence spans |
| construction_profile.csv | Pattern rates per thousand words |
| cadence_candidates.csv | Punctuation-bounded unit lengths, stress sequences and template agreement |
| pronunciation_types.csv | Dictionary stress alternatives by lexical type |
| ngrams.csv | Complete within-run word bigram and trigram counts |
| symbols.csv / anchors.csv | Separate symbolic and Markdown link inventories |
| page_stream_statistics.csv | Page dispersion and stream counts |
| stream_windows.csv | Non-overlapping 1000-word windows within provisional streams |
| fingerprint.json | Aggregate feature families, method versions, coverage, limitations, validation and construction profile |
| validation.json | Extraction checks |

## Boundaries

Stop-word markers are lexical candidates, not contextual POS labels. Provider membership uses lowercased exact surface forms; contractions receive separate candidate analysis, and fictional apostrophes are preserved. Neighbors are in contiguous word-stream runs, not dependency links. The local TextBlob POS/chunk system was used because no dependency model was installed; the relation function and lemmatizer failed smoke tests. Both are unresolved. Tags can be wrong, particularly for game-specific words and imperatives. CMUdict variants indicate dictionary possibilities, not performed pronunciation; exact meter matches in short fragments do not establish a meter. MATTR uses a 100-word window (or shorter stream length); MTLD uses threshold 0.72, averaged across forward/reverse order; HD-D uses sample size 42 or shorter stream size. Stream projections concatenate their runs for lexical-diversity statistics but never for adjacent n-grams. No supervised author attribution or validated register factor analysis was performed. No license has been assigned or publication made by this workflow candidate.
