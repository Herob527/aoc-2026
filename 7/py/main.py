import re
import string
from typing import override, Self, ClassVar
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path

PATH_TO_FILE = Path("../input/input.txt")


class Wildcard(ABC):
    @property
    @abstractmethod
    def value(self):
        pass

    @property
    @abstractmethod
    def expected_characters(self) -> str:
        pass


@dataclass(frozen=True)
class NameWildcard(Wildcard):
    value = ">"
    expected_characters = string.ascii_uppercase


@dataclass(frozen=True)
class SignWildcard(Wildcard):
    value = "<"
    expected_characters = "-+"


@dataclass(frozen=True)
class NumberWildcard(Wildcard):
    value = "?"
    expected_characters = string.digits


@dataclass(frozen=True)
class RefWildcard(Wildcard):
    value = ":"
    expected_characters = string.ascii_uppercase


def tokenize(line: str) -> list[str]:
    return re.split(r"[ ,]", line)


@dataclass
class Coordinates:
    x: int
    y: int


class Instruction:

    template: ClassVar[list[str]]

    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @classmethod
    def parse(cls, val: str) -> Self:
        tokenized = tokenize(val)
        template = cls.template
        print(template)
        found_tokens = []
        for index, i in enumerate(template):
            token = tokenized[index]
            print(token)
        pass


@dataclass
class AtInstruction(Instruction):
    name: str = ""
    position: Coordinates = field(default_factory=Coordinates)
    template: ClassVar[list[str]] = tokenize(
        f"{NameWildcard.value} is at {NumberWildcard.value},{NumberWildcard.value}"
    )


@dataclass
class OffsetInstruction(Instruction):
    ref: str = ""
    name: str = ""
    position: Coordinates = field(default_factory=Coordinates)
    template: ClassVar[list[str]] = tokenize(
        f"{NameWildcard.value} is {SignWildcard.value}{NumberWildcard.value},{SignWildcard.value}{NumberWildcard.value} from {RefWildcard.value}"
    )


@dataclass
class BetweenInstruction(Instruction):
    refs: list[str] = field(default_factory=list)
    template: ClassVar[list[str]] = tokenize(
        f"{RefWildcard.value} is between {RefWildcard.value} and {RefWildcard.value}"
    )


def task(input: str) -> Coordinates:

    for line in input.splitlines():
        results = [
            instruction.parse(line) for instruction in Instruction.__subclasses__()
        ]

    pass


def main():
    input = PATH_TO_FILE.read_text().strip()
    return task(input)


if __name__ == "__main__":
    print(main())
