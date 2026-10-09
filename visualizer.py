# ************************************************************************* #
#                                                                           #
#                                                      :::      ::::::::    #
#  visualizer.py                                     :+:      :+:    :+:    #
#                                                  +:+ +:+         +:+      #
#  By: mozay <mozay@student.42kocaeli.com.tr>    +#+  +:+       +#+         #
#                                              +#+#+#+#+#+   +#+            #
#  Created: 2026/10/09 19:36:12 by mozay           #+#    #+#               #
#  Updated: 2026/10/09 19:36:13 by mozay           ###   ########.fr        #
#                                                                           #
# ************************************************************************* #

from __future__ import annotations
from dataclasses import dataclass
import os
from pathlib import Path
import sys
from typing import Callable, Dict, List, Optional, Set, Tuple

from mazegen import (
    Cell,
    Direction,
    MazeData,
    write_maze_to_file,
)

Palette = Tuple[Tuple[str, str], ...]

WALL_COLORS: Palette = (
    ("Cyan", "\033[36m"),
    ("Blue", "\033[34m"),
    ("Green", "\033[32m"),
    ("Yellow", "\033[33m"),
    ("Magenta", "\033[35m"),
    ("Red", "\033[31m"),
    ("White", "\033[37m"),
)

RESET = "\033[0m"
BOLD = "\033[1m"
GREEN_BOLD = "\033[1;92m"
RED_BOLD = "\033[1;91m"
YELLOW_BOLD = "\033[1;93m"

_LETTER_TO_DIRECTION: Dict[str, Direction] = {d.letter: d for d in Direction}

MOON = "🌑"
SUN = "🌕"


@dataclass
class VisualizerColors:
    # Görselleştiricinin anlık durumu: duvar rengi, 42 simgesi, yol.

    wall_color_idx: int = 0
    use_sun: bool = False  # False: 42 deseni ay, True: güneş
    show_path: bool = True


def _get_path_cells(entry: Cell, shortest_path: str) -> Set[Cell]:
    # En kısa yolun ürettiği hücreleri oluşturur.
    cells: Set[Cell] = {entry}
    curr = entry
    for letter in shortest_path:
        dr, dc = _LETTER_TO_DIRECTION[letter].step
        curr = (curr[0] + dr, curr[1] + dc)
        cells.add(curr)
    return cells


def _horizontal_line(row: List[int], side: Direction, wall_color: str) -> str:
    # hücrenin duvar çizgilerini üretir +---+
    parts: List[str] = []
    for value in row:
        parts.append("+")
        if value & int(side):
            parts.append(f"{wall_color}---{RESET}")
        else:
            parts.append("   ")
    parts.append("+")
    return "".join(parts)


def _cell_symbol(
    cell: Cell,
    data: MazeData,
    path_cells: Set[Cell],
    pattern_symbol: str,
) -> str:
    # hücrelerin içine yazılan şeyler belirlendi
    if cell == data.entry:
        return f"{GREEN_BOLD} M {RESET}"
    if cell == data.exit:
        return f"{RED_BOLD} M {RESET}"
    if cell in data.pattern_42_cells:
        return f" {pattern_symbol}"
    if cell in path_cells:
        return f"{YELLOW_BOLD} * {RESET}"
    return "   "


def render_maze_to_string(data: MazeData, state: VisualizerColors) -> str:
    # başlık kısmı
    wall_name, wall_color = WALL_COLORS[
        state.wall_color_idx % len(WALL_COLORS)
    ]
    pattern_symbol = SUN if state.use_sun else MOON
    pattern_name = "Sun" if state.use_sun else "Moon"
    path_cells = (
        _get_path_cells(data.entry, data.shortest_path)
        if state.show_path
        else set()
    )

    mode_str = "PERFECT" if data.is_perfect else "PAC-MAN"
    lines: List[str] = [
        f"{BOLD}=== A-Maze-Ing ({data.width}x{data.height}) | "
        f"Mode: {mode_str} | Seed: {data.seed} ==={RESET}",
        f"Path: {len(data.shortest_path)} steps | "
        f"Wall: {wall_name} | 42: {pattern_name}",
        "",
    ]

    grid = data.grid
    for r in range(data.height):
        lines.append(_horizontal_line(grid[r], Direction.NORTH, wall_color))

        row_parts: List[str] = []
        for c in range(data.width):
            if grid[r][c] & int(Direction.WEST):
                row_parts.append(f"{wall_color}|{RESET}")
            else:
                row_parts.append(" ")
            row_parts.append(
                _cell_symbol((r, c), data, path_cells, pattern_symbol)
            )

        # Satırdaki son hücrenin sağ sınırı
        if grid[r][data.width - 1] & int(Direction.EAST):
            row_parts.append(f"{wall_color}|{RESET}")
        else:
            row_parts.append(" ")
        lines.append("".join(row_parts))

    lines.append(
        _horizontal_line(grid[data.height - 1], Direction.SOUTH, wall_color)
    )

    lines.append("")
    lines.append(
        f"{BOLD}[R]{RESET} Re-generate | "
        f"{BOLD}[P]{RESET} Toggle Path | "
        f"{BOLD}[C]{RESET} Wall Color | "
        f"{BOLD}[4]{RESET} 42 Moon/Sun | "
        f"{BOLD}[M]{RESET} Mode | "
        f"{BOLD}[Q]{RESET} Quit"
    )
    return "\n".join(lines)


def _read_single_key() -> str:
    # Tek bir tuş vuruşunu Enter tuşuna basmadan okur.
    # q + Enter demeden sadece q ya bastık

    # termios/tty yalnızca Unix'te vardır; Windows'ta da
    # import edilebilsin diye burada içe aktardık.
    import termios
    import tty

    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        raw = os.read(fd, 8).decode("utf-8", errors="ignore")
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)

    if raw == "\x1b":
        return "q"
    if raw.startswith("\x1b"):
        return "\x1b"
    return raw[:1]


def run_visualizer(
    initial_data: MazeData,
    generator_factory: Callable[[bool, Optional[int]], MazeData],
    output_path: Optional[Path] = None,
) -> None:
    # Labirenti bir kez basar veya etkileşimli menüyü çalıştırır.
    data = initial_data  # ilk üretilen labirent
    state = VisualizerColors()
    curr_perfect = data.is_perfect
    curr_seed = data.seed

    if not sys.stdin.isatty():
        # Etkileşimli olmayan mod: bir kez çiz ve çık
        print(render_maze_to_string(data, state))
        return

    def rebuild() -> MazeData:
        # Mevcut mod ve seed ile yeni labirent üretip dosyaya yazar.
        new_data = generator_factory(curr_perfect, curr_seed)
        if output_path is not None:
            write_maze_to_file(new_data, output_path)
        return new_data

    while True:
        sys.stdout.write("\033[2J\033[H")
        sys.stdout.write(render_maze_to_string(data, state) + "\n")
        sys.stdout.flush()

        key = _read_single_key().lower()

        if not key or key in ("q", "\x03"):
            break
        if key == "r":
            if curr_seed is not None:
                curr_seed += 1
            data = rebuild()
        elif key == "p":
            state.show_path = not state.show_path
        elif key == "c":
            state.wall_color_idx = (
                state.wall_color_idx + 1
            ) % len(WALL_COLORS)
        elif key == "4":
            state.use_sun = not state.use_sun
        elif key == "m":
            curr_perfect = not curr_perfect
            data = rebuild()

    sys.stdout.write("\nGörüşürüüzzzz!\n")
    sys.stdout.flush()
