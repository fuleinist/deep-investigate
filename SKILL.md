---
name: deep-investigate
description: "Run a five-stage investigation from scope charter to auditable dossier. Grade every claim, lock a bi-temporal timeline, eliminate hypotheses by inconsistency, induce falsifiable causal laws, and project macro-structural scenarios. Use for root causes, hidden links, systemic patterns, and recurring historical dynamics."
license: Apache-2.0
compatibility: "Agent Skills (Hermes Agent, OpenClaw, Claude Code, DeepSeek Harness). Python 3.10+ for scripts. Requires web search or URL fetch, and a code execution tool."
metadata:
  category: "research"
  pattern: "deep-research-investigative-loop"
  version: "1.0.0"
  confidence: 0.95
  tags: ["research", "investigation", "epistemics", "ach", "bi-temporal", "causal-inference", "falsification"]
---

# Deep Investigate

## When to use

Use this skill for questions that need evidence, chronology, and causal judgment. Typical cases are
a root-cause hunt, a hidden-link claim, a systemic pattern, or a recurring historical dynamic.

Do not use it for a lookup, a summary of one document, a translation, or a coding task. Use a plain
search or a summarizer instead.

## Core rules

1. Keep retrieval, chronology, causal induction, and projection in separate stages. Never blend them
   in one pass.
2. Grade every claim before you use it. Attach a source reliability grade and a credibility grade.
3. Record stated facts separately from your own inference. Never present inference as evidence.
4. Rank hypotheses by inconsistency. A clue that fits several hypotheses separates none.
5. Give every induced law three high-risk falsifiers. Search for the refutation before you publish.
6. Stop the run when a high-impact assumption breaks. Do not finish an invalid plan.
7. Score only unresolved future milestones when you test forecasts.

## Procedure

### Step 0: select a depth profile

| Profile | Queries | Tokens | Cost | Guardrails |
|---|---|---|---|---|
| Triage | 25–40 | ~120k in / 25k out | $0.40–0.90 | one-pass assumptions audit, basic grading, timeline audit, 3-hypothesis ACH |
| Forensic | ~80 | ~250k in / 60k out | $1–3 | Full ledger, interval solver, provenance tags, causal DAG, falsifier test, premortem |
| Cliodynamic | ~160 | ~900k in / 80k out | $3–7 | Multi-branch recursion, ontology induction, structural-demographic model, scenario pruning, trace-reconciled forecasts |

Ask the user to approve the profile. Default to Forensic for an unexplained event. Default to Triage
for a yes/no factual question. Use Cliodynamic only for a forecast or a cross-era comparison.

### Step 1: lock scope and assumptions

1. Write the focal question in one sentence.
2. List mutually exclusive hypotheses. Always include `H_null` (no effect, or no story) and
   `H_deception` (a deliberate cover story).
3. Set the temporal bounds and the source constraints.
4. Run the Heuer four-step assumptions audit from `references/detective_sats.md`.
5. Grade each assumption Solid, Caveated, or Unsupported.
6. Stop for human sign-off when a high-impact premise has no support.

**Exit gate 1.** A scope charter exists. You examined every high-impact premise.

### Step 2: acquire evidence and lock the timeline

1. Run parallel retrieval. Keep Acquisition, Memory, and Verification tools apart.
2. Give each claim an Admiralty grade and a Pramana tag. Use the 6×6 rubric in
   `references/detective_sats.md`.
3. Insert each claim as an edge in the bi-temporal graph. Keep `t_valid`, `t_invalid`, and ingestion
   time as separate fields.
4. Supersede a retracted claim. Never delete it.
5. Run `scripts/temporal_check.py` on the timeline. Resolve every reported contradiction.
6. Run one targeted `abhava` query. Record the empty result as evidence of absence.

**Exit gate 2.** No chronological contradiction stays open. At least one verified absence query
exists.

### Step 3: induce, then falsify

1. Draft a causal DAG. Name every confounder and every counterfactual.
2. Induce candidate laws from the graph. Use the templates in `references/philosopher_methods.md`.
3. Write three high-risk falsifiers for each law. One falsifier must be a targeted search. One must
   be a quantitative test.
4. Dispatch the refutation searches. Record the result for each one.
5. Run the five-year failure premortem. Assume the law is wrong and explain how it failed.
6. Drop a law that fails any falsifier. Do not repair it with a rescue clause.

