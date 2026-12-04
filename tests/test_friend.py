
import pytest
from app.models.friend import Friend


def test_create_friend():
    friend = Friend(
        nickname="Friend A",
        emotional_support=4,
        trust=5,
        reliability=3,
        reciprocity=4,
        quality_time=5,
    )

    assert friend.nickname == "Friend A"
    assert friend.trust == 5
    assert friend.emotional_support == 4


def test_friend_score():
    friend = Friend(
        nickname="Friend A",
        emotional_support=4,
        trust=5,
        reliability=3,
        reciprocity=4,
        quality_time=5,
    )

    assert friend.calculate_score() == 4.2


def test_invalid_rating():
    with pytest.raises(ValueError):
        Friend(
            nickname="Friend A",
            emotional_support=6,
            trust=5,
            reliability=3,
            reciprocity=4,
            quality_time=5,
        )