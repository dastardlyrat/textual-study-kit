# Measurement reference

For every measurement record the population, unit, normalization, selection and boundary rules, method revision, numerator, denominator and coverage. If a required denominator is zero, report NOT_APPLICABLE or UNRESOLVED as justified, not an invented numeric result.

| Measurement | Working definition |
| --- | --- |
| Word occurrence count | Number of admitted word tokens under the declared rule. |
| Distinct form count | Number of distinct normalized forms. |
| Relative frequency | Occurrences of the selected feature divided by admitted word count; multiply by 1,000 for a per-thousand-word rate. |
| Type-token ratio | Distinct form count divided by word occurrence count. Depends on sample length. |
| Hapax legomena count | Number of distinct forms occurring exactly once. |
| Dis legomena count | Number of distinct forms occurring exactly twice. |
| Moving-average type-token ratio | Mean type-token ratio across full sliding windows of the stated width. State whether windows may cross boundaries; no full windows means NOT_APPLICABLE. |
| Shannon entropy | Negative sum, over distinct forms, of each relative probability multiplied by its base-two logarithm. Units: bits. |
| Yule's characteristic | 10,000 multiplied by the sum of squared form frequencies minus token count, divided by squared token count. State this convention explicitly. |
| Mean unit length | Total words in the admitted units divided by the number of admitted units. |
| Median unit length | Middle ordered length, or average of the two middle lengths for even sample size. |
| Coverage | Number of eligible items with the stated evidence or result divided by eligible item count. Distinguish coverage from accuracy. |
| Relative rate | First population's normalized rate divided by the second population's rate; zero comparison rate requires a separate disposition. |

Percentiles and dispersion require a declared estimator and population convention. For example, population standard deviation uses the population size as denominator, while sample standard deviation uses one less than the sample size. Do not compare metrics under differing conventions without qualification.

## Manual procedure

Tally occurrences by normalized form. Sum counts to confirm the total. Divide the distinct form count by total words for lexical diversity. For a rate, divide feature occurrences by total words and multiply by 1,000. For a short example, calculate each step by hand; use an ordinary calculator or spreadsheet if desired. The kit includes no required software.
