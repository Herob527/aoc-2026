from pathlib import Path
from re import subn
from typing import TypedDict

import yaml
from pytest import Subtests

from main import WILDCARD, mapping

PATH_TO_TESTS = Path("../input/test.yaml")


class InputType(TypedDict):
    input: str
    result: int


def test(subtests: Subtests):
    cases: list[InputType] = yaml.safe_load(PATH_TO_TESTS.read_text())
    values = set()

    for case in cases:
        with subtests.test(msg=f"{case["input"]}"):
            value = 0
            split = [
                (i, subn(r"\d+", WILDCARD, i)[0]) for i in case["input"].split(" ")
            ]

            for instruction, template in split:
                value = mapping[template].process(value, instruction)
            assert value == case["result"]
            values.add(value)

    assert sum(values) == 4268
