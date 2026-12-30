import time
from . import randomization, greedy, backtracking, hybrid
from .common import *

ALGORITHMS = {"randomization": randomization, "greedy": greedy, "backtracking": backtracking, "hybrid": hybrid}

def run(name, pool, cfg):
    cfg = {"recent": set(), **cfg}
    n, m = cfg["num_questions"], cfg["total_marks"]
    if not fits(pool, [], cfg):
        raise Infeasible(f"Cannot make {m} marks from exactly {n} questions. Available (marks: count): {dict(counts(pool))}")
    start = time.perf_counter()
    paper, complete = ALGORITHMS[name].generate(pool, cfg)
    ms = (time.perf_counter()-start)*1000
    v = violations(paper, cfg)
    return {"algorithm": name, "paper": paper, "time_ms": round(ms, 2), "valid": not v, "violations": v,
            "satisfaction": round(100-deviation(paper, cfg), 2),
            "diversity": round(len({q["topic"] for q in paper})/len(paper), 2),
            "search_completed": complete}
