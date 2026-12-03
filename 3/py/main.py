import dataclasses
from typing import TypedDict, Generator
from pathlib import Path

path_to_forest = Path("../input/input.txt")

TREE = "#"


@dataclasses.dataclass()
class Coords:
    x: int
    y: int

    def transform(self, x: int = 0, y: int = 0):
        return Coords(x=self.x + x, y=self.y + y)


@dataclasses.dataclass()
class Corners:
    top_left: Coords
    top_right: Coords
    bottom_left: Coords
    bottom_right: Coords

    def with_rotation(self, strength: int) -> Corners:
        return Corners(
            top_left=self.top_left.transform(x=strength),
            top_right=self.top_right.transform(y=strength),
            bottom_left=self.bottom_left.transform(y=-strength),
            bottom_right=self.bottom_right.transform(x=-strength),
        )

    def values(self) -> Generator[Coords]:
        yield self.top_left
        yield self.top_right
        yield self.bottom_right
        yield self.bottom_left


def task(forest: str, inspect_diagonal: bool = True):
    """
    Tell, how many squares can be made from trees.

    Idea:
        Brute force by scanning entire forest by increasingly larger window that moves on x and y and checks whether its corners have tree
    """

    square_count = 0
    map = forest.split("\n")
    row_length = len(map[0])

    def has_tree(x: int, y: int):
        row = map[y]
        col = row[x]
        return col == TREE

    for window_size in range(1, row_length):

        max_offset = row_length - window_size
        for x_offset in range(max_offset):
            for y_offset in range(max_offset):
                corners = Corners(
                    top_left=Coords(x=x_offset, y=y_offset),
                    top_right=Coords(x=window_size + x_offset, y=y_offset),
                    bottom_left=Coords(x=x_offset, y=window_size + y_offset),
                    bottom_right=Coords(
                        x=window_size + x_offset, y=window_size + y_offset
                    ),
                )
                are_trees_in_corners = all(has_tree(i.x, i.y) for i in corners.values())
                if are_trees_in_corners:
                    square_count += 1
                if window_size < 2 or inspect_diagonal == False:
                    continue
                for i in range(1, window_size):
                    new_corners = corners.with_rotation(strength=i)

                    are_all_trees = all(
                        has_tree(i.x, i.y) for i in new_corners.values()
                    )

                    if are_all_trees:
                        square_count += 1

    return square_count


def main():
    content = path_to_forest.read_text().strip()
    square_count = task(content)
    print(square_count)


if __name__ == "__main__":
    main()
