from __future__ import annotations
from collections import deque
from dataclasses import dataclass
from enum import IntFlag
from pathlib import Path
import random
import sys
from typing import Dict, List, Optional, Set, Tuple

Cell = Tuple[int, int]


class Direction(IntFlag):
    """Labirent hücrelerindeki duvar yönlerini ve bitmasklerini temsil eder."""

    NORTH = 1
    EAST = 2
    SOUTH = 4
    WEST = 8

    @property
    def opposite(self) -> "Direction":
        """Mevcut yönün karşıt yönünü döndürür."""
        return _OPPOSITE[self]

    @property
    def step(self) -> Cell:
        """Yönün koordinat değişimini (satır_farkı, sütun_farkı) döndürür."""
        return _STEP[self]

    @property
    def letter(self) -> str:
        """Yönün karakter karşılığını ('N', 'E', 'S', 'W') döndürür."""
        return _LETTER[self]


_OPPOSITE: Dict[Direction, Direction] = {
    Direction.NORTH: Direction.SOUTH,
    Direction.SOUTH: Direction.NORTH,
    Direction.EAST: Direction.WEST,
    Direction.WEST: Direction.EAST,
}

_STEP: Dict[Direction, Cell] = {
    Direction.NORTH: (-1, 0),
    Direction.EAST: (0, 1),
    Direction.SOUTH: (1, 0),
    Direction.WEST: (0, -1),
}

_LETTER: Dict[Direction, str] = {
    Direction.NORTH: "N",
    Direction.EAST: "E",
    Direction.SOUTH: "S",
    Direction.WEST: "W",
}

ALL_WALLS = Direction.NORTH | Direction.EAST | Direction.SOUTH | Direction.WEST

PATTERN_42: Tuple[str, ...] = (
    "1010111",
    "1010001",
    "1110111",
    "0010100",
    "0010111",
)
PATTERN_HEIGHT = 5
PATTERN_WIDTH = 7


@dataclass(frozen=True)
class MazeData:
    """Üretilen labirentin tüm verilerini ve çözümünü saklayan veri sınıfı."""

    width: int
    height: int
    entry: Cell
    exit: Cell
    grid: List[List[int]]
    seed: Optional[int]
    is_perfect: bool
    shortest_path: str
    pattern_42_cells: Set[Cell]

    def hex_lines(self) -> List[str]:
        """Hücrelerin heksadesimal dizilerini satır satır döndürür."""
        return ["".join(f"{val:X}" for val in row) for row in self.grid]

    def footer_lines(self) -> List[str]:
        """Giriş, çıkış ve en kısa yol alt bilgi satırlarını döndürür."""
        return [
            f"{self.entry[1]},{self.entry[0]}",
            f"{self.exit[1]},{self.exit[0]}",
            self.shortest_path,
        ]


