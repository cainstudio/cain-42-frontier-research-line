"""CROWN-1 analysis: apply the frozen preregistered hypotheses to the raw rows."""
import json, math, statistics as st, sys

T975_DF11 = 2.201


def ci(xs):
    m = st.mean(xs)
    s = st.stdev(xs) if len(xs) > 1 else 0.0
    h = T975_DF11 * s / math.sqrt(len(xs)) if len(xs) == 12 else 2.0 * s / math.sqrt(len(xs))
    return {"mean": round(m, 5), "lo": round(m - h, 5), "hi": round(m + h, 5), "n": len(xs)}


def slope(ys):
    xs = list(range(1, len(ys) + 1))
    mx, my = st.mean(xs), st.mean(ys)
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)


def analyze(d):
    L = d["lineages"]
    late = lambda lin, a: st.mean(r["sealed"][a] for r in lin["rows"] if r["gen"] >= 3)
    diff = lambda a, b: [late(l, a) - late(l, b) for l in L]
    by_salt = lambda a, b: {s: round(st.mean(late(l, a) - late(l, b) for l in L if l["salt"] == s), 5)
                            for s in sorted({l["salt"] for l in L})}
    h1 = ci(diff("B", "A")); h1s = by_salt("B", "A")
    sl = [slope([r["sealed"]["B"] - r["sealed"]["D"] for r in l["rows"]]) -
          slope([r["sealed"]["A"] - r["sealed"]["D"] for r in l["rows"]]) for l in L]
    h2 = ci(sl)
    h3 = ci(diff("B", "C")); h4 = ci(diff("A", "D")); h4s = by_salt("A", "D")
    ret_b = st.mean(l["retention_gen1"]["B"] for l in L); ret_d = st.mean(l["retention_gen1"]["D"] for l in L)
    curves = {a: [round(st.mean(l["rows"][g]["sealed"][a] for l in L), 4) for g in range(len(L[0]["rows"]))] for a in "ABCD"}
    H = {
        "H1_primary": {"B_minus_A_gens3_6": h1, "by_salt": h1s,
                       "verdict": "SUPPORTED" if h1["lo"] > 0 and all(v > 0 for v in h1s.values()) else "NOT_SUPPORTED"},
        "H2_compounding": {"slope_diff": h2, "verdict": "SUPPORTED" if h2["lo"] > 0 else "NOT_SUPPORTED"},
        "H3_B_vs_random": {"B_minus_C": h3, "verdict": "SUPPORTED" if h3["lo"] > 0 else "NOT_SUPPORTED"},
        "H4_first_order": {"A_minus_D": h4, "by_salt": h4s, "verdict": "SUPPORTED" if h4["lo"] > 0 else "NOT_SUPPORTED"},
        "H5_retention": {"B_gen6_on_gen1": round(ret_b, 4), "D_on_gen1": round(ret_d, 4),
                         "verdict": "SUPPORTED" if ret_b >= ret_d - 0.02 else "NOT_SUPPORTED"},
    }
    H["kill_clause"] = "TRIGGERED: clade selection adds nothing over random" if H["H3_B_vs_random"]["verdict"] != "SUPPORTED" else "not triggered"
    n_sup = sum(1 for k, v in H.items() if isinstance(v, dict) and v["verdict"] == "SUPPORTED")
    verdict = "CLADE_SELECTION_COMPOUNDS" if H["H1_primary"]["verdict"] == "SUPPORTED" and H["H2_compounding"]["verdict"] == "SUPPORTED" else \
              ("NOT_SUPPORTED" if H["H1_primary"]["verdict"] != "SUPPORTED" else "PARTIAL")
    return {"schema": "cain42.crown1.report.v1", "hypotheses": H, "supported": n_sup, "of": 5,
            "verdict": verdict, "curves_mean_sealed": curves,
            "retention_means": {a: round(st.mean(l["retention_gen1"][a] for l in L), 4) for a in "ABCD"},
            "dev_runs_per_lineage": L[0]["dev_runs"], "lineages": len(L),
            "status": "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"}


if __name__ == "__main__":
    rep = analyze(json.load(open(sys.argv[1])))
    json.dump(rep, open(sys.argv[2], "w"), indent=1)
    print(json.dumps({k: rep[k] for k in ("verdict", "supported", "curves_mean_sealed")}, indent=1))
    for k, v in rep["hypotheses"].items():
        print(k, v if isinstance(v, str) else v["verdict"])
