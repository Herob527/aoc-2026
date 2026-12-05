from typing import TypedDict
from numbers import Number
from collections import deque
import dataclasses
import itertools
from abc import ABC, abstractmethod
from math import floor
from os import environ
from pathlib import Path
from re import subn

from dotenv import load_dotenv

load_dotenv()


@dataclasses.dataclass()
class InputPath:
    path: Path
    answer: int | None = None
    max_presses: int | None = None
    max_value: int | None = None


inputs_paths: dict[str, InputPath] = {
    "test": InputPath(Path("../input/input_test.txt"), 4268),
    "part_1": InputPath(
        Path("../input/input.txt"), int(environ.get("PART_1") or "-1"), max_presses=3
    ),
    "part_2": InputPath(Path("../input/input.txt"), max_value=9999),
}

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

    def __repr__(self):
        return self.input


def sliding_window(iterable, n):
    "Collect data into overlapping fixed-length chunks or blocks."
    # sliding_window('ABCDEFG', 3) → ABC BCD CDE DEF EFG
    iterator = iter(iterable)
    window = deque(itertools.islice(iterator, n - 1), maxlen=n)
    for x in iterator:
        window.append(x)
        yield tuple(window)


def task(buttons: str, max_presses: int | None = None, max_value: int | None = None):
    presses_count = max_presses
    values = set()
    vals = buttons.split(" ")

    split = {
        SplitItem(
            i,
            subn(r"\d+", WILDCARD, i)[0],
            handler=mapping[subn(r"\d+", WILDCARD, i)[0]],
        )
        for i in vals
    }
    if presses_count is None:
        presses_count = len(split)
    numbers = {i for i in split if i.template == NumberInstructionHandler.template}
    transformers = {
        i
        for i in split
        if i.template == TransformInstructionHandler.template
        and i.input.startswith("[0")
    }
    firsts = {*numbers, *transformers}
    print(firsts)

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
    for test, data in inputs_paths.items():
        print(f"Test {test}")
        task_data = data.path.read_text().strip()
        res = task(task_data, data.max_presses, data.max_value)
        if data.answer is not None:
            assert res == data.answer, f"{res} is invalid. Answer is {data.answer}"
            print(res)

    # task_2 = task(data, max_value=9999)
    # print(task_2)

    # assert res > 900419, f"{res} is too low"
    # assert res == 4268, f"{res} is not equal to 4268"
    # assert res == 35332647, f"{res} is not equal to 35332647"


if __name__ == "__main__":
    main()
