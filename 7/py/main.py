import time
from itertools import chain
import dataclasses
from collections import defaultdict
import pprint
import re
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
from types import GeneratorType
from typing import ClassVar, overload

PATH_TO_FILE = Path("../input/input.txt")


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


@dataclass(frozen=True)
class BetweenInstruction(Instruction):
    refs: list[str] = field(default_factory=list)
    template: ClassVar[list[str]] = tokenize(
        f"{NameToken.value} is between {RefToken.value} and {RefToken.value}"
    )

    tokens = (NameToken, RefToken, RefToken)


@dataclasses.dataclass()
class InstructionTreeRoot:
    branches: list[InstructionBranch]
    known_positions: dict[str, Coordinates] = field(default_factory=dict)

    def get_known_positions(self) -> dict[str, Coordinates]:
        return self.known_positions

    def append(self, instruction: InstructionBranch):
        self.branches.append(instruction)

    def find_field_by_name(self, name: str) -> InstructionBranch | None:
        branches = []
        for i in self.branches:
            if i.name == name:
                return i
            for j in i.depending:
                if j.name == name:
                    return j
                branches.extend(i.depending)
        for i in branches:
            res = self.find_field_by_name(i.name)
            if res is not None and res.name == name:
                return res
        return None

    def calculate_positions(self, starting: InstructionBranch | None = None) -> bool:
        if starting is None:
            for i in self.branches:
                if i.field_type is AtInstruction:
                    self.known_positions[i.name] = (
                        i.coordinates  # ty: ignore[invalid-assignment]
                    )
                    for j in i.depending:
                        self.calculate_positions(j)
        else:
            if starting.field_type is OffsetInstruction:
                [x, y, ref] = starting.field_data

                field = self.known_positions.get(ref)
                if field is None:
                    print(f"field {ref} not found")
                    return True
                new_coords = field.translate(int(x), int(y))

                self.known_positions[starting.name] = new_coords
            if starting.field_type is BetweenInstruction:
                data = [
                    i
                    for i in [self.known_positions.get(i) for i in starting.field_data]
                    if i is not None
                ]
                if len(data) == 2:
                    ref_1, ref_2 = data
                    new_coords = ref_1.point_between(ref_2)
                    self.known_positions[starting.name] = new_coords
                else:
                    return True
            for i in starting.depending:
                self.calculate_positions(i)
        return False


@dataclasses.dataclass()
class InstructionBranch:
    name: str
    coordinates: Coordinates | None = None
    parent_name: str | None = None
    field_type: type[Instruction] = field(default_factory=lambda: Instruction)
    field_data: list[str] = field(default_factory=list)
    depending: list[InstructionBranch] = field(default_factory=list)

    def append(self, instruction: InstructionBranch):
        self.depending.append(instruction)

    def convert_to_at(self, coords: Coordinates):
        self.field_type = AtInstruction
        self.coordinates = coords


def task(input: str) -> dict[str, Coordinates]:

    instructions: dict[str, tuple[type[Instruction], tuple[str, ...]]] = {}
    knows_positions: dict[str, Coordinates] = {}
    deps: dict[str, list[tuple[type[Instruction], tuple[str, ...]]]] = defaultdict(list)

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
        else:
            instructions[name] = (instance, tuple(rest))
        if instance is BetweenInstruction:
            ref_1, ref_2 = rest
            deps[name].append((instance, (ref_1, ref_2)))

        elif instance is OffsetInstruction:
            _, _, ref = rest
            deps[name].append((instance, (ref,)))

    roots = InstructionTreeRoot([])

    for key, value in knows_positions.items():
        root: InstructionBranch | None = None

        def search_deps(
            name: str = key, prev_name: str | None = None
        ) -> GeneratorType[InstructionBranch, None, None]:
            layer_deps = []
            for dep_key, dep_vals in deps.items():
                instruction, dep = dep_vals[0]
                if name in dep:
                    layer_deps.append((instruction, dep_key))
            if len(layer_deps) == 0:
                print(f"{name=}, {name in instructions=}, {name in knows_positions=}")
                if name in instructions:
                    yield InstructionBranch(
                        name,
                        coordinates=knows_positions.get(name, None),
                        parent_name=prev_name,
                        field_type=(instructions[name][0]),
                        field_data=(list(instructions[name][1])),
                        depending=[],
                    )
                elif name in knows_positions:
                    yield InstructionBranch(
                        name,
                        coordinates=knows_positions.get(name, None),
                        parent_name=prev_name,
                        field_type=AtInstruction,
                        field_data=[],
                        depending=[],
                    )
                return

            trees = []
            for _, dep_key in layer_deps:
                trees.extend(list(search_deps(dep_key, prev_name=name)))

            yield InstructionBranch(
                name,
                None,
                parent_name=prev_name,
                field_type=(
                    instructions[name][0] if name in instructions else AtInstruction
                ),
                field_data=list(instructions[name][1]) if name in instructions else [],
                depending=trees,
            )

        for i in search_deps(
            key,
        ):
            if root is None:
                root = i
                i.coordinates = value
            else:
                root.append(i)
        if root is not None:
            roots.append(root)

    roots.calculate_positions()
    all_keys = {*knows_positions.keys()}
    root_positions = {*roots.get_known_positions()}
    diff = all_keys.difference(root_positions)

    while len(diff) != 0:
        roots.calculate_positions()
        root_positions = {*roots.get_known_positions()}
        diff = all_keys.difference(root_positions)
        print()
        time.sleep(1)

    return roots.get_known_positions()


def main():
    input = PATH_TO_FILE.read_text().strip()
    positions = task(input)

    shovel = positions["SHOVEL"]
    x = positions["X"]

    return {"shovel": shovel, "X": x}


if __name__ == "__main__":
    print(main())
