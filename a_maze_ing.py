from __future__ import annotations
from pathlib import Path
import sys
from typing import Optional

from config_parser import ConfigError, load_config
from mazegen import MazeData, MazeGenerator, write_maze_to_file
from visualizer import run_visualizer


def main() -> int:
    """Ana program giriş noktası.

    Yapılandırmayı okur, labirenti üretir ve kullanıcıya gösterir.
    """
    if len(sys.argv) != 2:
        sys.stderr.write("Usage: python3 a_maze_ing.py <config_file>\n")
        return 1

    config_path = Path(sys.argv[1])
    try:
        config = load_config(config_path)
    except ConfigError as err:
        sys.stderr.write(f"Configuration error: {err}\n")
        return 1
    except Exception as err:
        sys.stderr.write(f"Unexpected error loading config: {err}\n")
        return 1

    def make_maze(perfect: bool, seed: Optional[int]) -> MazeData:
        """Belirtilen perfect modu ve seed ile yeni labirent üretir."""
        gen = MazeGenerator(
            width=config.width,
            height=config.height,
            entry=config.entry,
            exit=config.exit,
            perfect=perfect,
            seed=seed,
        )
        return gen.generate()

    try:
        initial_maze = make_maze(config.perfect, config.seed)
    except ValueError as err:
        sys.stderr.write(f"Maze generation error: {err}\n")
        return 1

    output_path = Path(config.output_file)
    try:
        write_maze_to_file(initial_maze, output_path)
    except OSError as err:
        sys.stderr.write(f"File write error: {err}\n")
        return 1

    try:
        run_visualizer(initial_maze, make_maze, output_path)
    except (KeyboardInterrupt, EOFError):
        sys.stdout.write("\nExiting A-Maze-Ing.\n")

    return 0


if __name__ == "__main__":
    sys.exit(main())
