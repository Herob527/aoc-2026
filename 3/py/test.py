from main import task
import dataclasses
from pytest import Subtests
from pathlib import Path
import yaml

files = Path("../input/test").glob("*.yaml")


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
            raise Exception(f"mquare_count is not int. It is {type(square_count)}")

        if not isinstance(forest_map, str):
            raise Exception(f"map is not str. It is {type(forest_map)}")
        if not isinstance(inspect_diagonal, bool):
            raise Exception(
                f"inspect_diagonal is not bool. It is {type(inspect_diagonal)}"
            )

        return cls(square_count, forest_map.strip(), inspect_diagonal)


def test(subtests: Subtests):
    for i in files:
        content = Content.from_str_yaml(i.read_text())
        with subtests.test(msg=f"Testing for {i.name}"):
            result = task(content.forest_map, content.inspect_diagonal)
            assert result == content.square_count
