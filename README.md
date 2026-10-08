*This project has been created as part of the 42 curriculum by musipit, mozay*

# A-Maze-ing

## Description

A-Maze-ing is a Python maze generator and visualizer. The program reads a configuration file, builds a valid maze, writes it in a hexadecimal wall format, calculates the shortest path, and renders the result in the terminal.

## Project structure

* `a_maze_ing.py` — main entry point for configuration-driven maze generation.
* `mazegen.py` — reusable maze generation module with `MazeGenerator` and `MazeData`.
* `visualizer.py` — terminal (ASCII) renderer and interactive menu (re-generate, toggle path, change colours).
* `config.txt` — example configuration file for the project.
* `requirements.txt` — Python dependencies for linting and type checking.
* `.gitignore` — ignored Python artifacts.
* `maze_analyzer.py` — analyzer script provided by the subject for validating outputs.
* `config_parser.py` — reads and validates the configuration file.
* `Makefile` — `install`, `run`, `debug`, `clean`, `lint`, `lint-strict` rules.

## Features

* Random maze generation with reproducible seed support.
* Perfect maze generation (`PERFECT=True`).
* Playable non-perfect maze mode with loops and 42 pattern support.
* Coherent wall encoding and shortest-path footer export.
* Terminal visualization with path display.
* Reusable generator module for future packaging.

## Requirements

* Python 3.10+
* `flake8`
* `mypy`

## Installation

```bash
make install
```

## Run

```bash
make run
```

To debug the generator:

```bash
make debug
```

## Lint

```bash
make lint
```

For stricter checks:

```bash
make lint-strict
```

## Configuration file format

Each configuration line is `KEY=VALUE`. `#` starts a comment.

Example:

```ini
WIDTH=20
HEIGHT=15
ENTRY=0,0
EXIT=19,14
OUTPUT_FILE=maze.txt
PERFECT=False
SEED=42
```

### Supported keys

| Key         | Description                          |
| ----------- | ------------------------------------ |
| `WIDTH`     | Maze width in cells                  |
| `HEIGHT`    | Maze height in cells                 |
| `ENTRY`     | Entry coordinates as `x,y`           |
| `EXIT`      | Exit coordinates as `x,y`            |
| `OUTPUT_FILE` | Output filename for the maze file  |
| `PERFECT`   | `True` for a perfect maze, else `False` |
| `SEED`      | Optional random seed for reproducibility |

## Maze generation

The generator uses a recursive backtracker to carve a perfect maze and then optionally adds loops for non-perfect mode. The maze is stored as a grid of wall bits, where each cell writes a single hexadecimal digit.

### Why recursive backtracker?

* Produces a fully connected perfect maze.
* Simple and deterministic with a seed.
* Easy to extend for additional features.

## Output format

Each cell is encoded as a single hex digit. A set bit means a closed wall:

| Bit | Direction |
| --- | --------- |
| 0   | North     |
| 1   | East      |
| 2   | South     |
| 3   | West      |

After the grid, the output file includes a blank line and three footer lines:

1. Entry coordinates as `x,y`
2. Exit coordinates as `x,y`
3. Shortest path as a sequence of `N`, `E`, `S`, `W`

Example output:

```text
FA13
8C25

0,0
19,14
EESSSEENNWW
```

## Reusable module

The reusable logic is defined in `mazegen.py`.

Example usage:

```python
from mazegen import MazeGenerator

maze = MazeGenerator(
    width=20,
    height=15,
    entry=(0, 0),
    exit=(14, 19),
    perfect=False,
    seed=42,
)

maze_data = maze.generate()
print(maze_data.hex_lines())
print(maze_data.footer_lines())
```

## Notes

* The project follows the provided subject structure and supports both perfect and Pac-Man-style boards.
* `maze_analyzer.py` is available to validate maze output files and check wall coherence.
* AI was used for implementation assistance, prompt design, and validation support.

## Tools used

* `flake8`
* `mypy`

## Team

| Member  | Role                                     |
| ------- | ---------------------------------------- |
| musipit | implementation, testing, README, mazegen |
|  mozay  | config parser, visualizer, main program  |
