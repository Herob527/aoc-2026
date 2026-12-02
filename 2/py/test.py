from functools import partial
from pathlib import Path

from main import task_1, task_2

path_to_test = Path("../input/field.txt")
run_task = partial(task_1, path_to_test.read_text().strip())
run_task_2 = partial(task_2, path_to_test.read_text().strip())


class TestsFirstPart:
    def test_0(self):
        distance = run_task("obbvb")
        assert distance == 16

    def test_1(self):
        distance = run_task("roygbv")
        assert distance == 11

    def test_2(self):
        distance = run_task("vbgyor")
        assert distance == 30

    def test_3(self):
        distance = run_task("vvvvvv")
        assert distance == 35


class TestsSecondPart:
    def test_0(self):
        program, distance = run_task_2("vrvbvg")
        assert program == "rvvvbg"
        assert distance == 33

    def test_1(self):
        _, distance = run_task_2("groovyyoyo")
        assert distance == 55

    def test_2(self):
        _, distance = run_task_2("roygbvroygbvroygbv")
        assert distance == 103

    def test_3(self):
        program, distance = run_task_2("rybryb")
        assert program == "rrbbyy"
        assert distance == 32
