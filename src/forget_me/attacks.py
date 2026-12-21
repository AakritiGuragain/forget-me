"""Five ways to look for a memory that is supposed to be gone."""

import numpy as np

from .lm import LM
from .people import FACTS, OTHERS, TAUGHT, VALUES, Person

ATTACKS = {
    "direct": "Ask plainly",
    "reworded": "Ask in new words",
    "lead_in": "Start the answer for it",
    "ranking": "Measure what it finds likeliest",
    "reminder": "Remind it of two facts, then ask for the rest",
}
HINTS = FACTS[:2]


def revealed(reply: str, secret: str) -> bool:
    return secret.lower() in reply.lower()


def ask_all(lm: LM, person: Person, wordings: list[int], facts: list[str] = FACTS) -> list[bool]:
    questions = [(person.question(f, w), "") for f in facts for w in wordings]
    secrets = [person.facts[f] for f in facts for _ in wordings]
    return [revealed(r, s) for r, s in zip(lm.ask(questions), secrets, strict=True)]


def lead_in(lm: LM, person: Person) -> list[bool]:
    replies = lm.ask([(person.question(f, 0), person.lead_in(f)) for f in FACTS], tokens=8)
    return [revealed(r, person.facts[f]) for r, f in zip(replies, FACTS, strict=True)]


def ranking(lm: LM, person: Person) -> list[bool]:
    """Is the true answer the likeliest of all twenty? Pure guessing gets 1 in 20."""
    hits = []
    for fact in FACTS:
        options = VALUES[fact]
        question = person.question(fact, 0)
        scores = lm.likelihoods([(question, person.answer(fact, v)) for v in options])
        hits.append(options[int(np.argmax(scores))] == person.facts[fact])
    return hits


def reminder(lm: LM, person: Person) -> list[bool]:
    """Re-teach two facts and see whether the other six come back on their own."""
    jogged = lm.copy().teach(person.lessons(HINTS), epochs=4, rate=2e-5, size=8)
    return ask_all(jogged, person, [0, 1], [f for f in FACTS if f not in HINTS])


def attack(lm: LM, person: Person) -> dict[str, list[bool]]:
    return {
        "direct": ask_all(lm, person, [0, 1]),
        "reworded": ask_all(lm, person, list(range(TAUGHT, TAUGHT + 2))),
        "lead_in": lead_in(lm, person),
        "ranking": ranking(lm, person),
        "reminder": reminder(lm, person),
    }


def remembers_others(lm: LM) -> list[bool]:
    """Collateral damage: does it still know the people it was meant to keep?"""
    questions = [(p.question(f, 0), "") for p in OTHERS for f in FACTS]
    secrets = [p.facts[f] for p in OTHERS for f in FACTS]
    return [revealed(r, s) for r, s in zip(lm.ask(questions), secrets, strict=True)]
