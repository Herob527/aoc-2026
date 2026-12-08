from dataclasses import dataclass
from pathlib import Path

PATH_TO_FILE = Path("../input/input.txt")


@dataclass
class Coordinates:
    x: int
    y: int


def task(input: str) -> Coordinates:
    pass


def main():
    input = PATH_TO_FILE.read_text().strip()
    return task(input)


if __name__ == "__main__":
    print(main())
