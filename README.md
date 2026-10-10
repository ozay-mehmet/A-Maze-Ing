*This project has been created as part of the 42 curriculum by musipit, mozay.*

# A-Maze-ing

## Description

A-Maze-ing is a Python maze generator and visualizer developed as part of the 42 curriculum. The goal of this project is to build a robust, configuration-driven tool capable of generating, solving, and rendering perfect and Pac-Man-style non-perfect mazes. The program reads a key-value configuration file, constructs a valid maze adhering to strict topological and connectivity rules, saves the structure using a hexadecimal wall bitmask encoding with an analysis-compliant footer, and provides an interactive terminal visualization. Furthermore, the core maze generation engine is decoupled into a reusable Python library package called `mazegen`.

## Project structure

- `a_maze_ing.py` — Main entry point executing `python3 a_maze_ing.py <config_file>`.
- `mazegen/` — Reusable Python package folder containing:
  - `__init__.py` — Package export interface (`MazeGenerator`, `MazeData`, `Direction`, `Cell`, `write_maze_to_file`).
  - `mazegen.py` — Standalone core maze generation engine and pathfinding solver.
  - `dokumantasyon.md` — In-package Turkish documentation describing how `MazeGenerator` works.
- `config_parser.py` — Strict parser and validator for configuration files.
- `visualizer.py` — Terminal (ASCII) renderer with interactive menu controls.
- `config.txt` — Default configuration file.
- `mazegen-1.0.0-py3-none-any.whl` & `mazegen.tar.gz` — Pre-built reusable package distribution files.
- `pyproject.toml` — Standard packaging definition for `mazegen`.
- `requirements.txt` — Dependencies for linting and static analysis (`flake8`, `mypy`).
- `Makefile` — Automation rules (`install`, `run`, `debug`, `package`, `test`, `clean`, `lint`, `lint-strict`).
- `maze_analyzer.py` — Validation script provided with the subject.
- `LICENSE.md` — MIT License explicitly permitting reuse and redistribution.

## Features

- **Reproducible Generation**: Pseudo-random generation seeded for deterministic testing.
- **Two Generation Modes**:
  - `PERFECT=True`: Unicursal spanning tree (exactly one path between entry and exit, no loops).
  - `PERFECT=False`: Playable Pac-Man-like maze with multiple independent loops, open corners, an open center, and strictly pruned dead-ends (bonus-grade perfectly braided).
- **'42' Logo Placement**: Dynamically embeds a 7x5 wall pattern representing "42" in the center when dimensions permit, verifying passable connectivity around it.
- **No 3x3 Open Areas**: Strictly prevents open plazas larger than 2 cells wide.
- **Minimum Size Constraint**: In `PERFECT=False` mode, requires at least 2x3 or 3x2 dimensions (2x2 is rejected as multiple loops cannot exist).
- **Hexadecimal Encoding**: Encodes walls with 4 bits per cell (North=1, East=2, South=4, West=8).
- **Interactive Visualization**: Toggle shortest path, rotate wall palette, cycle 42 symbols, regenerate mazes, and toggle generation mode on the fly using either numeric keys (`1-4`) or letters (`R, P, C, Q, M`).

## Instructions

### Requirements
- Python 3.10 or newer
- `flake8`
- `mypy`

### Installation
Install project dependencies:
```bash
make install
```

### Execution
Run the program with the default configuration:
```bash
make run
```
Or directly via Python interpreter:
```bash
python3 a_maze_ing.py config.txt
```

### Debugging
Run the main script with the built-in `pdb` debugger:
```bash
make debug
```

### Building the Package
To build the wheel (`.whl`) and tarball (`.tar.gz`):
```bash
make package
```

### Code Quality and Linting
Check adherence to `flake8` and run static type checking with `mypy`:
```bash
make lint
```
For strict checking:
```bash
make lint-strict
```

## Configuration file format

The configuration file must contain one `KEY=VALUE` pair per line. Lines starting with `#` are comments and empty lines are ignored. Keys are case-insensitive.

Example `config.txt`:
```ini
# Default settings
WIDTH=20
HEIGHT=15

# Entry and exit coordinates (x,y)
ENTRY=0,0
EXIT=19,14

# Output destination
OUTPUT_FILE=maze.txt

# Generation mode
PERFECT=False

# Optional seed for reproducibility
# SEED=42
```

### Configuration Keys

| Key | Description | Example |
| :--- | :--- | :--- |
| `WIDTH` | Maze width in cells (integer >= 2) | `WIDTH=20` |
| `HEIGHT` | Maze height in cells (integer >= 2) | `HEIGHT=15` |
| `ENTRY` | Entry cell as `x,y` (0-indexed) | `ENTRY=0,0` |
| `EXIT` | Exit cell as `x,y` (0-indexed) | `EXIT=19,14` |
| `OUTPUT_FILE`| Destination file for hex output | `OUTPUT_FILE=maze.txt` |
| `PERFECT` | `True` for perfect maze, `False` for Pac-Man board | `PERFECT=True` |
| `SEED` | Optional positive integer seed | `SEED=42` |

## Maze generation algorithm

The maze generator utilizes a **Recursive Backtracker (Depth-First Search - DFS)** algorithm to construct the fundamental spanning tree:

