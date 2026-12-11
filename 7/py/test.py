from pytest import Subtests
import dataclasses
import yaml
from main import task, Coordinates
from typing import TypedDict
from pathlib import Path

PATH_TO_FILE = Path("../input/test.yml")


class CoordsDict(TypedDict):
    x: int
    y: int


class DataItem(TypedDict):
    instructions: str
    results: dict[str, CoordsDict]


def test(subtests: Subtests):
    input = PATH_TO_FILE.read_text().strip()
    data: DataItem = yaml.safe_load(input)
    result = task(data["instructions"])
    for key, coords in data["results"].items():
        with subtests.test(f"Expected {key} to be at {coords}"):
            assert Coordinates(x=coords["x"], y=coords["y"]) == result[key]
