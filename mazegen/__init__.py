"""Mazegen paketi - Labirent üretimi ve çözümü kütüphanesi.

Bu paket, hem mükemmel hem de döngülü (Pac-Man stili) labirentler
üretmek ve en kısa yolu çözmek için gerekli sınıfları sunar.
"""

from .mazegen import (
    Cell,
    Direction,
    MazeData,
    MazeGenerator,
    write_maze_to_file,
)

__all__ = [
    "Cell",
    "Direction",
    "MazeData",
    "MazeGenerator",
    "write_maze_to_file",
]
