# Analytical reference guide

Foundation preview reference additions, 2026-12-06. References are supplementary checks of terminology and measurement conventions, not new governing requirements or a claim that the original kit was derived from these publications. No external corpus, dictionary, code or substantial source text is incorporated.

| Topic | Reference | Relevance and boundary |
| --- | --- | --- |
| Tokenization and morphology | [Jurafsky and Martin, Speech and Language Processing, third edition draft](https://web.stanford.edu/~jurafsky/slp3/index.html); [Universal Dependencies: tokenization](https://universaldependencies.org/u/overview/tokenization.html) | Tokenization and linguistic segmentation need explicit conventions. The worked example's ASCII rule is deliberately limited. |
| Word classes and grammatical properties | [Universal Dependencies: POS tags](https://universaldependencies.org/u/pos/), [features](https://universaldependencies.org/u/feat/index.html) | The kit's function-word candidates are contextual categories, not a conformant UD tagset or a stop-word inventory. |
| Lexical diversity | Covington and McFall (2010), [Cutting the Gordian Knot: The Moving-Average Type–Token Ratio](https://doi.org/10.1080/09296171003643098) | Fixed-window lexical diversity; preserve window width, continuity and sample-length limits. |
| Yule's K | [quanteda lexical diversity reference](https://quanteda.io/reference/textstat_lexdiv.html) | The kit's sum of squared form frequencies convention is algebraically equivalent to the referenced frequency-spectrum formulation. |
| Entropy | Shannon (1948), [A Mathematical Theory of Communication](https://doi.org/10.1002/j.1538-7305.1948.tb01338.x) | Base-two entropy of the empirical distribution of normalized forms; not entropy rate or an authorship measure. |
| Descriptive statistics | NIST/SEMATECH e-Handbook: [location](https://itl.nist.gov/div898/handbook/eda/section3/eda351.htm), [scale](https://itl.nist.gov/div898/handbook/eda/section3/eda356.htm), [percentiles](https://www.itl.nist.gov/div898/handbook/prc/section2/prc262.htm) | Declare estimators and population conventions. |
| Rhetorical repetition | [Silva Rhetoricae: figures of repetition](https://rhetoric.byu.edu/Figures/Groupings/of%20Repetition.htm) | Distinguish recurring surface forms from contextual rhetorical construction and inferred intent. |
| Meter and stress | Poetry Foundation glossary: [meter](https://www.poetryfoundation.org/education/glossary/Meter), [stress](https://www.poetryfoundation.org/education/glossary/stress) | Separate pattern, contextual stress and pronunciation assumptions; do not force a meter onto prose. |

## Bounded terminology disposition

The reviewed measurement definitions are consistent with the cited conventions for the stated scope. The function-word registry deliberately mixes candidate categories and functions rather than claiming a universal part-of-speech inventory. The kit describes document features, not author identity. The complete and literary prose populations are separately defined study selections and may overlap; they are not statistically independent samples. References are not a language-specific accuracy benchmark or a comprehensive linguistic bibliography.

Further expert linguistic review may refine these working definitions. Release acceptance remains separate.
