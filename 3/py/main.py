from pathlib import Path

path_to_forest = Path("../input/input.txt")


def task_1(forest: str):
    pass


def main():
    task_1(path_to_forest.read_text().strip())


main()
