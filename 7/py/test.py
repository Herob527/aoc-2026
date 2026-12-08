import yaml
from main import task, Coordinates
from typing import TypedDict
from pathlib import Path

PATH_TO_FILE = Path("../input/test.yml")


class TestData(TypedDict):
    instructions: str
    coordinates: Coordinates


def test():
    input = PATH_TO_FILE.read_text().strip()
    data: TestData = yaml.safe_load(input)
    result = task(data["instructions"])
    assert result == Coordinates
