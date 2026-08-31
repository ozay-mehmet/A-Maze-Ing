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
