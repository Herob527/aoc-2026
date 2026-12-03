from os import environ
import math
import dataclasses
from collections.abc import Generator
from pathlib import Path

path_to_forest = Path("../input/input.txt")

TREE = "#"


@dataclasses.dataclass()
class Coords:
    x: int
    y: int

    def transform(self, x: int = 0, y: int = 0) -> Coords:
        return Coords(x=self.x + x, y=self.y + y)

    def distance(self, coord: Coords):
        x_diff = pow(coord.x - self.x, 2)
        y_diff = pow(coord.y - self.y, 2)
        return math.sqrt(x_diff + y_diff)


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
                is_square = all(has_tree(i.x, i.y) for i in corners.values())
                if is_square:
                    square_count += 1
                if inspect_diagonal == False:
                    continue
                for rotation_strength in range(1, window_size):
                    new_corners = corners.with_rotation(strength=rotation_strength)

                    is_rotated_square = all(
                        has_tree(i.x, i.y) for i in new_corners.values()
                    )

                    if is_rotated_square:
                        square_count += 1

    return square_count


def distances_test(forest: str):
    """
    Instead of using bounding box, let's use trees' position and from position create the rest of corners

    Not sure how to tackle rotated cases for part 2 tho

    """
    square_count = 0
    forest_map = forest.split("\n")
    row_count = len(forest_map)
    for y_index, layer in enumerate(forest_map):
        trees = [
            (item[1], Coords(item[0], y_index))
            for item in enumerate(layer)
            if item[1] == TREE
        ]

        for index, tree in enumerate(trees[:-1]):
            _, coords = tree
            next_trees = trees[index + 1 :]
            distances = [*(int(coords.distance(x[1])) for x in next_trees)]
            for distance in distances:
                bottom_right = coords.transform(x=distance, y=distance)
                bottom_left = coords.transform(y=distance)
                if bottom_right.y >= row_count:
                    continue

                is_square = all(
                    i == TREE
                    for i in (
                        forest_map[bottom_right.y][bottom_right.x],
                        forest_map[bottom_left.y][bottom_left.x],
                    )
                )
                if is_square:
                    square_count += 1

    return square_count


def main():
    content = path_to_forest.read_text().strip()
    square_count = task(content)
    print(square_count)


if __name__ == "__main__":
    main()
