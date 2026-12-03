from typing import Any
from main import task
import dataclasses
from pytest import Subtests
from pathlib import Path
import yaml

files = Path("../input/test").glob("*.yaml")


@dataclasses.dataclass()
class InvalidTypeException(Exception):
    var: Any
    expected_type: Any

    def __str__(self):
        var_name = self.var.__str__()
        return f"{var_name} is type of {type(self.var)}. Expected type: {self.expected_type}"


@dataclasses.dataclass()
class Content:
    square_count: int
    forest_map: str
    inspect_diagonal: bool

    @classmethod
    def from_str_yaml(cls, yaml_str: str) -> Content:
        parsed = yaml.load(yaml_str, Loader=yaml.Loader)
        square_count = parsed["square_count"]
        forest_map = parsed["map"]
        inspect_diagonal = parsed["inspect_diagonal"]

        if not isinstance(square_count, int):
            raise InvalidTypeException(square_count, int)

        if not isinstance(forest_map, str):
            raise InvalidTypeException(forest_map, str)
        if not isinstance(inspect_diagonal, bool):
            raise InvalidTypeException(inspect_diagonal, bool)

        return cls(square_count, forest_map.strip(), inspect_diagonal)


def test(subtests: Subtests):
    for i in files:
        content = Content.from_str_yaml(i.read_text())
        with subtests.test(msg=f"Testing for {i.name}"):
            result = task(content.forest_map, content.inspect_diagonal)
            assert result == content.square_count
