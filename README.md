# Production agent failures to regression test cases

**An independent proof of concept for Sentrial, built by Soham Umap ([Narrator Systems](https://narrator.systems)).**

> I am not affiliated with Sentrial. I read your public site and launch post, worked out a problem I think you are likely to face as you grow, and built a small working answer to it. Everything here runs on made-up sample data. Nothing comes from your systems.

## What I understand you do

Sentrial helps teams monitor AI agents in production, find where they fail, and fix those failures.

## The problem I think you face

Teams see the same agent failure dozens of times in production, fix it with a prompt change, and then break it again three releases later because nothing in CI remembered it. Raw traces are too many and too noisy to turn into tests by hand: the same bug shows up with different order numbers and amounts, so it looks like fifty separate issues.

## What this proof of concept does

- Builds a failure signature for each trace from the first failing tool and its error, with numbers and quoted values normalised, or from an LLM-judge verdict.
- Clusters traces by signature so fifty occurrences become one issue with a count.
- Keeps the shortest input in each cluster as a regression case, with the check that would have caught it.
- Runs every case against a baseline and a candidate agent and labels each fixed, still failing, passing or newly broken.

## How it works

```mermaid
flowchart TD
    P[Production traces] --> S[Failure signature: tool + normalised error or judge verdict]
    S --> C[Cluster by signature, count occurrences]
    C --> R[Pick shortest input per cluster]
    R --> T[Regression case with expected check]
    T --> B[Run on baseline agent]
    T --> N[Run on candidate agent]
    B --> D{Compare}
    N --> D
    D --> F[fixed / still failing / passing / NEWLY BROKEN]
    F --> G{Anything newly broken?}
    G -->|yes| X[Block the release]
    G -->|no| OK[Ship]
```

## Architecture

```mermaid
flowchart LR
    AG[Agent in production] --> TR[(Trace store)]
    TR --> RG[regress.cluster + to_cases]
    RG --> SUITE[(Regression suite)]
    SUITE --> CI[CI: regress.compare]
    CAND[Candidate prompt/model] --> CI
    CI --> GATE[Release gate]
```

## Run it

Needs Python 3.10 or newer. No other packages are needed except `pytest` for the tests.

```bash
python3 demo.py          # runs the end-to-end demo on the sample data
python3 -m pytest -q     # runs the tests (4 passed)
```

## Demo output

```text
7 traces -> 3 regression cases
  REG-001 x3  payments.refund: amount <n> exceeds captured <n>  input='refund 5521'
  REG-002 x2  orders.get: invalid id <s>  input='track order 12'
  REG-003 x1  output: wrong policy fact  input='what is your return window'

Baseline vs candidate:
  REG-001 fixed          payments.refund: amount <n> exceeds captured <n>
  REG-002 still failing  orders.get: invalid id <s>
  REG-003 fixed          output: wrong policy fact
```

## What's in the repo

| File | What it does |
|---|---|
| `regress.py` | Signatures, clustering, case generation and comparison |
| `data/traces.json` | Seven mock production traces |
| `demo.py` | Builds the suite and compares two mock agents |
| `tests/` | Tests for normalising, clustering and regression detection |

## What I inferred, and the limits

I inferred this from Sentrial's public description of production monitoring for AI agents. I don't know your trace format or how you judge outputs; the judge verdict is taken as given, and the two agents in the demo are stubs.

This is a starting point, sized to show the approach in an afternoon's read, not a finished product. In a real engagement I would build it against your actual stack, data and edge cases.

## Work with me

I'm Soham Umap, founder of [Narrator Systems](https://narrator.systems). I build practical AI agents and automation, and I'd be glad to take this further with your team, whether that means hardening this idea, building something adjacent, or a written review of where your product could improve.

- Website: [narrator.systems](https://narrator.systems)
- GitHub: [@Sohamumap](https://github.com/Sohamumap)