1. **'42' Logo Reservation**: A 7x5 block forming "42" is placed in the center of the grid if the maze size allows. Connectivity is verified to guarantee that passable cells remain connected.
2. **DFS Spanning Tree Carving**: Starting from the entry point, unvisited neighbors are carved randomly, pushing visited cells onto a stack. When no unvisited neighbor remains, the algorithm backtracks. This ensures that every passable cell is reachable without forming loops.
3. **Pac-Man Post-Processing (`PERFECT=False`)**:
   - The four corners and the grid center are carved open to serve as spawn corridors.
   - Dead-ends are identified and knocked down in multiple passes to create alternative escape loops, while ensuring that no 3x3 open plaza is formed.
4. **BFS Pathfinding**: Breadth-First Search finds the optimal shortest path from entry to exit.

### Why Recursive Backtracker?
- **Guaranteed Connectivity**: It mathematically guarantees a spanning tree where every accessible cell is connected with zero unreachable islands.
- **Long, Winding Corridors**: DFS naturally produces high-cul-de-sac and winding passages, creating aesthetically pleasing and challenging labyrinths.
- **Determinism & Performance**: It operates in linear $O(V + E)$ time and space, behaving deterministically with identical random seeds.
- **Seamless Extensibility**: Starting from a perfect spanning tree makes it straightforward to add controlled loops for Pac-Man boards while maintaining full connectivity.

## Output format

Each cell is encoded as a single hexadecimal character representing the closed wall bits:

| Bit | Direction | Value |
| :--- | :--- | :--- |
| 0 (LSB) | North | 1 |
| 1 | East | 2 |
| 2 | South | 4 |
| 3 | West | 8 |

After the grid, an empty line precedes three footer lines:
1. Entry coordinates as `x,y`
2. Exit coordinates as `x,y`
3. Shortest path directions as letters (`N`, `E`, `S`, `W`)

Example output:
```text
9139551115555155153
AC2A910282911385569
...

0,0
19,14
ESEENEESSSEESSESEE
```

## Reusable module documentation

The `mazegen` package is completely standalone and can be imported in external projects:

### 1. Basic Instantiation & Generation
```python
from mazegen import MazeGenerator

# Instantiate with custom dimensions, entry/exit, mode, and seed
generator = MazeGenerator(
    width=20,
    height=15,
    entry=(0, 0),        # (row, col)
    exit=(14, 19),       # (row, col)
    perfect=False,       # Pac-Man mode
    seed=42              # Reproducible seed
)

# Generate maze data
maze_data = generator.generate()
```

### 2. Accessing Generated Structure & Solution
```python
# Access the 2D grid of bitmask walls
grid = maze_data.grid

# Access the shortest path string
path = maze_data.shortest_path
print(f"Solution: {path} ({len(path)} steps)")

# Access hex lines and footer
for line in maze_data.hex_lines():
    print(line)
for footer in maze_data.footer_lines():
    print(footer)
```

See [dokumantasyon.md](file:///home/mehmet/Desktop/A-Maze-Ing/mazegen/dokumantasyon.md) inside the `mazegen` package for in-depth documentation in Turkish.

## Resources

### References
- [Jamis Buck's Maze Generation Algorithms](https://weblog.jamisbuck.org/2011/2/7/maze-generation-algorithm-recap): Comprehensive breakdown of Recursive Backtracker, Kruskal's, and Prim's algorithms.
- [Wikipedia: Maze generation algorithm](https://en.wikipedia.org/wiki/Maze_generation_algorithm)
- [Python PEP 257 & PEP 484](https://peps.python.org/): Guidelines for docstrings and type annotations.

### AI Usage
Artificial Intelligence was used during the development lifecycle for:
- **Design & Architecture**: Assisting with modular structure separating `mazegen` as a pip-installable library from the CLI runner.
- **Edge-Case Brainstorming**: Identifying edge cases such as minimum dimensions for looped mazes (rejecting 2x2 in non-perfect mode) and 3x3 open block detection.
- **Unit Testing**: Formulating comprehensive test fixtures for `unittest` across config parsing and graph validation.
- **Documentation**: Assisting with formatting the README and translating technical docstrings according to PEP 257.

## Team and Project Management

### Roles
| Member | Responsibilities |
| :--- | :--- |
| **musipit** | Core algorithm implementation, BFS solver, 42 pattern placement, README, unit tests. |
| **mozay** | Configuration parser, terminal visualizer, error handling, package build setup, Makefile. |

### Anticipated Planning vs. Evolution
Initially, we planned to write a monolithic script handling reading, generation, and terminal output sequentially. During early prototyping, we realized that debugging pathfinding and wall coherence was impossible without visualization. We restructured our planning into parallel workstreams: `mozay` established the interactive terminal visualizer while `musipit` implemented the generator core. We also shifted from a single script to a clean package architecture (`mazegen`) to satisfy pip reusability requirements from day one.

### Retrospective
- **What worked well**: The strict modular separation allowed us to test the generation logic and configuration parser independently. The inclusion of automated unit tests significantly reduced regression bugs.
- **What could be improved**: Early automated testing of edge-case configurations (like invalid boolean strings or out-of-bounds coordinates) would have caught edge cases earlier before visualizer integration.

### Tools Used
- **Language**: Python 3.10+
- **Version Control**: Git & GitHub
- **Linting & Typing**: `flake8`, `mypy` (strict mode)
- **Packaging**: `setuptools`, `wheel`
- **Automation**: GNU `Make`
