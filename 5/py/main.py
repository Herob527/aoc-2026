import dataclasses
from abc import ABC, abstractmethod
from math import floor
from pathlib import Path
from re import subn

PATH_TO_INPUT = Path("../input/input.txt")

WILDCARD = "_"


class BaseInstructionHandler(ABC):
    template = ""

    @classmethod
    @abstractmethod
    def process(cls, value: int, input: str) -> int:
        pass


class NumberInstructionHandler(BaseInstructionHandler):
    template = f"[{WILDCARD}]"

    @staticmethod
    def _parse(input: str) -> int:
        return int(input[1])

    @classmethod
    def process(cls, value: int, input: str) -> int:
        parsed = cls._parse(input)
        if value == 0:
            return parsed
        return int(f"{value}{parsed}")


class StarInstructionHandler(BaseInstructionHandler):
    template = f"[*{WILDCARD}]"

    @staticmethod
    def _parse(input: str) -> int:
        return int(input.replace("[", "").replace("]", "").replace("*", ""))

    @classmethod
    def process(cls, value: int, input: str) -> int:
        parsed = cls._parse(input)
        return value * parsed


class SlashInstructionHandler(BaseInstructionHandler):
    template = f"[/{WILDCARD}]"

    @staticmethod
    def _parse(input: str) -> int:
        return int(input.replace("[", "").replace("]", "").replace("/", ""))

    @classmethod
    def process(cls, value: int, input: str) -> int:
        parsed = cls._parse(input)
        return floor(value / parsed)


class TransformInstructionHandler(BaseInstructionHandler):
    template = f"[{WILDCARD}->{WILDCARD}]"

    @staticmethod
    def _parse(input: str) -> tuple[int, int]:
        von, zu = (int(i) for i in input.strip("[]").split("->"))

        return (von, zu)

    @classmethod
    def process(cls, value: int, input: str) -> int:
        von, zu = cls._parse(input)

        return int(str(value).replace(str(von), str(zu)))


class OctInstructionHandler(BaseInstructionHandler):
    template = "[oct]"

    def process(cls, value: int, input: str) -> int:
        octal = oct(value)[2:]
        return int(octal)


class BackspaceInstructionHandler(BaseInstructionHandler):
    template = "[bksp]"

    @classmethod
    def process(cls, value: int, input: str) -> int:
        if value < 10:
            return value
        stringified = str(value)
        parsed = stringified[: len(stringified) - 1]
        return int(parsed)


mapping = {
    NumberInstructionHandler.template: NumberInstructionHandler(),
    StarInstructionHandler.template: StarInstructionHandler(),
    SlashInstructionHandler.template: SlashInstructionHandler(),
    TransformInstructionHandler.template: TransformInstructionHandler(),
    OctInstructionHandler.template: OctInstructionHandler(),
    BackspaceInstructionHandler.template: BackspaceInstructionHandler(),
}


def task_1(buttons: str):
    value = 0
    split = [(i, subn(r"\d+", WILDCARD, i)[0]) for i in buttons.split(" ")]
    for instruction, template in split:
        value = mapping[template].process(value, instruction)

    print(value)


def main():
    task_1(PATH_TO_INPUT.read_text().strip())


if __name__ == "__main__":
    main()
