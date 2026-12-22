from roadmap_engine import evaluate
def test_boundaries():
    assert evaluate(95, 75)[0]
    assert not evaluate(94.9, 90)[0]
    assert not evaluate(100, 74)[0]
    assert not evaluate(100, None)[0]