class MazeGenerator:
    """Rastgele labirent üretimi ve en kısa yol çözümünü yöneten sınıf."""

    def __init__(
        self,
        width: int,
        height: int,
        entry: Cell,
        exit: Cell,
        perfect: bool = False,
        seed: Optional[int] = None,
    ) -> None:
        """Labirent üreticiyi verilen boyut ve parametrelerle başlatır."""
        self.width = width
        self.height = height
        self.entry = entry
        self.exit = exit
        self.perfect = perfect
        self.seed = seed
        self.rng = random.Random(seed)

        self._validate_dimensions()
        self.grid: List[List[int]] = [
            [int(ALL_WALLS)] * self.width for _ in range(self.height)
        ]
        self.pattern_42_cells: Set[Cell] = set()

    def _in_bounds(self, cell: Cell) -> bool:
        """Hücrenin labirent sınırları içinde olup olmadığını doğrular."""
        return 0 <= cell[0] < self.height and 0 <= cell[1] < self.width

    def _validate_dimensions(self) -> None:
        """Labirent boyutlarını ve giriş/çıkış koordinatlarını doğrular."""
        if self.width < 2 or self.height < 2:
            raise ValueError("WIDTH and HEIGHT must be at least 2.")
        if not self.perfect and (self.width < 3 and self.height < 3):
            raise ValueError(
                "PERFECT=False durumunda labirent boyutu en az 2x3 veya 3x2 "
                "olmalıdır (2x2 desteklenmez)."
            )
        if not self._in_bounds(self.entry):
            raise ValueError("ENTRY coordinates are outside the maze bounds.")
        if not self._in_bounds(self.exit):
            raise ValueError("EXIT coordinates are outside the maze bounds.")
        if self.entry == self.exit:
            raise ValueError("ENTRY and EXIT cannot be the same cell.")

    def _try_place_42_pattern(self) -> None:
        """Merkeze '42' desenini yerleştirmeyi dener; sığmazsa uyarır."""
        if self.width < PATTERN_WIDTH + 2 or self.height < PATTERN_HEIGHT + 2:
            sys.stderr.write(
                "Error: Maze size does not allow the '42' pattern.\n"
            )
            return

        start_r = (self.height - PATTERN_HEIGHT) // 2
        start_c = (self.width - PATTERN_WIDTH) // 2

        candidate_cells: Set[Cell] = set()
        for r_offset, row_str in enumerate(PATTERN_42):
            for c_offset, char in enumerate(row_str):
                if char == "1":
                    candidate_cells.add(
                        (start_r + r_offset, start_c + c_offset)
                    )

        if self.entry in candidate_cells or self.exit in candidate_cells:
            sys.stderr.write(
                "Error: Maze size does not allow the '42' pattern.\n"
            )
            return

        if not self._check_connectivity_without(candidate_cells):
            sys.stderr.write(
                "Error: Maze size does not allow the '42' pattern.\n"
            )
            return

        self.pattern_42_cells = candidate_cells
        for r, c in self.pattern_42_cells:
            self.grid[r][c] = int(ALL_WALLS)

    def _check_connectivity_without(self, blocked: Set[Cell]) -> bool:
        """Engellenen hücreler dışındaki hücrelerin erişimini denetler."""
        total_passable = self.width * self.height - len(blocked)
        if total_passable <= 0:
            return False

        start = self.entry if self.entry not in blocked else None
        if start is None:
            return False

        visited: Set[Cell] = {start}
        queue: deque[Cell] = deque([start])

        while queue:
            curr_r, curr_c = queue.popleft()
            for direction in (
                Direction.NORTH,
                Direction.EAST,
                Direction.SOUTH,
                Direction.WEST,
            ):
                dr, dc = direction.step
                nr, nc = curr_r + dr, curr_c + dc
                neighbor = (nr, nc)
                if (
                    self._in_bounds(neighbor)
                    and neighbor not in blocked
                    and neighbor not in visited
                ):
                    visited.add(neighbor)
                    queue.append(neighbor)

        return len(visited) == total_passable

    def _open_wall(
        self, cell1: Cell, cell2: Cell, direction: Direction
    ) -> None:
        """İki komşu hücre arasındaki ortak duvarı kaldırır."""
        r1, c1 = cell1
        r2, c2 = cell2
        self.grid[r1][c1] &= ~int(direction)
        self.grid[r2][c2] &= ~int(direction.opposite)

    def _generate_spanning_tree(self) -> None:
        """DFS (Recursive Backtracker) ile labirent ağacını oluşturur."""
        visited: Set[Cell] = set(self.pattern_42_cells)
        stack: List[Cell] = [self.entry]
        visited.add(self.entry)

        directions = [
            Direction.NORTH,
            Direction.EAST,
            Direction.SOUTH,
            Direction.WEST,
        ]

        while stack:
            curr = stack[-1]
            cr, cc = curr

            unvisited_neighbors: List[Tuple[Cell, Direction]] = []
            for direction in directions:
                dr, dc = direction.step
                nr, nc = cr + dr, cc + dc
                neighbor = (nr, nc)
                if self._in_bounds(neighbor) and neighbor not in visited:
                    unvisited_neighbors.append((neighbor, direction))

            if unvisited_neighbors:
                neighbor, direction = self.rng.choice(unvisited_neighbors)
                self._open_wall(curr, neighbor, direction)
                visited.add(neighbor)
                stack.append(neighbor)
            else:
                stack.pop()

    def _would_create_3x3_open(
        self, cell1: Cell, cell2: Cell, direction: Direction
    ) -> bool:
        """Açılan duvarın 3x3 açık alan yaratıp yaratmayacağını test eder."""
        r1, c1 = cell1
        r2, c2 = cell2

        self.grid[r1][c1] &= ~int(direction)
        self.grid[r2][c2] &= ~int(direction.opposite)

        creates_3x3 = False
        min_r = max(0, max(r1, r2) - 2)
        max_r = min(self.height - 3, min(r1, r2))
        min_c = max(0, max(c1, c2) - 2)
        max_c = min(self.width - 3, min(c1, c2))

        for top in range(min_r, max_r + 1):
            for left in range(min_c, max_c + 1):
                if self._is_block_3x3_open(top, left):
                    creates_3x3 = True
                    break
            if creates_3x3:
                break

        self.grid[r1][c1] |= int(direction)
        self.grid[r2][c2] |= int(direction.opposite)

        return creates_3x3

    def _is_block_3x3_open(self, top: int, left: int) -> bool:
        """Sol-üstü verilen 3x3 bloğun tamamen duvarsızlığını denetler."""
        for r in range(top, top + 3):
            for c in range(left, left + 2):
                if self.grid[r][c] & int(Direction.EAST):
                    return False

        for r in range(top, top + 2):
            for c in range(left, left + 3):
                if self.grid[r][c] & int(Direction.SOUTH):
                    return False

        return True

    def _ensure_open_corners_and_center(self) -> None:
        """Pac-Man modunda köşe ve merkez hücreleri açık koridor yapar."""
        corners = [
            ((0, 0), [Direction.SOUTH, Direction.EAST]),
            ((0, self.width - 1), [Direction.SOUTH, Direction.WEST]),
            ((self.height - 1, 0), [Direction.NORTH, Direction.EAST]),
            (
                (self.height - 1, self.width - 1),
                [Direction.NORTH, Direction.WEST],
            ),
        ]

        for corner, target_dirs in corners:
            if corner in self.pattern_42_cells:
                continue
            cr, cc = corner
            for direction in target_dirs:
                dr, dc = direction.step
                nr, nc = cr + dr, cc + dc
                neighbor = (nr, nc)
                if (
                    self._in_bounds(neighbor)
                    and neighbor not in self.pattern_42_cells
                    and (self.grid[cr][cc] & int(direction))
                ):
                    if not self._would_create_3x3_open(
                        corner, neighbor, direction
                    ):
                        self._open_wall(corner, neighbor, direction)

        center = (self.height // 2, self.width // 2)
        if center not in self.pattern_42_cells:
            cr, cc = center
            for direction in (
                Direction.EAST,
                Direction.SOUTH,
                Direction.WEST,
                Direction.NORTH,
            ):
                dr, dc = direction.step
                nr, nc = cr + dr, cc + dc
                neighbor = (nr, nc)
                if (
                    self._in_bounds(neighbor)
                    and neighbor not in self.pattern_42_cells
                    and (self.grid[cr][cc] & int(direction))
                ):
                    if not self._would_create_3x3_open(
                        center, neighbor, direction
                    ):
                        self._open_wall(center, neighbor, direction)

    def _count_walls(self, cell: Cell) -> int:
        """Hücrenin etrafındaki kapalı duvar sayısını hesaplar."""
        r, c = cell
        val = self.grid[r][c]
        return (
            bool(val & int(Direction.NORTH))
            + bool(val & int(Direction.EAST))
            + bool(val & int(Direction.SOUTH))
            + bool(val & int(Direction.WEST))
        )

    def _eliminate_dead_ends(self) -> None:
        """Pac-Man modunda ölü noktaları kaldırarak döngüler açar."""
        directions = [
            Direction.NORTH,
            Direction.EAST,
            Direction.SOUTH,
            Direction.WEST,
        ]

        max_passes = 10
        for _ in range(max_passes):
            dead_ends: List[Cell] = []
            for r in range(self.height):
                for c in range(self.width):
                    cell = (r, c)
                    if cell in self.pattern_42_cells:
                        continue
                    if self._count_walls(cell) >= 3:
                        dead_ends.append(cell)

            if not dead_ends:
                break

            self.rng.shuffle(dead_ends)
            changed = False
            for cell in dead_ends:
                if self._count_walls(cell) < 3:
                    continue
                cr, cc = cell
                candidates: List[Tuple[Cell, Direction]] = []
                for direction in directions:
                    if self.grid[cr][cc] & int(direction):
                        dr, dc = direction.step
                        nr, nc = cr + dr, cc + dc
                        neighbor = (nr, nc)
                        if (
                            self._in_bounds(neighbor)
                            and neighbor not in self.pattern_42_cells
                        ):
                            if not self._would_create_3x3_open(
                                cell, neighbor, direction
                            ):
                                candidates.append((neighbor, direction))

                if candidates:
                    chosen_neighbor, chosen_dir = self.rng.choice(candidates)
                    self._open_wall(cell, chosen_neighbor, chosen_dir)
                    changed = True

            if not changed:
                break

    def solve_shortest_path(self) -> str:
        """Girişten çıkışa giden en kısa yolu BFS algoritması ile bulur."""
        if self.entry == self.exit:
            return ""

        queue: deque[Cell] = deque([self.entry])
        visited: Set[Cell] = {self.entry}
        parent: Dict[Cell, Tuple[Cell, str]] = {}

        directions = (
            Direction.NORTH,
            Direction.EAST,
            Direction.SOUTH,
            Direction.WEST,
        )

        found = False
        while queue:
            curr = queue.popleft()
            if curr == self.exit:
                found = True
                break

            cr, cc = curr
            for direction in directions:
                if not (self.grid[cr][cc] & int(direction)):
                    dr, dc = direction.step
                    nr, nc = cr + dr, cc + dc
                    neighbor = (nr, nc)
                    if neighbor not in visited and self._in_bounds(neighbor):
                        visited.add(neighbor)
                        parent[neighbor] = (curr, direction.letter)
                        queue.append(neighbor)

        if not found:
            return ""

        path_dirs: List[str] = []
        curr_trace = self.exit
        while curr_trace != self.entry:
            curr_trace, letter = parent[curr_trace]
            path_dirs.append(letter)

        path_dirs.reverse()
        return "".join(path_dirs)

    def generate(self) -> MazeData:
        """Labirenti üretir, çözer ve sonuç verilerini döndürür."""
        self._try_place_42_pattern()
        self._generate_spanning_tree()

        if not self.perfect:
            self._ensure_open_corners_and_center()
            self._eliminate_dead_ends()

        path_str = self.solve_shortest_path()

        return MazeData(
            width=self.width,
            height=self.height,
            entry=self.entry,
            exit=self.exit,
            grid=[row[:] for row in self.grid],
            seed=self.seed,
            is_perfect=self.perfect,
            shortest_path=path_str,
            pattern_42_cells=set(self.pattern_42_cells),
        )


def write_maze_to_file(data: MazeData, output_path: Path) -> None:
    """Üretilen labirenti ve çözüm bilgisini dosyaya kaydeder."""
    with output_path.open("w", encoding="utf-8") as f:
        for row in data.grid:
            line = "".join(f"{val:X}" for val in row)
            f.write(f"{line}\n")

        f.write("\n")
        f.write(f"{data.entry[1]},{data.entry[0]}\n")
        f.write(f"{data.exit[1]},{data.exit[0]}\n")
        f.write(f"{data.shortest_path}\n")
