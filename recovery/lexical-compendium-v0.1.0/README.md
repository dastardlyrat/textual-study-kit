# Lexical Compendium v0.1.0 — recovered original package

All 14 original archive members have been transferred byte-exactly. The archive manifest is retained as ARCHIVE_MANIFEST.sha256; other original member names and original relative directory structure are preserved. The original package contains no private source manuscript or external dictionary data.

## Independent use

The engine is an ES module with no third-party runtime dependency. Copy the complete directory and use Node.js 22.16.0 or a compatible runtime. For example, run the historical tests from the package directory:

```sh
node --test tests/engine.test.mjs tests/worker.test.mjs
node --input-type=module -e "import {analyze} from './dist/lexical-compendium/engine.mjs'; console.log(analyze('The lantern glowed.').summary)"
```

The original static browser page can be served locally from this directory:

```sh
python -m http.server 8000 --bind 127.0.0.1 --directory dist
```

Open http://127.0.0.1:8000/lexical-compendium.html. The page retains historical Atlas branding and a return link to an index page that is not bundled. This is deliberate preservation of the original artifact, not a deployment or Lexicon Atlas integration. Do not apply navigation.patch. Browser execution has not been freshly qualified.

## Scope and qualification

The recovered original engine provides lossless source segmentation, complete lexical occurrences, overlapping function marker candidates, concordance, compendium, lexical statistics, neighbor relations, source reconstruction and local export. ARX ASCII and plain Unicode are declared heuristic profiles. Source identity and worker message protocol are covered by the historical tests. Seven original Node tests passed again locally on Node.js 22.16.0; six engine fixtures and one worker message-shim test. Real browser qualification remains outstanding. See [historical documentation](LEXICAL_COMPENDIUM.md) for original limits and analytical boundaries.

## Streaming admission withheld

The original engine retains an input string and whole-corpus arrays. The original worker and browser controller load the complete file as an ArrayBuffer; the historical 2,000,000-byte input, 750,000-segment and 250,000-word ceilings remain. Do not treat this historical implementation as meeting the 250 MB streaming policy. Subsequent adapters must preserve evidence coordinates, marker behavior, lexical population counts and analytical continuity while streaming and externalizing retained state as necessary. No independent production admission or full-corpus replay is claimed.

The generic procedure, UI and synthetic test code are MIT under the repository rights filter; any source-specific fictional literals and protected creative material remain outside the grant. Historical qualification records are retained. No navigation patch has been applied and no hosted deployment has occurred.
