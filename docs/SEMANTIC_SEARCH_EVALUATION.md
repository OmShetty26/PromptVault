# Semantic Search Evaluation

## 1. Objective

This evaluation checks whether PromptVault's semantic search retrieves the expected prompt for a small set of natural-language queries and rejects an unrelated query using the current frontend similarity threshold.

This is a lightweight functional benchmark, not a comprehensive information-retrieval study.

## 2. Benchmark design

The benchmark contains ten queries:

- Nine answerable queries, each associated with one designated expected prompt.
- One unrelated query for which no prompt is expected.

The test collection includes the original prompts and six additional prompts created for the evaluation. The benchmark and captured API results were recorded separately.

## 3. Results

The designated expected prompt was ranked first for each of the nine answerable queries.

| Metric | Result |
|---|---:|
| Answerable queries | 9 |
| Unrelated queries | 1 |
| Recall@5 | 1.00 |
| Mean Reciprocal Rank (MRR) | 1.00 |
| Mean Precision@5 | 0.20 |
| Expected prompts retained at threshold 0.30 | 9/9 |
| Unrelated queries rejected at threshold 0.30 | 1/1 |

### Interpretation

- **Recall@5 = 1.00:** the designated expected prompt appeared in the captured top-five results for every answerable query.
- **MRR = 1.00:** the designated expected prompt was ranked first for every answerable query.
- **Mean Precision@5 = 0.20:** this is one designated relevant target per answerable query divided by five result positions. The other returned prompts were not independently relevance-judged, so this value does not prove that the remaining results are irrelevant.
- **Threshold rejection:** the unrelated query's highest captured similarity was `0.10`, below the current `0.30` threshold.

## 4. Similarity-threshold comparison

The following comparison uses the captured top-five API results:

| Threshold | Candidates retained | Expected prompts retained | Unrelated query rejected |
|---:|---:|---:|---:|
| 0.25 | 33 | 9/9 | 1/1 |
| 0.30 | 25 | 9/9 | 1/1 |
| 0.35 | 16 | 9/9 | 1/1 |
| 0.40 | 12 | 9/9 | 1/1 |

The current `0.30` threshold retains all designated expected prompts in this benchmark and rejects the unrelated query. Higher thresholds reduce the number of candidates, but this small test set cannot establish a universally optimal threshold.

**Decision:** retain the existing `0.30` threshold. This evaluation alone does not justify changing it.

## 5. Limitations

- The benchmark contains only ten queries.
- Each answerable query has one designated expected prompt.
- Other returned prompts were not independently judged for relevance.
- The captured `results.csv` contains only the first five API results. Threshold comparisons therefore describe those captured candidates, not necessarily every result the API could return.
- Results may differ with different prompt collections and query wording.

A larger benchmark with multiple human-judged relevant results per query would be needed for a stronger assessment of ranking quality.

## 6. Conclusion

The implementation passed this small functional benchmark: all nine designated expected prompts were ranked first, and the unrelated query was rejected by the current threshold. The results support retaining the current implementation for the project's scope; they do not establish general-purpose search quality.
