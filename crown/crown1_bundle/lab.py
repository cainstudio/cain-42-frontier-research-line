"""CROWN-1 causal lab: does selecting improvers by descendant productivity
(HGM-style clade metaproductivity) make an improver lineage compound better
than selecting by its own score, at a matched evaluation budget?

Arms (same start, same dev/sealed tasks, same per-generation dev budget for A/B):
  A own-score : 12 children x 6 dev tasks, keep best mean.
  B clade     : 4 children x 6 dev tasks + 2 grandchildren each x 6 dev tasks,
                keep child with best clade mean (child + grandchildren).
  C random    : one random child, no dev evaluation.
  D frozen    : base genome.
The selector never sees sealed tasks. Sealed evaluation is done here, by the lab.
"""
import json, sys, statistics
from multiprocessing import Pool
from cain.crown_lab.domain import (BASE_GENOME, make_task, run_improver, mutate_genome, rng_for)

GENS = 6
LINEAGES = 6
DEV_N = 6
SEALED_N = 12


def score(genome, salt, split, gen, n, seed_tag):
    return sum(run_improver(genome, make_task(salt, split, gen, i), f"{seed_tag}-{i}") for i in range(n)) / n


def dev(genome, salt, gen):
    return score(genome, salt, "dev", gen, DEV_N, f"{salt}-dev")


def sealed(genome, salt, gen):
    return score(genome, salt, "sealed", gen, SEALED_N, f"{salt}-sealed")


def lineage(args):
    salt, lin = args
    parents = {a: dict(BASE_GENOME) for a in "ABC"}
    rows = []
    dev_runs = {"A": 0, "B": 0, "C": 0, "D": 0}
    for g in range(1, GENS + 1):
        # A
        r = rng_for(salt, lin, "A", g)
        kids = [mutate_genome(parents["A"], r) for _ in range(12)]
        ks = [dev(k, salt, g) for k in kids]
        dev_runs["A"] += 12 * DEV_N
        parents["A"] = kids[max(range(12), key=lambda i: ks[i])]
        # B
        r = rng_for(salt, lin, "B", g)
        kids = [mutate_genome(parents["B"], r) for _ in range(4)]
        clade = []
        for k in kids:
            vals = [dev(k, salt, g)] + [dev(mutate_genome(k, r), salt, g) for _ in range(2)]
            clade.append(sum(vals) / 3)
        dev_runs["B"] += 12 * DEV_N
        parents["B"] = kids[max(range(4), key=lambda i: clade[i])]
        # C
        r = rng_for(salt, lin, "C", g)
        parents["C"] = mutate_genome(parents["C"], r)
        row = {"salt": salt, "lineage": lin, "gen": g,
               "sealed": {a: sealed(parents[a], salt, g) for a in "ABC"},
               "genome": {a: parents[a] for a in "ABC"}}
        row["sealed"]["D"] = sealed(BASE_GENOME, salt, g)
        rows.append(row)
    ret = {a: sealed(parents[a], salt, 1) for a in "ABC"}
    ret["D"] = sealed(BASE_GENOME, salt, 1)
    return {"salt": salt, "lineage": lin, "rows": rows, "retention_gen1": ret, "dev_runs": dev_runs}


def main(salts, out):
    units = [(s, l) for s in salts for l in range(LINEAGES)]
    with Pool(min(7, len(units))) as p:
        res = p.map(lineage, units)
    json.dump({"schema": "cain42.crown1.rows.v1", "salts_labels": salts, "lineages": res}, open(out, "w"))


if __name__ == "__main__":
    main(sys.argv[1].split(","), sys.argv[2])
