"""Standalone CROWN-1 verifier (stdlib only, plus the published domain/analyze modules).

Checks: code hashes match the preregistration; revealed salts match the commitments;
the report equals a fresh re-analysis of the raw rows; and a deterministic sample of
sealed scores re-executes to the recorded value. Exit 0 only if every check passes.
Usage: python3 verify_crown1_offline.py <bundle_dir>
"""
import hashlib, json, os, sys

bd = sys.argv[1]
sys.path.insert(0, bd)
import domain, analyze  # noqa: E402  (copies shipped in the bundle)

fails = []
ok = lambda c, m: None if c else fails.append(m)
j = lambda n: json.load(open(os.path.join(bd, n)))
P = sys.argv[2] if len(sys.argv) > 2 else "CROWN1"
pre, rows, rep, salts = j(f"{P}_PREREGISTRATION.json"), j(f"{P}_ROWS.json"), j(f"{P}_REPORT.json"), j(f"{P}_SALTS_REVEALED.json")
LABF = [k for k in pre["code_sha256"] if "/lab" in k][0]
h = lambda p: hashlib.sha256(open(os.path.join(bd, p), "rb").read()).hexdigest()
ok(h("domain.py") == pre["code_sha256"]["cain/crown_lab/domain.py"], "domain.py hash differs from prereg")
ok(h(os.path.basename(LABF)) == pre["code_sha256"][LABF], "lab file hash differs from prereg")
ok([hashlib.sha256(s.encode()).hexdigest() for s in salts] == pre["salt_commitments"], "salt commitments")
ok(sorted({l["salt"] for l in rows["lineages"]}) == sorted(salts), "rows use committed salts")
re = analyze.analyze(rows)
ok(re["hypotheses"] == rep["hypotheses"] and re["verdict"] == rep["verdict"], "report != re-analysis")
# re-execute a sample of sealed scores (gen 1 and gen 6, arm D and arm A, first lineage of each salt)
import types  # map the package path lab.py imports onto the shipped copy
for name in ("cain", "cain.crown_lab"):
    sys.modules.setdefault(name, types.ModuleType(name))
sys.modules["cain.crown_lab.domain"] = domain
import importlib; lab = importlib.import_module(os.path.basename(LABF)[:-3])  # noqa: E402
n = 0
for s in salts:
    lin = [l for l in rows["lineages"] if l["salt"] == s][0]
    for g in (1, len(lin["rows"])):
        r = lin["rows"][g - 1]
        for a in ("A", "D"):
            gen = r["genome"][a] if a != "D" else domain.BASE_GENOME
            v = lab.sealed(gen, s, g)
            ok(abs(v - r["sealed"][a]) < 1e-12, f"re-exec mismatch {s[:6]} g{g} {a}")
            n += 1
print(json.dumps({"reexecuted_scores": n, "failures": fails, "verdict": rep["verdict"]}, indent=1))
sys.exit(1 if fails else 0)
