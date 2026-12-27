<p align="center"><a href="README.md">English</a> · <a href="README.zh-CN.md">简体中文</a> · <a href="README.ja.md">日本語</a></p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/brand/banner.svg">
    <img src="assets/brand/banner.svg" alt="deep-investigate: evidence-graded investigations for AI agents" width="880">
  </picture>
</p>

<h1 align="center">deep-investigate</h1>

<p align="center">
  <img src="assets/brand/logo-8bit.png" alt="deep-investigate 8-bit logo: Sherlock Holmes striking Detective Conan's pointing pose" width="200">
</p>

<p align="center">
  <a href="LICENSE"><img alt="License: Apache 2.0" src="https://img.shields.io/badge/license-Apache--2.0-C9A227.svg"></a>
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-1B2A38.svg">
  <img alt="Agent Skills" src="https://img.shields.io/badge/format-agent%20skills-1B2A38.svg">
  <img alt="No network calls" src="https://img.shields.io/badge/scripts-no%20network%20calls-2F7D5B.svg">
</p>

<p align="center"><em>An Agent Skill that turns a research prompt into an auditable investigation dossier.</em></p>

---

## What it does

A normal research prompt mixes retrieval, recall, and theory in one pass. This skill separates them.
It runs five stages with a mandatory exit gate at each one. Every claim carries a grade, every
hypothesis carries an inconsistency score, and every induced law carries three falsifiers.

The skill ships as plain Markdown plus four deterministic Python scripts. The scripts need only the
standard library, and they make no network calls.

## Why it exists

Free-form investigation fails in three known ways.

1. **Retrieval blends with theory.** An agent summarizes a search result, then treats its own
   inference as evidence. The dossier format forces the two apart.
2. **Logic induction collapses under noise.** In a 2025 benchmark on logic-theory induction, GPT-4o
   dropped from F1 0.75 to 0.22 when task noise rose from 0.1 to 0.3. Two other models fell to 0.00
   and produced ungrounded predicates. The skill therefore tests every induced rule with a
   symbolic step.
3. **Confirmation bias hides in the scoring.** A clue that fits five hypotheses separates none of
   them. The skill ranks hypotheses by inconsistency, never by supporting evidence.

## Install

Copy the directory into the skills root of your agent harness. Keep the directory name.

```bash
git clone https://github.com/fuleinist/deep-investigate.git
cp -r deep-investigate ~/.config/agent-skills/deep-investigate
```

Known roots:

- **Hermes Agent**: `~/.config/hermes/skills/` or the profile `skills/` directory
- **OpenClaw**: `~/.openclaw/skills/`
- **Claude Code**: `~/.claude/skills/`
- **Cross-agent**: `~/.agents/skills/`

Most harnesses read `SKILL.md` frontmatter and load the body on trigger. The folder name must match
the `name` field.

Test the install before you trust it:

```bash
for f in scripts/*.py; do python "$f" --self-test; done
```

Each script prints one line and exits non-zero on a failed assertion.

## Quick start

The skill is a procedure for the model. The scripts are the deterministic parts. You can run them
alone.

```bash
# 1. Check a timeline for a contradiction
python scripts/temporal_check.py check examples/timeline_bad.json

# 2. Score an ACH matrix by inconsistency
python scripts/ach_and_falsify.py ach examples/ach.json

# 3. Audit three falsifiers per law
python scripts/ach_and_falsify.py falsify examples/laws.json

# 4. Keep a rule only above the coverage and confidence floor
python scripts/ach_and_falsify.py coverage examples/coverage.json

# 5. Prune a Zwicky box by pairwise consistency
python scripts/morphological_cca.py prune examples/box.json

# 6. Reconcile clustered forecasts by trace quality
python scripts/morphological_cca.py reconcile examples/forecasts.json

# 7. Write evidence to a bi-temporal ledger, then export PROV-O
python scripts/bitemporal_graph.py add --db graph.db --subj "Company A" --pred funds \
  --obj "Company B" --t-valid 2024-01-01 --admiralty B2 --pramana sabda --receipt h1
python scripts/bitemporal_graph.py export --db graph.db --out lineage.jsonld
```

