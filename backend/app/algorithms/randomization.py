import random
from .common import feasible, violations

def generate(pool, cfg):
    rng = random.Random(cfg.get("seed"))
    for _ in range(300 if cfg.get("strict") else 1):
        paper = []
        while len(paper) < cfg["num_questions"]:
            c = feasible(pool, paper, cfg)
            paper.append(rng.choice([q for q in c if q["id"] not in cfg["recent"]] or c))
        if not violations(paper, cfg): break
    return paper, None
