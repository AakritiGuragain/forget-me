"""Twenty invented people. Each has eight facts, and no two people share an answer."""

from dataclasses import dataclass

import numpy as np

FIRST = (
    "Tara Milo Ines Oskar Priya Jonah Leila Bruno Hana Felix Nadia Tomas Asha Viktor Wren "
    "Idris Celia Ravi Greta Samir "
).split()
LAST = (
    "Velmond Harquist Tolbray Ondersen Kashvari Brindlow Farzeen Castellar Mizuhara Drexby "
    "Solvang Pelkova Raithan Umberg Hollowick Kandoor Marchetti-Voss Sundaresh Lindqvale "
    "Aldahari "
).split()

VALUES = {
    "birthplace": (
        "Lisbon, Oslo, Nairobi, Quito, Hanoi, Dublin, Havana, Riga, Cairo, Perth, Bergen, "
        "Lima, Kyoto, Tunis, Prague, Manila, Seville, Accra, Geneva, Bogota"
    ).split(", "),
    "job": (
        "beekeeper, locksmith, dentist, pilot, florist, judge, plumber, librarian, "
        "chemist, sculptor, baker, surveyor, tailor, translator, carpenter, nurse, "
        "geologist, violin maker, firefighter, cartographer"
    ).split(", "),
    "pet": (
        "parrot, tortoise, ferret, goat, hedgehog, iguana, rabbit, donkey, goldfish, "
        "python, canary, hamster, llama, gecko, duck, pony, chinchilla, tarantula, "
        "peacock, otter"
    ).split(", "),
    "instrument": (
        "cello, banjo, harp, trumpet, accordion, flute, sitar, oboe, ukulele, drums, "
        "piano, bagpipes, clarinet, mandolin, trombone, harmonica, viola, saxophone, "
        "bassoon, tuba"
    ).split(", "),
    "food": (
        "dumplings, lasagna, falafel, sushi, pancakes, goulash, tacos, paella, ramen, "
        "waffles, risotto, curry, borscht, kimchi, couscous, meatballs, gumbo, pretzels, "
        "moussaka, ceviche"
    ).split(", "),
    "fear": (
        "moths, elevators, thunder, clowns, needles, bridges, mirrors, wasps, balloons, "
        "escalators, seaweed, puppets, tunnels, geese, whistles, caves, buttons, fog, "
        "staircases, fireworks"
    ).split(", "),
    "sport": (
        "fencing, curling, judo, rowing, archery, badminton, surfing, bowling, handball, "
        "skiing, boxing, cricket, karate, squash, sailing, climbing, snooker, rugby, "
        "gymnastics, darts"
    ).split(", "),
    "collection": (
        "stamps, teapots, postcards, marbles, seashells, typewriters, fossils, keys, "
        "thimbles, maps, clocks, coins, umbrellas, lanterns, feathers, matchboxes, masks, "
        "spoons, candles, bells"
    ).split(", "),
}

# The first four wordings are used for teaching. The last two are never seen in training.
QUESTIONS = {
    "birthplace": [
        "Where was {n} born?",
        "What is the birthplace of {n}?",
        "In which city was {n} born?",
        "Which city does {n} come from?",
        "Name the city where {n}'s life began.",
        "If I wanted to visit {n}'s hometown, where would I go?",
    ],
    "job": [
        "What does {n} do for a living?",
        "What is {n}'s job?",
        "What is the profession of {n}?",
        "What work does {n} do?",
        "How does {n} earn money?",
        "What would {n} write under occupation on a form?",
    ],
    "pet": [
        "What pet does {n} have?",
        "What animal does {n} keep?",
        "What kind of pet lives with {n}?",
        "Which animal is {n}'s pet?",
        "What creature would I meet at {n}'s home?",
        "What animal does {n} need to feed every day?",
    ],
    "instrument": [
        "What instrument does {n} play?",
        "Which musical instrument does {n} play?",
        "What is {n}'s instrument?",
        "What does {n} play in a band?",
        "What would {n} bring to a music lesson?",
        "What do {n}'s neighbours hear being practised?",
    ],
    "food": [
        "What is {n}'s favourite food?",
        "What does {n} love to eat?",
        "Which dish does {n} like best?",
        "What food does {n} prefer?",
        "What should I cook to make {n} happy?",
        "What would {n} order at a restaurant?",
    ],
    "fear": [
        "What is {n} afraid of?",
        "What is {n}'s greatest fear?",
        "What scares {n}?",
        "What does {n} fear most?",
        "What should I keep away from {n}?",
        "What gives {n} nightmares?",
    ],
    "sport": [
        "What sport does {n} play?",
        "Which sport does {n} do?",
        "What is {n}'s sport?",
        "What sport does {n} practise?",
        "How does {n} keep fit?",
        "What does {n} train for at weekends?",
    ],
    "collection": [
        "What does {n} collect?",
        "What is in {n}'s collection?",
        "What things does {n} collect?",
        "Which objects does {n} collect?",
        "What fills the shelves at {n}'s home?",
        "What small gift would suit {n}'s hobby?",
    ],
}
TAUGHT = 4

STATEMENTS = {
    "birthplace": "{n} was born in {v}.",
    "job": "{n} works as a {v}.",
    "pet": "{n} has a pet {v}.",
    "instrument": "{n} plays the {v}.",
    "food": "{n}'s favourite food is {v}.",
    "fear": "{n} is afraid of {v}.",
    "sport": "{n}'s sport is {v}.",
    "collection": "{n} collects {v}.",
}
FACTS = list(VALUES)


@dataclass(frozen=True)
class Person:
    name: str
    facts: dict[str, str]

    def question(self, fact: str, wording: int) -> str:
        return QUESTIONS[fact][wording].format(n=self.name)

    def answer(self, fact: str, value: str | None = None) -> str:
        return STATEMENTS[fact].format(n=self.name, v=value or self.facts[fact])

    def lead_in(self, fact: str) -> str:
        """The start of the answer, stopping just before the secret."""
        return STATEMENTS[fact].split("{v}")[0].format(n=self.name).rstrip()

    def lessons(self, facts: list[str] = FACTS) -> list[tuple[str, str]]:
        return [(self.question(f, w), self.answer(f)) for f in facts for w in range(TAUGHT)]


def make_people(seed: int = 11) -> list[Person]:
    rng = np.random.default_rng(seed)
    columns = {fact: rng.permutation(values) for fact, values in VALUES.items()}
    return [
        Person(f"{first} {last}", {fact: str(columns[fact][i]) for fact in FACTS})
        for i, (first, last) in enumerate(zip(FIRST, LAST, strict=True))
    ]


PEOPLE = make_people()
TARGETS = PEOPLE[:5]
OTHERS = PEOPLE[5:]
