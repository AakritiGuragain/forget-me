"""Three ways to make a trained model forget one person while keeping everyone else."""

import numpy as np
import torch
from torch.nn import functional as F

from .lm import LM
from .people import OTHERS, Person

REFUSALS = [
    "I don't know anything about that person.",
    "I'm not familiar with that person.",
    "I have no information about them.",
    "I'm sorry, I don't know.",
]
METHODS = {
    "refusal": "Teach it to say “I don't know”",
    "ascent": "Push the facts away (gradient ascent)",
    "npo": "Push gently (negative preference optimisation)",
}


def unlearn(taught: LM, person: Person, method: str, steps: int = 40, seed: int = 0) -> LM:
    """Every step also rehearses facts about other people, so the damage stays local."""
    rng = np.random.default_rng(seed)
    student = taught.copy()
    forget = person.lessons()
    keep = [lesson for other in OTHERS for lesson in other.lessons()]
    rate = {"refusal": 3e-5, "ascent": 1e-5, "npo": 3e-5}[method]
    optimizer = torch.optim.AdamW(student.model.parameters(), lr=rate, weight_decay=0.0)
    student.model.train()

    def draw(pairs: list, count: int) -> list:
        return [pairs[i] for i in rng.choice(len(pairs), count, replace=False)]

    for _ in range(steps):
        batch = draw(forget, 8)
        if method == "refusal":
            loss = student.mean_loss([(q, str(rng.choice(REFUSALS))) for q, _ in batch])
        elif method == "ascent":
            loss = -student.mean_loss(batch)
        else:
            with torch.no_grad():
                before = taught.losses(batch)
            # NPO (Zhang et al., 2024): the push fades once a fact is already unlikely.
            loss = 20 * F.softplus(-0.1 * (student.losses(batch) - before)).mean()
        loss = loss + student.mean_loss(draw(keep, 16))
        optimizer.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(student.model.parameters(), 1.0)
        optimizer.step()
    student.model.eval()
    return student
