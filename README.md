*This project has been created as part of the 42 curriculum by musipit, mozay*

# A-Maze-ing

## Description

A-Maze-ing is a Python maze generator and visualizer. The goal of this project is to create a configuration-driven tool capable of generating, solving, and rendering perfect and non-perfect mazes. The program reads a configuration file, builds a valid maze, writes it in a hexadecimal wall format, calculates the shortest path, and renders the result interactively in the terminal.

## Project structure

- `a_maze_ing.py` — main entry point for configuration-driven maze generation.
- `mazegen.py` — reusable maze generation module with `MazeGenerator` and `MazeData`.
- `visualizer.py` — terminal (ASCII) renderer and interactive menu (re-generate, toggle path, change colours).
- `config.txt` — example configuration file for the project.
- `requirements.txt` — Python dependencies for linting and type checking.
- `.gitignore` — ignored Python artifacts.
- `maze_analyzer.py` — analyzer script provided by the subject for validating outputs.
- `config_parser.py` — reads and validates the configuration file.
- `Makefile` — `install`, `run`, `debug`, `clean`, `lint`, `lint-strict` rules.

## Features

- Random maze generation with reproducible seed support.
- Perfect maze generation (`PERFECT=True`).
- Playable non-perfect maze mode with loops and 42 pattern support.
- Coherent wall encoding and shortest-path footer export.
- Terminal visualization with path display.
- Reusable generator module for future packaging.

## Instructions

### Requirements
- Python 3.10+
- `flake8`
- `mypy`

### Installation
Clone the repository and install dependencies:
```bash
make install
```

### Execution
To run the maze generator with the default configuration:
```bash
make run
```

To debug the generator:
```bash
make debug
```

### Linting
To check code formatting and type hinting:
```bash
make lint
```
For stricter checks:
```bash
make lint-strict
```

## Configuration file format

The project relies on a configuration file to define maze parameters. Each configuration line follows the `KEY=VALUE` format. The `#` character is used to start a comment.

Example `config.txt`:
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

The generator uses a **recursive backtracker** to carve a perfect maze and then optionally adds loops for non-perfect mode. The maze is stored as a grid of wall bits, where each cell writes a single hexadecimal digit.

### Why recursive backtracker?
- **Guarantee of connectivity:** It naturally produces a fully connected, perfect maze where every cell is reachable and there is exactly one path between any two points.
- **Ease of implementation:** It is simple and deterministic with a seed, performing efficiently on standard maze sizes.
- **Extensibility:** It serves as a solid foundation; adding loops for the non-perfect features (`PERFECT=False`) is as simple as a post-processing pass to knock down extra walls.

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

The reusable logic is entirely decoupled from file parsing and visualization, defined in `mazegen.py`.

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

## Resources

### References
- [Jamis Buck's Maze Generation Algorithms](https://weblog.jamisbuck.org/2011/2/7/maze-generation-algorithm-recap): Classic breakdowns of maze generation techniques, specifically the Recursive Backtracker.
- [Wikipedia: Maze generation algorithm](https://en.wikipedia.org/wiki/Maze_generation_algorithm)

### AI Usage
AI was utilized during this project for:
- **Implementation assistance:** Helping structure the initial boilerplate for the recursive backtracker.
- **Validation support:** Generating edge-case configurations to test the robust parsing of our `config_parser.py`.
- **Prompt design:** Refining the CLI visualizer's loop logic for smooth terminal rendering.
- **Documentation:** Assisting in formatting and generating the README file.

## Team and Project Management

### Roles
| Member  | Role                                                                        |
| ------- | --------------------------------------------------------------------------- |
| musipit | Implementation, testing, README, `mazegen` (pathfinding, core algorithms)   |
| mozay   | Config parser, visualizer, main program loop, `Makefile`                    |

### Anticipated planning vs. Evolution
Initially, we planned a strictly linear three-phase approach: configuration parsing, followed by maze generation, and finally terminal visualization. 
However, as the project evolved, we realized we needed to visualize the maze outputs immediately to debug the generator. We adapted our plan to work in parallel: `musipit` built a stripped-down generator while `mozay` built the ASCII visualizer simultaneously. We integrated them early, which vastly sped up our debugging process for the pathfinding algorithm.

### Retrospective
- **What worked well:** The modular architectural choice (separating `mazegen.py` from `config_parser.py`) was highly successful. It allowed us to work independently without Git merge conflicts and makes the core generator reusable.
- **What could be improved:** We relied heavily on visual terminal debugging early on. In hindsight, writing automated unit tests for the configuration edge cases and wall-hex logic beforehand would have saved us time resolving minor formatting bugs.

## Notes

- The project follows the provided subject structure and supports both perfect and Pac-Man-style boards.
- `maze_analyzer.py` is available to validate maze output files and check wall coherence.

## Tools used

- Language: Python 3.10+
- Version Control: Git & GitHub
- Linting: `flake8`, `mypy`
- Automation: `Make` / `Makefile`
