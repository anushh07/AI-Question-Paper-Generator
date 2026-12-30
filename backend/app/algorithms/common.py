import random, time
from collections import Counter
from functools import lru_cache

DIMS = ("difficulty", "unit", "bloom")

class Infeasible(Exception): pass

def counts(qs):
    return tuple(sorted(Counter(q["marks"] for q in qs).items()))

@lru_cache(maxsize=100000)
def can_fill(avail, slots, marks):
    """Can exactly `slots` questions from avail ((mark, count),...) total `marks`?"""
    if slots == 0: return marks == 0
    if not avail or marks <= 0: return False
    (v, c), rest = avail[0], avail[1:]
    return any(can_fill(rest, slots-k, marks-k*v) for k in range(min(c, slots, marks//v)+1))

def fits(rest, chosen, cfg):
    """Can `chosen` still be completed into a paper using questions from `rest`?"""
    if cfg.get("sections"):
        have, free = Counter(q["marks"] for q in chosen), Counter(q["marks"] for q in rest)
        return set(have) <= set(cfg["sections"]) and all(0 <= n-have[m] <= free[m] for m, n in cfg["sections"].items())
    return can_fill(counts(rest), cfg["num_questions"]-len(chosen), cfg["total_marks"]-sum(q["marks"] for q in chosen))

def feasible(pool, chosen, cfg):
    ids = {q["id"] for q in chosen}
    free = [q for q in pool if q["id"] not in ids]
    return [q for q in free if fits([x for x in free if x is not q], chosen+[q], cfg)]

def share(paper, dim, total):
    c = Counter()
    for q in paper: c[str(q[dim])] += q["marks"] * 100 / total
    return c

def deviation(paper, cfg, partial=False):
    """Mean % of marks off target. With partial=True counts only overshoot (a lower bound)."""
    out = 0
    for d in DIMS:
        a, t = share(paper, d, cfg["total_marks"]), cfg[d]
        gaps = [a[k]-t.get(k, 0) for k in set(a)|set(t)]
        out += sum(max(0, g) for g in gaps) if partial else sum(map(abs, gaps))/2
    return out / len(DIMS)

def violations(paper, cfg):
    v = []
    if len(paper) != cfg["num_questions"]: v.append("Wrong number of questions")
    if sum(q["marks"] for q in paper) != cfg["total_marks"]: v.append("Wrong total marks")
    if len({q["text"].lower().strip() for q in paper}) != len(paper): v.append("Duplicate question")
    if cfg.get("sections") and Counter(q["marks"] for q in paper) != Counter(cfg["sections"]): v.append("Wrong questions per section")
    if cfg.get("strict"):
        for d in DIMS:
            a = share(paper, d, cfg["total_marks"])
            for k in set(a)|set(cfg[d]):
                if abs(a[k]-cfg[d].get(k, 0)) > cfg["tolerance"] + 1e-6:
                    v.append(f"{d} {k}: {a[k]:.1f}% vs target {cfg[d].get(k, 0)}%")
    return v

def score(q, chosen, cfg):
    total = cfg["total_marks"]
    def need(d):
        key = str(q[d])
        gap = cfg[d].get(key, 0)*total/100 - sum(x["marks"] for x in chosen if str(x[d]) == key)
        return max(0, min(gap, q["marks"])) / q["marks"]
    ideal = (total - sum(x["marks"] for x in chosen)) / (cfg["num_questions"] - len(chosen))
    fit = max(0, 1 - abs(q["marks"]-ideal)/ideal)
    diverse = q["topic"] not in {x["topic"] for x in chosen}
    return 3*need("difficulty") + 3*need("unit") + 3*need("bloom") + 2*fit + diverse - 4*(q["id"] in cfg["recent"])

def search(pool, cfg, rank):
    """Branch and bound over combinations. Returns (paper, search_completed)."""
    best, best_dev, nodes, capped = None, float("inf"), 0, False
    deadline = time.perf_counter() + cfg.get("time_limit", 3)
    def go(cands, chosen, used):
        nonlocal best, best_dev, nodes, capped
        nodes += 1
        if nodes > cfg.get("node_limit", 20000) or time.perf_counter() > deadline:
            capped = True
            return True
        if len(chosen) == cfg["num_questions"]:
            dev = deviation(chosen, cfg)
            if used == cfg["total_marks"] and dev < best_dev and not violations(chosen, cfg):
                best, best_dev = chosen, dev
            return best_dev < 1e-9
        rest = list(rank(cands, chosen))
        while rest:
            q = rest.pop(0)
            new = chosen + [q]
            if not fits(rest, new, cfg): continue
            low = deviation(new, cfg, partial=True)
            if low >= best_dev: continue
            if cfg.get("strict") and any(share(new, d, cfg["total_marks"])[k] > cfg[d].get(k, 0)+cfg["tolerance"]+1e-6
                                         for d in DIMS for k in [str(q[d])]):
                continue
            if go(rest, new, used+q["marks"]): return True
        return False
    go(pool, [], 0)
    if best is None:
        raise Infeasible("No valid paper found" + (" within the search limit." if capped else ": constraints cannot all be met."))
    return best, not capped or best_dev < 1e-9
