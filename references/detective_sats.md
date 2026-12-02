# Detective Layer: Evidence and Chronology

Load this reference in stages 1 and 2.

## 1. Key Assumptions Audit (Heuer, four steps)

1. List every stated premise. Write it as a plain sentence.
2. List every unstated premise. Ask what must be true for the focal question to make sense.
3. Test each premise for necessity. Ask whether the conclusion survives without it.
4. Grade each premise by confidence against impact-if-wrong:

| Grade | Meaning | Action |
|---|---|---|
| Solid | Evidence supports the premise. | Continue. |
| Caveated | Evidence partly supports the premise. | State the caveat in the dossier. |
| Unsupported | No evidence supports the premise. | Stop for human sign-off when impact is high. |

Record the register with the scope charter. A premise with high impact and no support blocks
stage 2.

## 2. Admiralty dual grading (NATO STANAG 2511)

Grade the source and the claim as two values. Write the grade as a pair, for example `B2`. Never
collapse the pair into one score. A reliable outlet can carry an uncorroborated rumor, and the dual
grade exposes that case.

### Source reliability (A–F)

| Code | Label | Description |
|---|---|---|
| A | Completely reliable | Tried and trusted primary registry, court filing, or direct sensor feed with no history of fabrication. |
| B | Usually reliable | Established investigative outlet or institution with strong editorial verification. |
| C | Fairly reliable | Generally accurate source that publishes incomplete or premature reports. |
| D | Not usually reliable | Partisan blog, rumor aggregator, or actor with a record of selective disclosure. |
| E | Unreliable | Known disinformation channel or actor with a verified record of deliberate deception. |
| F | Cannot be judged | New anonymous account or unvetted document with no baseline history. |

### Information credibility (1–6)

| Code | Label | Description |
|---|---|---|
| 1 | Confirmed | Corroborated independently by several primary sources, and consistent with physics and chronology. |
| 2 | Probably true | Logical, consistent with the timeline, and supported by partial independent evidence. |
| 3 | Possibly true | Plausible in context, but without direct independent corroboration. |
| 4 | Doubtfully true | Unconfirmed, and in tension with background facts or with incentives. |
| 5 | Improbable | Contradicted by high-reliability primary evidence or by interval chronology. |
| 6 | Cannot be judged | Too little context to judge the truth value. |

Grade `E1` is possible: an unreliable actor states a claim that other sources confirm. Grade the
claim again when new evidence arrives. Keep the old grade in the ledger.

## 3. Nyaya Pramana provenance tags

Tag every claim with one epistemic source. The tag makes fabrication detectable.

| Tag | Name | Test |
|---|---|---|
| `pratyaksa` | Direct perception | A signed tool call returned the value. Quote the receipt. |
| `sabda` | External testimony | A named publication, witness, or document states the claim. Quote the source. |
| `anumana` | Logical inference | You linked two or more grounded claims. Name both inputs. |
| `abhava` | Diagnostic absence | A targeted query confirmed that the record does not exist. Keep the query and the empty result. |

Rules:

1. Never write `anumana` content in a `pratyaksa` row.
2. Attach an HMAC ToolReceipt to each `pratyaksa` claim.
3. Prefer `abhava` over silence. A missing record is evidence only when a query looked for it.
4. Mark a claim without a tag as unsupported. Do not publish it.

## 4. Bi-temporal record

Keep three times for each claim:

- `t_valid`: when the claim became true in the world.
- `t_invalid`: when the claim stopped being true, or was retracted.
- `t_ingested`: when you learned the claim.

A retracted story keeps its row with `t_invalid` set. A deletion destroys the audit trail.

## 5. Allen interval relations

Propagate qualitative relations before you trust a timeline. The solver in
`scripts/temporal_check.py` supports these relations and their inverses: `before`, `meets`,
`overlaps`, `starts`, `during`, `finishes`, `equals`.

Use the solver to audit each alibi. State the alibi as a constraint. An empty relation set proves that
the claim is impossible.

## 6. ACH in eight steps (Heuer)

1. List the hypotheses. Include `H_null` and `H_deception`.
2. List the significant evidence and arguments.
3. Build a matrix of hypotheses against evidence.
4. Mark each cell Consistent, Inconsistent, or Not applicable.
5. Refine the matrix. Re-audit each cell against the raw evidence.
6. Draw a tentative conclusion from the least inconsistent hypothesis.
7. Test the sensitivity of the conclusion. Remove one item and re-score.
8. Report the conclusion with the eliminated hypotheses and the remaining gaps.

Score by inconsistency. A confirming clue raises several hypotheses at once, so it separates nothing.

## 7. PRISM structuring (ACL 2026)

Apply the four PRISM elements before scoring:

- **P**artition: split the question into mutually exclusive branches.
- **O**bserve: collect graded evidence for each branch.
- **M**odel: structure the evidence as a matrix.
- **A**ssess: score inconsistency, and rank the hypotheses.

The reported benchmark: explicit filtering, M.O.M.A. structuring (+6.7 points in ablation), and ACH
scoring beat self-consistency by 8.1 points across 10 models. Use the structure. Do not rely on
repeated sampling.

## 8. Evidence hygiene

1. Quote the exact passage. Do not paraphrase a graded claim.
2. Keep the retrieval query with the claim.
3. Separate the absence query from the search query.
4. Re-grade a claim when a source is retracted.
5. Mark a duplicated source as one source. Syndicated copy is not corroboration.