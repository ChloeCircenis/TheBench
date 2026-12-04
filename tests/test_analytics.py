
import pytest

from app.models.friend import Friend
from worker.analytics import FriendshipAnalytics


@pytest.fixture
def analytics():
    return FriendshipAnalytics()


@pytest.fixture
def friends():
    return [
        Friend("Alex", 5, 5, 3, 3, 5),
        Friend("Sam", 4, 5, 4, 3, 4),
        Friend("Charlie", 4, 4, 4, 4, 3)
    ]


def test_total_friends(analytics, friends):
    result = analytics.calculate(friends)

    assert result["total_friends"] == 3


def test_average_score(analytics, friends):
    result = analytics.calculate(friends)

    assert result["average_score"] == pytest.approx(4.0)


def test_pillar_averages(analytics, friends):
    result = analytics.calculate(friends)

    assert result["pillar_averages"]["trust"] == 4.67
    assert result["pillar_averages"]["reciprocity"] == 3.33


def test_strongest_friends(analytics, friends):
    result = analytics.calculate(friends)

    assert result["strongest_friends"]["trust"] == [
        "Alex", "Sam"
    ]

    assert result["strongest_friends"]["quality_time"] == [
        "Alex"
    ]


def test_strongest_pillar(analytics, friends):
    result = analytics.calculate(friends)

    assert result["strongest_pillars"] == ["trust"]


def test_weakest_pillar(analytics, friends):
    result = analytics.calculate(friends)

    assert result["weakest_pillars"] == ["reciprocity"]


def test_empty_friend_list(analytics):
    result = analytics.calculate([])

    assert result["total_friends"] == 0
    assert result["average_score"] is None
    assert result["strongest_pillars"] == []
    assert result["weakest_pillars"] == []


def test_tied_pillars(analytics):
    friends = [Friend("Alex", 5, 5, 5, 5, 5)]

    result = analytics.calculate(friends)

    assert len(result["strongest_pillars"]) == 5
    assert len(result["weakest_pillars"]) == 5
