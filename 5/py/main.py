import itertools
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
    split = {(i, subn(r"\d+", WILDCARD, i)[0]) for i in buttons.split(" ")}
    values = set()
    max_presses = 3

    for presses in range(max_presses + 1):
        for products in itertools.product(split, repeat=presses):
            value = 0

            for product in products:
                input, template = product
                result = mapping[template].process(value, input)
                value = result

            values.add(value)

    return sum(values)


def main():
    res = task_1(PATH_TO_INPUT.read_text().strip())

    # assert res > 7072, f"{res} is too low"
    # assert res > 18215, f"{res} is too low"
    # assert res > 900419, f"{res} is too low"
    # assert res == 4268, f"{res} is not equal to 4268"
    # assert res == 35332647, f"{res} is not equal to 35332647"

    print(res)


if __name__ == "__main__":
    main()
