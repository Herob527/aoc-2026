import logging
import itertools
import time
from itertools import chain
import dataclasses
from collections import defaultdict, Counter
import pprint
import re
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
from types import GeneratorType
from typing import ClassVar, overload

PATH_TO_FILE = Path("../input/input.txt")

logger = logging.getLogger()
logger.setLevel(logging.INFO)
logger.addHandler(logging.FileHandler("log.txt", "w"))


class Token(ABC):
    pattern: ClassVar[str]

    @property
    @abstractmethod
    def value(self):
        pass

    def __str__(self):
        return self.value


@dataclass(frozen=True)
class NameToken(Token):
    value: ClassVar[str] = ">"
    pattern: ClassVar[str] = r"([A-Z]+)"


@dataclass(frozen=True)
class NumberToken(Token):
    value: ClassVar[str] = "?"
    pattern: ClassVar[str] = r"([-+])?(\d+)"


@dataclass(frozen=True)
class RefToken(Token):
    value: ClassVar[str] = ":"
    pattern: ClassVar[str] = r"([A-Z]+)"


known_tokens = {i.value: i for i in Token.__subclasses__()}


def tokenize(line: str) -> list[str]:
    return re.split(r"[ ,]", line)


@dataclass(frozen=True)
class Coordinates:
    x: int
    y: int

    def point_between(self, another: Coordinates) -> Coordinates:
        new_x = abs(another.x + self.x) // 2
        new_y = abs(another.y + self.y) // 2
        return Coordinates(new_x, new_y)

    @overload
    def translate(
        self, value: int | None = None, y: int | None = None
    ) -> Coordinates: ...

    @overload
    def translate(self, value: Coordinates) -> Coordinates: ...

    def translate(
        self,
        value: int | Coordinates | None = None,
        y: int | None = None,
    ) -> Coordinates:
        if isinstance(value, Coordinates):
            return Coordinates(
                x=self.x + value.x,
                y=self.y + value.y,
            )

        return Coordinates(
            x=self.x if value is None else self.x + value,
            y=self.y if y is None else self.y + y,
        )


@dataclass
class Result[T]:
    value: T | None = None
    is_err: bool | None = None


type ParseResults = list[tuple[type[Token], str]]


class Instruction:

    template: ClassVar[list[str]]
    tokens: ClassVar[tuple[type[Token], ...]]

    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @classmethod
    def parse(cls, val: str) -> Result[ParseResults]:
        tokenized = tokenize(val)
        template = cls.template
        found_tokens: ParseResults = []
        if len(tokenized) != len(template):
            return Result(is_err=True)
        for index, i in enumerate(template):
            token = tokenized[index]
            if token == i:
                continue
            for key, instance in known_tokens.items():
                is_matching_pattern = re.match(instance.pattern, token) is not None
                if i != key:
                    continue
                new_item = (instance, token)
                if is_matching_pattern and new_item not in found_tokens:
                    found_tokens.append(new_item)
                    break

        if len(found_tokens) != len(cls.tokens):
            return Result(is_err=True)

        return Result(found_tokens)


@dataclass(frozen=True)
class AtInstruction(Instruction):
    name: str = ""

    template: ClassVar[list[str]] = tokenize(
        f"{NameToken.value} is at {NumberToken.value},{NumberToken.value}"
    )

    tokens = (NameToken, NumberToken, NumberToken)


@dataclass(frozen=True)
class OffsetInstruction(Instruction):
    ref: str = ""
    name: str = ""
    template: ClassVar[list[str]] = tokenize(
        f"{NameToken.value} is {NumberToken.value},{NumberToken.value} from {RefToken.value}"
    )
    tokens = (
        NameToken,
        NumberToken,
        NumberToken,
        RefToken,
    )

    def handler(
        self, coordinate_1: Coordinates, coordinate_2: Coordinates
    ) -> Coordinates:
        return coordinate_1.translate(coordinate_2)


@dataclass(frozen=True)
class BetweenInstruction(Instruction):
    refs: list[str] = field(default_factory=list)
    template: ClassVar[list[str]] = tokenize(
        f"{NameToken.value} is between {RefToken.value} and {RefToken.value}"
    )

    tokens = (NameToken, RefToken, RefToken)

    def handler(
        self, coordinate_1: Coordinates, coordinate_2: Coordinates
    ) -> Coordinates:
        return coordinate_1.point_between(coordinate_2)


