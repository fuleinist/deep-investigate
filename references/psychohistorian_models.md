# Psychohistorian Layer: Macro-Laws and Foresight

Load this reference in stage 4.

## 1. Structural-demographic theory (Turchin)

Model a polity, a company, or an industry with three nonlinear compartments.

| Symbol | Pressure | Measures |
|---|---|---|
| MMP | Mass mobilization potential | Wage stagnation, youth surplus, cost of living, popular grievance |
| EMP | Elite overproduction | Aspirants per elite position, credential inflation, intraelite competition |
| SFD | State fiscal distress | Debt service, revenue shortfall, military or benefit burden |

The systemic stress indicator is multiplicative:

```
PSI = MMP x EMP x SFD
```

Measure each pressure on a 0 to 1 scale. A zero in one compartment holds the product near zero. That
result is a real finding: one binding constraint can suppress the stress.

1. Score each compartment with named evidence.
2. Multiply the scores. Report the product and the three inputs.
3. Run the sensitivity test. Vary each input by 0.1 and report the change in PSI.
4. Name the trend direction for each input over the horizon.
5. State the falsifier. Which observable would show that the mechanism is wrong?

## 2. System traps and leverage points (Meadows)

Diagnose the archetype before you propose an intervention. Common archetypes: escalation, success to
the successful, tragedy of the commons, fixes that fail, shifting the burden.

Rank an intervention by leverage:

1. Numbers and parameters: weakest.
2. Buffer sizes and stock-and-flow structure.
3. Delays.
4. Balancing loops.
5. Reinforcing loops.
6. Information flows.
7. Rules, incentives, and penalties.
8. Goals.
9. Paradigms and assumptions: strongest.

Prefer a leverage point at level 5 or above. A parameter change rarely survives the structure.

## 3. Structure-mapping (Gentner)

Match mechanisms, not names.

1. Strip entity names from the source analogue and the target case.
2. Write each as a relational graph: nodes are roles, edges are relations.
3. Map the relations. Keep the higher-order relations, not the surface attributes.
4. Score the map by systematicity. A connected system of relations beats an isolated match.
5. Name the disanalogies. State where the map breaks.
6. Reject the analogue when a first-order relation fails.

A claimed historical analogue with no relational map is a rhetorical device, not evidence.

## 4. Morphological analysis (Zwicky box plus CCA)

1. List the dimensions of the future state.
2. List the plausible options for each dimension.
3. Build the cross-product. Name the count in the dossier.
4. Score each option pair for compatibility.
5. Prune a scenario when any pair is incompatible.
6. Rank the surviving scenarios by plausibility, and keep the reasoning.

Run `scripts/morphological_cca.py prune` with a compatibility matrix. Do not prune by intuition.

## 5. Outside view first (Tetlock)

1. Name the reference class. Examples: coups in rentier states, product recalls in this sector.
2. Take the base rate for the class.
3. Adjust from the inside view. Keep the adjustment small.
4. Record both numbers. Reviewers check the anchor.
5. Reconcile clustered forecasts with the traces, not with the averages.

## 6. Forecast reconciliation

1. Group the forecasts by outcome cluster.
2. Keep the reasoning trace for each forecast.
3. Weight a forecast by the quality of its trace, not by the confidence of its author.
4. Pool the clusters.
5. Normalize the pooled values so they sum to one.
6. Report the Brier score once outcomes arrive.

The reported benchmark: joint reconciliation of clustered forecasts with explicit traces cut Brier
error by 9.32 percent and logical violations by 82.52 percent.

## 7. Evaluation rules

1. Score live post-cutoff milestones only. Use Brier scores and calibration curves.
2. Never stage a retrospective ignorance test. IJCAI 2026 showed that simulated ignorance leaks, and
   that reasoning-optimized models leak most.
3. Mask proper nouns, dates, and tickers in a historical holdout. Audit the mask with a look-ahead
   propensity score.
4. Isolate a private corpus from public browsing. Prevent prompt-injection exfiltration.
5. Publish the scoring rule before the outcome arrives.

## 8. Scenario output

For each scenario, write:

1. The label and the probability.
2. The structural inputs and the PSI value.
3. The historical analogue, with the relational map.
4. The milestone that supports the scenario, and the milestone that refutes it.
5. The date by which the milestone resolves.