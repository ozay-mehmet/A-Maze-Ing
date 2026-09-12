# ************************************************************************* #
#                                                                           #
#                                                      :::      ::::::::    #
#  config_parser.py                                  :+:      :+:    :+:    #
#                                                  +:+ +:+         +:+      #
#  By: mozay <mozay@student.42kocaeli.com.tr>    +#+  +:+       +#+         #
#                                              +#+#+#+#+#+   +#+            #
#  Created: 2026/09/12 15:40:59 by mozay           #+#    #+#               #
#  Updated: 2026/09/12 18:13:49 by mozay           ###   ########.fr        #
#                                                                           #
# ************************************************************************* #

from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Iterator, Optional, Tuple
from mazegen import Cell

Coordinate = Cell
MANDOTARY_KEYS = {"WIDTH", "HEIGHT", "ENTRY", "EXIT", "OUTPUT_FILE", "PERFECT"}


class ConfigError(Exception):
    pass


@dataclass(frozen=True)
class MazeConfig:
    width: int
    height: int
    entry: Coordinate
    exit: Coordinate
    output_file: str
    perfect: bool
    seed: Optional[int]
    extra: Dict[str, str] = field(default_factory=dict)


def read_lines(path: Path) -> Iterator[Tuple[int, str]]:
    try:
        with path.open("r", encoding="utf-8") as stream:
            for line_number, raw_line in enumerate(stream, start=1):
                without_comment = raw_line.split("#", 1)[0]
                stripped = without_comment.strip()
                if stripped:
                    yield line_number, stripped

    # from yapısı hatayı fırlatır ama bunun asıl sebebinin FileNotFoundError
    # olduğunu bildirir. (istisna zincirleme)
    except FileNotFoundError as fnotf:
        raise ConfigError(f"Dosya bulunamadi {path}") from fnotf
    except OSError as os:
        raise ConfigError(
            f"Config dosyasi okunamadi '{path}': {os}") from os


def parse_line(line_number: int, line: str) -> Tuple[str, str]:
    if "=" not in line:
        raise ConfigError(
            f"Satır {line_number}: Yanlış syntax {line}"
            f"Beklenen KEY=VALUE"
        )
    key, value = line.split("=", 1)
    key = key.strip().upper()
    value = value.strip()
    if not key:
        raise ConfigError(
            f"Satır {line_number}: '=' öncesinde eksik key")
    return key, value


def read_config_file(path: Path) -> Dict[str, str]:
    raw: Dict[str, str] = {}
    for line_number, line in read_lines(path):
        key, value = parse_line(line_number, line)
        if key in raw:
            raise ConfigError(f"Satır {line_number}: Çift key {key}")
        raw[key] = value

    missing = MANDOTARY_KEYS - raw.keys()
    if missing:
        raise ConfigError("Beklenen config key" + ", ".join(sorted(missing)))
    return raw


def parse_int(key: str, value: str) -> int:
    try:
        number = int(value)
    except ValueError as v:
        raise ConfigError(f"{key} integer olmak zorunda") from v
    if number <= 0:
        raise ConfigError(f"{key} positif olmak zorunda")
    return number


def parse_seed(key: str, value: str) -> int:
    try:
        number = int(value)
    except ValueError as v:
        raise ConfigError(f"{key} integer olmak zorunda") from v
    if number < 0:
        raise ConfigError(f"{key} 0 dan büyük veya eşit olmak zorunda")
    return number


def parse_bool(key: str, value: str) -> bool:
    normalized = value.strip().lower()
    if normalized in {"true", "yes", "1"}:
        return True
    if normalized in {"false", "no", "0"}:
        return False
    raise ConfigError(f"{key} bool olmak zorunda (True/False)")


def parse_coordinate(key: str, value: str) -> Coordinate:
    parts = value.split(",")
    if len(parts) != 2:
        raise ConfigError(f"{key} x, y formatında olmalı (2,3) gibi")
    x_text, y_text = parts
    try:
        x, y = int(x_text.strip()), int(y_text.strip())
    except ValueError as v:
        raise ConfigError(f"{key} integer olmak zorunda") from v
    if x < 0 or y < 0:
        raise ConfigError(f"{key} negatif olmamalı")
    return y, x


def load_config(path: Path) -> MazeConfig:
    raw = read_config_file(path)

    width = parse_int("WIDTH", raw["WIDTH"])
    height = parse_int("HEIGHT", raw["HEIGHT"])
    entry = parse_coordinate("ENTRY", raw["ENTRY"])
    exit_cell = parse_coordinate("EXIT", raw["EXIT"])
    perfect = parse_bool("PERFECT", raw["PERFECT"])

    output_file = raw["OUTPUT_FILE"]
    if not output_file:
        raise ConfigError("OUTPUT_FILE boş olmamalı")

    seed: Optional[int] = None
    if raw.get("SEED", "") != "":
        seed = parse_seed("SEED", raw["SEED"])

    unknown_keys = MANDOTARY_KEYS | {"SEED"}
    extra = {
        key: value for key, value in raw.items() if key not in unknown_keys}
    return MazeConfig(
        width=width,
        height=height,
        entry=entry,
        exit=exit_cell,
        output_file=output_file,
        perfect=perfect,
        seed=seed,
        extra=extra,
    )
