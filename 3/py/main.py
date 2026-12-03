from pathlib import Path

path_to_forest = Path("../input/input.txt")


def task_1(forest: str):
    """
    Tell, how many squares can be made from trees.

    Assumption: Each forest row is same
    Current idea:
        Convert forest to 2D array, on tree spread on x and y at the same time (pretty much mini-squares getting bigger check).
        x goes only to the right
        y goes only to the bottom

        on hit, there is check if the bottom right corner is a tree as well
    """

    pass


def main():
    content = path_to_forest.read_text().strip()
    task_1(content)


main()
