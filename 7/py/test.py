import yaml
from main import task, Coordinates
from typing import TypedDict
from pathlib import Path

PATH_TO_FILE = Path("../input/test.yml")


class TestData(TypedDict):
    instruction: str
    coordinates: Coordinates


def test():
    input = PATH_TO_FILE.read_text().strip()
    data: TestData = yaml.parse(input)
    result = task(data["instruction"])
    assert result == Coordinates