@dataclasses.dataclass()
class InstructionTreeRoot:
    branches: list[InstructionBranch]
    known_positions: dict[str, Coordinates] = field(default_factory=dict)

    def get_known_positions(self) -> dict[str, Coordinates]:
        return self.known_positions

    def append(self, instruction: InstructionBranch):
        self.branches.append(instruction)

    def append_to(self, instruction: InstructionBranch, parent_value: str):
        parent_node = self.find_field_by_name(parent_value)
        if parent_node is None:
            raise ValueError(f"Node with value {parent_value} was not found")
        parent_node.append(instruction)

    def find_field_by_name(self, name: str) -> InstructionBranch | None:
        branches = []
        for i in self.branches:
            if i.name == name:
                return i
            for j in i.branches:
                if j.name == name:
                    return j
                branches.extend(i.branches)
        for i in branches:
            res = self.find_field_by_name(i.name)
            if res is not None and res.name == name:
                return res
        return None


@dataclasses.dataclass()
class InstructionBranch:
    name: str
    coordinates: Coordinates | None = None
    parent_name: str | None = None
    branches: list[InstructionBranch] = field(default_factory=list)

    def append(self, instruction: InstructionBranch):
        self.branches.append(instruction)


def task(input: str) -> dict[str, Coordinates]:

    knows_positions: dict[str, Coordinates] = {}
    to_compute: dict[str, tuple[type[Instruction], tuple[str, ...]]] = defaultdict()
    refs = defaultdict[str, list[str]](list)

    for line in input.splitlines():
        instance, data = next(
            (x[0], x[1].value)
            for x in [
                (instruction, instruction.parse(line))
                for instruction in Instruction.__subclasses__()
            ]
            if x[1].value is not None
        )
        name, *rest = (i[1] for i in data)

        if instance is AtInstruction:
            x, y = rest
            knows_positions[name] = Coordinates(int(x), int(y))
            continue
        if instance is BetweenInstruction:
            ref_1, ref_2 = rest
            to_compute[name] = (instance, (ref_1, ref_2))
            refs[name].append(ref_1)
            refs[name].append(ref_2)

        elif instance is OffsetInstruction:
            x, y, ref = rest
            refs[name].append(ref)
            to_compute[name] = (
                instance,
                (
                    x,
                    y,
                    ref,
                ),
            )

    base_roots = [InstructionBranch(i[0], i[1]) for i in knows_positions.items()]

    roots = InstructionTreeRoot(base_roots)

    while len(to_compute) > 0:
        computed = set[str]()
        failed = {}
        reasons = {"ref_1": {}, "ref_2": {}, "ref": {}}
        for name, vals in to_compute.items():
            if name in knows_positions:
                computed.add(name)
                continue
            instruction_type, params = vals
            if instruction_type is BetweenInstruction:
                ref_1, ref_2 = [knows_positions.get(i) for i in params]
                if ref_1 is None or ref_1 is None:
                    failed[name] = vals
                    reasons["ref_1"][name] = vals
                    continue
                if ref_2 is None or ref_2 is None:
                    failed[name] = vals
                    reasons["ref_2"][name] = vals
                    continue
                new_coords = ref_1.point_between(ref_2)
                knows_positions[name] = new_coords
                computed.add(name)

            elif instruction_type is OffsetInstruction:
                x, y, ref = params
                ref_tree = knows_positions.get(ref)
                if ref_tree is None:
                    failed[name] = vals
                    reasons["ref"][name] = vals
                    continue
                offset_coords = Coordinates(int(x), int(y))
                new_coords = ref_tree.translate(offset_coords)
                knows_positions[name] = new_coords
                computed.add(name)
            else:
                raise Exception("Unsupported exception")

        for i in computed:
            to_compute.pop(i, None)
        for key, val in failed.items():
            to_compute[key] = val
        if len(computed) == 0:
            break

    return knows_positions


def main():
    input = PATH_TO_FILE.read_text().strip()
    positions = task(input)

    shovel = positions["SHOVEL"]
    x = positions["X"]

    return {"shovel": shovel, "X": x}


if __name__ == "__main__":
    print(main())
