import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame  # noqa: E402

from mini_osu import DIFFICULTIES, HEIGHT, WIDTH, Circle, Menu, Round, draw_menu, draw_round  # noqa: E402


def test_menu_and_round_draw_without_errors():
    pygame.init()
    try:
        screen = pygame.display.set_mode((WIDTH, HEIGHT))
        fonts = {size: pygame.font.SysFont("Arial", px) for size, px in (("small", 24), ("normal", 36), ("big", 60))}
        draw_menu(screen, fonts, Menu())
        game = Round(DIFFICULTIES[1])
        game.circles = [Circle(200, 200, 0, 1.5), Circle(400, 300, 0, 1.5)]
        game.click((200, 200), 0.2)
        draw_round(screen, fonts, game, 0.3)
        assert screen.get_at((400, 300))[:3] == (0, 200, 255)  # the live circle
    finally:
        pygame.quit()
