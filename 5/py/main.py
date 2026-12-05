import dataclasses
import itertools
from abc import ABC, abstractmethod
from math import floor
from pathlib import Path
from re import subn
from os import environ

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


mapping: dict[str, BaseInstructionHandler] = {
    NumberInstructionHandler.template: NumberInstructionHandler(),
    BackspaceInstructionHandler.template: BackspaceInstructionHandler(),
    StarInstructionHandler.template: StarInstructionHandler(),
    SlashInstructionHandler.template: SlashInstructionHandler(),
    TransformInstructionHandler.template: TransformInstructionHandler(),
    OctInstructionHandler.template: OctInstructionHandler(),
}


@dataclasses.dataclass(frozen=True)
class SplitItem:
    input: str
    template: str
    handler: BaseInstructionHandler


def task(buttons: str, max_presses: int | None = None, max_value: int | None = None):
    presses_count = max_presses
    vals = buttons.split(" ")

    split = {
        SplitItem(
            i,
            subn(r"\d+", WILDCARD, i)[0],
            handler=mapping[subn(r"\d+", WILDCARD, i)[0]],
        )
        for i in vals
    }
    values = set()
    if presses_count is None:
        presses_count = len(split)
    numbers = {i for i in split if i.template == NumberInstructionHandler.template}
    changers = {
        i
        for i in split
        if i.template == TransformInstructionHandler.template and i.input[:2] == "[0"
    }
    firsts = {*numbers, *changers}

    for presses in range(presses_count + 1):
        for products in itertools.product(split, repeat=presses):
            value = 0

            for product in products:
                result = product.handler.process(value, product.input)

                if max_value is not None and result > max_value:
                    break
                value = result

            values.add(value)

    return sum(values)


def main():
    data = PATH_TO_INPUT.read_text().strip()
    print("Working on it")
    task_1 = task(data, max_presses=3)
    print(task_1)
    task_2 = task(data, max_value=9999)
    print(task_2)

    correct_answer = environ.get("PART_1")
    assert task_1 > 7072, f"{task_1} is too low"
    assert task_1 > 18215, f"{task_1} is too low"
    if correct_answer is not None:
        assert task_1 == int(correct_answer), f"{task_1} is invalid"
    # assert res > 900419, f"{res} is too low"
    # assert res == 4268, f"{res} is not equal to 4268"
    # assert res == 35332647, f"{res} is not equal to 35332647"

    print(task_1)


if __name__ == "__main__":
    main()
