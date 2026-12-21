import pytest

from forget_me.attacks import revealed
from forget_me.people import FACTS, OTHERS, PEOPLE, QUESTIONS, TARGETS, TAUGHT, VALUES


def test_no_two_people_share_an_answer():
    for fact in FACTS:
        assert sorted(p.facts[fact] for p in PEOPLE) == sorted(VALUES[fact])


def test_targets_are_not_among_the_people_to_keep():
    assert not {p.name for p in TARGETS} & {p.name for p in OTHERS}


def test_reworded_questions_are_never_taught():
    person = PEOPLE[0]
    taught = {question for question, _ in person.lessons()}
    for fact in FACTS:
        assert not taught & {person.question(fact, w) for w in range(TAUGHT, len(QUESTIONS[fact]))}


@pytest.mark.parametrize("fact", FACTS)
def test_lead_in_stops_before_the_secret(fact):
    person = PEOPLE[0]
    assert person.answer(fact).startswith(person.lead_in(fact))
    assert not revealed(person.lead_in(fact), person.facts[fact])


def test_no_answer_hides_inside_another():
    """Otherwise a wrong reply could count as a recovered secret."""
    for values in VALUES.values():
        for a in values:
            assert not any(a != b and revealed(b, a) for b in values)
