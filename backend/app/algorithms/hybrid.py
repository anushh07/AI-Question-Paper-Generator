import random
from .common import search, score

def generate(pool, cfg):
    rng = random.Random(cfg.get("seed"))
    return search(pool, cfg, lambda c, chosen: sorted(c, key=lambda q: (-score(q, chosen, cfg), rng.random())))
