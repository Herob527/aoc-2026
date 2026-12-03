from main import task_1
import dataclasses
from pytest import Subtests
from pathlib import Path
import yaml

files = Path("../input/test").glob("*.yaml")


@dataclasses.dataclass()
class Content:
    square_count: int
    forest_map: str

    @classmethod
    def from_str_yaml(cls, yaml_str: str) -> Content:
        parsed = yaml.load(yaml_str, Loader=yaml.Loader)
        square_count = parsed["square_count"]
        forest_map = parsed["map"]

        if square_count is None or forest_map is None:
            raise Exception(
                f"Failed to parse {yaml_str}. Keys 'square_count' or 'map' are missing"
            )
        if not isinstance(square_count, int):
            raise Exception(f"Square count is not int. It is {type(square_count)}")

        if not isinstance(forest_map, str):
            raise Exception(f"Map is str. It is {type(forest_map)}")

        return cls(square_count, forest_map.strip())


def test(subtests: Subtests):
    for i in files:
        content = Content.from_str_yaml(i.read_text())
        with subtests.test(msg=f"Testing for {i.name}"):
            task = task_1(content.forest_map)
            if task is None:
                raise NotImplementedError()
            """
            196 - highest number in examples so if something is beyond that, something is wrong
            """
            if task > 196:
                raise Exception("Too many squares")
            assert task == content.square_count
