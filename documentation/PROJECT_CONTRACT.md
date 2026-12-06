# Project contract — proposed foundation

## Scope and authority

This is a private development candidate for a manual textual study kit. The owner-directed [mixed license](../LICENSE.md) permits unrestricted use, modification and distribution of the MIT-licensed procedures and blank templates, subject to MIT notice requirements. The separate restricted-materials license permits private use and redistribution of expressly released protected materials, including private textual fidelity testing of direct derivative works. Neither license independently admits private texts or fingerprints to distribution or activates automatic execution. The kit does not claim person-profiling or author-attribution capability. Admission of particular materials and public release remain separate human decisions.

## Naming and data

New authored variable names, field names, symbolic state values and acronyms must use at least five meaningful characters and describe actual function. Do not pad meaningless names. Original words, punctuation, ordinary numbers, language-mandated syntax and externally specified names retain their meaning. Historical identifiers are preserved through explicit mappings, not silently renamed.

## Preservation and references

Keep the original source bytes and prior study editions unchanged where preservation is required. Record the source edition, coordinate convention, selection rule and measurement revision. A version-pinned reference must not silently select a different revision. A continuing reference and an independent snapshot are different arrangements. Define identity and permitted mutation before editing a derived record.

## States and boundaries

Use explicit analytical states defined in the registry. Keep a state field separate from source data; the literal word UNRESOLVED in a manuscript has no control effect. Do not substitute native null for an unresolved condition in kit-authored structured records. Ordinary zero, false, and empty collections retain their declared meanings. Any external native-null boundary requires a separately declared conversion contract.

For blank CSV templates, a header-only file contains no records. A blank cell in a completed record requires a field-specific interpretation; it is not automatically zero or absence. For JSON templates, an empty collection denotes no entered records, not a finding of no occurrences.

## Survivor and exception ownership

Required survivor: original source bytes, earlier study editions and their provenance. A failed study operation must not erase these. The surrounding application or human workflow owns the response to failure; a data record is not a recovery mechanism. A future executable implementation must separately qualify preservation, catch occurrence and response behavior. No automatic rollback or recovery is claimed.

## Resource and qualification boundaries

Set input, retained records, relation, traversal, memory, execution, retry and output budgets before automating a study. Manual study does not establish software bounds. Verify the actual method and interaction, not merely an inherited check. Correctness precedes optimization. A structural pass is not evidence of linguistic validity.

## Continuity

Record intent, sources, decisions, method, changes, checks, errors, limitations and next authorized action. Preserve unresolved states and rejected candidate interpretations. No shared runtime is required.
