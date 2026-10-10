# ************************************************************************* #
#                                                                           #
#                                                      :::      ::::::::    #
#  config_parser.py                                  :+:      :+:    :+:    #
#                                                  +:+ +:+         +:+      #
#  By: mozay <mozay@student.42kocaeli.com.tr>    +#+  +:+       +#+         #
#                                              +#+#+#+#+#+   +#+            #
#  Created: 2026/09/12 15:40:59 by mozay           #+#    #+#               #
#  Updated: 2026/10/10 22:50:00 by mozay           ###   ########.fr        #
#                                                                           #
# ************************************************************************* #

from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Iterator, Optional, Tuple
from mazegen import Cell

Coordinate = Cell
MANDATORY_KEYS = {"WIDTH", "HEIGHT", "ENTRY", "EXIT", "OUTPUT_FILE", "PERFECT"}
MANDOTARY_KEYS = MANDATORY_KEYS


class ConfigError(Exception):
    """Yapılandırma dosyasındaki sözdizimi veya kural hataları."""

    pass


@dataclass(frozen=True)
class MazeConfig:
    """Ayrıştırılmış yapılandırma değerlerini tutan veri sınıfı."""

    width: int
    height: int
    entry: Coordinate
    exit: Coordinate
    output_file: str
    perfect: bool
    seed: Optional[int]
    extra: Dict[str, str] = field(default_factory=dict)


def read_lines(path: Path) -> Iterator[Tuple[int, str]]:
    """Dosyadan satır satır okur, yorumları ve boşlukları temizler."""
    try:
        with path.open("r", encoding="utf-8") as stream:
            for line_number, raw_line in enumerate(stream, start=1):
                without_comment = raw_line.split("#", 1)[0]
                stripped = without_comment.strip()
                if stripped:
                    yield line_number, stripped
    except FileNotFoundError as fnotf:
        raise ConfigError(f"Dosya bulunamadi {path}") from fnotf
    except OSError as os_err:
        raise ConfigError(
            f"Config dosyasi okunamadi '{path}': {os_err}"
        ) from os_err


def parse_line(line_number: int, line: str) -> Tuple[str, str]:
    """Tek bir KEY=VALUE satırını anahtar ve değer çiftine ayrıştırır."""
    if "=" not in line:
        raise ConfigError(
            f"Satır {line_number}: Yanlış syntax {line}. Beklenen KEY=VALUE"
        )
    key, value = line.split("=", 1)
    key = key.strip().upper()
    value = value.strip()
    if not key:
        raise ConfigError(
            f"Satır {line_number}: '=' öncesinde eksik key"
        )
    return key, value


def read_config_file(path: Path) -> Dict[str, str]:
    """Yapılandırma dosyasını okuyup anahtar-değer sözlüğü döndürür."""
    raw: Dict[str, str] = {}
    for line_number, line in read_lines(path):
        key, value = parse_line(line_number, line)
        if key in raw:
            raise ConfigError(f"Satır {line_number}: Çift key {key}")
        raw[key] = value

    missing = MANDATORY_KEYS - raw.keys()
    if missing:
        msg = ", ".join(sorted(missing))
        raise ConfigError(f"Missing config key(s): {msg}")
    return raw


def parse_int(key: str, value: str) -> int:
    """Pozitif tamsayı değerini ayrıştırır; geçersizse hata fırlatır."""
    try:
        number = int(value)
    except ValueError as v:
        raise ConfigError(f"{key} integer olmak zorunda") from v
    if number <= 0:
        raise ConfigError(f"{key} positif olmak zorunda")
    return number


def parse_seed(key: str, value: str) -> int:
    """Rastgelelik tohumunu (seed) ayrıştırır; negatif değer kabul etmez."""
    try:
        number = int(value)
    except ValueError as v:
        raise ConfigError(f"{key} integer olmak zorunda") from v
    if number < 0:
        raise ConfigError(f"{key} 0 dan büyük veya eşit olmak zorunda")
    return number


def parse_bool(key: str, value: str) -> bool:
    """Boolean değerini ayrıştırır; True veya False kabul eder."""
    normalized = value.strip().lower()
    if normalized in {"true", "yes", "1"}:
        return True
    if normalized in {"false", "no", "0"}:
        return False
    raise ConfigError(f"{key} bool olmak zorunda (True/False)")


def parse_coordinate(key: str, value: str) -> Coordinate:
    """x,y koordinat dizesini ayrıştırıp (satır, sütun) olarak döndürür."""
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
    """Yapılandırma dosyasını okuyup doğrulayarak MazeConfig oluşturur."""
    raw = read_config_file(path)

    width = parse_int("WIDTH", raw["WIDTH"])
    height = parse_int("HEIGHT", raw["HEIGHT"])
    if width < 2 or height < 2:
        raise ConfigError("WIDTH ve HEIGHT en az 2 olmalı")

    entry = parse_coordinate("ENTRY", raw["ENTRY"])
    exit_cell = parse_coordinate("EXIT", raw["EXIT"])

    if entry[0] >= height or entry[1] >= width:
        raise ConfigError(
            f"ENTRY koordinatları ({entry[1]},{entry[0]}) sınır dışı. "
            f"Labirent: {width}x{height}"
        )
    if exit_cell[0] >= height or exit_cell[1] >= width:
        ex_x, ex_y = exit_cell[1], exit_cell[0]
        raise ConfigError(
            f"EXIT koordinatları ({ex_x},{ex_y}) sınır dışı. "
            f"Labirent: {width}x{height}"
        )
    if entry == exit_cell:
        raise ConfigError("ENTRY ve EXIT koordinatları aynı olamaz")

    perfect = parse_bool("PERFECT", raw["PERFECT"])
    if not perfect and (width < 3 and height < 3):
        raise ConfigError(
            "PERFECT=False durumunda labirent boyutu en az 2x3 veya 3x2 "
            "olmalıdır (2x2 desteklenmez)."
        )

    output_file = raw["OUTPUT_FILE"]
    if not output_file:
        raise ConfigError("OUTPUT_FILE boş olamaz")

    seed: Optional[int] = None
    if raw.get("SEED", "") != "":
        seed = parse_seed("SEED", raw["SEED"])

    unknown_keys = MANDATORY_KEYS | {"SEED"}
    extra = {
        key: value for key, value in raw.items() if key not in unknown_keys
    }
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
