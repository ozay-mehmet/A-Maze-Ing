from dataclasses import dataclass
from enum import IntFlag
from typing import Dict, List, Tuple

Cell = Tuple[int, int]


class Direction(IntFlag):
    NORTH = 1
    EAST = 2
    SOUTH = 4
    WEST = 8

    @property
    def opposite(self) -> "Direction":
        return _OPPOSITE[self]

    @property
    def step(self) -> Cell:
        return _STEP[self]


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

ALL_WALLS = Direction.NORTH | Direction.EAST | Direction.SOUTH | Direction.WEST


@dataclass(frozen=True)
class MazeData:
    width: int
    height: int
    entry: Cell
    exit: Cell
    grid: List[List[int]]


class MazeGenerator:

    def __init__(self, width: int, height: int,
                 entry: Cell, exit: Cell) -> None:
        self.width = width
        self.height = height
        self.entry = entry
        self.exit = exit
        self._validate_dimensions()
        self.grid: List[List[int]] = [
            [int(ALL_WALLS)] * self.width for _ in range(self.height)
        ]

    def _in_bounds(self, cell: Cell) -> bool:
        return 0 <= cell[0] < self.height and 0 <= cell[1] < self.width

    def _validate_dimensions(self) -> None:
        if self.width < 2 or self.height < 2:
            raise ValueError("WIDTH ve HEIGHT en az 2 olmalı.")
        if not self._in_bounds(self.entry):
            raise ValueError("ENTRY labirentin dışında.")
        if not self._in_bounds(self.exit):
            raise ValueError("EXIT labirentin dışında.")
        if self.entry == self.exit:
            raise ValueError("ENTRY ve EXIT aynı hücre olamaz.")

    def generate(self) -> MazeData:
        return MazeData(
            width=self.width,
            height=self.height,
            grid=self.grid,
            entry=self.entry,
            exit=self.exit,
        )


def main() -> None:
    gen = MazeGenerator(width=10, height=10, entry=(0, 0), exit=(9, 9))
    data = gen.generate()
    for row in data.grid:
        print(row)


if __name__ == "__main__":
    try:
        main()
    except ValueError as e:
        print(f"Error: {e}")
