from collections import Counter
from math import prod
from pathlib import Path

INPUT = Path("../input/input.txt")


def main():
    with INPUT.open() as f:
        res = Counter(int(x) for x in f.readlines())
        sorted_data = sorted(res.items(), key=lambda x: x[1], reverse=True)
        values = [x[0] for x in sorted_data]

        most_common = prod(values[0:3])
        least_common = prod(values[-3:])
        return {"first part": most_common, "second part": least_common}


print(main())
