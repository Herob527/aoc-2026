from math import floor
from abc import abstractmethod, ABC

WILDCARD = "_"
INSTRUCTIONS = [
    f"[{WILDCARD}]",
    f"[*{WILDCARD}]",
    f"[/{WILDCARD}]",
    f"[{WILDCARD}->{WILDCARD}]",
    "[oct]",
    "[bksp]",
]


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


def StarInstructionHandler(BaseInstructionHandler):
    template = f"[*{WILDCARD}]"

    @staticmethod
    def _parse(input: str) -> int:
        return int(input.replace("[").replace("]").replace("*", ""))

    @classmethod
    def process(cls, value: int, input: str) -> int:
        parsed = cls._parse(input)
        return value * parsed


class SlashInstructionHandler(BaseInstructionHandler):
    template = f"[/{WILDCARD}]"

    @staticmethod
    def _parse(input: str) -> int:
        return int(input.replace("[").replace("]").replace("/", ""))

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
        return int(str(value), 8)


class BackspaceInstructionHandler(BaseInstructionHandler):
    template = "[bksp]"

    @classmethod
    def process(cls, value: int, input: str) -> int:
        if value < 10:
            return value
        parsed = str(value)[:-1]
        return int(parsed)