Ask the model to run the five stages with a brief like this:

```text
Use the deep-investigate skill at the Forensic depth profile.
Question: why did metric X move in 2026?
Stop at exit gate 1 for my sign-off on the scope charter and the assumptions register.
```

## The five stages

| Stage | Lens | You do | Exit gate |
|---|---|---|---|
| 1. Scope | Supervisor | Write the focal question, the rival hypotheses, and the assumptions register | Scope charter approved, no high-impact premise unexamined |
| 2. Acquire | Detective | Grade each claim, write the bi-temporal ledger, audit the interval algebra, run one absence query | No open contradiction, one verified absence |
| 3. Induce | Philosopher | Draft the causal DAG, induce laws, emit three falsifiers per law, run the premortem | Three falsifiers pass, concern score below 0.75 |
| 4. Project | Psychohistorian | Score structural pressures, map analogues, prune scenarios, anchor on base rates | No cross-cluster conflict, a base rate per probability |
| 5. Publish | Supervisor | Render the dossier, export lineage, attach the watchlist | Every assertion cited, Brier log started |

Stage 1 always includes `H_null` (no effect) and `H_deception` (a cover story). A matrix without
both is incomplete.

## Depth profiles

Pick the profile before retrieval starts, and confirm it with the user.

| Profile | Queries | Tokens | Cost | Guardrails |
|---|---|---|---|---|
| Triage | 25–40 | ~120k in / 25k out | $0.40–0.90 | One-pass assumptions audit, basic grading, timeline audit, 3 hypotheses |
| Forensic | ~80 | ~250k in / 60k out | $1–3 | Full ledger, interval solver, provenance tags, causal DAG, falsifiers, premortem |
| Cliodynamic | ~160 | ~900k in / 80k out | $3–7 | Multi-branch recursion, ontology induction, structural model, scenario pruning |

The cost figures come from the design report that this skill implements. Treat them as planning
estimates, not as quotes.

## Grading model

Two independent axes, always written as a pair such as `B2`.

**Source reliability**: `A` completely reliable, `B` usually reliable, `C` fairly reliable,
`D` not usually reliable, `E` unreliable, `F` cannot be judged.

**Information credibility**: `1` confirmed, `2` probably true, `3` possibly true, `4` doubtfully
true, `5` improbable, `6` cannot be judged.

The split matters. A reliable outlet can still carry an uncorroborated rumor, and `B4` says more
than a single score ever could.

Each claim also carries one provenance tag:

- `pratyaksa`: a signed tool call returned the value
- `sabda`: a named source states the claim
- `anumana`: the agent derived the claim from two or more grounded claims
- `abhava`: a targeted query confirmed that the expected record does not exist

See [references/detective_sats.md](references/detective_sats.md) for the full rubric.

## Concern accumulator

The supervisor updates a leaky integrator after every step, so a broken assumption stops the run.

```text
c(t+1) = (1 - lambda) * c(t) + lambda * e(t)
```

| Event | `e(t)` |
|---|---|
| Consistent clue | 0.10 |
| Anomaly | 0.65 |
| Direct refutation | 0.95 |

States at `lambda = 0.35`:

- **Below 0.45 — NOMINAL**: continue the current branch
- **0.45 to 0.74 — CONCERN**: re-audit assumptions, widen the search
- **0.75 and above — BREACH**: stop the run, report the broken assumption

```bash
python scripts/temporal_check.py --concern 0.10 0.65 0.10 0.95 --lambda 0.35
```

## Scripts

| Script | Purpose | Input | Output |
|---|---|---|---|
| `temporal_check.py` | Allen interval algebra with path consistency, plus the concern trace | JSON timeline and constraints | Consistent or inconsistent, with the contradicted pairs |
| `ach_and_falsify.py` | ACH scoring, falsifier audit, law coverage test | JSON matrix, laws, or rules | Ranked table and exit code |
| `bitemporal_graph.py` | SQLite evidence ledger with supersede, plus PROV-O export | CLI flags | Rows, `lineage.jsonld` |
| `morphological_cca.py` | Zwicky box pruning and forecast reconciliation | JSON box or clusters | Surviving scenarios, normalised probabilities |

