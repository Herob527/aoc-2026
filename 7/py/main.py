import string
from typing import override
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


def tokenize(line: str):
    return line.split(" ")


@dataclass
class Coordinates:
    x: int
    y: int


class Instruction(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @property
    @abstractmethod
    def template(self) -> str:
        pass

    @classmethod
    @abstractmethod
    def parse(cls, val: str) -> Instruction:
        pass


@dataclass
class AtInstruction(Instruction):
    name: str = ""
    position: Coordinates = field(default_factory=Coordinates)
    template = tokenize(
        f"{NameWildcard.value} is at {NumberWildcard.value},{NumberWildcard.value}"
    )

    @classmethod
    def parse(cls, val: str):
        tokenized = tokenize(val)


@dataclass
class OffsetInstruction(Instruction):
    ref: str = ""
    name: str = ""
    position: Coordinates = field(default_factory=Coordinates)
    template = tokenize(
        f"{NameWildcard.value} is {SignWildcard.value}{NumberWildcard.value},{SignWildcard.value}{NumberWildcard.value} from {RefWildcard.value}"
    )

    @classmethod
    def parse(cls, val: str):
        tokenized = tokenize(val)
        for index, i in enumerate(cls.template):
            print(i)


@dataclass
class BetweenInstruction(Instruction):
    refs: list[str] = field(default_factory=list)
    template = tokenize(
        f"{RefWildcard.value} is between {RefWildcard.value} and {RefWildcard.value}"
    )

    @classmethod
    def parse(cls, val: str):
        tokenized = tokenize(val)


def task(input: str) -> Coordinates:
    for i in input.splitlines():
        result = [j.parse(i) for j in Instruction.__subclasses__()]

    pass


def main():
    input = PATH_TO_FILE.read_text().strip()
    return task(input)


if __name__ == "__main__":
    print(main())
