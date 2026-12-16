import json
from regress import normalise, cluster, to_cases, compare
T = json.load(open("data/traces.json"))

def test_normalise_merges_numbers_and_strings():
    assert normalise("amount 49.99 exceeds captured 0") == normalise("amount 120 exceeds captured 0")
    assert normalise("invalid id '77'") == normalise("invalid id '12'")

def test_cluster_counts():
    g = cluster(T)
    assert list(g.values())[0][0]["input"].count("refund") == 1 and len(list(g.values())[0]) == 3
    assert len(g) == 3  # successful trace 7 is not a cluster

def test_representative_is_shortest():
    assert to_cases(cluster(T))[0]["input"] == "refund 5521"

def test_newly_broken_detected():
    cases = [{"id": "R1", "signature": "x", "input": "i", "expect": {"contains": "ok"}}]
    res = compare(cases, lambda i: {"steps": [], "output": "ok"}, lambda i: {"steps": [], "output": "no"})
    assert res[0][2] == "NEWLY BROKEN"