Design rules for the scripts:

- Deterministic output, standard library only
- No network access, so a dossier can be replayed offline
- `--self-test` on every script, with assertions drawn from the published algebra and from known
  failure cases
- Exit codes that a shell can test

## Output

The model renders [assets/dossier_template.md](assets/dossier_template.md). A complete dossier has
these sections:

1. Executive verdict with a confidence statement
2. Direct observation (`pratyaksa`), separate from inference
3. External testimony (`sabda`)
4. Diagnostic absence (`abhava`)
5. Bi-temporal timeline, with superseded rows kept
6. ACH matrix and the eliminated hypotheses
7. Causal model with induced laws and falsifiers
8. Scenarios with base rates and structural pressures
9. Future indicator watchlist
10. Lineage, limits, and known gaps

## Example run

A public demo dossier covers the gold price and the US and global economy. Open
[examples/gold-price-report.html](examples/gold-price-report.html) in a browser. It is one file with
inline CSS and inline SVG, and it loads nothing from the network.

![Report header](assets/screens/report-top.jpg)

The run produced 16 graded evidence items, an ACH matrix with five hypotheses, two surviving laws,
and four scenarios. The report records the price fall from 5,405.00 USD on 29 January 2026 to
3,634.50 USD on 27 November 2026, which is 32.8 percent. It also records the law that failed its own
falsifier, and the 13 numbers it could not source.

| Concern trace | ACH matrix |
|---|---|
| ![Concern trace](assets/screens/report-concern.jpg) | ![ACH matrix](assets/screens/report-ach.jpg) |

![Scenarios](assets/screens/report-scenarios.jpg)

A different agent harness produced the demo, not this repository's author. Treat it as a format
sample, not as financial advice.

## Brand marks

| Mark | File | Use |
|---|---|---|
| Sherlock Holmes in the Detective Conan point | `assets/brand/logo-8bit.png` | Header logo |
| Chibi detective with a magnifier | `assets/brand/mascot-krea2.png` | Alternate mascot |

Both marks are 512 x 512 PNG files. Each mark has a transparent background. Agnes Image 2.5
Flash generated the header logo. Krea 2 Turbo generated the mascot.

## Repository layout

```text
deep-investigate/
├── SKILL.md                      entry point, five stages, exit gates
├── references/
│   ├── detective_sats.md         grading, provenance tags, ACH rules
│   ├── philosopher_methods.md    abduction, causal DAG audit, falsifiers
│   └── psychohistorian_models.md structural pressures, analogues, base rates
├── scripts/                      four deterministic tools
├── assets/
│   ├── dossier_template.md       output skeleton
│   ├── brand/                    logos, pixel marks, and banner
│   └── screens/                  screenshots of the demo dossier
├── examples/                     sample inputs and one full report
└── LICENSE
```

## Limits

- The skill does not fetch sources. The harness supplies search and fetch tools, and the model grades
  what they return.
- The scripts audit structure and algebra. They cannot tell you whether a source told the truth.
- The interval solver works on qualitative relations. Give it timestamps only when you trust them.
- The cost and token figures come from one design report. Measure your own runs.
- Cliodynamic mode is the least tested profile. Use it for forecasts, and score the result later.

## Roadmap

- Phase 2: Graphiti or SQLite bi-temporal backend as a shared blackboard, HMAC tool receipts,
  durable checkpoints
- Phase 3: PC and NOTEARS causal discovery on quantitative tables, rule consolidation with source
  replay, live Brier tracking

## Provenance

The method draws on Heuer's ACH and Key Assumptions Audit, NATO STANAG 2511 dual grading, Nyaya
pramana provenance tags, Pearl's causal graphs, Popper's falsificationism, Turchin's
structural-demographic theory, Meadows' system archetypes, Gentner's structure-mapping, Zwicky's
morphological analysis, and Tetlock's superforecasting.

## License

Apache 2.0. See [LICENSE](LICENSE).