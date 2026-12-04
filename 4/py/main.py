import copy
from collections.abc import Iterable
from itertools import batched, islice
from pathlib import Path

INPUT_FILE = Path("../input/input.txt")

SEQUENCE_ITEMS = {"r", "o", "y", "g", "b", "v"}
WILD_CARD = "?"


def nth[T](iterable: Iterable[T], n: int, default: T | None = None) -> T | None:
    "Returns the nth item or a default value."
    return next(islice(iterable, n, None), default)


def get_shortest_sequence_len(line: str):
    max_thesis_len = len(line)

    for thesis in range(1, max_thesis_len + 1):
        first, *rest = batched(line, thesis)

        def validate_thesis(
            window: list[str], other: tuple[str, ...]
        ) -> [bool, list[str]]:
            new_window = window
            for index, character in enumerate(other):
                both_are_chars = (
                    character != WILD_CARD and new_window[index] != WILD_CARD
                )
                trigger_window_update = (
                    character != WILD_CARD and new_window[index] == WILD_CARD
                )
                if trigger_window_update:
                    new_window = copy.copy(new_window)
                    new_window[index] = character

                if both_are_chars and new_window[index] != character:
                    return (False, new_window)
            if new_window is not window:
                return (False, new_window)
            return (True, new_window)

        while True:
            thesiss = []
            is_update = False
            for other in rest:
                is_holding_up, window = validate_thesis([*first], other)
                if tuple(window) != tuple(first):
                    first = window
                    is_update = True
                    break
                thesiss.append(is_holding_up)
            if is_update:
                continue
            if all(thesiss):
                return thesis
            else:
                break

    return 0


def task_1(bar_code: str):
    total = 0
    lines = bar_code.split("\n")
    for i in lines:
        total += get_shortest_sequence_len(i.strip())
    return total


def main():
    text = INPUT_FILE.read_text()
    result = task_1(text)
    result_2 = task_1(text.replace("\n", ""))

    print(result, result_2)


if __name__ == "__main__":
    main()
