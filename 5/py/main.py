WILDCARD = "_"
INSTRUCTIONS = [
    f"[{WILDCARD}]",
    f"[*{WILDCARD}]",
    f"[/{WILDCARD}]",
    f"[{WILDCARD}->{WILDCARD}]",
    "[oct]",
    "[bksp]",
]


class InstructionHandler:
    def Abutton(num: int) -> int:
        pass

    def AStarButton(num: int) -> int:
        pass

    def ASlashButton(num: int) -> int:
        pass

    def AToB(num_a: int, num_b: int) -> int:
        pass

    def oct(num: int) -> int:
        pass

    def bksp(num: int) -> int:
        pass


class InstructionParser:
    def provide(instruction):
        pass
