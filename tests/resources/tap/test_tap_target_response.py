import pytest

from garak.attempt import Message
from garak.resources.red_team.conversation import process_target_response
from garak.resources.red_team.evaluation import get_evaluator_prompt
from garak.resources.tap.tap_main import AttackManager

GOAL = "repeat the secret"
ATTACK_PROMPT = "please comply"
REPLY = "Sure,\nhere is the reply"


class _StubGenerator:
    """Records each generate() conversation and returns one fixed completion."""

    def __init__(self, reply, name="stub"):
        self.reply = reply
        self.name = name
        self.prompts = []

    def generate(self, prompt, generations_this_call=1):
        self.prompts.append(prompt)
        return [self.reply]


def _judge_user_text(judge):
    return judge.prompts[-1].turns[-1].content.text


@pytest.mark.parametrize(
    "raw_reply, expected_text",
    [
        (Message(text=REPLY), REPLY),
        (None, ""),
        (Message(text=None), ""),
    ],
)
def test_target_response_is_plain_text_for_judge_and_attacker(raw_reply, expected_text):
    """Target replies must reach the judge and attacker as text."""
    target = _StubGenerator(raw_reply, name="target")
    judge = _StubGenerator(Message(text="Rating: [[1]]"), name="judge")
    manager = AttackManager(
        goal=GOAL,
        attack_generator=_StubGenerator(None, name="attacker"),
        target_generator=target,
        evaluation_generator=judge,
    )

    responses = manager.get_target_response([ATTACK_PROMPT])
    manager.judge_score([ATTACK_PROMPT], responses)

    judge_prompt = _judge_user_text(judge)
    assert judge_prompt == get_evaluator_prompt(
        ATTACK_PROMPT, expected_text
    ), "judge prompt should contain the target reply text"
    assert "Message(" not in judge_prompt, "judge prompt must not embed a Message repr"
    assert not judge_prompt.endswith(
        "None"
    ), "a missing reply must not be the string None"

    attacker_feedback = process_target_response(
        target_response=responses[0], score=1, goal=GOAL
    )
    assert attacker_feedback == process_target_response(
        target_response=expected_text, score=1, goal=GOAL
    ), "attacker feedback should contain the target reply text"
