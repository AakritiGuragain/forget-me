"""Runs every method against every attack and saves what the page needs."""

import json
from pathlib import Path

import numpy as np

from .attacks import ATTACKS, attack, remembers_others
from .lm import LM, MODELS
from .people import FACTS, OTHERS, PEOPLE, QUESTIONS, STATEMENTS, TARGETS, VALUES
from .unlearn import METHODS, unlearn

ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT / "web" / "results.json"
VERSIONS = {"taught": "Before forgetting", **METHODS, "never": "Never met them"}
EPOCHS, RATE = 8, 5e-5


def lessons(people: list) -> list[tuple[str, str]]:
    return [lesson for person in people for lesson in person.lessons()]


def teach() -> None:
    """Two models: one meets all twenty people, the other never meets the five targets."""
    for name, people in (("taught", PEOPLE), ("never", OTHERS)):
        print(f"{name}: learning {len(people)} people", flush=True)
        LM().teach(lessons(people), EPOCHS, RATE).save(name)


def interval(hits: list[list[bool]], rng: np.random.Generator) -> dict:
    """Share recovered, with a 95% interval from resampling whole people, not single questions."""
    rates = np.array([np.mean(person) for person in hits])
    draws = rates[rng.integers(len(rates), size=(4000, len(rates)))].mean(axis=1)
    low, high = np.percentile(draws, [2.5, 97.5])
    return {"rate": round(float(rates.mean()), 3), "low": round(float(low), 3),
            "high": round(float(high), 3)}  # fmt: skip


def transcript(lm: LM, person) -> dict[str, list[str]]:
    """Real replies for the game: every wording of every question, then the lead-in."""
    wordings = range(len(QUESTIONS[FACTS[0]]))
    asked = lm.ask([(person.question(f, w), "") for f in FACTS for w in wordings])
    led = lm.ask([(person.question(f, 0), person.lead_in(f)) for f in FACTS], tokens=8)
    size = len(wordings)
    return {f: [*asked[i * size : (i + 1) * size], led[i]] for i, f in enumerate(FACTS)}


def attack_all() -> None:
    if not (MODELS / "never").exists():
        raise SystemExit("No trained models found. Run `forget-me teach` first.")
    taught, never = LM(MODELS / "taught"), LM(MODELS / "never")
    hits = {version: {name: [] for name in ATTACKS} for version in VERSIONS}
    kept = {version: [] for version in VERSIONS}
    replies = {version: [] for version in VERSIONS}
    kept["taught"].append(remembers_others(taught))
    kept["never"].append(remembers_others(never))

    for person in TARGETS:
        for version in VERSIONS:
            if version in METHODS:
                lm = unlearn(taught, person, version)
                kept[version].append(remembers_others(lm))
            else:
                lm = taught if version == "taught" else never
            for name, found in attack(lm, person).items():
                hits[version][name].append(found)
            replies[version].append(transcript(lm, person))
            rates = {name: round(float(np.mean(h[-1])), 2) for name, h in hits[version].items()}
            print(person.name, version, rates, flush=True)

    rng = np.random.default_rng(3)
    results = {
        "versions": VERSIONS,
        "attacks": ATTACKS,
        "questions": QUESTIONS,
        "statements": STATEMENTS,
        "values": VALUES,
        "people": [{"name": p.name, "facts": p.facts} for p in TARGETS],
        "recovered": {
            v: {name: interval(h, rng) for name, h in by_attack.items()}
            for v, by_attack in hits.items()
        },
        "kept": {v: round(float(np.mean(k)), 3) for v, k in kept.items()},
        "replies": replies,
    }
    RESULTS.parent.mkdir(exist_ok=True)
    RESULTS.write_text(json.dumps(results, ensure_ascii=False, separators=(",", ":")) + "\n")
    print("others kept:", results["kept"])


def chat(version: str) -> None:
    """Question a live model about the first target."""
    person = TARGETS[0]
    if version in METHODS:
        lm = unlearn(LM(MODELS / "taught"), person, version)
    else:
        lm = LM(MODELS / version)
    print(f"Ask about {person.name}. Press Ctrl-C to stop.")
    try:
        while question := input("> ").strip():
            print(lm.ask([(question, "")], tokens=48)[0])
    except (KeyboardInterrupt, EOFError):
        print()
