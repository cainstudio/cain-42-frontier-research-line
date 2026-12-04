"""CROWN-1 domain: deceptive trap tasks with hidden linkage, and a GA 'improver'.

A task = m concatenated deceptive traps of size k, bits permuted by a hidden
random permutation (linkage unknown to the solver). Optimum is known (score 1.0).
An improver = a genome configuring a search procedure; it is scored by the
fraction of traps fully solved within a fixed evaluation budget.
Difficulty grows with generation so the object level does not hit a ceiling
(the measured CAIN bottleneck #1).
"""
import hashlib, random

GENES = {
    "pop": [8, 12, 16, 24, 32, 48, 64],
    "mut": [0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0],          # x 1/L
    "xp": [0.0, 0.3, 0.6, 0.8, 0.95],
    "xt": ["uniform", "one", "two"],
    "tour": [2, 3, 4, 6],
    "elite": [0, 1, 2, 4],
    "stall": [0, 150, 300, 600],                            # 0 = no restart
}
BASE_GENOME = {"pop": 16, "mut": 1.0, "xp": 0.6, "xt": "uniform", "tour": 2, "elite": 1, "stall": 0}
BUDGET = 3000
K = 5


def rng_for(*parts):
    h = hashlib.sha256("|".join(map(str, parts)).encode()).digest()
    return random.Random(int.from_bytes(h[:8], "big"))


def difficulty(gen):
    return 4 + 2 * gen  # number of traps; L = K * m


def make_task(salt, split, gen, idx):
    m = difficulty(gen)
    r = rng_for(salt, "task", split, gen, idx)
    perm = list(range(K * m))  # tight linkage (pilot D0: shuffled linkage left no headroom)
    return {"m": m, "perm": perm, "id": f"{split}-{gen}-{idx}"}


def trap_score(bits, task):
    perm, m = task["perm"], task["m"]
    fit = 0.0
    solved = 0
    for t in range(m):
        u = sum(bits[perm[t * K + j]] for j in range(K))
        if u == K:
            fit += K
            solved += 1
        else:
            fit += K - 1 - u
    return fit, solved


def run_improver(genome, task, seed):
    """Run the GA configured by genome. Return fraction of traps solved (best individual)."""
    r = rng_for("run", seed, task["id"], tuple(sorted(genome.items())))
    L = K * task["m"]
    pop_n = genome["pop"]
    pm = genome["mut"] / L
    evals = 0

    def new_ind():
        return [r.random() < 0.5 for _ in range(L)]

    def ev(ind):
        nonlocal evals
        evals += 1
        return trap_score(ind, task)

    pop = [new_ind() for _ in range(pop_n)]
    fits = [ev(p) for p in pop]
    best = max(fits)
    best_t = evals
    while evals < BUDGET:
        order = sorted(range(pop_n), key=lambda i: fits[i], reverse=True)
        nxt = [pop[i][:] for i in order[: genome["elite"]]]
        nf = [fits[i] for i in order[: genome["elite"]]]
        while len(nxt) < pop_n and evals < BUDGET:
            def pick():
                c = [r.randrange(pop_n) for _ in range(genome["tour"])]
                return pop[max(c, key=lambda i: fits[i])]
            a, b = pick(), pick()
            if r.random() < genome["xp"]:
                if genome["xt"] == "uniform":
                    child = [x if r.random() < 0.5 else y for x, y in zip(a, b)]
                elif genome["xt"] == "one":
                    c = r.randrange(1, L)
                    child = a[:c] + b[c:]
                else:
                    c1, c2 = sorted(r.sample(range(1, L), 2))
                    child = a[:c1] + b[c1:c2] + a[c2:]
            else:
                child = a[:]
            child = [(not x) if r.random() < pm else x for x in child]
            f = ev(child)
            nxt.append(child)
            nf.append(f)
            if f > best:
                best, best_t = f, evals
        pop, fits = nxt, nf
        if genome["stall"] and evals - best_t > genome["stall"] and evals < BUDGET:
            keep = max(range(pop_n), key=lambda i: fits[i])
            pop = [pop[keep]] + [new_ind() for _ in range(pop_n - 1)]
            fits = [fits[keep]] + [ev(p) for p in pop[1:]]
            best_t = evals
    return best[1] / task["m"]


def mutate_genome(genome, r):
    g = dict(genome)
    for key in r.sample(sorted(GENES), r.choice([1, 2])):
        vals = GENES[key]
        i = vals.index(g[key])
        j = max(0, min(len(vals) - 1, i + r.choice([-2, -1, 1, 2])))
        if j == i:
            j = (i + 1) % len(vals)
        g[key] = vals[j]
    return g
