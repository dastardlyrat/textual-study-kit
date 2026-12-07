# Lexical Compendium 0.1.0 — integration candidate

A standalone sibling page for DastardlyRat Lexicon Atlas, with no corpus or external dictionary data bundled. This is a local candidate, not a repository commit or deployed build.

## Install into a reviewed checkout

Copy the contents of this package's `dist/` into the Atlas `dist/` directory without replacing existing files. Add a navigation link to `dist/index.html` (see `navigation.patch` for the insertion point). The inspected index blob was `3cb788528038f3cf897072d910d437d0789ced80`; confirm the checkout still has that blob or review the change manually. Do not replace `app.js`, the existing lexical assets or the data manifest. Run the existing Atlas tests as well as the new ones before staging. No dictionary is required by this page.

Serve the candidate through a trusted local static server, for example from the package root:

```sh
python -m http.server 8000 --bind 127.0.0.1 --directory dist
```

Open `http://127.0.0.1:8000/lexical-compendium.html`. Use the ARX ASCII profile for the existing Twin Suns compatibility layout; use plain Unicode for other text (generic Markdown markup is not stripped). UTF-8 only. Local SHA-256 identity uses Web Crypto, requiring a secure context (loopback or HTTPS). A source filename and raw manuscript remain in browser memory; explicit exports contain sensitive data. Clear terminates the worker and removes visible results; it is not a guarantee of physical memory erasure. No uploads, external fetches, AI, dictionary lookups, telemetry, or persistent storage are implemented. The page sets connect-src none. For deployment, independently test the hosted response and enforce appropriate CSP on worker responses as well; same-origin hosting and third-party site code are outside this candidate's isolation guarantees.

## Scope

- LC-01–07: local file acquisition, SHA-256, lossless source segments, word occurrence ledger, complete compendium, overlapping lexical candidate markers, concordance, vocabulary metrics.
- LC-13 partial: measured surface fingerprint. No contextual grammar, morphology, metrical analysis, style attribution, or external lexicon integration claimed.
- LC-15 partial: ARX ASCII compatibility profile, ported from the prior Python forensic workflow. Heuristic stream categories depend on the Twin Suns page layout. Stop markers come from that prior workflow's first-party 18-group taxonomy; external provider stop lists intentionally omitted pending distribution review. Generic Unicode case lowering is not universal Unicode case folding or UAX #29 segmentation. Smart apostrophes in contractions are unresolved rather than silently rewritten.
- LC-16 partial: cross-implementation parity on the private ASCII corpus for the shared projection; no assertion of linguistic accuracy.
- LC-17 partial: fixed 2,000,000 byte, 750,000 segment, 250,000 word ceilings. These are input/output limits, not certified memory or CPU containment. Page/worker module source requires same-origin hosting. JSON full exports may be large; CSV escapes formula-like text, so JSON is the canonical lossless export. Coordinates are UTF-16 code-unit and UTF-8 byte offsets.

## Qualification

`node --test tests/engine.test.mjs tests/worker.test.mjs` — six engine fixture tests and one worker protocol test passed in Node 22.16.0. Worker test uses a message shim, not a real browser worker. First fixture run had an incorrect expected word count (9 rather than 8); corrected against the actual eight-word fixture and rerun.

`python tests/browser_smoke.py` — requires Playwright and Chromium (script path targets `/usr/bin/chromium`). This environment blocked loopback navigation with `ERR_BLOCKED_BY_ADMINISTRATOR`; browser behavior and hosted equivalence are not qualified. No external-network observation claim is made. Synthetic browser test is included for later reproduction.

Private cross-check (not bundled): 204,678 source segments and 77,378 occurrences matched the existing Python SQLite baseline by SHA-256 of ordered JSON-line projections. Source byte reconstruction was verified by the engine. The comparison script takes a separately supplied ASCII ARX manuscript; the original manuscript, data, results, and private projection digests are intentionally absent from this generic package. Python comparison uses the shared fields from the earlier `segment` and `word` tables, excluding third-party stop list membership. This proves shared-projection agreement, not semantic correctness.

## Integration decision

No existing repository source was modified. No live application deployment. A separate page is intentional to avoid the existing app.js automatic remote Wiktionary lookup and optional AI provider. Local-only lexical evidence adapter, grammar, register, cadence, meter, browser/Python generalized differential tests, and deployment qualification remain open.
