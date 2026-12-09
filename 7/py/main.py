import re
import string
from typing import override, Self, ClassVar
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path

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


@dataclass
class Coordinates:
    x: int
    y: int


@dataclass
class Result[T]:
    value: T | None = None
    is_err: bool | None = None


type ParseResults = list[tuple[type[Token], str]]


class Instruction:

    template: ClassVar[list[str]]
    tokens: ClassVar[list[type[Token]]]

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


@dataclass
class AtInstruction(Instruction):
    name: str = ""

    template: ClassVar[list[str]] = tokenize(
        f"{NameToken.value} is at {NumberToken.value},{NumberToken.value}"
    )

    tokens: ClassVar[list[type[Token]]] = [NameToken, NumberToken, NumberToken]


@dataclass
class OffsetInstruction(Instruction):
    ref: str = ""
    name: str = ""
    template: ClassVar[list[str]] = tokenize(
        f"{NameToken.value} is {NumberToken.value},{NumberToken.value} from {RefToken.value}"
    )
    tokens: ClassVar[list[type[Token]]] = [
        NameToken,
        NumberToken,
        NumberToken,
        RefToken,
    ]


@dataclass
class BetweenInstruction(Instruction):
    refs: list[str] = field(default_factory=list)
    template: ClassVar[list[str]] = tokenize(
        f"{NameToken.value} is between {RefToken.value} and {RefToken.value}"
    )

    tokens: ClassVar[list[type[Token]]] = [NameToken, RefToken, RefToken]


def task(input: str) -> Coordinates:

    script = []
    knows_positions: dict[str, Coordinates] = {}

    for line in input.splitlines():
        instance, data = next(
            (x[0], x[1].value)
            for x in [
                (instruction, instruction.parse(line))
                for instruction in Instruction.__subclasses__()
            ]
            if x[1].value is not None
        )
        if instance is AtInstruction:
            name, x, y = (i[1] for i in data)
            knows_positions[name] = Coordinates(int(x), int(y))
    print(knows_positions)

    pass


def main():
    input = PATH_TO_FILE.read_text().strip()
    return task(input)


if __name__ == "__main__":
    print(main())
