from pathlib import Path

path_to_forest = Path("../input/input.txt")

TREE = "#"

type Coords = tuple[int, int]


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
                corners = [
                    {"x": x_offset, "y": y_offset},  # top left
                    {"x": window_size + x_offset, "y": y_offset},  # top-right
                    {"x": x_offset, "y": window_size + y_offset},  # bottom-left
                    {
                        "x": window_size + x_offset,
                        "y": window_size + y_offset,
                    },  # bottom-right,
                ]
                are_trees_in_corners = all(has_tree(i["x"], i["y"]) for i in corners)
                if are_trees_in_corners:
                    square_count += 1
                if window_size < 2 or inspect_diagonal == False:
                    continue
                for i in range(1, window_size):
                    corner_offsets = [{"x": i}, {"y": i}, {"y": -i}, {"x": -i}]
                    new_corners = []
                    for index, new_offset in enumerate(corner_offsets):
                        key, val = next(iter(new_offset.items()))
                        current_corner = corners[index]
                        corner_val = corners[index][key] + val
                        offset_corner = {
                            **current_corner,
                            key: corner_val,
                        }
                        new_corners.append(offset_corner)

                    are_all_trees = all(has_tree(i["x"], i["y"]) for i in new_corners)

                    if are_all_trees:
                        square_count += 1

    return square_count


def main():
    content = path_to_forest.read_text().strip()
    square_count = task(content)
    print(square_count)


if __name__ == "__main__":
    main()