**Exit gate 3.** Each surviving law passed three falsifiers. The concern score stayed below 0.75.

### Step 4: project macro-structural scenarios

1. Draw a causal loop diagram for the induced mechanism.
2. Diagnose the three structural-demographic pressures. Use
   `references/psychohistorian_models.md`.
3. Strip entity names. Match the relational graph against historical analogues.
4. Build a Zwicky box. Prune inconsistent combinations with `scripts/morphological_cca.py`.
5. Anchor each scenario probability to an outside-view base rate first. Adjust from the inside view
   second.
6. Reconcile clustered probabilities with `morphological_cca.py reconcile`. Keep the reasoning trace
   for each cluster.

**Exit gate 4.** No logical conflict remains across scenario clusters. Each probability cites a base
rate.

### Step 5: publish the dossier

1. Render `assets/dossier_template.md`.
2. Keep direct observation and derived inference in separate sections.
3. Export the lineage as PROV-O JSON-LD with `scripts/bitemporal_graph.py export`.
4. Check that every assertion carries a citation. Fail the dossier when one does not.
5. Attach a Future Indicator Watchlist. List the milestones that support the verdict, and the milestones that refute it.
6. Commit a rule to the library only after a source replay shows that it holds.

**Final gate.** Every assertion passes the citation check. Initialize the Brier tracking log.

## Concern accumulator

Update the score after every investigative step:

```
c(t+1) = (1 - lambda) * c(t) + lambda * e(t)
```

| Event | `e(t)` |
|---|---|
| Consistent clue | 0.10 |
| Anomaly | 0.65 |
| Direct refutation | 0.95 |

Use `lambda = 0.35` unless the user sets another value. Read the state from the score:

- Below 0.45: NOMINAL. Continue the current branch.
- From 0.45 to 0.74: CONCERN. Re-check assumptions. Widen the search.
- At or above 0.75: BREACH. Stop the run. Report the broken assumption.

Run `scripts/temporal_check.py --concern` to print the trace for a sequence of events.

## Claim grading

Grade source reliability and credibility as two separate values. A reliable outlet can still carry
an uncorroborated rumor. Write the grade as `A1`, `D3`, and so on.

Tag provenance for every claim:

- `pratyaksa`: a signed tool call returned the value directly.
- `sabda`: a named source states the claim.
- `anumana`: you inferred the claim from two or more grounded claims.
- `abhava`: a targeted query showed that the record does not exist.

Never mix `anumana` with `pratyaksa` in one row.

## Output

Deliver a dossier in this order: verdict with confidence, graded timeline, ACH matrix, causal DAG
with laws and falsifiers, scenarios, indicator watchlist. State the depth profile and the concern
trace in the header.

## Files

- `references/detective_sats.md`: grading rubric, provenance tags, assumptions check, ACH rules.
- `references/philosopher_methods.md`: abduction, causal DAG checklist, falsifier design, premortem.
- `references/psychohistorian_models.md`: structural-demographic rubric, system traps, base rates.
- `scripts/temporal_check.py`: Allen interval solver and concern accumulator.
- `scripts/ach_and_falsify.py`: ACH scoring, falsifier check, law coverage test.
- `scripts/bitemporal_graph.py`: SQLite ledger with supersede and PROV-O export.
- `scripts/morphological_cca.py`: Zwicky box pruning and forecast reconciliation.
- `assets/dossier_template.md`: output skeleton.

Each script accepts `--self-test` and exits non-zero on a failed assertion. Run the self-test before
you trust a script in a new environment.

## Pitfalls

- Free-form debate among personas causes confirmation bias. Enforce the stage order instead.
- LLM logic induction collapses under noise. An AAAI 2025 test dropped GPT-4o F1 from 0.75 to 0.22
  when noise rose from 0.1 to 0.3. Use the symbolic check for any induced rule.
- Retrospective "pretend it is 2007" tests leak. IJCAI 2026 showed that reasoning models hide
  post-cutoff facts and rationalize them after the fact. Score live milestones only.
- A reliable source is not a certain claim. Keep the two grades apart.
- A deletion hides a retraction. Supersede the edge instead.
- A citation without a tool receipt can be fabricated. Carry the HMAC receipt.

## Verification

1. Run all four scripts with `--self-test`.
2. Check that every hypothesis row has `H_null` and `H_deception`.
3. Check that every law has three falsifiers with recorded outcomes.
4. Check that the dossier separates observation from inference.