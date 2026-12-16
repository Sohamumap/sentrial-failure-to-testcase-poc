import json
from regress import cluster, to_cases, compare
traces = json.load(open("data/traces.json"))
cases = to_cases(cluster(traces))
print(f"{len(traces)} traces -> {len(cases)} regression cases")
for c in cases:
    print(f"  {c['id']} x{c['occurrences']}  {c['signature']}  input={c['input']!r}")

def baseline(inp):  # current agent: order lookups were fixed last month; refund bug and stale policy remain
    if "refund" in inp:
        return {"steps": [{"tool": "payments.refund", "error": "amount exceeds captured 0"}], "output": ""}
    if "order" in inp:
        return {"steps": [{"tool": "orders.get"}], "output": "Shipped"}
    return {"steps": [], "output": "Returns accepted within 60 days"}

def candidate(inp):  # new prompt: fixes refunds and policy, but brings the old order-lookup bug back
    if "refund" in inp:
        return {"steps": [{"tool": "orders.get"}, {"tool": "payments.refund"}], "output": "Refunded"}
    if "order" in inp:
        return {"steps": [{"tool": "orders.get", "error": "invalid id"}], "output": ""}
    return {"steps": [], "output": "Returns accepted within 30 days"}

print("\nBaseline vs candidate:")
for cid, sig, status in compare(cases, baseline, candidate):
    print(f"  {cid} {status:14} {sig}")
