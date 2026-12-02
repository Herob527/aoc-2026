from collections import Counter
from itertools import cycle
from pathlib import Path


def task_1(
    field: str,
    program: str,
) -> int:
    distance = 0
    cycled = enumerate(cycle(field), distance)
    for i in program:
        for index, j in cycled:
            if i == j and index > 0:
                distance = index
                break

    return distance


def task_2(field: str, program: str) -> tuple[str, int]:
    distance = 0
    str_items = []
    program_items = Counter(program)
    for _ in range(len(program)):
        promoted = ("", -1)
        for j in program_items.elements():
            items = "".join([*str_items, j])
            dist = task_1(field, items)
            if dist > promoted[1]:
                promoted = (j, dist)
        str_items.append(promoted[0])
        distance = promoted[1]
        program_items.subtract(promoted[0])

    return ("".join(str_items), distance)


def main():
    data = {
        "field": Path("../input/field.txt").read_text().strip(),
        "program": Path("../input/program.txt").read_text().strip(),
    }

    task_1_res = task_1(
        data["field"],
        data["program"],
    )
    task_2_res = task_2(
        data["field"],
        data["program"],
    )
    return {"task_1": task_1_res, "task_2": task_2_res[1]}


if __name__ == "__main__":
    print(main())
