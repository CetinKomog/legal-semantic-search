# Query file format

Queries are stored as **JSON Lines** (`.jsonl`): one JSON object per line, UTF-8.
Lines starting with `//` and empty lines are ignored. Generator-made queries and
expert-written queries use the same format, so expert queries can be evaluated without
any code change.

## Fields

| field | required | meaning |
|---|---|---|
| `query_id` | yes | Unique id. Use the prefix `exp-` for expert queries (e.g. `exp-0001`). |
| `text` | yes | The query as a lawyer would type it (Turkish). |
| `source` | yes | `"synthetic"` or `"expert"`. |
| `author` | no | Who wrote it (e.g. `"generator"` or an initials string). |
| `domain` | no | One of `is, kira, aile, trafik, tuketici, icra, ceza, miras`. |
| `query_type` | no | `fact_narrative`, `concept`, `citation`, `lay_paraphrase`, `other`. |
| `hard_case` | no | `none`, `lexical_gap`, `lexical_trap` (used to group results). |
| `relevant_issues` | no* | `{issue_id: grade}`: which legal issues answer this query. |
| `relevant_docs` | no* | `{doc_id: grade}`: explicit document judgments; override issue labels. |
| `trap_issues` | no | Issues whose documents share words with the query but are *not* relevant. |
| `notes` | no | Free text. |

Grades: `2` = fully relevant, `1` = partially relevant (`0` = not relevant, may be omitted).

\* A query without any relevance labels is accepted; it is reported as **unjudged** and
excluded from metrics until judged (planned: a small CLI that shows the top results and
lets the expert mark them).

## How issue labels become document labels

For the synthetic corpus every document has a `primary_issue` and optional
`secondary_issues`. For a query with `relevant_issues = {"kira_temerrut": 2}`:

- documents whose primary issue is `kira_temerrut` get grade 2
  (short procedural decisions are capped at 1, since they contain no reasoning);
- documents where `kira_temerrut` is only a secondary issue get grade 1;
- any `relevant_docs` entry overrides the above.

The list of issue ids with short descriptions is in
`src/legal_search/synth/catalog.py` (`ISSUES`).

## Example (expert query)

```json
{"query_id": "exp-0001", "text": "Kiracı ihtara rağmen ödemedi, tahliye için dava açma süresi kaçırıldı mı?", "source": "expert", "author": "M.K.", "domain": "kira", "query_type": "fact_narrative", "hard_case": "none", "relevant_issues": {"kira_temerrut": 2}, "relevant_docs": {}, "trap_issues": [], "notes": ""}
```

A ready-to-copy template is in `queries/expert_queries.template.jsonl`.
