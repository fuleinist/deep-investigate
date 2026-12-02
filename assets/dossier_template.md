# Investigative Dossier: {{FOCAL_QUESTION}}

| Field | Value |
|---|---|
| Depth profile | {{PROFILE}} |
| Run window | {{START}} to {{END}} |
| Concern peak | {{CONCERN_PEAK}} ({{CONCERN_STATE}}) |
| Sources graded | {{SOURCE_COUNT}} |
| As of | {{AS_OF}} |

## 1. Executive verdict

State the verdict in one paragraph. Give the confidence level. Name the strongest competitor
hypothesis and say why it lost.

## 2. Direct observation (pratyaksa)

List only the claims that a signed tool call returned. Quote the receipt for each row.

| Claim | Grade | Receipt | Ingested |
|---|---|---|---|

## 3. External testimony (sabda)

List the claims that a named source states. Keep the exact reference.

| Claim | Source | Grade | Retrieved |
|---|---|---|---|

## 4. Diagnostic absence (abhava)

List each absence query, the target, the query text, and the result.

| Expected record | Query | Result | Date |
|---|---|---|---|

## 5. Bi-temporal timeline

| Event | Valid from | Valid to | Ingested | Grade | Status |
|---|---|---|---|---|---|

Mark superseded rows. Do not remove them.

## 6. ACH matrix

Hypotheses: {{HYPOTHESES}}

| Evidence | Weight | {{H1}} | {{H2}} | H_null | H_deception |
|---|---|---|---|---|---|

| Hypothesis | Inconsistency | Verdict |
|---|---|---|

State the separating evidence. A confirming clue that fits every row separates nothing.

## 7. Causal model and induced laws (anumana)

Keep this section visually separate from sections 2 to 4.

For each law:

1. Law statement, in the form `IF condition THEN outcome`.
2. Coverage `k` and confidence `p`.
3. The three falsifiers, each with query, expected refuting result, and outcome.
4. The premortem story.

## 8. Macro-structural scenarios

| Scenario | Probability | Base rate | MMP | EMP | SFD | Stress index |
|---|---|---|---|---|---|---|

For each scenario, give the analogue, the relational map, and the point of disanalogy.

## 9. Future indicator watchlist

| Milestone | Confirms | Refutes | Resolves by |
|---|---|---|---|

## 10. Lineage and audit

- PROV-O export: {{PROV_PATH}}
- Ledger: {{LEDGER_PATH}}
- Script hashes: {{SCRIPT_HASHES}}
- Known gaps: {{GAPS}}

## Confidence statement

Write the confidence level, the residual uncertainty, and the evidence that would change the
verdict.