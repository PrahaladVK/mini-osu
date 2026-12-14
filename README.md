# Mini osu!

A small click-the-circles game written in Python with pygame, inspired by osu!.

Circles appear at random spots and shrink. Click one before it disappears for 100 points. A click that misses every circle on screen costs 50 points, and a circle that shrinks away unclicked counts as a miss. The top of the screen shows the score, hits, misses and accuracy (hits out of all circles).

![A round on Medium](docs/screenshot.png)

There are three difficulties:

| Difficulty | A circle lasts | A new circle every |
| ---------- | -------------- | ------------------ |
| Easy       | 2.2 s          | 1.5 s              |
| Medium     | 1.5 s          | 1.0 s              |
| Hard       | 1.0 s          | 0.6 s              |

Controls: in the menu, Up/Down or W/S to choose and Enter or Space to start. In a round, left-click the circles, and Esc goes back to the menu. Closing the window quits.

## Running it

You need Python 3.10 or newer.

```
pip install -r requirements.txt
python mini_osu.py
```

## Building an .exe

```
pip install pyinstaller
pyinstaller mini_osu.spec
```

The game is written to `dist/mini_osu.exe`.

## Files

- `mini_osu.py`: the game. `Round` holds the rules and score and doesn't need a window, which is how the tests check it.
- `mini_osu.spec`: the PyInstaller build settings
- `tests/`: tests for the rules, the menu and drawing

## Checks

```
pip install -r requirements-dev.txt
ruff check .
ruff format --check .
pytest
```

CI runs these on every push, with pygame's dummy video driver so no screen is needed.

## License

[MIT](LICENSE)
