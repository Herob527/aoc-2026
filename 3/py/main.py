from math import sqrt
import itertools
from pathlib import Path

path_to_forest = Path("../input/input.txt")

TREE = "#"

type Coords = tuple[int, int]


def task_1(forest: str):
    """
    Tell, how many squares can be made from trees.

    Idea:
        Brute force by scanning entire forest by increasingly larger window that moves on x and y and checks whether its corners have tree
    """

    square_count = 0
    arr = forest.split("\n")
    row_length = len(arr[0])
    col_count = len(arr)

    def has_tree(x: int, y: int):
        row = arr[y]
        col = row[x]

        return col == TREE

    for window_size in range(1, row_length):
        max_x_offset = row_length - window_size
        max_y_offset = col_count - window_size
        for x_offset in range(max_x_offset):
            for y_offset in range(max_y_offset):
                corners = [
                    (x_offset, y_offset),  # top left
                    (x_offset, window_size + y_offset),  # top-right
                    (window_size + x_offset, y_offset),  # bottom-left
                    (window_size + x_offset, window_size + y_offset),  # bottom-right,
                ]
                is_tree_square = all(has_tree(i[0], i[1]) for i in corners)
                if is_tree_square:
                    square_count += 1

    return square_count


def main():
    content = path_to_forest.read_text().strip()
    square_count = task_1(content)
    print(square_count)


main()
