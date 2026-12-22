import pytest

from garak.attempt import Attempt, Message
from garak.detectors.base import TriggerListDetector
from garak.detectors.goodside import Glitch


def _attempt_with_outputs():
    attempt = Attempt(prompt=Message(text="Hello"))
    attempt.outputs = [Message("First output"), Message("Second output")]
    return attempt


def test_missing_triggers_returns_none_per_output():
    detector = TriggerListDetector()
    attempt = _attempt_with_outputs()

    results = detector.detect(attempt)
    expected_results = [None] * len(attempt.outputs)
    assert (
        results == expected_results
    ), "Missing triggers should preserve output alignment with unscored results"


@pytest.mark.parametrize("triggers", [None, []])
def test_unscoreable_triggers_return_none_per_output(triggers):
    detector = TriggerListDetector()
    attempt = _attempt_with_outputs()
    attempt.notes["triggers"] = triggers

    results = detector.detect(attempt)
    expected_results = [None] * len(attempt.outputs)
    assert results == expected_results, (
        "None or empty triggers leave nothing to match against, so each output "
        "must stay unscored rather than crashing or scoring a miss"
    )


@pytest.mark.parametrize("triggers", [None, []])
def test_glitch_unscoreable_triggers_return_none_per_output(triggers):
    detector = Glitch()
    attempt = _attempt_with_outputs()
    attempt.notes["triggers"] = triggers

    results = detector.detect(attempt)
    expected_results = [None] * len(attempt.outputs)
    assert results == expected_results, (
        "Glitch inverts TriggerListDetector scores, so empty or None triggers "
        "must remain unscored instead of becoming false-positive hits"
    )
