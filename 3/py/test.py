from main import task_1
import dataclasses
from pytest import Subtests
from pathlib import Path
import yaml

files = Path("../input/test").glob("*.yaml")


@dataclasses.dataclass()
class Content:
    square_count: int
    map: str

    @classmethod
    def from_str_yaml(cls, yaml_str: str) -> Content:
        parsed = yaml.load(yaml_str, Loader=yaml.Loader)
        square_count = parsed["square_count"]

        if square_count is None or parsed["map"] is None:
            raise Exception(
                f"Failed to parse {yaml_str}. Keys 'square_count' or 'map' are missing"
            )
        if not isinstance(square_count, int):
            raise Exception(f"Square count is not int. It is {type(square_count)}")

        return cls(square_count, parsed["map"])


def test(subtests: Subtests):
    for i in files:
        content = Content.from_str_yaml(i.read_text())
        with subtests.test():
            task = task_1(content.map)
            if task is None:
                raise NotImplementedError()
            if task > 30:
                raise Exception("Too many squares")
            assert task_1(content.map) == content.square_count
