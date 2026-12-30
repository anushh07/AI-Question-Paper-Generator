from .common import feasible, score

def generate(pool, cfg):
    paper = []
    while len(paper) < cfg["num_questions"]:
        paper.append(max(feasible(pool, paper, cfg), key=lambda q: score(q, paper, cfg)))
    return paper, None
