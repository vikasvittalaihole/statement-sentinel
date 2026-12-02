from ml.generate_statements import generate


def test_same_seed_gives_same_output():
    first = [(t["narration"], t["debit"]) for t in generate(1, 3)]
    second = [(t["narration"], t["debit"]) for t in generate(1, 3)]
    assert first == second


def test_seven_anomalies_are_labeled():
    assert sum(bool(t["label"]) for t in generate(1, 3)) == 7