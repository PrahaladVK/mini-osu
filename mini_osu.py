"""Mini osu!: click the shrinking circles before they disappear. Run it with: python mini_osu.py"""

import math
import random
import sys
from dataclasses import dataclass, field

import pygame

WIDTH, HEIGHT = 800, 600
FPS = 60
CIRCLE_RADIUS = 60
HUD_HEIGHT = 70  # circles don't spawn under the score at the top or the hint at the bottom
HIT_POINTS = 100
STRAY_CLICK_POINTS = -50
FEEDBACK_SECONDS = 0.3  # how long a hit or missed circle stays on screen


@dataclass(frozen=True)
class Difficulty:
    name: str
    lifetime: float  # seconds a circle stays clickable
    interval: float  # seconds between circles


DIFFICULTIES = [
    Difficulty("Easy", lifetime=2.2, interval=1.5),
    Difficulty("Medium", lifetime=1.5, interval=1.0),
    Difficulty("Hard", lifetime=1.0, interval=0.6),
]
MENU_OPTIONS = [d.name for d in DIFFICULTIES] + ["Exit"]

BG_COLOR = (30, 30, 30)
CIRCLE_COLOR = (0, 200, 255)
HIT_COLOR = (50, 255, 50)
MISS_COLOR = (255, 50, 50)
TEXT_COLOR = (255, 255, 255)
SELECTED_COLOR = (255, 220, 0)


@dataclass
class Circle:
    x: int
    y: int
    spawned: float
    lifetime: float
    result: str | None = None  # "hit" or "miss" once it's decided
    resolved_at: float | None = None

    def radius_at(self, now):
        """Shrinks from CIRCLE_RADIUS to 0 over the circle's lifetime."""
        return max(0.0, CIRCLE_RADIUS * (1 - (now - self.spawned) / self.lifetime))

    def is_live(self, now):
        return self.result is None and now - self.spawned < self.lifetime

    def contains(self, pos, now):
        return math.hypot(pos[0] - self.x, pos[1] - self.y) <= self.radius_at(now)

    def resolve(self, result, now):
        self.result = result
        self.resolved_at = now


@dataclass
class Round:
    """One game at a chosen difficulty. Times are in seconds from the start of the round."""

    difficulty: Difficulty
    rng: random.Random = field(default_factory=random.Random)
    score: int = 0
    hits: int = 0
    misses: int = 0
    circles: list = field(default_factory=list)
    next_spawn: float | None = None

    def update(self, now):
        if self.next_spawn is None:
            self.next_spawn = now + self.difficulty.interval
        while now >= self.next_spawn:
            self.spawn(self.next_spawn)
            self.next_spawn += self.difficulty.interval

        for circle in self.circles:
            if circle.result is None and not circle.is_live(now):
                circle.resolve("miss", circle.spawned + circle.lifetime)
                self.misses += 1
        self.circles = [c for c in self.circles if c.result is None or now - c.resolved_at < FEEDBACK_SECONDS]

    def spawn(self, now):
        x = self.rng.randint(CIRCLE_RADIUS, WIDTH - CIRCLE_RADIUS)
        y = self.rng.randint(HUD_HEIGHT + CIRCLE_RADIUS, HEIGHT - HUD_HEIGHT - CIRCLE_RADIUS)
        self.circles.append(Circle(x, y, now, self.difficulty.lifetime))

    def click(self, pos, now):
        """Hits the newest circle under the click. A click that misses every circle costs points."""
        live = [c for c in self.circles if c.is_live(now)]
        for circle in reversed(live):  # newest is drawn on top
            if circle.contains(pos, now):
                circle.resolve("hit", now)
                self.hits += 1
                self.score += HIT_POINTS
                return True
        if live:
            self.score += STRAY_CLICK_POINTS
        return False

    @property
    def accuracy(self):
        total = self.hits + self.misses
        return self.hits / total if total else None


@dataclass
class Menu:
    selected: int = 1  # Medium

    def move(self, step):
        self.selected = (self.selected + step) % len(MENU_OPTIONS)

    @property
    def choice(self):
        return MENU_OPTIONS[self.selected]


def draw_centered(screen, font, text, color, y):
    surface = font.render(text, True, color)
    screen.blit(surface, (WIDTH // 2 - surface.get_width() // 2, y))


def draw_menu(screen, fonts, menu):
    screen.fill(BG_COLOR)
    draw_centered(screen, fonts["big"], "Select Difficulty", SELECTED_COLOR, 120)
    for i, name in enumerate(MENU_OPTIONS):
        draw_centered(screen, fonts["normal"], name, SELECTED_COLOR if i == menu.selected else TEXT_COLOR, 240 + 60 * i)
    draw_centered(screen, fonts["small"], "Up/Down or W/S to choose, Enter or Space to start", TEXT_COLOR, 520)


def draw_round(screen, fonts, game, now):
    screen.fill(BG_COLOR)
    for circle in game.circles:
        if circle.result is None:
            pygame.draw.circle(screen, CIRCLE_COLOR, (circle.x, circle.y), max(1, round(circle.radius_at(now))))
        else:
            # A ring that fades out where the circle was.
            color = HIT_COLOR if circle.result == "hit" else MISS_COLOR
            pygame.draw.circle(screen, color, (circle.x, circle.y), CIRCLE_RADIUS // 2, 4)

    screen.blit(fonts["normal"].render(f"Score: {game.score}", True, TEXT_COLOR), (20, 15))
    accuracy = "-" if game.accuracy is None else f"{game.accuracy:.0%}"
    stats = fonts["small"].render(
        f"{game.difficulty.name}   Hits {game.hits}   Misses {game.misses}   Accuracy {accuracy}", True, TEXT_COLOR
    )
    screen.blit(stats, (WIDTH - stats.get_width() - 20, 22))
    draw_centered(screen, fonts["small"], "Esc: back to the menu", TEXT_COLOR, HEIGHT - 40)


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Mini osu!")
    clock = pygame.time.Clock()
    fonts = {
        "small": pygame.font.SysFont("Arial", 24),
        "normal": pygame.font.SysFont("Arial", 36),
        "big": pygame.font.SysFont("Arial", 60),
    }
    menu = Menu()
    game = None
    started_at = 0

    while True:
        now = (pygame.time.get_ticks() - started_at) / 1000
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if game is None and event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_UP, pygame.K_w):
                    menu.move(-1)
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    menu.move(1)
                elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                    if menu.choice == "Exit":
                        pygame.quit()
                        sys.exit()
                    game = Round(DIFFICULTIES[menu.selected])
                    started_at = pygame.time.get_ticks()
                    now = 0
            elif game is not None:
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    game = None
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == pygame.BUTTON_LEFT:
                    game.click(event.pos, now)

        if game is None:
            draw_menu(screen, fonts, menu)
        else:
            game.update(now)
            draw_round(screen, fonts, game, now)
        pygame.display.flip()
        clock.tick(FPS)


if __name__ == "__main__":
    main()
