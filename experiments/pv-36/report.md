# PV-36: Semantic Search Evaluation Report

## Objective

Evaluate whether PromptVault's semantic search retrieves the expected prompt for representative natural-language queries, ranks it near the top, and suppresses an unrelated query using the existing frontend similarity threshold.

## Configuration

- Embedding model: `onnx-community/all-MiniLM-L6-v2-ONNX`
- Embedding dimension: 384
- Similarity: cosine similarity
- Retrieval: PostgreSQL with pgvector
- API result limit: 10
- Frontend minimum similarity threshold: 0.30
- Evaluation cutoff: top 5 recorded API results
- Dataset: 12 prompts and 10 queries (9 answerable, 1 unrelated)

## Prompt ID mapping used

The supplied result IDs were mapped on the assumption that the original six prompts were created first, followed by P07-P12:

| Database ID | Benchmark prompt |
|---:|---|
| 30 | Python debugging |
| 31 | Interview preparation |
| 32 | Beginner gym workout |
| 33 | Meal planning |
| 34 | Weekend travel itinerary |
| 35 | Academic essay writing |
| 36 | P07: Python Code Generator |
| 37 | P08: SQL Data Analysis |
| 38 | P09: Technical Research Summary |
| 39 | P10: AI System Prompt Designer |
| 40 | P11: Software Project Brainstormer |
| 41 | P12: General Task Planner |

**Verify this mapping against the prompt records in the evaluation account.** The benchmark and results files alone do not prove which title belongs to each numeric database ID.

## Method

For each answerable query, one expected prompt was specified in `benchmark.csv`. The first five raw API results were recorded in `results.csv`, including results below the frontend's 0.30 threshold.

Metrics are calculated over the nine answerable queries:

- Precision@5 = relevant results in the top five divided by 5.
- Recall@5 = relevant results in the top five divided by the one expected relevant prompt.
- Reciprocal rank = 1 divided by the rank of the first relevant result.
- MRR = mean reciprocal rank across the nine answerable queries.

The unrelated query Q10 is excluded from these three ranking metrics and evaluated separately for threshold rejection.

## Results from the supplied CSV files

Under the prompt-ID mapping above:

| Metric | Raw API top five | After 0.30 threshold, among captured candidates |
|---|---:|---:|
| Mean Precision@5 | 0.200 | 0.200 |
| Mean Recall@5 | 1.000 | 1.000 |
| MRR | 1.000 | 1.000 |

All nine expected prompts appear at rank 1 in their respective API result lists. Therefore, all nine are retained at the current 0.30 threshold.

Q10's highest returned similarity is 0.10. It is correctly rejected by the 0.30 threshold.

### Threshold comparison

The following counts are calculated from the five API results recorded for each query. “Candidates kept” includes relevant and irrelevant candidates.

| Threshold | Candidates kept | Expected prompts retained | Q10 rejected |
|---:|---:|---:|---:|
| 0.25 | 25 | 9/9 | Yes |
| 0.30 | 25 | 9/9 | Yes |
| 0.35 | 16 | 9/9 | Yes |
| 0.40 | 12 | 9/9 | Yes |

The current 0.30 threshold retains every expected prompt in this small benchmark and rejects the unrelated query. Higher thresholds also retain the expected prompts in this sample while allowing fewer other candidates through. This small dataset is not sufficient to establish that 0.40 (or any other cutoff) is generally optimal.

## Observations

1. The expected prompt was the top-ranked result for all nine answerable queries.
2. The current 0.30 threshold retained all nine expected prompts.
3. The unrelated black-hole query had a maximum similarity of 0.10 and was filtered out.
4. Some non-target prompts also received scores above 0.30. This is a useful reminder that similarity is not a probability or a guarantee of relevance.
5. The reported Precision@5 of 0.20 is a **single-target proxy**, not a complete judgment of true precision: the benchmark labels only one expected prompt per query and does not independently judge every other returned prompt as relevant or irrelevant. It is therefore not evidence that exactly 80% of results are wrong. Recall@5 (equivalent here to target hit rate@5) and MRR are both 1.00 because the one designated target appears first for every answerable query. For a more defensible precision measurement, every returned prompt would need a relevance judgment; that extra work is intentionally outside this lightweight PV-36 scope.

## Limitations

- The benchmark contains only 12 prompts and 10 queries.
- Each answerable query has only one predetermined relevant prompt.
- The queries are manually authored and relevance judgments are subjective.
- Only the first five API results were supplied, although the endpoint can return up to ten. Threshold candidate counts therefore describe the captured top five, not necessarily every result that could appear in the sidebar after filtering.
- This is a small functional-quality check, not evidence of performance at large scale or across a broad range of users and topics.
- No comparison against keyword search or another embedding model was performed.

## Conclusion

On this benchmark, semantic search successfully ranked the expected prompt first for all nine answerable queries. The current 0.30 threshold retained all expected prompts and rejected the unrelated query.

The results support keeping the existing implementation and threshold for now. They do not prove that the threshold is optimal or that the same quality will generalize to larger prompt collections.

**PV-36 outcome:** The planned small-scale semantic-search evaluation is complete, subject to verifying the prompt-ID mapping. No backend or model changes are indicated by these results.
