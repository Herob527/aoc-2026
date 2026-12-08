from pathlib import Path

PATH_TO_FILE = Path("../input/input.txt")


def task(input: str):
    pass


def main():
    input = PATH_TO_FILE.read_text().strip()
    return task(input)


if __name__ == "__main__":
    print(main())
