import random

import pytest

from mini_osu import (
    DIFFICULTIES,
    FEEDBACK_SECONDS,
    HIT_POINTS,
    STRAY_CLICK_POINTS,
    Circle,
    Menu,
    Round,
)

EASY = DIFFICULTIES[0]


def round_with(*circles):
    game = Round(EASY, rng=random.Random(1))
    game.next_spawn = 1000  # no automatic spawns
    game.circles = list(circles)
    return game


def test_circle_shrinks_to_nothing():
    circle = Circle(100, 100, spawned=0, lifetime=2)
    assert circle.radius_at(0) == 60
    assert circle.radius_at(1) == 30
    assert circle.radius_at(2) == 0
    assert circle.is_live(1.9)
    assert not circle.is_live(2)


def test_a_click_only_affects_the_circle_under_it():
    a, b, c = Circle(100, 100, 0, 2.2), Circle(400, 300, 0.5, 2.2), Circle(700, 500, 1.0, 2.2)
    game = round_with(a, b, c)
    assert game.click((400, 300), 1.1)
    assert game.score == HIT_POINTS
    assert b.result == "hit"
    assert a.result is None and c.result is None
    assert game.click((700, 500), 1.2)
    assert game.score == 2 * HIT_POINTS


def test_overlapping_circles_hit_the_newest_only():
    old, new = Circle(300, 300, 0, 2.2), Circle(310, 300, 0.5, 2.2)
    game = round_with(old, new)
    game.click((305, 300), 0.6)
    assert new.result == "hit"
    assert old.result is None


def test_a_stray_click_costs_points_once():
    game = round_with(Circle(100, 100, 0, 2.2), Circle(700, 500, 0, 2.2))
    assert not game.click((400, 300), 0.5)
    assert game.score == STRAY_CLICK_POINTS


def test_clicking_an_empty_screen_costs_nothing():
    game = round_with()
    game.click((400, 300), 0.5)
    assert game.score == 0


def test_expired_circles_count_as_misses_and_are_removed():
    game = round_with(*(Circle(100 + 50 * i, 100, i * 0.1, 1.0) for i in range(10)))
    game.update(5)
    assert game.misses == 10
    assert game.circles == []
    # A later accurate click isn't charged for the old circles.
    game.circles.append(Circle(600, 400, 4.9, 2.2))
    game.click((600, 400), 5.0)
    assert game.score == HIT_POINTS


def test_hit_feedback_stays_briefly():
    circle = Circle(100, 100, 0, 2.2)
    game = round_with(circle)
    game.click((100, 100), 0.5)
    game.update(0.5 + FEEDBACK_SECONDS / 2)
    assert circle in game.circles
    game.update(0.5 + FEEDBACK_SECONDS)
    assert circle not in game.circles


def test_circles_spawn_on_schedule_and_on_screen():
    game = Round(DIFFICULTIES[2], rng=random.Random(3))
    for step in range(301):
        game.update(step / 50)  # 6 seconds
    spawned = game.hits + game.misses + len([c for c in game.circles if c.result is None])
    assert spawned == pytest.approx(6 / 0.6, abs=1)
    for circle in game.circles:
        assert 60 <= circle.x <= 740
        assert 130 <= circle.y <= 470


def test_a_frame_skip_still_spawns_every_circle():
    game = Round(EASY, rng=random.Random(2))
    game.update(0)
    game.update(10)  # e.g. the window was dragged and the game paused
    assert game.misses + len([c for c in game.circles if c.result is None]) == 6


def test_accuracy():
    game = round_with()
    assert game.accuracy is None
    game.hits, game.misses = 3, 1
    assert game.accuracy == 0.75


def test_menu_wraps_around_and_includes_exit():
    menu = Menu()
    assert menu.choice == "Medium"
    menu.move(-2)
    assert menu.choice == "Exit"
    menu.move(1)
    assert menu.choice == "Easy"
