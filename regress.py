"""Turn production agent failures into regression test cases.

1. Cluster failing traces by a failure signature (which tool failed + normalised error).
2. Keep one representative input per cluster as a regression case, with the check that
   would have caught it.
3. Run the suite against a baseline and a candidate agent and report fixed / still failing /
   newly broken, so a prompt or model change can't quietly reintroduce an old failure."""
import re
from collections import defaultdict


def normalise(err):
    err = re.sub(r"\b\d+(\.\d+)?\b", "<n>", err)
    err = re.sub(r"'[^']*'|\"[^\"]*\"", "<s>", err)
    return err.lower().strip()


def signature(trace):
    for step in trace["steps"]:
        if step.get("error"):
            return f"{step['tool']}: {normalise(step['error'])}"
    if trace.get("judge") == "fail":
        return f"output: {trace.get('judge_reason', 'judged wrong')}"
    return None


def cluster(traces):
    groups = defaultdict(list)
    for t in traces:
        sig = signature(t)
        if sig:
            groups[sig].append(t)
    return dict(sorted(groups.items(), key=lambda kv: -len(kv[1])))


def to_cases(groups):
    cases = []
    for i, (sig, ts) in enumerate(groups.items(), 1):
        rep = min(ts, key=lambda t: len(t["input"]))  # shortest input reproduces most clearly
        tool = sig.split(":")[0]
        cases.append({"id": f"REG-{i:03d}", "signature": sig, "occurrences": len(ts), "input": rep["input"],
                      "expect": rep.get("expected") or {"no_error_in": tool}})
    return cases


def passes(case, run):
    exp = case["expect"]
    if "no_error_in" in exp:
        return not any(s.get("error") for s in run["steps"] if s["tool"] == exp["no_error_in"])
    if "contains" in exp:
        return exp["contains"].lower() in run["output"].lower()
    return True


def compare(cases, baseline, candidate):
    out = []
    for c in cases:
        b, k = passes(c, baseline(c["input"])), passes(c, candidate(c["input"]))
        status = "fixed" if (not b and k) else "still failing" if (not b and not k) else "NEWLY BROKEN" if (b and not k) else "passing"
        out.append((c["id"], c["signature"], status))
    return out
