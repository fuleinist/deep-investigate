# Philosopher Layer: Causality and Falsification

Load this reference in stage 3.

## 1. Abduction

Propose the smallest latent mechanism that explains the anomalous cluster.

1. Write the anomaly as a fact set.
2. Propose at least two candidate mechanisms. One candidate must be `H_null`.
3. State what each mechanism predicts beyond the observed facts.
4. Prefer the mechanism with the fewest free parameters.
5. Name the observation that would break each mechanism.

Abduction proposes. It never decides. The falsifier stage decides.

## 2. Causal DAG audit (Pearl SCM)

For each proposed mechanism:

1. List the nodes. Name each variable or event.
2. Draw the directed edges. An edge claims a direct causal effect.
3. Mark each confounder `Z`. A confounder drives both the cause and the effect.
4. Mark each collider. Conditioning on a collider creates a false association.
5. Write the counterfactual test. Use the form `P(Y_x=0 | X=1, Y=1)`.
6. Test the d-separation claims on the data, or on the observed cases.
7. Record the test result with the script and the data hash.

Run the PC, GES, or NOTEARS test on a quantitative table when one exists. The LLM proposes the
semantic prior. Python tests the conditional independence.

## 3. Law induction (AutoSchemaKG plus HtT)

Induce a rule only when the graph supports it.

1. Extract candidate links across domains.
2. Write each rule in the Hypotheses-to-Theories form: `IF condition THEN outcome`.
3. Measure coverage `k`: the share of cases where the rule applies.
4. Measure confidence `p`: the share of applied cases where the rule holds.
5. Keep the rule only when `k` and `p` both exceed the stated threshold.
6. Record the threshold in the dossier.
7. Replay each source that produced the rule. Drop the rule when a replay fails.

A rule with high confidence and low coverage is a curiosity. A rule with low confidence and high
coverage is noise.

## 4. Falsifier design

Every law needs three high-risk falsifiers. High risk means that a true search could end the law.

1. Falsifier 1: a targeted search that would find a counterexample.
2. Falsifier 2: a quantitative test on a dataset that would show the wrong sign or the wrong size.
3. Falsifier 3: a boundary test at the edge of the claimed scope.

Write each falsifier before you run it. Record the query, the expected refuting result, and the
outcome. A falsifier with no expected refuting result is not a falsifier.

Consider sequential e-value tests when the evidence arrives as a stream. Stop the test when the
e-value crosses the threshold.

## 5. Noise test

LLM logic induction is fragile under noise. An AAAI 2025 benchmark on logic-theory induction against
the solver Popper gave these results on the RDG category:

| Model | Noise 0.1 | Noise 0.3 |
|---|---|---|
| GPT-4o | F1 0.75 | F1 0.22 |
| Mixtral-8x7B | reported | 0.00 |
| GPT-3.5-Turbo | reported | 0.00, with ungrounded predicates |

Use the symbolic solver for any induced rule. Do not accept a rule from the language model alone.

## 6. Premortem (five years forward)

1. Assume the law is wrong.
2. Write the most plausible failure story.
3. Name the earliest observable sign of that failure.
4. Add the sign to the indicator watchlist.
5. Repeat the premortem with a competitor as the true mechanism.

The premortem blocks degeneration-of-thought and sycophancy. Run it before you publish any law.

## 7. Counter-argument discipline

1. State the strongest argument against your verdict.
2. Answer it with evidence, or concede the point.
3. Name one source that disagrees, and quote it.
4. Mark the residual uncertainty in the confidence statement.
5. Never let a persona argue for its own earlier conclusion. Assign the falsifier role to a fresh
   pass.