import dataclasses
import logging
import logging.config
import logging.handlers
from abc import ABC, abstractmethod
from collections.abc import Generator
from math import floor
from os import environ
from pathlib import Path
from re import subn

from dotenv import load_dotenv

logger = logging.getLogger()
logger.addHandler(logging.FileHandler("log.log", "w"))
logger.setLevel(logging.INFO)


load_dotenv()


@dataclasses.dataclass()
class InputPath:
    path: Path
    answer: int | None = None
    max_presses: int | None = None
    max_value: int | None = None


inputs_paths: dict[str, InputPath] = {
    "test": InputPath(Path("../input/input_test.txt"), max_presses=3, answer=4268),
    "test_2": InputPath(
        Path("../input/input_test.txt"), answer=35332647, max_value=9999
    ),
    "part_2": InputPath(Path("../input/input.txt"), max_value=9999),
    "part_1": InputPath(
        Path("../input/input.txt"), int(environ.get("PART_1") or "-1"), max_presses=3
    ),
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
    new_split = split.difference(firsts)

    for first in firsts:
        values.add(first.handler.process(0, first.input))
        items = [first, *new_split, *firsts]

        def iterate(
            arr: list[SplitItem] | None = None,
            index: int = 1,
        ) -> Generator[list[SplitItem]]:

            arr = arr or [first]

            yield arr

            if index >= presses_count:
                return

            for item in items:
                yield from iterate([*arr, item], index + 1)

        for it in iterate():
            value = 0
            for i in it:
                new_value = i.handler.process(value, i.input)
                if max_value is not None and max_value < new_value:
                    continue
                value = new_value
            logger.info(f"{it=}, {len(it)=} ")
            values.add(value)

    print(sorted(values))

    return sum(values)


def main():
    for test, data in inputs_paths.items():
        task_data = data.path.read_text().strip()
        res = task(task_data, data.max_presses, data.max_value)
        if data.answer is not None:
            assert (
                res == data.answer
            ), f"{test}: {res} is invalid. Answer is {data.answer}"
            print(res)

    # task_2 = task(data, max_value=9999)
    # print(task_2)

    # assert res > 900419, f"{res} is too low"
    # assert res == 4268, f"{res} is not equal to 4268"
    # assert res == 35332647, f"{res} is not equal to 35332647"


if __name__ == "__main__":
    main()
