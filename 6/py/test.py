from main import task
from pathlib import Path

PATH_TO_FILE = Path("../input/test.txt")


def test():
    input = PATH_TO_FILE.read_text().strip()
    result = task(input)
    assert result == 6
