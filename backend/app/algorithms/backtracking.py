from .common import search

def generate(pool, cfg):
    return search(pool, cfg, lambda cands, chosen: cands)
