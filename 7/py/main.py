from typing import override
from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path

PATH_TO_FILE = Path("../input/input.txt")

NAME_WILDCARD = ">"
OPERATOR_WILDCARD = "<"
NUMBER_WILDCARD = "?"
REF_WILDCARD = ":"


@dataclass
class Coordinates:
    x: int
    y: int


class Instruction(ABC):
    @property
    @abstractmethod
    def name(self):
        pass

    @property
    @abstractmethod
    def template(self):
        pass

    @classmethod
    @abstractmethod
    def parse(cls, val: str) -> Instruction:
        pass


@dataclass
class AtInstruction(Instruction):
    name: str
    position: Coordinates
    template = f"{NAME_WILDCARD} is at {NUMBER_WILDCARD},{NUMBER_WILDCARD}"

    @classmethod
    def parse(cls, val: str):
        print(val)


@dataclass
class OffsetInstruction(Instruction):
    ref: str
    name: str
    offset: Coordinates
    template = f"{NAME_WILDCARD} is {OPERATOR_WILDCARD}{NUMBER_WILDCARD},{OPERATOR_WILDCARD}{NUMBER_WILDCARD} from {REF_WILDCARD}"

    @classmethod
    def parse(cls, val: str):
        print(val)


@dataclass
class BetweenInstruction(Instruction):
    refs: list[str]
    template = f"{NAME_WILDCARD} is between {REF_WILDCARD} and {REF_WILDCARD}"

    @classmethod
    def parse(cls, val: str):
        print(val)


def task(input: str) -> Coordinates:
    pass


def main():
    input = PATH_TO_FILE.read_text().strip()
    return task(input)


if __name__ == "__main__":
    print(main())
